"""
16:9 Long-Form Compilation Builder (scripts/render_long_16x9.py)
Builds a 3m 40s (220s) 1920x1080 60fps YouTube & Facebook long-form video
from verified US/English GTA 6 action, shootout, heist, and Easter Egg moments.
"""

import json
import subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

WORKSPACE_DIR = Path(__file__).resolve().parent.parent
CAND_DIR = WORKSPACE_DIR / "temp_work" / "candidates"
TEMP_WORK_DIR = WORKSPACE_DIR / "temp_work"
FINAL_CLIPS_DIR = WORKSPACE_DIR / "final_clips"
ASSETS_SFX_DIR = WORKSPACE_DIR / "assets" / "sfx"

# 7 curated chapters (~31s each = 220s / 3m 40s total)
CHAPTERS = [
    {
        "label": "1. REAL UFO ABDUCTION (IShowSpeed)",
        "v_src": "c01_speed_ufo.mp4",
        "a_src": "c01_speed_ufo.mp4",
        "start": 0.5,
        "dur": 29.5,
        "gain": 1.25,
    },
    {
        "label": "2. 5-STAR SWAT AMBUSH WIPE (Kai Cenat)",
        "v_src": "c07_kai_speed_died.mp4",
        "a_src": "c07_kai_speed_died.mp4",
        "start": 4.0,
        "dur": 33.0,
        "gain": 1.60,
    },
    {
        "label": "3. SECRET ALIEN BUNKER LOCKDOWN",
        "v_src": "c02_speed_bunker.mp4",
        "a_src": "c02_speed_bunker.mp4",
        "start": 2.0,
        "dur": 33.5,
        "gain": 1.25,
    },
    {
        "label": "4. LOMBANK HEIST ESCAPE PANIC",
        "v_src": "c05_kai_speed_ambush.mp4",
        "a_src": "c05_kai_speed_ambush.mp4",
        "start": 4.0,
        "dur": 30.0,
        "gain": 1.75,
    },
    {
        "label": "5. DEMON RITUAL EASTER EGG",
        "v_src": "c04_speed_lockin.mp4",
        "a_src": "c04_speed_lockin.mp4",
        "start": 1.0,
        "dur": 31.0,
        "gain": 1.55,
    },
    {
        "label": "6. 4-STAR BANK VAULT SHOOTOUT",
        "v_src": "c10_kai_airsupport.mp4",
        "a_src": "c10_kai_airsupport.mp4",
        "start": 4.5,
        "dur": 31.5,
        "gain": 1.45,
    },
    {
        "label": "7. 26-SECOND $1M FINALE CLUTCH",
        "v_src": "c08_kai_speed_20sec.mp4",
        "a_src": "../c08_full_audio.m4a",
        "start": 6.5,
        "dur": 31.5,
        "gain": 1.45,
    },
]


def make_chapter_banner(text: str, out_png: Path):
    w, h = 760, 68
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    dr.rounded_rectangle([0, 0, w - 1, h - 1], radius=16, fill=(15, 23, 42, 225), outline=(225, 29, 72, 255), width=3)
    font = ImageFont.truetype("C:/Windows/Fonts/seguibl.ttf", 28)
    dr.text((w // 2, h // 2), text, font=font, fill=(255, 255, 255, 255), anchor="mm")
    im.save(out_png)


def render_long_video():
    seg_dir = TEMP_WORK_DIR / "long_segs"
    seg_dir.mkdir(parents=True, exist_ok=True)
    FINAL_CLIPS_DIR.mkdir(parents=True, exist_ok=True)

    seg_files = []
    for i, ch in enumerate(CHAPTERS, 1):
        v_in = CAND_DIR / ch["v_src"]
        a_in = (CAND_DIR / ch["a_src"]).resolve()
        banner = seg_dir / f"banner_{i}.png"
        seg_mp4 = seg_dir / f"seg_{i:02d}.mp4"
        make_chapter_banner(ch["label"], banner)

        vf = (
            "[0:v]scale=1920:1080:flags=bicubic,fps=60,setsar=1[base];"
            "[base][2:v]overlay=40:40:enable='between(t,0.3,4.3)'[vout]"
        )
        af = (
            f"[1:a]aresample=48000,aformat=channel_layouts=stereo,volume={ch['gain']}[a_main];"
            "[3:a]aresample=48000,aformat=channel_layouts=stereo,adelay=80|80,volume=0.22[a_wh];"
            "[a_main][a_wh]amix=inputs=2:duration=first:dropout_transition=0:normalize=0,alimiter=limit=0.98[aout]"
        )
        cmd = [
            "ffmpeg", "-y",
            "-ss", str(ch["start"]), "-t", str(ch["dur"]), "-i", str(v_in),
            "-ss", str(ch["start"]), "-t", str(ch["dur"]), "-i", str(a_in),
            "-loop", "1", "-t", "5.0", "-i", str(banner),
            "-i", str(ASSETS_SFX_DIR / "whoosh.wav"),
            "-filter_complex", f"{vf};{af}",
            "-map", "[vout]", "-map", "[aout]",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-r", "60",
            "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
            "-shortest", str(seg_mp4),
        ]
        r = subprocess.run(cmd, capture_output=True, text=True)
        if r.returncode != 0:
            raise RuntimeError(f"Long segment {i} failed:\n{r.stderr[-600:]}")
        seg_files.append(seg_mp4)
        print(f"Built chapter {i}/7: {ch['label']} ({ch['dur']}s)", flush=True)

    concat_txt = seg_dir / "concat.txt"
    concat_txt.write_text("\n".join(f"file '{p.name}'" for p in seg_files), encoding="utf-8")

    out_long = FINAL_CLIPS_DIR / "long_gta6_us_moments_16x9.mp4"
    subprocess.run([
        "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat_txt),
        "-c", "copy", "-movflags", "+faststart", str(out_long)
    ], check=True)

    # Thumbnail (1280x720) from UFO climax + bold 3-word badge
    raw_thumb = seg_dir / "raw_thumb.jpg"
    subprocess.run([
        "ffmpeg", "-y", "-ss", "15.0", "-i", str(out_long), "-frames:v", "1", "-q:v", "2", str(raw_thumb)
    ], check=True)
    im = Image.open(raw_thumb).convert("RGB").resize((1280, 720), Image.Resampling.LANCZOS)
    dr = ImageDraw.Draw(im)
    f_big = ImageFont.truetype("C:/Windows/Fonts/seguibl.ttf", 56)
    badge = "7 VIRAL MOMENTS"
    bb = dr.textbbox((0, 0), badge, font=f_big)
    bw, bh = bb[2] - bb[0], bb[3] - bb[1]
    bx = (1280 - bw - 60) // 2
    dr.rounded_rectangle([bx, 590, bx + bw + 60, 590 + bh + 34], radius=20, fill=(225, 29, 72), outline=(255, 255, 255), width=4)
    dr.text((640, 590 + (bh + 34) // 2 - 4), badge, font=f_big, fill=(255, 255, 255), anchor="mm")
    out_thumb = FINAL_CLIPS_DIR / "thumb_long_gta6_us_moments_16x9.jpg"
    im.save(out_thumb, quality=92)

    # Probe final output
    probe = json.loads(subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration,size:stream=codec_type,width,height,sample_rate,channels", "-of", "json", str(out_long)
    ], text=True))
    dur = float(probe["format"]["duration"])
    mb = int(probe["format"]["size"]) / (1024 * 1024)
    print(f"Rendered 16:9 Long Video: {out_long.name} | {mb:.2f} MB | {dur:.2f}s | thumb={out_thumb.name}")


if __name__ == "__main__":
    render_long_video()
