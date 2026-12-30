r"""
VNU-UET S-Creative Zone 2027 — V5 REALISTIC < 1,000,000 VND BTC TRUSS BOOTH
Official Booth: UET S-TECH STATION (ONE UET Blue & White Architectural Hiflex Edition)

Generates all 7 new V5 Hiflex production textures in D:\blender\swarm_v5_real\assets\
and copies the 9 already-verified V4 prop textures so @builder has one self-contained
assets folder for D:\blender\uet_camp_real_1m_v5.blend.
100% Signature UET Blue & White (#FFFFFF / #0047AB / #0A2458 / #38BDF8 / #CBD5E1),
100% Unified ONE UET (ZERO club names!), 100% crisp Vietnamese diacritics!
"""

import math
import os
import shutil
from PIL import Image, ImageDraw, ImageFont, ImageOps

V4_ASSETS = r"D:\blender\swarm_v4\assets"
V5_ASSETS = r"D:\blender\swarm_v5_real\assets"
os.makedirs(V5_ASSETS, exist_ok=True)

# ---------------------------------------------------------------------------
# EXACT V4/V5 SIGNATURE UET BLUE & WHITE PALETTE
# ---------------------------------------------------------------------------
WHITE = (255, 255, 255)
ALABASTER = (245, 249, 255)     # #F5F9FF
ICE_TINT = (219, 234, 254)      # #DBEAFE
COBALT = (0, 71, 171)           # #0047AB — UET Royal Cobalt Blue
COBALT_LIGHT = (24, 102, 212)
NAVY = (10, 36, 88)             # #0A2458 — Deep Blueprint Navy
CYAN = (56, 189, 248)           # #38BDF8 — Glacier Ice Cyan
CYAN_SOFT = (125, 211, 252)
SILVER = (203, 213, 225)        # #CBD5E1
SILVER_DARK = (148, 163, 184)
SV5T_GOLD = (245, 158, 11)      # #F59E0B — STRICTLY SV5T 5-star emblem only!

FONT_BOLD = r"C:\Windows\Fonts\segoeuib.ttf"
FONT_REG = r"C:\Windows\Fonts\segoeui.ttf"
FONT_SEMIBOLD = r"C:\Windows\Fonts\seguisb.ttf"
FONT_MONO_BOLD = r"C:\Windows\Fonts\consolab.ttf"
if not os.path.exists(FONT_SEMIBOLD):
    FONT_SEMIBOLD = FONT_BOLD


# ---------------------------------------------------------------------------
# DRAWING & TYPOGRAPHY HELPERS
# ---------------------------------------------------------------------------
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


def draw_centered(draw, text, cx, cy, font, fill, shadow=None, offset=(3, 4)):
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


def draw_blueprint_grid(draw, x0, y0, x1, y1, step=64, color=ICE_TINT, width=1):
    for gx in range(int(x0), int(x1) + 1, step):
        draw.line([(gx, y0), (gx, y1)], fill=color, width=width)
    for gy in range(int(y0), int(y1) + 1, step):
        draw.line([(x0, gy), (x1, gy)], fill=color, width=width)


def draw_aero_waves(draw, x0, y0, x1, y1, count=4, color=CYAN, width=3):
    w, h = x1 - x0, y1 - y0
    for k in range(count):
        pts = []
        amp = h * (0.20 + k * 0.06)
        phase = k * 0.36
        for s in range(41):
            t = s / 40.0
            px = x0 + t * w
            py = y0 + h * 0.52 - math.sin(t * math.pi + phase) * amp
            pts.append((px, py))
        draw.line(pts, fill=color, width=width)


def draw_crosshair(draw, cx, cy, r=10, color=COBALT, width=3):
    draw.line([(cx - r, cy), (cx + r, cy)], fill=color, width=width)
    draw.line([(cx, cy - r), (cx, cy + r)], fill=color, width=width)


def draw_uet_crest(draw, cx, cy, r):
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=rgba(WHITE), outline=rgba(COBALT), width=max(5, int(r * 0.08)))
    r2 = r * 0.84
    draw.ellipse([cx - r2, cy - r2, cx + r2, cy + r2], fill=rgba(COBALT))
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
    draw_centered(draw, "VNU-UET", cx, cy + r * 0.46, f, rgba(WHITE), shadow=None)


def draw_sv5t_crest(draw, cx, cy, r):
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=rgba(WHITE), outline=rgba(COBALT), width=max(5, int(r * 0.08)))
    r2 = r * 0.84
    draw.ellipse([cx - r2, cy - r2, cx + r2, cy + r2], fill=rgba(NAVY))
    r3 = r * 0.72
    draw.ellipse([cx - r3, cy - r3, cx + r3, cy + r3], outline=rgba(CYAN), width=max(2, int(r * 0.032)))
    draw_star(draw, cx, cy - r * 0.14, r * 0.40, r * 0.165, fill=rgba(SV5T_GOLD), outline=rgba(WHITE), width=max(2, int(r * 0.022)))
    for i in range(5):
        ang = math.radians(-90 + i * 72)
        px = cx + r * 0.56 * math.cos(ang)
        py = cy - r * 0.14 + r * 0.56 * math.sin(ang)
        pr = max(3, int(r * 0.042))
        draw.ellipse([px - pr, py - pr, px + pr, py + pr], fill=rgba(CYAN))
    f = fit_font(draw, "SV5T • 77", FONT_BOLD, r * 1.24, r * 0.34, max_size=int(r * 0.35))
    draw_centered(draw, "SV5T • 77", cx, cy + r * 0.48, f, rgba(WHITE), shadow=None)


def draw_crisp_qr_navy(draw, x0, y0, size, seed_str="UET-STECH-STATION-V5-REAL-2027"):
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

    cx, cy = x0 + size / 2, y0 + size / 2
    br = size * 0.115
    draw_chamfer(draw, [cx - br, cy - br, cx + br, cy + br], br * 0.25, fill=rgba(WHITE), outline=rgba(COBALT), width=4)
    f = fit_font(draw, "UET", FONT_BOLD, br * 1.65, br * 1.25, max_size=46)
    draw_centered(draw, "UET", cx, cy, f, rgba(COBALT), shadow=None)


# ---------------------------------------------------------------------------
# 1. v5_fascia_main.png (3200 x 440, RGB — 5.0m x 0.68m stretched Hiflex)
#    Hero VNU-UET emblem left, ZERO SV5T badge, sweeping UET blueprint wings right,
#    prominent full ONE UET official slogan!
# ---------------------------------------------------------------------------
def build_v5_fascia_main():
    W, H = 3200, 440
    img = Image.new("RGBA", (W, H), rgba(NAVY))
    d = ImageDraw.Draw(img)

    # Rich architectural gradient: vibrant UET Royal Cobalt left-center -> Deep Blueprint Navy right flank
    for x in range(W):
        t = abs((x - 1380) / 1820.0)
        t = min(1.0, t ** 1.35)
        col = lerp_col(COBALT_LIGHT, NAVY, t)
        d.line([(x, 0), (x, H)], fill=rgba(col))

    # Sweeping Pure Architectural White left hero bay exclusively showcasing the VNU-UET emblem
    left_wing = [(0, 0), (575, 0), (455, H), (0, H)]
    d.polygon(left_wing, fill=rgba(WHITE))
    # Twin Glacier-Cyan & Ice-White aerodynamic slash lines along the wing edge
    d.polygon([(550, 0), (588, 0), (468, H), (430, H)], fill=rgba(CYAN))
    d.polygon([(598, 0), (612, 0), (492, H), (478, H)], fill=rgba(ICE_TINT, 190))

    # Elegant right-side UET architectural blueprint balance (orbital arcs + swept Aero-Arc wing waves — ZERO competing logos!)
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)

    # Right flank delicate orbital rings & crosshairs
    rcx, rcy = W - 150, H * 0.50
    for rad, col, lw in [(260, rgba(CYAN, 70), 3), (205, rgba(ICE_TINT, 55), 2), (145, rgba(CYAN, 95), 3), (82, rgba(WHITE, 55), 2)]:
        od.ellipse([rcx - rad, rcy - rad, rcx + rad, rcy + rad], outline=col, width=lw)
    # Crosshair & precision ticks on right orbital motif
    od.line([(rcx - 295, rcy), (rcx + 120, rcy)], fill=rgba(CYAN, 65), width=2)
    od.line([(rcx, rcy - 200), (rcx, rcy + 200)], fill=rgba(CYAN, 65), width=2)
    # Swept aerodynamic blueprint wing ribbons across right side + subtle echo near left wing
    draw_aero_waves(od, W - 760, 26, W - 12, H - 26, count=5, color=rgba(CYAN, 92), width=3)
    draw_aero_waves(od, 530, 36, 980, H - 36, count=3, color=rgba(CYAN, 58), width=2)
    # Crisp white-cyan diagonal accent fin at far right edge (architectural symmetry without any logo!)
    od.polygon([(W - 76, 0), (W, 0), (W, H), (W - 152, H)], fill=rgba(COBALT, 160))
    od.polygon([(W - 88, 0), (W - 68, 0), (W - 144, H), (W - 164, H)], fill=rgba(CYAN, 210))

    img = Image.alpha_composite(img, ov)
    d = ImageDraw.Draw(img)

    # Luminous top & bottom Glacier-Cyan + White architectural trim rails
    d.rectangle([0, 0, W, 12], fill=rgba(CYAN))
    d.rectangle([0, H - 12, W, H], fill=rgba(CYAN))
    d.rectangle([0, 12, W, 17], fill=rgba(WHITE))
    d.rectangle([0, H - 17, W, H - 12], fill=rgba(WHITE))

    # LARGE, prestigious Hero VNU-UET Emblem centered cleanly in the white left wing bay
    ec_x, ec_y = 248, H / 2
    # Subtle outer glacier-cyan precision ring framing the crest
    d.ellipse([ec_x - 186, ec_y - 186, ec_x + 186, ec_y + 186], outline=rgba(CYAN), width=5)
    draw_uet_crest(d, ec_x, ec_y, 172)

    # 3-Line Hero Typography Stack centered cleanly in the main blue field (x = 590 .. 2940)
    tx_center = 1765
    max_tw = 2260

    # Line 1: Official University Name (crisp eyebrow)
    t1 = "TRƯỜNG ĐẠI HỌC CÔNG NGHỆ – ĐHQGHN"
    f1 = fit_font(d, t1, FONT_BOLD, max_tw - 300, 68, max_size=54)
    draw_centered(d, t1, tx_center, 88, f1, rgba(ICE_TINT), shadow=rgba(NAVY), offset=(2, 3))

    # Precision Glacier-Cyan horizontal rule with small terminal nodes
    d.line([(tx_center - 740, 134), (tx_center + 740, 134)], fill=rgba(CYAN), width=3)
    d.ellipse([tx_center - 746, 128, tx_center - 734, 140], fill=rgba(WHITE))
    d.ellipse([tx_center + 734, 128, tx_center + 746, 140], fill=rgba(WHITE))

    # Line 2: HUGE bold Hero Official Slogan
    t2 = "ONE UET – INNOVATIVE THINKING FOR THE FUTURE"
    f2 = fit_font(d, t2, FONT_BOLD, max_tw, 124, max_size=92)
    draw_centered(d, t2, tx_center, 224, f2, rgba(WHITE), shadow=rgba(NAVY), offset=(4, 5))

    # Line 3: Sleek frosted architectural pill sub-bar
    pill_w = 1320
    draw_chamfer(d, [tx_center - pill_w / 2, 314, tx_center + pill_w / 2, 388], 20, fill=rgba(NAVY), outline=rgba(CYAN), width=4)
    t3 = "UET S-TECH STATION  •  S-CREATIVE ZONE 2027"
    f3 = fit_font(d, t3, FONT_BOLD, pill_w - 80, 48, max_size=38)
    draw_centered(d, t3, tx_center, 351, f3, rgba(CYAN_SOFT), shadow=None)

    p = os.path.join(V5_ASSETS, "v5_fascia_main.png")
    img.convert("RGB").save(p)
    return p, (W, H)


