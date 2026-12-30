r"""
VNU-UET S-Creative Zone 2027 — "UET : SILICON ORBIT"
Production Texture & Typography Compositor (Python + Pillow)

Generates all 30 Blender-ready textures in D:\blender\swarm_v3\assets\
combining Nano Banana bespoke artwork with razor-sharp Vietnamese typography,
aerospace-industrial Ligne Claire geometry, and silicon PCB precision motifs.
100% Unified ONE UET (Trường Đại học Công nghệ – ĐHQGHN) — ZERO club names.
"""

import math
import os
from collections import deque
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

ASSETS_DIR = r"D:\blender\swarm_v3\assets"
os.makedirs(ASSETS_DIR, exist_ok=True)

# ---------------------------------------------------------------------------
# EXACT PALETTE (from 01_concept_brief.md)
# ---------------------------------------------------------------------------
IVORY = (244, 241, 232)
IVORY_DARK = (224, 218, 203)
OBSIDIAN = (23, 27, 36)
OBSIDIAN_LIGHT = (38, 44, 58)
VERMILION = (232, 74, 39)
VERMILION_DARK = (182, 49, 22)
GOLD = (217, 155, 38)
GOLD_BRIGHT = (244, 198, 92)
TEAL = (22, 181, 176)
TEAL_DARK = (14, 128, 125)
UET_BLUE = (11, 60, 120)
SLATE = (46, 53, 69)
WHITE = (255, 255, 255)
BLACK = (12, 14, 18)

FONT_BOLD = r"C:\Windows\Fonts\segoeuib.ttf"
FONT_REG = r"C:\Windows\Fonts\segoeui.ttf"
FONT_ARIAL_BOLD = r"C:\Windows\Fonts\arialbd.ttf"
FONT_MONO_BOLD = r"C:\Windows\Fonts\consolab.ttf"

# ---------------------------------------------------------------------------
# GEOMETRY & TYPOGRAPHY HELPERS
# ---------------------------------------------------------------------------
def rgba(c, a=255):
    return (c[0], c[1], c[2], a)


def chamfer_poly(x0, y0, x1, y1, c):
    """Returns 8 vertices of a 45-degree chamfered rectangle."""
    c = min(c, (x1 - x0) / 2.2, (y1 - y0) / 2.2)
    return [
        (x0 + c, y0),
        (x1 - c, y0),
        (x1, y0 + c),
        (x1, y1 - c),
        (x1 - c, y1),
        (x0 + c, y1),
        (x0, y1 - c),
        (x0, y0 + c),
    ]


def draw_chamfer_box(draw, box, c, fill=None, outline=None, width=4):
    pts = chamfer_poly(box[0], box[1], box[2], box[3], c)
    if fill is not None:
        draw.polygon(pts, fill=fill)
    if outline is not None and width > 0:
        for i in range(len(pts)):
            p1 = pts[i]
            p2 = pts[(i + 1) % len(pts)]
            draw.line([p1, p2], fill=outline, width=width)
        # Clean vertex joins
        r = width / 2.0
        for px, py in pts:
            draw.ellipse([px - r, py - r, px + r, py + r], fill=outline)


def regular_octagon(cx, cy, r, rot_deg=22.5):
    pts = []
    for i in range(8):
        ang = math.radians(rot_deg + i * 45)
        pts.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    return pts


def draw_octagon(draw, cx, cy, r, fill=None, outline=None, width=4):
    pts = regular_octagon(cx, cy, r)
    if fill is not None:
        draw.polygon(pts, fill=fill)
    if outline is not None and width > 0:
        for i in range(8):
            draw.line([pts[i], pts[(i + 1) % 8]], fill=outline, width=width)
        rad = width / 2.0
        for px, py in pts:
            draw.ellipse([px - rad, py - rad, px + rad, py + rad], fill=outline)


def fit_font(draw, text, font_path, max_w, max_h, max_size=200, min_size=12):
    """Find largest TrueType font size that fits text cleanly inside max_w x max_h."""
    lo, hi = min_size, max_size
    best = ImageFont.truetype(font_path, min_size)
    while lo <= hi:
        mid = (lo + hi) // 2
        f = ImageFont.truetype(font_path, mid)
        bbox = draw.textbbox((0, 0), text, font=f)
        tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
        if tw <= max_w and th <= max_h:
            best = f
            lo = mid + 1
        else:
            hi = mid - 1
    return best


def draw_centered_text(draw, text, cx, cy, font, fill, shadow=None, shadow_offset=(3, 3)):
    bbox = draw.textbbox((0, 0), text, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    x = cx - tw / 2.0 - bbox[0]
    y = cy - th / 2.0 - bbox[1]
    if shadow is not None:
        draw.text((x + shadow_offset[0], y + shadow_offset[1]), text, font=font, fill=shadow)
    draw.text((x, y), text, font=font, fill=fill)


def draw_left_text(draw, text, x0, cy, font, fill):
    bbox = draw.textbbox((0, 0), text, font=font)
    th = bbox[3] - bbox[1]
    x = x0 - bbox[0]
    y = cy - th / 2.0 - bbox[1]
    draw.text((x, y), text, font=font, fill=fill)


def draw_pcb_trace(draw, points, color, width=4, pad_r=7, pad_fill=OBSIDIAN):
    if len(points) >= 2:
        draw.line(points, fill=color, width=width, joint="curve")
    for px, py in (points[0], points[-1]):
        draw.ellipse([px - pad_r, py - pad_r, px + pad_r, py + pad_r], fill=color)
        inner = max(2, pad_r - width + 1)
        draw.ellipse([px - inner, py - inner, px + inner, py + inner], fill=pad_fill)


def draw_hazard_stripes(img, box, stripe_w=24, col1=VERMILION, col2=IVORY):
    """Draw clean diagonal aerospace caution stripes inside box."""
    x0, y0, x1, y1 = [int(v) for v in box]
    w, h = x1 - x0, y1 - y0
    if w <= 0 or h <= 0:
        return
    patch = Image.new("RGBA", (w, h), rgba(col2))
    d = ImageDraw.Draw(patch)
    step = stripe_w * 2
    for offset in range(-h - step, w + h + step, step):
        pts = [
            (offset, h),
            (offset + stripe_w, h),
            (offset + stripe_w + h, 0),
            (offset + h, 0),
        ]
        d.polygon(pts, fill=rgba(col1))
    img.paste(patch, (x0, y0), patch)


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


def dilate_alpha_round(alpha, radius):
    """Fast, truly circular anti-aliased alpha dilation using GaussianBlur + crisp ramp."""
    if radius <= 0:
        return alpha
    blurred = alpha.filter(ImageFilter.GaussianBlur(radius=radius * 0.62))
    lut = [0 if i < 12 else (255 if i > 20 else int((i - 12) * 255 / 8)) for i in range(256)]
    return blurred.point(lut)


def add_diecut_outline(rgba_img, border_px=12, outer_line_px=4, border_color=IVORY, outer_color=OBSIDIAN):
    """Wraps an RGBA graphic with a crisp circular ceramic-ivory die-cut border and thin obsidian hairline."""
    w, h = rgba_img.size
    alpha = rgba_img.split()[3]
    dil_inner = dilate_alpha_round(alpha, border_px)
    dil_outer = dilate_alpha_round(dil_inner, outer_line_px)

    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    layer_outer = Image.new("RGBA", (w, h), rgba(outer_color))
    layer_inner = Image.new("RGBA", (w, h), rgba(border_color))
    out.paste(layer_outer, (0, 0), dil_outer)
    out.paste(layer_inner, (0, 0), dil_inner)
    out.alpha_composite(rgba_img)
    return out


# ---------------------------------------------------------------------------
# CRESTS & VECTOR MINI-ICONS
# ---------------------------------------------------------------------------
def draw_uet_crest(draw, cx, cy, r):
    """Official-style geometric VNU-UET Heritage Blue crest (clean vector)."""
    # Outer white/ivory shield + blue double ring
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=rgba(WHITE), outline=rgba(UET_BLUE), width=max(4, int(r * 0.08)))
    r2 = r * 0.84
    draw.ellipse([cx - r2, cy - r2, cx + r2, cy + r2], fill=rgba(UET_BLUE))
    # Subtle globe meridians inside upper hemisphere
    gr = r * 0.44
    gcy = cy - r * 0.14
    draw.ellipse([cx - gr, gcy - gr, cx + gr, gcy + gr], outline=rgba(IVORY), width=max(2, int(r * 0.035)))
    draw.ellipse([cx - gr * 0.52, gcy - gr, cx + gr * 0.52, gcy + gr], outline=rgba(IVORY), width=max(2, int(r * 0.025)))
    draw.line([(cx - gr, gcy), (cx + gr, gcy)], fill=rgba(IVORY), width=max(2, int(r * 0.025)))
    draw.line([(cx, gcy - gr), (cx, gcy + gr)], fill=rgba(IVORY), width=max(2, int(r * 0.025)))
    # Gold orbital ring crossing globe
    draw.arc([cx - gr * 1.25, gcy - gr * 0.42, cx + gr * 1.25, gcy + gr * 0.42], 195, 345, fill=rgba(GOLD_BRIGHT), width=max(3, int(r * 0.05)))
    draw.arc([cx - gr * 1.25, gcy - gr * 0.42, cx + gr * 1.25, gcy + gr * 0.42], 15, 165, fill=rgba(GOLD_BRIGHT), width=max(3, int(r * 0.05)))
    # Bold VNU-UET bottom band
    f_uet = fit_font(draw, "VNU-UET", FONT_BOLD, r * 1.35, r * 0.40, max_size=int(r * 0.42))
    draw_centered_text(draw, "VNU-UET", cx, cy + r * 0.46, f_uet, rgba(GOLD_BRIGHT))


def draw_sv5t_crest(draw, cx, cy, r):
    """Sinh Viên 5 Tốt • 77 Năm crest (clean vector)."""
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=rgba(WHITE), outline=rgba(VERMILION), width=max(4, int(r * 0.08)))
    r2 = r * 0.84
    draw.ellipse([cx - r2, cy - r2, cx + r2, cy + r2], fill=rgba(OBSIDIAN))
    # Inner teal technical ring
    r3 = r * 0.72
    draw.ellipse([cx - r3, cy - r3, cx + r3, cy + r3], outline=rgba(TEAL), width=max(2, int(r * 0.035)))
    # Golden 5-pointed star (Sinh Viên 5 Tốt)
    draw_star(draw, cx, cy - r * 0.14, r * 0.40, r * 0.17, fill=rgba(GOLD_BRIGHT), outline=rgba(VERMILION), width=max(2, int(r * 0.025)))
    # 5 small status dots around star
    for i in range(5):
        ang = math.radians(-90 + i * 72)
        px = cx + r * 0.56 * math.cos(ang)
        py = cy - r * 0.14 + r * 0.56 * math.sin(ang)
        pr = max(3, int(r * 0.045))
        draw.ellipse([px - pr, py - pr, px + pr, py + pr], fill=rgba(TEAL))
    f_lbl = fit_font(draw, "SV5T • 77", FONT_BOLD, r * 1.25, r * 0.34, max_size=int(r * 0.36))
    draw_centered_text(draw, "SV5T • 77", cx, cy + r * 0.48, f_lbl, rgba(IVORY))


def draw_icon_chip(draw, cx, cy, s):
    """Crisp vector Silicon Microchip."""
    half = s * 0.30
    pin_len = s * 0.14
    pin_w = max(4, int(s * 0.045))
    # Pins on 4 sides
    for i in range(-1, 2):
        off = i * (half * 0.58)
        # Top & Bottom
        draw.rectangle([cx + off - pin_w / 2, cy - half - pin_len, cx + off + pin_w / 2, cy - half + 2], fill=rgba(GOLD))
        draw.rectangle([cx + off - pin_w / 2, cy + half - 2, cx + off + pin_w / 2, cy + half + pin_len], fill=rgba(GOLD))
        # Left & Right
        draw.rectangle([cx - half - pin_len, cy + off - pin_w / 2, cx - half + 2, cy + off + pin_w / 2], fill=rgba(GOLD))
        draw.rectangle([cx + half - 2, cy + off - pin_w / 2, cx + half + pin_len, cy + off + pin_w / 2], fill=rgba(GOLD))
    # Outer obsidian body
    draw_chamfer_box(draw, [cx - half, cy - half, cx + half, cy + half], half * 0.28, fill=rgba(OBSIDIAN), outline=rgba(GOLD_BRIGHT), width=max(4, int(s * 0.025)))
    # Inner gold wafer core
    ih = half * 0.58
    draw_chamfer_box(draw, [cx - ih, cy - ih, cx + ih, cy + ih], ih * 0.25, fill=rgba(GOLD), outline=rgba(OBSIDIAN), width=max(3, int(s * 0.018)))
    # Center glowing teal die
    ch = half * 0.26
    draw.rectangle([cx - ch, cy - ch, cx + ch, cy + ch], fill=rgba(TEAL), outline=rgba(OBSIDIAN), width=max(2, int(s * 0.015)))


