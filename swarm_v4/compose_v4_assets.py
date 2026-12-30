r"""
VNU-UET S-Creative Zone 2027 — V4 BREAKTHROUGH: "UET AERO-ARC PAVILION"
Official Booth: UET S-TECH STATION
Production Texture & Merch Graphics Compositor (Python + Pillow)

Generates all 19 V4 production textures in D:\blender\swarm_v4\assets\
using the Pure Architectural White + UET Royal Cobalt Blue (#0047AB) +
Deep Blueprint Navy (#0A2458) + Glacier Ice Cyan (#38BDF8) + Brushed Silver (#CBD5E1)
World Expo / Swiss Architectural Minimalism design system.
100% Unified VNU-UET (ONE UET) — ZERO club names!
"""

import math
import os
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont, ImageOps

ASSETS_DIR = r"D:\blender\swarm_v4\assets"
os.makedirs(ASSETS_DIR, exist_ok=True)

# ---------------------------------------------------------------------------
# EXACT V4 UET BLUE & WHITE PALETTE (from 01_concept_v4.md Section 2)
# ---------------------------------------------------------------------------
WHITE = (255, 255, 255)
ALABASTER = (245, 249, 255)     # #F5F9FF
ICE_TINT = (219, 234, 254)      # #DBEAFE
ICE_FROST = (232, 244, 254)
COBALT = (0, 71, 171)           # #0047AB — UET Royal Cobalt Blue
COBALT_MID = (18, 92, 198)
NAVY = (10, 36, 88)             # #0A2458 — Deep Blueprint Navy
CYAN = (56, 189, 248)           # #38BDF8 — Glacier Ice Cyan
CYAN_SOFT = (125, 211, 252)
SILVER = (203, 213, 225)        # #CBD5E1 — Brushed Aluminum Silver
SILVER_DARK = (148, 163, 184)   # #94A3B8
SV5T_GOLD = (245, 158, 11)      # #F59E0B — STRICTLY SV5T 5-star emblem only!

FONT_BOLD = r"C:\Windows\Fonts\segoeuib.ttf"
FONT_REG = r"C:\Windows\Fonts\segoeui.ttf"
FONT_SEMIBOLD = r"C:\Windows\Fonts\seguisb.ttf"
FONT_MONO_BOLD = r"C:\Windows\Fonts\consolab.ttf"

if not os.path.exists(FONT_SEMIBOLD):
    FONT_SEMIBOLD = FONT_BOLD


# ---------------------------------------------------------------------------
# GEOMETRY, ARCHITECTURAL MOTIFS & TYPOGRAPHY HELPERS
# ---------------------------------------------------------------------------
def rgba(c, a=255):
    return (c[0], c[1], c[2], a)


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


def draw_rounded(draw, box, r, fill=None, outline=None, width=4):
    draw.rounded_rectangle(box, radius=r, fill=fill, outline=outline, width=width)


def fit_font(draw, text, font_path, max_w, max_h, max_size=200, min_size=11):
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


def draw_centered(draw, text, cx, cy, font, fill, shadow=None, offset=(2, 3)):
    bb = draw.textbbox((0, 0), text, font=font)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    x = cx - tw / 2.0 - bb[0]
    y = cy - th / 2.0 - bb[1]
    if shadow is not None:
        draw.text((x + offset[0], y + offset[1]), text, font=font, fill=shadow)
    draw.text((x, y), text, font=font, fill=fill)


def draw_left(draw, text, x0, cy, font, fill):
    bb = draw.textbbox((0, 0), text, font=font)
    th = bb[3] - bb[1]
    draw.text((x0 - bb[0], cy - th / 2.0 - bb[1]), text, font=font, fill=fill)


def draw_star(draw, cx, cy, r_out, r_in, fill, outline=None, width=2):
    pts = []
    for i in range(10):
        ang = math.radians(-90 + i * 36)
        r = r_out if i % 2 == 0 else r_in
        pts.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    draw.polygon(pts, fill=fill)
    if outline:
        for i in range(10):
            draw.line([pts[i], pts[(i + 1) % 10]], fill=outline, width=width)


def draw_aero_waves(draw, x0, y0, x1, y1, count=4, color=CYAN, width=3):
    """Subtle parametric Aero-Arc curved wave lines for World Expo Swiss minimalism."""
    w = x1 - x0
    h = y1 - y0
    for k in range(count):
        pts = []
        amp = h * (0.22 + k * 0.06)
        phase = k * 0.38
        for s in range(41):
            t = s / 40.0
            px = x0 + t * w
            py = y0 + h * 0.52 - math.sin(t * math.pi + phase) * amp
            pts.append((px, py))
        draw.line(pts, fill=color, width=width)


def draw_blueprint_grid(draw, x0, y0, x1, y1, step=64, color=ICE_TINT, width=1):
    for gx in range(int(x0), int(x1) + 1, step):
        draw.line([(gx, y0), (gx, y1)], fill=color, width=width)
    for gy in range(int(y0), int(y1) + 1, step):
        draw.line([(x0, gy), (x1, gy)], fill=color, width=width)


def draw_crosshair(draw, cx, cy, r=10, color=COBALT, width=2):
    draw.line([(cx - r, cy), (cx + r, cy)], fill=color, width=width)
    draw.line([(cx, cy - r), (cx, cy + r)], fill=color, width=width)


def dilate_alpha_round(alpha, radius):
    if radius <= 0:
        return alpha
    blurred = alpha.filter(ImageFilter.GaussianBlur(radius=radius * 0.62))
    lut = [0 if i < 12 else (255 if i > 20 else int((i - 12) * 255 / 8)) for i in range(256)]
    return blurred.point(lut)


def add_sticker_outline(rgba_img, border_px=16, outer_px=4, border_col=WHITE, outer_col=SILVER_DARK):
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
# CRESTS & ARCHITECTURAL LINE ICONS (PURE BLUE & WHITE + SV5T GOLD STAR ONLY)
# ---------------------------------------------------------------------------
def draw_uet_crest_v4(draw, cx, cy, r):
    """Crisp circular VNU-UET emblem in Pure White + UET Royal Cobalt + Ice Cyan."""
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=rgba(WHITE), outline=rgba(COBALT), width=max(5, int(r * 0.08)))
    r2 = r * 0.84
    draw.ellipse([cx - r2, cy - r2, cx + r2, cy + r2], fill=rgba(COBALT))
    # Architectural globe & orbital arc
    gr = r * 0.42
    gcy = cy - r * 0.14
    lw = max(2, int(r * 0.032))
    draw.ellipse([cx - gr, gcy - gr, cx + gr, gcy + gr], outline=rgba(WHITE), width=lw)
    draw.ellipse([cx - gr * 0.52, gcy - gr, cx + gr * 0.52, gcy + gr], outline=rgba(ICE_TINT), width=max(2, lw - 1))
    draw.line([(cx - gr, gcy), (cx + gr, gcy)], fill=rgba(WHITE), width=max(2, lw - 1))
    draw.line([(cx, gcy - gr), (cx, gcy + gr)], fill=rgba(WHITE), width=max(2, lw - 1))
    draw.arc([cx - gr * 1.28, gcy - gr * 0.40, cx + gr * 1.28, gcy + gr * 0.40], 192, 348, fill=rgba(CYAN), width=max(3, int(r * 0.048)))
    draw.arc([cx - gr * 1.28, gcy - gr * 0.40, cx + gr * 1.28, gcy + gr * 0.40], 12, 168, fill=rgba(CYAN), width=max(3, int(r * 0.048)))
    f = fit_font(draw, "VNU-UET", FONT_BOLD, r * 1.32, r * 0.38, max_size=int(r * 0.40))
    draw_centered(draw, "VNU-UET", cx, cy + r * 0.46, f, rgba(WHITE))


def draw_sv5t_crest_v4(draw, cx, cy, r):
    """Official SV5T • 77 NĂM emblem — ONLY place SV5T Star Gold (#F59E0B) appears."""
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=rgba(WHITE), outline=rgba(COBALT), width=max(5, int(r * 0.08)))
    r2 = r * 0.84
    draw.ellipse([cx - r2, cy - r2, cx + r2, cy + r2], fill=rgba(NAVY))
    r3 = r * 0.72
    draw.ellipse([cx - r3, cy - r3, cx + r3, cy + r3], outline=rgba(CYAN), width=max(2, int(r * 0.032)))
    # Official 5-pointed SV5T gold star
    draw_star(draw, cx, cy - r * 0.14, r * 0.40, r * 0.165, fill=rgba(SV5T_GOLD), outline=rgba(WHITE), width=max(2, int(r * 0.022)))
    for i in range(5):
        ang = math.radians(-90 + i * 72)
        px = cx + r * 0.56 * math.cos(ang)
        py = cy - r * 0.14 + r * 0.56 * math.sin(ang)
        pr = max(3, int(r * 0.042))
        draw.ellipse([px - pr, py - pr, px + pr, py + pr], fill=rgba(CYAN))
    f = fit_font(draw, "SV5T • 77", FONT_BOLD, r * 1.24, r * 0.34, max_size=int(r * 0.35))
    draw_centered(draw, "SV5T • 77", cx, cy + r * 0.48, f, rgba(WHITE))


