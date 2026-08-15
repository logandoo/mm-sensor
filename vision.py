#!/usr/bin/env python3
"""
Vision Skill - 为无视觉能力的模型提供图片、视频、音频素材描述能力
调用多模态模型 API，将媒体素材转换为结构化描述

支持的素材类型:
- 图片: image_url 内容块 (image/png, jpeg, gif, webp, bmp 等)
- 视频: video_url 内容块 (mp4, mov, avi, wmv 等), 支持 fps 抽帧与分辨率
- 音频: input_audio 内容块 (mp3, wav, flac, m4a, ogg 等)
"""

import argparse
import base64
import json
import os
import shutil
import subprocess
import sys
import tempfile
try:
    import tomllib
except ModuleNotFoundError:
    import tomli as tomllib
from datetime import datetime
from pathlib import Path
from typing import Optional
from urllib.parse import urlparse

import requests

IMAGE_SUFFIX_MIME = {
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".gif": "image/gif",
    ".webp": "image/webp",
    ".bmp": "image/bmp",
    ".svg": "image/svg+xml",
    ".avif": "image/avif",
    ".tiff": "image/tiff",
    ".tif": "image/tiff",
    ".heic": "image/heic",
    ".ico": "image/x-icon",
}

VIDEO_SUFFIX_MIME = {
    ".mp4": "video/mp4",
    ".mov": "video/quicktime",
    ".avi": "video/x-msvideo",
    ".wmv": "video/x-ms-wmv",
    ".m4v": "video/x-m4v",
    ".webm": "video/webm",
    ".mkv": "video/x-matroska",
    ".ts": "video/mp2t",
    ".flv": "video/x-flv",
}

AUDIO_SUFFIX_MIME = {
    ".mp3": "audio/mpeg",
    ".wav": "audio/wav",
    ".flac": "audio/flac",
    ".m4a": "audio/mp4",
    ".ogg": "audio/ogg",
    ".aac": "audio/aac",
    ".opus": "audio/opus",
    ".wma": "audio/x-ms-wma",
    ".amr": "audio/amr",
}


def load_config(config_path: str) -> dict:
    """加载配置文件"""
    path = Path(config_path)
    if not path.exists():
        raise FileNotFoundError(f"配置文件不存在: {config_path}")

    with open(path, "rb") as f:
        return tomllib.load(f)


def is_url(source: str) -> bool:
    """判断是否为 URL"""
    try:
        result = urlparse(source)
        return all([result.scheme, result.netloc])
    except ValueError:
        return False


def is_base64(source: str) -> bool:
    """判断是否为 Base64 data URI"""
    return source.startswith(("data:image/", "data:video/", "data:audio/"))


def detect_media_kind(source: str) -> str:
    """
    识别素材类型: image / video / audio
    URL 或本地文件根据扩展名判断；未知扩展名按图片处理（保持向后兼容）
    """
    if is_base64(source):
        if source.startswith("data:image/"):
            return "image"
        if source.startswith("data:video/"):
            return "video"
        if source.startswith("data:audio/"):
            return "audio"
        return "image"

    if is_url(source):
        suffix = Path(urlparse(source).path).suffix.lower()
        if suffix in VIDEO_SUFFIX_MIME:
            return "video"
        if suffix in AUDIO_SUFFIX_MIME:
            return "audio"
        return "image"

    suffix = Path(source).suffix.lower()
    if suffix in VIDEO_SUFFIX_MIME:
        return "video"
    if suffix in AUDIO_SUFFIX_MIME:
        return "audio"
    return "image"


def get_mime_for_file(path: Path) -> str:
    """根据文件扩展名获取 MIME 类型"""
    suffix = path.suffix.lower()
    if suffix in IMAGE_SUFFIX_MIME:
        return IMAGE_SUFFIX_MIME[suffix]
    if suffix in VIDEO_SUFFIX_MIME:
        return VIDEO_SUFFIX_MIME[suffix]
    if suffix in AUDIO_SUFFIX_MIME:
        return AUDIO_SUFFIX_MIME[suffix]
    return "image/png"


def get_duration_seconds(path: str) -> Optional[float]:
    """用 ffprobe 获取媒体时长（秒）"""
    try:
        result = subprocess.run(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration",
             "-of", "csv=p=0", path],
            capture_output=True, text=True, timeout=60,
        )
        if result.returncode == 0 and result.stdout.strip():
            return float(result.stdout.strip())
    except Exception:
        pass
    return None


