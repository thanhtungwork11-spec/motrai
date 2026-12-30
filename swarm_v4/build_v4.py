import bpy
import bmesh
import math
import os
import sys
from mathutils import Vector, Euler, Matrix

# ==============================================================================
# VNU-UET S-CREATIVE ZONE 2027 — V4 "UET AERO-ARC PAVILION" (UET S-TECH STATION)
# Complete Architectural Reinvention: Sunlit World Expo White & UET Royal Cobalt
# 100% Unified Trường Đại học Công nghệ – ĐHQGHN (ONE UET — ZERO club names)
# Footprint: 5.0m x 3.0m x 3.6m | STRICTLY 2 V-CHEVRON TABLES | 5 SV5T Stations
# + 4 Real Borrowed Exhibits + 3D Walk-In Photobooth + 6-Item 3D Merch Plinth
# ==============================================================================

ASSETS_DIR = r"D:\blender\swarm_v4\assets"
RENDERS_DIR = r"D:\blender\swarm_v4\renders"
BLEND_OUT = r"D:\blender\uet_camp_v4_final.blend"

# Signature UET Blue & White Architectural Palette (exact hexes from 01_concept_v4.md)
PALETTE = {
    "white":       "#FFFFFF",  # Pure Architectural White (55%)
    "off_white":   "#F5F9FF",  # Soft Glacier Architectural White
    "cobalt":      "#0047AB",  # UET Royal Cobalt Blue (25%)
    "navy":        "#0A2458",  # Deep Blueprint Navy (10%)
    "cyan":        "#38BDF8",  # Glacier Ice Cyan LED / Accent (6%)
    "ice_tint":    "#DBEAFE",  # Frosted Glacier Polycarbonate
    "silver":      "#CBD5E1",  # Brushed Aluminum Silver (3.5%)
    "dark_metal":  "#475569",  # Anodized Slate Metal
    "plaza_stone": "#EEF2F7",  # Sunlit Alabaster Exhibition Plaza
    "plaza_grout": "#D3DCE8",  # Subtle Architectural Paving Seam
    "sv5t_gold":   "#F59E0B",  # SV5T Star Gold (<=0.5%, star accents only)
    "bin_green":   "#16A34A",  # Trash bin: Hữu cơ
    "bin_blue":    "#0047AB",  # Trash bin: Tái chế
    "bin_orange":  "#EA580C",  # Trash bin: Vô cơ
    "sprout":      "#22C55E",  # IoT Dome Green Sprouts
    "soil":        "#3B2F2F",  # IoT Dome Soil
    "red_led":     "#EF4444",  # Steady Hand Alert LED
    "pcb_green":   "#134B3E",  # Real PCB Substrate
    "yellow_cap":  "#EAB308",  # Real PCB Yellow Capacitor
    "cel_orange":  "#EA580C",  # Celestron Mount Accent Ring
    "black":       "#111827",  # Optical Tripod / Tires
}

PLINTH_Z = 0.050  # Raised sculptural white-and-cobalt exhibition platform height


def hex_to_linear_rgba(hex_str, alpha=1.0):
    h = hex_str.lstrip("#")
    r = int(h[0:2], 16) / 255.0
    g = int(h[2:4], 16) / 255.0
    b = int(h[4:6], 16) / 255.0

    def to_lin(c):
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

    return (to_lin(r), to_lin(g), to_lin(b), alpha)


def safe_clear_scene():
    """Safely clear scene via bpy.data only — NEVER breaks live Blender MCP addon."""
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
        raise FileNotFoundError(f"Missing required V4 texture: {path}")
    img = bpy.data.images.load(path, check_existing=True)
    img.colorspace_settings.name = 'sRGB'
    _IMG_CACHE[filename] = img
    return img


def make_pbr_mat(name, hex_color, roughness=0.38, metallic=0.0, specular=0.40, emission_strength=0.0, coat=0.0, alpha=1.0, transmission=0.0, ior=1.49, bump_scale=0.0, bump_strength=0.0, subsurface=0.0):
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
    if "IOR" in bsdf.inputs:
        bsdf.inputs["IOR"].default_value = ior
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = specular
    if "Coat Weight" in bsdf.inputs and coat > 0:
        bsdf.inputs["Coat Weight"].default_value = coat
        if "Coat Roughness" in bsdf.inputs:
            bsdf.inputs["Coat Roughness"].default_value = 0.12
    if "Transmission Weight" in bsdf.inputs and transmission > 0:
        bsdf.inputs["Transmission Weight"].default_value = transmission
    if "Subsurface Weight" in bsdf.inputs and subsurface > 0:
        bsdf.inputs["Subsurface Weight"].default_value = subsurface
    if emission_strength > 0:
        bsdf.inputs["Emission Color"].default_value = rgba
        bsdf.inputs["Emission Strength"].default_value = emission_strength
    if alpha < 1.0 and transmission == 0.0:
        bsdf.inputs["Alpha"].default_value = alpha
        if hasattr(mat, "surface_render_method"):
            mat.surface_render_method = 'BLENDED'
    if bump_scale > 0.0 and bump_strength > 0.0:
        coord = nt.nodes.new("ShaderNodeTexCoord")
        noise = nt.nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = bump_scale
        noise.inputs["Detail"].default_value = 6.0
        bump = nt.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = bump_strength
        bump.inputs["Distance"].default_value = 0.004
        nt.links.new(coord.outputs["Object"], noise.inputs["Vector"])
        nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
        nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    _MAT_CACHE[name] = mat
    return mat


def make_image_mat(name, filename, use_alpha=False, emission_strength=0.02, roughness=0.58, alpha_cutoff=0.25, contrast=0.0, brightness=0.0, saturation=1.0, bump_scale=0.0, bump_strength=0.0):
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
        bsdf.inputs["Specular IOR Level"].default_value = 0.14

    color_out = tex.outputs["Color"]
    if contrast != 0.0 or brightness != 0.0:
        bc = nt.nodes.new("ShaderNodeBrightContrast")
        bc.inputs["Bright"].default_value = brightness
        bc.inputs["Contrast"].default_value = contrast
        nt.links.new(color_out, bc.inputs["Color"])
        color_out = bc.outputs["Color"]
    if saturation != 1.0:
        hs = nt.nodes.new("ShaderNodeHueSaturation")
        hs.inputs["Saturation"].default_value = saturation
        nt.links.new(color_out, hs.inputs["Color"])
        color_out = hs.outputs["Color"]

    nt.links.new(color_out, bsdf.inputs["Base Color"])
    if emission_strength > 0:
        nt.links.new(color_out, bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = emission_strength

    if bump_scale > 0.0 and bump_strength > 0.0:
        coord = nt.nodes.new("ShaderNodeTexCoord")
        noise = nt.nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = bump_scale
        noise.inputs["Detail"].default_value = 5.0
        bump = nt.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = bump_strength
        bump.inputs["Distance"].default_value = 0.002
        nt.links.new(coord.outputs["Object"], noise.inputs["Vector"])
        nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
        nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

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


def make_plaza_tile_mat():
    """Photorealistic Travertine / Architectural Limestone Plaza with veining, roughness variation & beveled grout bump."""
    name = "Mat_V4_Alabaster_Plaza"
    if name in _MAT_CACHE:
        return _MAT_CACHE[name]
    mat = bpy.data.materials.new(name=name)
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    coord = nt.nodes.new("ShaderNodeTexCoord")

    # 1. Architectural Paving Tile Grid (1.4m x 1.4m limestone slabs)
    mapping = nt.nodes.new("ShaderNodeMapping")
    mapping.inputs["Scale"].default_value = (0.72, 0.72, 1.0)
    brick = nt.nodes.new("ShaderNodeTexBrick")
    brick.offset = 0.0
    brick.inputs["Color1"].default_value = hex_to_linear_rgba("#EAEFF5")
    brick.inputs["Color2"].default_value = hex_to_linear_rgba("#DDE4EE")
    brick.inputs["Mortar"].default_value = hex_to_linear_rgba("#B2BECE")
    brick.inputs["Scale"].default_value = 1.0
    brick.inputs["Mortar Size"].default_value = 0.012
    brick.inputs["Mortar Smooth"].default_value = 0.30
    brick.inputs["Brick Width"].default_value = 1.0
    brick.inputs["Row Height"].default_value = 1.0

    # 2. Natural Travertine / Limestone Stone Veining & Micro-Roughness Variation
    noise_macro = nt.nodes.new("ShaderNodeTexNoise")
    noise_macro.inputs["Scale"].default_value = 1.8
    noise_macro.inputs["Detail"].default_value = 8.0
    noise_macro.inputs["Roughness"].default_value = 0.62

    noise_micro = nt.nodes.new("ShaderNodeTexNoise")
    noise_micro.inputs["Scale"].default_value = 28.0
    noise_micro.inputs["Detail"].default_value = 6.0

    # Blend subtle warm-limestone veining into tile albedo
    mix_col = nt.nodes.new("ShaderNodeMix")
    mix_col.data_type = 'RGBA'
    mix_col.blend_type = 'MULTIPLY'
    mix_col.inputs["Factor"].default_value = 0.14
    stone_ramp = nt.nodes.new("ShaderNodeValToRGB")
    stone_ramp.color_ramp.elements[0].position = 0.30
    stone_ramp.color_ramp.elements[0].color = hex_to_linear_rgba("#D6D3CB")
    stone_ramp.color_ramp.elements[1].position = 0.75
    stone_ramp.color_ramp.elements[1].color = hex_to_linear_rgba("#FFFFFF")

    # Realistic satin-stone roughness map (0.28 polished veins -> 0.56 matte pores -> 0.78 grout)
    rough_ramp = nt.nodes.new("ShaderNodeValToRGB")
    rough_ramp.color_ramp.elements[0].position = 0.25
    rough_ramp.color_ramp.elements[0].color = (0.30, 0.30, 0.30, 1.0)
    rough_ramp.color_ramp.elements[1].position = 0.78
    rough_ramp.color_ramp.elements[1].color = (0.58, 0.58, 0.58, 1.0)

    # Combine crisp grout groove + fine stone micro-bump
    bump_micro = nt.nodes.new("ShaderNodeBump")
    bump_micro.inputs["Strength"].default_value = 0.08
    bump_micro.inputs["Distance"].default_value = 0.004

    bump_grout = nt.nodes.new("ShaderNodeBump")
    bump_grout.inputs["Strength"].default_value = 0.38
    bump_grout.inputs["Distance"].default_value = 0.010

    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.42
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.08
        if "Coat Roughness" in bsdf.inputs:
            bsdf.inputs["Coat Roughness"].default_value = 0.35

    nt.links.new(coord.outputs["Object"], mapping.inputs["Vector"])
    nt.links.new(mapping.outputs["Vector"], brick.inputs["Vector"])
    nt.links.new(coord.outputs["Object"], noise_macro.inputs["Vector"])
    nt.links.new(coord.outputs["Object"], noise_micro.inputs["Vector"])
    nt.links.new(noise_macro.outputs["Fac"], stone_ramp.inputs["Fac"])
    nt.links.new(brick.outputs["Color"], mix_col.inputs["A"])
    nt.links.new(stone_ramp.outputs["Color"], mix_col.inputs["B"])
    nt.links.new(mix_col.outputs["Result"], bsdf.inputs["Base Color"])

    nt.links.new(noise_macro.outputs["Fac"], rough_ramp.inputs["Fac"])
    nt.links.new(rough_ramp.outputs["Color"], bsdf.inputs["Roughness"])

    nt.links.new(noise_micro.outputs["Fac"], bump_micro.inputs["Height"])
    nt.links.new(bump_micro.outputs["Normal"], bump_grout.inputs["Normal"])
    nt.links.new(brick.outputs["Fac"], bump_grout.inputs["Height"])
    nt.links.new(bump_grout.outputs["Normal"], bsdf.inputs["Normal"])

    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    _MAT_CACHE[name] = mat
    return mat


# ==============================================================================
# GEOMETRY HELPERS
# ==============================================================================

def create_box(name, size, location, mat, col, rotation=(0, 0, 0), bevel=0.0):
    sx, sy, sz = size
    mesh = bpy.data.meshes.new(name + "_Mesh")
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(sx, sy, sz), verts=bm.verts)
    if bevel > 0:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bevel, segments=2, affect='EDGES', clamp_overlap=True)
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
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segments, radius1=radius, radius2=r2, depth=depth)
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
    hw = width * 0.5
    hh = height * 0.5
    mesh = bpy.data.meshes.new(name + "_Mesh")
    bm = bmesh.new()

    v0 = bm.verts.new((-hw, 0.0, -hh))
    v1 = bm.verts.new(( hw, 0.0, -hh))
    v2 = bm.verts.new(( hw, 0.0,  hh))
    v3 = bm.verts.new((-hw, 0.0,  hh))
    f = bm.faces.new((v0, v1, v2, v3))
    uv_layer = bm.loops.layers.uv.new("UVMap")
    u0, u1 = (1.0, 0.0) if flip_u else (0.0, 1.0)
    uvs = [(u0, 0.0), (u1, 0.0), (u1, 1.0), (u0, 1.0)]
    for loop, uv in zip(f.loops, uvs):
        loop[uv_layer].uv = uv

    if double_sided:
        b0 = bm.verts.new(( hw, 0.004, -hh))
        b1 = bm.verts.new((-hw, 0.004, -hh))
        b2 = bm.verts.new((-hw, 0.004,  hh))
        b3 = bm.verts.new(( hw, 0.004,  hh))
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


def create_floor_textured_plane(name, width, depth, location, mat, col, rotation=(0, 0, 0)):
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
    for loop, uv in zip(f.loops, [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]):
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


def create_tube_along_points(name, points, radius, mat, col, bevel_res=6, poly=False):
    curve_data = bpy.data.curves.new(name=name + "_Curve", type='CURVE')
    curve_data.dimensions = '3D'
    curve_data.bevel_depth = radius
    curve_data.bevel_resolution = bevel_res
    curve_data.use_fill_caps = True

    spline = curve_data.splines.new('POLY' if poly else 'NURBS')
    spline.points.add(len(points) - 1)
    for i, pt in enumerate(points):
        spline.points[i].co = (pt[0], pt[1], pt[2], 1.0)
    if not poly:
        spline.use_endpoint_u = True
        spline.order_u = min(4, len(points))

    obj = bpy.data.objects.new(name, curve_data)
    if mat:
        obj.data.materials.append(mat)
    link_obj(obj, col)
    return obj


def create_rounded_slab(name, width, depth, height, corner_r, location, mat, col):
    """Horizontal rounded-corner architectural slab centered at location."""
    hw = width * 0.5
    hd = depth * 0.5
    r = min(corner_r, hw * 0.45, hd * 0.45)
    pts = []
    segs = 6
    centers = [
        ( hw - r, -hd + r, -math.pi * 0.5, 0.0),
        ( hw - r,  hd - r,  0.0, math.pi * 0.5),
        (-hw + r,  hd - r,  math.pi * 0.5, math.pi),
        (-hw + r, -hd + r,  math.pi, 1.5 * math.pi),
    ]
    for (cx, cy, a0, a1) in centers:
        for k in range(segs + 1):
            a = a0 + (a1 - a0) * (k / segs)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))

    mesh = bpy.data.meshes.new(name + "_Mesh")
    bm = bmesh.new()
    bot = [bm.verts.new((x, y, -height * 0.5)) for (x, y) in pts]
    f = bm.faces.new(bot)
    geom = bmesh.ops.extrude_face_region(bm, geom=[f])
    ex_v = [e for e in geom["geom"] if isinstance(e, bmesh.types.BMVert)]
    bmesh.ops.translate(bm, verts=ex_v, vec=(0, 0, height))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new(name, mesh)
    obj.location = location
    if mat:
        obj.data.materials.append(mat)
    link_obj(obj, col)
    return obj


# ==============================================================================
# 1. SUNLIT ALABASTER EXHIBITION PLAZA & SCULPTURAL PAVILION PLINTH
# ==============================================================================

