"""
教学增强模块：成绩统计与分布图、课程表、作业单、批改要点、知识点梳理、教学反思、学习小组计划。
开源能力复用：matplotlib 画图、SQLite 存储、jieba 分词（可选）。
"""
from __future__ import annotations

import os
import sqlite3
import statistics
from typing import Any, Dict, List, Optional

SUBJECT_GRADING = {
    "数学": ["过程分", "结果分", "步骤完整性", "计算准确性"],
    "语文": ["审题", "内容完整性", "结构条理", "语言表达", "卷面"],
    "英语": ["语法", "词汇", "内容", "结构", "书写"],
    "通用": ["完成度", "正确率", "规范", "思考深度"],
}

REVIEW_REFERENCES = {
    "优秀": "思路清晰、表达准确、完成度高，可作为范例。",
    "良好": "整体不错，个别地方可再严谨些。",
    "待改进": "基础掌握尚可，建议加强训练与订正。",
}


def _mean(lst: List[float]) -> float:
    return round(statistics.mean(lst), 2) if lst else 0.0


def score_stats(scores: List[float], full: float = 100.0) -> Dict[str, Any]:
    """成绩统计：均值/最高/最低/及格率/分数段分布。"""
    if not scores:
        return {"ok": False, "error": "成绩列表为空"}
    n = len(scores)
    mean = _mean(scores)
    passed = sum(1 for s in scores if s >= full * 0.6)
    bands = {
        "90-100": sum(1 for s in scores if s >= 90),
        "80-89": sum(1 for s in scores if 80 <= s < 90),
        "70-79": sum(1 for s in scores if 70 <= s < 80),
        "60-69": sum(1 for s in scores if 60 <= s < 70),
        "<60": sum(1 for s in scores if s < 60),
    }
    return {
        "ok": True, "count": n, "mean": mean,
        "highest": round(max(scores), 2), "lowest": round(min(scores), 2),
        "pass_rate": round(passed / n * 100, 1),
        "distribution": bands,
    }


def _setup_cn_font():
    """matplotlib 中文字体设置，避免图表中文显示为方块。"""
    import matplotlib
    from matplotlib import font_manager
    for name in ("Microsoft YaHei", "SimHei", "PingFang SC", "Noto Sans CJK SC"):
        if any(f.name == name for f in font_manager.fontManager.ttflist):
            matplotlib.rcParams["font.sans-serif"] = [name]
            matplotlib.rcParams["axes.unicode_minus"] = False
            return


def score_chart(scores: List[float], out_path: str = "score_dist.png") -> str:
    """成绩分布直方图（matplotlib，中文字体已适配）。"""
    import matplotlib
    matplotlib.use("Agg")
    _setup_cn_font()
    import matplotlib.pyplot as plt
    plt.figure(figsize=(7, 4))
    plt.hist(scores, bins=10, color="#2B6CB0", edgecolor="white")
    plt.title("成绩分布")
    plt.xlabel("分数")
    plt.ylabel("人数")
    plt.grid(alpha=0.3)
    plt.tight_layout()
    plt.savefig(out_path, dpi=110)
    plt.close()
    return out_path


def timetable_maker(courses: List[Dict[str, Any]], days: int = 5, slots: int = 8) -> Dict[str, Any]:
    """生成课程表。courses: [{day, slot, course, teacher, room}]。"""
    grid = [[None] * (slots + 1) for _ in range(days + 1)]
    for c in courses:
        d, s = int(c.get("day", 1)), int(c.get("slot", 1))
        if 1 <= d <= days and 1 <= s <= slots:
            grid[d][s] = {"course": c.get("course", ""),
                          "teacher": c.get("teacher", ""),
                          "room": c.get("room", "")}
    return {"days": days, "slots": slots, "grid": grid,
            "note": "grid[day][slot] 为当日该节次课程，day/slot 从 1 开始"}


def homework_sheet(title: str, items: List[str], requirements: str = "",
                   deadline: str = "", subject: str = "") -> str:
    """作业布置单（Markdown）。"""
    lines = [f"# 作业单：{title}", ""]
    if subject:
        lines.append(f"科目：{subject}")
    if deadline:
        lines.append(f"截止：{deadline}")
    lines += ["", "## 作业内容", ""]
    for i, it in enumerate(items, 1):
        lines.append(f"{i}. {it}")
    if requirements:
        lines += ["", "## 要求", "", requirements]
    return "\n".join(lines)


def grading_tips(subject: str) -> Dict[str, Any]:
    """批改要点 + 评语参考。"""
    dims = SUBJECT_GRADING.get(subject, SUBJECT_GRADING["通用"])
    return {"subject": subject, "dimensions": dims,
            "review_references": REVIEW_REFERENCES,
            "tip": "先按维度评分，再给一句整体评语；正面具体、负面给改进方向。"}


def knowledge_map(topic: str, depth: int = 3) -> Dict[str, Any]:
    """知识点梳理：重点/难点/考点框架（可按需扩展）。"""
    return {
        "topic": topic,
        "structure": {
            "基础概念": [],
            "重点知识": [],
            "难点": [],
            "高频考点": [],
            "易错点": [],
        },
        "depth": depth,
        "advice": f"围绕「{topic}」填充各级知识点，建议按『是什么→为什么→怎么用』组织，用于备课与出题。",
    }


def teaching_reflection(lesson: str, what_went_well: str = "",
                        what_to_improve: str = "") -> Dict[str, Any]:
    """教学反思模板。"""
    return {
        "lesson": lesson,
        "successes": what_went_well or [],
        "improvements": what_to_improve or [],
        "next_steps": [
            "目标是否达成",
            "哪些环节学生参与度高",
            "下次如何改进时间/节奏",
            "需要补讲的薄弱点",
        ],
        "template": "# 教学反思\n\n## 一、目标达成\n## 二、亮点\n## 三、不足\n## 四、改进计划",
    }


def study_group_plan(students: List[str], subject: str, goal: str) -> Dict[str, Any]:
    """学习小组计划（分组/目标/活动/监督）。"""
    groups = [students[i:i + 4] for i in range(0, len(students), 4)] if students else []
    return {
        "subject": subject, "goal": goal,
        "groups": groups or ["（填写学生名单后自动分组，每组 3-4 人）"],
        "activities": ["预习", "讲解互学", "限时训练", "互批订正", "周测复盘"],
        "supervision": "组长记录、教师抽查、每周一次小组汇报",
    }