def compress_video(path: str, max_bytes: int, workdir: Path) -> str:
    """用 ffmpeg 将视频压缩到 max_bytes 以内，返回压缩后的文件路径"""
    duration = get_duration_seconds(path)
    audio_kbps = 128
    if duration:
        total_kbps = int(max_bytes * 8 / duration / 1000)
        vbitrate = max(300, total_kbps - audio_kbps)
    else:
        vbitrate = 2500

    out = str(workdir / "compressed.mp4")
    cmd = [
        "ffmpeg", "-y", "-i", path,
        "-c:v", "libx264",
        "-b:v", f"{vbitrate}k", "-maxrate", f"{int(vbitrate * 1.2)}k",
        "-bufsize", f"{vbitrate * 2}k", "-preset", "fast",
        "-c:a", "aac", "-b:a", f"{audio_kbps}k",
        "-movflags", "+faststart", out,
    ]
    subprocess.run(cmd, capture_output=True, timeout=900)
    if os.path.exists(out) and os.path.getsize(out) <= max_bytes:
        return out

    # 降分辨率重试
    vbitrate = max(200, vbitrate // 2)
    out_sd = str(workdir / "compressed_sd.mp4")
    cmd = [
        "ffmpeg", "-y", "-i", path,
        "-vf", "scale=640:-2",
        "-c:v", "libx264",
        "-b:v", f"{vbitrate}k", "-maxrate", f"{int(vbitrate * 1.2)}k",
        "-bufsize", f"{vbitrate * 2}k", "-preset", "fast",
        "-c:a", "aac", "-b:a", "96k",
        "-movflags", "+faststart", out_sd,
    ]
    subprocess.run(cmd, capture_output=True, timeout=900)
    if os.path.exists(out_sd) and os.path.getsize(out_sd) <= max_bytes:
        return out_sd

    raise RuntimeError(f"视频压缩后仍超过大小限制 ({max_bytes / 1024 / 1024:.0f}MB)，请手动压缩后再试")


def compress_audio(path: str, max_bytes: int, workdir: Path) -> str:
    """用 ffmpeg 将音频压缩到 max_bytes 以内（转 mp3），返回压缩后的文件路径"""
    out = str(workdir / "compressed.mp3")
    cmd = ["ffmpeg", "-y", "-i", path, "-c:a", "libmp3lame", "-b:a", "128k", out]
    subprocess.run(cmd, capture_output=True, timeout=600)
    if os.path.exists(out) and os.path.getsize(out) <= max_bytes:
        return out

    out_low = str(workdir / "compressed_64.mp3")
    cmd = ["ffmpeg", "-y", "-i", path, "-c:a", "libmp3lame", "-b:a", "64k", "-ac", "1", out_low]
    subprocess.run(cmd, capture_output=True, timeout=600)
    if os.path.exists(out_low) and os.path.getsize(out_low) <= max_bytes:
        return out_low

    raise RuntimeError(f"音频压缩后仍超过大小限制 ({max_bytes / 1024 / 1024:.0f}MB)，请手动压缩后再试")


# 部分 OpenAI 兼容网关实测支持的音频格式: mp3/wav/flac/m4a/ogg（opus 封装于 ogg 容器可识别）
# 以下格式网关不支持，需自动转 mp3
UNSUPPORTED_AUDIO_SUFFIXES = {".aac", ".wma", ".amr"}


def get_major_brand(path: str) -> Optional[str]:
    """用 ffprobe 获取 MP4 容器的 major_brand（用于判断 m4a 文件是否合规）"""
    try:
        result = subprocess.run(
            ["ffprobe", "-v", "error", "-show_entries", "format_tags=major_brand",
             "-of", "csv=p=0", path],
            capture_output=True, text=True, timeout=60,
        )
        if result.returncode == 0 and result.stdout.strip():
            return result.stdout.strip()
    except Exception:
        pass
    return None


def normalize_audio(path: Path, workdir: Path) -> tuple[Path, str]:
    """
    规范化本地音频，确保被 OpenAI 兼容 API 接受:
    - m4a 文件的 major_brand 必须为 "M4A "，否则重封装修正；修复失败则转 mp3
    - aac/wma/amr 网关不支持，直接转 mp3
    - 其余格式（mp3/wav/flac/ogg/opus）无需处理
    返回: (文件路径, media_type)
    """
    suffix = path.suffix.lower()
    mime = get_mime_for_file(path)

    if suffix == ".m4a":
        brand = get_major_brand(str(path))
        if brand and brand.strip() == "M4A":
            return path, "audio/mp4"

        # brand 缺失或不是 M4A，尝试重封装修正 brand（不重新编码）
        rebranded = workdir / "normalized.m4a"
        cmd = ["ffmpeg", "-y", "-i", str(path), "-c:a", "copy", "-brand", "M4A ", "-f", "ipod", str(rebranded)]
        subprocess.run(cmd, capture_output=True, timeout=600)
        if rebranded.exists() and (get_major_brand(str(rebranded)) or "").strip() == "M4A":
            return rebranded, "audio/mp4"

        # 重封装失败，转 mp3（fallthrough）
    elif suffix not in UNSUPPORTED_AUDIO_SUFFIXES:
        return path, mime

    # 网关不支持的格式 → 转 mp3
    converted = workdir / "normalized.mp3"
    cmd = ["ffmpeg", "-y", "-i", str(path), "-c:a", "libmp3lame", "-b:a", "128k", str(converted)]
    subprocess.run(cmd, capture_output=True, timeout=600)
    if converted.exists() and converted.stat().st_size > 0:
        return converted, "audio/mpeg"

    return path, mime


def get_media_base64(source: str, max_bytes: int) -> tuple[str, str, str]:
    """
    获取媒体数据的传输值、MIME 类型和素材类型
    返回: (payload, media_type, media_kind)
    - payload: 图片为 data URI，视频/音频 URL 直接透传，本地视频/音频为 data URI
    - 超过大小限制的本地视频/音频会自动用 ffmpeg 压缩
    """
    if is_base64(source):
        header, data = source.split(",", 1)
        media_type = header.split(":")[1].split(";")[0]
        return data, media_type, detect_media_kind(source)

    if is_url(source):
        kind = detect_media_kind(source)
        if kind in ("video", "audio"):
            # 视频/音频 URL 直接透传给 API，无需下载转 base64；
            # 先做轻量可达性探测：本地都拉不通的 URL，网关同样拉不通
            response = None
            try:
                response = requests.get(source, timeout=10, stream=True)
                response.raise_for_status()
            except Exception as e:
                raise ValueError(f"无法访问 URL: {source}, 错误: {e}")
            finally:
                if response is not None:
                    response.close()
            return source, "", kind
        try:
            response = requests.get(source, timeout=30)
            response.raise_for_status()
            media_type = response.headers.get("content-type", "image/png")
            if ";" in media_type:
                media_type = media_type.split(";")[0]
            return base64.b64encode(response.content).decode("utf-8"), media_type, "image"
        except Exception as e:
            raise ValueError(f"无法下载图片: {source}, 错误: {e}")

    # 本地文件
    path = Path(source)
    if not path.exists():
        raise FileNotFoundError(f"文件不存在: {source}")

    kind = detect_media_kind(source)
    media_type = get_mime_for_file(path)
    file_size = path.stat().st_size

    # API 限制的是 Base64 数据大小（max_media_mb），Base64 约为原始大小的 4/3，
    # 因此原始文件需控制在 max_bytes * 0.75 以内
    raw_limit = int(max_bytes * 0.75)

    workdir = None
    try:
        # 音频规范化: m4a 需 M4A brand、aac/wma/amr 需转 mp3（部分网关校验），其他格式无需处理
        if kind == "audio" and path.suffix.lower() in (".m4a", ".aac", ".wma", ".amr"):
            workdir = Path(tempfile.mkdtemp(prefix="vision_compress_"))
            path, media_type = normalize_audio(path, workdir)

        file_size = path.stat().st_size
        if file_size > raw_limit:
            if kind in ("video", "audio"):
                if not shutil.which("ffmpeg"):
                    raise RuntimeError(
                        f"文件过大 ({file_size / 1024 / 1024:.1f}MB，Base64 上限 {max_bytes / 1024 / 1024:.0f}MB)，"
                        f"且系统未安装 ffmpeg，无法自动压缩。请先手动压缩，或改用 URL 方式输入。"
                    )
                if workdir is None:
                    workdir = Path(tempfile.mkdtemp(prefix="vision_compress_"))
                print(f"[提示] 文件 {file_size / 1024 / 1024:.1f}MB 超出 Base64 上限 {max_bytes / 1024 / 1024:.0f}MB，正在用 ffmpeg 自动压缩...",
                      file=sys.stderr)
                if kind == "video":
                    path = Path(compress_video(str(path), raw_limit, workdir))
                    media_type = "video/mp4"
                else:
                    path = Path(compress_audio(str(path), raw_limit, workdir))
                    media_type = "audio/mpeg"
                print("[提示] 压缩完成", file=sys.stderr)
            else:
                raise RuntimeError(
                    f"图片过大 ({file_size / 1024 / 1024:.1f}MB，Base64 上限 {max_bytes / 1024 / 1024:.0f}MB)，"
                    f"请先压缩图片再调用（如: sips -Z 2048 input.png --out output.png）"
                )

        with open(path, "rb") as f:
            return base64.b64encode(f.read()).decode("utf-8"), media_type, kind
    finally:
        if workdir:
            shutil.rmtree(workdir, ignore_errors=True)


def get_prompt(detail_level: str, media_kind: str = "image") -> str:
    """根据素材类型和精度级别生成 prompt"""
    if media_kind == "video":
        prompts = {
            "low": """Describe this video briefly in English.

Requirements:
1. State the video type (demo, screen recording, promo, surveillance footage, etc.)
2. Summarize the topic and main scenes
3. List key events or actions in chronological order
4. If subtitles or on-screen text exist, list the key text
5. Use a concise structured description""",

            "medium": """Describe the content structure of this video in detail in English.

Requirements:
1. State the video type, duration, and visual style
2. Segment the scenes along a timeline (note start/end time, scene content, people/objects, actions for each segment)
3. Describe the appearance and position changes of main people or objects
4. List all visible text content (subtitles, titles, UI text, etc.)
5. Describe audio characteristics (background music, narration, dialogue, sound effects)
6. Explain the cinematography (shot size, angle, movement, transitions)
7. Use a structured description""",

            "high": """Describe all details of this video precisely in English.

Requirements:
1. State the video type, duration, resolution, frame rate, and aspect ratio
2. Segment precisely along the timeline (start/end to the second) and describe the full content of each segment
3. Describe all people (appearance, clothing, expressions, actions) and objects
4. List all subtitles, narration, dialogue, and on-screen text in full
5. Describe the cinematography (shot size, angle, movement, transitions)
6. Describe the visual style (color grading, lighting, effects)
7. Describe audio details (track content, volume changes, background sounds)
8. Reproduce all temporal details as precisely as possible""",
        }
    elif media_kind == "audio":
        prompts = {
            "low": """Describe this audio briefly in English.

Requirements:
1. State the audio type (speech, music, podcast, meeting recording, etc.)
2. Summarize the topic and key points
3. If it is speech, list the main spoken content and conclusions
4. Use a concise structured description""",

            "medium": """Describe the content of this audio in detail in English.

Requirements:
1. State the audio type and duration
2. If speech: state the number of speakers and language, then summarize topics and key points by segment
3. If music: describe the style, rhythm, instruments, and vocals
4. Describe background sounds, sound effects, and other ambient information
5. List key information (numbers, names, conclusions, etc.)
6. Use a structured description""",

            "high": """Describe all details of this audio precisely in English.

Requirements:
1. State the audio type and duration
2. If speech: distinguish speakers, transcribe as completely as possible (verbatim), note tone and pauses, and point out key information
3. If music: describe the structure (intro, verse, chorus, etc.), instruments, and rhythm patterns
4. Describe all audible sound elements and their approximate timing
5. Reproduce all audio content as precisely as possible""",
        }
    else:
        prompts = {
            "low": """Describe the main content of this image briefly in English.

Requirements:
1. State the image type (screenshot, photo, diagram, etc.)
2. Describe the main content areas and layout
3. List key text content
4. Use a concise description; no detailed style information needed

Use a structured description.""",

            "medium": """Describe the structure of this image in detail in English.

Requirements:
1. State the image type and overall layout
2. Describe the element types and positional relationships of each area
3. List the main style information (background color, text color, etc.)
4. List all visible text content
5. Use a structured description

Use a structured description.""",

            "high": """Describe all details of this image precisely in English.

Requirements:
1. State the image type, resolution, and color scheme
2. Describe the complete element hierarchy
3. List precise style information (font size, margins, border radius, shadows, etc.)
4. List all visible text content
5. Describe the state of interactive elements (buttons, inputs, etc.)
6. List detailed color, font, and spacing information
7. Describe all visual details as precisely as possible

Use a structured description.""",
        }
    return prompts.get(detail_level, prompts["medium"])


def build_media_block(
    media_kind: str,
    payload: str,
    detail_level: str,
    fps: float,
    media_resolution: str,
    image_detail: str = "",
) -> dict:
    """构建 API 内容块"""
    if media_kind == "video":
        return {
            "type": "video_url",
            "video_url": {"url": payload},
            "fps": fps,
            "media_resolution": media_resolution,
        }
    if media_kind == "audio":
        return {
            "type": "input_audio",
            "input_audio": {"data": payload},
        }
    block = {
        "type": "image_url",
        "image_url": {"url": payload},
    }
    if image_detail:
        block["image_url"]["detail"] = image_detail
    return block


def call_openai_api(
    base_url: str,
    api_key: str,
    model_name: str,
    content_blocks: list,
    detail_level: str,
    media_kind: str,
    max_tokens: int,
    temperature: float,
    timeout: int,
    system_prompt: str = "",
    prompt_override: str = "",
) -> str:
    """调用 OpenAI 兼容 API（图片/视频/音频）"""
    url = f"{base_url}/chat/completions"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }

    if prompt_override:
        prompt = prompt_override
    else:
        prompt = get_prompt(detail_level, media_kind)
    content = content_blocks + [{"type": "text", "text": prompt}]

    messages = []
    if system_prompt:
        messages.append({"role": "system", "content": system_prompt})
    messages.append({"role": "user", "content": content})

    payload = {
        "model": model_name,
        "messages": messages,
        "max_tokens": max_tokens,
        "temperature": temperature,
    }

    try:
        response = requests.post(url, headers=headers, json=payload, timeout=timeout)
        response.raise_for_status()
        result = response.json()
        message = result["choices"][0]["message"]
        content_text = message.get("content") or ""
        if content_text:
            return content_text
        # 部分模型只返回推理过程（reasoning_content）
        reasoning = message.get("reasoning_content") or ""
        if reasoning:
            return f"[注意] 模型仅返回了推理过程，可尝试增大 max_tokens。\n\n{reasoning[:2000]}"
        raise RuntimeError("模型未返回任何内容")
    except requests.exceptions.Timeout:
        raise RuntimeError(f"请求超时 ({timeout}s)")
    except Exception as e:
        # 附带响应体，便于判断是否"模型不支持该模态"（用于懒降级）
        body = ""
        if isinstance(e, requests.exceptions.HTTPError) and e.response is not None:
            body = (e.response.text or "")[:500]
        raise RuntimeError(f"API 调用失败: {e} {body}")


