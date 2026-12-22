"""
Batch US/English Viral Clip & Asset Generator #29-#32 (scripts/render_us_vault_batch3.py)
Generates 4 fresh, non-repost 29-35s 1080x1920 split-screen clips + 9:16 Story cards
+ 4:5 IG/FB Feed Posts + 16:9 YouTube thumbnails + USA SEO metadata.
"""

import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from render_us_vault_batch2 import (
    CAND_DIR,
    FINAL_CLIPS_DIR,
    TEMP_WORK_DIR,
    build_split_vf,
    generate_hook_card,
    generate_social_assets,
    make_watermark_png,
)
import subprocess

CLIPS_SPEC = [
    {
        "index": 29,
        "filename": "us_vault_clip_29.mp4",
        "src": "c34_tg_6star_peak2.mp4",
        "layout": "tg_solo",
        "start": 2.8,
        "dur": 32.0,
        "climax": 9.2,
        "use_bed": True,
        "scheduled_date": "2026-12-26",
        "formula": "Creator Reaction",
        "source_url": "https://www.youtube.com/watch?v=VV3Vhj1grP0",
        "credit": "@typicalgamer",
        "viral_title": "TypicalGamer Hijacked a Cop Car at 5 Stars! 🚨 #shorts",
        "thumb_text": "HIGHWAY ROADBLOCK",
        "hook_headline": "5-STAR COP CAR HIGHWAY CHASE! 🚨",
        "l1": [("5-STAR ", "red"), ("COP CAR ", "slate"), ("HIGHWAY CHASE! ", "slate"), ("🚨", "em")],
        "l2": [("TypicalGamer: ", "slate"), ("“ALL RIGHT, YOU GUYS GOT ME!” ", "red"), ("💀", "em")],
        "opening_hook": "Never hijack 1 cop car at 5 stars on a GTA 6 highway!",
        "feed_question": "Would you stay in the stolen cop car or bail at the 5-star highway roadblock? 🚨👇",
        "hashtags": "#gta6 #typicalgamer #policechase #shorts",
        "ig_hashtags": "#gta6 #gtarp #gtav #typicalgamer #policechase #gamingclips",
        "tags": [
            "gta 6",
            "typical gamer gta 6",
            "gta 6 police chase",
            "gta 6 5 stars",
            "gta 6 cop car",
            "gta vi",
            "grand theft auto 6",
            "gaming shorts",
        ],
    },
    {
        "index": 30,
        "filename": "us_vault_clip_30.mp4",
        "src": "c30_tg_prison_peak1.mp4",
        "layout": "tg_solo",
        "start": 0.0,
        "dur": 34.5,
        "climax": 26.5,
        "scheduled_date": "2026-12-27",
        "formula": "Creator Reaction",
        "source_url": "https://www.youtube.com/watch?v=JzAc6mMDB14",
        "credit": "@typicalgamer",
        "viral_title": "NOOSE Obliterated TypicalGamer at GTA 6 Prison! 💀 #shorts",
        "thumb_text": "SNIPER COMEBACK",
        "hook_headline": "NOOSE OBLITERATED HIM AT PRISON! 💀",
        "l1": [("NOOSE ", "red"), ("OBLITERATED HIM ", "slate"), ("AT PRISON! ", "slate"), ("💀", "em")],
        "l2": [("TypicalGamer: ", "slate"), ("“WE JUST SNIPE THE FRONT HERE!” ", "red"), ("🎯", "em")],
        "opening_hook": "Never rush 1 max-security GTA 6 prison without sniping the front guards!",
        "feed_question": "Would you go loud or snipe the guards outside the max-security prison? 🎯👇",
        "hashtags": "#gta6 #typicalgamer #gtavi #shorts",
        "ig_hashtags": "#gta6 #gtarp #gtav #typicalgamer #gtafails #gamingclips",
        "tags": [
            "gta 6",
            "typical gamer gta 6",
            "gta 6 prison",
            "gta 6 noose",
            "gta 6 wasted",
            "gta vi",
            "grand theft auto 6",
            "gaming shorts",
        ],
    },
    {
        "index": 31,
        "filename": "us_vault_clip_31.mp4",
        "src": "c31_tg_milbase_peak1.mp4",
        "layout": "tg_solo",
        "start": 0.0,
        "dur": 29.5,
        "climax": 21.5,
        "scheduled_date": "2026-12-28",
        "formula": "Actionable Warning",
        "source_url": "https://www.youtube.com/watch?v=efmdUD_zk6k",
        "credit": "@typicalgamer",
        "viral_title": "Never Read Chat on a GTA 6 Military Tower! 💀 #shorts",
        "thumb_text": "INSTANT KARMA",
        "hook_headline": "MILITARY TOWER STEALTH FAIL! 💀",
        "l1": [("MILITARY TOWER ", "slate"), ("STEALTH FAIL ", "red"), ("IN GTA 6! ", "slate"), ("💀", "em")],
        "l2": [("TypicalGamer: ", "slate"), ("“I WAS LOOKING AT CHAT, BRO!” ", "red"), ("😂", "em")],
        "opening_hook": "Never check chat 100 feet up a GTA 6 military tower or you fall!",
        "feed_question": "Tag the teammate who always reads chat and ruins the stealth mission! 😂👇",
        "hashtags": "#gta6 #typicalgamer #gtafails #shorts",
        "ig_hashtags": "#gta6 #gtarp #gtav #typicalgamer #gamingfails #funnygaming",
        "tags": [
            "gta 6",
            "typical gamer gta 6",
            "gta 6 military base",
            "gta 6 fails",
            "gta 6 funny moments",
            "gta vi",
            "grand theft auto 6",
            "gaming shorts",
        ],
    },
    {
        "index": 32,
        "filename": "us_vault_clip_32.mp4",
        "src": "c06_kai_speed_wall.mp4",
        "layout": "kai_speed",
        "start": 0.0,
        "dur": 30.0,
        "climax": 25.0,
        "use_bed": True,
        "scheduled_date": "2026-12-29",
        "formula": "Creator Reaction",
        "source_url": "https://www.youtube.com/watch?v=Hcg067atjCU",
        "credit": "@kaicenat & @ishowspeed",
        "viral_title": "Kai Cenat Hit a Fake Glass Wall at 4 Stars! 💀 #shorts",
        "thumb_text": "GTR POLICE CHASE",
        "hook_headline": "4-STAR GLASS WALL CRASH IN GTA 6! 💥",
        "l1": [("4-STAR ", "red"), ("GLASS WALL ", "slate"), ("CRASH IN GTA 6! ", "slate"), ("💥", "em")],
        "l2": [("Kai Cenat: ", "slate"), ("“HOW WAS THAT A WALL?!” ", "red"), ("💀", "em")],
        "opening_hook": "Never speed past 1 fake glass wall at 4 stars in GTA 6!",
        "feed_question": "Did you think that glass storefront was an open shortcut too?! 💀👇",
        "hashtags": "#gta6 #kaicenat #ishowspeed #shorts",
        "ig_hashtags": "#gta6 #gtarp #gtav #kaicenat #ishowspeed #gamingfails",
        "tags": [
            "gta 6",
            "kai cenat gta 6",
            "ishowspeed gta 6",
            "gta 6 police chase",
            "gta 6 fails",
            "gta vi",
            "grand theft auto 6",
            "gaming shorts",
        ],
    },
]


