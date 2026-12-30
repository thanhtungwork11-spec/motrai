import bpy
import bmesh
import math
import os
import sys
from mathutils import Vector

# ==============================================================================
# VNU-UET S-CREATIVE ZONE 2027 — "UET S-TECH STATION" 3D STUDIO SHOWCASE (V3+DOCS)
# 100% Unified Trường Đại học Công nghệ – ĐHQGHN (ONE UET — ZERO club names)
# Tent: 5.0m x 3.0m x 3.6m | STRICTLY 2 TABLES | 5 SV5T Stations + 4 Real Exhibits
# ==============================================================================

ASSETS_DIR = r"D:\blender\swarm_v3\assets"
RENDERS_DIR = r"D:\blender\swarm_v3\renders"
BLEND_OUT = r"D:\blender\uet_camp_v3_final.blend"

# Curated V3 Palette (Aerospace-Industrial & Silicon Precision)
PALETTE = {
    "ivory":       "#F4F1E8",  # Ceramic Ivory
    "obsidian":    "#171B24",  # Space Obsidian
    "vermilion":   "#E84A27",  # Aerospace Vermilion
    "gold":        "#D99B26",  # Silicon Copper-Gold
    "teal":        "#16B5B0",  # Orbital Teal
    "uet_blue":    "#0B3C78",  # UET Heritage Blue
    "slate":       "#2E3545",  # Alloy Slate
    "floor_mat":   "#DBD8D0",  # Warm ceramic exhibition mat
    "studio_bg":   "#787D86",  # Neutral museum studio cyclorama
    "wood":        "#C89D6C",  # Natural wooden sticks / Steady Hand base
    "bamboo":      "#C9A96E",  # Telecom tower bamboo lattice
    "olive":       "#6C724A",  # Telecom tower olive base (image8.jpg)
    "dish_brown":  "#8B6B43",  # Telecom microwave dishes
    "dish_mint":   "#B7E4D8",  # Telecom top mint dish
    "signal_aqua": "#3DC6BE",  # Telecom translucent signal wave wings
    "pcb_green":   "#134B3E",  # Embedded PCB substrate (image9.jpg)
    "embed_blue":  "#143C9C",  # Embedded box royal blue frame (image9.jpg)
    "bin_green":   "#27AE60",  # Trash bin 1: Hữu cơ
    "bin_blue":    "#1B6EC2",  # Trash bin 2: Tái chế
    "bin_orange":  "#E86A17",  # Trash bin 3: Vô cơ
    "sprout":      "#2ECC71",  # IoT dome green sprouts
    "soil":        "#3D2B1F",  # IoT dome soil bed
    "wand_blue":   "#1D63B8",  # Steady Hand insulated blue handle
    "silver":      "#C2C7CE",  # Celestron telescope brushed silver tube
    "cel_orange":  "#E85D22",  # Celestron mount orange ring
    "steel":       "#8C939E",  # Brushed aluminum/steel
    "carbon":      "#232730",  # UAV carbon fiber arms & props
    "yellow_cap":  "#F2D63B",  # PCB yellow capacitor
}

MAT_Z = 0.025  # Height of the 5.0m x 3.0m booth floor platform


def hex_to_linear_rgba(hex_str, alpha=1.0):
    h = hex_str.lstrip("#")
    r = int(h[0:2], 16) / 255.0
    g = int(h[2:4], 16) / 255.0
    b = int(h[4:6], 16) / 255.0

    def to_lin(c):
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

    return (to_lin(r), to_lin(g), to_lin(b), alpha)


def safe_clear_scene():
    """Safely clear all scene objects & orphan data without breaking MCP addon."""
    if bpy.context.active_object and bpy.context.active_object.mode != 'OBJECT':
        try:
            bpy.ops.object.mode_set(mode='OBJECT')
        except Exception:
            pass

    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)

    for col in list(bpy.data.collections):
        bpy.data.collections.remove(col)

    for block_list in (
        bpy.data.meshes,
        bpy.data.materials,
        bpy.data.images,
        bpy.data.cameras,
        bpy.data.lights,
        bpy.data.curves,
    ):
        for blk in list(block_list):
            if blk.users == 0:
                try:
                    block_list.remove(blk)
                except Exception:
                    pass


def get_or_create_collection(name, parent=None):
    if name in bpy.data.collections:
        return bpy.data.collections[name]
    col = bpy.data.collections.new(name)
    if parent is None:
        bpy.context.scene.collection.children.link(col)
    else:
        parent.children.link(col)
    return col


def link_obj(obj, col):
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)
    return obj


# ==============================================================================
# MATERIALS
# ==============================================================================

_MAT_CACHE = {}
_IMG_CACHE = {}


def load_image_cached(filename):
    path = os.path.join(ASSETS_DIR, filename)
    if filename in _IMG_CACHE and _IMG_CACHE[filename] is not None:
        return _IMG_CACHE[filename]
    if not os.path.exists(path):
        raise FileNotFoundError(f"Missing required texture: {path}")
    img = bpy.data.images.load(path, check_existing=True)
    img.colorspace_settings.name = 'sRGB'
    _IMG_CACHE[filename] = img
    return img


def make_pbr_mat(name, hex_color, roughness=0.45, metallic=0.0, specular=0.35, emission_strength=0.0, coat=0.0, alpha=1.0):
    if name in _MAT_CACHE:
        return _MAT_CACHE[name]
    mat = bpy.data.materials.new(name=name)
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    rgba = hex_to_linear_rgba(hex_color)
    bsdf.inputs["Base Color"].default_value = rgba
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = specular
    if "Coat Weight" in bsdf.inputs and coat > 0:
        bsdf.inputs["Coat Weight"].default_value = coat
    if emission_strength > 0:
        bsdf.inputs["Emission Color"].default_value = rgba
        bsdf.inputs["Emission Strength"].default_value = emission_strength
    if alpha < 1.0:
        bsdf.inputs["Alpha"].default_value = alpha
        if hasattr(mat, "surface_render_method"):
            mat.surface_render_method = 'BLENDED'

    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    _MAT_CACHE[name] = mat
    return mat


def make_image_mat(name, filename, use_alpha=False, emission_strength=0.06, roughness=0.72, alpha_cutoff=0.30):
    if name in _MAT_CACHE:
        return _MAT_CACHE[name]
    img = load_image_cached(filename)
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
        bsdf.inputs["Specular IOR Level"].default_value = 0.08

    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    if emission_strength > 0:
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = emission_strength

    if use_alpha:
        if alpha_cutoff > 0:
            math_node = nt.nodes.new("ShaderNodeMath")
            math_node.operation = 'GREATER_THAN'
            math_node.inputs[1].default_value = alpha_cutoff
            nt.links.new(tex.outputs["Alpha"], math_node.inputs[0])
            nt.links.new(math_node.outputs["Value"], bsdf.inputs["Alpha"])
        else:
            nt.links.new(tex.outputs["Alpha"], bsdf.inputs["Alpha"])
        if hasattr(mat, "surface_render_method"):
            mat.surface_render_method = 'DITHERED'

    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    _MAT_CACHE[name] = mat
    return mat


# ==============================================================================
# GEOMETRY PRIMITIVES
# ==============================================================================

def create_box(name, size, location, mat, col, rotation=(0, 0, 0), bevel=0.0):
    sx, sy, sz = size
    mesh = bpy.data.meshes.new(name + "_Mesh")
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(sx, sy, sz), verts=bm.verts)
    if bevel > 0:
        bmesh.ops.bevel(
            bm,
            geom=list(bm.edges),
            offset=bevel,
            segments=2,
            affect='EDGES',
            clamp_overlap=True,
        )
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new(name, mesh)
    obj.location = location
    obj.rotation_euler = rotation
    if mat:
        obj.data.materials.append(mat)
    link_obj(obj, col)
    return obj


def create_cylinder(name, radius, depth, location, mat, col, rotation=(0, 0, 0), segments=32, radius2=None):
    r2 = radius if radius2 is None else radius2
    mesh = bpy.data.meshes.new(name + "_Mesh")
    bm = bmesh.new()
    bmesh.ops.create_cone(
        bm,
        cap_ends=True,
        cap_tris=False,
        segments=segments,
        radius1=radius,
        radius2=r2,
        depth=depth,
    )
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new(name, mesh)
    obj.location = location
    obj.rotation_euler = rotation
    if mat:
        obj.data.materials.append(mat)
    for p in mesh.polygons:
        p.use_smooth = True
    link_obj(obj, col)
    return obj


def create_strut_between(name, p1, p2, radius, mat, col, segments=10):
    v1 = Vector(p1)
    v2 = Vector(p2)
    diff = v2 - v1
    length = diff.length
    if length < 1e-5:
        return None
    mid = (v1 + v2) * 0.5
    rot = diff.to_track_quat('Z', 'Y').to_euler()
    return create_cylinder(name, radius, length, mid, mat, col, rotation=rot, segments=segments)


def create_textured_plane(name, width, height, location, mat, col, rotation=(0, 0, 0), flip_u=False, double_sided=False):
    """Vertical plane in XZ facing -Y by default (normal = (0, -1, 0))."""
    hw = width * 0.5
    hh = height * 0.5
    mesh = bpy.data.meshes.new(name + "_Mesh")
    bm = bmesh.new()

    v0 = bm.verts.new((-hw, 0.0, -hh))
    v1 = bm.verts.new((hw, 0.0, -hh))
    v2 = bm.verts.new((hw, 0.0, hh))
    v3 = bm.verts.new((-hw, 0.0, hh))
    f = bm.faces.new((v0, v1, v2, v3))
    uv_layer = bm.loops.layers.uv.new("UVMap")
    u0, u1 = (1.0, 0.0) if flip_u else (0.0, 1.0)
    uvs = [(u0, 0.0), (u1, 0.0), (u1, 1.0), (u0, 1.0)]
    for loop, uv in zip(f.loops, uvs):
        loop[uv_layer].uv = uv

    if double_sided:
        b0 = bm.verts.new((hw, 0.004, -hh))
        b1 = bm.verts.new((-hw, 0.004, -hh))
        b2 = bm.verts.new((-hw, 0.004, hh))
        b3 = bm.verts.new((hw, 0.004, hh))
        fb = bm.faces.new((b0, b1, b2, b3))
        for loop, uv in zip(fb.loops, uvs):
            loop[uv_layer].uv = uv

    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new(name, mesh)
    obj.location = location
    obj.rotation_euler = rotation
    if mat:
        obj.data.materials.append(mat)
    link_obj(obj, col)
    return obj


def create_floor_textured_plane(name, width, depth, location, mat, col):
    """Horizontal plane in XY facing +Z, readable from -Y front & +Z top."""
    hw = width * 0.5
    hd = depth * 0.5
    mesh = bpy.data.meshes.new(name + "_Mesh")
    bm = bmesh.new()

    v0 = bm.verts.new((-hw, -hd, 0.0))
    v1 = bm.verts.new(( hw, -hd, 0.0))
    v2 = bm.verts.new(( hw,  hd, 0.0))
    v3 = bm.verts.new((-hw,  hd, 0.0))
    f = bm.faces.new((v0, v1, v2, v3))
    uv_layer = bm.loops.layers.uv.new("UVMap")
    uvs = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]
    for loop, uv in zip(f.loops, uvs):
        loop[uv_layer].uv = uv

    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new(name, mesh)
    obj.location = location
    if mat:
        obj.data.materials.append(mat)
    link_obj(obj, col)
    return obj


def create_chamfered_panel(name, width, depth, height, chamfer, location, mat, col, rotation=(0, 0, 0)):
    hw = width * 0.5
    hh = height * 0.5
    c = min(chamfer, hw * 0.45, hh * 0.45)
    pts = [
        (-hw + c, -hh),
        (hw - c, -hh),
        (hw, -hh + c),
        (hw, hh - c),
        (hw - c, hh),
        (-hw + c, hh),
        (-hw, hh - c),
        (-hw, -hh + c),
    ]
    mesh = bpy.data.meshes.new(name + "_Mesh")
    bm = bmesh.new()
    front_verts = [bm.verts.new((x, -depth * 0.5, z)) for (x, z) in pts]
    f = bm.faces.new(front_verts)
    geom = bmesh.ops.extrude_face_region(bm, geom=[f])
    extruded_verts = [e for e in geom["geom"] if isinstance(e, bmesh.types.BMVert)]
    bmesh.ops.translate(bm, verts=extruded_verts, vec=(0.0, depth, 0.0))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new(name, mesh)
    obj.location = location
    obj.rotation_euler = rotation
    if mat:
        obj.data.materials.append(mat)
    link_obj(obj, col)
    return obj


