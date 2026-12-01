"""
演讲辅助模块：演讲提纲、演讲稿、字数与时间控制、开场/结尾模板、金句、练习清单、讲稿润色建议。
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional

OPENINGS = {
    "故事": ["“让我从一个小故事说起……”", "“三年前，我曾经……（具体细节）”）"],
    "提问": ["“先问大家一个问题：你是否有过这样的经历……”", "“有多少人曾经……（举手表决）】"],
    "数据": ["“这里有一个数字，可能让你惊讶……”", "“根据最新统计，……（震撼数字）”"],
    "金句": ["“有人说过：……（名句），而今天我想聊聊它背后的真相。”"],
    "痛点": ["“在座的各位，是不是都遇到过……（痛点）？”"],
}

CLOSINGS = {
    "总结": ["“最后，总结三点：……，……，……”", "“回到开头那句话，现在我们有答案了。”"],
    "号召": ["“现在，轮到你了。从今天起，去做……吧。”", "“让我们一起……，迈出第一步。”"],
    "金句": ["“记住：……（金句）。谢谢大家！”", "“愿你……，我们下次见。”"],
    "展望": ["“相信不久的将来，……一定会实现。”"],
}

KEY_SENTENCES = {
    "成长": ["成长，就是不断突破昨天的自己。", "你唯一的竞争对手，是昨天的你。"],
    "坚持": ["不是因为看到希望才坚持，而是坚持了才看到希望。", "滴水穿石，不是力量大，而是功夫深。"],
    "创新": ["创新不是天马行空，而是脚踏实地地解决真实问题。"],
    "创业": ["创业是九死一生，但每一次失败都是为成功铺路。"],
    "团队": ["一个人可以走得很快，一群人才能走得更远。"],
    "教育": ["教育的本质，是点燃一把火，而不是灌满一桶水。"],
    "时间": ["时间是最公平的，你把它花在哪，成果就长在哪。"],
    "通用": ["行胜于言，行动才有答案。"],
}


def speech_outline(topic: str, audience: str = "", purpose: str = "",
                   duration: int = 10) -> Dict[str, Any]:
    """演讲提纲：受众/目的/结构/时间分配。"""
    mins = max(3, duration)
    return {
        "topic": topic,
        "audience": audience or "（明确听众是谁，他们关心什么）",
        "purpose": purpose or "（说服/告知/激励/娱乐）",
        "structure": [
            {"part": "开场", "content": "抓注意：故事/提问/数据/金句", "time": round(mins * 0.15)},
            {"part": "正文1", "content": "核心观点一 + 论据/案例", "time": round(mins * 0.25)},
            {"part": "正文2", "content": "核心观点二 + 论据/案例", "time": round(mins * 0.25)},
            {"part": "正文3", "content": "核心观点三 + 论据/案例", "time": round(mins * 0.2)},
            {"part": "结尾", "content": "总结 + 号召/金句", "time": round(mins * 0.15)},
        ],
    }


def speech_script(topic: str, key_points: Optional[List[str]] = None,
                  audience: str = "", purpose: str = "", duration: int = 10) -> str:
    """演讲稿草稿（按结构生成，供填充）。"""
    points = key_points or ["（观点一）", "（观点二）", "（观点三）"]
    mins = max(3, duration)
    lines = [
        f"# 演讲稿：{topic}", "",
        f"【时长约 {mins} 分钟 · 面向：{audience or '听众'} · 目的：{purpose or '告知/激励'}】", "",
        "## 开场", "（抓注意力：故事/提问/数据/金句）", "",
        "## 正文",
    ]
    for i, p in enumerate(points, 1):
        lines += [f"### {i}. {p}", "（展开论据、案例、数据；可用故事增强感染力）", ""]
    lines += ["## 结尾", "（总结三点 + 一句号召或金句）", "",
              "## 备注", "控制语速每分钟约 240 字，注意与观众眼神交流。"]
    return "\n".join(lines)


def speech_timing(word_count: int, wpm: int = 240) -> Dict[str, Any]:
    """按字数和语速估算演讲时长。"""
    if wpm <= 0:
        wpm = 240
    minutes = word_count / wpm
    return {"word_count": word_count, "wpm": wpm,
            "estimated_minutes": round(minutes, 1),
            "tip": "建议按估算时长留 10% 余量，现场会因互动略有延长。"}


def openings_templates(style: str = "故事") -> Dict[str, Any]:
    """开场白模板。style: 故事/提问/数据/金句/痛点。"""
    opts = OPENINGS.get(style)
    if opts:
        return {"style": style, "templates": opts}
    return {"style": style, "templates": [], "error": "可用: " + "、".join(OPENINGS)}


def closings_templates(style: str = "总结") -> Dict[str, Any]:
    """结尾模板。style: 总结/号召/金句/展望。"""
    opts = CLOSINGS.get(style)
    if opts:
        return {"style": style, "templates": opts}
    return {"style": style, "templates": [], "error": "可用: " + "、".join(CLOSINGS)}


def key_sentences(theme: str = "通用") -> Dict[str, Any]:
    """按主题给金句库。theme: 成长/坚持/创新/创业/团队/教育/时间/通用。"""
    opts = KEY_SENTENCES.get(theme)
    if opts:
        return {"theme": theme, "sentences": opts}
    return {"theme": theme, "sentences": KEY_SENTENCES["通用"],
            "note": "可用主题: " + "、".join(KEY_SENTENCES)}


def speech_checklist() -> Dict[str, Any]:
    """演讲前练习清单。"""
    return {
        "内容": ["开头能否抓人", "逻辑是否清晰", "有无具体案例", "结尾有无号召"],
        "表达": ["语速适中", "停顿得当", "关键句重读", "少用'嗯/然后'"],
        "肢体": ["站姿稳定", "与观众眼神交流", "手势自然"],
        "准备": ["计时彩排 ≥3 次", "备好提词卡", "预判 Q&A"],
        "tip": "上台前深呼吸，把注意力放在'传递价值'而非'表演'。",
    }


def speech_polish(text: str) -> Dict[str, Any]:
    """讲稿润色建议（基于通用规则）。"""
    tips = []
    if len(text) > 200 and "。" not in text[:100]:
        tips.append("前 100 字尽量用短句，方便听众跟听。")
    if "首先" in text or "然后" in text:
        tips.append("检查'首先/然后'是否过度使用，尝试用停顿或反问替代。")
    tips.append("把抽象词换成具体场景/数字；每段控制在 1-3 句。")
    return {"original_chars": len(text),
            "suggestions": tips,
            "advice": "读出声彩排：把拗口的句子改顺，删掉口语化赘词（嗯、啊、这个）。"}
