"""
摄影辅助模块：曝光三角与互易律、景深估算、构图法则、拍摄参数建议、EXIF 读取、照片整理、拍摄清单、器材换算。
开源能力复用：Pillow 读取 EXIF。
"""
from __future__ import annotations

import os
import re
from typing import Any, Dict, List, Optional

try:
    from PIL import Image
    HAS_PIL = True
except Exception:  # noqa: BLE001
    HAS_PIL = False

SHOT_SETUPS = {
    "人像": {"光圈": "f/1.8-2.8", "快门": "1/125s 以上", "ISO": "100-400", "备注": "大光圈虚化背景，对焦眼睛"},
    "风景": {"光圈": "f/8-16", "快门": "视光线而定，可用三脚架", "ISO": "100", "备注": "小光圈大景深，风光全清晰"},
    "夜景": {"光圈": "f/2.8-4", "快门": "几秒-30s，需三脚架", "ISO": "100-800", "备注": "低ISO控噪，长曝拍车流光轨"},
    "运动": {"光圈": "f/2.8-4", "快门": "1/500s 以上", "ISO": "800-3200", "备注": "高速快门凝固瞬间，必要时提高ISO"},
    "美食": {"光圈": "f/2-4", "快门": "1/60-1/250s", "ISO": "100-400", "备注": "浅景深突出主体，45°或俯拍"},
    "静物/产品": {"光圈": "f/8-11", "快门": "1/60-1/125s", "ISO": "100-200", "备注": "棚拍控光，背景简洁"},
    "微距": {"光圈": "f/5.6-11", "快门": "需补光/三脚架", "ISO": "100-400", "备注": "小光圈保证景深，用微距镜头"},
}

COMPOSITION = [
    "三分法：把主体放在画面 1/3 分割线交点",
    "引导线：利用道路/线条引导视线到主体",
    "留白：给主体留出呼吸空间，平衡画面",
    "框架构图：用门窗/树枝做天然取景框",
    "对称/重复：利用对称与重复元素",
    "前景虚化：用前景增加层次与空间感",
    "低角度/高角度：变换视角制造冲击力",
    "简洁：减法构图，去掉多余元素",
]


def exposure_triple(aperture: float, shutter: float, iso: int) -> Dict[str, Any]:
    """曝光三角说明与互易律。aperture 为 f 值，shutter 为秒。"""
    ev = round(__import__("math").log2((iso / 100.0) / (aperture ** 2) / shutter), 2)
    return {"aperture": f"f/{aperture}", "shutter": f"{shutter}s", "iso": iso,
            "ev": ev,
            "rule": "增大光圈/降低快门/提高ISO 都会增加曝光；三者可互换保持曝光不变（互易律）。",
            "guide": "光线不足：加大光圈或降快门或提ISO；拍运动：提快门并相应提ISO。"}


def depth_of_field(aperture: float, focal_length: float, distance: float,
                   coc: float = 0.02) -> Dict[str, Any]:
    """景深估算（近似）：近点/远点/景深。distance 为对焦距离(米)。"""
    f = focal_length / 1000.0  # 米
    dof_hyper = (aperture * coc) / (f * f)  # 超焦距相关量
    if dof_hyper * distance < 1:
        dof = (2 * dof_hyper * distance ** 2) / (1 - dof_hyper * distance)
        note = None
    else:
        dof = None
        note = "当前参数接近或超过超焦距，景深很深（可视为大景深）。"
    return {"aperture": f"f/{aperture}", "focal_length": f"{focal_length}mm",
            "distance_m": distance, "approx_dof_m": round(dof, 3) if dof else None,
            "note": note,
            "guide": "光圈越大(f值越小)、焦距越长、距离越近，景深越浅。"}


def composition_rules() -> Dict[str, Any]:
    """构图法则库。"""
    return {"rules": COMPOSITION,
            "tip": "构图是减法的艺术，先想清主体再取舍。"}


def shot_setup(scene: str) -> Dict[str, Any]:
    """按场景给拍摄参数建议。scene: 人像/风景/夜景/运动/美食/静物/微距。"""
    cfg = SHOT_SETUPS.get(scene)
    if cfg:
        return {"scene": scene, "settings": cfg}
    return {"scene": scene, "settings": SHOT_SETUPS["静物/产品"],
            "error": "可用场景: " + "、".join(SHOT_SETUPS)}


def exif_read(path: str) -> Dict[str, Any]:
    """读取照片 EXIF 信息（Pillow）。"""
    if not HAS_PIL:
        return {"ok": False, "error": "需要安装 Pillow"}
    try:
        img = Image.open(path)
        exif = img.getexif()
        info = {}
        for k, v in exif.items():
            try:
                tag = {34853: "GPS", 271: "Make", 272: "Model", 306: "DateTime",
                       33434: "ExposureTime", 33437: "FNumber", 34855: "ISOSpeedRatings",
                       37386: "FocalLength", 40962: "PixelXDimension", 40963: "PixelYDimension"}.get(k, str(k))
                info[tag] = str(v)
            except Exception:  # noqa: BLE001
                pass
        return {"ok": True, "path": path, "size": img.size, "exif": info,
                "has_exif": bool(info)}
    except Exception as e:  # noqa: BLE001
        return {"ok": False, "error": f"无法读取 EXIF：{e}"}


def photo_organize(file_dir: str, event: str = "", out_dir: str = "organized",
                   by_date: bool = True) -> Dict[str, Any]:
    """照片整理：按事件或日期批量重命名/归档到子目录。"""
    if not os.path.isdir(file_dir):
        return {"ok": False, "error": "目录不存在"}
    os.makedirs(out_dir, exist_ok=True)
    import shutil
    moved = 0
    for fn in sorted(os.listdir(file_dir)):
        src = os.path.join(file_dir, fn)
        if not os.path.isfile(src) or not fn.lower().endswith((".jpg", ".jpeg", ".png", ".heic", ".dng", ".tiff")):
            continue
        name, ext = os.path.splitext(fn)
        new_name = f"{event}_{name}{ext}".strip("_") if event else fn
        dst = os.path.join(out_dir, new_name)
        shutil.copy2(src, dst)
        moved += 1
    return {"ok": True, "source": file_dir, "out_dir": out_dir, "moved": moved,
            "by_date": by_date,
            "tip": "建议按『事件_日期』命名，便于检索；原文件保留不删除。"}


def shooting_checklist() -> Dict[str, Any]:
    """拍摄前清单。"""
    return {
        "器材": ["电池充满", "存储卡清空/足够", "镜头清洁", "备用卡/电池"],
        "设置": ["格式(RAW/JPG)", "白平衡", "感光度ISO", "对焦模式", "测光模式"],
        "拍摄": ["构图(三分法/引导线)", "注意背景", "多角度/多景别", "检查是否过曝(看直方图)"],
        "检查": ["每拍几张回看", "备份照片", "整理命名"],
    }


def camera_math(focal_length: float, crop_factor: float = 1.0) -> Dict[str, Any]:
    """等效焦距与安全快门估算。安全快门≈1/(等效焦距×2)。"""
    equiv = focal_length * crop_factor
    safe = 1.0 / (equiv * 2) if equiv else None
    return {"focal_length": focal_length, "crop_factor": crop_factor,
            "equivalent_focal": round(equiv, 1),
            "safe_shutter": f"{round(safe, 3)}s 或更快" if safe else None,
            "guide": "长焦/手持时用更高速快门或防抖/三脚架，避免手抖糊片。"}
