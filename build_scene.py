"""
Master headless Blender script for 777 Card Factory.
Assembles the full 30x60 ft store + updated Lobby/Lounge/Tournament + new Back Room,
configures Cycles GPU (OPTIX/CUDA + OpenImageDenoise), exports .blend and .glb,
and renders 9 curated architectural exterior & interior camera views.

Usage (Colab or local Blender 4.2+):
    blender --background --python build_scene.py -- --samples 96 --res 1600x1000 --mood evening_storefront
"""

import argparse
import os
import sys
from typing import Dict, List, Tuple

import bpy
from mathutils import Vector

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

from config import FT, StoreConfig
from geometry_utils import ensure_collection, link_object
from materials import build_materials, setup_world_lighting
from rooms import build_backroom, build_lobby, build_lounge_and_tournament, build_shell_and_exterior


def clear_scene() -> None:
    bpy.ops.wm.read_factory_settings(use_empty=True)


def configure_cycles(samples: int, res_x: int, res_y: int) -> None:
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.samples = samples
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.02
    scene.cycles.use_denoising = True
    try:
        scene.cycles.denoiser = "OPENIMAGEDENOISE"
    except Exception:
        pass
    scene.cycles.max_bounces = 8
    scene.cycles.diffuse_bounces = 4
    scene.cycles.glossy_bounces = 4
    scene.cycles.transmission_bounces = 6
    scene.cycles.transparent_max_bounces = 8

    # Prefer GPU (OPTIX -> CUDA -> CPU fallback)
    prefs = bpy.context.preferences.addons.get("cycles")
    gpu_enabled = False
    if prefs is not None:
        cprefs = prefs.preferences
        for dev_type in ("OPTIX", "CUDA", "HIP", "METAL"):
            try:
                cprefs.compute_device_type = dev_type
                cprefs.get_devices()
                devs = [d for d in cprefs.devices if d.type == dev_type]
                if devs:
                    for d in cprefs.devices:
                        d.use = (d.type == dev_type)
                    scene.cycles.device = "GPU"
                    gpu_enabled = True
                    print(f"[Cycles] Using GPU backend: {dev_type} ({len(devs)} device(s))")
                    break
            except Exception:
                continue
    if not gpu_enabled:
        scene.cycles.device = "CPU"
        print("[Cycles] No GPU detected — falling back to CPU")

    scene.render.resolution_x = res_x
    scene.render.resolution_y = res_y
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX" if "AgX" in [i.identifier for i in scene.view_settings.bl_rna.properties["view_transform"].enum_items] else "Filmic"
    scene.view_settings.exposure = 0.25


def add_camera(
    name: str,
    location: Tuple[float, float, float],
    target: Tuple[float, float, float],
    lens_mm: float,
    coll: bpy.types.Collection,
) -> bpy.types.Object:
    cdata = bpy.data.cameras.new(name=name)
    cdata.lens = lens_mm
    cdata.clip_start = 0.08
    cdata.clip_end = 250.0
    cobj = bpy.data.objects.new(name, cdata)
    cobj.location = Vector(location)
    direction = Vector(target) - Vector(location)
    cobj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    link_object(cobj, coll)
    return cobj


