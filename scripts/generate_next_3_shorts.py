"""
Batch Generation of Next 3 Viral Shorts (scripts/generate_next_3_shorts.py)
Generates clips 07, 08, 09 matching reference video layouts and user specifications:
  - 15s to 28s duration
  - 45% facecam, clean White Rounded Hook Card, 40% gameplay, 15% Gaussian blur safe-zone
  - 2-3s Slow-Motion (0.5x) + 1.3x Zoom-In Focus + Spotlight Vignette + Bass-Drop/Whoosh SFX
  - High-contrast bold pop-up subtitles above bottom safe-zone
  - Titles <= 55 chars with 4 viral hashtags
"""

import os
import sys
import json
import csv
from pathlib import Path

WORKSPACE_DIR = Path(__file__).resolve().parent.parent
FINAL_CLIPS_DIR = WORKSPACE_DIR / "final_clips"
TEMP_WORK_DIR = WORKSPACE_DIR / "temp_work"
SCRIPTS_DIR = WORKSPACE_DIR / "scripts"
STATUS_CSV = WORKSPACE_DIR / "status.csv"
SUMMARY_JSON = FINAL_CLIPS_DIR / "summary.json"

sys.path.insert(0, str(WORKSPACE_DIR))
sys.path.insert(0, str(SCRIPTS_DIR))

import scripts.transcribe as tr
import scripts.viral_reference_renderer as vr

CLIPS_CONFIG = [
    {
        "id": 7,
        "filename": "clip_07.mp4",
        "raw_file": TEMP_WORK_DIR / "raw_sec_07.mp4",
        "t_start": 1.5,
        "hl_start": 11.5,
        "hl_end": 13.8,
        "t_end": 17.5,
        "hook_card_text": "BRO THOUGHT HE WAS SAFE... 💀\nTHEN INSTANT KARMA HIT! 🤣",
        "viral_title": "Speed Thought He Was Safe Then Karma Hit! 💀",
        "hashtags": "#ishowspeed #gta6 #gaming #shorts",
        "has_facecam": True
    },
    {
        "id": 8,
        "filename": "clip_08.mp4",
        "raw_file": TEMP_WORK_DIR / "raw_sec_08.mp4",
        "t_start": 6.0,
        "hl_start": 13.2,
        "hl_end": 15.6,
        "t_end": 19.5,
        "hook_card_text": "SPEED VS ATTACK CHOPPER! 🚁\nHE ACTUALLY PULLED IT OFF! 💥",
        "viral_title": "Speed Takes Down An Attack Chopper In GTA 6?! 🚁",
        "hashtags": "#ishowspeed #gta6 #gaming #shorts",
        "has_facecam": True
    },
    {
        "id": 9,
        "filename": "clip_09.mp4",
        "raw_file": TEMP_WORK_DIR / "raw_sec_09.mp4",
        "t_start": 3.0,
        "hl_start": 14.5,
        "hl_end": 17.0,
        "t_end": 21.0,
        "hook_card_text": "SPEED REACTS TO FINAL MISSION! 🎉\nHE ABSOLUTELY LOST HIS MIND! 😭",
        "viral_title": "Speed When He Finally Completes The Final Mission! 🎉",
        "hashtags": "#ishowspeed #gta6 #gaming #shorts",
        "has_facecam": True
    }
]


