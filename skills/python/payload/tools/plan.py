"""
时间与项目管理模块：番茄钟计划、周/月计划、任务看板(SQLite)、习惯打卡、GTD 收件箱归类、每日清单。
"""
from __future__ import annotations

import datetime
import sqlite3
import time
from typing import Any, Dict, List, Optional

WEEKDAYS = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"]


# ---------- 计划生成 ----------
def pomodoro_schedule(tasks: List[Dict[str, Any]], work_min: int = 25,
                      short_break: int = 5, long_break: int = 15,
                      cycles: int = 4) -> List[Dict[str, Any]]:
    """把任务排成番茄钟（每 4 个番茄钟一次长休息）。"""
    out = []
    for i, t in enumerate(tasks, 1):
        out.append({"cycle": i, "task": t.get("name", ""),
                    "work_min": work_min,
                    "break_min": long_break if i % cycles == 0 else short_break})
    return out


def weekly_plan(goal: str, days: Optional[List[str]] = None,
                hours_per_day: int = 2) -> Dict[str, Any]:
    days = days or WEEKDAYS
    return {"goal": goal, "hours_per_day": hours_per_day,
            "days": [{"day": d, "task": goal, "hours": hours_per_day} for d in days]}


def monthly_plan(goal: str, focus_areas: List[str], weeks: int = 4) -> Dict[str, Any]:
    """按月拆分：每周一个重点。"""
    phases = []
    for w in range(1, weeks + 1):
        focus = focus_areas[w - 1] if w - 1 < len(focus_areas) else "复盘与巩固"
        phases.append({"week": w, "focus": focus})
    return {"goal": goal, "weeks": weeks, "phases": phases}


def daily_list(high_priority: List[str], normal: List[str]) -> str:
    """生成每日待办清单。"""
    lines = ["# 今日清单", "", "## 重要", *[f"- [ ] {x}" for x in high_priority],
             "", "## 普通", *[f"- [ ] {x}" for x in normal]]
    return "\n".join(lines)


# ---------- 任务看板（SQLite） ----------
BOARD_SCHEMA = """
CREATE TABLE IF NOT EXISTS tasks (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  title TEXT, status TEXT, priority TEXT, due TEXT,
  note TEXT, created_at REAL
);
CREATE INDEX IF NOT EXISTS idx_tasks_status ON tasks(status);
"""


def _conn(path: str) -> sqlite3.Connection:
    return sqlite3.connect(path)


def board_init(path: str = "plan.db") -> str:
    conn = _conn(path)
    conn.executescript(BOARD_SCHEMA)
    conn.commit()
    conn.close()
    return path


def board_add(path: str, title: str, status: str = "todo",
              priority: str = "中", due: str = "", note: str = "") -> Dict[str, Any]:
    conn = _conn(path)
    cur = conn.execute(
        "INSERT INTO tasks(title,status,priority,due,note,created_at) VALUES(?,?,?,?,?,?)",
        (title, status, priority, due, note, time.time()))
    conn.commit()
    qid = cur.lastrowid
    conn.close()
    return {"ok": True, "id": qid}


def board_list(path: str, status: Optional[str] = None) -> List[Dict[str, Any]]:
    conn = _conn(path)
    if status:
        rows = conn.execute(
            "SELECT id,title,status,priority,due,note FROM tasks WHERE status=? "
            "ORDER BY created_at DESC", (status,)).fetchall()
    else:
        rows = conn.execute(
            "SELECT id,title,status,priority,due,note FROM tasks "
            "ORDER BY created_at DESC").fetchall()
    conn.close()
    keys = ("id", "title", "status", "priority", "due", "note")
    return [dict(zip(keys, r)) for r in rows]


def board_update(path: str, task_id: int, status: str) -> Dict[str, Any]:
    if status not in {"todo", "doing", "done"}:
        return {"ok": False, "error": "status 需为 todo/doing/done"}
    conn = _conn(path)
    cur = conn.execute("UPDATE tasks SET status=? WHERE id=?", (status, task_id))
    conn.commit()
    conn.close()
    return {"ok": True, "updated": cur.rowcount > 0}


def board_stats(path: str) -> Dict[str, Any]:
    conn = _conn(path)
    total = conn.execute("SELECT COUNT(*) FROM tasks").fetchone()[0]
    by_status = conn.execute(
        "SELECT status, COUNT(*) c FROM tasks GROUP BY status").fetchall()
    conn.close()
    return {"total": total,
            "by_status": {s: c for s, c in by_status}}


# ---------- 习惯打卡 ----------
HABIT_SCHEMA = """
CREATE TABLE IF NOT EXISTS habits (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  name TEXT, target_days INTEGER, created_at REAL
);
CREATE TABLE IF NOT EXISTS habit_checks (
  habit_id INTEGER, date TEXT, PRIMARY KEY(habit_id, date)
);
"""


def habit_init(path: str = "habits.db") -> str:
    conn = _conn(path)
    conn.executescript(HABIT_SCHEMA)
    conn.commit()
    conn.close()
    return path


def habit_add(path: str, name: str, target_days: int = 21) -> Dict[str, Any]:
    conn = _conn(path)
    cur = conn.execute("INSERT INTO habits(name,target_days,created_at) VALUES(?,?,?)",
                       (name, target_days, time.time()))
    conn.commit()
    qid = cur.lastrowid
    conn.close()
    return {"ok": True, "id": qid}


def habit_check_in(path: str, habit_id: int,
                   date: Optional[str] = None) -> Dict[str, Any]:
    date = date or datetime.date.today().isoformat()
    conn = _conn(path)
    conn.execute("INSERT OR IGNORE INTO habit_checks(habit_id,date) VALUES(?,?)",
                 (habit_id, date))
    conn.commit()
    conn.close()
    return {"ok": True, "habit_id": habit_id, "date": date}


def habit_streak(path: str, habit_id: int) -> Dict[str, Any]:
    """连续打卡天数（含今天，往前数）。"""
    conn = _conn(path)
    rows = conn.execute(
        "SELECT date FROM habit_checks WHERE habit_id=? ORDER BY date DESC",
        (habit_id,)).fetchall()
    name = conn.execute("SELECT name FROM habits WHERE id=?", (habit_id,)).fetchone()
    conn.close()
    days = {r[0] for r in rows}
    streak = 0
    d = datetime.date.today()
    while d.isoformat() in days:
        streak += 1
        d -= datetime.timedelta(days=1)
    return {"habit_id": habit_id, "name": name[0] if name else "", "streak": streak}


# ---------- GTD ----------
def gtd_classify(items: List[str]) -> Dict[str, List[str]]:
    """把零散想法归类到 GTD 收件箱。规则版：按关键词归类。"""
    buckets: Dict[str, List[str]] = {"行动": [], "项目": [], "等待": [],
                                     "将来/也许": [], "参考资料": []}
    for it in items:
        if any(k in it for k in ["等", "等待", "跟进", "待回复"]):
            buckets["等待"].append(it)
        elif any(k in it for k in ["记得", "提醒", "去做", "尽快", "打电话", "回复", "买"]):
            buckets["行动"].append(it)
        elif any(k in it for k in ["项目", "方案", "准备", "规划"]):
            buckets["项目"].append(it)
        elif any(k in it for k in ["想学", "以后", "有空", "考虑"]):
            buckets["将来/也许"].append(it)
        else:
            buckets["参考资料"].append(it)
    return buckets
