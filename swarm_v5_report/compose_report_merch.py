r"""
VNU-UET S-Creative Zone 2027 — Minimalist Report Showcase Handheld Merch & Labels
Generates 27 crisp RGBA production assets in D:\blender\swarm_v5_report\assets\:
- 6 Die-Cut UET Tech Icon Props (merch_icon_0..5.png, 512x512 RGBA)
- 6 Hashtag Handheld Signboards (merch_sign_0..5.png, 640x240 RGBA)
- 8 Cute UET Blue-White Chibi / Official UET Logo Props (merch_chibi_0..7.png, 512x512 RGBA)
- 6 Minimalist Studio Callout Labels (label_item_0..5.png, 640x140 RGBA)
- Updated v5_photobooth_stand.png with the REAL Official VNU-UET PNG Logo
  (saved to both D:\blender\swarm_v5_real\assets\ and D:\blender\swarm_v5_report\assets\)

100% Pure UET Blue & White (#FFFFFF / #0047AB / #0A2458 / #38BDF8 / #CBD5E1)
ZERO orange, ZERO SV5T, ZERO NEXT-GEN, ZERO club names!
"""

import math
import os
from PIL import Image, ImageDraw, ImageFilter, ImageFont

OFFICIAL_UET_LOGO = r"C:\Users\tungt\.gemini\antigravity\brain\18df8cc2-f1de-469c-85cf-4f1b1590b559\.user_uploaded\media_1798608476465_83e579ea.png"
V5_REAL_ASSETS = r"D:\blender\swarm_v5_real\assets"
OUT_DIR = r"D:\blender\swarm_v5_report\assets"
os.makedirs(OUT_DIR, exist_ok=True)

# ---------------------------------------------------------------------------
# PURE UET BLUE & WHITE PALETTE (ZERO ORANGE!)
# ---------------------------------------------------------------------------
WHITE = (255, 255, 255)
ALABASTER = (244, 248, 255)
ICE_TINT = (219, 234, 254)
COBALT = (0, 71, 171)           # #0047AB
COBALT_LIGHT = (24, 108, 218)
NAVY = (10, 36, 88)             # #0A2458
CYAN = (56, 189, 248)           # #38BDF8
CYAN_SOFT = (125, 211, 252)
SILVER = (203, 213, 225)
SILVER_DARK = (132, 148, 170)
SKIN = (253, 226, 200)
BLUSH = (248, 188, 198)

FONT_BOLD = r"C:\Windows\Fonts\segoeuib.ttf"
FONT_MONO_BOLD = r"C:\Windows\Fonts\consolab.ttf"


def rgba(c, a=255):
    return (c[0], c[1], c[2], a)


def lerp_col(c1, c2, t):
    return (
        int(c1[0] + (c2[0] - c1[0]) * t),
        int(c1[1] + (c2[1] - c1[1]) * t),
        int(c1[2] + (c2[2] - c1[2]) * t),
    )


def chamfer_poly(x0, y0, x1, y1, c):
    c = min(c, (x1 - x0) / 2.2, (y1 - y0) / 2.2)
    return [
        (x0 + c, y0), (x1 - c, y0),
        (x1, y0 + c), (x1, y1 - c),
        (x1 - c, y1), (x0 + c, y1),
        (x0, y1 - c), (x0, y0 + c),
    ]


def draw_chamfer(draw, box, c, fill=None, outline=None, width=4):
    pts = chamfer_poly(box[0], box[1], box[2], box[3], c)
    if fill is not None:
        draw.polygon(pts, fill=fill)
    if outline is not None and width > 0:
        for i in range(len(pts)):
            draw.line([pts[i], pts[(i + 1) % len(pts)]], fill=outline, width=width)
        r = width / 2.0
        for px, py in pts:
            draw.ellipse([px - r, py - r, px + r, py + r], fill=outline)


def fit_font(draw, text, font_path, max_w, max_h, max_size=200, min_size=12):
    lo, hi = min_size, max_size
    best = ImageFont.truetype(font_path, min_size)
    while lo <= hi:
        mid = (lo + hi) // 2
        f = ImageFont.truetype(font_path, mid)
        bb = draw.textbbox((0, 0), text, font=f)
        if (bb[2] - bb[0]) <= max_w and (bb[3] - bb[1]) <= max_h:
            best = f
            lo = mid + 1
        else:
            hi = mid - 1
    return best


