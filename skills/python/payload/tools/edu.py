"""
教育模块：教案、教学PPT大纲、题库(SQLite)、组卷、试卷导出(Word/Markdown)。
题目内容本身由 WorkBuddy 的 LLM 生成，本模块负责结构化、管理、组卷与导出。
"""
from __future__ import annotations

import sqlite3
import time
from typing import Any, Dict, List, Optional

QUIZ_SCHEMA = """
CREATE TABLE IF NOT EXISTS quiz (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  subject TEXT,
  topic TEXT,
  qtype TEXT,          -- choice / fill / judge / short
  question TEXT,
  options TEXT,        -- JSON array，选择题用
  answer TEXT,
  explain TEXT,
  difficulty TEXT DEFAULT '中',   -- 易 / 中 / 难
  score REAL DEFAULT 0,           -- 组卷时的建议分值
  created_at REAL
);
CREATE INDEX IF NOT EXISTS idx_quiz_subject ON quiz(subject);
CREATE INDEX IF NOT EXISTS idx_quiz_topic ON quiz(topic);
CREATE INDEX IF NOT EXISTS idx_quiz_type ON quiz(qtype);
"""

# 旧库迁移：补 difficulty / score 列
_QUIZ_MIGRATIONS = [
    "ALTER TABLE quiz ADD COLUMN difficulty TEXT DEFAULT '中'",
    "ALTER TABLE quiz ADD COLUMN score REAL DEFAULT 0",
]

QTYPES = {"choice": "选择题", "fill": "填空题", "judge": "判断题", "short": "简答题"}
DIFFICULTIES = ("易", "中", "难")


def _conn(path: str) -> sqlite3.Connection:
    return sqlite3.connect(path)


# ---------- 教案 / PPT 大纲 ----------
def make_lesson_plan(subject: str, topic: str, grade: str = "",
                     duration: int = 45, objectives: str = "",
                     key_points: str = "", activities: str = "",
                     difficult_points: str = "",
                     methods: str = "") -> Dict[str, Any]:
    """生成完整教案（Markdown）：三维目标、环节时间分配表、提问设计、
    板书设计、分层作业、评价量表。"""
    dur = max(15, int(duration))
    t_intro = max(3, round(dur * 0.1))
    t_explore = round(dur * 0.25)
    t_teach = round(dur * 0.3)
    t_practice = round(dur * 0.2)
    t_close = dur - t_intro - t_explore - t_teach - t_practice

    obj = objectives or f"1. 理解「{topic}」的核心概念；2. 能运用所学解决基本问题；3. 形成学科思维习惯"
    steps = activities or (
        f"1. 情境导入：用与「{topic}」相关的真实情境/问题引出课题；\n"
        f"2. 探究活动：学生分组尝试，教师巡视点拨；\n"
        f"3. 归纳讲解：梳理方法与原理，突破重点；\n"
        f"4. 例题示范：讲解典型例题，规范表达与步骤；\n"
        f"5. 变式练习：由易到难布置 2-3 道变式，当堂反馈"
    )
    plan = (
        f"# 教案：{topic}\n\n"
        f"## 一、基本信息\n\n| 科目 | 学段 | 课时 |\n|---|---|---|\n"
        f"| {subject} | {grade or '（填写）'} | {dur} 分钟 |\n\n"
        f"## 二、教学目标（三维）\n\n"
        f"- **知识与技能**：{obj}\n"
        f"- **过程与方法**：通过探究、讨论与练习，经历从具体到抽象的建构过程\n"
        f"- **情感态度与价值观**：激发学科兴趣，培养合作与表达意识\n\n"
        f"## 三、教学重难点\n\n"
        f"- **重点**：{key_points or f'「{topic}」的核心概念与基本方法'}\n"
        f"- **难点**：{difficult_points or '概念的灵活运用与易混点辨析'}\n\n"
        f"## 四、教学方法\n\n{methods or '讲授法 + 情境探究 + 小组合作 + 当堂反馈'}\n\n"
        f"## 五、教学过程（时间分配共 {dur} 分钟）\n\n"
        f"| 环节 | 时间 | 教师活动 | 学生活动 | 设计意图 |\n|---|---|---|---|---|\n"
        f"| 情境导入 | {t_intro}′ | 呈现情境、抛出核心问题 | 观察、猜想、提出疑问 | 激活旧知，引出课题 |\n"
        f"| 自主探究 | {t_explore}′ | 布置任务、巡视点拨 | 分组探究、记录发现 | 亲历建构，暴露思维 |\n"
        f"| 归纳新授 | {t_teach}′ | 讲解示范、板书要点 | 对比修正、笔记整理 | 突破重点 |\n"
        f"| 巩固练习 | {t_practice}′ | 分层出题、即时讲评 | 独立完成、互批订正 | 落实难点 |\n"
        f"| 小结作业 | {t_close}′ | 引导梳理、布置作业 | 复述要点、记录任务 | 结构化收束 |\n\n"
        f"### 详细环节说明\n\n{steps}\n\n"
        f"## 六、提问设计（三层递进）\n\n"
        f"1. **记忆层**：「{topic}」的定义/公式是什么？\n"
        f"2. **理解层**：它和已学的 XX 有什么联系与区别？\n"
        f"3. **应用层**：用它能解决什么实际问题？请举例。\n\n"
        f"## 七、板书设计\n\n"
        f"```\n主板书：课题 + 核心概念 + 方法步骤（左）\n副板书：学生探究成果 / 易错提醒（右）\n```\n\n"
        f"## 八、分层作业\n\n"
        f"- **基础**（全体）：巩固本课核心的 3-5 道基础题\n"
        f"- **提高**（多数）：1-2 道综合变式题\n"
        f"- **挑战**（学有余力）：1 道开放/实际应用题\n\n"
        f"## 九、评价方式\n\n"
        f"| 评价点 | 方式 | 占比 |\n|---|---|---|\n"
        f"| 课堂探究参与 | 小组互评 | 20% |\n"
        f"| 随堂练习正确率 | 教师批改 | 50% |\n"
        f"| 表达与笔记 | 抽查点评 | 30% |\n\n"
        f"## 十、教学反思\n\n（课后填写：目标达成度 / 学生参与度 / 时间节奏 / 待补讲薄弱点）\n"
    )
    return {"subject": subject, "topic": topic, "duration": dur, "plan": plan}


