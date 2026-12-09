"""
Viral Reference Pipeline Engine (scripts/viral_reference_renderer.py)
Implements exact layouts from reference videos (video_1 to video_4):
  1. Dynamic Layout & Bottom Blur Safe-Zone:
     - Facecam layout (video_2 & video_4 style):
       * Top 45% (864px): Zoomed facecam
       * Center: Clean White Rounded Hook Card with bold black font (2-3 lines)
       * Bottom 40% (768px): Main 16:9 gameplay
       * Bottom 15% (288px): Gaussian Blur Safe-Zone (protects from YouTube Shorts/Reels UI)
     - Pure gameplay layout (video_1 style):
       * Centered 16:9 gameplay
       * Top clean bold white hook text
       * Bottom 18% (345px) dark blur safe-zone
  2. Important Moment Slow-Motion + Zoom Highlight:
     - 2.5s shocking/funny moment slowed to 0.5x speed (runs 5.0s)
     - 1.3x smooth Zoom-In focus + spotlight vignette (vignette=PI/4)
     - Synchronized impact sound (whoosh + boom/vine_boom bass drop)
  3. Length & High-Contrast Subtitles:
     - Duration strictly between 15s and 28s
     - Bold, high-contrast subtitles placed above the bottom safe-zone (MarginV=330)
"""

import os
import sys
import json
import shutil
import subprocess
from pathlib import Path
from typing import Dict, Any, List, Optional
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

WORKSPACE_DIR = Path(__file__).resolve().parent.parent
TEMP_WORK_DIR = WORKSPACE_DIR / "temp_work"
ASSETS_SFX_DIR = WORKSPACE_DIR / "assets" / "sfx"
FINAL_CLIPS_DIR = WORKSPACE_DIR / "final_clips"


def generate_white_rounded_hook_card(
    headline: str,
    output_path: Path,
    width: int = 980,
    height: int = 180,
    language: str = "en"
) -> Path:
    """
    Renders a clean White Rounded Hook Card (video_2 & video_4 style):
      - Rounded white box (width: 980, height: 180, radius: 28px)
      - Subtle elegant border outline
      - 2-3 lines of high-impact black bold text
    """
    output_path.parent.mkdir(parents=True, exist_ok=True)
    img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # 1. White rounded box with subtle drop shadow / border
    draw.rounded_rectangle(
        [(4, 4), (width - 4, height - 4)],
        radius=28,
        fill=(255, 255, 255, 252),
        outline=(210, 215, 222, 255),
        width=3
    )

    # 2. Select font
    font_path = r"C:\Windows\Fonts\ariblk.ttf"
    if language in ["hi", "mr"]:
        indic_font = r"C:\Windows\Fonts\NirmalaB.ttf"
        if os.path.exists(indic_font):
            font_path = indic_font
    if not os.path.exists(font_path):
        font_path = r"C:\Windows\Fonts\arial.ttf"

    # 3. Format into 2 or 3 lines
    raw_text = headline.strip()
    if "\n" in raw_text:
        display_lines = raw_text.split("\n")
    else:
        words = raw_text.split()
        if len(words) >= 6:
            mid = len(words) // 2
            display_lines = [" ".join(words[:mid]), " ".join(words[mid:])]
        else:
            display_lines = [raw_text]

    display_text = "\n".join(display_lines)

    # Font sizing
    font_size = 40 if len(display_lines) <= 2 and len(display_text) <= 50 else 34
    try:
        font = ImageFont.truetype(font_path, font_size)
    except Exception:
        font = ImageFont.load_default()

    bbox = draw.textbbox((0, 0), display_text, font=font, align="center")
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    tx = (width - tw) // 2
    ty = (height - th) // 2 - 4
    draw.text((tx, ty), display_text, font=font, fill=(15, 18, 24), align="center")

    img.save(str(output_path), format="PNG")
    return output_path


