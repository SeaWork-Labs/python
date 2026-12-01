"""
亦涛教育（aiersheng.cc）数据对接模块（v2.10 新增）。
对接该站公开 REST 接口：文章资讯 / 课程 / 商城商品 / 课程详情，
并支持一键同步进技能本地检索库（storage），形成 抓取→入库→检索 闭环。

合规说明：仅低频读取站点公开接口用于个人学习与本地检索，不做高频批量抓取与商用分发。
站点前置 WAF 偶发 503，模块内置限速与重试。
"""
from __future__ import annotations

import time
from typing import Any, Dict, List, Optional

import requests

BASE = "https://www.aiersheng.cc"
SITE_NAME = "亦涛教育（浙江线上培训与职业文化发展平台）"
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/126.0 Safari/537.36")

# 站点 WAF 偶发 503，间隔请求 + 重试
REQUEST_INTERVAL = 1.2
_last_request_ts = 0.0


def _get(path: str, params: Optional[Dict[str, Any]] = None,
         retries: int = 2) -> Any:
    """带限速与重试的 GET；503/网络错误时退避重试，失败给出清晰报错。"""
    global _last_request_ts
    last_err: Optional[Exception] = None
    for attempt in range(retries + 1):
        gap = time.time() - _last_request_ts
        if gap < REQUEST_INTERVAL:
            time.sleep(REQUEST_INTERVAL - gap)
        try:
            r = requests.get(BASE + path, params=params, headers={"User-Agent": UA},
                             timeout=20)
            _last_request_ts = time.time()
            if r.status_code == 503:
                last_err = RuntimeError("站点限流（503），请稍后再试")
                time.sleep(2.0 * (attempt + 1))
                continue
            r.raise_for_status()
            return r.json()
        except requests.RequestException as e:  # noqa: BLE001
            last_err = e
            time.sleep(2.0 * (attempt + 1))
    raise RuntimeError(f"请求 {path} 失败（重试 {retries} 次后放弃）：{last_err}。"
                       f"该站点有 WAF 限流，请降低频率或稍后重试。")


def _norm_article(it: Dict[str, Any]) -> Dict[str, Any]:
    """把站点文章条目统一成技能内格式。"""
    return {
        "id": it.get("id"),
        "title": (it.get("title") or {}).get("rendered") if isinstance(it.get("title"), dict)
                 else (it.get("title") or ""),
        "excerpt": (it.get("excerpt") or {}).get("rendered") if isinstance(it.get("excerpt"), dict)
                   else (it.get("excerpt") or ""),
        "date": it.get("date") or it.get("date_gmt") or "",
        "link": it.get("link") or it.get("guid", {}).get("rendered", ""),
        "author": it.get("author_name") or "",
        "category": it.get("category") or "",
    }


def site_info() -> Dict[str, Any]:
    """站点概览：名称、连通性、文章总量。"""
    try:
        r = requests.get(BASE + "/wp-json/wp/v2/posts", params={"per_page": 1},
                         headers={"User-Agent": UA}, timeout=20)
        total = int(r.headers.get("X-WP-Total", 0)) if r.ok else 0
        return {"site": SITE_NAME, "base": BASE, "ok": r.ok,
                "articles_total": total,
                "note": "公开接口：articles / courses / shop products / wp-v2 检索"}
    except Exception as e:  # noqa: BLE001
        return {"site": SITE_NAME, "base": BASE, "ok": False, "error": str(e)}


def articles(page: int = 1, per_page: int = 10,
             keyword: str = "") -> Dict[str, Any]:
    """拉取站点文章/资讯。keyword 非空时走全站关键词检索（wp/v2）。"""
    if keyword:
        data = _get("/wp-json/wp/v2/posts",
                    {"search": keyword, "page": page, "per_page": per_page})
        items = [_norm_article(x) for x in (data if isinstance(data, list) else [])]
        return {"source": "wp/v2 search", "keyword": keyword,
                "page": page, "total": len(items), "items": items}
    data = _get("/wp-json/ls-mp/v1/articles", {"page": page, "per_page": per_page})
    return {"source": "ls-mp/v1", "page": data.get("page", page),
            "total": data.get("total"), "pages": data.get("pages"),
            "items": [_norm_article(x) for x in data.get("items", [])]}