def draw_icon_satellite(draw, cx, cy, s):
    """Crisp vector Orbital Satellite with golden solar panels."""
    # Solar wings (tilted slightly)
    wing_w = s * 0.26
    wing_h = s * 0.14
    # Left & Right solar arrays
    for side in (-1, 1):
        wx0 = cx + side * s * 0.14 - (wing_w if side == -1 else 0)
        wx1 = wx0 + wing_w
        wy0 = cy - wing_h / 2
        wy1 = cy + wing_h / 2
        draw_chamfer_box(draw, [wx0, wy0, wx1, wy1], s * 0.02, fill=rgba(UET_BLUE), outline=rgba(GOLD_BRIGHT), width=max(3, int(s * 0.02)))
        # Grid lines
        mid_x = (wx0 + wx1) / 2
        draw.line([(mid_x, wy0 + 3), (mid_x, wy1 - 3)], fill=rgba(GOLD), width=max(2, int(s * 0.012)))
        draw.line([(wx0 + 3, cy), (wx1 - 3, cy)], fill=rgba(GOLD), width=max(2, int(s * 0.012)))
    # Strut bar
    draw.line([(cx - s * 0.16, cy), (cx + s * 0.16, cy)], fill=rgba(IVORY), width=max(4, int(s * 0.028)))
    # Central hexagonal/chamfered satellite bus
    bw, bh = s * 0.15, s * 0.18
    draw_chamfer_box(draw, [cx - bw, cy - bh, cx + bw, cy + bh], s * 0.04, fill=rgba(IVORY), outline=rgba(OBSIDIAN), width=max(4, int(s * 0.022)))
    draw.rectangle([cx - bw * 0.6, cy - bh * 0.4, cx + bw * 0.6, cy + bh * 0.1], fill=rgba(VERMILION))
    # Dish underneath + telemetry waves
    draw.arc([cx - s * 0.12, cy + bh - s * 0.03, cx + s * 0.12, cy + bh + s * 0.14], 0, 180, fill=rgba(GOLD_BRIGHT), width=max(4, int(s * 0.024)))
    draw.arc([cx - s * 0.10, cy + bh + s * 0.10, cx + s * 0.10, cy + bh + s * 0.24], 25, 155, fill=rgba(TEAL), width=max(3, int(s * 0.018)))
    draw.arc([cx - s * 0.16, cy + bh + s * 0.16, cx + s * 0.16, cy + bh + s * 0.34], 25, 155, fill=rgba(TEAL), width=max(3, int(s * 0.018)))


def draw_icon_uav(draw, cx, cy, s):
    """Crisp vector Vermilion-Ivory Aerospace UAV / Quadcopter."""
    arm = s * 0.28
    # Diagonal carbon arms
    draw.line([(cx - arm, cy - arm * 0.72), (cx + arm, cy + arm * 0.72)], fill=rgba(OBSIDIAN), width=max(6, int(s * 0.045)))
    draw.line([(cx + arm, cy - arm * 0.72), (cx - arm, cy + arm * 0.72)], fill=rgba(OBSIDIAN), width=max(6, int(s * 0.045)))
    # 4 Rotor rings
    rr = s * 0.12
    for sx in (-1, 1):
        for sy in (-1, 1):
            rx, ry = cx + sx * arm, cy + sy * arm * 0.72
            draw.ellipse([rx - rr, ry - rr, rx + rr, ry + rr], fill=rgba(TEAL, 85), outline=rgba(GOLD_BRIGHT), width=max(4, int(s * 0.022)))
            draw.ellipse([rx - rr * 0.35, ry - rr * 0.35, rx + rr * 0.35, ry + rr * 0.35], fill=rgba(VERMILION), outline=rgba(OBSIDIAN), width=max(2, int(s * 0.014)))
    # Fuselage
    fw, fh = s * 0.14, s * 0.22
    draw_chamfer_box(draw, [cx - fw, cy - fh, cx + fw, cy + fh], s * 0.06, fill=rgba(IVORY), outline=rgba(OBSIDIAN), width=max(4, int(s * 0.024)))
    draw_chamfer_box(draw, [cx - fw * 0.6, cy - fh * 0.65, cx + fw * 0.6, cy + fh * 0.15], s * 0.03, fill=rgba(VERMILION))
    draw.ellipse([cx - s * 0.04, cy - fh * 0.42, cx + s * 0.04, cy - fh * 0.42 + s * 0.08], fill=rgba(TEAL), outline=rgba(OBSIDIAN), width=2)


def draw_icon_telescope(draw, cx, cy, s):
    """Crisp vector Optical Observatory Telescope."""
    # Tripod legs
    py = cy + s * 0.08
    draw.line([(cx, py), (cx - s * 0.22, cy + s * 0.38)], fill=rgba(OBSIDIAN), width=max(5, int(s * 0.035)))
    draw.line([(cx, py), (cx + s * 0.22, cy + s * 0.38)], fill=rgba(OBSIDIAN), width=max(5, int(s * 0.035)))
    draw.line([(cx, py), (cx, cy + s * 0.36)], fill=rgba(SLATE), width=max(4, int(s * 0.028)))
    # Mount hub
    mr = s * 0.06
    draw.ellipse([cx - mr, py - mr, cx + mr, py + mr], fill=rgba(GOLD), outline=rgba(OBSIDIAN), width=max(3, int(s * 0.02)))
    # Angled optical tube (pointing upper-right)
    pts_tube = [
        (cx - s * 0.28, cy + s * 0.04),
        (cx + s * 0.24, cy - s * 0.24),
        (cx + s * 0.30, cy - s * 0.11),
        (cx - s * 0.22, cy + s * 0.14),
    ]
    draw.polygon(pts_tube, fill=rgba(IVORY), outline=rgba(OBSIDIAN))
    for i in range(4):
        draw.line([pts_tube[i], pts_tube[(i + 1) % 4]], fill=rgba(OBSIDIAN), width=max(4, int(s * 0.022)))
    # Vermilion ring & Teal objective lens cap
    pts_band = [
        (cx + s * 0.10, cy - s * 0.165),
        (cx + s * 0.20, cy - s * 0.22),
        (cx + s * 0.26, cy - s * 0.09),
        (cx + s * 0.16, cy - s * 0.04),
    ]
    draw.polygon(pts_band, fill=rgba(VERMILION))
    draw.ellipse([cx + s * 0.22, cy - s * 0.26, cx + s * 0.34, cy - s * 0.10], fill=rgba(TEAL), outline=rgba(OBSIDIAN), width=max(4, int(s * 0.02)))
    # Eyepiece
    draw.ellipse([cx - s * 0.32, cy + s * 0.04, cx - s * 0.22, cy + s * 0.14], fill=rgba(GOLD), outline=rgba(OBSIDIAN), width=max(3, int(s * 0.018)))


def draw_icon_robot_arm(draw, cx, cy, s):
    """Crisp vector 4-DOF Robotic Arm."""
    # Base pedestal
    draw_chamfer_box(draw, [cx - s * 0.26, cy + s * 0.22, cx + s * 0.14, cy + s * 0.36], s * 0.04, fill=rgba(OBSIDIAN), outline=rgba(GOLD), width=max(4, int(s * 0.02)))
    j1 = (cx - s * 0.08, cy + s * 0.20)
    j2 = (cx - s * 0.24, cy - s * 0.06)
    j3 = (cx + s * 0.10, cy - s * 0.24)
    # Arm segments
    draw.line([j1, j2], fill=rgba(OBSIDIAN), width=max(14, int(s * 0.09)))
    draw.line([j1, j2], fill=rgba(IVORY), width=max(8, int(s * 0.055)))
    draw.line([j2, j3], fill=rgba(OBSIDIAN), width=max(12, int(s * 0.08)))
    draw.line([j2, j3], fill=rgba(VERMILION), width=max(6, int(s * 0.045)))
    # Gripper claws (with subtle ivory backing so die-cut stays solid without tiny hole)
    g_base = j3
    jaw_poly = [
        g_base,
        (g_base[0] + s * 0.14, g_base[1] - s * 0.06),
        (g_base[0] + s * 0.22, g_base[1] + s * 0.02),
        (g_base[0] + s * 0.20, g_base[1] + s * 0.08),
        (g_base[0] + s * 0.10, g_base[1] + s * 0.10),
    ]
    draw.polygon(jaw_poly, fill=rgba(IVORY))
    draw.line([g_base, (g_base[0] + s * 0.14, g_base[1] - s * 0.06), (g_base[0] + s * 0.22, g_base[1] + s * 0.02)], fill=rgba(OBSIDIAN), width=max(6, int(s * 0.036)))
    draw.line([g_base, (g_base[0] + s * 0.10, g_base[1] + s * 0.10), (g_base[0] + s * 0.20, g_base[1] + s * 0.08)], fill=rgba(OBSIDIAN), width=max(6, int(s * 0.036)))
    # Glowing teal cube held by gripper
    bx, by, bs = g_base[0] + s * 0.22, g_base[1] + s * 0.05, s * 0.06
    draw.rectangle([bx - bs, by - bs, bx + bs, by + bs], fill=rgba(TEAL), outline=rgba(OBSIDIAN), width=max(3, int(s * 0.016)))
    # Servo joints
    for jx, jy, jr in [(j1[0], j1[1], s * 0.065), (j2[0], j2[1], s * 0.06), (j3[0], j3[1], s * 0.05)]:
        draw.ellipse([jx - jr, jy - jr, jx + jr, jy + jr], fill=rgba(GOLD_BRIGHT), outline=rgba(OBSIDIAN), width=max(4, int(s * 0.02)))


def draw_icon_micromouse(draw, cx, cy, s):
    """Crisp vector Autonomous Micromouse Rover."""
    # Wheels
    ww, wh = s * 0.07, s * 0.20
    draw_chamfer_box(draw, [cx - s * 0.28, cy - wh / 2 + s * 0.04, cx - s * 0.28 + ww, cy + wh / 2 + s * 0.04], s * 0.02, fill=rgba(OBSIDIAN))
    draw_chamfer_box(draw, [cx + s * 0.28 - ww, cy - wh / 2 + s * 0.04, cx + s * 0.28, cy + wh / 2 + s * 0.04], s * 0.02, fill=rgba(OBSIDIAN))
    # Main chassis
    cw, ch = s * 0.21, s * 0.28
    draw_chamfer_box(draw, [cx - cw, cy - ch, cx + cw, cy + ch], s * 0.08, fill=rgba(IVORY), outline=rgba(OBSIDIAN), width=max(4, int(s * 0.024)))
    # Top PCB plate
    draw_chamfer_box(draw, [cx - cw * 0.72, cy - ch * 0.45, cx + cw * 0.72, cy + ch * 0.65], s * 0.04, fill=rgba(OBSIDIAN), outline=rgba(GOLD), width=max(3, int(s * 0.018)))
    draw.rectangle([cx - s * 0.06, cy - s * 0.02, cx + s * 0.06, cy + s * 0.10], fill=rgba(GOLD_BRIGHT))
    # Front IR sensor array (teal eyes + vermilion bumper)
    draw_chamfer_box(draw, [cx - cw * 0.75, cy - ch * 0.85, cx + cw * 0.75, cy - ch * 0.52], s * 0.03, fill=rgba(VERMILION))
    for sx in (-0.08, 0.0, 0.08):
        sr = s * 0.028
        draw.ellipse([cx + s * sx - sr, cy - ch * 0.69 - sr, cx + s * sx + sr, cy - ch * 0.69 + sr], fill=rgba(TEAL), outline=rgba(OBSIDIAN), width=2)


# ---------------------------------------------------------------------------
# PROCEDURAL CRISP QR CODE (Version 3 — 29x29 standard structure)
# ---------------------------------------------------------------------------
def draw_crisp_qr(draw, x0, y0, size, seed_str="VNU-UET-SILICON-ORBIT-2027"):
    """Draw a visually authentic, ultra-sharp 29x29 QR matrix with standard finder/alignment patterns."""
    n = 29
    quiet = 2
    total = n + quiet * 2
    cell = size / total
    # Clean white background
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
                        if dr in (0, 6) or dc in (0, 6) or (2 <= dr <= 4 and 2 <= dc <= 4):
                            grid[r][c] = 1
                        else:
                            grid[r][c] = 0
                    else:
                        grid[r][c] = 0

    set_finder(0, 0)
    set_finder(0, n - 7)
    set_finder(n - 7, 0)

    # Alignment pattern at (22, 22) for Version 3
    for dr in range(-2, 3):
        for dc in range(-2, 3):
            r, c = 22 + dr, 22 + dc
            reserved[r][c] = True
            if max(abs(dr), abs(dc)) in (0, 2):
                grid[r][c] = 1
            else:
                grid[r][c] = 0

    # Timing patterns
    for i in range(8, n - 8):
        reserved[6][i] = True
        reserved[i][6] = True
        grid[6][i] = 1 if i % 2 == 0 else 0
        grid[i][6] = 1 if i % 2 == 0 else 0

    # Deterministic balanced data modules
    h = 2166136261
    for ch in seed_str:
        h = ((h ^ ord(ch)) * 16777619) & 0xFFFFFFFF
    for r in range(n):
        for c in range(n):
            if not reserved[r][c]:
                h = (h * 1103515245 + 12345 + r * 31 + c * 17) & 0xFFFFFFFF
                grid[r][c] = 1 if ((h >> 16) & 1) else 0

    # Render crisp modules
    for r in range(n):
        for c in range(n):
            if grid[r][c]:
                px0 = x0 + (c + quiet) * cell
                py0 = y0 + (r + quiet) * cell
                px1 = x0 + (c + quiet + 1) * cell
                py1 = y0 + (r + quiet + 1) * cell
                draw.rectangle([px0, py0, px1, py1], fill=rgba(OBSIDIAN))

    # Small clean UET badge center cutout inside QR (classic branded QR look)
    cx = x0 + size / 2
    cy = y0 + size / 2
    br = size * 0.115
    draw_chamfer_box(draw, [cx - br, cy - br, cx + br, cy + br], br * 0.25, fill=rgba(IVORY), outline=rgba(VERMILION), width=4)
    f_qr = fit_font(draw, "UET", FONT_BOLD, br * 1.65, br * 1.25, max_size=48)
    draw_centered_text(draw, "UET", cx, cy, f_qr, rgba(UET_BLUE))


