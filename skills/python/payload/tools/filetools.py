"""
文件工具模块：文件信息、目录树、批量重命名、压缩/解压、大文件切分与合并。
"""
from __future__ import annotations

import os
import shutil
import zipfile
from typing import Any, Dict, List, Optional


def file_info(path: str) -> Dict[str, Any]:
    st = os.stat(path)
    return {"path": path, "size": st.st_size, "modified": st.st_mtime,
            "is_dir": os.path.isdir(path), "is_file": os.path.isfile(path)}


def list_tree(dir: str, max_depth: int = 3,
              exts: Optional[List[str]] = None) -> List[Dict[str, Any]]:
    """列出目录树（文件/目录），可按扩展名过滤。"""
    out: List[Dict[str, Any]] = []

    def walk(d: str, depth: int):
        if depth > max_depth:
            return
        try:
            entries = sorted(os.listdir(d))
        except Exception:  # noqa: BLE001
            return
        for e in entries:
            full = os.path.join(d, e)
            if os.path.isdir(full):
                out.append({"type": "dir", "path": full})
                walk(full, depth + 1)
            else:
                if exts and os.path.splitext(e)[1].lower() not in exts:
                    continue
                try:
                    size = os.path.getsize(full)
                except Exception:  # noqa: BLE001
                    size = -1
                out.append({"type": "file", "path": full, "size": size})

    walk(dir, 1)
    return out


def batch_rename(dir: str, pattern: str, repl: str,
                 recursive: bool = False) -> Dict[str, Any]:
    """批量替换文件名中的子串。"""
    renamed = 0
    for root, _, files in os.walk(dir):
        for fn in files:
            new = fn.replace(pattern, repl)
            if new != fn:
                os.rename(os.path.join(root, fn), os.path.join(root, new))
                renamed += 1
        if not recursive:
            break
    return {"renamed": renamed}


def archive_create(paths: List[str], out_zip: str) -> str:
    """把文件/目录打包成 zip。"""
    with zipfile.ZipFile(out_zip, "w", zipfile.ZIP_DEFLATED) as z:
        for p in paths:
            if os.path.isdir(p):
                for root, _, fnames in os.walk(p):
                    for fn in fnames:
                        full = os.path.join(root, fn)
                        z.write(full, arcname=os.path.relpath(full, os.path.dirname(p)))
            else:
                z.write(p, arcname=os.path.basename(p))
    return out_zip


def archive_extract(zip_path: str, out_dir: str) -> str:
    os.makedirs(out_dir, exist_ok=True)
    with zipfile.ZipFile(zip_path) as z:
        z.extractall(out_dir)
    return out_dir


def split_file(path: str, lines_per: int = 10000,
               out_dir: str = "split") -> Dict[str, Any]:
    """按行数切分大文本文件。"""
    os.makedirs(out_dir, exist_ok=True)
    parts, buf = 0, []
    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        for line in f:
            buf.append(line)
            if len(buf) >= lines_per:
                with open(os.path.join(out_dir, f"part_{parts + 1}.txt"),
                          "w", encoding="utf-8") as o:
                    o.writelines(buf)
                buf, parts = [], parts + 1
        if buf:
            with open(os.path.join(out_dir, f"part_{parts + 1}.txt"),
                      "w", encoding="utf-8") as o:
                o.writelines(buf)
            parts += 1
    return {"parts": parts, "out_dir": out_dir}


def merge_files(paths: List[str], out_path: str) -> str:
    """按顺序合并多个文本文件。"""
    with open(out_path, "w", encoding="utf-8") as o:
        for p in paths:
            with open(p, "r", encoding="utf-8", errors="ignore") as f:
                shutil.copyfileobj(f, o)
    return out_path
