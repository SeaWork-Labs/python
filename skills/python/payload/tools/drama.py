"""
短剧内容模块（v2.9 强化）：分幕大纲、节拍模板、单集拍点表、人物设定、分镜表、对白格式化。
结构 + 节奏 + 冲突建议全部由包内模板给出，具体台词与细节由 WorkBuddy 的 LLM 填充。
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional

ACT_NAMES = {1: "开端：冲突建立", 2: "发展：冲突升级",
             3: "高潮与反转", 4: "结局：收束与立意"}

# 每一幕的节拍模板：主角目标 → 阻碍 → 升级 → 钩子
ACT_BEAT_TEMPLATES: Dict[int, List[str]] = {
    1: [
        "开场 30 秒抓人：直接呈现主角处于冲突最高点的瞬间（倒叙开场）",
        "交代主角身份 + 核心欲望（他最想要什么、为什么现在必须得到）",
        "对立面登场：给出与主角欲望正面相撞的阻力",
        "本幕钩子：主角做出不可撤销的决定",
    ],
    2: [
        "主角按新决定行动，初见成效（假性顺利）",
        "中点反转：得到的东西与预期相反 / 盟友暴露破绽",
        "代价升级：牵连主角最在乎的人或秘密",
        "本幕钩子：主角发现真相比想象中严重得多",
    ],
    3: [
        "全面摊牌：正反两方最强底牌同时亮出",
        "主角至暗时刻：失去支撑，旧方法全部失效",
        "顿悟/反转：前期埋的伏笔在此兑现",
        "本幕钩子：胜负手出现，只差一步",
    ],
    4: [
        "最终对决：用第 1 幕就埋下的能力/物件完成翻盘",
        "代价清算：得到结果，也付出对等代价",
        "收束各人物线：对立面结局、盟友去向",
        "立意落点：一句话主题 + 留白/续季钩子",
    ],
}

# 竖屏短剧单集（60-120 秒）拍点结构
EPISODE_BEATS = [
    {"t": "0-3s", "beat": "黄金开场：冲突瞬间/悬念画面直给", "note": "前 3 秒决定完播率，禁止铺垫"},
    {"t": "3-10s", "beat": "立场与赌注：主角要什么、输什么", "note": "一句台词讲清，不解释背景"},
    {"t": "10-30s", "beat": "阻碍升级：对方出招，主角受挫", "note": "至少一次打脸/羞辱/误解"},
    {"t": "30-60s", "beat": "反击铺垫：亮出隐藏优势的一半", "note": "留一半到结尾"},
    {"t": "60-90s", "beat": "爽点释放：打脸/身份揭晓/逆转", "note": "情绪顶点，配乐与镜头同步"},
    {"t": "90-120s", "beat": "下集钩子：新危机或更大反转预告", "note": "断在信息差最大处"},
]

GENRE_CONFLICTS = {
    "都市": ["阶层/贫富差距", "职场倾轧", "家庭伦理与遗产", "婚姻信任危机"],
    "甜宠": ["身份错位", "契约关系", "误会与傲娇", "门第之差"],
    "复仇": ["灭门/背叛之仇", "隐姓埋名的身份", "接近仇人的道德困境", "复仇对象是亲人"],
    "悬疑": ["凶案谜团", "不可靠叙述者", "时间循环/记忆缺失", "身边人皆可疑"],
    "穿越": ["现代知识降维打击", "历史节点干预", "身份冒名", "回不去的两难"],
    "战神": ["隐忍蛰伏", "身份揭穿打脸", "家族被欺压", "一怒为红颜"],
}


def drama_outline(title: str, logline: str, acts: int = 3,
                  genre: str = "都市", episodes: int = 0,
                  protagonist: str = "", antagonist: str = "") -> Dict[str, Any]:
    """生成带节拍模板与冲突建议的短剧分幕大纲（acts 1-4）。"""
    acts = max(1, min(4, int(acts)))
    acts_list = []
    for i in range(1, acts + 1):
        beats = [{"beat": b, "hook": ""} for b in ACT_BEAT_TEMPLATES.get(i, [])]
        acts_list.append({"act": i, "name": ACT_NAMES.get(i, f"第{i}幕"),
                          "beats": beats})
    out: Dict[str, Any] = {
        "title": title, "logline": logline, "genre": genre,
        "acts": acts_list,
        "conflict_suggestions": GENRE_CONFLICTS.get(genre, ["目标冲突", "身份冲突", "信念冲突"]),
        "pacing_tips": [
            "每集结尾必须留钩子，断在情绪最高点或信息差最大处",
            "主角每集至少赢一次或输一次，禁止原地踏步",
            "伏笔要两集内回收，观众记不住长线",
        ],
    }
    if episodes:
        out["episodes"] = episodes
        out["episode_hint"] = f"共 {episodes} 集：第 1 集信息密度最高；每 5-8 集设一次大反转；倒数第 2 集放最大高潮。"
    if protagonist:
        out["protagonist"] = protagonist
    if antagonist:
        out["antagonist"] = antagonist
    return out


def add_beat(act: Dict[str, Any], beat: str, hook: str = "") -> Dict[str, Any]:
    """往某一幕加入情节点（beat），hook 为可选的钩子/悬念。"""
    act["beats"].append({"beat": beat, "hook": hook})
    return act


def episode_beats(episode_no: int, main_event: str, duration_s: int = 90,
                  reversal: str = "", cliffhanger: str = "") -> Dict[str, Any]:
    """生成单集拍点表（竖屏短剧 60-120 秒节奏模板 + 本集事件填充）。"""
    scale = max(0.5, min(2.0, duration_s / 90))
    beats = []
    for b in EPISODE_BEATS:
        beats.append(dict(b))
    out = {"episode": episode_no, "main_event": main_event,
           "duration_s": duration_s,
           "beats": beats,
           "fill_hint": "把 main_event 拆进各拍点；reversal 放在『爽点释放』位；cliffhanger 放在『下集钩子』位。"}
    if reversal:
        out["reversal"] = reversal
    if cliffhanger:
        out["cliffhanger"] = cliffhanger
    return out


def character_profile(name: str, role: str, arc: str,
                      traits: List[str], goal: str,
                      speech_style: str = "",
                      contradiction: str = "",
                      secret: str = "") -> Dict[str, str]:
    """生成人物设定卡（v2.9 增加：语言风格、内在矛盾、秘密）。"""
    card = {"name": name, "role": role, "arc": arc,
            "traits": "、".join(traits), "goal": goal}
    if speech_style:
        card["speech_style"] = speech_style
    if contradiction:
        card["contradiction"] = contradiction
    if secret:
        card["secret"] = secret
    return card


def storyboard(sequence: List[Dict[str, Any]]) -> str:
    """把剧情序列转成分镜表（Markdown 表格）。
    sequence 每项: {scene, shot, action, dialog, duration(秒,可选), note(可选)}。"""
    lines = ["| 镜号 | 场景 | 景别 | 时长(s) | 动作 | 台词 | 备注 |",
             "|---|---|---|---|---|---|---|"]
    total = 0.0
    for i, s in enumerate(sequence, 1):
        dur = s.get("duration", "")
        try:
            total += float(dur)
        except (TypeError, ValueError):
            pass
        lines.append(f"| {i} | {s.get('scene','')} | {s.get('shot','')} | {dur} | "
                     f"{s.get('action','')} | {s.get('dialog','')} | {s.get('note','')} |")
    if total:
        lines.append(f"\n**预计总时长：{total:.0f} 秒**")
    lines.append("\n景别建议：开场用大特写抓脸；打脸镜头用中景带对方反应；揭晓身份用缓推近景。")
    return "\n".join(lines)


def scene_dialogue(lines: List[Dict[str, str]]) -> str:
    """格式化对白。lines 每项: {character, text, note}。"""
    out = []
    for ln in lines:
        char = ln.get("character", "")
        text = ln.get("text", "")
        note = ln.get("note", "")
        prefix = f"【{char}】" if char else ""
        out.append(f"{prefix}{text}" + (f"（{note}）" if note else ""))
    out.append("\n对白检查：每句台词要么推进剧情、要么暴露性格，两者都不占的删掉。")
    return "\n".join(out)