# ---------------------------------------------------------------------------
# CLEAN WHITE-BACKGROUND EXTRACTION FOR NANO BANANA MASCOTS
# ---------------------------------------------------------------------------
def extract_character_cutout(src_path, white_thresh=238, near_thresh=218):
    """
    Flood-fills connected near-white background from all 4 image edges so white
    clothing/highlights INSIDE the character outline remain 100% intact!
    """
    im = Image.open(src_path).convert("RGBA")
    w, h = im.size
    px = im.load()

    visited = bytearray(w * h)
    bg = bytearray(w * h)
    q = deque()

    def is_bg_pixel(r, g, b):
        # High brightness + low saturation = background white/light gray
        mx = max(r, g, b)
        mn = min(r, g, b)
        return mn >= white_thresh or (mn >= near_thresh and (mx - mn) <= 14)

    # Seed from all 4 edges
    for x in range(w):
        for y in (0, h - 1):
            idx = y * w + x
            r, g, b, _ = px[x, y]
            if not visited[idx] and is_bg_pixel(r, g, b):
                visited[idx] = 1
                bg[idx] = 1
                q.append((x, y))
    for y in range(h):
        for x in (0, w - 1):
            idx = y * w + x
            r, g, b, _ = px[x, y]
            if not visited[idx] and is_bg_pixel(r, g, b):
                visited[idx] = 1
                bg[idx] = 1
                q.append((x, y))

    while q:
        x, y = q.popleft()
        for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if 0 <= nx < w and 0 <= ny < h:
                nidx = ny * w + nx
                if not visited[nidx]:
                    r, g, b, _ = px[nx, ny]
                    if is_bg_pixel(r, g, b):
                        visited[nidx] = 1
                        bg[nidx] = 1
                        q.append((nx, ny))

    # Soften 1px fringe pixels directly adjacent to background
    for y in range(h):
        row = y * w
        for x in range(w):
            if bg[row + x]:
                px[x, y] = (0, 0, 0, 0)
            else:
                r, g, b, a = px[x, y]
                if min(r, g, b) >= 210 and (max(r, g, b) - min(r, g, b)) <= 18:
                    # Check if touches background
                    touches = False
                    for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                        if 0 <= nx < w and 0 <= ny < h and bg[ny * w + nx]:
                            touches = True
                            break
                    if touches:
                        px[x, y] = (r, g, b, 90)

    # Crop tight to alpha bounding box
    bbox = im.getbbox()
    if bbox:
        im = im.crop(bbox)
    return im


# ---------------------------------------------------------------------------
# 1. CROWN HEADER (2400 x 480, RGBA)
# ---------------------------------------------------------------------------
def build_crown_header():
    W, H = 2400, 480
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    # Stepped chamfered aerospace silhouette (wider lower wing, raised central crown)
    wing_pts = chamfer_poly(60, 120, W - 60, H - 16, 48)
    d.polygon(wing_pts, fill=rgba(OBSIDIAN))
    draw_chamfer_box(d, [60, 120, W - 60, H - 16], 48, fill=rgba(SLATE), outline=rgba(OBSIDIAN), width=12)
    draw_chamfer_box(d, [76, 136, W - 76, H - 32], 38, fill=rgba(OBSIDIAN), outline=rgba(VERMILION), width=7)

    # Raised central chamfered crown module
    cx0, cy0, cx1, cy1 = 360, 16, W - 360, H - 16
    draw_chamfer_box(d, [cx0, cy0, cx1, cy1], 56, fill=rgba(OBSIDIAN), outline=rgba(VERMILION), width=12)
    draw_chamfer_box(d, [cx0 + 22, cy0 + 22, cx1 - 22, cy1 - 22], 42, fill=rgba(OBSIDIAN_LIGHT), outline=rgba(GOLD), width=5)

    # PCB precision traces along top/bottom of central crown (clear of eyebrow text!)
    draw_pcb_trace(d, [(cx0 + 75, cy0 + 58), (cx0 + 185, cy0 + 58), (cx0 + 210, cy0 + 84)], rgba(GOLD), width=4, pad_r=7, pad_fill=rgba(OBSIDIAN))
    draw_pcb_trace(d, [(cx1 - 75, cy0 + 58), (cx1 - 185, cy0 + 58), (cx1 - 210, cy0 + 84)], rgba(GOLD), width=4, pad_r=7, pad_fill=rgba(OBSIDIAN))
    draw_pcb_trace(d, [(cx0 + 85, cy1 - 58), (cx0 + 360, cy1 - 58)], rgba(TEAL), width=4, pad_r=7, pad_fill=rgba(OBSIDIAN))
    draw_pcb_trace(d, [(cx1 - 85, cy1 - 58), (cx1 - 360, cy1 - 58)], rgba(TEAL), width=4, pad_r=7, pad_fill=rgba(OBSIDIAN))

    # Left & Right wing octagonal emblem sockets
    draw_octagon(d, 215, 290, 118, fill=rgba(IVORY), outline=rgba(GOLD), width=6)
    draw_icon_chip(d, 215, 290, 175)

    draw_octagon(d, W - 215, 290, 118, fill=rgba(IVORY), outline=rgba(GOLD), width=6)
    draw_icon_satellite(d, W - 215, 290, 185)

    # Eyebrow telemetry tag
    eyebrow = "S-CREATIVE ZONE 2027  //  TRƯỜNG ĐẠI HỌC CÔNG NGHỆ – ĐHQGHN"
    f_eye = fit_font(d, eyebrow, FONT_BOLD, (cx1 - cx0) - 200, 42, max_size=33)
    draw_centered_text(d, eyebrow, W / 2, 92, f_eye, rgba(TEAL))

    # Main Hero Title: UET S-TECH STATION
    title = "UET S-TECH STATION"
    f_title = fit_font(d, title, FONT_BOLD, (cx1 - cx0) - 160, 190, max_size=148)
    draw_centered_text(d, title, W / 2, 248, f_title, rgba(GOLD_BRIGHT), shadow=rgba(BLACK), shadow_offset=(5, 6))

    # Bottom status bar inside crown
    sub = "ONE UET – INNOVATIVE THINKING FOR THE FUTURE"
    f_sub = fit_font(d, sub, FONT_BOLD, (cx1 - cx0) - 300, 44, max_size=33)
    draw_centered_text(d, sub, W / 2, 384, f_sub, rgba(IVORY))

    out_path = os.path.join(ASSETS_DIR, "crown_header.png")
    img.save(out_path)
    return out_path, img.size


# ---------------------------------------------------------------------------
# 2. SCHOOL TITLE BAR (3200 x 360, RGBA)
# ---------------------------------------------------------------------------
def build_school_title_bar():
    W, H = 3200, 360
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    # Main horizontal vermilion fascia bar with obsidian structural bezel
    draw_chamfer_box(d, [180, 26, W - 180, H - 26], 34, fill=rgba(OBSIDIAN), outline=rgba(OBSIDIAN), width=10)
    draw_chamfer_box(d, [196, 42, W - 196, H - 42], 26, fill=rgba(VERMILION), outline=rgba(GOLD_BRIGHT), width=5)

    # Subtle darker accent stripe along top & bottom inside bar
    d.rectangle([240, 52, W - 240, 66], fill=rgba(VERMILION_DARK))
    d.rectangle([240, H - 66, W - 240, H - 52], fill=rgba(VERMILION_DARK))

    # Left & Right octagonal ceramic-ivory shields protruding cleanly
    draw_octagon(d, 180, H / 2, 166, fill=rgba(IVORY), outline=rgba(OBSIDIAN), width=12)
    draw_octagon(d, 180, H / 2, 146, fill=rgba(IVORY), outline=rgba(GOLD), width=4)
    draw_uet_crest(d, 180, H / 2, 126)

    draw_octagon(d, W - 180, H / 2, 166, fill=rgba(IVORY), outline=rgba(OBSIDIAN), width=12)
    draw_octagon(d, W - 180, H / 2, 146, fill=rgba(IVORY), outline=rgba(GOLD), width=4)
    draw_sv5t_crest(d, W - 180, H / 2, 126)

    # Main University Name (100% exact Vietnamese accents!)
    school_txt = "TRƯỜNG ĐẠI HỌC CÔNG NGHỆ – ĐHQGHN"
    f_school = fit_font(d, school_txt, FONT_BOLD, W - 820, 175, max_size=124)
    draw_centered_text(d, school_txt, W / 2, H / 2 - 4, f_school, rgba(IVORY), shadow=rgba(OBSIDIAN), shadow_offset=(4, 5))

    out_path = os.path.join(ASSETS_DIR, "school_title_bar.png")
    img.save(out_path)
    return out_path, img.size


# ---------------------------------------------------------------------------
# 3. SUB BANNER (1800 x 260, RGBA)
# ---------------------------------------------------------------------------
def build_sub_banner():
    W, H = 1800, 260
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    # Aerospace end tabs
    draw_chamfer_box(d, [12, 48, W - 12, H - 48], 24, fill=rgba(VERMILION), outline=rgba(OBSIDIAN), width=8)
    # Main dark obsidian plate
    draw_chamfer_box(d, [62, 14, W - 62, H - 14], 38, fill=rgba(OBSIDIAN), outline=rgba(GOLD), width=7)
    draw_chamfer_box(d, [80, 30, W - 80, H - 30], 28, fill=rgba(OBSIDIAN_LIGHT), outline=rgba(SLATE), width=3)

    # Telemetry status dots left & right
    for sx in (130, W - 130):
        d.ellipse([sx - 16, H / 2 - 16, sx + 16, H / 2 + 16], fill=rgba(TEAL), outline=rgba(IVORY), width=3)

    main_txt = "ONE UET – INNOVATIVE THINKING FOR THE FUTURE"
    f_main = fit_font(d, main_txt, FONT_BOLD, W - 360, 88, max_size=60)
    draw_centered_text(d, main_txt, W / 2, 100, f_main, rgba(IVORY))

    sub_txt = "SÁNG TẠO – TIÊN PHONG – CHẤT LƯỢNG CAO • 77 NĂM HSSV (09/01)"
    f_sub = fit_font(d, sub_txt, FONT_BOLD, W - 360, 58, max_size=40)
    draw_centered_text(d, sub_txt, W / 2, 184, f_sub, rgba(GOLD_BRIGHT))

    out_path = os.path.join(ASSETS_DIR, "sub_banner.png")
    img.save(out_path)
    return out_path, img.size


# ---------------------------------------------------------------------------
# 4. PILLAR WRAP (512 x 2048, RGB)
# ---------------------------------------------------------------------------
def build_pillar_wrap():
    W, H = 512, 2048
    img = Image.new("RGBA", (W, H), rgba(IVORY))
    d = ImageDraw.Draw(img)

    # Vertical structural borders
    d.rectangle([0, 0, 26, H], fill=rgba(OBSIDIAN))
    d.rectangle([W - 26, 0, W, H], fill=rgba(OBSIDIAN))
    d.rectangle([26, 0, 34, H], fill=rgba(GOLD))
    d.rectangle([W - 34, 0, W - 26, H], fill=rgba(GOLD))

    # Top header block
    d.rectangle([0, 0, W, 240], fill=rgba(OBSIDIAN))
    d.rectangle([0, 224, W, 248], fill=rgba(VERMILION))
    f_top = fit_font(d, "ONE UET", FONT_BOLD, W - 90, 80, max_size=76)
    draw_centered_text(d, "ONE UET", W / 2, 95, f_top, rgba(IVORY))
    f_yr = fit_font(d, "S-TECH STATION // 2027", FONT_MONO_BOLD, W - 80, 42, max_size=29)
    draw_centered_text(d, "S-TECH STATION // 2027", W / 2, 175, f_yr, rgba(GOLD_BRIGHT))

    # Technical calibration ruler ticks along left & right edges
    for y in range(280, 1760, 28):
        long_tick = ((y - 280) % 140 == 0)
        tl = 26 if long_tick else 13
        col = rgba(VERMILION) if long_tick else rgba(SLATE)
        d.line([(38, y), (38 + tl, y)], fill=col, width=3)
        d.line([(W - 38 - tl, y), (W - 38, y)], fill=col, width=3)

    # Central vertical golden PCB bus
    d.line([(W / 2 - 12, 260), (W / 2 - 12, 1780)], fill=rgba(GOLD), width=5)
    d.line([(W / 2 + 12, 260), (W / 2 + 12, 1780)], fill=rgba(GOLD), width=5)

    # 4 unified UET discipline modules (ZERO club names!)
    modules = [
        ("01", "CNTT & AI", TEAL),
        ("02", "VI MẠCH", GOLD),
        ("03", "ROBOTICS", VERMILION),
        ("04", "HÀNG KHÔNG", TEAL),
    ]
    start_y = 330
    gap = 355
    for idx, (num, label, accent) in enumerate(modules):
        y0 = start_y + idx * gap
        y1 = y0 + 250
        draw_chamfer_box(d, [64, y0, W - 64, y1], 28, fill=rgba(OBSIDIAN), outline=rgba(accent), width=6)
        # Number pill at top
        draw_chamfer_box(d, [W / 2 - 64, y0 - 24, W / 2 + 64, y0 + 34], 14, fill=rgba(accent), outline=rgba(OBSIDIAN), width=4)
        f_num = fit_font(d, num, FONT_MONO_BOLD, 96, 40, max_size=36)
        draw_centered_text(d, num, W / 2, y0 + 5, f_num, rgba(OBSIDIAN if accent != VERMILION else IVORY))
        # Label
        f_lbl = fit_font(d, label, FONT_BOLD, W - 180, 86, max_size=56)
        draw_centered_text(d, label, W / 2, y0 + 132, f_lbl, rgba(IVORY))
        # Bottom mini telemetry line
        f_sub = fit_font(d, "VNU-UET CORE", FONT_MONO_BOLD, W - 200, 32, max_size=24)
        draw_centered_text(d, "VNU-UET CORE", W / 2, y0 + 206, f_sub, rgba(GOLD_BRIGHT))

    # Bottom aerospace hazard stripe base
    d.rectangle([0, 1790, W, H], fill=rgba(OBSIDIAN))
    draw_hazard_stripes(img, [26, 1820, W - 26, 1945], stripe_w=28, col1=VERMILION, col2=IVORY)
    d = ImageDraw.Draw(img)
    d.rectangle([26, 1820, W - 26, 1945], outline=rgba(OBSIDIAN), width=6)
    f_ft = fit_font(d, "VNU-UET • 09/01/2027", FONT_BOLD, W - 90, 44, max_size=32)
    draw_centered_text(d, "VNU-UET • 09/01/2027", W / 2, 1995, f_ft, rgba(IVORY))

    out_path = os.path.join(ASSETS_DIR, "pillar_wrap.png")
    img.convert("RGB").save(out_path)
    return out_path, (W, H)


