"""
文旅文创模块：旅游攻略、景点线路规划、文创产品策划、文旅文案、非遗/文遗介绍框架、展馆观展攻略、地方特色梳理。
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional


def travel_guide(city: str, days: int = 3, budget: float = 0,
                 interests: str = "") -> str:
    """旅游攻略。"""
    return (f"# {city} 旅游攻略（{days} 天 · 预算约 {budget or '待定'} 元）\n\n"
            f"兴趣偏好：{interests or '（自然/人文/美食/亲子等）'}\n\n"
            "## 行程概览\n（Day1-Day3 每日安排）\n\n## 景点\n（必去/可选，含开放时间与门票）\n\n"
            "## 美食\n（当地必尝）\n\n## 住宿交通\n（位置建议/接驳）\n\n## 贴士\n（预约/天气/避坑）")


def itinerary_route(spots: Optional[List[str]] = None, days: int = 3) -> Dict[str, Any]:
    """景点线路规划（优化串线建议）。"""
    spots = spots or ["（景点1）", "（景点2）", "（景点3）", "（景点4）"]
    per_day = max(1, (len(spots) + days - 1) // days)
    days_map = {}
    for d in range(1, days + 1):
        seg = spots[(d - 1) * per_day: d * per_day]
        days_map[f"Day{d}"] = seg or ["（自由安排）"]
    return {"days": days, "itinerary": days_map,
            "tip": "同一区域景点合并一天，减少折返；注意各点开放时间与交通时长。"}


def cultural_product_plan(theme: str, types: Optional[List[str]] = None) -> Dict[str, Any]:
    """文创产品策划。"""
    return {"theme": theme,
            "product_types": types or ["书签", "明信片", "帆布袋", "手账本", "盲盒", "文具"],
            "design_notes": "提取主题文化元素，融入实用功能；定位/目标人群/定价/渠道待填。",
            "steps": ["元素提取", "设计打样", "小批量试销", "量产投放"]}


def tourism_copy(city: str, scene: str = "") -> str:
    """文旅文案模板。"""
    return (f"在{city}，{scene or '每一处风景'}都藏着故事。\n"
            f"趁风和日丽，来{scene or '这里'}走一走，把时光留在镜头里。\n"
            f"#旅行# {city} #打卡")


def heritage_intro(heritage: str) -> str:
    """非遗/文遗介绍框架。"""
    return (f"# {heritage}\n\n"
            f"## 简介\n（定义/所在地/级别）\n\n"
            f"## 历史渊源\n（起源/发展）\n\n"
            f"## 主要特色\n（技艺/形态/价值）\n\n"
            f"## 传承现状\n（代表性传承人/保护情况）\n\n"
            f"## 保护与体验\n（如何参观/体验）")


def museum_guide(theme: str, hours: float = 3) -> str:
    """展馆观展攻略。"""
    return (f"# {theme} 观展攻略（建议 {hours} 小时）\n\n"
            "## 行前\n（预约/开放时间/讲解安排）\n\n"
            "## 动线\n（按楼层/专题推荐顺序）\n\n"
            "## 重点展品\n（必看清单）\n\n## 贴士\n（拍照/文创/餐饮）")


def local_characteristics(region: str) -> Dict[str, Any]:
    """地方特色梳理框架（自然/人文/美食/手工艺/节庆）。"""
    return {"region": region,
            "dimensions": {"自然": "（山川/气候/物产）", "人文": "（历史/名人/民俗）",
                           "美食": "（特色菜/小吃）", "手工艺": "（非遗/特产）",
                           "节庆": "（庙会/节日/活动）"},
            "tip": f"围绕「{region}」填充各维度，用于文旅策划与对外宣传。"}
