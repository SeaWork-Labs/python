"""
数据分析模块：关键词提取、词频、统计汇总、图表可视化、简单情感。
"""
from __future__ import annotations

import re
from collections import Counter
from typing import Any, Dict, List, Optional

try:
    import jieba
except Exception:  # noqa: BLE001
    jieba = None

STOPWORDS = {"的", "了", "是", "在", "和", "有", "就", "都", "而", "及", "与",
             "或", "我", "你", "他", "她", "它", "这", "那", "之", "于", "也",
             "又", "并", "被", "把", "让", "对", "从", "向"}


def extract_keywords(text: str, top_k: int = 8) -> List[str]:
    """基于 jieba 分词提取高频关键词。"""
    if jieba is None:
        raise RuntimeError("需要安装 jieba：pip install jieba")
    words = jieba.lcut(text)
    freq: Dict[str, int] = {}
    for w in words:
        w = w.strip()
        if len(w) >= 2 and w not in STOPWORDS:
            freq[w] = freq.get(w, 0) + 1
    return [k for k, _ in sorted(freq.items(), key=lambda x: x[1], reverse=True)[:top_k]]


def word_frequency(texts: List[str], top_k: int = 20) -> Dict[str, int]:
    """统计一组文本的词频（Top K）。"""
    merged = " ".join(texts)
    if jieba is not None:
        words = jieba.lcut(merged)
    else:
        words = re.findall(r"[\u4e00-\u9fff]+", merged)
    counter = Counter(w for w in words if len(w) >= 2 and w not in STOPWORDS)
    return dict(counter.most_common(top_k))


def summarize_stats(rows: List[Dict[str, Any]],
                    numeric_fields: List[str]) -> Dict[str, Any]:
    """对表格数据的数字字段做统计汇总（count/sum/mean/min/max）。"""
    out: Dict[str, Any] = {}
    for f in numeric_fields:
        vals = [r.get(f) for r in rows if isinstance(r.get(f), (int, float))]
        if not vals:
            out[f] = {"count": 0}
            continue
        n = len(vals)
        s = sum(vals)
        out[f] = {"count": n, "sum": round(s, 4), "mean": round(s / n, 4),
                  "min": min(vals), "max": max(vals)}
    return out


def make_chart(values: List[float], labels: List[str], chart_type: str = "bar",
               out_path: str = "chart.png", title: str = "") -> str:
    """用 matplotlib 生成柱状/折线/饼图，返回图片路径。"""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(8, 5))
    if chart_type == "pie":
        ax.pie(values, labels=labels, autopct="%1.1f%%")
    elif chart_type == "line":
        ax.plot(labels, values, marker="o")
    else:
        ax.bar(labels, values)
    if title:
        ax.set_title(title)
    fig.tight_layout()
    fig.savefig(out_path, dpi=120)
    plt.close(fig)
    return out_path


def sentiment(text: str) -> Dict[str, Any]:
    """简单规则情感分析（无模型，仅供快速参考）。"""
    pos = ["好", "棒", "赞", "喜欢", "优秀", "强大", "满意", "顺利", "成功", "开心", "推荐"]
    neg = ["差", "烂", "讨厌", "失望", "失败", "糟糕", "贵", "慢", "错误", "坑"]
    p = sum(text.count(w) for w in pos)
    n = sum(text.count(w) for w in neg)
    label = "positive" if p > n else ("negative" if n > p else "neutral")
    return {"positive_hits": p, "negative_hits": n, "label": label}


def group_by(rows: List[Dict[str, Any]], key_field: str,
             agg_fields: Optional[List[str]] = None,
             agg: str = "sum") -> List[Dict[str, Any]]:
    """按某字段分组聚合。agg: sum / mean。"""
    groups: Dict[str, List[Dict[str, Any]]] = {}
    for r in rows:
        k = r.get(key_field)
        groups.setdefault(k, []).append(r)
    result = []
    for k, rs in groups.items():
        item: Dict[str, Any] = {"key": k, "count": len(rs)}
        for f in (agg_fields or []):
            vals = [r.get(f) for r in rs if isinstance(r.get(f), (int, float))]
            if agg == "mean":
                item[f] = round(sum(vals) / len(vals), 4) if vals else None
            else:
                item[f] = sum(vals)
        result.append(item)
    return result


def correlation(x: List[float], y: List[float]) -> Dict[str, Any]:
    """皮尔逊相关系数。"""
    import statistics
    n = len(x)
    if n < 2 or len(x) != len(y):
        return {"error": "数据长度不足或不一致"}
    mx, my = statistics.mean(x), statistics.mean(y)
    cov = sum((a - mx) * (b - my) for a, b in zip(x, y)) / n
    sx, sy = statistics.pstdev(x), statistics.pstdev(y)
    if sx == 0 or sy == 0:
        return {"pearson": 0, "error": "某组数据方差为 0"}
    return {"pearson": round(cov / (sx * sy), 4)}


def linear_regression(x: List[float], y: List[float]) -> Dict[str, Any]:
    """一元线性回归 y = a + b*x，返回斜率/截距/R²。"""
    import statistics
    n = len(x)
    if n < 2 or len(x) != len(y):
        return {"error": "数据长度不足或不一致"}
    mx, my = statistics.mean(x), statistics.mean(y)
    cov = sum((a - mx) * (b - my) for a, b in zip(x, y))
    var = sum((a - mx) ** 2 for a in x)
    if var == 0:
        return {"error": "x 无变化，无法回归"}
    b = cov / var
    a = my - b * mx
    yhat = [a + b * xi for xi in x]
    ss_res = sum((yi - yh) ** 2 for yi, yh in zip(y, yhat))
    ss_tot = sum((yi - my) ** 2 for yi in y)
    r2 = 1 - ss_res / ss_tot if ss_tot else 0
    return {"slope": round(b, 4), "intercept": round(a, 4), "r2": round(r2, 4)}


def make_analysis_report(title: str, stats: Optional[Dict] = None,
                         frequency: Optional[Dict[str, int]] = None,
                         chart_path: Optional[str] = None,
                         notes: Optional[str] = None,
                         out_path: str = "report.md") -> str:
    """把统计/词频/图表组装成 Markdown 分析报告。"""
    lines = [f"# {title}", ""]
    if stats:
        lines.append("## 统计汇总")
        lines.append("| 字段 | 数量 | 合计 | 均值 | 最小 | 最大 |")
        lines.append("|---|---|---|---|---|---|")
        for f, v in stats.items():
            lines.append(f"| {f} | {v.get('count','')} | {v.get('sum','')} | "
                         f"{v.get('mean','')} | {v.get('min','')} | {v.get('max','')} |")
        lines.append("")
    if frequency:
        lines.append("## 词频 Top")
        lines.append("| 词 | 次数 |")
        lines.append("|---|---|")
        for k, v in frequency.items():
            lines.append(f"| {k} | {v} |")
        lines.append("")
    if chart_path:
        lines.append("## 图表")
        lines.append(f"![图表]({chart_path})")
        lines.append("")
    if notes:
        lines.append("## 说明")
        lines.append(notes)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    return out_path
