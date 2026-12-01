"""
国际留学模块：留学规划、院校对比、申请材料清单、个人陈述(PS)提纲、申请时间线、费用预算、签证材料、奖学金提示。
边界：仅做正规申请规划，不代办假材料、不承诺录取。
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional


def abroad_plan(degree: str = "硕士", field: str = "", country: str = "") -> Dict[str, Any]:
    """留学规划。"""
    return {"degree": degree, "field": field or "（专业方向）",
            "country": country or "（目标国家/地区）",
            "stages": [
                {"stage": "定位", "task": "明确专业方向、目标国家与院校层次"},
                {"stage": "考试", "task": "语言(雅思/托福等)与标化(GRE/GMAT等)备考"},
                {"stage": "材料", "task": "成绩单/推荐信/PS/CV/作品集(如需)"},
                {"stage": "申请", "task": "网申/递交/文书打磨/面试(如需)"},
                {"stage": "录取与签证", "task": "选校、办签证、行前准备"},
            ],
            "note": "以目标院校官网要求为准；材料必须真实。"}


def school_compare(schools: Optional[List[str]] = None) -> Dict[str, Any]:
    """院校对比框架。"""
    dims = ["排名", "专业实力", "学费/奖学金", "录取难度", "就业/区位", "语言/费用"]
    rows = [{"school": s, **{d: "（待填）" for d in dims}} for s in (schools or ["（院校1）", "（院校2）"])]
    return {"dimensions": dims, "matrix": rows,
            "tip": "不要只看综合排名，结合专业、预算与职业目标综合权衡。"}


def application_checklist(degree: str = "硕士") -> Dict[str, Any]:
    """申请材料清单。"""
    base = ["成绩单(中英)", "在读/毕业证明", "语言成绩", "推荐信(2-3封)",
            "个人陈述PS", "简历CV", "护照复印件", "资金证明"]
    if degree in ("博士", "PhD", "research"):
        base += ["研究计划(RP)", "套磁/联系导师"]
    if degree in ("艺术", "设计", "art"):
        base += ["作品集"]
    return {"degree": degree, "checklist": base,
            "note": "以各院校官网的「材料清单」为准，确保完整与真实。"}


def ps_outline(field: str, motivation: str = "", experience: str = "",
               goal: str = "") -> Dict[str, Any]:
    """个人陈述(PS)提纲。"""
    return {"field": field,
            "sections": [
                {"part": "开头", "content": "一句话点明申请动机与兴趣缘起"},
                {"part": "经历", "content": experience or "（与专业相关的学术/实践经历，量化成果）"},
                {"part": "匹配", "content": "为何选该校/该项目（课程/导师/资源）"},
                {"part": "未来", "content": goal or "（学习计划与职业目标）"},
                {"part": "结尾", "content": "收束并表达诚意"},
            ],
            "motivation": motivation or "（真实动机）",
            "advice": "真诚具体、讲清'为什么是你'；避免模板化与虚构。"}


def application_timeline(target_season: str = "2027秋") -> Dict[str, Any]:
    """申请时间线。"""
    return {"target": target_season,
            "timeline": [
                {"stage": "提前12个月", "task": "定位+备考语言/标化"},
                {"stage": "提前8个月", "task": "准备成绩单/推荐人，启动文书"},
                {"stage": "提前6个月", "task": "文书定稿，网申开通后递交"},
                {"stage": "提前3个月", "task": "面试/补充材料，等结果"},
                {"stage": "录取后", "task": "选校、签证、住宿、机票"},
            ],
            "note": "各校截止日期不同，以官网为准，务必早做准备。"}


def cost_budget(tuition: float, living: float, years: int = 1) -> Dict[str, Any]:
    """费用预算（学费+生活费×年）。"""
    total = (tuition + living) * years
    return {"tuition_per_year": round(tuition, 2), "living_per_year": round(living, 2),
            "years": years, "total_estimate": round(total, 2),
            "tip": "不含机票/保险/杂费；考虑汇率与通胀，以院校官方数据为准。"}


def visa_materials(country: str = "") -> Dict[str, Any]:
    """签证材料清单（通用框架）。"""
    return {"country": country or "（目标国家）",
            "common": ["有效护照", "录取通知书(I-20/CAS等)", "资金证明", "在读/毕业材料",
                       "语言成绩", "签证申请表与照片", "预约面签(如需)"],
            "note": "各国签证要求不同，以该国使领馆/移民局官网为准，材料务必真实。"}


def scholarship_hint(region: str = "") -> Dict[str, Any]:
    """奖学金方向提示。"""
    return {"region": region or "（目标地区）",
            "hints": ["院校奖学金：申请时一并申请", "政府/机构奖学金：留意官方项目",
                      "助教/助研：适合研究生", "企业/校友奖学金：留意开放时间"],
            "note": "以各奖学金官方申请要求为准，注意截止与资格。"}