# ---------------------------------------------------------------------------
# 5. BACKDROP FINAL (3200 x 1680, RGB)
# ---------------------------------------------------------------------------
def build_backdrop_final():
    W, H = 3200, 1680
    src_path = os.path.join(ASSETS_DIR, "nb_backdrop_art.png")
    base = Image.open(src_path).convert("RGBA")
    # Clean proportional cover crop (zero aspect distortion)
    canvas = ImageOps.fit(base, (W, H), method=Image.Resampling.LANCZOS, centering=(0.5, 0.5))

    # Subtle architectural top telemetry strip (<= 8.8% height so art shines!)
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    bar_h = 136
    od.rectangle([0, 0, W, bar_h], fill=rgba(OBSIDIAN, 224))
    od.rectangle([0, bar_h - 10, W, bar_h - 4], fill=rgba(GOLD, 255))
    od.rectangle([0, bar_h - 4, W, bar_h + 2], fill=rgba(VERMILION, 255))

    # Subtle left/right aerospace edge framing ticks
    od.rectangle([0, bar_h, 18, H], fill=rgba(OBSIDIAN, 180))
    od.rectangle([W - 18, bar_h, W, H], fill=rgba(OBSIDIAN, 180))

    header_txt = "ONE UET • KỶ NGUYÊN MỚI HÒA LẠC • 77 NĂM NGÀY TRUYỀN THỐNG HSSV (09/01/1950 – 09/01/2027)"
    f_hdr = fit_font(od, header_txt, FONT_BOLD, W - 180, 74, max_size=56)
    draw_centered_text(od, header_txt, W / 2, bar_h / 2 - 4, f_hdr, rgba(IVORY))

    canvas = Image.alpha_composite(canvas, overlay)
    out_path = os.path.join(ASSETS_DIR, "backdrop_final.png")
    canvas.convert("RGB").save(out_path)
    return out_path, (W, H)


# ---------------------------------------------------------------------------
# 6. RIGHT INFO & QR ROADMAP PANEL (1024 x 2380, RGB) — 5 SV5T STATIONS
# ---------------------------------------------------------------------------
def build_right_info_qr():
    W, H = 1024, 2380
    img = Image.new("RGBA", (W, H), rgba(IVORY))
    d = ImageDraw.Draw(img)

    # Outer aerospace frame
    draw_chamfer_box(d, [18, 18, W - 18, H - 18], 36, fill=rgba(IVORY), outline=rgba(OBSIDIAN), width=14)
    draw_chamfer_box(d, [36, 36, W - 36, H - 36], 28, fill=None, outline=rgba(GOLD), width=4)

    # Header plate
    draw_chamfer_box(d, [46, 46, W - 46, 266], 24, fill=rgba(VERMILION), outline=rgba(OBSIDIAN), width=8)
    d.rectangle([46, 198, W - 46, 266], fill=rgba(OBSIDIAN))
    f_h1 = fit_font(d, "HỆ THỐNG 5 TRẠM SINH VIÊN 5 TỐT", FONT_BOLD, W - 136, 92, max_size=56)
    draw_centered_text(d, "HỆ THỐNG 5 TRẠM SINH VIÊN 5 TỐT", W / 2, 122, f_h1, rgba(IVORY), shadow=rgba(OBSIDIAN), shadow_offset=(3, 3))
    f_h2 = fit_font(d, "Đủ ≥ 2/5 dấu Hộ chiếu 5 Sao → Nhận quà ngay!", FONT_BOLD, W - 140, 44, max_size=33)
    draw_centered_text(d, "Đủ ≥ 2/5 dấu Hộ chiếu 5 Sao → Nhận quà ngay!", W / 2, 232, f_h2, rgba(GOLD_BRIGHT))

    # 5 SV5T Station cards (strictly mapped to 2 tables + front zone, ZERO club names)
    stations = [
        ("01", "HỌC TẬP TỐT", "Mê cung 1,2m • Micromouse • Xe dò line • UAV 1,5m", "BÀN 1 • GIẢI MÃ MÊ CUNG & KHÔNG GIAN BAY", TEAL),
        ("02", "THỂ LỰC TỐT", "Steady Hand 1,5m • Đèn LED đỏ & Còi (30 giây)", "BÀN 2 • KHÉO TAY & BỀN BỈ", VERMILION),
        ("03", "HỘI NHẬP TỐT", "Vòng quay Visa 8 ngôn ngữ • 45 thẻ & Bảng Code", "BÀN 2 • HỘ CHIẾU ĐA NGÔN NGỮ (0% ĐIỆN)", GOLD),
        ("04", "TÌNH NGUYỆN TỐT", "Robot 4-DOF • 3 Thùng rác mini • Lồng IoT", "BÀN 1 • CÁNH TAY ROBOT PHÂN LOẠI RÁC", TEAL),
        ("05", "ĐẠO ĐỨC TỐT & LAN TỎA", "Robot Nhện 4 chân • Đổi quà • Check-in & Bình chọn", "MẶT TIỀN & TRẠM QUÀ • HỘ CHIẾU 5 SAO", VERMILION),
    ]

    # Vertical connector bus behind station badges
    d.line([(146, 360), (146, 1360)], fill=rgba(GOLD), width=8)

    y_cursor = 296
    card_h = 208
    card_gap = 22
    for num, title, desc, meta, accent in stations:
        y0 = y_cursor
        y1 = y0 + card_h
        draw_chamfer_box(d, [58, y0, W - 58, y1], 22, fill=rgba(WHITE), outline=rgba(OBSIDIAN), width=6)
        d.rectangle([58, y0 + 22, 76, y1 - 22], fill=rgba(accent))
        draw_octagon(d, 146, (y0 + y1) / 2, 54, fill=rgba(OBSIDIAN), outline=rgba(accent), width=6)
        f_num = fit_font(d, num, FONT_MONO_BOLD, 80, 60, max_size=50)
        draw_centered_text(d, num, 146, (y0 + y1) / 2, f_num, rgba(IVORY))

        tx0 = 224
        max_tw = W - 78 - tx0
        f_meta = fit_font(d, meta, FONT_BOLD, max_tw, 30, max_size=24)
        draw_left_text(d, meta, tx0, y0 + 42, f_meta, rgba(VERMILION if accent == VERMILION else TEAL_DARK if accent == TEAL else UET_BLUE))

        f_t = fit_font(d, f"TRẠM {num} • {title}", FONT_BOLD, max_tw, 56, max_size=42)
        draw_left_text(d, f"TRẠM {num} • {title}", tx0, y0 + 100, f_t, rgba(OBSIDIAN))

        f_d = fit_font(d, desc, FONT_REG, max_tw, 42, max_size=30)
        draw_left_text(d, desc, tx0, y0 + 162, f_d, rgba(SLATE))

        y_cursor += card_h + card_gap

    # Bottom QR Voting Section (y = 1462..2328)
    qy0, qy1 = 1462, H - 52
    draw_chamfer_box(d, [58, qy0, W - 58, qy1], 28, fill=rgba(OBSIDIAN), outline=rgba(VERMILION), width=10)
    f_qtop = fit_font(d, "BÌNH CHỌN GIAN TRẠI UET S-TECH STATION", FONT_BOLD, W - 160, 50, max_size=36)
    draw_centered_text(d, "BÌNH CHỌN GIAN TRẠI UET S-TECH STATION", W / 2, qy0 + 54, f_qtop, rgba(GOLD_BRIGHT))

    # Crisp procedural QR box (536x536)
    qr_sz = 536
    qx0 = (W - qr_sz) / 2
    qy_box = qy0 + 98
    draw_chamfer_box(d, [qx0 - 18, qy_box - 18, qx0 + qr_sz + 18, qy_box + qr_sz + 18], 22, fill=rgba(IVORY), outline=rgba(GOLD), width=6)
    draw_crisp_qr(d, qx0, qy_box, qr_sz, seed_str="UET-S-TECH-STATION-2027-ONE-UET")

    # Bottom CTA button banner
    cta_y0 = qy_box + qr_sz + 32
    draw_chamfer_box(d, [86, cta_y0, W - 86, cta_y0 + 102], 20, fill=rgba(VERMILION), outline=rgba(IVORY), width=4)
    f_cta = fit_font(d, "QUÉT QR BÌNH CHỌN UET S-TECH STATION", FONT_BOLD, W - 210, 64, max_size=44)
    draw_centered_text(d, "QUÉT QR BÌNH CHỌN UET S-TECH STATION", W / 2, cta_y0 + 51, f_cta, rgba(IVORY))

    f_note = fit_font(d, "Đủ ≥ 2/5 dấu Hộ chiếu 5 Sao → Nhận quà tại Trạm 5!", FONT_BOLD, W - 180, 38, max_size=28)
    draw_centered_text(d, "Đủ ≥ 2/5 dấu Hộ chiếu 5 Sao → Nhận quà tại Trạm 5!", W / 2, cta_y0 + 132, f_note, rgba(TEAL))

    out_path = os.path.join(ASSETS_DIR, "right_info_qr.png")
    img.convert("RGB").save(out_path)
    return out_path, (W, H)


# ---------------------------------------------------------------------------
# 7 & 8. TABLE 1 & TABLE 2 FRONT SKIRTS (1600 x 880, RGB)
# ---------------------------------------------------------------------------
def build_table_front(filename, table_header, left_station, right_station, footer_txt):
    W, H = 1600, 880
    img = Image.new("RGBA", (W, H), rgba(OBSIDIAN))
    d = ImageDraw.Draw(img)

    # Subtle background technical grid
    for gx in range(80, W, 80):
        d.line([(gx, 160), (gx, H - 70)], fill=rgba(SLATE, 95), width=2)
    for gy in range(200, H - 70, 80):
        d.line([(20, gy), (W - 20, gy)], fill=rgba(SLATE, 95), width=2)

    d.rectangle([0, 0, W - 1, H - 1], outline=rgba(GOLD), width=10)

    # Top Vermilion Header Bar
    d.rectangle([10, 10, W - 10, 152], fill=rgba(VERMILION))
    d.rectangle([10, 144, W - 10, 156], fill=rgba(GOLD_BRIGHT))
    f_hdr = fit_font(d, table_header, FONT_BOLD, W - 120, 96, max_size=68)
    draw_centered_text(d, table_header, W / 2, 80, f_hdr, rgba(IVORY), shadow=rgba(OBSIDIAN), shadow_offset=(3, 4))

    # Two interactive zone panels side by side
    boxes = [
        (46, 190, 774, 782, left_station),
        (826, 190, 1554, 782, right_station),
    ]
    for x0, y0, x1, y1, st in boxes:
        num, st_header, st_name, subtitle, tag, accent, icon_fn = st
        pw = x1 - x0
        draw_chamfer_box(d, [x0, y0, x1, y1], 32, fill=rgba(OBSIDIAN_LIGHT), outline=rgba(accent), width=7)
        # Station number pill
        draw_chamfer_box(d, [x0 + 22, y0 + 20, x0 + 150, y0 + 104], 16, fill=rgba(accent), outline=rgba(OBSIDIAN), width=4)
        f_num = fit_font(d, num, FONT_MONO_BOLD, 100, 64, max_size=54)
        draw_centered_text(d, num, x0 + 86, y0 + 62, f_num, rgba(OBSIDIAN if accent != VERMILION else IVORY))

        # SV5T criterion tag badge on upper right
        draw_chamfer_box(d, [x1 - 340, y0 + 30, x1 - 24, y0 + 96], 14, fill=rgba(OBSIDIAN), outline=rgba(GOLD), width=3)
        f_tag = fit_font(d, tag, FONT_BOLD, 290, 42, max_size=27)
        draw_centered_text(d, tag, x1 - 182, y0 + 63, f_tag, rgba(GOLD_BRIGHT))

        # Vector mini-icon centered
        icx = (x0 + x1) / 2
        icy = y0 + 218
        draw_octagon(d, icx, icy, 88, fill=rgba(IVORY), outline=rgba(accent), width=6)
        icon_fn(d, icx, icy, 144)

        # Station title (e.g. TRẠM 1 • HỌC TẬP TỐT)
        f_sh = fit_font(d, st_header, FONT_BOLD, pw - 56, 54, max_size=40)
        draw_centered_text(d, st_header, icx, y0 + 356, f_sh, rgba(TEAL if accent == TEAL else GOLD_BRIGHT))

        # Activity title (e.g. GIẢI MÃ MÊ CUNG & KHÔNG GIAN BAY)
        f_sn = fit_font(d, st_name, FONT_BOLD, pw - 52, 56, max_size=39)
        draw_centered_text(d, st_name, icx, y0 + 422, f_sn, rgba(IVORY))

        # Divider PCB line
        draw_pcb_trace(d, [(x0 + 76, y0 + 474), (x1 - 76, y0 + 474)], rgba(GOLD), width=4, pad_r=7, pad_fill=rgba(OBSIDIAN_LIGHT))

        # Equipment subtitle
        f_sub = fit_font(d, subtitle, FONT_REG, pw - 56, 48, max_size=31)
        draw_centered_text(d, subtitle, icx, y0 + 530, f_sub, rgba(GOLD_BRIGHT))

    # Bottom technical bar
    d.rectangle([10, H - 72, W - 10, H - 10], fill=rgba(SLATE))
    f_ft = fit_font(d, footer_txt, FONT_MONO_BOLD, W - 120, 40, max_size=30)
    draw_centered_text(d, footer_txt, W / 2, H - 41, f_ft, rgba(IVORY))

    out_path = os.path.join(ASSETS_DIR, filename)
    img.convert("RGB").save(out_path)
    return out_path, (W, H)