def draw_centered(draw, text, cx, cy, font, fill, shadow=None, offset=(3, 4)):
    bb = draw.textbbox((0, 0), text, font=font)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    x = cx - tw / 2.0 - bb[0]
    y = cy - th / 2.0 - bb[1]
    if shadow is not None:
        draw.text((x + offset[0], y + offset[1]), text, font=font, fill=shadow)
    draw.text((x, y), text, font=font, fill=fill)


def dilate_alpha_round(alpha, radius):
    if radius <= 0:
        return alpha
    blurred = alpha.filter(ImageFilter.GaussianBlur(radius=radius * 0.62))
    lut = [0 if i < 12 else (255 if i > 20 else int((i - 12) * 255 / 8)) for i in range(256)]
    return blurred.point(lut)


def add_diecut_sticker(rgba_img, border_px=26, outer_px=8, border_col=WHITE, outer_col=NAVY):
    w, h = rgba_img.size
    a = rgba_img.split()[3]
    d_in = dilate_alpha_round(a, border_px)
    d_out = dilate_alpha_round(d_in, outer_px)
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    out.paste(Image.new("RGBA", (w, h), rgba(outer_col)), (0, 0), d_out)
    out.paste(Image.new("RGBA", (w, h), rgba(border_col)), (0, 0), d_in)
    out.alpha_composite(rgba_img)
    return out


# ---------------------------------------------------------------------------
# 1. SIX DIE-CUT UET TECH ICONS (merch_icon_0..5.png, 512x512 RGBA)
# ---------------------------------------------------------------------------
def icon_chip(d, cx, cy, s):
    half = s * 0.28
    plen = s * 0.14
    pw = int(s * 0.044)
    for i in (-1, 0, 1):
        off = i * half * 0.58
        d.rectangle([cx + off - pw / 2, cy - half - plen, cx + off + pw / 2, cy - half + 2], fill=rgba(SILVER), outline=rgba(NAVY), width=3)
        d.rectangle([cx + off - pw / 2, cy + half - 2, cx + off + pw / 2, cy + half + plen], fill=rgba(SILVER), outline=rgba(NAVY), width=3)
        d.rectangle([cx - half - plen, cy + off - pw / 2, cx - half + 2, cy + off + pw / 2], fill=rgba(SILVER), outline=rgba(NAVY), width=3)
        d.rectangle([cx + half - 2, cy + off - pw / 2, cx + half + plen, cy + off + pw / 2], fill=rgba(SILVER), outline=rgba(NAVY), width=3)
    draw_chamfer(d, [cx - half, cy - half, cx + half, cy + half], half * 0.24, fill=rgba(COBALT), outline=rgba(NAVY), width=10)
    ih = half * 0.62
    draw_chamfer(d, [cx - ih, cy - ih, cx + ih, cy + ih], ih * 0.22, fill=rgba(NAVY), outline=rgba(CYAN), width=8)
    ch = half * 0.30
    d.rectangle([cx - ch, cy - ch, cx + ch, cy + ch], fill=rgba(CYAN), outline=rgba(WHITE), width=5)
    f = fit_font(d, "AI", FONT_BOLD, ch * 1.7, ch * 1.4, max_size=int(s * 0.11))
    draw_centered(d, "AI", cx, cy, f, rgba(NAVY), shadow=None)


def icon_drone(d, cx, cy, s):
    arm = s * 0.27
    d.line([(cx - arm, cy - arm * 0.78), (cx + arm, cy + arm * 0.78)], fill=rgba(NAVY), width=int(s * 0.055))
    d.line([(cx + arm, cy - arm * 0.78), (cx - arm, cy + arm * 0.78)], fill=rgba(NAVY), width=int(s * 0.055))
    rr = s * 0.125
    for sx in (-1, 1):
        for sy in (-1, 1):
            rx, ry = cx + sx * arm, cy + sy * arm * 0.78
            d.ellipse([rx - rr, ry - rr, rx + rr, ry + rr], fill=rgba(ICE_TINT), outline=rgba(CYAN), width=10)
            d.ellipse([rx - rr * 0.42, ry - rr * 0.42, rx + rr * 0.42, ry + rr * 0.42], fill=rgba(COBALT), outline=rgba(NAVY), width=5)
            d.ellipse([rx - rr * 0.15, ry - rr * 0.15, rx + rr * 0.15, ry + rr * 0.15], fill=rgba(WHITE))
    fw, fh = s * 0.14, s * 0.22
    draw_chamfer(d, [cx - fw, cy - fh, cx + fw, cy + fh], s * 0.055, fill=rgba(WHITE), outline=rgba(NAVY), width=9)
    draw_chamfer(d, [cx - fw * 0.62, cy - fh * 0.62, cx + fw * 0.62, cy + fh * 0.35], s * 0.03, fill=rgba(COBALT))
    d.ellipse([cx - s * 0.045, cy - fh * 0.36, cx + s * 0.045, cy - fh * 0.36 + s * 0.09], fill=rgba(CYAN), outline=rgba(WHITE), width=4)


