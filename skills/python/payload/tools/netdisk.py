"""
网盘资源模块：资源索引(SQLite)、资源清单、分类统计、分享链接管理、资源整理归档清单。
边界：仅做资源清单与整理，不涉及非法资源。
"""
from __future__ import annotations

import sqlite3
import time
from typing import Any, Dict, List, Optional

NETDISK_SCHEMA = """
CREATE TABLE IF NOT EXISTS resources (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  name TEXT, category TEXT, link TEXT, note TEXT, created_at REAL
);
"""


def _conn(path: str) -> sqlite3.Connection:
    return sqlite3.connect(path)


def resource_index_init(path: str = "netdisk.db") -> str:
    conn = _conn(path)
    conn.executescript(NETDISK_SCHEMA)
    conn.commit()
    conn.close()
    return path


def resource_add(path: str, name: str, category: str = "其他",
                 link: str = "", note: str = "") -> Dict[str, Any]:
    """资源入库。"""
    conn = _conn(path)
    conn.executescript(NETDISK_SCHEMA)
    cur = conn.execute(
        "INSERT INTO resources(name,category,link,note,created_at) VALUES(?,?,?,?,?)",
        (name, category, link, note, time.time()))
    conn.commit()
    qid = cur.lastrowid
    conn.close()
    return {"ok": True, "id": qid}


def resource_list(path: str, category: Optional[str] = None) -> List[Dict[str, Any]]:
    """资源清单。"""
    conn = _conn(path)
    conn.executescript(NETDISK_SCHEMA)
    if category:
        rows = conn.execute("SELECT * FROM resources WHERE category=?", (category,)).fetchall()
    else:
        rows = conn.execute("SELECT * FROM resources").fetchall()
    conn.close()
    cols = ["id", "name", "category", "link", "note", "created_at"]
    return [dict(zip(cols, r)) for r in rows]


def resource_stats(path: str) -> Dict[str, Any]:
    """资源分类统计。"""
    conn = _conn(path)
    conn.executescript(NETDISK_SCHEMA)
    total = conn.execute("SELECT COUNT(*) FROM resources").fetchone()[0]
    rows = conn.execute("SELECT category, COUNT(*) FROM resources GROUP BY category").fetchall()
    conn.close()
    return {"total": total, "by_category": dict(rows)}


def resource_search(path: str, keyword: str) -> List[Dict[str, Any]]:
    """按关键词检索资源。"""
    conn = _conn(path)
    conn.executescript(NETDISK_SCHEMA)
    rows = conn.execute(
        "SELECT * FROM resources WHERE name LIKE ? OR note LIKE ?",
        (f"%{keyword}%", f"%{keyword}%")).fetchall()
    conn.close()
    cols = ["id", "name", "category", "link", "note", "created_at"]
    return [dict(zip(cols, r)) for r in rows]


def share_link_manage(links: Optional[List[str]] = None) -> Dict[str, Any]:
    """分享链接管理清单。links: [{name, link, expiry}]。"""
    return {"links": links or [{"name": "（文件名）", "link": "（链接）", "expiry": "（有效期）"}],
            "tip": "定期核对链接有效性，及时更新失效链接；敏感资源注意权限。"}


def resource_tidy(paths: Optional[List[str]] = None) -> Dict[str, Any]:
    """资源整理/归档清单。"""
    return {"paths": paths or ["（待整理目录）"],
            "steps": ["按类别建目录(文档/图片/视频/资料)", "统一命名(类别_名称_版本)",
                      "去重与归档", "生成索引清单(本模块)", "定期备份"],
            "tip": "先索引后归档，避免重复下载与丢失。"}