def draw_icon_steady_hand(draw, cx, cy, s):
    """Crisp vector Steady Hand wire-loop & buzzer icon."""
    # Base board
    draw_chamfer_box(draw, [cx - s * 0.34, cy + s * 0.16, cx + s * 0.34, cy + s * 0.30], s * 0.03, fill=rgba(OBSIDIAN), outline=rgba(GOLD), width=3)
    # Wave copper wire
    pts = [
        (cx - s * 0.26, cy + s * 0.16),
        (cx - s * 0.24, cy - s * 0.14),
        (cx - s * 0.08, cy - s * 0.22),
        (cx + s * 0.02, cy + s * 0.02),
        (cx + s * 0.16, cy - s * 0.18),
        (cx + s * 0.26, cy + s * 0.16),
    ]
    draw.line(pts, fill=rgba(GOLD_BRIGHT), width=max(6, int(s * 0.045)), joint="curve")
    # Wand loop
    lx, ly = cx - s * 0.04, cy - s * 0.12
    lr = s * 0.075
    draw.ellipse([lx - lr, ly - lr, lx + lr, ly + lr], outline=rgba(VERMILION), width=max(5, int(s * 0.035)))
    draw.line([(lx, ly + lr), (lx + s * 0.08, ly + s * 0.24)], fill=rgba(TEAL), width=max(6, int(s * 0.04)))
    # LED indicator on base
    draw.ellipse([cx + s * 0.18, cy + s * 0.18, cx + s * 0.26, cy + s * 0.26], fill=rgba(VERMILION))


def draw_icon_globe_code(draw, cx, cy, s):
    """Crisp vector 8-Language Wheel x Code icon."""
    r = s * 0.30
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=rgba(UET_BLUE), outline=rgba(GOLD_BRIGHT), width=max(4, int(s * 0.028)))
    # 8 wheel segments
    for i in range(8):
        ang = math.radians(i * 45)
        draw.line([(cx, cy), (cx + r * math.cos(ang), cy + r * math.sin(ang))], fill=rgba(TEAL), width=max(2, int(s * 0.015)))
    # Center code badge
    cr = r * 0.52
    draw_chamfer_box(draw, [cx - cr, cy - cr * 0.72, cx + cr, cy + cr * 0.72], cr * 0.22, fill=rgba(OBSIDIAN), outline=rgba(VERMILION), width=max(3, int(s * 0.02)))
    f_c = fit_font(draw, "</>", FONT_MONO_BOLD, cr * 1.6, cr * 1.1, max_size=int(s * 0.22))
    draw_centered_text(draw, "</>", cx, cy, f_c, rgba(GOLD_BRIGHT))


# ---------------------------------------------------------------------------
# 9. REWARD BOX (1024 x 1024, RGB)
# ---------------------------------------------------------------------------
def build_reward_box():
    W, H = 1024, 1024
    img = Image.new("RGBA", (W, H), rgba(IVORY))
    d = ImageDraw.Draw(img)

    # Outer dark armored crate frame
    d.rectangle([0, 0, W, H], fill=rgba(OBSIDIAN))
    draw_chamfer_box(d, [32, 32, W - 32, H - 32], 42, fill=rgba(IVORY), outline=rgba(GOLD), width=8)

    # Top & Bottom aerospace hazard stripes
    draw_hazard_stripes(img, [64, 62, W - 64, 152], stripe_w=30, col1=VERMILION, col2=IVORY)
    draw_hazard_stripes(img, [64, H - 152, W - 64, H - 62], stripe_w=30, col1=VERMILION, col2=IVORY)
    d = ImageDraw.Draw(img)
    d.rectangle([64, 62, W - 64, 152], outline=rgba(OBSIDIAN), width=6)
    d.rectangle([64, H - 152, W - 64, H - 62], outline=rgba(OBSIDIAN), width=6)

    # Metallic golden crate clasps at top
    for lx in (230, W - 230):
        draw_chamfer_box(d, [lx - 48, 30, lx + 48, 178], 14, fill=rgba(GOLD), outline=rgba(OBSIDIAN), width=6)
        d.rectangle([lx - 22, 72, lx + 22, 136], fill=rgba(OBSIDIAN))

    # Central lock / supply emblem
    draw_octagon(d, W / 2, 266, 78, fill=rgba(OBSIDIAN), outline=rgba(GOLD_BRIGHT), width=6)
    draw_star(d, W / 2, 266, 46, 20, fill=rgba(GOLD_BRIGHT), outline=rgba(VERMILION), width=3)

    # Main stencil cargo nameplate
    draw_chamfer_box(d, [84, 378, W - 84, 718], 34, fill=rgba(OBSIDIAN), outline=rgba(VERMILION), width=9)
    draw_chamfer_box(d, [104, 398, W - 104, 698], 24, fill=rgba(OBSIDIAN_LIGHT), outline=rgba(GOLD), width=4)

    f_main = fit_font(d, "TRẠM 5 • HỘP QUÀ", FONT_BOLD, W - 240, 108, max_size=82)
    draw_centered_text(d, "TRẠM 5 • HỘP QUÀ", W / 2, 466, f_main, rgba(IVORY), shadow=rgba(BLACK), shadow_offset=(4, 5))

    f_main2 = fit_font(d, "KHÔNG GIAN", FONT_BOLD, W - 260, 88, max_size=72)
    draw_centered_text(d, "KHÔNG GIAN", W / 2, 550, f_main2, rgba(GOLD_BRIGHT), shadow=rgba(BLACK), shadow_offset=(3, 4))

    d.line([(160, 606), (W - 160, 606)], fill=rgba(VERMILION), width=6)

    f_sub = fit_font(d, "ĐỔI HỘ CHIẾU 5 SAO (≥ 2/5 DẤU) • ONE UET", FONT_BOLD, W - 236, 56, max_size=36)
    draw_centered_text(d, "ĐỔI HỘ CHIẾU 5 SAO (≥ 2/5 DẤU) • ONE UET", W / 2, 654, f_sub, rgba(IVORY))

    # Technical cargo stamp below plate
    f_code = fit_font(d, "UET S-TECH STATION // SV5T-2027 • VNU-UET", FONT_MONO_BOLD, W - 190, 46, max_size=32)
    draw_centered_text(d, "UET S-TECH STATION // SV5T-2027 • VNU-UET", W / 2, 792, f_code, rgba(OBSIDIAN))

    # Teal status bar dots
    for i in range(5):
        bx = W / 2 - 100 + i * 50
        d.ellipse([bx - 10, 826, bx + 10, 846], fill=rgba(TEAL if i < 4 else VERMILION), outline=rgba(OBSIDIAN), width=2)

    out_path = os.path.join(ASSETS_DIR, "reward_box.png")
    img.convert("RGB").save(out_path)
    return out_path, (W, H)


# ---------------------------------------------------------------------------
# 10. CHECK-IN FRAME (1280 x 2048, RGBA — 100% transparent center cutout!)
# ---------------------------------------------------------------------------
def build_checkin_frame():
    W, H = 1280, 2048
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    # Sturdy dual vertical legs & base feet (y = 1600..2038) — transparent center between legs!
    for lx0, lx1 in [(136, 224), (W - 224, W - 136)]:
        d.rectangle([lx0, 1590, lx1, 1978], fill=rgba(OBSIDIAN), outline=rgba(GOLD), width=5)
        d.rectangle([lx0 + 26, 1610, lx1 - 26, 1968], fill=rgba(VERMILION))
        # Weighted base foot
        fcx = (lx0 + lx1) / 2
        draw_chamfer_box(d, [fcx - 106, 1966, fcx + 106, 2036], 18, fill=rgba(OBSIDIAN), outline=rgba(GOLD_BRIGHT), width=6)

    # Main upper spacecraft viewport body (x = 24..1256, y = 20..1640)
    draw_chamfer_box(d, [24, 20, W - 24, 1640], 56, fill=rgba(IVORY), outline=rgba(OBSIDIAN), width=16)
    draw_chamfer_box(d, [46, 42, W - 46, 1618], 44, fill=rgba(IVORY), outline=rgba(GOLD), width=5)

    # Vermilion aerospace corner clamps
    clamp_coords = [
        (36, 32, 166, 118),
        (W - 166, 32, W - 36, 118),
        (36, 1522, 166, 1608),
        (W - 166, 1522, W - 36, 1608),
    ]
    for box in clamp_coords:
        draw_chamfer_box(d, box, 18, fill=rgba(VERMILION), outline=rgba(OBSIDIAN), width=5)

    # Top header bar (y = 54..220)
    draw_chamfer_box(d, [112, 56, W - 112, 214], 26, fill=rgba(OBSIDIAN), outline=rgba(VERMILION), width=6)
    f_top = fit_font(d, "KỶ NIỆM 77 NĂM NGÀY TRUYỀN THỐNG HSSV (09/01)", FONT_BOLD, W - 270, 68, max_size=42)
    draw_centered_text(d, "KỶ NIỆM 77 NĂM NGÀY TRUYỀN THỐNG HSSV (09/01)", W / 2, 110, f_top, rgba(IVORY))
    f_subt = fit_font(d, "09/01/1950 – 09/01/2027  //  S-CREATIVE ZONE", FONT_MONO_BOLD, W - 340, 38, max_size=28)
    draw_centered_text(d, "09/01/1950 – 09/01/2027  //  S-CREATIVE ZONE", W / 2, 174, f_subt, rgba(TEAL))

    # Inner window bezel frame around transparent cutout (x = 130..1150, y = 260..1180)
    draw_chamfer_box(d, [108, 238, 1172, 1202], 32, fill=rgba(OBSIDIAN), outline=rgba(GOLD), width=6)

    # Bottom Industrial Console Panel (y = 1226..1602)
    draw_chamfer_box(d, [96, 1226, W - 96, 1594], 30, fill=rgba(OBSIDIAN), outline=rgba(GOLD), width=7)
    # Upper console strip: UET S-TECH STATION • #ONEUET
    draw_chamfer_box(d, [126, 1252, W - 126, 1378], 20, fill=rgba(VERMILION), outline=rgba(OBSIDIAN), width=4)
    f_brand = fit_font(d, "UET S-TECH STATION • #ONEUET", FONT_BOLD, W - 290, 86, max_size=62)
    draw_centered_text(d, "UET S-TECH STATION • #ONEUET", W / 2, 1315, f_brand, rgba(IVORY), shadow=rgba(OBSIDIAN), shadow_offset=(3, 4))

    # Industrial buttons + telemetry switches row (y = 1404..1486)
    # Left status bar
    draw_chamfer_box(d, [144, 1412, 460, 1478], 12, fill=rgba(OBSIDIAN_LIGHT), outline=rgba(TEAL), width=4)
    f_st = fit_font(d, "STATUS: READY", FONT_MONO_BOLD, 280, 42, max_size=30)
    draw_centered_text(d, "STATUS: READY", 302, 1445, f_st, rgba(TEAL))

    # Center control buttons (Vermilion, Gold, Teal)
    btn_specs = [(548, VERMILION), (640, GOLD_BRIGHT), (732, TEAL)]
    for bx, bcol in btn_specs:
        draw_chamfer_box(d, [bx - 34, 1412, bx + 34, 1478], 12, fill=rgba(bcol), outline=rgba(IVORY), width=4)

    # Right UET telemetry tag
    draw_chamfer_box(d, [820, 1412, W - 144, 1478], 12, fill=rgba(OBSIDIAN_LIGHT), outline=rgba(GOLD), width=4)
    f_rc = fit_font(d, "CREW CAM // 01", FONT_MONO_BOLD, 280, 42, max_size=30)
    draw_centered_text(d, "CREW CAM // 01", (820 + W - 144) / 2, 1445, f_rc, rgba(GOLD_BRIGHT))

    # Bottom university name
    f_uni = fit_font(d, "TRƯỜNG ĐẠI HỌC CÔNG NGHỆ – ĐHQGHN", FONT_BOLD, W - 260, 56, max_size=40)
    draw_centered_text(d, "TRƯỜNG ĐẠI HỌC CÔNG NGHỆ – ĐHQGHN", W / 2, 1538, f_uni, rgba(IVORY))

    # PUNCH 100% TRANSPARENT VIEWPORT WINDOW (x = 130..1150, y = 260..1180)
    mask = Image.new("L", (W, H), 255)
    md = ImageDraw.Draw(mask)
    md.polygon(chamfer_poly(130, 260, 1150, 1180, 22), fill=0)
    # Apply transparent cutout strictly to the alpha channel
    r, g, b, a = img.split()
    a_cut = Image.composite(a, Image.new("L", (W, H), 0), mask)
    img = Image.merge("RGBA", (r, g, b, a_cut))

    out_path = os.path.join(ASSETS_DIR, "checkin_frame.png")
    img.save(out_path)
    return out_path, (W, H)


