"""
Batch US/English Viral Clip & Asset Generator (scripts/render_us_vault_batch.py)
Generates Clips #13-#19 (29-35s, 1080x1920 split-screen, 48kHz stereo) + 9:16 Story promo cards
+ 4:5 IG/FB Feed Post cards + 16:9 YouTube thumbnails + USA SEO metadata.
"""

import json
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter

WORKSPACE_DIR = Path(__file__).resolve().parent.parent
CAND_DIR = WORKSPACE_DIR / "temp_work" / "candidates"
TEMP_WORK_DIR = WORKSPACE_DIR / "temp_work"
FINAL_CLIPS_DIR = WORKSPACE_DIR / "final_clips"
STORIES_DIR = FINAL_CLIPS_DIR / "stories"
POSTS_DIR = FINAL_CLIPS_DIR / "posts"
ASSETS_SFX_DIR = WORKSPACE_DIR / "assets" / "sfx"

CLIPS_SPEC = [
    {
        "index": 13,
        "filename": "us_vault_clip_13.mp4",
        "src": "c01_speed_ufo.mp4",
        "layout": "speed_solo",
        "start": 0.5,
        "dur": 29.5,
        "climax": 14.5,
        "scheduled_date": "2026-12-10",
        "formula": "Hidden Detail / Easter Egg",
        "source_url": "https://www.youtube.com/watch?v=izXcd-bU72k",
        "viral_title": "IShowSpeed Found a Real UFO in GTA 6! 🛸 #shorts",
        "thumb_text": "ALIEN BEAM",
        "hook_headline": "REAL UFO ABDUCTION IN GTA 6?! 🛸",
        "l1": [("REAL UFO ", "slate"), ("ABDUCTION ", "red"), ("IN GTA 6?! ", "slate"), ("🛸", "em")],
        "l2": [("Speed: ", "slate"), ("“OH MY GOD! THE ALIENS!” ", "red"), ("😱", "em")],
        "opening_hook": "If you see this blue light in GTA 6, run before the UFO takes you!",
        "feed_question": "Have you triggered the UFO abduction Easter Egg in Vice City yet? Drop YES or NO below! 👇",
        "hashtags": "#gta6 #ishowspeed #gtavi #easteregg #ufo #gamingclips #shorts",
        "tags": ["GTA 6", "GTA 6 UFO", "GTA 6 Easter Egg", "IShowSpeed", "IShowSpeed GTA 6", "GTA VI", "Vice City", "GTA 6 Secrets", "Gaming Shorts", "Shorts"],
    },
    {
        "index": 14,
        "filename": "us_vault_clip_14.mp4",
        "src": "c04_speed_lockin.mp4",
        "layout": "speed_solo",
        "start": 1.0,
        "dur": 31.0,
        "climax": 15.0,
        "scheduled_date": "2026-12-11",
        "formula": "Hidden Detail / Easter Egg",
        "source_url": "https://www.youtube.com/watch?v=izXcd-bU72k",
        "viral_title": "IShowSpeed Summoned a Demon in GTA 6! 😈 #shorts",
        "thumb_text": "FLOATING GHOST",
        "hook_headline": "DEMON RITUAL EASTER EGG! 😈",
        "l1": [("DEMON RITUAL ", "red"), ("EASTER EGG ", "slate"), ("IN GTA 6! ", "slate"), ("😈", "em")],
        "l2": [("Speed: ", "slate"), ("“LOCK IN! WHAT THE— OH NO!” ", "red"), ("😱", "em")],
        "opening_hook": "Wait until you see what happens when Speed completes this GTA 6 ritual!",
        "feed_question": "Scariest GTA 6 Easter Egg so far? Rate this demon ritual 1–10! 👇",
        "hashtags": "#gta6 #ishowspeed #gtavi #gta6eastereggs #horrorgaming #gamingreels #shorts",
        "tags": ["GTA 6", "GTA 6 Demon Easter Egg", "GTA 6 Horror", "IShowSpeed", "GTA 6 Secrets", "Rockstar Games", "GTA VI", "Shorts"],
    },
    {
        "index": 15,
        "filename": "us_vault_clip_15.mp4",
        "src": "c02_speed_bunker.mp4",
        "layout": "speed_solo",
        "start": 2.0,
        "dur": 33.5,
        "climax": 13.5,
        "scheduled_date": "2026-12-12",
        "formula": "Actionable Warning",
        "source_url": "https://www.youtube.com/watch?v=izXcd-bU72k",
        "viral_title": "Never Enter This Alien Bunker in GTA 6! 💀 #shorts",
        "thumb_text": "RED LOCKDOWN",
        "hook_headline": "NEVER ENTER THIS BUNKER! 🚨",
        "l1": [("NEVER ENTER ", "red"), ("THIS GTA 6 BUNKER! ", "slate"), ("🚨", "em")],
        "l2": [("Speed: ", "slate"), ("“WE’RE ABOUT TO DIE! RUN!” ", "red"), ("💀", "em")],
        "opening_hook": "Never go into this secret GTA 6 bunker without an escape plan or you lose everything!",
        "feed_question": "Would you survive this red-alert bunker lockdown? Tag your duo! 👇",
        "hashtags": "#gta6 #ishowspeed #gtavi #gta6tips #gamingclips #viralgaming #shorts",
        "tags": ["GTA 6", "GTA 6 Bunker", "GTA 6 Tips", "IShowSpeed", "Alien Bunker GTA 6", "GTA VI Gameplay", "Shorts"],
    },
    {
        "index": 16,
        "filename": "us_vault_clip_16.mp4",
        "src": "c08_kai_speed_20sec.mp4",
        "layout": "kai_speed",
        "start": 6.5,
        "dur": 33.5,
        "climax": 25.0,
        "scheduled_date": "2026-12-13",
        "formula": "Creator Reaction",
        "source_url": "https://www.youtube.com/watch?v=Hcg067atjCU",
        "viral_title": "Speed & Kai's 26-Second $1M GTA 6 Finish! ⏱️ #shorts",
        "thumb_text": "DUAL BAG CLUTCH",
        "hook_headline": "26 SECONDS LEFT FOR $1 MILLION! ⏱️",
        "l1": [("26 SECONDS LEFT ", "red"), ("FOR $1 MILLION! ", "slate"), ("⏱️", "em")],
        "l2": [("Kai & Speed: ", "slate"), ("“7 SECONDS! NO WAY!” ", "red"), ("😱", "em")],
        "opening_hook": "You have 26 seconds and $334K on your back—watch if Kai makes it!",
        "feed_question": "Best duo in GTA 6 history: Kai Cenat or IShowSpeed? Vote in comments! 👇",
        "hashtags": "#gta6 #kaicenat #ishowspeed #gtavi #heist #gamingreels #shorts",
        "tags": ["GTA 6", "Kai Cenat", "IShowSpeed", "Kai and Speed GTA 6", "GTA 6 Heist", "GTA 6 1 Million", "Shorts"],
    },
    {
        "index": 17,
        "filename": "us_vault_clip_17.mp4",
        "src": "c07_kai_speed_died.mp4",
        "layout": "kai_speed",
        "start": 4.0,
        "dur": 33.0,
        "climax": 8.5,
        "scheduled_date": "2026-12-14",
        "formula": "Creator Reaction",
        "source_url": "https://www.youtube.com/watch?v=Hcg067atjCU",
        "viral_title": "Kai Cenat Lost His Lead at 5 Stars! 💀 #shorts",
        "thumb_text": "SWAT WASTED HIM",
        "hook_headline": "5-STAR SWAT AMBUSH WIPED HIM! 🚔",
        "l1": [("KAI LOST IT ALL ", "red"), ("AT 5 STARS! ", "slate"), ("🚔", "em")],
        "l2": [("Speed: ", "slate"), ("“HE DIED! HIS MONEY RESTARTS!” ", "red"), ("💀", "em")],
        "opening_hook": "Never get greedy at 5 stars in GTA 6 or you lose your entire lead in 1 second!",
        "feed_question": "Should Kai have left earlier or fought the 5-star SWAT team? 👇",
        "hashtags": "#gta6 #kaicenat #ishowspeed #gtavi #5stars #gtafails #shorts",
        "tags": ["GTA 6", "Kai Cenat", "IShowSpeed", "GTA 6 5 Stars", "GTA 6 Wasted", "GTA VI", "Shorts"],
    },
    {
        "index": 18,
        "filename": "us_vault_clip_18.mp4",
        "src": "c09_kai_atm_truck.mp4",
        "layout": "kai_solo",
        "start": 3.0,
        "dur": 33.5,
        "climax": 20.0,
        "scheduled_date": "2026-12-15",
        "formula": "Actionable Tip (How To)",
        "source_url": "https://www.youtube.com/watch?v=S3NEzaumEnQ",
        "viral_title": "How To Rip Open ATMs Fast in GTA 6! 💰 #shorts",
        "thumb_text": "TOW TRUCK TRICK",
        "hook_headline": "HOW TO RIP OPEN ATMS IN GTA 6! 💰",
        "l1": [("HOW TO RIP OPEN ", "red"), ("ATMS IN GTA 6! ", "slate"), ("💰", "em")],
        "l2": [("Kai Cenat: ", "slate"), ("“YOU CAN PULL OUT ATMS?!” ", "red"), ("🤯", "em")],
        "opening_hook": "Here is how you can rip open any ATM in GTA 6 in seconds for fast cash!",
        "feed_question": "Did you know you can yank ATMs out of the wall with a tow truck in GTA 6? 💰👇",
        "hashtags": "#gta6 #kaicenat #gtavi #gta6tips #gta6money #gamingclips #shorts",
        "tags": ["GTA 6", "How To Make Money GTA 6", "GTA 6 ATM", "Kai Cenat", "GTA 6 Tips", "GTA VI", "Shorts"],
    },
    {
        "index": 19,
        "filename": "us_vault_clip_19.mp4",
        "src": "c10_kai_airsupport.mp4",
        "layout": "kai_solo",
        "start": 4.5,
        "dur": 33.5,
        "climax": 10.0,
        "scheduled_date": "2026-12-16",
        "formula": "Actionable Warning",
        "source_url": "https://www.youtube.com/watch?v=S3NEzaumEnQ",
        "viral_title": "Never Skip Bank Vault Boxes in GTA 6! 💸 #shorts",
        "thumb_text": "SHOOT EVERY SAFE",
        "hook_headline": "NEVER SKIP BANK VAULT BOXES! 💸",
        "l1": [("NEVER SKIP ", "red"), ("VAULT BOXES IN GTA 6! ", "slate"), ("💸", "em")],
        "l2": [("4-Star Police: ", "slate"), ("“REQUESTING AIR SUPPORT!” ", "red"), ("🚁", "em")],
        "opening_hook": "Stop leaving free cash behind—you can shoot open every vault box in GTA 6!",
        "feed_question": "Fastest way to loot a GTA 6 bank vault before SWAT breaches—shoot or drill? 👇",
        "hashtags": "#gta6 #kaicenat #gtavi #bankheist #gta6tips #gamingreels #shorts",
        "tags": ["GTA 6", "GTA 6 Bank Robbery", "GTA 6 Vault", "Kai Cenat", "GTA 6 Tips", "GTA VI", "Shorts"],
    },
]


