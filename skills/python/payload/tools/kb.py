"""
知识库模块：通用知识条目的管理（分类/标签/检索/统计），基于 SQLite。
适合沉淀工作、学习、行业素材，形成可检索的个人知识库。
"""
from __future__ import annotations

import sqlite3
import time
from typing import Any, Dict, List, Optional

KB_SCHEMA = """
CREATE TABLE IF NOT EXISTS kb_items (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  title TEXT,
  category TEXT,
  tags TEXT,
  content TEXT,
  source TEXT,
  created_at REAL
);
CREATE INDEX IF NOT EXISTS idx_kb_category ON kb_items(category);
CREATE INDEX IF NOT EXISTS idx_kb_title ON kb_items(title);
"""


def _conn(path: str) -> sqlite3.Connection:
    return sqlite3.connect(path)


def kb_init(path: str = "knowledge.db") -> str:
    conn = _conn(path)
    conn.executescript(KB_SCHEMA)
    conn.commit()
    conn.close()
    return path


def kb_add(path: str, title: str, category: str = "", tags: Optional[List[str]] = None,
           content: str = "", source: str = "") -> Dict[str, Any]:
    conn = _conn(path)
    cur = conn.execute(
        "INSERT INTO kb_items(title,category,tags,content,source,created_at) VALUES(?,?,?,?,?,?)",
        (title, category, ",".join(tags or []), content, source, time.time()))
    conn.commit()
    qid = cur.lastrowid
    conn.close()
    return {"ok": True, "id": qid}


def kb_add_many(path: str, items: List[Dict[str, Any]]) -> Dict[str, Any]:
    added = 0
    for it in items:
        r = kb_add(path, it.get("title", ""), it.get("category", ""),
                   it.get("tags"), it.get("content", ""), it.get("source", ""))
        if r.get("ok"):
            added += 1
    return {"added": added}


def _rows_to_dicts(rows) -> List[Dict[str, Any]]:
    keys = ("id", "title", "category", "tags", "content", "source", "created_at")
    return [dict(zip(keys, r)) for r in rows]


def kb_search(path: str, keyword: str, field: str = "all",
              limit: int = 100) -> List[Dict[str, Any]]:
    """检索。field: all / title / category / content / tags。"""
    conn = _conn(path)
    like = f"%{keyword}%"
    if field == "all":
        rows = conn.execute(
            "SELECT id,title,category,tags,content,source,created_at FROM kb_items "
            "WHERE title LIKE ? OR content LIKE ? OR category LIKE ? OR tags LIKE ? "
            "ORDER BY created_at DESC LIMIT ?", (like, like, like, like, limit)).fetchall()
    elif field == "tags":
        rows = conn.execute(
            "SELECT id,title,category,tags,content,source,created_at FROM kb_items "
            "WHERE tags LIKE ? ORDER BY created_at DESC LIMIT ?", (like, limit)).fetchall()
    else:
        col = field if field in {"title", "category", "content"} else "title"
        rows = conn.execute(
            f"SELECT id,title,category,tags,content,source,created_at FROM kb_items "
            f"WHERE {col} LIKE ? ORDER BY created_at DESC LIMIT ?", (like, limit)).fetchall()
    conn.close()
    return _rows_to_dicts(rows)


def kb_by_category(path: str, category: str, limit: int = 200) -> List[Dict[str, Any]]:
    conn = _conn(path)
    rows = conn.execute(
        "SELECT id,title,category,tags,content,source,created_at FROM kb_items "
        "WHERE category=? ORDER BY created_at DESC LIMIT ?", (category, limit)).fetchall()
    conn.close()
    return _rows_to_dicts(rows)


def kb_by_tag(path: str, tag: str, limit: int = 200) -> List[Dict[str, Any]]:
    conn = _conn(path)
    rows = conn.execute(
        "SELECT id,title,category,tags,content,source,created_at FROM kb_items "
        "WHERE tags LIKE ? ORDER BY created_at DESC LIMIT ?",
        (f"%{tag}%", limit)).fetchall()
    conn.close()
    return _rows_to_dicts(rows)


def kb_get(path: str, row_id: int) -> Dict[str, Any]:
    conn = _conn(path)
    cur = conn.execute(
        "SELECT id,title,category,tags,content,source,created_at FROM kb_items WHERE id=?",
        (row_id,))
    desc = [d[0] for d in cur.description]
    row = cur.fetchone()
    conn.close()
    if not row:
        return {"ok": False, "error": "未找到该条目"}
    return {"ok": True, "record": dict(zip(desc, row))}


def kb_stats(path: str) -> Dict[str, Any]:
    conn = _conn(path)
    total = conn.execute("SELECT COUNT(*) FROM kb_items").fetchone()[0]
    by_category = conn.execute(
        "SELECT category, COUNT(*) c FROM kb_items GROUP BY category ORDER BY c DESC").fetchall()
    conn.close()
    return {"total": total,
            "by_category": {c or "(未分类)": n for c, n in by_category}}
