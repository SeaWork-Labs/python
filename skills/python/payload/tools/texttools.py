"""
文本处理模块：清洗套件、编码转换、实体提取、繁简转换、句子/段落切分、去重、字词统计。
繁简转换依赖 opencc（可选，缺失时仅该功能不可用）。
"""
from __future__ import annotations

import os
import re
from typing import Any, Dict, List, Optional

try:
    from opencc import OpenCC
    _t2s = OpenCC("t2s").convert
    _s2t = OpenCC("s2t").convert
except Exception:  # noqa: BLE001
    _t2s = _s2t = None


def clean_text(text: str, remove_html: bool = True, remove_urls: bool = False,
               remove_emojis: bool = True, collapse: bool = True) -> str:
    """综合清洗：去 HTML 标签/URL/emoji，压缩空白与空行。"""
    if remove_html:
        text = re.sub(r"<[^>]+>", "", text)
    if remove_urls:
        text = re.sub(r"https?://\S+", "", text)
    if remove_emojis:
        text = re.sub(r"[\U0001F300-\U0001FAFF\u2600-\u27BF\uFE0F]", "", text)
    if collapse:
        text = re.sub(r"[ \t\u3000]+", " ", text)
        text = re.sub(r"\n\s*\n+", "\n", text).strip()
    return text


def to_simplified(text: str) -> str:
    if _t2s is None:
        raise RuntimeError("需要安装 opencc：pip install opencc-python-reimplemented")
    return _t2s(text)


def to_traditional(text: str) -> str:
    if _s2t is None:
        raise RuntimeError("需要安装 opencc：pip install opencc-python-reimplemented")
    return _s2t(text)


def encoding_convert(path: str, from_enc: str, to_enc: str = "utf-8",
                     out_path: Optional[str] = None) -> str:
    """文件编码转换（如 gbk→utf-8）。"""
    with open(path, "r", encoding=from_enc, errors="ignore") as f:
        data = f.read()
    out = out_path or path
    with open(out, "w", encoding=to_enc) as f:
        f.write(data)
    return out


def extract_entities(text: str) -> Dict[str, List[str]]:
    """提取邮箱、手机号、链接、金额。"""
    emails = re.findall(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", text)
    phones = re.findall(r"1[3-9]\d{9}", text)
    links = re.findall(r"https?://[^\s，。；！？、\"'<>]+", text)
    money = re.findall(r"[\d,]+\.?\d*\s*(?:元|块|¥|￥)", text)
    return {"emails": list(set(emails)), "phones": list(set(phones)),
            "links": links, "money": list(set(money))}


def split_sentences(text: str) -> List[str]:
    return [s.strip() for s in re.split(r"[。！？!?]+", text) if s.strip()]


def split_paragraphs(text: str) -> List[str]:
    return [p.strip() for p in text.split("\n") if p.strip()]


def dedup_lines(lines: List[str]) -> List[str]:
    seen, out = set(), []
    for l in lines:
        if l not in seen:
            seen.add(l)
            out.append(l)
    return out


def count_stats(text: str) -> Dict[str, int]:
    """字数统计：总字符 / 中文字符 / 英文单词 / 数字。"""
    return {
        "chars": len(text),
        "chinese": len(re.findall(r"[\u4e00-\u9fff]", text)),
        "english_words": len(re.findall(r"[A-Za-z]+", text)),
        "numbers": len(re.findall(r"\d+", text)),
    }
