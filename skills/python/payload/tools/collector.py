"""
采集模块：网页正文抓取、公众号、B站（视频详情/UP主投稿）、通用正文清洗。
仅个人学习用途，低频合规调用，不做高频批量、不绕反爬。
"""
from __future__ import annotations

import re
from urllib.parse import urlparse
from typing import Any, Dict, List, Optional

import requests

try:
    import trafilatura
except Exception:  # noqa: BLE001
    trafilatura = None

try:
    from readability import Document
except Exception:  # noqa: BLE001
    Document = None

CACHE: Dict[str, Dict] = {}
ALLOW_DOMAINS = ["mp.weixin.qq.com", "bilibili.com", "b23.tv", "zhihu.com",
                 "csdn.net", "juejin.cn", "jianshu.com", "cnblogs.com"]

HEADERS = {
    "User-Agent": ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                   "(KHTML, like Gecko) Chrome/128.0 Safari/537.36")
}


def _domain(url: str) -> str:
    return (urlparse(url).netloc or "").lower()


def _allowed(url: str) -> bool:
    d = _domain(url)
    return any(s in d for s in ALLOW_DOMAINS)


def fetch_web_article(url: str, output_format: str = "markdown") -> Dict[str, Any]:
    """通用网页文章抓取：先 trafilatura 直取，正文不足时回退 requests 再解析。"""
    if url in CACHE:
        return dict(CACHE[url])
    if trafilatura is None or Document is None:
        return {"ok": False, "source_url": url,
                "error": "缺少采集依赖，请安装：pip install trafilatura readability-lxml"}
    if not _allowed(url):
        return {"ok": False, "source_url": url,
                "error": f"域名不在白名单：{_domain(url)}"}
    try:
        html = trafilatura.fetch_url(url, timeout=20)
        if not html or len(html) < 2500:
            html = requests.get(url, headers=HEADERS, timeout=25).text
        md = trafilatura.extract(html, output_format=output_format,
                                 include_links=True, include_images=False)
        doc = Document(html)
        result = {
            "ok": True,
            "source_url": url,
            "domain": _domain(url),
            "title": doc.title(),
            "content_markdown": md or "",
            "length": len(md or ""),
        }
        CACHE[url] = result
        return result
    except Exception as e:  # noqa: BLE001
        return {"ok": False, "source_url": url, "error": str(e)}


def fetch_bilibili_video(bvid: str) -> Dict[str, Any]:
    """获取单个 B 站视频的公开信息（标题/UP主/播放/弹幕等）。"""
    api = f"https://api.bilibili.com/x/web-interface/view?bvid={bvid}"
    try:
        resp = requests.get(api, headers=HEADERS, timeout=15)
        resp.raise_for_status()
        try:
            data = resp.json()
        except ValueError:
            return {"ok": False, "bvid": bvid,
                    "error": "B站接口返回异常（被反爬/需登录/网络受限）。建议：稍后重试，或在带登录态的浏览器环境运行"}
        if data.get("code") != 0:
            return {"ok": False, "bvid": bvid,
                    "error": data.get("message", "未知错误")}
        d = data["data"]
        stat = d.get("stat", {})
        return {
            "ok": True,
            "bvid": bvid,
            "title": d.get("title"),
            "author": (d.get("owner") or {}).get("name"),
            "desc": d.get("desc"),
            "duration": d.get("duration"),
            "view": stat.get("view"),
            "danmaku": stat.get("danmaku"),
            "like": stat.get("like"),
            "pubdate": d.get("pubdate"),
        }
    except Exception as e:  # noqa: BLE001
        return {"ok": False, "bvid": bvid, "error": str(e)}


def fetch_bilibili_up(uid: str, page: int = 1, page_size: int = 30) -> Dict[str, Any]:
    """获取 UP 主公开投稿列表。B站接口有反爬/签名，可能需 cookie 或被限流，失败会提示。"""
    api = (f"https://api.bilibili.com/x/space/arc/search?mid={uid}"
           f"&pn={page}&ps={page_size}")
    try:
        resp = requests.get(api, headers=HEADERS, timeout=15)
        resp.raise_for_status()
        try:
            data = resp.json()
        except ValueError:
            return {"ok": False, "uid": uid,
                    "error": "B站接口返回异常（被反爬/需登录/网络受限）。建议用 fetch_bilibili_video(bvid) 或稍后重试"}
        if data.get("code") != 0:
            return {"ok": False, "uid": uid,
                    "error": data.get("message", "B站接口需登录或被限流，建议改用 fetch_bilibili_video(bvid)")}
        vlist = (data.get("data") or {}).get("list") or {}
        vlist = vlist.get("vlist") or []
        items = [{"bvid": v.get("bvid"), "title": v.get("title"),
                  "play": v.get("play"), "length": v.get("length"),
                  "created": v.get("created")} for v in vlist]
        return {"ok": True, "uid": uid, "count": len(items), "videos": items}
    except Exception as e:  # noqa: BLE001
        return {"ok": False, "uid": uid, "error": str(e)}


def clean_text(text: str, keep_newlines: bool = False) -> str:
    """清洗正文：去多余空白、去重空行。"""
    if keep_newlines:
        text = re.sub(r"[ \t\u3000]+", " ", text)
        text = re.sub(r"\n\s*\n+", "\n", text)
    else:
        text = " ".join(text.split())
    return text.strip()