def draw_crisp_qr_navy(draw, x0, y0, size, seed_str="UET-AERO-ARC-STECH-2027"):
    """Ultra-crisp Deep Blueprint Navy (#0A2458) QR code on Pure White with UET Cobalt badge."""
    n = 29
    quiet = 2
    total = n + quiet * 2
    cell = size / total
    draw.rectangle([x0, y0, x0 + size, y0 + size], fill=rgba(WHITE))

    grid = [[0] * n for _ in range(n)]
    reserved = [[False] * n for _ in range(n)]

    def set_finder(r0, c0):
        for dr in range(-1, 8):
            for dc in range(-1, 8):
                r, c = r0 + dr, c0 + dc
                if 0 <= r < n and 0 <= c < n:
                    reserved[r][c] = True
                    if 0 <= dr <= 6 and 0 <= dc <= 6:
                        grid[r][c] = 1 if (dr in (0, 6) or dc in (0, 6) or (2 <= dr <= 4 and 2 <= dc <= 4)) else 0

    set_finder(0, 0)
    set_finder(0, n - 7)
    set_finder(n - 7, 0)

    for dr in range(-2, 3):
        for dc in range(-2, 3):
            r, c = 22 + dr, 22 + dc
            reserved[r][c] = True
            grid[r][c] = 1 if max(abs(dr), abs(dc)) in (0, 2) else 0

    for i in range(8, n - 8):
        reserved[6][i] = reserved[i][6] = True
        grid[6][i] = grid[i][6] = 1 if i % 2 == 0 else 0

    h = 2166136261
    for ch in seed_str:
        h = ((h ^ ord(ch)) * 16777619) & 0xFFFFFFFF
    for r in range(n):
        for c in range(n):
            if not reserved[r][c]:
                h = (h * 1103515245 + 12345 + r * 31 + c * 17) & 0xFFFFFFFF
                grid[r][c] = 1 if ((h >> 16) & 1) else 0

    for r in range(n):
        for c in range(n):
            if grid[r][c]:
                px0 = x0 + (c + quiet) * cell
                py0 = y0 + (r + quiet) * cell
                draw.rectangle([px0, py0, px0 + cell, py0 + cell], fill=rgba(NAVY))

    # Clean center UET badge
    cx, cy = x0 + size / 2, y0 + size / 2
    br = size * 0.115
    draw_chamfer(draw, [cx - br, cy - br, cx + br, cy + br], br * 0.25, fill=rgba(WHITE), outline=rgba(COBALT), width=4)
    f = fit_font(draw, "UET", FONT_BOLD, br * 1.65, br * 1.25, max_size=46)
    draw_centered(draw, "UET", cx, cy, f, rgba(COBALT))


# ---------------------------------------------------------------------------
# 1. v4_fascia_main.png (3200 x 420, RGBA)
# ---------------------------------------------------------------------------
def build_v4_fascia_main():
    W, H = 3200, 420
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    # Swept aerodynamic pure-white outer wing silhouette
    wing = [
        (70, 14), (W - 70, 14),
        (W - 14, 90), (W - 14, H - 56),
        (W - 70, H - 14), (70, H - 14),
        (14, H - 56), (14, 90),
    ]
    d.polygon(wing, fill=rgba(WHITE))
    for i in range(len(wing)):
        d.line([wing[i], wing[(i + 1) % len(wing)]], fill=rgba(COBALT), width=10)

    # Sleek UET Royal Cobalt core band inlaid inside aerodynamic white frame
    band = chamfer_poly(390, 34, W - 390, H - 34, 42)
    d.polygon(band, fill=rgba(COBALT))
    # Subtle Glacier Ice Cyan aerodynamic accent slit at top & bottom of cobalt band
    d.rectangle([450, 34, W - 450, 46], fill=rgba(CYAN))
    d.rectangle([450, H - 46, W - 450, H - 34], fill=rgba(CYAN))
    # Delicate swept Aero-Arc lines subtly inside the cobalt wings
    draw_aero_waves(d, 410, 44, 760, H - 44, count=3, color=rgba(CYAN, 70), width=3)
    draw_aero_waves(d, W - 760, 44, W - 410, H - 44, count=3, color=rgba(CYAN, 70), width=3)

    # Left & Right clean architectural shields
    draw_uet_crest_v4(d, 204, H / 2, 152)
    draw_sv5t_crest_v4(d, W - 204, H / 2, 152)

    # Top line: TRƯỜNG ĐẠI HỌC CÔNG NGHỆ – ĐHQGHN
    t1 = "TRƯỜNG ĐẠI HỌC CÔNG NGHỆ – ĐHQGHN"
    f1 = fit_font(d, t1, FONT_BOLD, W - 1020, 82, max_size=64)
    draw_centered(d, t1, W / 2, 114, f1, rgba(ICE_TINT))

    # Thin Glacier Cyan architectural divider line
    d.line([(W / 2 - 660, 168), (W / 2 + 660, 168)], fill=rgba(CYAN), width=4)

    # Main Hero Title: UET S-TECH STATION
    t2 = "UET S-TECH STATION"
    f2 = fit_font(d, t2, FONT_BOLD, W - 980, 166, max_size=142)
    draw_centered(d, t2, W / 2, 276, f2, rgba(WHITE), shadow=rgba(NAVY), offset=(4, 5))

    p = os.path.join(ASSETS_DIR, "v4_fascia_main.png")
    img.save(p)
    return p, (W, H)


# ---------------------------------------------------------------------------
# 2. v4_sub_blade.png (2000 x 240, RGBA)
# ---------------------------------------------------------------------------
def build_v4_sub_blade():
    W, H = 2000, 240
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    # Frosted Ice-White aerodynamic translucent glass blade
    draw_chamfer(d, [16, 14, W - 16, H - 14], 40, fill=rgba(ALABASTER, 242), outline=rgba(COBALT), width=8)
    draw_chamfer(d, [32, 28, W - 32, H - 28], 30, fill=rgba(WHITE, 235), outline=rgba(CYAN), width=4)

    # Left & Right Cobalt wing bars
    d.rectangle([74, 62, 92, H - 62], fill=rgba(COBALT))
    d.rectangle([W - 92, 62, W - 74, H - 62], fill=rgba(COBALT))

    t1 = "ONE UET – INNOVATIVE THINKING FOR THE FUTURE"
    f1 = fit_font(d, t1, FONT_BOLD, W - 280, 74, max_size=56)
    draw_centered(d, t1, W / 2, 90, f1, rgba(NAVY))

    t2 = "SÁNG TẠO – TIÊN PHONG – CHẤT LƯỢNG CAO • 77 NĂM HSSV (09/01)"
    f2 = fit_font(d, t2, FONT_BOLD, W - 320, 52, max_size=36)
    draw_centered(d, t2, W / 2, 168, f2, rgba(COBALT))

    p = os.path.join(ASSETS_DIR, "v4_sub_blade.png")
    img.save(p)
    return p, (W, H)


# ---------------------------------------------------------------------------
# 3. v4_backdrop_final.png (3200 x 1720, RGB)
# ---------------------------------------------------------------------------
def build_v4_backdrop_final():
    W, H = 3200, 1720
    src = os.path.join(ASSETS_DIR, "nb_v4_backdrop.png")
    base = Image.open(src).convert("RGBA")
    canvas = ImageOps.fit(base, (W, H), method=Image.Resampling.LANCZOS, centering=(0.5, 0.5))

    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    bar_h = 128  # 7.4% of height — delicate translucent architectural header!
    od.rectangle([0, 0, W, bar_h], fill=rgba(WHITE, 224))
    od.rectangle([0, bar_h - 8, W, bar_h - 3], fill=rgba(COBALT, 255))
    od.rectangle([0, bar_h - 3, W, bar_h + 2], fill=rgba(CYAN, 255))

    txt = "ONE UET • KỶ NGUYÊN MỚI HÒA LẠC • 77 NĂM NGÀY TRUYỀN THỐNG HSSV (09/01/1950 – 09/01/2027)"
    f = fit_font(od, txt, FONT_BOLD, W - 180, 68, max_size=52)
    draw_centered(od, txt, W / 2, bar_h / 2 - 4, f, rgba(NAVY))

    out = Image.alpha_composite(canvas, overlay).convert("RGB")
    p = os.path.join(ASSETS_DIR, "v4_backdrop_final.png")
    out.save(p)
    return p, (W, H)


