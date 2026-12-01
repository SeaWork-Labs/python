"""
网络工具模块：通用 HTTP 请求、URL 状态检查、批量检查、文件下载、标题/元数据提取。
"""
from __future__ import annotations

import os
import re
from typing import Any, Dict, List

import requests

HEADERS = {
    "User-Agent": ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                   "(KHTML, like Gecko) Chrome/128.0 Safari/537.36")
}


def http_get_text(url: str, timeout: int = 15,
                  params: Dict = None) -> Dict[str, Any]:
    try:
        r = requests.get(url, headers=HEADERS, params=params, timeout=timeout)
        r.raise_for_status()
        return {"ok": True, "status": r.status_code, "text": r.text}
    except Exception as e:  # noqa: BLE001
        return {"ok": False, "error": str(e)}


def http_get_json(url: str, timeout: int = 15,
                  params: Dict = None) -> Dict[str, Any]:
    try:
        r = requests.get(url, headers=HEADERS, params=params, timeout=timeout)
        r.raise_for_status()
        return {"ok": True, "status": r.status_code, "json": r.json()}
    except Exception as e:  # noqa: BLE001
        return {"ok": False, "error": str(e)}


def url_check(url: str, timeout: int = 10) -> Dict[str, Any]:
    """检查 URL 可达性，返回状态码/耗时/标题。"""
    try:
        r = requests.get(url, headers=HEADERS, timeout=timeout, stream=True)
        title = ""
        ctype = r.headers.get("content-type", "")
        if r.status_code == 200 and "html" in ctype.lower():
            m = re.search(r"<title[^>]*>(.*?)</title>", r.text[:20000], re.S)
            if m:
                title = m.group(1).strip()
        return {"ok": True, "url": url, "status": r.status_code,
                "elapsed": round(r.elapsed.total_seconds(), 2), "title": title}
    except Exception as e:  # noqa: BLE001
        return {"ok": False, "url": url, "error": str(e)}


def batch_url_check(urls: List[str], timeout: int = 10) -> List[Dict[str, Any]]:
    return [url_check(u, timeout) for u in urls]


def download_file(url: str, out_path: str, timeout: int = 60) -> Dict[str, Any]:
    """下载文件到本地。请仅下载你有权获取的内容。"""
    try:
        r = requests.get(url, headers=HEADERS, timeout=timeout, stream=True)
        r.raise_for_status()
        with open(out_path, "wb") as f:
            for chunk in r.iter_content(8192):
                f.write(chunk)
        return {"ok": True, "path": out_path, "size": os.path.getsize(out_path)}
    except Exception as e:  # noqa: BLE001
        return {"ok": False, "error": str(e)}
