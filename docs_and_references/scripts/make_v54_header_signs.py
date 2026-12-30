import math
import os
from PIL import Image, ImageDraw, ImageFont

OUT_DIR = r"D:\blender\swarm_v5_real\assets"
UET_LOGO_PATH = r"C:\Users\tungt\.gemini\antigravity\brain\18df8cc2-f1de-469c-85cf-4f1b1590b559\.user_uploaded\media_1798608476465_83e579ea.png"
os.makedirs(OUT_DIR, exist_ok=True)


def load_font(size, bold=True):
    paths = (
        [r"C:\Windows\Fonts\segoeuib.ttf", r"C:\Windows\Fonts\arialbd.ttf"]
        if bold
        else [r"C:\Windows\Fonts\segoeui.ttf", r"C:\Windows\Fonts\arial.ttf"]
    )
    for p in paths:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def draw_centered(draw, xy, text, font, fill):
    bb = draw.textbbox((0, 0), text, font=font)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    draw.text((xy[0] - tw / 2 - bb[0], xy[1] - th / 2 - bb[1]), text, font=font, fill=fill)


def draw_stepped_rect(draw, box, border_col, fill_col, border=12, notch=22):
    x0, y0, x1, y1 = box
    pts = [
        (x0 + notch, y0), (x1 - notch, y0),
        (x1 - notch, y0 + notch), (x1, y0 + notch),
        (x1, y1 - notch), (x1 - notch, y1 - notch),
        (x1 - notch, y1), (x0 + notch, y1),
        (x0 + notch, y1 - notch), (x0, y1 - notch),
        (x0, y0 + notch), (x0 + notch, y0 + notch),
    ]
    draw.polygon(pts, fill=border_col)
    b = border
    n2 = max(6, notch - b // 2)
    pts2 = [
        (x0 + b + n2, y0 + b), (x1 - b - n2, y0 + b),
        (x1 - b - n2, y0 + b + n2), (x1 - b, y0 + b + n2),
        (x1 - b, y1 - b - n2), (x1 - b - n2, y1 - b - n2),
        (x1 - b - n2, y1 - b), (x0 + b + n2, y1 - b),
        (x0 + b + n2, y1 - b - n2), (x0 + b, y1 - b - n2),
        (x0 + b, y0 + b + n2), (x0 + b + n2, y0 + b + n2),
    ]
    draw.polygon(pts2, fill=fill_col)


def draw_uet_emblem(img, draw, cx, cy, r):
    # Stepped white pixel crest with crisp cyan border + OFFICIAL VNU-UET PNG LOGO!
    draw_stepped_rect(draw, (cx - r, cy - r, cx + r, cy + r), (56, 189, 248, 255), (255, 255, 255, 255), border=12, notch=26)
    logo = Image.open(UET_LOGO_PATH).convert("RGBA")
    # Crop tight to non-transparent / non-white bounds if needed, keep aspect square
    bbox = logo.getbbox()
    if bbox:
        logo = logo.crop(bbox)
    d = int(r * 1.62)
    logo = logo.resize((d, d), Image.Resampling.LANCZOS)
    img.alpha_composite(logo, (cx - d // 2, cy - d // 2))


def draw_one_uet_right_emblem(draw, cx, cy, r):
    # Clean symmetrical UET Tech Orbit crest (NO SV5T!)
    draw_stepped_rect(draw, (cx - r, cy - r, cx + r, cy + r), (56, 189, 248, 255), (248, 251, 255, 255), border=12, notch=26)
    ri = int(r * 0.78)
    draw.ellipse([cx - ri, cy - ri, cx + ri, cy + ri], fill=(10, 36, 88, 255), outline=(56, 189, 248, 255), width=7)
    # Orbital microchip ring motif
    draw.ellipse([cx - int(ri * 0.62), cy - int(ri * 0.62), cx + int(ri * 0.62), cy + int(ri * 0.62)], outline=(56, 189, 248, 255), width=4)
    draw_centered(draw, (cx, cy - int(ri * 0.16)), "ONE UET", load_font(int(ri * 0.31), bold=True), (255, 255, 255, 255))
    draw.line([(cx - int(ri * 0.46), cy + int(ri * 0.10)), (cx + int(ri * 0.46), cy + int(ri * 0.10))], fill=(56, 189, 248, 255), width=4)
    draw_centered(draw, (cx, cy + int(ri * 0.34)), "2027", load_font(int(ri * 0.33), bold=True), (125, 211, 252, 255))


def make_crown_top():
    """Stepped 3-bay pixel-tech crown header (same silhouette as ref image, pure UET Blue-White, NO NEXT-GEN!)."""
    w, h = 2400, 480
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Outer stepped side wings (Rocket left, CPU right)
    draw_stepped_rect(draw, (24, 96, w - 24, h - 12), (56, 189, 248, 255), (10, 36, 88, 255), border=14, notch=28)
    # Elevated central crown bay
    draw_stepped_rect(draw, (460, 12, w - 460, h - 12), (255, 255, 255, 255), (6, 22, 66, 255), border=14, notch=30)
    draw_stepped_rect(draw, (482, 34, w - 482, h - 34), (56, 189, 248, 255), (6, 22, 66, 255), border=8, notch=20)

    # Left bay: Rocket Icon (UET Blue & White + Ice Cyan)
    draw.rounded_rectangle([120, 152, 360, 392], radius=24, fill=(0, 71, 171, 255), outline=(56, 189, 248, 255), width=7)
    rcx, rcy = 240, 272
    draw.polygon([(rcx, rcy - 88), (rcx - 52, rcy + 28), (rcx + 52, rcy + 28)], fill=(255, 255, 255, 255))
    draw.ellipse([rcx - 24, rcy - 26, rcx + 24, rcy + 22], fill=(56, 189, 248, 255), outline=(10, 36, 88, 255), width=6)
    draw.polygon([(rcx - 52, rcy + 28), (rcx - 78, rcy + 68), (rcx - 32, rcy + 48)], fill=(56, 189, 248, 255))
    draw.polygon([(rcx + 52, rcy + 28), (rcx + 78, rcy + 68), (rcx + 32, rcy + 48)], fill=(56, 189, 248, 255))

    # Right bay: Silicon Microchip CPU Icon
    draw.rounded_rectangle([w - 360, 152, w - 120, 392], radius=24, fill=(0, 71, 171, 255), outline=(56, 189, 248, 255), width=7)
    ccx, ccy = w - 240, 272
    draw.rectangle([ccx - 56, ccy - 56, ccx + 56, ccy + 56], fill=(56, 189, 248, 255), outline=(255, 255, 255, 255), width=6)
    draw.rectangle([ccx - 28, ccy - 28, ccx + 28, ccy + 28], fill=(6, 22, 66, 255))
    for p in (-34, 0, 34):
        draw.line([(ccx + p, ccy - 82), (ccx + p, ccy - 56)], fill=(255, 255, 255, 255), width=7)
        draw.line([(ccx + p, ccy + 56), (ccx + p, ccy + 82)], fill=(255, 255, 255, 255), width=7)
        draw.line([(ccx - 82, ccy + p), (ccx - 56, ccy + p)], fill=(255, 255, 255, 255), width=7)
        draw.line([(ccx + 56, ccy + p), (ccx + 82, ccy + p)], fill=(255, 255, 255, 255), width=7)

    # Center text — EXACT EXISTING CONTENT (NO NEXT-GEN!)
    f_main = load_font(118, bold=True)
    f_sub = load_font(44, bold=True)
    draw_centered(draw, (w // 2 + 5, 198 + 5), "UET S-TECH STATION", f_main, (2, 10, 30, 255))
    draw_centered(draw, (w // 2, 198), "UET S-TECH STATION", f_main, (255, 255, 255, 255))
    draw_centered(draw, (w // 2, 348), "ONE UET – INNOVATIVE THINKING FOR THE FUTURE", f_sub, (125, 211, 252, 255))

    img.save(os.path.join(OUT_DIR, "v5_crown_top.png"))
    print("SAVED v5_crown_top.png")


def make_fascia_main():
    """Stepped main school bar matching reference image layout — Focus VNU-UET logo, NO SV5T, exact content!"""
    w, h = 3200, 440
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Stepped full-width Royal Cobalt bar
    draw_stepped_rect(draw, (200, 46, w - 200, h - 46), (255, 255, 255, 255), (0, 71, 171, 255), border=14, notch=22)
    draw.rectangle([232, 74, w - 232, 86], fill=(56, 189, 248, 255))
    draw.rectangle([232, h - 86, w - 232, h - 74], fill=(56, 189, 248, 255))

    # Left: Large Hero Official VNU-UET crest
    draw_uet_emblem(img, draw, 215, h // 2, 195)
    # Right: Clean symmetrical ONE UET 2027 crest (ZERO SV5T!)
    draw_one_uet_right_emblem(draw, w - 215, h // 2, 195)

    # Center commanding school name + subtle event tag
    f_title = load_font(104, bold=True)
    draw_centered(draw, (w // 2 + 4, h // 2 - 12 + 4), "TRƯỜNG ĐẠI HỌC CÔNG NGHỆ – ĐHQGHN", f_title, (4, 18, 56, 255))
    draw_centered(draw, (w // 2, h // 2 - 12), "TRƯỜNG ĐẠI HỌC CÔNG NGHỆ – ĐHQGHN", f_title, (255, 255, 255, 255))
    draw_centered(draw, (w // 2, h // 2 + 86), "HỘI TRẠI S-CREATIVE ZONE 2027  •  ONE UET", load_font(34, bold=True), (186, 230, 253, 255))

    img.save(os.path.join(OUT_DIR, "v5_fascia_main.png"))
    print("SAVED v5_fascia_main.png")


def make_sub_blade():
    """Stepped pixel-tech hanging sub-banner matching reference image, exact content!"""
    w, h = 2000, 260
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    draw_stepped_rect(draw, (16, 14, w - 16, h - 14), (56, 189, 248, 255), (10, 36, 88, 255), border=12, notch=22)
    draw_stepped_rect(draw, (34, 32, w - 34, h - 32), (255, 255, 255, 255), (10, 36, 88, 255), border=4, notch=14)
    # Flanking cyan diamonds
    for dx in (110, w - 110):
        dy = h // 2
        draw.polygon([(dx, dy - 26), (dx + 22, dy), (dx, dy + 26), (dx - 22, dy)], fill=(56, 189, 248, 255))
    draw_centered(draw, (w // 2, 102), "ONE UET – INNOVATIVE THINKING FOR THE FUTURE", load_font(56, bold=True), (255, 255, 255, 255))
    draw_centered(draw, (w // 2, 180), "SÁNG TẠO – TIÊN PHONG – CHẤT LƯỢNG CAO", load_font(34, bold=True), (125, 211, 252, 255))
    img.save(os.path.join(OUT_DIR, "v5_sub_blade.png"))
    print("SAVED v5_sub_blade.png")


make_crown_top()
make_fascia_main()
make_sub_blade()