def courses(page: int = 1, per_page: int = 10) -> Dict[str, Any]:
    """拉取站点课程列表（讲师/课时/价格/难度）。"""
    data = _get("/wp-json/ls-mp/v1/courses", {"page": page, "per_page": per_page})
    items = [{
        "id": c.get("id"), "title": c.get("title"),
        "teacher": c.get("teacher_name"), "lessons": c.get("lesson_count"),
        "price": c.get("course_price"), "level": c.get("course_level"),
        "link": c.get("link"),
    } for c in data.get("items", [])]
    return {"page": data.get("page", page), "total": data.get("total"),
            "pages": data.get("pages"), "items": items}


def course_detail(course_id: int) -> Dict[str, Any]:
    """课程详情（含课时列表，登录后字段更全）。"""
    return _get(f"/wp-json/ls-mp/v1/courses/{int(course_id)}")


def products(page: int = 1, per_page: int = 10) -> Dict[str, Any]:
    """拉取商城商品（价格/销量/库存）。"""
    data = _get("/wp-json/ls-mp/v1/shop/products", {"page": page, "per_page": per_page})
    items = [{
        "id": p.get("id"), "title": p.get("title"),
        "price": p.get("effective_price", p.get("price")),
        "sales": p.get("sales"), "stock": p.get("stock"),
        "out_of_stock": p.get("out_of_stock"), "link": p.get("link"),
    } for p in data.get("items", [])]
    return {"page": data.get("page", page), "total": data.get("total"),
            "pages": data.get("pages"), "items": items}


def overview() -> Dict[str, Any]:
    """一站式概览：站点连通性 + 最新 5 篇文章 + 课程与商品数量。"""
    info = site_info()
    out: Dict[str, Any] = {"site": SITE_NAME, "base": BASE, "ok": info.get("ok", False)}
    try:
        arts = articles(page=1, per_page=5)
        out["articles_total"] = arts.get("total")
        out["latest_articles"] = [{"title": a["title"], "date": a["date"],
                                   "link": a["link"]} for a in arts["items"]]
    except Exception as e:  # noqa: BLE001
        out["articles_error"] = str(e)
    try:
        cs = courses(page=1, per_page=5)
        out["courses_total"] = cs.get("total")
        out["latest_courses"] = [{"title": c["title"], "teacher": c["teacher"]}
                                 for c in cs["items"]]
    except Exception as e:  # noqa: BLE001
        out["courses_error"] = str(e)
    try:
        ps = products(page=1, per_page=5)
        out["products_total"] = ps.get("total")
    except Exception as e:  # noqa: BLE001
        out["products_error"] = str(e)
    return out


def sync_articles(db_path: str = "workbench.db", max_pages: int = 3,
                  per_page: int = 20) -> Dict[str, Any]:
    """把站点文章批量同步进技能本地检索库（storage），按 url 去重。
    默认低频：一次最多 3 页，页间隔 REQUEST_INTERVAL 秒。"""
    from . import storage
    storage.db_init(db_path)   # 确保库与表存在
    added, dup, errors = 0, 0, []
    for page in range(1, max_pages + 1):
        try:
            data = articles(page=page, per_page=per_page)
        except Exception as e:  # noqa: BLE001
            errors.append(f"第{page}页: {e}")
            break
        batch = [{
            "url": a["link"], "title": a["title"], "author": a.get("author", ""),
            "source": "aiersheng.cc", "pub_time": a.get("date", ""),
            "content": a.get("excerpt", ""),
            "extra": {"site_id": a.get("id"), "category": a.get("category", "")},
        } for a in data["items"]]
        r = storage.db_add_articles(db_path, batch)
        added += r.get("added", 0)
        dup += r.get("duplicates", 0)
        if page >= (data.get("pages") or 1):
            break
    return {"db": db_path, "added": added, "duplicate": dup,
            "pages_done": max_pages, "errors": errors,
            "hint": "同步后可用 db_search / db_list / db_stats 本地检索"}
