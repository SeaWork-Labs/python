"""
跨境电商运营模块：选品评估、Listing 文案、关键词、类目建议、多平台对比、广告预算分配、上架计划。
边界：延续合规口径，仅做运营辅助。
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional


def product_selection_score(product: str, scores: Optional[Dict[str, int]] = None) -> Dict[str, Any]:
    """选品评估（满分5分）。维度：市场需求/竞争/利润率/合规/物流。"""
    dims = ["市场需求", "竞争程度", "利润率", "合规风险", "物流可行性"]
    sc = scores or {}
    rows = {d: sc.get(d, 0) for d in dims}
    avg = round(sum(rows.values()) / len(dims), 2) if rows else 0
    return {"product": product, "dimension_scores": rows, "average": avg,
            "verdict": ("推荐做" if avg >= 4 else "可尝试" if avg >= 3 else "谨慎"),
            "tip": "需求大+竞争小+利润高+合规低风险+物流可行 为优选组合。"}


def listing_writer(product: str, features: Optional[List[str]] = None,
                   keywords: Optional[List[str]] = None, audience: str = "") -> str:
    """生成英文 Listing 文案。"""
    lines = [f"# {product}", ""]
    lines += [f"- {f}" for f in features or ["Feature:（核心卖点）"]]
    lines += ["", "## Description", "",
              f"Perfect for {audience or 'target customers'}. "
              f"{product} offers the best value with exceptional quality. "
              f"Key features: {'; '.join(features or ['...'])}.", "",
              "## Bullet Points", ""]
    for i, f in enumerate((features or ["Feature 1", "Feature 2", "Feature 3"])[:5], 1):
        lines.append(f"{i}. {f}")
    if keywords:
        lines += ["", "## Keywords", "", ", ".join(keywords)]
    return "\n".join(lines)


def listing_keywords(seed: str) -> Dict[str, Any]:
    """关键词扩展建议。"""
    return {"seed": seed,
            "suggested": [f"{seed} {w}" for w in ["best", "for", "wholesale", "gift", "outdoor"]],
            "tip": "用目标市场语言的关键词工具扩展，参考搜索量/竞争度取舍。"}


def category_advice(product: str) -> Dict[str, Any]:
    """类目建议（给出判断思路）。"""
    return {"product": product,
            "advice": "按产品功能/适用人群/规格进入平台类目树；核对类目佣金率、受限类目与认证要求。",
            "check": ["是否有受限/禁售", "是否需认证(CE/FCC/FDA等)", "佣金率对比同类目"]}


def multi_platform_compare(product: str, prices: Optional[Dict[str, float]] = None) -> Dict[str, Any]:
    """多平台对比（价格与费率）。"""
    return {"product": product,
            "platforms": prices or {"Amazon": 0, "eBay": 0, "Shopee": 0, "TikTokShop": 0},
            "tip": "结合各平台佣金、物流、流量与目标市场选择主平台。"}


def ad_budget(total_budget: float, distribution: Optional[Dict[str, float]] = None) -> Dict[str, Any]:
    """广告预算分配。默认 新品50/引流30/转化20。"""
    d = distribution or {"新品拉新": 50, "引流": 30, "转化": 20}
    return {"total_budget": round(total_budget, 2),
            "allocation": {k: round(total_budget * v / 100.0, 2) for k, v in d.items()},
            "tip": "小预算先小规模测品，看数据再放大。"}


def launch_plan(product: str, steps: Optional[List[str]] = None) -> Dict[str, Any]:
    """上架计划。"""
    return {"product": product,
            "steps": steps or ["市场/竞品调研", "选品与定价", "Listing与图片", "备货与物流",
                               "上架与广告", "运营复盘与迭代"],
            "timeline": "（按实际情况填起止）"}