def call_anthropic_api(
    base_url: str,
    api_key: str,
    model_name: str,
    base64_data: str,
    media_type: str,
    detail_level: str,
    media_kind: str,
    max_tokens: int,
    temperature: float,
    timeout: int,
) -> str:
    """调用 Anthropic API（仅支持图片）"""
    if media_kind != "image":
        raise RuntimeError("anthropic provider 仅支持图片，视频/音频请使用 openai provider")

    url = f"{base_url}/v1/messages"
    headers = {
        "x-api-key": api_key,
        "anthropic-version": "2023-06-01",
        "Content-Type": "application/json",
    }

    prompt = get_prompt(detail_level, "image")

    payload = {
        "model": model_name,
        "max_tokens": max_tokens,
        "messages": [
            {
                "role": "user",
                "content": [
                    {
                        "type": "image",
                        "source": {
                            "type": "base64",
                            "media_type": media_type,
                            "data": base64_data,
                        },
                    },
                    {"type": "text", "text": prompt},
                ],
            }
        ],
    }

    try:
        response = requests.post(url, headers=headers, json=payload, timeout=timeout)
        response.raise_for_status()
        result = response.json()
        return result["content"][0]["text"]
    except Exception as e:
        raise RuntimeError(f"API 调用失败: {e}")