def build_seo_entries():
    entries = []
    for c in CLIPS_SPEC:
        stem = Path(c["filename"]).stem
        clean_title = c["viral_title"].replace(" #shorts", "").strip()
        entries.append(
            {
                "index": c["index"],
                "filename": c["filename"],
                "scheduled_date": c["scheduled_date"],
                "duration_sec": c["dur"],
                "formula": c["formula"],
                "source_url": c["source_url"],
                "viral_title": c["viral_title"],
                "thumb_text": c["thumb_text"],
                "hook_headline": c["hook_headline"],
                "opening_hook": c["opening_hook"],
                "youtube_description": (
                    f"{c['opening_hook']}\n\n"
                    f"Credit: {c['credit']}\n"
                    f"Subscribe to @GTA6ViralVault-2026 for daily GTA 6 clips & Easter Eggs!\n\n"
                    f"{c['hashtags']}"
                ),
                "youtube_tags": c["tags"],
                "ig_caption": f"{clean_title}\n\n{c['feed_question']}\n\n{c['ig_hashtags']}\n\nCredit: {c['credit']}",
                "fb_caption": f"{clean_title}\n\n{c['feed_question']}\n\n{c['ig_hashtags']}\n\nCredit: {c['credit']}",
                "story_asset": f"final_clips/stories/story_{stem}.jpg",
                "post_asset": f"final_clips/posts/post_{stem}.jpg",
                "thumb_asset": f"final_clips/thumb_{stem}.jpg",
                "hashtags": c["hashtags"],
                "status": "SCHEDULED",
            }
        )
    return entries