# ---------------------------------------------------------------------------
# 11. STANDEE LEFT & RIGHT (900 x 1800, RGBA)
# ---------------------------------------------------------------------------
def build_standee(src_filename, out_filename, title, subtitle, accent_col):
    W, H = 900, 1800
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))

    src_path = os.path.join(ASSETS_DIR, src_filename)
    cutout = extract_character_cutout(src_path)

    # Fit character cleanly in upper 81% (leave room for crisp nameplate at foot)
    max_cw, max_ch = W - 76, 1420
    scale = min(max_cw / cutout.width, max_ch / cutout.height)
    nw, nh = int(cutout.width * scale), int(cutout.height * scale)
    cutout_rs = cutout.resize((nw, nh), Image.Resampling.LANCZOS)

    # Pad into temp canvas to apply clean 9px ceramic-ivory die-cut outline
    pad = 24
    padded = Image.new("RGBA", (nw + pad * 2, nh + pad * 2), (0, 0, 0, 0))
    padded.paste(cutout_rs, (pad, pad), cutout_rs)
    outlined = add_diecut_outline(padded, border_px=9, outer_line_px=4, border_color=IVORY, outer_color=OBSIDIAN)

    cx = (W - outlined.width) // 2
    cy = 1488 - outlined.height  # Feet rest directly on top of nameplate
    cy = max(18, cy)
    canvas.alpha_composite(outlined, (cx, cy))

    # Crisp aerospace nameplate pedestal at bottom (y = 1470..1766)
    d = ImageDraw.Draw(canvas)
    draw_chamfer_box(d, [46, 1468, W - 46, 1766], 34, fill=rgba(OBSIDIAN), outline=rgba(accent_col), width=10)
    draw_chamfer_box(d, [66, 1488, W - 66, 1746], 24, fill=rgba(OBSIDIAN_LIGHT), outline=rgba(GOLD), width=4)

    # Accent top bar on nameplate
    d.rectangle([160, 1468, W - 160, 1484], fill=rgba(accent_col))

    f_t = fit_font(d, title, FONT_BOLD, W - 170, 96, max_size=76)
    draw_centered_text(d, title, W / 2, 1574, f_t, rgba(IVORY), shadow=rgba(BLACK), shadow_offset=(3, 4))

    d.line([(130, 1642), (W - 130, 1642)], fill=rgba(accent_col), width=5)

    f_s = fit_font(d, subtitle, FONT_BOLD, W - 180, 62, max_size=44)
    draw_centered_text(d, subtitle, W / 2, 1694, f_s, rgba(GOLD_BRIGHT))

    out_path = os.path.join(ASSETS_DIR, out_filename)
    canvas.save(out_path)
    return out_path, (W, H)


# ---------------------------------------------------------------------------
# 12A. HANDHELD PROP ICONS (prop_icon_0..5.png, 512 x 512, RGBA)
# ---------------------------------------------------------------------------
def build_prop_icons():
    specs = [
        ("prop_icon_0.png", draw_icon_chip),
        ("prop_icon_1.png", draw_icon_uav),
        ("prop_icon_2.png", draw_icon_telescope),
        ("prop_icon_3.png", draw_icon_robot_arm),
        ("prop_icon_4.png", draw_icon_satellite),
        ("prop_icon_5.png", draw_icon_micromouse),
    ]
    outputs = []
    for fname, fn in specs:
        # Render at 2x (1024x1024) for razor-sharp supersampling
        S = 1024
        raw = Image.new("RGBA", (S, S), (0, 0, 0, 0))
        d = ImageDraw.Draw(raw)
        y_center = S * 0.43 if fname == "prop_icon_4.png" else S / 2
        fn(d, S / 2, y_center, S * 0.84)
        outlined = add_diecut_outline(raw, border_px=26, outer_line_px=9, border_color=IVORY, outer_color=OBSIDIAN)
        final = outlined.resize((512, 512), Image.Resampling.LANCZOS)
        out_path = os.path.join(ASSETS_DIR, fname)
        final.save(out_path)
        outputs.append((fname, (512, 512)))
    return outputs


# ---------------------------------------------------------------------------
# 12B. HANDHELD HASHTAG SIGNS (prop_sign_0..5.png, 640 x 240, RGBA)
# ---------------------------------------------------------------------------
def build_prop_signs():
    specs = [
        ("prop_sign_0.png", "#ONEUET", VERMILION, IVORY, GOLD_BRIGHT),
        ("prop_sign_1.png", "#STECHSTATION", OBSIDIAN, GOLD_BRIGHT, TEAL),
        ("prop_sign_2.png", "#UET2027", OBSIDIAN, IVORY, VERMILION),
        ("prop_sign_3.png", "RUN FUTURE()", OBSIDIAN, TEAL, GOLD),
        ("prop_sign_4.png", "SINH VIÊN 5 TỐT", VERMILION, IVORY, GOLD_BRIGHT),
        ("prop_sign_5.png", "KỶ NGUYÊN HÒA LẠC", OBSIDIAN, IVORY, GOLD),
    ]
    outputs = []
    for fname, text, bg, fg, accent in specs:
        W, H = 1280, 480
        raw = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(raw)
        # Chamfered control-panel plaque
        draw_chamfer_box(d, [52, 52, W - 52, H - 52], 56, fill=rgba(bg), outline=rgba(accent), width=14)
        # Side telemetry accent bars
        d.rectangle([108, H / 2 - 44, 126, H / 2 + 44], fill=rgba(accent))
        d.rectangle([W - 126, H / 2 - 44, W - 108, H / 2 + 44], fill=rgba(accent))

        font_path = FONT_MONO_BOLD if "RUN" in text else FONT_BOLD
        f = fit_font(d, text, font_path, W - 320, 180, max_size=118)
        draw_centered_text(d, text, W / 2, H / 2 - 4, f, rgba(fg), shadow=rgba(BLACK), shadow_offset=(4, 5))

        outlined = add_diecut_outline(raw, border_px=24, outer_line_px=8, border_color=IVORY, outer_color=OBSIDIAN)
        final = outlined.resize((640, 240), Image.Resampling.LANCZOS)
        out_path = os.path.join(ASSETS_DIR, fname)
        final.save(out_path)
        outputs.append((fname, (640, 240)))
    return outputs


# ---------------------------------------------------------------------------
# 12C. HANDHELD MISSION PATCH BADGES (prop_badge_0..7.png, 512 x 512, RGBA)
# ---------------------------------------------------------------------------
def draw_mini_emblem(draw, kind, cx, cy, s, accent):
    if kind == "ai":
        # Neural network nodes
        nodes = [
            (cx - s * 0.22, cy - s * 0.14), (cx - s * 0.22, cy + s * 0.14),
            (cx, cy - s * 0.22), (cx, cy), (cx, cy + s * 0.22),
            (cx + s * 0.22, cy - s * 0.14), (cx + s * 0.22, cy + s * 0.14),
        ]
        edges = [(0, 2), (0, 3), (1, 3), (1, 4), (2, 5), (3, 5), (3, 6), (4, 6)]
        for a, b in edges:
            draw.line([nodes[a], nodes[b]], fill=rgba(GOLD_BRIGHT), width=8)
        for nx, ny in nodes:
            draw.ellipse([nx - 18, ny - 18, nx + 18, ny + 18], fill=rgba(accent), outline=rgba(IVORY), width=5)
    elif kind == "chip":
        draw_icon_chip(draw, cx, cy, s * 0.92)
    elif kind == "robotics":
        draw_icon_robot_arm(draw, cx, cy, s * 0.88)
    elif kind == "aero":
        # Delta-wing orbital arrow + ring
        pts = [(cx, cy - s * 0.28), (cx + s * 0.24, cy + s * 0.22), (cx, cy + s * 0.08), (cx - s * 0.24, cy + s * 0.22)]
        draw.polygon(pts, fill=rgba(VERMILION), outline=rgba(IVORY))
        draw.arc([cx - s * 0.30, cy - s * 0.12, cx + s * 0.30, cy + s * 0.16], 180, 360, fill=rgba(GOLD_BRIGHT), width=8)
    elif kind == "nano":
        # Atomic orbits
        r = s * 0.28
        draw.ellipse([cx - r, cy - r * 0.42, cx + r, cy + r * 0.42], outline=rgba(TEAL), width=8)
        draw.ellipse([cx - r * 0.42, cy - r, cx + r * 0.42, cy + r], outline=rgba(GOLD_BRIGHT), width=8)
        draw.ellipse([cx - 24, cy - 24, cx + 24, cy + 24], fill=rgba(VERMILION), outline=rgba(IVORY), width=5)
    elif kind == "auto":
        # Precision gear + wave
        r = s * 0.22
        for i in range(8):
            ang = math.radians(i * 45)
            tx = cx + (r + 18) * math.cos(ang)
            ty = cy + (r + 18) * math.sin(ang)
            draw.ellipse([tx - 16, ty - 16, tx + 16, ty + 16], fill=rgba(GOLD))
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=rgba(GOLD_BRIGHT), outline=rgba(OBSIDIAN), width=8)
        draw.ellipse([cx - r * 0.45, cy - r * 0.45, cx + r * 0.45, cy + r * 0.45], fill=rgba(OBSIDIAN), outline=rgba(TEAL), width=6)
    elif kind == "crew1":
        # Astronaut helmet silhouette
        r = s * 0.24
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=rgba(IVORY), outline=rgba(OBSIDIAN), width=8)
        draw_chamfer_box(draw, [cx - r * 0.72, cy - r * 0.46, cx + r * 0.72, cy + r * 0.34], 26, fill=rgba(TEAL), outline=rgba(OBSIDIAN), width=6)
        draw.arc([cx - r * 0.50, cy - r * 0.30, cx + r * 0.15, cy + r * 0.10], 190, 310, fill=rgba(WHITE), width=8)
    elif kind == "crew2":
        # Mission star + telemetry orbit
        draw.ellipse([cx - s * 0.26, cy - s * 0.26, cx + s * 0.26, cy + s * 0.26], outline=rgba(TEAL), width=8)
        draw_star(draw, cx, cy, s * 0.22, s * 0.095, fill=rgba(GOLD_BRIGHT), outline=rgba(VERMILION), width=6)


def build_prop_badges():
    specs = [
        ("prop_badge_0.png", "CNTT & AI", "ai", TEAL),
        ("prop_badge_1.png", "VI MẠCH", "chip", GOLD),
        ("prop_badge_2.png", "ROBOTICS", "robotics", VERMILION),
        ("prop_badge_3.png", "HÀNG KHÔNG", "aero", VERMILION),
        ("prop_badge_4.png", "VẬT LÝ NANO", "nano", TEAL),
        ("prop_badge_5.png", "TỰ ĐỘNG HÓA", "auto", GOLD),
        ("prop_badge_6.png", "CREW • 01", "crew1", VERMILION),
        ("prop_badge_7.png", "CREW • 02", "crew2", TEAL),
    ]
    outputs = []
    for fname, label, kind, accent in specs:
        S = 1024
        raw = Image.new("RGBA", (S, S), (0, 0, 0, 0))
        d = ImageDraw.Draw(raw)

        # Octagonal aerospace mission patch
        draw_octagon(d, S / 2, S / 2, 420, fill=rgba(OBSIDIAN), outline=rgba(accent), width=18)
        draw_octagon(d, S / 2, S / 2, 378, fill=rgba(OBSIDIAN_LIGHT), outline=rgba(GOLD), width=6)

        # Top eyebrow
        f_top = fit_font(d, "ONE UET", FONT_MONO_BOLD, 340, 52, max_size=46)
        draw_centered_text(d, "ONE UET", S / 2, 200, f_top, rgba(GOLD_BRIGHT))

        # Center vector emblem
        draw_mini_emblem(d, kind, S / 2, 446, 390, accent)

        # Bottom crisp ribbon banner for Vietnamese discipline title
        draw_chamfer_box(d, [116, 650, S - 116, 804], 28, fill=rgba(accent), outline=rgba(OBSIDIAN), width=10)
        txt_col = OBSIDIAN if accent == GOLD else IVORY
        f_lbl = fit_font(d, label, FONT_BOLD, S - 280, 108, max_size=82)
        draw_centered_text(d, label, S / 2, 727, f_lbl, rgba(txt_col))

        outlined = add_diecut_outline(raw, border_px=24, outer_line_px=8, border_color=IVORY, outer_color=OBSIDIAN)
        final = outlined.resize((512, 512), Image.Resampling.LANCZOS)
        out_path = os.path.join(ASSETS_DIR, fname)
        final.save(out_path)
        outputs.append((fname, (512, 512)))
    return outputs


