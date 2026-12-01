"""
办公工作流模块：周报/月报、会议纪要、通知/公文、邮件模板、工作交接、请假条、OKR 模板、复盘。
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional


def weekly_report(week: str, achievements: Optional[List[str]] = None,
                  problems: Optional[List[str]] = None,
                  next_plan: Optional[List[str]] = None) -> str:
    """周报（Markdown）。"""
    lines = [f"# 周报（{week or '第X周'}）", "", "## 本周完成", ""]
    for i, a in enumerate(achievements or ["（完成事项1）"], 1):
        lines.append(f"{i}. {a}")
    lines += ["", "## 问题与风险", ""]
    for i, p in enumerate(problems or ["（暂无）"], 1):
        lines.append(f"{i}. {p}")
    lines += ["", "## 下周计划", ""]
    for i, n in enumerate(next_plan or ["（计划1）"], 1):
        lines.append(f"{i}. {n}")
    return "\n".join(lines)


def monthly_report(month: str, summary: str = "", kpi: Optional[Dict[str, Any]] = None,
                   next_month: str = "") -> str:
    """月报（Markdown）。"""
    lines = [f"# 月报（{month}）", "", "## 总结", "", summary or "（本月整体情况）", ""]
    if kpi:
        lines += ["## 关键指标", ""]
        lines += [f"- {k}: {v}" for k, v in kpi.items()]
        lines += [""]
    lines += ["## 下月计划", "", next_month or "（下月重点）"]
    return "\n".join(lines)


def meeting_minutes(title: str, attendees: Optional[List[str]] = None,
                    agenda: Optional[List[str]] = None,
                    decisions: Optional[List[str]] = None,
                    actions: Optional[List[str]] = None) -> str:
    """会议纪要（Markdown）。"""
    lines = [f"# 会议纪要：{title}", "", "## 参会人", "",
             "、".join(attendees or ["（人员）"]) or "（人员）", "", "## 议题", ""]
    for i, a in enumerate(agenda or ["（议题1）"], 1):
        lines.append(f"{i}. {a}")
    lines += ["", "## 决议", ""]
    for i, d in enumerate(decisions or ["（决议）"], 1):
        lines.append(f"{i}. {d}")
    lines += ["", "## 待办", ""]
    for i, a in enumerate(actions or ["（待办，注明负责人/截止）"], 1):
        lines.append(f"{i}. {a}")
    return "\n".join(lines)


def official_notice(title: str, body: str = "", issuer: str = "", date: str = "") -> str:
    """通知/公文模板。"""
    return (f"关于{title}的通知\n\n"
            f"{body or '（正文，说明事项/时间/要求）'}\n\n"
            f"{issuer or '（单位）'}\n{date or '（日期）'}")


def email_template(scene: str, recipient: str = "") -> Dict[str, Any]:
    """邮件模板。scene: 催办/感谢/请假/通知/求职。"""
    tpls = {
        "催办": f"您好{('，'+recipient) if recipient else ''}：\n烦请跟进【事项】，望【日期】前回复，谢谢！",
        "感谢": f"您好{('，'+recipient) if recipient else ''}：\n感谢您的支持与配合，期待进一步合作。",
        "请假": f"尊敬的领导：\n因【原因】，申请于【起止日期】请假，工作已交接【同事】，望批准。",
        "通知": f"各位同事：\n【通知内容】，请知悉并配合。",
        "求职": f"尊敬的HR：\n您好，我是【姓名】，应聘【岗位】，简要说明匹配度，附件为简历，期待回复。",
    }
    t = tpls.get(scene)
    if t:
        return {"scene": scene, "email": t}
    return {"scene": scene, "email": "（自定义）", "error": "可用: " + "、".join(tpls)}


def work_handover(project: str, tasks: Optional[List[str]] = None,
                  contact: str = "", notes: str = "") -> str:
    """工作交接。"""
    lines = [f"# 工作交接：{project}", "", "## 待办/任务", ""]
    for i, t in enumerate(tasks or ["（任务1，注明进度）"], 1):
        lines.append(f"{i}. {t}")
    lines += ["", f"## 对接人：{contact or '（姓名/联系方式）'}", "",
              "## 备注", "", notes or "（账号/文档/注意事项）"]
    return "\n".join(lines)


def leave_note(leave_type: str, days: float, reason: str = "", date: str = "") -> str:
    """请假条。"""
    return (f"请假条\n\n"
            f"请假类型：{leave_type}\n请假天数：{days} 天\n请假事由：{reason or '（事由）'}\n"
            f"请假时间：{date or '（起止日期）'}\n\n申请人：____\n日期：____")


def okr_template(goal: str, key_results: Optional[List[str]] = None) -> str:
    """OKR 模板。"""
    lines = [f"# O：{goal}", "", "## KR", ""]
    for i, kr in enumerate(key_results or ["（KR1：可量化结果）", "（KR2）", "（KR3）"], 1):
        lines.append(f"- KR{i}: {kr}")
    return "\n".join(lines)
