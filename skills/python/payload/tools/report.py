"""
报表与看板模块：把数据自动生成 HTML 报表、Excel 汇总、HTML 看板（含图表）。
"""
from __future__ import annotations

import base64
import io
from typing import Any, Dict, List, Optional

HTML_STYLE = """
<style>
body{font-family:-apple-system,'Microsoft YaHei',sans-serif;margin:24px;background:#f6f7f9;color:#222}
h1{font-size:24px} h2{font-size:18px;border-left:4px solid #2B6CB0;padding-left:8px;margin-top:28px}
.card{background:#fff;border-radius:8px;padding:18px;margin:14px 0;box-shadow:0 1px 3px rgba(0,0,0,.08)}
table{border-collapse:collapse;width:100%;font-size:14px}
th,td{border:1px solid #e2e5ea;padding:8px 10px;text-align:left}
th{background:#2B6CB0;color:#fff}
tr:nth-child(even){background:#f2f5fa}
.metric{display:inline-block;background:#fff;border-radius:8px;padding:14px 22px;margin:8px;box-shadow:0 1px 3px rgba(0,0,0,.08)}
.metric .v{font-size:22px;font-weight:700;color:#2B6CB0}
.metric .k{color:#666;font-size:13px}
img.chart{max-width:100%;border-radius:6px}
</style>
"""


def _render_table(headers: List[str], rows: List[List[Any]]) -> str:
    head = "".join(f"<th>{h}</th>" for h in headers)
    body = ""
    for r in rows:
        body += "<tr>" + "".join(f"<td>{v}</td>" for v in r) + "</tr>"
    return f"<table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table>"


def html_report(title: str,
                tables: Optional[List[Dict[str, Any]]] = None,
                summary: Optional[str] = None,
                out_path: str = "report.html") -> str:
    """生成自包含 HTML 报表。tables: [{title, headers, rows}]。"""
    parts = [f"<h1>{title}</h1>"]
    if summary:
        parts.append(f"<div class='card'>{summary}</div>")
    for t in (tables or []):
        parts.append(f"<h2>{t.get('title', '')}</h2>")
        parts.append(f"<div class='card'>{_render_table(t.get('headers', []), t.get('rows', []))}</div>")
    html = f"<!doctype html><html lang='zh'><head><meta charset='utf-8'>{HTML_STYLE}</head><body>{''.join(parts)}</body></html>"
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(html)
    return out_path


def excel_report(sheets: List[Dict[str, Any]], out_path: str = "report.xlsx") -> str:
    """生成多 Sheet Excel 汇总（复用 office）。"""
    from .office import write_xlsx_multi
    return write_xlsx_multi(sheets, out_path)


def dashboard(title: str, metrics: Optional[Dict[str, Any]] = None,
              chart_data: Optional[Dict[str, Any]] = None,
              tables: Optional[List[Dict[str, Any]]] = None,
              out_path: str = "dashboard.html") -> str:
    """生成 HTML 看板：指标卡片 + 图表（matplotlib 转 base64）+ 表格。"""
    parts = [f"<h1>{title}</h1>"]
    # 指标卡片
    if metrics:
        cards = "".join(
            f"<div class='metric'><div class='v'>{v}</div><div class='k'>{k}</div></div>"
            for k, v in metrics.items())
        parts.append(f"<div>{cards}</div>")
    # 图表
    if chart_data:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        buf = io.BytesIO()
        vals = chart_data.get("values", [])
        labels = chart_data.get("labels", [])
        ctype = chart_data.get("chart_type", "bar")
        fig, ax = plt.subplots(figsize=(7, 4))
        if ctype == "pie":
            ax.pie(vals, labels=labels, autopct="%1.1f%%")
        elif ctype == "line":
            ax.plot(labels, vals, marker="o")
        else:
            ax.bar(labels, vals)
        fig.tight_layout()
        fig.savefig(buf, format="png", dpi=110)
        plt.close(fig)
        b64 = base64.b64encode(buf.getvalue()).decode()
        parts.append(f"<div class='card'><img class='chart' src='data:image/png;base64,{b64}'/></div>")
    # 表格
    for t in (tables or []):
        parts.append(f"<h2>{t.get('title', '')}</h2>")
        parts.append(f"<div class='card'>{_render_table(t.get('headers', []), t.get('rows', []))}</div>")
    html = f"<!doctype html><html lang='zh'><head><meta charset='utf-8'>{HTML_STYLE}</head><body>{''.join(parts)}</body></html>"
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(html)
    return out_path
