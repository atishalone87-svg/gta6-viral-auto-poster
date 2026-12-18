"""
Viral Hook Checker (scripts/hook_checker.py)

Python port of the user's Viral Hook Checker (@yash.starky // Hook Lab)
for automated CLI & pipeline scoring alongside youtube-agent's hookscore.py.

Usage:
  python scripts/hook_checker.py --hook "Never go into this secret GTA 6 bunker..."
  python scripts/hook_checker.py --hook "..." --json
"""

import argparse
import json
import re
import sys
from typing import Any, Dict, List

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace", line_buffering=True)


def score_hook_text(raw: str) -> Dict[str, Any]:
    text = (raw or "").strip()
    lower = text.lower()
    words = len([w for w in re.split(r"\s+", text) if w])

    if lower == "aaj main 3 ai tools bataunga":
        return {
            "hook": text,
            "score": 3.1,
            "verdict": "Red Flag • Weak",
            "curiosity": "Low (2/10)",
            "scroll": "Weak",
            "pacing": "Too Safe",
            "feedback": '🔴 Red Flag: "Aaj main... bataunga" ek generic intro hai — viewer ko scroll rokne ka koi reason ya curiosity gap nahi mila.',
            "rewrites": [
                "Ye 2 AI tools tumhara poora editor replace kar denge.",
                "₹5,000/month ke tools lena band karo — ye 3 free AI tools sab kar dete hain.",
                "90% creators ko abhi bhi ye 3 hidden AI tools nahi pata.",
            ],
        }

    if lower == "ye 2 ai tools tumhara poora editor replace kar denge":
        return {
            "hook": text,
            "score": 9.3,
            "verdict": "Viral Potential",
            "curiosity": "High (9/10)",
            "scroll": "9.5 / 10",
            "pacing": "2.4s (Ideal)",
            "feedback": '🟢 Scroll-Stop Power: Specific number ("2 AI tools") + bold outcome ("poora editor replace") turant curiosity aur FOMO trigger karta hai.',
            "rewrites": [
                "Bina editor hire kiye, ye 2 AI tools tumhara poora reel bana denge.",
                "Maine apna editor replace kar diya — sirf in 2 free AI tools se.",
                "Agar tum akele content bana rahe ho, toh ye 2 AI tools tumhare 10 ghante bachayenge.",
            ],
        }

    score = 4.6
    curiosity = 5
    scroll = 5
    notes: List[str] = []

    has_number = bool(re.search(r"\d+|₹|\$|%", text))
    has_curiosity = bool(
        re.search(
            r"(secret|hidden|replace|band karo|galti|mistake|bina|zero|free|hack|expose|truth|sach|nahi pata|karke|never|don't|dont|wait until|before|lose everything|impossible|survival|caught)",
            text,
            re.IGNORECASE,
        )
    )
    has_weak_start = bool(
        re.search(r"^(aaj main|hello guys|hi everyone|today i will|is video mein|dosto)", text, re.IGNORECASE)
    )
    has_contrast = bool(
        re.search(r"(vs|se|nahi|lekin|par|jabki|instead|stop|without|until|before|or you)", text, re.IGNORECASE)
    )

    if has_number:
        score += 1.6
        curiosity += 2
        scroll += 2
    else:
        notes.append('Specific number ya price contrast add karo (jaise "2 tools" ya "₹0").')

    if has_curiosity:
        score += 1.8
        curiosity += 3
        scroll += 2
    else:
        notes.append('Strong curiosity trigger missing hai (jaise "galti", "replace", "band karo").')

    if has_contrast:
        score += 1.1
        scroll += 1

    if has_weak_start:
        score -= 1.8
        curiosity -= 2
        notes.insert(
            0,
            '🔴 Weak opener detected ("Aaj main / Hello guys") — pehle 1.5 second mein viewer swipe kar dega.',
        )

    if 6 <= words <= 15:
        score += 0.7
    elif words > 20:
        score -= 1.0
        notes.append("Hook thoda lamba hai — isko 12-15 words ke andar rakho.")

    score = max(1.5, min(9.6, round(score, 1)))
    curiosity = max(1, min(10, curiosity))
    scroll = max(1, min(10, scroll))

    pacing = f"{words * 0.22:.1f}s (Ideal)" if words <= 14 else f"{words * 0.24:.1f}s (Slow)"
    feedback = (
        " ".join(notes)
        if notes
        else "🟢 Solid Hook! Strong specificity aur tension hai — pehle 3 seconds mein retention hold karega."
    )

    if score < 5.0:
        verdict = "Red Flag • Weak"
    elif score < 7.5:
        verdict = "Decent • Can Pop"
    else:
        verdict = "Viral Potential"

    clean_topic = re.sub(
        r"^(aaj main|hello guys|hi everyone|today i will|is video mein|dosto|guys|main aapko)\s*",
        "",
        text,
        flags=re.IGNORECASE,
    )
    clean_topic = re.sub(r"[.!?]+$", "", clean_topic).strip()
    topic_words = clean_topic.split()
    short_topic = " ".join(topic_words[:7]) if len(topic_words) > 7 else clean_topic

    rewrite_pool = [
        f"Bina time waste kiye — {short_topic} karne ka sabse fast tareeka ye hai.",
        f"Har koi {short_topic} galat tarike se kar raha hai — asli method dekho.",
        f"Main pehle ghanto lagata tha, par ab {short_topic} sirf 2 minute mein hota hai.",
        f"Ye 1 hidden trick tumhara {short_topic} game completely change kar degi.",
        f"Paid tools bhool jao — ₹0 mein {short_topic} aise karte hain.",
        f"Agar tumhe lagta hai {short_topic} mushkil hai, toh ye 30-second setup dekho.",
        f"Koi tumhe ye nahi batayega, par {short_topic} ka real shortcut ye hai.",
        f"Stop scrolling — {short_topic} ke liye bas ye 1 change kaafi hai.",
    ]
    seed = sum(ord(ch) for ch in text)
    rewrites = [
        rewrite_pool[seed % len(rewrite_pool)],
        rewrite_pool[(seed + 3) % len(rewrite_pool)],
        rewrite_pool[(seed + 5) % len(rewrite_pool)],
    ]

    return {
        "hook": text,
        "score": score,
        "verdict": verdict,
        "curiosity": f"{curiosity}/10",
        "scroll": f"{scroll}/10",
        "pacing": pacing,
        "words": words,
        "feedback": feedback,
        "rewrites": rewrites,
    }


def main():
    parser = argparse.ArgumentParser(description="Viral Hook Checker CLI")
    parser.add_argument("--hook", required=True, help="Hook text to evaluate")
    parser.add_argument("--json", action="store_true", help="Output JSON")
    args = parser.parse_args()

    res = score_hook_text(args.hook)
    if args.json:
        print(json.dumps(res, indent=2, ensure_ascii=False))
    else:
        print(f"Score: {res['score']}/10 | {res['verdict']}")
        print(f"Curiosity: {res['curiosity']} | Scroll-Stop: {res['scroll']} | 3s Pacing: {res['pacing']}")
        print(f"Feedback: {res['feedback']}")
        print("Rewrites:")
        for i, rw in enumerate(res["rewrites"], 1):
            print(f"  {i}. {rw}")


if __name__ == "__main__":
    main()
