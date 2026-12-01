"""
办公文档模块：生成 Word / Excel / PPT / PDF。
"""
from __future__ import annotations

from typing import Any, Dict, List


def write_docx(title: str, paragraphs: List[str],
               out_path: str = "output.docx") -> str:
    """生成 Word 文档。"""
    from docx import Document
    doc = Document()
    doc.add_heading(title, level=0)
    for p in paragraphs:
        if p and p.strip():
            doc.add_paragraph(p)
    doc.save(out_path)
    return out_path


def write_xlsx(headers: List[str], rows: List[List[Any]],
               out_path: str = "output.xlsx") -> str:
    """生成 Excel 表格。"""
    from openpyxl import Workbook
    wb = Workbook()
    ws = wb.active
    ws.append(headers)
    for row in rows:
        ws.append(list(row))
    wb.save(out_path)
    return out_path


# ---------- PPT 主题配置（v2.9） ----------
PPT_THEMES = {
    "blue":  {"bg": "FFFFFF", "accent": "2B6CB0", "accent2": "EBF4FF", "text": "1A202C"},
    "red":   {"bg": "FFFFFF", "accent": "C53030", "accent2": "FFF5F5", "text": "1A202C"},
    "green": {"bg": "FFFFFF", "accent": "2F855A", "accent2": "F0FFF4", "text": "1A202C"},
    "dark":  {"bg": "1A202C", "accent": "63B3ED", "accent2": "2D3748", "text": "F7FAFC"},
    "gold":  {"bg": "1F1A13", "accent": "D69E2E", "accent2": "3A3226", "text": "FFF8E7"},
}

CN_FONT = "微软雅黑"


def _hex(h: str):
    from pptx.dml.color import RGBColor
    return RGBColor.from_string(h)


def _set_font(run, size=18, bold=False, color=None, font=CN_FONT):
    run.font.name = font
    run.font.size = __import__("pptx.util", fromlist=["Pt"]).Pt(size)
    run.font.bold = bold
    if color:
        run.font.color.rgb = color


def _add_bg(slide, prs, theme):
    from pptx.util import Emu
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = _hex(theme["bg"])


def _add_rect(slide, prs, x, y, w, h, color):
    from pptx.util import Pt
    from pptx.enum.shapes import MSO_SHAPE
    shp = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, x, y, w, h)
    shp.fill.solid()
    shp.fill.fore_color.rgb = _hex(color)
    shp.line.fill.background()
    shp.shadow.inherit = False
    return shp


def _add_text(slide, prs, x, y, w, h, text, size, bold=False, color=None,
              align=None, line_spacing=1.15):
    from pptx.util import Pt
    from pptx.enum.text import PP_ALIGN
    box = slide.shapes.add_textbox(x, y, w, h)
    tf = box.text_frame
    tf.word_wrap = True
    lines = text.split("\n") if text else [""]
    for i, line in enumerate(lines):
        para = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        para.line_spacing = line_spacing
        if align == "center":
            para.alignment = PP_ALIGN.CENTER
        run = para.add_run()
        run.text = line
        _set_font(run, size=size, bold=bold, color=color)
    return box