def create_tube_along_points(name, points, radius, mat, col, bevel_res=6):
    curve_data = bpy.data.curves.new(name=name + "_Curve", type='CURVE')
    curve_data.dimensions = '3D'
    curve_data.bevel_depth = radius
    curve_data.bevel_resolution = bevel_res
    curve_data.use_fill_caps = True

    spline = curve_data.splines.new('NURBS')
    spline.points.add(len(points) - 1)
    for i, pt in enumerate(points):
        spline.points[i].co = (pt[0], pt[1], pt[2], 1.0)
    spline.use_endpoint_u = True
    spline.order_u = min(4, len(points))

    obj = bpy.data.objects.new(name, curve_data)
    if mat:
        obj.data.materials.append(mat)
    link_obj(obj, col)
    return obj


# ==============================================================================
# 1. STUDIO CYCLORAMA & BOOTH PLATFORM
# ==============================================================================

def build_studio_cyclorama(col):
    mat_cyc = make_pbr_mat("Mat_Studio_Cyclorama", PALETTE["studio_bg"], roughness=0.72, specular=0.12)

    mesh = bpy.data.meshes.new("Studio_Cyclorama_Mesh")
    bm = bmesh.new()

    x_min, x_max = -30.0, 30.0
    profile = [(-26.0, 0.0), (6.2, 0.0)]
    r = 4.6
    segs = 24
    for i in range(1, segs + 1):
        ang = -math.pi * 0.5 + (math.pi * 0.5) * (i / segs)
        py = 6.2 + r * math.cos(ang)
        pz = r + r * math.sin(ang)
        profile.append((py, pz))
    profile.append((6.2 + r, 20.0))

    prev_pair = None
    for (py, pz) in profile:
        v_l = bm.verts.new((x_min, py, pz))
        v_r = bm.verts.new((x_max, py, pz))
        if prev_pair is not None:
            bm.faces.new((prev_pair[0], prev_pair[1], v_r, v_l))
        prev_pair = (v_l, v_r)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()

    for p in mesh.polygons:
        p.use_smooth = True

    cyc = bpy.data.objects.new("Studio_Cyclorama", mesh)
    cyc.data.materials.append(mat_cyc)
    link_obj(cyc, col)

    # Booth 5.0m x 3.0m Exhibition Floor Platform
    mat_floor = make_pbr_mat("Mat_Booth_Floor", PALETTE["floor_mat"], roughness=0.52, specular=0.22)
    mat_obs = make_pbr_mat("Mat_Obsidian", PALETTE["obsidian"], roughness=0.40, metallic=0.15)
    mat_verm = make_pbr_mat("Mat_Vermilion", PALETTE["vermilion"], roughness=0.36, metallic=0.05)
    mat_teal = make_pbr_mat("Mat_Teal", PALETTE["teal"], roughness=0.35, emission_strength=0.15)

    create_box("Booth_Floor_Mat", (5.00, 3.00, MAT_Z), (0.0, 1.50, MAT_Z * 0.5), mat_floor, col, bevel=0.005)
    create_box("Booth_Floor_Trim_Front", (5.04, 0.04, 0.022), (0.0, -0.01, 0.011), mat_obs, col)
    create_box("Booth_Floor_Trim_Back",  (5.04, 0.04, 0.022), (0.0, 3.01, 0.011), mat_obs, col)
    create_box("Booth_Floor_Trim_Left",  (0.04, 3.04, 0.022), (-2.51, 1.50, 0.011), mat_obs, col)
    create_box("Booth_Floor_Trim_Right", (0.04, 3.04, 0.022), (2.51, 1.50, 0.011), mat_obs, col)

    for sx in (-1.38, -0.18, 0.18, 1.38):
        create_box(f"Floor_Guide_{sx:.2f}", (0.03, 0.42, 0.003), (sx, 0.36, MAT_Z + 0.0015), mat_teal, col)
    create_box("Floor_Threshold_Accent", (4.10, 0.035, 0.003), (0.0, 0.05, MAT_Z + 0.0015), mat_verm, col)


# ==============================================================================
# 2. BOOTH STRUCTURE, LAYERED 3-TIER PORTAL, BACKDROP & ROOF
# ==============================================================================

def build_booth_architecture(col_struct, col_roof):
    mat_obs = make_pbr_mat("Mat_Obsidian", PALETTE["obsidian"], roughness=0.40, metallic=0.15)
    mat_ivory = make_pbr_mat("Mat_Ivory", PALETTE["ivory"], roughness=0.42, specular=0.25)
    mat_verm = make_pbr_mat("Mat_Vermilion", PALETTE["vermilion"], roughness=0.35)
    mat_gold = make_pbr_mat("Mat_Gold", PALETTE["gold"], roughness=0.32, metallic=0.55)
    mat_teal = make_pbr_mat("Mat_Teal", PALETTE["teal"], roughness=0.35)
    mat_slate = make_pbr_mat("Mat_Slate", PALETTE["slate"], roughness=0.42, metallic=0.25)
    mat_steel = make_pbr_mat("Mat_Steel", PALETTE["steel"], roughness=0.30, metallic=0.80)

    # --- A. 2 FRONT WRAPPED PILLARS ---
    mat_pillar = make_image_mat("Mat_Pillar_Wrap", "pillar_wrap.png", use_alpha=False, emission_strength=0.06)
    for side, px in (("Left", -2.37), ("Right", 2.37)):
        p_h = 2.50 - MAT_Z
        p_zc = MAT_Z + p_h * 0.5
        create_box(f"Pillar_Core_{side}", (0.26, 0.26, p_h), (px, 0.0, p_zc), mat_obs, col_struct, bevel=0.008)
        create_box(f"Pillar_Base_{side}", (0.30, 0.30, 0.045), (px, 0.0, MAT_Z + 0.0225), mat_slate, col_struct, bevel=0.005)
        create_box(f"Pillar_Cap_{side}",  (0.29, 0.29, 0.040), (px, 0.0, 2.50), mat_gold, col_struct, bevel=0.004)
        for dx in (-0.132, 0.132):
            create_box(f"Pillar_Rail_{side}_{dx:.2f}", (0.012, 0.014, p_h - 0.06), (px + dx, -0.128, p_zc), mat_gold, col_struct)
        create_textured_plane(
            f"Pillar_Front_Graphic_{side}",
            width=0.246, height=p_h - 0.05,
            location=(px, -0.132, p_zc + 0.01),
            mat=mat_pillar, col=col_struct
        )
        rot_z = -math.pi * 0.5 if side == "Left" else math.pi * 0.5
        ox = px - 0.132 if side == "Left" else px + 0.132
        create_textured_plane(
            f"Pillar_Outer_Graphic_{side}",
            width=0.246, height=p_h - 0.05,
            location=(ox, 0.0, p_zc + 0.01),
            mat=mat_pillar, col=col_struct,
            rotation=(0.0, 0.0, rot_z)
        )

    # --- B. REAR & SIDE FRAME ---
    for side, rx in (("Left", -2.46), ("Right", 2.46)):
        create_box(f"Rear_Post_{side}", (0.075, 0.075, 2.60 - MAT_Z), (rx, 2.96, MAT_Z + (2.60 - MAT_Z) * 0.5), mat_slate, col_struct)
        create_box(f"Side_Base_Rail_{side}", (0.06, 2.86, 0.06), (rx, 1.50, MAT_Z + 0.03), mat_obs, col_struct)
        create_box(f"Side_Top_Beam_{side}", (0.08, 2.98, 0.09), (rx, 1.50, 2.58), mat_obs, col_roof)
        create_box(f"Side_Top_Accent_{side}", (0.09, 2.90, 0.025), (rx, 1.50, 2.635), mat_gold, col_roof)

    create_box("Rear_Top_Beam", (4.98, 0.08, 0.09), (0.0, 2.96, 2.58), mat_obs, col_roof)

    # --- C. ROOF CANOPY & TRUSSES ---
    canopy_mesh = bpy.data.meshes.new("Roof_Canopy_Mesh")
    bm = bmesh.new()
    v_fl = bm.verts.new((-2.50, 0.04, 2.63))
    v_fr = bm.verts.new(( 2.50, 0.04, 2.63))
    v_rl = bm.verts.new((-2.50, 1.50, 3.16))
    v_rr = bm.verts.new(( 2.50, 1.50, 3.16))
    v_bl = bm.verts.new((-2.50, 2.98, 2.63))
    v_br = bm.verts.new(( 2.50, 2.98, 2.63))
    bm.faces.new((v_fl, v_fr, v_rr, v_rl))
    bm.faces.new((v_rl, v_rr, v_br, v_bl))
    bm.faces.new((v_fl, v_rl, v_bl))
    bm.faces.new((v_fr, v_br, v_rr))
    bmesh.ops.solidify(bm, geom=list(bm.faces), thickness=0.025)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(canopy_mesh)
    bm.free()
    canopy_obj = bpy.data.objects.new("Booth_Roof_Canopy", canopy_mesh)
    canopy_obj.data.materials.append(mat_ivory)
    link_obj(canopy_obj, col_roof)

    for ry in (0.75, 1.50, 2.25):
        create_box(f"Roof_Rafter_{ry:.2f}", (4.88, 0.045, 0.045), (0.0, ry, 2.60), mat_steel, col_roof)

    # --- D. TIER 2: MAIN SCHOOL TITLE BAR (4.96m x 0.558m, Z=2.50..3.06) ---
    mat_title = make_image_mat("Mat_School_Title_Bar", "school_title_bar.png", use_alpha=True, emission_strength=0.07)
    title_w, title_h = 4.96, 0.558
    title_zc = 2.50 + title_h * 0.5
    create_box("Title_Bar_Backing_Main", (4.50, 0.07, 0.45), (0.0, 0.025, title_zc), mat_obs, col_roof, bevel=0.008)
    for side, cx in (("Left", -2.21), ("Right", 2.21)):
        create_chamfered_panel(f"Title_Crest_Back_{side}", 0.51, 0.075, 0.51, 0.13, (cx, 0.025, title_zc), mat_obs, col_roof)
    create_textured_plane("Portal_School_Title_Bar", title_w, title_h, (0.0, -0.022, title_zc), mat_title, col_roof)

    # --- E. TIER 1: STEPPED CROWN HEADER ("UET S-TECH STATION", 2.80m x 0.560m, Z=3.04..3.60) ---
    mat_crown = make_image_mat("Mat_Crown_Header", "crown_header.png", use_alpha=True, emission_strength=0.08)
    crown_w, crown_h = 2.80, 0.560
    crown_zc = 3.04 + crown_h * 0.5
    create_chamfered_panel("Crown_Back_Center", 1.92, 0.075, 0.52, 0.09, (0.0, 0.015, crown_zc), mat_obs, col_roof)
    create_chamfered_panel("Crown_Back_Wings",  2.72, 0.065, 0.36, 0.06, (0.0, 0.020, crown_zc - 0.055), mat_obs, col_roof)
    create_textured_plane("Portal_Crown_Header", crown_w, crown_h, (0.0, -0.032, crown_zc), mat_crown, col_roof)

    # --- F. TIER 3: HANGING SUB-BANNER & PENNANT BUNTING ---
    mat_sub = make_image_mat("Mat_Sub_Banner", "sub_banner.png", use_alpha=True, emission_strength=0.07)
    sub_w, sub_h = 2.16, 0.312
    sub_zc = 2.275
    sub_y = 0.10
    create_chamfered_panel("Sub_Banner_Backing", 1.98, 0.032, 0.27, 0.05, (0.0, sub_y + 0.02, sub_zc), mat_obs, col_roof)
    create_textured_plane("Portal_Sub_Banner", sub_w, sub_h, (0.0, sub_y - 0.002, sub_zc), mat_sub, col_roof)
    for sx in (-0.82, 0.82):
        create_cylinder(f"Sub_Banner_Rod_{sx:.2f}", 0.006, 0.14, (sx, sub_y + 0.015, 2.46), mat_steel, col_roof, segments=12)

    flag_mats = [mat_verm, mat_gold, mat_ivory, mat_teal]
    for side, x_start, x_end in (("Left", -2.23, -1.04), ("Right", 1.04, 2.23)):
        n_pts = 11
        str_pts = []
        for i in range(n_pts):
            t = i / (n_pts - 1)
            fx = x_start + (x_end - x_start) * t
            sag = 0.10 * math.sin(math.pi * t)
            fz = 2.50 - 0.05 * (t if side == "Left" else (1.0 - t)) - sag
            str_pts.append((fx, 0.10, fz))
        create_tube_along_points(f"Bunting_Cord_{side}", str_pts, 0.004, mat_obs, col_roof, bevel_res=4)

        n_flags = 7
        for i in range(n_flags):
            t = (i + 0.5) / n_flags
            fx = x_start + (x_end - x_start) * t
            sag = 0.10 * math.sin(math.pi * t)
            fz = 2.50 - 0.05 * (t if side == "Left" else (1.0 - t)) - sag
            t2 = min(1.0, t + 0.05)
            fx2 = x_start + (x_end - x_start) * t2
            fz2 = 2.50 - 0.05 * (t2 if side == "Left" else (1.0 - t2)) - 0.10 * math.sin(math.pi * t2)
            slope = math.atan2(fz2 - fz, fx2 - fx)

            f_mesh = bpy.data.meshes.new(f"Bunting_Flag_{side}_{i}_Mesh")
            bm = bmesh.new()
            v0 = bm.verts.new((-0.052, 0.0, 0.0))
            v1 = bm.verts.new(( 0.052, 0.0, 0.0))
            v2 = bm.verts.new(( 0.0,   0.0, -0.115))
            bm.faces.new((v0, v1, v2))
            bmesh.ops.solidify(bm, geom=list(bm.faces), thickness=0.004)
            bm.to_mesh(f_mesh)
            bm.free()

            f_obj = bpy.data.objects.new(f"Bunting_Flag_{side}_{i}", f_mesh)
            f_obj.location = (fx, 0.10, fz)
            f_obj.rotation_euler = (0.0, -slope, 0.0)
            f_obj.data.materials.append(flag_mats[i % len(flag_mats)])
            link_obj(f_obj, col_roof)

    # --- G. PANORAMIC NANO BANANA BACKDROP (4.96m x 2.60m) ---
    mat_backdrop = make_image_mat("Mat_Backdrop_Final", "backdrop_final.png", use_alpha=False, emission_strength=0.09, roughness=0.75)
    bd_h = 2.575
    bd_zc = MAT_Z + bd_h * 0.5
    create_box("Backdrop_Wall_Core", (4.98, 0.04, bd_h + 0.02), (0.0, 2.97, bd_zc), mat_obs, col_struct)
    create_textured_plane("Backdrop_Panoramic_Mural", 4.92, bd_h - 0.02, (0.0, 2.948, bd_zc), mat_backdrop, col_struct)


