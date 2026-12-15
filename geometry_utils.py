"""
Reusable Blender (bpy) mesh builders for 777 Card Factory:
- Clean architectural boxes, walls with boolean-free door/window openings
- Light-oak & glass retail display counters (new Reception desk)
- 5-tier stepped luxury slab display island with warm LED strips
- Black LED-lit Slab Wall modular grid
- Relocated dark-marble Lounge counter + snack/beverage station
- Tournament tables & chairs, Lounge sofa/ottomans, Shanks statue silhouette
- Vending machines, Rip n Ship streaming desk, Podcast studio table & mics,
  Office desk, Warehouse stockroom racks, and Roll-up Garage Door.
"""

import math
from typing import Dict, List, Optional, Sequence, Tuple

import bpy
import bmesh
from mathutils import Euler, Vector


def ensure_collection(name: str, parent: Optional[bpy.types.Collection] = None) -> bpy.types.Collection:
    if name in bpy.data.collections:
        return bpy.data.collections[name]
    coll = bpy.data.collections.new(name)
    if parent is None:
        bpy.context.scene.collection.children.link(coll)
    else:
        parent.children.link(coll)
    return coll


def link_object(obj: bpy.types.Object, coll: bpy.types.Collection) -> bpy.types.Object:
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    coll.objects.link(obj)
    return obj


def assign_material(obj: bpy.types.Object, mat: Optional[bpy.types.Material]) -> None:
    if mat is None:
        return
    if obj.data.materials:
        obj.data.materials[0] = mat
    else:
        obj.data.materials.append(mat)


def add_box(
    name: str,
    center: Tuple[float, float, float],
    size: Tuple[float, float, float],
    mat: Optional[bpy.types.Material],
    coll: bpy.types.Collection,
    rotation_z: float = 0.0,
    bevel: float = 0.0,
) -> bpy.types.Object:
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector((max(size[0], 0.004), max(size[1], 0.004), max(size[2], 0.004))), verts=bm.verts)
    if bevel > 0.0:
        bmesh.ops.bevel(
            bm,
            geom=list(bm.edges),
            offset=min(bevel, min(size) * 0.22),
            segments=2,
            affect="EDGES",
        )
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new(name, mesh)
    obj.location = Vector(center)
    obj.rotation_euler = Euler((0.0, 0.0, rotation_z), "XYZ")
    assign_material(obj, mat)
    link_object(obj, coll)
    return obj


def add_box_minmax(
    name: str,
    x0: float,
    y0: float,
    z0: float,
    x1: float,
    y1: float,
    z1: float,
    mat: Optional[bpy.types.Material],
    coll: bpy.types.Collection,
    bevel: float = 0.0,
) -> bpy.types.Object:
    cx, cy, cz = (x0 + x1) * 0.5, (y0 + y1) * 0.5, (z0 + z1) * 0.5
    sx, sy, sz = abs(x1 - x0), abs(y1 - y0), abs(z1 - z0)
    return add_box(name, (cx, cy, cz), (sx, sy, sz), mat, coll, bevel=bevel)


def add_cylinder(
    name: str,
    center: Tuple[float, float, float],
    radius: float,
    depth: float,
    mat: Optional[bpy.types.Material],
    coll: bpy.types.Collection,
    segments: int = 20,
    rotation: Tuple[float, float, float] = (0.0, 0.0, 0.0),
) -> bpy.types.Object:
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cone(
        bm,
        cap_ends=True,
        cap_tris=False,
        segments=segments,
        radius1=radius,
        radius2=radius,
        depth=depth,
    )
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.location = Vector(center)
    obj.rotation_euler = Euler(rotation, "XYZ")
    assign_material(obj, mat)
    link_object(obj, coll)
    return obj


def add_sphere(
    name: str,
    center: Tuple[float, float, float],
    radius: float,
    mat: Optional[bpy.types.Material],
    coll: bpy.types.Collection,
    scale: Tuple[float, float, float] = (1.0, 1.0, 1.0),
) -> bpy.types.Object:
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=12, radius=radius)
    bmesh.ops.scale(bm, vec=Vector(scale), verts=bm.verts)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.location = Vector(center)
    assign_material(obj, mat)
    link_object(obj, coll)
    return obj