def _bullets(slide, prs, x, y, w, h, items, color, accent):
    """items: [{text, level, bold}] 或字符串列表。"""
    from pptx.util import Pt
    box = slide.shapes.add_textbox(x, y, w, h)
    tf = box.text_frame
    tf.word_wrap = True
    norm = []
    for it in items:
        if isinstance(it, str):
            level, txt = 0, it
        else:
            level, txt = it.get("level", 0), it.get("text", "")
        txt = str(txt)
        # "  - 子项" 缩进语法 → level
        stripped = txt.lstrip()
        if stripped.startswith("- "):
            level = max(level, (len(txt) - len(stripped)) // 2 + 1)
            txt = stripped[2:]
        norm.append((level, txt))
    for i, (level, txt) in enumerate(norm):
        para = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        para.line_spacing = 1.3
        para.level = min(level, 4)
        run = para.add_run()
        prefix = "• " if level == 0 else "– "
        run.text = prefix + txt
        _set_font(run, size=(20 if level == 0 else 16), bold=(level == 0),
                  color=color if level == 0 else accent)


def write_pptx(slides: List[Dict[str, Any]], out_path: str = "output.pptx",
               title: str = "", subtitle: str = "",
               theme: str = "blue", notes: bool = False) -> str:
    """生成带主题样式的 PPT（16:9、中文字体、封面、页码、演讲备注）。
    slides 每项: {title, body}（body 支持\\n换行、"  - xxx"二级缩进、notes 演讲备注）。"""
    from pptx import Presentation
    from pptx.util import Inches, Pt

    th = PPT_THEMES.get(theme, PPT_THEMES["blue"])
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # 封面
    cover = prs.slides.add_slide(blank)
    _add_bg(cover, prs, th)
    _add_rect(cover, prs, Inches(0), Inches(0), Inches(13.333), Inches(0.18), th["accent"])
    _add_text(cover, prs, Inches(1.2), Inches(2.4), Inches(10.9), Inches(1.6),
              title or (slides[0].get("title", "") if slides else ""),
              size=44, bold=True, color=_hex(th["accent"]))
    if subtitle:
        _add_text(cover, prs, Inches(1.2), Inches(4.1), Inches(10.9), Inches(0.8),
                  subtitle, size=20, color=_hex(th["text"]))

    # 内容页
    for n, s in enumerate(slides, 1):
        slide = prs.slides.add_slide(blank)
        _add_bg(slide, prs, th)
        _add_rect(slide, prs, Inches(0.6), Inches(0.55), Inches(0.14),
                  Inches(0.62), th["accent"])
        _add_text(slide, prs, Inches(0.9), Inches(0.48), Inches(11.2), Inches(0.8),
                  s.get("title", ""), size=28, bold=True, color=_hex(th["text"]))
        body = s.get("body", "")
        items = [ln for ln in body.split("\n")] if body else []
        _bullets(slide, prs, Inches(0.95), Inches(1.7), Inches(11.4), Inches(4.9),
                 items, color=_hex(th["text"]), accent=_hex(th["accent"]))
        # 页码
        _add_text(slide, prs, Inches(12.2), Inches(7.0), Inches(0.9), Inches(0.4),
                  str(n + 1), size=12, color=_hex(th["accent"]))
        # 演讲备注
        note = s.get("notes", "")
        if note:
            slide.notes_slide.notes_text_frame.text = note

    prs.save(out_path)
    return out_path


def pptx_from_outline(points: List[Dict[str, Any]],
                      out_path: str = "outline.pptx",
                      theme: str = "blue",
                      subtitle: str = "",
                      agenda: bool = True) -> str:
    """把层级大纲转成成套 PPT：封面 + 目录 + 章节页 + 内容页。
    points 每项: {title, children:[...]}。"""
    from pptx import Presentation
    from pptx.util import Inches

    th = PPT_THEMES.get(theme, PPT_THEMES["blue"])
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    main_title = points[0].get("title", "") if points else ""
    # 封面
    cover = prs.slides.add_slide(blank)
    _add_bg(cover, prs, th)
    _add_rect(cover, prs, Inches(0), Inches(0), Inches(13.333), Inches(0.18), th["accent"])
    _add_text(cover, prs, Inches(1.2), Inches(2.4), Inches(10.9), Inches(1.6),
              main_title, size=44, bold=True, color=_hex(th["accent"]))
    if subtitle:
        _add_text(cover, prs, Inches(1.2), Inches(4.1), Inches(10.9), Inches(0.8),
                  subtitle, size=20, color=_hex(th["text"]))

    body_points = points[1:] if (points and not points[0].get("children")) else points

    # 目录
    if agenda and body_points:
        toc = prs.slides.add_slide(blank)
        _add_bg(toc, prs, th)
        _add_rect(toc, prs, Inches(0.6), Inches(0.55), Inches(0.14),
                  Inches(0.62), th["accent"])
        _add_text(toc, prs, Inches(0.9), Inches(0.48), Inches(11.2), Inches(0.8),
                  "目录", size=28, bold=True, color=_hex(th["text"]))
        toc_items = [f"{i}. {p.get('title', '')}" for i, p in enumerate(body_points, 1)]
        _bullets(toc, prs, Inches(0.95), Inches(1.7), Inches(11.4), Inches(4.9),
                 toc_items, color=_hex(th["text"]), accent=_hex(th["accent"]))

    # 内容页
    for n, p in enumerate(body_points, 1):
        slide = prs.slides.add_slide(blank)
        _add_bg(slide, prs, th)
        _add_rect(slide, prs, Inches(0.6), Inches(0.55), Inches(0.14),
                  Inches(0.62), th["accent"])
        _add_text(slide, prs, Inches(0.9), Inches(0.48), Inches(11.2), Inches(0.8),
                  p.get("title", ""), size=28, bold=True, color=_hex(th["text"]))
        children = [str(c) for c in p.get("children", [])]
        _bullets(slide, prs, Inches(0.95), Inches(1.7), Inches(11.4), Inches(4.9),
                 children, color=_hex(th["text"]), accent=_hex(th["accent"]))
        _add_text(slide, prs, Inches(12.2), Inches(7.0), Inches(0.9), Inches(0.4),
                  str(n + 1), size=12, color=_hex(th["accent"]))

    prs.save(out_path)
    return out_path


def to_pdf(title: str, paragraphs: List[str], out_path: str = "output.pdf") -> str:
    """生成 PDF 文档。"""
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
    doc = SimpleDocTemplate(out_path, pagesize=A4)
    styles = getSampleStyleSheet()
    story = [Paragraph(title, styles["Title"]), Spacer(1, 12)]
    for p in paragraphs:
        story.append(Paragraph(p, styles["BodyText"]))
        story.append(Spacer(1, 6))
    doc.build(story)
    return out_path


def write_docx_table(title: str, headers: List[str], rows: List[List[Any]],
                     out_path: str = "table.docx") -> str:
    """生成带表格的 Word 文档。"""
    from docx import Document
    doc = Document()
    doc.add_heading(title, level=0)
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = "Light Grid Accent 1"
    for i, h in enumerate(headers):
        t.rows[0].cells[i].text = str(h)
    for r in rows:
        cells = t.add_row().cells
        for i, v in enumerate(r):
            cells[i].text = str(v)
    doc.save(out_path)
    return out_path


def write_xlsx_multi(sheets: List[Dict[str, Any]],
                     out_path: str = "multi.xlsx") -> str:
    """生成多 Sheet 的 Excel，支持公式单元格。
    sheets 每项: {name, headers, rows, formulas:{单元格:公式}}。"""
    from openpyxl import Workbook
    wb = Workbook()
    wb.remove(wb.active)
    for s in sheets:
        ws = wb.create_sheet(title=s.get("name") or "Sheet")
        ws.append(s.get("headers", []))
        for r in s.get("rows", []):
            ws.append(list(r))
        for cell, val in (s.get("formulas") or {}).items():
            ws[cell] = val
    wb.save(out_path)
    return out_path


def docx_from_markdown(md: str, out_path: str = "from_md.docx") -> str:
    """把 Markdown 转成 Word（支持标题/段落/列表）。"""
    from docx import Document
    doc = Document()
    for line in md.splitlines():
        line = line.rstrip()
        if not line:
            continue
        if line.startswith("### "):
            doc.add_heading(line[4:], level=3)
        elif line.startswith("## "):
            doc.add_heading(line[3:], level=2)
        elif line.startswith("# "):
            doc.add_heading(line[2:], level=0)
        elif line.startswith("- ") or line.startswith("* "):
            doc.add_paragraph(line[2:], style="List Bullet")
        else:
            doc.add_paragraph(line)
    doc.save(out_path)
    return out_path
