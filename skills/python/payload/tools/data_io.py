"""
数据读取模块（v2.8 新增）：统一读取本地数据文件并生成数据概览。
支持：CSV / JSON / Excel(xlsx) / SQLite 表 / 纯文本。
只用标准库 + openpyxl（requirements 已含），不引入新依赖。
"""
from __future__ import annotations

import csv
import io
import json
import os
import sqlite3
from typing import Any, Dict, List, Optional

PREVIEW_ROWS = 50
PREVIEW_CHARS = 5000


def _read_text_auto(path: str) -> tuple[str, str]:
    """按 utf-8-sig → gbk → latin-1 顺序尝试读文本，返回 (text, encoding)。"""
    for enc in ("utf-8-sig", "gbk", "latin-1"):
        try:
            with open(path, "r", encoding=enc) as f:
                return f.read(), enc
        except UnicodeDecodeError:
            continue
    raise RuntimeError("无法识别文件编码，请手动指定 encoding（utf-8 / gbk 等）")


def _rows_preview(rows: List[Dict[str, Any]], max_rows: int) -> List[Dict[str, Any]]:
    return rows[:max_rows]


def read_csv(path: str, encoding: str = "auto",
             max_rows: int = PREVIEW_ROWS) -> Dict[str, Any]:
    """读取 CSV。encoding=auto 时自动探测编码。"""
    if encoding == "auto":
        text, used = _read_text_auto(path)
        reader = csv.reader(io.StringIO(text))
        all_rows = [r for r in reader if r]
    else:
        with open(path, "r", encoding=encoding, newline="") as f:
            all_rows = [r for r in csv.reader(f) if r]
    if not all_rows:
        return {"kind": "csv", "headers": [], "rows": [], "total_rows": 0}
    headers = [h.strip() for h in all_rows[0]]
    rows = [dict(zip(headers, r)) for r in all_rows[1:]]
    return {"kind": "csv", "encoding": encoding if encoding != "auto" else "auto-detected",
            "headers": headers, "total_rows": len(rows),
            "rows": _rows_preview(rows, max_rows)}


def read_json(path: str, max_rows: int = PREVIEW_ROWS) -> Dict[str, Any]:
    """读取 JSON：支持对象数组（返回表格）或任意对象（原样返回）。"""
    text, used = _read_text_auto(path)
    data = json.loads(text)
    if isinstance(data, list) and data and isinstance(data[0], dict):
        headers = list({k for item in data for k in item.keys()})
        return {"kind": "json", "encoding": used, "headers": headers,
                "total_rows": len(data), "rows": _rows_preview(data, max_rows)}
    return {"kind": "json", "encoding": used, "data": data}


def read_excel(path: str, sheet: Optional[str] = None,
               max_rows: int = PREVIEW_ROWS) -> Dict[str, Any]:
    """读取 xlsx 第一个（或指定）工作表。"""
    from openpyxl import load_workbook
    wb = load_workbook(path, read_only=True, data_only=True)
    ws = wb[sheet] if sheet else wb[wb.sheetnames[0]]
    all_rows = [[("" if c is None else c) for c in row] for row in ws.iter_rows(values_only=True)]
    all_rows = [r for r in all_rows if any(str(c).strip() for c in r)]
    wb.close()
    if not all_rows:
        return {"kind": "excel", "sheet": ws.title, "headers": [], "rows": [],
                "total_rows": 0}
    headers = [str(h).strip() for h in all_rows[0]]
    rows = [dict(zip(headers, r)) for r in all_rows[1:]]
    return {"kind": "excel", "sheet": ws.title, "headers": headers,
            "total_rows": len(rows), "rows": _rows_preview(rows, max_rows)}


def sqlite_tables(path: str) -> List[str]:
    """列出 SQLite 数据库的全部用户表。"""
    conn = sqlite3.connect(path)
    try:
        cur = conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'")
        return [r[0] for r in cur.fetchall()]
    finally:
        conn.close()