def create_archviz_tree(name, location, scale, seed, col):
    """Photorealistic ArchViz courtyard tree with fine tapered branches and hundreds of crisp individual leaf cards (ZERO blobby balls!)."""
    import random
    rng = random.Random(seed)
    mat_bark = make_pbr_mat("Mat_V4_TreeBark", "#524438", roughness=0.88, bump_scale=20.0, bump_strength=0.25)
    mat_leaf1 = make_pbr_mat("Mat_V4_FoliageDeep", "#29542C", roughness=0.48, subsurface=0.30)
    mat_leaf2 = make_pbr_mat("Mat_V4_FoliageSun",  "#437538", roughness=0.44, subsurface=0.40)
    mat_white = make_pbr_mat("Mat_V4_White", PALETTE["white"], roughness=0.22, coat=0.32)
    mat_soil  = make_pbr_mat("Mat_V4_PlanterSoil", "#3A2F26", roughness=0.92, bump_scale=30.0, bump_strength=0.30)
    mat_navy  = make_pbr_mat("Mat_V4_Navy", PALETTE["navy"], roughness=0.36)

    root = bpy.data.objects.new(name + "_Root", None)
    root.location = location
    link_obj(root, col)

    def att(obj):
        if obj:
            obj.parent = root
        return obj

    # Sleek modern white architectural concrete planter box
    pw = 1.65 * min(1.15, max(0.85, scale))
    att(create_box(name + "_PlanterFoot", (pw - 0.14, pw - 0.14, 0.08), (0, 0, 0.04), mat_navy, col, bevel=0.008))
    att(create_box(name + "_PlanterBox",  (pw, pw, 0.44), (0, 0, 0.30), mat_white, col, bevel=0.018))
    att(create_box(name + "_PlanterSoil", (pw - 0.16, pw - 0.16, 0.04), (0, 0, 0.51), mat_soil, col))

    # Tapered main trunk + primary limbs + fine twigs
    z0 = 0.50
    trunk_h = 1.75 * scale
    att(create_cylinder(name + "_Trunk", 0.085 * scale, trunk_h, (0, 0, z0 + trunk_h * 0.5), mat_bark, col, segments=12, radius2=0.052 * scale))

    twig_tips = []
    n_limbs = 6
    for i in range(n_limbs):
        az = (2.0 * math.pi * i / n_limbs) + rng.uniform(-0.24, 0.24)
        len_b = rng.uniform(0.95, 1.45) * scale
        z_start = z0 + trunk_h * rng.uniform(0.72, 0.96)
        p0 = Vector((0, 0, z_start))
        p1 = Vector((len_b * math.cos(az), len_b * math.sin(az), z_start + rng.uniform(0.80, 1.30) * scale))
        att(create_strut_between(f"{name}_Limb_{i}", p0, p1, 0.032 * scale, mat_bark, col, segments=8))
        twig_tips.append((p1, 0.75 * scale))
        for j in range(2):
            az2 = az + (0.55 if j == 0 else -0.55) + rng.uniform(-0.25, 0.25)
            p2 = p1 + Vector((rng.uniform(0.55, 0.85) * scale * math.cos(az2), rng.uniform(0.55, 0.85) * scale * math.sin(az2), rng.uniform(0.35, 0.85) * scale))
            att(create_strut_between(f"{name}_Twig_{i}_{j}", p1, p2, 0.015 * scale, mat_bark, col, segments=6))
            twig_tips.append((p2, 0.62 * scale))
    twig_tips.append((Vector((0, 0, z0 + trunk_h + 1.55 * scale)), 0.90 * scale))

    # Build dense realistic fine-leaf canopy from ~1,100 individual angled diamond leaf cards per tree!
    for m_idx, (l_tag, l_mat) in enumerate((("Deep", mat_leaf1), ("Sun", mat_leaf2))):
        l_mesh = bpy.data.meshes.new(f"{name}_Leaves_{l_tag}_Mesh")
        bm = bmesh.new()
        for tip, spread in twig_tips:
            for _ in range(36):
                # Ellipsoidal leaf cloud around each branch tip
                r_off = spread * (rng.random() ** 0.55)
                th = rng.uniform(0, 2.0 * math.pi)
                ph = rng.uniform(-0.55, 0.85)
                center = tip + Vector((r_off * math.cos(th) * math.cos(ph), r_off * math.sin(th) * math.cos(ph), r_off * math.sin(ph) * 0.78))
                # Individual crisp diamond leaf blade (~0.11m x 0.06m)
                ls = rng.uniform(0.085, 0.145) * scale
                lw = ls * 0.52
                rot = Euler((rng.uniform(-1.3, 1.3), rng.uniform(-1.3, 1.3), rng.uniform(0, 6.28))).to_matrix()
                v0 = bm.verts.new(center + rot @ Vector((0.0, -ls * 0.5, 0.0)))
                v1 = bm.verts.new(center + rot @ Vector((lw * 0.5, 0.0, ls * 0.08)))
                v2 = bm.verts.new(center + rot @ Vector((0.0,  ls * 0.5, 0.0)))
                v3 = bm.verts.new(center + rot @ Vector((-lw * 0.5, 0.0, ls * 0.08)))
                bm.faces.new((v0, v1, v2, v3))
        bm.to_mesh(l_mesh)
        bm.free()
        l_obj = bpy.data.objects.new(f"{name}_Leaves_{l_tag}", l_mesh)
        l_obj.data.materials.append(l_mat)
        link_obj(l_obj, col)
        att(l_obj)


def build_sunlit_plaza_and_plinth(col):
    mat_plaza = make_plaza_tile_mat()
    mat_white = make_pbr_mat("Mat_V4_White", PALETTE["white"], roughness=0.22, coat=0.35)
    mat_cobalt = make_pbr_mat("Mat_V4_Cobalt", PALETTE["cobalt"], roughness=0.28, metallic=0.16, coat=0.28)
    mat_cyan_led = make_pbr_mat("Mat_V4_Cyan_LED", PALETTE["cyan"], roughness=0.16, emission_strength=11.0)
    mat_silver = make_pbr_mat("Mat_V4_Silver", PALETTE["silver"], roughness=0.20, metallic=0.90)
    mat_glass_bg = make_pbr_mat("Mat_V4_BG_Glass", "#6FA9DD", roughness=0.06, metallic=0.25, specular=0.85, coat=0.50)
    mat_bg_wall = make_pbr_mat("Mat_V4_BG_Concrete", "#E6ECF4", roughness=0.58, bump_scale=12.0, bump_strength=0.06)
    mat_mullion = make_pbr_mat("Mat_V4_BG_Mullion", "#334155", roughness=0.35, metallic=0.70)

    # Expansive sunlit travertine exhibition plaza
    plaza_mesh = bpy.data.meshes.new("Sunlit_Alabaster_Plaza_Mesh")
    bm = bmesh.new()
    bm.faces.new((bm.verts.new((-60, -40, 0)), bm.verts.new((60, -40, 0)), bm.verts.new((60, 56, 0)), bm.verts.new((-60, 56, 0))))
    bm.to_mesh(plaza_mesh)
    bm.free()
    plaza = bpy.data.objects.new("Sunlit_Alabaster_Plaza", plaza_mesh)
    plaza.data.materials.append(mat_plaza)
    link_obj(plaza, col)

    # Seamless Modern White-and-Glass Hòa Lạc Campus Horizon Architecture (spans full width so zero void edge!)
    create_box("Horizon_Promenade_Step", (84.0, 0.55, 0.16), (-4.0, 13.8, 0.08), mat_white, col, bevel=0.02)
    create_box("Horizon_Promenade_Trim", (84.0, 0.08, 0.04), (-4.0, 13.52, 0.15), mat_cobalt, col)
    # Low white architectural horizon colonnade wall across far-left & far-right for seamless campus depth
    create_box("Horizon_LowWall_Far", (84.0, 0.40, 1.35), (-4.0, 22.0, 0.675), mat_bg_wall, col)

    for b_tag, bx, by, bw, bd, bh in (
        ("Campus_FarLeft",    -29.0, 23.0, 18.0, 6.0, 6.8),
        ("Campus_LeftWing",   -14.0, 21.5, 14.0, 6.0, 7.6),
        ("Campus_CenterBack",   1.5, 25.5, 16.0, 5.5, 6.2),
        ("Campus_RightWing",   16.5, 21.0, 15.0, 6.0, 8.2),
    ):
        create_box(f"{b_tag}_Core",  (bw, bd, bh), (bx, by, bh * 0.5), mat_bg_wall, col, bevel=0.06)
        create_box(f"{b_tag}_Glass", (bw - 1.4, 0.18, bh - 1.2), (bx, by - bd * 0.5 - 0.04, bh * 0.52), mat_glass_bg, col)
        for fz in (0.2, 3.4, bh - 0.2):
            if fz < bh + 0.1:
                create_box(f"{b_tag}_Slab_{fz:.1f}", (bw + 0.7, 0.85, 0.26), (bx, by - bd * 0.5 - 0.28, fz), mat_white, col, bevel=0.02)
        n_cols = 5
        for ci in range(n_cols):
            cx = bx - (bw * 0.44) + (bw * 0.88) * (ci / (n_cols - 1))
            create_box(f"{b_tag}_Col_{ci}", (0.22, 0.42, bh - 0.3), (cx, by - bd * 0.5 - 0.22, bh * 0.5), mat_white if ci in (0, n_cols - 1) else mat_mullion, col)

    # Photorealistic Fine-Leaf Architectural Trees framing the campus promenade (ZERO blocking of Pavilion, Backdrop, Photobooth or Merch!)
    tree_specs = [
        ("Campus_Tree_FarLeft1",  (-11.8,  5.5, 0.0), 1.15, 101),
        ("Campus_Tree_FarLeft2",  (-16.5, 12.5, 0.0), 1.25, 202),
        ("Campus_Tree_MidLeft",   ( -8.6, 12.2, 0.0), 1.15, 303),
        ("Campus_Tree_BackRight", (  7.4, 11.8, 0.0), 1.20, 404),
        ("Campus_Tree_MidRight",  (  9.2,  5.4, 0.0), 1.08, 505),
    ]
    for t_name, t_loc, t_sc, t_seed in tree_specs:
        create_archviz_tree(t_name, t_loc, t_sc, t_seed, col)

    # Exact 5.00m x 3.00m Crisp Rectangular Pavilion Plinth (minimal 0.025m architectural bevel — NOT heavily rounded!)
    create_box("Pavilion_Plinth_Base", (5.00, 3.00, PLINTH_Z), (0.0, 1.50, PLINTH_Z * 0.5), mat_white, col, bevel=0.015)
    create_box("Pavilion_Plinth_CyanTrim", (5.022, 3.022, 0.014), (0.0, 1.50, 0.018), mat_cyan_led, col, bevel=0.004)
    # Deep UET Royal Cobalt Blue rectangular flanking deck wings (leaving crisp white central atrium walkway!)
    create_box("Pavilion_Cobalt_Deck_Left",  (1.34, 2.86, 0.008), (-1.80, 1.50, PLINTH_Z + 0.004), mat_cobalt, col, bevel=0.004)
    create_box("Pavilion_Cobalt_Deck_Right", (1.34, 2.86, 0.008), ( 1.80, 1.50, PLINTH_Z + 0.004), mat_cobalt, col, bevel=0.004)
    # Subtle brushed-silver atrium threshold inlay
    create_box("Pavilion_Atrium_Rail_L", (0.024, 2.74, 0.005), (-1.12, 1.50, PLINTH_Z + 0.0025), mat_silver, col)
    create_box("Pavilion_Atrium_Rail_R", (0.024, 2.74, 0.005), ( 1.12, 1.50, PLINTH_Z + 0.0025), mat_silver, col)


# ==============================================================================
# 2. CRISP RECTANGULAR ARCHITECTURAL PORTAL-RIB PAVILION (9 RECTANGULAR WHITE/COBALT PORTAL RIBS)
#    Sharp 90-degree vertical columns + clean horizontal roof beam + minimal 0.16m precision chamfer!
# ==============================================================================

def _rect_portal_profile(y_norm):
    """
    Crisp rectangular architectural portal frame (5.0m wide x 3.52m high) with straight vertical
    side columns, straight horizontal flat roof beam, and a tiny 0.16m modern tech-chamfer at the
    top two corners (zero heavy rounding / zero tunnel arch!).
    Returns (outer_pts, inner_pts) ordered from left base -> top-left -> top-right -> right base.
    """
    hw = 2.48
    # Subtle cantilevered architectural roofline slope: 3.52m at front -> 3.38m at rear (flat crisp beams!)
    top_z = 3.52 - 0.14 * y_norm
    ch_out = 0.14   # Minimal crisp architectural corner bevel on outer top corners
    col_w = 0.21    # Crisp rectangular column width
    beam_h = 0.22   # Crisp rectangular roof beam depth
    ch_in = 0.12    # Minimal matching inner chamfer

    outer_pts = [
        (-hw,          PLINTH_Z),
        (-hw,          top_z - ch_out),
        (-hw + ch_out, top_z),
        ( hw - ch_out, top_z),
        ( hw,          top_z - ch_out),
        ( hw,          PLINTH_Z),
    ]
    inner_pts = [
        (-hw + col_w,          PLINTH_Z),
        (-hw + col_w,          top_z - beam_h - ch_in),
        (-hw + col_w + ch_in,  top_z - beam_h),
        ( hw - col_w - ch_in,  top_z - beam_h),
        ( hw - col_w,          top_z - beam_h - ch_in),
        ( hw - col_w,          PLINTH_Z),
    ]
    return outer_pts, inner_pts


def build_rect_portal_rib(idx, y_pos, y_norm, col_ribs, mat_white, mat_cobalt, mat_cyan_led):
    """Constructs one crisp rectangular 3-part portal rib (White body + Cobalt inner soffit + Cyan LED)."""
    outer_pts, inner_pts = _rect_portal_profile(y_norm)
    n_pts = len(outer_pts)

    rib_thick = 0.082
    hy = rib_thick * 0.5

    mesh = bpy.data.meshes.new(f"RectPortal_Rib_{idx:02d}_Mesh")
    bm = bmesh.new()

    ring_f_out = [bm.verts.new((ox, y_pos - hy, oz)) for (ox, oz) in outer_pts]
    ring_b_out = [bm.verts.new((ox, y_pos + hy, oz)) for (ox, oz) in outer_pts]
    ring_f_in  = [bm.verts.new((ix, y_pos - hy, iz)) for (ix, iz) in inner_pts]
    ring_b_in  = [bm.verts.new((ix, y_pos + hy, iz)) for (ix, iz) in inner_pts]

    for k in range(n_pts - 1):
        # Outer white top/side skin
        bm.faces.new((ring_f_out[k], ring_b_out[k], ring_b_out[k + 1], ring_f_out[k + 1])).material_index = 0
        # Front white face
        bm.faces.new((ring_f_in[k], ring_f_out[k], ring_f_out[k + 1], ring_f_in[k + 1])).material_index = 0
        # Back white face
        bm.faces.new((ring_b_out[k], ring_b_in[k], ring_b_in[k + 1], ring_b_out[k + 1])).material_index = 0
        # Inner UET Royal Cobalt Blue soffit (vertical inner wall + horizontal inner ceiling!)
        bm.faces.new((ring_b_in[k], ring_f_in[k], ring_f_in[k + 1], ring_b_in[k + 1])).material_index = 1

    # End caps at plinth feet
    bm.faces.new((ring_f_out[0], ring_f_in[0], ring_b_in[0], ring_b_out[0])).material_index = 0
    bm.faces.new((ring_f_out[-1], ring_b_out[-1], ring_b_in[-1], ring_f_in[-1])).material_index = 0

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new(f"RectPortal_Rib_{idx:02d}", mesh)
    obj.data.materials.append(mat_white)
    obj.data.materials.append(mat_cobalt)
    link_obj(obj, col_ribs)

    # Razor-sharp linear Glacier Ice Cyan LED strip tracing the crisp rectangular inner edge of ALL 9 ribs!
    led_pts = [(ix, y_pos - hy - 0.004, iz) for (ix, iz) in inner_pts]
    create_tube_along_points(f"RectPortal_CyanLED_{idx:02d}", led_pts, 0.0085, mat_cyan_led, col_ribs, bevel_res=4, poly=True)
    # Crisp cool-white architectural ceiling light strip embedded along the inner flat roof soffit of alternate ribs
    if idx in (1, 3, 5, 7):
        mat_cw = make_pbr_mat("Mat_V4_CoolWhite_LED", "#F0F8FF", roughness=0.15, emission_strength=6.5)
        cw_pts = [(inner_pts[2][0] + 0.15, y_pos, inner_pts[2][1] - 0.004), (inner_pts[3][0] - 0.15, y_pos, inner_pts[3][1] - 0.004)]
        create_tube_along_points(f"RectPortal_RoofLED_{idx:02d}", cw_pts, 0.011, mat_cw, col_ribs, bevel_res=4, poly=True)

    return outer_pts, inner_pts