# ==============================================================================
# 3. OVERHEAD CENTERPIECE — REAL-SCALE UAV 1.5m x 1.5m (from Docs 3. AC)
# ==============================================================================

def build_overhead_uav_150(col_roof):
    """True 1.50m x 1.50m diagonal-span X-quadcopter UAV suspended by 4 thin cords."""
    mat_ivory = make_pbr_mat("Mat_Ivory", PALETTE["ivory"], roughness=0.35, coat=0.25)
    mat_obs = make_pbr_mat("Mat_Obsidian", PALETTE["obsidian"], roughness=0.32, metallic=0.20)
    mat_carbon = make_pbr_mat("Mat_Carbon", PALETTE["carbon"], roughness=0.38, metallic=0.35)
    mat_verm = make_pbr_mat("Mat_Vermilion", PALETTE["vermilion"], roughness=0.32)
    mat_gold = make_pbr_mat("Mat_Gold", PALETTE["gold"], roughness=0.28, metallic=0.65)
    mat_teal_glow = make_pbr_mat("Mat_Teal_Glow", PALETTE["teal"], roughness=0.25, emission_strength=1.4)
    mat_steel = make_pbr_mat("Mat_Steel", PALETTE["steel"], roughness=0.30, metallic=0.80)

    # Tilted ~22 deg forward so front & 3/4 views showcase full 1.5m X-frame & AI camera gimbal!
    uav_loc = Vector((0.0, 1.48, 1.98))
    uav_rot = (math.radians(-22.0), math.radians(0.0), math.radians(0.0))

    root = bpy.data.objects.new("Overhead_UAV_150_Root", None)
    root.location = uav_loc
    root.rotation_euler = uav_rot
    link_obj(root, col_roof)

    def attach(obj):
        obj.parent = root
        return obj

    # Central Aerospace Fuselage (Octagonal industrial hub)
    attach(create_chamfered_panel("UAV_Center_Deck", 0.36, 0.34, 0.085, 0.06, (0, 0, 0.0), mat_ivory, col_roof, rotation=(math.pi * 0.5, 0, 0)))
    attach(create_box("UAV_Top_Canopy", (0.24, 0.32, 0.075), (0, 0.0, 0.055), mat_ivory, col_roof, bevel=0.025))
    attach(create_box("UAV_Vermilion_Trim", (0.25, 0.22, 0.022), (0, 0.0, 0.072), mat_verm, col_roof, bevel=0.006))
    attach(create_box("UAV_Gold_Electronics", (0.14, 0.14, 0.018), (0, 0.0, 0.095), mat_gold, col_roof, bevel=0.004))

    # Front AI Gimbal Camera hanging below fuselage
    attach(create_box("UAV_Gimbal_Bracket", (0.10, 0.09, 0.065), (0, -0.14, -0.065), mat_obs, col_roof, bevel=0.008))
    attach(create_cylinder("UAV_Gimbal_Housing", 0.052, 0.075, (0, -0.17, -0.095), mat_obs, col_roof, rotation=(math.pi * 0.5, 0, 0), segments=24))
    attach(create_cylinder("UAV_Gimbal_Lens", 0.030, 0.020, (0, -0.21, -0.095), mat_teal_glow, col_roof, rotation=(math.pi * 0.5, 0, 0), segments=20))
    # Dual carbon landing skids underneath
    for sx in (-0.17, 0.17):
        attach(create_cylinder(f"UAV_Skid_{sx:.2f}", 0.010, 0.42, (sx, 0.0, -0.13), mat_carbon, col_roof, rotation=(math.pi * 0.5, 0, 0), segments=12))
        for sy in (-0.11, 0.11):
            attach(create_strut_between(f"UAV_SkidLeg_{sx:.2f}_{sy:.2f}", (sx * 0.72, sy, -0.03), (sx, sy, -0.13), 0.008, mat_carbon, col_roof, segments=10))

    # 4 Carbon X-Arms reaching +-0.53m in X and +-0.53m in Y => 1.50m diagonal rotor-to-rotor span!
    arm_xy = 0.53
    mat_rot = root.rotation_euler.to_matrix()
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            tag = f"{'L' if sx < 0 else 'R'}_{'F' if sy < 0 else 'B'}"
            hub_local = Vector((sx * arm_xy, sy * arm_xy, 0.02))
            # Carbon arm tube
            attach(create_strut_between(f"UAV_Arm_{tag}", (sx * 0.14, sy * 0.14, 0.0), hub_local, 0.016, mat_carbon, col_roof, segments=14))
            # Gold reinforcement collar near motor
            attach(create_cylinder(f"UAV_Motor_{tag}", 0.036, 0.052, hub_local + Vector((0, 0, 0.015)), mat_verm, col_roof, segments=20))
            attach(create_cylinder(f"UAV_MotorCap_{tag}", 0.024, 0.016, hub_local + Vector((0, 0, 0.048)), mat_gold, col_roof, segments=16))
            # Locked twin-blade carbon propeller (diameter 0.42m -> total span 1.50m x 1.50m!)
            prop_ang = math.radians(32 * sx * sy)
            attach(create_box(f"UAV_Prop_{tag}", (0.40, 0.032, 0.008), hub_local + Vector((0, 0, 0.044)), mat_carbon, col_roof, rotation=(0, 0, prop_ang), bevel=0.002))
            # Protective Rotor Safety Guard Ring (torus-like segmented ring)
            ring_r = 0.22
            n_seg = 24
            ring_pts = []
            for k in range(n_seg + 1):
                a = 2.0 * math.pi * (k / n_seg)
                ring_pts.append((hub_local.x + ring_r * math.cos(a), hub_local.y + ring_r * math.sin(a), hub_local.z + 0.038))
            ring_obj = create_tube_along_points(f"UAV_GuardRing_{tag}", ring_pts, 0.008, mat_verm if sy < 0 else mat_obs, col_roof, bevel_res=4)
            attach(ring_obj)

            # Suspension cord from this rotor hub (world coords) straight up to roof beam Z=2.60m
            hub_world = uav_loc + (mat_rot @ (hub_local + Vector((0, 0, 0.04))))
            roof_anchor = Vector((hub_world.x, hub_world.y, 2.60))
            create_strut_between(f"UAV_RigCord_{tag}", hub_world, roof_anchor, 0.0022, mat_steel, col_roof, segments=8)


# ==============================================================================
# 4. STRICTLY ONLY 2 TABLES + 4 TABLETOP STATIONS (TRẠM 1, 4 ON BÀN 1 | TRẠM 2, 3 ON BÀN 2)
# ==============================================================================

