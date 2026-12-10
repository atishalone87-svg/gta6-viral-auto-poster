"""
Meta-Originality Transformative Renderer (scripts/transform_meta_original.py)
Upgrades scheduled clips #14-#23 with:
  1. Original 2.5-3.5s US English commentary voiceover intro (edge-tts) + audio ducking
  2. Original royalty-free synth tension bed (-25 dB, generated locally)
  3. Branded @gta6viralvault2026 pill watermark + animated crimson progress bar
  4. Subtle dynamic contrast/saturation + zoom signature
"""

import asyncio
import json
import math
import struct
import subprocess
import wave
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import edge_tts

WORKSPACE_DIR = Path(__file__).resolve().parent.parent
FINAL_CLIPS_DIR = WORKSPACE_DIR / "final_clips"
TEMP_WORK_DIR = WORKSPACE_DIR / "temp_work" / "meta_transform"
ASSETS_SFX_DIR = WORKSPACE_DIR / "assets" / "sfx"

VOICE = "en-US-AndrewMultilingualNeural"

CLIPS = [
    {
        "index": 14,
        "filename": "us_vault_clip_14.mp4",
        "vo": "Wait until you see what happens when Speed triggers this hidden demon ritual in GTA 6.",
    },
    {
        "index": 15,
        "filename": "us_vault_clip_15.mp4",
        "vo": "Never enter this secret bunker in GTA 6 without an escape plan. Watch what happens.",
    },
    {
        "index": 16,
        "filename": "us_vault_clip_16.mp4",
        "vo": "Twenty-six seconds left and over three hundred thousand on the line. Watch this finish.",
    },
    {
        "index": 17,
        "filename": "us_vault_clip_17.mp4",
        "vo": "Never get greedy at five stars in GTA 6, or you lose your entire lead in one second.",
    },
    {
        "index": 18,
        "filename": "us_vault_clip_18.mp4",
        "vo": "Here is how you can rip open ATMs in GTA 6 in seconds for fast cash.",
    },
    {
        "index": 19,
        "filename": "us_vault_clip_19.mp4",
        "vo": "Stop leaving free cash behind. You can shoot open every vault box in GTA 6.",
    },
    {
        "index": 20,
        "filename": "repost_clip_20.mp4",
        "vo": "Never trust your duo in a GTA 6 bank heist. Watch how fast this goes sideways.",
    },
    {
        "index": 21,
        "filename": "repost_clip_21.mp4",
        "vo": "This is how one mistake in GTA 6 wipes out your entire cash stack instantly.",
    },
    {
        "index": 22,
        "filename": "repost_clip_22.mp4",
        "vo": "Speed thought he was completely safe in GTA 6, until his console crashed mid-chase.",
    },
    {
        "index": 23,
        "filename": "repost_clip_23.mp4",
        "vo": "Watch Speed completely lose it after failing this GTA 6 mission right at the end.",
    },
]


def ensure_tension_bed(out_wav: Path, duration_sec: float = 40.0):
    """Synthesizes a clean, royalty-free 110 BPM dark-synth sub-pulse bed."""
    out_wav.parent.mkdir(parents=True, exist_ok=True)
    if out_wav.exists() and out_wav.stat().st_size > 100000:
        return out_wav
    sr = 48000
    n_samples = int(sr * duration_sec)
    beat_hz = 110.0 / 60.0  # 110 BPM
    with wave.open(str(out_wav), "w") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        frames = bytearray()
        for i in range(n_samples):
            t = i / sr
            # Subtle rhythmic pulse + deep 55Hz/110Hz warm pad
            env = 0.45 + 0.55 * (0.5 * (1.0 + math.sin(2.0 * math.pi * beat_hz * t)))
            sig = env * (
                0.55 * math.sin(2.0 * math.pi * 55.0 * t)
                + 0.30 * math.sin(2.0 * math.pi * 110.0 * t)
                + 0.15 * math.sin(2.0 * math.pi * 165.0 * t)
            )
            val = max(-32767, min(32767, int(sig * 12000)))
            frames += struct.pack("<hh", val, val)
        wf.writeframes(frames)
    return out_wav