# ---------------------------------------------------------------------------
# 13. NEW DOCS PROP TEXTURES (5 FILES)
# ---------------------------------------------------------------------------
def build_visa_wheel_8lang():
    """800x800 RGBA circular 8-language Visa Wheel (transparent outside circle)."""
    S = 1600  # 2x supersampled
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    cx, cy = S // 2, S // 2
    r_outer = 768
    r_rim = 720
    r_hub = 198

    # Outer obsidian bezel + copper-gold ring
    d.ellipse([cx - r_outer, cy - r_outer, cx + r_outer, cy + r_outer], fill=rgba(OBSIDIAN))
    d.ellipse([cx - r_rim - 14, cy - r_rim - 14, cx + r_rim + 14, cy + r_rim + 14], fill=rgba(GOLD_BRIGHT))
    d.ellipse([cx - r_rim, cy - r_rim, cx + r_rim, cy + r_rim], fill=rgba(IVORY))

    slices = [
        ("ANH", VERMILION, IVORY),
        ("NHẬT", OBSIDIAN, GOLD_BRIGHT),
        ("HÀN", TEAL, OBSIDIAN),
        ("TRUNG", GOLD, OBSIDIAN),
        ("PHÁP", UET_BLUE, IVORY),
        ("ĐỨC", VERMILION, IVORY),
        ("TÂY BAN NHA", OBSIDIAN, IVORY),
        ("NGA", TEAL, OBSIDIAN),
    ]

    for i, (label, bg, fg) in enumerate(slices):
        a0 = -90 + i * 45
        a1 = a0 + 45
        d.pieslice([cx - r_rim, cy - r_rim, cx + r_rim, cy + r_rim], a0, a1, fill=rgba(bg), outline=rgba(IVORY), width=10)

        # Render rotated radial label crisply onto temporary canvas
        mid_deg = (a0 + a1) / 2.0
        mid_rad = math.radians(mid_deg)
        dist = 472 if len(label) <= 6 else 486
        lx = cx + dist * math.cos(mid_rad)
        ly = cy + dist * math.sin(mid_rad)

        # Create crisp label strip and rotate perpendicular to spoke (tangential or radial)
        tw_box, th_box = 420, 120
        lbl_img = Image.new("RGBA", (tw_box, th_box), (0, 0, 0, 0))
        ld = ImageDraw.Draw(lbl_img)
        f_sz = 58 if len(label) <= 5 else (44 if len(label) <= 8 else 38)
        f_lbl = fit_font(ld, label, FONT_BOLD, tw_box - 24, th_box - 20, max_size=f_sz)
        draw_centered_text(ld, label, tw_box / 2, th_box / 2, f_lbl, rgba(fg))

        # Radial outward orientation (flip bottom-left slices so always upright-readable)
        rot_angle = -mid_deg
        if 90 < (mid_deg % 360) < 270:
            rot_angle += 180
        rot = lbl_img.rotate(rot_angle, resample=Image.Resampling.BICUBIC, expand=True)
        img.alpha_composite(rot, (int(lx - rot.width / 2), int(ly - rot.height / 2)))

        # Decorative outer brass peg on rim divider
        a0_rad = math.radians(a0)
        px = cx + (r_rim + 22) * math.cos(a0_rad)
        py = cy + (r_rim + 22) * math.sin(a0_rad)
        d.ellipse([px - 16, py - 16, px + 16, py + 16], fill=rgba(IVORY), outline=rgba(OBSIDIAN), width=5)

    # Center UET hub
    d = ImageDraw.Draw(img)
    d.ellipse([cx - r_hub - 14, cy - r_hub - 14, cx + r_hub + 14, cy + r_hub + 14], fill=rgba(OBSIDIAN))
    d.ellipse([cx - r_hub, cy - r_hub, cx + r_hub, cy + r_hub], fill=rgba(IVORY), outline=rgba(GOLD_BRIGHT), width=14)
    f_hub = fit_font(d, "UET", FONT_BOLD, 250, 140, max_size=120)
    draw_centered_text(d, "UET", cx, cy - 26, f_hub, rgba(UET_BLUE))
    f_hsub = fit_font(d, "VISA 8NN", FONT_MONO_BOLD, 240, 58, max_size=46)
    draw_centered_text(d, "VISA 8NN", cx, cy + 74, f_hsub, rgba(VERMILION))

    final = img.resize((800, 800), Image.Resampling.LANCZOS)
    out_path = os.path.join(ASSETS_DIR, "visa_wheel_8lang.png")
    final.save(out_path)
    return out_path, (800, 800)


def build_lang_vs_code_board():
    """640x860 RGB tabletop standee board: NGÔN NGỮ THẾ GIỚI × NGÔN NGỮ LẬP TRÌNH."""
    W, H = 640, 860
    img = Image.new("RGBA", (W, H), rgba(IVORY))
    d = ImageDraw.Draw(img)

    draw_chamfer_box(d, [12, 12, W - 12, H - 12], 24, fill=rgba(IVORY), outline=rgba(OBSIDIAN), width=10)
    draw_chamfer_box(d, [24, 24, W - 24, H - 24], 18, fill=None, outline=rgba(GOLD), width=3)

    # Header
    draw_chamfer_box(d, [32, 32, W - 32, 168], 16, fill=rgba(OBSIDIAN), outline=rgba(VERMILION), width=5)
    f_t1 = fit_font(d, "NGÔN NGỮ THẾ GIỚI", FONT_BOLD, W - 104, 48, max_size=38)
    draw_centered_text(d, "NGÔN NGỮ THẾ GIỚI", W / 2, 68, f_t1, rgba(GOLD_BRIGHT))
    f_t2 = fit_font(d, "× NGÔN NGỮ LẬP TRÌNH", FONT_BOLD, W - 104, 44, max_size=34)
    draw_centered_text(d, "× NGÔN NGỮ LẬP TRÌNH", W / 2, 114, f_t2, rgba(IVORY))
    f_t3 = fit_font(d, "TRẠM 3 • HỘI NHẬP TỐT • 0% ĐIỆN", FONT_MONO_BOLD, W - 120, 26, max_size=20)
    draw_centered_text(d, "TRẠM 3 • HỘI NHẬP TỐT • 0% ĐIỆN", W / 2, 148, f_t3, rgba(TEAL))

    # Code pair challenge cards
    pairs = [
        ("\"Never give up\"", "while(!success) { tryAgain(); }", VERMILION),
        ("\"Hello 09/01!\"", "print(\"ONE UET 2027\")", TEAL),
        ("\"Think Future\"", "if(uet) return innovate();", GOLD),
    ]
    y_c = 184
    for quote, code, accent in pairs:
        draw_chamfer_box(d, [38, y_c, W - 38, y_c + 98], 14, fill=rgba(OBSIDIAN_LIGHT), outline=rgba(accent), width=4)
        f_q = fit_font(d, quote, FONT_BOLD, W - 116, 34, max_size=29)
        draw_centered_text(d, quote, W / 2, y_c + 28, f_q, rgba(IVORY))
        f_cd = fit_font(d, code, FONT_MONO_BOLD, W - 104, 32, max_size=25)
        draw_centered_text(d, code, W / 2, y_c + 70, f_cd, rgba(TEAL if accent != GOLD else GOLD_BRIGHT))
        y_c += 112

    # 8 International greetings grid (2 cols x 4 rows)
    f_sec = fit_font(d, "8 LỜI CHÀO NGÀY TRUYỀN THỐNG 09/01", FONT_BOLD, W - 96, 32, max_size=24)
    draw_centered_text(d, "8 LỜI CHÀO NGÀY TRUYỀN THỐNG 09/01", W / 2, 544, f_sec, rgba(OBSIDIAN))

    greetings = [
        ("ANH", "Hello!", VERMILION),
        ("NHẬT", "Konnichiwa!", UET_BLUE),
        ("HÀN", "Annyeong!", TEAL_DARK),
        ("TRUNG", "Ni Hao!", VERMILION),
        ("PHÁP", "Bonjour!", UET_BLUE),
        ("ĐỨC", "Hallo!", OBSIDIAN),
        ("TBN", "¡Hola!", VERMILION),
        ("NGA", "Privet!", TEAL_DARK),
    ]
    gx_cols = [38, 330]
    gy_start = 570
    cw, ch = 272, 44
    for idx, (lang, hi, col) in enumerate(greetings):
        r, c = divmod(idx, 2)
        x0 = gx_cols[c]
        y0 = gy_start + r * 52
        draw_chamfer_box(d, [x0, y0, x0 + cw, y0 + ch], 10, fill=rgba(WHITE), outline=rgba(col), width=3)
        # Left pill
        d.rectangle([x0 + 4, y0 + 4, x0 + 96, y0 + ch - 4], fill=rgba(col))
        f_l = fit_font(d, lang, FONT_BOLD, 84, 30, max_size=22)
        draw_centered_text(d, lang, x0 + 50, y0 + ch / 2, f_l, rgba(IVORY))
        f_hi = fit_font(d, hi, FONT_BOLD, cw - 110, 32, max_size=24)
        draw_centered_text(d, hi, x0 + 96 + (cw - 96) / 2, y0 + ch / 2, f_hi, rgba(OBSIDIAN))

    # Footer
    d.rectangle([32, H - 62, W - 32, H - 28], fill=rgba(OBSIDIAN))
    f_ft = fit_font(d, "UET S-TECH STATION • 45 THẺ PHIÊN ÂM", FONT_MONO_BOLD, W - 96, 26, max_size=20)
    draw_centered_text(d, "UET S-TECH STATION • 45 THẺ PHIÊN ÂM", W / 2, H - 45, f_ft, rgba(GOLD_BRIGHT))

    out_path = os.path.join(ASSETS_DIR, "lang_vs_code_board.png")
    img.convert("RGB").save(out_path)
    return out_path, (W, H)


def build_embedded_uet30():
    """900x700 RGB Embedded control box styled faithfully after real photo image9.jpg (unified VNU-UET)."""
    W, H = 900, 700
    ROYAL_BLUE = (22, 68, 168)
    DEEP_BLUE = (15, 48, 125)
    CYAN_FACE = (222, 247, 250)
    SKY_BTN = (34, 168, 224)

    img = Image.new("RGBA", (W, H), rgba(ROYAL_BLUE))
    d = ImageDraw.Draw(img)

    # Thick royal-blue 3D enclosure frame + light cyan faceplate
    d.rectangle([0, 0, W - 1, H - 1], outline=rgba(DEEP_BLUE), width=14)
    draw_chamfer_box(d, [46, 46, W - 46, H - 46], 20, fill=rgba(CYAN_FACE), outline=rgba(DEEP_BLUE), width=8)

    # Top-center recessed dark-blue LCD display with Battery + "30" (matching image9.jpg!)
    lx0, ly0, lx1, ly1 = 230, 88, 792, 324
    d.rectangle([lx0, ly0, lx1, ly1], fill=rgba(ROYAL_BLUE), outline=rgba(DEEP_BLUE), width=8)
    d.rectangle([lx0 + 26, ly0 + 26, lx1 - 26, ly1 - 26], fill=rgba(WHITE), outline=rgba(OBSIDIAN), width=4)

    # Battery icon with lightning bolt on left side of LCD
    bx0, by0, bx1, by1 = lx0 + 58, ly0 + 62, lx0 + 228, ly1 - 62
    d.rectangle([bx0, by0, bx1, by1], fill=rgba(SKY_BTN), outline=rgba(OBSIDIAN), width=7)
    d.rectangle([bx1, by0 + 28, bx1 + 18, by1 - 28], fill=rgba(OBSIDIAN))
    # Bolt polygon inside battery
    bcx, bcy = (bx0 + bx1) / 2, (by0 + by1) / 2
    bolt = [
        (bcx + 12, bcy - 36), (bcx - 24, bcy + 4), (bcx - 2, bcy + 4),
        (bcx - 14, bcy + 36), (bcx + 24, bcy - 4), (bcx + 2, bcy - 4),
    ]
    d.polygon(bolt, fill=rgba(OBSIDIAN))

    # Huge bold "30" LCD readout
    f_30 = fit_font(d, "30", FONT_BOLD, 240, 172, max_size=168)
    draw_centered_text(d, "30", lx0 + 398, (ly0 + ly1) / 2 - 4, f_30, rgba(OBSIDIAN))

    # Left column: 3 raised buttons with arrow indicators (royal blue, sky blue, white)
    btn_specs = [
        (134, 152, ROYAL_BLUE, "up"),
        (134, 290, SKY_BTN, "down"),
        (134, 428, WHITE, "bar"),
    ]
    for bx, by, col, sym in btn_specs:
        d.ellipse([bx - 46, by - 46, bx + 46, by + 46], fill=rgba(col), outline=rgba(DEEP_BLUE), width=6)
        d.ellipse([bx - 34, by - 34, bx + 34, by + 34], outline=rgba(WHITE if col != WHITE else SKY_BTN), width=3)
        if sym == "up":
            d.polygon([(bx + 62, by - 12), (bx + 76, by + 10), (bx + 48, by + 10)], fill=rgba(DEEP_BLUE))
        elif sym == "down":
            d.polygon([(bx + 62, by + 12), (bx + 76, by - 10), (bx + 48, by - 10)], fill=rgba(DEEP_BLUE))
        else:
            d.rectangle([bx + 54, by - 14, bx + 68, by + 14], fill=rgba(SKY_BTN))

    # Bottom row: 3 rotary potentiometer knobs (charcoal, cyan, royal blue) with white notch
    knob_specs = [
        (294, 488, OBSIDIAN, -35),
        (456, 488, SKY_BTN, 25),
        (618, 488, ROYAL_BLUE, -15),
    ]
    for kx, ky, col, deg in knob_specs:
        d.ellipse([kx - 48, ky - 48, kx + 48, ky + 48], fill=rgba(col), outline=rgba(OBSIDIAN), width=6)
        ang = math.radians(-90 + deg)
        d.line([(kx, ky), (kx + 42 * math.cos(ang), ky + 42 * math.sin(ang))], fill=rgba(WHITE), width=7)

    # Bottom-right unified VNU-UET circular crest (replaces faculty sticker cleanly!)
    draw_uet_crest(d, 766, 514, 72)

    # Clean bottom technical nameplate
    draw_chamfer_box(d, [76, 594, 668, 636], 10, fill=rgba(DEEP_BLUE), outline=rgba(GOLD_BRIGHT), width=3)
    f_lbl = fit_font(d, "MÔ HÌNH NHÚNG • VNU-UET • ONE UET", FONT_BOLD, 560, 32, max_size=26)
    draw_centered_text(d, "MÔ HÌNH NHÚNG • VNU-UET • ONE UET", 372, 615, f_lbl, rgba(IVORY))

    out_path = os.path.join(ASSETS_DIR, "embedded_uet30.png")
    img.convert("RGB").save(out_path)
    return out_path, (W, H)