# ---------------------------------------------------------------------------
# 2. v5_backdrop_full.png (3200 x 1570, RGB — 4.85m x 2.38m Hiflex back wall)
#    V5.3 Lively Illustrated World (inspired by reference photo) harmonized 100%
#    into Signature UET Blue & White (ZERO orange, ZERO club names!)
# ---------------------------------------------------------------------------
def draw_chibi_student(draw, cx, foot_y, scale, jacket_col, hair_col, prop_kind):
    """Cute clean-line stylized UET engineering student (modern vector chibi, pure Blue-White palette)."""
    s = scale
    # Soft drop shadow on plaza
    draw.ellipse([cx - 44 * s, foot_y - 10 * s, cx + 44 * s, foot_y + 10 * s], fill=rgba(NAVY, 150))

    # Legs / trousers & white sneakers
    draw.rounded_rectangle([cx - 22 * s, foot_y - 54 * s, cx - 4 * s, foot_y - 6 * s], radius=int(5 * s), fill=rgba(NAVY), outline=rgba(WHITE), width=max(2, int(2 * s)))
    draw.rounded_rectangle([cx + 4 * s, foot_y - 54 * s, cx + 22 * s, foot_y - 6 * s], radius=int(5 * s), fill=rgba(NAVY), outline=rgba(WHITE), width=max(2, int(2 * s)))
    draw.rounded_rectangle([cx - 26 * s, foot_y - 16 * s, cx - 2 * s, foot_y], radius=int(5 * s), fill=rgba(WHITE), outline=rgba(NAVY), width=max(2, int(2 * s)))
    draw.rounded_rectangle([cx + 2 * s, foot_y - 16 * s, cx + 26 * s, foot_y], radius=int(5 * s), fill=rgba(WHITE), outline=rgba(NAVY), width=max(2, int(2 * s)))

    # Torso / UET tech jacket
    ty0 = foot_y - 118 * s
    ty1 = foot_y - 48 * s
    draw.rounded_rectangle([cx - 32 * s, ty0, cx + 32 * s, ty1], radius=int(14 * s), fill=rgba(jacket_col), outline=rgba(NAVY), width=max(3, int(3 * s)))
    # Inner shirt & cyan tech stripe
    draw.rectangle([cx - 10 * s, ty0 + 4 * s, cx + 10 * s, ty1 - 4 * s], fill=rgba(WHITE if jacket_col != WHITE else COBALT))
    draw.line([(cx - 28 * s, ty0 + 26 * s), (cx + 28 * s, ty0 + 26 * s)], fill=rgba(CYAN), width=max(3, int(3 * s)))

    # Arms
    draw.rounded_rectangle([cx - 46 * s, ty0 + 8 * s, cx - 28 * s, ty1 - 6 * s], radius=int(8 * s), fill=rgba(jacket_col), outline=rgba(NAVY), width=max(2, int(2.5 * s)))
    draw.rounded_rectangle([cx + 28 * s, ty0 + 8 * s, cx + 46 * s, ty1 - 6 * s], radius=int(8 * s), fill=rgba(jacket_col), outline=rgba(NAVY), width=max(2, int(2.5 * s)))
    # Hands
    SKIN = (252, 224, 198)
    draw.ellipse([cx - 45 * s, ty1 - 14 * s, cx - 29 * s, ty1 + 2 * s], fill=rgba(SKIN), outline=rgba(NAVY), width=max(2, int(2 * s)))
    draw.ellipse([cx + 29 * s, ty1 - 14 * s, cx + 45 * s, ty1 + 2 * s], fill=rgba(SKIN), outline=rgba(NAVY), width=max(2, int(2 * s)))

    # Head (cute chibi proportions)
    hr = 38 * s
    hcy = ty0 - 34 * s
    draw.ellipse([cx - hr, hcy - hr, cx + hr, hcy + hr], fill=rgba(SKIN), outline=rgba(NAVY), width=max(3, int(3 * s)))
    # Neat stylized hair cap
    draw.pieslice([cx - hr * 1.04, hcy - hr * 1.08, cx + hr * 1.04, hcy + hr * 0.72], 185, 355, fill=rgba(hair_col), outline=rgba(NAVY), width=max(2, int(2.5 * s)))
    # Cute bangs
    draw.polygon([(cx - 26 * s, hcy - 18 * s), (cx - 10 * s, hcy - 2 * s), (cx + 2 * s, hcy - 16 * s), (cx + 18 * s, hcy - 4 * s), (cx + 28 * s, hcy - 18 * s)], fill=rgba(hair_col))
    # Eyes + bright catchlights + warm smile
    for ex in (-13, 13):
        draw.ellipse([cx + (ex - 5) * s, hcy - 2 * s, cx + (ex + 5) * s, hcy + 10 * s], fill=rgba(NAVY))
        draw.ellipse([cx + (ex - 2) * s, hcy, cx + (ex + 2) * s, hcy + 4 * s], fill=rgba(WHITE))
    draw.arc([cx - 10 * s, hcy + 10 * s, cx + 10 * s, hcy + 24 * s], 15, 165, fill=rgba(NAVY), width=max(2, int(2.5 * s)))

    # Cute UET tech prop held on right side
    px, py = cx + 44 * s, ty0 + 38 * s
    if prop_kind == "laptop":
        draw.rounded_rectangle([px - 16 * s, py - 12 * s, px + 18 * s, py + 12 * s], radius=4, fill=rgba(CYAN), outline=rgba(NAVY), width=2)
    elif prop_kind == "chip":
        draw.rectangle([px - 12 * s, py - 12 * s, px + 12 * s, py + 12 * s], fill=rgba(COBALT), outline=rgba(CYAN), width=3)
    elif prop_kind == "bot":
        draw.rounded_rectangle([px - 14 * s, py - 12 * s, px + 14 * s, py + 12 * s], radius=6, fill=rgba(WHITE), outline=rgba(COBALT), width=3)
        draw.ellipse([px - 7 * s, py - 4 * s, px - 2 * s, py + 1 * s], fill=rgba(CYAN))
        draw.ellipse([px + 2 * s, py - 4 * s, px + 7 * s, py + 1 * s], fill=rgba(CYAN))
    elif prop_kind == "wing":
        draw.polygon([(px, py - 18 * s), (px + 18 * s, py + 12 * s), (px, py + 4 * s), (px - 18 * s, py + 12 * s)], fill=rgba(WHITE), outline=rgba(COBALT))
    elif prop_kind == "gear":
        draw.ellipse([px - 13 * s, py - 13 * s, px + 13 * s, py + 13 * s], fill=rgba(CYAN), outline=rgba(NAVY), width=3)
        draw.ellipse([px - 5 * s, py - 5 * s, px + 5 * s, py + 5 * s], fill=rgba(WHITE))
    else:
        draw.ellipse([px - 14 * s, py - 6 * s, px + 14 * s, py + 6 * s], outline=rgba(CYAN), width=3)
        draw.ellipse([px - 6 * s, py - 14 * s, px + 6 * s, py + 14 * s], outline=rgba(WHITE), width=3)
        draw.ellipse([px - 4 * s, py - 4 * s, px + 4 * s, py + 4 * s], fill=rgba(COBALT))