def build_two_tables_and_stations(col_tables, col_props_3d):
    mat_ivory = make_pbr_mat("Mat_Ivory", PALETTE["ivory"], roughness=0.38, specular=0.28)
    mat_obs = make_pbr_mat("Mat_Obsidian", PALETTE["obsidian"], roughness=0.40, metallic=0.15)
    mat_verm = make_pbr_mat("Mat_Vermilion", PALETTE["vermilion"], roughness=0.35)
    mat_gold = make_pbr_mat("Mat_Gold", PALETTE["gold"], roughness=0.30, metallic=0.60)
    mat_teal = make_pbr_mat("Mat_Teal", PALETTE["teal"], roughness=0.32)
    mat_teal_glow = make_pbr_mat("Mat_Teal_Glow", PALETTE["teal"], roughness=0.25, emission_strength=1.4)
    mat_red_glow = make_pbr_mat("Mat_Red_LED", "#FF2A1A", roughness=0.20, emission_strength=2.2)
    mat_slate = make_pbr_mat("Mat_Slate", PALETTE["slate"], roughness=0.42, metallic=0.25)
    mat_steel = make_pbr_mat("Mat_Steel", PALETTE["steel"], roughness=0.28, metallic=0.80)
    mat_wood = make_pbr_mat("Mat_Wood", PALETTE["wood"], roughness=0.58)
    mat_bin_green = make_pbr_mat("Mat_Bin_Green", PALETTE["bin_green"], roughness=0.38)
    mat_bin_blue = make_pbr_mat("Mat_Bin_Blue", PALETTE["bin_blue"], roughness=0.38)
    mat_bin_orange = make_pbr_mat("Mat_Bin_Orange", PALETTE["bin_orange"], roughness=0.38)
    mat_sprout = make_pbr_mat("Mat_Sprout", PALETTE["sprout"], roughness=0.45)
    mat_soil = make_pbr_mat("Mat_Soil", PALETTE["soil"], roughness=0.85)
    mat_wand_blue = make_pbr_mat("Mat_Wand_Blue", PALETTE["wand_blue"], roughness=0.35)
    mat_glass_dome = make_pbr_mat("Mat_IoT_GlassDome", "#DCEFF2", roughness=0.08, specular=0.65, alpha=0.26)

    # STRICTLY ONLY 2 TABLES (1.40m x 0.70m x 0.75m each, 0.16m center gap)
    table_w = 1.40
    table_d = 0.70
    table_h = 0.75
    top_z = MAT_Z + table_h  # 0.775m

    table_specs = [
        ("Table_01_Left_Tram1_4",  -0.78, "table_1_front.png", "Mat_Table1_Front"),
        ("Table_02_Right_Tram2_3", +0.78, "table_2_front.png", "Mat_Table2_Front"),
    ]

    for t_name, tx, tex_file, mat_name in table_specs:
        ty = 1.07  # Y: 0.72..1.42m
        create_box(f"{t_name}_Top", (table_w, table_d, 0.036), (tx, ty, top_z - 0.018), mat_ivory, col_tables, bevel=0.005)
        create_box(f"{t_name}_EdgeTrim", (table_w + 0.012, table_d + 0.012, 0.018), (tx, ty, top_z - 0.038), mat_obs, col_tables, bevel=0.003)

        for lx in (-table_w * 0.45, table_w * 0.45):
            for ly in (-table_d * 0.42, table_d * 0.42):
                create_cylinder(
                    f"{t_name}_Leg_{lx:.2f}_{ly:.2f}",
                    0.018, table_h - 0.04,
                    (tx + lx, ty + ly, MAT_Z + (table_h - 0.04) * 0.5),
                    mat_obs, col_tables, segments=16
                )

        skirt_h = table_h - 0.036
        skirt_zc = MAT_Z + skirt_h * 0.5
        create_box(f"{t_name}_Skirt_FrontCore", (table_w, 0.018, skirt_h), (tx, ty - table_d * 0.5 + 0.009, skirt_zc), mat_obs, col_tables)
        create_box(f"{t_name}_Skirt_Left",  (0.018, table_d, skirt_h), (tx - table_w * 0.5 + 0.009, ty, skirt_zc), mat_obs, col_tables)
        create_box(f"{t_name}_Skirt_Right", (0.018, table_d, skirt_h), (tx + table_w * 0.5 - 0.009, ty, skirt_zc), mat_obs, col_tables)

        mat_tf = make_image_mat(mat_name, tex_file, use_alpha=False, emission_strength=0.06)
        create_textured_plane(
            f"{t_name}_Front_Graphic",
            width=table_w, height=table_h - 0.015,
            location=(tx, ty - table_d * 0.5 - 0.003, MAT_Z + (table_h - 0.015) * 0.5),
            mat=mat_tf, col=col_tables
        )

    # --------------------------------------------------------------------------
    # BÀN 1 LEFT — TRẠM 1 (HỌC TẬP TỐT): MÊ CUNG MICROMOUSE + XE DÒ LINE + LAPTOP
    # --------------------------------------------------------------------------
    mz_x, mz_y = -1.16, 0.98
    maze_size = 0.46
    create_box("T1_Maze_Base", (maze_size, maze_size, 0.014), (mz_x, mz_y, top_z + 0.007), mat_obs, col_props_3d, bevel=0.002)
    wall_h = 0.044
    wall_z = top_z + 0.014 + wall_h * 0.5
    hw = maze_size * 0.5 - 0.008
    # Outer white walls + red top rails
    for w_tag, sz, pos in (
        ("N", (maze_size, 0.012, wall_h), (mz_x, mz_y + hw, wall_z)),
        ("S", (maze_size, 0.012, wall_h), (mz_x, mz_y - hw, wall_z)),
        ("W", (0.012, maze_size, wall_h), (mz_x - hw, mz_y, wall_z)),
        ("E", (0.012, maze_size, wall_h), (mz_x + hw, mz_y, wall_z)),
    ):
        create_box(f"T1_Maze_Wall_{w_tag}", sz, pos, mat_ivory, col_props_3d)
        create_box(f"T1_Maze_Rail_{w_tag}", (sz[0], sz[1], 0.007), (pos[0], pos[1], wall_z + wall_h * 0.5 + 0.0035), mat_verm, col_props_3d)

    inner_walls = [
        ((0.26, 0.010, wall_h), (-0.06,  0.11)),
        ((0.24, 0.010, wall_h), ( 0.06, -0.09)),
        ((0.010, 0.22, wall_h), (-0.11, -0.04)),
        ((0.010, 0.20, wall_h), ( 0.11,  0.04)),
        ((0.14, 0.010, wall_h), ( 0.00,  0.00)),
    ]
    for idx, (sz, (dx, dy)) in enumerate(inner_walls):
        create_box(f"T1_Maze_In_{idx}", sz, (mz_x + dx, mz_y + dy, wall_z), mat_ivory, col_props_3d)
        create_box(f"T1_Maze_InCap_{idx}", (sz[0], sz[1], 0.006), (mz_x + dx, mz_y + dy, wall_z + wall_h * 0.5 + 0.003), mat_verm, col_props_3d)

    # Micromouse Robot inside maze
    mm_x, mm_y = mz_x - 0.02, mz_y - 0.14
    create_box("T1_Micromouse_Body", (0.068, 0.080, 0.026), (mm_x, mm_y, top_z + 0.032), mat_verm, col_props_3d, bevel=0.006)
    create_box("T1_Micromouse_PCB",  (0.052, 0.062, 0.008), (mm_x, mm_y, top_z + 0.048), mat_gold, col_props_3d)
    create_box("T1_Micromouse_IR",   (0.046, 0.010, 0.010), (mm_x, mm_y + 0.040, top_z + 0.034), mat_teal_glow, col_props_3d)
    for wx in (-0.038, 0.038):
        create_cylinder(f"T1_MM_Wheel_{wx:.2f}", 0.016, 0.012, (mm_x + wx, mm_y, top_z + 0.030), mat_obs, col_props_3d, rotation=(0, math.pi * 0.5, 0), segments=16)

    # Xe dò line (Line-Follower Car) on compact track strip behind maze
    lf_x, lf_y = -1.24, 1.31
    create_box("T1_LineTrack_Pad",  (0.32, 0.14, 0.006), (lf_x, lf_y, top_z + 0.003), mat_ivory, col_props_3d)
    create_box("T1_LineTrack_Line", (0.28, 0.016, 0.002), (lf_x, lf_y, top_z + 0.007), mat_obs, col_props_3d)
    create_box("T1_LineCar_Body",   (0.11, 0.075, 0.028), (lf_x + 0.02, lf_y, top_z + 0.028), mat_teal, col_props_3d, bevel=0.005)
    create_box("T1_LineCar_Sensor", (0.016, 0.065, 0.010), (lf_x - 0.042, lf_y, top_z + 0.018), mat_verm, col_props_3d)
    for lx in (-0.035, 0.035):
        for ly in (-0.042, 0.042):
            create_cylinder(f"T1_LineCar_W_{lx:.2f}_{ly:.2f}", 0.014, 0.010, (lf_x + 0.02 + lx, lf_y + ly, top_z + 0.020), mat_obs, col_props_3d, rotation=(math.pi * 0.5, 0, 0), segments=14)

    # Telemetry Laptop (back center-left of Table 1)
    lp_x, lp_y = -0.89, 1.29
    create_box("T1_Laptop_Base", (0.24, 0.16, 0.012), (lp_x, lp_y, top_z + 0.006), mat_slate, col_props_3d, rotation=(0, 0, math.radians(8)), bevel=0.002)
    create_box("T1_Laptop_Lid",  (0.24, 0.010, 0.15), (lp_x - 0.010, lp_y + 0.075, top_z + 0.082), mat_obs, col_props_3d, rotation=(math.radians(-16), 0, math.radians(8)), bevel=0.002)
    create_box("T1_Laptop_Screen", (0.22, 0.004, 0.132), (lp_x - 0.008, lp_y + 0.068, top_z + 0.082), mat_teal_glow, col_props_3d, rotation=(math.radians(-16), 0, math.radians(8)))

    # --------------------------------------------------------------------------
    # BÀN 1 RIGHT — TRẠM 4 (TÌNH NGUYỆN TỐT): LỒNG ƯƠM IoT + ROBOT ARM 4-DOF + 3 THÙNG RÁC MINI
    # --------------------------------------------------------------------------
    # 1. Lồng ươm IoT xanh (Black smart base + mini OLED + green sprouts + clear glass hemisphere dome)
    iot_x, iot_y = -0.64, 0.99
    create_cylinder("T4_IoT_Base", 0.105, 0.052, (iot_x, iot_y, top_z + 0.026), mat_obs, col_props_3d, segments=28)
    create_box("T4_IoT_MiniOLED", (0.056, 0.012, 0.028), (iot_x, iot_y - 0.102, top_z + 0.028), mat_teal_glow, col_props_3d)
    create_cylinder("T4_IoT_Soil", 0.092, 0.016, (iot_x, iot_y, top_z + 0.054), mat_soil, col_props_3d, segments=24)
    # 5 Cute 3D green sprouts inside the dome
    sprout_offsets = [(0.0, 0.0, 0.068), (-0.038, 0.024, 0.056), (0.040, 0.018, 0.060), (-0.022, -0.036, 0.052), (0.030, -0.032, 0.055)]
    for si, (sx, sy, sh) in enumerate(sprout_offsets):
        create_cylinder(f"T4_Sprout_Stem_{si}", 0.005, sh, (iot_x + sx, iot_y + sy, top_z + 0.060 + sh * 0.5), mat_sprout, col_props_3d, segments=8)
        create_box(f"T4_Sprout_LeafL_{si}", (0.024, 0.012, 0.006), (iot_x + sx - 0.011, iot_y + sy, top_z + 0.060 + sh), mat_sprout, col_props_3d, rotation=(0, math.radians(-22), 0))
        create_box(f"T4_Sprout_LeafR_{si}", (0.024, 0.012, 0.006), (iot_x + sx + 0.011, iot_y + sy, top_z + 0.060 + sh), mat_sprout, col_props_3d, rotation=(0, math.radians(22), 0))
    # Clear Glass Hemisphere Dome
    dome_mesh = bpy.data.meshes.new("T4_IoT_GlassDome_Mesh")
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=28, v_segments=16, radius=0.098)
    to_del = [v for v in bm.verts if v.co.z < -0.002]
    bmesh.ops.delete(bm, geom=to_del, context='VERTS')
    bmesh.ops.solidify(bm, geom=list(bm.faces), thickness=0.004)
    bm.to_mesh(dome_mesh)
    bm.free()
    for p in dome_mesh.polygons:
        p.use_smooth = True
    dome_obj = bpy.data.objects.new("T4_IoT_GlassDome", dome_mesh)
    dome_obj.location = (iot_x, iot_y, top_z + 0.052)
    dome_obj.data.materials.append(mat_glass_dome)
    link_obj(dome_obj, col_props_3d)

    # 2. Cánh tay Robot 4-DOF
    arm_x, arm_y = -0.34, 1.15
    create_cylinder("T4_Arm_Base", 0.082, 0.034, (arm_x, arm_y, top_z + 0.017), mat_obs, col_props_3d, segments=28)
    create_cylinder("T4_Arm_Turret", 0.054, 0.052, (arm_x, arm_y, top_z + 0.060), mat_verm, col_props_3d, segments=24)
    create_box("T4_Arm_Link1", (0.042, 0.042, 0.195), (arm_x + 0.015, arm_y - 0.036, top_z + 0.160), mat_ivory, col_props_3d, rotation=(math.radians(24), math.radians(8), 0), bevel=0.006)
    create_cylinder("T4_Arm_Elbow", 0.030, 0.064, (arm_x + 0.032, arm_y - 0.082, top_z + 0.248), mat_gold, col_props_3d, rotation=(0, math.pi * 0.5, math.radians(-10)), segments=20)
    create_box("T4_Arm_Link2", (0.034, 0.175, 0.034), (arm_x + 0.048, arm_y - 0.165, top_z + 0.228), mat_ivory, col_props_3d, rotation=(math.radians(-16), 0, math.radians(8)), bevel=0.005)
    create_cylinder("T4_Arm_Wrist", 0.022, 0.034, (arm_x + 0.062, arm_y - 0.242, top_z + 0.198), mat_obs, col_props_3d, segments=16)
    for gx in (-0.020, 0.020):
        create_box(f"T4_Gripper_{gx:.2f}", (0.009, 0.020, 0.056), (arm_x + 0.062 + gx, arm_y - 0.245, top_z + 0.160), mat_verm, col_props_3d)
    create_box("T4_Eco_Cube", (0.030, 0.030, 0.030), (arm_x + 0.062, arm_y - 0.245, top_z + 0.142), mat_bin_blue, col_props_3d, bevel=0.004)

    # 3. 3 Thùng rác mini (Green Hữu cơ, Blue Tái chế, Orange Vô cơ)
    bin_specs = [
        ("HuuCo_Green",  -0.44, mat_bin_green),
        ("TaiChe_Blue",  -0.32, mat_bin_blue),
        ("VoCo_Orange",  -0.20, mat_bin_orange),
    ]
    for b_tag, bx, bmat in bin_specs:
        by = 0.84
        create_box(f"T4_Bin_{b_tag}", (0.084, 0.084, 0.105), (bx, by, top_z + 0.0525), bmat, col_props_3d, bevel=0.005)
        create_box(f"T4_Bin_Rim_{b_tag}", (0.090, 0.090, 0.012), (bx, by, top_z + 0.105), mat_ivory, col_props_3d)

    # --------------------------------------------------------------------------
    # BÀN 2 LEFT — TRẠM 2 (THỂ LỰC TỐT): STEADY HAND 1.5m (Wood base, Copper wire, Blue wand, Red LED + Buzzer)
    # --------------------------------------------------------------------------
    sh_x, sh_y = 0.44, 1.05
    create_box("T2_Steady_WoodBase", (0.54, 0.25, 0.048), (sh_x, sh_y, top_z + 0.024), mat_wood, col_props_3d, bevel=0.005)
    create_box("T2_Steady_TrimBar",  (0.544, 0.014, 0.014), (sh_x, sh_y - 0.122, top_z + 0.024), mat_obs, col_props_3d)
    for sx in (-0.22, 0.22):
        create_cylinder(f"T2_Post_{sx:.2f}", 0.014, 0.10, (sh_x + sx, sh_y, top_z + 0.095), mat_obs, col_props_3d, segments=16)
    create_cylinder("T2_Alarm_RedLED", 0.024, 0.036, (sh_x - 0.16, sh_y - 0.070, top_z + 0.066), mat_red_glow, col_props_3d, segments=20)
    create_cylinder("T2_Black_Buzzer", 0.022, 0.026, (sh_x + 0.16, sh_y - 0.070, top_z + 0.061), mat_obs, col_props_3d, segments=20)

    # Wavy 1.5m Copper-Gold Orbital Wire Path
    wire_pts = [
        (sh_x - 0.22, sh_y, top_z + 0.135),
        (sh_x - 0.17, sh_y, top_z + 0.315),
        (sh_x - 0.09, sh_y, top_z + 0.165),
        (sh_x - 0.01, sh_y, top_z + 0.365),
        (sh_x + 0.07, sh_y, top_z + 0.185),
        (sh_x + 0.15, sh_y, top_z + 0.325),
        (sh_x + 0.22, sh_y, top_z + 0.135),
    ]
    create_tube_along_points("T2_Copper_Wire_150cm", wire_pts, 0.0055, mat_gold, col_props_3d, bevel_res=6)

    # Blue Insulated Handheld Wand + Metal Loop Ring
    create_cylinder("T2_Blue_Wand_Handle", 0.012, 0.125, (sh_x - 0.15, sh_y - 0.155, top_z + 0.085), mat_wand_blue, col_props_3d, rotation=(math.radians(65), math.radians(-12), 0), segments=16)
    create_cylinder("T2_Wand_MetalRod",    0.003, 0.080, (sh_x - 0.15, sh_y - 0.075, top_z + 0.135), mat_steel, col_props_3d, rotation=(math.radians(65), math.radians(-12), 0), segments=10)

    # --------------------------------------------------------------------------
    # BÀN 2 RIGHT — TRẠM 3 (HỘI NHẬP TỐT): VÒNG QUAY VISA 8 NGÔN NGỮ + BẢNG NGÔN NGỮ × CODE + HỘ CHIẾU 5 SAO
    # --------------------------------------------------------------------------
    wh_x, wh_y = 0.98, 1.08
    wh_r = 0.175
    wh_zc = top_z + 0.225
    # Wooden/Obsidian Tabletop A-Frame Stand
    create_box("T3_Wheel_Base", (0.22, 0.16, 0.020), (wh_x, wh_y, top_z + 0.010), mat_wood, col_props_3d, bevel=0.004)
    for sx in (-0.055, 0.055):
        create_box(f"T3_Wheel_Leg_{sx:.2f}", (0.020, 0.024, 0.22), (wh_x + sx, wh_y + 0.028, top_z + 0.120), mat_obs, col_props_3d, rotation=(0, math.radians(-sx * 80), 0))
    # Circular wooden backing disc + Crisp RGBA visa_wheel_8lang.png face
    create_cylinder("T3_Wheel_BackDisc", wh_r - 0.003, 0.016, (wh_x, wh_y + 0.006, wh_zc), mat_wood, col_props_3d, rotation=(math.pi * 0.5, 0, 0), segments=36)
    mat_wheel = make_image_mat("Mat_Visa_Wheel_8Lang", "visa_wheel_8lang.png", use_alpha=True, emission_strength=0.08, alpha_cutoff=0.25)
    create_textured_plane("T3_Wheel_FrontGraphic", wh_r * 2.0, wh_r * 2.0, (wh_x, wh_y - 0.004, wh_zc), mat_wheel, col_props_3d)
    create_cylinder("T3_Wheel_HubPin", 0.014, 0.018, (wh_x, wh_y - 0.008, wh_zc), mat_gold, col_props_3d, rotation=(math.pi * 0.5, 0, 0), segments=18)

    # Red Top Pointer Arrow
    p_mesh = bpy.data.meshes.new("T3_Pointer_Mesh")
    bm = bmesh.new()
    v0 = bm.verts.new((-0.020, 0.0, 0.042))
    v1 = bm.verts.new(( 0.020, 0.0, 0.042))
    v2 = bm.verts.new(( 0.0,   0.0, -0.022))
    bm.faces.new((v0, v1, v2))
    bmesh.ops.solidify(bm, geom=list(bm.faces), thickness=0.012)
    bm.to_mesh(p_mesh)
    bm.free()
    ptr = bpy.data.objects.new("T3_Wheel_RedPointer", p_mesh)
    ptr.location = (wh_x, wh_y - 0.012, wh_zc + wh_r + 0.006)
    ptr.data.materials.append(mat_verm)
    link_obj(ptr, col_props_3d)

    # Mini Tabletop Standee Board: NGÔN NGỮ THẾ GIỚI × NGÔN NGỮ LẬP TRÌNH (lang_vs_code_board.png, 640x860 -> 0.744)
    lb_x, lb_y = 1.31, 1.15
    lb_w, lb_h = 0.22, 0.296
    lb_rot = (math.radians(-12), 0.0, math.radians(-14))
    create_box("T3_LangBoard_Foot", (0.20, 0.10, 0.014), (lb_x, lb_y + 0.01, top_z + 0.007), mat_obs, col_props_3d, rotation=(0, 0, math.radians(-14)))
    create_box("T3_LangBoard_Backing", (lb_w + 0.014, 0.014, lb_h + 0.014), (lb_x, lb_y + 0.006, top_z + 0.014 + lb_h * 0.5), mat_obs, col_props_3d, rotation=lb_rot, bevel=0.003)
    mat_lang = make_image_mat("Mat_Lang_Vs_Code", "lang_vs_code_board.png", use_alpha=False, emission_strength=0.07)
    create_textured_plane("T3_LangBoard_Graphic", lb_w, lb_h, (lb_x - 0.002, lb_y - 0.003, top_z + 0.014 + lb_h * 0.5), mat_lang, col_props_3d, rotation=lb_rot)

    # Hộ chiếu 5 Sao Stack + 45 Phonetic Cards + Stamp Pad & Wooden Stamp
    create_box("T3_Passport5Star_Stack", (0.115, 0.082, 0.020), (1.30, 0.86, top_z + 0.010), mat_ivory, col_props_3d, rotation=(0, 0, math.radians(-10)))
    create_box("T3_Passport5Star_Stripe", (0.117, 0.016, 0.004), (1.30, 0.83, top_z + 0.021), mat_verm, col_props_3d, rotation=(0, 0, math.radians(-10)))
    create_box("T3_PhoneticCards_Deck", (0.075, 0.055, 0.028), (1.13, 0.84, top_z + 0.014), mat_gold, col_props_3d, rotation=(0, 0, math.radians(12)))
    create_box("T3_Stamp_Pad", (0.062, 0.048, 0.014), (1.20, 0.94, top_z + 0.007), mat_teal, col_props_3d)
    create_cylinder("T3_Stamp_Handle", 0.013, 0.052, (1.20, 0.94, top_z + 0.042), mat_wood, col_props_3d, segments=16)