def build_pcb_board_uet():
    """900x900 RGB PCB circuit board styled faithfully after real photo image9.jpg (unified ONE UET)."""
    W, H = 900, 900
    PCB_GREEN = (14, 76, 46)
    PCB_BORDER = (228, 244, 240)
    COPPER = (182, 148, 92)
    COPPER_DARK = (134, 106, 62)
    YELLOW_CAP = (242, 222, 48)

    img = Image.new("RGBA", (W, H), rgba(PCB_BORDER))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W - 1, H - 1], outline=rgba(OBSIDIAN), width=8)
    d.rectangle([38, 38, W - 38, H - 38], fill=rgba(PCB_GREEN), outline=rgba(OBSIDIAN), width=6)

    # Copper PCB traces & circular pads (layout faithful to image9.jpg)
    traces = [
        [(130, 126), (340, 126), (368, 222)],
        [(130, 126), (130, 360), (210, 440), (350, 440)],
        [(190, 290), (250, 290), (250, 355), (350, 395)],
        [(450, 240), (450, 350)],
        [(412, 240), (412, 350)],
        [(488, 240), (488, 350)],
        [(526, 222), (576, 126), (766, 126)],
        [(626, 210), (722, 210), (722, 390)],
        [(664, 210), (664, 390)],
        [(560, 420), (684, 420), (754, 490), (754, 760)],
        [(560, 480), (642, 480), (642, 620), (528, 720)],
        [(560, 520), (602, 520), (602, 650)],
        [(412, 560), (412, 684)],
        [(450, 560), (450, 684)],
        [(488, 560), (488, 684)],
        [(340, 520), (274, 520), (274, 756)],
        [(340, 560), (314, 560), (314, 756), (402, 756)],
        [(180, 668), (180, 756), (274, 756)],
    ]
    for pts in traces:
        d.line(pts, fill=rgba(COPPER), width=14, joint="curve")
        for px, py in (pts[0], pts[-1]):
            d.ellipse([px - 22, py - 22, px + 22, py + 22], fill=rgba(COPPER), outline=rgba(COPPER_DARK), width=4)
            d.ellipse([px - 8, py - 8, px + 8, py + 8], fill=rgba(PCB_GREEN))

    # Top & Bottom auxiliary black square ICs
    for icx, icy in [(450, 192), (450, 738)]:
        for i in (-28, 0, 28):
            d.rectangle([icx + i - 8, icy - 64, icx + i + 8, icy + 64], fill=rgba(COPPER))
            d.rectangle([icx - 64, icy + i - 8, icx + 64, icy + i + 8], fill=rgba(COPPER))
        d.rectangle([icx - 46, icy - 46, icx + 46, icy + 46], fill=rgba(OBSIDIAN), outline=rgba(SLATE), width=4)

    # Left black relay module & yellow box capacitor
    d.rectangle([108, 430, 212, 534], fill=rgba(OBSIDIAN), outline=rgba(SLATE), width=5)
    draw_chamfer_box(d, [118, 634, 214, 774], 14, fill=rgba(YELLOW_CAP), outline=rgba(OBSIDIAN), width=5)

    # 3 Color-coded banded resistors (2 upper-right, 1 lower-left)
    def draw_resistor(rx, ry, bands):
        d.rectangle([rx - 18, ry - 66, rx + 18, ry + 66], fill=rgba(IVORY), outline=rgba(OBSIDIAN), width=4)
        for bi, bcol in enumerate(bands):
            by = ry - 44 + bi * 26
            d.rectangle([rx - 16, by, rx + 16, by + 12], fill=rgba(bcol))

    draw_resistor(664, 294, [(240, 200, 30), (24, 92, 204), (20, 24, 30), (24, 92, 204)])
    draw_resistor(722, 294, [(240, 200, 30), (220, 42, 34), (36, 156, 62), (220, 42, 34)])
    draw_resistor(274, 646, [(240, 200, 30), (36, 156, 62), (20, 24, 30), (24, 92, 204)])

    # Central large DIP-16 IC chip labeled ONE UET • MẠCH ĐIỆN (unified!)
    cx, cy = 450, 456
    for i in (-66, -22, 22, 66):
        d.rectangle([cx + i - 10, cy - 134, cx + i + 10, cy + 134], fill=rgba(COPPER), outline=rgba(COPPER_DARK), width=2)
        d.rectangle([cx - 134, cy + i - 10, cx + 134, cy + i + 10], fill=rgba(COPPER), outline=rgba(COPPER_DARK), width=2)
    draw_chamfer_box(d, [cx - 108, cy - 108, cx + 108, cy + 108], 16, fill=rgba(OBSIDIAN), outline=rgba(GOLD), width=6)
    draw_chamfer_box(d, [cx - 94, cy - 94, cx + 94, cy + 94], 10, fill=rgba(IVORY), outline=rgba(UET_BLUE), width=5)

    f_ic1 = fit_font(d, "ONE UET", FONT_BOLD, 166, 48, max_size=40)
    draw_centered_text(d, "ONE UET", cx, cy - 42, f_ic1, rgba(UET_BLUE))
    d.line([(cx - 72, cy - 10), (cx + 72, cy - 10)], fill=rgba(VERMILION), width=4)
    f_ic2 = fit_font(d, "MẠCH ĐIỆN", FONT_BOLD, 166, 42, max_size=32)
    draw_centered_text(d, "MẠCH ĐIỆN", cx, cy + 20, f_ic2, rgba(OBSIDIAN))
    f_ic3 = fit_font(d, "VNU-UET • 2027", FONT_MONO_BOLD, 164, 28, max_size=20)
    draw_centered_text(d, "VNU-UET • 2027", cx, cy + 62, f_ic3, rgba(TEAL_DARK))

    out_path = os.path.join(ASSETS_DIR, "pcb_board_uet.png")
    img.convert("RGB").save(out_path)
    return out_path, (W, H)


def build_robot_mat_front():
    """1400x700 RGB Front Demo Mat for Trạm 5 — Quadruped Spider Robot."""
    W, H = 1400, 700
    img = Image.new("RGBA", (W, H), rgba(OBSIDIAN))
    d = ImageDraw.Draw(img)

    # Subtle grid
    for gx in range(70, W, 70):
        d.line([(gx, 110), (gx, H - 100)], fill=rgba(SLATE, 95), width=2)
    for gy in range(110, H - 100, 70):
        d.line([(90, gy), (W - 90, gy)], fill=rgba(SLATE, 95), width=2)

    # Outer gold bezel + side aerospace hazard stripes
    d.rectangle([0, 0, W - 1, H - 1], outline=rgba(GOLD), width=12)
    draw_hazard_stripes(img, [22, 118, 84, H - 118], stripe_w=22, col1=VERMILION, col2=IVORY)
    draw_hazard_stripes(img, [W - 84, 118, W - 22, H - 118], stripe_w=22, col1=VERMILION, col2=IVORY)
    d = ImageDraw.Draw(img)
    d.rectangle([22, 118, 84, H - 118], outline=rgba(OBSIDIAN), width=5)
    d.rectangle([W - 84, 118, W - 22, H - 118], outline=rgba(OBSIDIAN), width=5)

    # Top banner
    d.rectangle([12, 12, W - 12, 112], fill=rgba(VERMILION))
    d.rectangle([12, 106, W - 12, 116], fill=rgba(GOLD_BRIGHT))
    f_top = fit_font(d, "TRẠM 5 • KHU TRÌNH DIỄN ROBOT NHỆN 4 CHÂN", FONT_BOLD, W - 120, 68, max_size=50)
    draw_centered_text(d, "TRẠM 5 • KHU TRÌNH DIỄN ROBOT NHỆN 4 CHÂN", W / 2, 60, f_top, rgba(IVORY), shadow=rgba(OBSIDIAN), shadow_offset=(3, 4))

    # Central aerospace robotics arena target reticle
    cx, cy = W / 2, H / 2 + 4
    draw_octagon(d, cx, cy, 206, fill=rgba(OBSIDIAN_LIGHT), outline=rgba(TEAL), width=6)
    draw_octagon(d, cx, cy, 174, fill=None, outline=rgba(GOLD), width=3)
    d.ellipse([cx - 128, cy - 128, cx + 128, cy + 128], outline=rgba(VERMILION), width=4)
    # Crosshair lines
    d.line([(cx - 320, cy), (cx - 216, cy)], fill=rgba(GOLD), width=5)
    d.line([(cx + 216, cy), (cx + 320, cy)], fill=rgba(GOLD), width=5)
    f_mid1 = fit_font(d, "ROBOT ZONE", FONT_BOLD, 240, 58, max_size=46)
    draw_centered_text(d, "ROBOT ZONE", cx, cy - 22, f_mid1, rgba(IVORY))
    f_mid2 = fit_font(d, "QUADRUPED LIVE DEMO", FONT_MONO_BOLD, 240, 36, max_size=24)
    draw_centered_text(d, "QUADRUPED LIVE DEMO", cx, cy + 28, f_mid2, rgba(TEAL))

    # Left & Right corner callouts
    f_side = fit_font(d, "ĐẠO ĐỨC TỐT\n& LAN TỎA", FONT_BOLD, 230, 88, max_size=30)
    draw_centered_text(d, "HỘ CHIẾU 5 SAO", 232, cy - 22, fit_font(d, "HỘ CHIẾU 5 SAO", FONT_BOLD, 240, 42, max_size=30), rgba(GOLD_BRIGHT))
    draw_centered_text(d, "CHECK-IN & QR VOTE", 232, cy + 26, fit_font(d, "CHECK-IN & QR VOTE", FONT_MONO_BOLD, 240, 32, max_size=22), rgba(IVORY))

    draw_centered_text(d, "VNU-UET 2027", W - 232, cy - 22, fit_font(d, "VNU-UET 2027", FONT_BOLD, 240, 42, max_size=30), rgba(GOLD_BRIGHT))
    draw_centered_text(d, "KỶ NGUYÊN HÒA LẠC", W - 232, cy + 26, fit_font(d, "KỶ NGUYÊN HÒA LẠC", FONT_MONO_BOLD, 240, 32, max_size=22), rgba(IVORY))

    # Bottom banner
    d.rectangle([12, H - 96, W - 12, H - 12], fill=rgba(SLATE))
    d.rectangle([12, H - 102, W - 12, H - 94], fill=rgba(TEAL))
    f_bot = fit_font(d, "UET S-TECH STATION • ONE UET • 77 NĂM NGÀY TRUYỀN THỐNG HSSV", FONT_BOLD, W - 120, 52, max_size=36)
    draw_centered_text(d, "UET S-TECH STATION • ONE UET • 77 NĂM NGÀY TRUYỀN THỐNG HSSV", W / 2, H - 54, f_bot, rgba(IVORY))

    out_path = os.path.join(ASSETS_DIR, "robot_mat_front.png")
    img.convert("RGB").save(out_path)
    return out_path, (W, H)


# ---------------------------------------------------------------------------
# MAIN PIPELINE
# ---------------------------------------------------------------------------
def main():
    results = []
    results.append(build_crown_header())
    results.append(build_school_title_bar())
    results.append(build_sub_banner())
    results.append(build_pillar_wrap())
    if os.path.exists(os.path.join(ASSETS_DIR, "nb_backdrop_art.png")):
        results.append(build_backdrop_final())
    else:
        print("  [WAIT] nb_backdrop_art.png not yet present — skipping backdrop_final.png")
    results.append(build_right_info_qr())

    results.append(build_table_front(
        "table_1_front.png",
        "BÀN 1 • TRẠM 1 & TRẠM 4 • ONE UET",
        ("01", "TRẠM 1 • HỌC TẬP TỐT", "GIẢI MÃ MÊ CUNG & KHÔNG GIAN BAY", "Mê cung 1,2m • Micromouse • Xe dò line • UAV 1,5m", "HỌC TẬP TỐT", TEAL, draw_icon_micromouse),
        ("04", "TRẠM 4 • TÌNH NGUYỆN TỐT", "CÁNH TAY ROBOT PHÂN LOẠI RÁC", "Robot 4-DOF • 3 Thùng rác mini • Lồng IoT", "TÌNH NGUYỆN TỐT", GOLD, draw_icon_robot_arm),
        "UET S-TECH STATION // BÀN 1 (TRẠM 1 & TRẠM 4) // ONE UET 2027",
    ))
    results.append(build_table_front(
        "table_2_front.png",
        "BÀN 2 • TRẠM 2 & TRẠM 3 • ONE UET",
        ("02", "TRẠM 2 • THỂ LỰC TỐT", "KHÉO TAY & BỀN BỈ (30 GIÂY)", "Steady Hand 1,5m • Đèn LED đỏ & Còi cảnh báo", "THỂ LỰC TỐT", VERMILION, draw_icon_steady_hand),
        ("03", "TRẠM 3 • HỘI NHẬP TỐT", "HỘ CHIẾU ĐA NGÔN NGỮ (0% ĐIỆN)", "Vòng quay Visa 8 ngôn ngữ • 45 thẻ & Bảng Code", "HỘI NHẬP TỐT", TEAL, draw_icon_globe_code),
        "UET S-TECH STATION // BÀN 2 (TRẠM 2 & TRẠM 3) // ONE UET 2027",
    ))

    results.append(build_reward_box())
    results.append(build_checkin_frame())
    if os.path.exists(os.path.join(ASSETS_DIR, "nb_mascot_left.png")):
        results.append(build_standee("nb_mascot_left.png", "standee_left.png", "KỸ SƯ ORBIT", "ONE UET • PHÁT MINH", VERMILION))
    else:
        print("  [WAIT] nb_mascot_left.png not yet present — skipping standee_left.png")
    if os.path.exists(os.path.join(ASSETS_DIR, "nb_mascot_right.png")):
        results.append(build_standee("nb_mascot_right.png", "standee_right.png", "KỸ SƯ SILICON", "ONE UET • TIÊN PHONG", TEAL))
    else:
        print("  [WAIT] nb_mascot_right.png not yet present — skipping standee_right.png")

    # 5 NEW Google Docs exhibit/prop textures
    results.append(build_visa_wheel_8lang())
    results.append(build_lang_vs_code_board())
    results.append(build_embedded_uet30())
    results.append(build_pcb_board_uet())
    results.append(build_robot_mat_front())

    icons = build_prop_icons()
    signs = build_prop_signs()
    badges = build_prop_badges()

    print("=== PRODUCTION TEXTURES GENERATED ===")
    for path, sz in results:
        print(f"  {os.path.basename(path):24s} -> {sz[0]}x{sz[1]}")
    print(f"  prop_icon_0..5.png       -> {len(icons)} files ({icons[0][1][0]}x{icons[0][1][1]})")
    print(f"  prop_sign_0..5.png       -> {len(signs)} files ({signs[0][1][0]}x{signs[0][1][1]})")
    print(f"  prop_badge_0..7.png      -> {len(badges)} files ({badges[0][1][0]}x{badges[0][1][1]})")
    print("ALL DONE!")


if __name__ == "__main__":
    main()
