"""
Multi-Modal Viral Gate Verifier (scripts/verify_viral_gate.py)

Combines 3 independent verification layers for GTA Clip Studio:
1. YouTube Agent Skills (`yt-audit`, `yt-viral/swipe.py`, `yt-package/title.py`, `yt-script/hookscore.py`)
2. `/earshot` Audio Listening & Acoustic Audit (`earshot measure` + `earshot llm --yes-upload`)
3. Google AI Studio (`gemini-api` CLI, `gemini-4-neon`) Multimodal Video + Audio Viral Potential Review

Usage:
  python scripts/verify_viral_gate.py --channel
  python scripts/verify_viral_gate.py --clip final_clips/us_vault_clip_15.mp4 --title "..." --thumb "..." --hook "..."
  python scripts/verify_viral_gate.py --queue [--limit 3]
  python scripts/verify_viral_gate.py --channel --queue
"""

import argparse
import csv
import json
import os
import re
import shutil
import statistics
import subprocess
import sys
from datetime import datetime, timezone, timedelta
from pathlib import Path
from typing import Any, Dict, List, Optional

from dotenv import load_dotenv

SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))
from hook_checker import score_hook_text

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace", line_buffering=True)

WORKSPACE_DIR = Path(__file__).resolve().parent.parent
TEMP_DIR = WORKSPACE_DIR / "temp_work"
FINAL_CLIPS_DIR = WORKSPACE_DIR / "final_clips"
STATUS_CSV = WORKSPACE_DIR / "status.csv"
SEO_META_JSON = FINAL_CLIPS_DIR / "usa_seo_metadata.json"
REF_JSON = WORKSPACE_DIR / "01_Reference_Check" / "latest_trending.json"

YT_AGENT_DIR = Path("C:/Users/Dell/.gemini/config/plugins/youtube-agent/skills")
SWIPE_PY = YT_AGENT_DIR / "yt-viral" / "swipe.py"
TITLE_PY = YT_AGENT_DIR / "yt-package" / "title.py"
HOOKSCORE_PY = YT_AGENT_DIR / "yt-script" / "hookscore.py"

CHANNEL_URL = "https://www.youtube.com/@GTA6ViralVault-2026/shorts"
CHANNEL_VIDEOS_URL = "https://www.youtube.com/@GTA6ViralVault-2026/videos"

load_dotenv(WORKSPACE_DIR / ".env")


def resolve_bin(name: str, fallback: str) -> str:
    return shutil.which(name) or fallback


EARSHOT_BIN = resolve_bin(
    "earshot", r"C:\Users\Dell\AppData\Local\Programs\Python\Python314\Scripts\earshot.exe"
)
GEMINI_API_BIN = resolve_bin(
    "gemini-api", r"C:\Users\Dell\AppData\Local\Programs\gemini-api\gemini-api.exe"
)
FFPROBE_BIN = resolve_bin("ffprobe", "ffprobe")
YTDLP_BIN = resolve_bin("yt-dlp", "yt-dlp")


def run_cmd(cmd: List[str], timeout: int = 180) -> subprocess.CompletedProcess:
    try:
        return subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout,
        )
    except subprocess.TimeoutExpired:
        return subprocess.CompletedProcess(
            args=cmd,
            returncode=-1,
            stdout="",
            stderr=f"TimeoutExpired after {timeout}s",
        )


def extract_json_block(text: str) -> Optional[Any]:
    """Extract first valid JSON object or array from CLI/LLM text output."""
    if not text:
        return None
    cleaned = text.strip()
    fence = re.search(r"```(?:json)?\s*([\s\S]*?)```", cleaned, re.IGNORECASE)
    if fence:
        cleaned = fence.group(1).strip()
    try:
        return json.loads(cleaned)
    except Exception:
        pass
    for opener, closer in [("{", "}"), ("[", "]")]:
        i = cleaned.find(opener)
        j = cleaned.rfind(closer)
        if i != -1 and j > i:
            try:
                return json.loads(cleaned[i : j + 1])
            except Exception:
                continue
    return None