def build_aero_arc_pavilion(col_struct, col_canopy):
    mat_white = make_pbr_mat("Mat_V4_White", PALETTE["white"], roughness=0.26, coat=0.30)
    mat_cobalt = make_pbr_mat("Mat_V4_Cobalt", PALETTE["cobalt"], roughness=0.32, coat=0.22)
    mat_cyan_led = make_pbr_mat("Mat_V4_Cyan_LED", PALETTE["cyan"], roughness=0.18, emission_strength=2.6)
    mat_silver = make_pbr_mat("Mat_V4_Silver", PALETTE["silver"], roughness=0.26, metallic=0.82)
    mat_polycarb = make_pbr_mat("Mat_V4_Frosted_Polycarb", PALETTE["ice_tint"], roughness=0.22, specular=0.55, transmission=0.72, ior=1.49)

    # --- A. 9 CRISP RECTANGULAR ARCHITECTURAL PORTAL RIBS (Y = 0.12 -> 2.88m) ---
    rib_ys = [0.12 + i * 0.345 for i in range(9)]
    all_outer = []
    all_inner = []
    for idx, yp in enumerate(rib_ys):
        yn = idx / 8.0
        o_pts, i_pts = build_rect_portal_rib(idx, yp, yn, col_struct, mat_white, mat_cobalt, mat_cyan_led)
        all_outer.append((yp, o_pts))
        all_inner.append((yp, i_pts))

    # --- B. RECESSED COBALT SIDE BAYS & FLAT FROSTED POLYCARBONATE ROOF SKYLIGHT BETWEEN RIBS ---
    # Segment indices in 6-point profile:
    #   0: left vertical wall (0->1)
    #   1: top-left chamfer (1->2)
    #   2: horizontal roof span (2->3)
    #   3: top-right chamfer (3->4)
    #   4: right vertical wall (4->5)
    for bi in range(8):
        y0, o0 = all_outer[bi]
        y1, o1 = all_outer[bi + 1]
        _, i0 = all_inner[bi]
        _, i1 = all_inner[bi + 1]

        # Upper cobalt side louver bays (Z >= 1.55m on vertical walls + chamfers) so lower sides stay open & airy!
        for wing_name, seg_list, target_col, pmat, z_floor_clip in (
            ("LeftWall",  [0, 1], col_struct, mat_cobalt,   1.65),
            ("RightWall", [3, 4], col_struct, mat_cobalt,   1.65),
            ("FlatRoof",  [2],    col_canopy, mat_polycarb, 0.00),
        ):
            pmesh = bpy.data.meshes.new(f"RectPortal_Bay_{bi}_{wing_name}_Mesh")
            bm = bmesh.new()
            ya = y0 + 0.046
            yb = y1 - 0.046
            for k in seg_list:
                ax0 = o0[k][0] * 0.45 + i0[k][0] * 0.55
                az0 = max(z_floor_clip, o0[k][1] * 0.45 + i0[k][1] * 0.55)
                ax1 = o0[k + 1][0] * 0.45 + i0[k + 1][0] * 0.55
                az1 = max(z_floor_clip, o0[k + 1][1] * 0.45 + i0[k + 1][1] * 0.55)

                bx0 = o1[k][0] * 0.45 + i1[k][0] * 0.55
                bz0 = max(z_floor_clip, o1[k][1] * 0.45 + i1[k][1] * 0.55)
                bx1 = o1[k + 1][0] * 0.45 + i1[k + 1][0] * 0.55
                bz1 = max(z_floor_clip, o1[k + 1][1] * 0.45 + i1[k + 1][1] * 0.55)

                bm.faces.new((
                    bm.verts.new((ax0, ya, az0)),
                    bm.verts.new((bx0, yb, bz0)),
                    bm.verts.new((bx1, yb, bz1)),
                    bm.verts.new((ax1, ya, az1)),
                ))
            bmesh.ops.solidify(bm, geom=list(bm.faces), thickness=0.018)
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
            bm.to_mesh(pmesh)
            bm.free()
            pobj = bpy.data.objects.new(f"RectPortal_Bay_{bi}_{wing_name}", pmesh)
            pobj.data.materials.append(pmat)
            link_obj(pobj, target_col)

    # Crisp horizontal longitudinal brushed-silver roof tie-beams & top white cornice rails
    for x_rail in (-2.44, 2.44):
        create_strut_between(f"RectPortal_TopCornice_{x_rail:.2f}", (x_rail, 0.08, 3.44), (x_rail, 2.92, 3.30), 0.022, mat_white, col_struct, segments=8)
    for x_p in (-1.45, 0.0, 1.45):
        create_strut_between(f"RectPortal_RoofPurlin_{x_p:.2f}", (x_p, 0.12, 3.33), (x_p, 2.88, 3.19), 0.016, mat_silver, col_struct, segments=8)

    # --- C. CRISP RECTANGULAR CANTILEVERED FRONT FASCIA BLADE (v4_fascia_main.png, 3200x420 -> aspect 7.619) ---
    # Sits flush & proud right across the rectangular front roof beam (Z = 2.90..3.54m — ZERO round dome sticking up!)
    mat_fascia = make_image_mat("Mat_V4_Fascia_Main", "v4_fascia_main.png", use_alpha=True, emission_strength=0.06, roughness=0.45)
    fw, fh = 4.92, 0.646  # Full 4.92m rectangular architectural fascia spanning pillar-to-pillar!
    f_zc = 3.22           # Z: 2.897..3.543m (aligned cleanly with front rectangular top beam Z=3.52m!)
    f_y = 0.02
    create_box("Fascia_Rect_Backing", (fw - 0.06, 0.085, fh - 0.03), (0.0, f_y + 0.048, f_zc), mat_white, col_struct, bevel=0.010)
    create_box("Fascia_Cyan_UnderGlow", (fw - 0.24, 0.024, 0.016), (0.0, f_y + 0.022, f_zc - fh * 0.5 - 0.002), mat_cyan_led, col_struct)
    create_textured_plane("Fascia_Main_Graphic", fw, fh, (0.0, f_y - 0.002, f_zc), mat_fascia, col_struct)

    # --- D. FLOATING FROSTED GLASS SUB-BLADE (v4_sub_blade.png, 2000x240 -> aspect 8.333) ---
    mat_sub = make_image_mat("Mat_V4_Sub_Blade", "v4_sub_blade.png", use_alpha=True, emission_strength=0.06, roughness=0.45)
    sw, sh = 2.34, 0.281
    s_zc = 2.66
    s_y = 0.18
    create_box("SubBlade_FrostedCore", (sw - 0.06, 0.018, sh - 0.02), (0.0, s_y + 0.014, s_zc), mat_polycarb, col_struct, bevel=0.004)
    create_textured_plane("SubBlade_Front_Graphic", sw, sh, (0.0, s_y - 0.002, s_zc), mat_sub, col_struct)
    for sx in (-0.85, 0.85):
        create_cylinder(f"SubBlade_Rod_{sx:.2f}", 0.005, 0.22, (sx, s_y + 0.01, s_zc + 0.24), mat_silver, col_struct, segments=10)

    # --- E. FULL-WIDTH CRISP RECTANGULAR BLUEPRINT BACKDROP WALL (100% FLUSH INSIDE REAR RECTANGULAR RIB #8!) ---
    # 3200x1720 -> aspect 1.860 -> W = 4.50m, H = 2.42m sitting completely inside Rib #8 (inner X: +-2.27m, inner Z: 0.05..3.16m)!
    mat_bd = make_image_mat("Mat_V4_Backdrop", "v4_backdrop_final.png", use_alpha=False, emission_strength=0.06, roughness=0.58)
    rear_y = rib_ys[-1]  # 2.88m
    bd_w, bd_h = 4.50, 2.42
    bd_zc = PLINTH_Z + bd_h * 0.5 + 0.02
    # Solid rectangular white backing wall strictly inside rear portal inner bounds (+-2.27m, Z<=3.05m)
    create_box("Backdrop_Rect_Wall", (bd_w + 0.04, 0.048, bd_h + 0.04), (0.0, rear_y + 0.014, bd_zc), mat_white, col_struct, bevel=0.006)
    # Crisp rectangular Glacier-Cyan LED perimeter frame
    bd_pts = [
        (-bd_w * 0.5 - 0.01, rear_y - 0.010, PLINTH_Z + 0.015),
        (-bd_w * 0.5 - 0.01, rear_y - 0.010, PLINTH_Z + 0.025 + bd_h),
        ( bd_w * 0.5 + 0.01, rear_y - 0.010, PLINTH_Z + 0.025 + bd_h),
        ( bd_w * 0.5 + 0.01, rear_y - 0.010, PLINTH_Z + 0.015),
    ]
    create_tube_along_points("Backdrop_Rect_CyanHalo", bd_pts, 0.010, mat_cyan_led, col_struct, bevel_res=4, poly=True)
    create_textured_plane("Backdrop_Blueprint_Mural", bd_w, bd_h, (0.0, rear_y - 0.012, bd_zc), mat_bd, col_struct)


# ==============================================================================
# 3. OVERHEAD CENTERPIECE — REAL-SCALE UAV 1.5m x 1.5m (WHITE, COBALT & ICE-CYAN!)
# ==============================================================================

def build_overhead_uav_150_v4(col_uav):
    mat_white = make_pbr_mat("Mat_V4_White", PALETTE["white"], roughness=0.25, coat=0.35)
    mat_cobalt = make_pbr_mat("Mat_V4_Cobalt", PALETTE["cobalt"], roughness=0.32, coat=0.25)
    mat_navy = make_pbr_mat("Mat_V4_Navy", PALETTE["navy"], roughness=0.35)
    mat_silver = make_pbr_mat("Mat_V4_Silver", PALETTE["silver"], roughness=0.24, metallic=0.85)
    mat_cyan_led = make_pbr_mat("Mat_V4_Cyan_LED", PALETTE["cyan"], roughness=0.18, emission_strength=2.2)

    uav_loc = Vector((0.0, 1.42, 2.16))
    uav_rot = (math.radians(-16.0), 0.0, 0.0)

    root = bpy.data.objects.new("V4_Overhead_UAV_150_Root", None)
    root.location = uav_loc
    root.rotation_euler = uav_rot
    link_obj(root, col_uav)

    def att(obj):
        if obj:
            obj.parent = root
        return obj

    # Aerodynamic White & Cobalt Fuselage
    att(create_box("UAV4_Body_Shell", (0.28, 0.36, 0.095), (0, 0, 0.02), mat_white, col_uav, bevel=0.035))
    att(create_box("UAV4_Cobalt_Stripe", (0.29, 0.24, 0.026), (0, 0, 0.045), mat_cobalt, col_uav, bevel=0.006))
    att(create_box("UAV4_Cyan_Beacon", (0.12, 0.04, 0.018), (0, -0.175, 0.03), mat_cyan_led, col_uav))
    # AI Camera Gimbal under belly
    att(create_box("UAV4_Gimbal_Mount", (0.09, 0.08, 0.055), (0, -0.13, -0.055), mat_silver, col_uav, bevel=0.008))
    att(create_cylinder("UAV4_Gimbal_Cam", 0.048, 0.072, (0, -0.16, -0.088), mat_navy, col_uav, rotation=(math.pi * 0.5, 0, 0), segments=24))
    att(create_cylinder("UAV4_Gimbal_Lens", 0.028, 0.018, (0, -0.20, -0.088), mat_cyan_led, col_uav, rotation=(math.pi * 0.5, 0, 0), segments=20))
    # Sleek silver landing skids
    for sx in (-0.17, 0.17):
        att(create_cylinder(f"UAV4_Skid_{sx:.2f}", 0.009, 0.40, (sx, 0, -0.12), mat_silver, col_uav, rotation=(math.pi * 0.5, 0, 0), segments=12))
        for sy in (-0.10, 0.10):
            att(create_strut_between(f"UAV4_SkidStrut_{sx:.2f}_{sy:.2f}", (sx * 0.7, sy, -0.02), (sx, sy, -0.12), 0.007, mat_silver, col_uav))

    # 4 X-Arms (arm_xy = 0.53m => 1.50m true diagonal span!)
    arm_xy = 0.53
    mat_rot = root.rotation_euler.to_matrix()
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            tag = f"{'L' if sx < 0 else 'R'}_{'F' if sy < 0 else 'B'}"
            hub = Vector((sx * arm_xy, sy * arm_xy, 0.02))
            att(create_strut_between(f"UAV4_Arm_{tag}", (sx * 0.12, sy * 0.12, 0.0), hub, 0.015, mat_cobalt, col_uav, segments=14))
            att(create_cylinder(f"UAV4_Motor_{tag}", 0.034, 0.048, hub + Vector((0, 0, 0.015)), mat_silver, col_uav, segments=20))
            att(create_box(f"UAV4_Prop_{tag}", (0.38, 0.030, 0.007), hub + Vector((0, 0, 0.042)), mat_navy, col_uav, rotation=(0, 0, math.radians(34 * sx * sy)), bevel=0.002))
            # Glowing Glacier Ice Cyan rotor safety guard rings!
            ring_r = 0.21
            rpts = [(hub.x + ring_r * math.cos(2 * math.pi * k / 24), hub.y + ring_r * math.sin(2 * math.pi * k / 24), hub.z + 0.036) for k in range(25)]
            att(create_tube_along_points(f"UAV4_Guard_{tag}", rpts, 0.0075, mat_cyan_led if sy < 0 else mat_white, col_uav, bevel_res=4))

            # Thin suspension steel cable up to the central Aero-Arc rib vault
            hub_w = uav_loc + (mat_rot @ (hub + Vector((0, 0, 0.04))))
            create_strut_between(f"UAV4_Cable_{tag}", hub_w, Vector((hub_w.x, hub_w.y, 3.22)), 0.0022, mat_silver, col_uav, segments=8)


# ==============================================================================
# 4. STRICTLY ONLY 2 SCULPTED V-CHEVRON WING TABLES (+18° / -18°) + 4 TABLETOP STATIONS
# ==============================================================================