def make_ppt_outline(course: str,
                     chapters: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """从课程章节生成成套教学 PPT 大纲（封面 + 目录 + 各章内容 + 小结 + 思考题），
    可直接交给 pptx_from_outline 出 PPT。chapters 每项: {title, points:[...]}。"""
    slides = [{"title": course, "children": []}]
    slides.append({"title": "目录",
                   "children": [f"{i}. {c.get('title', '')}"
                                for i, c in enumerate(chapters, 1)]})
    for i, c in enumerate(chapters, 1):
        slides.append({"title": f"{i}. {c.get('title', '')}",
                       "children": c.get("points", [])})
    slides.append({"title": "本课小结",
                   "children": [f"{c.get('title', '')}：一句话核心结论"
                                for c in chapters]})
    slides.append({"title": "课后思考",
                   "children": ["围绕本课核心概念提出一个你的问题",
                                "尝试在生活中找一个应用例子，下节课分享"]})
    return slides


# ---------- 题库 ----------
def quiz_init(path: str = "quiz.db") -> str:
    conn = _conn(path)
    conn.executescript(QUIZ_SCHEMA)
    for sql in _QUIZ_MIGRATIONS:
        try:
            conn.execute(sql)
        except sqlite3.OperationalError:
            pass  # 列已存在
    conn.commit()
    conn.close()
    return path


def quiz_add(path: str, subject: str, topic: str, qtype: str, question: str,
             options: Optional[List[str]] = None, answer: str = "",
             explain: str = "", difficulty: str = "中",
             score: float = 0) -> Dict[str, Any]:
    """入库一道题。qtype: choice/fill/judge/short；difficulty: 易/中/难。"""
    import json
    if qtype not in QTYPES:
        return {"ok": False, "error": f"不支持的题型: {qtype}，可选 {list(QTYPES)}"}
    if difficulty not in DIFFICULTIES:
        difficulty = "中"
    quiz_init(path)  # 确保表结构存在
    conn = _conn(path)
    conn.execute(
        "INSERT INTO quiz(subject,topic,qtype,question,options,answer,explain,"
        "difficulty,score,created_at) VALUES(?,?,?,?,?,?,?,?,?,?)",
        (subject, topic, qtype, question,
         json.dumps(options or [], ensure_ascii=False), answer, explain,
         difficulty, score, time.time()))
    conn.commit()
    qid = conn.execute("SELECT last_insert_rowid()").fetchone()[0]
    conn.close()
    return {"ok": True, "id": qid}


def quiz_add_many(path: str, questions: List[Dict[str, Any]]) -> Dict[str, Any]:
    added = 0
    for q in questions:
        r = quiz_add(path, q.get("subject", ""), q.get("topic", ""),
                     q.get("qtype", ""), q.get("question", ""),
                     q.get("options"), q.get("answer", ""), q.get("explain", ""),
                     q.get("difficulty", "中"), q.get("score", 0))
        if r.get("ok"):
            added += 1
    return {"added": added}


def _to_dicts(rows) -> List[Dict[str, Any]]:
    import json
    out = []
    keys = ("id", "subject", "topic", "qtype", "question", "options",
            "answer", "explain", "difficulty", "score", "created_at")
    for r in rows:
        d = dict(zip(keys, r))
        d["qtype_name"] = QTYPES.get(d["qtype"], d["qtype"])
        try:
            d["options"] = json.loads(d["options"]) if d["options"] else []
        except Exception:  # noqa: BLE001
            d["options"] = []
        out.append(d)
    return out


def quiz_list(path: str, subject: Optional[str] = None, topic: Optional[str] = None,
              qtype: Optional[str] = None, difficulty: Optional[str] = None,
              limit: int = 200) -> List[Dict[str, Any]]:
    conn = _conn(path)
    sql = ("SELECT id,subject,topic,qtype,question,options,answer,explain,"
           "difficulty,score,created_at FROM quiz WHERE 1=1")
    params: List[Any] = []
    if subject:
        sql += " AND subject=?"; params.append(subject)
    if topic:
        sql += " AND topic=?"; params.append(topic)
    if qtype:
        sql += " AND qtype=?"; params.append(qtype)
    if difficulty:
        sql += " AND difficulty=?"; params.append(difficulty)
    sql += " ORDER BY id DESC LIMIT ?"; params.append(limit)
    rows = conn.execute(sql, params).fetchall()
    conn.close()
    return _to_dicts(rows)


def quiz_search(path: str, keyword: str, limit: int = 100) -> List[Dict[str, Any]]:
    conn = _conn(path)
    like = f"%{keyword}%"
    rows = conn.execute(
        "SELECT id,subject,topic,qtype,question,options,answer,explain,"
        "difficulty,score,created_at FROM quiz "
        "WHERE question LIKE ? OR subject LIKE ? OR topic LIKE ? "
        "ORDER BY id DESC LIMIT ?", (like, like, like, limit)).fetchall()
    conn.close()
    return _to_dicts(rows)


def quiz_stats(path: str) -> Dict[str, Any]:
    conn = _conn(path)
    total = conn.execute("SELECT COUNT(*) FROM quiz").fetchone()[0]
    by_type = conn.execute(
        "SELECT qtype, COUNT(*) c FROM quiz GROUP BY qtype").fetchall()
    by_subject = conn.execute(
        "SELECT subject, COUNT(*) c FROM quiz GROUP BY subject ORDER BY c DESC").fetchall()
    by_diff = conn.execute(
        "SELECT difficulty, COUNT(*) c FROM quiz GROUP BY difficulty").fetchall()
    conn.close()
    return {"total": total,
            "by_type": {QTYPES.get(t, t): c for t, c in by_type},
            "by_subject": {s or "(空)": c for s, c in by_subject},
            "by_difficulty": {d or "中": c for d, c in by_diff}}


# ---------- 组卷与导出 ----------
SECTION_NAMES = {"choice": "一、选择题", "fill": "二、填空题",
                 "judge": "三、判断题", "short": "四、简答题"}
SECTION_ORDER = ["choice", "fill", "judge", "short"]
DEFAULT_SCORES = {"choice": 3, "fill": 3, "judge": 2, "short": 10}


def _render_question(i: int, q: Dict[str, Any], with_answer: bool = True) -> List[str]:
    lines = []
    diff = q.get("difficulty") or "中"
    score = q.get("score") or 0
    score_part = f"（{score}分）" if score else ""
    if q["qtype"] == "choice":
        lines.append(f"{i}. {q['question']}{score_part}[{diff}]")
        letters = "ABCDEFGH"
        for idx, opt in enumerate(q.get("options") or []):
            lines.append(f"   {letters[idx]}. {opt}")
        if with_answer:
            lines.append(f"   【答案】{q.get('answer','')}")
    elif q["qtype"] == "fill":
        lines.append(f"{i}. {q['question']}{score_part}[{diff}]")
        if with_answer:
            lines.append(f"   【答案】{q.get('answer','')}")
    elif q["qtype"] == "judge":
        lines.append(f"{i}. {q['question']}{score_part}[{diff}]（正确打√，错误打×）")
        if with_answer:
            lines.append(f"   【答案】{q.get('answer','')}")
    else:
        lines.append(f"{i}. {q['question']}{score_part}[{diff}]")
        if with_answer:
            lines.append(f"   【答案】{q.get('answer','')}")
            if q.get("explain"):
                lines.append(f"   【解析】{q['explain']}")
    return lines


def generate_paper(path: str, title: str = "随堂测验",
                   subject: Optional[str] = None,
                   counts: Optional[Dict[str, int]] = None,
                   out_path: str = "paper.md",
                   duration_minutes: int = 0,
                   default_scores: Optional[Dict[str, float]] = None,
                   separate_answers: bool = True) -> Dict[str, Any]:
    """从题库随机选题组卷（v2.9：试卷头/分值/难度/答题区/答案页分离）。
    counts: {choice:5, fill:3, judge:3, short:2}；
    default_scores: 各题型每题分值，缺省 choice3/fill3/judge2/short10。"""
    counts = counts or {"choice": 5, "fill": 3, "judge": 3}
    dscores = dict(DEFAULT_SCORES)
    if default_scores:
        dscores.update(default_scores)
    selected: List[Dict[str, Any]] = []
    conn = _conn(path)
    for qtype, n in counts.items():
        if n <= 0:
            continue
        where = "qtype=?"
        params: List[Any] = [qtype]
        if subject:
            where += " AND subject=?"
            params.append(subject)
        rows = conn.execute(
            f"SELECT id,subject,topic,qtype,question,options,answer,explain,"
            f"difficulty,score,created_at FROM quiz WHERE {where} "
            f"ORDER BY RANDOM() LIMIT ?", (*params, n)).fetchall()
        selected += _to_dicts(rows)
    conn.close()

    if not selected:
        return {"ok": False, "error": "题库为空或无匹配题目，请先 quiz_add 入库"}

    # 补分值：题库未设置分值的用题型默认分
    total_score = 0.0
    for q in selected:
        if not q.get("score"):
            q["score"] = dscores.get(q["qtype"], 0)
        total_score += q["score"] or 0

    lines = [f"# {title}", ""]
    head = [f"科目：{subject or '（综合）'}",
            f"总分：{total_score:g} 分　共 {len(selected)} 题"]
    if duration_minutes:
        head.insert(1, f"考试时长：{duration_minutes} 分钟")
    lines += [" | ".join(head), "",
              "姓名：____________　班级：____________　学号：____________　得分：____________", ""]
    lines.append("> 说明：请将答案写在指定位置，简答题写在答题区。")
    lines.append("")

    num = 1
    answer_block: List[str] = []
    for qtype in SECTION_ORDER:
        group = [q for q in selected if q["qtype"] == qtype]
        if not group:
            continue
        lines.append(f"## {SECTION_NAMES[qtype]}（每题 {dscores.get(qtype, 0):g} 分）")
        lines.append("")
        for q in group:
            lines += _render_question(num, q, with_answer=False)
            if qtype == "short":
                lines.append("   ________________________________")
                lines.append("   ________________________________")
            lines.append("")
            # 答案块
            diff = q.get("difficulty") or "中"
            ans = f"{num}. 【{q.get('answer','')}】[{diff}]"
            if q.get("explain"):
                ans += f" 解析：{q['explain']}"
            answer_block.append(ans)
            num += 1

    if separate_answers:
        lines.append("---")
        lines.append("")
        lines.append("## 参考答案与解析（教师用，可整页裁下）")
        lines.append("")
        lines += answer_block
    markdown = "\n".join(lines)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(markdown)

    if out_path.lower().endswith(".docx"):
        from .office import docx_from_markdown
        docx_from_markdown(markdown, out_path)

    by_type = {}
    for q in selected:
        by_type[QTYPES.get(q["qtype"], q["qtype"])] = by_type.get(
            QTYPES.get(q["qtype"], q["qtype"]), 0) + 1
    return {"ok": True, "questions": len(selected), "total_score": total_score,
            "by_type": by_type, "path": out_path}
