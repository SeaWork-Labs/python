"""
创业辅助模块：商业计划书、SWOT、市场规模估算、竞品分析、财务预测、点子评估、MVP、路演大纲。
开源能力复用：SQLite、matplotlib（可扩展）。
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional


def business_plan(idea: str = "", product: str = "", target_market: str = "",
                  revenue_model: str = "") -> Dict[str, Any]:
    """商业计划书（BP）框架。"""
    return {
        "idea": idea or "（项目一句话概述）",
        "sections": [
            {"section": "一、项目概述", "content": "痛点、解决方案、一句话定位"},
            {"section": "二、市场分析", "content": "市场规模、目标人群、趋势"},
            {"section": "三、产品与服务", "content": product or "产品形态、核心功能、差异化"},
            {"section": "四、商业模式", "content": revenue_model or "收入来源、定价、获客方式"},
            {"section": "五、竞争分析", "content": "主要竞品、自身优势、壁垒"},
            {"section": "六、运营与团队", "content": "里程碑、团队分工、所需资源"},
            {"section": "七、财务预测", "content": "启动成本、收入预测、盈亏平衡"},
            {"section": "八、风险与对策", "content": "主要风险与应对"},
        ],
    }


def swot_analysis(strengths: Optional[List[str]] = None,
                  weaknesses: Optional[List[str]] = None,
                  opportunities: Optional[List[str]] = None,
                  threats: Optional[List[str]] = None) -> Dict[str, Any]:
    """SWOT 分析（可传已有项，否则给引导）。"""
    return {
        "S_优势": strengths or ["（填写：技术/资源/团队/先发等）"],
        "W_劣势": weaknesses or ["（填写：短板/缺资源/经验等）"],
        "O_机会": opportunities or ["（填写：市场/政策/趋势/空档）"],
        "T_威胁": threats or ["（填写：竞争/成本/政策/替代）"],
        "strategy": "SO(用优势抓机会)·WO(补短板抓机会)·ST(用优势避威胁)·WT(减短板避威胁)",
    }


def market_size_estimate(target_population: int, penetration_rate: float,
                         avg_price: float, purchase_freq: float = 1) -> Dict[str, Any]:
    """市场规模估算：总市场×渗透率×客单价×复购。"""
    t_pop = target_population or 0
    tam = t_pop * avg_price * purchase_freq
    sam = tam * (penetration_rate / 100.0)
    return {
        "target_population": t_pop,
        "penetration_rate": penetration_rate,
        "avg_price": avg_price, "purchase_freq": purchase_freq,
        "TAM_总市场": round(tam, 2),
        "SAM_可服务市场": round(sam, 2),
        "note": "估算口径：TAM=人群×客单价×复购；SAM=TAM×渗透率。",
    }


def competitor_matrix(competitors: List[str], dimensions: List[str],
                      scores: Optional[Dict[str, Dict[str, int]]] = None) -> Dict[str, Any]:
    """竞品分析矩阵。scores: {竞品: {维度: 1-5}}。"""
    dims = dimensions or ["产品", "价格", "渠道", "服务", "品牌"]
    matrix = []
    for c in competitors:
        row = {"竞品": c}
        if scores and c in scores:
            for d in dims:
                row[d] = scores[c].get(d, 0)
        else:
            for d in dims:
                row[d] = "（评分1-5）"
        matrix.append(row)
    return {"dimensions": dims, "matrix": matrix,
            "advice": "对照评分找出自己的差异化维度（做 1-2 个明显强项）。"}


def financial_forecast(startup_cost: float = 0, monthly_fixed: float = 0,
                        unit_price: float = 0, unit_cost: float = 0) -> Dict[str, Any]:
    """创业财务预测：启动成本、月固定成本、单件毛利、盈亏平衡销量。"""
    unit_margin = unit_price - unit_cost
    if unit_margin <= 0:
        break_even = None
    else:
        break_even = monthly_fixed / unit_margin if monthly_fixed else 0
    return {
        "startup_cost": round(startup_cost, 2),
        "monthly_fixed": round(monthly_fixed, 2),
        "unit_margin": round(unit_margin, 2),
        "break_even_monthly_units": round(break_even, 2) if break_even is not None else None,
        "note": "盈亏平衡月销量 = 月固定成本 ÷ 单件毛利；未含税费与折旧。",
    }


def startup_idea_score(idea: str,
                       scores: Optional[Dict[str, int]] = None) -> Dict[str, Any]:
    """创业点子评估（满分5分×5维度）。"""
    dims = ["市场大小", "创新性", "可行性", "团队匹配", "变现空间"]
    sc = scores or {}
    rows = {d: sc.get(d, 0) for d in dims}
    total = sum(rows.values())
    avg = round(total / len(dims), 2)
    return {
        "idea": idea, "dimension_scores": rows,
        "total": total, "average": avg,
        "verdict": ("值得推进" if avg >= 4 else "可以尝试" if avg >= 3 else "需谨慎"),
    }


def mvp_plan(idea: str, assumptions: Optional[List[str]] = None,
             core_feature: str = "") -> Dict[str, Any]:
    """MVP 最小可行产品规划。"""
    return {
        "idea": idea,
        "assumptions": assumptions or ["（列出最关键的假设，先验证）"],
        "mvp_scope": {
            "core_feature": core_feature or "（只做解决核心痛点的最小功能）",
            "excluded": "（明确砍掉：次要功能、过度打磨）",
            "validation": "（用什么指标判断假设成立）",
        },
        "iteration": "做最小版本→真实用户反馈→快速迭代，避免一次做全。",
    }


def pitch_outline(company: str, product: str, market: str, traction: str = "") -> str:
    """路演 / BP 演讲大纲（Markdown）。"""
    return (f"# 路演大纲：{company}\n\n"
            f"1. 一句话：{product or '（你是谁/做什么）'}\n"
            f"2. 痛点与需求：{market or '（问题有多大）'}\n"
            f"3. 解决方案：你的产品如何解决\n"
            f"4. 市场机会：市场规模与目标客户\n"
            f"5. 商业模式：怎么赚钱\n"
            f"6. 竞争与壁垒：为什么是你\n"
            f"7. 进展与数据：{traction or '（已有成果/数据）'}\n"
            f"8. 团队与需求：团队 + 本轮要什么\n"
            f"9. 结尾：呼吁行动 / 金句")