def build_v5_backdrop_full():
    W, H = 3200, 1570
    SKY_TOP = (196, 228, 252)
    SKY_MID = (232, 245, 255)
    MTN_FAR = (166, 206, 242)
    MTN_NEAR = (128, 178, 228)

    img = Image.new("RGBA", (W, H), rgba(WHITE))
    d = ImageDraw.Draw(img)

    # 1. Bright morning sky gradient (y = 0..950)
    horizon_y = 940
    for y in range(horizon_y):
        t = y / float(horizon_y)
        col = lerp_col(SKY_TOP, WHITE, t ** 0.85)
        d.line([(0, y), (W, y)], fill=rgba(col))

    # Crisp stylized white morning clouds
    clouds = [
        (360, 210, 170), (760, 285, 130), (1180, 190, 120),
        (2060, 200, 135), (2490, 270, 160), (2880, 195, 140),
    ]
    for cx, cy, cw in clouds:
        d.rounded_rectangle([cx - cw, cy - 26, cx + cw, cy + 28], radius=28, fill=rgba(WHITE, 235))
        d.ellipse([cx - cw * 0.65, cy - 68, cx + cw * 0.15, cy + 16], fill=rgba(WHITE, 240))
        d.ellipse([cx - cw * 0.1, cy - 54, cx + cw * 0.65, cy + 18], fill=rgba(WHITE, 235))

    # Soft sky-blue distant Hòa Lạc mountains
    mtn_far_pts = [
        (0, horizon_y), (0, 690), (280, 560), (620, 650), (980, 520), (1320, 640),
        (1600, 590), (1920, 635), (2260, 515), (2620, 645), (2940, 555), (W, 670), (W, horizon_y),
    ]
    d.polygon(mtn_far_pts, fill=rgba(MTN_FAR))
    mtn_near_pts = [
        (0, horizon_y), (0, 770), (390, 665), (760, 740), (1140, 675), (1480, 760),
        (1740, 755), (2080, 670), (2460, 740), (2830, 660), (W, 760), (W, horizon_y),
    ]
    d.polygon(mtn_near_pts, fill=rgba(MTN_NEAR))

    # 2. Stylized Modern UET Hòa Lạc Campus Buildings flanking left & right
    def draw_building(x0, y0, x1, y1, body_col, win_col, antenna=False, curved_top=False):
        if curved_top:
            d.polygon([(x0, y0 + 42), ((x0 + x1) / 2, y0), (x1, y0 + 42), (x1, y1), (x0, y1)], fill=rgba(body_col), outline=rgba(WHITE))
            d.line([(x0, y0 + 42), ((x0 + x1) / 2, y0), (x1, y0 + 42)], fill=rgba(CYAN), width=5)
        else:
            d.rectangle([x0, y0, x1, y1], fill=rgba(body_col), outline=rgba(WHITE), width=4)
            d.rectangle([x0, y0, x1, y0 + 12], fill=rgba(CYAN))
        if antenna:
            ax = (x0 + x1) / 2
            d.line([(ax, y0), (ax, y0 - 78)], fill=rgba(NAVY), width=5)
            d.ellipse([ax - 10, y0 - 92, ax + 10, y0 - 72], fill=rgba(CYAN), outline=rgba(WHITE), width=3)
            d.arc([ax - 36, y0 - 114, ax + 36, y0 - 48], 210, 330, fill=rgba(CYAN), width=3)
        # Glowing cyan/white window grid
        wx = x0 + 22
        while wx < x1 - 30:
            wy = y0 + (58 if curved_top else 30)
            while wy < y1 - 36:
                d.rectangle([wx, wy, wx + 22, wy + 26], fill=rgba(win_col))
                wy += 42
            wx += 38

    # Left campus cluster
    draw_building(40, 520, 270, horizon_y, NAVY, CYAN_SOFT, antenna=True)
    draw_building(250, 610, 510, horizon_y, COBALT, ICE_TINT, curved_top=True)
    draw_building(490, 560, 720, horizon_y, NAVY, CYAN, antenna=False)
    draw_building(700, 670, 960, horizon_y, COBALT_LIGHT, WHITE)
    draw_building(940, 740, 1140, horizon_y, NAVY, CYAN_SOFT)

    # Right campus cluster (symmetrical architectural richness)
    draw_building(W - 270, 520, W - 40, horizon_y, NAVY, CYAN_SOFT, antenna=True)
    draw_building(W - 510, 610, W - 250, horizon_y, COBALT, ICE_TINT, curved_top=True)
    draw_building(W - 720, 560, W - 490, horizon_y, NAVY, CYAN, antenna=False)
    draw_building(W - 960, 670, W - 700, horizon_y, COBALT_LIGHT, WHITE)
    draw_building(W - 1140, 740, W - 940, horizon_y, NAVY, CYAN_SOFT)

    # 3. Vibrant Royal Cobalt Perspective Cyber-Grid Plaza (y = 940..1570)
    for y in range(horizon_y, H):
        t = (y - horizon_y) / float(H - horizon_y)
        col = lerp_col(COBALT_LIGHT, NAVY, t ** 0.9)
        d.line([(0, y), (W, y)], fill=rgba(col))
    d.line([(0, horizon_y), (W, horizon_y)], fill=rgba(CYAN), width=6)

    # Perspective radial grid lines + horizontal depth bands
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    vp_x, vp_y = W / 2, horizon_y - 40
    for i in range(-14, 15):
        bx = W / 2 + i * 240
        od.line([(vp_x, horizon_y), (bx, H)], fill=rgba(CYAN, 110), width=3)
    for step in range(1, 10):
        t = (step / 10.0) ** 1.55
        gy = horizon_y + t * (H - horizon_y)
        od.line([(0, gy), (W, gy)], fill=rgba(CYAN, 105), width=3)

    # Concentric glowing Glacier-Cyan & White orbital rings on plaza
    pcx, pcy = W / 2, 1275
    for rx, ry, col, lw in [
        (1120, 255, rgba(CYAN, 165), 6),
        (860, 195, rgba(WHITE, 185), 5),
        (600, 136, rgba(CYAN, 220), 6),
        (360, 82, rgba(WHITE, 235), 5),
    ]:
        od.ellipse([pcx - rx, pcy - ry, pcx + rx, pcy + ry], outline=col, width=lw)

    # 4. Central Luminous Cyan Light-Beam housing the White & UET Cobalt Launch Rocket
    beam_pts = [(pcx - 190, pcy - 20), (pcx - 360, 175), (pcx + 360, 175), (pcx + 190, pcy - 20)]
    od.polygon(beam_pts, fill=rgba(CYAN, 58))
    beam_in = [(pcx - 115, pcy - 10), (pcx - 210, 175), (pcx + 210, 175), (pcx + 115, pcy - 10)]
    od.polygon(beam_in, fill=rgba(WHITE, 92))
    img = Image.alpha_composite(img, ov)
    d = ImageDraw.Draw(img)

    # Glowing white-cyan rocket thrust plume + launch pad ring
    d.ellipse([pcx - 165, pcy - 44, pcx + 165, pcy + 44], fill=rgba(NAVY), outline=rgba(CYAN), width=8)
    d.ellipse([pcx - 110, pcy - 26, pcx + 110, pcy + 26], fill=rgba(CYAN), outline=rgba(WHITE), width=5)
    d.polygon([(pcx - 62, 1020), (pcx + 62, 1020), (pcx + 112, 1250), (pcx, 1290), (pcx - 112, 1250)], fill=rgba(CYAN_SOFT))
    d.polygon([(pcx - 34, 1020), (pcx + 34, 1020), (pcx + 56, 1210), (pcx, 1245), (pcx - 56, 1210)], fill=rgba(WHITE))

    # Sleek White & UET Cobalt Launch Rocket (centered cleanly above launch pad, y = 395..1040)
    rx = pcx
    # Swept Cobalt side fins
    d.polygon([(rx - 86, 860), (rx - 188, 1035), (rx - 84, 985)], fill=rgba(COBALT), outline=rgba(NAVY))
    d.polygon([(rx + 86, 860), (rx + 188, 1035), (rx + 84, 985)], fill=rgba(COBALT), outline=rgba(NAVY))
    # Rocket engine nozzle
    d.polygon([(rx - 52, 990), (rx + 52, 990), (rx + 68, 1040), (rx - 68, 1040)], fill=rgba(NAVY), outline=rgba(CYAN))
    # Ceramic-white sleek fuselage body
    body_pts = [
        (rx, 390),
        (rx + 64, 495), (rx + 96, 650), (rx + 92, 920), (rx + 66, 992),
        (rx - 66, 992), (rx - 92, 920), (rx - 96, 650), (rx - 64, 495),
    ]
    d.polygon(body_pts, fill=rgba(WHITE))
    for i in range(len(body_pts)):
        d.line([body_pts[i], body_pts[(i + 1) % len(body_pts)]], fill=rgba(NAVY), width=6)
    # Royal Cobalt aerodynamic nose cone + lower cobalt trim band
    d.polygon([(rx, 390), (rx + 64, 495), (rx + 78, 555), (rx - 78, 555), (rx - 64, 495)], fill=rgba(COBALT))
    d.line([(rx - 78, 555), (rx + 78, 555)], fill=rgba(CYAN), width=8)
    d.polygon([(rx - 92, 900), (rx + 92, 900), (rx + 74, 960), (rx - 74, 960)], fill=rgba(COBALT))
    d.line([(rx - 92, 900), (rx + 92, 900)], fill=rgba(CYAN), width=6)
    # Center vertical fin
    d.polygon([(rx - 14, 875), (rx + 14, 875), (rx + 10, 1025), (rx - 10, 1025)], fill=rgba(CYAN), outline=rgba(NAVY))
    # Bright Ice-Cyan circular porthole with specular white highlight
    d.ellipse([rx - 52, 628, rx + 52, 732], fill=rgba(NAVY), outline=rgba(COBALT), width=8)
    d.ellipse([rx - 38, 642, rx + 38, 718], fill=rgba(CYAN))
    d.arc([rx - 26, 654, rx + 26, 706], 200, 315, fill=rgba(WHITE), width=7)
    # Clean UET emblem text on lower fuselage
    draw_centered(d, "UET", rx, 816, fit_font(d, "UET", FONT_BOLD, 120, 62, max_size=54), rgba(COBALT), shadow=None)

    # 5. Six Cute Stylized UET Student Characters in a Balanced Semicircle under Discipline Badges
    # (100% Unified UET Disciplines — ZERO club names!)
    crew_specs = [
        (430,  1180, 1.38, WHITE,  (24, 34, 58), "laptop", "CNTT • AI"),
        (820,  1115, 1.32, COBALT, (34, 44, 68), "chip",   "ĐIỆN TỬ • VT"),
        (1190, 1068, 1.26, WHITE,  (20, 30, 52), "bot",    "ROBOTICS"),
        (2010, 1068, 1.26, COBALT, (24, 34, 58), "wing",   "HÀNG KHÔNG"),
        (2380, 1115, 1.32, WHITE,  (34, 44, 68), "gear",   "CƠ KỸ THUẬT"),
        (2770, 1180, 1.38, COBALT, (20, 30, 52), "atom",   "VẬT LÝ • IoT"),
    ]
    for sx, sy, sc, jcol, hcol, prop, badge_txt in crew_specs:
        draw_chibi_student(d, sx, sy, sc, jcol, hcol, prop)
        # Floating crisp Navy/Cobalt discipline badge right above character head
        by_mid = sy - 252 * sc
        bw, bh = 274, 62
        draw_chamfer(d, [sx - bw / 2, by_mid - bh / 2, sx + bw / 2, by_mid + bh / 2], 14, fill=rgba(NAVY), outline=rgba(CYAN), width=5)
        f_b = fit_font(d, badge_txt, FONT_BOLD, bw - 36, 40, max_size=32)
        draw_centered(d, badge_txt, sx, by_mid, f_b, rgba(WHITE), shadow=None)

    # 6. Top Floating Motto Pill (clear of hanging sub-blade & bunting!)
    pill_w, pill_h = 2280, 96
    px0, py0 = (W - pill_w) / 2, 42
    draw_chamfer(d, [px0, py0, px0 + pill_w, py0 + pill_h], 24, fill=rgba(NAVY), outline=rgba(CYAN), width=6)
    motto = "ONE MISSION  •  ONE IDENTITY  •  ONE VISION  •  77 NĂM HSSV (09/01)"
    f_m = fit_font(d, motto, FONT_BOLD, pill_w - 110, 58, max_size=46)
    draw_centered(d, motto, W / 2, py0 + pill_h / 2, f_m, rgba(WHITE), shadow=None)

    p = os.path.join(V5_ASSETS, "v5_backdrop_full.png")
    img.convert("RGB").save(p)
    return p, (W, H)


