"""
翻译模块：中英互译、批量翻译（MyMemory 免费接口，无需 key）。
支持常见语种：en/ja/ko/fr/de/es/ru/zh-CN。需要网络。
"""
from __future__ import annotations

import re
from typing import Any, Dict, List

import requests

LANG_CODES = {
    "auto": "auto", "zh": "zh-CN", "中文": "zh-CN", "en": "en", "english": "en",
    "英语": "en", "ja": "ja", "japanese": "ja", "日语": "ja",
    "ko": "ko", "korean": "ko", "韩语": "ko",
    "fr": "fr", "french": "fr", "法语": "fr",
    "de": "de", "german": "de", "德语": "de",
    "es": "es", "spanish": "es", "西语": "es",
    "ru": "ru", "russian": "ru", "俄语": "ru",
}

API = "https://api.mymemory.translated.net/get"


def _norm_lang(lang: str) -> str:
    return LANG_CODES.get(str(lang).strip().lower(), str(lang).strip())


def _detect(text: str) -> str:
    return "zh-CN" if re.search(r"[\u4e00-\u9fff]", text) else "en"


def translate(text: str, to_lang: str = "en", from_lang: str = "auto") -> Dict[str, Any]:
    """翻译一段文本。from_lang 默认 auto 自动识别中英。"""
    src = _detect(text) if _norm_lang(from_lang) == "auto" else _norm_lang(from_lang)
    dst = _norm_lang(to_lang)
    try:
        r = requests.get(API, params={"q": text, "langpair": f"{src}|{dst}"},
                         timeout=15)
        r.raise_for_status()
        data = r.json()
        translated = (data.get("responseData") or {}).get("translatedText") or ""
        status = str(data.get("responseStatus", ""))
        if translated.lower().startswith("please slow down") or "QUERY LENGTH LIMIT" in status:
            return {"ok": False, "error": "翻译接口限流，请稍后重试"}
        return {"ok": True, "from": src, "to": dst, "source_text": text,
                "translated": translated}
    except Exception as e:  # noqa: BLE001
        return {"ok": False, "error": str(e)}


def translate_batch(texts: List[str], to_lang: str = "en",
                    from_lang: str = "auto") -> List[Dict[str, Any]]:
    return [translate(t, to_lang, from_lang) for t in texts]


def lang_supported() -> List[str]:
    return ["zh-CN", "en", "ja", "ko", "fr", "de", "es", "ru"]