def icon_telescope(d, cx, cy, s):
    py = cy + s * 0.08
    d.line([(cx, py), (cx - s * 0.22, cy + s * 0.36)], fill=rgba(NAVY), width=int(s * 0.038))
    d.line([(cx, py), (cx + s * 0.22, cy + s * 0.36)], fill=rgba(NAVY), width=int(s * 0.038))
    d.line([(cx, py), (cx, cy + s * 0.34)], fill=rgba(COBALT), width=int(s * 0.030))
    mr = s * 0.062
    d.ellipse([cx - mr, py - mr, cx + mr, py + mr], fill=rgba(COBALT), outline=rgba(NAVY), width=8)
    tube = [
        (cx - s * 0.28, cy + s * 0.04), (cx + s * 0.24, cy - s * 0.24),
        (cx + s * 0.30, cy - s * 0.10), (cx - s * 0.22, cy + s * 0.15),
    ]
    d.polygon(tube, fill=rgba(SILVER), outline=rgba(NAVY))
    for i in range(4):
        d.line([tube[i], tube[(i + 1) % 4]], fill=rgba(NAVY), width=9)
    band = [
        (cx + s * 0.08, cy - s * 0.155), (cx + s * 0.19, cy - s * 0.215),
        (cx + s * 0.25, cy - s * 0.08), (cx + s * 0.14, cy - s * 0.025),
    ]
    d.polygon(band, fill=rgba(COBALT))
    d.ellipse([cx + s * 0.21, cy - s * 0.26, cx + s * 0.34, cy - s * 0.09], fill=rgba(CYAN), outline=rgba(NAVY), width=8)
    d.ellipse([cx - s * 0.33, cy + s * 0.04, cx - s * 0.22, cy + s * 0.15], fill=rgba(COBALT), outline=rgba(NAVY), width=7)


def icon_robot_arm(d, cx, cy, s):
    draw_chamfer(d, [cx - s * 0.27, cy + s * 0.20, cx + s * 0.14, cy + s * 0.35], s * 0.04, fill=rgba(NAVY), outline=rgba(CYAN), width=8)
    j1 = (cx - s * 0.08, cy + s * 0.18)
    j2 = (cx - s * 0.24, cy - s * 0.07)
    j3 = (cx + s * 0.09, cy - s * 0.23)
    d.line([j1, j2], fill=rgba(NAVY), width=int(s * 0.095))
    d.line([j1, j2], fill=rgba(WHITE), width=int(s * 0.056))
    d.line([j2, j3], fill=rgba(NAVY), width=int(s * 0.085))
    d.line([j2, j3], fill=rgba(COBALT), width=int(s * 0.048))
    # Solid white backing inside gripper jaws so no stray die-cut hole
    jaw_poly = [j3, (j3[0] + s * 0.14, j3[1] - s * 0.06), (j3[0] + s * 0.22, j3[1] + s * 0.02), (j3[0] + s * 0.20, j3[1] + s * 0.09), (j3[0] + s * 0.10, j3[1] + s * 0.10)]
    d.polygon(jaw_poly, fill=rgba(WHITE))
    d.line([j3, (j3[0] + s * 0.14, j3[1] - s * 0.06), (j3[0] + s * 0.22, j3[1] + s * 0.02)], fill=rgba(NAVY), width=int(s * 0.036))
    d.line([j3, (j3[0] + s * 0.10, j3[1] + s * 0.10), (j3[0] + s * 0.20, j3[1] + s * 0.09)], fill=rgba(NAVY), width=int(s * 0.036))
    bx, by, bs = j3[0] + s * 0.22, j3[1] + s * 0.05, s * 0.062
    d.rectangle([bx - bs, by - bs, bx + bs, by + bs], fill=rgba(CYAN), outline=rgba(NAVY), width=7)
    for jx, jy, jr in [(j1[0], j1[1], s * 0.065), (j2[0], j2[1], s * 0.060), (j3[0], j3[1], s * 0.052)]:
        d.ellipse([jx - jr, jy - jr, jx + jr, jy + jr], fill=rgba(CYAN), outline=rgba(NAVY), width=8)