# ==============================================================================
# 5. TRẠM 5 FRONT ZONE (ROBOT MAT + QUADRUPED) + RIGHT WING (REWARD CRATE + 5-STATION QR) + STANDEES
# ==============================================================================

def build_tram5_right_wing_and_standees(col_right, col_standees):
    mat_obs = make_pbr_mat("Mat_Obsidian", PALETTE["obsidian"], roughness=0.40, metallic=0.15)
    mat_ivory = make_pbr_mat("Mat_Ivory", PALETTE["ivory"], roughness=0.42)
    mat_verm = make_pbr_mat("Mat_Vermilion", PALETTE["vermilion"], roughness=0.36)
    mat_gold = make_pbr_mat("Mat_Gold", PALETTE["gold"], roughness=0.30, metallic=0.60)
    mat_slate = make_pbr_mat("Mat_Slate", PALETTE["slate"], roughness=0.42, metallic=0.25)
    mat_teal_glow = make_pbr_mat("Mat_Teal_Glow", PALETTE["teal"], roughness=0.25, emission_strength=1.4)

    # --- A. TRẠM 5 FRONT DEMO MAT (robot_mat_front.png, 1.70m x 0.85m) + QUADRUPED SPIDER ROBOT ---
    rm_y = -0.50
    create_box("Tram5_RobotMat_Pad", (1.72, 0.87, 0.006), (0.0, rm_y, 0.003), mat_obs, col_right, bevel=0.002)
    mat_rmat = make_image_mat("Mat_Robot_Front_Mat", "robot_mat_front.png", use_alpha=False, emission_strength=0.07)
    create_floor_textured_plane("Tram5_RobotMat_Graphic", 1.70, 0.85, (0.0, rm_y, 0.0065), mat_rmat, col_right)

    # Quadruped Spider Robot standing cleanly in center of front demo mat
    qr_x, qr_y, qr_z0 = 0.0, rm_y, 0.007
    create_box("Tram5_Quadruped_Chassis", (0.18, 0.24, 0.068), (qr_x, qr_y, qr_z0 + 0.125), mat_ivory, col_right, bevel=0.014)
    create_box("Tram5_Quadruped_Trim",    (0.186, 0.055, 0.026), (qr_x, qr_y, qr_z0 + 0.135), mat_verm, col_right)
    create_box("Tram5_Quadruped_Visor",   (0.125, 0.016, 0.026), (qr_x, qr_y - 0.122, qr_z0 + 0.130), mat_teal_glow, col_right)
    for lx in (-1.0, 1.0):
        for ly in (-0.085, 0.085):
            # Articulated spider legs (coxa + femur + tibia touching mat cleanly)
            create_box(f"Quad_Femur_{lx:.0f}_{ly:.2f}", (0.11, 0.026, 0.026), (qr_x + lx * 0.13, qr_y + ly, qr_z0 + 0.125), mat_obs, col_right, rotation=(0, math.radians(lx * 18), math.radians(-lx * ly * 180)))
            create_cylinder(f"Quad_Joint_{lx:.0f}_{ly:.2f}", 0.018, 0.032, (qr_x + lx * 0.175, qr_y + ly * 1.18, qr_z0 + 0.115), mat_gold, col_right, segments=14)
            create_box(f"Quad_Tibia_{lx:.0f}_{ly:.2f}", (0.022, 0.022, 0.118), (qr_x + lx * 0.185, qr_y + ly * 1.24, qr_z0 + 0.059), mat_verm, col_right, rotation=(0, math.radians(-lx * 10), 0))

    # --- B. HỘP QUÀ KHÔNG GIAN (REWARD CRATE, 0.42m x 0.36m x 0.50m) ---
    rx, ry = 1.72, 1.20
    rw, rd, rh = 0.42, 0.36, 0.50
    mat_reward = make_image_mat("Mat_Reward_Box", "reward_box.png", use_alpha=False, emission_strength=0.06)
    create_box("Reward_Crate_Body", (rw, rd, rh - 0.06), (rx, ry, MAT_Z + (rh - 0.06) * 0.5), mat_ivory, col_right, bevel=0.009)
    create_box("Reward_Crate_Lid", (rw + 0.026, rd + 0.026, 0.075), (rx, ry, MAT_Z + rh - 0.028), mat_obs, col_right, bevel=0.010)
    create_box("Reward_Crate_LidTrim", (rw + 0.030, rd + 0.030, 0.014), (rx, ry, MAT_Z + rh - 0.060), mat_verm, col_right)
    for cx in (-rw * 0.5, rw * 0.5):
        for cy in (-rd * 0.5, rd * 0.5):
            create_box(f"Reward_Corner_{cx:.2f}_{cy:.2f}", (0.036, 0.036, rh - 0.05), (rx + cx * 0.96, ry + cy * 0.96, MAT_Z + (rh - 0.05) * 0.5), mat_obs, col_right, bevel=0.005)
    create_textured_plane(
        "Reward_Crate_FrontGraphic",
        width=rw - 0.024, height=rh - 0.07,
        location=(rx, ry - rd * 0.5 - 0.004, MAT_Z + (rh - 0.07) * 0.5 + 0.004),
        mat=mat_reward, col=col_right
    )

    # --- C. ANGLED RIGHT 5-STATION INFO & QR PANEL (100% INSIDE BOOTH, ZERO OCCLUSION!) ---
    qx, qy = 2.06, 1.98
    q_rot = math.radians(-24.0)
    qw, qh = 0.70, 1.627
    q_z_bot = 0.68
    q_zc = q_z_bot + qh * 0.5

    qr_root = bpy.data.objects.new("Right_Info_QR_Root", None)
    qr_root.location = (qx, qy, 0.0)
    qr_root.rotation_euler = (0.0, 0.0, q_rot)
    link_obj(qr_root, col_right)

    def attach_qr(obj):
        obj.parent = qr_root
        return obj

    attach_qr(create_box("QR_Stand_Base", (0.62, 0.24, 0.042), (0, 0, MAT_Z + 0.021), mat_obs, col_right, bevel=0.007))
    attach_qr(create_box("QR_Stand_BaseAccent", (0.58, 0.20, 0.010), (0, 0, MAT_Z + 0.045), mat_verm, col_right))
    for lx in (-0.20, 0.20):
        attach_qr(create_box(f"QR_Stand_Leg_{lx:.2f}", (0.055, 0.055, q_z_bot - MAT_Z), (lx, 0.02, MAT_Z + (q_z_bot - MAT_Z) * 0.5), mat_slate, col_right, bevel=0.005))

    attach_qr(create_box("QR_Board_Frame", (qw + 0.036, 0.040, qh + 0.036), (0, 0.018, q_zc), mat_obs, col_right, bevel=0.007))
    attach_qr(create_box("QR_Board_GoldTrim", (qw + 0.048, 0.022, qh + 0.048), (0, 0.022, q_zc), mat_gold, col_right, bevel=0.005))
    mat_qr = make_image_mat("Mat_Right_Info_QR", "right_info_qr.png", use_alpha=False, emission_strength=0.05)
    attach_qr(create_textured_plane("QR_Board_FrontGraphic", qw, qh, (0, -0.006, q_zc), mat_qr, col_right))

    # --- D. 2 NANO BANANA ENTRANCE STANDEES ---
    standee_specs = [
        ("Standee_Left_Orbit",    -2.02, 0.25, math.radians(4),  "standee_left.png",  "Mat_Standee_Left",  mat_verm),
        ("Standee_Right_Silicon", +2.02, 0.25, math.radians(-4), "standee_right.png", "Mat_Standee_Right", mat_gold),
    ]
    for s_name, sx, sy, s_rot, tex_file, mat_name, trim_mat in standee_specs:
        st_root = bpy.data.objects.new(s_name + "_Root", None)
        st_root.location = (sx, sy, 0.0)
        st_root.rotation_euler = (0.0, 0.0, s_rot)
        link_obj(st_root, col_standees)

        b1 = create_box(s_name + "_Base", (0.46, 0.18, 0.036), (0, 0, MAT_Z + 0.018), mat_obs, col_standees, bevel=0.005)
        b1.parent = st_root
        b2 = create_box(s_name + "_BaseTrim", (0.42, 0.188, 0.009), (0, 0, MAT_Z + 0.030), trim_mat, col_standees)
        b2.parent = st_root
        strut = create_box(s_name + "_RearStrut", (0.032, 0.10, 0.68), (0, 0.062, MAT_Z + 0.35), mat_slate, col_standees, rotation=(math.radians(8), 0, 0))
        strut.parent = st_root

        mat_st = make_image_mat(mat_name, tex_file, use_alpha=True, emission_strength=0.06, alpha_cutoff=0.25)
        st_h = 1.08
        st_w = 0.54
        plane = create_textured_plane(
            s_name + "_Graphic",
            width=st_w, height=st_h,
            location=(0, -0.005, MAT_Z + 0.030 + st_h * 0.5),
            mat=mat_st, col=col_standees,
            double_sided=True
        )
        plane.parent = st_root


