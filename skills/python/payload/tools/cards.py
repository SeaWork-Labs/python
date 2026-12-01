"""
图片卡片/海报合成模块：文字卡片、封面图、金句卡（Pillow 绘制）。
需要系统存在中文字体；缺失时返回明确提示。
"""
from __future__ import annotations

import os
from typing import Any, Dict, List, Optional

from PIL import Image, ImageDraw, ImageFont

_FONT_CANDIDATES = [
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Medium.ttc",
    "/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc",
    "C:/Windows/Fonts/msyh.ttc",
    "C:/Windows/Fonts/simhei.ttf",
    "/System/Library/Fonts/PingFang.ttc",
    "/System/Library/Fonts/STHeiti Light.ttc",
]


def find_cn_font() -> Optional[str]:
    for c in _FONT_CANDIDATES:
        if os.path.exists(c):
            return c
    return None


def _font(size: int) -> ImageFont.FreeTypeFont:
    path = find_cn_font()
    if not path:
        raise RuntimeError("未找到中文字体，请安装 Noto Sans CJK 或文泉驿/黑体")
    return ImageFont.truetype(path, size)


def _fit_font(draw: ImageDraw.ImageDraw, text: str, box_w: int,
              start: int = 90, min_size: int = 24) -> int:
    """根据文本长度自动缩小字号。"""
    size = start
    while size > min_size:
        f = _font(size)
        if draw.textlength(text, font=f) <= box_w:
            return size
        size -= 4
    return min_size


def _wrap_text(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.FreeTypeFont,
               box_w: int) -> List[str]:
    lines, cur = [], ""
    for ch in text:
        if draw.textlength(cur + ch, font=font) <= box_w:
            cur += ch
        else:
            lines.append(cur)
            cur = ch
    if cur:
        lines.append(cur)
    return lines


def make_card(title: str, subtitle: str = "", out_path: str = "card.png",
              width: int = 1080, height: int = 1920,
              bg: str = "dark", accent: str = "#FF6B6B") -> Dict[str, Any]:
    """生成竖版文字卡片（适合朋友圈/小红书封面）。bg: dark/light。"""
    try:
        img = Image.new("RGB", (width, height),
                        (24, 26, 34) if bg == "dark" else (255, 255, 255))
        d = ImageDraw.Draw(img)
        # 顶部装饰条
        d.rectangle([0, 0, width, 12], fill=_hex(accent))
        # 标题
        t_font_size = _fit_font(d, title, width - 160)
        t_font = _font(t_font_size)
        t_lines = _wrap_text(d, title, t_font, width - 160)
        y = 240
        for ln in t_lines:
            tw = d.textlength(ln, font=t_font)
            d.text(((width - tw) / 2, y), ln, font=t_font,
                   fill=(240, 242, 245) if bg == "dark" else (30, 30, 30))
            y += t_font_size + 18
        # 副标题
        if subtitle:
            s_font_size = _fit_font(d, subtitle, width - 200, start=52, min_size=24)
            s_font = _font(s_font_size)
            s_lines = _wrap_text(d, subtitle, s_font, width - 200)
            for ln in s_lines:
                sw = d.textlength(ln, font=s_font)
                d.text(((width - sw) / 2, y + 10), ln, font=s_font,
                       fill=(170, 173, 180) if bg == "dark" else (110, 110, 110))
                y += s_font_size + 14
        img.save(out_path)
        return {"ok": True, "path": out_path, "width": width, "height": height}
    except Exception as e:  # noqa: BLE001
        return {"ok": False, "error": str(e)}


def make_cover(title: str, author: str = "", out_path: str = "cover.png",
               ratio: str = "16:9", accent: str = "#2B6CB0") -> Dict[str, Any]:
    """生成横版封面图（公众号头图/视频封面）。ratio: 16:9 / 1.91:1 / 21:9。"""
    sizes = {"16:9": (1600, 900), "1.91:1": (1600, 838), "21:9": (1680, 720)}
    w, h = sizes.get(ratio, (1600, 900))
    try:
        img = Image.new("RGB", (w, h), (24, 26, 34))
        d = ImageDraw.Draw(img)
        d.rectangle([0, 0, w, 14], fill=_hex(accent))
        size = _fit_font(d, title, w - 200, start=110, min_size=32)
        font = _font(size)
        lines = _wrap_text(d, title, font, w - 200)
        y = h // 2 - (len(lines) * (size + 16)) // 2
        for ln in lines:
            tw = d.textlength(ln, font=font)
            d.text(((w - tw) / 2, y), ln, font=font, fill=(240, 242, 245))
            y += size + 18
        if author:
            a_font = _font(40)
            aw = d.textlength(author, font=a_font)
            d.text(((w - aw) / 2, h - 120), author, font=a_font, fill=(170, 173, 180))
        img.save(out_path)
        return {"ok": True, "path": out_path, "width": w, "height": h}
    except Exception as e:  # noqa: BLE001
        return {"ok": False, "error": str(e)}


def make_quote_card(quote: str, author: str = "", out_path: str = "quote.png",
                    bg: str = "light") -> Dict[str, Any]:
    """生成金句卡片（引号风格）。"""
    try:
        img = Image.new("RGB", (1080, 1080),
                        (252, 250, 245) if bg == "light" else (24, 26, 34))
        d = ImageDraw.Draw(img)
        accent = "#C0392B" if bg == "light" else "#FF6B6B"
        # 引号装饰
        q_font = _font(180)
        d.text((70, 40), "“", font=q_font, fill=_hex(accent))
        size = _fit_font(d, quote, 880, start=64, min_size=28)
        font = _font(size)
        lines = _wrap_text(d, quote, font, 880)
        y = 280
        for ln in lines:
            tw = d.textlength(ln, font=font)
            d.text(((1080 - tw) / 2, y), ln, font=font,
                   fill=(40, 40, 40) if bg == "light" else (235, 237, 240))
            y += size + 22
        if author:
            a_font = _font(42)
            aw = d.textlength("—— " + author, font=a_font)
            d.text(((1080 - aw) / 2, 900), "—— " + author, font=a_font, fill=_hex(accent))
        img.save(out_path)
        return {"ok": True, "path": out_path}
    except Exception as e:  # noqa: BLE001
        return {"ok": False, "error": str(e)}


def _hex(color: str) -> tuple:
    color = color.lstrip("#")
    return tuple(int(color[i:i + 2], 16) for i in (0, 2, 4))