# ---------------------------------------------------------------------------
# 4 & 5. v4_table_1_shroud.png & v4_table_2_shroud.png (1600 x 840, RGB)
# ---------------------------------------------------------------------------
def build_v4_table_shroud(filename, header, left_st, right_st, mirror=False):
    W, H = 1600, 840
    img = Image.new("RGBA", (W, H), rgba(WHITE))
    d = ImageDraw.Draw(img)

    # Subtle blueprint grid on Pure White background
    draw_blueprint_grid(d, 0, 140, W, H - 64, step=64, color=rgba(ICE_TINT, 175), width=2)

    # Swept diagonal UET Cobalt architectural chevron accents
    if not mirror:
        d.polygon([(0, 0), (W, 0), (W, 138), (0, 138)], fill=rgba(COBALT))
        d.polygon([(0, 138), (440, 138), (380, 162), (0, 162)], fill=rgba(CYAN))
    else:
        d.polygon([(0, 0), (W, 0), (W, 138), (0, 138)], fill=rgba(COBALT))
        d.polygon([(W - 440, 138), (W, 138), (W, 162), (W - 380, 162)], fill=rgba(CYAN))
    d.rectangle([0, 134, W, 142], fill=rgba(CYAN))

    # Outer sleek Cobalt frame
    d.rectangle([0, 0, W - 1, H - 1], outline=rgba(COBALT), width=10)

    # Header text
    f_hdr = fit_font(d, header, FONT_BOLD, W - 120, 84, max_size=62)
    draw_centered(d, header, W / 2, 68, f_hdr, rgba(WHITE))

    # Two sleek architectural station cards side-by-side
    cards = [
        (46, 186, 776, 748, left_st),
        (824, 186, 1554, 748, right_st),
    ]
    for x0, y0, x1, y1, st in cards:
        num, st_title, st_act, st_sub, criterion, dark_card = st
        pw = x1 - x0
        bg = NAVY if dark_card else ALABASTER
        fg = WHITE if dark_card else NAVY
        sub_fg = CYAN_SOFT if dark_card else COBALT
        border = CYAN if dark_card else COBALT

        draw_chamfer(d, [x0, y0, x1, y1], 32, fill=rgba(bg), outline=rgba(border), width=6)
        # Top number pill & criterion badge
        draw_chamfer(d, [x0 + 26, y0 + 26, x0 + 150, y0 + 106], 16, fill=rgba(CYAN if dark_card else COBALT), outline=None)
        f_num = fit_font(d, num, FONT_MONO_BOLD, 96, 58, max_size=50)
        draw_centered(d, num, x0 + 88, y0 + 66, f_num, rgba(NAVY if dark_card else WHITE))

        draw_chamfer(d, [x1 - 336, y0 + 34, x1 - 26, y0 + 98], 14, fill=rgba(COBALT if dark_card else WHITE), outline=rgba(CYAN if dark_card else COBALT), width=3)
        f_cr = fit_font(d, criterion, FONT_BOLD, 286, 40, max_size=26)
        draw_centered(d, criterion, x1 - 181, y0 + 66, f_cr, rgba(WHITE if dark_card else COBALT))

        # Sweeping Aero-Arc decorative accent inside card
        draw_aero_waves(d, x0 + 44, y0 + 132, x1 - 44, y0 + 218, count=3, color=rgba(CYAN if dark_card else ICE_TINT), width=4)

        icx = (x0 + x1) / 2
        f_st = fit_font(d, st_title, FONT_BOLD, pw - 64, 58, max_size=44)
        draw_centered(d, st_title, icx, y0 + 268, f_st, rgba(sub_fg))

        f_act = fit_font(d, st_act, FONT_BOLD, pw - 60, 62, max_size=42)
        draw_centered(d, st_act, icx, y0 + 354, f_act, rgba(fg))

        d.line([(x0 + 84, y0 + 416), (x1 - 84, y0 + 416)], fill=rgba(CYAN), width=4)
        draw_crosshair(d, x0 + 68, y0 + 416, 8, rgba(border), 3)
        draw_crosshair(d, x1 - 68, y0 + 416, 8, rgba(border), 3)

        f_sub = fit_font(d, st_sub, FONT_SEMIBOLD, pw - 64, 50, max_size=31)
        draw_centered(d, st_sub, icx, y0 + 482, f_sub, rgba(ICE_TINT if dark_card else NAVY))

    # Footer strip
    d.rectangle([10, H - 64, W - 10, H - 10], fill=rgba(NAVY))
    f_ft = fit_font(d, "UET AERO-ARC PAVILION  //  UET S-TECH STATION  //  ONE UET 2027", FONT_MONO_BOLD, W - 100, 34, max_size=26)
    draw_centered(d, "UET AERO-ARC PAVILION  //  UET S-TECH STATION  //  ONE UET 2027", W / 2, H - 37, f_ft, rgba(ICE_TINT))

    p = os.path.join(ASSETS_DIR, filename)
    img.convert("RGB").save(p)
    return p, (W, H)


# ---------------------------------------------------------------------------
# 6. v4_qr_totem.png (960 x 2400, RGB)
# ---------------------------------------------------------------------------
def build_v4_qr_totem():
    W, H = 960, 2400
    img = Image.new("RGBA", (W, H), rgba(WHITE))
    d = ImageDraw.Draw(img)

    draw_blueprint_grid(d, 20, 250, W - 20, 1460, step=60, color=rgba(ICE_TINT, 140), width=1)
    draw_chamfer(d, [16, 16, W - 16, H - 16], 34, fill=None, outline=rgba(COBALT), width=12)
    draw_chamfer(d, [32, 32, W - 32, H - 32], 24, fill=None, outline=rgba(CYAN), width=3)

    # Top Cobalt crown
    draw_chamfer(d, [42, 42, W - 42, 260], 22, fill=rgba(COBALT), outline=rgba(NAVY), width=6)
    d.rectangle([42, 194, W - 42, 260], fill=rgba(NAVY))
    f_h1 = fit_font(d, "HỆ THỐNG 5 TRẠM SINH VIÊN 5 TỐT", FONT_BOLD, W - 120, 82, max_size=50)
    draw_centered(d, "HỆ THỐNG 5 TRẠM SINH VIÊN 5 TỐT", W / 2, 118, f_h1, rgba(WHITE))
    f_h2 = fit_font(d, "Đủ ≥ 2/5 dấu Hộ chiếu 5 Sao → Đổi quà ngay!", FONT_BOLD, W - 130, 42, max_size=30)
    draw_centered(d, "Đủ ≥ 2/5 dấu Hộ chiếu 5 Sao → Đổi quà ngay!", W / 2, 227, f_h2, rgba(CYAN_SOFT))

    stations = [
        ("01", "HỌC TẬP TỐT", "Mê cung 1,2m • Micromouse • UAV 1,5m", "BÀN 1 • TRÁI"),
        ("02", "THỂ LỰC TỐT", "Khéo tay & Bền bỉ 30s • Steady Hand 1,5m", "BÀN 2 • PHẢI"),
        ("03", "HỘI NHẬP TỐT", "Vòng quay Visa 8 ngôn ngữ • 45 thẻ & Code", "BÀN 2 • PHẢI"),
        ("04", "TÌNH NGUYỆN TỐT", "Robot 4-DOF • 3 Thùng rác • Lồng IoT", "BÀN 1 • TRÁI"),
        ("05", "ĐẠO ĐỨC TỐT & LAN TỎA", "Robot Nhện 4 chân • Photobooth • Đổi quà", "MẶT TIỀN & PHẢI"),
    ]

    d.line([(134, 340), (134, 1380)], fill=rgba(CYAN), width=6)
    y_c = 290
    ch, cg = 210, 22
    for idx, (num, title, desc, loc) in enumerate(stations):
        y0, y1 = y_c, y_c + ch
        draw_chamfer(d, [54, y0, W - 54, y1], 20, fill=rgba(ALABASTER if idx % 2 == 0 else WHITE), outline=rgba(COBALT), width=5)
        d.rectangle([54, y0 + 20, 70, y1 - 20], fill=rgba(COBALT if idx % 2 == 0 else CYAN))
        # Circular node badge
        d.ellipse([90, (y0 + y1) / 2 - 44, 178, (y0 + y1) / 2 + 44], fill=rgba(NAVY), outline=rgba(CYAN), width=5)
        f_n = fit_font(d, num, FONT_MONO_BOLD, 66, 52, max_size=44)
        draw_centered(d, num, 134, (y0 + y1) / 2, f_n, rgba(WHITE))

        tx0 = 204
        max_w = W - 76 - tx0
        f_loc = fit_font(d, loc, FONT_MONO_BOLD, max_w, 28, max_size=22)
        draw_left(d, loc, tx0, y0 + 40, f_loc, rgba(COBALT))
        f_t = fit_font(d, f"TRẠM {num} • {title}", FONT_BOLD, max_w, 52, max_size=38)
        draw_left(d, f"TRẠM {num} • {title}", tx0, y0 + 100, f_t, rgba(NAVY))
        f_d = fit_font(d, desc, FONT_REG, max_w, 40, max_size=27)
        draw_left(d, desc, tx0, y0 + 162, f_d, rgba(COBALT))
        y_c += ch + cg

    # Bottom QR Voting Block
    qy0, qy1 = 1472, H - 48
    draw_chamfer(d, [54, qy0, W - 54, qy1], 26, fill=rgba(NAVY), outline=rgba(CYAN), width=8)
    f_qt = fit_font(d, "BÌNH CHỌN GIAN TRẠI VNU-UET", FONT_BOLD, W - 150, 48, max_size=36)
    draw_centered(d, "BÌNH CHỌN GIAN TRẠI VNU-UET", W / 2, qy0 + 54, f_qt, rgba(CYAN_SOFT))

    qr_sz = 516
    qx0 = (W - qr_sz) / 2
    qy_box = qy0 + 98
    draw_chamfer(d, [qx0 - 18, qy_box - 18, qx0 + qr_sz + 18, qy_box + qr_sz + 18], 20, fill=rgba(WHITE), outline=rgba(CYAN), width=6)
    draw_crisp_qr_navy(d, qx0, qy_box, qr_sz)

    cta_y0 = qy_box + qr_sz + 32
    draw_chamfer(d, [80, cta_y0, W - 80, cta_y0 + 98], 18, fill=rgba(COBALT), outline=rgba(CYAN), width=4)
    f_cta = fit_font(d, "QUÉT QR BÌNH CHỌN UET S-TECH STATION", FONT_BOLD, W - 190, 58, max_size=39)
    draw_centered(d, "QUÉT QR BÌNH CHỌN UET S-TECH STATION", W / 2, cta_y0 + 49, f_cta, rgba(WHITE))

    f_bt = fit_font(d, "Đủ ≥ 2/5 dấu Hộ chiếu 5 Sao → Đổi quà ngay!", FONT_BOLD, W - 160, 38, max_size=28)
    draw_centered(d, "Đủ ≥ 2/5 dấu Hộ chiếu 5 Sao → Đổi quà ngay!", W / 2, cta_y0 + 132, f_bt, rgba(ICE_TINT))

    p = os.path.join(ASSETS_DIR, "v4_qr_totem.png")
    img.convert("RGB").save(p)
    return p, (W, H)