def icon_rocket(d, cx, cy, s):
    # Glowing cyan thrust plume
    d.polygon([(cx - s * 0.07, cy + s * 0.20), (cx + s * 0.07, cy + s * 0.20), (cx + s * 0.11, cy + s * 0.34), (cx, cy + s * 0.42), (cx - s * 0.11, cy + s * 0.34)], fill=rgba(CYAN), outline=rgba(NAVY))
    d.polygon([(cx - s * 0.04, cy + s * 0.21), (cx + s * 0.04, cy + s * 0.21), (cx, cy + s * 0.35)], fill=rgba(WHITE))
    # Cobalt fins
    d.polygon([(cx - s * 0.11, cy + s * 0.08), (cx - s * 0.24, cy + s * 0.26), (cx - s * 0.10, cy + s * 0.20)], fill=rgba(COBALT), outline=rgba(NAVY))
    d.polygon([(cx + s * 0.11, cy + s * 0.08), (cx + s * 0.24, cy + s * 0.26), (cx + s * 0.10, cy + s * 0.20)], fill=rgba(COBALT), outline=rgba(NAVY))
    # White fuselage
    body = [
        (cx, cy - s * 0.36), (cx + s * 0.09, cy - s * 0.22), (cx + s * 0.13, cy - s * 0.04),
        (cx + s * 0.11, cy + s * 0.21), (cx - s * 0.11, cy + s * 0.21),
        (cx - s * 0.13, cy - s * 0.04), (cx - s * 0.09, cy - s * 0.22),
    ]
    d.polygon(body, fill=rgba(WHITE))
    # Nose cone & lower band in Royal Cobalt
    d.polygon([(cx, cy - s * 0.36), (cx + s * 0.09, cy - s * 0.22), (cx + s * 0.105, cy - s * 0.16), (cx - s * 0.105, cy - s * 0.16), (cx - s * 0.09, cy - s * 0.22)], fill=rgba(COBALT))
    d.rectangle([cx - s * 0.11, cy + s * 0.14, cx + s * 0.11, cy + s * 0.21], fill=rgba(COBALT))
    for i in range(len(body)):
        d.line([body[i], body[(i + 1) % len(body)]], fill=rgba(NAVY), width=9)
    # Glowing cyan porthole
    pr = s * 0.068
    d.ellipse([cx - pr, cy - s * 0.06 - pr, cx + pr, cy - s * 0.06 + pr], fill=rgba(CYAN), outline=rgba(NAVY), width=8)
    d.arc([cx - pr * 0.58, cy - s * 0.06 - pr * 0.58, cx + pr * 0.58, cy - s * 0.06 + pr * 0.58], 200, 315, fill=rgba(WHITE), width=6)


def icon_micromouse(d, cx, cy, s):
    ww, wh = s * 0.075, s * 0.22
    draw_chamfer(d, [cx - s * 0.29, cy - wh / 2 + s * 0.04, cx - s * 0.29 + ww, cy + wh / 2 + s * 0.04], s * 0.02, fill=rgba(CYAN), outline=rgba(NAVY), width=7)
    draw_chamfer(d, [cx + s * 0.29 - ww, cy - wh / 2 + s * 0.04, cx + s * 0.29, cy + wh / 2 + s * 0.04], s * 0.02, fill=rgba(CYAN), outline=rgba(NAVY), width=7)
    cw, ch = s * 0.21, s * 0.28
    draw_chamfer(d, [cx - cw, cy - ch, cx + cw, cy + ch], s * 0.08, fill=rgba(WHITE), outline=rgba(NAVY), width=9)
    draw_chamfer(d, [cx - cw * 0.72, cy - ch * 0.42, cx + cw * 0.72, cy + ch * 0.66], s * 0.04, fill=rgba(COBALT), outline=rgba(NAVY), width=6)
    d.rectangle([cx - s * 0.065, cy - s * 0.02, cx + s * 0.065, cy + s * 0.11], fill=rgba(CYAN), outline=rgba(WHITE), width=4)
    # Front IR sensors
    draw_chamfer(d, [cx - cw * 0.76, cy - ch * 0.84, cx + cw * 0.76, cy - ch * 0.50], s * 0.03, fill=rgba(NAVY))
    for sx in (-0.085, 0.0, 0.085):
        sr = s * 0.030
        d.ellipse([cx + s * sx - sr, cy - ch * 0.67 - sr, cx + s * sx + sr, cy - ch * 0.67 + sr], fill=rgba(CYAN), outline=rgba(WHITE), width=3)


