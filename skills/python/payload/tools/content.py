"""
内容创作模块：多平台文案模板库、行业文案模板、标题生成、SEO 关键词、
以及给 WorkBuddy LLM 的创作提示词组装。
说明：本模块提供结构与模板，最终文案质量由 WorkBuddy 的 LLM 完成。
"""
from __future__ import annotations

from typing import Any, Dict, List

COPYWRITING: Dict[str, Dict[str, List[str]]] = {
    "公众号推文": {
        "开头": ["今天想和你聊聊「{topic}」。",
                 "关于「{topic}」，很多人忽略了这几点。",
                 "我发现最近「{topic}」的话题又热了，值得说透。"],
        "正文": ["先讲一个真实的故事：{story}",
                 "下面直接上干货，分 {n} 点说清楚：{points}",
                 "结合数据来看：{data}"],
        "结尾": ["如果对你有用，点个「在看」支持一下。",
                 "欢迎在评论区聊聊你的看法。",
                 "关注我，持续输出「{topic}」干货。"],
    },
    "小红书笔记": {
        "标题": ["{topic}｜新手必看，超全整理", "{topic}这样做，直接省下一半时间",
                 "别再踩坑了！{topic}保姆级教程"],
        "正文": ["姐妹们，{topic}真的被我盘明白了👇",
                 "1. {point1}\n2. {point2}\n3. {point3}",
                 "收藏起来，需要的时候随时翻！"],
        "标签": ["# {topic}", "# 干货分享", "# 新手必看", "# 经验总结"],
    },
    "朋友圈": {
        "文案": ["今天get到「{topic}」的新姿势，分享给你。",
                 "关于「{topic}」的小总结，第{n}条最有用。",
                 "忙里偷闲研究了下「{topic}」，收益不小。"],
    },
    "短视频口播": {
        "开场": ["3秒抓住注意力：'你还在为「{topic}」发愁吗？'",
                 "'今天这条视频，解决你「{topic}」的所有疑问。'"],
        "主体": ["先抛结论：{conclusion}",
                 "接着讲 3 个关键点：{points}",
                 "最后给一个可执行的行动：{action}"],
        "结尾": ["关注我，下期继续聊「{topic}」。",
                 "评论区告诉我你的问题，我一条条回。"],
    },
    "电商卖点": {
        "标题": ["【{topic}】{benefit}，入手不亏",
                 "{topic}｜{feature}，用过都说好"],
        "卖点": ["核心卖点：{feature}",
                 "解决痛点：{pain}",
                 "数据背书：{data}",
                 "限时福利：{promo}"],
    },
    "广告语": ["{topic}，{benefit}。", "选{topic}，就是选{benefit}。",
              "不止于{topic}，更在于{benefit}。"],
}

INDUSTRY: Dict[str, List[str]] = {
    "餐饮": ["招牌菜描述、开业/节日活动文案、外卖平台标题、口碑点评回复"],
    "教育": ["课程介绍、招生海报文案、家长沟通话术、学员案例"],
    "美妆": ["产品种草笔记、成分卖点文案、上妆教程脚本、直播口播"],
    "电商": ["商品标题优化、详情页卖点、促销活动文案、好评回复"],
    "房产": ["楼盘卖点、看房邀约、房源描述、成交案例"],
    "旅游": ["行程亮点、攻略笔记、景点种草、社群活动"],
    "健身": ["课程介绍、会员案例、打卡激励文案、教练IP人设"],
    "法律": ["普法短文、律所简介、咨询话术、案例科普"],
    "金融": ["产品说明、风险提示话术、投教短文、活动文案"],
    "健康": ["养生科普、产品/课程介绍、避坑指南、用户案例"],
}


def copywriting_template(platform: str) -> Dict[str, Any]:
    """返回某平台的文案模板库。"""
    if platform in COPYWRITING:
        return {"platform": platform, "templates": COPYWRITING[platform]}
    hits = [k for k in COPYWRITING if platform in k]
    if hits:
        return {"platform": hits[0], "templates": COPYWRITING[hits[0]], "matched": hits}
    return {"platform": platform, "error": "未找到模板，可用: " + "、".join(COPYWRITING)}


def make_copywriting(platform: str, topic: str,
                     context: Dict[str, str] = None) -> Dict[str, Any]:
    """按模板把主题/要点填入，返回结构化草稿骨架（供 LLM 润色）。"""
    tpl = copywriting_template(platform)
    if "error" in tpl:
        return tpl
    ctx = context or {}
    rendered = {}
    for slot, lines in tpl["templates"].items():
        out = []
        for line in lines:
            try:
                out.append(line.format(topic=topic, **ctx))
            except (KeyError, IndexError):
                out.append(line)
        rendered[slot] = out
    return {"platform": platform, "topic": topic, "draft": rendered}


def industry_template(industry: str) -> Dict[str, Any]:
    if industry in INDUSTRY:
        return {"industry": industry, "scenarios": INDUSTRY[industry]}
    hits = [k for k in INDUSTRY if industry in k]
    return {"industry": industry,
            "scenarios": INDUSTRY[hits[0]] if hits else [],
            "error": "未找到行业，可用: " + "、".join(INDUSTRY) if not hits else ""}


def title_generator(topic: str, style: str = "attract") -> List[str]:
    """按风格生成标题候选。style: attract/plain/urgent/howto/question。"""
    patterns = {
        "attract": [f"关于{topic}，这篇讲透了", f"{topic}，看完你就明白了",
                    f"大多数人不知道的{topic}真相"],
        "plain": [f"{topic}入门指南", f"{topic}详解", f"{topic}一图看懂"],
        "urgent": [f"再不看就晚了：{topic}", f"赶紧收藏：{topic}", f"今天必须知道：{topic}"],
        "howto": [f"手把手教你{topic}", f"{topic}保姆级教程", f"3步搞定{topic}"],
        "question": [f"为什么{topic}这么难？", f"{topic}到底怎么做？",
                     f"关于{topic}，你有这些疑问吗？"],
    }
    return patterns.get(style, patterns["attract"])


def seo_keywords(text: str, top_k: int = 10) -> List[str]:
    """基于词频推荐内容关键词。"""
    from .analysis import extract_keywords
    return extract_keywords(text, top_k)


def llm_prompt(platform: str, topic: str, goal: str = "",
               audience: str = "", tone: str = "通俗易懂",
               extra: str = "") -> str:
    """组装一条给 LLM 的创作提示词，让 WorkBuddy 直接生成完整文案。"""
    lines = [
        f"请为「{platform}」创作一篇关于「{topic}」的内容。",
        f"目标：{goal or '提升阅读与转化'}；目标读者：{audience or '大众'}；语气：{tone}。",
        "要求：",
        "1. 开头抓人，标题有吸引力；",
        "2. 结构清晰，分点呈现；",
        "3. 结尾有行动引导；",
    ]
    if extra:
        lines.append(f"补充要求：{extra}")
    return "\n".join(lines)