# ==============================================================================
# 6. ALL 4 REAL BORROWED UET EXHIBITS FROM DOCS (image4, image8, image9)
#    (1) Trạm Viễn Thông ~1.95m (Front-Left outside pillar)
#    (2) Kính Thiên Văn Celestron ~1.35m (Front-Right outside pillar)
#    (3) Mô hình Nhúng (embedded_uet30.png) + (4) Mạch điện PCB (pcb_board_uet.png)
#        on sleek low angled interior left-wing easels (never blocking backdrop sun!)
# ==============================================================================

def build_borrowed_docs_exhibits(col_exhibits_ext, col_exhibits_int):
    mat_obs = make_pbr_mat("Mat_Obsidian", PALETTE["obsidian"], roughness=0.38, metallic=0.18)
    mat_ivory = make_pbr_mat("Mat_Ivory", PALETTE["ivory"], roughness=0.40)
    mat_slate = make_pbr_mat("Mat_Slate", PALETTE["slate"], roughness=0.42, metallic=0.25)
    mat_gold = make_pbr_mat("Mat_Gold", PALETTE["gold"], roughness=0.30, metallic=0.60)
    mat_verm = make_pbr_mat("Mat_Vermilion", PALETTE["vermilion"], roughness=0.36)
    mat_bamboo = make_pbr_mat("Mat_Bamboo", PALETTE["bamboo"], roughness=0.60)
    mat_olive = make_pbr_mat("Mat_Olive_Base", PALETTE["olive"], roughness=0.65)
    mat_dish_brown = make_pbr_mat("Mat_Dish_Brown", PALETTE["dish_brown"], roughness=0.55)
    mat_dish_mint = make_pbr_mat("Mat_Dish_Mint", PALETTE["dish_mint"], roughness=0.38)
    mat_signal = make_pbr_mat("Mat_Signal_Aqua", PALETTE["signal_aqua"], roughness=0.18, emission_strength=0.35, alpha=0.50)
    mat_silver = make_pbr_mat("Mat_Celestron_Silver", PALETTE["silver"], roughness=0.24, metallic=0.82)
    mat_cel_org = make_pbr_mat("Mat_Celestron_Orange", PALETTE["cel_orange"], roughness=0.35)
    mat_embed_blue = make_pbr_mat("Mat_Embed_Blue", PALETTE["embed_blue"], roughness=0.38)
    mat_pcb_green = make_pbr_mat("Mat_PCB_Green", PALETTE["pcb_green"], roughness=0.38)
    mat_yellow = make_pbr_mat("Mat_Yellow_Cap", PALETTE["yellow_cap"], roughness=0.35)
    mat_bin_blue = make_pbr_mat("Mat_Bin_Blue", PALETTE["bin_blue"], roughness=0.38)
    mat_bin_green = make_pbr_mat("Mat_Bin_Green", PALETTE["bin_green"], roughness=0.38)

    # --------------------------------------------------------------------------
    # EXHIBIT 1: TRẠM VIỄN THÔNG (~1.95m tall, faithful to image8.jpg)
    # Placed front-left exterior at X = -2.96m, Y = 0.24m (clear of pillar -2.50 & check-in -3.40!)
    # --------------------------------------------------------------------------
    tt_root = bpy.data.objects.new("Exhibit_Telecom_Tower_Root", None)
    tt_root.location = (-2.96, 0.24, 0.0)
    tt_root.rotation_euler = (0.0, 0.0, math.radians(10))
    link_obj(tt_root, col_exhibits_ext)

    def att_tt(obj):
        if obj:
            obj.parent = tt_root
        return obj

    # Square olive wooden base + corner electronics control box
    att_tt(create_box("TT_Olive_Base", (0.46, 0.46, 0.036), (0, 0, 0.018), mat_olive, col_exhibits_ext, bevel=0.004))
    att_tt(create_box("TT_Corner_Box", (0.14, 0.14, 0.085), (-0.13, -0.13, 0.078), mat_olive, col_exhibits_ext, bevel=0.003))

    # 4 Tapered Bamboo Lattice Legs from Z=0.036 (half_w=0.185) to Z=1.54 (half_w=0.052)
    z_bot, z_top = 0.036, 1.54
    w_bot, w_top = 0.185, 0.052
    corners = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    for ci, (sx, sy) in enumerate(corners):
        p0 = (sx * w_bot, sy * w_bot, z_bot)
        p1 = (sx * w_top, sy * w_top, z_top)
        att_tt(create_strut_between(f"TT_MainLeg_{ci}", p0, p1, 0.011, mat_bamboo, col_exhibits_ext, segments=10))

    # 4 Tiers of Horizontal Collars & Alternating Bamboo / White X-Bracing (just like image8.jpg!)
    tiers = [0.036, 0.42, 0.80, 1.18, 1.54]
    def ring_pts_at(z):
        t = (z - z_bot) / (z_top - z_bot)
        w = w_bot + (w_top - w_bot) * t
        return [(sx * w, sy * w, z) for (sx, sy) in corners]

    for ti in range(len(tiers) - 1):
        za, zb = tiers[ti], tiers[ti + 1]
        pa = ring_pts_at(za)
        pb = ring_pts_at(zb)
        for fi in range(4):
            nxt = (fi + 1) % 4
            # Horizontal top collar of tier
            att_tt(create_strut_between(f"TT_Ring_{ti}_{fi}", pb[fi], pb[nxt], 0.007, mat_bamboo, col_exhibits_ext, segments=8))
            # X-bracing diagonals (alternating bamboo and crisp white dowels!)
            m_diag1 = mat_ivory if (ti + fi) % 2 == 0 else mat_bamboo
            m_diag2 = mat_bamboo if (ti + fi) % 2 == 0 else mat_ivory
            att_tt(create_strut_between(f"TT_X1_{ti}_{fi}", pa[fi], pb[nxt], 0.006, m_diag1, col_exhibits_ext, segments=8))
            att_tt(create_strut_between(f"TT_X2_{ti}_{fi}", pa[nxt], pb[fi], 0.006, m_diag2, col_exhibits_ext, segments=8))

    # Upper antenna mast (Z = 1.54..1.96m) + Twin Brown Microwave Dishes + Top Mint Circular Dish
    att_tt(create_box("TT_Top_Collar", (0.14, 0.14, 0.035), (0, 0, 1.56), mat_bamboo, col_exhibits_ext))
    att_tt(create_cylinder("TT_Antenna_Mast", 0.012, 0.42, (0, 0, 1.75), mat_bamboo, col_exhibits_ext, segments=12))
    att_tt(create_cylinder("TT_Top_MintDish", 0.072, 0.018, (0, -0.02, 1.88), mat_dish_mint, col_exhibits_ext, rotation=(math.pi * 0.5, 0, 0), segments=24))
    for sx in (-0.11, 0.11):
        att_tt(create_cylinder(f"TT_SideDish_{sx:.2f}", 0.078, 0.014, (sx, -0.035, 1.63), mat_dish_brown, col_exhibits_ext, rotation=(math.pi * 0.5, 0, math.radians(-sx * 180)), segments=24))

    # Iconic Translucent Aqua Signal-Wave Fan Wings (left & right concentric arcs at Z = 1.74m, faithful to image8.jpg!)
    att_tt(create_box("TT_Signal_Bar", (0.48, 0.012, 0.075), (0, -0.01, 1.74), mat_signal, col_exhibits_ext))
    for side_sign in (-1.0, 1.0):
        for arc_i, (r_in, r_out) in enumerate(((0.18, 0.25), (0.27, 0.34))):
            w_mesh = bpy.data.meshes.new(f"TT_WaveWing_{side_sign:.0f}_{arc_i}_Mesh")
            bm = bmesh.new()
            n_s = 10
            a_min, a_max = math.radians(-38), math.radians(38)
            inner_v, outer_v = [], []
            for k in range(n_s + 1):
                ang = a_min + (a_max - a_min) * (k / n_s)
                inner_v.append(bm.verts.new((side_sign * r_in * math.cos(ang), 0.0, r_in * math.sin(ang))))
                outer_v.append(bm.verts.new((side_sign * r_out * math.cos(ang), 0.0, r_out * math.sin(ang))))
            for k in range(n_s):
                bm.faces.new((inner_v[k], outer_v[k], outer_v[k + 1], inner_v[k + 1]))
            bmesh.ops.solidify(bm, geom=list(bm.faces), thickness=0.008)
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
            bm.to_mesh(w_mesh)
            bm.free()
            w_obj = bpy.data.objects.new(f"TT_SignalWing_{side_sign:.0f}_{arc_i}", w_mesh)
            w_obj.location = (0.0, -0.01, 1.74)
            w_obj.data.materials.append(mat_signal)
            link_obj(w_obj, col_exhibits_ext)
            att_tt(w_obj)

    # --------------------------------------------------------------------------
    # EXHIBIT 2: KÍNH THIÊN VĂN CELESTRON ON BLACK TRIPOD (~1.35m tall, faithful to image4.png)
    # Placed front-right exterior at X = +2.98m, Y = 0.28m (balances Telecom Tower on left!)
    # --------------------------------------------------------------------------
    cel_root = bpy.data.objects.new("Exhibit_Celestron_Telescope_Root", None)
    cel_root.location = (3.06, 0.28, 0.0)
    cel_root.rotation_euler = (0.0, 0.0, math.radians(-68))
    link_obj(cel_root, col_exhibits_ext)

    def att_cel(obj):
        if obj:
            obj.parent = cel_root
        return obj

    # Black 3-leg aluminum tripod (feet radius 0.34m on Z=0 -> hub at Z=1.02m)
    hub_z = 1.02
    att_cel(create_cylinder("Cel_Tripod_Hub", 0.048, 0.065, (0, 0, hub_z), mat_obs, col_exhibits_ext, segments=20))
    for li, ang_deg in enumerate((90, 210, 330)):
        ang = math.radians(ang_deg)
        p_foot = (0.34 * math.cos(ang), 0.34 * math.sin(ang), 0.0)
        p_hub = (0.038 * math.cos(ang), 0.038 * math.sin(ang), hub_z)
        att_cel(create_strut_between(f"Cel_TripodLeg_{li}", p_foot, p_hub, 0.013, mat_obs, col_exhibits_ext, segments=12))
        # Mid leg clamp
        p_mid = ((p_foot[0] + p_hub[0]) * 0.5, (p_foot[1] + p_hub[1]) * 0.5, hub_z * 0.45)
        att_cel(create_box(f"Cel_LegClamp_{li}", (0.034, 0.034, 0.042), p_mid, mat_slate, col_exhibits_ext))
        # Accessory tray spreader struts at Z=0.60
        p_tr = (0.145 * math.cos(ang), 0.145 * math.sin(ang), 0.60)
        att_cel(create_strut_between(f"Cel_Spreader_{li}", (0, 0, 0.60), p_tr, 0.006, mat_obs, col_exhibits_ext, segments=8))
    # Central accessory tray + white lens box resting on tray (like image4.png!)
    att_cel(create_cylinder("Cel_Accessory_Tray", 0.115, 0.012, (0, 0, 0.60), mat_obs, col_exhibits_ext, segments=3))
    att_cel(create_box("Cel_Tray_AccBox", (0.055, 0.042, 0.038), (-0.015, 0.01, 0.625), mat_ivory, col_exhibits_ext, rotation=(0, 0, 0.3)))

    # Alt-Azimuth Mount Fork + Celestron Orange Accent Ring
    att_cel(create_cylinder("Cel_Mount_Neck", 0.032, 0.095, (0, 0, hub_z + 0.075), mat_obs, col_exhibits_ext, segments=18))
    att_cel(create_cylinder("Cel_Orange_Ring", 0.022, 0.068, (0, 0, hub_z + 0.125), mat_cel_org, col_exhibits_ext, rotation=(0, math.pi * 0.5, 0), segments=18))

    # Brushed-Silver Optical Tube Assembly tilted skyward 32 deg!
    ota_root = bpy.data.objects.new("Cel_OTA_Pivot", None)
    ota_root.location = (0, 0, hub_z + 0.145)
    ota_root.rotation_euler = (math.radians(32.0), 0.0, 0.0)
    ota_root.parent = cel_root
    link_obj(ota_root, col_exhibits_ext)

    def att_ota(obj):
        obj.parent = ota_root
        return obj

    # Main silver tube (along Y: front = -Y skyward-left, rear eyepiece = +Y)
    att_ota(create_cylinder("Cel_Main_Tube", 0.042, 0.66, (0, -0.02, 0), mat_silver, col_exhibits_ext, rotation=(math.pi * 0.5, 0, 0), segments=28))
    # Wider front silver dew shield + black objective collar
    att_ota(create_cylinder("Cel_Dew_Shield", 0.052, 0.14, (0, -0.39, 0), mat_silver, col_exhibits_ext, rotation=(math.pi * 0.5, 0, 0), segments=28, radius2=0.048))
    att_ota(create_cylinder("Cel_Front_Collar", 0.049, 0.024, (0, -0.315, 0), mat_obs, col_exhibits_ext, rotation=(math.pi * 0.5, 0, 0), segments=24))
    # Top Red-Dot Finder Scope
    att_ota(create_box("Cel_Finder_Stalk", (0.016, 0.045, 0.045), (0, 0.06, 0.055), mat_obs, col_exhibits_ext))
    att_ota(create_cylinder("Cel_Finder_Scope", 0.014, 0.11, (0, 0.06, 0.082), mat_obs, col_exhibits_ext, rotation=(math.pi * 0.5, 0, 0), segments=16))
    # Rear Black Focuser + Knobs + 90-deg Diagonal Eyepiece
    att_ota(create_cylinder("Cel_Focuser", 0.036, 0.11, (0, 0.35, 0), mat_obs, col_exhibits_ext, rotation=(math.pi * 0.5, 0, 0), segments=20, radius2=0.022))
    att_ota(create_cylinder("Cel_Focus_Knobs", 0.014, 0.095, (0, 0.36, -0.02), mat_obs, col_exhibits_ext, rotation=(0, math.pi * 0.5, 0), segments=14))
    att_ota(create_cylinder("Cel_Eyepiece_Diag", 0.016, 0.065, (0, 0.42, 0.032), mat_obs, col_exhibits_ext, rotation=(math.radians(-20), 0, 0), segments=16))

    # --------------------------------------------------------------------------
    # EXHIBITS 3 & 4: MÔ HÌNH NHÚNG ("30") & MẠCH ĐIỆN PCB (faithful to image9.jpg)
    # Mounted on sleek low angled interior left-wing easels (Z < 1.55m, 100% inside booth,
    # NEVER covering the central golden silicon wafer sun on the Nano Banana backdrop!)
    # --------------------------------------------------------------------------
    # EXHIBIT 3: MÔ HÌNH NHÚNG (embedded_uet30.png, 900x700 -> aspect 1.286)
    # Positioned along left interior wing at X = -2.02m, Y = 1.88m, rot_z = +32 deg (faces front-right!)
    em_root = bpy.data.objects.new("Exhibit_Embedded_UET30_Root", None)
    em_root.location = (-2.02, 1.88, 0.0)
    em_root.rotation_euler = (0.0, 0.0, math.radians(32.0))
    link_obj(em_root, col_exhibits_int)

    def att_em(obj):
        obj.parent = em_root
        return obj

    # Low sleek steel/obsidian easel stand (Z = 0.025..1.44m)
    att_em(create_box("Em_Easel_Base", (0.52, 0.26, 0.036), (0, 0, MAT_Z + 0.018), mat_obs, col_exhibits_int, bevel=0.005))
    for sx in (-0.18, 0.18):
        att_em(create_box(f"Em_Easel_Post_{sx:.2f}", (0.042, 0.042, 0.96), (sx, 0.03, MAT_Z + 0.49), mat_slate, col_exhibits_int))
    # Chunky 3D Royal-Blue Embedded Enclosure (0.56m x 0.435m x 0.095m, tilted slightly back 12 deg)
    em_w, em_h = 0.56, 0.435
    em_zc = 1.18  # Z: 0.96..1.40m (cleanly below 1.6m!)
    em_tilt = (math.radians(-10.0), 0.0, 0.0)
    att_em(create_box("Em_Blue_Chassis", (em_w, 0.095, em_h), (0, 0.02, em_zc), mat_embed_blue, col_exhibits_int, rotation=em_tilt, bevel=0.008))
    mat_em = make_image_mat("Mat_Embedded_UET30", "embedded_uet30.png", use_alpha=False, emission_strength=0.07)
    att_em(create_textured_plane("Em_Front_Panel", em_w - 0.014, em_h - 0.014, (0, -0.030, em_zc), mat_em, col_exhibits_int, rotation=em_tilt))
    # 3D Extruded Rotary Knobs & Tactile Buttons matching image9.jpg!
    for ki, (kx, kmat) in enumerate(((-0.10, mat_obs), (0.00, mat_bin_blue), (0.10, mat_embed_blue))):
        att_em(create_cylinder(f"Em_Knob3D_{ki}", 0.026, 0.024, (kx, -0.042, em_zc - 0.095), kmat, col_exhibits_int, rotation=(math.pi * 0.5 - math.radians(10), 0, 0), segments=18))
    # 4 Side PVC Cable Conduits + Colorful Curved Ribbon Wires on left side (just like image9.jpg!)
    wire_mats = [mat_verm, mat_gold, mat_bin_green, mat_bin_blue]
    for ci, cz_off in enumerate((-0.13, -0.045, 0.045, 0.13)):
        att_em(create_cylinder(f"Em_Conduit_{ci}", 0.020, 0.055, (-em_w * 0.5 - 0.022, 0.01, em_zc + cz_off), mat_ivory, col_exhibits_int, rotation=(0, math.pi * 0.5, 0), segments=14))
        wpts = [
            (-em_w * 0.5 - 0.045, 0.01, em_zc + cz_off),
            (-em_w * 0.5 - 0.095, 0.03, em_zc + cz_off - 0.04),
            (-em_w * 0.5 - 0.065, 0.06, em_zc - 0.18),
        ]
        att_em(create_tube_along_points(f"Em_RibbonWire_{ci}", wpts, 0.0045, wire_mats[ci], col_exhibits_int, bevel_res=4))

    # EXHIBIT 4: SƠ ĐỒ MẠCH ĐIỆN PCB (pcb_board_uet.png, 900x900 -> 1.000)
    # Mounted cleanly on the lower front shelf of the left-wing display / beside Embedded at X = -1.68m, Y = 2.52m, rot_z = +18 deg!
    pcb_root = bpy.data.objects.new("Exhibit_PCB_Board_Root", None)
    pcb_root.location = (-1.68, 2.52, 0.0)
    pcb_root.rotation_euler = (0.0, 0.0, math.radians(18.0))
    link_obj(pcb_root, col_exhibits_int)

    def att_pcb(obj):
        obj.parent = pcb_root
        return obj

    pcb_s = 0.56
    pcb_zc = 1.06  # Z: 0.78..1.34m (cleanly below 1.6m & clearly visible over Table 1!)
    pcb_tilt = (math.radians(-10.0), 0.0, 0.0)
    att_pcb(create_box("PCB_Easel_Base", (0.50, 0.24, 0.036), (0, 0, MAT_Z + 0.018), mat_obs, col_exhibits_int, bevel=0.005))
    for sx in (-0.17, 0.17):
        att_pcb(create_box(f"PCB_Easel_Post_{sx:.2f}", (0.040, 0.040, 0.85), (sx, 0.03, MAT_Z + 0.44), mat_slate, col_exhibits_int))
    # Framed White-Bordered Dark-Green 3D PCB Substrate
    att_pcb(create_box("PCB_White_Frame", (pcb_s + 0.028, 0.036, pcb_s + 0.028), (0, 0.015, pcb_zc), mat_ivory, col_exhibits_int, rotation=pcb_tilt, bevel=0.004))
    mat_pcb_tex = make_image_mat("Mat_PCB_Board_UET", "pcb_board_uet.png", use_alpha=False, emission_strength=0.07)
    att_pcb(create_textured_plane("PCB_Front_Graphic", pcb_s, pcb_s, (0, -0.005, pcb_zc), mat_pcb_tex, col_exhibits_int, rotation=pcb_tilt))
    # 3D Raised Electronic Components sticking subtly out of the PCB board (matching image9.jpg!)
    att_pcb(create_box("PCB_3D_YellowCap", (0.056, 0.026, 0.088), (-0.175, -0.018, pcb_zc - 0.155), mat_yellow, col_exhibits_int, rotation=pcb_tilt, bevel=0.004))
    att_pcb(create_box("PCB_3D_Relay",     (0.058, 0.028, 0.058), (-0.175, -0.018, pcb_zc - 0.015), mat_obs, col_exhibits_int, rotation=pcb_tilt, bevel=0.003))
    for ri, (rx, rz) in enumerate(((0.132, 0.105), (0.172, 0.105), (-0.110, -0.125))):
        att_pcb(create_cylinder(f"PCB_3D_Resistor_{ri}", 0.011, 0.072, (rx, -0.016, pcb_zc + rz), mat_gold, col_exhibits_int, rotation=pcb_tilt, segments=12))