def create_sculpted_v_table(name, loc, rot_z, tex_file, mat_name, col_tables):
    """Sculptural trapezoidal white-and-cobalt cantilevered exhibition console (1.40m x 0.70m x 0.75m)."""
    mat_white = make_pbr_mat("Mat_V4_White", PALETTE["white"], roughness=0.25, coat=0.30)
    mat_cobalt = make_pbr_mat("Mat_V4_Cobalt", PALETTE["cobalt"], roughness=0.34, coat=0.20)
    mat_cyan_led = make_pbr_mat("Mat_V4_Cyan_LED", PALETTE["cyan"], roughness=0.18, emission_strength=2.2)

    root = bpy.data.objects.new(name + "_Root", None)
    root.location = (loc[0], loc[1], PLINTH_Z)
    root.rotation_euler = (0.0, 0.0, rot_z)
    link_obj(root, col_tables)

    def att(obj):
        obj.parent = root
        return obj

    w, d, h = 1.40, 0.70, 0.75

    # Tapered sculptural trapezoidal white outer shell (wider top 1.40m -> tapered bottom 1.06m, like nb_v4_concept_hero!)
    shell_mesh = bpy.data.meshes.new(name + "_Shell_Mesh")
    bm = bmesh.new()
    # Bottom footprint narrower in X (1.06m) & slightly inset in Y (0.58m), top full 1.40 x 0.70m
    b0 = bm.verts.new((-0.53, -0.29, 0.00))
    b1 = bm.verts.new(( 0.53, -0.29, 0.00))
    b2 = bm.verts.new(( 0.53,  0.29, 0.00))
    b3 = bm.verts.new((-0.53,  0.29, 0.00))
    t0 = bm.verts.new((-0.70, -0.35, h - 0.03))
    t1 = bm.verts.new(( 0.70, -0.35, h - 0.03))
    t2 = bm.verts.new(( 0.70,  0.35, h - 0.03))
    t3 = bm.verts.new((-0.70,  0.35, h - 0.03))
    bm.faces.new((b0, b3, b2, b1))
    bm.faces.new((t0, t1, t2, t3))
    bm.faces.new((b0, b1, t1, t0))
    bm.faces.new((b1, b2, t2, t1))
    bm.faces.new((b2, b3, t3, t2))
    bm.faces.new((b3, b0, t0, t3))
    bmesh.ops.bevel(bm, geom=list(bm.edges), offset=0.018, segments=2, affect='EDGES', clamp_overlap=True)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(shell_mesh)
    bm.free()

    shell = bpy.data.objects.new(name + "_SculptedShell", shell_mesh)
    shell.data.materials.append(mat_white)
    link_obj(shell, col_tables)
    att(shell)

    # Crisp overhanging pure-white cantilevered tabletop deck + cobalt rim accent + glowing cyan base float-line
    att(create_box(name + "_TopDeck", (w + 0.02, d + 0.02, 0.034), (0, 0, h - 0.017), mat_white, col_tables, bevel=0.008))
    att(create_box(name + "_CobaltRim", (w + 0.026, d + 0.026, 0.012), (0, 0, h - 0.038), mat_cobalt, col_tables, bevel=0.003))
    att(create_box(name + "_CyanBaseGlow", (1.04, 0.56, 0.014), (0, 0, 0.009), mat_cyan_led, col_tables))

    # Crisp Front Printed Shroud Panel (tilted smoothly along the sculpted front bevel face: atan2(0.06, 0.72) = 4.76 deg!)
    slope_rad = math.atan2(0.06, h - 0.03)
    mat_sh = make_image_mat(mat_name, tex_file, use_alpha=False, emission_strength=0.05, roughness=0.52)
    att(create_textured_plane(
        name + "_FrontGraphic",
        width=1.08, height=0.57,
        location=(0.0, -0.326, h * 0.48),
        mat=mat_sh, col=col_tables,
        rotation=(slope_rad, 0.0, 0.0)
    ))
    return root, h


def build_two_v_chevron_tables_and_stations(col_tables, col_props):
    mat_white = make_pbr_mat("Mat_V4_White", PALETTE["white"], roughness=0.28, coat=0.25)
    mat_cobalt = make_pbr_mat("Mat_V4_Cobalt", PALETTE["cobalt"], roughness=0.32, coat=0.20)
    mat_navy = make_pbr_mat("Mat_V4_Navy", PALETTE["navy"], roughness=0.36)
    mat_cyan = make_pbr_mat("Mat_V4_Cyan", PALETTE["cyan"], roughness=0.25)
    mat_cyan_glow = make_pbr_mat("Mat_V4_Cyan_Glow", PALETTE["cyan"], roughness=0.20, emission_strength=2.0)
    mat_silver = make_pbr_mat("Mat_V4_Silver", PALETTE["silver"], roughness=0.24, metallic=0.84)
    mat_slate = make_pbr_mat("Mat_V4_DarkMetal", PALETTE["dark_metal"], roughness=0.38, metallic=0.45)
    mat_bin_green = make_pbr_mat("Mat_V4_BinGreen", PALETTE["bin_green"], roughness=0.36)
    mat_bin_blue = make_pbr_mat("Mat_V4_BinBlue", PALETTE["bin_blue"], roughness=0.36)
    mat_bin_orange = make_pbr_mat("Mat_V4_BinOrange", PALETTE["bin_orange"], roughness=0.36)
    mat_sprout = make_pbr_mat("Mat_V4_Sprout", PALETTE["sprout"], roughness=0.45)
    mat_soil = make_pbr_mat("Mat_V4_Soil", PALETTE["soil"], roughness=0.85)
    mat_red_led = make_pbr_mat("Mat_V4_RedLED", PALETTE["red_led"], roughness=0.18, emission_strength=2.4)
    mat_glass_dome = make_pbr_mat("Mat_V4_IoTDome", "#E6F8FF", roughness=0.04, specular=0.75, transmission=0.92, ior=1.48)
    mat_black = make_pbr_mat("Mat_V4_Black", PALETTE["black"], roughness=0.42)

    # ==========================================================================
    # BÀN 1 (LEFT V-CHEVRON ISLAND: X=-1.14, Y=1.48, rot_z = +18 deg) -> TRẠM 1 & TRẠM 4
    # ==========================================================================
    t1_root, th = create_sculpted_v_table("V4_Table_01_Left", (-1.14, 1.48), math.radians(18.0), "v4_table_1_shroud.png", "Mat_V4_Table1", col_tables)

    def att1(obj):
        obj.parent = t1_root
        return obj

    # --- TRẠM 1 (Left half of Table 1: X_local = -0.66..-0.02): MICROMOUSE MAZE + LINE FOLLOWER + LAPTOP ---
    mz_x, mz_y = -0.39, -0.07
    ms = 0.44
    att1(create_box("V4_T1_MazeBase", (ms, ms, 0.014), (mz_x, mz_y, th + 0.007), mat_navy, col_props, bevel=0.002))
    wh = 0.042
    wz = th + 0.014 + wh * 0.5
    hw = ms * 0.5 - 0.008
    for tag, sz, pos in (
        ("N", (ms, 0.012, wh), (mz_x, mz_y + hw, wz)),
        ("S", (ms, 0.012, wh), (mz_x, mz_y - hw, wz)),
        ("W", (0.012, ms, wh), (mz_x - hw, mz_y, wz)),
        ("E", (0.012, ms, wh), (mz_x + hw, mz_y, wz)),
    ):
        att1(create_box(f"V4_T1_Wall_{tag}", sz, pos, mat_white, col_props))
        att1(create_box(f"V4_T1_Rail_{tag}", (sz[0], sz[1], 0.006), (pos[0], pos[1], wz + wh * 0.5 + 0.003), mat_cobalt, col_props))
    for idx, (sz, (dx, dy)) in enumerate((
        ((0.24, 0.010, wh), (-0.06,  0.10)),
        ((0.22, 0.010, wh), ( 0.06, -0.09)),
        ((0.010, 0.20, wh), (-0.10, -0.03)),
        ((0.010, 0.18, wh), ( 0.10,  0.04)),
        ((0.12, 0.010, wh), ( 0.00,  0.00)),
    )):
        att1(create_box(f"V4_T1_InWall_{idx}", sz, (mz_x + dx, mz_y + dy, wz), mat_white, col_props))
        att1(create_box(f"V4_T1_InCap_{idx}",  (sz[0], sz[1], 0.005), (mz_x + dx, mz_y + dy, wz + wh * 0.5 + 0.0025), mat_cyan, col_props))
    # Micromouse Robot (White + Cobalt + Glowing Cyan IR)
    mm_x, mm_y = mz_x - 0.02, mz_y - 0.13
    att1(create_box("V4_T1_MM_Body", (0.064, 0.076, 0.025), (mm_x, mm_y, th + 0.032), mat_cobalt, col_props, bevel=0.006))
    att1(create_box("V4_T1_MM_Top",  (0.050, 0.058, 0.008), (mm_x, mm_y, th + 0.048), mat_white, col_props))
    att1(create_box("V4_T1_MM_IR",   (0.044, 0.010, 0.010), (mm_x, mm_y + 0.038, th + 0.034), mat_cyan_glow, col_props))
    for wx in (-0.036, 0.036):
        att1(create_cylinder(f"V4_T1_MM_W_{wx:.2f}", 0.015, 0.011, (mm_x + wx, mm_y, th + 0.030), mat_black, col_props, rotation=(0, math.pi * 0.5, 0), segments=14))

    # Line Follower Car on clean white/navy track behind maze
    lf_x, lf_y = -0.44, 0.24
    att1(create_box("V4_T1_LinePad",  (0.30, 0.13, 0.005), (lf_x, lf_y, th + 0.0025), mat_white, col_props))
    att1(create_box("V4_T1_LineMark", (0.26, 0.015, 0.002), (lf_x, lf_y, th + 0.006), mat_navy, col_props))
    att1(create_box("V4_T1_LineCar",  (0.105, 0.072, 0.026), (lf_x + 0.02, lf_y, th + 0.026), mat_cobalt, col_props, bevel=0.005))
    att1(create_box("V4_T1_LineGlow", (0.016, 0.062, 0.010), (lf_x - 0.04, lf_y, th + 0.017), mat_cyan_glow, col_props))

    # Brushed-Aluminum Telemetry Laptop
    lp_x, lp_y = -0.10, 0.22
    att1(create_box("V4_T1_LapBase", (0.23, 0.155, 0.010), (lp_x, lp_y, th + 0.005), mat_silver, col_props, rotation=(0, 0, math.radians(8)), bevel=0.002))
    att1(create_box("V4_T1_LapLid",  (0.23, 0.008, 0.145), (lp_x - 0.010, lp_y + 0.072, th + 0.078), mat_silver, col_props, rotation=(math.radians(-16), 0, math.radians(8)), bevel=0.002))
    att1(create_box("V4_T1_LapScr",  (0.21, 0.004, 0.128), (lp_x - 0.008, lp_y + 0.066, th + 0.078), mat_cyan_glow, col_props, rotation=(math.radians(-16), 0, math.radians(8))))

    # --- TRẠM 4 (Right half of Table 1: X_local = +0.06..+0.64): LỒNG ƯƠM IoT + ROBOT ARM 4-DOF + 3 MINI BINS ---
    iot_x, iot_y = 0.16, -0.04
    att1(create_cylinder("V4_T4_IoT_Base", 0.102, 0.052, (iot_x, iot_y, th + 0.026), mat_white, col_props, segments=28))
    att1(create_cylinder("V4_T4_IoT_CyanRing", 0.105, 0.010, (iot_x, iot_y, th + 0.048), mat_cyan_glow, col_props, segments=28))
    att1(create_box("V4_T4_IoT_OLED", (0.054, 0.012, 0.026), (iot_x, iot_y - 0.100, th + 0.025), mat_cobalt, col_props))
    att1(create_cylinder("V4_T4_IoT_Soil", 0.088, 0.014, (iot_x, iot_y, th + 0.054), mat_soil, col_props, segments=24))
    for si, (sx, sy, sh) in enumerate(((0, 0, 0.066), (-0.036, 0.022, 0.056), (0.038, 0.016, 0.058), (-0.020, -0.034, 0.050), (0.028, -0.030, 0.054))):
        att1(create_cylinder(f"V4_T4_Stem_{si}", 0.005, sh, (iot_x + sx, iot_y + sy, th + 0.060 + sh * 0.5), mat_sprout, col_props, segments=8))
        att1(create_box(f"V4_T4_LeafL_{si}", (0.024, 0.012, 0.005), (iot_x + sx - 0.011, iot_y + sy, th + 0.060 + sh), mat_sprout, col_props, rotation=(0, math.radians(-22), 0)))
        att1(create_box(f"V4_T4_LeafR_{si}", (0.024, 0.012, 0.005), (iot_x + sx + 0.011, iot_y + sy, th + 0.060 + sh), mat_sprout, col_props, rotation=(0, math.radians(22), 0)))
    dome_m = bpy.data.meshes.new("V4_T4_GlassDome_Mesh")
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=28, v_segments=16, radius=0.096)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -0.002], context='VERTS')
    bmesh.ops.solidify(bm, geom=list(bm.faces), thickness=0.004)
    bm.to_mesh(dome_m)
    bm.free()
    for p in dome_m.polygons:
        p.use_smooth = True
    dome = bpy.data.objects.new("V4_T4_IoT_GlassDome", dome_m)
    dome.location = (iot_x, iot_y, th + 0.052)
    dome.data.materials.append(mat_glass_dome)
    link_obj(dome, col_props)
    att1(dome)

    # 4-DOF Robot Arm (White + UET Cobalt + Brushed Silver Servos)
    ax, ay = 0.44, 0.10
    att1(create_cylinder("V4_T4_ArmBase", 0.080, 0.032, (ax, ay, th + 0.016), mat_navy, col_props, segments=28))
    att1(create_cylinder("V4_T4_Turret",  0.054, 0.052, (ax, ay, th + 0.058), mat_cobalt, col_props, segments=24))
    att1(create_box("V4_T4_Link1", (0.042, 0.042, 0.20), (ax + 0.010, ay - 0.038, th + 0.162), mat_white, col_props, rotation=(math.radians(24), math.radians(6), 0), bevel=0.006))
    att1(create_cylinder("V4_T4_Elbow", 0.030, 0.064, (ax + 0.022, ay - 0.086, th + 0.252), mat_silver, col_props, rotation=(0, math.pi * 0.5, 0), segments=20))
    att1(create_box("V4_T4_Link2", (0.034, 0.175, 0.034), (ax + 0.034, ay - 0.170, th + 0.232), mat_white, col_props, rotation=(math.radians(-16), 0, math.radians(6)), bevel=0.005))
    att1(create_cylinder("V4_T4_Wrist", 0.022, 0.034, (ax + 0.046, ay - 0.246, th + 0.202), mat_cobalt, col_props, segments=16))
    for gx in (-0.020, 0.020):
        att1(create_box(f"V4_T4_Grip_{gx:.2f}", (0.009, 0.020, 0.054), (ax + 0.046 + gx, ay - 0.248, th + 0.165), mat_silver, col_props))
    att1(create_box("V4_T4_EcoBlock", (0.028, 0.028, 0.028), (ax + 0.046, ay - 0.248, th + 0.146), mat_bin_green, col_props, bevel=0.004))

    # 3 Mini Trash Bins (Green Hữu cơ, Blue Tái chế, Orange Vô cơ)
    for tag, bx, bmat in (("Green", 0.34, mat_bin_green), ("Blue", 0.45, mat_bin_blue), ("Orange", 0.56, mat_bin_orange)):
        att1(create_box(f"V4_T4_Bin_{tag}", (0.080, 0.080, 0.102), (bx, -0.22, th + 0.051), bmat, col_props, bevel=0.005))
        att1(create_box(f"V4_T4_BinRim_{tag}", (0.086, 0.086, 0.011), (bx, -0.22, th + 0.102), mat_white, col_props))

    # ==========================================================================
    # BÀN 2 (RIGHT V-CHEVRON ISLAND: X=+1.14, Y=1.48, rot_z = -18 deg) -> TRẠM 2 & TRẠM 3
    # ==========================================================================
    t2_root, _ = create_sculpted_v_table("V4_Table_02_Right", (1.14, 1.48), math.radians(-18.0), "v4_table_2_shroud.png", "Mat_V4_Table2", col_tables)

    def att2(obj):
        obj.parent = t2_root
        return obj

    # --- TRẠM 2 (Left half of Table 2: X_local = -0.62..-0.02): SLEEK WHITE/COBALT/SILVER STEADY HAND 1.5m ---
    sx, sy = -0.34, -0.02
    att2(create_box("V4_T2_SteadyBase", (0.54, 0.25, 0.048), (sx, sy, th + 0.024), mat_white, col_props, bevel=0.006))
    att2(create_box("V4_T2_SteadyRim",  (0.544, 0.016, 0.018), (sx, sy - 0.120, th + 0.024), mat_cobalt, col_props))
    for px in (-0.22, 0.22):
        att2(create_cylinder(f"V4_T2_Post_{px:.2f}", 0.014, 0.10, (sx + px, sy, th + 0.095), mat_cobalt, col_props, segments=16))
    att2(create_cylinder("V4_T2_AlertLED", 0.024, 0.036, (sx - 0.16, sy - 0.070, th + 0.066), mat_red_led, col_props, segments=20))
    att2(create_cylinder("V4_T2_CyanLED",  0.018, 0.026, (sx - 0.10, sy - 0.070, th + 0.060), mat_cyan_glow, col_props, segments=18))
    att2(create_cylinder("V4_T2_Buzzer",   0.022, 0.026, (sx + 0.16, sy - 0.070, th + 0.061), mat_navy, col_props, segments=20))
    wire_pts = [
        (sx - 0.22, sy, th + 0.135),
        (sx - 0.17, sy, th + 0.315),
        (sx - 0.09, sy, th + 0.165),
        (sx - 0.01, sy, th + 0.365),
        (sx + 0.07, sy, th + 0.185),
        (sx + 0.15, sy, th + 0.325),
        (sx + 0.22, sy, th + 0.135),
    ]
    att2(create_tube_along_points("V4_T2_SilverWire_150cm", wire_pts, 0.0055, mat_silver, col_props, bevel_res=6))
    # Cobalt insulated wand + silver ring
    att2(create_cylinder("V4_T2_WandHandle", 0.012, 0.125, (sx - 0.15, sy - 0.155, th + 0.085), mat_cobalt, col_props, rotation=(math.radians(65), math.radians(-12), 0), segments=16))
    att2(create_cylinder("V4_T2_WandRod",    0.003, 0.080, (sx - 0.15, sy - 0.075, th + 0.135), mat_silver, col_props, rotation=(math.radians(65), math.radians(-12), 0), segments=10))

    # --- TRẠM 3 (Right half of Table 2: X_local = +0.06..+0.64): BLUE-WHITE VISA WHEEL 8NN + LANGxCODE + PASSPORT ---
    wx, wy = 0.22, 0.02
    wr = 0.178
    wzc = th + 0.228
    att2(create_box("V4_T3_WheelBase", (0.22, 0.16, 0.020), (wx, wy, th + 0.010), mat_white, col_props, bevel=0.004))
    for lx in (-0.055, 0.055):
        att2(create_box(f"V4_T3_WheelLeg_{lx:.2f}", (0.020, 0.024, 0.22), (wx + lx, wy + 0.028, th + 0.120), mat_cobalt, col_props, rotation=(0, math.radians(-lx * 80), 0)))
    att2(create_cylinder("V4_T3_WheelDisc", wr - 0.003, 0.014, (wx, wy + 0.006, wzc), mat_white, col_props, rotation=(math.pi * 0.5, 0, 0), segments=36))
    mat_wh = make_image_mat("Mat_V4_VisaWheel", "v4_visa_wheel.png", use_alpha=True, emission_strength=0.07, alpha_cutoff=0.25)
    att2(create_textured_plane("V4_T3_WheelGraphic", wr * 2.0, wr * 2.0, (wx, wy - 0.004, wzc), mat_wh, col_props))
    att2(create_cylinder("V4_T3_WheelHub", 0.014, 0.018, (wx, wy - 0.008, wzc), mat_silver, col_props, rotation=(math.pi * 0.5, 0, 0), segments=18))
    # Cobalt pointer arrow
    pm = bpy.data.meshes.new("V4_T3_Ptr_Mesh")
    bm = bmesh.new()
    bm.faces.new((bm.verts.new((-0.020, 0, 0.042)), bm.verts.new((0.020, 0, 0.042)), bm.verts.new((0, 0, -0.022))))
    bmesh.ops.solidify(bm, geom=list(bm.faces), thickness=0.012)
    bm.to_mesh(pm)
    bm.free()
    ptr = bpy.data.objects.new("V4_T3_WheelPointer", pm)
    ptr.location = (wx, wy - 0.012, wzc + wr + 0.006)
    ptr.data.materials.append(mat_cobalt)
    link_obj(ptr, col_props)
    att2(ptr)

    # Mini Tabletop Board: NGÔN NGỮ THẾ GIỚI × NGÔN NGỮ LẬP TRÌNH (v4_lang_code_board.png)
    lb_x, lb_y = 0.53, 0.08
    lb_w, lb_h = 0.22, 0.296
    lb_rot = (math.radians(-12), 0.0, math.radians(-12))
    att2(create_box("V4_T3_LangFoot", (0.20, 0.10, 0.014), (lb_x, lb_y + 0.01, th + 0.007), mat_cobalt, col_props, rotation=(0, 0, math.radians(-12))))
    att2(create_box("V4_T3_LangBack", (lb_w + 0.014, 0.014, lb_h + 0.014), (lb_x, lb_y + 0.006, th + 0.014 + lb_h * 0.5), mat_white, col_props, rotation=lb_rot, bevel=0.003))
    mat_lc = make_image_mat("Mat_V4_LangCode", "v4_lang_code_board.png", use_alpha=False, emission_strength=0.05)
    att2(create_textured_plane("V4_T3_LangGraphic", lb_w, lb_h, (lb_x - 0.002, lb_y - 0.003, th + 0.014 + lb_h * 0.5), mat_lc, col_props, rotation=lb_rot))

    # Hộ Chiếu 5 Sao Stack + 45 Phonetic Cards + Cobalt Stamp
    att2(create_box("V4_T3_PassStack", (0.115, 0.082, 0.020), (0.52, -0.20, th + 0.010), mat_white, col_props, rotation=(0, 0, math.radians(-10))))
    att2(create_box("V4_T3_PassBand",  (0.117, 0.016, 0.004), (0.52, -0.23, th + 0.021), mat_cobalt, col_props, rotation=(0, 0, math.radians(-10))))
    att2(create_box("V4_T3_45Cards",   (0.075, 0.055, 0.028), (0.35, -0.22, th + 0.014), mat_cyan, col_props, rotation=(0, 0, math.radians(10))))
    att2(create_box("V4_T3_StampPad",  (0.062, 0.048, 0.014), (0.42, -0.11, th + 0.007), mat_cobalt, col_props))
    att2(create_cylinder("V4_T3_StampHandle", 0.013, 0.052, (0.42, -0.11, th + 0.042), mat_silver, col_props, segments=16))


