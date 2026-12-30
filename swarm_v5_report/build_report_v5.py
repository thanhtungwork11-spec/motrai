import bpy
import bmesh
import math
import os
import sys
from mathutils import Vector, Euler

# Reuse 100% of verified V5.4 BTC Truss Booth + 1:1 Original Hardware without outdoor background!
sys.path.insert(0, r"D:\blender\swarm_v5_real")
import build_v5_real as v5

REPORT_ASSETS_DIR = r"D:\blender\swarm_v5_report\assets"
RENDERS_DIR = r"D:\blender\swarm_v5_report\renders"
BLEND_OUT = r"D:\blender\uet_camp_report_final.blend"

_REPORT_MAT_CACHE = {}
_REPORT_IMG_CACHE = {}


def load_report_image(filename):
    path = os.path.join(REPORT_ASSETS_DIR, filename)
    if filename in _REPORT_IMG_CACHE and _REPORT_IMG_CACHE[filename] is not None:
        return _REPORT_IMG_CACHE[filename]
    if not os.path.exists(path):
        raise FileNotFoundError(f"Missing report asset: {path}")
    img = bpy.data.images.load(path, check_existing=True)
    img.colorspace_settings.name = 'sRGB'
    _REPORT_IMG_CACHE[filename] = img
    return img


def make_report_image_mat(name, filename, use_alpha=True, emission_strength=0.10, roughness=0.45, alpha_cutoff=0.25):
    if name in _REPORT_MAT_CACHE:
        return _REPORT_MAT_CACHE[name]
    img = load_report_image(filename)
    mat = bpy.data.materials.new(name=name)
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = img
    tex.extension = 'CLIP' if use_alpha else 'EXTEND'

    bsdf.inputs["Roughness"].default_value = roughness
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.14

    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    if emission_strength > 0:
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = emission_strength

    if use_alpha:
        if alpha_cutoff > 0:
            m = nt.nodes.new("ShaderNodeMath")
            m.operation = 'GREATER_THAN'
            m.inputs[1].default_value = alpha_cutoff
            nt.links.new(tex.outputs["Alpha"], m.inputs[0])
            nt.links.new(m.outputs["Value"], bsdf.inputs["Alpha"])
        else:
            nt.links.new(tex.outputs["Alpha"], bsdf.inputs["Alpha"])
        if hasattr(mat, "surface_render_method"):
            mat.surface_render_method = 'DITHERED'

    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    _REPORT_MAT_CACHE[name] = mat
    return mat


# ==============================================================================
# 1. SEAMLESS MINIMALIST STUDIO CYCLORAMA SWEEP (DARK GRAY WALL -> LIGHT GRAY FLOOR)
# ==============================================================================