# ==============================================================================
# 7. LEFT-SIDE EXHIBITION LINEUP: CHECK-IN FRAME (77 NĂM HSSV) + 20 HANDHELD PROPS
# ==============================================================================

def build_left_lineup(col_lineup):
    mat_obs = make_pbr_mat("Mat_Obsidian", PALETTE["obsidian"], roughness=0.40, metallic=0.15)
    mat_gold = make_pbr_mat("Mat_Gold", PALETTE["gold"], roughness=0.32, metallic=0.55)
    mat_wood = make_pbr_mat("Mat_Wood", PALETTE["wood"], roughness=0.58)

    # Shifted cleanly left to X = -4.15m so Telecom Tower at X = -2.96m has wide studio breathing room!
    fx, fy = -4.15, 0.25
    fw, fh = 1.30, 2.08
    mat_frame = make_image_mat("Mat_Checkin_Frame", "checkin_frame.png", use_alpha=True, emission_strength=0.06, alpha_cutoff=0.25)

    create_textured_plane("Checkin_Frame_Front", fw, fh, (fx, fy - 0.020, fh * 0.5), mat_frame, col_lineup)
    create_textured_plane("Checkin_Frame_Back",  fw, fh, (fx, fy + 0.020, fh * 0.5), mat_frame, col_lineup, rotation=(0, 0, math.pi))

    create_box("Checkin_Struct_Top",    (1.16, 0.036, 0.19), (fx, fy, 1.94), mat_obs, col_lineup)
    create_box("Checkin_Struct_Bottom", (1.16, 0.036, 0.39), (fx, fy, 0.65), mat_obs, col_lineup)
    create_box("Checkin_Struct_Left",   (0.09, 0.036, 1.50), (fx - 0.59, fy, 1.25), mat_obs, col_lineup)
    create_box("Checkin_Struct_Right",  (0.09, 0.036, 1.50), (fx + 0.59, fy, 1.25), mat_obs, col_lineup)
    for sx in (-0.465, 0.465):
        create_box(f"Checkin_Leg_Core_{sx:.2f}", (0.070, 0.044, 0.42), (fx + sx, fy, 0.23), mat_obs, col_lineup)
        create_box(f"Checkin_Foot_Base_{sx:.2f}", (0.20, 0.28, 0.048), (fx + sx, fy, 0.024), mat_obs, col_lineup, bevel=0.006)
        create_box(f"Checkin_Foot_Trim_{sx:.2f}", (0.18, 0.284, 0.010), (fx + sx, fy, 0.044), mat_gold, col_lineup)

    # 3 Neat Columns of 20 Handheld Photo Props (shifted -0.70m to match Check-in Frame)
    dx = -0.70
    prop_y = 0.25
    row_zs = [1.62, 1.08, 0.54]

    badge_positions = [
        (-5.34 + dx, row_zs[0]), (-4.90 + dx, row_zs[0]), (-4.46 + dx, row_zs[0]),
        (-5.34 + dx, row_zs[1]), (-4.90 + dx, row_zs[1]), (-4.46 + dx, row_zs[1]),
        (-5.12 + dx, row_zs[2]), (-4.68 + dx, row_zs[2]),
    ]
    for i, (px, pz) in enumerate(badge_positions):
        m = make_image_mat(f"Mat_Prop_Badge_{i}", f"prop_badge_{i}.png", use_alpha=True, emission_strength=0.06, alpha_cutoff=0.25)
        create_textured_plane(f"Prop_Badge_{i}", 0.36, 0.36, (px, prop_y, pz), m, col_lineup, double_sided=True)
        create_cylinder(f"Prop_Badge_Stick_{i}", 0.007, 0.28, (px, prop_y + 0.009, pz - 0.24), mat_wood, col_lineup, segments=10)

    sign_positions = [
        (-6.54 + dx, row_zs[0]), (-6.00 + dx, row_zs[0]),
        (-6.54 + dx, row_zs[1]), (-6.00 + dx, row_zs[1]),
        (-6.54 + dx, row_zs[2]), (-6.00 + dx, row_zs[2]),
    ]
    for i, (px, pz) in enumerate(sign_positions):
        m = make_image_mat(f"Mat_Prop_Sign_{i}", f"prop_sign_{i}.png", use_alpha=True, emission_strength=0.06, alpha_cutoff=0.25)
        create_textured_plane(f"Prop_Sign_{i}", 0.46, 0.1725, (px, prop_y, pz), m, col_lineup, double_sided=True)
        create_cylinder(f"Prop_Sign_Stick_{i}", 0.007, 0.25, (px, prop_y + 0.009, pz - 0.16), mat_wood, col_lineup, segments=10)

    icon_positions = [
        (-7.72 + dx, row_zs[0]), (-7.24 + dx, row_zs[0]),
        (-7.72 + dx, row_zs[1]), (-7.24 + dx, row_zs[1]),
        (-7.72 + dx, row_zs[2]), (-7.24 + dx, row_zs[2]),
    ]
    for i, (px, pz) in enumerate(icon_positions):
        m = make_image_mat(f"Mat_Prop_Icon_{i}", f"prop_icon_{i}.png", use_alpha=True, emission_strength=0.06, alpha_cutoff=0.25)
        create_textured_plane(f"Prop_Icon_{i}", 0.38, 0.38, (px, prop_y, pz), m, col_lineup, double_sided=True)