def fetch_channel_entries(url: str, limit: int = 15) -> List[Dict[str, Any]]:
    res = run_cmd(
        [YTDLP_BIN, "--flat-playlist", "--playlist-end", str(limit), "--dump-single-json", url],
        timeout=120,
    )
    if res.returncode != 0 or not res.stdout.strip():
        return []
    try:
        data = json.loads(res.stdout)
    except Exception:
        return []
    out = []
    for e in data.get("entries", []):
        if not e or not e.get("id"):
            continue
        out.append(
            {
                "channel": data.get("channel") or "@GTA6ViralVault-2026",
                "id": e.get("id"),
                "title": e.get("title") or "",
                "views": int(e.get("view_count") or 0),
                "duration": float(e.get("duration") or 0),
                "url": f"https://www.youtube.com/watch?v={e.get('id')}",
            }
        )
    return out


def verify_channel_with_yt_agent() -> Dict[str, Any]:
    """Run yt-audit / yt-viral (swipe.py) / yt-package (title.py) on @GTA6ViralVault-2026 & refs."""
    TEMP_DIR.mkdir(parents=True, exist_ok=True)
    shorts = fetch_channel_entries(CHANNEL_URL, limit=15)
    videos = fetch_channel_entries(CHANNEL_VIDEOS_URL, limit=10)

    seen = set()
    own_vids: List[Dict[str, Any]] = []
    for v in shorts + videos:
        if v["id"] not in seen:
            seen.add(v["id"])
            own_vids.append(v)

    views_list = [v["views"] for v in own_vids]
    median_views = statistics.median(views_list) if views_list else 0

    # Lint last 10 titles with yt-package/title.py
    title_audits = []
    if TITLE_PY.exists():
        for v in own_vids[:10]:
            res = run_cmd([sys.executable, str(TITLE_PY), "--title", v["title"], "--json"], timeout=30)
            parsed = extract_json_block(res.stdout)
            title_audits.append(
                {
                    "id": v["id"],
                    "title": v["title"],
                    "views": v["views"],
                    "duration": v["duration"],
                    "lint": parsed if parsed is not None else res.stdout.strip(),
                }
            )

    # Run yt-viral/swipe.py on reference channels + own channel
    collected: List[Dict[str, Any]] = list(own_vids)
    if REF_JSON.exists():
        try:
            ref_data = json.loads(REF_JSON.read_text(encoding="utf-8"))
            for item in ref_data.get("items", []):
                collected.append(
                    {
                        "channel": item.get("channel", "Reference"),
                        "title": item.get("title", ""),
                        "views": int(item.get("views") or 0),
                        "url": item.get("url", ""),
                        "duration": float(item.get("duration") or 0),
                    }
                )
        except Exception:
            pass

    swipe_path = TEMP_DIR / "yt_agent_swipe_input.json"
    swipe_path.write_text(json.dumps(collected, indent=2, ensure_ascii=False), encoding="utf-8")

    swipe_results = None
    if SWIPE_PY.exists() and collected:
        res = run_cmd([sys.executable, str(SWIPE_PY), str(swipe_path), "--min", "1.5", "--json"], timeout=30)
        swipe_results = extract_json_block(res.stdout) or res.stdout.strip()

    ist = timezone(timedelta(hours=5, minutes=30))
    report = {
        "checked_at": datetime.now(ist).strftime("%Y-%m-%d %H:%M IST"),
        "channel": "@GTA6ViralVault-2026",
        "total_fetched": len(own_vids),
        "median_views": median_views,
        "top_own_videos": sorted(own_vids, key=lambda x: -x["views"])[:5],
        "last_10_title_audits": title_audits,
        "yt_viral_outliers": swipe_results,
    }
    out_file = TEMP_DIR / "yt_agent_channel_audit.json"
    out_file.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    return report