# ---------------------------------------------------------------------------
# 7. v4_gift_cube.png (1024 x 1024, RGB)
# ---------------------------------------------------------------------------
def build_v4_gift_cube():
    W, H = 1024, 1024
    img = Image.new("RGBA", (W, H), rgba(ALABASTER))
    d = ImageDraw.Draw(img)

    draw_blueprint_grid(d, 40, 40, W - 40, H - 40, step=64, color=rgba(ICE_TINT), width=2)
    draw_chamfer(d, [28, 28, W - 28, H - 28], 44, fill=None, outline=rgba(COBALT), width=14)
    draw_chamfer(d, [50, 50, W - 50, H - 50], 34, fill=None, outline=rgba(CYAN), width=5)

    # Luminous Glacier Cyan corner architectural brackets
    for bx, by in [(74, 74), (W - 154, 74), (74, H - 154), (W - 154, H - 154)]:
        draw_chamfer(d, [bx, by, bx + 80, by + 80], 14, fill=rgba(COBALT), outline=rgba(CYAN), width=4)

    # Top sleek orbital emblem (Pure Blue & White + tiny SV5T 5-star badge!)
    d.ellipse([W / 2 - 86, 128, W / 2 + 86, 300], fill=rgba(NAVY), outline=rgba(CYAN), width=6)
    draw_star(d, W / 2, 214, 48, 20, fill=rgba(SV5T_GOLD), outline=rgba(WHITE), width=3)

    # Central crisp Cobalt gallery plaque
    draw_chamfer(d, [86, 344, W - 86, 706], 36, fill=rgba(COBALT), outline=rgba(NAVY), width=8)
    draw_chamfer(d, [104, 362, W - 104, 688], 26, fill=rgba(NAVY), outline=rgba(CYAN), width=4)

    f1 = fit_font(d, "TRẠM 5 • HỘP QUÀ", FONT_BOLD, W - 250, 102, max_size=80)
    draw_centered(d, "TRẠM 5 • HỘP QUÀ", W / 2, 444, f1, rgba(WHITE))
    f2 = fit_font(d, "KHÔNG GIAN", FONT_BOLD, W - 260, 86, max_size=70)
    draw_centered(d, "KHÔNG GIAN", W / 2, 534, f2, rgba(CYAN))
    d.line([(170, 594), (W - 170, 594)], fill=rgba(CYAN), width=4)
    f3 = fit_font(d, "ĐỔI HỘ CHIẾU 5 SAO (≥ 2/5 DẤU) • ONE UET", FONT_BOLD, W - 236, 52, max_size=34)
    draw_centered(d, "ĐỔI HỘ CHIẾU 5 SAO (≥ 2/5 DẤU) • ONE UET", W / 2, 642, f3, rgba(ICE_TINT))

    draw_aero_waves(d, 150, 742, W - 150, 822, count=3, color=rgba(CYAN), width=4)
    f4 = fit_font(d, "UET AERO-ARC // S-TECH STATION 2027", FONT_MONO_BOLD, W - 220, 44, max_size=30)
    draw_centered(d, "UET AERO-ARC // S-TECH STATION 2027", W / 2, 876, f4, rgba(NAVY))

    p = os.path.join(ASSETS_DIR, "v4_gift_cube.png")
    img.convert("RGB").save(p)
    return p, (W, H)


# ---------------------------------------------------------------------------
# 8. v4_photobooth_back.png (1400 x 1800, RGB)
# ---------------------------------------------------------------------------
def build_v4_photobooth_back():
    W, H = 1400, 1800
    img = Image.new("RGBA", (W, H), rgba(WHITE))
    d = ImageDraw.Draw(img)

    # Airy Swiss blueprint backdrop with generous bright white center for portraits!
    draw_blueprint_grid(d, 48, 48, W - 48, H - 48, step=70, color=rgba(ICE_TINT, 150), width=2)

    # Large delicate concentric orbital arcs framing the center portrait space
    cx, cy = W / 2, H * 0.50
    for r, col, w in [(560, ICE_TINT, 8), (480, CYAN_SOFT, 4), (620, COBALT, 3)]:
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=rgba(col), width=w)
    # Sweeping parametric top & bottom ribbons
    draw_aero_waves(d, 60, 220, W - 60, 390, count=4, color=rgba(CYAN_SOFT), width=4)
    draw_aero_waves(d, 60, H - 390, W - 60, H - 220, count=4, color=rgba(ICE_TINT), width=4)

    # Clean architectural double frame
    draw_chamfer(d, [28, 28, W - 28, H - 28], 42, fill=None, outline=rgba(COBALT), width=10)
    draw_chamfer(d, [48, 48, W - 48, H - 48], 32, fill=None, outline=rgba(CYAN), width=3)

    # Top editorial typography block (leaving y=350..1460 wide open for visitors!)
    draw_chamfer(d, [140, 74, W - 140, 212], 24, fill=rgba(COBALT), outline=rgba(NAVY), width=5)
    f_t1 = fit_font(d, "ONE UET • S-TECH STATION 2027", FONT_BOLD, W - 340, 72, max_size=56)
    draw_centered(d, "ONE UET • S-TECH STATION 2027", W / 2, 126, f_t1, rgba(WHITE))
    f_t2 = fit_font(d, "INNOVATIVE THINKING FOR THE FUTURE", FONT_MONO_BOLD, W - 420, 34, max_size=26)
    draw_centered(d, "INNOVATIVE THINKING FOR THE FUTURE", W / 2, 180, f_t2, rgba(CYAN_SOFT))

    # Corner registration crosshairs
    for rx, ry in [(110, 300), (W - 110, 300), (110, H - 300), (W - 110, H - 300)]:
        draw_crosshair(d, rx, ry, 18, rgba(COBALT), 4)

    # Bottom minimal editorial footer
    draw_chamfer(d, [160, H - 210, W - 160, H - 84], 20, fill=rgba(ALABASTER), outline=rgba(COBALT), width=5)
    f_b1 = fit_font(d, "77 NĂM NGÀY TRUYỀN THỐNG HSSV (09/01)", FONT_BOLD, W - 380, 56, max_size=42)
    draw_centered(d, "77 NĂM NGÀY TRUYỀN THỐNG HSSV (09/01)", W / 2, H - 162, f_b1, rgba(NAVY))
    f_b2 = fit_font(d, "TRƯỜNG ĐẠI HỌC CÔNG NGHỆ – ĐHQGHN  //  #ONEUET", FONT_BOLD, W - 420, 36, max_size=27)
    draw_centered(d, "TRƯỜNG ĐẠI HỌC CÔNG NGHỆ – ĐHQGHN  //  #ONEUET", W / 2, H - 112, f_b2, rgba(COBALT))

    p = os.path.join(ASSETS_DIR, "v4_photobooth_back.png")
    img.convert("RGB").save(p)
    return p, (W, H)


# ---------------------------------------------------------------------------
# 9. v4_robot_runway.png (1600 x 720, RGB)
# ---------------------------------------------------------------------------
def build_v4_robot_runway():
    W, H = 1600, 720
    img = Image.new("RGBA", (W, H), rgba(ALABASTER))
    d = ImageDraw.Draw(img)

    draw_blueprint_grid(d, 24, 108, W - 24, H - 96, step=64, color=rgba(ICE_TINT), width=2)
    d.rectangle([0, 0, W - 1, H - 1], outline=rgba(COBALT), width=12)

    # Top Cobalt header bar
    d.rectangle([12, 12, W - 12, 108], fill=rgba(COBALT))
    d.rectangle([12, 104, W - 12, 114], fill=rgba(CYAN))
    f_top = fit_font(d, "TRẠM 5 • KHU TRÌNH DIỄN ROBOT NHỆN 4 CHÂN • ONE UET", FONT_BOLD, W - 100, 62, max_size=46)
    draw_centered(d, "TRẠM 5 • KHU TRÌNH DIỄN ROBOT NHỆN 4 CHÂN • ONE UET", W / 2, 58, f_top, rgba(WHITE))

    # Runway side calibration bars
    for y in range(148, H - 124, 28):
        tl = 36 if (y - 148) % 112 == 0 else 18
        col = rgba(COBALT) if tl == 36 else rgba(SILVER_DARK)
        d.line([(26, y), (26 + tl, y)], fill=col, width=4)
        d.line([(W - 26 - tl, y), (W - 26, y)], fill=col, width=4)

    # Central kinetic target reticle
    cx, cy = W / 2, H / 2 + 8
    d.ellipse([cx - 210, cy - 210, cx + 210, cy + 210], fill=rgba(WHITE), outline=rgba(COBALT), width=8)
    d.ellipse([cx - 178, cy - 178, cx + 178, cy + 178], outline=rgba(CYAN), width=5)
    d.line([(cx - 380, cy), (cx - 224, cy)], fill=rgba(COBALT), width=5)
    d.line([(cx + 224, cy), (cx + 380, cy)], fill=rgba(COBALT), width=5)
    f_m1 = fit_font(d, "QUADRUPED", FONT_BOLD, 280, 56, max_size=46)
    draw_centered(d, "QUADRUPED", cx, cy - 24, f_m1, rgba(NAVY))
    f_m2 = fit_font(d, "KINETIC RUNWAY // 05", FONT_MONO_BOLD, 280, 34, max_size=24)
    draw_centered(d, "KINETIC RUNWAY // 05", cx, cy + 28, f_m2, rgba(COBALT))

    # Flanking minimalist callouts
    draw_centered(d, "HỘ CHIẾU 5 SAO", 248, cy - 22, fit_font(d, "HỘ CHIẾU 5 SAO", FONT_BOLD, 260, 42, max_size=32), rgba(NAVY))
    draw_centered(d, "ĐẠO ĐỨC TỐT & LAN TỎA", 248, cy + 26, fit_font(d, "ĐẠO ĐỨC TỐT & LAN TỎA", FONT_SEMIBOLD, 270, 30, max_size=22), rgba(COBALT))

    draw_centered(d, "VNU-UET 2027", W - 248, cy - 22, fit_font(d, "VNU-UET 2027", FONT_BOLD, 260, 42, max_size=32), rgba(NAVY))
    draw_centered(d, "AERO-ARC PAVILION", W - 248, cy + 26, fit_font(d, "AERO-ARC PAVILION", FONT_MONO_BOLD, 260, 30, max_size=22), rgba(COBALT))

    # Bottom Navy strip
    d.rectangle([12, H - 88, W - 12, H - 12], fill=rgba(NAVY))
    f_bot = fit_font(d, "UET S-TECH STATION  •  ONE UET – INNOVATIVE THINKING FOR THE FUTURE", FONT_BOLD, W - 110, 46, max_size=34)
    draw_centered(d, "UET S-TECH STATION  •  ONE UET – INNOVATIVE THINKING FOR THE FUTURE", W / 2, H - 50, f_bot, rgba(ICE_TINT))

    p = os.path.join(ASSETS_DIR, "v4_robot_runway.png")
    img.convert("RGB").save(p)
    return p, (W, H)