# ==============================================================================
# 8. STUDIO LIGHTING & 4 CAMERAS
# ==============================================================================

def aim_at(obj, target_vec):
    direction = Vector(target_vec) - obj.location
    rot_quat = direction.to_track_quat('-Z', 'Y')
    obj.rotation_euler = rot_quat.to_euler()


def build_lighting_and_world(col_lights):
    scene = bpy.context.scene
    if scene.world is None:
        scene.world = bpy.data.worlds.new("Studio_World")
    wnt = scene.world.node_tree
    wnt.nodes.clear()
    w_out = wnt.nodes.new("ShaderNodeOutputWorld")
    w_bg = wnt.nodes.new("ShaderNodeBackground")
    w_bg.inputs["Color"].default_value = hex_to_linear_rgba("#30353D")
    w_bg.inputs["Strength"].default_value = 0.36
    wnt.links.new(w_bg.outputs["Background"], w_out.inputs["Surface"])

    def add_area(name, loc, target, energy, size_x, size_y, color_hex="#FFFFFF"):
        ldata = bpy.data.lights.new(name=name + "_Data", type='AREA')
        ldata.shape = 'RECTANGLE'
        ldata.size = size_x
        ldata.size_y = size_y
        ldata.energy = energy
        ldata.color = hex_to_linear_rgba(color_hex)[:3]
        if hasattr(ldata, "spread"):
            ldata.spread = math.radians(105)
        lobj = bpy.data.objects.new(name, ldata)
        lobj.location = loc
        aim_at(lobj, target)
        link_obj(lobj, col_lights)
        return lobj

    add_area("Light_Key_Main",       (-2.6, -7.4, 6.2), (-0.5, 1.0, 1.5), energy=1040.0, size_x=6.2, size_y=3.2, color_hex="#FFFBF2")
    add_area("Light_Fill_Right",     ( 5.2, -6.4, 4.6), ( 0.4, 1.2, 1.4), energy=580.0,  size_x=5.8, size_y=3.0, color_hex="#F2F7FF")
    add_area("Light_Lineup_Left",    (-6.4, -6.0, 4.2), (-6.0, 0.25, 1.1), energy=580.0, size_x=5.2, size_y=2.2, color_hex="#FFFFFF")
    add_area("Light_Booth_Interior", ( 0.0,  1.25, 2.50), (0.0, 1.55, 0.85), energy=155.0, size_x=4.2, size_y=1.1, color_hex="#FFFDF8")
    add_area("Light_Rim_Back",       (-1.5,  5.8, 6.0), (-1.5, 0.5, 1.8), energy=380.0, size_x=7.0, size_y=1.8, color_hex="#EEF4FF")
    # Smooth neutral mid-gray museum cyclorama wash behind booth
    add_area("Light_Cyc_Wash_Left",  (-9.0,  4.4, 4.2), (-9.0, 10.8, 5.4), energy=2600.0, size_x=15.0, size_y=4.5, color_hex="#F2F4F8")
    add_area("Light_Cyc_Wash_Right", ( 3.5,  4.4, 4.2), ( 3.5, 10.8, 5.4), energy=2600.0, size_x=15.0, size_y=4.5, color_hex="#F2F4F8")


def build_cameras(col_cams):
    cams = {}

    def add_cam(name, loc, target=None, lens=38.0, ortho=False, ortho_scale=6.5, rot=None):
        cdata = bpy.data.cameras.new(name + "_Data")
        if ortho:
            cdata.type = 'ORTHO'
            cdata.ortho_scale = ortho_scale
        else:
            cdata.type = 'PERSP'
            cdata.lens = lens
            cdata.sensor_width = 36.0
        cdata.clip_start = 0.05
        cdata.clip_end = 100.0
        cobj = bpy.data.objects.new(name, cdata)
        cobj.location = loc
        if rot is not None:
            cobj.rotation_euler = rot
        elif target is not None:
            aim_at(cobj, target)
        link_obj(cobj, col_cams)
        cams[name] = cobj
        return cobj

    # 1. Cam_01_Studio_Lineup — Full gallery showcase (20 props + Check-in + Telecom Tower + 5x3m Booth + Celestron Telescope!)
    add_cam(
        "Cam_01_Studio_Lineup",
        loc=(-2.65, -13.20, 1.95),
        target=(-2.65, 0.60, 1.66),
        lens=36.0
    )

    # 2. Cam_02_Booth_Front — Hero symmetrical front elevation (Telecom Tower + 5x3m Booth + Celestron + Front Robot Mat, Crown uncropped!)
    add_cam(
        "Cam_02_Booth_Front",
        loc=(0.00, -9.20, 1.84),
        target=(0.00, 0.80, 1.76),
        lens=38.0
    )

    # 3. Cam_03_Booth_3Quarter — Dynamic 3/4 view showing 3D crown, 1.5m UAV, 2 tables, 5 stations, 4 borrowed exhibits, QR & Reward Crate
    add_cam(
        "Cam_03_Booth_3Quarter",
        loc=(-4.60, -6.90, 2.35),
        target=(0.18, 1.15, 1.48),
        lens=35.0
    )

    # 4. Cam_04_TopDown_2Tables — Orthographic 2D floorplan (strictly 2 tables, front mat, flanking exhibits, 5x3m footprint)
    add_cam(
        "Cam_04_TopDown_2Tables",
        loc=(0.00, 1.15, 9.20),
        rot=(0.0, 0.0, 0.0),
        ortho=True,
        ortho_scale=7.6
    )

    bpy.context.scene.camera = cams["Cam_01_Studio_Lineup"]
    return cams


def configure_render_settings():
    scene = bpy.context.scene
    for eng in ('BLENDER_EEVEE', 'BLENDER_EEVEE_NEXT', 'CYCLES'):
        try:
            scene.render.engine = eng
            break
        except Exception:
            continue

    scene.render.resolution_x = 1600
    scene.render.resolution_y = 900
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = 'PNG'
    scene.render.image_settings.color_mode = 'RGBA'

    if hasattr(scene, "eevee"):
        ee = scene.eevee
        if hasattr(ee, "taa_render_samples"):
            ee.taa_render_samples = 64
        if hasattr(ee, "use_raytracing"):
            ee.use_raytracing = True
        if hasattr(ee, "use_shadows"):
            ee.use_shadows = True

    try:
        scene.view_settings.view_transform = 'AgX'
    except Exception:
        pass
    for look in ('AgX - Punchy', 'AgX - Medium High Contrast', 'AgX - Base Contrast', 'None'):
        try:
            scene.view_settings.look = look
            break
        except Exception:
            continue
    scene.view_settings.exposure = -0.35
    scene.view_settings.gamma = 1.0


def set_collection_visibility(col, visible):
    col.hide_render = not visible
    col.hide_viewport = not visible
    for obj in col.objects:
        obj.hide_render = not visible
        obj.hide_viewport = not visible


def build_scene():
    _MAT_CACHE.clear()
    _IMG_CACHE.clear()
    safe_clear_scene()

    col_studio       = get_or_create_collection("01_Studio_Cyclorama")
    col_struct       = get_or_create_collection("02_Booth_Structure")
    col_roof         = get_or_create_collection("03_Booth_Roof_Portal_UAV")
    col_tables       = get_or_create_collection("04_Two_Tables")
    col_props_3d     = get_or_create_collection("05_Tabletop_Stations_1to4")
    col_right        = get_or_create_collection("06_Tram5_QR_Reward_FrontMat")
    col_standees     = get_or_create_collection("07_Entrance_Standees")
    col_exhibits_ext = get_or_create_collection("08_Real_Exhibits_Exterior")
    col_exhibits_int = get_or_create_collection("09_Real_Exhibits_Interior")
    col_lineup       = get_or_create_collection("10_Left_Checkin_and_Props")
    col_lights       = get_or_create_collection("11_Studio_Lighting")
    col_cams         = get_or_create_collection("12_Cameras")

    build_studio_cyclorama(col_studio)
    build_booth_architecture(col_struct, col_roof)
    build_overhead_uav_150(col_roof)
    build_two_tables_and_stations(col_tables, col_props_3d)
    build_tram5_right_wing_and_standees(col_right, col_standees)
    build_borrowed_docs_exhibits(col_exhibits_ext, col_exhibits_int)
    build_left_lineup(col_lineup)
    build_lighting_and_world(col_lights)
    cams = build_cameras(col_cams)
    configure_render_settings()

    return cams, col_roof, col_lineup


def render_all_views(cams, col_roof, col_lineup):
    os.makedirs(RENDERS_DIR, exist_ok=True)
    scene = bpy.context.scene

    render_jobs = [
        ("Cam_01_Studio_Lineup",   "v3_01_studio_lineup.png",   True,  True),
        ("Cam_02_Booth_Front",     "v3_02_booth_front.png",     True,  False),
        ("Cam_03_Booth_3Quarter",  "v3_03_booth_3quarter.png",  True,  False),
        ("Cam_04_TopDown_2Tables", "v3_04_topdown_2tables.png", False, False),
    ]

    for cam_name, out_file, show_roof, show_lineup in render_jobs:
        set_collection_visibility(col_roof, show_roof)
        set_collection_visibility(col_lineup, show_lineup)
        scene.camera = cams[cam_name]
        scene.render.filepath = os.path.join(RENDERS_DIR, out_file)
        print(f"[BUILD_V3] Rendering {cam_name} -> {scene.render.filepath} (roof={show_roof}, lineup={show_lineup})")
        bpy.ops.render.render(write_still=True)

    set_collection_visibility(col_roof, True)
    set_collection_visibility(col_lineup, True)
    scene.camera = cams["Cam_01_Studio_Lineup"]


def main():
    cams, col_roof, col_lineup = build_scene()

    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=BLEND_OUT)
    print(f"[BUILD_V3] Saved packed blend file: {BLEND_OUT} (objects={len(bpy.data.objects)}, images={len(bpy.data.images)})")

    if "--no-render" not in sys.argv:
        render_all_views(cams, col_roof, col_lineup)
        print("[BUILD_V3] All 4 renders completed successfully!")


if __name__ == "__main__":
    main()
