"""
招生模块：招生方案、招生话术/FAQ、咨询登记(SQLite)、咨询列表、报名统计、招生漏斗、预录取通知模板。
边界：仅做正规招生辅助，不做虚假宣传。
"""
from __future__ import annotations

import sqlite3
import time
from typing import Any, Dict, List, Optional

ENROLL_SCHEMA = """
CREATE TABLE IF NOT EXISTS consults (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  name TEXT, phone TEXT, major TEXT, status TEXT, question TEXT, created_at REAL
);
"""


def _conn(path: str) -> sqlite3.Connection:
    return sqlite3.connect(path)


def enrollment_plan(major: str, target: int = 100, timeline: str = "3个月") -> str:
    """招生方案。"""
    return (f"# 招生方案：{major}（目标 {target} 人）\n\n"
            f"周期：{timeline}\n\n"
            "## 渠道\n1. 线上：自媒体/短视频/官网/家长群\n2. 线下：校园宣讲/咨询会/口碑转介绍\n\n"
            "## 阶段\n1. 预热：物料+渠道投放\n2. 集中：咨询转化+体验活动\n3. 收尾：锁定+缴费+入学\n\n"
            "## 工具\n登记咨询→跟进→统计转化率")


def enrollment_faq(questions: Optional[List[str]] = None) -> List[Dict[str, Any]]:
    """招生话术/FAQ。"""
    base = {
        "课程怎么样？": "我们的课程体系/师资/案例如下：……",
        "学费多少？": "学费为____元，含____；可分期/有优惠。",
        "学不会怎么办？": "提供____辅导/复训，确保学会。",
        "有什么证书？": "结业颁发____证书，与____认可。",
        "如何报名？": "可线上/线下报名，联系____，截止____。",
    }
    qs = questions or list(base)
    return [{"question": q, "answer": base.get(q, "（专业、如实、不夸大地回答）")} for q in qs]


def consult_register(path: str, name: str, phone: str = "", major: str = "",
                     question: str = "") -> Dict[str, Any]:
    """咨询登记（入库）。"""
    conn = _conn(path)
    conn.executescript(ENROLL_SCHEMA)
    cur = conn.execute(
        "INSERT INTO consults(name,phone,major,status,question,created_at) VALUES(?,?,?,?,?,?)",
        (name, phone, major, "待跟进", question, time.time()))
    conn.commit()
    qid = cur.lastrowid
    conn.close()
    return {"ok": True, "id": qid}


def consult_list(path: str, status: Optional[str] = None) -> List[Dict[str, Any]]:
    """咨询列表。"""
    conn = _conn(path)
    conn.executescript(ENROLL_SCHEMA)
    if status:
        rows = conn.execute("SELECT * FROM consults WHERE status=?", (status,)).fetchall()
    else:
        rows = conn.execute("SELECT * FROM consults").fetchall()
    conn.close()
    cols = ["id", "name", "phone", "major", "status", "question", "created_at"]
    return [dict(zip(cols, r)) for r in rows]


def enrollment_stats(path: str) -> Dict[str, Any]:
    """报名/咨询统计。"""
    conn = _conn(path)
    conn.executescript(ENROLL_SCHEMA)
    total = conn.execute("SELECT COUNT(*) FROM consults").fetchone()[0]
    rows = conn.execute("SELECT status, COUNT(*) FROM consults GROUP BY status").fetchall()
    conn.close()
    return {"total": total, "by_status": dict(rows)}


def enrollment_funnel(visits: int, consults: int, enrolled: int) -> Dict[str, Any]:
    """招生漏斗：到访→咨询→报名 转化率。"""
    return {"visits": visits, "consults": consults, "enrolled": enrolled,
            "consult_rate": round(consults / visits * 100, 1) if visits else None,
            "enroll_rate": round(enrolled / consults * 100, 1) if consults else None,
            "overall": round(enrolled / visits * 100, 1) if visits else None}


def admission_letter_template(name: str, major: str, school: str = "") -> str:
    """预录取通知模板。"""
    return (f"预录取通知\n\n{name}同学：\n"
            f"经审核，你已被我校{major}录取。请按下列要求办理报到：\n"
            f"1. 报到时间：____\n2. 所需材料：____\n3. 缴费说明：____\n\n"
            f"{school or '（学校）'}\n（日期）")