def ffprobe_check(video_path: Path) -> Dict[str, Any]:
    cmd = [
        FFPROBE_BIN,
        "-v",
        "error",
        "-show_entries",
        "format=duration,size:stream=codec_type,codec_name,width,height,sample_rate,channels",
        "-of",
        "json",
        str(video_path),
    ]
    res = run_cmd(cmd, timeout=30)
    if res.returncode != 0:
        return {"ok": False, "error": res.stderr.strip()}
    try:
        info = json.loads(res.stdout)
    except Exception as exc:
        return {"ok": False, "error": str(exc)}

    fmt = info.get("format", {})
    dur = float(fmt.get("duration") or 0.0)
    size_bytes = int(fmt.get("size") or video_path.stat().st_size)
    v_stream = next((s for s in info.get("streams", []) if s.get("codec_type") == "video"), {})
    a_stream = next((s for s in info.get("streams", []) if s.get("codec_type") == "audio"), {})

    width = int(v_stream.get("width") or 0)
    height = int(v_stream.get("height") or 0)
    sample_rate = int(a_stream.get("sample_rate") or 0)
    channels = int(a_stream.get("channels") or 0)

    issues = []
    if not (28.5 <= dur <= 60.5):
        issues.append(f"Duration {dur:.2f}s outside 29-60s range")
    if width != 1080 or height != 1920:
        issues.append(f"Resolution {width}x{height} != 1080x1920")
    if not a_stream:
        issues.append("Missing audio stream")
    else:
        if sample_rate != 48000:
            issues.append(f"Audio sample_rate {sample_rate} != 48000 Hz")
        if channels < 2:
            issues.append(f"Audio channels {channels} < 2 (not stereo)")

    return {
        "ok": len(issues) == 0,
        "duration_s": round(dur, 2),
        "size_mb": round(size_bytes / (1024 * 1024), 2),
        "resolution": f"{width}x{height}",
        "audio_codec": a_stream.get("codec_name"),
        "sample_rate": sample_rate,
        "channels": channels,
        "issues": issues,
    }


def run_yt_agent_clip_check(title: str, thumb: str, hook: str, hook_headline: str = "") -> Dict[str, Any]:
    res_obj: Dict[str, Any] = {"title": title, "thumb": thumb, "hook": hook, "hook_headline": hook_headline}
    if TITLE_PY.exists() and title:
        cmd = [sys.executable, str(TITLE_PY), "--title", title, "--json"]
        if thumb:
            cmd.extend(["--thumb", thumb])
        t_res = run_cmd(cmd, timeout=30)
        res_obj["title_lint"] = extract_json_block(t_res.stdout) or t_res.stdout.strip()
    if HOOKSCORE_PY.exists() and hook:
        h_res = run_cmd([sys.executable, str(HOOKSCORE_PY), "--hook", hook, "--json"], timeout=30)
        res_obj["hook_score"] = extract_json_block(h_res.stdout) or h_res.stdout.strip()
    if hook:
        res_obj["viral_hook_checker"] = score_hook_text(hook)
    if hook_headline:
        res_obj["hook_card_checker"] = score_hook_text(hook_headline)
    return res_obj


def run_earshot_audit(video_path: Path, run_llm: bool = True) -> Dict[str, Any]:
    """Listen to clip audio via earshot measure + earshot llm --yes-upload."""
    out: Dict[str, Any] = {"measure": None, "llm_critique": None, "ok": True, "issues": []}

    m_res = run_cmd([EARSHOT_BIN, "measure", str(video_path), "--light", "--json"], timeout=120)
    m_json = extract_json_block(m_res.stdout)
    if m_json:
        out["measure"] = {
            "lufs": m_json.get("lufs"),
            "true_peak_dbtp": m_json.get("true_peak_dbtp"),
            "lra_lu": m_json.get("lra_lu"),
            "dynamic_range_db": m_json.get("dynamic_range_db"),
            "clipped_samples": m_json.get("clipped_samples"),
            "digital_silence_frac": m_json.get("digital_silence_frac"),
            "noise_floor_dbfs": m_json.get("noise_floor_dbfs"),
            "summary": m_json.get("summary"),
        }
        if (m_json.get("clipped_samples") or 0) > 50:
            out["issues"].append(f"Audio clipping detected ({m_json.get('clipped_samples')} samples)")
        if (m_json.get("digital_silence_frac") or 0.0) > 0.15:
            out["issues"].append(f"Too much silence ({m_json.get('digital_silence_frac'):.2%})")
        if (m_json.get("lra_lu") or 0.0) < 2.0 and (m_json.get("dynamic_range_db") or 0.0) < 8.0:
            out["issues"].append("Flat low-energy audio (low LRA & dynamic range)")
    else:
        out["issues"].append(f"earshot measure failed: {m_res.stderr.strip()[:200]}")

    if run_llm:
        prompt = (
            "Evaluate this GTA 6 YouTube Short / Reel audio for viral retention. "
            "Check: (1) vocal/reaction energy and excitement in the first 3 seconds, "
            "(2) any audio glitches, mid-word cuts, robotic TTS clash, or dead air, "
            "(3) balance between commentary/reaction, game SFX (gunshots, crashes, sirens), and background bed, "
            "(4) overall viral audio appeal (1-10)."
        )
        l_json = None
        last_earshot_err = ""
        for ear_model, ear_timeout in [("gemini-3.5-flash-lite", 120), ("gemini-3.8-flash", 45)]:
            l_res = run_cmd(
                [
                    EARSHOT_BIN,
                    "llm",
                    str(video_path),
                    "--yes-upload",
                    "--video",
                    str(video_path),
                    "--model",
                    ear_model,
                    "--prompt",
                    prompt,
                    "--json",
                ],
                timeout=ear_timeout,
            )
            l_json = extract_json_block(l_res.stdout)
            if l_json:
                break
            last_earshot_err = (l_res.stderr or l_res.stdout).strip()[:300]
        if l_json:
            critique = l_json.get("critique") or l_json
            out["llm_critique"] = {
                "overall": critique.get("overall"),
                "scores": critique.get("scores"),
                "strengths": critique.get("strengths"),
                "issues": critique.get("issues"),
                "top_fixes": critique.get("top_fixes"),
                "summary": l_json.get("summary"),
            }
            ov = (critique.get("overall") or {}).get("score")
            if isinstance(ov, (int, float)) and ov < 5:
                out["issues"].append(f"earshot llm audio score too low ({ov}/10)")
        else:
            out["llm_critique"] = {"raw_error": last_earshot_err}

    out["ok"] = len(out["issues"]) == 0
    return out