def build_minimalist_studio_sweep(col_studio):
    """Creates a clean seamless studio sweep curving from matte light-gray floor to dark charcoal backdrop."""
    mat = bpy.data.materials.new("Mat_Report_StudioSweep")
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    coord = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    mapr = nt.nodes.new("ShaderNodeMapRange")
    mapr.interpolation_type = 'SMOOTHERSTEP'
    mapr.inputs["From Min"].default_value = 0.04
    mapr.inputs["From Max"].default_value = 2.60
    mapr.inputs["To Min"].default_value = 0.0
    mapr.inputs["To Max"].default_value = 1.0

    mix_c = nt.nodes.new("ShaderNodeMix")
    mix_c.data_type = 'RGBA'
    mix_c.inputs["A"].default_value = v5.hex_to_linear_rgba("#B6BAC0")  # Clean matte light-gray floor
    mix_c.inputs["B"].default_value = v5.hex_to_linear_rgba("#2E3136")  # Sleek dark charcoal-gray studio wall

    bsdf.inputs["Roughness"].default_value = 0.82
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.14

    nt.links.new(coord.outputs["Object"], sep.inputs["Vector"])
    nt.links.new(sep.outputs["Z"], mapr.inputs["Value"])
    nt.links.new(mapr.outputs["Result"], mix_c.inputs["Factor"])
    nt.links.new(mix_c.outputs["Result"], bsdf.inputs["Base Color"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    # Profile in YZ extruded along X (-80..+65m so no camera angle ever sees the sweep edge!)
    x_min, x_max = -80.0, 65.0
    y_front = -26.0
    y_cove_start = 3.4
    cove_r = 2.6
    z_top = 18.0
    n_cove = 18

    prof = [(y_front, 0.0), (y_cove_start, 0.0)]
    for i in range(1, n_cove + 1):
        ang = -math.pi * 0.5 + (math.pi * 0.5) * (i / n_cove)
        py = y_cove_start + cove_r * math.cos(ang)
        pz = cove_r + cove_r * math.sin(ang)
        prof.append((py, pz))
    prof.append((y_cove_start + cove_r, z_top))

    bm = bmesh.new()
    rings = []
    for (py, pz) in prof:
        vL = bm.verts.new((x_min, py, pz))
        vR = bm.verts.new((x_max, py, pz))
        rings.append((vL, vR))
    for i in range(len(rings) - 1):
        bm.faces.new((rings[i][0], rings[i][1], rings[i + 1][1], rings[i + 1][0]))

    mesh = bpy.data.meshes.new("Minimalist_Studio_Sweep_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    for p in mesh.polygons:
        p.use_smooth = True

    obj = bpy.data.objects.new("Minimalist_Studio_Sweep", mesh)
    obj.data.materials.append(mat)
    v5.link_obj(obj, col_studio)
    return obj


# ==============================================================================
# 2. ZONE 1 — 20 ORIGINAL UET BLUE-WHITE HANDHELD PHOTO MERCH PROPS (FAR LEFT)
# ==============================================================================

def build_zone1_photo_merch(col_merch):
    mat_stick = v5.make_pbr_mat("Mat_Report_WoodStick", "#C8A67A", roughness=0.62)
    y_plane = -1.22

    # --- A. Cols 1-2 (2x3 grid): 6 Die-Cut UET Tech Icon Props (0.52m x 0.52m) ---
    icon_xs = (-11.45, -10.75)
    icon_zs = (2.12, 1.38, 0.64)
    idx = 0
    for r, zc in enumerate(icon_zs):
        for c, xc in enumerate(icon_xs):
            m = make_report_image_mat(f"Mat_Merch_Icon_{idx}", f"merch_icon_{idx}.png", use_alpha=True, emission_strength=0.12)
            v5.create_textured_plane(f"Report_Merch_Icon_{idx}", 0.54, 0.54, (xc, y_plane, zc), m, col_merch, double_sided=True)
            idx += 1

    # --- B. Cols 3-4 (2x3 grid): 6 Hashtag Signboards on slim wooden sticks (0.62m x 0.232m) ---
    sign_xs = (-9.92, -9.20)
    sign_zs = (2.18, 1.44, 0.70)
    idx = 0
    for r, zc in enumerate(sign_zs):
        for c, xc in enumerate(sign_xs):
            m = make_report_image_mat(f"Mat_Merch_Sign_{idx}", f"merch_sign_{idx}.png", use_alpha=True, emission_strength=0.12)
            v5.create_textured_plane(f"Report_Merch_Sign_{idx}", 0.62, 0.232, (xc, y_plane, zc), m, col_merch, double_sided=True)
            v5.create_cylinder(f"Report_Merch_SignStick_{idx}", 0.008, 0.34, (xc, y_plane + 0.009, zc - 0.22), mat_stick, col_merch, segments=10)
            idx += 1

    # --- C. Cols 5-7 (3+3+2 grid): 8 Cute UET Chibi / Official Logo Props on wooden sticks (0.48m x 0.48m) ---
    chibi_coords = [
        # Top row (3)
        (-8.40, 2.16), (-7.84, 2.16), (-7.28, 2.16),
        # Middle row (3)
        (-8.40, 1.42), (-7.84, 1.42), (-7.28, 1.42),
        # Bottom row (2 centered)
        (-8.12, 0.68), (-7.56, 0.68),
    ]
    for ci, (xc, zc) in enumerate(chibi_coords):
        m = make_report_image_mat(f"Mat_Merch_Chibi_{ci}", f"merch_chibi_{ci}.png", use_alpha=True, emission_strength=0.12)
        v5.create_textured_plane(f"Report_Merch_Chibi_{ci}", 0.48, 0.48, (xc, y_plane, zc), m, col_merch, double_sided=True)
        v5.create_cylinder(f"Report_Merch_ChibiStick_{ci}", 0.0075, 0.28, (xc, y_plane + 0.009, zc - 0.31), mat_stick, col_merch, segments=10)


# ==============================================================================
# 3. ZONE 2 — 6 SIGNATURE REAL UET 3D HARDWARE SHOWCASE (2x3 GALLERY + CAPTIONS)
# ==============================================================================

def duplicate_hierarchy(src_obj, name_prefix, col, new_parent=None):
    """Safely duplicates an object hierarchy (sharing mesh data) into target collection."""
    dup = src_obj.copy()
    dup.name = f"{name_prefix}_{src_obj.name}"
    if new_parent is not None:
        dup.parent = new_parent
    else:
        dup.parent = None
    v5.link_obj(dup, col)
    for child in src_obj.children:
        duplicate_hierarchy(child, name_prefix, col, new_parent=dup)
    return dup


def build_zone2_hardware_showcase(col_showcase):
    """Creates a clean 2x3 gallery showcase of the 6 signature real UET exhibits with matching label_item_0..5 plates."""
    mat_white  = v5.make_pbr_mat("Mat_V5_White",  v5.PALETTE["white"],  roughness=0.28, coat=0.20)
    mat_cobalt = v5.make_pbr_mat("Mat_V5_Cobalt", v5.PALETTE["cobalt"], roughness=0.36)
    mat_cyan   = v5.make_pbr_mat("Mat_V5_USB_CyanLED", v5.PALETTE["cyan"], roughness=0.18, emission_strength=4.0)

    # 2 columns x 3 rows between Photo Merch (max X=-7.04) and Telecom Tower (min X=-4.74)
    # Center X = -6.34 and -5.42 (0.92m spacing, shelf width 0.78m -> 14cm clean gap!)
    slots = [
        # (idx, x_center, shelf_z, label_file)
        (0, -6.34, 1.96, "label_item_0.png"),  # 01 | UAV 1,5M & DRONE
        (1, -5.42, 1.96, "label_item_1.png"),  # 02 | TRẠM VIỄN THÔNG
        (2, -6.34, 1.14, "label_item_2.png"),  # 03 | KÍNH THIÊN VĂN
        (3, -5.42, 1.14, "label_item_3.png"),  # 04 | 2 BỘ KIT HỌC TẬP
        (4, -6.34, 0.32, "label_item_4.png"),  # 05 | BỘ CỘNG BIT 6 TẦNG
        (5, -5.42, 0.32, "label_item_5.png"),  # 06 | NHÚNG LCD 30 & PCB
    ]
    y_shelf = -1.16

    for idx, sx, sz, lbl_file in slots:
        # Sleek minimalist white & cobalt gallery shelf platform
        v5.create_box(f"Showcase_Shelf_{idx}",     (0.78, 0.34, 0.022), (sx, y_shelf, sz), mat_white, col_showcase, bevel=0.004)
        v5.create_box(f"Showcase_ShelfTrim_{idx}", (0.784, 0.012, 0.010), (sx, y_shelf - 0.168, sz), mat_cobalt, col_showcase)
        v5.create_box(f"Showcase_ShelfGlow_{idx}", (0.72, 0.006, 0.004), (sx, y_shelf - 0.172, sz - 0.009), mat_cyan, col_showcase)
        # Crisp RGBA minimalist callout label right below front edge of each shelf
        m_lbl = make_report_image_mat(f"Mat_Showcase_Lbl_{idx}", lbl_file, use_alpha=True, emission_strength=0.14)
        v5.create_textured_plane(f"Showcase_Label_{idx}", 0.74, 0.162, (sx, y_shelf - 0.176, sz - 0.102), m_lbl, col_showcase, double_sided=True)

    # --- Place exact 1:1 3D hardware replicas onto their matching labeled shelves! ---
    # 01: Research Quadcopter Drone (2 white front / 2 black rear vertical legs, scaled 1.55x for hero clarity!)
    src_drone = bpy.data.objects.get("V5_T1_ResearchDrone_Root")
    if src_drone:
        d = duplicate_hierarchy(src_drone, "Show01", col_showcase)
        d.location = (-6.34, y_shelf, 2.025)
        d.rotation_euler = (math.radians(12.0), 0.0, math.radians(-18.0))
        d.scale = (1.55, 1.55, 1.55)

    # 02: Original Trạm Viễn Thông (scaled 0.31x -> ~0.61m tall cleanly fitting on shelf!)
    src_tt = bpy.data.objects.get("V5_Telecom_Tower_Root")
    if src_tt:
        d = duplicate_hierarchy(src_tt, "Show02", col_showcase)
        d.location = (-5.42, y_shelf, 1.972)
        d.rotation_euler = (0.0, 0.0, math.radians(12.0))
        d.scale = (0.31, 0.31, 0.31)

    # 03: Celestron Telescope (scaled 0.40x -> ~0.58m tall cleanly fitting on shelf!)
    src_cel = bpy.data.objects.get("V5_Celestron_Root")
    if src_cel:
        d = duplicate_hierarchy(src_cel, "Show03", col_showcase)
        d.location = (-6.34, y_shelf, 1.152)
        d.rotation_euler = (0.0, 0.0, math.radians(-52.0))
        d.scale = (0.40, 0.40, 0.40)

    # 04: 2 Bộ Kit Học Tập (RED & YELLOW TUTORIAL_KIT_01 side-by-side at hero 1.45x scale!)
    src_k1 = bpy.data.objects.get("V5_T1_KitRed_Root")
    src_k2 = bpy.data.objects.get("V5_T1_KitYellow_Root")
    if src_k1:
        d = duplicate_hierarchy(src_k1, "Show04R", col_showcase)
        d.location = (-5.60, y_shelf, 1.152)
        d.rotation_euler = (0.0, 0.0, math.radians(5.0))
        d.scale = (1.45, 1.45, 1.45)
    if src_k2:
        d = duplicate_hierarchy(src_k2, "Show04Y", col_showcase)
        d.location = (-5.24, y_shelf, 1.152)
        d.rotation_euler = (0.0, 0.0, math.radians(-5.0))
        d.scale = (1.45, 1.45, 1.45)

    # 05: Bộ Cộng Bit 6 Tầng PCB Tower + Con Dấu Đỏ (scaled 1.80x for unmistakable clarity!)
    src_ba = bpy.data.objects.get("V5_T2_BinaryAdder6Tier_Root")
    src_st = bpy.data.objects.get("V5_T2_RedStamp_Root")
    if src_ba:
        d = duplicate_hierarchy(src_ba, "Show05BA", col_showcase)
        d.location = (-6.24, y_shelf, 0.332)
        d.rotation_euler = (0.0, 0.0, math.radians(14.0))
        d.scale = (1.80, 1.80, 1.80)
    if src_st:
        d = duplicate_hierarchy(src_st, "Show05ST", col_showcase)
        d.location = (-6.52, y_shelf - 0.06, 0.332)
        d.rotation_euler = (0.0, 0.0, math.radians(-16.0))
        d.scale = (1.85, 1.85, 1.85)

    # 06: Mô Hình Nhúng LCD 30 (with 4 PVC conduits + wires) & Mạch PCB (scaled 0.72x cleanly centered on shelf!)
    src_em = bpy.data.objects.get("V5_Em_Piv")
    src_pcb = bpy.data.objects.get("V5_PCB_Piv")
    if src_em:
        d = duplicate_hierarchy(src_em, "Show06EM", col_showcase)
        d.location = (-5.53, y_shelf, 0.495)
        d.rotation_euler = (math.radians(-12.0), 0.0, 0.0)
        d.scale = (0.72, 0.72, 0.72)
    if src_pcb:
        d = duplicate_hierarchy(src_pcb, "Show06PCB", col_showcase)
        d.location = (-5.20, y_shelf, 0.510)
        d.rotation_euler = (math.radians(-12.0), 0.0, 0.0)
        d.scale = (0.72, 0.72, 0.72)


# ==============================================================================
# 4. MINIMALIST STUDIO CYCLES LIGHTING & 5 REPORT CAMERAS
# ==============================================================================

def build_studio_lighting(col_lights):
    scene = bpy.context.scene
    if scene.world is None:
        scene.world = bpy.data.worlds.new("Report_MinimalistStudio_World")
    wnt = scene.world.node_tree
    wnt.nodes.clear()
    w_out = wnt.nodes.new("ShaderNodeOutputWorld")
    w_bg = wnt.nodes.new("ShaderNodeBackground")
    w_bg.inputs["Color"].default_value = v5.hex_to_linear_rgba("#2B2E33")
    w_bg.inputs["Strength"].default_value = 0.35
    wnt.links.new(w_bg.outputs["Background"], w_out.inputs["Surface"])

    def add_area(name, loc, target, energy, sx, sy, col_hex="#FFFDF9"):
        ld = bpy.data.lights.new(name=name + "_Data", type='AREA')
        ld.shape = 'RECTANGLE'
        ld.size = sx
        ld.size_y = sy
        ld.energy = energy
        ld.color = v5.hex_to_linear_rgba(col_hex)[:3]
        lo = bpy.data.objects.new(name, ld)
        lo.location = loc
        v5.aim_at(lo, target)
        v5.link_obj(lo, col_lights)
        return lo

    def add_spot(name, loc, target, energy, col_hex="#FFF8EE", deg=54.0):
        ld = bpy.data.lights.new(name=name + "_Data", type='SPOT')
        ld.energy = energy
        ld.color = v5.hex_to_linear_rgba(col_hex)[:3]
        ld.spot_size = math.radians(deg)
        ld.spot_blend = 0.50
        ld.shadow_soft_size = 0.12
        lo = bpy.data.objects.new(name, ld)
        lo.location = loc
        v5.aim_at(lo, target)
        v5.link_obj(lo, col_lights)
        return lo

    # Wide soft overhead studio key softbox (soft grounded shadows across entire lineup + booth!)
    add_area("Studio_Key_Overhead", (-3.5, -5.2, 7.6), (-3.5, -0.5, 1.3), energy=2800.0, sx=19.0, sy=5.5, col_hex="#FFFDF9")
    # Clean broad frontal studio fill (keeps merch, stepped crown & booth vibrant and shadow-clean!)
    add_area("Studio_Fill_Front",   (-3.5, -10.8, 2.7), (-3.5, -0.5, 1.5), energy=1200.0, sx=19.0, sy=3.8, col_hex="#F4F8FF")
    # Subtle silver-truss rim overhead rear
    add_area("Studio_Rim_Top",      (-2.8,  1.6, 6.4), (-2.8, -0.6, 1.6), energy=580.0,  sx=15.0, sy=2.0, col_hex="#EAF4FF")

    # Calibrated booth interior gallery lighting (prevents roof tarp from casting a dark cave inside!)
    add_area("Light_Booth_InteriorFill", (0.0, -0.10, 2.80), (0.0, 0.25, 0.85), energy=340.0, sx=4.2, sy=1.6, col_hex="#F8FCFF")
    add_spot("Spot_V5_Table1",     (-0.95, -0.85, 2.80), (-0.92, -0.18, 0.80), energy=260.0, col_hex="#FFF6EA", deg=54.0)
    add_spot("Spot_V5_Table2",     ( 0.95, -0.85, 2.80), ( 0.92, -0.18, 0.80), energy=260.0, col_hex="#FFF6EA", deg=54.0)
    add_spot("Spot_V5_GiftCenter", ( 0.00, -0.10, 2.80), ( 0.00,  0.78, 0.55), energy=240.0, col_hex="#FFF8EE", deg=48.0)
    add_spot("Spot_V5_LeftWall",   (-1.05, -0.35, 2.75), (-2.16, -0.35, 0.85), energy=250.0, col_hex="#EEF8FF", deg=62.0)
    add_spot("Spot_V5_QR_Right",   ( 1.15, -0.55, 2.75), ( 2.40, -0.58, 1.35), energy=250.0, col_hex="#EEF8FF", deg=60.0)


def build_report_cameras(col_cams):
    cams = {}
    def add_cam(name, loc, target, lens=32.0, ortho=False, ortho_scale=11.0):
        cd = bpy.data.cameras.new(name + "_Data")
        if ortho:
            cd.type = 'ORTHO'
            cd.ortho_scale = ortho_scale
        else:
            cd.type = 'PERSP'
            cd.lens = lens
            cd.sensor_width = 36.0
        cd.clip_start = 0.05
        cd.clip_end = 180.0
        co = bpy.data.objects.new(name, cd)
        co.location = loc
        v5.aim_at(co, target)
        v5.link_obj(co, col_cams)
        cams[name] = co
        return co

    # 00. Wide Minimalist Studio Report Lineup (Photo Merch + 6-Item Hardware Showcase + Telecom + Photobooth + Booth + Celestron)
    add_cam("Cam_Report_00_Full_Board",     loc=(-4.20, -17.20, 1.98), target=(-4.20, -0.60, 1.68), lens=34.0)
    # 01. Góc 1: Chính diện Gian trại (clean studio elevation of full booth + stepped crown + Photobooth + Telecom + Celestron + 2 mats)
    add_cam("Cam_Report_01_Front",          loc=(-0.60, -10.80, 1.92), target=(-0.60, -0.45, 1.66), lens=27.5)
    # 02. Góc 2: Phối cảnh 3/4 Phải (truss depth, stepped crown, 2 tables, left-wall Embedded/PCB, Photobooth, Telecom, Celestron & mats)
    add_cam("Cam_Report_02_3Quarter_Right", loc=( 5.45,  -8.90, 2.08), target=(-0.78, -0.50, 1.56), lens=25.5)
    # 03. Góc 3: Phối cảnh 3/4 Trái / Cận cảnh 5 Trạm (uncropped stepped crown + full Right-Wall QR, Illustrated Backdrop, UAV, 2 Tables, Binary Adder, Kits & both mats!)
    add_cam("Cam_Report_03_3Quarter_Left",  loc=(-2.95,  -6.95, 1.88), target=( 0.35, -0.10, 1.56), lens=23.0)
    # 04. Góc 4: Isometric 45° Từ Trên Xuống (ẩn mái — clean studio cutaway floorplan of 2-table 5-station booth)
    add_cam("Cam_Report_04_TopDown_Iso",    loc=( 4.60,  -8.80, 7.20), target=(-0.55, -0.45, 0.80), ortho=True, ortho_scale=11.4)

    bpy.context.scene.camera = cams["Cam_Report_00_Full_Board"]
    return cams


def configure_report_render():
    scene = bpy.context.scene
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'CPU'
    scene.cycles.samples = 36
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.038
    scene.cycles.use_denoising = True
    try:
        scene.cycles.denoiser = 'OPENIMAGEDENOISE'
    except Exception:
        pass
    scene.cycles.max_bounces = 5
    scene.cycles.diffuse_bounces = 2
    scene.cycles.glossy_bounces = 2
    scene.cycles.transmission_bounces = 4
    scene.cycles.transparent_max_bounces = 6
    scene.cycles.caustics_reflective = False
    scene.cycles.caustics_refractive = False
    scene.cycles.sample_clamp_indirect = 6.0

    scene.render.resolution_x = 1600
    scene.render.resolution_y = 900
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = 'PNG'
    scene.render.image_settings.color_mode = 'RGBA'

    try:
        scene.view_settings.view_transform = 'AgX'
    except Exception:
        pass
    for look in ('AgX - Punchy', 'AgX - Medium High Contrast', 'None'):
        try:
            scene.view_settings.look = look
            break
        except Exception:
            continue
    scene.view_settings.exposure = -0.30
    scene.view_settings.gamma = 1.0

    try:
        old_ng = bpy.data.node_groups.get("Report_Studio_Compositor")
        if old_ng:
            bpy.data.node_groups.remove(old_ng)
        ng = bpy.data.node_groups.new("Report_Studio_Compositor", "CompositorNodeTree")
        scene.compositing_node_group = ng
        ng.interface.new_socket(name="Image", in_out='OUTPUT', socket_type='NodeSocketColor')
        rl = ng.nodes.new("CompositorNodeRLayers")
        gl = ng.nodes.new("CompositorNodeGlare")
        out = ng.nodes.new("NodeGroupOutput")
        gl.inputs["Type"].default_value = 'Fog Glow'
        gl.inputs["Threshold"].default_value = 1.55
        gl.inputs["Strength"].default_value = 0.14
        gl.inputs["Size"].default_value = 0.60
        ng.links.new(rl.outputs["Image"], gl.inputs["Image"])
        ng.links.new(gl.outputs["Image"], out.inputs["Image"])
    except Exception as e:
        print(f"[REPORT_V5] Compositor note: {e}")


def build_report_scene():
    v5._MAT_CACHE.clear()
    v5._IMG_CACHE.clear()
    _REPORT_MAT_CACHE.clear()
    _REPORT_IMG_CACHE.clear()
    v5.safe_clear_scene()

    col_studio   = v5.get_or_create_collection("01_Minimalist_Studio_Backdrop")
    col_truss    = v5.get_or_create_collection("02_BTC_Silver_BoxTruss_and_Walls")
    col_roof     = v5.get_or_create_collection("03_BTC_RoofTarp_and_CenterTruss")
    col_hiflex   = v5.get_or_create_collection("04_Budget_1M_Hiflex_and_USB_LEDs")
    col_tables   = v5.get_or_create_collection("05_Two_BTC_Tables_and_4_Chairs")
    col_props    = v5.get_or_create_collection("06_Stations_1to4_Tabletop_Tech")
    col_uav      = v5.get_or_create_collection("07_Overhead_UAV_150")
    col_exhibits = v5.get_or_create_collection("08_GiftCube_Runway_and_Exhibits")
    col_merch    = v5.get_or_create_collection("09_Report_Photo_Merch_20")
    col_showcase = v5.get_or_create_collection("10_Report_Hardware_Showcase_6")
    col_lights   = v5.get_or_create_collection("11_Studio_Report_Lights")
    col_cams     = v5.get_or_create_collection("12_Report_Cameras")

    # 1. Clean minimalist gray studio sweep (ZERO outdoor sky, trees, buildings, or pavers!)
    build_minimalist_studio_sweep(col_studio)

    # 2. Reuse 100% of verified V5.4 BTC Truss Booth + Official UET Logo + All 12 Original Hardware Models!
    v5.build_btc_truss_booth_and_hiflex(col_truss, col_roof, col_hiflex)
    v5.build_btc_tables_chairs_and_stations(col_tables, col_props)
    v5.build_exhibits_uav_gift_and_front(col_exhibits, col_uav)

    # 3. Add Left-Side Minimalist Report Exhibition Zones
    build_zone1_photo_merch(col_merch)
    build_zone2_hardware_showcase(col_showcase)

    # 4. Studio Lighting, 5 Report Cameras & Cycles Config
    build_studio_lighting(col_lights)
    cams = build_report_cameras(col_cams)
    configure_report_render()

    return cams, col_roof, col_merch, col_showcase


def render_all_report_views(cams, col_roof, col_merch, col_showcase):
    os.makedirs(RENDERS_DIR, exist_ok=True)
    scene = bpy.context.scene

    jobs = [
        ("Cam_Report_00_Full_Board",     "report_00_full_board.png",      True,  True,  True),
        ("Cam_Report_01_Front",          "report_01_front.png",           True,  False, False),
        ("Cam_Report_02_3Quarter_Right", "report_02_3quarter_right.png",  True,  False, False),
        ("Cam_Report_03_3Quarter_Left",  "report_03_3quarter_left.png",   True,  False, False),
        ("Cam_Report_04_TopDown_Iso",    "report_04_topdown_isometric.png", False, False, False),
    ]
    for cam_name, out_file, show_roof, show_merch, show_showcase in jobs:
        v5.set_collection_visibility(col_roof, show_roof)
        v5.set_collection_visibility(col_merch, show_merch)
        v5.set_collection_visibility(col_showcase, show_showcase)
        scene.camera = cams[cam_name]
        scene.render.filepath = os.path.join(RENDERS_DIR, out_file)
        print(f"[REPORT_V5] Rendering {cam_name} -> {scene.render.filepath} (roof={show_roof}, merch={show_merch}, showcase={show_showcase})")
        bpy.ops.render.render(write_still=True)

    # Restore full lineup visibility for saved blend & live viewport
    v5.set_collection_visibility(col_roof, True)
    v5.set_collection_visibility(col_merch, True)
    v5.set_collection_visibility(col_showcase, True)
    scene.camera = cams["Cam_Report_00_Full_Board"]


def main():
    cams, col_roof, col_merch, col_showcase = build_report_scene()
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=BLEND_OUT)
    print(f"[REPORT_V5] Saved packed blend: {BLEND_OUT} (objects={len(bpy.data.objects)}, images={len(bpy.data.images)})")
    if "--no-render" not in sys.argv:
        render_all_report_views(cams, col_roof, col_merch, col_showcase)
        print("[REPORT_V5] All 5 Minimalist Studio Report renders completed successfully!")


if __name__ == "__main__":
    main()
