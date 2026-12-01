"""
销售模块：销售漏斗、跟进记录、报价单、销售周报、业绩统计(SQLite)、销售话术、增销建议、商机看板。
"""
from __future__ import annotations

import sqlite3
import time
from typing import Any, Dict, List, Optional

SALES_SCHEMA = """
CREATE TABLE IF NOT EXISTS sales_records (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  date TEXT, customer TEXT, amount REAL, stage TEXT, note TEXT, created_at REAL
);
"""


def _conn(path: str) -> sqlite3.Connection:
    return sqlite3.connect(path)


def sales_funnel(leads: int, qualified: int, quoted: int, closed: int) -> Dict[str, Any]:
    """销售漏斗：线索→合格→报价→成交 转化率。"""
    return {"leads": leads, "qualified": qualified, "quoted": quoted, "closed": closed,
            "qualify_rate": round(qualified / leads * 100, 1) if leads else None,
            "quote_rate": round(quoted / qualified * 100, 1) if qualified else None,
            "close_rate": round(closed / quoted * 100, 1) if quoted else None,
            "overall": round(closed / leads * 100, 1) if leads else None}


def lead_follow_up(customer: str, next_action: str = "", date: str = "",
                   note: str = "") -> Dict[str, Any]:
    """跟进记录。"""
    return {"customer": customer, "next_action": next_action or "（下一步动作）",
            "follow_date": date or "（日期）", "note": note or "（本次沟通要点）",
            "rule": "黄金跟进：2小时内、3天内二次、7天内锁定。"}


def quote_sheet(customer: str, items: List[Dict[str, Any]],
                tax_rate: float = 0.0, salesperson: str = "") -> str:
    """报价单（Markdown 表格）。items: [{name, qty, price, unit}]。"""
    lines = [f"# 报价单\n\n客户：{customer}\n\n| 项目 | 数量 | 单价 | 小计 |", "|---|---|---|---|"]
    total = 0.0
    for it in items:
        sub = it.get("qty", 1) * it.get("price", 0)
        total += sub
        lines.append(f"| {it.get('name','')} | {it.get('qty',1)} | {it.get('price',0)} | {sub} |")
    lines += [f"\n合计：{round(total,2)} 元"]
    if tax_rate:
        lines.append(f"含税({tax_rate}%)：{round(total*(1+tax_rate/100),2)} 元")
    lines += [f"销售：{salesperson or '____'}"]
    return "\n".join(lines)


def sales_weekly_report(achievements: Optional[List[str]] = None,
                        pipeline: str = "", next_plan: str = "") -> str:
    """销售周报。"""
    lines = ["# 销售周报", "", "## 本周业绩", ""]
    for i, a in enumerate(achievements or ["（成交/回款等）"], 1):
        lines.append(f"{i}. {a}")
    lines += ["", f"## 商机进展\n{pipeline or '（在谈客户/阶段）'}",
              "", f"## 下周计划\n{next_plan or '（计划）'}"]
    return "\n".join(lines)


def sales_record_add(path: str, date: str, customer: str, amount: float,
                     stage: str = "成交", note: str = "") -> Dict[str, Any]:
    """业绩记录入库。"""
    conn = _conn(path)
    conn.executescript(SALES_SCHEMA)
    cur = conn.execute(
        "INSERT INTO sales_records(date,customer,amount,stage,note,created_at) VALUES(?,?,?,?,?,?)",
        (date, customer, amount, stage, note, time.time()))
    conn.commit()
    qid = cur.lastrowid
    conn.close()
    return {"ok": True, "id": qid}


def sales_stats(path: str) -> Dict[str, Any]:
    """业绩统计。"""
    conn = _conn(path)
    conn.executescript(SALES_SCHEMA)
    total_amt = conn.execute("SELECT COALESCE(SUM(amount),0) FROM sales_records").fetchone()[0]
    count = conn.execute("SELECT COUNT(*) FROM sales_records").fetchone()[0]
    rows = conn.execute("SELECT stage, COUNT(*), COALESCE(SUM(amount),0) FROM sales_records GROUP BY stage").fetchall()
    conn.close()
    return {"records": count, "total_amount": round(total_amt, 2),
            "by_stage": {r[0]: {"count": r[1], "amount": round(r[2], 2)} for r in rows}}


def sales_scripts(scene: str = "开场") -> Dict[str, Any]:
    """销售话术。scene: 开场/异议/成交/回访。"""
    scripts = {
        "开场": "您好，我是____。今天联系您是因为【价值点】，占用您一分钟可以吗？",
        "异议": "理解您的顾虑，其实【正面回应+证据】……您看这样是否解决？",
        "成交": "我们目前有【限时权益】，今天确认可为您保留，您看怎么安排付款？",
        "回访": "您好，上次的方案用下来感觉如何？有没有需要我继续跟进的？",
    }
    t = scripts.get(scene)
    if t:
        return {"scene": scene, "script": t}
    return {"scene": scene, "script": "（自定义）", "error": "可用: " + "、".join(scripts)}


def upsell_suggest(order_value: float, category: str = "") -> Dict[str, Any]:
    """增销/连带建议。"""
    return {"order_value": order_value, "category": category or "（品类）",
            "suggestions": ["关联配件/升级套餐", "会员/复购优惠", "以旧换新/增值服务"],
            "rule": "增销要基于需求推荐，避免硬推销。"}


def sales_pipeline(path: str = "sales.db") -> Dict[str, Any]:
    """商机看板（按阶段汇总）。"""
    return sales_stats(path)
