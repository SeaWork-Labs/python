"""
财务记账模块：收支记账(SQLite)、月度报表、类别统计、预算分配、理财计算（复利/贷款/储蓄目标）。
"""
from __future__ import annotations

import sqlite3
import time
from typing import Any, Dict, List, Optional

FIN_SCHEMA = """
CREATE TABLE IF NOT EXISTS ledger (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  date TEXT, category TEXT, amount REAL, kind TEXT, note TEXT, created_at REAL
);
CREATE INDEX IF NOT EXISTS idx_ledger_date ON ledger(date);
CREATE INDEX IF NOT EXISTS idx_ledger_kind ON ledger(kind);
"""


def _conn(path: str) -> sqlite3.Connection:
    return sqlite3.connect(path)


def finance_init(path: str = "finance.db") -> str:
    conn = _conn(path)
    conn.executescript(FIN_SCHEMA)
    conn.commit()
    conn.close()
    return path


def finance_add(path: str, date: str, category: str, amount: float,
                kind: str = "expense", note: str = "") -> Dict[str, Any]:
    if kind not in {"income", "expense"}:
        return {"ok": False, "error": "kind 需为 income/expense"}
    conn = _conn(path)
    cur = conn.execute(
        "INSERT INTO ledger(date,category,amount,kind,note,created_at) VALUES(?,?,?,?,?,?)",
        (date, category, amount, kind, note, time.time()))
    conn.commit()
    qid = cur.lastrowid
    conn.close()
    return {"ok": True, "id": qid}


def finance_monthly_report(path: str, year: int, month: int) -> Dict[str, Any]:
    """月度收支报表。"""
    conn = _conn(path)
    prefix = f"{year:04d}-{month:02d}"
    rows = conn.execute(
        "SELECT date,category,amount,kind,note FROM ledger WHERE date LIKE ? ORDER BY date",
        (prefix + "%",)).fetchall()
    income = sum(r[2] for r in rows if r[3] == "income")
    expense = sum(r[2] for r in rows if r[3] == "expense")
    by_category: Dict[str, float] = {}
    for _, cat, amt, kind, _ in rows:
        if kind == "expense":
            by_category[cat] = by_category.get(cat, 0) + amt
    conn.close()
    return {"year": year, "month": month, "income": round(income, 2),
            "expense": round(expense, 2),
            "balance": round(income - expense, 2),
            "by_category": dict(sorted(by_category.items(), key=lambda x: -x[1])),
            "records": [dict(zip(("date", "category", "amount", "kind", "note"), r))
                        for r in rows]}


def finance_stats(path: str) -> Dict[str, Any]:
    conn = _conn(path)
    total = conn.execute("SELECT COUNT(*) FROM ledger").fetchone()[0]
    income = conn.execute("SELECT COALESCE(SUM(amount),0) FROM ledger WHERE kind='income'").fetchone()[0]
    expense = conn.execute("SELECT COALESCE(SUM(amount),0) FROM ledger WHERE kind='expense'").fetchone()[0]
    conn.close()
    return {"records": total, "total_income": round(income, 2),
            "total_expense": round(expense, 2), "net": round(income - expense, 2)}


def budget_plan(income: float, expense_ratio: float = 0.7,
                save_ratio: float = 0.2, invest_ratio: float = 0.1) -> Dict[str, Any]:
    """按比例分配月收入（参考 70/20/10）。"""
    return {
        "income": round(income, 2),
        "living": round(income * expense_ratio, 2),
        "saving": round(income * save_ratio, 2),
        "investing": round(income * invest_ratio, 2),
    }


def compound_interest(principal: float, annual_rate: float, years: int,
                      times_per_year: int = 12) -> Dict[str, Any]:
    """复利终值计算。"""
    rate = annual_rate / 100.0
    amount = principal * (1 + rate / times_per_year) ** (times_per_year * years)
    return {"principal": round(principal, 2), "annual_rate": annual_rate,
            "years": years, "final": round(amount, 2),
            "interest": round(amount - principal, 2)}


def loan_payment(principal: float, annual_rate: float, years: int) -> Dict[str, Any]:
    """等额本息月供计算。"""
    monthly_rate = annual_rate / 100.0 / 12
    n = years * 12
    if monthly_rate == 0:
        monthly = principal / n
    else:
        monthly = principal * monthly_rate * (1 + monthly_rate) ** n / \
                  ((1 + monthly_rate) ** n - 1)
    total = monthly * n
    return {"principal": round(principal, 2), "annual_rate": annual_rate,
            "years": years, "monthly_payment": round(monthly, 2),
            "total_payment": round(total, 2),
            "total_interest": round(total - principal, 2)}


def savings_goal(target: float, annual_rate: float, years: int) -> Dict[str, Any]:
    """为达成目标，每月需存入的金额（按复利）。"""
    rate = annual_rate / 100.0 / 12
    n = years * 12
    if rate == 0:
        monthly = target / n
    else:
        monthly = target * rate / ((1 + rate) ** n - 1)
    return {"target": round(target, 2), "annual_rate": annual_rate,
            "years": years, "monthly_save": round(monthly, 2)}
