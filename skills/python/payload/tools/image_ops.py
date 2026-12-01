"""
图像处理模块（PS 类）：缩放、裁剪、旋转、灰度、模糊、调色、水印、
格式转换、拼图、批量处理。基于 Pillow，可作轻量图像批处理工具。
"""
from __future__ import annotations

import os
from typing import List, Optional

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont


def _auto(path: str, suffix: str) -> str:
    stem, ext = os.path.splitext(path)
    return f"{stem}{suffix}{ext}"


def resize(path: str, width: int = 0, height: int = 0,
           out_path: Optional[str] = None, keep_ratio: bool = True) -> str:
    img = Image.open(path)
    w, h = img.size
    if keep_ratio:
        if width and height:
            ratio = min(width / w, height / h)
            nw, nh = int(w * ratio), int(h * ratio)
        elif width:
            nw, nh = width, int(h * width / w)
        elif height:
            nw, nh = int(w * height / h), height
        else:
            nw, nh = w, h
    else:
        nw, nh = width or w, height or h
    img = img.resize((nw, nh), Image.LANCZOS)
    out_path = out_path or _auto(path, "_resize")
    img.save(out_path)
    return out_path


def crop(path: str, box: List[int], out_path: Optional[str] = None) -> str:
    """裁剪，box = [left, top, right, bottom]。"""
    img = Image.open(path).crop(tuple(box))
    out_path = out_path or _auto(path, "_crop")
    img.save(out_path)
    return out_path


def rotate(path: str, degrees: float = 90, expand: bool = True,
           out_path: Optional[str] = None) -> str:
    img = Image.open(path).rotate(degrees, expand=expand)
    out_path = out_path or _auto(path, "_rotate")
    img.save(out_path)
    return out_path


def to_grayscale(path: str, out_path: Optional[str] = None) -> str:
    img = Image.open(path).convert("L")
    out_path = out_path or _auto(path, "_gray")
    img.save(out_path)
    return out_path


def blur(path: str, radius: float = 2, out_path: Optional[str] = None) -> str:
    img = Image.open(path).filter(ImageFilter.GaussianBlur(radius))
    out_path = out_path or _auto(path, "_blur")
    img.save(out_path)
    return out_path


def adjust(path: str, brightness: float = 1.0, contrast: float = 1.0,
           saturation: float = 1.0, out_path: Optional[str] = None) -> str:
    img = Image.open(path)
    img = ImageEnhance.Brightness(img).enhance(brightness)
    img = ImageEnhance.Contrast(img).enhance(contrast)
    img = ImageEnhance.Color(img).enhance(saturation)
    out_path = out_path or _auto(path, "_adj")
    img.save(out_path)
    return out_path


def add_watermark(path: str, text: str, out_path: Optional[str] = None) -> str:
    img = Image.open(path).convert("RGBA")
    txt = Image.new("RGBA", img.size, (255, 255, 255, 0))
    d = ImageDraw.Draw(txt)
    try:
        font = ImageFont.load_default()
    except Exception:  # noqa: BLE001
        font = None
    d.text((20, 20), text, fill=(200, 200, 200, 130), font=font)
    out = Image.alpha_composite(img, txt)
    out_path = out_path or _auto(path, "_wm")
    out.convert("RGB").save(out_path)
    return out_path


def convert_format(path: str, fmt: str = "PNG", out_path: Optional[str] = None) -> str:
    img = Image.open(path)
    stem, _ = os.path.splitext(path)
    out_path = out_path or f"{stem}.{fmt.lower()}"
    img.save(out_path, fmt)
    return out_path


def concat(paths: List[str], direction: str = "h",
           out_path: str = "concat.png") -> str:
    """拼接多图：direction = h（横向）/ v（纵向）。"""
    imgs = [Image.open(p) for p in paths]
    if direction == "v":
        width = max(i.width for i in imgs)
        height = sum(i.height for i in imgs)
        canvas = Image.new("RGB", (width, height), (255, 255, 255))
        y = 0
        for i in imgs:
            canvas.paste(i, (0, y))
            y += i.height
    else:
        width = sum(i.width for i in imgs)
        height = max(i.height for i in imgs)
        canvas = Image.new("RGB", (width, height), (255, 255, 255))
        x = 0
        for i in imgs:
            canvas.paste(i, (x, 0))
            x += i.width
    canvas.save(out_path)
    return out_path


def batch_process(paths: List[str], action: str, out_dir: str = "processed",
                  **kwargs) -> List[str]:
    """批量处理。action: resize / gray / blur / convert。"""
    os.makedirs(out_dir, exist_ok=True)
    results = []
    for p in paths:
        name = os.path.basename(p)
        stem, ext = os.path.splitext(name)
        out = os.path.join(out_dir, f"{stem}_{action}{ext}")
        if action == "resize":
            results.append(resize(p, out_path=out, **kwargs))
        elif action == "gray":
            results.append(to_grayscale(p, out))
        elif action == "blur":
            results.append(blur(p, out_path=out, **kwargs))
        elif action == "convert":
            results.append(convert_format(p, kwargs.get("fmt", "PNG"), out))
        else:
            raise ValueError(f"不支持的动作: {action}")
    return results
