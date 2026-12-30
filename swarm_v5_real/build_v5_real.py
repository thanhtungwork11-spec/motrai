import bpy
import bmesh
import math
import os
import sys
import random
from mathutils import Vector, Euler

# ==============================================================================
# VNU-UET S-CREATIVE ZONE 2027 — V5 REALISTIC < 1,000,000 VND BTC TRUSS BOOTH
# Faithful 1:1 to Real BTC Exposed Silver Aluminum Box-Truss (5.0m x 3.0m x 3.10m)
# 100% Signature UET Blue & White | 100% Unified ONE UET (0 club names)
# STRICTLY 2 Standard BTC Banquet Tables | 5 SV5T Stations | 4 Owned UET Exhibits
# ==============================================================================

ASSETS_DIR = r"D:\blender\swarm_v5_real\assets"
RENDERS_DIR = r"D:\blender\swarm_v5_real\renders"
BLEND_OUT = r"D:\blender\uet_camp_real_1m_v5.blend"

PALETTE = {
    "white":       "#FFFFFF",
    "off_white":   "#F4F8FD",
    "cobalt":      "#0047AB",
    "navy":        "#0A2458",
    "cyan":        "#38BDF8",
    "silver":      "#D0D7E0",
    "alu_truss":   "#C8D0DA",
    "pvc_grey":    "#C8CED6",  # Real BTC cool light-grey PVC wall panels
    "carpet_dark": "#1E2228",  # Real BTC dark charcoal carpet platform
    "roof_tarp":   "#2A2E35",  # Real BTC flat dark roof tarp
    "chair_white": "#F2F4F8",  # Real BTC white banquet chair slipcovers
    "bin_green":   "#16A34A",
    "bin_blue":    "#0047AB",
    "bin_orange":  "#EA580C",
    "sprout":      "#22C55E",
    "soil":        "#3B2F2F",
    "red_led":     "#EF4444",
    "yellow_cap":     "#EAB308",
    "cel_orange":     "#EA580C",
    "black":          "#141820",
    # Authentic original hardware colors from Google Docs tab Trang trí + Minigame
    "olive_base":     "#6B6E46",  # image12 Telecom Tower olive-green base
    "bamboo_tan":     "#C8A876",  # image12 natural wood/bamboo lattice
    "cardboard":      "#9B7A52",  # image12 brown cardboard corner box & twin dishes
    "mint_dish":      "#DAF0E8",  # image12 mint-white circular top dish
    "teal_wing":      "#4BB6A2",  # image12 translucent green-teal signal wings
    "pcb_purple":     "#6D2898",  # image9 & image10 purple Micromouse PCBs
    "wheel_teal":     "#14B8A6",  # image11 4 teal-green wheels & motor bridge
    "wheel_red":      "#E11D2E",  # image10 FlashBot red wheels & image5 red breadboard
    "kit_yellow":     "#FACC15",  # image5 yellow breadboard
    "kit_lcd_green":  "#7BA65C",  # image5 16x2 backlit green LCD
    "adder_pcb_tan":  "#9FA67B",  # image7 6-tier stacked olive-tan PCB plates
    "adder_base_grn": "#1B8A5A",  # image7 emerald-green base PCB & screw terminals
    "brass":          "#B89748",  # image7 brass hex standoffs
    "stamp_red":      "#D91E2A",  # image7 bright red self-inking stamp
    "block_blue":     "#1D4ED8",  # image8 gripper arena upright blocks
    "block_red":      "#DC2626",
    "block_green":    "#16A34A",
    "block_yellow":   "#F59E0B",
    "pcb_forest":     "#0E4A2A",  # image6 PCB substrate
    "sky_cyan":       "#1DB5F0",  # image6 cyan button/knob/conduit
    "royal_blue":     "#1641A4",  # image6 royal-blue casing/buttons
}

CARPET_Z = 0.040  # Real BTC 4cm dark charcoal floor platform


def hex_to_linear_rgba(hex_str, alpha=1.0):
    h = hex_str.lstrip("#")
    r = int(h[0:2], 16) / 255.0
    g = int(h[2:4], 16) / 255.0
    b = int(h[4:6], 16) / 255.0

    def to_lin(c):
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

    return (to_lin(r), to_lin(g), to_lin(b), alpha)


def safe_clear_scene():
    """Safely clear scene via bpy.data only — NEVER disconnects live Blender MCP addon."""
    if bpy.context.active_object and bpy.context.active_object.mode != 'OBJECT':
        try:
            bpy.ops.object.mode_set(mode='OBJECT')
        except Exception:
            pass
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    for col in list(bpy.data.collections):
        bpy.data.collections.remove(col)
    for bl in (bpy.data.meshes, bpy.data.materials, bpy.data.images, bpy.data.cameras, bpy.data.lights, bpy.data.curves):
        for blk in list(bl):
            if blk.users == 0:
                try:
                    bl.remove(blk)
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
        raise FileNotFoundError(f"Missing required V5 texture: {path}")
    img = bpy.data.images.load(path, check_existing=True)
    img.colorspace_settings.name = 'sRGB'
    _IMG_CACHE[filename] = img
    return img


def make_pbr_mat(name, hex_color, roughness=0.40, metallic=0.0, specular=0.40, emission_strength=0.0, coat=0.0, alpha=1.0, transmission=0.0, ior=1.49, bump_scale=0.0, bump_strength=0.0, subsurface=0.0):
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


def make_image_mat(name, filename, use_alpha=False, emission_strength=0.05, roughness=0.58, alpha_cutoff=0.25, contrast=0.0, brightness=0.0, saturation=1.0):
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
    _MAT_CACHE[name] = mat
    return mat