# ---------------------------------------------------------------------------
# 10. v4_visa_wheel.png (800 x 800, RGBA — transparent outside circle)
# ---------------------------------------------------------------------------
def build_v4_visa_wheel():
    S = 1600
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    cx, cy = S // 2, S // 2
    r_out, r_rim, r_hub = 768, 720, 198

    d.ellipse([cx - r_out, cy - r_out, cx + r_out, cy + r_out], fill=rgba(NAVY))
    d.ellipse([cx - r_rim - 14, cy - r_rim - 14, cx + r_rim + 14, cy + r_rim + 14], fill=rgba(CYAN))
    d.ellipse([cx - r_rim, cy - r_rim, cx + r_rim, cy + r_rim], fill=rgba(WHITE))

    slices = [
        ("ANH", COBALT, WHITE),
        ("NHẬT", WHITE, NAVY),
        ("HÀN", ICE_TINT, COBALT),
        ("TRUNG", NAVY, WHITE),
        ("PHÁP", COBALT, WHITE),
        ("ĐỨC", WHITE, NAVY),
        ("TÂY BAN NHA", ICE_TINT, NAVY),
        ("NGA", NAVY, CYAN_SOFT),
    ]
    for i, (label, bg, fg) in enumerate(slices):
        a0 = -90 + i * 45
        a1 = a0 + 45
        d.pieslice([cx - r_rim, cy - r_rim, cx + r_rim, cy + r_rim], a0, a1, fill=rgba(bg), outline=rgba(CYAN), width=9)

        mid_deg = (a0 + a1) / 2.0
        mid_rad = math.radians(mid_deg)
        dist = 472 if len(label) <= 6 else 488
        lx, ly = cx + dist * math.cos(mid_rad), cy + dist * math.sin(mid_rad)

        tw, th = 420, 120
        l_im = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
        ld = ImageDraw.Draw(l_im)
        f_sz = 58 if len(label) <= 5 else (44 if len(label) <= 8 else 38)
        fl = fit_font(ld, label, FONT_BOLD, tw - 24, th - 20, max_size=f_sz)
        draw_centered(ld, label, tw / 2, th / 2, fl, rgba(fg))

        rot_deg = -mid_deg + (180 if 90 < (mid_deg % 360) < 270 else 0)
        rot = l_im.rotate(rot_deg, resample=Image.Resampling.BICUBIC, expand=True)
        img.alpha_composite(rot, (int(lx - rot.width / 2), int(ly - rot.height / 2)))

        a0_rad = math.radians(a0)
        px, py = cx + (r_rim + 22) * math.cos(a0_rad), cy + (r_rim + 22) * math.sin(a0_rad)
        d.ellipse([px - 16, py - 16, px + 16, py + 16], fill=rgba(WHITE), outline=rgba(NAVY), width=5)

    d = ImageDraw.Draw(img)
    d.ellipse([cx - r_hub - 14, cy - r_hub - 14, cx + r_hub + 14, cy + r_hub + 14], fill=rgba(NAVY))
    d.ellipse([cx - r_hub, cy - r_hub, cx + r_hub, cy + r_hub], fill=rgba(WHITE), outline=rgba(CYAN), width=12)
    draw_centered(d, "UET", cx, cy - 26, fit_font(d, "UET", FONT_BOLD, 250, 140, max_size=120), rgba(COBALT))
    draw_centered(d, "VISA 8NN", cx, cy + 74, fit_font(d, "VISA 8NN", FONT_MONO_BOLD, 240, 56, max_size=46), rgba(NAVY))

    final = img.resize((800, 800), Image.Resampling.LANCZOS)
    p = os.path.join(ASSETS_DIR, "v4_visa_wheel.png")
    final.save(p)
    return p, (800, 800)


# ---------------------------------------------------------------------------
# 11. v4_lang_code_board.png (640 x 860, RGB)
# ---------------------------------------------------------------------------
def build_v4_lang_code_board():
    W, H = 640, 860
    img = Image.new("RGBA", (W, H), rgba(WHITE))
    d = ImageDraw.Draw(img)

    draw_chamfer(d, [12, 12, W - 12, H - 12], 24, fill=rgba(ALABASTER), outline=rgba(COBALT), width=10)
    draw_chamfer(d, [24, 24, W - 24, H - 24], 18, fill=None, outline=rgba(CYAN), width=3)

    draw_chamfer(d, [32, 32, W - 32, 166], 16, fill=rgba(COBALT), outline=rgba(NAVY), width=5)
    draw_centered(d, "NGÔN NGỮ THẾ GIỚI", W / 2, 68, fit_font(d, "NGÔN NGỮ THẾ GIỚI", FONT_BOLD, W - 100, 46, max_size=38), rgba(WHITE))
    draw_centered(d, "× NGÔN NGỮ LẬP TRÌNH", W / 2, 112, fit_font(d, "× NGÔN NGỮ LẬP TRÌNH", FONT_BOLD, W - 100, 42, max_size=33), rgba(CYAN_SOFT))
    draw_centered(d, "TRẠM 3 • HỘI NHẬP TỐT • 0% ĐIỆN", W / 2, 146, fit_font(d, "TRẠM 3 • HỘI NHẬP TỐT • 0% ĐIỆN", FONT_MONO_BOLD, W - 110, 24, max_size=19), rgba(ICE_TINT))

    pairs = [
        ("\"Never give up\"", "while(!success) { tryAgain(); }"),
        ("\"Hello 09/01!\"", "print(\"ONE UET 2027\")"),
        ("\"Think Future\"", "if(uet) return innovate();"),
    ]
    y_c = 184
    for quote, code in pairs:
        draw_chamfer(d, [38, y_c, W - 38, y_c + 98], 14, fill=rgba(NAVY), outline=rgba(CYAN), width=4)
        draw_centered(d, quote, W / 2, y_c + 28, fit_font(d, quote, FONT_BOLD, W - 110, 34, max_size=29), rgba(WHITE))
        draw_centered(d, code, W / 2, y_c + 70, fit_font(d, code, FONT_MONO_BOLD, W - 100, 32, max_size=25), rgba(CYAN_SOFT))
        y_c += 112

    draw_centered(d, "8 LỜI CHÀO NGÀY TRUYỀN THỐNG 09/01", W / 2, 544, fit_font(d, "8 LỜI CHÀO NGÀY TRUYỀN THỐNG 09/01", FONT_BOLD, W - 96, 32, max_size=24), rgba(NAVY))

    greetings = [
        ("ANH", "Hello!", COBALT), ("NHẬT", "Konnichiwa!", NAVY),
        ("HÀN", "Annyeong!", COBALT), ("TRUNG", "Ni Hao!", NAVY),
        ("PHÁP", "Bonjour!", COBALT), ("ĐỨC", "Hallo!", NAVY),
        ("TBN", "¡Hola!", COBALT), ("NGA", "Privet!", NAVY),
    ]
    for idx, (lang, hi, col) in enumerate(greetings):
        r, c = divmod(idx, 2)
        x0 = 38 if c == 0 else 330
        y0 = 570 + r * 52
        draw_chamfer(d, [x0, y0, x0 + 272, y0 + 44], 10, fill=rgba(WHITE), outline=rgba(col), width=3)
        d.rectangle([x0 + 4, y0 + 4, x0 + 96, y0 + 40], fill=rgba(col))
        draw_centered(d, lang, x0 + 50, y0 + 22, fit_font(d, lang, FONT_BOLD, 84, 28, max_size=22), rgba(WHITE))
        draw_centered(d, hi, x0 + 184, y0 + 22, fit_font(d, hi, FONT_BOLD, 162, 30, max_size=24), rgba(NAVY))

    d.rectangle([32, H - 62, W - 32, H - 28], fill=rgba(NAVY))
    draw_centered(d, "UET S-TECH STATION • 45 THẺ PHIÊN ÂM", W / 2, H - 45, fit_font(d, "UET S-TECH STATION • 45 THẺ PHIÊN ÂM", FONT_MONO_BOLD, W - 96, 26, max_size=20), rgba(CYAN_SOFT))

    p = os.path.join(ASSETS_DIR, "v4_lang_code_board.png")
    img.convert("RGB").save(p)
    return p, (W, H)