def generate_hook_card(c: dict, out_path: Path, width: int = 980, height: int = 166) -> Path:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    pad = 18
    total_w, total_h = width + pad * 2, height + pad * 2

    base = Image.new("RGBA", (total_w, total_h), (0, 0, 0, 0))
    shadow = Image.new("RGBA", (total_w, total_h), (0, 0, 0, 0))
    s_draw = ImageDraw.Draw(shadow)
    box = [pad, pad, pad + width, pad + height]
    s_draw.rounded_rectangle([box[0], box[1] + 8, box[2], box[3] + 8], radius=28, fill=(0, 0, 0, 115))
    shadow = shadow.filter(ImageFilter.GaussianBlur(14))
    base.paste(shadow, (0, 0), shadow)

    card = Image.new("RGBA", (total_w, total_h), (0, 0, 0, 0))
    c_draw = ImageDraw.Draw(card)
    c_draw.rounded_rectangle(box, radius=28, fill=(255, 255, 255, 255), outline=(226, 232, 240, 255), width=2)

    f_bold = ImageFont.truetype("C:/Windows/Fonts/seguibl.ttf", 35)
    f_sub = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 27)
    f_em1 = ImageFont.truetype("C:/Windows/Fonts/seguiemj.ttf", 35)
    f_em2 = ImageFont.truetype("C:/Windows/Fonts/seguiemj.ttf", 27)
    slate = (15, 23, 42, 255)
    red = (225, 29, 72, 255)

    def draw_row(tokens, y_c, f_txt, f_em):
        items, tot_w = [], 0
        for txt, kind in tokens:
            is_em = kind == "em"
            fnt = f_em if is_em else f_txt
            col = None if is_em else (red if kind == "red" else slate)
            bb = (
                c_draw.textbbox((0, 0), txt, font=fnt, embedded_color=True)
                if is_em
                else c_draw.textbbox((0, 0), txt, font=fnt)
            )
            w = 10 if txt == " " else (bb[2] - bb[0])
            items.append((txt, col, fnt, is_em, w))
            tot_w += w
        x = (pad + width // 2) - tot_w / 2
        for txt, col, fnt, is_em, w in items:
            if is_em:
                c_draw.text((x, y_c), txt, font=fnt, anchor="lm", embedded_color=True)
            else:
                c_draw.text((x, y_c), txt, font=fnt, fill=col, anchor="lm")
            x += w

    draw_row(c["l1"], pad + 52, f_bold, f_em1)
    draw_row(c["l2"], pad + 114, f_sub, f_em2)
    base.paste(card, (0, 0), card)
    base.save(out_path)
    return out_path


def build_split_vf(layout: str, climax_t: float) -> str:
    # Base: 1080x1920 ambient blurred bg + 1080x810 4:3 centered gameplay at y=480
    # Zoom punch-in + 0.4s subtle shake around climax_t
    fg_crop = (
        f"[v_fg_in]crop=w='if(between(t,{climax_t-0.2},{climax_t+2.5}),1300,1440)':"
        f"h='if(between(t,{climax_t-0.2},{climax_t+2.5}),975,1080)':"
        f"x='240 + if(between(t,{climax_t-0.2},{climax_t+2.5}),70,0) + if(between(t,{climax_t},{climax_t+0.4}),12*sin(2*PI*18*(t-{climax_t})),0)':"
        f"y='if(between(t,{climax_t-0.2},{climax_t+2.5}),52,0) + if(between(t,{climax_t},{climax_t+0.4}),9*cos(2*PI*24*(t-{climax_t})),0)',"
        "scale=1080:810:flags=bicubic[fg];"
    )
    bg_filt = "[v_bg_in]scale=344:192,crop=108:192,boxblur=6:2,eq=brightness=-0.15,scale=1080:1920:flags=bilinear[bg];"

    if layout == "speed_solo":
        # Calibrated from grid_speed_solo.jpg: x=0..430, y=385..678
        return (
            "[0:v]split=3[v_bg_in][v_fg_in][v_cam];"
            + bg_filt
            + fg_crop
            + "[v_cam]crop=430:290:0:385,scale=370:250:flags=bicubic[cam];"
            "[bg][fg]overlay=0:480[v1];"
            "[v1][cam]overlay=355:1305[v2];"
            "[v2][1:v]overlay=32:225,setsar=1[vout]"
        )
    elif layout == "kai_solo":
        # Calibrated from grid_kai_solo.jpg: x=0..420, y=350..605
        return (
            "[0:v]split=3[v_bg_in][v_fg_in][v_cam];"
            + bg_filt
            + fg_crop
            + "[v_cam]crop=420:255:0:350,scale=396:240:flags=bicubic[cam];"
            "[bg][fg]overlay=0:480[v1];"
            "[v1][cam]overlay=342:1310[v2];"
            "[v2][1:v]overlay=32:225,setsar=1[vout]"
        )
    else:
        # Calibrated from grid_kai_speed.jpg: Kai x=0..240,y=315..565 | Speed x=1675..1920,y=285..478
        return (
            "[0:v]split=4[v_bg_in][v_fg_in][v_kai][v_spd];"
            + bg_filt
            + fg_crop
            + "[v_kai]crop=240:250:0:315,scale=260:270:flags=bicubic[kai];"
            "[v_spd]crop=245:193:1675:285,scale=304:240:flags=bicubic[spd];"
            "[bg][fg]overlay=0:480[v1];"
            "[v1][kai]overlay=110:1298[v2];"
            "[v2][spd]overlay=666:1313[v3];"
            "[v3][1:v]overlay=32:225,setsar=1[vout]"
        )


def generate_social_assets(c: dict, out_video: Path, card_png: Path):
    """Creates 16:9 YouTube Thumb (1280x720), 9:16 Story Card (1080x1920), and 4:5 Feed Post (1080x1350)."""
    STORIES_DIR.mkdir(parents=True, exist_ok=True)
    POSTS_DIR.mkdir(parents=True, exist_ok=True)

    stem = out_video.stem
    raw_video = CAND_DIR / c["src"]
    snap_time = c["start"] + c["climax"]
    raw_snap = TEMP_WORK_DIR / f"snap_{stem}.jpg"
    subprocess.run(
        ["ffmpeg", "-y", "-ss", str(snap_time), "-i", str(raw_video), "-frames:v", "1", "-q:v", "2", str(raw_snap)],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
    )

    src_im = Image.open(raw_snap).convert("RGB")
    card_im = Image.open(card_png).convert("RGBA")
    f_badge = ImageFont.truetype("C:/Windows/Fonts/seguibl.ttf", 36)
    f_cta = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 32)
    f_post_big = ImageFont.truetype("C:/Windows/Fonts/seguibl.ttf", 58)

    # 1. 1280x720 YouTube Thumb (distinct 3-word badge at bottom-center, non-duplicating)
    yt_thumb = src_im.resize((1280, 720), Image.Resampling.LANCZOS)
    yt_dr = ImageDraw.Draw(yt_thumb)
    badge_txt = c["thumb_text"]
    bb = yt_dr.textbbox((0, 0), badge_txt, font=f_post_big)
    bw, bh = bb[2] - bb[0], bb[3] - bb[1]
    bx = (1280 - bw - 56) // 2
    by = 600
    yt_dr.rounded_rectangle([bx, by, bx + bw + 56, by + bh + 34], radius=20, fill=(225, 29, 72), outline=(255, 255, 255), width=4)
    yt_dr.text((640, by + (bh + 34) // 2 - 4), badge_txt, font=f_post_big, fill=(255, 255, 255), anchor="mm")
    yt_thumb.save(FINAL_CLIPS_DIR / f"thumb_{stem}.jpg", quality=92)

    # 2. 1080x1920 IG/FB Story Card (full 16:9 preview so facecams are never sliced)
    bg_story = src_im.resize((1080, 1920), Image.Resampling.BILINEAR).filter(ImageFilter.GaussianBlur(28))
    bg_story = Image.eval(bg_story, lambda p: int(p * 0.65))
    fg_story = src_im.resize((1024, 576), Image.Resampling.LANCZOS)
    bg_story.paste(fg_story, (28, 635))
    story_rgba = bg_story.convert("RGBA")
    story_rgba.paste(card_im.resize((1016, 202), Image.Resampling.LANCZOS), (32, 370), card_im.resize((1016, 202), Image.Resampling.LANCZOS))
    st_dr = ImageDraw.Draw(story_rgba)
    st_dr.rounded_rectangle([320, 260, 760, 330], radius=35, fill=(225, 29, 72, 255))
    st_dr.text((540, 295), "NEW GTA 6 DROP", font=f_badge, fill=(255, 255, 255, 255), anchor="mm")
    st_dr.rounded_rectangle([220, 1300, 860, 1380], radius=40, fill=(15, 23, 42, 235), outline=(255, 255, 255, 200), width=2)
    st_dr.text((540, 1340), "WATCH FULL CLIP ON REELS", font=f_cta, fill=(255, 255, 255, 255), anchor="mm")
    story_rgba.convert("RGB").save(STORIES_DIR / f"story_{stem}.jpg", quality=92)

    # 3. 1080x1350 (4:5) IG/FB Feed Post Asset (full 16:9 preview so facecams are intact)
    bg_post = src_im.resize((1080, 1350), Image.Resampling.BILINEAR).filter(ImageFilter.GaussianBlur(24))
    bg_post = Image.eval(bg_post, lambda p: int(p * 0.65))
    fg_post = src_im.resize((1040, 585), Image.Resampling.LANCZOS)
    bg_post.paste(fg_post, (20, 415))
    post_rgba = bg_post.convert("RGBA")
    post_rgba.paste(card_im.resize((1016, 202), Image.Resampling.LANCZOS), (32, 130), card_im.resize((1016, 202), Image.Resampling.LANCZOS))
    ps_dr = ImageDraw.Draw(post_rgba)
    ps_dr.rounded_rectangle([180, 1085, 900, 1170], radius=32, fill=(225, 29, 72, 255))
    ps_dr.text((540, 1127), badge_txt, font=f_post_big, fill=(255, 255, 255, 255), anchor="mm")
    post_rgba.convert("RGB").save(POSTS_DIR / f"post_{stem}.jpg", quality=92)


def render_one(c: dict):
    idx = c["index"]
    raw_video = CAND_DIR / c["src"]
    card_png = TEMP_WORK_DIR / f"us_vault_card_{idx:02d}.png"
    out_video = FINAL_CLIPS_DIR / c["filename"]

    FINAL_CLIPS_DIR.mkdir(parents=True, exist_ok=True)
    generate_hook_card(c, card_png)

    vf = build_split_vf(c["layout"], c["climax"])
    climax_ms = int(c["climax"] * 1000)
    riser_ms = max(400, climax_ms - 2200)
    # Use clean 48kHz stereo format + gentle gain boost (avoids loudnorm 192kHz amix buffer deadlock)
    gain = 1.5 if c["index"] in (16, 17, 18) else 1.25
    af = (
        f"[0:a]aresample=48000,aformat=channel_layouts=stereo,volume={gain}[a_main];"
        "[2:a]aresample=48000,aformat=channel_layouts=stereo,adelay=150|150,volume=0.20[a_whoosh];"
        f"[3:a]aresample=48000,aformat=channel_layouts=stereo,adelay={riser_ms}|{riser_ms},volume=0.20[a_riser];"
        f"[4:a]aresample=48000,aformat=channel_layouts=stereo,adelay={climax_ms}|{climax_ms},volume=0.28[a_boom];"
        "[a_main][a_whoosh][a_riser][a_boom]amix=inputs=4:duration=first:dropout_transition=0:normalize=0,alimiter=limit=0.98[aout]"
    )

    cmd = [
        "ffmpeg", "-y",
        "-ss", str(c["start"]), "-t", str(c["dur"]), "-i", str(raw_video),
        "-i", str(card_png),
        "-i", str(ASSETS_SFX_DIR / "whoosh.wav"),
        "-i", str(ASSETS_SFX_DIR / "riser.wav"),
        "-i", str(ASSETS_SFX_DIR / "boom.wav"),
        "-filter_complex", f"{vf};{af}",
        "-map", "[vout]", "-map", "[aout]",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-r", "60",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
        "-movflags", "+faststart",
        str(out_video),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"Clip #{idx} FFmpeg failed:\n{res.stderr[-700:]}")

    generate_social_assets(c, out_video, card_png)
    print(f"Rendered Clip #{idx}: {out_video.name} ({c['dur']}s) + Story/Post/Thumb", flush=True)


def write_seo_metadata():
    meta = []
    for c in CLIPS_SPEC:
        meta.append({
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
                f"Clip from {c['source_url']}\n"
                f"Follow @GTA6ViralVault-2026 for daily US GTA 6 clips, Easter Eggs & fails!\n\n"
                f"{c['hashtags']}"
            ),
            "youtube_tags": c["tags"],
            "ig_caption": f"{c['viral_title']}\n\n{c['feed_question']}\n\n{c['hashtags']}",
            "fb_caption": f"{c['viral_title']}\n\n{c['feed_question']}\n\n{c['hashtags']}",
            "story_asset": f"final_clips/stories/story_{Path(c['filename']).stem}.jpg",
            "post_asset": f"final_clips/posts/post_{Path(c['filename']).stem}.jpg",
            "thumb_asset": f"final_clips/thumb_{Path(c['filename']).stem}.jpg",
            "hashtags": c["hashtags"],
            "status": "SCHEDULED",
        })
    (FINAL_CLIPS_DIR / "usa_seo_metadata.json").write_text(
        json.dumps(meta, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    print(f"Saved USA SEO metadata for {len(meta)} clips.")


if __name__ == "__main__":
    with ThreadPoolExecutor(max_workers=3) as ex:
        list(ex.map(render_one, CLIPS_SPEC))
    write_seo_metadata()