# ---------------------------------------------------------------------------
# 2B. v5_pillar_circuit.png (512 x 2048, RGB — 0.24m x 2.40m front truss wrap)
#     Deep Navy + Royal Cobalt vertical wrap with glowing Glacier-Cyan PCB traces!
# ---------------------------------------------------------------------------
def build_v5_pillar_circuit():
    W, H = 512, 2048
    img = Image.new("RGBA", (W, H), rgba(NAVY))
    d = ImageDraw.Draw(img)

    # Smooth subtle vertical highlight gradient (Deep Navy edges -> Royal Cobalt center stripe)
    for x in range(W):
        dist = abs(x - W / 2) / (W / 2)
        col = lerp_col(COBALT, NAVY, min(1.0, dist ** 1.15))
        d.line([(x, 0), (x, H)], fill=rgba(col))

    # Crisp Pure White + glowing Glacier-Cyan vertical edge rails (matching photo structure in pure UET Blue-White!)
    d.rectangle([0, 0, 22, H], fill=rgba(WHITE))
    d.rectangle([W - 22, 0, W, H], fill=rgba(WHITE))
    d.rectangle([22, 0, 34, H], fill=rgba(CYAN))
    d.rectangle([W - 34, 0, W - 22, H], fill=rgba(CYAN))

    # Fine technical calibration ticks inside rails
    for y in range(60, H - 60, 32):
        tl = 24 if (y - 60) % 160 == 0 else 12
        col = rgba(WHITE) if tl == 24 else rgba(CYAN_SOFT)
        d.line([(42, y), (42 + tl, y)], fill=col, width=3)
        d.line([(W - 42 - tl, y), (W - 42, y)], fill=col, width=3)

    # Glowing Glacier-Cyan & White PCB circuit traces with 45-degree bends & hollow nodes
    def pcb_run(pts, col, lw=6, pr=12):
        d.line(pts, fill=col, width=lw, joint="curve")
        for px, py in (pts[0], pts[-1]):
            d.ellipse([px - pr, py - pr, px + pr, py + pr], fill=col)
            d.ellipse([px - pr + 5, py - pr + 5, px + pr - 5, py + pr - 5], fill=rgba(NAVY))

    # Continuous central dual data bus + symmetrical branching traces
    pcb_run([(236, 70), (236, 1978)], rgba(CYAN), lw=7, pr=14)
    pcb_run([(276, 70), (276, 1978)], rgba(WHITE), lw=5, pr=12)

    for seg in range(4):
        by = 220 + seg * 410
        # Left branching traces
        pcb_run([(236, by), (170, by + 56), (170, by + 160), (112, by + 218)], rgba(CYAN), lw=6, pr=12)
        pcb_run([(170, by + 100), (118, by + 100), (118, by + 150)], rgba(WHITE), lw=4, pr=9)
        # Right branching traces
        pcb_run([(276, by + 30), (342, by + 86), (342, by + 190), (400, by + 248)], rgba(CYAN), lw=6, pr=12)
        pcb_run([(342, by + 130), (394, by + 130), (394, by + 180)], rgba(WHITE), lw=4, pr=9)
        # Crisp octagonal silicon microchip node every segment
        my = by + 186
        draw_chamfer(d, [202, my - 54, 310, my + 54], 18, fill=rgba(NAVY), outline=rgba(CYAN), width=6)
        draw_chamfer(d, [224, my - 32, 288, my + 32], 10, fill=rgba(COBALT), outline=rgba(WHITE), width=3)
        d.rectangle([244, my - 12, 268, my + 12], fill=rgba(CYAN))

    # Top & Bottom crisp ONE UET vertical caps
    draw_chamfer(d, [64, 42, W - 64, 134], 18, fill=rgba(NAVY), outline=rgba(CYAN), width=5)
    draw_centered(d, "ONE UET", W / 2, 88, fit_font(d, "ONE UET", FONT_BOLD, W - 180, 56, max_size=48), rgba(WHITE), shadow=None)

    draw_chamfer(d, [64, H - 134, W - 64, H - 42], 18, fill=rgba(NAVY), outline=rgba(CYAN), width=5)
    draw_centered(d, "VNU-UET 2027", W / 2, H - 88, fit_font(d, "VNU-UET 2027", FONT_MONO_BOLD, W - 170, 44, max_size=34), rgba(CYAN_SOFT), shadow=None)

    p = os.path.join(V5_ASSETS, "v5_pillar_circuit.png")
    img.convert("RGB").save(p)
    return p, (W, H)


# ---------------------------------------------------------------------------
# 3B. v5_photobooth_stand.png (1280 x 1600, RGBA — transparent center window!)
#     BRAND-NEW Modern Camera Viewfinder / Polaroid-Orbital Frame (NOT arcade!)
# ---------------------------------------------------------------------------
def build_v5_photobooth_stand():
    W, H = 1280, 1600
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    # Outer sleek chamfered Pure White Polaroid-Orbital frame with Royal Cobalt structural rim
    draw_chamfer(d, [14, 14, W - 14, H - 14], 42, fill=rgba(WHITE), outline=rgba(COBALT), width=14)
    draw_chamfer(d, [32, 32, W - 32, H - 32], 32, fill=rgba(ALABASTER), outline=rgba(CYAN), width=4)

    # Top Camera Viewfinder Header Bar (y = 44..220)
    draw_chamfer(d, [52, 46, W - 52, 214], 24, fill=rgba(WHITE), outline=rgba(SILVER), width=3)
    # Left: Large crisp VNU-UET emblem
    draw_uet_crest(d, 144, 130, 72)

    # Center: UET S-TECH STATION • #ONEUET
    f_top = fit_font(d, "UET S-TECH STATION  •  #ONEUET", FONT_BOLD, 660, 62, max_size=46)
    draw_centered(d, "UET S-TECH STATION  •  #ONEUET", 574, 130, f_top, rgba(NAVY), shadow=None)

    # Right: Modern Camera "● REC 09/01/2027" badge (clean Cobalt/Navy pill with glowing REC dot!)
    rx0, ry0, rx1, ry1 = 918, 86, W - 74, 174
    d.rounded_rectangle([rx0, ry0, rx1, ry1], radius=44, fill=rgba(NAVY), outline=rgba(CYAN), width=4)
    d.ellipse([rx0 + 22, (ry0 + ry1) / 2 - 14, rx0 + 50, (ry0 + ry1) / 2 + 14], fill=rgba((239, 68, 68)), outline=rgba(WHITE), width=3)
    f_rec = fit_font(d, "REC  09/01/2027", FONT_MONO_BOLD, (rx1 - rx0) - 82, 40, max_size=28)
    draw_left(d, "REC  09/01/2027", rx0 + 64, (ry0 + ry1) / 2, f_rec, rgba(WHITE))

    # Viewfinder inner Royal Cobalt bezel around the transparent window (x=115..1165, y=240..1220)
    wx0, wy0, wx1, wy1 = 115, 240, 1165, 1220
    d.rectangle([wx0 - 18, wy0 - 18, wx1 + 18, wy1 + 18], fill=rgba(COBALT))
    d.rectangle([wx0 - 6, wy0 - 6, wx1 + 6, wy1 + 6], fill=rgba(CYAN))

    # Glowing Glacier-Cyan camera viewfinder corner L-brackets right outside window corners
    blen = 64
    bw = 10
    for cx, cy, sx, sy in [(wx0 - 26, wy0 - 26, 1, 1), (wx1 + 26, wy0 - 26, -1, 1), (wx0 - 26, wy1 + 26, 1, -1), (wx1 + 26, wy1 + 26, -1, -1)]:
        d.line([(cx, cy), (cx + sx * blen, cy)], fill=rgba(CYAN), width=bw)
        d.line([(cx, cy), (cx, cy + sy * blen)], fill=rgba(CYAN), width=bw)

    # Bottom Polaroid-Style Pure White Architectural Caption Deck (y = 1236..1564 — ZERO arcade buttons!)
    d.rectangle([48, 1244, W - 48, 1554], fill=rgba(WHITE))
    # Subtle top cyan hairline accent
    d.line([(115, 1262), (W - 115, 1262)], fill=rgba(ICE_TINT), width=4)

    # Bold Royal Cobalt main slogan
    t_main = "ONE UET – INNOVATIVE THINKING FOR THE FUTURE"
    f_main = fit_font(d, t_main, FONT_BOLD, W - 160, 68, max_size=50)
    draw_centered(d, t_main, W / 2, 1326, f_main, rgba(COBALT), shadow=None)

    # Crisp Deep Navy 77-year HSSV subtitle
    t_sub = "77 NĂM NGÀY TRUYỀN THỐNG HỌC SINH, SINH VIÊN (09/01/1950 – 09/01/2027)"
    f_sub = fit_font(d, t_sub, FONT_BOLD, W - 170, 44, max_size=31)
    draw_centered(d, t_sub, W / 2, 1404, f_sub, rgba(NAVY), shadow=None)

    # Sleek Camera Telemetry Strip (f/1.8 • ISO 2027 • VNU-UET HÒA LẠC)
    draw_chamfer(d, [115, 1462, W - 115, 1538], 18, fill=rgba(NAVY), outline=rgba(CYAN), width=4)
    # Minimal camera focus-scale ticks on left & right of telemetry strip
    for tx in range(156, 260, 14):
        th = 22 if (tx - 156) % 28 == 0 else 12
        d.line([(tx, 1500 - th / 2), (tx, 1500 + th / 2)], fill=rgba(CYAN), width=3)
    for tx in range(W - 256, W - 152, 14):
        th = 22 if (tx - (W - 256)) % 28 == 0 else 12
        d.line([(tx, 1500 - th / 2), (tx, 1500 + th / 2)], fill=rgba(CYAN), width=3)

    t_cam = "f/1.8   •   ISO 2027   •   VNU-UET HÒA LẠC"
    f_cam = fit_font(d, t_cam, FONT_MONO_BOLD, 680, 40, max_size=30)
    draw_centered(d, t_cam, W / 2, 1500, f_cam, rgba(CYAN_SOFT), shadow=None)

    # PUNCH 100% TRANSPARENT CENTER VIEWFINDER WINDOW (x=115..1165, y=240..1220, alpha=0!)
    mask = Image.new("L", (W, H), 255)
    md = ImageDraw.Draw(mask)
    md.rectangle([wx0, wy0, wx1, wy1], fill=0)
    r, g, b, a = img.split()
    a_cut = Image.composite(a, Image.new("L", (W, H), 0), mask)
    img = Image.merge("RGBA", (r, g, b, a_cut))

    p = os.path.join(V5_ASSETS, "v5_photobooth_stand.png")
    img.save(p)
    return p, (W, H)