# ---------------------------------------------------------------------------
# 12 & 13. v4_embedded_uet30.png (900x700) & v4_pcb_board_uet.png (900x900)
# ---------------------------------------------------------------------------
def build_v4_embedded_uet30():
    W, H = 900, 700
    img = Image.new("RGBA", (W, H), rgba(COBALT))
    d = ImageDraw.Draw(img)

    d.rectangle([0, 0, W - 1, H - 1], outline=rgba(NAVY), width=14)
    draw_chamfer(d, [46, 46, W - 46, H - 46], 20, fill=rgba(ICE_FROST), outline=rgba(NAVY), width=8)

    # Recessed LCD display (battery + bolt + bold "30")
    lx0, ly0, lx1, ly1 = 230, 88, 792, 324
    d.rectangle([lx0, ly0, lx1, ly1], fill=rgba(COBALT), outline=rgba(NAVY), width=8)
    d.rectangle([lx0 + 26, ly0 + 26, lx1 - 26, ly1 - 26], fill=rgba(WHITE), outline=rgba(NAVY), width=4)

    bx0, by0, bx1, by1 = lx0 + 58, ly0 + 62, lx0 + 228, ly1 - 62
    d.rectangle([bx0, by0, bx1, by1], fill=rgba(CYAN), outline=rgba(NAVY), width=7)
    d.rectangle([bx1, by0 + 28, bx1 + 18, by1 - 28], fill=rgba(NAVY))
    bcx, bcy = (bx0 + bx1) / 2, (by0 + by1) / 2
    d.polygon([
        (bcx + 12, bcy - 36), (bcx - 24, bcy + 4), (bcx - 2, bcy + 4),
        (bcx - 14, bcy + 36), (bcx + 24, bcy - 4), (bcx + 2, bcy - 4),
    ], fill=rgba(NAVY))

    draw_centered(d, "30", lx0 + 398, (ly0 + ly1) / 2 - 4, fit_font(d, "30", FONT_BOLD, 240, 172, max_size=168), rgba(NAVY))

    for bx, by, col, sym in [(134, 152, COBALT, "up"), (134, 290, CYAN, "down"), (134, 428, WHITE, "bar")]:
        d.ellipse([bx - 46, by - 46, bx + 46, by + 46], fill=rgba(col), outline=rgba(NAVY), width=6)
        d.ellipse([bx - 34, by - 34, bx + 34, by + 34], outline=rgba(WHITE if col != WHITE else CYAN), width=3)
        if sym == "up":
            d.polygon([(bx + 62, by - 12), (bx + 76, by + 10), (bx + 48, by + 10)], fill=rgba(NAVY))
        elif sym == "down":
            d.polygon([(bx + 62, by + 12), (bx + 76, by - 10), (bx + 48, by - 10)], fill=rgba(NAVY))
        else:
            d.rectangle([bx + 54, by - 14, bx + 68, by + 14], fill=rgba(CYAN))

    for kx, ky, col, deg in [(294, 488, NAVY, -35), (456, 488, CYAN, 25), (618, 488, COBALT, -15)]:
        d.ellipse([kx - 48, ky - 48, kx + 48, ky + 48], fill=rgba(col), outline=rgba(NAVY), width=6)
        ang = math.radians(-90 + deg)
        d.line([(kx, ky), (kx + 42 * math.cos(ang), ky + 42 * math.sin(ang))], fill=rgba(WHITE), width=7)

    draw_uet_crest_v4(d, 766, 514, 72)
    draw_chamfer(d, [76, 594, 668, 636], 10, fill=rgba(NAVY), outline=rgba(CYAN), width=3)
    draw_centered(d, "MÔ HÌNH NHÚNG • VNU-UET • ONE UET", 372, 615, fit_font(d, "MÔ HÌNH NHÚNG • VNU-UET • ONE UET", FONT_BOLD, 560, 32, max_size=26), rgba(WHITE))

    p = os.path.join(ASSETS_DIR, "v4_embedded_uet30.png")
    img.convert("RGB").save(p)
    return p, (W, H)


def build_v4_pcb_board_uet():
    W, H = 900, 900
    PCB_GREEN = (14, 76, 46)
    COPPER = (182, 148, 92)
    COPPER_DARK = (134, 106, 62)
    YELLOW_CAP = (242, 222, 48)

    img = Image.new("RGBA", (W, H), rgba(ALABASTER))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W - 1, H - 1], outline=rgba(COBALT), width=10)
    d.rectangle([38, 38, W - 38, H - 38], fill=rgba(PCB_GREEN), outline=rgba(NAVY), width=6)

    traces = [
        [(130, 126), (340, 126), (368, 222)],
        [(130, 126), (130, 360), (210, 440), (350, 440)],
        [(190, 290), (250, 290), (250, 355), (350, 395)],
        [(450, 240), (450, 350)], [(412, 240), (412, 350)], [(488, 240), (488, 350)],
        [(526, 222), (576, 126), (766, 126)],
        [(626, 210), (722, 210), (722, 390)], [(664, 210), (664, 390)],
        [(560, 420), (684, 420), (754, 490), (754, 760)],
        [(560, 480), (642, 480), (642, 620), (528, 720)],
        [(560, 520), (602, 520), (602, 650)],
        [(412, 560), (412, 684)], [(450, 560), (450, 684)], [(488, 560), (488, 684)],
        [(340, 520), (274, 520), (274, 756)],
        [(340, 560), (314, 560), (314, 756), (402, 756)],
        [(180, 668), (180, 756), (274, 756)],
    ]
    for pts in traces:
        d.line(pts, fill=rgba(COPPER), width=14, joint="curve")
        for px, py in (pts[0], pts[-1]):
            d.ellipse([px - 22, py - 22, px + 22, py + 22], fill=rgba(COPPER), outline=rgba(COPPER_DARK), width=4)
            d.ellipse([px - 8, py - 8, px + 8, py + 8], fill=rgba(PCB_GREEN))

    for icx, icy in [(450, 192), (450, 738)]:
        for i in (-28, 0, 28):
            d.rectangle([icx + i - 8, icy - 64, icx + i + 8, icy + 64], fill=rgba(COPPER))
            d.rectangle([icx - 64, icy + i - 8, icx + 64, icy + i + 8], fill=rgba(COPPER))
        d.rectangle([icx - 46, icy - 46, icx + 46, icy + 46], fill=rgba(NAVY), outline=rgba(SILVER_DARK), width=4)

    d.rectangle([108, 430, 212, 534], fill=rgba(NAVY), outline=rgba(SILVER_DARK), width=5)
    draw_chamfer(d, [118, 634, 214, 774], 14, fill=rgba(YELLOW_CAP), outline=rgba(NAVY), width=5)

    def draw_resistor(rx, ry, bands):
        d.rectangle([rx - 18, ry - 66, rx + 18, ry + 66], fill=rgba(WHITE), outline=rgba(NAVY), width=4)
        for bi, bcol in enumerate(bands):
            by = ry - 44 + bi * 26
            d.rectangle([rx - 16, by, rx + 16, by + 12], fill=rgba(bcol))

    draw_resistor(664, 294, [(240, 200, 30), COBALT, NAVY, COBALT])
    draw_resistor(722, 294, [(240, 200, 30), (220, 42, 34), (36, 156, 62), (220, 42, 34)])
    draw_resistor(274, 646, [(240, 200, 30), (36, 156, 62), NAVY, COBALT])

    cx, cy = 450, 456
    for i in (-66, -22, 22, 66):
        d.rectangle([cx + i - 10, cy - 134, cx + i + 10, cy + 134], fill=rgba(COPPER), outline=rgba(COPPER_DARK), width=2)
        d.rectangle([cx - 134, cy + i - 10, cx + 134, cy + i + 10], fill=rgba(COPPER), outline=rgba(COPPER_DARK), width=2)
    draw_chamfer(d, [cx - 108, cy - 108, cx + 108, cy + 108], 16, fill=rgba(NAVY), outline=rgba(CYAN), width=6)
    draw_chamfer(d, [cx - 94, cy - 94, cx + 94, cy + 94], 10, fill=rgba(WHITE), outline=rgba(COBALT), width=5)

    draw_centered(d, "ONE UET", cx, cy - 42, fit_font(d, "ONE UET", FONT_BOLD, 166, 48, max_size=40), rgba(COBALT))
    d.line([(cx - 72, cy - 10), (cx + 72, cy - 10)], fill=rgba(CYAN), width=4)
    draw_centered(d, "MẠCH ĐIỆN", cx, cy + 20, fit_font(d, "MẠCH ĐIỆN", FONT_BOLD, 166, 42, max_size=32), rgba(NAVY))
    draw_centered(d, "VNU-UET • 2027", cx, cy + 62, fit_font(d, "VNU-UET • 2027", FONT_MONO_BOLD, 164, 28, max_size=20), rgba(COBALT))

    p = os.path.join(ASSETS_DIR, "v4_pcb_board_uet.png")
    img.convert("RGB").save(p)
    return p, (W, H)