# ==============================================================================
# 5. TRẠM 5 (FRONT RUNWAY + QUADRUPED + INTERIOR QR MONOLITH + FROSTED GIFT CUBE)
#    + ALL 4 REAL BORROWED UET EXHIBITS (CELESTRON, TELECOM 1.95m, EMBEDDED 30, PCB)
# ==============================================================================

def build_tram5_and_borrowed_exhibits(col_tram5, col_exhibits):
    mat_white = make_pbr_mat("Mat_V4_White", PALETTE["white"], roughness=0.26, coat=0.30)
    mat_cobalt = make_pbr_mat("Mat_V4_Cobalt", PALETTE["cobalt"], roughness=0.32, coat=0.22)
    mat_navy = make_pbr_mat("Mat_V4_Navy", PALETTE["navy"], roughness=0.36)
    mat_cyan_led = make_pbr_mat("Mat_V4_Cyan_LED", PALETTE["cyan"], roughness=0.18, emission_strength=2.2)
    mat_silver = make_pbr_mat("Mat_V4_Silver", PALETTE["silver"], roughness=0.22, metallic=0.86)
    mat_slate = make_pbr_mat("Mat_V4_DarkMetal", PALETTE["dark_metal"], roughness=0.38, metallic=0.45)
    mat_black = make_pbr_mat("Mat_V4_Black", PALETTE["black"], roughness=0.40)
    mat_cel_org = make_pbr_mat("Mat_V4_CelOrange", PALETTE["cel_orange"], roughness=0.34)
    mat_signal = make_pbr_mat("Mat_V4_SignalCyan", PALETTE["cyan"], roughness=0.16, emission_strength=0.60, alpha=0.46)
    mat_frosted = make_pbr_mat("Mat_V4_FrostedAcrylic", PALETTE["off_white"], roughness=0.22, specular=0.55, alpha=0.86)
    mat_yellow = make_pbr_mat("Mat_V4_YellowCap", PALETTE["yellow_cap"], roughness=0.35)
    mat_bin_green = make_pbr_mat("Mat_V4_BinGreen", PALETTE["bin_green"], roughness=0.36)

    # --- A. TRẠM 5 FRONT KINETIC ROBOT RUNWAY (v4_robot_runway.png, 1.60m x 0.72m) + QUADRUPED ---
    ry = 0.36
    create_box("V4_RobotRunway_Pad", (1.62, 0.74, 0.008), (0.0, ry, PLINTH_Z + 0.004), mat_cobalt, col_tram5, bevel=0.002)
    mat_rmat = make_image_mat("Mat_V4_RobotRunway", "v4_robot_runway.png", use_alpha=False, emission_strength=0.05)
    create_floor_textured_plane("V4_RobotRunway_Graphic", 1.60, 0.72, (0.0, ry, PLINTH_Z + 0.0085), mat_rmat, col_tram5)

    # Sleek White-and-Cobalt Quadruped Spider Robot greeting visitors in the open center atrium!
    qx, qy, qz0 = 0.0, ry, PLINTH_Z + 0.009
    create_box("V4_Quad_Chassis", (0.18, 0.24, 0.068), (qx, qy, qz0 + 0.125), mat_white, col_tram5, bevel=0.014)
    create_box("V4_Quad_CobaltTrim", (0.186, 0.060, 0.026), (qx, qy, qz0 + 0.135), mat_cobalt, col_tram5)
    create_box("V4_Quad_CyanVisor",  (0.125, 0.016, 0.026), (qx, qy - 0.122, qz0 + 0.130), mat_cyan_led, col_tram5)
    for lx in (-1.0, 1.0):
        for ly in (-0.085, 0.085):
            create_box(f"V4_Quad_Femur_{lx:.0f}_{ly:.2f}", (0.11, 0.026, 0.026), (qx + lx * 0.13, qy + ly, qz0 + 0.125), mat_navy, col_tram5, rotation=(0, math.radians(lx * 18), math.radians(-lx * ly * 180)))
            create_cylinder(f"V4_Quad_Joint_{lx:.0f}_{ly:.2f}", 0.018, 0.032, (qx + lx * 0.175, qy + ly * 1.18, qz0 + 0.115), mat_silver, col_tram5, segments=14)
            create_box(f"V4_Quad_Tibia_{lx:.0f}_{ly:.2f}", (0.022, 0.022, 0.118), (qx + lx * 0.185, qy + ly * 1.24, qz0 + 0.059), mat_cobalt, col_tram5, rotation=(0, math.radians(-lx * 10), 0))

    # --- B. INTERIOR-RIGHT 5-STATION QR MONOLITH (X=+1.86, Y=0.72, rot=-28 deg, 100% INSIDE 5x3m & UNCLIPPED IN POV!) ---
    qr_root = bpy.data.objects.new("V4_QR_Monolith_Root", None)
    qr_root.location = (1.86, 0.72, PLINTH_Z)
    qr_root.rotation_euler = (0.0, 0.0, math.radians(-28.0))
    link_obj(qr_root, col_tram5)

    def att_qr(obj):
        obj.parent = qr_root
        return obj

    # Sleek tapered white architectural monolith (0.68m x 0.12m x 2.00m) with cobalt core & glowing cyan edge slits
    att_qr(create_box("V4_QR_Base", (0.72, 0.30, 0.042), (0, 0, 0.021), mat_white, col_tram5, bevel=0.008))
    att_qr(create_box("V4_QR_MonolithBody", (0.68, 0.11, 1.96), (0, 0.02, 1.00), mat_white, col_tram5, bevel=0.012))
    for sx in (-0.345, 0.345):
        att_qr(create_box(f"V4_QR_CyanSlit_{sx:.2f}", (0.012, 0.024, 1.88), (sx, -0.02, 1.00), mat_cyan_led, col_tram5))
    mat_qr = make_image_mat("Mat_V4_QR_Totem", "v4_qr_totem.png", use_alpha=False, emission_strength=0.04, roughness=0.52)
    att_qr(create_textured_plane("V4_QR_FrontGraphic", 0.64, 1.60, (0, -0.038, 1.12), mat_qr, col_tram5))

    # --- C. HỘP QUÀ KHÔNG GIAN — FROSTED WHITE & COBALT CUBE AT CENTER-REAR APEX OF V-CHEVRON AISLE! ---
    # Placed cleanly at X=0.00, Y=2.28 -> ZERO collision with Table 1 (X<=-0.35) & Table 2 (X>=+0.35),
    # heroically visible right down the sunlit center aisle in v4_01, v4_02, and v4_03!
    gc_x, gc_y = 0.00, 2.28
    gc_s = 0.54
    create_box("V4_GiftCube_Pedestal", (gc_s + 0.08, gc_s + 0.08, 0.04), (gc_x, gc_y, PLINTH_Z + 0.02), mat_white, col_tram5, bevel=0.006)
    gc_z0 = PLINTH_Z + 0.04
    create_box("V4_GiftCube_Body", (gc_s, gc_s, gc_s), (gc_x, gc_y, gc_z0 + gc_s * 0.5), mat_frosted, col_tram5, bevel=0.016)
    create_box("V4_GiftCube_Lid",  (gc_s + 0.025, gc_s + 0.025, 0.068), (gc_x, gc_y, gc_z0 + gc_s + 0.032), mat_cobalt, col_tram5, bevel=0.012)
    create_box("V4_GiftCube_CyanHalo", (gc_s + 0.018, gc_s + 0.018, 0.014), (gc_x, gc_y, gc_z0 + gc_s - 0.004), mat_cyan_led, col_tram5)
    mat_gc = make_image_mat("Mat_V4_GiftCube", "v4_gift_cube.png", use_alpha=False, emission_strength=0.04, contrast=0.12)
    create_textured_plane("V4_GiftCube_Front", gc_s - 0.04, gc_s - 0.04, (gc_x, gc_y - gc_s * 0.5 - 0.004, gc_z0 + gc_s * 0.5), mat_gc, col_tram5)

    # --- D. 2 LOW INTERIOR MUSEUM PEDESTALS (<1.18m, NEVER BLOCKING BACKDROP!) ---
    # 1. Mô hình Nhúng LCD 30 (rear-left X=-1.98, Y=2.40, rot=+24 deg)
    em_root = bpy.data.objects.new("V4_Exhibit_Embedded_Root", None)
    em_root.location = (-1.98, 2.40, PLINTH_Z)
    em_root.rotation_euler = (0.0, 0.0, math.radians(24.0))
    link_obj(em_root, col_exhibits)

    def att_em(obj):
        obj.parent = em_root
        return obj

    att_em(create_box("V4_Em_Pedestal", (0.56, 0.36, 0.72), (0, 0.04, 0.36), mat_white, col_exhibits, bevel=0.012))
    att_em(create_box("V4_Em_PedAccent", (0.564, 0.014, 0.018), (0, -0.14, 0.68), mat_cobalt, col_exhibits))

    # Dedicated tilt pivot so chassis, LCD graphic, knobs & side conduits align with zero Z-fighting!
    em_piv = bpy.data.objects.new("V4_Em_TiltPivot", None)
    em_piv.location = (0, 0.02, 0.94)
    em_piv.rotation_euler = (math.radians(-20.0), 0.0, 0.0)
    em_piv.parent = em_root
    link_obj(em_piv, col_exhibits)

    def att_emp(obj):
        obj.parent = em_piv
        return obj

    att_emp(create_box("V4_Em_Chassis", (0.52, 0.09, 0.405), (0, 0.0, 0.0), mat_cobalt, col_exhibits, bevel=0.008))
    mat_em = make_image_mat("Mat_V4_Embedded30", "v4_embedded_uet30.png", use_alpha=False, emission_strength=0.06)
    att_emp(create_textured_plane("V4_Em_Graphic", 0.50, 0.388, (0, -0.048, 0.0), mat_em, col_exhibits))
    for ki, (kx, km) in enumerate(((-0.085, mat_navy), (0.01, mat_cyan_led), (0.105, mat_cobalt))):
        att_emp(create_cylinder(f"V4_Em_Knob_{ki}", 0.020, 0.018, (kx, -0.056, -0.085), km, col_exhibits, rotation=(math.pi * 0.5, 0, 0), segments=16))
    for ci, cz in enumerate((-0.11, -0.035, 0.04, 0.115)):
        att_emp(create_cylinder(f"V4_Em_Cond_{ci}", 0.016, 0.046, (-0.28, 0.0, cz), mat_white, col_exhibits, rotation=(0, math.pi * 0.5, 0), segments=12))

    # 2. Sơ đồ Mạch điện PCB (rear-right X=+1.94, Y=2.46, rot=-20 deg — cleanly behind Gift Cube!)
    pcb_root = bpy.data.objects.new("V4_Exhibit_PCB_Root", None)
    pcb_root.location = (1.94, 2.46, PLINTH_Z)
    pcb_root.rotation_euler = (0.0, 0.0, math.radians(-20.0))
    link_obj(pcb_root, col_exhibits)

    def att_pcb(obj):
        obj.parent = pcb_root
        return obj

    att_pcb(create_box("V4_PCB_Pedestal", (0.54, 0.34, 0.68), (0, 0.04, 0.34), mat_white, col_exhibits, bevel=0.012))
    att_pcb(create_box("V4_PCB_PedAccent", (0.544, 0.014, 0.018), (0, -0.13, 0.64), mat_cobalt, col_exhibits))

    pcb_piv = bpy.data.objects.new("V4_PCB_TiltPivot", None)
    pcb_piv.location = (0, 0.02, 0.94)
    pcb_piv.rotation_euler = (math.radians(-20.0), 0.0, 0.0)
    pcb_piv.parent = pcb_root
    link_obj(pcb_piv, col_exhibits)

    def att_pcbp(obj):
        obj.parent = pcb_piv
        return obj

    att_pcbp(create_box("V4_PCB_Frame", (0.50, 0.036, 0.50), (0, 0.0, 0.0), mat_white, col_exhibits, bevel=0.005))
    mat_pcb = make_image_mat("Mat_V4_PCB", "v4_pcb_board_uet.png", use_alpha=False, emission_strength=0.05)
    att_pcbp(create_textured_plane("V4_PCB_Graphic", 0.47, 0.47, (0, -0.021, 0.0), mat_pcb, col_exhibits))
    att_pcbp(create_box("V4_PCB_YelCap", (0.046, 0.022, 0.072), (-0.145, -0.030, -0.130), mat_yellow, col_exhibits, bevel=0.004))
    att_pcbp(create_box("V4_PCB_Relay",  (0.048, 0.024, 0.048), (-0.145, -0.030, -0.012), mat_black, col_exhibits))

    # --- E. EXTERIOR RIGHT-FLANK EXHIBIT 1: KÍNH THIÊN VĂN CELESTRON (~1.35m, X=+2.90, Y=0.42) ---
    cel_root = bpy.data.objects.new("V4_Exhibit_Celestron_Root", None)
    cel_root.location = (2.90, 0.42, 0.0)
    cel_root.rotation_euler = (0.0, 0.0, math.radians(-58.0))
    link_obj(cel_root, col_exhibits)

    def att_cel(obj):
        if obj:
            obj.parent = cel_root
        return obj

    # Sculptural circular White & Cobalt museum pad
    att_cel(create_cylinder("V4_Cel_Pad", 0.42, 0.036, (0, 0, 0.018), mat_white, col_exhibits, segments=36))
    att_cel(create_cylinder("V4_Cel_PadRing", 0.43, 0.012, (0, 0, 0.028), mat_cobalt, col_exhibits, segments=36))
    hub_z = 1.04
    att_cel(create_cylinder("V4_Cel_Hub", 0.046, 0.062, (0, 0, hub_z), mat_black, col_exhibits, segments=20))
    for li, ang_deg in enumerate((90, 210, 330)):
        ang = math.radians(ang_deg)
        p_foot = (0.33 * math.cos(ang), 0.33 * math.sin(ang), 0.036)
        p_hub = (0.036 * math.cos(ang), 0.036 * math.sin(ang), hub_z)
        att_cel(create_strut_between(f"V4_Cel_Leg_{li}", p_foot, p_hub, 0.013, mat_black, col_exhibits, segments=12))
        p_tr = (0.14 * math.cos(ang), 0.14 * math.sin(ang), 0.62)
        att_cel(create_strut_between(f"V4_Cel_Spread_{li}", (0, 0, 0.62), p_tr, 0.006, mat_black, col_exhibits))
    att_cel(create_cylinder("V4_Cel_Tray", 0.11, 0.012, (0, 0, 0.62), mat_black, col_exhibits, segments=3))
    att_cel(create_cylinder("V4_Cel_Neck", 0.030, 0.092, (0, 0, hub_z + 0.072), mat_black, col_exhibits, segments=18))
    att_cel(create_cylinder("V4_Cel_OrgRing", 0.021, 0.066, (0, 0, hub_z + 0.122), mat_cel_org, col_exhibits, rotation=(0, math.pi * 0.5, 0), segments=18))

    ota = bpy.data.objects.new("V4_Cel_OTA_Pivot", None)
    ota.location = (0, 0, hub_z + 0.142)
    ota.rotation_euler = (math.radians(34.0), 0.0, 0.0)
    ota.parent = cel_root
    link_obj(ota, col_exhibits)
    for obj in (
        create_cylinder("V4_Cel_Tube", 0.042, 0.66, (0, -0.02, 0), mat_silver, col_exhibits, rotation=(math.pi * 0.5, 0, 0), segments=28),
        create_cylinder("V4_Cel_DewShield", 0.052, 0.14, (0, -0.39, 0), mat_silver, col_exhibits, rotation=(math.pi * 0.5, 0, 0), segments=28, radius2=0.048),
        create_cylinder("V4_Cel_Collar", 0.049, 0.024, (0, -0.315, 0), mat_black, col_exhibits, rotation=(math.pi * 0.5, 0, 0), segments=24),
        create_cylinder("V4_Cel_Finder", 0.014, 0.11, (0, 0.06, 0.080), mat_black, col_exhibits, rotation=(math.pi * 0.5, 0, 0), segments=16),
        create_cylinder("V4_Cel_Focuser", 0.036, 0.11, (0, 0.35, 0), mat_black, col_exhibits, rotation=(math.pi * 0.5, 0, 0), segments=20, radius2=0.022),
        create_cylinder("V4_Cel_Eyepiece", 0.016, 0.065, (0, 0.42, 0.032), mat_black, col_exhibits, rotation=(math.radians(-20), 0, 0), segments=16),
    ):
        obj.parent = ota

    # --- F. EXTERIOR RIGHT-FLANK EXHIBIT 2: TRẠM VIỄN THÔNG (~1.95m, X=+2.96, Y=1.88) ---
    tt_root = bpy.data.objects.new("V4_Exhibit_Telecom_Root", None)
    tt_root.location = (2.96, 1.88, 0.0)
    tt_root.rotation_euler = (0.0, 0.0, math.radians(-16.0))
    link_obj(tt_root, col_exhibits)

    def att_tt(obj):
        if obj:
            obj.parent = tt_root
        return obj

    # Crisp White & Cobalt architectural tower base + slender brushed-aluminum/white 4-tier X-lattice!
    att_tt(create_box("V4_TT_Base", (0.56, 0.56, 0.044), (0, 0, 0.022), mat_white, col_exhibits, bevel=0.008))
    att_tt(create_box("V4_TT_BaseTrim", (0.57, 0.57, 0.012), (0, 0, 0.036), mat_cobalt, col_exhibits))
    att_tt(create_box("V4_TT_CtrlBox", (0.14, 0.14, 0.085), (-0.15, -0.15, 0.086), mat_cobalt, col_exhibits, bevel=0.005))

    z_bot, z_top = 0.044, 1.56
    w_bot, w_top = 0.195, 0.054
    corners = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    for ci, (sx, sy) in enumerate(corners):
        att_tt(create_strut_between(f"V4_TT_Leg_{ci}", (sx * w_bot, sy * w_bot, z_bot), (sx * w_top, sy * w_top, z_top), 0.011, mat_silver, col_exhibits))

    tiers = [0.044, 0.42, 0.80, 1.18, 1.56]
    def rpts_at(z):
        t = (z - z_bot) / (z_top - z_bot)
        w = w_bot + (w_top - w_bot) * t
        return [(sx * w, sy * w, z) for (sx, sy) in corners]

    for ti in range(4):
        pa, pb = rpts_at(tiers[ti]), rpts_at(tiers[ti + 1])
        for fi in range(4):
            nxt = (fi + 1) % 4
            att_tt(create_strut_between(f"V4_TT_Ring_{ti}_{fi}", pb[fi], pb[nxt], 0.007, mat_cobalt, col_exhibits, segments=8))
            att_tt(create_strut_between(f"V4_TT_X1_{ti}_{fi}", pa[fi], pb[nxt], 0.0055, mat_white, col_exhibits, segments=8))
            att_tt(create_strut_between(f"V4_TT_X2_{ti}_{fi}", pa[nxt], pb[fi], 0.0055, mat_silver, col_exhibits, segments=8))

    att_tt(create_box("V4_TT_TopCap", (0.14, 0.14, 0.035), (0, 0, 1.58), mat_cobalt, col_exhibits))
    att_tt(create_cylinder("V4_TT_Mast", 0.012, 0.42, (0, 0, 1.77), mat_silver, col_exhibits, segments=12))
    att_tt(create_cylinder("V4_TT_TopDish", 0.074, 0.018, (0, -0.02, 1.90), mat_white, col_exhibits, rotation=(math.pi * 0.5, 0, 0), segments=24))
    for sx in (-0.11, 0.11):
        att_tt(create_cylinder(f"V4_TT_SideDish_{sx:.2f}", 0.078, 0.014, (sx, -0.035, 1.65), mat_cobalt, col_exhibits, rotation=(math.pi * 0.5, 0, math.radians(-sx * 180)), segments=24))
    # Translucent Glacier Ice Cyan signal-wave fan wings!
    att_tt(create_box("V4_TT_WaveBar", (0.48, 0.012, 0.072), (0, -0.01, 1.76), mat_signal, col_exhibits))
    for sgn in (-1.0, 1.0):
        for ai, (r_in, r_out) in enumerate(((0.18, 0.25), (0.27, 0.34))):
            wm = bpy.data.meshes.new(f"V4_TT_Wave_{sgn:.0f}_{ai}_Mesh")
            bm = bmesh.new()
            iv, ov = [], []
            for k in range(11):
                a = math.radians(-38 + 76 * k / 10)
                iv.append(bm.verts.new((sgn * r_in * math.cos(a), 0, r_in * math.sin(a))))
                ov.append(bm.verts.new((sgn * r_out * math.cos(a), 0, r_out * math.sin(a))))
            for k in range(10):
                bm.faces.new((iv[k], ov[k], ov[k + 1], iv[k + 1]))
            bmesh.ops.solidify(bm, geom=list(bm.faces), thickness=0.008)
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
            bm.to_mesh(wm)
            bm.free()
            wobj = bpy.data.objects.new(f"V4_TT_SignalWing_{sgn:.0f}_{ai}", wm)
            wobj.location = (0, -0.01, 1.76)
            wobj.data.materials.append(mat_signal)
            link_obj(wobj, col_exhibits)
            att_tt(wobj)