# ---------------------------------------------------------------------------
# 3. v5_photobooth_leftwall.png (1800 x 2250, RGB — 1.80m x 2.25m DIY 3D-Illusion)
# ---------------------------------------------------------------------------
def build_v5_photobooth_leftwall():
    W, H = 1800, 2250
    img = Image.new("RGBA", (W, H), rgba(NAVY))
    d = ImageDraw.Draw(img)

    # 3 Nested Folded Geometric White-and-Cobalt Portal Layers (2D Trompe-l'oeil of V4 Horizon Portal!)
    # Layer 1 (Outermost white folded polygonal bezel)
    draw_chamfer(d, [18, 18, W - 18, H - 18], 130, fill=rgba(WHITE), outline=rgba(COBALT), width=12)
    # Recessed Layer 1->2 Cobalt soffit
    draw_chamfer(d, [72, 72, W - 72, H - 72], 112, fill=rgba(COBALT), outline=rgba(CYAN), width=7)
    # Layer 2 (Mid white geometric ring)
    draw_chamfer(d, [122, 122, W - 122, H - 122], 96, fill=rgba(ALABASTER), outline=rgba(NAVY), width=6)
    # Recessed Layer 2->3 Deep Cobalt soffit
    draw_chamfer(d, [168, 168, W - 168, H - 168], 82, fill=rgba(NAVY), outline=rgba(CYAN), width=6)
    # Layer 3 (Inner radiant Pure White portrait stage — wide open center for standing/seated visitors!)
    draw_chamfer(d, [212, 212, W - 212, H - 212], 68, fill=rgba(WHITE), outline=rgba(COBALT), width=6)

    # Subtle diagonal perspective facet lines connecting corners across the 3 portal rings
    corners_outer = [(18 + 130, 18), (W - 18 - 130, 18), (W - 18, 18 + 130), (W - 18, H - 18 - 130),
                     (W - 18 - 130, H - 18), (18 + 130, H - 18), (18, H - 18 - 130), (18, 18 + 130)]
    corners_inner = [(212 + 68, 212), (W - 212 - 68, 212), (W - 212, 212 + 68), (W - 212, H - 212 - 68),
                     (W - 212 - 68, H - 212), (212 + 68, H - 212), (212, H - 212 - 68), (212, 212 + 68)]
    for p1, p2 in zip(corners_outer, corners_inner):
        d.line([p1, p2], fill=rgba(CYAN), width=4)

    # Delicate Swiss blueprint grid & concentric orbital arcs inside the clean portrait center
    draw_blueprint_grid(d, 250, 440, W - 250, 1820, step=80, color=rgba(ICE_TINT, 155), width=2)
    cx, cy = W / 2, 1140
    for r, col, lw in [(590, ICE_TINT, 8), (500, CYAN_SOFT, 4), (650, COBALT, 3)]:
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=rgba(col), width=lw)
    draw_aero_waves(d, 256, 480, W - 256, 640, count=3, color=rgba(CYAN_SOFT), width=4)
    draw_aero_waves(d, 256, 1620, W - 256, 1780, count=3, color=rgba(ICE_TINT), width=4)

    # Corner registration crosshairs inside portrait frame
    for rx, ry in [(310, 560), (W - 310, 560), (310, 1710), (W - 310, 1710)]:
        draw_crosshair(d, rx, ry, 20, rgba(COBALT), 4)

    # Top Architectural Header Plaque (y = 248..466)
    draw_chamfer(d, [270, 246, W - 270, 468], 32, fill=rgba(COBALT), outline=rgba(CYAN), width=6)
    f_t1 = fit_font(d, "ONE UET • 2027", FONT_BOLD, W - 640, 110, max_size=96)
    draw_centered(d, "ONE UET • 2027", W / 2, 326, f_t1, rgba(WHITE), shadow=rgba(NAVY), offset=(3, 4))
    d.line([(420, 392), (W - 420, 392)], fill=rgba(CYAN), width=4)
    f_t2 = fit_font(d, "PHOTOBOOTH KỶ NIỆM 77 NĂM HSSV (09/01)", FONT_BOLD, W - 620, 52, max_size=40)
    draw_centered(d, "PHOTOBOOTH KỶ NIỆM 77 NĂM HSSV (09/01)", W / 2, 430, f_t2, rgba(ICE_TINT), shadow=None)

    # Bottom Architectural Footer (y = 1810..1998 — cleanly framed above floor/below chair backs!)
    draw_chamfer(d, [270, 1806, W - 270, 1998], 28, fill=rgba(NAVY), outline=rgba(CYAN), width=6)
    f_b1 = fit_font(d, "#ONEUET • #STECHSTATION • VNU-UET", FONT_BOLD, W - 620, 66, max_size=52)
    draw_centered(d, "#ONEUET • #STECHSTATION • VNU-UET", W / 2, 1874, f_b1, rgba(WHITE), shadow=None)
    f_b2 = fit_font(d, "TRƯỜNG ĐẠI HỌC CÔNG NGHỆ – ĐHQGHN  //  09/01/2027", FONT_BOLD, W - 640, 44, max_size=33)
    draw_centered(d, "TRƯỜNG ĐẠI HỌC CÔNG NGHỆ – ĐHQGHN  //  09/01/2027", W / 2, 1946, f_b2, rgba(CYAN_SOFT), shadow=None)

    p = os.path.join(V5_ASSETS, "v5_photobooth_leftwall.png")
    img.convert("RGB").save(p)
    return p, (W, H)


# ---------------------------------------------------------------------------
# 4. v5_qr_rightwall.png (1000 x 2000, RGB — 1.00m x 2.00m Hiflex right wall)
# ---------------------------------------------------------------------------
def build_v5_qr_rightwall():
    W, H = 1000, 2000
    img = Image.new("RGBA", (W, H), rgba(WHITE))
    d = ImageDraw.Draw(img)

    draw_blueprint_grid(d, 20, 220, W - 20, 1220, step=60, color=rgba(ICE_TINT, 145), width=1)
    draw_chamfer(d, [16, 16, W - 16, H - 16], 32, fill=None, outline=rgba(COBALT), width=12)
    draw_chamfer(d, [32, 32, W - 32, H - 32], 22, fill=None, outline=rgba(CYAN), width=3)

    # Top Cobalt Header
    draw_chamfer(d, [42, 42, W - 42, 232], 20, fill=rgba(COBALT), outline=rgba(NAVY), width=6)
    d.rectangle([42, 174, W - 42, 232], fill=rgba(NAVY))
    draw_centered(d, "HỆ THỐNG 5 TRẠM SINH VIÊN 5 TỐT", W / 2, 108, fit_font(d, "HỆ THỐNG 5 TRẠM SINH VIÊN 5 TỐT", FONT_BOLD, W - 120, 74, max_size=50), rgba(WHITE), shadow=None)
    draw_centered(d, "Đủ ≥ 2/5 dấu Hộ chiếu 5 Sao → Mở Hộp Quà Không Gian!", W / 2, 203, fit_font(d, "Đủ ≥ 2/5 dấu Hộ chiếu 5 Sao → Mở Hộp Quà Không Gian!", FONT_BOLD, W - 120, 38, max_size=28), rgba(CYAN_SOFT), shadow=None)

    stations = [
        ("01", "HỌC TẬP TỐT", "Mê cung • 4 Micromouse • Drone • 2 Bộ Kit • UAV 1,5m", "BÀN 1 TRÁI • TRẦN & PHẢI NGOÀI"),
        ("02", "THỂ LỰC TỐT", "Steady Hand 1,5m (30s) • Mini Game Robot Gắp Vật", "BÀN 2 TRÁI & SÂN TRƯỚC TRÁI"),
        ("03", "HỘI NHẬP TỐT", "Visa 8 Ngôn ngữ • Bảng Code • Bộ Cộng Bit 6 tầng", "BÀN 2 PHẢI • CON DẤU ĐỎ"),
        ("04", "TÌNH NGUYỆN TỐT", "Robot 4-DOF • 3 Thùng rác • Lồng IoT • Mạch PCB", "BÀN 1 PHẢI & VÁCH TRÁI TRONG"),
        ("05", "ĐẠO ĐỨC TỐT & LAN TỎA", "Robot Nhện 4 chân • Trụ Photobooth • Đổi quà", "MẶT TIỀN • TRÁI NGOÀI & PHẢI"),
    ]

    d.line([(134, 290), (134, 1140)], fill=rgba(CYAN), width=6)
    y_c = 256
    ch, cg = 172, 18
    for idx, (num, title, desc, loc) in enumerate(stations):
        y0, y1 = y_c, y_c + ch
        draw_chamfer(d, [54, y0, W - 54, y1], 18, fill=rgba(ALABASTER if idx % 2 == 0 else WHITE), outline=rgba(COBALT), width=5)
        d.rectangle([54, y0 + 18, 70, y1 - 18], fill=rgba(COBALT if idx % 2 == 0 else CYAN))
        d.ellipse([92, (y0 + y1) / 2 - 40, 176, (y0 + y1) / 2 + 40], fill=rgba(NAVY), outline=rgba(CYAN), width=5)
        draw_centered(d, num, 134, (y0 + y1) / 2, fit_font(d, num, FONT_MONO_BOLD, 62, 48, max_size=42), rgba(WHITE), shadow=None)

        tx0 = 202
        mw = W - 76 - tx0
        draw_left(d, loc, tx0, y0 + 34, fit_font(d, loc, FONT_MONO_BOLD, mw, 26, max_size=21), rgba(COBALT))
        draw_left(d, f"TRẠM {num} • {title}", tx0, y0 + 84, fit_font(d, f"TRẠM {num} • {title}", FONT_BOLD, mw, 48, max_size=36), rgba(NAVY))
        draw_left(d, desc, tx0, y0 + 136, fit_font(d, desc, FONT_REG, mw, 36, max_size=25), rgba(COBALT))
        y_c += ch + cg

    # Bottom High-Contrast QR Voting Panel
    qy0, qy1 = 1218, H - 46
    draw_chamfer(d, [54, qy0, W - 54, qy1], 24, fill=rgba(NAVY), outline=rgba(CYAN), width=8)
    draw_centered(d, "BÌNH CHỌN GIAN TRẠI VNU-UET", W / 2, qy0 + 48, fit_font(d, "BÌNH CHỌN GIAN TRẠI VNU-UET", FONT_BOLD, W - 150, 44, max_size=34), rgba(CYAN_SOFT), shadow=None)

    qr_sz = 456
    qx0 = (W - qr_sz) / 2
    qy_box = qy0 + 88
    draw_chamfer(d, [qx0 - 16, qy_box - 16, qx0 + qr_sz + 16, qy_box + qr_sz + 16], 18, fill=rgba(WHITE), outline=rgba(CYAN), width=6)
    draw_crisp_qr_navy(d, qx0, qy_box, qr_sz)

    cta_y0 = qy_box + qr_sz + 28
    draw_chamfer(d, [80, cta_y0, W - 80, cta_y0 + 88], 16, fill=rgba(COBALT), outline=rgba(CYAN), width=4)
    draw_centered(d, "QUÉT QR BÌNH CHỌN UET S-TECH STATION", W / 2, cta_y0 + 44, fit_font(d, "QUÉT QR BÌNH CHỌN UET S-TECH STATION", FONT_BOLD, W - 190, 52, max_size=38), rgba(WHITE), shadow=None)
    draw_centered(d, "Đủ ≥ 2/5 dấu Hộ chiếu 5 Sao → Mở Hộp Quà Không Gian!", W / 2, cta_y0 + 118, fit_font(d, "Đủ ≥ 2/5 dấu Hộ chiếu 5 Sao → Mở Hộp Quà Không Gian!", FONT_BOLD, W - 150, 34, max_size=25), rgba(ICE_TINT), shadow=None)

    p = os.path.join(V5_ASSETS, "v5_qr_rightwall.png")
    img.convert("RGB").save(p)
    return p, (W, H)


# ---------------------------------------------------------------------------
# 5. v5_sub_blade.png (2000 x 240, RGBA — lightweight hanging strip)
# ---------------------------------------------------------------------------
def build_v5_sub_blade():
    W, H = 2000, 240
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    draw_chamfer(d, [16, 14, W - 16, H - 14], 40, fill=rgba(WHITE, 246), outline=rgba(COBALT), width=9)
    draw_chamfer(d, [32, 28, W - 32, H - 28], 30, fill=rgba(ALABASTER, 242), outline=rgba(CYAN), width=4)
    d.rectangle([74, 62, 92, H - 62], fill=rgba(COBALT))
    d.rectangle([W - 92, 62, W - 74, H - 62], fill=rgba(COBALT))

    draw_centered(d, "ONE UET – INNOVATIVE THINKING FOR THE FUTURE", W / 2, 90, fit_font(d, "ONE UET – INNOVATIVE THINKING FOR THE FUTURE", FONT_BOLD, W - 280, 74, max_size=56), rgba(NAVY), shadow=None)
    draw_centered(d, "SÁNG TẠO – TIÊN PHONG – CHẤT LƯỢNG CAO", W / 2, 168, fit_font(d, "SÁNG TẠO – TIÊN PHONG – CHẤT LƯỢNG CAO", FONT_BOLD, W - 340, 54, max_size=40), rgba(COBALT), shadow=None)

    p = os.path.join(V5_ASSETS, "v5_sub_blade.png")
    img.save(p)
    return p, (W, H)