def render_one_clean(c: dict, wm_png: Path):
    raw_in = CAND_DIR / c["src"]
    out_mp4 = FINAL_CLIPS_DIR / c["filename"]
    card_png = TEMP_WORK_DIR / f"card_batch3_{c['index']}.png"
    generate_hook_card(c, card_png)

    vf = build_split_vf(c["layout"], c["climax"])
    dur = float(c["dur"])
    fade_out_st = max(0.5, round(dur - 0.35, 2))

    inputs = [
        "-ss", str(c["start"]), "-t", str(dur), "-i", str(raw_in),
        "-loop", "1", "-t", str(dur), "-i", str(card_png),
        "-loop", "1", "-t", str(dur), "-i", str(wm_png),
    ]
    bed_wav = TEMP_WORK_DIR / "pulse_bed.wav"
    if not bed_wav.exists():
        bed_wav = TEMP_WORK_DIR / "meta_transform" / "bg_tension_bed.wav"
    use_bed = bool(c.get("use_bed")) and bed_wav.exists()

    if use_bed:
        peak_duck = (
            "volume=enable='between(t,11.5,15.5)':volume=-4.5dB,"
            "equalizer=f=2600:t=q:w=1.4:g=-3.0,"
            if c["index"] == 29
            else ""
        )
        inputs.extend(["-stream_loop", "-1", "-t", str(dur), "-i", str(bed_wav)])
        af = (
            f"[0:a]aresample=48000,aformat=channel_layouts=stereo,"
            f"highpass=f=85,"
            f"equalizer=f=350:t=q:w=1.0:g=-2.0,"
            f"equalizer=f=2000:t=q:w=1.2:g=1.8,"
            f"equalizer=f=3800:t=q:w=1.2:g=-3.5,"
            f"equalizer=f=6500:t=q:w=1.2:g=-3.0,"
            f"{peak_duck}"
            f"acompressor=threshold=-20dB:ratio=3.5:attack=4:release=100:makeup=1.5,"
            f"aecho=0.8:0.88:10:0.08[main_a];"
            f"[3:a]aresample=48000,aformat=channel_layouts=stereo,volume=-25dB[bed_a];"
            f"[main_a][bed_a]amix=inputs=2:duration=first:dropout_transition=0,"
            f"loudnorm=I=-15.0:TP=-2.0:LRA=7,"
            f"alimiter=limit=0.794:attack=5:release=50:level=disabled,"
            f"afade=t=in:st=0:d=0.15,afade=t=out:st={fade_out_st}:d=0.35[aout]"
        )
    else:
        af = (
            f"[0:a]aresample=48000,aformat=channel_layouts=stereo,"
            f"highpass=f=85,"
            f"equalizer=f=350:t=q:w=1.0:g=-2.0,"
            f"equalizer=f=2500:t=q:w=1.2:g=1.0,"
            f"equalizer=f=3500:t=q:w=1.0:g=-2.5,"
            f"equalizer=f=6500:t=q:w=1.2:g=-3.0,"
            f"acompressor=threshold=-20dB:ratio=4.0:attack=4:release=90:makeup=1.5,"
            f"loudnorm=I=-15.5:TP=-2.0:LRA=8,"
            f"alimiter=limit=0.794:attack=5:release=50:level=disabled,"
            f"afade=t=in:st=0:d=0.18,afade=t=out:st={fade_out_st}:d=0.35[aout]"
        )

    cmd = [
        "ffmpeg", "-y",
        *inputs,
        "-filter_complex", vf + ";" + af,
        "-map", "[vout]", "-map", "[aout]",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-r", "60",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
        "-movflags", "+faststart", str(out_mp4),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"FFmpeg failed for #{c['index']}:\n{res.stderr[-700:]}")

    generate_social_assets(c, out_mp4, card_png)
    print(f"Rendered #{c['index']}: {out_mp4.name} ({dur}s)", flush=True)


def main(only_indices=None):
    FINAL_CLIPS_DIR.mkdir(parents=True, exist_ok=True)
    TEMP_WORK_DIR.mkdir(parents=True, exist_ok=True)
    wm_png = make_watermark_png(TEMP_WORK_DIR / "watermark_pill.png")

    targets = [c for c in CLIPS_SPEC if only_indices is None or c["index"] in only_indices]
    with ThreadPoolExecutor(max_workers=2) as pool:
        futs = [pool.submit(render_one_clean, c, wm_png) for c in targets]
        for f in futs:
            f.result()

    seo_path = FINAL_CLIPS_DIR / "usa_seo_metadata.json"
    existing = []
    if seo_path.exists():
        try:
            existing = json.loads(seo_path.read_text(encoding="utf-8"))
        except Exception:
            existing = []
    new_entries = build_seo_entries()
    new_by_idx = {e["index"]: e for e in new_entries}
    merged = [e for e in existing if e.get("index") not in new_by_idx] + new_entries
    merged.sort(key=lambda x: x.get("index", 0))
    seo_path.write_text(json.dumps(merged, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Updated {seo_path} ({len(merged)} total entries)")


if __name__ == "__main__":
    idxs = {int(x) for x in sys.argv[1:]} if len(sys.argv) > 1 else None
    main(idxs)