def make_watermark_png(out_png: Path):
    """Creates a crisp semi-transparent @gta6viralvault2026 channel watermark pill."""
    out_png.parent.mkdir(parents=True, exist_ok=True)
    w, h = 420, 56
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    dr.rounded_rectangle([0, 0, w - 1, h - 1], radius=28, fill=(15, 23, 42, 185), outline=(225, 29, 72, 220), width=2)
    font = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 26)
    dr.text((w // 2, h // 2 - 1), "@gta6viralvault2026", font=font, fill=(255, 255, 255, 240), anchor="mm")
    im.save(out_png)
    return out_png


async def gen_all_vos():
    TEMP_WORK_DIR.mkdir(parents=True, exist_ok=True)
    voices = [VOICE, "en-US-GuyNeural", "en-US-ChristopherNeural"]
    for c in CLIPS:
        mp3_path = TEMP_WORK_DIR / f"vo_{c['index']}.mp3"
        if mp3_path.exists() and mp3_path.stat().st_size > 1000:
            continue
        for attempt in range(4):
            try:
                v = voices[attempt % len(voices)]
                comm = edge_tts.Communicate(c["vo"], v, rate="+6%")
                await comm.save(str(mp3_path))
                print(f"Generated VO #{c['index']} ({v}): {mp3_path.name}", flush=True)
                await asyncio.sleep(1.2)
                break
            except Exception as e:
                if attempt == 3:
                    raise
                print(f"VO #{c['index']} retry {attempt+1}: {e}", flush=True)
                await asyncio.sleep(2.5)


def get_duration(path: Path) -> float:
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(path)],
        text=True,
    ).strip()
    return float(out)


def transform_one(c: dict, wm_png: Path, bed_wav: Path):
    idx = c["index"]
    src_mp4 = FINAL_CLIPS_DIR / c["filename"]
    vo_mp3 = TEMP_WORK_DIR / f"vo_{idx}.mp3"
    out_tmp = TEMP_WORK_DIR / f"tx_{c['filename']}"

    clip_dur = get_duration(src_mp4)
    vo_dur = get_duration(vo_mp3)
    duck_end = round(vo_dur + 0.35, 2)

    # Visual: subtle color polish + @gta6viralvault2026 watermark pill + animated crimson progress bar
    vf = (
        "[0:v]eq=contrast=1.05:saturation=1.08[vc];"
        "[vc][1:v]overlay=330:1565[vw];"
        f"color=c=#E11D48:s=1080x6:d={clip_dur}[bar];"
        f"[vw][bar]overlay=x='-W+(W*t/{clip_dur:.3f})':y=474,setsar=1[vout]"
    )

    # Audio: duck original stream during 2.5-3.5s VO intro + overlay crisp VO + subtle -25 dB tension beat
    af = (
        f"[0:a]aresample=48000,aformat=channel_layouts=stereo,volume='if(lt(t,{duck_end}),0.32,1.0)':eval=frame[a_orig];"
        "[2:a]aresample=48000,aformat=channel_layouts=stereo,adelay=150|150,volume=1.35[a_vo];"
        f"[3:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{clip_dur:.3f},volume=0.07[a_bed];"
        "[a_orig][a_vo][a_bed]amix=inputs=3:duration=first:dropout_transition=0:normalize=0,alimiter=limit=0.98[aout]"
    )

    cmd = [
        "ffmpeg", "-y",
        "-i", str(src_mp4),
        "-loop", "1", "-t", str(clip_dur), "-i", str(wm_png),
        "-i", str(vo_mp3),
        "-i", str(bed_wav),
        "-filter_complex", f"{vf};{af}",
        "-map", "[vout]", "-map", "[aout]",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-r", "60",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
        "-movflags", "+faststart", "-shortest", str(out_tmp),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"Transform #{idx} failed:\n{res.stderr[-600:]}")

    out_tmp.replace(src_mp4)
    new_dur = get_duration(src_mp4)
    print(f"Transformed #{idx}: {src_mp4.name} ({new_dur:.2f}s, VO={vo_dur:.2f}s)", flush=True)


def main():
    bed_wav = ensure_tension_bed(ASSETS_SFX_DIR / "bg_tension_bed.wav")
    wm_png = make_watermark_png(TEMP_WORK_DIR / "watermark_pill.png")
    asyncio.run(gen_all_vos())
    for c in CLIPS:
        transform_one(c, wm_png, bed_wav)
    print("ALL 10 SCHEDULED CLIPS (#14-#23) TRANSFORMED FOR META ORIGINALITY!")


if __name__ == "__main__":
    main()