# ---------------------------------------------------------------------------
# 6 & 7. v5_table_1_skirt.png & v5_table_2_skirt.png (1600 x 780, RGB — 1.50m x 0.73m)
# ---------------------------------------------------------------------------
def build_v5_table_skirt(filename, header, left_st, right_st, mirror=False):
    W, H = 1600, 780
    img = Image.new("RGBA", (W, H), rgba(WHITE))
    d = ImageDraw.Draw(img)

    draw_blueprint_grid(d, 0, 130, W, H - 58, step=60, color=rgba(ICE_TINT, 175), width=2)
    d.polygon([(0, 0), (W, 0), (W, 130), (0, 130)], fill=rgba(COBALT))
    if not mirror:
        d.polygon([(0, 130), (440, 130), (380, 152), (0, 152)], fill=rgba(CYAN))
    else:
        d.polygon([(W - 440, 130), (W, 130), (W, 152), (W - 380, 152)], fill=rgba(CYAN))
    d.rectangle([0, 126, W, 134], fill=rgba(CYAN))
    d.rectangle([0, 0, W - 1, H - 1], outline=rgba(COBALT), width=10)

    draw_centered(d, header, W / 2, 64, fit_font(d, header, FONT_BOLD, W - 120, 80, max_size=60), rgba(WHITE), shadow=None)

    cards = [
        (46, 172, 776, 696, left_st),
        (824, 172, 1554, 696, right_st),
    ]
    for x0, y0, x1, y1, st in cards:
        num, st_title, st_act, st_sub, criterion, dark_card = st
        pw = x1 - x0
        bg = NAVY if dark_card else ALABASTER
        fg = WHITE if dark_card else NAVY
        sub_fg = CYAN_SOFT if dark_card else COBALT
        border = CYAN if dark_card else COBALT

        draw_chamfer(d, [x0, y0, x1, y1], 28, fill=rgba(bg), outline=rgba(border), width=6)
        draw_chamfer(d, [x0 + 24, y0 + 22, x0 + 144, y0 + 98], 14, fill=rgba(CYAN if dark_card else COBALT))
        draw_centered(d, num, x0 + 84, y0 + 60, fit_font(d, num, FONT_MONO_BOLD, 92, 54, max_size=48), rgba(NAVY if dark_card else WHITE), shadow=None)

        draw_chamfer(d, [x1 - 332, y0 + 28, x1 - 24, y0 + 92], 14, fill=rgba(COBALT if dark_card else WHITE), outline=rgba(CYAN if dark_card else COBALT), width=3)
        draw_centered(d, criterion, x1 - 178, y0 + 60, fit_font(d, criterion, FONT_BOLD, 282, 40, max_size=26), rgba(WHITE if dark_card else COBALT), shadow=None)

        draw_aero_waves(d, x0 + 44, y0 + 118, x1 - 44, y0 + 194, count=3, color=rgba(CYAN if dark_card else ICE_TINT), width=4)

        icx = (x0 + x1) / 2
        draw_centered(d, st_title, icx, y0 + 242, fit_font(d, st_title, FONT_BOLD, pw - 60, 56, max_size=42), rgba(sub_fg), shadow=None)
        draw_centered(d, st_act, icx, y0 + 322, fit_font(d, st_act, FONT_BOLD, pw - 56, 58, max_size=40), rgba(fg), shadow=None)

        d.line([(x0 + 84, y0 + 382), (x1 - 84, y0 + 382)], fill=rgba(CYAN), width=4)
        draw_crosshair(d, x0 + 68, y0 + 382, 8, rgba(border), 3)
        draw_crosshair(d, x1 - 68, y0 + 382, 8, rgba(border), 3)

        draw_centered(d, st_sub, icx, y0 + 446, fit_font(d, st_sub, FONT_SEMIBOLD, pw - 60, 46, max_size=30), rgba(ICE_TINT if dark_card else NAVY), shadow=None)

    d.rectangle([10, H - 58, W - 10, H - 10], fill=rgba(NAVY))
    draw_centered(d, "UET S-TECH STATION  //  ONE UET – INNOVATIVE THINKING FOR THE FUTURE  //  09/01/2027", W / 2, H - 34, fit_font(d, "UET S-TECH STATION  //  ONE UET – INNOVATIVE THINKING FOR THE FUTURE  //  09/01/2027", FONT_MONO_BOLD, W - 100, 32, max_size=24), rgba(ICE_TINT), shadow=None)

    p = os.path.join(V5_ASSETS, filename)
    img.convert("RGB").save(p)
    return p, (W, H)


# ---------------------------------------------------------------------------
# 8. v5_gripper_arena_mat.png (1200 x 1200, RGB — 1:1 match to image8.png!)
# ---------------------------------------------------------------------------
def build_v5_gripper_arena_mat():
    W, H = 1200, 1200
    CHARCOAL = (36, 40, 46)
    GOAL_RED = (232, 62, 64)
    SKY_A = (205, 224, 236)
    SKY_B = (228, 240, 248)

    img = Image.new("RGBA", (W, H), rgba(WHITE))
    d = ImageDraw.Draw(img)

    # Outer white margin + 10 cols x 8 rows line-follower grid (exact image8.png layout!)
    ml, mr, mt, mb = 44, 44, 44, 68
    gw = W - ml - mr
    gh = H - mt - mb
    ncols, nrows = 10, 8
    cw = gw / ncols
    ch = gh / nrows
    line_w = 18

    # Pale sky-blue checkerboard accent cells in diagonal patches (faithful to image8.png!)
    checker_cells = {
        (1, 1), (2, 1), (3, 1), (4, 1), (5, 1), (6, 1),
        (1, 2), (2, 2), (3, 2), (4, 2), (5, 2), (6, 2), (7, 2),
        (2, 3), (3, 3), (4, 3), (5, 3), (6, 3), (7, 3),
        (2, 4), (3, 4), (4, 4), (5, 4), (6, 4), (7, 4), (8, 4),
        (3, 5), (4, 5), (5, 5), (6, 5), (7, 5), (8, 5),
        (2, 6), (3, 6), (4, 6), (5, 6), (6, 6), (7, 6),
    }
    for c, r in checker_cells:
        x0, y0 = ml + c * cw, mt + r * ch
        # 2x2 subtle sky-blue checkerboard inside each accented grid cell
        for sr in range(2):
            for sc in range(2):
                col = SKY_A if (sr + sc) % 2 == 0 else SKY_B
                sx0 = x0 + sc * (cw / 2)
                sy0 = y0 + sr * (ch / 2)
                d.rectangle([sx0, sy0, sx0 + cw / 2, sy0 + ch / 2], fill=rgba(col))

    # Red square goal zones along top row & bottom row (cols 0, 3, 6, 9 — exact image8.png!)
    goal_cells = [(0, 0), (3, 0), (6, 0), (9, 0), (0, 7), (3, 7), (6, 7), (9, 7)]
    for c, r in goal_cells:
        x0, y0 = ml + c * cw, mt + r * ch
        d.rectangle([x0, y0, x0 + cw, y0 + ch], fill=rgba(GOAL_RED))

    # Thick dark charcoal grid lines (vertical & horizontal)
    for c in range(ncols + 1):
        x = ml + c * cw
        d.rectangle([x - line_w / 2, mt - line_w / 2, x + line_w / 2, mt + gh + line_w / 2], fill=rgba(CHARCOAL))
    for r in range(nrows + 1):
        y = mt + r * ch
        d.rectangle([ml - line_w / 2, y - line_w / 2, ml + gw + line_w / 2, y + line_w / 2], fill=rgba(CHARCOAL))

    # Small thickened node calibration ticks on select segment midpoints (just like image8.png)
    tick_nodes = [
        (3, 1.5), (6, 1.5), (2, 2.5), (5, 2.5), (7, 3.5), (4, 4.5), (6, 5.5), (3, 5.5),
    ]
    for tc, tr in tick_nodes:
        tx = ml + tc * cw
        ty = mt + tr * ch
        d.rectangle([tx - 16, ty - 14, tx + 16, ty + 14], fill=rgba(CHARCOAL))

    # Clean unified ONE UET bottom margin label (ZERO club logos!)
    lbl = "ONE UET • MINI GAME ROBOT GẮP VẬT • VNU-UET 2027"
    f_lbl = fit_font(d, lbl, FONT_BOLD, gw - 40, 34, max_size=26)
    draw_centered(d, lbl, W / 2, H - 32, f_lbl, rgba(NAVY), shadow=None)

    p = os.path.join(V5_ASSETS, "v5_gripper_arena_mat.png")
    img.convert("RGB").save(p)
    return p, (W, H)