# ==============================================================================
# 6. REIMAGINED 3D WALK-IN SCULPTURAL PHOTOBOOTH ("ONE UET HORIZON PORTAL")
#    Faceted Origami White & Cobalt Tunnel + Integrated Bench + Glowing Cyan Arch!
# ==============================================================================

def build_3d_walkin_photobooth(col_photo):
    mat_white = make_pbr_mat("Mat_V4_White", PALETTE["white"], roughness=0.26, coat=0.28)
    mat_cobalt = make_pbr_mat("Mat_V4_Cobalt", PALETTE["cobalt"], roughness=0.32, coat=0.22)
    mat_cyan_led = make_pbr_mat("Mat_V4_Cyan_LED", PALETTE["cyan"], roughness=0.18, emission_strength=2.6)
    mat_silver = make_pbr_mat("Mat_V4_Silver", PALETTE["silver"], roughness=0.26, metallic=0.82)

    pb_root = bpy.data.objects.new("V4_Photobooth_HorizonPortal_Root", None)
    pb_root.location = (-4.05, 1.65, 0.0)
    pb_root.rotation_euler = (0.0, 0.0, math.radians(16.0))
    link_obj(pb_root, col_photo)

    def att(obj):
        obj.parent = pb_root
        return obj

    # Base crisp rectangular gallery slab
    att(create_box("PB_Floor_Plinth", (1.96, 1.30, 0.055), (0, 0, 0.0275), mat_white, col_photo, bevel=0.012))
    att(create_box("PB_Floor_CyanTrim", (1.98, 1.32, 0.012), (0, 0, 0.016), mat_cyan_led, col_photo, bevel=0.004))

    # Crisp Rectangular 3D Walk-In Box-Portal Tunnel (straight vertical walls + crisp flat top + subtle 0.12m top chamfer!)
    outer_prof = [
        (-0.94, 0.055), (-0.94, 2.22), (-0.82, 2.34),
        ( 0.82, 2.34),  ( 0.94, 2.22), ( 0.94, 0.055)
    ]
    inner_prof = [
        (-0.74, 0.055), (-0.74, 2.04), (-0.64, 2.14),
        ( 0.64, 2.14),  ( 0.74, 2.04), ( 0.74, 0.055)
    ]
    # 3 stepped nested rectangular portal frames along Y (-0.56 front, 0.00 mid, +0.56 back)
    y_slices = [-0.56, 0.00, 0.56]
    scales   = [1.00, 1.03, 0.98]

    mesh = bpy.data.meshes.new("PB_Rect_Portal_Mesh")
    bm = bmesh.new()

    o_rings = []
    i_rings = []
    for ys, sc in zip(y_slices, scales):
        o_r = [bm.verts.new((x * sc, ys, max(0.055, z))) for (x, z) in outer_prof]
        i_r = [bm.verts.new((x, ys, max(0.055, z))) for (x, z) in inner_prof]
        o_rings.append(o_r)
        i_rings.append(i_r)

    n_p = len(outer_prof)
    for si in range(len(y_slices) - 1):
        for k in range(n_p - 1):
            # Outer White crisp rectangular slabs
            bm.faces.new((o_rings[si][k], o_rings[si + 1][k], o_rings[si + 1][k + 1], o_rings[si][k + 1])).material_index = 0
            # Inner UET Royal Cobalt Blue architectural portal interior!
            bm.faces.new((i_rings[si][k], i_rings[si][k + 1], i_rings[si + 1][k + 1], i_rings[si + 1][k])).material_index = 1

    for k in range(n_p - 1):
        bm.faces.new((i_rings[0][k], o_rings[0][k], o_rings[0][k + 1], i_rings[0][k + 1])).material_index = 0
        bm.faces.new((o_rings[-1][k], i_rings[-1][k], i_rings[-1][k + 1], o_rings[-1][k + 1])).material_index = 0

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()

    tunnel = bpy.data.objects.new("PB_Rect_Portal", mesh)
    tunnel.data.materials.append(mat_white)
    tunnel.data.materials.append(mat_cobalt)
    link_obj(tunnel, col_photo)
    att(tunnel)

    # Crisp linear Glacier Ice Cyan portal light-frames hugging the rectangular interior!
    for ys in (-0.562, 0.00):
        led_pts = [(x, ys, z) for (x, z) in inner_prof]
        att(create_tube_along_points(f"PB_CyanPortal_{ys:.2f}", led_pts, 0.010, mat_cyan_led, col_photo, bevel_res=4, poly=True))

    # Integrated Sculptural Seating Podium inside the portal (Z = 0.42m, white base + cobalt cushion!)
    att(create_box("PB_Seat_BackBase",    (1.44, 0.44, 0.34), (0.0, 0.24, 0.225), mat_white, col_photo, bevel=0.012))
    att(create_box("PB_Seat_BackCushion", (1.40, 0.40, 0.055), (0.0, 0.23, 0.415), mat_cobalt, col_photo, bevel=0.012))
    for sx in (-0.56, 0.56):
        att(create_box(f"PB_Seat_Wing_{sx:.2f}", (0.30, 0.42, 0.34), (sx, -0.14, 0.225), mat_white, col_photo, bevel=0.010))
        att(create_box(f"PB_Seat_WingCush_{sx:.2f}", (0.28, 0.38, 0.052), (sx, -0.14, 0.412), mat_cobalt, col_photo, bevel=0.010))

    # Crisp Flush Rectangular Photobooth Back Wall (100% inside rear portal bounds — ZERO protrusion!)
    mat_pb_back = make_image_mat("Mat_V4_PB_Back", "v4_photobooth_back.png", use_alpha=False, emission_strength=0.05, contrast=0.10)
    att(create_box("PB_BackPanel_Core", (1.46, 0.036, 2.06), (0.0, 0.558, 1.085), mat_white, col_photo, bevel=0.005))
    att(create_textured_plane("PB_BackPanel_Graphic", 1.38, 1.72, (0.0, 0.536, 1.28), mat_pb_back, col_photo))

    # Sleek Floating 3D Crown Badge Bar centered on top of rectangular Photobooth ("ONE UET • 2027")
    att(create_box("PB_Crown_Bar", (0.94, 0.07, 0.14), (0.0, -0.56, 2.41), mat_cobalt, col_photo, bevel=0.010))
    att(create_box("PB_Crown_CyanLine", (0.88, 0.02, 0.016), (0.0, -0.60, 2.345), mat_cyan_led, col_photo))
    txt_curve = bpy.data.curves.new(type="FONT", name="PB_3DText_Curve")
    txt_curve.body = "ONE UET • 2027"
    txt_curve.align_x = 'CENTER'
    txt_curve.align_y = 'CENTER'
    txt_curve.size = 0.088
    txt_curve.extrude = 0.014
    txt_curve.bevel_depth = 0.002
    txt_obj = bpy.data.objects.new("PB_Crown_3DText", txt_curve)
    txt_obj.location = (0.0, -0.602, 2.415)
    txt_obj.rotation_euler = (math.pi * 0.5, 0.0, 0.0)
    txt_obj.data.materials.append(mat_white)
    link_obj(txt_obj, col_photo)
    att(txt_obj)


