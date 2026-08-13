import markdown
from bs4 import BeautifulSoup
from typing import List, Dict, Any
import re
from fpdf import FPDF

class PDF(FPDF):
    def header(self):
        # 不显示页眉
        pass
    
    def footer(self):
        self.set_y(-15)
        self.set_font('DejaVu', '', 8)
        self.set_text_color(128, 128, 128)
        self.cell(0, 10, f'Page {self.page_no()}', 0, 0, 'C')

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
    
    def markdown_to_pdf(self, title: str, content: str) -> bytes:
        """将 Markdown 转换为 PDF"""
        pdf = PDF()
        
        # 添加支持中文和英文的字体
        # 使用系统字体路径
        import os
        font_paths = [
            '/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc',
            '/usr/share/fonts/truetype/wqy/wqy-microhei.ttc',
            '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',
            '/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc',
            '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',
        ]
        
        chinese_font = None
        for fp in font_paths:
            if os.path.exists(fp):
                chinese_font = fp
                break
        
        if chinese_font:
            pdf.add_font('DejaVu', '', chinese_font, uni=True)
            pdf.add_font('DejaVu', 'B', chinese_font, uni=True)
            pdf.add_font('DejaVu', 'I', chinese_font, uni=True)
        else:
            # 如果没有中文字体，使用内置字体（中文会显示为乱码）
            pdf.set_font('Arial', '', 12)
        
        pdf.set_auto_page_break(auto=True, margin=15)
        pdf.set_left_margin(15)
        pdf.set_right_margin(15)
        pdf.add_page()
        
        # 标题
        pdf.set_font('DejaVu', 'B', 20)
        pdf.cell(0, 15, title, ln=True, align='C')
        pdf.ln(5)
        
        # 解析 blocks
        blocks = self.parse_markdown_to_blocks(content)
        
        for block in blocks:
            block_type = block["block_type"]
            text = block["content"]
            meta = block.get("meta_info", {})
            
            if block_type == "heading":
                level = meta.get("level", 1)
                size = max(10, 20 - (level - 1) * 2)
                pdf.set_font('DejaVu', 'B', size)
                pdf.set_text_color(26, 26, 46)
                pdf.ln(3)
                pdf.multi_cell(0, 8, text)
                pdf.ln(2)
            
            elif block_type == "code":
                pdf.set_font('DejaVu', '', 9)
                pdf.set_text_color(50, 50, 50)
                pdf.set_fill_color(245, 245, 245)
                pdf.multi_cell(0, 5, text, fill=True)
                pdf.ln(3)
            
            elif block_type == "quote":
                pdf.set_font('DejaVu', 'I', 11)
                pdf.set_text_color(100, 100, 100)
                pdf.set_fill_color(240, 240, 240)
                pdf.multi_cell(0, 6, f'"{text}"', fill=True)
                pdf.ln(3)
            
            elif block_type == "list":
                pdf.set_font('DejaVu', '', 11)
                pdf.set_text_color(40, 40, 40)
                items = text.split('\n')
                for item in items:
                    if item.strip():
                        # 移除列表标记
                        clean_item = re.sub(r'^[\s]*[-*+\d.]\s+', '', item)
                        pdf.set_x(pdf.l_margin)
                        pdf.multi_cell(0, 6, f'- {clean_item}')
                pdf.ln(2)
            
            else:
                pdf.set_font('DejaVu', '', 11)
                pdf.set_text_color(40, 40, 40)
                pdf.multi_cell(0, 6, text)
                pdf.ln(1)
        
        return pdf.output(dest='S').encode('latin1') if isinstance(pdf.output(dest='S'), str) else pdf.output(dest='S')
    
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
