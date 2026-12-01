"""
成长与发展模块：
- 学校比赛 / 三创赛：备赛规划、比赛要求解读、项目书与答辩要点
- 职称：职称评审准备清单、评审材料模板
- 技能：技能证书规划
- 评语：学生/教师/工作/期末等评语模板生成
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional


# ---------- 学校比赛 / 三创赛 ----------
CONTEST_SCORING = ["创新性（选题与方案的新颖度）", "完成度（作品/数据的真实与完整）",
                   "商业/应用价值（可行性与市场规模）", "展示表达（路演逻辑与台风）",
                   "答辩应答（回答的准确与沉稳）"]


def contest_plan(contest_name: str, deadline: str = "", team_size: int = 4,
                 requirements: str = "", weeks: int = 6) -> Dict[str, Any]:
    """通用备赛规划（v2.9：周级时间线 + 交付物清单 + 评分维度 + 答辩预演）。"""
    weeks = max(2, int(weeks))
    w = max(1, weeks // 4)
    phases = [
        {"phase": f"第 1-{w} 周：选题与组队",
         "task": f"研究赛事通知与评分表，确定赛题方向，组建 {team_size} 人团队",
         "roles": ["队长（统筹+答辩）", "技术/作品", "文档/PPT", "运营/数据"][:max(1, min(4, team_size))],
         "deliverables": ["赛事要求解读笔记", "选题一句话说明", "团队分工表"]},
        {"phase": f"第 {w+1}-{2*w} 周：方案/作品设计",
         "task": f"完成方案设计与初稿：{requirements or '按赛事要求逐条对照'}",
         "deliverables": ["方案初稿/作品原型", "参考数据与素材库", "中期自查清单"]},
        {"phase": f"第 {2*w+1}-{3*w} 周：打磨与模拟",
         "task": "按评分表逐项打磨；至少 2 次模拟路演，录像复盘",
         "deliverables": ["作品终稿", "路演 PPT（10-15 页）", "答辩 Q&A 预演 20 问", "计时排练记录"]},
        {"phase": f"第 {3*w+1}-{weeks} 周：提交与复盘",
         "task": f"按截止 {deadline or '赛事时间'} 提交全部材料，赛后复盘沉淀",
         "deliverables": ["提交材料终检表", "作品说明文档", "复盘纪要"]},
    ]
    return {"contest": contest_name, "deadline": deadline, "team_size": team_size,
            "weeks": weeks, "plan": phases,
            "scoring_dimensions": CONTEST_SCORING,
            "tips": [
                "评分表就是复习大纲：每一项都要有对应材料证明",
                "评委只有几分钟看作品：把最亮的东西放在第一页/第一分钟",
                "数据 > 形容词：能用量化结果说话的地方不用修饰词",
            ]}


def sanchuang_plan(project_idea: str = "", role: str = "",
                   category: str = "") -> Dict[str, Any]:
    """三创赛（全国大学生电子商务'创新、创意及创业'挑战赛）专项规划（v2.9 全结构）。"""
    return {
        "contest": "三创赛（创新·创意·创业）",
        "idea": project_idea or "（填写你的创业项目方向）",
        "role": role or "（队长/技术/运营/财务等）",
        "category": category or "（按当年赛道填写，如：乡村振兴/跨境电商/产教融合等）",
        "stages": [
            {"stage": "组队选题", "task": "3-5 人组队；选题贴合赛道主题，一句话讲清『为谁解决什么问题』",
             "deliverable": "选题表（痛点/方案/人群/竞品）"},
            {"stage": "项目计划书", "task": "按章节写：项目背景→市场分析→产品与服务→商业模式→营销策略→团队→财务预测→风险控制",
             "deliverable": "项目计划书（一般 20-40 页）"},
            {"stage": "作品/数据支撑", "task": "做出原型、小程序、店铺或真实运营数据，评委最认真实数据",
             "deliverable": "原型演示 + 运营数据截图"},
            {"stage": "路演答辩", "task": "PPT 10-15 页、8-10 分钟讲完；预留评委提问",
             "deliverable": "路演 PPT + Q&A 预演记录"},
        ],
        "proposal_outline": ["项目背景与痛点", "市场与竞品分析", "产品与服务", "商业模式与盈利",
                             "营销与运营", "团队介绍", "财务预测", "风险与对策", "社会价值"],
        "scoring_focus": ["创新性（与现有方案差异化）", "创意亮点（让人记住的点）",
                          "创业可行性（真实数据/落地路径）", "团队完整度（能力互补）"],
        "common_failures": [
            "选题大而空，没有具体目标用户",
            "只有 PPT 没有原型或数据",
            "财务预测拍脑袋，没有测算依据",
            "答辩被问竞品差异时答不上",
        ],
        "pitch_structure_8min": [
            "0-1min 痛点与故事开场", "1-3min 方案与演示", "3-5min 市场与商业模式",
            "5-6min 团队与进展", "6-7min 财务与规划", "7-8min 愿景收束",
        ],
        "tips": "评委看重：创新性、创意亮点、创业可行性与真实运营数据。",
    }


def contest_brief(contest: str, category: str = "") -> str:
    """比赛要求解读模板（v2.9 带自检清单）。"""
    return (f"# {contest} 参赛要点\n\n"
            f"类别：{category or '（按赛事填写）'}\n\n"
            "## 要做什么\n（作品/方案形式、提交物：文档？原型？视频？）\n\n"
            "## 评分维度\n" + "\n".join(f"- {d}" for d in CONTEST_SCORING) +
            "\n\n## 时间节点\n- 报名截止：____\n- 初赛提交：____\n- 决赛/路演：____\n\n"
            "## 团队分工\n- 队长（统筹/答辩）：____\n- 技术/作品：____\n- 文档/PPT：____\n- 运营/数据：____\n\n"
            "## 提交材料自检清单\n"
            "- [ ] 报名表与授权书（盖章）\n- [ ] 项目计划书终稿\n"
            "- [ ] 路演 PPT 与演示视频\n- [ ] 原型/数据附件\n"
            "- [ ] 按赛事命名规范检查全部文件名\n\n"
            "## 答辩预演 20 问（示例）\n"
            "1. 与市面竞品的本质区别是什么？\n2. 目标用户为什么现在付费？\n"
            "3. 收入模型怎么算出来的？\n4. 核心技术壁垒在哪？\n"
            "5. 团队凭什么能做成？")


# ---------- 职称 ----------
TITLE_LEVELS = {
    "初级": "助理级（初级）",
    "中级": "中级",
    "副高": "副高级",
    "正高": "正高级",
}


def title_review_plan(profession: str, level: str = "中级") -> Dict[str, Any]:
    """职称评审准备清单。level: 初级/中级/副高/正高。"""
    base = [
        {"item": "学历与工作年限", "desc": "对照评审条件，确认是否满足学历+年限要求"},
        {"item": "业绩材料", "desc": "整理本专业工作业绩、项目成果、获奖"},
        {"item": "论文/著作", "desc": "按级别准备论文或专著（初级一般不需要）"},
        {"item": "继续教育/学时", "desc": "补齐规定学时的继续教育证明"},
        {"item": "申报材料", "desc": "填写申报表、准备证书复印件、单位盖章"},
    ]
    return {"profession": profession, "level": level,
            "level_name": TITLE_LEVELS.get(level, level),
            "checklist": base,
            "note": "具体条件以当地人社部门当年文件为准，务必先查阅最新评审通知。"}


def title_review_template() -> str:
    """职称评审个人总结模板。"""
    return ("# 职称评审个人总结\n\n"
            "- 姓名/单位/申报级别：\n\n"
            "## 一、思想政治与职业道德\n（……）\n\n"
            "## 二、学历与继续教育\n（……）\n\n"
            "## 三、专业技术工作与业绩\n（任现职以来的主要业绩、项目、成果）\n\n"
            "## 四、论文/著作/专利\n（……）\n\n"
            "## 五、获奖情况\n（……）\n\n"
            "本人承诺以上内容真实。\n（签名/日期）")


# ---------- 技能证书 ----------
SKILL_CERTS: Dict[str, List[str]] = {
    "IT/计算机": ["计算机等级考试", "软考（程序员/系统集成）", "华为/思科认证", "云服务认证"],
    "办公/职场": ["Office 办公认证", "项目管理 PMP", "数据分析（如 CDMP）"],
    "语言": ["英语四六级", "雅思/托福", "商务英语 BEC", "翻译资格"],
    "教育": ["教师资格证", "普通话等级", "心理咨询师"],
    "财务/经济": ["初级/中级会计", "注册会计师", "经济师", "金融从业资格"],
    "工程/技术": ["建造师", "注册工程师", "电工等职业技能等级"],
}


def skill_cert_plan(skill_area: str) -> Dict[str, Any]:
    """技能证书规划（按领域给证书清单 + 报考建议）。"""
    certs = SKILL_CERTS.get(skill_area)
    if certs:
        return {"skill_area": skill_area, "certs": certs,
                "advice": "优先考行业认可度高、与你目标岗位直接相关的证书；先官网查报名条件与时间。"}
    return {"skill_area": skill_area, "certs": [],
            "error": "未找到该领域，可用: " + "、".join(SKILL_CERTS)}


# ---------- 评语 ----------
REVIEW_TEMPLATES: Dict[str, List[str]] = {
    "学生评语": [
        "{name}同学本学期{performance}。希望你继续保持{traits}，在{area}上更上一层楼。",
        "{name}同学，这学期你{performance}，老师很欣慰。新的一年，愿你在{area}继续发光。",
    ],
    "教师评语": [
        "{name}老师教学{performance}，深受学生欢迎，{traits}值得大家学习。",
    ],
    "工作绩效": [
        "{name}在{period}期间{performance}，展现出{traits}，成果显著。",
    ],
    "期末总评": [
        "{name}本学期整体表现{performance}，在{area}方面尤其突出，希望下学期更努力。",
    ],
    "班主任评语": [
        "{name}同学，你{performance}，老师都看在眼里。希望今后在{area}继续加油，全面发展。",
    ],
}


def review_templates(kind: str = "学生评语") -> Dict[str, Any]:
    kinds = list(REVIEW_TEMPLATES)
    if kind in REVIEW_TEMPLATES:
        return {"kind": kind, "templates": REVIEW_TEMPLATES[kind]}
    return {"kind": kind, "templates": [], "error": "可用: " + "、".join(kinds)}


def review_writer(kind: str, name: str, performance: str = "",
                  traits: str = "", area: str = "", period: str = "") -> str:
    """按类型生成评语（填入占位后返回第一版）。"""
    if kind not in REVIEW_TEMPLATES:
        return "不支持的评语类型，可用: " + "、".join(REVIEW_TEMPLATES)
    ctx = {"name": name, "performance": performance or "表现良好",
           "traits": traits or "认真努力、积极向上",
           "area": area or "学习/工作", "period": period or "本阶段"}
    tpl = REVIEW_TEMPLATES[kind][0]
    for k, v in ctx.items():
        tpl = tpl.replace("{" + k + "}", v)
    return tpl