def make_outdoor_paver_mat():
    """Realistic sunlit Vietnamese university courtyard concrete paver tiles (faithful to BTC photo!)."""
    name = "Mat_V5_Outdoor_Pavers"
    if name in _MAT_CACHE:
        return _MAT_CACHE[name]
    mat = bpy.data.materials.new(name=name)
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    coord = nt.nodes.new("ShaderNodeTexCoord")

    mapping = nt.nodes.new("ShaderNodeMapping")
    mapping.inputs["Scale"].default_value = (1.65, 1.65, 1.0)
    brick = nt.nodes.new("ShaderNodeTexBrick")
    brick.offset = 0.5
    brick.inputs["Color1"].default_value = hex_to_linear_rgba("#D8D4CA")
    brick.inputs["Color2"].default_value = hex_to_linear_rgba("#CFCAC0")
    brick.inputs["Mortar"].default_value = hex_to_linear_rgba("#9A958C")
    brick.inputs["Scale"].default_value = 1.0
    brick.inputs["Mortar Size"].default_value = 0.018
    brick.inputs["Mortar Smooth"].default_value = 0.25
    brick.inputs["Brick Width"].default_value = 0.70
    brick.inputs["Row Height"].default_value = 0.70

    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 14.0
    noise.inputs["Detail"].default_value = 8.0

    mix_c = nt.nodes.new("ShaderNodeMix")
    mix_c.data_type = 'RGBA'
    mix_c.blend_type = 'MULTIPLY'
    mix_c.inputs["Factor"].default_value = 0.14
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.25
    ramp.color_ramp.elements[0].color = hex_to_linear_rgba("#C4BFB4")
    ramp.color_ramp.elements[1].position = 0.78
    ramp.color_ramp.elements[1].color = hex_to_linear_rgba("#FFFFFF")

    b_micro = nt.nodes.new("ShaderNodeBump")
    b_micro.inputs["Strength"].default_value = 0.14
    b_micro.inputs["Distance"].default_value = 0.005
    b_grout = nt.nodes.new("ShaderNodeBump")
    b_grout.inputs["Strength"].default_value = 0.45
    b_grout.inputs["Distance"].default_value = 0.012

    bsdf.inputs["Roughness"].default_value = 0.62
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.32

    nt.links.new(coord.outputs["Object"], mapping.inputs["Vector"])
    nt.links.new(mapping.outputs["Vector"], brick.inputs["Vector"])
    nt.links.new(coord.outputs["Object"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(brick.outputs["Color"], mix_c.inputs["A"])
    nt.links.new(ramp.outputs["Color"], mix_c.inputs["B"])
    nt.links.new(mix_c.outputs["Result"], bsdf.inputs["Base Color"])

    nt.links.new(noise.outputs["Fac"], b_micro.inputs["Height"])
    nt.links.new(b_micro.outputs["Normal"], b_grout.inputs["Normal"])
    nt.links.new(brick.outputs["Fac"], b_grout.inputs["Height"])
    nt.links.new(b_grout.outputs["Normal"], bsdf.inputs["Normal"])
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


def create_cylinder(name, radius, depth, location, mat, col, rotation=(0, 0, 0), segments=28, radius2=None):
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


def create_strut_between(name, p1, p2, radius, mat, col, segments=8):
    v1, v2 = Vector(p1), Vector(p2)
    diff = v2 - v1
    length = diff.length
    if length < 1e-5:
        return None
    mid = (v1 + v2) * 0.5
    rot = diff.to_track_quat('Z', 'Y').to_euler()
    return create_cylinder(name, radius, length, mid, mat, col, rotation=rot, segments=segments)


def create_textured_plane(name, width, height, location, mat, col, rotation=(0, 0, 0), flip_u=False, double_sided=False):
    hw, hh = width * 0.5, height * 0.5
    mesh = bpy.data.meshes.new(name + "_Mesh")
    bm = bmesh.new()
    v0 = bm.verts.new((-hw, 0.0, -hh))
    v1 = bm.verts.new(( hw, 0.0, -hh))
    v2 = bm.verts.new(( hw, 0.0,  hh))
    v3 = bm.verts.new((-hw, 0.0,  hh))
    f = bm.faces.new((v0, v1, v2, v3))
    uv_l = bm.loops.layers.uv.new("UVMap")
    u0, u1 = (1.0, 0.0) if flip_u else (0.0, 1.0)
    for lp, uv in zip(f.loops, ((u0, 0.0), (u1, 0.0), (u1, 1.0), (u0, 1.0))):
        lp[uv_l].uv = uv
    if double_sided:
        b0, b1, b2, b3 = bm.verts.new((hw, 0.004, -hh)), bm.verts.new((-hw, 0.004, -hh)), bm.verts.new((-hw, 0.004, hh)), bm.verts.new((hw, 0.004, hh))
        fb = bm.faces.new((b0, b1, b2, b3))
        for lp, uv in zip(fb.loops, ((u0, 0.0), (u1, 0.0), (u1, 1.0), (u0, 1.0))):
            lp[uv_l].uv = uv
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
    hw, hd = width * 0.5, depth * 0.5
    mesh = bpy.data.meshes.new(name + "_Mesh")
    bm = bmesh.new()
    f = bm.faces.new((bm.verts.new((-hw, -hd, 0)), bm.verts.new((hw, -hd, 0)), bm.verts.new((hw, hd, 0)), bm.verts.new((-hw, hd, 0))))
    uv_l = bm.loops.layers.uv.new("UVMap")
    for lp, uv in zip(f.loops, ((0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0))):
        lp[uv_l].uv = uv
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.location = location
    obj.rotation_euler = rotation
    if mat:
        obj.data.materials.append(mat)
    link_obj(obj, col)
    return obj


def create_tube_along_points(name, points, radius, mat, col, bevel_res=5, poly=False):
    cd = bpy.data.curves.new(name=name + "_Curve", type='CURVE')
    cd.dimensions = '3D'
    cd.bevel_depth = radius
    cd.bevel_resolution = bevel_res
    cd.use_fill_caps = True
    sp = cd.splines.new('POLY' if poly else 'NURBS')
    sp.points.add(len(points) - 1)
    for i, pt in enumerate(points):
        sp.points[i].co = (pt[0], pt[1], pt[2], 1.0)
    if not poly:
        sp.use_endpoint_u = True
        sp.order_u = min(4, len(points))
    obj = bpy.data.objects.new(name, cd)
    if mat:
        obj.data.materials.append(mat)
    link_obj(obj, col)
    return obj


# ==============================================================================
# 1. AUTHENTIC EXPOSED SILVER ALUMINUM BOX-TRUSS GENERATOR (FAITHFUL TO BTC PHOTO!)
# ==============================================================================

def _add_cylinder_to_bm(bm, p1, p2, radius, segs=8):
    v1, v2 = Vector(p1), Vector(p2)
    diff = v2 - v1
    length = diff.length
    if length < 1e-5:
        return
    mid = (v1 + v2) * 0.5
    rot_m = diff.to_track_quat('Z', 'Y').to_matrix().to_4x4()
    mat = rot_m.copy()
    mat.translation = mid
    bmesh.ops.create_cone(
        bm, cap_ends=True, cap_tris=False, segments=segs,
        radius1=radius, radius2=radius, depth=length, matrix=mat
    )


def build_box_truss_segment(name, p_start, p_end, width, mat, col, bay_len=0.25):
    """Builds one single merged mesh of an authentic 4-chord aluminum box-truss with welded rungs & diagonal X-bracing."""
    v1, v2 = Vector(p_start), Vector(p_end)
    axis = v2 - v1
    total_len = axis.length
    if total_len < 0.05:
        return None
    u_dir = axis.normalized()
    ref = Vector((0, 0, 1)) if abs(u_dir.z) < 0.9 else Vector((1, 0, 0))
    n1 = u_dir.cross(ref).normalized()
    n2 = u_dir.cross(n1).normalized()

    hw = width * 0.5
    r_chord = 0.0155
    r_brace = 0.0075

    bm = bmesh.new()
    offsets = [
        (-hw * n1 - hw * n2),
        ( hw * n1 - hw * n2),
        ( hw * n1 + hw * n2),
        (-hw * n1 + hw * n2),
    ]
    # 4 main parallel aluminum chord tubes
    for off in offsets:
        _add_cylinder_to_bm(bm, v1 + off, v2 + off, r_chord, segs=10)

    # Transverse ladder rungs + zig-zag diagonal bracing on all 4 faces
    n_bays = max(2, int(round(total_len / bay_len)))
    for bi in range(n_bays + 1):
        t = bi / n_bays
        center = v1 + axis * t
        ring = [center + off for off in offsets]
        for fi in range(4):
            nxt = (fi + 1) % 4
            _add_cylinder_to_bm(bm, ring[fi], ring[nxt], r_brace, segs=6)
        if bi < n_bays:
            center_next = v1 + axis * ((bi + 1) / n_bays)
            ring_next = [center_next + off for off in offsets]
            for fi in range(4):
                nxt = (fi + 1) % 4
                if bi % 2 == 0:
                    _add_cylinder_to_bm(bm, ring[fi], ring_next[nxt], r_brace, segs=6)
                else:
                    _add_cylinder_to_bm(bm, ring[nxt], ring_next[fi], r_brace, segs=6)

    mesh = bpy.data.meshes.new(name + "_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    for p in mesh.polygons:
        p.use_smooth = True
    obj = bpy.data.objects.new(name, mesh)
    obj.data.materials.append(mat)
    link_obj(obj, col)
    return obj


# ==============================================================================
# 2. OUTDOOR SUNLIT PAVERS, TREES & CAMPUS CONTEXT + REAL BTC TRUSS BOOTH (5m x 3m x 3.1m)
# ==============================================================================

def create_festival_tree(name, location, scale, seed, col):
    rng = random.Random(seed)
    mat_bark = make_pbr_mat("Mat_V5_Bark", "#4E4035", roughness=0.88, bump_scale=20.0, bump_strength=0.25)
    mat_leaf1 = make_pbr_mat("Mat_V5_LeafDeep", "#265429", roughness=0.48, subsurface=0.30)
    mat_leaf2 = make_pbr_mat("Mat_V5_LeafSun",  "#437836", roughness=0.44, subsurface=0.40)

    root = bpy.data.objects.new(name + "_Root", None)
    root.location = location
    link_obj(root, col)
    def att(o):
        if o:
            o.parent = root
        return o

    trunk_h = 2.4 * scale
    att(create_cylinder(name + "_Trunk", 0.11 * scale, trunk_h, (0, 0, trunk_h * 0.5), mat_bark, col, segments=10, radius2=0.065 * scale))
    tips = []
    for i in range(6):
        az = 2.0 * math.pi * i / 6.0 + rng.uniform(-0.25, 0.25)
        p0 = Vector((0, 0, trunk_h * rng.uniform(0.75, 0.96)))
        p1 = Vector((rng.uniform(1.1, 1.7) * scale * math.cos(az), rng.uniform(1.1, 1.7) * scale * math.sin(az), p0.z + rng.uniform(0.9, 1.5) * scale))
        att(create_strut_between(f"{name}_Limb_{i}", p0, p1, 0.036 * scale, mat_bark, col, segments=7))
        tips.append((p1, 0.88 * scale))
        for j in range(2):
            az2 = az + (0.55 if j == 0 else -0.55)
            p2 = p1 + Vector((0.75 * scale * math.cos(az2), 0.75 * scale * math.sin(az2), rng.uniform(0.4, 0.9) * scale))
            att(create_strut_between(f"{name}_Twig_{i}_{j}", p1, p2, 0.016 * scale, mat_bark, col, segments=6))
            tips.append((p2, 0.72 * scale))
    tips.append((Vector((0, 0, trunk_h + 1.8 * scale)), 1.05 * scale))

    for m_idx, (l_tag, l_mat) in enumerate((("Deep", mat_leaf1), ("Sun", mat_leaf2))):
        lm = bpy.data.meshes.new(f"{name}_Leaves_{l_tag}_Mesh")
        bm = bmesh.new()
        for tip, spread in tips:
            for _ in range(36):
                r_off = spread * (rng.random() ** 0.55)
                th = rng.uniform(0, 2.0 * math.pi)
                ph = rng.uniform(-0.5, 0.85)
                ctr = tip + Vector((r_off * math.cos(th) * math.cos(ph), r_off * math.sin(th) * math.cos(ph), r_off * math.sin(ph) * 0.78))
                ls = rng.uniform(0.10, 0.17) * scale
                lw = ls * 0.52
                rot = Euler((rng.uniform(-1.3, 1.3), rng.uniform(-1.3, 1.3), rng.uniform(0, 6.28))).to_matrix()
                bm.faces.new((
                    bm.verts.new(ctr + rot @ Vector((0, -ls * 0.5, 0))),
                    bm.verts.new(ctr + rot @ Vector((lw * 0.5, 0, ls * 0.08))),
                    bm.verts.new(ctr + rot @ Vector((0,  ls * 0.5, 0))),
                    bm.verts.new(ctr + rot @ Vector((-lw * 0.5, 0, ls * 0.08))),
                ))
        bm.to_mesh(lm)
        bm.free()
        lo = bpy.data.objects.new(f"{name}_Leaves_{l_tag}", lm)
        lo.data.materials.append(l_mat)
        link_obj(lo, col)
        att(lo)


def build_outdoor_festival_context(col_env):
    mat_paver = make_outdoor_paver_mat()
    mat_grass = make_pbr_mat("Mat_V5_LawnGrass", "#3E6B34", roughness=0.85, bump_scale=24.0, bump_strength=0.20)
    mat_curb = make_pbr_mat("Mat_V5_Curb", "#D8DDE4", roughness=0.65)
    mat_bldg = make_pbr_mat("Mat_V5_CampusWall", "#E5EBF2", roughness=0.60)
    mat_glass = make_pbr_mat("Mat_V5_CampusGlass", "#70A8DB", roughness=0.08, metallic=0.25, specular=0.80)

    # Outdoor concrete interlocking paver apron (matching bottom of media_1798555630901_32cb4682.jpg!)
    pm = bpy.data.meshes.new("Outdoor_Paver_Plaza_Mesh")
    bm = bmesh.new()
    bm.faces.new((bm.verts.new((-50, -32, 0)), bm.verts.new((50, -32, 0)), bm.verts.new((50, 4.2, 0)), bm.verts.new((-50, 4.2, 0))))
    bm.to_mesh(pm)
    bm.free()
    po = bpy.data.objects.new("Outdoor_Paver_Plaza", pm)
    po.data.materials.append(mat_paver)
    link_obj(po, col_env)

    # Green festival park lawn behind the booths (just like the lush green lawn & trees in the BTC photo!)
    create_box("Festival_Curb_Rear", (100.0, 0.25, 0.10), (0.0, 4.25, 0.05), mat_curb, col_env, bevel=0.02)
    gm = bpy.data.meshes.new("Festival_Lawn_Mesh")
    bm = bmesh.new()
    bm.faces.new((bm.verts.new((-55, 4.3, 0.02)), bm.verts.new((55, 4.3, 0.02)), bm.verts.new((55, 48, 0.02)), bm.verts.new((-55, 48, 0.02))))
    bm.to_mesh(gm)
    bm.free()
    go = bpy.data.objects.new("Festival_Lawn", gm)
    go.data.materials.append(mat_grass)
    link_obj(go, col_env)

    # Distant modern university stadium/campus buildings far behind the trees (Y = 22m)
    for tag, bx, bw, bh in (("Campus_L", -18.0, 18.0, 8.0), ("Campus_C", 2.0, 18.0, 7.2), ("Campus_R", 22.0, 18.0, 8.4)):
        create_box(f"{tag}_Body", (bw, 6.0, bh), (bx, 24.0, bh * 0.5), mat_bldg, col_env, bevel=0.06)
        create_box(f"{tag}_Glass", (bw - 2.0, 0.2, bh - 1.8), (bx, 20.95, bh * 0.52), mat_glass, col_env)
        create_box(f"{tag}_Roof", (bw + 0.8, 6.8, 0.35), (bx, 24.0, bh + 0.1), mat_curb, col_env)

    # Lush outdoor campus trees peeking above the silver aluminum truss booth (exact atmosphere of BTC photo!)
    for t_name, loc, sc, sd in (
        ("Park_Tree_L2", (-10.5, 6.5, 0.0), 1.35, 11),
        ("Park_Tree_L1", ( -5.2, 6.8, 0.0), 1.25, 22),
        ("Park_Tree_C1", ( -1.4, 7.6, 0.0), 1.32, 33),
        ("Park_Tree_C2", (  2.6, 7.2, 0.0), 1.28, 44),
        ("Park_Tree_R1", (  6.8, 6.6, 0.0), 1.30, 55),
        ("Park_Tree_R2", ( 11.8, 6.2, 0.0), 1.22, 66),
    ):
        create_festival_tree(t_name, loc, sc, sd, col_env)


def build_btc_truss_booth_and_hiflex(col_truss, col_roof, col_hiflex):
    mat_alu = make_pbr_mat("Mat_V5_AluTruss", PALETTE["alu_truss"], roughness=0.23, metallic=0.93)
    mat_pvc = make_pbr_mat("Mat_V5_PVC_Grey", PALETTE["pvc_grey"], roughness=0.68, specular=0.18)
    mat_carpet = make_pbr_mat("Mat_V5_DarkCarpet", PALETTE["carpet_dark"], roughness=0.88, specular=0.08, bump_scale=90.0, bump_strength=0.14)
    mat_tarp = make_pbr_mat("Mat_V5_RoofTarp", PALETTE["roof_tarp"], roughness=0.72)
    mat_cyan_led = make_pbr_mat("Mat_V5_USB_CyanLED", PALETTE["cyan"], roughness=0.15, emission_strength=11.0)
    mat_white_led = make_pbr_mat("Mat_V5_WhiteLED", "#F2F8FF", roughness=0.15, emission_strength=8.5)
    mat_silver = make_pbr_mat("Mat_V5_Silver", PALETTE["silver"], roughness=0.22, metallic=0.88)
    mat_cobalt = make_pbr_mat("Mat_V5_Cobalt", PALETTE["cobalt"], roughness=0.35)

    # --- A. DARK CHARCOAL BTC CARPET PLATFORM (5.0m x 3.0m x 0.04m) ---
    create_box("BTC_Carpet_Platform", (5.00, 3.00, CARPET_Z), (0.0, 0.0, CARPET_Z * 0.5), mat_carpet, col_truss, bevel=0.004)

    # --- B. AUTHENTIC EXPOSED SILVER ALUMINUM BOX-TRUSS FRAME (5.0m x 3.0m x 3.10m) ---
    tw = 0.22  # 22cm square aluminum box-truss
    cx, cy = 2.39, 1.39  # Corner truss centers (outer face = +-2.50, +-1.50 exact!)
    z_top = 3.08
    z_beam_mid = 2.97  # Horizontal top truss spans Z = 2.86..3.08m

    # 4 Vertical Corner Box-Trusses
    for tag, sx, sy in (("FL", -cx, -cy), ("FR", cx, -cy), ("BL", -cx, cy), ("BR", cx, cy)):
        build_box_truss_segment(f"BTC_Truss_Col_{tag}", (sx, sy, CARPET_Z), (sx, sy, z_top), tw, mat_alu, col_truss)
        # Heavy steel baseplate foot
        create_box(f"BTC_Truss_Foot_{tag}", (0.28, 0.28, 0.014), (sx, sy, CARPET_Z + 0.007), mat_alu, col_truss)

    # 4 Top Perimeter Horizontal Box-Truss Beams + 1 Center Front-to-Back Overhead Truss (for hanging 1.5m UAV!)
    build_box_truss_segment("BTC_Truss_Beam_Front", (-cx + 0.11, -cy, z_beam_mid), ( cx - 0.11, -cy, z_beam_mid), tw, mat_alu, col_truss)
    build_box_truss_segment("BTC_Truss_Beam_Back",  (-cx + 0.11,  cy, z_beam_mid), ( cx - 0.11,  cy, z_beam_mid), tw, mat_alu, col_truss)
    build_box_truss_segment("BTC_Truss_Beam_Left",  (-cx, -cy + 0.11, z_beam_mid), (-cx,  cy - 0.11, z_beam_mid), tw, mat_alu, col_truss)
    build_box_truss_segment("BTC_Truss_Beam_Right", ( cx, -cy + 0.11, z_beam_mid), ( cx,  cy - 0.11, z_beam_mid), tw, mat_alu, col_truss)
    build_box_truss_segment("BTC_Truss_Beam_Center",( 0.0, -cy + 0.11, z_beam_mid), (0.0,  cy - 0.11, z_beam_mid), tw, mat_alu, col_roof)

    # Flat Dark BTC Roof Tarp on top of truss (placed in col_roof so Cam_V5_04_Isometric_Plan hides it!)
    create_box("BTC_Roof_Tarp", (5.04, 3.04, 0.024), (0.0, 0.0, z_top + 0.012), mat_tarp, col_roof, bevel=0.004)
    # Recessed cool-white LED strip lights zip-tied along center truss underside for luminous booth interior!
    for lx in (-1.35, 1.35):
        create_box(f"BTC_Ceiling_LEDTube_{lx:.2f}", (0.032, 2.20, 0.016), (lx, 0.0, 2.85), mat_white_led, col_roof)

    # --- C. 3 REAL BTC STRETCHED LIGHT-GREY PVC INTERIOR WALLS (leaving top 22cm silver truss exposed!) ---
    wall_h = 2.74  # Z: 0.04..2.78m (exact proportion of media_1798555630901_32cb4682.jpg!)
    wall_zc = CARPET_Z + wall_h * 0.5
    create_box("BTC_Wall_Back",  (4.86, 0.026, wall_h), (0.0, 1.43, wall_zc), mat_pvc, col_truss)
    create_box("BTC_Wall_Left",  (0.026, 2.82, wall_h), (-2.43, 0.0, wall_zc), mat_pvc, col_truss)
    create_box("BTC_Wall_Right", (0.026, 2.82, wall_h), ( 2.43, 0.0, wall_zc), mat_pvc, col_truss)

    # --- D. <1M VND STRETCHED HIFLEX BANNERS & USB 5V GLACIER-CYAN LED STRIPS ---
    # 1. Front 2-Tier Stepped Portal Header (matching reference photo silhouette — NO SV5T, NO NEXT-GEN!)
    # Tier A: Main School Bar (v5_fascia_main.png, 3200x440 RGBA -> 5.12m x 0.704m spanning across both decorated front pillars!)
    mat_fascia = make_image_mat("Mat_V5_Fascia", "v5_fascia_main.png", use_alpha=True, emission_strength=0.07, roughness=0.48)
    fw, fh = 5.12, 0.704
    f_zc = 2.76
    create_box("Hiflex_Fascia_Back", (4.42, 0.014, 0.54), (0.0, -1.505, f_zc), mat_cobalt, col_hiflex)
    create_textured_plane("Hiflex_Fascia_Front", fw, fh, (0.0, -1.518, f_zc), mat_fascia, col_hiflex, double_sided=True)

    # Tier B: Elevated Stepped 3-Bay Crown Header (v5_crown_top.png, 2400x480 RGBA -> 3.45m x 0.69m mounted cleanly atop front truss!)
    mat_crown = make_image_mat("Mat_V5_CrownTop", "v5_crown_top.png", use_alpha=True, emission_strength=0.08, roughness=0.46)
    cw, ch = 3.45, 0.69
    c_zc = 3.405
    create_textured_plane("Hiflex_Crown_Top", cw, ch, (0.0, -1.528, c_zc), mat_crown, col_hiflex, double_sided=True)
    for csx in (-1.15, 1.15):
        create_box(f"Crown_MountStrut_{csx:.2f}", (0.025, 0.025, 0.42), (csx, -1.495, 3.24), mat_silver, col_hiflex)

    # 2. Lightweight Hanging Sub-Blade (v5_sub_blade.png, 2000x260 RGBA -> 2.16m x 0.28m) on fishing lines
    mat_sub = make_image_mat("Mat_V5_SubBlade", "v5_sub_blade.png", use_alpha=True, emission_strength=0.07, roughness=0.48)
    create_textured_plane("Hiflex_SubBlade", 2.16, 0.28, (0.0, -1.36, 2.21), mat_sub, col_hiflex, double_sided=True)
    for sx in (-0.82, 0.82):
        create_cylinder(f"SubBlade_FishingLine_{sx:.2f}", 0.0025, 0.14, (sx, -1.36, 2.41), mat_silver, col_hiflex, segments=6)

    # 2B. V5.3 DECORATED FRONT BOX-TRUSS PILLARS (v5_pillar_circuit.png, 0.23m x 2.40m zip-tied onto front face of silver truss!)
    mat_pillar = make_image_mat("Mat_V5_PillarCircuit", "v5_pillar_circuit.png", use_alpha=False, emission_strength=0.08, roughness=0.46)
    mat_white_p = make_pbr_mat("Mat_V5_White", PALETTE["white"], roughness=0.30, coat=0.20)
    mat_cyan_p  = make_pbr_mat("Mat_V5_Cyan",  PALETTE["cyan"],  roughness=0.28)
    for side_tag, px in (("L", -cx), ("R", cx)):
        create_box(f"Hiflex_Pillar_Back_{side_tag}", (0.236, 0.010, 2.40), (px, -1.506, CARPET_Z + 1.20), mat_cobalt, col_hiflex)
        create_textured_plane(f"Hiflex_Pillar_Front_{side_tag}", 0.232, 2.40, (px, -1.514, CARPET_Z + 1.20), mat_pillar, col_hiflex)
        # Sleek glowing cyan accent trim rails framing each decorated front truss pillar
        for ex in (-0.118, 0.118):
            create_cylinder(f"Pillar_CyanTrim_{side_tag}_{ex:.3f}", 0.0055, 2.40, (px + ex, -1.514, CARPET_Z + 1.20), mat_cyan_led, col_hiflex, segments=8)

    # 2C. V5.3 FESTIVE BLUE-WHITE-CYAN TRIANGULAR PAPER BUNTING GARLAND (flanking sub-blade under front fascia!)
    bunt_mats = (mat_cobalt, mat_white_p, mat_cyan_p)
    for g_tag, x0, x1 in (("Left", -2.26, -1.04), ("Right", 1.04, 2.26)):
        n_flags = 8
        rope_pts = []
        for i in range(n_flags + 1):
            t = i / n_flags
            rx = x0 + (x1 - x0) * t
            sag = 0.22 * (4.0 * t * (1.0 - t))
            rope_pts.append((rx, -1.43, 2.42 - sag))
        create_tube_along_points(f"Bunting_Rope_{g_tag}", rope_pts, 0.003, mat_silver, col_hiflex, bevel_res=3, poly=True)
        for fi in range(n_flags):
            pA, pB = Vector(rope_pts[fi]), Vector(rope_pts[fi + 1])
            mid = (pA + pB) * 0.5
            tip = Vector((mid.x, mid.y - 0.004, mid.z - 0.145))
            bm = bmesh.new()
            v0 = bm.verts.new((pA.x + (pB.x - pA.x) * 0.08, pA.y, pA.z))
            v1 = bm.verts.new((pB.x - (pB.x - pA.x) * 0.08, pB.y, pB.z))
            v2 = bm.verts.new(tip)
            bm.faces.new((v0, v1, v2))
            bmesh.ops.solidify(bm, geom=list(bm.faces), thickness=0.003)
            fm = bpy.data.meshes.new(f"Bunting_Flag_{g_tag}_{fi}_M")
            bm.to_mesh(fm)
            bm.free()
            fo = bpy.data.objects.new(f"Bunting_Flag_{g_tag}_{fi}", fm)
            fo.data.materials.append(bunt_mats[fi % 3])
            link_obj(fo, col_hiflex)

    # 3. USB 5V Glacier-Cyan LED Strips zip-tied cleanly onto the exposed silver aluminum front truss!
    create_tube_along_points("USB_LED_FrontTruss_Frame", [
        (-2.27, -1.29, 0.06),
        (-2.27, -1.29, 2.43),
        ( 2.27, -1.29, 2.43),
        ( 2.27, -1.29, 0.06),
    ], 0.011, mat_cyan_led, col_hiflex, bevel_res=4, poly=True)

    # 4. Full Back Wall Hiflex (v5_backdrop_full.png, 3200x1570 -> 4.74m x 2.33m — V5.3 Illustrated UET Blue-White World!)
    mat_bd = make_image_mat("Mat_V5_Backdrop", "v5_backdrop_full.png", use_alpha=False, emission_strength=0.07, roughness=0.56)
    create_textured_plane("Hiflex_Backdrop_Full", 4.74, 2.33, (0.0, 1.405, 0.36 + 2.33 * 0.5), mat_bd, col_hiflex)

    # 5. Right-Wall 5-Station QR Hiflex (v5_qr_rightwall.png, 1.00m x 2.00m, facing -X into booth!)
    mat_qr = make_image_mat("Mat_V5_QR_Right", "v5_qr_rightwall.png", use_alpha=False, emission_strength=0.06, roughness=0.54)
    qr_w, qr_h = 1.00, 2.00
    qr_yc, qr_zc = -0.58, 0.44 + qr_h * 0.5
    create_textured_plane(
        "Hiflex_QR_RightWall",
        width=qr_w, height=qr_h,
        location=(2.405, qr_yc, qr_zc),
        mat=mat_qr, col=col_hiflex,
        rotation=(0.0, 0.0, -math.pi * 0.5)  # Facing -X into booth!
    )
    create_tube_along_points("USB_LED_QR_Border", [
        (2.398, qr_yc - qr_w * 0.5, 0.44),
        (2.398, qr_yc - qr_w * 0.5, 0.44 + qr_h),
        (2.398, qr_yc + qr_w * 0.5, 0.44 + qr_h),
        (2.398, qr_yc + qr_w * 0.5, 0.44),
    ], 0.008, mat_cyan_led, col_hiflex, bevel_res=4, poly=True)


# ==============================================================================
# 3. BTC WHITE SLIPCOVER CHAIRS + EXACTLY 2 BTC BANQUET TABLES (ANGLED ±10°) + 5 STATIONS
# ==============================================================================

def create_btc_white_chair(name, location, rot_z, col, with_cobalt_cushion=False):
    """Authentic BTC rounded-top white slipcover banquet chair (faithful to media_1798555630901_32cb4682.jpg!)."""
    mat_ch = make_pbr_mat("Mat_V5_ChairWhite", PALETTE["chair_white"], roughness=0.72, bump_scale=120.0, bump_strength=0.05)
    mat_cobalt = make_pbr_mat("Mat_V5_Cobalt", PALETTE["cobalt"], roughness=0.62)

    root = bpy.data.objects.new(name + "_Root", None)
    root.location = (location[0], location[1], CARPET_Z)
    root.rotation_euler = (0.0, 0.0, rot_z)
    link_obj(root, col)
    def att(o):
        o.parent = root
        return o

    # Draped white slipcover lower skirt & seat (0.44 x 0.44 x 0.45m)
    att(create_box(name + "_Skirt", (0.43, 0.43, 0.44), (0, 0, 0.22), mat_ch, col, bevel=0.025))
    # Iconic rounded-arch white slipcover backrest (Z: 0.44..0.92m, exact shape from BTC photo!)
    att(create_box(name + "_BackLower", (0.42, 0.065, 0.28), (0, 0.185, 0.58), mat_ch, col, bevel=0.020))
    att(create_cylinder(name + "_BackTopArch", 0.21, 0.065, (0, 0.185, 0.72), mat_ch, col, rotation=(math.pi * 0.5, 0, 0), segments=24))
    if with_cobalt_cushion:
        # UET Royal Cobalt throw cushion / sash turning BTC white chairs into styled Photobooth seating!
        att(create_box(name + "_CobaltCushion", (0.38, 0.36, 0.055), (0, -0.02, 0.465), mat_cobalt, col, bevel=0.018))
        att(create_box(name + "_CobaltSash",    (0.43, 0.072, 0.10),  (0,  0.185, 0.62), mat_cobalt, col, bevel=0.010))
    return root


def build_btc_tables_chairs_and_stations(col_tables, col_props):
    mat_white = make_pbr_mat("Mat_V5_White", PALETTE["white"], roughness=0.30, coat=0.20)
    mat_cobalt = make_pbr_mat("Mat_V5_Cobalt", PALETTE["cobalt"], roughness=0.45)
    mat_navy = make_pbr_mat("Mat_V5_Navy", PALETTE["navy"], roughness=0.38)
    mat_cyan = make_pbr_mat("Mat_V5_Cyan", PALETTE["cyan"], roughness=0.25)
    mat_cyan_glow = make_pbr_mat("Mat_V5_CyanGlow", PALETTE["cyan"], roughness=0.18, emission_strength=2.6)
    mat_silver = make_pbr_mat("Mat_V5_Silver", PALETTE["silver"], roughness=0.22, metallic=0.88)
    mat_bin_green = make_pbr_mat("Mat_V5_BinGreen", PALETTE["bin_green"], roughness=0.36)
    mat_bin_blue = make_pbr_mat("Mat_V5_BinBlue", PALETTE["bin_blue"], roughness=0.36)
    mat_bin_orange = make_pbr_mat("Mat_V5_BinOrange", PALETTE["bin_orange"], roughness=0.36)
    mat_sprout = make_pbr_mat("Mat_V5_Sprout", PALETTE["sprout"], roughness=0.45)
    mat_soil = make_pbr_mat("Mat_V5_Soil", PALETTE["soil"], roughness=0.85)
    mat_red_led = make_pbr_mat("Mat_V5_RedLED", PALETTE["red_led"], roughness=0.18, emission_strength=3.5)
    mat_glass_dome = make_pbr_mat("Mat_V5_IoTDome", "#E6F8FF", roughness=0.04, specular=0.75, transmission=0.92, ior=1.48)
    mat_black = make_pbr_mat("Mat_V5_Black", PALETTE["black"], roughness=0.42)

    # --- 4 AUTHENTIC BTC WHITE CHAIRS (2 staff behind tables + 2 neatly tucked rear corners leaving full backdrop open!) ---
    create_btc_white_chair("BTC_Chair_Corner_L", (-2.05,  0.98), math.radians(-22), col_tables, with_cobalt_cushion=True)
    create_btc_white_chair("BTC_Chair_Corner_R", ( 2.05,  0.98), math.radians( 22), col_tables, with_cobalt_cushion=True)
    create_btc_white_chair("BTC_Chair_Staff_1",  (-0.92,  0.56), math.radians( 8),  col_tables, with_cobalt_cushion=False)
    create_btc_white_chair("BTC_Chair_Staff_2",  ( 0.92,  0.56), math.radians(-8),  col_tables, with_cobalt_cushion=False)

    # --- EXACTLY 2 STANDARD BTC RECTANGULAR BANQUET TABLES (1.44m x 0.66m x 0.75m, clean subtle +-8 deg V-angle!) ---
    tw, td, th = 1.44, 0.66, 0.75

    def make_btc_table(name, loc, rot_z, tex_file, mat_name):
        root = bpy.data.objects.new(name + "_Root", None)
        root.location = (loc[0], loc[1], CARPET_Z)
        root.rotation_euler = (0.0, 0.0, rot_z)
        link_obj(root, col_tables)
        def att(o):
            o.parent = root
            return o
        # Clean white tabletop + Cobalt draped side covers (hiding BTC red cloth!) + taut front Hiflex skirt!
        att(create_box(name + "_Top", (tw, td, 0.036), (0, 0, th - 0.018), mat_white, col_tables, bevel=0.005))
        att(create_box(name + "_CobaltBody", (tw - 0.01, td - 0.01, th - 0.036), (0, 0, (th - 0.036) * 0.5), mat_cobalt, col_tables))
        mat_sk = make_image_mat(mat_name, tex_file, use_alpha=False, emission_strength=0.05, roughness=0.54)
        att(create_textured_plane(name + "_FrontHiflex", tw, th - 0.025, (0, -td * 0.5 - 0.004, (th - 0.025) * 0.5), mat_sk, col_tables))
        return root

    t1_root = make_btc_table("BTC_Table_01_Left",  (-0.92, -0.18), math.radians(8.0),  "v5_table_1_skirt.png", "Mat_V5_Table1")
    t2_root = make_btc_table("BTC_Table_02_Right", ( 0.92, -0.18), math.radians(-8.0), "v5_table_2_skirt.png", "Mat_V5_Table2")

    def att1(o):
        o.parent = t1_root
        return o
    def att2(o):
        o.parent = t2_root
        return o

    # --- TABLE 1: MICROMOUSE MAZE + 4 ORIGINAL MICROMOUSE BOTS + LINE FOLLOWER + LAPTOP
    #              + 2 ORIGINAL TUTORIAL KITS (RED & YELLOW) + ORIGINAL RESEARCH DRONE (2W/2B LEGS)
    #              + TRẠM 4 IoT GLASS DOME + 4-DOF ROBOT ARM + 3 MINI TRASH BINS ---
    mat_pcb_purple = make_pbr_mat("Mat_V5_PCBPurple", PALETTE["pcb_purple"], roughness=0.32, coat=0.25)
    mat_wheel_teal = make_pbr_mat("Mat_V5_WheelTeal", PALETTE["wheel_teal"], roughness=0.35)
    mat_wheel_red  = make_pbr_mat("Mat_V5_WheelRed",  PALETTE["wheel_red"],  roughness=0.32)
    mat_kit_yel    = make_pbr_mat("Mat_V5_KitYellow", PALETTE["kit_yellow"], roughness=0.34)
    mat_lcd_grn    = make_pbr_mat("Mat_V5_KitLCD",    PALETTE["kit_lcd_green"], roughness=0.22, emission_strength=0.35)
    mat_milk_wh    = make_pbr_mat("Mat_V5_MilkWheel", "#EDF2F7", roughness=0.26, transmission=0.25)
    mat_brass      = make_pbr_mat("Mat_V5_Brass",     PALETTE["brass"], roughness=0.25, metallic=0.88)
    mat_adder_tan  = make_pbr_mat("Mat_V5_AdderTan",  PALETTE["adder_pcb_tan"], roughness=0.45)
    mat_adder_grn  = make_pbr_mat("Mat_V5_AdderGrn",  PALETTE["adder_base_grn"], roughness=0.36)
    mat_stamp_red  = make_pbr_mat("Mat_V5_StampRed",  PALETTE["stamp_red"], roughness=0.22, coat=0.45)
    mat_royal      = make_pbr_mat("Mat_V5_RoyalBlue", PALETTE["royal_blue"], roughness=0.35)

    # 1A. Micromouse Maze (Table 1 Left: X=-0.45, Y=-0.07, 0.42m x 0.42m)
    mz_x, mz_y = -0.45, -0.07
    ms = 0.42
    att1(create_box("V5_T1_MazeBase", (ms, ms, 0.012), (mz_x, mz_y, th + 0.006), mat_navy, col_props, bevel=0.002))
    wh = 0.038
    wz = th + 0.012 + wh * 0.5
    hw = ms * 0.5 - 0.007
    for tag, sz, pos in (
        ("N", (ms, 0.010, wh), (mz_x, mz_y + hw, wz)),
        ("S", (ms, 0.010, wh), (mz_x, mz_y - hw, wz)),
        ("W", (0.010, ms, wh), (mz_x - hw, mz_y, wz)),
        ("E", (0.010, ms, wh), (mz_x + hw, mz_y, wz)),
    ):
        att1(create_box(f"V5_T1_W_{tag}", sz, pos, mat_white, col_props))
        att1(create_box(f"V5_T1_R_{tag}", (sz[0], sz[1], 0.005), (pos[0], pos[1], wz + wh * 0.5 + 0.0025), mat_cobalt, col_props))
    for idx, (sz, (dx, dy)) in enumerate((
        ((0.20, 0.008, wh), (-0.06, 0.09)),
        ((0.18, 0.008, wh), ( 0.06, -0.08)),
        ((0.008, 0.16, wh), (-0.09, -0.02)),
        ((0.008, 0.15, wh), ( 0.09,  0.03)),
    )):
        att1(create_box(f"V5_T1_In_{idx}", sz, (mz_x + dx, mz_y + dy, wz), mat_white, col_props))

    # 1B. ALL 4 ORIGINAL MICROMOUSE ROBOTS (image2, image9, image10, image11)
    mz_z = th + 0.012
    # Bot A (image2): White PCB, translucent white wheels, blue STM32 board, red driver
    bA = bpy.data.objects.new("V5_MM_BotA_White_Root", None)
    bA.location = (mz_x - 0.10, mz_y - 0.12, mz_z)
    bA.rotation_euler = (0, 0, math.radians(-12))
    att1(bA)
    link_obj(bA, col_props)
    for o in (
        create_box("MM_A_PCB",    (0.066, 0.076, 0.004), (0, 0, 0.014), mat_white, col_props, bevel=0.002),
        create_cylinder("MM_A_WL", 0.016, 0.010, (-0.036, 0.006, 0.016), mat_milk_wh, col_props, rotation=(0, math.pi * 0.5, 0), segments=16),
        create_cylinder("MM_A_WR", 0.016, 0.010, ( 0.036, 0.006, 0.016), mat_milk_wh, col_props, rotation=(0, math.pi * 0.5, 0), segments=16),
        create_box("MM_A_STM32",  (0.044, 0.018, 0.008), (0, -0.018, 0.020), mat_royal, col_props),
        create_box("MM_A_RedDrv", (0.018, 0.018, 0.007), (0.016, 0.022, 0.019), mat_wheel_red, col_props),
        create_box("MM_A_Motors", (0.042, 0.016, 0.012), (0, 0.006, 0.022), mat_black, col_props),
    ):
        o.parent = bA

    # Bot B (image9): Purple rounded-front PCB, black taped battery pack, dark wheels w/ white gear rims, 4 black IR blocks
    bB = bpy.data.objects.new("V5_MM_BotB_PurpleBat_Root", None)
    bB.location = (mz_x + 0.11, mz_y - 0.13, mz_z)
    bB.rotation_euler = (0, 0, math.radians(18))
    att1(bB)
    link_obj(bB, col_props)
    for o in (
        create_box("MM_B_PCB",    (0.068, 0.076, 0.004), (0, 0, 0.014), mat_pcb_purple, col_props, bevel=0.003),
        create_cylinder("MM_B_WL", 0.016, 0.009, (-0.036, 0.012, 0.016), mat_black, col_props, rotation=(0, math.pi * 0.5, 0), segments=16),
        create_cylinder("MM_B_WR", 0.016, 0.009, ( 0.036, 0.012, 0.016), mat_black, col_props, rotation=(0, math.pi * 0.5, 0), segments=16),
        create_cylinder("MM_B_GL", 0.017, 0.003, (-0.031, 0.012, 0.016), mat_white, col_props, rotation=(0, math.pi * 0.5, 0), segments=16),
        create_cylinder("MM_B_GR", 0.017, 0.003, ( 0.031, 0.012, 0.016), mat_white, col_props, rotation=(0, math.pi * 0.5, 0), segments=16),
        create_box("MM_B_Batt",   (0.038, 0.026, 0.018), (0.0, 0.002, 0.025), mat_black, col_props, rotation=(0, 0, math.radians(24)), bevel=0.004),
        create_box("MM_B_IR1",    (0.010, 0.010, 0.012), (-0.022, -0.026, 0.022), mat_black, col_props),
        create_box("MM_B_IR2",    (0.010, 0.010, 0.012), (-0.007, -0.031, 0.022), mat_black, col_props),
        create_box("MM_B_IR3",    (0.010, 0.010, 0.012), ( 0.009, -0.031, 0.022), mat_black, col_props),
        create_box("MM_B_IR4",    (0.010, 0.010, 0.012), ( 0.023, -0.024, 0.022), mat_black, col_props),
    ):
        o.parent = bB

    # Bot C (image10 FlashBot): Purple PCB, bright RED wheels, central silver motor, colorful wire loop
    bC = bpy.data.objects.new("V5_MM_BotC_FlashBot_Root", None)
    bC.location = (mz_x - 0.11, mz_y + 0.11, mz_z)
    bC.rotation_euler = (0, 0, math.radians(-22))
    att1(bC)
    link_obj(bC, col_props)
    for o in (
        create_box("MM_C_PCB",    (0.066, 0.076, 0.004), (0, 0, 0.014), mat_pcb_purple, col_props, bevel=0.003),
        create_cylinder("MM_C_WL", 0.017, 0.010, (-0.036, 0.008, 0.017), mat_wheel_red, col_props, rotation=(0, math.pi * 0.5, 0), segments=16),
        create_cylinder("MM_C_WR", 0.017, 0.010, ( 0.036, 0.008, 0.017), mat_wheel_red, col_props, rotation=(0, math.pi * 0.5, 0), segments=16),
        create_cylinder("MM_C_Mot", 0.008, 0.046, (0, 0.008, 0.022), mat_silver, col_props, rotation=(0, math.pi * 0.5, 0), segments=12),
        create_box("MM_C_Wires",  (0.028, 0.014, 0.010), (0, 0.024, 0.022), mat_kit_yel, col_props),
        create_cylinder("MM_C_CapL", 0.006, 0.010, (-0.014, -0.020, 0.020), mat_silver, col_props, segments=10),
        create_cylinder("MM_C_CapR", 0.006, 0.010, ( 0.014, -0.020, 0.020), mat_silver, col_props, segments=10),
    ):
        o.parent = bC

    # Bot D (image11): Black semi-circular PCB, 4 bright TEAL-GREEN wheels + teal motor bridge + ESP32 + red driver
    bD = bpy.data.objects.new("V5_MM_BotD_Teal4W_Root", None)
    bD.location = (mz_x + 0.11, mz_y + 0.11, mz_z)
    bD.rotation_euler = (0, 0, math.radians(14))
    att1(bD)
    link_obj(bD, col_props)
    for o in (
        create_box("MM_D_PCB",    (0.070, 0.080, 0.004), (0, 0, 0.014), mat_black, col_props, bevel=0.004),
        create_cylinder("MM_D_WLF", 0.015, 0.009, (-0.036, -0.004, 0.015), mat_wheel_teal, col_props, rotation=(0, math.pi * 0.5, 0), segments=16),
        create_cylinder("MM_D_WLB", 0.015, 0.009, (-0.036,  0.016, 0.015), mat_wheel_teal, col_props, rotation=(0, math.pi * 0.5, 0), segments=16),
        create_cylinder("MM_D_WRF", 0.015, 0.009, ( 0.036, -0.004, 0.015), mat_wheel_teal, col_props, rotation=(0, math.pi * 0.5, 0), segments=16),
        create_cylinder("MM_D_WRB", 0.015, 0.009, ( 0.036,  0.016, 0.015), mat_wheel_teal, col_props, rotation=(0, math.pi * 0.5, 0), segments=16),
        create_box("MM_D_Bridge", (0.056, 0.022, 0.014), (0, 0.006, 0.023), mat_wheel_teal, col_props, bevel=0.002),
        create_box("MM_D_ESP32",  (0.044, 0.020, 0.008), (0, -0.022, 0.020), mat_silver, col_props),
        create_box("MM_D_RedDrv", (0.022, 0.018, 0.008), (0.008, 0.028, 0.020), mat_wheel_red, col_props),
    ):
        o.parent = bD

    # 1C. Line Follower + Laptop behind Maze (Table 1 Rear-Left)
    lf_x, lf_y = -0.55, 0.23
    att1(create_box("V5_T1_LinePad", (0.22, 0.11, 0.004), (lf_x, lf_y, th + 0.002), mat_white, col_props))
    att1(create_box("V5_T1_LineCar", (0.09, 0.065, 0.024), (lf_x + 0.01, lf_y, th + 0.018), mat_cobalt, col_props, bevel=0.005))
    lp_x, lp_y = -0.31, 0.23
    att1(create_box("V5_T1_LapBase", (0.20, 0.13, 0.009), (lp_x, lp_y, th + 0.0045), mat_silver, col_props, rotation=(0, 0, math.radians(6))))
    att1(create_box("V5_T1_LapLid",  (0.20, 0.007, 0.125), (lp_x - 0.006, lp_y + 0.060, th + 0.066), mat_silver, col_props, rotation=(math.radians(-16), 0, math.radians(6))))
    att1(create_box("V5_T1_LapScr",  (0.184, 0.004, 0.110), (lp_x - 0.005, lp_y + 0.055, th + 0.066), mat_cyan_glow, col_props, rotation=(math.radians(-16), 0, math.radians(6))))

    # 1D. ADD MISSING — 2 AUTHENTIC TUTORIAL KITS (image5.png: RED & YELLOW breadboards on black PCB!)
    def build_tutorial_kit(name, loc, rot_z, tex_file, mat_tex_name, bread_mat):
        k_root = bpy.data.objects.new(name + "_Root", None)
        k_root.location = (loc[0], loc[1], th)
        k_root.rotation_euler = (0.0, 0.0, rot_z)
        att1(k_root)
        link_obj(k_root, col_props)
        # Mini rear easel legs holding board angled 32 deg toward visitors for crisp readability
        for ex in (-0.075, 0.075):
            leg = create_box(f"{name}_Stand_{ex:.2f}", (0.012, 0.075, 0.055), (ex, 0.020, 0.028), mat_black, col_props)
            leg.parent = k_root
        tilt = bpy.data.objects.new(name + "_Tilt", None)
        tilt.location = (0.0, 0.0, 0.048)
        tilt.rotation_euler = (math.radians(-58.0), 0.0, 0.0)  # tilted 32 deg up from horizontal, facing -Y!
        tilt.parent = k_root
        link_obj(tilt, col_props)
        kw, kh = 0.215, 0.155
        for o in (
            # Matte black PCB body + exact high-res texture (keeping dot-matrix, UNO, OLED, 8.8.8.8. 100% sharp & uncovered!)
            create_box(f"{name}_PCB", (kw, 0.005, kh), (0, 0, 0), mat_black, col_props, bevel=0.001),
            create_textured_plane(f"{name}_Gfx", kw - 0.004, kh - 0.004, (0, -0.0032, 0),
                                  make_image_mat(mat_tex_name, tex_file, use_alpha=False, emission_strength=0.06, roughness=0.45), col_props),
            # 3D Raised Green 16x2 Backlit LCD bevel frame + translucent tint (top-center)
            create_box(f"{name}_LCD_Top",    (0.066, 0.007, 0.004), (0.010, -0.006,  0.067), mat_black, col_props),
            create_box(f"{name}_LCD_Bot",    (0.066, 0.007, 0.004), (0.010, -0.006,  0.041), mat_black, col_props),
            create_box(f"{name}_LCD_L",      (0.004, 0.007, 0.028), (-0.021, -0.006, 0.054), mat_black, col_props),
            create_box(f"{name}_LCD_R",      (0.004, 0.007, 0.028), ( 0.041, -0.006, 0.054), mat_black, col_props),
            # 3D Raised RED or YELLOW Breadboard (center) with center groove
            create_box(f"{name}_Breadboard", (0.044, 0.007, 0.036), (0.013, -0.006, 0.003), bread_mat, col_props, bevel=0.0012),
            create_box(f"{name}_BB_Groove",  (0.043, 0.002, 0.003), (0.013, -0.0096, 0.003), mat_black, col_props),
            # 3D Raised Arduino details (pin headers + silver USB-B port + black IC — leaves crisp "UNO" logo 100% visible!)
            create_box(f"{name}_UNO_HdrL",   (0.004, 0.007, 0.058), (0.051, -0.006, -0.006), mat_black, col_props),
            create_box(f"{name}_UNO_HdrR",   (0.004, 0.007, 0.058), (0.090, -0.006, -0.006), mat_black, col_props),
            create_box(f"{name}_UNO_IC",     (0.008, 0.006, 0.030), (0.081, -0.005, -0.002), mat_black, col_props),
            create_box(f"{name}_USB",        (0.015, 0.010, 0.018), (0.068, -0.008, -0.039), mat_silver, col_props),
            # 3D Raised Black Buzzer cylinder (top-left) + Red DIP switch blocks
            create_cylinder(f"{name}_Buzzer", 0.008, 0.009, (-0.048, -0.007, 0.058), mat_black, col_props, rotation=(math.pi * 0.5, 0, 0), segments=14),
            create_box(f"{name}_DIP_Top",    (0.010, 0.006, 0.018), (-0.025, -0.005,  0.016), mat_wheel_red, col_props),
            create_box(f"{name}_DIP_Bot",    (0.010, 0.006, 0.018), (-0.025, -0.005, -0.007), mat_wheel_red, col_props),
        ):
            o.parent = tilt
        return k_root

    build_tutorial_kit("V5_T1_KitRed",    (-0.10, -0.15), math.radians(4.0),  "v5_tutorial_kit_red.png",    "Mat_V5_KitRed_Tex",    mat_wheel_red)
    build_tutorial_kit("V5_T1_KitYellow", ( 0.14, -0.15), math.radians(-4.0), "v5_tutorial_kit_yellow.png", "Mat_V5_KitYellow_Tex", mat_kit_yel)

    # 1E. UPGRADE TO EXACT ORIGINAL — RESEARCH QUADCOPTER DRONE (image1.png) on Table 1 Center-Rear!
    # 2 WHITE front arms + white tapered cylindrical vertical landing legs; 2 BLACK rear arms + black vertical legs!
    dq = bpy.data.objects.new("V5_T1_ResearchDrone_Root", None)
    dq.location = (0.02, 0.16, th)
    dq.rotation_euler = (0.0, 0.0, math.radians(-12.0))
    att1(dq)
    link_obj(dq, col_props)
    def att_dq(o):
        if o:
            o.parent = dq
        return o
    leg_h = 0.088
    # Open double-deck black carbon frame + flight controller + camera/rangefinder pod + colorful wires
    att_dq(create_box("DQ_DeckBot",  (0.095, 0.115, 0.005), (0, 0, leg_h - 0.012), mat_black, col_props))
    att_dq(create_box("DQ_DeckTop",  (0.090, 0.105, 0.005), (0, 0, leg_h + 0.016), mat_black, col_props))
    att_dq(create_box("DQ_FC_Stack", (0.044, 0.044, 0.016), (0, 0, leg_h + 0.026), mat_navy, col_props))
    att_dq(create_box("DQ_CoreBat",  (0.052, 0.072, 0.020), (0, 0, leg_h + 0.002), mat_cyan, col_props))
    att_dq(create_box("DQ_CamPod",   (0.036, 0.044, 0.030), (0, -0.042, leg_h - 0.026), mat_black, col_props))
    att_dq(create_cylinder("DQ_CamLens", 0.008, 0.018, (-0.014, -0.060, leg_h - 0.024), mat_black, col_props, rotation=(math.pi * 0.5, 0, 0), segments=10))
    att_dq(create_cylinder("DQ_CamLens2",0.008, 0.018, ( 0.014, -0.060, leg_h - 0.024), mat_black, col_props, rotation=(math.pi * 0.5, 0, 0), segments=10))
    # Colorful exposed research wire loops (red, yellow, orange XT60, blue)
    att_dq(create_tube_along_points("DQ_WireRed", [(-0.04, -0.02, leg_h + 0.015), (-0.06, -0.01, leg_h + 0.030), (-0.02, 0.02, leg_h + 0.025)], 0.0022, mat_wheel_red, col_props))
    att_dq(create_tube_along_points("DQ_WireYel", [( 0.04, -0.02, leg_h + 0.015), ( 0.06,  0.00, leg_h + 0.028), ( 0.02, 0.02, leg_h + 0.024)], 0.0022, mat_kit_yel, col_props))
    att_dq(create_box("DQ_XT60", (0.014, 0.010, 0.008), (0.046, -0.018, leg_h - 0.010), mat_bin_orange, col_props))
    # 4 Arms + 4 Tapered Vertical Cylindrical Landing Legs (2 WHITE front, 2 BLACK rear!) + 4 Silver Motors + 4 WHITE Props
    arm_r = 0.125
    for tag, sx, sy, is_white in (("FL", -1.0, -1.0, True), ("FR", 1.0, -1.0, True), ("BL", -1.0, 1.0, False), ("BR", 1.0, 1.0, False)):
        m_arm = mat_white if is_white else mat_black
        tip = Vector((sx * arm_r, sy * arm_r, leg_h + 0.006))
        att_dq(create_strut_between(f"DQ_Arm_{tag}", (sx * 0.035, sy * 0.035, leg_h + 0.004), tip, 0.008, m_arm, col_props, segments=8))
        # Iconic tapered cylindrical vertical landing leg under each motor (white front / black rear!)
        att_dq(create_cylinder(f"DQ_Leg_{tag}", 0.009, leg_h, (tip.x, tip.y, leg_h * 0.5), m_arm, col_props, segments=14, radius2=0.014))
        # Silver brushless motor + white 2-blade propeller
        att_dq(create_cylinder(f"DQ_Mot_{tag}", 0.014, 0.022, (tip.x, tip.y, leg_h + 0.019), mat_silver, col_props, segments=14))
        att_dq(create_box(f"DQ_Prop_{tag}", (0.145, 0.014, 0.003), (tip.x, tip.y, leg_h + 0.033), mat_white, col_props, rotation=(0, 0, math.radians(28 * sx * sy))))

    # --- TABLE 1 RIGHT: TRẠM 4 (LỒNG IoT GLASS DOME + 4-DOF ROBOT ARM + 3 MINI TRASH BINS) ---
    iot_x, iot_y = 0.36, 0.14
    att1(create_cylinder("V5_T4_IoTBase", 0.088, 0.048, (iot_x, iot_y, th + 0.024), mat_white, col_props, segments=28))
    att1(create_cylinder("V5_T4_IoTRing", 0.091, 0.009, (iot_x, iot_y, th + 0.044), mat_cyan_glow, col_props, segments=28))
    att1(create_cylinder("V5_T4_Soil", 0.076, 0.013, (iot_x, iot_y, th + 0.050), mat_soil, col_props, segments=24))
    for si, (sx, sy, sh) in enumerate(((0, 0, 0.060), (-0.030, 0.018, 0.050), (0.032, 0.015, 0.052), (-0.018, -0.028, 0.044), (0.022, -0.025, 0.048))):
        att1(create_cylinder(f"V5_T4_Stem_{si}", 0.005, sh, (iot_x + sx, iot_y + sy, th + 0.054 + sh * 0.5), mat_sprout, col_props, segments=8))
        att1(create_box(f"V5_T4_Leaf_{si}", (0.030, 0.011, 0.006), (iot_x + sx, iot_y + sy, th + 0.054 + sh), mat_sprout, col_props))
    dm = bpy.data.meshes.new("V5_T4_Dome_Mesh")
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=26, v_segments=14, radius=0.085)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -0.002], context='VERTS')
    bmesh.ops.solidify(bm, geom=list(bm.faces), thickness=0.004)
    bm.to_mesh(dm)
    bm.free()
    for p in dm.polygons:
        p.use_smooth = True
    dome = bpy.data.objects.new("V5_T4_IoT_GlassDome", dm)
    dome.location = (iot_x, iot_y, th + 0.048)
    dome.data.materials.append(mat_glass_dome)
    link_obj(dome, col_props)
    att1(dome)

    ax, ay = 0.58, 0.11
    att1(create_cylinder("V5_T4_ArmBase", 0.070, 0.030, (ax, ay, th + 0.015), mat_navy, col_props, segments=24))
    att1(create_cylinder("V5_T4_Turret",  0.048, 0.048, (ax, ay, th + 0.052), mat_cobalt, col_props, segments=20))
    att1(create_box("V5_T4_Link1", (0.036, 0.036, 0.18), (ax - 0.01, ay - 0.036, th + 0.148), mat_white, col_props, rotation=(math.radians(24), math.radians(-6), 0), bevel=0.005))
    att1(create_cylinder("V5_T4_Elbow", 0.025, 0.054, (ax - 0.02, ay - 0.080, th + 0.230), mat_silver, col_props, rotation=(0, math.pi * 0.5, 0), segments=18))
    att1(create_box("V5_T4_Link2", (0.030, 0.155, 0.030), (ax - 0.030, ay - 0.155, th + 0.212), mat_white, col_props, rotation=(math.radians(-16), 0, math.radians(-8)), bevel=0.004))
    for gx in (-0.016, 0.016):
        att1(create_box(f"V5_T4_Grip_{gx:.2f}", (0.008, 0.016, 0.048), (ax - 0.040 + gx, ay - 0.226, th + 0.158), mat_silver, col_props))
    for tag, bx, bmat in (("Green", 0.38, mat_bin_green), ("Blue", 0.49, mat_bin_blue), ("Orange", 0.60, mat_bin_orange)):
        att1(create_box(f"V5_T4_Bin_{tag}", (0.074, 0.074, 0.096), (bx, -0.21, th + 0.048), bmat, col_props, bevel=0.005))
        att1(create_box(f"V5_T4_Rim_{tag}", (0.080, 0.080, 0.010), (bx, -0.21, th + 0.096), mat_white, col_props))

    # --- TABLE 2 LEFT-FRONT: ADD MISSING — BỘ CỘNG BIT 6 TẦNG PCB TOWER + CON DẤU ĐỎ (image7.png!) ---
    ba = bpy.data.objects.new("V5_T2_BinaryAdder6Tier_Root", None)
    ba.location = (-0.54, -0.04, th)
    ba.rotation_euler = (0.0, 0.0, math.radians(10.0))
    att2(ba)
    link_obj(ba, col_props)
    def att_ba(o):
        if o:
            o.parent = ba
        return o
    # Emerald-green wider base PCB on 4 short brass standoffs
    att_ba(create_box("BA_BasePCB", (0.145, 0.225, 0.004), (0, 0, 0.016), mat_adder_grn, col_props))
    for bx_s in (-0.064, 0.064):
        for by_s in (-0.104, 0.104):
            att_ba(create_cylinder(f"BA_Foot_{bx_s:.2f}_{by_s:.2f}", 0.004, 0.015, (bx_s, by_s, 0.008), mat_brass, col_props, segments=6))
    # Front control strip on base PCB: green 16-pin screw terminal bar + 2 rows of 8 toggle switches + glowing red LEDs!
    att_ba(create_box("BA_TermBar", (0.128, 0.016, 0.016), (0, -0.024, 0.026), mat_adder_grn, col_props))
    for row_i, ry_s in enumerate((-0.056, -0.088)):
        for sw_i in range(8):
            sx_s = -0.052 + sw_i * 0.015
            att_ba(create_box(f"BA_Sw_{row_i}_{sw_i}", (0.007, 0.008, 0.012), (sx_s, ry_s, 0.024), mat_silver, col_props))
            att_ba(create_cylinder(f"BA_LED_{row_i}_{sw_i}", 0.0032, 0.008, (sx_s, ry_s + 0.011, 0.023), mat_red_led, col_props, segments=8))
    # 6 Horizontal Stacked Olive-Tan PCB Plates held by 4 vertical brass hex standoffs!
    tower_y = 0.044
    z_tier0 = 0.046
    tier_dz = 0.033
    for bx_s in (-0.054, 0.054):
        for by_s in (-0.054, 0.054):
            att_ba(create_cylinder(f"BA_Post_{bx_s:.2f}_{by_s:.2f}", 0.0042, tier_dz * 5 + 0.032, (bx_s, tower_y + by_s, z_tier0 + tier_dz * 2.5 - 0.014), mat_brass, col_props, segments=6))
    for ti in range(6):
        zt = z_tier0 + ti * tier_dz
        att_ba(create_box(f"BA_Plate_{ti}", (0.128, 0.128, 0.0035), (0, tower_y, zt), mat_adder_tan, col_props))
        # Tiny blue resistors & black transistors on each plate (extra dense on visible top plate #5!)
        n_comp = 10 if ti == 5 else 3
        for ci in range(n_comp):
            cx_c = -0.038 + (ci % 5) * 0.019
            cy_c = tower_y - 0.028 + (ci // 5) * 0.038
            att_ba(create_cylinder(f"BA_Q_{ti}_{ci}", 0.0032, 0.010, (cx_c, cy_c, zt + 0.007), mat_black, col_props, segments=8))
            att_ba(create_box(f"BA_R_{ti}_{ci}", (0.009, 0.0035, 0.0035), (cx_c + 0.006, cy_c - 0.008, zt + 0.004), mat_royal, col_props))
    # Green screw-terminal blocks on top PCB plate (front-left & back-right, exact match to image7.png!)
    z_top_p = z_tier0 + 5 * tier_dz
    att_ba(create_box("BA_TopTerm_FL", (0.016, 0.026, 0.020), (-0.052, tower_y - 0.038, z_top_p + 0.012), mat_adder_grn, col_props))
    att_ba(create_box("BA_TopTerm_BR", (0.026, 0.016, 0.020), ( 0.044, tower_y + 0.048, z_top_p + 0.012), mat_adder_grn, col_props))
    # Vertical side wire harness running down left edge + red/blue power wires on right
    att_ba(create_tube_along_points("BA_SideWireW", [(-0.066, tower_y - 0.038, z_top_p + 0.005), (-0.072, tower_y - 0.030, z_tier0 + 0.08), (-0.068, tower_y - 0.045, 0.022)], 0.0025, mat_white, col_props))
    att_ba(create_tube_along_points("BA_SideWireB", [(-0.068, tower_y - 0.044, z_top_p + 0.003), (-0.075, tower_y - 0.036, z_tier0 + 0.08), (-0.070, tower_y - 0.050, 0.022)], 0.0025, mat_black, col_props))
    att_ba(create_tube_along_points("BA_PwrRed", [(0.064, -0.020, 0.024), (0.088, -0.035, 0.034), (0.074, -0.068, 0.020)], 0.0022, mat_wheel_red, col_props))
    att_ba(create_tube_along_points("BA_PwrBlue",[(0.064, -0.028, 0.024), (0.086, -0.045, 0.030), (0.076, -0.075, 0.020)], 0.0022, mat_royal, col_props))

    # Bright RED Self-Inking Rectangular Stamp ("Con dấu đỏ", image7.png!) right beside front-left of Binary Adder!
    st = bpy.data.objects.new("V5_T2_RedStamp_Root", None)
    st.location = (-0.64, -0.21, th)
    st.rotation_euler = (0.0, 0.0, math.radians(-18.0))
    att2(st)
    link_obj(st, col_props)
    for o in (
        create_box("Stamp_DarkBase",   (0.066, 0.042, 0.020), (0, 0, 0.010), mat_black, col_props, bevel=0.003),
        create_box("Stamp_RedBody",    (0.070, 0.046, 0.048), (0, 0, 0.042), mat_stamp_red, col_props, bevel=0.007),
        create_box("Stamp_TopLabel",   (0.052, 0.028, 0.004), (0, 0, 0.066), mat_white, col_props, bevel=0.001),
        create_box("Stamp_FrontLabel", (0.048, 0.003, 0.016), (0, -0.0235, 0.036), mat_white, col_props),
    ):
        o.parent = st

    # --- TABLE 2 CENTER-LEFT: TRẠM 2 (STEADY HAND 1.5m) ---
    sx, sy = -0.15, 0.02
    att2(create_box("V5_T2_Base", (0.46, 0.22, 0.044), (sx, sy, th + 0.022), mat_white, col_props, bevel=0.005))
    att2(create_box("V5_T2_Rim",  (0.464, 0.014, 0.015), (sx, sy - 0.106, th + 0.022), mat_cobalt, col_props))
    for px in (-0.185, 0.185):
        att2(create_cylinder(f"V5_T2_Post_{px:.2f}", 0.012, 0.10, (sx + px, sy, th + 0.090), mat_cobalt, col_props, segments=14))
    att2(create_cylinder("V5_T2_RedLED", 0.020, 0.032, (sx - 0.13, sy - 0.062, th + 0.060), mat_red_led, col_props, segments=18))
    att2(create_cylinder("V5_T2_Buzzer", 0.018, 0.022, (sx + 0.13, sy - 0.062, th + 0.055), mat_navy, col_props, segments=18))
    att2(create_tube_along_points("V5_T2_Wire150", [
        (sx - 0.185, sy, th + 0.130), (sx - 0.14, sy, th + 0.295), (sx - 0.07, sy, th + 0.160),
        (sx,         sy, th + 0.345), (sx + 0.06, sy, th + 0.180), (sx + 0.12, sy, th + 0.305), (sx + 0.185, sy, th + 0.130)
    ], 0.0052, mat_silver, col_props))
    att2(create_cylinder("V5_T2_Wand", 0.010, 0.115, (sx - 0.12, sy - 0.135, th + 0.078), mat_cobalt, col_props, rotation=(math.radians(65), math.radians(-12), 0), segments=14))

    # --- TABLE 2 RIGHT: TRẠM 3 (VISA WHEEL 8 LANG + LANG x CODE + 45 CARDS + PASSPORT) ---
    wx, wy = 0.28, 0.03
    wr = 0.164
    wzc = th + 0.214
    att2(create_box("V5_T3_WheelBase", (0.20, 0.14, 0.018), (wx, wy, th + 0.009), mat_white, col_props, bevel=0.004))
    for lx in (-0.050, 0.050):
        att2(create_box(f"V5_T3_Leg_{lx:.2f}", (0.017, 0.020, 0.20), (wx + lx, wy + 0.024, th + 0.110), mat_cobalt, col_props, rotation=(0, math.radians(-lx * 80), 0)))
    att2(create_cylinder("V5_T3_Disc", wr - 0.003, 0.014, (wx, wy + 0.006, wzc), mat_white, col_props, rotation=(math.pi * 0.5, 0, 0), segments=32))
    att2(create_textured_plane("V5_T3_WheelGraphic", wr * 2.0, wr * 2.0, (wx, wy - 0.004, wzc), make_image_mat("Mat_V5_VisaWheel", "v4_visa_wheel.png", use_alpha=True, emission_strength=0.06, alpha_cutoff=0.25), col_props))
    att2(create_cylinder("V5_T3_Hub", 0.012, 0.016, (wx, wy - 0.008, wzc), mat_silver, col_props, rotation=(math.pi * 0.5, 0, 0), segments=16))

    lb_x, lb_y = 0.56, 0.06
    lb_w, lb_h = 0.20, 0.270
    lb_rot = (math.radians(-12), 0.0, math.radians(-12))
    att2(create_box("V5_T3_LangBack", (lb_w + 0.012, 0.012, lb_h + 0.012), (lb_x, lb_y + 0.006, th + 0.012 + lb_h * 0.5), mat_white, col_props, rotation=lb_rot))
    att2(create_textured_plane("V5_T3_LangGraphic", lb_w, lb_h, (lb_x - 0.002, lb_y - 0.003, th + 0.012 + lb_h * 0.5), make_image_mat("Mat_V5_LangCode", "v4_lang_code_board.png", use_alpha=False, emission_strength=0.05), col_props, rotation=lb_rot))
    att2(create_box("V5_T3_PassStack", (0.105, 0.075, 0.018), (0.54, -0.19, th + 0.009), mat_white, col_props, rotation=(0, 0, math.radians(-10))))
    att2(create_box("V5_T3_45Cards",   (0.070, 0.050, 0.025), (0.39, -0.20, th + 0.0125), mat_cyan, col_props, rotation=(0, 0, math.radians(10))))


# ==============================================================================
# 4. CENTER-REAR HỘP QUÀ KHÔNG GIAN + OVERHEAD 1.5m UAV + 4 OWNED UET EXHIBITS + FRONT ROBOT RUNWAY
# ==============================================================================

def build_exhibits_uav_gift_and_front(col_exhibits, col_uav):
    mat_white = make_pbr_mat("Mat_V5_White", PALETTE["white"], roughness=0.28, coat=0.25)
    mat_cobalt = make_pbr_mat("Mat_V5_Cobalt", PALETTE["cobalt"], roughness=0.36, metallic=0.12)
    mat_navy = make_pbr_mat("Mat_V5_Navy", PALETTE["navy"], roughness=0.38)
    mat_cyan_led = make_pbr_mat("Mat_V5_USB_CyanLED", PALETTE["cyan"], roughness=0.15, emission_strength=11.0)
    mat_silver = make_pbr_mat("Mat_V5_Silver", PALETTE["silver"], roughness=0.20, metallic=0.90)
    mat_black = make_pbr_mat("Mat_V5_Black", PALETTE["black"], roughness=0.40)
    mat_cel_org = make_pbr_mat("Mat_V5_CelOrange", PALETTE["cel_orange"], roughness=0.34)
    mat_signal = make_pbr_mat("Mat_V5_SignalCyan", PALETTE["cyan"], roughness=0.16, emission_strength=0.65, alpha=0.48)
    mat_yellow = make_pbr_mat("Mat_V5_YellowCap", PALETTE["yellow_cap"], roughness=0.35)
    mat_canvas = make_pbr_mat("Mat_V5_Canvas", "#F6F8FB", roughness=0.84, bump_scale=150.0, bump_strength=0.06)

    # --- A. CENTER-REAR HỘP QUÀ KHÔNG GIAN ON DRAPED CARTON RISER (X=0.00, Y=+0.78m — 0 VND FURNITURE!) ---
    gx, gy = 0.00, 0.78
    create_box("V5_Gift_DrapedRiser", (0.76, 0.56, 0.36), (gx, gy, CARPET_Z + 0.18), mat_cobalt, col_exhibits, bevel=0.010)
    gz0 = CARPET_Z + 0.36
    gs = 0.46
    create_box("V5_GiftCube_Body", (gs, gs, gs), (gx - 0.10, gy, gz0 + gs * 0.5), mat_white, col_exhibits, bevel=0.010)
    create_box("V5_GiftCube_Lid",  (gs + 0.022, gs + 0.022, 0.060), (gx - 0.10, gy, gz0 + gs + 0.028), mat_cobalt, col_exhibits, bevel=0.008)
    create_textured_plane("V5_GiftCube_Front", gs - 0.03, gs - 0.03, (gx - 0.10, gy - gs * 0.5 - 0.004, gz0 + gs * 0.5), make_image_mat("Mat_V5_GiftCube", "v4_gift_cube.png", use_alpha=False, emission_strength=0.05), col_exhibits)
    # Sample ONE UET Blueprint Tote + 5-Star Boarding Passes + Sticker sheet neatly beside Gift Cube on riser!
    tote_p = bpy.data.objects.new("V5_Sample_Tote_Piv", None)
    tote_p.location = (gx + 0.25, gy + 0.02, gz0)
    tote_p.rotation_euler = (0, 0, math.radians(-14))
    link_obj(tote_p, col_exhibits)
    for o in (
        create_box("V5_Tote_Body", (0.24, 0.08, 0.27), (0, 0, 0.135), mat_canvas, col_exhibits, bevel=0.010),
        create_box("V5_Tote_Base", (0.244, 0.084, 0.06), (0, 0, 0.03), mat_cobalt, col_exhibits, bevel=0.008),
        create_textured_plane("V5_Tote_Gfx", 0.21, 0.21, (0, -0.044, 0.15), make_image_mat("Mat_V5_Tote", "v4_merch_tote.png", use_alpha=False, emission_strength=0.0, contrast=0.22), col_exhibits),
    ):
        o.parent = tote_p
    for sy_o in (-0.024, 0.024):
        sp = create_tube_along_points(f"V5_Tote_Strap_{sy_o:.3f}", [(-0.06, sy_o, 0.26), (-0.05, sy_o, 0.37), (0, sy_o, 0.40), (0.05, sy_o, 0.37), (0.06, sy_o, 0.26)], 0.007, mat_cobalt, col_exhibits)
        sp.parent = tote_p
    create_floor_textured_plane("V5_Sample_Stickers", 0.18, 0.18, (gx + 0.24, gy - 0.16, gz0 + 0.006), make_image_mat("Mat_V5_Stickers", "v4_merch_stickers.png", use_alpha=True, emission_strength=0.04, alpha_cutoff=0.2), col_exhibits)
    create_textured_plane("V5_Sample_Pass", 0.095, 0.15, (gx + 0.19, gy - 0.23, gz0 + 0.075), make_image_mat("Mat_V5_Pass", "v4_merch_boarding_pass.png", use_alpha=True, emission_strength=0.04, alpha_cutoff=0.2), col_exhibits, rotation=(math.radians(-16), 0, math.radians(-12)))

    # --- B. BACK-RIGHT BORROWED EMBEDDED LCD 30 & PCB DISPLAY (EXACT ORIGINAL image6.jpg, 0 CLIPPING!) ---
    mat_royal     = make_pbr_mat("Mat_V5_RoyalBlue", PALETTE["royal_blue"], roughness=0.35)
    mat_sky_cyan  = make_pbr_mat("Mat_V5_SkyCyan",   PALETTE["sky_cyan"],   roughness=0.32)
    mat_wire_red  = make_pbr_mat("Mat_V5_WireRed",   PALETTE["block_red"],  roughness=0.38)
    mat_wire_grn  = make_pbr_mat("Mat_V5_WireGrn",   PALETTE["block_green"],roughness=0.38)
    mat_wire_yel  = make_pbr_mat("Mat_V5_WireYel",   PALETTE["block_yellow"],roughness=0.38)
    mat_cardboard = make_pbr_mat("Mat_V5_Cardboard", PALETTE["cardboard"],  roughness=0.78)
    mat_olive     = make_pbr_mat("Mat_V5_OliveBase", PALETTE["olive_base"], roughness=0.72)
    mat_bamboo    = make_pbr_mat("Mat_V5_BambooTan", PALETTE["bamboo_tan"], roughness=0.66)
    mat_mint_dish = make_pbr_mat("Mat_V5_MintDish",  PALETTE["mint_dish"],  roughness=0.45)
    mat_teal_wing = make_pbr_mat("Mat_V5_TealWing",  PALETTE["teal_wing"],  roughness=0.14, specular=0.65, alpha=0.46)
    mat_blk_blue  = make_pbr_mat("Mat_V5_BlkBlue",   PALETTE["block_blue"], roughness=0.36)
    mat_blk_red   = make_pbr_mat("Mat_V5_BlkRed",    PALETTE["block_red"],  roughness=0.36)
    mat_blk_grn   = make_pbr_mat("Mat_V5_BlkGrn",    PALETTE["block_green"],roughness=0.36)
    mat_blk_yel   = make_pbr_mat("Mat_V5_BlkYel",    PALETTE["block_yellow"],roughness=0.36)
    mat_milk_wh   = make_pbr_mat("Mat_V5_MilkWheel", "#EDF2F7", roughness=0.26, transmission=0.25)

    # --- B. LEFT INTERIOR WALL EMBEDDED LCD 30 & PCB DISPLAY (V5.3 BALANCED SYMMETRY WITH RIGHT-WALL QR, 0 CLIPPING!) ---
    er_root = bpy.data.objects.new("V5_BackRight_Electronics_Root", None)
    er_root.location = (-2.16, -0.35, CARPET_Z)
    er_root.rotation_euler = (0.0, 0.0, math.radians(82.0))  # Facing +X & slightly -Y right into booth & cameras!
    link_obj(er_root, col_exhibits)
    def att_er(o):
        o.parent = er_root
        return o
    att_er(create_box("V5_ER_DrapedStand", (0.92, 0.36, 0.62), (0, 0, 0.31), mat_cobalt, col_exhibits, bevel=0.008))

    # Embedded LCD 30 (left on stand — EXACT image6.jpg: 3D buttons, 3D knobs, 4 PVC conduits + colorful wire loops!)
    em_p = bpy.data.objects.new("V5_Em_Piv", None)
    em_p.location = (-0.21, 0.0, 0.82)
    em_p.rotation_euler = (math.radians(-16), 0, 0)
    em_p.parent = er_root
    link_obj(em_p, col_exhibits)
    for o in (
        create_box("V5_Em_Box", (0.42, 0.08, 0.33), (0, 0, 0), mat_royal, col_exhibits, bevel=0.006),
        create_textured_plane("V5_Em_Gfx", 0.40, 0.315, (0, -0.043, 0), make_image_mat("Mat_V5_Emb30", "v4_embedded_uet30.png", use_alpha=False, emission_strength=0.06), col_exhibits),
        # 3D raised round buttons down left column (aligned to v4_embedded_uet30.png: royal blue, sky cyan, white)
        create_cylinder("V5_Em_BtnBlue",  0.019, 0.014, (-0.140, -0.048,  0.088), mat_royal, col_exhibits, rotation=(math.pi * 0.5, 0, 0), segments=18),
        create_cylinder("V5_Em_BtnCyan",  0.019, 0.014, (-0.140, -0.048,  0.024), mat_sky_cyan, col_exhibits, rotation=(math.pi * 0.5, 0, 0), segments=18),
        create_cylinder("V5_Em_BtnWhite", 0.019, 0.014, (-0.140, -0.048, -0.040), mat_white, col_exhibits, rotation=(math.pi * 0.5, 0, 0), segments=18),
        # 3D raised rotary knobs along bottom (aligned to v4_embedded_uet30.png: black, sky cyan, royal blue)
        create_cylinder("V5_Em_KnobBlk",  0.019, 0.016, (-0.075, -0.049, -0.080), mat_black, col_exhibits, rotation=(math.pi * 0.5, 0, 0), segments=18),
        create_cylinder("V5_Em_KnobCyan", 0.019, 0.016, ( 0.002, -0.049, -0.080), mat_sky_cyan, col_exhibits, rotation=(math.pi * 0.5, 0, 0), segments=18),
        create_cylinder("V5_Em_KnobBlue", 0.019, 0.016, ( 0.078, -0.049, -0.080), mat_royal, col_exhibits, rotation=(math.pi * 0.5, 0, 0), segments=18),
        # 4 PVC side conduits sticking out LEFT edge (3 white upper + 1 sky-blue bottom, exact image6.jpg!)
        create_cylinder("V5_Em_PVC1", 0.017, 0.055, (-0.232, 0.0,  0.105), mat_white, col_exhibits, rotation=(0, math.pi * 0.5, 0), segments=14),
        create_cylinder("V5_Em_PVC2", 0.017, 0.055, (-0.232, 0.0,  0.035), mat_white, col_exhibits, rotation=(0, math.pi * 0.5, 0), segments=14),
        create_cylinder("V5_Em_PVC3", 0.017, 0.055, (-0.232, 0.0, -0.042), mat_white, col_exhibits, rotation=(0, math.pi * 0.5, 0), segments=14),
        create_cylinder("V5_Em_PVC4", 0.017, 0.055, (-0.232, 0.0, -0.112), mat_sky_cyan, col_exhibits, rotation=(0, math.pi * 0.5, 0), segments=14),
        # Colorful curved multi-wire loops bridging the 4 left PVC conduits
        create_tube_along_points("V5_Em_WLoop1", [(-0.255, 0, 0.105), (-0.315, -0.01, 0.04), (-0.310, 0.01, -0.04), (-0.255, 0, -0.112)], 0.0045, mat_wire_red, col_exhibits),
        create_tube_along_points("V5_Em_WLoop2", [(-0.255, 0.006, 0.100), (-0.300, -0.015, 0.03), (-0.298, -0.010, -0.05), (-0.255, 0.005, -0.108)], 0.0040, mat_wire_grn, col_exhibits),
        create_tube_along_points("V5_Em_WLoop3", [(-0.255, -0.006, 0.035), (-0.295, -0.012, -0.01), (-0.290, 0.006, -0.06), (-0.255, -0.005, -0.110)], 0.0040, mat_wire_yel, col_exhibits),
        create_tube_along_points("V5_Em_WLoop4", [(-0.255, 0.004, 0.035), (-0.285, 0.010, 0.00), (-0.282, -0.008, -0.042), (-0.255, 0.002, -0.042)], 0.0038, mat_black, col_exhibits),
    ):
        o.parent = em_p

    # PCB Board (right on stand — EXACT image6.jpg: leaves crisp "ONE UET / VNU-UET" center IC uncovered while raising black ICs, relay, yellow cap & banded resistors!)
    pcb_p = bpy.data.objects.new("V5_PCB_Piv", None)
    pcb_p.location = (0.23, 0.0, 0.84)
    pcb_p.rotation_euler = (math.radians(-16), 0, 0)
    pcb_p.parent = er_root
    link_obj(pcb_p, col_exhibits)
    for o in (
        create_box("V5_PCB_Frame",  (0.40, 0.032, 0.40), (0, 0, 0), mat_white, col_exhibits, bevel=0.004),
        create_textured_plane("V5_PCB_Gfx", 0.375, 0.375, (0, -0.019, 0), make_image_mat("Mat_V5_PCB", "v4_pcb_board_uet.png", use_alpha=False, emission_strength=0.06), col_exhibits),
        # Raised 3D perimeter frame around central white ONE UET IC (leaves ONE UET / VNU-UET text 100% legible!)
        create_box("V5_PCB_IC_T",   (0.092, 0.008, 0.006), (0.0, -0.022,  0.044), mat_royal, col_exhibits),
        create_box("V5_PCB_IC_B",   (0.092, 0.008, 0.006), (0.0, -0.022, -0.044), mat_royal, col_exhibits),
        create_box("V5_PCB_IC_L",   (0.006, 0.008, 0.092), (-0.044, -0.022, 0.0), mat_royal, col_exhibits),
        create_box("V5_PCB_IC_R",   (0.006, 0.008, 0.092), ( 0.044, -0.022, 0.0), mat_royal, col_exhibits),
        # 2 Raised Black DIP IC chips (top & bottom) + Black Relay (middle-left)
        create_box("V5_PCB_TopIC",  (0.044, 0.014, 0.042), (0.0, -0.025,  0.110), mat_black, col_exhibits, bevel=0.002),
        create_box("V5_PCB_BotIC",  (0.044, 0.014, 0.042), (0.0, -0.025, -0.118), mat_black, col_exhibits, bevel=0.002),
        create_box("V5_PCB_Relay",  (0.044, 0.022, 0.044), (-0.122, -0.029, -0.014), mat_black, col_exhibits, bevel=0.003),
        # Bright YELLOW rectangular capacitor (bottom-left)
        create_box("V5_PCB_YelCap", (0.044, 0.024, 0.064), (-0.118, -0.030, -0.105), mat_yellow, col_exhibits, bevel=0.004),
        # 3 Raised Color-Banded Cylindrical Resistors (2 top-right, 1 bottom-left)
        create_cylinder("V5_PCB_ResTR1", 0.009, 0.056, (0.088, -0.026, 0.062), mat_white, col_exhibits, segments=12),
        create_cylinder("V5_PCB_ResTR1_B1", 0.0096, 0.009, (0.088, -0.026, 0.075), mat_yellow, col_exhibits, segments=12),
        create_cylinder("V5_PCB_ResTR1_B2", 0.0096, 0.009, (0.088, -0.026, 0.052), mat_royal, col_exhibits, segments=12),
        create_cylinder("V5_PCB_ResTR2", 0.009, 0.056, (0.113, -0.026, 0.062), mat_white, col_exhibits, segments=12),
        create_cylinder("V5_PCB_ResTR2_B1", 0.0096, 0.009, (0.113, -0.026, 0.075), mat_wire_red, col_exhibits, segments=12),
        create_cylinder("V5_PCB_ResTR2_B2", 0.0096, 0.009, (0.113, -0.026, 0.052), mat_wire_grn, col_exhibits, segments=12),
        create_cylinder("V5_PCB_ResBL",  0.009, 0.054, (-0.074, -0.026, -0.084), mat_white, col_exhibits, segments=12),
        create_cylinder("V5_PCB_ResBL_B1", 0.0096, 0.009, (-0.074, -0.026, -0.072), mat_yellow, col_exhibits, segments=12),
        create_cylinder("V5_PCB_ResBL_B2", 0.0096, 0.009, (-0.074, -0.026, -0.094), mat_wire_grn, col_exhibits, segments=12),
    ):
        o.parent = pcb_p

    # --- C. OVERHEAD TRUE-SCALE UAV 1.5m x 1.5m HANGING FROM REAL CENTER ALUMINUM TRUSS! ---
    uav_loc = Vector((0.0, -0.12, 1.94))
    uav_rot = (math.radians(-18.0), 0.0, 0.0)
    u_root = bpy.data.objects.new("V5_Overhead_UAV_150_Root", None)
    u_root.location = uav_loc
    u_root.rotation_euler = uav_rot
    link_obj(u_root, col_uav)
    def att_u(o):
        if o:
            o.parent = u_root
        return o
    att_u(create_box("V5_UAV_Body", (0.26, 0.34, 0.09), (0, 0, 0.02), mat_white, col_uav, bevel=0.03))
    att_u(create_box("V5_UAV_Stripe", (0.27, 0.22, 0.024), (0, 0, 0.042), mat_cobalt, col_uav))
    att_u(create_cylinder("V5_UAV_Gimbal", 0.045, 0.068, (0, -0.15, -0.082), mat_navy, col_uav, rotation=(math.pi * 0.5, 0, 0), segments=20))
    att_u(create_cylinder("V5_UAV_Lens",   0.026, 0.016, (0, -0.186, -0.082), mat_cyan_led, col_uav, rotation=(math.pi * 0.5, 0, 0), segments=18))
    arm_xy = 0.53
    mat_rot = u_root.rotation_euler.to_matrix()
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            tag = f"{'L' if sx < 0 else 'R'}_{'F' if sy < 0 else 'B'}"
            hub = Vector((sx * arm_xy, sy * arm_xy, 0.02))
            att_u(create_strut_between(f"V5_UAV_Arm_{tag}", (sx * 0.12, sy * 0.12, 0), hub, 0.014, mat_cobalt, col_uav, segments=10))
            att_u(create_cylinder(f"V5_UAV_Mot_{tag}", 0.032, 0.044, hub + Vector((0, 0, 0.014)), mat_silver, col_uav, segments=18))
            att_u(create_box(f"V5_UAV_Prop_{tag}", (0.37, 0.028, 0.007), hub + Vector((0, 0, 0.040)), mat_navy, col_uav, rotation=(0, 0, math.radians(34 * sx * sy))))
            rpts = [(hub.x + 0.205 * math.cos(2 * math.pi * k / 22), hub.y + 0.205 * math.sin(2 * math.pi * k / 22), hub.z + 0.034) for k in range(23)]
            att_u(create_tube_along_points(f"V5_UAV_Ring_{tag}", rpts, 0.007, mat_cyan_led if sy < 0 else mat_white, col_uav, bevel_res=4))
            # Thin fishing cord tied directly up to the real overhead box-truss beams (Z=2.86m)!
            hub_w = uav_loc + (mat_rot @ (hub + Vector((0, 0, 0.04))))
            create_strut_between(f"V5_UAV_Cord_{tag}", hub_w, Vector((hub_w.x * 0.15, hub_w.y, 2.86)), 0.0022, mat_silver, col_uav, segments=6)

    # --- D. FRONT COURTYARD: LEFT = MINI GAME ROBOT GẮP VẬT (image8.png) | RIGHT = QUADRUPED ROBOT RUNWAY ---
    # 1. ADD MISSING — MINI GAME ROBOT GẮP VẬT ARENA (1.20m x 1.20m at X=-0.95, Y=-2.25)
    gx_m, gy_m = -0.95, -2.25
    gm_s = 1.20
    create_box("V5_GripperMat_Pad", (gm_s + 0.02, gm_s + 0.02, 0.005), (gx_m, gy_m, 0.0025), mat_white, col_exhibits)
    create_floor_textured_plane("V5_GripperMat_Gfx", gm_s, gm_s, (gx_m, gy_m, 0.0058),
                                make_image_mat("Mat_V5_GripperArena", "v5_gripper_arena_mat.png", use_alpha=False, emission_strength=0.04, roughness=0.55), col_exhibits)
    # 24 colorful upright rectangular blocks on square tan cardboard bases at exact 10x8 grid intersections (exact image8.png!)
    blk_mats = {"B": mat_blk_blue, "R": mat_blk_red, "G": mat_blk_grn, "Y": mat_blk_yel}
    grid_dx = 0.113  # 10-column grid spacing across 1.13m inner grid
    grid_dy = 0.136  # 8-row grid spacing across 1.09m inner grid
    block_coords = [
        (-4,  2, "G"), (-3,  3, "B"), (-2,  2, "B"), (-1,  2, "Y"), ( 0,  3, "R"), ( 1,  2, "G"), ( 2,  3, "B"), ( 3,  2, "Y"),
        (-3,  1, "Y"), (-2,  1, "Y"), (-1,  1, "R"), ( 0,  1, "Y"), ( 2,  1, "G"), ( 3,  1, "R"),
        (-4,  0, "Y"), (-2,  0, "B"), ( 0,  0, "R"), ( 1,  0, "G"), ( 3,  0, "B"),
        (-3, -1, "R"), (-2, -2, "G"), ( 0, -1, "B"), ( 1, -1, "Y"), ( 3, -1, "R"),
        (-4, -2, "B"), (-1, -2, "Y"), ( 0, -2, "Y"), ( 3, -2, "B"),
        # Goal-zone cluster near front-right red square (exact match to image8.png!)
        ( 2.2, -3.1, "B"), ( 2.6, -3.0, "G"), ( 2.9, -3.1, "Y"), ( 3.2, -3.2, "B"),
    ]
    for bi, (gi, gj, cc) in enumerate(block_coords):
        bx = gx_m + gi * grid_dx
        by = gy_m + 0.02 + gj * grid_dy
        create_box(f"V5_Grip_Base_{bi}",  (0.044, 0.044, 0.004), (bx, by, 0.008), mat_cardboard, col_exhibits)
        create_box(f"V5_Grip_Block_{bi}", (0.022, 0.022, 0.078), (bx, by, 0.049), blk_mats[cc], col_exhibits, bevel=0.002)

    # Small Wheeled Gripper Robot on grid arena (exact match to image8.png: translucent white wheels, gripper pincers, wires!)
    gr_root = bpy.data.objects.new("V5_GripperBot_Root", None)
    gr_root.location = (gx_m + 0.16, gy_m - 0.24, 0.006)
    gr_root.rotation_euler = (0.0, 0.0, math.radians(-125.0))
    link_obj(gr_root, col_exhibits)
    for o in (
        create_box("GB_Chassis", (0.11, 0.12, 0.036), (0, 0, 0.032), mat_navy, col_exhibits, bevel=0.005),
        create_box("GB_Board",   (0.07, 0.08, 0.012), (0, 0.01, 0.056), mat_royal, col_exhibits),
        create_cylinder("GB_WL", 0.026, 0.018, (-0.064, 0.005, 0.026), mat_milk_wh, col_exhibits, rotation=(0, math.pi * 0.5, 0), segments=16),
        create_cylinder("GB_WR", 0.026, 0.018, ( 0.064, 0.005, 0.026), mat_milk_wh, col_exhibits, rotation=(0, math.pi * 0.5, 0), segments=16),
        create_box("GB_JawL",    (0.010, 0.055, 0.022), (-0.026, -0.082, 0.034), mat_silver, col_exhibits, rotation=(0, 0, math.radians(-14))),
        create_box("GB_JawR",    (0.010, 0.055, 0.022), ( 0.026, -0.082, 0.034), mat_silver, col_exhibits, rotation=(0, 0, math.radians( 14))),
        create_tube_along_points("GB_WireR", [(-0.02, 0.02, 0.062), (0.0, 0.0, 0.084), (0.025, -0.02, 0.062)], 0.003, mat_wire_red, col_exhibits),
        create_tube_along_points("GB_WireY", [(-0.025, -0.01, 0.062), (0.01, 0.015, 0.080), (0.02, 0.02, 0.062)], 0.003, mat_wire_yel, col_exhibits),
    ):
        o.parent = gr_root

    # 2. Front-Right Courtyard: ROBOT NHỆN 4 CHÂN ON RUNWAY MAT (X=+0.95, Y=-2.25)
    rx, ry = 0.95, -2.25
    create_box("V5_RobotMat_Pad", (1.38, 0.76, 0.006), (rx, ry, 0.003), mat_cobalt, col_exhibits)
    create_floor_textured_plane("V5_RobotMat_Gfx", 1.36, 0.74, (rx, ry, 0.0065), make_image_mat("Mat_V5_RobotMat", "v4_robot_runway.png", use_alpha=False, emission_strength=0.05), col_exhibits)
    # Quadruped Spider Robot on front-right runway
    create_box("V5_Quad_Body", (0.18, 0.24, 0.068), (rx, ry, 0.132), mat_white, col_exhibits, bevel=0.014)
    create_box("V5_Quad_Trim", (0.186, 0.060, 0.026), (rx, ry, 0.142), mat_cobalt, col_exhibits)
    create_box("V5_Quad_Visor",(0.125, 0.016, 0.026), (rx, ry - 0.122, 0.136), mat_cyan_led, col_exhibits)
    for lx in (-1.0, 1.0):
        for ly in (-0.085, 0.085):
            create_box(f"V5_Quad_F_{lx:.0f}_{ly:.2f}", (0.11, 0.024, 0.024), (rx + lx * 0.13, ry + ly, 0.132), mat_navy, col_exhibits, rotation=(0, math.radians(lx * 18), math.radians(-lx * ly * 180)))
            create_box(f"V5_Quad_T_{lx:.0f}_{ly:.2f}", (0.022, 0.022, 0.120), (rx + lx * 0.185, ry + ly * 1.24, 0.066), mat_cobalt, col_exhibits, rotation=(0, math.radians(-lx * 10), 0))

    # Exterior Front-Left #1: V5.3 BRAND-NEW FREESTANDING DIY PVC/CARTON PHOTOBOOTH STAND (X=-3.28, Y=-1.24, rot +10 deg!)
    # Distinct modern Camera Viewfinder / Polaroid-Orbital frame on 2 crisp white PVC Ø27 columns + sled feet (transparent center!)
    pb_root = bpy.data.objects.new("V5_Photobooth_Stand_Root", None)
    pb_root.location = (-3.28, -1.24, 0.0)
    pb_root.rotation_euler = (0.0, 0.0, math.radians(10.0))  # Facing front-right toward approaching visitors!
    link_obj(pb_root, col_exhibits)
    def att_pb(o):
        if o:
            o.parent = pb_root
        return o
    # 2 Sleek Weighted Sled Feet + White PVC Ø27 Vertical Legs + Royal Cobalt Coupler Cuffs + Horizontal Crossbar
    for leg_tag, lx in (("L", -0.44), ("R", 0.44)):
        att_pb(create_box(f"PB_FootBase_{leg_tag}",  (0.13, 0.46, 0.036), (lx, 0.0, 0.018), mat_navy, col_exhibits, bevel=0.008))
        att_pb(create_box(f"PB_FootCap_{leg_tag}",   (0.11, 0.42, 0.012), (lx, 0.0, 0.040), mat_white, col_exhibits, bevel=0.004))
        att_pb(create_box(f"PB_FootTrim_{leg_tag}",  (0.134, 0.36, 0.010), (lx, 0.0, 0.020), mat_cyan_led, col_exhibits))
        att_pb(create_cylinder(f"PB_PVCLeg_{leg_tag}", 0.021, 0.72, (lx, 0.0, 0.40), mat_white, col_exhibits, segments=18))
        att_pb(create_cylinder(f"PB_CuffBot_{leg_tag}",0.028, 0.055,(lx, 0.0, 0.14), mat_cobalt, col_exhibits, segments=18))
        att_pb(create_cylinder(f"PB_CuffTop_{leg_tag}",0.028, 0.065,(lx, 0.0, 0.71), mat_cobalt, col_exhibits, segments=18))
    att_pb(create_cylinder("PB_PVC_Crossbar", 0.016, 0.88, (0.0, 0.0, 0.22), mat_white, col_exhibits, rotation=(0.0, math.pi * 0.5, 0.0), segments=14))
    # Freestanding Camera-Viewfinder Cutout Frame (1.22m x 1.52m, Z=0.72..2.24m, transparent center window alpha=0!)
    pb_fw, pb_fh, pb_zc = 1.22, 1.52, 0.72 + 1.52 * 0.5
    mat_pb_stand = make_image_mat("Mat_V5_PhotoboothStand", "v5_photobooth_stand.png", use_alpha=True, emission_strength=0.06, roughness=0.45, alpha_cutoff=0.25)
    att_pb(create_textured_plane("PB_Frame_Gfx", pb_fw, pb_fh, (0.0, -0.010, pb_zc), mat_pb_stand, col_exhibits, double_sided=True))
    # Crisp outer PVC/Foamex 3D perimeter edge casing (NEVER crossing the transparent center window!)
    att_pb(create_box("PB_Edge_Top", (pb_fw + 0.02, 0.026, 0.022), (0.0, 0.0, pb_zc + pb_fh * 0.5 + 0.008), mat_white, col_exhibits, bevel=0.004))
    att_pb(create_box("PB_Edge_Bot", (pb_fw + 0.02, 0.026, 0.024), (0.0, 0.0, pb_zc - pb_fh * 0.5 - 0.008), mat_cobalt, col_exhibits, bevel=0.004))
    att_pb(create_box("PB_Edge_L",   (0.022, 0.026, pb_fh + 0.02), (-pb_fw * 0.5 - 0.008, 0.0, pb_zc), mat_white, col_exhibits, bevel=0.004))
    att_pb(create_box("PB_Edge_R",   (0.022, 0.026, pb_fh + 0.02), ( pb_fw * 0.5 + 0.008, 0.0, pb_zc), mat_white, col_exhibits, bevel=0.004))
    att_pb(create_tube_along_points("PB_Cyan_Rim", [
        (-pb_fw * 0.5 - 0.012, -0.014, pb_zc - pb_fh * 0.5 - 0.012),
        (-pb_fw * 0.5 - 0.012, -0.014, pb_zc + pb_fh * 0.5 + 0.012),
        ( pb_fw * 0.5 + 0.012, -0.014, pb_zc + pb_fh * 0.5 + 0.012),
        ( pb_fw * 0.5 + 0.012, -0.014, pb_zc - pb_fh * 0.5 - 0.012),
        (-pb_fw * 0.5 - 0.012, -0.014, pb_zc - pb_fh * 0.5 - 0.012),
    ], 0.006, mat_cyan_led, col_exhibits, bevel_res=4, poly=True))

    # Exterior Front-Left #2: Trạm Viễn Thông — RESTORED TO EXACT ORIGINAL image12.jpg COLORS! (Shifted cleanly left of Photobooth!)
    # Olive-green square base + brown cardboard corner box, natural tan bamboo/wood 4-leg lattice,
    # WHITE lower X-bracing & TAN upper X-bracing, twin BROWN cardboard dishes, MINT-WHITE top dish,
    # translucent GREEN-TEAL curved signal wings!
    tt_root = bpy.data.objects.new("V5_Telecom_Tower_Root", None)
    tt_root.location = (-4.42, -0.82, 0.0)
    tt_root.rotation_euler = (0.0, 0.0, math.radians(16.0))
    link_obj(tt_root, col_exhibits)
    def att_tt(o):
        if o:
            o.parent = tt_root
        return o
    att_tt(create_box("V5_TT_Base",     (0.50, 0.50, 0.036), (0, 0, 0.018), mat_olive, col_exhibits, bevel=0.004))
    att_tt(create_box("V5_TT_BaseTrim", (0.51, 0.51, 0.014), (0, 0, 0.007), mat_cardboard, col_exhibits))
    att_tt(create_box("V5_TT_Box",      (0.14, 0.14, 0.075), (-0.13, -0.13, 0.073), mat_cardboard, col_exhibits))
    z_b, z_t, w_b, w_t = 0.036, 1.56, 0.185, 0.050
    c4 = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    for ci, (sx, sy) in enumerate(c4):
        att_tt(create_strut_between(f"V5_TT_Leg_{ci}", (sx * w_b, sy * w_b, z_b), (sx * w_t, sy * w_t, z_t), 0.011, mat_bamboo, col_exhibits))
    tiers = [0.036, 0.42, 0.80, 1.18, 1.56]
    def r_at(z):
        w = w_b + (w_t - w_b) * ((z - z_b) / (z_t - z_b))
        return [(sx * w, sy * w, z) for (sx, sy) in c4]
    for ti in range(4):
        pa, pb = r_at(tiers[ti]), r_at(tiers[ti + 1])
        brace_mat = mat_white if ti < 2 else mat_bamboo  # Lower 2 tiers WHITE X-bracing, upper 2 tiers TAN!
        for fi in range(4):
            nxt = (fi + 1) % 4
            att_tt(create_strut_between(f"V5_TT_R_{ti}_{fi}",  pb[fi], pb[nxt], 0.007, mat_bamboo, col_exhibits, segments=6))
            att_tt(create_strut_between(f"V5_TT_X1_{ti}_{fi}", pa[fi], pb[nxt], 0.0055, brace_mat, col_exhibits, segments=6))
            att_tt(create_strut_between(f"V5_TT_X2_{ti}_{fi}", pa[nxt], pb[fi], 0.0055, brace_mat, col_exhibits, segments=6))
    att_tt(create_cylinder("V5_TT_Mast",    0.011, 0.42, (0, 0, 1.77), mat_bamboo, col_exhibits, segments=10))
    att_tt(create_cylinder("V5_TT_TopDish", 0.072, 0.016, (0, -0.02, 1.90), mat_mint_dish, col_exhibits, rotation=(math.pi * 0.5, 0, 0), segments=20))
    for sx in (-0.105, 0.105):
        att_tt(create_cylinder(f"V5_TT_SDish_{sx:.2f}", 0.074, 0.012, (sx, -0.030, 1.64), mat_cardboard, col_exhibits, rotation=(math.pi * 0.5, 0, math.radians(-sx * 180)), segments=20))
    att_tt(create_box("V5_TT_WBar", (0.46, 0.010, 0.070), (0, -0.01, 1.76), mat_teal_wing, col_exhibits))
    for sgn in (-1.0, 1.0):
        for ai, (ri, ro) in enumerate(((0.18, 0.25), (0.27, 0.34))):
            wm = bpy.data.meshes.new(f"V5_TT_W_{sgn:.0f}_{ai}_M")
            bm = bmesh.new()
            iv, ov = [], []
            for k in range(11):
                a = math.radians(-38 + 76 * k / 10)
                iv.append(bm.verts.new((sgn * ri * math.cos(a), 0, ri * math.sin(a))))
                ov.append(bm.verts.new((sgn * ro * math.cos(a), 0, ro * math.sin(a))))
            for k in range(10):
                bm.faces.new((iv[k], ov[k], ov[k + 1], iv[k + 1]))
            bmesh.ops.solidify(bm, geom=list(bm.faces), thickness=0.008)
            bm.to_mesh(wm)
            bm.free()
            wo = bpy.data.objects.new(f"V5_TT_Wave_{sgn:.0f}_{ai}", wm)
            wo.location = (0, -0.01, 1.76)
            wo.data.materials.append(mat_teal_wing)
            link_obj(wo, col_exhibits)
            att_tt(wo)

    # Exterior Front-Right: Kính Thiên Văn Celestron — EXACT ORIGINAL image4.png (incl. white eyepiece box on tray!)
    cel_root = bpy.data.objects.new("V5_Celestron_Root", None)
    cel_root.location = (2.98, -1.30, 0.0)
    cel_root.rotation_euler = (0.0, 0.0, math.radians(-62.0))
    link_obj(cel_root, col_exhibits)
    def att_c(o):
        if o:
            o.parent = cel_root
        return o
    hub_z = 1.02
    att_c(create_cylinder("V5_Cel_Hub", 0.046, 0.062, (0, 0, hub_z), mat_black, col_exhibits, segments=18))
    for li, ang_d in enumerate((90, 210, 330)):
        a = math.radians(ang_d)
        att_c(create_strut_between(f"V5_Cel_L_{li}", (0.33 * math.cos(a), 0.33 * math.sin(a), 0.0), (0.036 * math.cos(a), 0.036 * math.sin(a), hub_z), 0.013, mat_black, col_exhibits, segments=10))
        att_c(create_strut_between(f"V5_Cel_S_{li}", (0, 0, 0.60), (0.14 * math.cos(a), 0.14 * math.sin(a), 0.60), 0.006, mat_black, col_exhibits, segments=6))
    att_c(create_cylinder("V5_Cel_Tray", 0.115, 0.012, (0, 0, 0.60), mat_black, col_exhibits, segments=3))
    # White eyepiece box & round black dust cap resting on triangular accessory tray (exact detail from image4.png!)
    att_c(create_box("V5_Cel_EyeBox", (0.062, 0.044, 0.046), (-0.024, -0.015, 0.629), mat_white, col_exhibits, rotation=(0, 0, math.radians(15))))
    att_c(create_cylinder("V5_Cel_Cap", 0.034, 0.010, (0.036, 0.018, 0.612), mat_black, col_exhibits, segments=16))
    att_c(create_cylinder("V5_Cel_Neck", 0.030, 0.092, (0, 0, hub_z + 0.072), mat_black, col_exhibits, segments=16))
    att_c(create_cylinder("V5_Cel_Org",  0.021, 0.066, (0, 0, hub_z + 0.122), mat_cel_org, col_exhibits, rotation=(0, math.pi * 0.5, 0), segments=16))
    ota = bpy.data.objects.new("V5_Cel_OTA", None)
    ota.location = (0, 0, hub_z + 0.142)
    ota.rotation_euler = (math.radians(34.0), 0.0, 0.0)
    ota.parent = cel_root
    link_obj(ota, col_exhibits)
    for o in (
        create_cylinder("V5_Cel_Tube", 0.042, 0.66, (0, -0.02, 0), mat_silver, col_exhibits, rotation=(math.pi * 0.5, 0, 0), segments=24),
        create_cylinder("V5_Cel_Dew",  0.052, 0.14, (0, -0.39, 0), mat_silver, col_exhibits, rotation=(math.pi * 0.5, 0, 0), segments=24, radius2=0.048),
        create_cylinder("V5_Cel_Col",  0.049, 0.024, (0, -0.315, 0), mat_black, col_exhibits, rotation=(math.pi * 0.5, 0, 0), segments=20),
        create_cylinder("V5_Cel_Find", 0.014, 0.11, (0, 0.06, 0.080), mat_black, col_exhibits, rotation=(math.pi * 0.5, 0, 0), segments=14),
        create_cylinder("V5_Cel_Foc",  0.036, 0.11, (0, 0.35, 0), mat_black, col_exhibits, rotation=(math.pi * 0.5, 0, 0), segments=18, radius2=0.022),
        create_cylinder("V5_Cel_Eye",  0.016, 0.065, (0, 0.42, 0.032), mat_black, col_exhibits, rotation=(math.radians(-20), 0, 0), segments=14),
    ):
        o.parent = ota


# ==============================================================================
# 5. PHOTOREALISTIC CYCLES LIGHTING, 4 CAMERAS & COMPOSITOR FOG GLOW
# ==============================================================================

def aim_at(obj, target_vec):
    obj.rotation_euler = (Vector(target_vec) - obj.location).to_track_quat('-Z', 'Y').to_euler()


def build_v5_lighting(col_lights):
    scene = bpy.context.scene
    if scene.world is None:
        scene.world = bpy.data.worlds.new("V5_FestivalSky_World")
    wnt = scene.world.node_tree
    wnt.nodes.clear()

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
        sky.sun_elevation = math.radians(26.0)
    if hasattr(sky, "sun_rotation"):
        sky.sun_rotation = math.radians(240.0)
    if hasattr(sky, "air_density"):
        sky.air_density = 1.25
    if hasattr(sky, "ozone_density"):
        sky.ozone_density = 1.95
    w_bg.inputs["Strength"].default_value = 0.22
    wnt.links.new(sky.outputs["Color"], w_bg.inputs["Color"])
    wnt.links.new(w_bg.outputs["Background"], w_out.inputs["Surface"])

    # Warm-white interior truss clip-on LED flood/spotlights so the shaded BTC booth interior glows vibrantly!
    def add_area(name, loc, target, energy, sx, sy, col_hex="#FFF8EE"):
        ld = bpy.data.lights.new(name=name + "_Data", type='AREA')
        ld.shape = 'RECTANGLE'
        ld.size = sx
        ld.size_y = sy
        ld.energy = energy
        ld.color = hex_to_linear_rgba(col_hex)[:3]
        lo = bpy.data.objects.new(name, ld)
        lo.location = loc
        aim_at(lo, target)
        link_obj(lo, col_lights)
        return lo

    def add_spot(name, loc, target, energy, col_hex="#FFF3E0", deg=50.0):
        ld = bpy.data.lights.new(name=name + "_Data", type='SPOT')
        ld.energy = energy
        ld.color = hex_to_linear_rgba(col_hex)[:3]
        ld.spot_size = math.radians(deg)
        ld.spot_blend = 0.45
        ld.shadow_soft_size = 0.09
        lo = bpy.data.objects.new(name, ld)
        lo.location = loc
        aim_at(lo, target)
        link_obj(lo, col_lights)
        return lo

    # Luminous overhead booth interior fill tucked under roof tarp (keeps white Hiflex & tables bright under shade!)
    add_area("Light_Booth_InteriorFill", (0.0, -0.10, 2.80), (0.0, 0.25, 0.85), energy=520.0, sx=4.2, sy=1.6, col_hex="#F8FCFF")
    add_spot("Spot_V5_Table1",     (-0.95, -0.85, 2.80), (-0.94, -0.18, 0.80), energy=480.0, col_hex="#FFF2DD", deg=52.0)
    add_spot("Spot_V5_Table2",     ( 0.95, -0.85, 2.80), ( 0.94, -0.18, 0.80), energy=480.0, col_hex="#FFF2DD", deg=52.0)
    add_spot("Spot_V5_GiftCenter", ( 0.00, -0.10, 2.80), ( 0.00,  0.78, 0.55), energy=420.0, col_hex="#FFF7EA", deg=45.0)
    add_spot("Spot_V5_LeftWall",   (-1.05, -0.35, 2.75), (-2.16, -0.35, 0.85), energy=420.0, col_hex="#EEF8FF", deg=60.0)
    add_spot("Spot_V5_QR_Right",   ( 1.15, -0.55, 2.75), ( 2.40, -0.58, 1.35), energy=420.0, col_hex="#EEF8FF", deg=58.0)


def build_v5_cameras(col_cams):
    cams = {}
    def add_cam(name, loc, target, lens=32.0, ortho=False, ortho_scale=8.2, dof_dist=0.0, fstop=8.0):
        cd = bpy.data.cameras.new(name + "_Data")
        if ortho:
            cd.type = 'ORTHO'
            cd.ortho_scale = ortho_scale
        else:
            cd.type = 'PERSP'
            cd.lens = lens
            cd.sensor_width = 36.0
            if dof_dist > 0:
                cd.dof.use_dof = True
                cd.dof.focus_distance = dof_dist
                cd.dof.aperture_fstop = fstop
        cd.clip_start = 0.05
        cd.clip_end = 180.0
        co = bpy.data.objects.new(name, cd)
        co.location = loc
        aim_at(co, target)
        link_obj(co, col_cams)
        cams[name] = co
        return co

    # 1. Wide Front Hero framing (Full 2-tier Stepped Crown uncropped + Telecom + Photobooth + Booth + Courtyard Mats + Celestron!)
    add_cam("Cam_V5_01_Front_Hero",    loc=(-0.55, -10.50, 1.92), target=(-0.55, -0.45, 1.62), lens=27.0, dof_dist=10.0, fstop=8.0)
    # 2. Dynamic 3/4 golden-morning perspective showing Stepped Crown, Decorated Pillars, Bunting, Left-Wall Embedded/PCB, Both Front Mats, Photobooth, Telecom & Celestron!
    add_cam("Cam_V5_02_3Quarter_Hero", loc=( 5.50, -8.80, 2.08), target=(-0.80, -0.50, 1.54), lens=25.5, dof_dist=9.5, fstop=8.0)
    # 3. Eye-level walk-in POV showing NEW Illustrated Blue-White Backdrop, Bunting, Left Embedded/PCB, Right QR, 2 BTC Tables, Hộp Quà & Overhead UAV!
    add_cam("Cam_V5_03_Interior_POV",  loc=( 0.00, -3.60, 1.50), target=( 0.00,  0.35, 1.28), lens=20.0, dof_dist=4.0, fstop=8.0)
    # 4. Crisp 45° Architectural Cutaway Plan (roof hidden -> proves ALL exterior + interior zones fit cleanly with 0 clipping!)
    add_cam("Cam_V5_04_Isometric_Plan",loc=( 4.60, -8.80, 7.20), target=(-0.55, -0.45, 0.80), ortho=True, ortho_scale=11.0)

    bpy.context.scene.camera = cams["Cam_V5_01_Front_Hero"]
    return cams


def configure_v5_render():
    scene = bpy.context.scene
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'CPU'
    scene.cycles.samples = 40
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.035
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
    scene.view_settings.exposure = -1.80
    scene.view_settings.gamma = 1.0

    try:
        old_ng = bpy.data.node_groups.get("V5_Real_Compositor")
        if old_ng:
            bpy.data.node_groups.remove(old_ng)
        ng = bpy.data.node_groups.new("V5_Real_Compositor", "CompositorNodeTree")
        scene.compositing_node_group = ng
        ng.interface.new_socket(name="Image", in_out='OUTPUT', socket_type='NodeSocketColor')
        rl = ng.nodes.new("CompositorNodeRLayers")
        gl = ng.nodes.new("CompositorNodeGlare")
        out = ng.nodes.new("NodeGroupOutput")
        gl.inputs["Type"].default_value = 'Fog Glow'
        gl.inputs["Threshold"].default_value = 1.35
        gl.inputs["Strength"].default_value = 0.18
        gl.inputs["Size"].default_value = 0.65
        ng.links.new(rl.outputs["Image"], gl.inputs["Image"])
        ng.links.new(gl.outputs["Image"], out.inputs["Image"])
    except Exception as e:
        print(f"[BUILD_V5] Compositor note: {e}")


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

    col_env      = get_or_create_collection("01_Outdoor_Festival_Plaza")
    col_truss    = get_or_create_collection("02_BTC_Silver_BoxTruss_and_Walls")
    col_roof     = get_or_create_collection("03_BTC_RoofTarp_and_CenterTruss")
    col_hiflex   = get_or_create_collection("04_Budget_1M_Hiflex_and_USB_LEDs")
    col_tables   = get_or_create_collection("05_Two_BTC_Tables_and_4_Chairs")
    col_props    = get_or_create_collection("06_Stations_1to4_Tabletop_Tech")
    col_uav      = get_or_create_collection("07_Overhead_UAV_150")
    col_exhibits = get_or_create_collection("08_GiftCube_Runway_and_4_Exhibits")
    col_lights   = get_or_create_collection("09_PhysicalSky_and_Truss_Lights")
    col_cams     = get_or_create_collection("10_V5_Cameras")

    build_outdoor_festival_context(col_env)
    build_btc_truss_booth_and_hiflex(col_truss, col_roof, col_hiflex)
    build_btc_tables_chairs_and_stations(col_tables, col_props)
    build_exhibits_uav_gift_and_front(col_exhibits, col_uav)
    build_v5_lighting(col_lights)
    cams = build_v5_cameras(col_cams)
    configure_v5_render()

    return cams, col_roof, col_uav


def render_all_v5_views(cams, col_roof, col_uav):
    os.makedirs(RENDERS_DIR, exist_ok=True)
    scene = bpy.context.scene

    jobs = [
        ("Cam_V5_01_Front_Hero",    "v5_01_front_hero.png",    True,  True),
        ("Cam_V5_02_3Quarter_Hero", "v5_02_3quarter_hero.png", True,  True),
        ("Cam_V5_03_Interior_POV",  "v5_03_interior_pov.png",  True,  True),
        ("Cam_V5_04_Isometric_Plan","v5_04_isometric_plan.png",False, True),
    ]
    for cam_name, out_file, show_roof, show_uav in jobs:
        set_collection_visibility(col_roof, show_roof)
        set_collection_visibility(col_uav, show_uav)
        scene.camera = cams[cam_name]
        scene.render.filepath = os.path.join(RENDERS_DIR, out_file)
        print(f"[BUILD_V5] Rendering {cam_name} -> {scene.render.filepath} (roof={show_roof})")
        bpy.ops.render.render(write_still=True)

    set_collection_visibility(col_roof, True)
    set_collection_visibility(col_uav, True)
    scene.camera = cams["Cam_V5_01_Front_Hero"]


def main():
    cams, col_roof, col_uav = build_scene()
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=BLEND_OUT)
    print(f"[BUILD_V5] Saved packed blend: {BLEND_OUT} (objects={len(bpy.data.objects)}, images={len(bpy.data.images)})")
    if "--no-render" not in sys.argv:
        render_all_v5_views(cams, col_roof, col_uav)
        print("[BUILD_V5] All 4 V5 Cycles renders completed successfully!")


if __name__ == "__main__":
    main()
