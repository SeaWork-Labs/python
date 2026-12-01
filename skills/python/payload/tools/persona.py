"""
一人公司 / 个人品牌运营模块（OPC）：
个人品牌定位、内容发布日历、客户 CRM(SQLite)、收据/发票、日常运营清单、多平台发布计划、运营效率自评。
"""
from __future__ import annotations

import sqlite3
import time
from typing import Any, Dict, List, Optional

CRM_SCHEMA = """
CREATE TABLE IF NOT EXISTS clients (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  name TEXT, company TEXT, contact TEXT, status TEXT, value REAL,
  note TEXT, created_at REAL
);
"""


def _conn(path: str) -> sqlite3.Connection:
    return sqlite3.connect(path)


def brand_positioning(name: str = "", niche: str = "", target_audience: str = "",
                      strength: str = "") -> Dict[str, Any]:
    """个人品牌定位：定位句 + 差异化 + 价值主张。"""
    positioning = (f"{name or '（你的名字/品牌）'}：面向{target_audience or '（目标人群）'}，"
                   f"专注{niche or '（细分领域）'}，提供{strength or '（核心价值/独特优势）'}。")
    return {
        "positioning": positioning,
        "differentiator": f"与同行差异点：{strength or '（填入你的独特卖点）'}",
        "value_proposition": f"受众获得的价值：{strength or '（结果/收益）'}",
        "advice": "定位越窄越容易被记住；一句话说清'为谁解决什么、为何选我'。",
    }


def content_calendar(theme: str, platforms: Optional[List[str]] = None,
                     weeks: int = 4, posts_per_week: int = 3) -> Dict[str, Any]:
    """内容发布日历：按周生成主题与平台安排。"""
    plats = platforms or ["公众号", "小红书", "抖音", "知乎"]
    days = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"]
    calendar = []
    idx = 0
    for w in range(1, weeks + 1):
        week = []
        for _ in range(posts_per_week):
            week.append({"day": days[idx % 7], "platform": plats[idx % len(plats)],
                         "topic": f"围绕「{theme}」的第{idx+1}期内容", "status": "待创作"})
            idx += 1
        calendar.append({"week": w, "posts": week})
    return {"theme": theme, "weeks": weeks, "posts_per_week": posts_per_week,
            "calendar": calendar}


def client_crm_init(path: str = "clients.db") -> str:
    conn = _conn(path)
    conn.executescript(CRM_SCHEMA)
    conn.commit()
    conn.close()
    return path


def client_add(path: str, name: str, company: str = "", contact: str = "",
               status: str = "跟进中", value: float = 0, note: str = "") -> Dict[str, Any]:
    conn = _conn(path)
    cur = conn.execute(
        "INSERT INTO clients(name,company,contact,status,value,note,created_at) VALUES(?,?,?,?,?,?,?)",
        (name, company, contact, status, value, note, time.time()))
    conn.commit()
    qid = cur.lastrowid
    conn.close()
    return {"ok": True, "id": qid}


def client_list(path: str, status: Optional[str] = None) -> List[Dict[str, Any]]:
    conn = _conn(path)
    if status:
        rows = conn.execute("SELECT * FROM clients WHERE status=?", (status,)).fetchall()
    else:
        rows = conn.execute("SELECT * FROM clients").fetchall()
    conn.close()
    cols = ["id", "name", "company", "contact", "status", "value", "note", "created_at"]
    return [dict(zip(cols, r)) for r in rows]


def client_update(path: str, client_id: int, status: str, value: Optional[float] = None) -> Dict[str, Any]:
    conn = _conn(path)
    if value is not None:
        conn.execute("UPDATE clients SET status=?, value=? WHERE id=?", (status, value, client_id))
    else:
        conn.execute("UPDATE clients SET status=? WHERE id=?", (status, client_id))
    conn.commit()
    conn.close()
    return {"ok": True, "id": client_id, "status": status}


def client_stats(path: str) -> Dict[str, Any]:
    conn = _conn(path)
    rows = conn.execute("SELECT status, COUNT(*) FROM clients GROUP BY status").fetchall()
    total = conn.execute("SELECT COUNT(*) FROM clients").fetchone()[0]
    value = conn.execute("SELECT COALESCE(SUM(value),0) FROM clients").fetchone()[0]
    conn.close()
    return {"total": total, "total_value": round(value, 2),
            "by_status": dict(rows)}


def invoice_make(company: str, client: str, items: List[Dict[str, Any]],
                 tax_rate: float = 0.0, invoice_no: str = "") -> str:
    """生成收据/发票文本。items: [{name, qty, price}]。"""
    lines = [f"# 收据 / 发票  {invoice_no or ''}", "",
             f"开票方：{company}", f"客户：{client}", "",
             "| 项目 | 数量 | 单价 | 小计 |", "|---|---|---|---|"]
    total = 0.0
    for it in items:
        sub = it.get("qty", 1) * it.get("price", 0)
        total += sub
        lines.append(f"| {it.get('name','')} | {it.get('qty',1)} | {it.get('price',0)} | {sub} |")
    lines += ["", f"合计：{round(total,2)} 元"]
    if tax_rate:
        lines.append(f"含税（{tax_rate}%）：{round(total*(1+tax_rate/100),2)} 元")
    return "\n".join(lines)


def daily_ops_checklist() -> Dict[str, Any]:
    """一人公司日常运营清单。"""
    return {
        "daily": ["回复客户消息/跟进", "内容发布（今日安排）", "收款/发票/记账", "任务看板更新"],
        "weekly": ["复盘数据（涨粉/转化/营收）", "下周内容规划", "客户盘点", "财务对账"],
        "monthly": ["营收与利润核算", "产品/服务迭代", "发布计划调整", "个人成长复盘"],
        "tip": "把重复动作模板化、自动化，是一个人公司减负的关键。",
    }


def multi_platform_plan(topic: str, platforms: Optional[List[str]] = None) -> Dict[str, Any]:
    """同一主题到多平台的适配计划。"""
    defaults = {
        "公众号": "深度图文 + 引导关注",
        "小红书": "图文笔记 + 清单体标题 + 标签",
        "抖音": "短视频口播 + 爆点前置",
        "知乎": "问答/专栏 + 干货长文",
        "B站": "长视频 + 分P + 弹幕互动",
    }
    plats = platforms or list(defaults)
    plan = []
    for p in plats:
        plan.append({"platform": p, "format": defaults.get(p, "（适配格式）"),
                     "topic": topic})
    return {"topic": topic, "plan": plan,
            "advice": "一鱼多吃：核心内容一份，按平台调格式与语气，节省创作时间。"}


def ops_score(completed: int, total: int) -> Dict[str, Any]:
    """运营完成率自评。"""
    rate = (completed / total * 100) if total else 0
    return {"completed": completed, "total": total,
            "rate": round(rate, 1),
            "level": ("优秀" if rate >= 90 else "良好" if rate >= 70 else "需提升")}