# ==============================================================================
# 7. FLOATING ACRYLIC MERCH PLINTH — "ONE UET ARCHITECTURAL CAPSULE 2027" (6 3D MERCH ITEMS!)
# ==============================================================================

def build_merch_capsule_plinth(col_merch):
    mat_white = make_pbr_mat("Mat_V4_White", PALETTE["white"], roughness=0.26, coat=0.30)
    mat_canvas = make_pbr_mat("Mat_V4_Canvas", "#F8FAFC", roughness=0.84, specular=0.10, bump_scale=160.0, bump_strength=0.07)
    mat_cobalt = make_pbr_mat("Mat_V4_Cobalt", PALETTE["cobalt"], roughness=0.28, metallic=0.16, coat=0.28)
    mat_navy = make_pbr_mat("Mat_V4_Navy", PALETTE["navy"], roughness=0.36)
    mat_cyan_led = make_pbr_mat("Mat_V4_Cyan_LED", PALETTE["cyan"], roughness=0.16, emission_strength=8.5)
    mat_silver = make_pbr_mat("Mat_V4_Silver", PALETTE["silver"], roughness=0.20, metallic=0.90)
    mat_frosted = make_pbr_mat("Mat_V4_FrostedPlinth", "#F2F7FC", roughness=0.24, specular=0.55, transmission=0.68, ior=1.49)
    mat_clear_acr = make_pbr_mat("Mat_V4_ClearAcrylic", "#EAF6FF", roughness=0.05, specular=0.75, transmission=0.90, ior=1.49)
    mat_gold_pin = make_pbr_mat("Mat_V4_SV5TGold", PALETTE["sv5t_gold"], roughness=0.25, metallic=0.75)

    mp_root = bpy.data.objects.new("V4_Merch_Capsule_Plinth_Root", None)
    mp_root.location = (-4.20, -0.18, 0.0)
    mp_root.rotation_euler = (0.0, 0.0, math.radians(14.0))
    link_obj(mp_root, col_merch)

    def att(obj):
        if obj:
            obj.parent = mp_root
        return obj

    # Floating Gallery Plinth (2.00m x 0.78m x 0.85m)
    att(create_box("MP_Recessed_Foot", (1.68, 0.56, 0.10), (0, 0, 0.05), mat_navy, col_merch, bevel=0.008))
    att(create_box("MP_Float_CyanGlow", (1.72, 0.60, 0.016), (0, 0, 0.104), mat_cyan_led, col_merch))
    att(create_box("MP_Frosted_Body", (2.00, 0.78, 0.72), (0, 0, 0.46), mat_frosted, col_merch, bevel=0.016))
    att(create_box("MP_Glass_TopDeck", (2.02, 0.80, 0.026), (0, 0, 0.833), mat_clear_acr, col_merch, bevel=0.006))
    # Recessed UET Royal Cobalt Blue Gallery Runner Mat + Brushed Silver Trim on deck for razor-sharp contrast!
    mat_cobalt_velvet = make_pbr_mat("Mat_V4_Cobalt_Velvet", PALETTE["cobalt"], roughness=0.68, specular=0.18)
    att(create_box("MP_Cobalt_GalleryTrim", (1.88, 0.64, 0.008), (0, 0, 0.849), mat_silver, col_merch, bevel=0.002))
    att(create_box("MP_Cobalt_GalleryMat",  (1.85, 0.61, 0.010), (0, 0, 0.852), mat_cobalt_velvet, col_merch, bevel=0.003))
    # Minimal 3D signage bar on front face of plinth
    att(create_box("MP_Front_BadgeBar", (0.76, 0.014, 0.062), (0.0, -0.395, 0.74), mat_cobalt, col_merch, bevel=0.004))
    mp_txt = bpy.data.curves.new(type="FONT", name="MP_FrontText_Curve")
    mp_txt.body = "ONE UET CAPSULE • 2027"
    mp_txt.align_x = 'CENTER'
    mp_txt.align_y = 'CENTER'
    mp_txt.size = 0.042
    mp_txt.extrude = 0.005
    mp_tobj = bpy.data.objects.new("MP_Front_3DText", mp_txt)
    mp_tobj.location = (0.0, -0.405, 0.742)
    mp_tobj.rotation_euler = (math.pi * 0.5, 0.0, 0.0)
    mp_tobj.data.materials.append(mat_white)
    link_obj(mp_tobj, col_merch)
    att(mp_tobj)

    deck_z = 0.858

    # --- MERCH 1: UET BLUEPRINT CANVAS TOTE BAG (X_local = -0.72, Y = 0.06) ---
    tx, ty = -0.72, 0.06
    att(create_box("M1_Tote_Riser", (0.36, 0.20, 0.032), (tx, ty, deck_z + 0.016), mat_navy, col_merch, bevel=0.004))
    tz0 = deck_z + 0.032
    tote_piv = bpy.data.objects.new("M1_Tote_Pivot", None)
    tote_piv.location = (tx, ty, tz0)
    tote_piv.rotation_euler = (0, 0, math.radians(8))
    tote_piv.parent = mp_root
    link_obj(tote_piv, col_merch)
    for obj in (
        create_box("M1_Tote_Body", (0.32, 0.11, 0.35), (0, 0, 0.175), mat_canvas, col_merch, bevel=0.014),
        create_box("M1_Tote_CobaltBase", (0.324, 0.114, 0.075), (0, 0, 0.038), mat_cobalt, col_merch, bevel=0.010),
        create_textured_plane("M1_Tote_Graphic", 0.285, 0.285, (0, -0.058, 0.198), make_image_mat("Mat_V4_MerchTote", "v4_merch_tote.png", use_alpha=False, emission_strength=0.0, roughness=0.88, contrast=0.28, brightness=-0.06, saturation=1.30, bump_scale=160.0, bump_strength=0.06), col_merch),
    ):
        obj.parent = tote_piv
    for sy_off in (-0.032, 0.032):
        s_pts = [
            (-0.085, sy_off, 0.34),
            (-0.075, sy_off, 0.49),
            ( 0.000, sy_off, 0.53),
            ( 0.075, sy_off, 0.49),
            ( 0.085, sy_off, 0.34),
        ]
        sp = create_tube_along_points(f"M1_Tote_Strap_{sy_off:.3f}", s_pts, 0.009, mat_cobalt, col_merch, bevel_res=5)
        sp.parent = tote_piv

    # --- MERCH 2: UET COBALT TECH TUMBLER (X_local = -0.35, Y = -0.06) ---
    bx, by = -0.35, -0.06
    att(create_cylinder("M2_Tumbler_Riser", 0.072, 0.06, (bx, by, deck_z + 0.03), mat_clear_acr, col_merch, segments=28))
    bz0 = deck_z + 0.06
    att(create_cylinder("M2_Tumbler_Base", 0.042, 0.032, (bx, by, bz0 + 0.016), mat_silver, col_merch, segments=32, radius2=0.045))
    # Cylindrical cobalt tumbler body with clean cylindrical UV wrap of v4_merch_tumbler.png
    t_mesh = bpy.data.meshes.new("M2_Tumbler_Body_Mesh")
    bm = bmesh.new()
    segs = 36
    r_tum, h_tum = 0.045, 0.195
    bot_v = [bm.verts.new((r_tum * math.cos(2 * math.pi * k / segs), r_tum * math.sin(2 * math.pi * k / segs), 0.0)) for k in range(segs)]
    top_v = [bm.verts.new((r_tum * math.cos(2 * math.pi * k / segs), r_tum * math.sin(2 * math.pi * k / segs), h_tum)) for k in range(segs)]
    uv_l = bm.loops.layers.uv.new("UVMap")
    for k in range(segs):
        nk = (k + 1) % segs
        f = bm.faces.new((bot_v[k], bot_v[nk], top_v[nk], top_v[k]))
        u0, u1 = k / segs, (k + 1) / segs
        for lp, uv in zip(f.loops, ((u0, 0.0), (u1, 0.0), (u1, 1.0), (u0, 1.0))):
            lp[uv_l].uv = uv
    bm.to_mesh(t_mesh)
    bm.free()
    for p in t_mesh.polygons:
        p.use_smooth = True
    tum = bpy.data.objects.new("M2_Tumbler_Body", t_mesh)
    tum.location = (bx, by, bz0 + 0.032)
    tum.rotation_euler = (0, 0, math.radians(78))
    tum.data.materials.append(make_image_mat("Mat_V4_MerchTumbler", "v4_merch_tumbler.png", use_alpha=False, emission_strength=0.04, roughness=0.35))
    link_obj(tum, col_merch)
    att(tum)
    att(create_cylinder("M2_Tumbler_Lid", 0.046, 0.034, (bx, by, bz0 + 0.242), mat_silver, col_merch, segments=32))
    att(create_cylinder("M2_Tumbler_CapBand", 0.0465, 0.008, (bx, by, bz0 + 0.228), mat_cyan_led, col_merch, segments=32))

    # --- MERCH 3: UET MINIMALIST ENGINEER CAP (X_local = -0.02, Y = 0.04) ---
    cx, cy = -0.02, 0.04
    att(create_cylinder("M3_Cap_Stand", 0.065, 0.10, (cx, cy, deck_z + 0.05), mat_clear_acr, col_merch, segments=28))
    cz0 = deck_z + 0.10
    # 6-Panel sculpted hemisphere cap crown
    cap_m = bpy.data.meshes.new("M3_Cap_Crown_Mesh")
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=28, v_segments=16, radius=0.105)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -0.002], context='VERTS')
    bmesh.ops.scale(bm, vec=(0.94, 1.06, 0.96), verts=bm.verts)
    bm.to_mesh(cap_m)
    bm.free()
    for p in cap_m.polygons:
        p.use_smooth = True
    cap_obj = bpy.data.objects.new("M3_Cap_Crown", cap_m)
    cap_obj.location = (cx, cy, cz0)
    cap_obj.data.materials.append(mat_white)
    link_obj(cap_obj, col_merch)
    att(cap_obj)
    # Top button + curved visor brim (white top, UET Cobalt underside!)
    att(create_cylinder("M3_Cap_TopButton", 0.011, 0.008, (cx, cy, cz0 + 0.102), mat_cobalt, col_merch, segments=16))
    att(create_cylinder("M3_Cap_VisorTop", 0.095, 0.008, (cx, cy - 0.095, cz0 + 0.006), mat_white, col_merch, rotation=(math.radians(8), 0, 0), segments=24))
    att(create_cylinder("M3_Cap_VisorCobaltUnder", 0.093, 0.005, (cx, cy - 0.095, cz0 + 0.001), mat_cobalt, col_merch, rotation=(math.radians(8), 0, 0), segments=24))
    # Front embroidered ONE UET cap emblem patch (v4_merch_cap_patch.png)
    mat_cp = make_image_mat("Mat_V4_CapPatch", "v4_merch_cap_patch.png", use_alpha=True, emission_strength=0.05, alpha_cutoff=0.25)
    att(create_textured_plane("M3_Cap_Patch", 0.072, 0.072, (cx, cy - 0.103, cz0 + 0.052), mat_cp, col_merch, rotation=(math.radians(-24), 0, 0)))

    # --- MERCH 4: 5-STAR BOARDING PASS ACRYLIC BADGE + COBALT LANYARD (X_local = +0.30, Y = 0.00) ---
    px, py = 0.30, 0.00
    att(create_box("M4_Pass_StandBase", (0.14, 0.10, 0.016), (px, py, deck_z + 0.008), mat_navy, col_merch, bevel=0.003))
    p_tilt = (math.radians(-16), 0, math.radians(-8))
    att(create_box("M4_Pass_AcrylicCard", (0.125, 0.008, 0.196), (px, py, deck_z + 0.115), mat_white, col_merch, rotation=p_tilt, bevel=0.003))
    mat_bp = make_image_mat("Mat_V4_BoardingPass", "v4_merch_boarding_pass.png", use_alpha=True, emission_strength=0.0, roughness=0.72, alpha_cutoff=0.20, contrast=0.26, brightness=-0.06, saturation=1.25)
    att(create_textured_plane("M4_Pass_Graphic", 0.122, 0.192, (px - 0.001, py - 0.006, deck_z + 0.115), mat_bp, col_merch, rotation=p_tilt))
    # Brushed-silver swivel clip + draped UET Cobalt Lanyard ribbon curling neatly on plinth!
    att(create_cylinder("M4_Lanyard_Clip", 0.008, 0.026, (px, py + 0.026, deck_z + 0.215), mat_silver, col_merch, segments=12))
    lan_pts = [
        (px, py + 0.028, deck_z + 0.225),
        (px - 0.05, py + 0.11, deck_z + 0.14),
        (px - 0.09, py + 0.17, deck_z + 0.014),
        (px + 0.02, py + 0.23, deck_z + 0.012),
        (px + 0.11, py + 0.16, deck_z + 0.014),
        (px + 0.05, py + 0.09, deck_z + 0.13),
        (px, py + 0.028, deck_z + 0.225),
    ]
    att(create_tube_along_points("M4_Cobalt_Lanyard", lan_pts, 0.0075, mat_cobalt, col_merch, bevel_res=5))

    # --- MERCH 5: AERO-ARC 3D PIN & KEYCHAIN TRIO CARD (X_local = +0.58, Y = 0.06) ---
    kx, ky = 0.58, 0.06
    att(create_box("M5_Pins_Easel", (0.18, 0.08, 0.014), (kx, ky + 0.01, deck_z + 0.007), mat_clear_acr, col_merch, rotation=(0, 0, math.radians(-12))))
    m5_piv = bpy.data.objects.new("M5_Pins_Pivot", None)
    m5_piv.location = (kx, ky, deck_z + 0.088)
    m5_piv.rotation_euler = (math.radians(-22), 0, math.radians(-12))
    m5_piv.parent = mp_root
    link_obj(m5_piv, col_merch)
    mat_pc = make_image_mat("Mat_V4_PinsCard", "v4_merch_pins_card.png", use_alpha=False, emission_strength=0.0, roughness=0.76, contrast=0.22, brightness=-0.05)
    for obj in (
        create_box("M5_Pins_CardBack", (0.24, 0.010, 0.16), (0, 0, 0), mat_white, col_merch, bevel=0.003),
        create_textured_plane("M5_Pins_CardGraphic", 0.234, 0.156, (0, -0.007, 0), mat_pc, col_merch),
    ):
        obj.parent = m5_piv
    # All 3 3D Metallic Silver/Cobalt/Gold Enamel Pins flush on the card's 3 circular targets!
    for pi, (dx, pmat) in enumerate(((-0.072, mat_cobalt), (0.000, mat_silver), (0.072, mat_gold_pin))):
        r_obj = create_cylinder(f"M5_Pin3D_Rim_{pi}", 0.021, 0.009, (dx, -0.012, -0.006), mat_silver, col_merch, rotation=(math.pi * 0.5, 0, 0), segments=20)
        c_obj = create_cylinder(f"M5_Pin3D_Core_{pi}", 0.015, 0.011, (dx, -0.014, -0.006), pmat, col_merch, rotation=(math.pi * 0.5, 0, 0), segments=18)
        r_obj.parent = m5_piv
        c_obj.parent = m5_piv

    # --- MERCH 6: ARCHITECTURAL DIE-CUT STICKER PACK (X_local = +0.76, Y = -0.14, tilted slightly for camera clarity!) ---
    stx, sty = 0.76, -0.12
    m6_piv = bpy.data.objects.new("M6_Sticker_Pivot", None)
    m6_piv.location = (stx, sty, deck_z + 0.048)
    m6_piv.rotation_euler = (math.radians(-24), 0, math.radians(-14))
    m6_piv.parent = mp_root
    link_obj(m6_piv, col_merch)
    mat_stk = make_image_mat("Mat_V4_Stickers", "v4_merch_stickers.png", use_alpha=True, emission_strength=0.0, roughness=0.68, alpha_cutoff=0.20, contrast=0.22, brightness=-0.05, saturation=1.25)
    for obj in (
        create_box("M6_Sticker_Tray", (0.25, 0.010, 0.23), (0, 0, 0), mat_navy, col_merch, bevel=0.003),
        create_textured_plane("M6_Sticker_Sheet", 0.235, 0.215, (0, -0.007, 0), mat_stk, col_merch),
    ):
        obj.parent = m6_piv


