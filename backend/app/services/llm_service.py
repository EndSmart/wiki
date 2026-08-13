import httpx
import json
from typing import List, Dict, Any, Optional
import re

from app.config import get_settings

class LLMService:
    """LLM 服务：生成摘要、关键词等"""
    
    def summarize(self, content: str, title: str = "") -> Dict[str, Any]:
        """生成文档摘要和关键词"""
        settings = get_settings()
        
        if not settings.LLM_API_KEY:
            # 没有 API key，使用本地规则摘要
            return self._local_summarize(content, title)
        
        try:
            return self._llm_summarize(content, title)
        except Exception as e:
            print(f"LLM summarize error: {e}")
            return self._local_summarize(content, title)
    
    def _llm_summarize(self, content: str, title: str = "") -> Dict[str, Any]:
        """调用 LLM API 生成摘要"""
        settings = get_settings()
        
        prompt = f"""请为以下文档生成摘要和关键词。

文档标题：{title}

文档内容：
{content[:4000]}

请按以下 JSON 格式返回（不要包含其他内容）：
{{
  "summary": "文档摘要（100-200字）",
  "keywords": ["关键词1", "关键词2", "关键词3"],
  "key_points": ["要点1", "要点2", "要点3"]
}}
"""
        
        response = httpx.post(
            f"{settings.LLM_BASE_URL}/chat/completions",
            headers={
                "Authorization": f"Bearer {settings.LLM_API_KEY}",
                "Content-Type": "application/json",
            },
            json={
                "model": settings.LLM_MODEL,
                "messages": [
                    {"role": "system", "content": "你是一个文档分析助手，擅长提取文档摘要和关键词。请严格按要求返回 JSON 格式。"},
                    {"role": "user", "content": prompt}
                ],
                "max_tokens": settings.LLM_MAX_TOKENS,
                "temperature": 0.3,
            },
            timeout=60.0,
        )
        response.raise_for_status()
        
        result = response.json()
        assistant_message = result["choices"][0]["message"]["content"]
        
        # 尝试从回复中提取 JSON
        try:
            # 如果回复被 markdown 代码块包裹
            if "```json" in assistant_message:
                json_str = assistant_message.split("```json")[1].split("```")[0]
            elif "```" in assistant_message:
                json_str = assistant_message.split("```")[1].split("```")[0]
            else:
                json_str = assistant_message
            
            parsed = json.loads(json_str.strip())
            return {
                "summary": parsed.get("summary", ""),
                "keywords": parsed.get("keywords", []),
                "key_points": parsed.get("key_points", []),
                "source": "llm",
            }
        except json.JSONDecodeError:
            # 如果无法解析 JSON，使用回复作为摘要
            return {
                "summary": assistant_message.strip(),
                "keywords": [],
                "key_points": [],
                "source": "llm",
            }
    
    def _local_summarize(self, content: str, title: str = "") -> Dict[str, Any]:
        """本地规则摘要（无需 LLM API）"""
        # 移除 Markdown 标记
        text = re.sub(r'[#*`>\-\[\]\(\)!]', '', content)
        text = re.sub(r'\s+', ' ', text).strip()
        
        # 提取前 200 字作为摘要
        summary = text[:300] + "..." if len(text) > 300 else text
        
        # 简单提取关键词（出现频率较高的词）
        words = self._extract_keywords(text)
        
        # 提取关键要点（按句子拆分，取前 3-5 句）
        sentences = re.split(r'[。！？.!?]', text)
        key_points = [s.strip() for s in sentences[:5] if len(s.strip()) > 10]
        
        return {
            "summary": summary,
            "keywords": words[:8],
            "key_points": key_points,
            "source": "local",
        }
    
    def _extract_keywords(self, text: str) -> List[str]:
        """简单关键词提取"""
        # 移除 Markdown 标记
        clean_text = re.sub(r'[#*`>\-\[\]\(\)!|]', ' ', text)
        clean_text = re.sub(r'\s+', ' ', clean_text).strip()
        
        word_freq = {}
        
        # 按句子分割，避免跨句子组合
        sentences = re.split(r'[。！？.!?\n]', clean_text)
        
        for sentence in sentences:
            sentence = sentence.strip()
            if not sentence:
                continue
            
            # 提取中文词（2-4 字滑动窗口，仅在句子内部）
            for length in [2, 3, 4]:
                for i in range(len(sentence) - length + 1):
                    word = sentence[i:i+length]
                    # 只保留纯中文字符的词
                    if re.match(r'^[\u4e00-\u9fa5]+$', word):
                        word_freq[word] = word_freq.get(word, 0) + 1
            
            # 提取英文单词和术语
            english_words = re.findall(r'[a-zA-Z][a-zA-Z0-9_\-]*', sentence)
            for word in english_words:
                word_lower = word.lower()
                if len(word_lower) >= 2:
                    word_freq[word_lower] = word_freq.get(word_lower, 0) + 1
        
        # 过滤停用词
        stop_words = {
            '这是', '一个', '可以', '我们', '进行', '使用', '通过', '需要', '作为',
            '这个', '那个', '这样', '那样', '但是', '因为', '所以', '如果', '那么',
            '它们', '他们', '她们', '自己', '没有', '已经', '正在', '起来', '现在',
            '一下', '一些', '一种', '部分', '主要', '包括', '具有', '能够',
            'the', 'and', 'for', 'are', 'but', 'not', 'you', 'all', 'can', 'had',
            'her', 'was', 'one', 'our', 'out', 'day', 'get', 'has', 'him', 'his'
        }
        filtered = {w: f for w, f in word_freq.items() if w not in stop_words and f > 1}
        
        # 按频率排序
        sorted_words = sorted(filtered.items(), key=lambda x: x[1], reverse=True)
        return [w for w, f in sorted_words[:10]]
    
    def suggest_title(self, content: str) -> str:
        """根据内容建议标题"""
        settings = get_settings()
        
        if not settings.LLM_API_KEY:
            # 提取第一行非空内容作为标题
            lines = [l.strip() for l in content.split('\n') if l.strip()]
            for line in lines:
                clean = re.sub(r'^#+\s*', '', line)
                if clean and len(clean) < 100:
                    return clean
            return "未命名文档"
        
        try:
            prompt = f"""请为以下文档生成一个简洁的标题（不超过 20 个字）：

{content[:2000]}

只返回标题文本，不要包含任何其他内容。"""
            
            response = httpx.post(
                f"{settings.LLM_BASE_URL}/chat/completions",
                headers={
                    "Authorization": f"Bearer {settings.LLM_API_KEY}",
                    "Content-Type": "application/json",
                },
                json={
                    "model": settings.LLM_MODEL,
                    "messages": [
                        {"role": "user", "content": prompt}
                    ],
                    "max_tokens": 50,
                    "temperature": 0.3,
                },
                timeout=60.0,
            )
            response.raise_for_status()
            result = response.json()
            title = result["choices"][0]["message"]["content"].strip()
            return title.strip('""')
        except Exception as e:
            print(f"LLM title suggestion error: {e}")
            return "未命名文档"

# 单例
llm_service = LLMService()
