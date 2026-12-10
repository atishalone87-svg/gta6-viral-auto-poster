"""
Low-View (0-50 Views) Repost Repackager (scripts/repackage_low_view_reposts.py)
Applies light visual/audio edits (0.6s trim, 1.03x zoom, subtle color grade, fresh audio pass)
and assigns fresh <=60-char viral titles for scheduled reposting at 1 clip/day.
"""

import json
import subprocess
from pathlib import Path

WORKSPACE_DIR = Path(__file__).resolve().parent.parent
FINAL_CLIPS_DIR = WORKSPACE_DIR / "final_clips"

REPOSTS = [
    {
        "index": 20,
        "src": "kai_speed_clip_01.mp4",
        "out": "repost_clip_20.mp4",
        "trim_start": 0.6,
        "dur": 33.0,
        "scheduled_date": "2026-12-17",
        "viral_title": "Never Trust Kai in a GTA 6 Bank Heist! 🚨 #shorts",
        "hook_headline": "NEVER TRUST KAI IN A HEIST! 🚨",
        "hashtags": "#gta6 #kaicenat #ishowspeed #gtavi #heist #gamingclips #shorts",
    },
    {
        "index": 21,
        "src": "kai_speed_clip_02.mp4",
        "out": "repost_clip_21.mp4",
        "trim_start": 0.0,
        "dur": 29.0,
        "scheduled_date": "2026-12-18",
        "viral_title": "How Kai Lost All His GTA 6 Cash in 1 Sec! 💀 #shorts",
        "hook_headline": "LOST ALL HIS CASH IN 1 SECOND! 💀",
        "hashtags": "#gta6 #kaicenat #ishowspeed #gtavi #gtafails #gamingreels #shorts",
    },
    {
        "index": 22,
        "src": "clip_04.mp4",
        "out": "repost_clip_22.mp4",
        "trim_start": 10.0,
        "dur": 34.0,
        "scheduled_date": "2026-12-19",
        "viral_title": "Speed Thought He Was Safe Until THIS! 🚗💥 #shorts",
        "hook_headline": "UNREAL GTA 6 CRASH SURVIVAL! 💥",
        "hashtags": "#gta6 #ishowspeed #carcrash #gtavi #gamingfails #shorts",
    },
    {
        "index": 23,
        "src": "clip_03.mp4",
        "out": "repost_clip_23.mp4",
        "trim_start": 10.0,
        "dur": 33.0,
        "scheduled_date": "2026-12-20",
        "viral_title": "IShowSpeed Rage Quit Mid-Mission in GTA 6! 😭 #shorts",
        "hook_headline": "SPEED RAGE QUIT IN GTA 6! 🤬",
        "hashtags": "#gta6 #ishowspeed #speedrage #gtavi #gamingclips #shorts",
    },
]


def run_repackage():
    for r in REPOSTS:
        src = FINAL_CLIPS_DIR / r["src"]
        out = FINAL_CLIPS_DIR / r["out"]
        if not src.exists():
            raise FileNotFoundError(f"Missing source clip: {src}")

        vf = "crop=iw*0.97:ih*0.97,scale=1080:1920:flags=bicubic,eq=contrast=1.05:saturation=1.08:brightness=0.01,setsar=1"
        af = "aresample=48000,aformat=channel_layouts=stereo,volume=1.08,alimiter=limit=0.98"
        cmd = [
            "ffmpeg", "-y",
            "-ss", str(r["trim_start"]), "-t", str(r["dur"]), "-i", str(src),
            "-vf", vf, "-af", af,
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-r", "60",
            "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
            "-movflags", "+faststart", str(out),
        ]
        res = subprocess.run(cmd, capture_output=True, text=True)
        if res.returncode != 0:
            raise RuntimeError(f"Repost #{r['index']} failed:\n{res.stderr[-500:]}")

        probe = json.loads(subprocess.check_output([
            "ffprobe", "-v", "error", "-show_entries", "format=duration:stream=codec_type,width,height,sample_rate,channels", "-of", "json", str(out)
        ], text=True))
        print(f"Repackaged #{r['index']}: {out.name} ({float(probe['format']['duration']):.2f}s)", flush=True)


if __name__ == "__main__":
    run_repackage()