def build_merch_icons():
    specs = [
        ("merch_icon_0.png", icon_chip),
        ("merch_icon_1.png", icon_drone),
        ("merch_icon_2.png", icon_telescope),
        ("merch_icon_3.png", icon_robot_arm),
        ("merch_icon_4.png", icon_rocket),
        ("merch_icon_5.png", icon_micromouse),
    ]
    res = []
    for fname, fn in specs:
        S = 1024
        raw = Image.new("RGBA", (S, S), (0, 0, 0, 0))
        d = ImageDraw.Draw(raw)
        fn(d, S / 2, S / 2, S * 0.84)
        final = add_diecut_sticker(raw, border_px=26, outer_px=9, border_col=WHITE, outer_col=NAVY).resize((512, 512), Image.Resampling.LANCZOS)
        p = os.path.join(OUT_DIR, fname)
        final.save(p)
        res.append((fname, (512, 512)))
    return res


# ---------------------------------------------------------------------------
# 2. SIX HASHTAG HANDHELD SIGNBOARDS (merch_sign_0..5.png, 640x240 RGBA)
# ---------------------------------------------------------------------------
def build_merch_signs():
    specs = [
        ("merch_sign_0.png", "VNU - UET",    COBALT, WHITE, CYAN,   False, False),
        ("merch_sign_1.png", "#ONEUET",      NAVY,   CYAN,  WHITE,  False, False),
        ("merch_sign_2.png", "UET S-TECH",   WHITE,  COBALT, CYAN,  False, False),
        ("merch_sign_3.png", "RUN FUTURE()", NAVY,   WHITE, CYAN,   True,  False),
        ("merch_sign_4.png", "HÒA LẠC 2027", COBALT, WHITE, CYAN,   False, False),
        ("merch_sign_5.png", "LEVEL UP!",    COBALT, WHITE, WHITE,  False, True),
    ]
    res = []
    for fname, text, bg, fg, accent, is_mono, is_grad in specs:
        W, H = 1280, 480
        raw = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(raw)

        # Stepped tech signboard silhouette
        if is_grad:
            grad = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            gd = ImageDraw.Draw(grad)
            for x in range(56, W - 56):
                t = (x - 56) / float(W - 112)
                gd.line([(x, 56), (x, H - 56)], fill=rgba(lerp_col(COBALT, CYAN, t)))
            mask = Image.new("L", (W, H), 0)
            ImageDraw.Draw(mask).polygon(chamfer_poly(56, 56, W - 56, H - 56, 54), fill=255)
            raw.paste(grad, (0, 0), mask)
            draw_chamfer(d, [56, 56, W - 56, H - 56], 54, fill=None, outline=rgba(NAVY), width=16)
            draw_chamfer(d, [76, 76, W - 76, H - 76], 40, fill=None, outline=rgba(WHITE), width=6)
        else:
            draw_chamfer(d, [56, 56, W - 56, H - 56], 54, fill=rgba(bg), outline=rgba(NAVY if bg == WHITE else accent), width=16)
            draw_chamfer(d, [78, 78, W - 78, H - 78], 40, fill=None, outline=rgba(accent), width=5)

        # Clean side tech bars
        d.rectangle([118, H / 2 - 48, 136, H / 2 + 48], fill=rgba(accent))
        d.rectangle([W - 136, H / 2 - 48, W - 118, H / 2 + 48], fill=rgba(accent))

        fp = FONT_MONO_BOLD if is_mono else FONT_BOLD
        f = fit_font(d, text, fp, W - 340, 178, max_size=122)
        sh = None if bg == WHITE else rgba(NAVY)
        draw_centered(d, text, W / 2, H / 2 - 4, f, rgba(fg), shadow=sh, offset=(4, 5))

        final = add_diecut_sticker(raw, border_px=22, outer_px=8, border_col=WHITE, outer_col=NAVY).resize((640, 240), Image.Resampling.LANCZOS)
        p = os.path.join(OUT_DIR, fname)
        final.save(p)
        res.append((fname, (640, 240)))
    return res


