"""
Batch US/English Viral Clip & Asset Generator #22-#28 (scripts/render_us_vault_batch2.py)
Generates 7 fresh, non-repost 29-35s 1080x1920 split-screen clips + 9:16 Story cards
+ 4:5 IG/FB Feed Posts + 16:9 YouTube thumbnails + USA SEO metadata.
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

CLIPS_SPEC = [
    {
        "index": 22,
        "filename": "us_vault_clip_22.mp4",
        "src": "c05_kai_speed_ambush.mp4",
        "layout": "kai_speed",
        "start": 11.0,
        "dur": 30.8,
        "climax": 21.0,
        "scheduled_date": "2026-12-19",
        "formula": "Actionable Warning",
        "source_url": "https://www.youtube.com/watch?v=Hcg067atjCU",
        "credit": "@kaicenat & @ishowspeed",
        "viral_title": "Never Trap Yourself in a GTA 6 Bank! 🚨 #shorts",
        "thumb_text": "4-STAR AMBUSH",
        "hook_headline": "TRAPPED AT 4 STARS IN LOMBANK! 🚨",
        "l1": [("TRAPPED AT ", "slate"), ("4 STARS ", "red"), ("IN LOMBANK! ", "slate"), ("🚨", "em")],
        "l2": [("Kai Cenat: ", "slate"), ("“MOVE! GET IN HERE, JASON!” ", "red"), ("😱", "em")],
        "opening_hook": "Never lock yourself in a GTA 6 bank at 4 stars or you get pinned!",
        "feed_question": "Would you survive a 4-star Lombank breach with zero cover? Tag your duo! 👇",
        "hashtags": "#gta6 #kaicenat #ishowspeed #gtavi #bankheist #gamingclips #shorts",
        "tags": ["GTA 6", "Kai Cenat", "IShowSpeed", "GTA 6 Heist", "GTA 6 4 Stars", "Lombank GTA 6", "Shorts"],
    },
    {
        "index": 23,
        "filename": "us_vault_clip_23.mp4",
        "src": "c18_tg_bank_peak2.mp4",
        "layout": "tg_solo",
        "start": 15.8,
        "dur": 29.2,
        "climax": 20.0,
        "use_bed": True,
        "scheduled_date": "2026-12-20",
        "formula": "Creator Reaction",
        "source_url": "https://www.youtube.com/watch?v=Uv1gEWyL4Ks",
        "credit": "@typicalgamer",
        "viral_title": "How TypicalGamer Survived a 4-Star Bank Ambush! 💥 #shorts",
        "thumb_text": "ADRENALINE ESCAPE",
        "hook_headline": "4-STAR BANK BREACH ESCAPE! 💥",
        "l1": [("4-STAR ", "red"), ("BANK BREACH ", "slate"), ("ESCAPE IN GTA 6! ", "slate"), ("💥", "em")],
        "l2": [("TypicalGamer: ", "slate"), ("“I NEED TO POP ADRENALINE!” ", "red"), ("🔥", "em")],
        "opening_hook": "Never stay trapped at 4 stars without 1 adrenaline shot—watch this escape!",
        "feed_question": "Adrenaline clutch or pure luck? Rate this 4-star escape 1–10! 👇",
        "hashtags": "#gta6 #typicalgamer #gtavi #gta6heist #4stars #gamingreels #shorts",
        "tags": ["GTA 6", "TypicalGamer", "GTA 6 Bank Robbery", "GTA 6 Tips", "GTA VI", "Gaming Shorts", "Shorts"],
    },
    {
        "index": 24,
        "filename": "us_vault_clip_24.mp4",
        "src": "c13_tg_bunker_peak1.mp4",
        "layout": "tg_solo",
        "start": 13.8,
        "dur": 33.7,
        "climax": 19.0,
        "scheduled_date": "2026-12-21",
        "formula": "Hidden Detail / Easter Egg",
        "source_url": "https://www.youtube.com/watch?v=tHtIl6i7sus",
        "credit": "@typicalgamer",
        "viral_title": "President Bunker Code & 1922 Pistol in GTA 6! 🤯 #shorts",
        "thumb_text": "OBSESS HATCH",
        "hook_headline": "PRESIDENT BUNKER VAULT & HATCH! 🤯",
        "l1": [("PRESIDENT ", "slate"), ("BUNKER VAULT ", "red"), ("IN GTA 6! ", "slate"), ("🤯", "em")],
        "l2": [("TypicalGamer: ", "slate"), ("“RUSSO’S 1922 PISTOL & HATCH!” ", "red"), ("🔫", "em")],
        "opening_hook": "You won't believe what 1 hidden GTA 6 bunker vault hides—1922 pistol & OBSESS code!",
        "feed_question": "Did you find Russo's 1922 Pistol and the hidden bunker hatch yet? 👇",
        "hashtags": "#gta6 #typicalgamer #gtavi #gta6secrets #easteregg #gamingclips #shorts",
        "tags": ["GTA 6", "TypicalGamer", "GTA 6 Secret Bunker", "GTA 6 Easter Egg", "1922 Pistol", "GTA VI", "Shorts"],
    },
    {
        "index": 25,
        "filename": "us_vault_clip_25.mp4",
        "src": "c22_tg_mansion_action.mp4",
        "layout": "tg_solo",
        "start": 6.5,
        "dur": 32.5,
        "climax": 14.0,
        "use_bed": True,
        "scheduled_date": "2026-12-22",
        "formula": "Creator Reaction",
        "source_url": "https://www.youtube.com/watch?v=AAbVu3r0mAI",
        "credit": "@typicalgamer",
        "viral_title": "NPC Pulled a Gun During GTA 6 Mansion Heist! 😱 #shorts",
        "thumb_text": "NO WITNESSES",
        "hook_headline": "NPC PULLED A GUN ON HIM! 🔫",
        "l1": [("NPC PULLED A GUN ", "red"), ("IN GTA 6 ", "slate"), ("MANSION HEIST! ", "slate"), ("🔫", "em")],
        "l2": [("TypicalGamer: ", "slate"), ("“LADY, CHILL! CHILL!” ", "red"), ("😱", "em")],
        "opening_hook": "Never carjack 1 supercar in GTA 6 before checking who has a gun!",
        "feed_question": "Did you expect a random NPC to pull a gun out during this heist? 😱👇",
        "hashtags": "#gta6 #typicalgamer #gtavi #gta6gameplay #gamingclips #viralgaming #shorts",
        "tags": ["GTA 6", "TypicalGamer", "GTA 6 Mansion", "GTA 6 NPC", "GTA VI", "Gaming Shorts", "Shorts"],
    },
    {
        "index": 26,
        "filename": "us_vault_clip_26.mp4",
        "src": "c28_tg_bank_peak3.mp4",
        "layout": "tg_solo",
        "start": 0.0,
        "dur": 31.0,
        "climax": 12.0,
        "use_bed": True,
        "scheduled_date": "2026-12-23",
        "formula": "Actionable Tip (How To)",
        "source_url": "https://www.youtube.com/watch?v=Uv1gEWyL4Ks",
        "credit": "@typicalgamer",
        "viral_title": "How He Saved $94,900 Stash Bags in GTA 6! 💰 #shorts",
        "thumb_text": "TRUCK BED TRICK",
        "hook_headline": "TRUCK BED SAVED $94,900 IN CASH! 💰",
        "l1": [("TRUCK BED SAVED ", "slate"), ("$94,900 CASH ", "red"), ("IN GTA 6! ", "slate"), ("💰", "em")],
        "l2": [("TypicalGamer: ", "slate"), ("“MY MONEY’S STILL IN THERE!” ", "red"), ("🤑", "em")],
        "opening_hook": "Never lose bank loot again—1 truck bed trick saves $94,900 in GTA 6!",
        "feed_question": "Did you know you can stow multiple $46K heist stash bags in your truck bed? 💰👇",
        "hashtags": "#gta6 #typicalgamer #gtavi #gta6money #gta6tips #gamingclips #shorts",
        "tags": ["GTA 6", "TypicalGamer", "GTA 6 Stash Bag", "GTA 6 Money Glitch", "GTA 6 Tips", "Shorts"],
    },
    {
        "index": 27,
        "filename": "us_vault_clip_27.mp4",
        "src": "c12_tg_mansion_peak2.mp4",
        "layout": "tg_solo",
        "start": 17.0,
        "dur": 32.8,
        "climax": 28.5,
        "scheduled_date": "2026-12-24",
        "formula": "Creator Reaction",
        "source_url": "https://www.youtube.com/watch?v=AAbVu3r0mAI",
        "credit": "@typicalgamer",
        "viral_title": "TypicalGamer Risked GTA 6 Stealth for a Floaty?! 😂 #shorts",
        "thumb_text": "POOL BUSTED",
        "hook_headline": "TRILLIONAIRE MANSION STEALTH FAIL! 🐢",
        "l1": [("TRILLIONAIRE ", "slate"), ("MANSION ", "red"), ("STEALTH FAIL! ", "slate"), ("🐢", "em")],
        "l2": [("TypicalGamer: ", "slate"), ("“DOES THE FLOATY WORK?!” ", "red"), ("😂", "em")],
        "opening_hook": "Never risk 1 trillionaire stealth heist in GTA 6 just to test a pool floaty!",
        "feed_question": "Would you blow your stealth cover just to test the turtle floaty? 😂👇",
        "hashtags": "#gta6 #typicalgamer #gtavi #mansionheist #gamingfails #funnygaming #shorts",
        "tags": ["GTA 6", "TypicalGamer", "GTA 6 Mansion", "GTA 6 Funny", "GTA VI", "Gaming Shorts", "Shorts"],
    },
    {
        "index": 28,
        "filename": "us_vault_clip_28.mp4",
        "src": "c03_speed_horror.mp4",
        "layout": "speed_solo",
        "start": 7.5,
        "dur": 31.0,
        "climax": 18.5,
        "scheduled_date": "2026-12-25",
        "formula": "Creator Reaction",
        "source_url": "https://www.youtube.com/watch?v=izXcd-bU72k",
        "credit": "@ishowspeed",
        "viral_title": "IShowSpeed Regretted This GTA 6 Dark Trap! 😱 #shorts",
        "thumb_text": "LIGHTS WENT OUT",
        "hook_headline": "SPEED TRAPPED IN DARK ROOM! 😱",
        "l1": [("SPEED TRAPPED IN ", "slate"), ("DARK ROOM ", "red"), ("IN GTA 6! ", "slate"), ("😱", "em")],
        "l2": [("Speed: ", "slate"), ("“WHY DID I DO THIS?! OH HELL NO!” ", "red"), ("💀", "em")],
        "opening_hook": "Never enter this pitch-black GTA 6 room—1 flicker makes Speed lose it!",
        "feed_question": "Would you stay in this pitch-black GTA 6 room after the lights flicker? 😱👇",
        "hashtags": "#gta6 #ishowspeed #gtavi #horrorgaming #easteregg #gamingreels #shorts",
        "tags": ["GTA 6", "IShowSpeed", "IShowSpeed GTA 6", "GTA 6 Horror", "GTA 6 Secrets", "GTA VI", "Shorts"],
    },
]


def make_watermark_png(out_path: Path) -> Path:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    w, h = 410, 52
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    dr.rounded_rectangle([0, 0, w - 1, h - 1], radius=26, fill=(15, 23, 42, 185), outline=(225, 29, 72, 220), width=2)
    font = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 24)
    dr.text((w // 2, h // 2 - 1), "@gta6viralvault2026", font=font, fill=(255, 255, 255, 240), anchor="mm")
    im.save(out_path)
    return out_path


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

    f_bold = ImageFont.truetype("C:/Windows/Fonts/seguibl.ttf", 34)
    f_sub = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 26)
    f_em1 = ImageFont.truetype("C:/Windows/Fonts/seguiemj.ttf", 34)
    f_em2 = ImageFont.truetype("C:/Windows/Fonts/seguiemj.ttf", 26)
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
    fg_crop = (
        f"[v_fg_in]crop=w='if(between(t,{climax_t-0.2},{climax_t+2.5}),1300,1440)':"
        f"h='if(between(t,{climax_t-0.2},{climax_t+2.5}),975,1080)':"
        f"x='240 + if(between(t,{climax_t-0.2},{climax_t+2.5}),70,0) + if(between(t,{climax_t},{climax_t+0.4}),12*sin(2*PI*18*(t-{climax_t})),0)':"
        f"y='if(between(t,{climax_t-0.2},{climax_t+2.5}),52,0) + if(between(t,{climax_t},{climax_t+0.4}),9*cos(2*PI*24*(t-{climax_t})),0)',"
        "scale=1080:810:flags=bicubic,eq=contrast=1.04:saturation=1.06[fg];"
    )
    bg_filt = "[v_bg_in]scale=344:192,crop=108:192,boxblur=6:2,eq=brightness=-0.16,scale=1080:1920:flags=bilinear[bg];"

    if layout == "tg_solo":
        # Calibrated from grid_tg.jpg: x=16..440 (w=424), y=432..702 (h=270)
        return (
            "[0:v]split=3[v_bg_in][v_fg_in][v_cam];"
            + bg_filt
            + fg_crop
            + "[v_cam]crop=424:270:16:432,scale=424:270:flags=bicubic[cam];"
            "[bg][fg]overlay=0:480[v1];"
            "[v1][cam]overlay=328:1315[v2];"
            "[v2][1:v]overlay=32:225[v3];"
            "[v3][2:v]overlay=335:1760,setsar=1[vout]"
        )
    elif layout == "speed_solo":
        return (
            "[0:v]split=3[v_bg_in][v_fg_in][v_cam];"
            + bg_filt
            + fg_crop
            + "[v_cam]crop=430:290:0:385,scale=370:250:flags=bicubic[cam];"
            "[bg][fg]overlay=0:480[v1];"
            "[v1][cam]overlay=355:1305[v2];"
            "[v2][1:v]overlay=32:225[v3];"
            "[v3][2:v]overlay=335:1760,setsar=1[vout]"
        )
    else:
        return (
            "[0:v]split=4[v_bg_in][v_fg_in][v_kai][v_spd];"
            + bg_filt
            + fg_crop
            + "[v_kai]crop=240:250:0:315,scale=260:270:flags=bicubic[kai];"
            "[v_spd]crop=245:193:1675:285,scale=304:240:flags=bicubic[spd];"
            "[bg][fg]overlay=0:480[v1];"
            "[v1][kai]overlay=110:1298[v2];"
            "[v2][spd]overlay=666:1313[v3];"
            "[v3][1:v]overlay=32:225[v4];"
            "[v4][2:v]overlay=335:1760,setsar=1[vout]"
        )


def generate_social_assets(c: dict, out_video: Path, card_png: Path):
    STORIES_DIR.mkdir(parents=True, exist_ok=True)
    POSTS_DIR.mkdir(parents=True, exist_ok=True)

    stem = out_video.stem
    raw_video = CAND_DIR / c["src"]
    snap_time = c["start"] + min(c["climax"], c["dur"] - 1.0)
    raw_snap = TEMP_WORK_DIR / f"snap_{stem}.jpg"
    subprocess.run(
        ["ffmpeg", "-y", "-ss", str(snap_time), "-i", str(raw_video), "-frames:v", "1", "-q:v", "2", str(raw_snap)],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )

    src_im = Image.open(raw_snap).convert("RGB")
    card_im = Image.open(card_png).convert("RGBA")
    f_badge = ImageFont.truetype("C:/Windows/Fonts/seguibl.ttf", 36)
    f_cta = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 32)
    f_post_big = ImageFont.truetype("C:/Windows/Fonts/seguibl.ttf", 54)

    # 1. 1280x720 YouTube Thumb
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

    # 2. 1080x1920 IG/FB Story Card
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

    # 3. 1080x1350 (4:5) IG/FB Feed Post Asset
    bg_post = src_im.resize((1080, 1350), Image.Resampling.BILINEAR).filter(ImageFilter.GaussianBlur(24))
    bg_post = Image.eval(bg_post, lambda p: int(p * 0.65))
    fg_post = src_im.resize((1024, 576), Image.Resampling.LANCZOS)
    bg_post.paste(fg_post, (28, 410))
    post_rgba = bg_post.convert("RGBA")
    post_rgba.paste(card_im.resize((1016, 202), Image.Resampling.LANCZOS), (32, 165), card_im.resize((1016, 202), Image.Resampling.LANCZOS))
    po_dr = ImageDraw.Draw(post_rgba)
    po_dr.rounded_rectangle([210, 1055, 870, 1140], radius=42, fill=(225, 29, 72, 255))
    po_dr.text((540, 1098), "FULL CLIP ON PROFILE", font=f_badge, fill=(255, 255, 255, 255), anchor="mm")
    po_dr.text((540, 1215), "Comment your take below!", font=f_cta, fill=(255, 255, 255, 235), anchor="mm")
    post_rgba.convert("RGB").save(POSTS_DIR / f"post_{stem}.jpg", quality=92)


def render_one(c: dict, wm_png: Path):
    raw_in = CAND_DIR / c["src"]
    out_mp4 = FINAL_CLIPS_DIR / c["filename"]
    card_png = TEMP_WORK_DIR / f"card_batch2_{c['index']}.png"
    generate_hook_card(c, card_png)

    vf = build_split_vf(c["layout"], c["climax"])
    dur = float(c["dur"])
    fade_out_st = max(0.5, round(dur - 0.25, 2))
    bed_wav = TEMP_WORK_DIR / "pulse_bed.wav"
    if not bed_wav.exists():
        bed_wav = TEMP_WORK_DIR / "meta_transform" / "bg_tension_bed.wav"
    use_bed = bool(c.get("use_bed")) and bed_wav.exists()

    inputs = [
        "-ss", str(c["start"]), "-t", str(dur), "-i", str(raw_in),
        "-loop", "1", "-t", str(dur), "-i", str(card_png),
        "-loop", "1", "-t", str(dur), "-i", str(wm_png),
    ]
    if use_bed:
        inputs.extend(["-stream_loop", "-1", "-t", str(dur), "-i", str(bed_wav)])
        af = (
            f"[0:a]aresample=48000,aformat=channel_layouts=stereo,"
            f"highpass=f=35,equalizer=f=90:t=q:w=1.0:g=2.5,equalizer=f=6500:t=q:w=1.2:g=-2.0,"
            f"acompressor=threshold=-18dB:ratio=2.2:attack=10:release=100:makeup=1.0,"
            f"aecho=0.8:0.88:12:0.12[main_a];"
            f"[3:a]aresample=48000,aformat=channel_layouts=stereo,volume=-23dB[bed_a];"
            f"[main_a][bed_a]amix=inputs=2:duration=first:dropout_transition=0,"
            f"loudnorm=I=-14.5:TP=-2.0:LRA=8,"
            f"afade=t=in:st=0:d=0.12,afade=t=out:st={fade_out_st}:d=0.25[aout]"
        )
    else:
        af = (
            f"[0:a]aresample=48000,aformat=channel_layouts=stereo,"
            f"highpass=f=85,"
            f"equalizer=f=3500:t=q:w=1.0:g=-2.5,"
            f"equalizer=f=6500:t=q:w=1.2:g=-3.0,"
            f"acompressor=threshold=-20dB:ratio=2.5:attack=15:release=120:makeup=1.5,"
            f"loudnorm=I=-15.0:TP=-2.0:LRA=8,"
            f"afade=t=in:st=0:d=0.12,afade=t=out:st={fade_out_st}:d=0.25[aout]"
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


def build_seo_entries():
    entries = []
    for c in CLIPS_SPEC:
        stem = Path(c["filename"]).stem
        clean_title = c["viral_title"].replace(" #shorts", "").strip()
        ig_hashtags = c["hashtags"].replace("#shorts", "").strip()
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
                    f"Clip from {c['source_url']}\n"
                    f"Follow @GTA6ViralVault-2026 for daily US GTA 6 clips, Easter Eggs & fails!\n\n"
                    f"{c['hashtags']}"
                ),
                "youtube_tags": c["tags"],
                "ig_caption": f"{clean_title}\n\n{c['feed_question']}\n\n{ig_hashtags}\n\nCredit: {c['credit']}",
                "fb_caption": f"{clean_title}\n\n{c['feed_question']}\n\n{ig_hashtags}\n\nCredit: {c['credit']}",
                "story_asset": f"final_clips/stories/story_{stem}.jpg",
                "post_asset": f"final_clips/posts/post_{stem}.jpg",
                "thumb_asset": f"final_clips/thumb_{stem}.jpg",
                "hashtags": c["hashtags"],
                "status": "SCHEDULED",
            }
        )
    return entries


def main(only_indices=None):
    FINAL_CLIPS_DIR.mkdir(parents=True, exist_ok=True)
    TEMP_WORK_DIR.mkdir(parents=True, exist_ok=True)
    wm_png = make_watermark_png(TEMP_WORK_DIR / "watermark_pill.png")

    targets = [c for c in CLIPS_SPEC if only_indices is None or c["index"] in only_indices]
    with ThreadPoolExecutor(max_workers=3) as pool:
        futs = [pool.submit(render_one, c, wm_png) for c in targets]
        for f in futs:
            f.result()

    # Merge new entries into usa_seo_metadata.json (preserving #13-#19, updating/appending #22-#28)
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
    import sys
    idxs = {int(x) for x in sys.argv[1:]} if len(sys.argv) > 1 else None
    main(idxs)
