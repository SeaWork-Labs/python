"""
PDF 与 OCR 模块：PDF 文本提取、合并、拆分、页面转图片、图片 OCR（tesseract）、图片转 PDF。
依赖：pypdf/pymupdf 可选、tesseract 二进制（OCR 用）。
"""
from __future__ import annotations

import os
import shutil
import subprocess
from typing import Any, Dict, List, Optional

try:
    import pypdf
    HAS_PYPDF = True
except Exception:  # noqa: BLE001
    HAS_PYPDF = False

try:
    import fitz  # PyMuPDF
    HAS_FITZ = True
except Exception:  # noqa: BLE001
    try:
        import pymupdf as fitz
        HAS_FITZ = True
    except Exception:  # noqa: BLE001
        HAS_FITZ = False


def _require_pypdf():
    if not HAS_PYPDF:
        raise RuntimeError("需要安装 pypdf：pip install pypdf")


def pdf_extract_text(path: str, out_txt: Optional[str] = None) -> Dict[str, Any]:
    """提取 PDF 文本（pypdf）。"""
    _require_pypdf()
    reader = pypdf.PdfReader(path)
    pages = []
    for i, page in enumerate(reader.pages, 1):
        try:
            pages.append(page.extract_text() or "")
        except Exception:  # noqa: BLE001
            pages.append("")
    text = "\n".join(pages)
    result = {"ok": True, "pages": len(pages), "text": text}
    if out_txt:
        with open(out_txt, "w", encoding="utf-8") as f:
            f.write(text)
        result["out_txt"] = out_txt
    return result


def pdf_merge(paths: List[str], out_path: str) -> str:
    """合并多个 PDF。"""
    _require_pypdf()
    writer = pypdf.PdfWriter()
    for p in paths:
        reader = pypdf.PdfReader(p)
        for page in reader.pages:
            writer.add_page(page)
    with open(out_path, "wb") as f:
        writer.write(f)
    return out_path


def pdf_split(path: str, out_dir: str = "split_pdf") -> Dict[str, Any]:
    """按页拆分 PDF，每页一个文件。"""
    _require_pypdf()
    os.makedirs(out_dir, exist_ok=True)
    reader = pypdf.PdfReader(path)
    count = 0
    for i, page in enumerate(reader.pages, 1):
        w = pypdf.PdfWriter()
        w.add_page(page)
        out = os.path.join(out_dir, f"page_{i:03d}.pdf")
        with open(out, "wb") as f:
            w.write(f)
        count += 1
    return {"out_dir": out_dir, "pages": count}


def pdf_to_images(path: str, out_dir: str = "pdf_imgs", dpi: int = 150) -> Dict[str, Any]:
    """PDF 每页转成 PNG（PyMuPDF）。"""
    if not HAS_FITZ:
        raise RuntimeError("需要安装 pymupdf：pip install pymupdf")
    os.makedirs(out_dir, exist_ok=True)
    doc = fitz.open(path)
    count = 0
    for i, page in enumerate(doc, 1):
        pix = page.get_pixmap(dpi=dpi)
        pix.save(os.path.join(out_dir, f"page_{i:03d}.png"))
        count += 1
    doc.close()
    return {"out_dir": out_dir, "pages": count}


def images_to_pdf(image_paths: List[str], out_path: str) -> str:
    """多张图片合成一个 PDF（Pillow）。"""
    from PIL import Image
    imgs = [Image.open(p).convert("RGB") for p in image_paths]
    first, rest = imgs[0], imgs[1:]
    first.save(out_path, "PDF", resolution=100.0, save_all=True, append_images=rest)
    return out_path


def _tesseract_langs() -> List[str]:
    if not shutil.which("tesseract"):
        return []
    r = subprocess.run(["tesseract", "--list-langs"], capture_output=True, text=True)
    return [ln.strip() for ln in r.stdout.splitlines()[1:] if ln.strip()]


def ocr_image(path: str, lang: str = "chi_sim+eng") -> Dict[str, Any]:
    """对图片做 OCR 文字识别（tesseract）。"""
    if not shutil.which("tesseract"):
        return {"ok": False, "error": "未安装 tesseract，无法 OCR"}
    langs = _tesseract_langs()
    for part in lang.split("+"):
        if part not in langs:
            return {"ok": False, "error": f"tesseract 缺少语言包 {part}，可用: {langs or '无'}"}
    r = subprocess.run(["tesseract", path, "stdout", "-l", lang],
                       capture_output=True, text=True)
    if r.returncode != 0:
        return {"ok": False, "error": r.stderr[-300:]}
    return {"ok": True, "text": r.stdout.strip()}


def ocr_pdf(path: str, out_dir: str = "ocr_out", lang: str = "chi_sim+eng") -> Dict[str, Any]:
    """PDF 转图片再 OCR，返回每页文本。"""
    if not HAS_FITZ:
        return {"ok": False, "error": "需要安装 pymupdf 用于 PDF 转图"}
    img_dir = pdf_to_images(path, os.path.join(out_dir, "imgs"))["out_dir"]
    pages = {}
    for fn in sorted(os.listdir(img_dir)):
        if fn.endswith(".png"):
            r = ocr_image(os.path.join(img_dir, fn), lang)
            pages[fn] = r.get("text", "") if r.get("ok") else r.get("error", "")
    return {"ok": True, "out_dir": out_dir, "pages": pages}