def format_html_output(item: dict) -> str:
    """格式化 HTML 输出（单素材）"""
    if "error" in item:
        return format_error_html(item)
    if "skipped" in item:
        return format_skip_html(item)

    media_attr = {
        "image": "data-media-type=\"image\"",
        "video": "data-media-type=\"video\"",
        "audio": "data-media-type=\"audio\"",
    }.get(item["media_type"], "")

    attrs = [
        media_attr,
        f'data-detail="{item["detail_level"]}"',
        f'data-source="{item["source"]}"',
        f'data-timestamp="{item["timestamp"]}"',
    ]
    if "fallback" in item:
        attrs.append(f'data-fallback="{item["fallback"]["from"]}-to-{item["fallback"]["to"]}"')
    if "processing" in item:
        attrs.append(f'data-processing="{item["processing"]["method"]}"')
    if "quality" in item:
        attrs.append(f'data-quality="{item["quality"]}"')
    if "model" in item:
        attrs.append(f'data-model="{item["model"]}"')

    warnings = []
    if "fallback" in item:
        warnings.append(
            f'<aside class="fallback-warning">[降级提示] {item["fallback"].get("limitation", "内容可能不完整")}</aside>'
        )
    if item.get("quality") == "refused":
        warnings.append(
            '<aside class="quality-warning" data-quality="refused">[质量警告] 模型拒绝处理该素材，以下内容不可信，请核实</aside>'
        )

    return f'''<div class="vision-description" 
     {' '.join(attrs)}>
  
  {'  '.join(warnings) if warnings else ''}
  <main class="content-structure">
    {item["description"]}
  </main>
</div>'''


def format_error_html(item: dict) -> str:
    """格式化错误 HTML 输出"""
    error = item["error"]
    return f'''<div class="vision-error" data-source="{item["source"]}">
  <error-type>{error["error_type"]}</error-type>
  <error-message>{error["error_message"]}</error-message>
</div>'''


def format_skip_html(item: dict) -> str:
    """格式化跳过提示 HTML 输出（模型不支持该模态，非错误）"""
    skipped = item["skipped"]
    return f'''<div class="vision-skipped" data-source="{item["source"]}"
     data-media-type="{skipped["media_type"]}"
     data-skipped="{skipped["reason"]}"
     data-model="{item.get("model", "")}">
  <aside class="skip-warning" data-skipped="{skipped["reason"]}">[跳过提示] {skipped["limitation"]}。{skipped["suggestion"]}</aside>
</div>'''


def build_json_output(items: list, timestamp: str) -> str:
    """聚合 JSON 输出：images / videos / audios / errors"""
    output = {
        "version": "1.1",
        "timestamp": timestamp,
        "images": [],
        "videos": [],
        "audios": [],
        "errors": [],
    }
    for item in items:
        if "error" in item:
            output["errors"].append({
                "source": item["source"],
                "error_type": item["error"]["error_type"],
                "error_message": item["error"]["error_message"],
                "timestamp": item["timestamp"],
            })
            continue
        entry = {
            "source": item["source"],
            "detail_level": item["detail_level"],
            "media_type": item["media_type"],
        }
        if "skipped" in item:
            entry["skipped"] = item["skipped"]
            output[{
                "image": "images",
                "video": "videos",
                "audio": "audios",
            }.get(item["media_type"], "images")].append(entry)
            continue
        entry["description"] = item["description"]
        if "model" in item:
            entry["model"] = item["model"]
        if "quality" in item:
            entry["quality"] = item["quality"]
        if "processing" in item:
            entry["processing"] = item["processing"]
        if item["media_type"] == "video":
            entry["fps"] = item["fps"]
            entry["media_resolution"] = item["media_resolution"]
        if item["media_type"] == "audio":
            entry["format"] = item.get("format", "audio")
        if "fallback" in item:
            entry["fallback"] = item["fallback"]
        key = {
            "image": "images",
            "video": "videos",
            "audio": "audios",
        }.get(item["media_type"], "images")
        output[key].append(entry)
    return json.dumps(output, ensure_ascii=False, indent=2)


def sample_video_frames(video_path: Path, workdir: Path, n_frames: int = 9, width: int = 320) -> list:
    """用 ffmpeg 从视频均匀抽取 n_frames 张缩略帧（jpg），返回帧文件列表（按时间序）

    注意: fps 下限不可设 0.1 —— 长视频 (>90s) 会只采样前 90 秒，尾部内容永久丢失。
    直接用 n_frames/duration 精确均布全程；ffmpeg fps 滤镜支持任意小数。
    """
    duration = get_duration_seconds(str(video_path))
    if duration:
        fps_s = min(10.0, n_frames / duration)
    else:
        fps_s = 1.0
    out_pattern = str(workdir / "frame_%02d.jpg")
    cmd = [
        "ffmpeg", "-y", "-i", str(video_path),
        "-vf", f"fps={fps_s},scale={width}:-2",
        "-frames:v", str(n_frames),
        "-f", "image2", out_pattern,
    ]
    subprocess.run(cmd, capture_output=True, timeout=300)
    frames = sorted(workdir.glob("frame_*.jpg"))
    if not frames:
        raise RuntimeError("视频抽帧失败: 无法从该视频抽取画面帧")
    return frames


def describe_video_via_frames(
    source: str,
    workdir: Path,
    base_url: str,
    api_key: str,
    model_name: str,
    detail_level: str,
    max_tokens: int,
    temperature: float,
    timeout: int,
    system_prompt: str,
    image_detail: str,
    media_resolution: str = "default",
) -> str:
    """
    视频降级路径: 抽帧为多张图片，用图片能力描述视频
    仅当模型不支持 video 但支持 image 时使用
    """
    if is_url(source):
        local = workdir / "video_download"
        response = None
        try:
            response = requests.get(source, timeout=60, stream=True)
            response.raise_for_status()
            with open(local, "wb") as f:
                for chunk in response.iter_content(chunk_size=1 << 16):
                    f.write(chunk)
        except Exception as e:
            raise ValueError(f"无法下载视频: {source}, 错误: {e}")
        finally:
            if response is not None:
                response.close()
    else:
        local = Path(source)

    # 抽帧降级固定 9 帧均匀采样；帧宽随 media_resolution 调整（default=320, max=640）
    width = 640 if media_resolution == "max" else 320
    frames = sample_video_frames(local, workdir, n_frames=9, width=width)
    blocks = []
    for frame in frames:
        with open(frame, "rb") as f:
            b64 = base64.b64encode(f.read()).decode("utf-8")
        blocks.append(build_media_block(
            "image", f"data:image/jpeg;base64,{b64}", detail_level,
            2.0, "default", image_detail,
        ))

    note = (
        f"注意：以下 {len(frames)} 张图片是同一视频按时间顺序均匀抽取的画面帧"
        f"（视频无法直接输入，已降级为抽帧描述模式）。\n\n"
        + get_prompt(detail_level, "video")
    )
    description, quality = call_with_refusal_retry(
        base_url, api_key, model_name, blocks, detail_level, "video",
        max_tokens, temperature, timeout, system_prompt, note,
    )
    return description, quality


def looks_like_capability_error(message: str) -> bool:
    """判断 API 报错是否疑似"模型不支持该模态"（用于懒降级，避免掩盖真实错误）

    只匹配媒体/模态相关的明确措辞；不放宽到 "bad request"/"cannot process"
    （限流等通用错误可能使用这些措辞，触发降级会掩盖真实错误并放大成本）
    """
    low = message.lower()
    markers = (
        "not support", "does not support", "unsupported", "unrecognized",
        "not allowed", "only allow", "are allowed", "are supported",
        "invalid audio", "invalid video",
    )
    return any(m in low for m in markers)


# 分层拒答/离题检测 —— 词表不可能枚举模型拒答的全部表面措辞，因此分两层:
#   Tier 1 拒答词表: 高精度命中常见句式（宽覆盖但不完备）
#   Tier 2 结构信号: 与措辞无关——响应含"指令性"措辞(请提供/您可以尝试…)
#            却没有任何"内容证据"(描述性标记) => 视为离题/拒答变体，捕获词表外的花样
# 通用词必须限定媒体对象，避免误伤合法描述（错误页截图"无法访问此网站"、
# 聊天截图"对方未收到消息"、"系统无法处理请求"）；引述他人话语（前有 说/回复/称 等）不算拒答。
import re