# ---------------------------------------------------------------------------
# 14–19. BRAND-NEW UET MERCH CAPSULE TEXTURES (6 FILES)
# ---------------------------------------------------------------------------
def build_v4_merch_tote():
    """1024x1024 RGB Canvas Tote Bag front print (nb_v4_merch_art.png + Swiss Cobalt typography)."""
    W, H = 1024, 1024
    # Subtle pure architectural canvas off-white
    img = Image.new("RGBA", (W, H), rgba((250, 252, 255)))
    d = ImageDraw.Draw(img)

    # Subtle woven canvas micro-lines
    for y in range(0, H, 8):
        d.line([(0, y), (W, y)], fill=rgba(ICE_TINT, 48), width=1)

    art_path = os.path.join(ASSETS_DIR, "nb_v4_merch_art.png")
    art = Image.open(art_path).convert("RGB")
    art_sz = 620
    art_rs = ImageOps.contain(art, (art_sz, art_sz), method=Image.Resampling.LANCZOS)
    # Seamless multiply blend onto woven white canvas so zero square box edge shows!
    art_layer = Image.new("RGB", (W, H), (255, 255, 255))
    art_layer.paste(art_rs, ((W - art_rs.width) // 2, 68))
    img = ImageChops.multiply(img.convert("RGB"), art_layer).convert("RGBA")

    d = ImageDraw.Draw(img)
    # Fine Swiss technical divider & crosshairs
    d.line([(160, 724), (W - 160, 724)], fill=rgba(COBALT), width=3)
    draw_crosshair(d, 136, 724, 10, rgba(CYAN), 3)
    draw_crosshair(d, W - 136, 724, 10, rgba(CYAN), 3)

    draw_centered(d, "ONE UET", W / 2, 796, fit_font(d, "ONE UET", FONT_BOLD, 680, 96, max_size=88), rgba(COBALT))
    draw_centered(d, "INNOVATIVE THINKING FOR THE FUTURE", W / 2, 874, fit_font(d, "INNOVATIVE THINKING FOR THE FUTURE", FONT_BOLD, 760, 40, max_size=32), rgba(NAVY))
    draw_centered(d, "VNU-UET  //  S-TECH STATION 2027", W / 2, 932, fit_font(d, "VNU-UET  //  S-TECH STATION 2027", FONT_MONO_BOLD, 680, 32, max_size=24), rgba(SILVER_DARK))

    p = os.path.join(ASSETS_DIR, "v4_merch_tote.png")
    img.convert("RGB").save(p)
    return p, (W, H)


def build_v4_merch_tumbler():
    """1200x600 RGB Cylindrical wrap for Matte Cobalt Tech Tumbler."""
    W, H = 1200, 600
    img = Image.new("RGBA", (W, H), rgba(COBALT))
    d = ImageDraw.Draw(img)

    # Subtle translucent technical grid & Aero-Arc waves behind typography
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    draw_blueprint_grid(od, 0, 140, W, 460, step=48, color=rgba(CYAN, 58), width=1)
    draw_aero_waves(od, 40, 160, W - 40, 440, count=3, color=rgba(CYAN_SOFT, 78), width=3)
    img = Image.alpha_composite(img, ov)
    d = ImageDraw.Draw(img)
    d.line([(0, 140), (W, 140)], fill=rgba(CYAN), width=4)
    d.line([(0, 460), (W, 460)], fill=rgba(CYAN), width=4)

    # Crisp centered typography (front face of tumbler)
    draw_centered(d, "ONE UET", W / 2, 246, fit_font(d, "ONE UET", FONT_BOLD, 600, 96, max_size=84), rgba(WHITE))
    d.line([(W / 2 - 220, 312), (W / 2 + 220, 312)], fill=rgba(CYAN), width=4)
    draw_centered(d, "VNU-UET // S-TECH STATION 2027", W / 2, 366, fit_font(d, "VNU-UET // S-TECH STATION 2027", FONT_MONO_BOLD, 760, 44, max_size=34), rgba(ICE_TINT))

    # Minimal ruler ticks near bottom
    for x in range(80, W - 60, 20):
        th = 18 if x % 100 == 0 else 9
        d.line([(x, H - 56), (x, H - 56 - th)], fill=rgba(ICE_TINT), width=2)

    p = os.path.join(ASSETS_DIR, "v4_merch_tumbler.png")
    img.convert("RGB").save(p)
    return p, (W, H)


def build_v4_merch_cap_patch():
    """512x512 RGBA Minimalist Rounded-Rect Cobalt Cap Patch."""
    S = 1024
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    draw_rounded(d, [72, 240, S - 72, S - 240], 72, fill=rgba(COBALT), outline=rgba(WHITE), width=22)
    draw_rounded(d, [104, 272, S - 104, S - 272], 52, fill=rgba(NAVY), outline=rgba(CYAN), width=8)
    draw_aero_waves(d, 150, 310, S - 150, 430, count=2, color=rgba(CYAN), width=8)
    draw_centered(d, "ONE UET", S / 2, 536, fit_font(d, "ONE UET", FONT_BOLD, 660, 172, max_size=148), rgba(WHITE))
    draw_centered(d, "AERO-ARC • 2027", S / 2, 668, fit_font(d, "AERO-ARC • 2027", FONT_MONO_BOLD, 540, 56, max_size=46), rgba(CYAN_SOFT))

    final = img.resize((512, 512), Image.Resampling.LANCZOS)
    p = os.path.join(ASSETS_DIR, "v4_merch_cap_patch.png")
    final.save(p)
    return p, (512, 512)


def build_v4_merch_boarding_pass():
    """700x1100 RGBA 5-Star Boarding Pass Acrylic Card (HỘ CHIẾU 5 SAO • ONE UET)."""
    W, H = 700, 1100
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    # Frosted acrylic rounded card silhouette
    draw_rounded(d, [16, 16, W - 16, H - 16], 42, fill=rgba(ALABASTER, 246), outline=rgba(COBALT), width=10)
    # Lanyard punch slot at top center
    draw_rounded(d, [W / 2 - 58, 42, W / 2 + 58, 66], 12, fill=(0, 0, 0, 0), outline=rgba(COBALT), width=5)

    # Top Cobalt header band
    draw_rounded(d, [42, 92, W - 42, 276], 24, fill=rgba(COBALT), outline=rgba(NAVY), width=5)
    draw_centered(d, "HỘ CHIẾU 5 SAO", W / 2, 152, fit_font(d, "HỘ CHIẾU 5 SAO", FONT_BOLD, W - 140, 74, max_size=60), rgba(WHITE))
    draw_centered(d, "ONE UET • S-TECH STATION", W / 2, 222, fit_font(d, "ONE UET • S-TECH STATION", FONT_MONO_BOLD, W - 140, 40, max_size=30), rgba(CYAN_SOFT))

    # Boarding metadata row
    draw_chamfer(d, [46, 302, W - 46, 386], 16, fill=rgba(WHITE), outline=rgba(SILVER), width=4)
    draw_centered(d, "VNU-UET  →  09/01/2027  •  77 NĂM HSSV", W / 2, 344, fit_font(d, "VNU-UET  →  09/01/2027  •  77 NĂM HSSV", FONT_BOLD, W - 130, 38, max_size=27), rgba(NAVY))

    # 5 Circular SV5T Stamp Slots (2 rows: 3 top + 2 bottom)
    draw_centered(d, "5 TRẠM SINH VIÊN 5 TỐT (≥ 2/5 DẤU ĐỔI QUÀ)", W / 2, 434, fit_font(d, "5 TRẠM SINH VIÊN 5 TỐT (≥ 2/5 DẤU ĐỔI QUÀ)", FONT_BOLD, W - 110, 32, max_size=24), rgba(COBALT))

    slots = [
        (162, 548, "01", "HỌC TẬP"),
        (350, 548, "02", "THỂ LỰC"),
        (538, 548, "03", "HỘI NHẬP"),
        (256, 738, "04", "TÌNH NGUYỆN"),
        (444, 738, "05", "ĐẠO ĐỨC"),
    ]
    for sx, sy, num, lbl in slots:
        d.ellipse([sx - 66, sy - 66, sx + 66, sy + 66], fill=rgba(WHITE), outline=rgba(COBALT), width=5)
        d.ellipse([sx - 54, sy - 54, sx + 54, sy + 54], outline=rgba(CYAN), width=3)
        draw_star(d, sx, sy - 10, 24, 10, fill=rgba(SV5T_GOLD), outline=rgba(NAVY), width=2)
        draw_centered(d, num, sx, sy + 30, fit_font(d, num, FONT_MONO_BOLD, 60, 24, max_size=20), rgba(NAVY))
        draw_centered(d, lbl, sx, sy + 84, fit_font(d, lbl, FONT_BOLD, 150, 26, max_size=20), rgba(NAVY))

    # Perforated tear-line + decorative precision barcode
    for dx in range(56, W - 56, 22):
        d.line([(dx, 878), (dx + 12, 878)], fill=rgba(SILVER_DARK), width=4)

    bx = 94
    bar_widths = [6, 3, 9, 4, 3, 8, 5, 3, 7, 4, 10, 3, 6, 4, 8, 3, 5, 9, 4, 6, 3, 8, 4, 7, 3, 6, 9, 4, 5, 3, 8, 6]
    for bw in bar_widths:
        if bx + bw < W - 94:
            d.rectangle([bx, 906, bx + bw, 996], fill=rgba(NAVY))
            bx += bw + 7

    draw_centered(d, "TRƯỜNG ĐẠI HỌC CÔNG NGHỆ – ĐHQGHN", W / 2, 1036, fit_font(d, "TRƯỜNG ĐẠI HỌC CÔNG NGHỆ – ĐHQGHN", FONT_BOLD, W - 120, 36, max_size=26), rgba(COBALT))

    p = os.path.join(ASSETS_DIR, "v4_merch_boarding_pass.png")
    img.save(p)
    return p, (W, H)


def build_v4_merch_pins_card():
    """900x600 RGB Luxury Matte White Display Backing Card for 3D Metal Pin/Keychain Trio."""
    W, H = 900, 600
    img = Image.new("RGBA", (W, H), rgba(WHITE))
    d = ImageDraw.Draw(img)

    draw_chamfer(d, [18, 18, W - 18, H - 18], 24, fill=rgba(ALABASTER), outline=rgba(COBALT), width=8)
    draw_chamfer(d, [32, 32, W - 32, H - 32], 16, fill=None, outline=rgba(CYAN), width=3)

    draw_centered(d, "ONE UET CAPSULE 2027", W / 2, 86, fit_font(d, "ONE UET CAPSULE 2027", FONT_BOLD, W - 140, 56, max_size=44), rgba(COBALT))
    draw_centered(d, "ARCHITECTURAL ENAMEL PIN & KEYCHAIN TRIO", W / 2, 134, fit_font(d, "ARCHITECTURAL ENAMEL PIN & KEYCHAIN TRIO", FONT_MONO_BOLD, W - 140, 28, max_size=22), rgba(NAVY))
    d.line([(120, 166), (W - 120, 166)], fill=rgba(CYAN), width=3)

    # 3 subtle circular mounting target guides for 3D modeled pins
    guides = [(210, 336, "01 • AERO-ARC"), (450, 336, "02 • SILICON CORE"), (690, 336, "03 • 77 NĂM HSSV")]
    for gx, gy, lbl in guides:
        d.ellipse([gx - 88, gy - 88, gx + 88, gy + 88], fill=rgba(WHITE), outline=rgba(ICE_TINT), width=5)
        draw_crosshair(d, gx, gy, 14, rgba(SILVER_DARK), 2)
        draw_centered(d, lbl, gx, 466, fit_font(d, lbl, FONT_MONO_BOLD, 210, 28, max_size=20), rgba(NAVY))

    draw_centered(d, "TRƯỜNG ĐẠI HỌC CÔNG NGHỆ – ĐHQGHN  •  VNU-UET", W / 2, 534, fit_font(d, "TRƯỜNG ĐẠI HỌC CÔNG NGHỆ – ĐHQGHN  •  VNU-UET", FONT_BOLD, W - 140, 34, max_size=24), rgba(COBALT))

    p = os.path.join(ASSETS_DIR, "v4_merch_pins_card.png")
    img.convert("RGB").save(p)
    return p, (W, H)


def build_v4_merch_stickers():
    """1024x1024 RGBA 6 Die-Cut Architectural Vinyl Stickers on transparent sheet (3x2 grid)."""
    S = 1024
    sheet = Image.new("RGBA", (S, S), (0, 0, 0, 0))

    specs = [
        ("#ONEUET", COBALT, WHITE, CYAN, "chamfer"),
        ("#STECHSTATION", NAVY, CYAN_SOFT, WHITE, "pill"),
        ("UET 2027", WHITE, COBALT, COBALT, "hex"),
        ("SV5T", NAVY, WHITE, CYAN, "star"),
        ("RUN FUTURE()", COBALT, WHITE, CYAN, "chamfer"),
        ("HÒA LẠC", WHITE, NAVY, COBALT, "pill"),
    ]

    cols = [180, 512, 844]
    rows = [286, 738]

    for idx, (txt, bg, fg, accent, shape) in enumerate(specs):
        r, c = divmod(idx, 3)
        # Render individual sticker at high-res onto 360x360 patch
        pw, ph = 340, 340
        raw = Image.new("RGBA", (pw, ph), (0, 0, 0, 0))
        rd = ImageDraw.Draw(raw)

        if shape == "chamfer":
            draw_chamfer(rd, [28, 92, pw - 28, ph - 92], 28, fill=rgba(bg), outline=rgba(accent), width=8)
            f = fit_font(rd, txt, FONT_MONO_BOLD if "RUN" in txt else FONT_BOLD, pw - 96, 84, max_size=48)
            draw_centered(rd, txt, pw / 2, ph / 2, f, rgba(fg))
        elif shape == "pill":
            draw_rounded(rd, [24, 96, pw - 24, ph - 96], 62, fill=rgba(bg), outline=rgba(accent), width=8)
            f = fit_font(rd, txt, FONT_BOLD, pw - 86, 78, max_size=42)
            draw_centered(rd, txt, pw / 2, ph / 2, f, rgba(fg))
        elif shape == "hex":
            pts = [(pw / 2 + 132 * math.cos(math.radians(30 + i * 60)), ph / 2 + 132 * math.sin(math.radians(30 + i * 60))) for i in range(6)]
            rd.polygon(pts, fill=rgba(bg))
            for i in range(6):
                rd.line([pts[i], pts[(i + 1) % 6]], fill=rgba(accent), width=9)
            draw_centered(rd, "ONE", pw / 2, ph / 2 - 42, fit_font(rd, "ONE", FONT_MONO_BOLD, 160, 36, max_size=28), rgba(CYAN))
            draw_centered(rd, txt, pw / 2, ph / 2 + 12, fit_font(rd, txt, FONT_BOLD, 200, 62, max_size=46), rgba(fg))
        elif shape == "star":
            rd.ellipse([36, 36, pw - 36, ph - 36], fill=rgba(bg), outline=rgba(accent), width=9)
            draw_star(rd, pw / 2, ph / 2 - 36, 52, 22, fill=rgba(SV5T_GOLD), outline=rgba(WHITE), width=3)
            draw_centered(rd, txt, pw / 2, ph / 2 + 54, fit_font(rd, txt, FONT_BOLD, 180, 60, max_size=50), rgba(fg))

        cut = add_sticker_outline(raw, border_px=12, outer_px=4, border_col=WHITE, outer_col=SILVER_DARK)
        sheet.alpha_composite(cut, (cols[c] - pw // 2, rows[r] - ph // 2))

    p = os.path.join(ASSETS_DIR, "v4_merch_stickers.png")
    sheet.save(p)
    return p, (S, S)


# ---------------------------------------------------------------------------
# MAIN PIPELINE
# ---------------------------------------------------------------------------
def main():
    out = []
    out.append(build_v4_fascia_main())
    out.append(build_v4_sub_blade())
    if os.path.exists(os.path.join(ASSETS_DIR, "nb_v4_backdrop.png")):
        out.append(build_v4_backdrop_final())
    else:
        print("  [WAIT] nb_v4_backdrop.png not yet present — skipping v4_backdrop_final.png")

    out.append(build_v4_table_shroud(
        "v4_table_1_shroud.png",
        "BÀN 1 • KỸ THUẬT & CỘNG ĐỒNG ONE UET",
        ("01", "TRẠM 1 • HỌC TẬP TỐT", "Giải mã Mê cung & Không gian Bay", "Mê cung 1,2m • Micromouse • Xe dò line • UAV 1,5m", "HỌC TẬP TỐT", False),
        ("04", "TRẠM 4 • TÌNH NGUYỆN TỐT", "Cánh tay Robot Phân loại Rác & IoT", "Robot 4-DOF • 3 Thùng rác mini • Lồng IoT xanh", "TÌNH NGUYỆN TỐT", True),
        mirror=False,
    ))
    out.append(build_v4_table_shroud(
        "v4_table_2_shroud.png",
        "BÀN 2 • BỀN BỈ & HỘI NHẬP ONE UET",
        ("02", "TRẠM 2 • THỂ LỰC TỐT", "Khéo tay & Bền bỉ (30 giây)", "Steady Hand 1,5m • Đèn LED đỏ & Còi cảnh báo", "THỂ LỰC TỐT", True),
        ("03", "TRẠM 3 • HỘI NHẬP TỐT", "Hộ chiếu Đa ngôn ngữ (0% Điện)", "Vòng quay Visa 8 ngôn ngữ • 45 thẻ & Bảng Code", "HỘI NHẬP TỐT", False),
        mirror=True,
    ))

    out.append(build_v4_qr_totem())
    out.append(build_v4_gift_cube())
    out.append(build_v4_photobooth_back())
    out.append(build_v4_robot_runway())
    out.append(build_v4_visa_wheel())
    out.append(build_v4_lang_code_board())
    out.append(build_v4_embedded_uet30())
    out.append(build_v4_pcb_board_uet())

    if os.path.exists(os.path.join(ASSETS_DIR, "nb_v4_merch_art.png")):
        out.append(build_v4_merch_tote())
    else:
        print("  [WAIT] nb_v4_merch_art.png not yet present — skipping v4_merch_tote.png")

    out.append(build_v4_merch_tumbler())
    out.append(build_v4_merch_cap_patch())
    out.append(build_v4_merch_boarding_pass())
    out.append(build_v4_merch_pins_card())
    out.append(build_v4_merch_stickers())

    print("=== V4 AERO-ARC TEXTURES GENERATED ===")
    for p, sz in out:
        print(f"  {os.path.basename(p):28s} -> {sz[0]}x{sz[1]}")
    print(f"TOTAL GENERATED: {len(out)}")


if __name__ == "__main__":
    main()
