# GTA 6 Viral Vault — 7-Day USA/English Content & Growth Plan (2026-12-23 to 2026-12-29)

**Audit & Verification Snapshot (2026-12-22 23:30 IST):**
- **YouTube (`@GTA6ViralVault-2026`):** `4` subscribers | `39` videos | `6,614` total views (`publish.py --test` OAuth token LIVE & healthy). Recent Shorts `#22–#25` (`zUZObL8fG1A` `2` views, `rMZfaa_q820` `9` views, `xOlBJAv912U` `1` view, `aO7MnvA5dUc` `0` views) suffered from `#shorts #Shorts` double-tag title overflow (`62–65` chars, `title.py` `76–80/100`) — now fixed in `publish.py` (`ab2436e`).
- **Instagram (`@gta6viralvault2026`):** `1` follower | `33` media posts (`0–1` likes on recent 10 Reels, `0` comments, `0` active Stories).
- **Facebook Page (`GTA 6 Viral Vault`):** `38` followers | recent 10 posts `0–1` likes, `0` comments/shares, `0` Stories.
- **Competitor Scan (`check_reference_channels.py` + `yt-viral/swipe.py`):** `19` trending GTA 6 videos scanned; top US outlier `TypicalGamer` (*Robbing TRILLIONAIRE Mansions*, `413K` views, `2.21x` median).
- **Queue Recovery & 3-Layer Gate Replacements:**
  - Restored `#26–#28` (`2026-12-23`..`2026-12-25`) which had been dropped from `status.csv` during `7f84778` CI sync.
  - Replaced initial `#29` (UFO raw mic clipping `3.0/10` Earshot & Zorrusso low-action `68/100` AI Studio) with `TypicalGamer` 5-Star Cop Car Highway Chase (`92/100` AI Studio, `5.0/10` Earshot).
  - Replaced initial `#32` (Bunker Red Phone robotic intercom clash `3.0–4.0/10` Earshot) with `Kai Cenat & IShowSpeed` 4-Star Glass Wall Crash (`92/100` AI Studio, `5.0/10` Earshot).
  - Mastered `#30` (`85/100` AI Studio, `5.0/10` Earshot) and `#31` (`92/100` AI Studio, `5.0/10` Earshot).

## Strict Production & Cadence Rules Enforced
1. **Max 1 Clip/Day Gate:** Enforced via `scheduled_date` (`2026-12-23` to `2026-12-29`) in `status.csv`.
2. **Duration & Layout:** `29.5s–34.5s`, `1080x1920` 60fps 9:16 split-screen (ambient blurred background, `1080x810` 4:3 centered action, calibrated sharp facecams, floating white rounded Hook Card, `@gta6viralvault2026` watermark pill, `48kHz` stereo AAC).
3. **3-Layer Verification Gate Passed (7/7 `VIRAL_PASS`):** Every scheduled clip cleared `yt-package/title.py` (`98–100/100`, `<=60` chars), `hook_checker.py` (`8.7–9.6/10`), `/earshot` (`-13.0` to `-15.6 LUFS`, `0` clipped samples, `5.0–6.0/10`), and Google AI Studio (`85–92/100`).

---

## 7-Day Verified Schedule (`max 1 clip/day`)

| Date (IST) | Clip | Duration | Formula | Title (`<= 60` chars, `title.py` / `hook_checker`) | Earshot (LUFS / LLM) | AI Studio | Story / Post / Thumb Assets |
|---|---|---:|---|---|---|---|---|
| **2026-12-23** | `us_vault_clip_26.mp4` | `31.1s` | Actionable Tip (`How To`) | `How He Saved $94,900 Stash Bags in GTA 6! 💰 #shorts` (`51c`, `100/100`, `9.6/10`) | `-14.5 LUFS` / `5.0/10` | **`90/100`** | `story_us_vault_clip_26.jpg` / `post_us_vault_clip_26.jpg` / `thumb_us_vault_clip_26.jpg` (`TRUCK BED TRICK`) |
| **2026-12-24** | `us_vault_clip_27.mp4` | `32.8s` | Creator Reaction | `TypicalGamer Risked GTA 6 Stealth for a Floaty?! 😂 #shorts` (`58c`, `100/100`, `8.7/10`) | `-14.0 LUFS` / `6.0/10` | **`92/100`** | `story_us_vault_clip_27.jpg` / `post_us_vault_clip_27.jpg` / `thumb_us_vault_clip_27.jpg` (`POOL BUSTED`) |
| **2026-12-25** | `us_vault_clip_28.mp4` | `31.0s` | Creator Reaction | `IShowSpeed Regretted This GTA 6 Dark Trap! 😱 #shorts` (`52c`, `100/100`, `9.6/10`) | `-13.0 LUFS` / `5.0/10` | **`85/100`** | `story_us_vault_clip_28.jpg` / `post_us_vault_clip_28.jpg` / `thumb_us_vault_clip_28.jpg` (`LIGHTS WENT OUT`) |
| **2026-12-26** | `us_vault_clip_29.mp4` | `32.1s` | Creator Reaction | `TypicalGamer Hijacked a Cop Car at 5 Stars! 🚨 #shorts` (`53c`, `98/100`, `8.7/10`) | `-14.8 LUFS` / `5.0/10` | **`92/100`** | `story_us_vault_clip_29.jpg` / `post_us_vault_clip_29.jpg` / `thumb_us_vault_clip_29.jpg` (`HIGHWAY ROADBLOCK`) |
| **2026-12-27** | `us_vault_clip_30.mp4` | `34.5s` | Creator Reaction | `NOOSE Obliterated TypicalGamer at GTA 6 Prison! 💀 #shorts` (`57c`, `100/100`, `9.6/10`) | `-14.0 LUFS` / `5.0/10` | **`85/100`** | `story_us_vault_clip_30.jpg` / `post_us_vault_clip_30.jpg` / `thumb_us_vault_clip_30.jpg` (`SNIPER COMEBACK`) |
| **2026-12-28** | `us_vault_clip_31.mp4` | `29.5s` | Actionable Warning (`Never`) | `Never Read Chat on a GTA 6 Military Tower! 💀 #shorts` (`52c`, `100/100`, `9.6/10`) | `-15.0 LUFS` / `5.0/10` | **`92/100`** | `story_us_vault_clip_31.jpg` / `post_us_vault_clip_31.jpg` / `thumb_us_vault_clip_31.jpg` (`INSTANT KARMA`) |
| **2026-12-29** | `us_vault_clip_32.mp4` | `30.0s` | Creator Reaction | `Kai Cenat Hit a Fake Glass Wall at 4 Stars! 💀 #shorts` (`53c`, `98/100`, `8.7/10`) | `-15.6 LUFS` / `5.0/10` | **`92/100`** | `story_us_vault_clip_32.jpg` / `post_us_vault_clip_32.jpg` / `thumb_us_vault_clip_32.jpg` (`GTR POLICE CHASE`) |