# ---------------------------------------------------------------------------
# 3. EIGHT UET CHIBI / OFFICIAL UET LOGO PROPS (merch_chibi_0..7.png, 512x512 RGBA)
# ---------------------------------------------------------------------------
def draw_chibi_portrait(d, cx, cy, style_cfg):
    """Expressive flat vector-editorial Vietnamese UET engineering chibi in pure Blue-White palette."""
    hair_style, jacket_col, accent_col, glasses, accessory = style_cfg
    HAIR = (20, 32, 62)

    # Background circular halo disc behind chibi bust
    d.ellipse([cx - 310, cy - 310, cx + 310, cy + 310], fill=rgba(ICE_TINT), outline=rgba(COBALT), width=16)
    d.ellipse([cx - 282, cy - 282, cx + 282, cy + 282], outline=rgba(CYAN), width=6)

    # Back hair for ponytail / wavy styles
    if hair_style == "ponytail":
        d.ellipse([cx + 110, cy - 210, cx + 250, cy + 30], fill=rgba(HAIR), outline=rgba(NAVY), width=8)
    elif hair_style == "wavy":
        d.rounded_rectangle([cx - 196, cy - 110, cx + 196, cy + 160], radius=80, fill=rgba(HAIR), outline=rgba(NAVY), width=8)
    elif hair_style == "bob":
        d.rounded_rectangle([cx - 186, cy - 110, cx + 186, cy + 118], radius=70, fill=rgba(HAIR), outline=rgba(NAVY), width=8)

    # Shoulders / UET tech hoodie or lab coat
    d.rounded_rectangle([cx - 198, cy + 88, cx + 198, cy + 280], radius=90, fill=rgba(jacket_col), outline=rgba(NAVY), width=10)
    # Inner collar & V-neck stripe
    d.polygon([(cx - 56, cy + 92), (cx + 56, cy + 92), (cx, cy + 210)], fill=rgba(WHITE if jacket_col != WHITE else COBALT), outline=rgba(NAVY))
    d.line([(cx - 148, cy + 164), (cx - 48, cy + 164)], fill=rgba(accent_col), width=12)
    d.line([(cx + 48, cy + 164), (cx + 148, cy + 164)], fill=rgba(accent_col), width=12)

    # Neck
    d.rectangle([cx - 32, cy + 54, cx + 32, cy + 110], fill=rgba(SKIN), outline=rgba(NAVY), width=6)

    # Cute chibi head & ears
    d.ellipse([cx - 196, cy - 58, cx - 134, cy + 16], fill=rgba(SKIN), outline=rgba(NAVY), width=8)
    d.ellipse([cx + 134, cy - 58, cx + 196, cy + 16], fill=rgba(SKIN), outline=rgba(NAVY), width=8)
    d.ellipse([cx - 166, cy - 226, cx + 166, cy + 86], fill=rgba(SKIN), outline=rgba(NAVY), width=10)

    # Front hair crown & stylish bangs
    d.pieslice([cx - 178, cy - 246, cx + 178, cy + 18], 182, 358, fill=rgba(HAIR), outline=rgba(NAVY), width=9)
    if hair_style == "spiky":
        d.polygon([(cx - 140, cy - 110), (cx - 88, cy - 42), (cx - 28, cy - 118), (cx + 16, cy - 36), (cx + 76, cy - 116), (cx + 136, cy - 54), (cx + 150, cy - 150), (cx - 150, cy - 150)], fill=rgba(HAIR))
    else:
        d.polygon([(cx - 152, cy - 96), (cx - 64, cy - 56), (cx - 6, cy - 122), (cx + 44, cy - 58), (cx + 150, cy - 96), (cx + 156, cy - 168), (cx - 156, cy - 168)], fill=rgba(HAIR))

    # Expressive sparkling anime-chibi eyes + blush + joyful smile
    for sx in (-66, 66):
        ex, ey = cx + sx, cy - 28
        d.ellipse([ex - 30, ey - 36, ex + 30, ey + 36], fill=rgba(NAVY))
        d.ellipse([ex - 16, ey - 22, ex + 6, ey], fill=rgba(WHITE))
        d.ellipse([ex + 6, ey + 8, ex + 18, ey + 20], fill=rgba(CYAN_SOFT))
        # Soft blush
        d.ellipse([ex - 38, ey + 38, ex + 20, ey + 62], fill=rgba(BLUSH))
    d.arc([cx - 42, cy + 6, cx + 42, cy + 64], 15, 165, fill=rgba(NAVY), width=9)

    # Glasses
    if glasses:
        d.rounded_rectangle([cx - 122, cy - 72, cx - 16, cy + 16], radius=24, outline=rgba(COBALT), width=9)
        d.rounded_rectangle([cx + 16, cy - 72, cx + 122, cy + 16], radius=24, outline=rgba(COBALT), width=9)
        d.line([(cx - 16, cy - 28), (cx + 16, cy - 28)], fill=rgba(COBALT), width=9)

    # Tech Accessories (goggles, headset, antenna clip, cap visor)
    if accessory == "goggles":
        d.rounded_rectangle([cx - 134, cy - 208, cx - 14, cy - 124], radius=28, fill=rgba(CYAN), outline=rgba(NAVY), width=9)
        d.rounded_rectangle([cx + 14, cy - 208, cx + 134, cy - 124], radius=28, fill=rgba(CYAN), outline=rgba(NAVY), width=9)
        d.line([(cx - 14, cy - 166), (cx + 14, cy - 166)], fill=rgba(NAVY), width=10)
        d.line([(cx - 110, cy - 186), (cx - 56, cy - 186)], fill=rgba(WHITE), width=7)
        d.line([(cx + 38, cy - 186), (cx + 92, cy - 186)], fill=rgba(WHITE), width=7)
    elif accessory == "headset":
        d.arc([cx - 196, cy - 252, cx + 196, cy + 110], 185, 355, fill=rgba(COBALT), width=18)
        d.rounded_rectangle([cx - 216, cy - 68, cx - 154, cy + 36], radius=22, fill=rgba(CYAN), outline=rgba(NAVY), width=8)
        d.rounded_rectangle([cx + 154, cy - 68, cx + 216, cy + 36], radius=22, fill=rgba(CYAN), outline=rgba(NAVY), width=8)
    elif accessory == "cap":
        d.pieslice([cx - 188, cy - 262, cx + 188, cy - 70], 180, 360, fill=rgba(WHITE), outline=rgba(COBALT), width=10)
        d.rounded_rectangle([cx - 196, cy - 178, cx + 196, cy - 138], radius=16, fill=rgba(COBALT), outline=rgba(NAVY), width=7)