def run_aistudio_clip_review(
    video_path: Path, title: str, hook_headline: str, model: str = "gemini-4-hydrogen"
) -> Dict[str, Any]:
    """Upload clip to Gemini Files API and watch+listen with gemini-api analyze."""
    size_mb = video_path.stat().st_size / (1024 * 1024)
    uploaded_uri: Optional[str] = None
    media_ref = str(video_path)

    if size_mb > 13.0:
        up_res = run_cmd([GEMINI_API_BIN, "files", "upload", str(video_path), "--wait"], timeout=240)
        if up_res.returncode != 0:
            return {"ok": False, "error": f"files upload failed: {up_res.stderr.strip()[:300]}"}
        match = re.search(r"(files/[A-Za-z0-9_-]+)", up_res.stdout)
        if not match:
            return {"ok": False, "error": f"unexpected files upload output: {up_res.stdout.strip()[:200]}"}
        uploaded_uri = match.group(1)
        media_ref = uploaded_uri

    rubric_prompt = f"""Watch the entire video AND listen closely to its audio track as a YouTube Shorts / Reels viral strategist.
Note: GTA 6 released in late 2026 and this footage is from real creator GTA 6 / Vice City gameplay streams — do NOT mark it misleading just for claiming "GTA 6". Instead, verify whether the Title and Hook Card accurately match the actual gameplay events, characters, and reactions shown on screen.
Clip Title: "{title}"
On-Screen Hook Card Claim: "{hook_headline}"

Evaluate strictly based on what you ACTUALLY SEE and HEAR in this video (never guess or assume):
1. 0-3s Visual & Audio Hook: Does something exciting/curiosity-inducing happen immediately?
2. Action & Visual Verification: Is there real GTA gameplay action (shootout, police chase, crash, explosion, Easter egg, intense streamer facecam reaction), or is it boring menu/walking/idle chatting?
3. Layout & Quality: Is it clean 9:16 with blurred background (zero black bars), sharp readable facecam, centered gameplay, and legible Hook Card?
4. Audio & Story Completeness: Is the audio crisp and energetic with a complete narrative (Hook -> Climax -> Punchy Ending, NO abrupt mid-sentence cut)?
5. Truthfulness Gate: Do the Clip Title and On-Screen Hook Card accurately match what actually happens in the footage?

Reply with ONLY valid JSON matching this exact schema:
{{
  "viral_score": <integer 0-100>,
  "verdict": "<VIRAL_PASS if >=75 and truthful and complete, NEEDS_REWORK if 60-74, else REJECT>",
  "hook_0_3s_score": <integer 1-10>,
  "what_happens_in_0_3s": "<brief factual observation>",
  "visual_action_verified": <true or false>,
  "audio_energy_score": <integer 1-10>,
  "audio_clarity_notes": "<brief observation>",
  "story_completeness": <true or false>,
  "hook_card_truthfulness": <true or false>,
  "layout_quality": <true or false>,
  "strengths": ["<point 1>", "<point 2>"],
  "weaknesses": ["<point 1>"],
  "exact_fixes": ["<actionable fix with timestamp if needed>"]
}}"""

    try:
        candidate_models = [model] + [m for m in ("gemini-4-hydrogen", "gemini-3.5-flash-lite", "gemini-3.8-flash") if m != model]
        last_err = ""
        for m in candidate_models:
            an_res = run_cmd(
                [GEMINI_API_BIN, "analyze", "-i", media_ref, "-m", m, rubric_prompt],
                timeout=120,
            )
            if an_res.returncode == 0:
                parsed = extract_json_block(an_res.stdout)
                if not isinstance(parsed, dict):
                    return {"ok": False, "error": "Non-JSON response from gemini-api", "raw": an_res.stdout[:400]}
                parsed["ok"] = True
                parsed["model"] = m
                return parsed
            last_err = an_res.stderr.strip()[:300]
            if not any(code in last_err for code in ("429", "503", "rate_limit_error", "high demand", "TimeoutExpired")):
                break
        return {"ok": False, "error": f"analyze failed: {last_err}"}
    finally:
        if uploaded_uri:
            run_cmd([GEMINI_API_BIN, "files", "delete", uploaded_uri], timeout=60)


