import markdown
from bs4 import BeautifulSoup
from typing import List, Dict, Any
import re

class DocumentService:
    """文档服务"""
    
    def assemble_documents(self, documents: List[Any], title: str) -> str:
        """将多个文档组装成一个 Markdown 文档"""
        parts = [f"# {title}\n\n"]
        parts.append(f"> 组装时间: 自动组装\n\n")
        parts.append("---\n\n")
        
        for i, doc in enumerate(documents):
            parts.append(f"## {doc.title}\n\n")
            parts.append(doc.content)
            parts.append("\n\n---\n\n")
        
        return "".join(parts)
    
    def parse_markdown_to_blocks(self, content: str) -> List[Dict[str, Any]]:
        """将 Markdown 解析为 blocks"""
        blocks = []
        lines = content.split("\n")
        current_block = []
        current_type = "paragraph"
        in_code = False
        code_lang = ""
        
        for line in lines:
            # 代码块
            if line.startswith("```"):
                if in_code:
                    # 结束代码块
                    blocks.append({
                        "block_type": "code",
                        "content": "\n".join(current_block),
                        "meta_info": {"language": code_lang}
                    })
                    current_block = []
                    current_type = "paragraph"
                    in_code = False
                else:
                    # 开始代码块
                    if current_block:
                        blocks.append({
                            "block_type": current_type,
                            "content": "\n".join(current_block),
                            "meta_info": {}
                        })
                        current_block = []
                    code_lang = line[3:].strip()
                    in_code = True
                continue
            
            if in_code:
                current_block.append(line)
                continue
            
            # 标题
            heading_match = re.match(r'^(#{1,6})\s+(.+)$', line)
            if heading_match:
                if current_block:
                    blocks.append({
                        "block_type": current_type,
                        "content": "\n".join(current_block),
                        "meta_info": {}
                    })
                    current_block = []
                
                level = len(heading_match.group(1))
                blocks.append({
                    "block_type": "heading",
                    "content": heading_match.group(2),
                    "meta_info": {"level": level}
                })
                continue
            
            # 引用
            if line.startswith("> "):
                if current_block and current_type != "quote":
                    blocks.append({
                        "block_type": current_type,
                        "content": "\n".join(current_block),
                        "meta_info": {}
                    })
                    current_block = []
                current_type = "quote"
                current_block.append(line[2:])
                continue
            
            # 列表
            if re.match(r'^[\s]*[-*+]\s+', line):
                if current_block and current_type != "list":
                    blocks.append({
                        "block_type": current_type,
                        "content": "\n".join(current_block),
                        "meta_info": {}
                    })
                    current_block = []
                current_type = "list"
                current_block.append(line)
                continue
            
            # 空行分隔
            if line.strip() == "":
                if current_block:
                    blocks.append({
                        "block_type": current_type,
                        "content": "\n".join(current_block),
                        "meta_info": {}
                    })
                    current_block = []
                    current_type = "paragraph"
                continue
            
            current_block.append(line)
        
        # 处理剩余的 block
        if current_block:
            blocks.append({
                "block_type": current_type,
                "content": "\n".join(current_block),
                "meta_info": {}
            })
        
        return blocks
    
    def markdown_to_html(self, content: str) -> str:
        """Markdown 转 HTML"""
        md = markdown.Markdown(extensions=[
            'fenced_code',
            'tables',
            'toc',
        ])
        return md.convert(content)

class ImportService:
    """导入服务"""
    
    def parse_html(self, html_content: str) -> List[Dict[str, Any]]:
        """解析 HTML 为 blocks"""
        soup = BeautifulSoup(html_content, 'html.parser')
        blocks = []
        
        # 移除 script 和 style
        for tag in soup(['script', 'style']):
            tag.decompose()
        
        # 解析标题
        for h in soup.find_all(['h1', 'h2', 'h3', 'h4', 'h5', 'h6']):
            level = int(h.name[1])
            blocks.append({
                "block_type": "heading",
                "content": h.get_text(strip=True),
                "meta_info": {"level": level}
            })
        
        # 解析段落
        for p in soup.find_all('p'):
            text = p.get_text(strip=True)
            if text:
                blocks.append({
                    "block_type": "paragraph",
                    "content": text,
                    "meta_info": {}
                })
        
        # 解析代码块
        for pre in soup.find_all('pre'):
            code = pre.find('code')
            if code:
                lang = code.get('class', [''])[0].replace('language-', '') if code.get('class') else ''
                blocks.append({
                    "block_type": "code",
                    "content": code.get_text(),
                    "meta_info": {"language": lang}
                })
            else:
                blocks.append({
                    "block_type": "code",
                    "content": pre.get_text(),
                    "meta_info": {}
                })
        
        # 解析列表
        for ul in soup.find_all(['ul', 'ol']):
            items = []
            for li in ul.find_all('li'):
                items.append(li.get_text(strip=True))
            blocks.append({
                "block_type": "list",
                "content": "\n".join(items),
                "meta_info": {"ordered": ul.name == 'ol'}
            })
        
        # 解析引用
        for blockquote in soup.find_all('blockquote'):
            blocks.append({
                "block_type": "quote",
                "content": blockquote.get_text(strip=True),
                "meta_info": {}
            })
        
        return blocks
    
    def parse_markdown(self, content: str) -> List[Dict[str, Any]]:
        """解析 Markdown 为 blocks"""
        doc_service = DocumentService()
        return doc_service.parse_markdown_to_blocks(content)
    
    def parse_text(self, content: str) -> List[Dict[str, Any]]:
        """解析纯文本为 blocks"""
        blocks = []
        paragraphs = content.split("\n\n")
        
        for para in paragraphs:
            para = para.strip()
            if not para:
                continue
            
            # 检测是否为标题（简短且没有标点）
            if len(para) < 100 and not any(c in para for c in '。，；：！？'):
                blocks.append({
                    "block_type": "heading",
                    "content": para,
                    "meta_info": {"level": 2}
                })
            else:
                blocks.append({
                    "block_type": "paragraph",
                    "content": para,
                    "meta_info": {}
                })
        
        return blocks
    
    def blocks_to_markdown(self, blocks: List[Dict[str, Any]]) -> str:
        """将 blocks 转为 Markdown"""
        parts = []
        
        for block in blocks:
            block_type = block["block_type"]
            content = block["content"]
            metadata = block.get("meta_info", {})
            
            if block_type == "heading":
                level = metadata.get("level", 1)
                parts.append(f"{'#' * level} {content}\n")
            elif block_type == "code":
                lang = metadata.get("language", "")
                parts.append(f"```{lang}\n{content}\n```\n")
            elif block_type == "quote":
                lines = content.split("\n")
                quoted = "\n".join(f"> {line}" for line in lines)
                parts.append(f"{quoted}\n")
            elif block_type == "list":
                items = content.split("\n")
                for item in items:
                    parts.append(f"- {item}\n")
            else:
                parts.append(f"{content}\n")
        
        return "\n".join(parts)