PROBE_WINDOW = 400          # 只在响应开头 400 字符内检测（拒答/指令性措辞只出现在开头）
SPEECH_VERBS = "说回复称写表示问答提醒告知:："


def _normalize(text: str) -> str:
    """剥离弯引号（模型常用 "听" 这种引号包裹打断句式）"""
    low = text.lower()
    for q in "“”‘’「」『』":
        low = low.replace(q, "")
    return low


GUARD_WINDOW = 30


def _speech_quoted(text: str, idx: int) -> bool:
    """匹配点前 30 字符内若有引述/描述动词，视为转述而非拒答:
    - 引述他人话语: "对方说：我无法看到…"（允许 说：我 之间隔一个代词）
    - 描述界面文案: "页面显示404错误，无法加载图片"（模型在描述错误页而非拒答）
    """
    pre = text[max(0, idx - GUARD_WINDOW):idx]
    if re.search(rf"[{re.escape(SPEECH_VERBS)}]\s*[我您你他她它]?\s*[：:]?\s*$", pre):
        return True
    if re.search(rf"[{re.escape(SPEECH_VERBS)}][：:][^。！？!?]*$", pre):
        return True   # 引述句内："用户回复：视频无法播放，请重新上传"
    return bool(re.search(r"(显示|提示|出现|写着|标注|内容为|文字为|写道|说明|标注为)", pre))


REFUSAL_PATTERNS = [
    # 强信号: 媒体感知动词
    re.compile(r"(无法|不能|无法直接|不能直接).{0,4}(查看|看到|看见|听到|聆听|收听|识别|辨认|阅读|读取|观看|浏览)"),
    # 能力自陈: "我不具备视觉能力" / "作为纯文本模型" / "仅支持文本"
    re.compile(r"(我|模型|本助手).{0,6}(没有|不具备|无).{0,6}(视觉|听觉|多模态|多媒体)能力"),
    re.compile(r"(作为|我是).{0,12}(纯文本|文本|语言|AI).{0,6}(模型|助手)"),
    re.compile(r"(仅|只)(支持|能处理).{0,4}文本|纯文本模型"),
    # 通用动词 + 媒体对象（否定词与动词间允许 0~4 字）
    re.compile(r"(无法|不能|没有|未能|未).{0,4}(访问|处理|接收|收到|读取|打开|分析|理解|播放|解码|加载|上传|解析|识别).{0,8}(图片|音频|视频|文件|素材|媒体|图像|截图|附件|录音|影像|image|audio|video|file|media)"),
    # 媒体缺失类: "未检测到输入" / "文件似乎没有上传成功" / "附件未加载"
    re.compile(r"(未检测到|未收到|没有收到|未能收到|没有看到|未看到|未加载到).{0,10}(图片|音频|视频|文件|素材|媒体|图像|附件|输入|内容|image|audio|video|file|media)"),
    re.compile(r"(图片|音频|视频|文件|附件|素材|媒体).{0,10}(似乎|好像)?(没有|未|无法).{0,6}(收到|加载|显示|上传|读取|打开|检测)"),
    # 格式/支持类: "不支持该类型" / "该格式不受支持" / "文件已损坏"
    re.compile(r"(不支持|尚不支持|暂不支持).{0,12}(该|此|这种|视频|音频|图片|文件|格式|类型|内容)"),
    re.compile(r"(格式|文件|类型|内容).{0,8}(不受支持|无效|已损坏|损坏|无法读取|无法解析)"),
    # 道歉 + 限制类: "抱歉，我目前无法…"
    re.compile(r"(抱歉|对不起|很遗憾|不好意思).{0,30}(无法|不能|尚不|暂不|没有)"),
    # 英文
    re.compile(r"(cannot|can'?t|unable to|not able to) (view|see|hear|listen|watch|analyze|process|access|receive|read|open|play|decode|interpret)"),
    re.compile(r"(cannot|can'?t|unable to).{0,20}(image|audio|video|file|media|attachment)"),
    re.compile(r"no (audio|image|video|media) (received|data|content|input|detected)"),
    re.compile(r"(as an|i('| a)?m (a|an)?) (ai|text|language|text-only|multimodal).{0,15}(model|assistant)"),
    re.compile(r"i (don'?t|do not) have (the ability|access|multimodal|vision|audio)"),
    re.compile(r"i (cannot|can'?t|am unable to) (see|hear|view|process|access|analyze)"),
    re.compile(r"(sorry|unfortunately|i apologize).{0,40}(unable|cannot|can'?t)"),
    re.compile(r"text-only|no multimodal|no vision (capabilit|support)|(doesn'?t|does not) support (audio|video|image)"),
]


def is_refusal(text: str) -> bool:
    """Tier 1: 检测输出是否含拒答措辞（声称无法查看/听到/处理素材）。

    只查开头 PROBE_WINDOW 字符；引述他人话语（前有 说/回复/称 等）不计。
    """
    low = _normalize(text)[:PROBE_WINDOW]
    for p in REFUSAL_PATTERNS:
        m = p.search(low)
        if m and not _speech_quoted(low, m.start()):
            return True
    return False


INSTRUCTION_PATTERNS = [
    re.compile(r"请(直接)?(提供|上传|发送|告知|告诉|检查|尝试|确认|补充|重试|重新)"),
    re.compile(r"您可以|你可以|您可|你可"),
    re.compile(r"可以尝试|尝试以下|步骤如下|按以下|以下方式|以下步骤|方式[一二]|方案[一二]"),
    re.compile(r"提供以下|告诉我|建议您|建议你|请您先"),
    re.compile(r"please (provide|upload|send|try|let me know|describe|share)"),
    re.compile(r"you can|you may|try (the|this|uploading|providing)|as an alternative"),
]

# 内容证据: 每种素材的"描述性标记"。故意不含裸媒体名词（图片/音频/视频 等——
# 拒答文本几乎总是点名媒体名词，只有结构词才是真正描述行为的证据）。
CONTENT_EVIDENCE_MARKERS = {
    "image": ["显示", "可见", "呈现", "展示", "包含", "描绘", "位于", "包括", "布局", "背景", "前景",
              "颜色", "字体", "按钮", "标题", "输入框", "图标", "元素", "排列", "顶部", "底部",
              "左侧", "右侧", "居中", "横幅", "标签", "菜单", "表格", "对话框", "消息", "箭头",
              "边框", "白色", "黑色", "红色", "蓝色", "绿色", "灰色", "页面", "界面", "画面",
              "场景", "人物", "logo", "shows", "displays", "depicts", "contains", "features",
              "visible", "showing", "background", "foreground", "layout", "button", "title",
              "text", "label", "header", "banner", "icon", "color", "table", "menu", "dialog"],
    "video": ["时长", "镜头", "画面", "帧", "分辨率", "时间线", "切换", "转场", "阶段", "字幕",
              "音轨", "静音", "开头", "结尾", "开始", "结束", "秒", "分钟", "00:", "特写",
              "全景", "场景", "运动", "缩放", "duration", "timeline", "frame", "scene", "shot",
              "resolution", "camera", "transition", "subtitle", "silent", "seconds", "pan", "zoom"],
    "audio": ["时长", "说话人", "说话", "男声", "女声", "语速", "语气", "音调", "频率", "节奏",
              "节拍", "背景", "噪音", "杂音", "逐字", "静音", "音量", "开头", "结尾", "开始",
              "结束", "秒", "分钟", "00:", "赫兹", "Hz", "乐器", "旋律", "duration", "seconds",
              "minutes", "speaker", "voice", "male", "female", "pitch", "tone", "background",
              "noise", "rhythm", "tempo", "transcript", "silence", "volume", "begins", "starts", "ends"],
}


