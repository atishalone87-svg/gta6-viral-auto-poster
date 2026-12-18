# GTA 6 Viral Vault — 7-Day USA/English Content & Growth Plan (2026-12-19 to 2026-12-25)

**Audit & Verification Snapshot (2026-12-18 IST):**
- **YouTube (`@GTA6ViralVault-2026`):** `17` recent items audited (`yt_agent_channel_audit.json`). **Action Required:** YouTube OAuth refresh token expired/revoked (`invalid_grant: Token has been expired or revoked`), causing `#20` (`2026-12-17`) and `#21` (`2026-12-18`) YouTube uploads to fail while Instagram Reels posted. Re-run `python scripts/auth_youtube.py` locally and update `YOUTUBE_TOKEN_JSON` in GitHub Secrets.
- **Instagram (`@gta6viralvault2026`):** `1` follower (`+1`), `28` media posts. Top recent Reels: `DgwUXDhh4I-` (`18` likes), `Dgx34PDh2y1` (`18` likes), `Dg0cUlyh7sL` (`14` likes).
- **Facebook Page (`GTA 6 Viral Vault`):** `38` followers (`+2` from `36`).
- **3-Layer Gate Caught & Replaced Weak Queue:**
  - `repost_clip_21.mp4`: `REJECT` (`45/100` AI Studio, `3.0/10` Earshot).
  - `repost_clip_22.mp4`: `NEEDS_REWORK` (`88/100` AI Studio, `4.0/10` Earshot). Replaced with fresh Lombank ambush clip.
  - `repost_clip_23.mp4`: `REJECT` (`35/100` AI Studio — false "Rage Quit" headline caught + abrupt cut, `3.0/10` Earshot). Replaced with fresh TypicalGamer 4-star breach clip.

## Strict Production & Cadence Rules Enforced
1. **Max 1 Clip/Day Gate:** Enforced via `scheduled_date` (`2026-12-19` to `2026-12-25`) in `status.csv`.
2. **Duration & Layout:** `29.2s–33.7s`, `1080x1920` 60fps 9:16 split-screen (ambient blurred background, `1080x810` 4:3 centered action, calibrated sharp facecams, floating white rounded Hook Card, `@gta6viralvault2026` watermark pill, `48kHz` stereo AAC).
3. **3-Layer Verification Gate Passed (7/7 `VIRAL_PASS`):** Every scheduled clip cleared `yt-package/title.py` (`98–100/100`), `hook_checker.py` (`8.7–9.6/10`), `/earshot` (`-13.0` to `-15.1 LUFS`, `-1.0` to `-2.0 dBTP`, `5.0–6.0/10`), and Google AI Studio (`85–92/100`).

---

## 7-Day Verified Schedule (`max 1 clip/day`)

| Date (IST) | Clip | Duration | Formula | Title (`<= 60` chars, `title.py` / `hook_checker`) | Earshot (LUFS / LLM) | AI Studio | Story / Post / Thumb Assets |
|---|---|---:|---|---|---|---|---|
| **2026-12-19** | `us_vault_clip_22.mp4` | `30.8s` | Actionable Warning | `Never Trap Yourself in a GTA 6 Bank! 🚨 #shorts` (`46c`, `100/100`, `9.6/10`) | `-15.1 LUFS` / `5.0/10` | **`92/100`** | `story_us_vault_clip_22.jpg` / `post_us_vault_clip_22.jpg` / `thumb_us_vault_clip_22.jpg` (`4-STAR AMBUSH`) |
| **2026-12-20** | `us_vault_clip_23.mp4` | `29.2s` | Creator Reaction | `How TypicalGamer Survived a 4-Star Bank Ambush! 💥 #shorts` (`57c`, `98/100`, `9.6/10`) | `-14.3 LUFS` / `5.0/10` | **`92/100`** | `story_us_vault_clip_23.jpg` / `post_us_vault_clip_23.jpg` / `thumb_us_vault_clip_23.jpg` (`ADRENALINE ESCAPE`) |
| **2026-12-21** | `us_vault_clip_24.mp4` | `33.7s` | Hidden Detail / Easter Egg | `President Bunker Code & 1922 Pistol in GTA 6! 🤯 #shorts` (`55c`, `100/100`, `9.6/10`) | `-14.3 LUFS` / `5.0/10` | **`85/100`** | `story_us_vault_clip_24.jpg` / `post_us_vault_clip_24.jpg` / `thumb_us_vault_clip_24.jpg` (`OBSESS HATCH`) |
| **2026-12-22** | `us_vault_clip_25.mp4` | `32.6s` | Creator Reaction | `NPC Pulled a Gun During GTA 6 Mansion Heist! 😱 #shorts` (`54c`, `100/100`, `9.6/10`) | `-14.8 LUFS` / `6.0/10` | **`92/100`** | `story_us_vault_clip_25.jpg` / `post_us_vault_clip_25.jpg` / `thumb_us_vault_clip_25.jpg` (`NO WITNESSES`) |
| **2026-12-23** | `us_vault_clip_26.mp4` | `31.1s` | Actionable Tip (`How To`) | `How He Saved $94,900 Stash Bags in GTA 6! 💰 #shorts` (`51c`, `100/100`, `9.6/10`) | `-14.5 LUFS` / `5.0/10` | **`90/100`** | `story_us_vault_clip_26.jpg` / `post_us_vault_clip_26.jpg` / `thumb_us_vault_clip_26.jpg` (`TRUCK BED TRICK`) |
| **2026-12-24** | `us_vault_clip_27.mp4` | `32.8s` | Creator Reaction | `TypicalGamer Risked GTA 6 Stealth for a Floaty?! 😂 #shorts` (`58c`, `100/100`, `8.7/10`) | `-14.0 LUFS` / `6.0/10` | **`92/100`** | `story_us_vault_clip_27.jpg` / `post_us_vault_clip_27.jpg` / `thumb_us_vault_clip_27.jpg` (`POOL BUSTED`) |
| **2026-12-25** | `us_vault_clip_28.mp4` | `31.0s` | Creator Reaction | `IShowSpeed Regretted This GTA 6 Dark Trap! 😱 #shorts` (`52c`, `100/100`, `9.6/10`) | `-13.0 LUFS` / `5.0/10` | **`85/100`** | `story_us_vault_clip_28.jpg` / `post_us_vault_clip_28.jpg` / `thumb_us_vault_clip_28.jpg` (`LIGHTS WENT OUT`) |