# ---------------------------------------------------------------------------
# 9 & 10. v5_tutorial_kit_red.png & v5_tutorial_kit_yellow.png (1000 x 720, RGB)
#         1:1 match to real TUTORIAL_KIT_01 boards in image5.png (unified ONE UET!)
# ---------------------------------------------------------------------------
def build_v5_tutorial_kit(filename, breadboard_rgb, breadboard_hole_rgb):
    W, H = 1000, 720
    PCB_BLK = (20, 22, 26)
    PCB_DARK = (32, 36, 42)
    SILK = (232, 236, 240)
    LCD_GREEN = (28, 108, 56)
    LCD_SCREEN = (154, 174, 88)
    LCD_SCREEN_DARK = (118, 138, 64)
    POT_BLUE = (30, 132, 218)
    UNO_BLUE = (14, 96, 158)
    DIP_RED = (212, 38, 52)
    PIN_GOLD = (206, 176, 86)

    img = Image.new("RGBA", (W, H), rgba(PCB_BLK))
    d = ImageDraw.Draw(img)

    # Outer white silkscreen PCB border + corner mounting holes
    draw_chamfer(d, [16, 16, W - 16, H - 52], 18, fill=rgba(PCB_BLK), outline=rgba(SILK), width=3)
    for mx, my in [(42, 42), (W - 42, 42), (42, H - 78), (W - 42, H - 78)]:
        d.ellipse([mx - 14, my - 14, mx + 14, my + 14], fill=rgba(SILVER_DARK), outline=rgba(SILK), width=3)
        d.ellipse([mx - 6, my - 6, mx + 6, my + 6], fill=rgba(PCB_BLK))

    # --- TOP LEFT: 4 blue trimmer potentiometers + piezo buzzer + LCD contrast pot ---
    d.rectangle([38, 36, 326, 206], outline=rgba(SILK), width=2)
    for i in range(4):
        px = 50 + i * 36
        d.rectangle([px, 48, px + 30, 80], fill=rgba(POT_BLUE), outline=rgba(WHITE), width=1)
        d.ellipse([px + 6, 54, px + 24, 72], fill=rgba(SILVER))
        d.line([(px + 15, 56), (px + 15, 70)], fill=rgba(PCB_BLK), width=2)
        d.line([(px + 8, 63), (px + 22, 63)], fill=rgba(PCB_BLK), width=2)
    # Yellow pin header & black round buzzer
    d.rectangle([200, 48, 218, 92], fill=rgba((235, 198, 28)))
    d.ellipse([236, 46, 304, 114], fill=rgba((14, 16, 20)), outline=rgba(SILVER_DARK), width=3)
    d.ellipse([264, 74, 276, 86], fill=rgba(SILVER_DARK))
    # Lower IC / pin strips in top-left
    d.rectangle([48, 128, 214, 186], fill=rgba(PCB_DARK), outline=rgba(SILK), width=2)
    for gx in range(58, 206, 14):
        d.ellipse([gx - 3, 144, gx + 3, 150], fill=rgba(PIN_GOLD))
        d.ellipse([gx - 3, 164, gx + 3, 170], fill=rgba(PIN_GOLD))
    # LCD Contrast blue pot
    d.rectangle([338, 158, 376, 196], fill=rgba(POT_BLUE), outline=rgba(WHITE), width=2)
    d.ellipse([348, 168, 366, 186], fill=rgba(SILVER))
    draw_centered(d, "CONTRAST", 357, 208, fit_font(d, "CONTRAST", FONT_MONO_BOLD, 70, 14, max_size=12), rgba(SILK), shadow=None)

    # --- TOP CENTER: Authentic Green 16x2 Backlit LCD Module ---
    lx0, ly0, lx1, ly1 = 384, 28, 706, 174
    d.rectangle([lx0, ly0, lx1, ly1], fill=rgba(LCD_GREEN), outline=rgba(SILVER), width=3)
    # 16 solder pads along top edge
    for i in range(16):
        px = lx0 + 24 + i * 16.5
        d.ellipse([px - 4, ly0 + 6, px + 4, ly0 + 14], fill=rgba(PIN_GOLD))
    # Black LCD bezel + olive-green 16x2 screen
    d.rectangle([lx0 + 18, ly0 + 22, lx1 - 18, ly1 - 18], fill=rgba((24, 28, 24)), outline=rgba(SILVER_DARK), width=2)
    d.rectangle([lx0 + 30, ly0 + 34, lx1 - 30, ly1 - 30], fill=rgba(LCD_SCREEN), outline=rgba(LCD_SCREEN_DARK), width=3)
    # Subtle 16x2 character matrix cells inside LCD
    for r in range(2):
        for c in range(16):
            cx0 = lx0 + 40 + c * 15.2
            cy0 = ly0 + 48 + r * 36
            d.rectangle([cx0, cy0, cx0 + 11, cy0 + 24], fill=rgba(LCD_SCREEN_DARK, 120))
    # Bottom pin bar under LCD
    d.rectangle([lx0 + 20, ly1 + 6, lx1 - 20, ly1 + 26], fill=rgba(PCB_DARK), outline=rgba(SILK), width=1)

    # --- TOP RIGHT: Clean Unified ONE UET White Header Badge (ZERO club name!) ---
    d.rounded_rectangle([726, 36, 956, 104], radius=12, fill=rgba(WHITE), outline=rgba(COBALT), width=4)
    draw_centered(d, "ONE UET", 841, 70, fit_font(d, "ONE UET", FONT_BOLD, 200, 56, max_size=48), rgba(COBALT), shadow=None)
    d.rectangle([726, 114, 956, 152], fill=rgba(PCB_DARK), outline=rgba(SILK), width=2)
    draw_centered(d, "TRƯỜNG ĐH CÔNG NGHỆ (VNU-UET)", 841, 133, fit_font(d, "TRƯỜNG ĐH CÔNG NGHỆ (VNU-UET)", FONT_BOLD, 218, 22, max_size=14), rgba(WHITE), shadow=None)
    # Small power/USB jacks right edge
    d.rectangle([944, 166, 984, 216], fill=rgba(PCB_DARK), outline=rgba(SILVER), width=2)

    # --- MIDDLE LEFT: 4-Digit 7-Segment Display (8.8.8.8.) + Single 8 + OLED 0.91 ---
    d.rectangle([38, 222, 326, 466], outline=rgba(SILK), width=2)
    # SN74LS47N IC + Single 7-seg
    d.rectangle([68, 238, 186, 286], fill=rgba((28, 30, 34)), outline=rgba(SILVER_DARK), width=2)
    draw_centered(d, "SN74LS47N", 127, 262, fit_font(d, "SN74LS47N", FONT_MONO_BOLD, 100, 18, max_size=14), rgba(SILVER), shadow=None)
    d.rectangle([212, 234, 266, 300], fill=rgba((30, 34, 38)), outline=rgba(WHITE), width=2)
    draw_centered(d, "8", 239, 267, fit_font(d, "8", FONT_MONO_BOLD, 42, 54, max_size=46), rgba(SILK), shadow=None)
    # 4-digit 7-seg block
    d.rectangle([50, 314, 252, 386], fill=rgba((32, 36, 40)), outline=rgba(WHITE), width=3)
    draw_centered(d, "8.8.8.8.", 151, 350, fit_font(d, "8.8.8.8.", FONT_MONO_BOLD, 186, 56, max_size=46), rgba(SILK), shadow=None)
    # OLED 0.91 module
    d.rectangle([64, 404, 246, 456], fill=rgba((18, 28, 46)), outline=rgba(CYAN), width=2)
    draw_centered(d, "OLED 0.91", 155, 430, fit_font(d, "OLED 0.91", FONT_MONO_BOLD, 150, 26, max_size=20), rgba(CYAN_SOFT), shadow=None)

    # --- MIDDLE CENTER: Twin Red DIP Switches (LOGIC) + Red/Yellow Mini Breadboard ---
    d.rectangle([344, 222, 694, 466], outline=rgba(SILK), width=2)
    # 2 vertical red DIP switch banks
    for bank_y in (238, 348):
        d.rectangle([356, bank_y, 406, bank_y + 94], fill=rgba(DIP_RED), outline=rgba(WHITE), width=2)
        for sw in range(8):
            sy = bank_y + 7 + sw * 10.5
            d.rectangle([368, sy, 392, sy + 6], fill=rgba(WHITE))
    draw_centered(d, "LOGIC", 386, 454, fit_font(d, "LOGIC", FONT_MONO_BOLD, 80, 18, max_size=15), rgba(SILK), shadow=None)

    # Mini 170-point Breadboard (RED or YELLOW!)
    bx0, by0, bx1, by1 = 454, 252, 668, 430
    d.rounded_rectangle([bx0, by0, bx1, by1], radius=8, fill=rgba(breadboard_rgb), outline=rgba(WHITE), width=3)
    # Center trench
    d.rectangle([bx0 + 6, (by0 + by1) / 2 - 5, bx1 - 6, (by0 + by1) / 2 + 5], fill=rgba(breadboard_hole_rgb))
    # Authentic breadboard pin-hole matrix (17 cols x 10 rows)
    for col in range(17):
        hx = bx0 + 14 + col * 11.6
        for row in range(5):
            hy_top = by0 + 14 + row * 12.5
            hy_bot = (by0 + by1) / 2 + 12 + row * 12.5
            d.rectangle([hx - 2.5, hy_top - 2.5, hx + 2.5, hy_top + 2.5], fill=rgba(breadboard_hole_rgb))
            d.rectangle([hx - 2.5, hy_bot - 2.5, hx + 2.5, hy_bot + 2.5], fill=rgba(breadboard_hole_rgb))
    draw_centered(d, "BREADBOARD", (bx0 + bx1) / 2, 454, fit_font(d, "BREADBOARD", FONT_MONO_BOLD, 160, 18, max_size=15), rgba(SILK), shadow=None)

    # --- MIDDLE RIGHT: Authentic Blue Arduino UNO Board ---
    ux0, uy0, ux1, uy1 = 720, 224, 944, 594
    d.rectangle([ux0, uy0, ux1, uy1], fill=rgba(UNO_BLUE), outline=rgba(WHITE), width=3)
    # Pin header strips left & right of Arduino
    d.rectangle([ux0 + 8, uy0 + 22, ux0 + 26, uy1 - 74], fill=rgba(PCB_BLK))
    d.rectangle([ux1 - 26, uy0 + 22, ux1 - 8, uy1 - 74], fill=rgba(PCB_BLK))
    # ATmega328P DIP-28 black chip
    d.rectangle([ux1 - 80, uy0 + 48, ux1 - 40, uy0 + 210], fill=rgba(PCB_BLK), outline=rgba(SILVER), width=2)
    # White UNO label
    d.rounded_rectangle([ux0 + 48, uy0 + 76, ux0 + 122, uy0 + 168], radius=10, fill=rgba(WHITE))
    draw_centered(d, "UNO", ux0 + 85, uy0 + 122, fit_font(d, "UNO", FONT_BOLD, 66, 36, max_size=28), rgba(UNO_BLUE), shadow=None)
    # Silver USB-B connector + black DC barrel jack at bottom of UNO
    d.rectangle([ux0 + 68, uy1 - 86, ux0 + 144, uy1 + 6], fill=rgba(SILVER), outline=rgba(SILVER_DARK), width=3)
    d.rectangle([ux0 + 14, uy1 - 68, ux0 + 52, uy1 - 12], fill=rgba(PCB_BLK), outline=rgba(SILVER_DARK), width=2)

    # --- BOTTOM LEFT-CENTER: 4-Module 8x32 LED Dot-Matrix Bar ---
    mx0, my0 = 40, 486
    mod_sz = 158
    for m in range(4):
        x0 = mx0 + m * (mod_sz + 4)
        d.rectangle([x0, my0, x0 + mod_sz, my0 + mod_sz], fill=rgba((28, 30, 34)), outline=rgba(SILVER_DARK), width=2)
        step = mod_sz / 8.0
        for r in range(8):
            for c in range(8):
                cx = x0 + (c + 0.5) * step
                cy = my0 + (r + 0.5) * step
                d.ellipse([cx - 6.5, cy - 6.5, cx + 6.5, cy + 6.5], fill=rgba((205, 210, 216)), outline=rgba(PCB_BLK), width=1)

    # Bottom silkscreen tab: TUTORIAL_KIT_01
    d.rounded_rectangle([380, H - 52, 740, H - 8], radius=8, fill=rgba(WHITE), outline=rgba(PCB_BLK), width=2)
    draw_centered(d, "TUTORIAL_KIT_01  •  ONE UET", 560, H - 30, fit_font(d, "TUTORIAL_KIT_01  •  ONE UET", FONT_MONO_BOLD, 330, 28, max_size=22), rgba(PCB_BLK), shadow=None)

    p = os.path.join(V5_ASSETS, filename)
    img.convert("RGB").save(p)
    return p, (W, H)