def add_wall_with_openings(
    name: str,
    p1: Tuple[float, float],
    p2: Tuple[float, float],
    z_base: float,
    height: float,
    thickness: float,
    openings: Sequence[Tuple[float, float, float, float]],
    mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> List[bpy.types.Object]:
    """
    Create a wall from p1 to p2 with clean rectangular openings (no booleans).
    Each opening is (s_start, s_end, z_bottom_rel, z_top_rel) along wall length.
    """
    dx, dy = p2[0] - p1[0], p2[1] - p1[1]
    length = math.hypot(dx, dy)
    if length < 1e-4:
        return []
    ux, uy = dx / length, dy / length
    angle = math.atan2(dy, dx)
    created: List[bpy.types.Object] = []

    sorted_ops = sorted(openings, key=lambda o: o[0])
    cursor = 0.0
    idx = 0

    def _seg(s0: float, s1: float, zb: float, zt: float, suffix: str) -> None:
        nonlocal idx
        seg_len = s1 - s0
        seg_h = zt - zb
        if seg_len < 0.01 or seg_h < 0.01:
            return
        sm = (s0 + s1) * 0.5
        cx = p1[0] + ux * sm
        cy = p1[1] + uy * sm
        cz = z_base + (zb + zt) * 0.5
        created.append(add_box(f"{name}_{suffix}_{idx}", (cx, cy, cz), (seg_len, thickness, seg_h), mat, coll, rotation_z=angle))
        idx += 1

    for s0, s1, ob, ot in sorted_ops:
        s0 = max(0.0, min(length, s0))
        s1 = max(s0, min(length, s1))
        if s0 > cursor:
            _seg(cursor, s0, 0.0, height, "solid")
        if ob > 0.01:
            _seg(s0, s1, 0.0, ob, "sill")
        if ot < height - 0.01:
            _seg(s0, s1, ot, height, "header")
        cursor = max(cursor, s1)

    if cursor < length - 0.01:
        _seg(cursor, length, 0.0, height, "end")
    return created


def add_area_light(
    name: str,
    location: Tuple[float, float, float],
    energy: float,
    size_xy: Tuple[float, float],
    coll: bpy.types.Collection,
    color: Tuple[float, float, float] = (1.0, 0.94, 0.85),
    rotation: Tuple[float, float, float] = (0.0, 0.0, 0.0),
) -> bpy.types.Object:
    ldata = bpy.data.lights.new(name=name, type="AREA")
    ldata.energy = energy
    ldata.color = color
    ldata.shape = "RECTANGLE"
    ldata.size = size_xy[0]
    ldata.size_y = size_xy[1]
    lobj = bpy.data.objects.new(name=name, object_data=ldata)
    lobj.location = Vector(location)
    lobj.rotation_euler = Euler(rotation, "XYZ")
    link_object(lobj, coll)
    return lobj


def add_point_light(
    name: str,
    location: Tuple[float, float, float],
    energy: float,
    radius: float,
    coll: bpy.types.Collection,
    color: Tuple[float, float, float] = (1.0, 0.85, 0.62),
) -> bpy.types.Object:
    ldata = bpy.data.lights.new(name=name, type="POINT")
    ldata.energy = energy
    ldata.color = color
    ldata.shadow_soft_size = radius
    lobj = bpy.data.objects.new(name=name, object_data=ldata)
    lobj.location = Vector(location)
    link_object(lobj, coll)
    return lobj


def add_oak_glass_counter(
    prefix: str,
    cx: float,
    cy: float,
    w: float,
    d: float,
    h: float,
    mats: Dict[str, bpy.types.Material],
    coll: bpy.types.Collection,
) -> None:
    """New Front Desk retail showcase unit: light-oak base & framing, dark inner rear panel, glass top/front."""
    kick_h = 0.22
    # Light-oak plinth base & end uprights
    add_box(f"{prefix}_Base", (cx, cy, kick_h * 0.5), (w, d, kick_h), mats["light_oak"], coll, bevel=0.006)
    add_box(f"{prefix}_SideL", (cx - w * 0.5 + 0.025, cy, h * 0.5), (0.05, d, h), mats["light_oak"], coll)
    add_box(f"{prefix}_SideR", (cx + w * 0.5 - 0.025, cy, h * 0.5), (0.05, d, h), mats["light_oak"], coll)
    # Dark rear storage cabinet visible through glass (matches new photo #1)
    add_box(f"{prefix}_BackPanel", (cx, cy + d * 0.14, kick_h + (h - kick_h) * 0.48), (w - 0.12, d * 0.55, (h - kick_h) * 0.90), mats["matte_black"], coll)
    # Black trim bezel on front glass frame
    add_box(f"{prefix}_TrimBot", (cx, cy - d * 0.5 + 0.015, kick_h + 0.018), (w - 0.08, 0.03, 0.036), mats["matte_black"], coll)
    add_box(f"{prefix}_TrimTop", (cx, cy - d * 0.5 + 0.015, h - 0.018), (w - 0.08, 0.03, 0.036), mats["matte_black"], coll)
    # Clear glass top & front showcase glazing
    add_box(f"{prefix}_GlassTop", (cx, cy, h - 0.008), (w - 0.06, d - 0.02, 0.014), mats["glass"], coll)
    add_box(f"{prefix}_GlassFront", (cx, cy - d * 0.5 + 0.012, kick_h + (h - kick_h) * 0.5), (w - 0.09, 0.012, h - kick_h - 0.05), mats["glass"], coll)
    # Interior warm LED strip under front lip
    add_box(f"{prefix}_LED", (cx, cy - d * 0.42, h - 0.035), (w - 0.14, 0.025, 0.018), mats["led_warm"], coll)
    # Inner display cards along the oak shelf floor
    n_cards = max(4, int(w / 0.17))
    for i in range(n_cards):
        kx = cx - w * 0.42 + (i + 0.5) * ((w * 0.84) / n_cards)
        cmat = mats["card_accent_a"] if i % 3 == 0 else (mats["card_accent_b"] if i % 3 == 1 else mats["card_accent_c"])
        add_box(f"{prefix}_Card_{i}", (kx, cy - d * 0.28, kick_h + 0.06), (0.09, 0.02, 0.12), cmat, coll)


def add_stepped_slab_island(
    prefix: str,
    cx: float,
    cy: float,
    length_y: float,
    depth_x: float,
    height: float,
    mats: Dict[str, bpy.types.Material],
    coll: bpy.types.Collection,
) -> None:
    """
    New luxury 5-tier stepped light-oak & glass graded slab island display
    (new photo #2), facing West (-X) toward the Lobby while sitting in front of the East Slab Wall.
    """
    plinth_h = 0.16
    tiers = 5
    # Matte-black plinth base + glowing gold "777 | CARD FACTORY" badge on West front face
    add_box(f"{prefix}_Plinth", (cx, cy, plinth_h * 0.5), (depth_x, length_y, plinth_h), mats["matte_black"], coll, bevel=0.008)
    add_box(f"{prefix}_GoldLogo", (cx - depth_x * 0.5 - 0.006, cy, plinth_h * 0.52), (0.012, 0.56, 0.085), mats["neon_gold"], coll)

    # 5 stepped light-oak risers stepping up from West (-X) to East (+X)
    inner_l = length_y - 0.10
    inner_d = depth_x - 0.10
    tier_h = (height - plinth_h - 0.12) / tiers
    step_d = inner_d / (tiers + 0.4)

    for t in range(tiers):
        z_top = plinth_h + (t + 1) * tier_h
        x_front = (cx - inner_d * 0.5) + t * step_d
        x_back = cx + inner_d * 0.5
        add_box_minmax(
            f"{prefix}_Step_{t}",
            x_front,
            cy - inner_l * 0.5,
            plinth_h + t * tier_h,
            x_back,
            cy + inner_l * 0.5,
            z_top,
            mats["light_oak"],
            coll,
        )
        # Warm gold LED edge strip along each riser nose
        add_box(
            f"{prefix}_LED_{t}",
            (x_front + 0.012, cy, z_top + 0.008),
            (0.018, inner_l - 0.04, 0.014),
            mats["led_gold"],
            coll,
        )
        # Row of graded slabs standing on this step
        n_slabs = 14
        for s in range(n_slabs):
            sy = (cy - inner_l * 0.47) + (s + 0.5) * ((inner_l * 0.94) / n_slabs)
            smat = mats["card_accent_a"] if (s + t) % 3 == 0 else (mats["card_accent_b"] if (s + t) % 3 == 1 else mats["card_accent_c"])
            # Clear acrylic slab border + colorful card art
            add_box(f"{prefix}_Slab_{t}_{s}", (x_front + step_d * 0.48, sy, z_top + 0.072), (0.016, 0.082, 0.132), smat, coll)

    # Frameless glass hood (top, front, back, left, right) + silver corner brackets
    gh = height - plinth_h
    gz = plinth_h + gh * 0.5
    add_box(f"{prefix}_GlassTop", (cx, cy, height), (depth_x, length_y, 0.012), mats["glass"], coll)
    add_box(f"{prefix}_GlassW", (cx - depth_x * 0.5, cy, gz), (0.012, length_y, gh), mats["glass"], coll)
    add_box(f"{prefix}_GlassE", (cx + depth_x * 0.5, cy, gz), (0.012, length_y, gh), mats["glass"], coll)
    add_box(f"{prefix}_GlassS", (cx, cy - length_y * 0.5, gz), (depth_x, 0.012, gh), mats["glass"], coll)
    add_box(f"{prefix}_GlassN", (cx, cy + length_y * 0.5, gz), (depth_x, 0.012, gh), mats["glass"], coll)
    for sx in (-1, 1):
        for sy in (-1, 1):
            add_box(f"{prefix}_BracketTop_{sx}_{sy}", (cx + sx * depth_x * 0.5, cy + sy * length_y * 0.5, height - 0.01), (0.04, 0.04, 0.04), mats["chrome"], coll)
            add_box(f"{prefix}_BracketBot_{sx}_{sy}", (cx + sx * depth_x * 0.5, cy + sy * length_y * 0.5, plinth_h + 0.02), (0.04, 0.04, 0.04), mats["chrome"], coll)


def add_tournament_table_set(
    prefix: str,
    cx: float,
    cy: float,
    mats: Dict[str, bpy.types.Material],
    coll: bpy.types.Collection,
) -> None:
    """Horizontal (East-West) 6x2.5 ft wood-top tournament table with 6 black padded chairs (3 South + 3 North)."""
    tw, td, th = 1.84, 0.78, 0.75
    add_box(f"{prefix}_Top", (cx, cy, th), (tw, td, 0.04), mats["warm_wood"], coll, bevel=0.005)
    for sx in (-tw * 0.45, tw * 0.45):
        for sy in (-td * 0.43, td * 0.43):
            add_box(f"{prefix}_Leg_{sx:.2f}_{sy:.2f}", (cx + sx, cy + sy, th * 0.5), (0.04, 0.04, th), mats["matte_black"], coll)
    # 6 chairs (3 on South side, 3 on North side, matching security cam photos #2 & #3!)
    for side_idx, sy in enumerate((-td * 0.5 - 0.25, td * 0.5 + 0.25)):
        back_off = -0.18 if side_idx == 0 else 0.18
        for c_idx, sx in enumerate((-0.58, 0.0, 0.58)):
            chx, chy = cx + sx, cy + sy
            add_box(f"{prefix}_Seat_{side_idx}_{c_idx}", (chx, chy, 0.45), (0.42, 0.40, 0.06), mats["dark_leather"], coll, bevel=0.01)
            add_box(f"{prefix}_Back_{side_idx}_{c_idx}", (chx, chy + back_off, 0.72), (0.40, 0.06, 0.34), mats["dark_leather"], coll, bevel=0.01)
            for lx in (-0.16, 0.16):
                for ly in (-0.16, 0.16):
                    add_box(f"{prefix}_CLeg_{side_idx}_{c_idx}_{lx:.2f}_{ly:.2f}", (chx + lx, chy + ly, 0.22), (0.025, 0.025, 0.44), mats["matte_black"], coll)


def add_shanks_statue(
    cx: float,
    cy: float,
    rot_z: float,
    mats: Dict[str, bpy.types.Material],
    coll: bpy.types.Collection,
) -> None:
    """Stylized life-size One Piece Shanks statue holding out the Straw Hat on a brown oval base."""
    add_cylinder("Shanks_Base", (cx, cy, 0.02), 0.46, 0.04, mats["warm_wood"], coll, segments=24)
    # Legs & sandals
    add_cylinder("Shanks_LegL", (cx - 0.14, cy, 0.44), 0.09, 0.78, mats["matte_black"], coll, segments=12)
    add_cylinder("Shanks_LegR", (cx + 0.14, cy, 0.44), 0.09, 0.78, mats["matte_black"], coll, segments=12)
    # Torso (white shirt + red sash) & black pirate cape
    add_box("Shanks_Torso", (cx, cy, 1.08), (0.42, 0.26, 0.56), mats["stucco_white"], coll, rotation_z=rot_z, bevel=0.04)
    add_box("Shanks_Sash", (cx, cy, 0.84), (0.44, 0.28, 0.10), mats["shanks_red"], coll, rotation_z=rot_z)
    add_box("Shanks_Cape", (cx + 0.10 * math.cos(rot_z), cy + 0.10 * math.sin(rot_z), 0.94), (0.54, 0.28, 1.02), mats["matte_black"], coll, rotation_z=rot_z, bevel=0.05)
    # Head & crimson hair
    add_sphere("Shanks_Head", (cx, cy, 1.48), 0.14, mats["skin_tone"], coll)
    add_sphere("Shanks_Hair", (cx + 0.02, cy, 1.54), 0.15, mats["shanks_red"], coll, scale=(1.05, 1.05, 0.88))
    # Outstretched arm holding the Straw Hat
    hx = cx - 0.52 * math.cos(rot_z)
    hy = cy - 0.52 * math.sin(rot_z)
    add_box("Shanks_Arm", ((cx + hx) * 0.5, (cy + hy) * 0.5, 1.24), (0.48, 0.10, 0.10), mats["stucco_white"], coll, rotation_z=rot_z)
    add_cylinder("Shanks_HatBrim", (hx, hy, 1.26), 0.22, 0.025, mats["straw_yellow"], coll, segments=20)
    add_cylinder("Shanks_HatCrown", (hx, hy, 1.32), 0.12, 0.11, mats["straw_yellow"], coll, segments=20)
    add_cylinder("Shanks_HatBand", (hx, hy, 1.285), 0.124, 0.032, mats["shanks_red"], coll, segments=20)
