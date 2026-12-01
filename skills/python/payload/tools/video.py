"""
视频处理模块（ffmpeg 封装）：视频信息、裁剪、拼接、转码、提取音频、抽帧、缩放、提取字幕。
需要系统安装 ffmpeg/ffprobe；缺失时函数会给出清晰报错。
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
from typing import Any, Dict, List, Optional


def _which(cmd: str) -> bool:
    return shutil.which(cmd) is not None


def _run(cmd: List[str]) -> subprocess.CompletedProcess:
    if not (_which("ffmpeg") or _which("ffprobe")):
        raise RuntimeError("未找到 ffmpeg/ffprobe，请先安装 ffmpeg")
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(r.stderr[-500:] or r.stdout[-500:])
    return r


def ffmpeg_available() -> bool:
    return _which("ffmpeg") and _which("ffprobe")


def video_info(path: str) -> Dict[str, Any]:
    """读取视频信息（时长/分辨率/编码/是否有音轨）。"""
    r = subprocess.run(
        ["ffprobe", "-v", "quiet", "-print_format", "json",
         "-show_format", "-show_streams", path],
        capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(r.stderr[-300:])
    data = json.loads(r.stdout)
    vs = next((s for s in data.get("streams", []) if s.get("codec_type") == "video"), {})
    has_audio = any(s.get("codec_type") == "audio" for s in data.get("streams", []))
    return {"path": path,
            "duration": round(float(data.get("format", {}).get("duration", 0) or 0), 2),
            "width": vs.get("width"), "height": vs.get("height"),
            "codec": vs.get("codec_name"), "has_audio": has_audio}


def trim_video(input_path: str, start: float, duration: float,
               out_path: str) -> str:
    """裁剪片段：从 start 秒起截 duration 秒。"""
    _run(["ffmpeg", "-y", "-ss", str(start), "-t", str(duration),
          "-i", input_path, "-c", "copy", out_path])
    return out_path


def concat_videos(paths: List[str], out_path: str) -> str:
    """拼接多个视频（同编码/分辨率时用 copy 最快）。"""
    list_file = out_path + ".txt"
    with open(list_file, "w", encoding="utf-8") as f:
        for p in paths:
            f.write(f"file '{os.path.abspath(p)}'\n")
    try:
        _run(["ffmpeg", "-y", "-f", "concat", "-safe", "0",
              "-i", list_file, "-c", "copy", out_path])
    finally:
        if os.path.exists(list_file):
            os.remove(list_file)
    return out_path


def transcode(input_path: str, out_path: str, codec: str = "libx264",
              crf: int = 23, preset: str = "medium") -> str:
    """转码/压缩。"""
    _run(["ffmpeg", "-y", "-i", input_path, "-c:v", codec,
          "-crf", str(crf), "-preset", preset, out_path])
    return out_path


def extract_audio(input_path: str, out_path: str = "audio.mp3") -> str:
    """提取音轨为 MP3。"""
    _run(["ffmpeg", "-y", "-i", input_path, "-vn",
          "-acodec", "libmp3lame", "-q:a", "2", out_path])
    return out_path


def extract_frames(input_path: str, out_dir: str = "frames",
                   fps: int = 1) -> Dict[str, Any]:
    """按指定帧率抽帧为图片。"""
    os.makedirs(out_dir, exist_ok=True)
    _run(["ffmpeg", "-y", "-i", input_path, "-vf", f"fps={fps}",
          os.path.join(out_dir, "frame_%04d.jpg")])
    n = len([f for f in os.listdir(out_dir) if f.startswith("frame_")])
    return {"out_dir": out_dir, "frames": n}


def resize_video(input_path: str, width: int = 0, height: int = 0,
                 out_path: str = "resized.mp4") -> str:
    """缩放视频（宽高至少给一个，保持比例）。"""
    if width and height:
        scale = f"{width}:{height}"
    elif width:
        scale = f"{width}:-2"
    else:
        scale = f"-2:{height}"
    _run(["ffmpeg", "-y", "-i", input_path, "-vf", f"scale={scale}", out_path])
    return out_path


def extract_subtitles(input_path: str, out_path: str = "subs.srt") -> str:
    """提取内嵌字幕。"""
    _run(["ffmpeg", "-y", "-i", input_path, out_path])
    return out_path