def verify_single_clip(
    video_path: Path,
    title: str = "",
    thumb: str = "",
    hook: str = "",
    hook_headline: str = "",
    skip_llm: bool = False,
) -> Dict[str, Any]:
    TEMP_DIR.mkdir(parents=True, exist_ok=True)
    probe = ffprobe_check(video_path)
    yt_agent = run_yt_agent_clip_check(title, thumb, hook, hook_headline)
    earshot_res = run_earshot_audit(video_path, run_llm=not skip_llm)
    aistudio_res = (
        {"skipped": True}
        if skip_llm
        else run_aistudio_clip_review(video_path, title, hook_headline or title)
    )

    ai_score = aistudio_res.get("viral_score", 0) if isinstance(aistudio_res, dict) else 0
    ai_verdict = aistudio_res.get("verdict", "UNKNOWN") if isinstance(aistudio_res, dict) else "UNKNOWN"
    truthful = aistudio_res.get("hook_card_truthfulness", True) if isinstance(aistudio_res, dict) else True
    complete = aistudio_res.get("story_completeness", True) if isinstance(aistudio_res, dict) else True
    action_ok = aistudio_res.get("visual_action_verified", True) if isinstance(aistudio_res, dict) else True
    layout_ok = aistudio_res.get("layout_quality", True) if isinstance(aistudio_res, dict) else True

    gate_reasons = []
    if not probe.get("ok"):
        gate_reasons.extend(probe.get("issues", ["ffprobe failed"]))
    if not earshot_res.get("ok"):
        gate_reasons.extend(earshot_res.get("issues", ["earshot audit failed"]))
    if not skip_llm:
        if not aistudio_res.get("ok"):
            gate_reasons.append(aistudio_res.get("error", "AI Studio review failed"))
        else:
            if not truthful:
                gate_reasons.append("Hook Card / Title mismatch with actual footage")
            if not complete:
                gate_reasons.append("Incomplete narrative / abrupt cut")
            if not action_ok:
                gate_reasons.append("Insufficient visual action on screen")
            if not layout_ok:
                gate_reasons.append("9:16 layout / facecam / black-bar issue")
            if isinstance(ai_score, (int, float)) and ai_score < 75:
                gate_reasons.append(f"AI Studio viral_score {ai_score}/100 < 75")

    final_verdict = "VIRAL_PASS" if len(gate_reasons) == 0 else ("NEEDS_REWORK" if ai_score >= 60 else "REJECT")

    result = {
        "clip": video_path.name,
        "path": str(video_path),
        "title": title,
        "final_verdict": final_verdict,
        "gate_reasons": gate_reasons,
        "ffprobe": probe,
        "yt_agent": yt_agent,
        "earshot": earshot_res,
        "aistudio_gemini": aistudio_res,
    }
    out_file = TEMP_DIR / f"viral_gate_{video_path.stem}.json"
    out_file.write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
    return result