# ---------------------------------------------------------------------------
# 11 & 12. EXACT-PARITY v4_embedded_uet30.png & v4_pcb_board_uet.png (image6.jpg!)
# ---------------------------------------------------------------------------
def build_v5_embedded_uet30():
    """900x700 RGB — 1:1 faithful to image6.jpg (royal blue rim, ice face, battery+30 LCD, 3 buttons, 3 knobs, VNU-UET crest)."""
    W, H = 900, 700
    ROYAL = (20, 66, 172)
    DEEP = (12, 42, 118)
    ICE_FACE = (220, 248, 250)
    SKY = (32, 172, 228)

    img = Image.new("RGBA", (W, H), rgba(ROYAL))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W - 1, H - 1], outline=rgba(DEEP), width=16)
    d.rectangle([48, 44, W - 48, H - 44], fill=rgba(ICE_FACE), outline=rgba(DEEP), width=10)

    # Bold blue-framed LCD screen with cyan battery+bolt & crisp "30"
    lx0, ly0, lx1, ly1 = 244, 86, 804, 354
    d.rectangle([lx0, ly0, lx1, ly1], fill=rgba(ROYAL), outline=rgba(DEEP), width=10)
    d.rectangle([lx0 + 30, ly0 + 30, lx1 - 30, ly1 - 30], fill=rgba(WHITE), outline=rgba(NAVY), width=5)

    # Cyan battery icon with black lightning bolt
    bx0, by0, bx1, by1 = lx0 + 62, ly0 + 70, lx0 + 236, ly1 - 70
    d.rectangle([bx0, by0, bx1, by1], fill=rgba(SKY), outline=rgba(NAVY), width=8)
    d.rectangle([bx1, by0 + 32, bx1 + 20, by1 - 32], fill=rgba(NAVY))
    bcx, bcy = (bx0 + bx1) / 2, (by0 + by1) / 2
    d.polygon([
        (bcx + 12, bcy - 40), (bcx - 26, bcy + 4), (bcx - 2, bcy + 4),
        (bcx - 14, bcy + 40), (bcx + 26, bcy - 4), (bcx + 2, bcy - 4),
    ], fill=rgba(NAVY))

    draw_centered(d, "30", lx0 + 404, (ly0 + ly1) / 2 - 4, fit_font(d, "30", FONT_BOLD, 240, 190, max_size=182), rgba(NAVY), shadow=None)

    # Left column: 3 round buttons (royal blue, sky cyan, white) with crisp black arrows
    for bx, by, col, sym in [(136, 152, ROYAL, "up"), (136, 294, SKY, "down"), (136, 436, WHITE, "bar")]:
        d.ellipse([bx - 48, by - 48, bx + 48, by + 48], fill=rgba(col), outline=rgba(DEEP), width=7)
        d.ellipse([bx - 35, by - 35, bx + 35, by + 35], outline=rgba(WHITE if col != WHITE else SKY), width=3)
        if sym == "up":
            d.polygon([(bx + 64, by - 14), (bx + 78, by + 10), (bx + 50, by + 10)], fill=rgba(NAVY))
        elif sym == "down":
            d.polygon([(bx + 64, by + 14), (bx + 78, by - 10), (bx + 50, by - 10)], fill=rgba(NAVY))
        else:
            d.rectangle([bx + 56, by - 16, bx + 70, by + 16], fill=rgba(SKY))

    # Bottom row: 3 rotary knobs (black, sky cyan, royal blue) with crisp white pointer ticks
    for kx, ky, col, deg in [(284, 526, (22, 26, 32), -36), (456, 526, SKY, 26), (624, 526, ROYAL, -16)]:
        d.ellipse([kx - 50, ky - 50, kx + 50, ky + 50], fill=rgba(col), outline=rgba(NAVY), width=7)
        ang = math.radians(-90 + deg)
        d.line([(kx, ky), (kx + 44 * math.cos(ang), ky + 44 * math.sin(ang))], fill=rgba(WHITE), width=8)

    # Clean small round VNU-UET emblem bottom-right (exact position of round badge in image6.jpg!)
    draw_uet_crest(d, 774, 566, 68)

    p = os.path.join(V5_ASSETS, "v4_embedded_uet30.png")
    img.convert("RGB").save(p)
    return p, (W, H)


def build_v5_pcb_board_uet():
    """900x900 RGB — 1:1 faithful to image6.jpg (white border, forest green PCB, tan-brown wide traces, 3 banded resistors, yellow cap, ONE UET IC)."""
    W, H = 900, 900
    PCB_GREEN = (12, 74, 43)
    TAN = (160, 134, 88)
    TAN_DARK = (114, 92, 56)
    YELLOW_CAP = (244, 224, 44)

    img = Image.new("RGBA", (W, H), rgba(WHITE))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W - 1, H - 1], outline=rgba(SILVER_DARK), width=8)
    d.rectangle([42, 42, W - 42, H - 42], fill=rgba(PCB_GREEN), outline=rgba((8, 48, 28)), width=6)

    traces = [
        [(126, 124), (344, 124), (370, 220)],
        [(126, 124), (126, 360), (210, 440), (350, 440)],
        [(190, 288), (250, 288), (250, 355), (350, 395)],
        [(412, 238), (412, 350)], [(450, 238), (450, 350)], [(488, 238), (488, 350)],
        [(526, 220), (576, 124), (770, 124)],
        [(626, 208), (724, 208), (724, 392)], [(664, 208), (664, 392)],
        [(560, 420), (686, 420), (756, 490), (756, 764)],
        [(560, 480), (642, 480), (642, 620), (528, 720)],
        [(560, 520), (602, 520), (602, 652)],
        [(412, 560), (412, 686)], [(450, 560), (450, 686)], [(488, 560), (488, 686)],
        [(340, 520), (274, 520), (274, 758)],
        [(340, 560), (314, 560), (314, 758), (402, 758)],
        [(178, 670), (178, 758), (274, 758)],
    ]
    for pts in traces:
        d.line(pts, fill=rgba(TAN), width=18, joint="curve")
        for px, py in (pts[0], pts[-1]):
            d.ellipse([px - 24, py - 24, px + 24, py + 24], fill=rgba(TAN), outline=rgba(TAN_DARK), width=4)

    # Top & Bottom black DIP chips
    for icx, icy in [(450, 190), (450, 740)]:
        for i in (-28, 0, 28):
            d.rectangle([icx + i - 9, icy - 66, icx + i + 9, icy + 66], fill=rgba(TAN), outline=rgba(TAN_DARK), width=2)
            d.rectangle([icx - 66, icy + i - 9, icx + 66, icy + i + 9], fill=rgba(TAN), outline=rgba(TAN_DARK), width=2)
        d.rectangle([icx - 48, icy - 48, icx + 48, icy + 48], fill=rgba((22, 24, 28)), outline=rgba(SILVER_DARK), width=3)

    # Middle-left black relay & bottom-left bright yellow rectangular capacitor
    d.rectangle([104, 428, 212, 536], fill=rgba((22, 24, 28)), outline=rgba(SILVER_DARK), width=4)
    draw_chamfer(d, [114, 628, 214, 776], 12, fill=rgba(YELLOW_CAP), outline=rgba((180, 160, 20)), width=5)

    # 3 large color-banded resistors (2 top-right, 1 bottom-left — exact image6.jpg bands!)
    def draw_resistor(rx, ry, bands):
        d.rectangle([rx - 20, ry - 70, rx + 20, ry + 70], fill=rgba(WHITE), outline=rgba((30, 34, 38)), width=4)
        for bi, bcol in enumerate(bands):
            by = ry - 48 + bi * 28
            d.rectangle([rx - 18, by, rx + 18, by + 14], fill=rgba(bcol))

    draw_resistor(664, 296, [(242, 204, 28), (24, 92, 204), (20, 24, 30), (24, 92, 204)])
    draw_resistor(724, 296, [(242, 204, 28), (220, 42, 34), (36, 156, 62), (220, 42, 34)])
    draw_resistor(274, 646, [(242, 204, 28), (36, 156, 62), (20, 24, 30), (24, 92, 204)])

    # Central crisp white square IC chip: ONE UET • VNU-UET (unified!)
    cx, cy = 450, 456
    for i in (-66, -22, 22, 66):
        d.rectangle([cx + i - 11, cy - 138, cx + i + 11, cy + 138], fill=rgba(TAN), outline=rgba(TAN_DARK), width=2)
        d.rectangle([cx - 138, cy + i - 11, cx + 138, cy + i + 11], fill=rgba(TAN), outline=rgba(TAN_DARK), width=2)
    d.rectangle([cx - 108, cy - 108, cx + 108, cy + 108], fill=rgba(WHITE), outline=rgba(COBALT), width=8)
    draw_centered(d, "ONE UET", cx, cy - 42, fit_font(d, "ONE UET", FONT_BOLD, 178, 52, max_size=44), rgba(COBALT), shadow=None)
    d.line([(cx - 76, cy - 8), (cx + 76, cy - 8)], fill=rgba(CYAN), width=4)
    draw_centered(d, "VNU-UET", cx, cy + 24, fit_font(d, "VNU-UET", FONT_BOLD, 174, 44, max_size=36), rgba(NAVY), shadow=None)
    draw_centered(d, "MẠCH ĐIỆN • 2027", cx, cy + 68, fit_font(d, "MẠCH ĐIỆN • 2027", FONT_MONO_BOLD, 176, 26, max_size=19), rgba(COBALT), shadow=None)

    p = os.path.join(V5_ASSETS, "v4_pcb_board_uet.png")
    img.convert("RGB").save(p)
    return p, (W, H)


# ---------------------------------------------------------------------------
# MAIN PIPELINE
# ---------------------------------------------------------------------------
def main():
    generated = [
        # NOTE: v5_fascia_main.png is preserved untouched (large hero VNU-UET emblem, ZERO SV5T badge, ONE UET slogan!)
        build_v5_backdrop_full(),
        build_v5_pillar_circuit(),
        build_v5_photobooth_stand(),
        build_v5_qr_rightwall(),
        build_v5_sub_blade(),
        build_v5_table_skirt(
            "v5_table_1_skirt.png",
            "BÀN 1 • TRẠM 1 & TRẠM 4 • ONE UET",
            ("01", "TRẠM 1 • HỌC TẬP TỐT", "Giải mã Mê cung & Không gian Bay", "Mê cung • 4 Micromouse • Drone • 2 Bộ Kit • UAV 1,5m", "HỌC TẬP TỐT", False),
            ("04", "TRẠM 4 • TÌNH NGUYỆN TỐT", "Cánh tay Robot Phân loại Rác & IoT", "Robot 4-DOF • 3 Thùng rác • Lồng IoT • Mạch PCB", "TÌNH NGUYỆN TỐT", True),
            mirror=False,
        ),
        build_v5_table_skirt(
            "v5_table_2_skirt.png",
            "BÀN 2 • TRẠM 2 & TRẠM 3 • ONE UET",
            ("02", "TRẠM 2 • THỂ LỰC TỐT", "Khéo tay & Bền bỉ (30 giây)", "Steady Hand 1,5m • Mini Game Robot Gắp Vật", "THỂ LỰC TỐT", True),
            ("03", "TRẠM 3 • HỘI NHẬP TỐT", "Hộ chiếu Đa ngôn ngữ & Mã Nhị Phân", "Visa 8 Ngôn ngữ • Bảng Code • Bộ Cộng Bit 6 tầng", "HỘI NHẬP TỐT", False),
            mirror=True,
        ),
        # Verified V5.2 Exact-Parity Docs Hardware Textures
        build_v5_gripper_arena_mat(),
        build_v5_tutorial_kit("v5_tutorial_kit_red.png", (226, 38, 56), (118, 16, 26)),
        build_v5_tutorial_kit("v5_tutorial_kit_yellow.png", (246, 186, 16), (146, 102, 8)),
        build_v5_embedded_uet30(),
        build_v5_pcb_board_uet(),
    ]

    # Copy the remaining 7 verified V4 prop textures cleanly into V5 assets
    reused = [
        "v4_gift_cube.png",
        "v4_robot_runway.png",
        "v4_visa_wheel.png",
        "v4_lang_code_board.png",
        "v4_merch_tote.png",
        "v4_merch_boarding_pass.png",
        "v4_merch_stickers.png",
    ]
    copied = []
    for fname in reused:
        src = os.path.join(V4_ASSETS, fname)
        dst = os.path.join(V5_ASSETS, fname)
        shutil.copy2(src, dst)
        copied.append((fname, Image.open(dst).size, Image.open(dst).mode))

    print("=== V5.2 EXACT HARDWARE PARITY ASSETS READY ===")
    for p, sz in generated:
        m = Image.open(p).mode
        print(f"  [GEN]    {os.path.basename(p):28s} -> {sz[0]}x{sz[1]} ({m})")
    for fname, sz, m in copied:
        print(f"  [REUSED] {fname:28s} -> {sz[0]}x{sz[1]} ({m})")
    print(f"TOTAL FILES IN {V5_ASSETS}: {len(generated) + len(copied)}")


if __name__ == "__main__":
    main()