def read_sqlite_table(path: str, table: str,
                      max_rows: int = PREVIEW_ROWS) -> Dict[str, Any]:
    """读取 SQLite 表数据。"""
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    try:
        cur = conn.execute(f'SELECT * FROM "{table}"')
        rows = [dict(r) for r in cur.fetchmany(max_rows)]
        total = conn.execute(f'SELECT COUNT(*) FROM "{table}"').fetchone()[0]
    finally:
        conn.close()
    headers = list(rows[0].keys()) if rows else []
    return {"kind": "sqlite", "table": table, "headers": headers,
            "total_rows": total, "rows": rows}


def read_data_file(path: str, sheet: Optional[str] = None, table: str = "",
                   encoding: str = "auto",
                   max_rows: int = PREVIEW_ROWS) -> Dict[str, Any]:
    """按扩展名自动选择读取器，统一返回 headers + rows + total_rows。"""
    if not os.path.exists(path):
        raise FileNotFoundError(f"文件不存在: {path}")
    ext = os.path.splitext(path)[1].lower()
    if ext == ".csv":
        return read_csv(path, encoding, max_rows)
    if ext == ".json":
        return read_json(path, max_rows)
    if ext in (".xlsx", ".xlsm"):
        return read_excel(path, sheet, max_rows)
    if ext in (".db", ".sqlite", ".sqlite3"):
        t = table or (sqlite_tables(path) or [None])[0]
        if not t:
            raise RuntimeError("数据库中没有用户表")
        return read_sqlite_table(path, t, max_rows)
    if ext in (".txt", ".md", ".log"):
        text, used = _read_text_auto(path)
        return {"kind": "text", "encoding": used,
                "total_chars": len(text), "text": text[:PREVIEW_CHARS]}
    raise RuntimeError(f"暂不支持的格式: {ext}（支持 csv/json/xlsx/db/txt）")


def data_profile(rows: List[Dict[str, Any]],
                 headers: Optional[List[str]] = None) -> Dict[str, Any]:
    """数据概览：每列的类型分布、缺失数、数值列统计。"""
    if not rows:
        return {"row_count": 0, "columns": []}
    headers = headers or list({k for r in rows for k in r.keys()})
    cols = []
    for h in headers:
        values = [r.get(h) for r in rows]
        non_null = [v for v in values if v is not None and str(v) != ""]
        types: Dict[str, int] = {}
        for v in non_null:
            t = ("number" if isinstance(v, (int, float)) and not isinstance(v, bool)
                 else "bool" if isinstance(v, bool) else
                 "number" if _is_number(v) else "text")
            types[t] = types.get(t, 0) + 1
        col: Dict[str, Any] = {
            "column": h,
            "missing": len(values) - len(non_null),
            "unique": len({str(v) for v in non_null}),
            "types": types,
        }
        nums = [float(v) for v in non_null if _is_number(v)]
        if nums:
            col["numeric"] = {
                "min": min(nums), "max": max(nums),
                "mean": round(sum(nums) / len(nums), 4), "sum": round(sum(nums), 4),
            }
        cols.append(col)
    return {"row_count": len(rows), "columns": cols}


def _is_number(v: Any) -> bool:
    try:
        float(v)
        return True
    except (TypeError, ValueError):
        return False


def rows_to_markdown(rows: List[Dict[str, Any]],
                     headers: Optional[List[str]] = None,
                     max_rows: int = 20) -> str:
    """把行数据渲染为 Markdown 表格预览。"""
    if not rows:
        return "（无数据）"
    headers = headers or list(rows[0].keys())
    lines = ["| " + " | ".join(headers) + " |",
             "|" + "---|" * len(headers)]
    for r in rows[:max_rows]:
        lines.append("| " + " | ".join(str(r.get(h, "")) for h in headers) + " |")
    if len(rows) > max_rows:
        lines.append(f"（仅显示前 {max_rows} 行，共 {len(rows)} 行）")
    return "\n".join(lines)