def verify_queue(limit: Optional[int] = None, skip_llm: bool = False) -> List[Dict[str, Any]]:
    if not STATUS_CSV.exists():
        print(f"status.csv not found at {STATUS_CSV}")
        return []

    seo_by_file: Dict[str, Dict[str, Any]] = {}
    if SEO_META_JSON.exists():
        try:
            seo_data = json.loads(SEO_META_JSON.read_text(encoding="utf-8"))
            if isinstance(seo_data, list):
                for item in seo_data:
                    if item.get("filename"):
                        seo_by_file[item["filename"]] = item
            elif isinstance(seo_data, dict):
                for item in seo_data.get("clips", []):
                    if item.get("filename"):
                        seo_by_file[item["filename"]] = item
        except Exception:
            pass

    results = []
    with open(STATUS_CSV, "r", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    scheduled = [r for r in rows if (r.get("overall_status") or "").strip().upper() in ("SCHEDULED", "PENDING")]
    if limit:
        scheduled = scheduled[:limit]

    from concurrent.futures import ThreadPoolExecutor

    def _run_row(row):
        fname = (row.get("filename") or "").strip()
        clip_path = FINAL_CLIPS_DIR / fname
        if not clip_path.exists():
            return {"clip": fname, "final_verdict": "MISSING_FILE", "path": str(clip_path)}
        meta = seo_by_file.get(fname, {})
        return verify_single_clip(
            clip_path,
            title=row.get("title") or meta.get("viral_title", ""),
            thumb=meta.get("thumb_text", ""),
            hook=meta.get("opening_hook", ""),
            hook_headline=meta.get("hook_headline", ""),
            skip_llm=skip_llm,
        )

    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(_run_row, scheduled))

    summary_file = TEMP_DIR / "viral_gate_summary.json"
    summary_file.write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
    return results


def main():
    parser = argparse.ArgumentParser(description="YT Agent + Earshot + AI Studio Viral Gate")
    parser.add_argument("--channel", action="store_true", help="Audit @GTA6ViralVault-2026 & competitors via yt-agent")
    parser.add_argument("--clip", type=str, help="Verify a single MP4 clip path")
    parser.add_argument("--title", type=str, default="", help="Clip title for yt-package & AI Studio check")
    parser.add_argument("--thumb", type=str, default="", help="Thumbnail text for yt-package check")
    parser.add_argument("--hook", type=str, default="", help="Opening hook line for yt-script hookscore check")
    parser.add_argument("--hook-headline", type=str, default="", help="On-screen Hook Card text")
    parser.add_argument("--queue", action="store_true", help="Verify SCHEDULED clips from status.csv")
    parser.add_argument("--limit", type=int, default=None, help="Max queue clips to verify")
    parser.add_argument("--skip-llm", action="store_true", help="Run local ffprobe + yt-agent + earshot measure only")
    args = parser.parse_args()

    if not (args.channel or args.clip or args.queue):
        parser.print_help()
        sys.exit(2)

    if args.channel:
        print("=== [1/3] YT-AGENT CHANNEL & COMPETITOR AUDIT ===")
        ch_rep = verify_channel_with_yt_agent()
        print(
            f"Channel: {ch_rep['channel']} | Fetched: {ch_rep['total_fetched']} | "
            f"Median Views: {ch_rep['median_views']} | Saved: temp_work/yt_agent_channel_audit.json"
        )

    if args.clip:
        clip_p = Path(args.clip)
        if not clip_p.is_absolute():
            clip_p = WORKSPACE_DIR / clip_p
        print(f"=== VERIFYING CLIP: {clip_p.name} ===")
        res = verify_single_clip(
            clip_p,
            title=args.title,
            thumb=args.thumb,
            hook=args.hook,
            hook_headline=args.hook_headline,
            skip_llm=args.skip_llm,
        )
        print(json.dumps(res, indent=2, ensure_ascii=False))

    if args.queue:
        print("=== VERIFYING SCHEDULED QUEUE (YT-AGENT + EARSHOT + AI STUDIO) ===")
        q_res = verify_queue(limit=args.limit, skip_llm=args.skip_llm)
        for item in q_res:
            ai = item.get("aistudio_gemini", {})
            ear = item.get("earshot", {}).get("measure") or {}
            print(
                f"- {item['clip']}: {item['final_verdict']} | "
                f"AI Studio={ai.get('viral_score', 'N/A')}/100 | "
                f"LUFS={ear.get('lufs', 'N/A')} | Reasons={item.get('gate_reasons', [])}"
            )


if __name__ == "__main__":
    main()