def create_high_contrast_karaoke_ass(
    words: List[Dict[str, Any]],
    output_ass: Path,
    clip_dur: float,
    language: str = "en"
):
    """
    Generates high-contrast ASS subtitles positioned safely ABOVE the bottom safe-zone:
      - MarginV = 330 (measured from bottom, places subtitles around y=1520-1560)
      - Font: Arial Black, Size 62, Bold 1
      - Primary: White (&H00FFFFFF), Active Word: Vivid Yellow (&H0000FFFF)
      - Thick black outline (4.5px) and shadow (2.5px) for maximum readability
    """
    output_ass.parent.mkdir(parents=True, exist_ok=True)
    font_name = "Nirmala UI" if language in ["hi", "mr"] else "Arial Black"

    lines = [
        "[Script Info]",
        "ScriptType: v4.00+",
        "PlayResX: 1080",
        "PlayResY: 1920",
        "WrapStyle: 0",
        "ScaledBorderAndShadow: yes",
        "",
        "[V4+ Styles]",
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
        f"Style: Default,{font_name},62,&H00FFFFFF,&H0000FFFF,&H00000000,&H80000000,-1,0,0,0,100,100,0,0,1,4.5,2.5,2,40,40,330,1",
        "",
        "[Events]",
        "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"
    ]

    def fmt_time(t: float) -> str:
        s = max(0.0, t)
        h = int(s // 3600)
        m = int((s % 3600) // 60)
        sec = s % 60
        return f"{h:01d}:{m:02d}:{sec:05.2f}"

    # Group words into 3-5 word chunks
    chunk_size = 4
    for i in range(0, len(words), chunk_size):
        chunk = words[i:i + chunk_size]
        if not chunk:
            continue
        c_start = chunk[0]["start"]
        c_end = chunk[-1]["end"]
        if c_end > clip_dur:
            c_end = clip_dur
        if c_end <= c_start:
            c_end = c_start + 1.2

        text_parts = []
        for w in chunk:
            dur_cs = max(10, int((w["end"] - w["start"]) * 100))
            text_parts.append(f"{{\\k{dur_cs}}}{w['word']}")
        full_line = " ".join(text_parts)

        lines.append(f"Dialogue: 0,{fmt_time(c_start)},{fmt_time(c_end)},Default,,0,0,0,,{full_line}")

    output_ass.write_text("\n".join(lines), encoding="utf-8")
    return output_ass


def render_slowmo_highlight_cut(
    raw_video: Path,
    t_start: float,
    hl_start: float,
    hl_end: float,
    t_end: float,
    output_merged: Path,
    slow_factor: float = 0.5,
    zoom_factor: float = 1.30
) -> float:
    """
    Extracts raw footage and splits into 3 parts:
      Part 1: t_start to hl_start (normal speed)
      Part 2: hl_start to hl_end (slowed by slow_factor, zoomed by zoom_factor, vignette spotlight)
      Part 3: hl_end to t_end (normal speed)
    Seamlessly concats them and mixes impact sound into Part 2.
    Returns total merged duration in seconds.
    """
    output_merged.parent.mkdir(parents=True, exist_ok=True)
    temp_dir = output_merged.parent / f"_slm_{os.getpid()}"
    temp_dir.mkdir(parents=True, exist_ok=True)

    dur1 = max(0.5, hl_start - t_start)
    dur_hl = max(1.5, hl_end - hl_start)
    dur3 = max(0.5, t_end - hl_end)

    p1 = temp_dir / "p1.mp4"
    p2 = temp_dir / "p2.mp4"
    p3 = temp_dir / "p3.mp4"

    # Part 1: Normal speed
    cmd1 = [
        "ffmpeg", "-y",
        "-ss", str(t_start),
        "-t", str(dur1),
        "-i", str(raw_video),
        "-c:v", "libx264", "-preset", "ultrafast", "-crf", "20",
        "-c:a", "aac", "-ar", "48000", "-b:a", "192k",
        str(p1)
    ]
    subprocess.run(cmd1, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    # Part 2: Slow-mo (0.5x = 2x PTS), 1.3x zoom crop, vignette spotlight + whoosh/impact mix
    pts_mult = 1.0 / slow_factor
    vf2 = (
        f"setpts={pts_mult:.2f}*PTS,"
        f"scale=iw*{zoom_factor:.2f}:ih*{zoom_factor:.2f},"
        f"crop=iw/{zoom_factor:.2f}:ih/{zoom_factor:.2f},"
        f"vignette=PI/4,fps=60"
    )
    af2 = f"atempo={slow_factor:.2f}"

    boom_sfx = ASSETS_SFX_DIR / "boom.wav"
    whoosh_sfx = ASSETS_SFX_DIR / "whoosh.wav"

    if boom_sfx.exists() and whoosh_sfx.exists():
        filter_complex2 = (
            f"[0:v]{vf2}[v2];"
            f"[0:a]{af2}[a_slow];"
            f"[1:a]adelay=50|50,volume=0.35[a_whoosh];"
            f"[2:a]adelay=150|150,volume=0.45[a_boom];"
            f"[a_slow][a_whoosh][a_boom]amix=inputs=3:duration=first[a2]"
        )
        cmd2 = [
            "ffmpeg", "-y",
            "-ss", str(hl_start),
            "-t", str(dur_hl),
            "-i", str(raw_video),
            "-i", str(whoosh_sfx),
            "-i", str(boom_sfx),
            "-filter_complex", filter_complex2,
            "-map", "[v2]",
            "-map", "[a2]",
            "-c:v", "libx264", "-preset", "ultrafast", "-crf", "20",
            "-c:a", "aac", "-ar", "48000", "-b:a", "192k",
            str(p2)
        ]
    else:
        cmd2 = [
            "ffmpeg", "-y",
            "-ss", str(hl_start),
            "-t", str(dur_hl),
            "-i", str(raw_video),
            "-vf", vf2,
            "-af", af2,
            "-c:v", "libx264", "-preset", "ultrafast", "-crf", "20",
            "-c:a", "aac", "-ar", "48000", "-b:a", "192k",
            str(p2)
        ]
    subprocess.run(cmd2, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    # Part 3: Normal speed
    cmd3 = [
        "ffmpeg", "-y",
        "-ss", str(hl_end),
        "-t", str(dur3),
        "-i", str(raw_video),
        "-c:v", "libx264", "-preset", "ultrafast", "-crf", "20",
        "-c:a", "aac", "-ar", "48000", "-b:a", "192k",
        str(p3)
    ]
    subprocess.run(cmd3, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    # Concat
    concat_txt = temp_dir / "concat.txt"
    with open(concat_txt, "w") as f:
        f.write(f"file '{p1.name}'\nfile '{p2.name}'\nfile '{p3.name}'\n")

    cmd_concat = [
        "ffmpeg", "-y",
        "-f", "concat",
        "-safe", "0",
        "-i", str(concat_txt),
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "19",
        "-c:a", "aac", "-b:a", "192k",
        str(output_merged)
    ]
    subprocess.run(cmd_concat, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    # Clean intermediate chunk files
    shutil.rmtree(temp_dir, ignore_errors=True)

    # Get total merged duration
    cap = cv2.VideoCapture(str(output_merged))
    fps = cap.get(cv2.CAP_PROP_FPS) or 60.0
    frames = cap.get(cv2.CAP_PROP_FRAME_COUNT)
    cap.release()
    total_dur = frames / fps if fps > 0 else (dur1 + (dur_hl * pts_mult) + dur3)
    return total_dur


def render_viral_split_screen_short(
    source_cut: Path,
    hook_card_img: Path,
    ass_subtitles: Path,
    output_path: Path,
    has_facecam: bool = True
) -> Path:
    """
    Renders 1080x1920 vertical Short matching reference videos (video_2 & video_4):
      - Top 45% (864px): Zoomed facecam
      - Center: Clean White Rounded Hook Card (width 980, height 180) at y=774
      - Bottom 40% (768px): Main gameplay
      - Bottom 15% (288px): Gaussian blur background safe-zone
      - Subtitles: Positioned safely above the bottom blur safe-zone
    """
    output_path.parent.mkdir(parents=True, exist_ok=True)

    if has_facecam:
        v_filter = (
            "[0:v]crop=w=iw*0.35:h=ih*0.56:x=0:y=ih*0.32,scale=1080:864:flags=bicubic[top_facecam];"
            "[0:v]scale=270:192,boxblur=4:1,scale=1080:768,eq=brightness=-0.15[game_bg];"
            "[0:v]scale=1080:608:flags=bicubic[game_fg];"
            "[game_bg][game_fg]overlay=0:80[main_gameplay];"
            "[0:v]scale=270:72,boxblur=3:1,scale=1080:288,eq=brightness=-0.25[bot_safezone];"
            "[top_facecam][main_gameplay][bot_safezone]vstack=inputs=3[v_base];"
            "[1:v]scale=980:180[card];"
            "[v_base][card]overlay=50:774,setsar=1[v_layout];"
            f"[v_layout]ass={ass_subtitles.name}[vout]"
        )
    else:
        # Pure gameplay centered (video_1 style)
        v_filter = (
            "[0:v]scale=270:152,boxblur=5:2,scale=1080:1920,eq=brightness=-0.25[v_bg];"
            "[0:v]scale=1080:608:flags=bicubic[v_fg];"
            "[v_bg][v_fg]overlay=0:656[v_center];"
            "[1:v]scale=980:180[card];"
            "[v_center][card]overlay=50:200,setsar=1[v_layout];"
            f"[v_layout]ass={ass_subtitles.name}[vout]"
        )

    cmd = [
        "ffmpeg", "-y",
        "-i", str(source_cut.resolve()),
        "-i", str(hook_card_img.resolve()),
        "-filter_complex", v_filter,
        "-map", "[vout]",
        "-map", "0:a?",
        "-c:v", "libx264",
        "-preset", "veryfast",
        "-crf", "19",
        "-r", "60",
        "-c:a", "aac",
        "-b:a", "192k",
        "-fps_mode", "cfr",
        str(output_path.resolve())
    ]

    working_dir = ass_subtitles.parent
    proc = subprocess.run(cmd, cwd=str(working_dir), capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError(f"FFmpeg render failed:\n{proc.stderr[-1000:]}")

    return output_path
