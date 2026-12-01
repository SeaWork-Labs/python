"""
职业发展模块：
- 找工作：简历生成、求职信、面试题库、求职行动计划、面试复盘
- 兼职接单：技能→副业方向、报价单(Word)、接单交付清单
- 学历提升：分阶段学习计划、考证路径、升学路线（均为正规渠道，不涉及代办/包过）
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional

# ---------- 找工作 ----------

def make_resume(name: str, title: str = "", phone: str = "", email: str = "",
                education: Optional[List[Dict]] = None, skills: Optional[List[str]] = None,
                experience: Optional[List[Dict]] = None, projects: Optional[List[Dict]] = None,
                self_intro: str = "", out_path: str = "resume.md") -> Dict[str, Any]:
    """生成简历（Markdown；out_path 以 .docx 结尾时转 Word）。"""
    lines = [f"# {name}", ""]
    if title:
        lines.append(f"**{title}**")
    info = [x for x in (phone, email) if x]
    if info:
        lines.append(" | ".join(info))
        lines.append("")
    if self_intro:
        lines.append("## 个人简介")
        lines.append(self_intro)
        lines.append("")
    if education:
        lines.append("## 教育经历")
        lines.append("")
        for e in education:
            lines.append(f"- **{e.get('school','')}** · {e.get('major','')} · "
                         f"{e.get('degree','')}（{e.get('years','')}）")
        lines.append("")
    if skills:
        lines.append("## 技能")
        lines.append("")
        lines.append("、".join(skills))
        lines.append("")
    if experience:
        lines.append("## 工作经历")
        lines.append("")
        for ex in experience:
            lines.append(f"- **{ex.get('position','')}** @ {ex.get('company','')}（{ex.get('years','')}）")
            if ex.get("desc"):
                lines.append(f"  {ex['desc']}")
        lines.append("")
    if projects:
        lines.append("## 项目经历")
        lines.append("")
        for p in projects:
            lines.append(f"- **{p.get('name','')}**：{p.get('desc','')}（{p.get('stack','')}）")
        lines.append("")
    md = "\n".join(lines)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(md)
    if out_path.lower().endswith(".docx"):
        from .office import docx_from_markdown
        docx_from_markdown(md, out_path)
    return {"ok": True, "path": out_path}


RESUME_TEMPLATES: Dict[str, List[str]] = {
    "应届生": ["基本信息", "教育经历", "校园经历/实习", "技能证书", "自我评价"],
    "技术岗": ["基本信息", "专业技能", "项目经历", "工作经历", "教育经历"],
    "运营/市场": ["基本信息", "核心能力", "工作/项目经历", "数据成果", "自我评价"],
    "销售": ["基本信息", "业绩数据", "工作经历", "客户资源", "自我评价"],
    "通用": ["基本信息", "个人简介", "技能", "经历", "教育"],
}


def resume_for(job_type: str) -> Dict[str, Any]:
    """返回某岗位类型的简历结构模板。"""
    tpl = RESUME_TEMPLATES.get(job_type)
    if tpl:
        return {"job_type": job_type, "sections": tpl}
    return {"job_type": job_type, "sections": RESUME_TEMPLATES["通用"],
            "matched": list(RESUME_TEMPLATES)}


INTERVIEW_SPECIFIC: Dict[str, List[str]] = {
    "技术": ["讲一个你最有成就感的项目，难点是什么", "线上出现故障你怎么排查",
             "你怎么做代码 review / 保证代码质量", "讲讲你解决过的一个线上事故"],
    "产品": ["讲一个你负责的产品迭代", "如何确定需求优先级", "需求冲突怎么处理", "怎么衡量产品效果"],
    "运营": ["讲一个你做过成功的活动/内容", "怎么分析用户增长数据", "如何提升留存", "一次失败案例及复盘"],
    "销售": ["你过去最好的业绩是多少", "如何开发新客户", "被客户拒绝怎么办", "如何维护老客户"],
}


def interview_questions(job_type: str = "通用") -> Dict[str, Any]:
    """面试问题清单（通用 + 按岗位）。"""
    common = ["请做一下自我介绍（1分钟）", "你的核心优势是什么？",
              "为什么想来我们公司/这个岗位？", "你的职业规划是什么？",
              "你最大的缺点是什么？", "你还有什么想问我们的？"]
    specific = INTERVIEW_SPECIFIC.get(job_type, [])
    return {"job_type": job_type, "common": common, "specific": specific}


def job_search_plan(target_job: str, channels: Optional[List[str]] = None,
                    weeks: int = 4, goal: str = "") -> Dict[str, Any]:
    """生成求职周行动计划。"""
    ch = channels or ["招聘网站", "内推", "招聘会", "社交平台"]
    steps = []
    tasks = {
        1: f"完善简历与作品集，明确目标：{target_job}；列出 3 家目标公司",
        2: f"通过 {ch[0]} 投递 20-30 家，建立投递台账",
        3: "准备面试：通用题 + 岗位题，模拟面试 2 次",
        4: "复盘面试，优化投递与话术，谈薪与 offer 比较",
    }
    for w in range(1, weeks + 1):
        steps.append({"week": w, "task": tasks.get(w, "持续投递与复盘，扩展目标公司")})
    return {"target_job": target_job, "channels": ch, "weeks": weeks,
            "goal": goal, "plan": steps}


def make_cover_letter(company: str, position: str, name: str,
                      highlights: Optional[List[str]] = None) -> str:
    """生成求职信。"""
    h = "\n".join(f"- {x}" for x in (highlights or ["相关经验", "与岗位匹配的能力"]))
    return (f"尊敬的{company}HR：\n\n"
            f"您好！我是{name}，应聘贵司{position}岗位。\n"
            f"我具备以下与岗位匹配的点：\n{h}\n\n"
            f"期待有机会进一步面谈。感谢您的时间！\n\n"
            f"此致\n敬礼\n{name}")


def interview_review_template() -> str:
    """面试复盘模板。"""
    return ("# 面试复盘\n"
            "- 公司/岗位：\n- 日期：\n- 面试官关注点：\n\n"
            "## 表现好的\n\n## 回答不好的\n\n## 下次改进（话术/知识点）\n\n## 结果与跟进")


# ---------- 兼职接单 ----------

SKILL_GIG_MAP: Dict[str, List[str]] = {
    "写作/文案": ["公众号代写", "小红书笔记", "短视频口播稿", "广告文案"],
    "设计": ["海报", "PPT 美化", "logo", "电商详情页"],
    "编程": ["爬虫/脚本", "网站/小程序开发", "数据处理", "自动化"],
    "视频/剪辑": ["短视频剪辑", "视频字幕", "卡点混剪"],
    "翻译": ["中英互译", "文档本地化"],
    "教育/家教": ["学科辅导", "作业答疑", "考试培训"],
    "运营/营销": ["账号代运营", "社群运营", "活动策划"],
    "摄影/修图": ["人像修图", "电商图", "照片精修"],
}


def side_income_plan(skills: Optional[List[str]] = None,
                     hours_per_week: int = 10, goal: str = "") -> Dict[str, Any]:
    """技能 → 副业方向映射 + 投入建议。"""
    sk = skills or list(SKILL_GIG_MAP)
    matched: Dict[str, List[str]] = {}
    for s in sk:
        hit = None
        for k in SKILL_GIG_MAP:
            if s in k or k in s:
                hit = k
                break
        if hit:
            matched.setdefault(hit, []).extend(SKILL_GIG_MAP[hit])
    if not matched:
        matched["通用"] = ["信息整理", "问卷调查", "文档处理", "资料代找"]
    return {"skills": sk, "hours_per_week": hours_per_week, "goal": goal,
            "gig_directions": matched,
            "advice": "先低价接 2-3 单验证交付，再逐步提价；每单沉淀案例与作品集"}


def make_quote_sheet(client: str, service: str, price: float,
                     items: Optional[List[Dict]] = None,
                     out_path: str = "quote.docx") -> Dict[str, Any]:
    """生成报价单（Word）。items: [{name, qty, unit_price}]。"""
    from .office import write_docx_table, write_docx
    total = price
    rows = []
    for it in (items or []):
        qty = it.get("qty", 1)
        up = it.get("unit_price", 0)
        rows.append([it.get("name", ""), qty, up, round(qty * up, 2)])
        total += qty * up
    if rows:
        write_docx_table(f"报价单 - {service}",
                         ["项目", "数量", "单价", "小计"], rows, out_path)
    else:
        write_docx(f"报价单 - {service}",
                   [f"客户：{client}", f"服务：{service}", f"金额：{price}元"], out_path)
    return {"ok": True, "client": client, "service": service,
            "total": round(total, 2), "path": out_path}


def gig_checklist(service: str, deliverables: Optional[List[str]] = None) -> str:
    """接单交付清单（需求确认 + 交付 + 验收）。"""
    dl = deliverables or ["初稿/样稿", "成品文件", "可编辑源文件"]
    lines = [
        f"# 接单交付清单：{service}", "",
        "## 需求确认",
        "- 交付形式：\n- 周期：\n- 修改次数：\n- 金额与付款节点：", "",
        "## 交付物",
        *[f"- [ ] {x}" for x in dl], "",
        "## 验收",
        "- 是否达到预期：\n- 修改意见：",
    ]
    return "\n".join(lines)


# ---------- 学历提升（正规渠道） ----------

def study_plan(target: str, exam_date: str = "", weeks: int = 8,
               daily_hours: int = 2,
               subjects: Optional[List[str]] = None) -> Dict[str, Any]:
    """分阶段备考学习计划。"""
    subjects = subjects or ["专业课", "公共课"]
    phases = [
        {"phase": "基础（前 40%）", "task": f"通读教材、打牢基础：{'、'.join(subjects)}"},
        {"phase": "强化（40%-75%）", "task": "刷题 + 错题整理，攻克重难点"},
        {"phase": "冲刺（最后 25%）", "task": "真题模拟、背诵要点、查漏补缺"},
    ]
    return {"target": target, "exam_date": exam_date or "待定", "weeks": weeks,
            "daily_hours": daily_hours,
            "total_hours": weeks * daily_hours * 7,
            "subjects": subjects, "phases": phases}


CERTIFICATES: Dict[str, List[Dict[str, str]]] = {
    "学历提升": [
        {"name": "成人高考(成考)", "desc": "专科→本科，需入学考试，学制 2.5-3 年"},
        {"name": "自学考试(自考)", "desc": "免试入学，科目制，时间灵活"},
        {"name": "国家开放大学", "desc": "免试入学，线上学习为主"},
    ],
    "考研": [
        {"name": "全国硕士研究生招生考试", "desc": "本科/同等学力可报，分初试和复试"},
    ],
    "职业资格": [
        {"name": "教师资格证", "desc": "分学段，笔试 + 面试"},
        {"name": "注册会计师(CPA)", "desc": "会计领域高含金量"},
        {"name": "法律职业资格", "desc": "法学相关从业门槛"},
        {"name": "一级建造师", "desc": "工程领域"},
        {"name": "执业药师", "desc": "医药领域"},
    ],
}


def certificate_plan(goal: str = "学历提升") -> Dict[str, Any]:
    """考证/学历提升路径。"""
    certs = CERTIFICATES.get(goal, CERTIFICATES["学历提升"])
    return {"goal": goal, "path": certs,
            "note": "请走正规教育考试渠道，勿信'包过/代办学历'"}


def exam_roadmap(current_degree: str, target: str) -> str:
    """升学路线图（基于当前学历）。"""
    degree = current_degree
    if "大专" in degree or "专科" in degree:
        path = ["专科 → 本科：专升本 / 自考 / 成考（2.5-3 年）",
                "本科 → 研究生：考研"]
    elif "本科" in degree or "学士" in degree:
        path = ["本科 → 研究生：考研（初试 + 复试）",
                "也可直接考取职业资格（CPA / 法考 / 教资等）"]
    elif "硕士" in degree or "研究生" in degree:
        path = ["硕士 → 博士（申请-考核制）", "或考取高级职业资格"]
    else:
        path = ["建议先通过 自考 / 成考 / 国开 取得专科学历，再规划本科",
                "或直接评估是否满足目标考试的报考条件"]
    return "\n".join([f"# 学历提升路径：{current_degree} → {target}",
                      *path, "",
                      "注意：请走正规教育考试渠道，切勿轻信'包过''代办学历'等承诺。"])