def build_merch_chibis():
    res = []

    # 0: OFFICIAL VNU-UET LOGO BADGE + ONE UET RIBBON
    S = 1024
    raw0 = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d0 = ImageDraw.Draw(raw0)
    cx, cy = S // 2, 430
    d0.ellipse([cx - 332, cy - 332, cx + 332, cy + 332], fill=rgba(WHITE), outline=rgba(COBALT), width=22)
    d0.ellipse([cx - 302, cy - 302, cx + 302, cy + 302], outline=rgba(CYAN), width=8)
    logo = Image.open(OFFICIAL_UET_LOGO).convert("RGBA")
    logo_rs = logo.resize((540, 540), Image.Resampling.LANCZOS)
    raw0.alpha_composite(logo_rs, (cx - 270, cy - 270))
    d0 = ImageDraw.Draw(raw0)
    draw_chamfer(d0, [136, 704, S - 136, 882], 32, fill=rgba(COBALT), outline=rgba(NAVY), width=12)
    draw_chamfer(d0, [154, 720, S - 154, 866], 24, fill=None, outline=rgba(CYAN), width=5)
    draw_centered(d0, "ONE UET", S / 2, 793, fit_font(d0, "ONE UET", FONT_BOLD, 620, 118, max_size=104), rgba(WHITE), shadow=rgba(NAVY), offset=(4, 5))
    final0 = add_diecut_sticker(raw0, border_px=24, outer_px=8, border_col=WHITE, outer_col=NAVY).resize((512, 512), Image.Resampling.LANCZOS)
    final0.save(os.path.join(OUT_DIR, "merch_chibi_0.png"))
    res.append(("merch_chibi_0.png", (512, 512)))

    # 1..7: Cute UET Blue-White Chibi Engineering Students
    chibi_specs = [
        ("merch_chibi_1.png", "CNTT • AI",    COBALT, ("bob",      WHITE,  CYAN,   True,  "headset")),
        ("merch_chibi_2.png", "ĐIỆN TỬ • VT", NAVY,   ("spiky",    COBALT, CYAN,   False, "none")),
        ("merch_chibi_3.png", "ROBOTICS",     COBALT, ("ponytail", WHITE,  COBALT, False, "goggles")),
        ("merch_chibi_4.png", "HÀNG KHÔNG",   NAVY,   ("spiky",    WHITE,  CYAN,   False, "cap")),
        ("merch_chibi_5.png", "CƠ KỸ THUẬT",  COBALT, ("wavy",     COBALT, CYAN,   True,  "none")),
        ("merch_chibi_6.png", "UETer 01",     NAVY,   ("spiky",    COBALT, CYAN,   False, "goggles")),
        ("merch_chibi_7.png", "UETer 02",     COBALT, ("ponytail", WHITE,  CYAN,   True,  "headset")),
    ]
    for fname, ribbon_txt, rib_col, style_cfg in chibi_specs:
        raw = Image.new("RGBA", (S, S), (0, 0, 0, 0))
        d = ImageDraw.Draw(raw)
        draw_chibi_portrait(d, S // 2, 430, style_cfg)
        # Bottom ribbon plaque
        draw_chamfer(d, [112, 704, S - 112, 882], 32, fill=rgba(rib_col), outline=rgba(NAVY), width=12)
        draw_chamfer(d, [130, 720, S - 130, 866], 24, fill=None, outline=rgba(CYAN), width=5)
        f = fit_font(d, ribbon_txt, FONT_BOLD, S - 290, 112, max_size=92)
        draw_centered(d, ribbon_txt, S / 2, 793, f, rgba(WHITE), shadow=rgba(NAVY), offset=(4, 5))
        final = add_diecut_sticker(raw, border_px=24, outer_px=8, border_col=WHITE, outer_col=NAVY).resize((512, 512), Image.Resampling.LANCZOS)
        final.save(os.path.join(OUT_DIR, fname))
        res.append((fname, (512, 512)))

    return res


# ---------------------------------------------------------------------------
# 4. SIX MINIMALIST STUDIO CALLOUT LABELS (label_item_0..5.png, 640x140 RGBA)
# ---------------------------------------------------------------------------
def build_callout_labels():
    labels = [
        ("label_item_0.png", "01", "UAV 1,5M & DRONE"),
        ("label_item_1.png", "02", "TRẠM VIỄN THÔNG"),
        ("label_item_2.png", "03", "KÍNH THIÊN VĂN"),
        ("label_item_3.png", "04", "2 BỘ KIT HỌC TẬP"),
        ("label_item_4.png", "05", "BỘ CỘNG BIT 6 TẦNG"),
        ("label_item_5.png", "06", "NHÚNG LCD 30 & PCB"),
    ]
    res = []
    for fname, num, txt in labels:
        W, H = 1280, 280
        img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        draw_chamfer(d, [16, 16, W - 16, H - 16], 34, fill=rgba(NAVY, 245), outline=rgba(CYAN), width=10)
        # Left cobalt index block
        draw_chamfer(d, [36, 36, 212, H - 36], 22, fill=rgba(COBALT), outline=rgba(WHITE), width=5)
        draw_centered(d, num, 124, H / 2, fit_font(d, num, FONT_MONO_BOLD, 140, 120, max_size=92), rgba(WHITE), shadow=None)
        # Main clean white label
        f = fit_font(d, txt, FONT_BOLD, W - 290, 130, max_size=88)
        draw_centered(d, txt, 212 + (W - 248) / 2, H / 2 - 4, f, rgba(WHITE), shadow=None)
        final = img.resize((640, 140), Image.Resampling.LANCZOS)
        final.save(os.path.join(OUT_DIR, fname))
        res.append((fname, (640, 140)))
    return res


# ---------------------------------------------------------------------------
# 5. STAMP REAL OFFICIAL VNU-UET PNG LOGO ON v5_photobooth_stand.png
# ---------------------------------------------------------------------------
def update_photobooth_with_official_logo():
    src = os.path.join(V5_REAL_ASSETS, "v5_photobooth_stand.png")
    im = Image.open(src).convert("RGBA")
    d = ImageDraw.Draw(im)
    # Clean white circular backing at top-left emblem center (144, 130, r=74)
    cx, cy, r = 144, 130, 74
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=rgba(WHITE), outline=rgba(COBALT), width=5)
    logo = Image.open(OFFICIAL_UET_LOGO).convert("RGBA")
    logo_rs = logo.resize((138, 138), Image.Resampling.LANCZOS)
    im.alpha_composite(logo_rs, (cx - 69, cy - 69))

    im.save(src)  # Update V5 real assets in-place
    dst = os.path.join(OUT_DIR, "v5_photobooth_stand.png")
    im.save(dst)  # Copy to V5 report assets
    return dst, im.size


def main():
    icons = build_merch_icons()
    signs = build_merch_signs()
    chibis = build_merch_chibis()
    labels = build_callout_labels()
    pb_path, pb_sz = update_photobooth_with_official_logo()

    print("=== V5 REPORT HANDHELD MERCH & LABELS GENERATED ===")
    print(f"  merch_icon_0..5.png       -> {len(icons)} files (512x512 RGBA)")
    print(f"  merch_sign_0..5.png       -> {len(signs)} files (640x240 RGBA)")
    print(f"  merch_chibi_0..7.png      -> {len(chibis)} files (512x512 RGBA)")
    print(f"  label_item_0..5.png       -> {len(labels)} files (640x140 RGBA)")
    print(f"  v5_photobooth_stand.png   -> {pb_sz[0]}x{pb_sz[1]} RGBA (official UET logo stamped in both V5_real & V5_report)")
    print(f"TOTAL IN {OUT_DIR}: {len(icons) + len(signs) + len(chibis) + len(labels) + 1}")


if __name__ == "__main__":
    main()
