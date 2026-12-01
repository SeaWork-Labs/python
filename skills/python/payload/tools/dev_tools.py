"""
编程辅助模块：代码统计、代码块提取、正则工具、常用代码片段、Python 格式化。
"""
from __future__ import annotations

import os
import re
from typing import Any, Dict, List, Optional

DEFAULT_EXTS = [".py", ".js", ".ts", ".java", ".go", ".c", ".cpp", ".html", ".css"]


def count_lines(path: str, extensions: Optional[List[str]] = None) -> Dict[str, Any]:
    """统计文件或目录的代码行数（按扩展名过滤）。"""
    exts = extensions or DEFAULT_EXTS
    total = 0
    files = 0
    per: Dict[str, int] = {}
    if os.path.isfile(path):
        targets = [path]
    else:
        targets = []
        for root, _, fnames in os.walk(path):
            for fn in fnames:
                if os.path.splitext(fn)[1].lower() in exts:
                    targets.append(os.path.join(root, fn))
    for fp in targets:
        try:
            n = sum(1 for _ in open(fp, encoding="utf-8", errors="ignore"))
        except Exception:  # noqa: BLE001
            continue
        total += n
        files += 1
        per[os.path.basename(fp)] = n
    return {"files": files, "total_lines": total, "by_file": per}


def extract_code_blocks(markdown: str) -> List[Dict[str, str]]:
    """从 Markdown 中提取代码块。"""
    blocks = re.findall(r"```(\w*)\n(.*?)```", markdown, re.S)
    return [{"language": lang or "text", "code": code.strip()}
            for lang, code in blocks]


def regex_match(pattern: str, text: str) -> List[str]:
    """正则匹配，返回所有命中。"""
    try:
        return re.findall(pattern, text)
    except re.error as e:
        return [f"正则错误: {e}"]


def regex_replace(pattern: str, repl: str, text: str) -> str:
    """正则替换。"""
    try:
        return re.sub(pattern, repl, text)
    except re.error as e:
        return f"正则错误: {e}"


SNIPPETS: Dict[str, str] = {
    "http_get": "import requests\nr = requests.get(url, timeout=10)\nprint(r.status_code)",
    "csv_read": "import csv\nwith open('f.csv', encoding='utf-8') as f:\n    for row in csv.reader(f):\n        print(row)",
    "json_dump": "import json\ndata = {...}\nwith open('f.json','w',encoding='utf-8') as f:\n    json.dump(data, f, ensure_ascii=False, indent=2)",
    "thread_pool": "from concurrent.futures import ThreadPoolExecutor\nwith ThreadPoolExecutor(max_workers=8) as ex:\n    list(ex.map(func, items))",
    "sqlite_basic": "import sqlite3\ncon = sqlite3.connect('db.sqlite3')\ncur = con.cursor()\ncur.execute('CREATE TABLE IF NOT EXISTS t(id INTEGER PRIMARY KEY, name TEXT)')",
    "file_read": "with open('f.txt', encoding='utf-8') as f:\n    print(f.read())",
    "list_files": "import os\nfor root, dirs, files in os.walk('.'):\n    for fn in files:\n        print(os.path.join(root, fn))",
}


def code_snippet(keyword: str) -> Dict[str, Any]:
    """按关键词返回常用代码片段。"""
    kw = keyword.lower()
    if kw in SNIPPETS:
        return {"keyword": kw, "code": SNIPPETS[kw]}
    hits = [k for k in SNIPPETS if kw in k]
    if hits:
        return {"keyword": kw, "suggestions": hits, "code": SNIPPETS[hits[0]]}
    return {"keyword": kw, "error": "未找到，可用: " + ", ".join(SNIPPETS)}


def format_python(source: str) -> Dict[str, Any]:
    """用 black 格式化 Python 源码。"""
    try:
        import black
        formatted = black.format_str(source, mode=black.Mode())
        return {"ok": True, "code": formatted}
    except ImportError:
        return {"ok": False, "error": "需要安装 black：pip install black"}
    except Exception as e:  # noqa: BLE001
        return {"ok": False, "error": str(e)}
