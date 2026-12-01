"""
学习模块：文本摘要、关键词、Anki 卡片、知识大纲、知识卡片。
"""
from __future__ import annotations

import csv
from typing import Any, Dict, List


def summarize(text: str, max_len: int = 200) -> str:
    """简单摘要：压缩空白后按句子边界截取。"""
    text = " ".join(text.split())
    if len(text) <= max_len:
        return text
    cut = text[:max_len]
    last_punct = max(cut.rfind("。"), cut.rfind("！"), cut.rfind("？"), cut.rfind("."))
    return text[: (last_punct + 1) if last_punct > 0 else max_len]


def extract_keywords(text: str, top_k: int = 8) -> List[str]:
    from .analysis import extract_keywords as _kw
    return _kw(text, top_k)


def make_anki_cards(qa_list: List[Dict[str, str]],
                    out_path: str = "anki_cards.csv") -> str:
    """生成 Anki 可导入的 CSV（每行 front,back）。"""
    with open(out_path, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        for qa in qa_list:
            w.writerow([qa.get("front", ""), qa.get("back", "")])
    return out_path


def outline_to_markdown(points: List[Dict[str, Any]]) -> str:
    """把层级大纲点转成 Markdown。points: [{title, children:[...]}]。"""
    lines = []
    for i, p in enumerate(points, 1):
        lines.append(f"## {i}. {p.get('title', '')}")
        for child in p.get("children", []):
            lines.append(f"- {child}")
    return "\n".join(lines)


def knowledge_card(topic: str, summary: str, keywords: List[str]) -> Dict[str, str]:
    return {"topic": topic, "summary": summary, "keywords": "、".join(keywords)}