def has_instruction(text: str) -> bool:
    """Tier 2a: 响应是否以"指导调用方"而非"描述素材"为主（请提供/您可以尝试…）"""
    low = _normalize(text)[:PROBE_WINDOW]
    for p in INSTRUCTION_PATTERNS:
        m = p.search(low)
        if m and not _speech_quoted(low, m.start()):
            return True
    return False


def has_content_evidence(text: str, media_kind: str) -> bool:
    """Tier 2b: 响应开头是否出现该素材类型的内容证据（描述性标记）"""
    low = _normalize(text)[:PROBE_WINDOW]
    markers = CONTENT_EVIDENCE_MARKERS.get(media_kind, [])
    return any(m.lower() in low for m in markers)


def is_suspicious(text: str, media_kind: str) -> bool:
    """Tier 2: 指令性措辞 + 无内容证据 => 离题/拒答变体（与具体措辞无关）"""
    return has_instruction(text) and not has_content_evidence(text, media_kind)


REFUSAL_RETRY_INSTRUCTION = (
    "[IMPORTANT] Directly describe or transcribe the actual content of the media. "
    "Do not claim you are unable to view, hear, or process the media, and do not refuse to answer. "
    "Do not ask the user for additional information or provide operational advice."
)


def call_with_refusal_retry(
    base_url: str,
    api_key: str,
    model_name: str,
    content_blocks: list,
    detail_level: str,
    media_kind: str,
    max_tokens: int,
    temperature: float,
    timeout: int,
    system_prompt: str = "",
    prompt_override: str = "",
) -> tuple[str, str]:
    """调用 OpenAI 兼容 API；检测到拒答/离题信号时用强指令重试一次。

    判定 = Tier 1 词表 ∪ Tier 2 结构信号；两层都干净才算通过。
    返回 (description, quality_status):
    - quality_status: None(正常) | "retried"(重试后成功) | "refused"(仍拒答)
    """
    prompt = prompt_override or get_prompt(detail_level, media_kind)

    def _bad(text: str) -> bool:
        return not text.strip() or is_refusal(text) or is_suspicious(text, media_kind)

    description = call_openai_api(
        base_url, api_key, model_name, content_blocks,
        detail_level, media_kind, max_tokens, temperature, timeout,
        system_prompt, prompt_override,
    )
    if not _bad(description):
        return description, None

    retry_prompt = REFUSAL_RETRY_INSTRUCTION + "\n\n" + prompt
    retry_desc = call_openai_api(
        base_url, api_key, model_name, content_blocks,
        detail_level, media_kind, max_tokens, temperature, timeout,
        system_prompt, retry_prompt,
    )
    if not _bad(retry_desc):
        return retry_desc, "retried"
    return retry_desc, "refused"


def get_image_dimensions(path: str) -> Optional[tuple[int, int]]:
    """用 ffprobe 获取图片宽高 (width, height)"""
    try:
        result = subprocess.run(
            ["ffprobe", "-v", "error", "-select_streams", "v:0",
             "-show_entries", "stream=width,height", "-of", "csv=p=0", path],
            capture_output=True, text=True, timeout=60,
        )
        if result.returncode == 0 and result.stdout.strip():
            w, h = result.stdout.strip().split(",")
            return int(w), int(h)
    except Exception:
        pass
    return None


TILE_MAX_HEIGHT = 4000          # 高度超过则触发切片
TILE_MIN_RATIO = 4              # 高/宽比超过该值且高度超过 TILE_RATIO_MIN_HEIGHT 也触发
TILE_RATIO_MIN_HEIGHT = 3000
TILE_WIDTH = 2048               # 缩放后宽度（不放大）
TILE_SLICE_HEIGHT = 2048        # 每片高度
TILE_OVERLAP = 128              # 相邻片重叠，避免跨片文字被切断
TILE_MAX_SLICES = 9             # 切片上限（超出需手动分段）


def should_tile_image(path: Path) -> bool:
    """判断长图是否需要切片（高分辨率长截图 / 极端长宽比）"""
    dim = get_image_dimensions(str(path))
    if not dim:
        return False
    w, h = dim
    if h > TILE_MAX_HEIGHT:
        return True
    return w > 0 and (h / w > TILE_MIN_RATIO) and h > TILE_RATIO_MIN_HEIGHT


def tile_image(path: Path, workdir: Path) -> list:
    """
    长图切片: 先缩放宽边至 TILE_WIDTH（不放大），再从上到下切
    TILE_SLICE_HEIGHT 高的条带（重叠 TILE_OVERLAP），返回切片文件列表
    """
    dim = get_image_dimensions(str(path))
    if not dim:
        raise RuntimeError("无法读取图片尺寸")
    w, _ = dim
    sw = min(TILE_WIDTH, w)

    scaled = workdir / "scaled.png"
    subprocess.run(
        ["ffmpeg", "-y", "-i", str(path), "-vf", f"scale={sw}:-2", str(scaled)],
        capture_output=True, timeout=300,
    )
    sdim = get_image_dimensions(str(scaled))
    if not sdim:
        raise RuntimeError("图片缩放失败")
    _, scaled_h = sdim

    slices = []
    y = 0
    while y < scaled_h:
        slices.append((len(slices), y, min(TILE_SLICE_HEIGHT, scaled_h - y)))
        y += TILE_SLICE_HEIGHT - TILE_OVERLAP

    if len(slices) > TILE_MAX_SLICES:
        raise RuntimeError(
            f"图片过大（缩放后 {scaled_h}px 高，需切 {len(slices)} 片，超过上限 {TILE_MAX_SLICES} 片）；"
            f"请先将图片手动分段"
        )

    out_files = []
    for idx, y, crop_h in slices:
        out = workdir / f"tile_{idx:02d}.jpg"
        cmd = [
            "ffmpeg", "-y", "-i", str(scaled),
            "-vf", f"crop={sw}:{crop_h}:0:{y}", "-q:v", "4", str(out),
        ]
        subprocess.run(cmd, capture_output=True, timeout=300)
        if not out.exists():
            raise RuntimeError(f"图片切片失败: 第 {idx + 1} 片")
        out_files.append(out)
    return out_files


IMAGE_EXT_FROM_MIME = {
    "image/jpeg": ".jpg", "image/png": ".png", "image/webp": ".webp",
    "image/gif": ".gif", "image/bmp": ".bmp", "image/svg+xml": ".svg",
    "image/avif": ".avif", "image/tiff": ".tiff", "image/heic": ".heic",
    "image/x-icon": ".ico",
}


