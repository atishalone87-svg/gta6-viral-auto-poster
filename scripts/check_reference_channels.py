"""
Reference Channel Scanner for GTA Clip Studio (scripts/check_reference_channels.py)
Scans configured YouTube reference channels for latest & trending GTA 6 videos/streams,
separating USA/English channels from Hindi/Regional channels.
"""

import json
import subprocess
from datetime import datetime, timezone, timedelta
from pathlib import Path

WORKSPACE_DIR = Path(__file__).resolve().parent.parent
OUT_DIR = WORKSPACE_DIR / "01_Reference_Check"
OUT_DIR.mkdir(parents=True, exist_ok=True)

REFERENCE_CHANNELS = [
    {"name": "IShowSpeed", "url": "https://www.youtube.com/@IShowSpeed/streams", "region": "US", "lang": "en"},
    {"name": "IShowSpeed (Videos)", "url": "https://www.youtube.com/@IShowSpeed/videos", "region": "US", "lang": "en"},
    {"name": "TypicalGamer", "url": "https://www.youtube.com/@TypicalGamer/videos", "region": "US", "lang": "en"},
    {"name": "KaiCenatLive", "url": "https://www.youtube.com/@KaiCenatLive/streams", "region": "US", "lang": "en"},
    {"name": "KaiCenatLive (Videos)", "url": "https://www.youtube.com/@KaiCenatLive/videos", "region": "US", "lang": "en"},
    {"name": "TechnoGamerzOfficial", "url": "https://www.youtube.com/@TechnoGamerzOfficial/videos", "region": "IN", "lang": "hi"},
]

GTA_KEYWORDS = ("gta 6", "gta6", "gta vi", "vice city", "lucia", "jason", "grand theft auto")


def scan_channels(limit_per_feed: int = 10) -> list:
    found = []
    seen_ids = set()
    for ch in REFERENCE_CHANNELS:
        res = subprocess.run(
            ["yt-dlp", "--flat-playlist", "--playlist-end", str(limit_per_feed), "--dump-single-json", ch["url"]],
            capture_output=True, text=True
        )
        if res.returncode != 0 or not res.stdout.strip():
            continue
        data = json.loads(res.stdout)
        for e in data.get("entries", []):
            vid = e.get("id")
            title = e.get("title") or ""
            if not vid or vid in seen_ids:
                continue
            if any(k in title.lower() for k in GTA_KEYWORDS):
                seen_ids.add(vid)
                found.append({
                    "id": vid,
                    "channel": ch["name"],
                    "region": ch["region"],
                    "lang": ch["lang"],
                    "title": title,
                    "views": e.get("view_count") or 0,
                    "duration": e.get("duration") or 0,
                    "url": f"https://www.youtube.com/watch?v={vid}",
                })

    found.sort(key=lambda x: (x["region"] != "US", -int(x["views"] or 0)))
    return found


def main():
    ist = timezone(timedelta(hours=5, minutes=30))
    now_str = datetime.now(ist).strftime("%Y-%m-%d %H:%M IST")
    items = scan_channels()

    json_path = OUT_DIR / "latest_trending.json"
    json_path.write_text(json.dumps({"scanned_at": now_str, "items": items}, indent=2, ensure_ascii=False), encoding="utf-8")

    md_lines = [
        f"# GTA Clip Studio — Reference Channel Scan ({now_str})\n",
        "| Region | Channel | Views | Duration | Title | Link |",
        "|:---:|---|---:|---:|---|---|",
    ]
    for it in items:
        dur_min = f"{int(it['duration']) // 60}m" if it["duration"] else "?"
        md_lines.append(
            f"| {it['region']} | {it['channel']} | {it['views']:,} | {dur_min} | {it['title']} | [Watch]({it['url']}) |"
        )
    md_path = OUT_DIR / "latest_trending.md"
    md_path.write_text("\n".join(md_lines) + "\n", encoding="utf-8")
    print(f"Saved {len(items)} trending GTA 6 videos to {md_path}")


if __name__ == "__main__":
    main()
