"""
实习管理模块：实习计划、实习日志/周报、单位登记、实习证明、总结、鉴定、分专业任务清单。
"""
from __future__ import annotations

import sqlite3
from typing import Any, Dict, List, Optional

MAJOR_TASKS = {
    "计算机": ["代码开发/测试", "系统运维", "文档编写", "需求分析"],
    "经管": ["市场调研", "数据整理", "报告撰写", "客户沟通"],
    "教育": ["听课观摩", "教案编写", "课堂协助", "作业批改"],
    "工科": ["工艺/质检", "设备操作", "图纸阅读", "现场记录"],
    "通用": ["岗前培训", "熟悉流程", "执行任务", "总结汇报"],
}


def intern_plan(company: str, duration: str = "3个月", goals: Optional[List[str]] = None) -> str:
    """实习计划。"""
    lines = [f"# 实习计划（{company}）", "", f"实习时长：{duration}", "", "## 目标", ""]
    for i, g in enumerate(goals or ["（目标1）", "（目标2）"], 1):
        lines.append(f"{i}. {g}")
    lines += ["", "## 阶段安排", "",
              "1. 适应期：熟悉环境/流程/导师", "2. 学习期：掌握核心技能与业务",
              "3. 独立期：独立承担任务", "4. 收尾期：总结/鉴定/交接"]
    return "\n".join(lines)


def intern_log(date: str, tasks: Optional[List[str]] = None,
               learning: str = "", problems: str = "") -> str:
    """实习日志。"""
    lines = [f"# 实习日志（{date}）", "", "## 今日工作", ""]
    for i, t in enumerate(tasks or ["（工作内容）"], 1):
        lines.append(f"{i}. {t}")
    lines += ["", "## 收获/学习", "", learning or "（今天学到什么）", "",
              "## 问题与请教", "", problems or "（遇到的问题）"]
    return "\n".join(lines)


def intern_weekly(date: str, work_summary: str = "", gains: str = "",
                  next_plan: str = "") -> str:
    """实习周报。"""
    return (f"# 实习周报（{date}）\n\n## 本周工作\n{work_summary or '（完成的工作）'}\n\n"
            f"## 收获与反思\n{gains or '（收获）'}\n\n## 下周计划\n{next_plan or '（计划）'}")


def intern_unit_register(company: str, position: str, mentor: str = "",
                         address: str = "") -> Dict[str, Any]:
    """实习单位登记。"""
    return {"company": company, "position": position, "mentor": mentor or "（导师）",
            "address": address or "（单位地址）", "status": "在岗"}


def intern_certificate_template(name: str, company: str, duration: str = "") -> str:
    """实习证明模板。"""
    return (f"实 习 证 明\n\n"
            f"{name}同学自{duration or '____年__月__日至____年__月__日'}在本单位实习，"
            f"实习期间表现良好。\n特此证明。\n\n{company or '（单位盖章）'}\n（日期）")


def intern_summary(name: str, company: str, gains: str = "") -> str:
    """实习总结。"""
    return (f"# 实习总结\n\n姓名：{name}  单位：{company}\n\n"
            f"## 一、实习内容\n（……）\n\n## 二、收获与成长\n{gains or '（……）'}\n\n"
            f"## 三、不足与改进\n（……）\n\n## 四、对今后规划\n（……）")


def intern_evaluation(name: str, company: str, score: int = 0,
                      comment: str = "") -> str:
    """实习鉴定表。"""
    level = "优秀" if score >= 90 else "良好" if score >= 75 else "合格" if score >= 60 else "需改进"
    return (f"# 实习鉴定表\n\n姓名：{name}  单位：{company}  评定成绩：{score}分（{level}）\n\n"
            f"## 评语\n{comment or '（综合表现评语）'}\n\n单位负责人签字：____")


def intern_tasks(major: str = "通用") -> Dict[str, Any]:
    """分专业实习任务清单。"""
    tasks = MAJOR_TASKS.get(major, MAJOR_TASKS["通用"])
    return {"major": major, "tasks": tasks,
            "note": "依据学校实习大纲与实际岗位调整。"}
