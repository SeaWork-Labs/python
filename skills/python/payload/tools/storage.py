"""
本地存储与检索模块：基于 SQLite 的采集结果落库、去重、全文/字段检索、统计。
无需第三方依赖（内置 sqlite3），形成「采集 → 入库 → 检索」闭环。
"""
from __future__ import annotations

import json
import sqlite3
import time
from typing import Any, Dict, List, Optional

SCHEMA = """
CREATE TABLE IF NOT EXISTS articles (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  url TEXT UNIQUE,
  title TEXT,
  author TEXT,
  source TEXT,
  pub_time TEXT,
  content TEXT,
  extra TEXT,
  created_at REAL
);
CREATE INDEX IF NOT EXISTS idx_articles_source ON articles(source);
CREATE INDEX IF NOT EXISTS idx_articles_author ON articles(author);
"""

ALLOWED_FIELDS = {"title", "author", "source", "pub_time", "content", "url"}


def _conn(path: str) -> sqlite3.Connection:
    return sqlite3.connect(path)


def db_init(path: str = "workbench.db") -> str:
    conn = _conn(path)
    conn.executescript(SCHEMA)
    conn.commit()
    conn.close()
    return path


def _insert(conn: sqlite3.Connection, a: Dict[str, Any]):
    conn.execute(
        "INSERT OR IGNORE INTO articles(url,title,author,source,pub_time,content,extra,created_at)"
        " VALUES(?,?,?,?,?,?,?,?)",
        (a.get("url"), a.get("title"), a.get("author"), a.get("source"),
         a.get("pub_time"), a.get("content"),
         json.dumps(a.get("extra") or {}, ensure_ascii=False), time.time()),
    )


def db_add_article(path: str, url: str, title: str = "", author: str = "",
                   source: str = "", pub_time: str = "",
                   content: str = "", extra: Optional[Dict] = None) -> Dict[str, Any]:
    conn = _conn(path)
    cur = conn.execute(
        "INSERT OR IGNORE INTO articles(url,title,author,source,pub_time,content,extra,created_at)"
        " VALUES(?,?,?,?,?,?,?,?)",
        (url, title, author, source, pub_time, content,
         json.dumps(extra or {}, ensure_ascii=False), time.time()),
    )
    conn.commit()
    conn.close()
    if cur.rowcount:
        return {"added": True}
    return {"added": False, "reason": "已存在（url 重复）"}


def db_add_articles(path: str, articles: List[Dict[str, Any]]) -> Dict[str, Any]:
    conn = _conn(path)
    added, dup = 0, 0
    for a in articles:
        cur = conn.execute(
            "INSERT OR IGNORE INTO articles(url,title,author,source,pub_time,content,extra,created_at)"
            " VALUES(?,?,?,?,?,?,?,?)",
            (a.get("url"), a.get("title"), a.get("author"), a.get("source"),
             a.get("pub_time"), a.get("content"),
             json.dumps(a.get("extra") or {}, ensure_ascii=False), time.time()),
        )
        if cur.rowcount:
            added += 1
        else:
            dup += 1
    conn.commit()
    conn.close()
    return {"added": added, "duplicates": dup}


def _rows_to_dicts(rows) -> List[Dict[str, Any]]:
    keys = ("id", "url", "title", "author", "source", "pub_time")
    return [dict(zip(keys, r)) for r in rows]


def db_search(path: str, keyword: str, field: str = "all",
              limit: int = 50) -> List[Dict[str, Any]]:
    """按关键词检索。field: all / title / author / source / content。"""
    conn = _conn(path)
    like = f"%{keyword}%"
    if field == "all":
        rows = conn.execute(
            "SELECT id,url,title,author,source,pub_time FROM articles "
            "WHERE title LIKE ? OR content LIKE ? OR author LIKE ? "
            "ORDER BY created_at DESC LIMIT ?", (like, like, like, limit)).fetchall()
    else:
        if field not in ALLOWED_FIELDS:
            conn.close()
            raise ValueError(f"不支持的字段: {field}，可选 {sorted(ALLOWED_FIELDS)}")
        rows = conn.execute(
            f"SELECT id,url,title,author,source,pub_time FROM articles "
            f"WHERE {field} LIKE ? ORDER BY created_at DESC LIMIT ?",
            (like, limit)).fetchall()
    conn.close()
    return _rows_to_dicts(rows)


def db_list(path: str, source: Optional[str] = None, author: Optional[str] = None,
            limit: int = 100) -> List[Dict[str, Any]]:
    conn = _conn(path)
    sql = "SELECT id,url,title,author,source,pub_time FROM articles WHERE 1=1"
    params: List[Any] = []
    if source:
        sql += " AND source=?"
        params.append(source)
    if author:
        sql += " AND author=?"
        params.append(author)
    sql += " ORDER BY created_at DESC LIMIT ?"
    params.append(limit)
    rows = conn.execute(sql, params).fetchall()
    conn.close()
    return _rows_to_dicts(rows)


def db_get_content(path: str, row_id: int) -> Dict[str, Any]:
    conn = _conn(path)
    cur = conn.execute(
        "SELECT id,url,title,author,source,pub_time,content,extra,created_at "
        "FROM articles WHERE id=?", (row_id,))
    desc = [d[0] for d in cur.description]
    row = cur.fetchone()
    conn.close()
    if not row:
        return {"ok": False, "error": "未找到该记录"}
    return {"ok": True, "record": dict(zip(desc, row))}


def db_stats(path: str) -> Dict[str, Any]:
    conn = _conn(path)
    total = conn.execute("SELECT COUNT(*) FROM articles").fetchone()[0]
    by_source = conn.execute(
        "SELECT source, COUNT(*) c FROM articles GROUP BY source ORDER BY c DESC").fetchall()
    conn.close()
    return {"total": total, "by_source": {s or "(空)": c for s, c in by_source}}


def db_dedupe_check(path: str, url: str) -> Dict[str, Any]:
    conn = _conn(path)
    exists = conn.execute("SELECT 1 FROM articles WHERE url=?", (url,)).fetchone()
    conn.close()
    return {"duplicate": bool(exists)}