def generate_single_short(cfg: dict) -> dict:
    cid = cfg["id"]
    out_file = FINAL_CLIPS_DIR / cfg["filename"]
    clip_temp = TEMP_WORK_DIR / f"_build_clip_{cid:02d}"
    clip_temp.mkdir(parents=True, exist_ok=True)

    print("\n" + "=" * 65, flush=True)
    print(f"🎬 RENDERING VIRAL SHORT #{cid:02d}: {cfg['viral_title']}", flush=True)
    print(f"   Layout: 45% Facecam | White Rounded Hook Card | 40% Gameplay | 15% Safe-Zone", flush=True)
    print(f"   Highlight: Slow-Mo (0.5x) + 1.3x Zoom + Vignette + Bass-Drop SFX", flush=True)
    print("=" * 65, flush=True)

    # 1. Slow-Motion Highlight Cut
    merged_cut = clip_temp / "slowmo_cut.mp4"
    actual_dur = vr.render_slowmo_highlight_cut(
        raw_video=cfg["raw_file"],
        t_start=cfg["t_start"],
        hl_start=cfg["hl_start"],
        hl_end=cfg["hl_end"],
        t_end=cfg["t_end"],
        output_merged=merged_cut,
        slow_factor=0.5,
        zoom_factor=1.30
    )
    print(f"   ✅ Slow-mo cut created: {actual_dur:.1f}s (Pacing: 15-28s window)", flush=True)

    # 2. Transcription on the merged cut for word-level sync
    words, lang, prob = tr.transcribe_segment_precise(merged_cut, model_size="base")
    print(f"   ✅ Transcription complete: {len(words)} words ({lang})", flush=True)

    # 3. White Rounded Hook Card
    card_img = clip_temp / "hook_card.png"
    vr.generate_white_rounded_hook_card(
        headline=cfg["hook_card_text"],
        output_path=card_img,
        language=lang
    )
    print(f"   ✅ White Rounded Hook Card generated", flush=True)

    # 4. High-contrast Pop-up Subtitles (above bottom safe-zone)
    ass_path = clip_temp / "captions.ass"
    vr.create_high_contrast_karaoke_ass(
        words=words,
        output_ass=ass_path,
        clip_dur=actual_dur,
        language=lang
    )
    print(f"   ✅ High-contrast ASS subtitles created (MarginV=330)", flush=True)

    # 5. Final 1080x1920 Split-Screen Render with Bottom Safe-Zone
    vr.render_viral_split_screen_short(
        source_cut=merged_cut,
        hook_card_img=card_img,
        ass_subtitles=ass_path,
        output_path=out_file,
        has_facecam=cfg["has_facecam"]
    )

    size_mb = out_file.stat().st_size / (1024 * 1024)
    print(f"🎉 Clip #{cid:02d} FINISHED: {out_file.name} ({actual_dur:.1f}s, {size_mb:.2f} MB)", flush=True)

    return {
        "index": cid,
        "filename": cfg["filename"],
        "path": str(out_file.resolve()),
        "duration_sec": round(actual_dur, 1),
        "viral_title": cfg["viral_title"],
        "hook_headline": cfg["hook_card_text"].replace("\n", " "),
        "hashtags": cfg["hashtags"],
        "status": "SCHEDULED",
        "file_size_mb": round(size_mb, 2)
    }


def main():
    FINAL_CLIPS_DIR.mkdir(parents=True, exist_ok=True)
    results = []

    for cfg in CLIPS_CONFIG:
        res = generate_single_short(cfg)
        results.append(res)

    # Update summary.json
    if SUMMARY_JSON.exists():
        with open(SUMMARY_JSON, "r", encoding="utf-8") as f:
            summary = json.load(f)
    else:
        summary = []

    summary_map = {item["index"]: item for item in summary}
    for r in results:
        summary_map[r["index"]] = r

    updated_summary = [summary_map[k] for k in sorted(summary_map.keys())]
    with open(SUMMARY_JSON, "w", encoding="utf-8") as f:
        json.dump(updated_summary, f, indent=2, ensure_ascii=False)
    print(f"\n✅ Updated {SUMMARY_JSON.name}")

    # Update status.csv
    if STATUS_CSV.exists():
        with open(STATUS_CSV, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            csv_rows = list(reader)
    else:
        csv_rows = []

    for r in results:
        for row in csv_rows:
            if int(row["index"]) == r["index"]:
                row["title"] = r["viral_title"]
                break

    if csv_rows:
        fieldnames = list(csv_rows[0].keys())
        with open(STATUS_CSV, "w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(csv_rows)
        print(f"✅ Updated {STATUS_CSV.name}")

    # Update POSTING_STATUS.md
    from scripts.schedule_posts import update_status_md
    update_status_md(csv_rows)
    print(f"✅ Updated POSTING_STATUS.md")


if __name__ == "__main__":
    main()