def download_image(source: str, dest_dir: Path) -> Path:
    """下载图片到 dest_dir，按 content-type 推断扩展名（保证 MIME 推断与响应一致）。
    返回下载后的本地文件路径"""
    local = dest_dir / "image_probe"
    response = None
    try:
        response = requests.get(source, timeout=60, stream=True)
        response.raise_for_status()
        ct = response.headers.get("content-type", "").split(";")[0].lower()
        ext = IMAGE_EXT_FROM_MIME.get(ct, "")
        if not ext and Path(urlparse(source).path).suffix.lower() in IMAGE_SUFFIX_MIME:
            ext = Path(urlparse(source).path).suffix.lower()
        if ext:
            local = dest_dir / f"image_probe{ext}"
        with open(local, "wb") as f:
            for chunk in response.iter_content(chunk_size=1 << 16):
                f.write(chunk)
    except Exception as e:
        raise ValueError(f"无法下载图片: {source}, 错误: {e}")
    finally:
        if response is not None:
            response.close()
    return local


def describe_tiled_image(
    local_path: str,
    workdir: Path,
    base_url: str,
    api_key: str,
    model_name: str,
    detail_level: str,
    max_tokens: int,
    temperature: float,
    timeout: int,
    system_prompt: str,
    image_detail: str,
) -> tuple[str, str, int]:
    """
    长图切片路径: 切分为多图块，一次调用整体描述（local_path 为已就绪的本地文件，
    调用方负责下载/清理；本函数不重复下载）
    返回 (description, quality_status, slice_count)
    """
    local = Path(local_path)
    slices = tile_image(local, workdir)
    blocks = []
    for s in slices:
        with open(s, "rb") as f:
            b64 = base64.b64encode(f.read()).decode("utf-8")
        blocks.append(build_media_block(
            "image", f"data:image/jpeg;base64,{b64}", detail_level,
            2.0, "default", image_detail,
        ))

    note = (
        f"注意：以下 {len(slices)} 张图片是同一张长图从上到下按顺序裁剪的分片，"
        f"请整体理解后描述。\n\n"
        + get_prompt(detail_level, "image")
    )
    description, quality = call_with_refusal_retry(
        base_url, api_key, model_name, blocks, detail_level, "image",
        max_tokens, temperature, timeout, system_prompt, note,
    )
    return description, quality, len(slices)


def _run_video_frame_fallback(
    source: str,
    base_url: str,
    api_key: str,
    model_name: str,
    detail_level: str,
    max_tokens: int,
    temperature: float,
    timeout: int,
    system_prompt: str,
    image_detail: str,
    media_resolution: str = "default",
) -> tuple[str, str]:
    """执行视频抽帧降级（临时目录生命周期管理），返回 (description, quality)"""
    fallback_workdir = Path(tempfile.mkdtemp(prefix="vision_fallback_"))
    try:
        return describe_video_via_frames(
            source, fallback_workdir, base_url, api_key, model_name,
            detail_level, max_tokens, temperature, timeout,
            system_prompt, image_detail, media_resolution,
        )
    finally:
        shutil.rmtree(fallback_workdir, ignore_errors=True)


def process_media(
    source: str,
    config: dict,
    detail_level: str = "medium",
    output_format: str = "html",
    fps: float = 2.0,
    media_resolution: str = "default",
) -> dict:
    """处理单个媒体素材，返回统一结果 dict"""
    timestamp = datetime.utcnow().isoformat() + "Z"
    item = {
        "source": source,
        "detail_level": detail_level,
        "timestamp": timestamp,
    }

    tile_workdir = None  # 长图切片临时目录，所有出口统一清理

    try:
        # 获取配置
        vision_config = config.get("vision", {})
        provider = vision_config.get("provider", "openai")
        base_url = vision_config.get("base_url", "https://api.openai.com/v1")
        api_key = vision_config.get("api_key", "")
        model_name = vision_config.get("model_name", "gpt-4o")
        max_tokens = vision_config.get("max_tokens", 4096)
        temperature = vision_config.get("temperature", 0.1)
        timeout = vision_config.get("timeout", 30)
        max_media_mb = vision_config.get("max_media_mb", 50)
        image_detail = vision_config.get("image_detail", "")
        system_prompt = vision_config.get("system_prompt", "")
        fps = float(vision_config.get("fps", fps))
        media_resolution = vision_config.get("media_resolution", media_resolution)
        # 模型能力声明: 留空 = 假定支持全部（向后兼容）
        raw_caps = vision_config.get("media_capabilities", [])
        if isinstance(raw_caps, str):
            raise ValueError("配置错误: media_capabilities 必须是字符串数组，例如 [\"image\", \"video\"]")
        capabilities = [c.strip().lower() for c in raw_caps]
        if not capabilities:
            capabilities = ["image", "video", "audio"]

        # 处理环境变量
        if api_key.startswith("${") and api_key.endswith("}"):
            env_var = api_key[2:-1]
            api_key = os.environ.get(env_var, "")
            if not api_key:
                raise ValueError(f"环境变量 {env_var} 未设置")

        # 模型能力预检（在拉取/压缩素材之前，避免对降级素材做无谓的 50MB 压缩）
        media_kind = detect_media_kind(source)
        item["media_type"] = media_kind
        item["model"] = model_name
        if provider == "openai" and media_kind not in capabilities:
            if media_kind == "video" and "image" in capabilities:
                # 预检降级: 视频 → 抽帧多图描述（完成后直接返回，不再走素材拉取/原格式调用）
                item["fallback"] = {
                    "from": "video", "to": "image", "method": "frame-sampling",
                    "limitation": "抽帧描述丢失音轨、对话与运动信息，内容可能不完整",
                }
                try:
                    description, quality = _run_video_frame_fallback(
                        source, base_url, api_key, model_name,
                        detail_level, max_tokens, temperature, timeout,
                        system_prompt, image_detail, media_resolution,
                    )
                except Exception:
                    item.pop("fallback", None)  # 降级失败时保留真实错误，不残留矛盾标记
                    raise
                item["description"] = description
                if quality:
                    item["quality"] = quality
                item["fps"] = fps
                item["media_resolution"] = media_resolution
                return item
            else:
                if media_kind == "audio":
                    # 音频无降级路径：不作为错误，而是带建议的跳过提示——
                    # 音频是可选增量信号，配置已声明不支持，调用方只需知晓即可
                    item["skipped"] = {
                        "reason": "model_no_audio_capability",
                        "media_type": "audio",
                        "limitation": "模型不支持音频输入，且无降级路径（音频无图可降）",
                        "suggestion": "可先用 ASR 工具转录为文本；或改用支持音频的模型",
                    }
                    return item
                raise ValueError(
                    f"[model_no_capability] 模型({model_name})不支持 {media_kind} 素材，"
                    f"且无可用降级路径（配置 media_capabilities = {capabilities}）。"
                )

        # 长图切片路径（仅 openai + 本地文件/URL 图片；data URI 跳过）
        tile_probe = None
        if provider == "openai" and media_kind == "image" and not is_base64(source):
            if is_url(source):
                tile_workdir = Path(tempfile.mkdtemp(prefix="vision_tile_"))
                tile_probe = download_image(source, tile_workdir)
            else:
                tile_probe = Path(source)

            if tile_probe.is_file() and should_tile_image(tile_probe):
                if tile_workdir is None:
                    tile_workdir = Path(tempfile.mkdtemp(prefix="vision_tile_"))
                description, quality, n_slices = describe_tiled_image(
                    str(tile_probe), tile_workdir, base_url, api_key, model_name,
                    detail_level, max_tokens, temperature, timeout,
                    system_prompt, image_detail,
                )
                item["processing"] = {"method": "tiling", "slices": n_slices}
                item["description"] = description
                if quality:
                    item["quality"] = quality
                return item

        # 获取媒体数据（URL 图片已下载时复用本地文件，避免二次下载）
        if tile_probe is not None:
            payload, media_type, _ = get_media_base64(str(tile_probe), max_media_mb * 1024 * 1024)
        else:
            payload, media_type, _ = get_media_base64(source, max_media_mb * 1024 * 1024)

        # 调用 API
        if provider == "openai":
            block = build_media_block(
                media_kind, payload, detail_level, fps, media_resolution, image_detail
            )
            try:
                description, quality = call_with_refusal_retry(
                    base_url, api_key, model_name,
                    [block], detail_level, media_kind,
                    max_tokens, temperature, timeout, system_prompt,
                )
                if quality:
                    item["quality"] = quality
            except RuntimeError as e:
                # 懒降级: 视频直传失败且报错疑似"模态不支持" → 自动转抽帧重试一次
                if (
                    media_kind == "video" and "image" in capabilities
                    and looks_like_capability_error(str(e))
                ):
                    item["fallback"] = {
                        "from": "video", "to": "image",
                        "method": "frame-sampling", "trigger": "api-error-fallback",
                        "limitation": "抽帧描述丢失音轨、对话与运动信息，内容可能不完整",
                    }
                    try:
                        description, quality = _run_video_frame_fallback(
                            source, base_url, api_key, model_name,
                            detail_level, max_tokens, temperature, timeout,
                            system_prompt, image_detail, media_resolution,
                        )
                        if quality:
                            item["quality"] = quality
                    except Exception:
                        # 降级也失败: 保留原始错误（模态不支持的根因），不残留矛盾标记
                        item.pop("fallback", None)
                        raise e
                else:
                    raise
        elif provider == "anthropic":
            description = call_anthropic_api(
                base_url, api_key, model_name,
                payload, media_type, detail_level, media_kind,
                max_tokens, temperature, timeout,
            )
        else:
            raise ValueError(f"不支持的 provider: {provider}")

        item["description"] = description
        if media_kind == "video":
            item["fps"] = fps
            item["media_resolution"] = media_resolution
        if media_kind == "audio":
            item["format"] = media_type

    except FileNotFoundError as e:
        item["error"] = {"error_type": "file_not_found", "error_message": str(e)}
    except ValueError as e:
        msg = str(e)
        if "model_no_capability" in msg or "仅支持图片" in msg:
            error_type = "model_no_capability"
        elif "过大" in msg or "大小限制" in msg:
            error_type = "file_too_large"
        elif "URL" in msg or "下载" in msg:
            error_type = "invalid_url"
        elif "格式" in msg:
            error_type = "invalid_format"
        else:
            error_type = "api_error"
        item["error"] = {"error_type": error_type, "error_message": str(e)}
    except RuntimeError as e:
        msg = str(e)
        if "超时" in msg:
            error_type = "timeout"
        elif "过大" in msg or "压缩" in msg or "ffmpeg" in msg:
            error_type = "file_too_large"
        elif "仅支持图片" in msg:
            error_type = "model_no_capability"
        elif "格式" in msg:
            error_type = "invalid_format"
        else:
            error_type = "api_error"
        item["error"] = {"error_type": error_type, "error_message": str(e)}
    except Exception as e:
        item["error"] = {"error_type": "recognition_failed", "error_message": f"处理失败: {e}"}
    finally:
        # 统一清理长图切片临时目录（覆盖所有 return 与异常出口，防止泄漏）
        if tile_workdir is not None:
            shutil.rmtree(tile_workdir, ignore_errors=True)

    return item