# ==============================================================================
# 8. BRIGHT SUNLIT MORNING DAYLIGHT LIGHTING & 4 BRAND-NEW V4 CAMERAS
# ==============================================================================

def aim_at(obj, target_vec):
    direction = Vector(target_vec) - obj.location
    obj.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()


def build_sunlit_daylight_world(col_lights):
    scene = bpy.context.scene
    if scene.world is None:
        scene.world = bpy.data.worlds.new("V4_PhysicalSky_World")
    wnt = scene.world.node_tree
    wnt.nodes.clear()

    # 1. Blender 5.3 Physical Sky (MULTIPLE_SCATTERING) — Golden-Morning Raking Sunlight + Crisp Azure Sky Fill!
    w_out = wnt.nodes.new("ShaderNodeOutputWorld")
    w_bg = wnt.nodes.new("ShaderNodeBackground")
    sky = wnt.nodes.new("ShaderNodeTexSky")
    for st in ('MULTIPLE_SCATTERING', 'SINGLE_SCATTERING', 'HOSEK_WILKIE', 'PREETHAM'):
        try:
            sky.sky_type = st
            break
        except Exception:
            continue
    if hasattr(sky, "sun_disc"):
        sky.sun_disc = True
    if hasattr(sky, "sun_size"):
        sky.sun_size = math.radians(0.85)
    if hasattr(sky, "sun_intensity"):
        sky.sun_intensity = 1.05
    if hasattr(sky, "sun_elevation"):
        sky.sun_elevation = math.radians(23.0)  # Golden-morning raking angle -> long dramatic rib shadows!
    if hasattr(sky, "sun_rotation"):
        sky.sun_rotation = math.radians(252.0)  # Side-raking golden morning sun for rich cobalt fascia & dramatic diagonal shadows!
    if hasattr(sky, "air_density"):
        sky.air_density = 1.35
    if hasattr(sky, "ozone_density"):
        sky.ozone_density = 2.00  # Rich natural azure morning sky in shadows!

    w_bg.inputs["Strength"].default_value = 0.22
    wnt.links.new(sky.outputs["Color"], w_bg.inputs["Color"])
    wnt.links.new(w_bg.outputs["Background"], w_out.inputs["Surface"])

    mat_fixture = make_pbr_mat("Mat_V4_TrackFixture", "#1E293B", roughness=0.35, metallic=0.75)
    mat_warm_lens = make_pbr_mat("Mat_V4_WarmLens", "#FFE8C4", roughness=0.15, emission_strength=9.0)
    mat_silver = make_pbr_mat("Mat_V4_Silver", PALETTE["silver"], roughness=0.20, metallic=0.90)

    def add_spot(name, loc, target, energy, color_hex="#FFF3E0", spot_deg=46.0, blend=0.45, radius=0.08, add_fixture=True):
        ld = bpy.data.lights.new(name=name + "_Data", type='SPOT')
        ld.energy = energy
        ld.color = hex_to_linear_rgba(color_hex)[:3]
        ld.spot_size = math.radians(spot_deg)
        ld.spot_blend = blend
        ld.shadow_soft_size = radius
        lo = bpy.data.objects.new(name, ld)
        lo.location = loc
        aim_at(lo, target)
        link_obj(lo, col_lights)
        if add_fixture:
            # Sleek architectural track spotlight housing
            fx = create_cylinder(name + "_Housing", 0.032, 0.095, loc, mat_fixture, col_lights, rotation=lo.rotation_euler, segments=14)
        return lo

    # 2. Museum Track Spotlights tucked neatly under pavilion ceiling aimed onto key zones!
    add_spot("Spot_Table1_Left",     (-1.10, 0.95, 3.16), (-1.14, 1.48, 0.82), energy=680.0, color_hex="#FFF0D8", spot_deg=48.0)
    add_spot("Spot_Table2_Right",    ( 1.10, 0.95, 3.16), ( 1.14, 1.48, 0.82), energy=680.0, color_hex="#FFF0D8", spot_deg=48.0)
    add_spot("Spot_GiftCube_Center", ( 0.00, 1.45, 3.12), ( 0.00, 2.28, 0.45), energy=520.0, color_hex="#FFF5E4", spot_deg=38.0)
    add_spot("Spot_QR_Monolith",     ( 1.35, 0.35, 3.14), ( 1.86, 0.72, 1.15), energy=460.0, color_hex="#F5FAFF", spot_deg=42.0)
    add_spot("Spot_Backdrop_WashL",  (-1.15, 1.85, 3.12), (-1.10, 2.86, 1.35), energy=360.0, color_hex="#EEF7FF", spot_deg=60.0)
    add_spot("Spot_Backdrop_WashR",  ( 1.15, 1.85, 3.12), ( 1.10, 2.86, 1.35), energy=360.0, color_hex="#EEF7FF", spot_deg=60.0)

    # 3. Dedicated Gallery Accent Spots for Merch Capsule & Photobooth Interior + Exterior Exhibit Uplights!
    add_spot("Spot_Merch_Capsule",   (-4.45, -1.65, 2.95), (-4.20, -0.18, 0.95), energy=360.0, color_hex="#FFF7EA", spot_deg=46.0, add_fixture=False)
    add_spot("Spot_Photobooth_In",   (-4.05,  1.20, 2.08), (-4.05,  1.95, 0.85), energy=320.0, color_hex="#E4F4FF", spot_deg=65.0, add_fixture=False)
    # Recessed Ground Uplights grazing Celestron Telescope & Telecom Tower
    add_spot("Uplight_Celestron",    ( 2.68, -0.12, 0.08), ( 2.90,  0.42, 1.15), energy=260.0, color_hex="#E8F6FF", spot_deg=50.0, add_fixture=False)
    add_spot("Uplight_Telecom",      ( 2.70,  1.32, 0.08), ( 2.96,  1.88, 1.45), energy=300.0, color_hex="#D8F3FF", spot_deg=52.0, add_fixture=False)

    # 4. Minimalist Architectural Plaza Bollard Lights positioned cleanly along outer promenade perimeter (ZERO foreground obstruction!)
    bollard_locs = [
        ("Bollard_Prom_L1", (-7.6, -1.4, 0.0)),
        ("Bollard_Prom_L2", (-6.8,  4.2, 0.0)),
        ("Bollard_Prom_R1", ( 5.6, -0.8, 0.0)),
        ("Bollard_Prom_R2", ( 6.4,  4.0, 0.0)),
    ]
    for b_name, (bx, by, bz) in bollard_locs:
        create_cylinder(f"{b_name}_Post", 0.036, 0.46, (bx, by, 0.23), mat_fixture, col_lights, segments=18)
        create_cylinder(f"{b_name}_Lens", 0.034, 0.09, (bx, by, 0.505), mat_warm_lens, col_lights, segments=18)
        create_cylinder(f"{b_name}_Cap",  0.040, 0.032, (bx, by, 0.566), mat_silver, col_lights, segments=18)
        pt_d = bpy.data.lights.new(name=f"{b_name}_Light", type='POINT')
        pt_d.energy = 85.0
        pt_d.color = hex_to_linear_rgba("#FFE0B2")[:3]
        pt_d.shadow_soft_size = 0.07
        pt_o = bpy.data.objects.new(f"{b_name}_Light", pt_d)
        pt_o.location = (bx, by, 0.52)
        link_obj(pt_o, col_lights)


def build_v4_cameras(col_cams):
    cams = {}

    def add_cam(name, loc, target, lens=32.0, ortho=False, ortho_scale=11.0, dof_dist=0.0, fstop=8.0):
        cd = bpy.data.cameras.new(name + "_Data")
        if ortho:
            cd.type = 'ORTHO'
            cd.ortho_scale = ortho_scale
        else:
            cd.type = 'PERSP'
            cd.lens = lens
            cd.sensor_width = 36.0
            if dof_dist > 0.0:
                cd.dof.use_dof = True
                cd.dof.focus_distance = dof_dist
                cd.dof.aperture_fstop = fstop
        cd.clip_start = 0.05
        cd.clip_end = 200.0
        co = bpy.data.objects.new(name, cd)
        co.location = loc
        aim_at(co, target)
        link_obj(co, col_cams)
        cams[name] = co
        return co

    # 1. Cam_V4_01_Hero_LowAngle — Dramatic magazine-cover low-angle architectural perspective (subtle f/8.0 DoF!)
    add_cam(
        "Cam_V4_01_Hero_LowAngle",
        loc=(5.15, -6.70, 1.44),
        target=(-0.82, 1.25, 1.62),
        lens=28.0,
        dof_dist=9.2,
        fstop=8.0
    )

    # 2. Cam_V4_02_Isometric_Cutaway — 45° Architectural Isometric overview (crisp infinite sharpness)
    add_cam(
        "Cam_V4_02_Isometric_Cutaway",
        loc=(4.90, -9.80, 6.80),
        target=(-0.65, 1.15, 1.05),
        ortho=True,
        ortho_scale=11.6
    )

    # 3. Cam_V4_03_Interior_POV — Eye-level visitor walk-in POV (f/8.0 DoF)
    add_cam(
        "Cam_V4_03_Interior_POV",
        loc=(0.00, -3.10, 1.48),
        target=(0.00, 1.80, 1.42),
        lens=23.0,
        dof_dist=4.8,
        fstop=8.0
    )

    # 4. Cam_V4_04_Merch_Photobooth — Design-Week hero close-up (f/4.5 focused crisply on 6-item Merch Plinth!)
    add_cam(
        "Cam_V4_04_Merch_Photobooth",
        loc=(-5.22, -3.55, 1.54),
        target=(-4.12, 0.45, 1.30),
        lens=31.0,
        dof_dist=3.65,
        fstop=4.5
    )

    bpy.context.scene.camera = cams["Cam_V4_01_Hero_LowAngle"]
    return cams


def configure_v4_render_settings():
    scene = bpy.context.scene
    scene.render.engine = 'CYCLES'

    # Auto-detect GPU (OPTIX/CUDA/HIP/ONEAPI) and fall back cleanly to fast denoised Cycles CPU
    use_gpu = False
    try:
        prefs = bpy.context.preferences.addons['cycles'].preferences
        for dt in ('OPTIX', 'CUDA', 'HIP', 'ONEAPI'):
            try:
                prefs.compute_device_type = dt
                prefs.get_devices()
                gpu_devs = [d for d in prefs.devices if d.type != 'CPU']
                if gpu_devs:
                    for d in prefs.devices:
                        d.use = (d.type != 'CPU')
                    scene.cycles.device = 'GPU'
                    use_gpu = True
                    print(f"[BUILD_V4] Cycles GPU enabled ({dt}): {[d.name for d in gpu_devs]}")
                    break
            except Exception:
                continue
    except Exception:
        pass
    if not use_gpu:
        scene.cycles.device = 'CPU'

    # Photorealistic Cycles quality with OpenImageDenoise & Adaptive Sampling (caustics off = 2.5x faster & firefly-free!)
    scene.cycles.samples = 48
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.030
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

    # Balanced AgX Punchy Color Management calibrated for physical MULTIPLE_SCATTERING sky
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
    scene.view_settings.exposure = -1.85
    scene.view_settings.gamma = 1.0

    # Blender 5.3 Compositor Fog Glow for cinematic LED & specular metal bloom!
    try:
        old_ng = bpy.data.node_groups.get("V4_ArchViz_Compositor")
        if old_ng:
            bpy.data.node_groups.remove(old_ng)
        ng = bpy.data.node_groups.new("V4_ArchViz_Compositor", "CompositorNodeTree")
        scene.compositing_node_group = ng
        ng.interface.new_socket(name="Image", in_out='OUTPUT', socket_type='NodeSocketColor')
        rl = ng.nodes.new("CompositorNodeRLayers")
        gl = ng.nodes.new("CompositorNodeGlare")
        out = ng.nodes.new("NodeGroupOutput")
        gl.inputs["Type"].default_value = 'Fog Glow'
        gl.inputs["Threshold"].default_value = 1.35
        gl.inputs["Strength"].default_value = 0.20
        gl.inputs["Size"].default_value = 0.65
        ng.links.new(rl.outputs["Image"], gl.inputs["Image"])
        ng.links.new(gl.outputs["Image"], out.inputs["Image"])
    except Exception as e:
        print(f"[BUILD_V4] Compositor setup note: {e}")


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

    col_plaza    = get_or_create_collection("01_Sunlit_Alabaster_Plaza")
    col_struct   = get_or_create_collection("02_AeroArc_Pavilion_Ribs")
    col_canopy   = get_or_create_collection("03_AeroArc_TopCanopy_Polycarb")
    col_uav      = get_or_create_collection("04_Overhead_UAV_150")
    col_tables   = get_or_create_collection("05_Two_VChevron_Tables")
    col_props    = get_or_create_collection("06_Tabletop_Stations_1to4")
    col_tram5    = get_or_create_collection("07_Tram5_Runway_QR_Gift")
    col_exhibits = get_or_create_collection("08_Four_Real_UET_Exhibits")
    col_photo    = get_or_create_collection("09_3D_WalkIn_Photobooth")
    col_merch    = get_or_create_collection("10_Floating_Merch_Capsule")
    col_lights   = get_or_create_collection("11_Sunlit_Daylight_Rig")
    col_cams     = get_or_create_collection("12_V4_Cameras")

    build_sunlit_plaza_and_plinth(col_plaza)
    build_aero_arc_pavilion(col_struct, col_canopy)
    build_overhead_uav_150_v4(col_uav)
    build_two_v_chevron_tables_and_stations(col_tables, col_props)
    build_tram5_and_borrowed_exhibits(col_tram5, col_exhibits)
    build_3d_walkin_photobooth(col_photo)
    build_merch_capsule_plinth(col_merch)
    build_sunlit_daylight_world(col_lights)
    cams = build_v4_cameras(col_cams)
    configure_v4_render_settings()

    return cams, col_canopy


def render_all_v4_views(cams, col_canopy):
    os.makedirs(RENDERS_DIR, exist_ok=True)
    scene = bpy.context.scene

    jobs = [
        ("Cam_V4_01_Hero_LowAngle",    "v4_01_hero_low_angle.png",          True),
        ("Cam_V4_02_Isometric_Cutaway","v4_02_isometric_cutaway.png",       False),
        ("Cam_V4_03_Interior_POV",     "v4_03_interior_pov.png",            True),
        ("Cam_V4_04_Merch_Photobooth", "v4_04_merch_photobooth_closeup.png",True),
    ]

    for cam_name, out_file, show_canopy in jobs:
        set_collection_visibility(col_canopy, show_canopy)
        scene.camera = cams[cam_name]
        scene.render.filepath = os.path.join(RENDERS_DIR, out_file)
        print(f"[BUILD_V4] Rendering {cam_name} -> {scene.render.filepath} (canopy={show_canopy})")
        bpy.ops.render.render(write_still=True)

    set_collection_visibility(col_canopy, True)
    scene.camera = cams["Cam_V4_01_Hero_LowAngle"]


def main():
    cams, col_canopy = build_scene()

    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=BLEND_OUT)
    print(f"[BUILD_V4] Saved packed blend: {BLEND_OUT} (objects={len(bpy.data.objects)}, images={len(bpy.data.images)})")

    if "--no-render" not in sys.argv:
        render_all_v4_views(cams, col_canopy)
        print("[BUILD_V4] All 4 V4 renders completed successfully!")


if __name__ == "__main__":
    main()
