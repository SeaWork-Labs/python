"""
授课计划模块：学期进度计划、课时分配、三维目标、考核方式、教材章节计划、周教学安排、课程大纲。
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional


def semester_plan(course: str, weeks: int = 18, hours_per_week: int = 2,
                  chapters: Optional[List[str]] = None) -> Dict[str, Any]:
    """学期授课进度计划（按周分配章节）。"""
    chs = chapters or [f"第{i}章" for i in range(1, 8)]
    schedule = []
    n = len(chs)
    per_week = max(1, hours_per_week)
    for w in range(1, weeks + 1):
        ch = chs[(w - 1) % n]
        schedule.append({"week": w, "chapter": ch, "hours": per_week,
                         "content": f"{ch}：讲授+练习"})
    return {"course": course, "weeks": weeks, "hours_per_week": hours_per_week,
            "schedule": schedule}


def lesson_allocation(course: str, total_hours: int,
                      parts: Optional[Dict[str, float]] = None) -> Dict[str, Any]:
    """课时分配。parts: {环节: 占比%}，默认 讲授50/练习30/复习测试20。"""
    p = parts or {"讲授": 50, "练习与讨论": 30, "复习与测试": 20}
    alloc = {k: round(total_hours * v / 100.0, 1) for k, v in p.items()}
    return {"course": course, "total_hours": total_hours, "allocation": alloc}


def teaching_goals(course: str, knowledge: str = "", skills: str = "",
                   quality: str = "") -> Dict[str, Any]:
    """三维教学目标（知识与技能/过程与方法/情感态度与价值观）。"""
    return {"course": course,
            "knowledge": knowledge or "（理解并掌握本课程核心概念与原理）",
            "skills": skills or "（能运用所学方法解决实际问题）",
            "quality": quality or "（培养严谨态度与学习兴趣）"}


def exam_scheme(course: str, proportions: Optional[Dict[str, float]] = None) -> Dict[str, Any]:
    """考核方式与占比。默认 平时30 / 期中20 / 期末50。"""
    p = proportions or {"平时": 30, "期中": 20, "期末": 50}
    return {"course": course, "scheme": p,
            "tip": "考核结构应体现过程性评价；平时含出勤、作业、课堂表现。"}


def textbook_plan(course: str, chapters: Optional[List[str]] = None) -> Dict[str, Any]:
    """教材章节计划。"""
    return {"course": course, "chapters": chapters or ["（章节1）", "（章节2）", "（章节3）"],
            "unit_hours": "（每章建议课时）"}


def weekly_teaching(course: str, week: int, content: str = "",
                    homework: str = "", focus: str = "") -> str:
    """周教学安排。"""
    return (f"# 第{week}周教学安排（{course}）\n\n"
            f"教学内容：{content or '（本节内容）'}\n教学重点：{focus or '（重点难点）'}\n"
            f"作业布置：{homework or '（作业）'}")


def course_syllabus(course: str, overview: str = "", outcomes: str = "",
                    topics: Optional[List[str]] = None) -> str:
    """课程大纲。"""
    lines = [f"# 课程大纲：{course}", "", "## 课程概述", "", overview or "（课程简介/定位）",
             "", "## 学习目标", "", outcomes or "（学完能做什么）", "", "## 主要内容", ""]
    for i, t in enumerate(topics or ["（主题1）", "（主题2）"], 1):
        lines.append(f"{i}. {t}")
    lines += ["", "## 考核方式", "", "（平时/期中/期末占比）"]
    return "\n".join(lines)