def build_cameras(cfg: StoreConfig) -> List[Tuple[str, bpy.types.Object, bool]]:
    """Returns list of (filename, camera_obj, hide_ceiling_for_dollhouse)."""
    cam_coll = ensure_collection("10_Cameras")
    x_div = cfg.x_div
    x_be = cfg.x_back_east
    x_le = cfg.x_lobby_east
    y_fe = cfg.y_front_end
    y_part = cfg.y_partition
    y_back = cfg.y_back

    specs = [
        ("01_dollhouse_overview", (x_le + 6.5, -6.0, 14.5), (x_div + 1.2, y_back * 0.48, 0.8), 28.0, True),
        ("02_topdown_blueprint", (x_le * 0.5, y_back * 0.5, 25.0), (x_le * 0.5, y_back * 0.501, 0.0), 34.0, True),
        ("03_exterior_storefront", ((x_div + x_le) * 0.5, -7.8, 1.75), ((x_div + x_le) * 0.5, 0.0, 2.05), 26.0, False),
        ("04_lobby_hero_island_desk", (x_div + 0.85, 1.15, 1.55), (x_le - 1.45, y_fe - 2.10, 1.15), 20.0, False),
        ("05_lobby_slab_island_closeup", (x_div + 1.85, 2.35, 1.38), (x_le - 1.15, 3.25, 0.92), 26.0, False),
        ("06_lounge_relocated_desk", (0.55, 5.10, 1.85), (2.55, 1.55, 0.95), 20.0, False),
        ("07_tournament_hall", (1.25, 5.45, 1.65), (2.25, 15.80, 1.15), 21.0, False),
        ("08_backroom_vending_ripnship", (x_be - 0.55, y_fe + 0.75, 1.68), (x_div + 1.65, y_part - 1.45, 1.15), 20.0, False),
        ("09_backroom_podcast_office_stock", (x_be - 0.75, y_back - 0.95, 1.85), (x_div + 1.85, y_part + 1.60, 1.05), 20.0, False),
    ]
    return [(name, add_camera(name, loc, tgt, lens, cam_coll), hide_ceil) for name, loc, tgt, lens, hide_ceil in specs]


def parse_args(argv: List[str]) -> argparse.Namespace:
    if "--" in argv:
        argv = argv[argv.index("--") + 1 :]
    else:
        argv = []
    p = argparse.ArgumentParser()
    p.add_argument("--samples", type=int, default=64)
    p.add_argument("--res", type=str, default="1440x900")
    p.add_argument("--mood", type=str, default="evening_storefront", choices=["evening_storefront", "daylight", "night_neon"])
    p.add_argument("--out", type=str, default=os.path.join(SCRIPT_DIR, "renders"))
    p.add_argument("--views", type=str, default="all", help="Comma-separated camera prefixes or 'all'")
    p.add_argument("--export-glb", action="store_true")
    return p.parse_args(argv)


def main() -> None:
    args = parse_args(sys.argv)
    res_x, res_y = (int(v) for v in args.res.lower().split("x"))
    os.makedirs(args.out, exist_ok=True)

    clear_scene()
    cfg = StoreConfig()
    mats = build_materials()
    setup_world_lighting(args.mood)

    build_shell_and_exterior(cfg, mats)
    build_lobby(cfg, mats)
    build_lounge_and_tournament(cfg, mats)
    build_backroom(cfg, mats)

    cameras = build_cameras(cfg)
    configure_cycles(args.samples, res_x, res_y)

    blend_path = os.path.join(args.out, "777_card_factory.blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend_path)
    print(f"[Saved] {blend_path}")

    if args.export_glb:
        glb_path = os.path.join(args.out, "777_card_factory.glb")
        bpy.ops.export_scene.gltf(filepath=glb_path, export_format="GLB")
        print(f"[Exported] {glb_path}")

    selected = None if args.views == "all" else {v.strip() for v in args.views.split(",") if v.strip()}
    ceil_coll = bpy.data.collections.get("09_Ceiling_Cutaway")

    for name, cam_obj, hide_ceil in cameras:
        if selected and not any(name.startswith(s) for s in selected):
            continue
        if ceil_coll is not None:
            ceil_coll.hide_render = hide_ceil
            ceil_coll.hide_viewport = hide_ceil
        bpy.context.scene.camera = cam_obj
        out_png = os.path.join(args.out, f"{name}.png")
        bpy.context.scene.render.filepath = out_png
        print(f"[Rendering] {name} -> {out_png}")
        bpy.ops.render.render(write_still=True)

    print("[Done] All 777 Card Factory renders complete!")


if __name__ == "__main__":
    main()