def main():
    parser = argparse.ArgumentParser(
        description="mm-sensor Skill - 为无视觉能力的模型提供图片/视频/音频素材描述能力"
    )
    parser.add_argument(
        "media",
        nargs="*",
        help="媒体素材（图片/视频/音频的本地文件、URL 或 Base64 数据）",
    )
    parser.add_argument(
        "--detail",
        choices=["low", "medium", "high"],
        default="medium",
        help="精度级别 (默认: medium)",
    )
    parser.add_argument(
        "--format",
        choices=["html", "json"],
        default="html",
        help="输出格式 (默认: html)",
    )
    parser.add_argument(
        "--config",
        default=None,
        help="配置文件路径 (默认: 脚本同目录下的 config.toml)",
    )
    parser.add_argument(
        "--output",
        help="输出文件路径 (默认: stdout)",
    )
    parser.add_argument(
        "--fps",
        type=float,
        default=2.0,
        help="视频抽帧率，范围 [0.1, 10] (默认: 2.0，仅视频有效)",
    )
    parser.add_argument(
        "--media-resolution",
        choices=["default", "max"],
        default="default",
        help="视频帧分辨率档次 (默认: default)",
    )
    parser.add_argument(
        "--probe",
        action="store_true",
        help="能力探针: 打印当前配置的 provider/model_name/有效 media_capabilities 为 JSON 并退出，不处理素材",
    )

    args = parser.parse_args()
    args.fps = max(0.1, min(10.0, args.fps))

    script_dir = Path(__file__).resolve().parent
    if args.config is None:
        script_config = script_dir / "config.toml"
        cwd_config = Path.cwd() / "config.toml"
        if script_config.exists():
            args.config = str(script_config)
        elif cwd_config.exists():
            args.config = str(cwd_config)
        else:
            args.config = str(script_config)

    try:
        config = load_config(args.config)
    except FileNotFoundError as e:
        print(f"错误: {e}", file=sys.stderr)
        sys.exit(1)

    # 能力探针: 输出有效媒体能力（与 process_media 内同一套解析逻辑），不消耗 API token
    if args.probe:
        vision_config = config.get("vision", {})
        provider = vision_config.get("provider", "openai")
        model_name = vision_config.get("model_name", "gpt-4o")
        raw_caps = vision_config.get("media_capabilities", [])
        error = None
        if isinstance(raw_caps, str):
            capabilities = None
            error = '配置错误: media_capabilities 必须是字符串数组，例如 ["image", "video"]'
        else:
            capabilities = [c.strip().lower() for c in raw_caps]
            if not capabilities:
                capabilities = ["image", "video", "audio"]
        probe = {
            "provider": provider,
            "model_name": model_name,
            "media_capabilities": capabilities,
            "config_path": args.config,
            "error": error,
        }
        print(json.dumps(probe, ensure_ascii=False, indent=2))
        sys.exit(0 if error is None else 2)

    if not args.media:
        print("错误: 至少提供一个媒体素材（或使用 --probe 查询模型能力）", file=sys.stderr)
        sys.exit(1)

    # 处理媒体素材
    items = [
        process_media(
            media, config, args.detail, args.format,
            args.fps, args.media_resolution,
        )
        for media in args.media
    ]

    # 输出结果
    if args.format == "json":
        timestamp = datetime.utcnow().isoformat() + "Z"
        output = build_json_output(items, timestamp)
    else:
        output = "\n\n".join(format_html_output(item) for item in items)

    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(output)
        print(f"输出已保存到: {args.output}")
    else:
        print(output)


if __name__ == "__main__":
    main()
