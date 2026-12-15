"""
Detailed room builders for 777 Card Factory matching the 30 ft wide Lobby,
14 ft left wing (Lounge + Tournament), 14 ft Backroom (with existing BR kept fixed
at the SE corner of the Backroom), walkthrough photos/video, and the 3 updated layout photos.
"""

import math
from typing import Dict

import bpy

from config import FT, StoreConfig
from geometry_utils import (
    add_area_light,
    add_box,
    add_box_minmax,
    add_cylinder,
    add_oak_glass_counter,
    add_point_light,
    add_shanks_statue,
    add_stepped_slab_island,
    add_tournament_table_set,
    add_wall_with_openings,
    ensure_collection,
)


def build_shell_and_exterior(cfg: StoreConfig, mats: Dict[str, bpy.types.Material]) -> None:
    shell = ensure_collection("01_Architecture_Shell")
    ext = ensure_collection("02_Exterior_Storefront")
    ceil = ensure_collection("09_Ceiling_Cutaway")

    x_div = cfg.x_div
    x_be = cfg.x_back_east
    x_le = cfg.x_lobby_east
    y_fe = cfg.y_front_end
    y_part = cfg.y_partition
    y_back = cfg.y_back
    H = cfg.ceiling_h
    tw = cfg.ext_wall_t
    ti = cfg.int_wall_t
    br_x0, br_y0, br_x1, br_y1 = cfg.br_bounds

    # --- Ground / Parking Lot / Rear Service Alley ---
    add_box_minmax("Parking_Asphalt", -6.0, -9.5, -0.14, x_le + 6.0, y_back + 8.0, -0.02, mats["asphalt"], ext)
    add_box_minmax("Front_Sidewalk", -3.0, -2.2, -0.02, x_le + 3.0, 0.0, 0.02, mats["concrete_floor"], ext)

    # --- Interior Floor Slabs ---
    add_box_minmax("Floor_LeftWing_Marble", 0.0, 0.0, -0.02, x_div, y_back, 0.0, mats["marble_white"], shell)
    add_box_minmax("Floor_Lobby_Marble", x_div, 0.0, -0.02, x_le, y_fe, 0.0, mats["marble_white"], shell)
    add_box_minmax("Floor_Backroom_Concrete", x_div, y_fe, -0.02, x_be, y_back, 0.0, mats["concrete_floor"], shell)
    add_box_minmax("Floor_Bathroom_Tile", br_x0, br_y0, -0.015, br_x1, br_y1, 0.004, mats["tile_br"], shell)

    # --- Perimeter Exterior Walls ---
    add_box_minmax("Wall_West_Ext", -tw, 0.0, 0.0, 0.0, y_back, H, mats["wall_black"], shell)
    add_box_minmax("Wall_South_Lounge", -tw, -tw, 0.0, x_div, 0.0, H, mats["terracotta_ext"], shell)

    # 30 ft Lobby Storefront Glazing & Centered Double Doors (X = 14..44 ft, doors at 26..32 ft)
    door_x0, door_x1 = 26.0 * FT, 32.0 * FT
    add_box_minmax("Storefront_Header", x_div, -tw, 2.45, x_le + tw, 0.0, H, mats["terracotta_ext"], ext)
    add_box_minmax("Storefront_Glass_L", x_div + 0.12, -0.04, 0.08, door_x0 - 0.04, 0.0, 2.42, mats["glass"], ext)
    add_box_minmax("Storefront_Glass_R", door_x1 + 0.04, -0.04, 0.08, x_le - 0.12, 0.0, 2.42, mats["glass"], ext)
    add_box_minmax("Storefront_Door_L", door_x0 + 0.02, -0.05, 0.04, (door_x0 + door_x1) * 0.5 - 0.015, 0.0, 2.38, mats["glass"], ext)
    add_box_minmax("Storefront_Door_R", (door_x0 + door_x1) * 0.5 + 0.015, -0.05, 0.04, door_x1 - 0.02, 0.0, 2.38, mats["glass"], ext)
    for mx in (x_div + 0.06, 18.0 * FT, 22.0 * FT, door_x0, 29.0 * FT, door_x1, 36.0 * FT, 40.0 * FT, x_le - 0.06):
        add_box(f"Mullion_{mx:.2f}", (mx, -0.03, 1.24), (0.07, 0.09, 2.48), mats["chrome"], ext)

    # Exterior strip-mall terracotta parapet + cream side awnings + glowing 777 CARD FACTORY marquee
    add_box_minmax("Facade_Parapet", x_div - 0.4, -0.26, H, x_le + 0.4, 0.05, cfg.parapet_h, mats["terracotta_ext"], ext)
    add_box_minmax("Facade_Trim_L", x_div - 2.6, -0.65, 3.05, x_div - 0.25, 0.0, 3.85, mats["cream_ext"], ext)
    add_box_minmax("Facade_Trim_R", x_le + 0.25, -0.65, 3.05, x_le + 2.6, 0.0, 3.85, mats["cream_ext"], ext)
    sign_cx = (x_div + x_le) * 0.5
    add_box("Sign_Box", (sign_cx, -0.34, 3.18), (3.80, 0.16, 0.72), mats["matte_black"], ext, bevel=0.01)
    add_box("Sign_777_Red", (sign_cx - 1.05, -0.43, 3.18), (1.10, 0.04, 0.42), mats["neon_red"], ext)
    add_box("Sign_CardFactory_Gold", (sign_cx + 0.52, -0.43, 3.18), (1.85, 0.04, 0.30), mats["neon_gold"], ext)
    add_cylinder("Bollard_L", (x_div + 0.28, -0.48, 0.52), 0.065, 1.04, mats["straw_yellow"], ext, segments=14)
    add_cylinder("Bollard_R", (x_le - 0.28, -0.48, 0.52), 0.065, 1.04, mats["straw_yellow"], ext, segments=14)

    # Lobby East exterior wall (Y = 0..20 ft at X = 44 ft)
    add_box_minmax("Wall_Lobby_East", x_le, 0.0, 0.0, x_le + tw, y_fe + tw, H, mats["wall_taupe"], shell)

    # Lobby North Wall (Y = 20 ft, X = 14..44 ft):
    #   - X = 14..22 ft: passage door into Backroom (west of fixed existing BR!)
    #   - X = 22..28 ft: solid back wall of fixed existing Bathroom BR
    #   - X = 28..44 ft: exterior North wall of Lobby (behind Reception & Shanks)
    add_wall_with_openings(
        "Wall_Lobby_North",
        (x_div, y_fe),
        (x_le, y_fe),
        0.0,
        H,
        ti,
        openings=[(0.75, 1.75, 0.0, 2.18)],  # door into Backroom west of BR (X = 16.5..19.7 ft)
        mat=mats["wall_taupe"],
        coll=shell,
    )

    # Backroom East exterior wall (Y = 20..60 ft at X = 28 ft)
    add_box_minmax("Wall_Backroom_East", x_be, y_fe, 0.0, x_be + tw, y_back, H, mats["wall_taupe"], shell)

    # North exterior wall (Y = 60 ft): Tournament back wall (0..14 ft) + 14 ft Garage Door bay (14..28 ft)
    add_box_minmax("Wall_Tournament_North", -tw, y_back, 0.0, x_div + ti * 0.5, y_back + tw, H, mats["wall_black"], shell)
    gd_x0, gd_x1 = x_div + 0.35, x_be - 0.35
    add_box_minmax("Wall_Garage_L", x_div, y_back, 0.0, gd_x0, y_back + tw, H, mats["wall_taupe"], shell)
    add_box_minmax("Wall_Garage_R", gd_x1, y_back, 0.0, x_be + tw, y_back + tw, H, mats["wall_taupe"], shell)
    add_box_minmax("Wall_Garage_Header", gd_x0, y_back, 2.55, gd_x1, y_back + tw, H, mats["wall_taupe"], shell)
    for p in range(5):
        pz0 = p * 0.51
        add_box_minmax(f"Garage_Panel_{p}", gd_x0 + 0.02, y_back + 0.04, pz0 + 0.01, gd_x1 - 0.02, y_back + 0.12, pz0 + 0.49, mats["garage_metal"], shell)
    for w in range(4):
        wx = gd_x0 + 0.45 + w * ((gd_x1 - gd_x0 - 0.90) / 3.0)
        add_box(f"Garage_Win_{w}", (wx, y_back + 0.08, 2.28), (0.62, 0.10, 0.28), mats["glass"], shell)

    # --- Interior Dividing Walls ---
    # X = 14 ft spine:
    #   Y = 0..5 ft stub, Y = 5..10 ft Lobby<->Lounge noren doorway, Y = 10..20 ft solid (Oripa cabinet on Lounge side!)
    #   Y = 20..24 ft open Backroom doorway RIGHT NEXT TO THE ORIPA WALL (matches photo #1!)
    add_wall_with_openings(
        "Wall_Center_Spine",
        (x_div, 0.0),
        (x_div, y_back),
        0.0,
        H,
        ti,
        openings=[
            (cfg.lounge_stub_ft * FT, (cfg.lounge_stub_ft + cfg.lounge_door_w_ft) * FT, 0.0, 2.38),
            (20.0 * FT, 23.8 * FT, 0.0, 2.28),  # Backroom doorway right next to Oripa wall (photo #1!)
        ],
        mat=mats["wall_black"],
        coll=shell,
    )
    d_y0 = cfg.lounge_stub_ft * FT
    d_y1 = (cfg.lounge_stub_ft + cfg.lounge_door_w_ft) * FT
    add_box("DoorTrim_S", (x_div, d_y0 + 0.04, 1.20), (ti + 0.06, 0.08, 2.40), mats["olive_trim"], shell)
    add_box("DoorTrim_N", (x_div, d_y1 - 0.04, 1.20), (ti + 0.06, 0.08, 2.40), mats["olive_trim"], shell)
    add_box("DoorTrim_Top", (x_div, (d_y0 + d_y1) * 0.5, 2.40), (ti + 0.06, d_y1 - d_y0, 0.10), mats["olive_trim"], shell)
    for n in range(4):
        ny = d_y0 + 0.22 + n * ((d_y1 - d_y0 - 0.44) / 3.0)
        add_box(f"Noren_Panel_{n}", (x_div, ny, 2.16), (0.025, 0.34, 0.42), mats["shoji_paper"], shell)

    # Fixed Existing Bathroom (BR) Enclosure at SE corner of Backroom (X = 22..28 ft, Y = 20..26.5 ft)
    # West wall of BR has the existing bathroom door opening into the Backroom corridor!
    add_wall_with_openings(
        "Wall_BR_West",
        (br_x0, br_y0),
        (br_x0, br_y1),
        0.0,
        H,
        ti,
        openings=[(0.55, 1.40, 0.0, 2.12)],
        mat=mats["wall_taupe"],
        coll=shell,
    )
    add_box_minmax("Wall_BR_North", br_x0, br_y1 - ti * 0.5, 0.0, br_x1, br_y1 + ti * 0.5, H, mats["wall_taupe"], shell)

    # Green/Glass PARTITION Wall at Y = 40 ft (X = 14..28 ft)
    add_wall_with_openings(
        "Wall_Backroom_Partition",
        (x_div, y_part),
        (x_be, y_part),
        0.0,
        H,
        ti,
        openings=[
            (0.4, 1.45, 0.95, 2.35),
            (1.65, 2.65, 0.0, 2.20),
            (2.85, 3.90, 0.95, 2.35),
        ],
        mat=mats["wall_taupe"],
        coll=shell,
    )
    add_box("Partition_Frame_L", (x_div + 0.92, y_part, 1.65), (1.05, 0.04, 1.40), mats["glass"], shell)
    add_box("Partition_Frame_R", (x_div + 3.38, y_part, 1.65), (1.05, 0.04, 1.40), mats["glass"], shell)
    add_box("Partition_Accent_Bar", ((x_div + x_be) * 0.5, y_part, 2.38), (x_be - x_div, ti + 0.03, 0.06), mats["green_partition"], shell)

    # --- Ceiling (in separate Ceiling_Cutaway collection) ---
    add_box_minmax("Ceiling_LeftWing", 0.0, 0.0, H, x_div, y_back, H + 0.08, mats["ceiling_tile"], ceil)
    add_box_minmax("Ceiling_Lobby", x_div, 0.0, H, x_le, y_fe, H + 0.08, mats["ceiling_tile"], ceil)
    add_box_minmax("Ceiling_Backroom", x_div, y_fe, H, x_be, y_back, H + 0.08, mats["ceiling_tile"], ceil)
    # Lowered taupe architectural soffit wrapping Lobby Reception & Shanks corner
    add_box_minmax("Soffit_Reception", x_be - 1.2, y_fe - 2.35, cfg.soffit_h, x_le, y_fe, H, mats["wall_soffit"], ceil)


def build_lobby(cfg: StoreConfig, mats: Dict[str, bpy.types.Material]) -> None:
    coll = ensure_collection("03_Lobby_Retail")
    x0 = cfg.x_div          # 4.27 m (14 ft)
    x_be = cfg.x_back_east  # 8.53 m (28 ft)
    x1 = cfg.x_lobby_east   # 13.41 m (44 ft -> 30 ft wide lobby!)
    y1 = cfg.y_front_end    # 6.10 m (20 ft)

    # 1. NEW FRONT DESK: Twin light-oak & glass retail display counters (new photo #1)
    #    Positioned in front of the 5-tier floating sealed-box shelves along Lobby North wall (photos #4 & #5)
    rec_cx = 26.5 * FT  # ~8.08 m, centered in front of the floating shelves
    desk_y = y1 - 1.75
    add_oak_glass_counter("Reception_Desk_L", rec_cx - 0.80, desk_y, 1.56, 0.64, 0.94, mats, coll)
    add_oak_glass_counter("Reception_Desk_R", rec_cx + 0.80, desk_y, 1.56, 0.64, 0.94, mats, coll)
    add_box("Reception_POS_Base", (rec_cx - 1.22, desk_y + 0.08, 0.97), (0.34, 0.30, 0.06), mats["matte_black"], coll)
    add_box("Reception_POS_Screen", (rec_cx - 1.22, desk_y + 0.10, 1.14), (0.28, 0.03, 0.20), mats["screen_glow"], coll)

    # 5-Tier Floating Light-Oak Shelves packed with sealed TCG boxes behind Reception (photo #5)
    for tier in range(5):
        sz = 1.10 + tier * 0.27
        add_box(f"Rec_FloatShelf_{tier}", (rec_cx, y1 - 0.18, sz), (3.30, 0.24, 0.032), mats["light_oak"], coll)
        for b in range(14):
            bx = (rec_cx - 1.52) + b * 0.235
            bmat = mats["card_accent_a"] if (b + tier) % 3 == 0 else (mats["card_accent_b"] if (b + tier) % 3 == 1 else mats["card_accent_c"])
            add_box(f"Rec_Box_{tier}_{b}", (bx, y1 - 0.18, sz + 0.10), (0.14, 0.15, 0.17), bmat, coll)

    # Glowing Gold "777 CARD FACTORY" Straw-Hat Neon Sign on North Wall right of shelves
    neon_x = rec_cx + 2.15
    add_box("Lobby_Neon_Logo_Back", (neon_x, y1 - 0.09, 2.04), (0.86, 0.03, 0.56), mats["neon_gold"], coll)
    add_point_light("Light_Lobby_Neon", (neon_x, y1 - 0.42, 2.04), 45.0, 0.35, coll, color=(1.0, 0.82, 0.38))

    # 2. SHANKS LIFE-SIZE STATUE right next to shelves/neon facing WEST toward Reception (photos #4 & #5!)
    add_shanks_statue(35.8 * FT, y1 - 0.88, math.radians(180.0), mats, coll)

    # Short glass plushie/collectible showcase wall along North-East corner behind Shanks (photo #5)
    add_box("Lobby_NE_Showcase_Frame", (40.5 * FT, y1 - 0.30, 1.05), (2.15, 0.42, 2.10), mats["matte_black"], coll)
    add_box("Lobby_NE_Showcase_Glass", (40.5 * FT, y1 - 0.52, 1.10), (2.05, 0.02, 1.85), mats["glass"], coll)
    add_box("Lobby_NE_Showcase_LED", (40.5 * FT, y1 - 0.46, 1.98), (1.98, 0.03, 0.03), mats["led_cool"], coll)

    # 3. LONG BLACK LED-LIT SLAB WALL along East Wall (X = 44 ft, Y = 0.85..5.15 m)
    wall_x = x1 - 0.20
    add_box_minmax("SlabWall_Body", wall_x - 0.18, 0.85, 0.0, x1 - 0.02, y1 - 0.95, 2.18, mats["matte_black"], coll)
    for row in range(5):
        rz = 0.26 + row * 0.42
        add_box(f"SlabWall_LED_{row}", (wall_x - 0.16, 3.00, rz + 0.36), (0.025, 4.10, 0.018), mats["led_warm"], coll)
        for s in range(16):
            sy = 1.05 + s * 0.255
            smat = mats["card_accent_b"] if (s + row) % 2 == 0 else mats["card_accent_a"]
            add_box(f"SlabWall_Item_{row}_{s}", (wall_x - 0.04, sy, rz + 0.11), (0.06, 0.11, 0.17), smat, coll)
    for col in range(9):
        cy = 0.88 + col * 0.525
        add_box(f"SlabWall_Div_{col}", (wall_x - 0.09, cy, 1.09), (0.18, 0.022, 2.16), mats["matte_black"], coll)

    # 4. NEW 5-TIER STEPPED GOLD-LIT "777 | CARD FACTORY" SLAB ISLAND (new photo #2)
    #    Positioned cleanly in front of the East Slab Wall with comfortable browsing aisles!
    add_stepped_slab_island(
        "Hero_Stepped_Slab_Island",
        cx=x1 - 1.85,
        cy=3.05,
        length_y=2.45,
        depth_x=0.98,
        height=1.20,
        mats=mats,
        coll=coll,
    )
    add_point_light("Light_Hero_Island", (x1 - 2.30, 3.05, 1.65), 65.0, 0.50, coll, color=(1.0, 0.86, 0.56))

    # 5. FRONT WINDOW TALL ILLUMINATED CARD CASES & WHITE CHERRY-BLOSSOM SHOJI SCREENS (full 30 ft span!)
    left_cases = (16.2 * FT, 19.2 * FT, 22.2 * FT)
    right_cases = (35.8 * FT, 38.8 * FT, 41.8 * FT)
    for side_tag, xs in (("L", left_cases), ("R", right_cases)):
        for idx, cx in enumerate(xs):
            add_box(f"FrontCardCase_{side_tag}_{idx}_Frame", (cx, 0.34, 1.02), (0.72, 0.44, 2.04), mats["matte_black"], coll)
            add_box(f"FrontCardCase_{side_tag}_{idx}_Glass", (cx, 0.56, 1.14), (0.64, 0.02, 1.62), mats["glass"], coll)
            add_box(f"FrontCardCase_{side_tag}_{idx}_LED", (cx, 0.52, 1.92), (0.60, 0.03, 0.03), mats["led_cool"], coll)
    for sx, tag in ((24.8 * FT, "L"), (33.2 * FT, "R")):
        add_box(f"Shoji_{tag}_Frame", (sx, 0.58, 0.90), (0.62, 0.05, 1.80), mats["matte_black"], coll)
        add_box(f"Shoji_{tag}_Paper", (sx, 0.58, 0.90), (0.56, 0.06, 1.72), mats["shoji_paper"], coll)

    # Tall glass figure showcases along West Lobby wall (north of Lounge doorway)
    for idx, fy in enumerate((3.85, 4.95)):
        add_box(f"West_FigureCase_{idx}_Base", (x0 + 0.28, fy, 0.22), (0.44, 0.90, 0.44), mats["matte_black"], coll)
        add_box(f"West_FigureCase_{idx}_Glass", (x0 + 0.28, fy, 1.12), (0.42, 0.88, 1.36), mats["glass"], coll)
        add_box(f"West_FigureCase_{idx}_LED", (x0 + 0.28, fy, 1.78), (0.38, 0.84, 0.03), mats["led_cool"], coll)

    # Overhead Lobby lighting spanning the full 30 ft width
    add_area_light("Light_Lobby_West", (x0 + 2.4, 2.8, cfg.ceiling_h - 0.08), 240.0, (2.2, 2.4), coll, color=(1.0, 0.96, 0.90))
    add_area_light("Light_Lobby_East", (x1 - 2.6, 2.8, cfg.ceiling_h - 0.08), 260.0, (2.4, 2.4), coll, color=(1.0, 0.96, 0.90))
    add_area_light("Light_Lobby_Reception", (rec_cx, y1 - 1.2, cfg.soffit_h - 0.05), 160.0, (3.0, 1.0), coll, color=(1.0, 0.91, 0.76))


def build_lounge_and_tournament(cfg: StoreConfig, mats: Dict[str, bpy.types.Material]) -> None:
    lounge = ensure_collection("04_Lounge_Area")
    tourn = ensure_collection("05_Tournament_Hall")
    x_div = cfg.x_div
    y_back = cfg.y_back

    # --- GIANT POKÉMON WALL MURAL ON WEST WALL (Charmander -> Pikachu -> Bulbasaur -> Squirtle) ---
    mural_panels = [
        ("Charmander", 0.35, 2.15, mats["mural_charmander"]),
        ("Pikachu", 2.15, 4.00, mats["mural_pikachu"]),
        ("Bulbasaur", 4.00, 5.95, mats["mural_bulbasaur"]),
        ("Squirtle", 5.95, 7.85, mats["mural_squirtle"]),
    ]
    for pname, y0, y1, pmat in mural_panels:
        add_box_minmax(f"Mural_{pname}", 0.0, y0, 0.02, 0.03, y1, cfg.ceiling_h - 0.05, pmat, lounge)

    # --- LOUNGE SOUTH WALL (Drink Fridge, White 777 Snack Rack, Tall Black 777 Shelf) ---
    add_box("Lounge_DrinkFridge", (x_div - 0.52, 0.42, 1.05), (0.70, 0.68, 2.10), mats["matte_black"], lounge)
    add_box("Lounge_DrinkFridge_Glass", (x_div - 0.52, 0.77, 1.12), (0.58, 0.02, 1.56), mats["glass"], lounge)
    add_box("Lounge_DrinkFridge_LED", (x_div - 0.52, 0.73, 1.84), (0.54, 0.03, 0.03), mats["led_cool"], lounge)
    add_box("Lounge_SnackRack", (x_div - 1.38, 0.34, 0.96), (0.86, 0.44, 1.92), mats["stucco_white"], lounge)
    for t in range(4):
        add_box(f"Snack_Row_{t}", (x_div - 1.38, 0.44, 0.45 + t * 0.36), (0.76, 0.24, 0.16), mats["card_accent_b"] if t % 2 == 0 else mats["card_accent_c"], lounge)
    add_box("Lounge_777Shelf", (1.35, 0.34, 1.04), (1.75, 0.42, 2.08), mats["matte_black"], lounge)
    add_box("Lounge_777Shelf_Header", (1.35, 0.56, 1.96), (0.52, 0.03, 0.14), mats["led_cool"], lounge)

    # --- RELOCATED OLD DARK-MARBLE FRONT DESK IN LOUNGE (new photo #3!) ---
    add_box("Relocated_MarbleDesk_Body", (2.15, 1.65, 0.48), (2.25, 0.66, 0.96), mats["marble_dark"], lounge, bevel=0.01)
    add_box("Relocated_MarbleDesk_Side", (3.12, 1.25, 0.46), (0.48, 0.62, 0.92), mats["marble_dark"], lounge, bevel=0.01)
    add_box("Relocated_POS", (2.55, 1.68, 1.10), (0.28, 0.04, 0.22), mats["stucco_white"], lounge)
    add_box("Relocated_Playmat", (1.80, 1.66, 0.97), (0.64, 0.36, 0.01), mats["card_accent_c"], lounge)

    # --- LOUNGE SEATING (Loveseat backed to marble desk + Armchair by Bulbasaur + Glass table + 3 Ottomans) ---
    add_box("Lounge_Sofa_Seat", (2.15, 2.48, 0.28), (1.58, 0.78, 0.34), mats["dark_leather"], lounge, bevel=0.03)
    add_box("Lounge_Sofa_Back", (2.15, 2.15, 0.60), (1.58, 0.18, 0.56), mats["dark_leather"], lounge, bevel=0.03)
    add_box("Lounge_Sofa_ArmL", (1.42, 2.48, 0.48), (0.14, 0.78, 0.44), mats["dark_leather"], lounge, bevel=0.02)
    add_box("Lounge_Sofa_ArmR", (2.88, 2.48, 0.48), (0.14, 0.78, 0.44), mats["dark_leather"], lounge, bevel=0.02)
    # Matching black leather armchair tucked against Bulbasaur mural facing East (photo #3!)
    add_box("Lounge_Chair_Seat", (0.62, 3.65, 0.28), (0.84, 0.88, 0.34), mats["dark_leather"], lounge, bevel=0.03)
    add_box("Lounge_Chair_Back", (0.28, 3.65, 0.60), (0.18, 0.88, 0.56), mats["dark_leather"], lounge, bevel=0.03)
    add_box("Lounge_Table_Glass", (1.95, 3.65, 0.44), (0.86, 0.86, 0.025), mats["glass"], lounge)
    for sx in (-0.41, 0.41):
        for sy in (-0.41, 0.41):
            add_box(f"Lounge_Table_Leg_{sx:.2f}_{sy:.2f}", (1.95 + sx, 3.65 + sy, 0.22), (0.03, 0.03, 0.44), mats["matte_black"], lounge)
    for idx, (ox, oy) in enumerate(((2.82, 3.55), (3.08, 3.98), (2.62, 4.10))):
        add_cylinder(f"Ottoman_Body_{idx}", (ox, oy, 0.22), 0.20, 0.38, mats["dark_leather"], lounge, segments=18)
        add_cylinder(f"Ottoman_Gold_{idx}", (ox, oy, 0.04), 0.205, 0.07, mats["brushed_gold"], lounge, segments=18)

    # --- WOOD-FRAMED RED-BACKED ORIPA WALL CABINET + 3 ANIME SCROLLS RIGHT NEXT TO BACKROOM DOOR (photo #1!) ---
    add_box("Lounge_OripaCab_Frame", (x_div - 0.24, 4.92, 1.02), (0.34, 2.15, 2.02), mats["warm_wood"], lounge)
    add_box("Lounge_OripaCab_Back", (x_div - 0.12, 4.92, 1.02), (0.04, 2.02, 1.88), mats["red_velvet"], lounge)
    add_box("Lounge_OripaCab_Glass", (x_div - 0.41, 4.92, 1.02), (0.02, 2.02, 1.88), mats["glass"], lounge)
    for idx, (sy, smat) in enumerate(((4.25, mats["mural_bulbasaur"]), (4.92, mats["mural_pikachu"]), (5.58, mats["mural_charmander"]))):
        add_box(f"Anime_Scroll_{idx}", (x_div - 0.10, sy, 2.52), (0.025, 0.46, 0.78), smat, lounge)

    # --- TOURNAMENT HALL (Y = 20..60 ft, X = 0..14 ft): MATCHES PHOTOS #1, #2, #3! ---
    # 6 horizontal (East-West) wood-top tables (6x2.5 ft, 6 chairs each = 36 seats!) along West side,
    # leaving a crisp wide East marble aisle!
    for i in range(6):
        ty = 6.20 + i * 1.92
        add_tournament_table_set(f"Tourn_Table_{i}", 1.38, ty, mats, tourn)

    # Black leather couch + grey trash can tucked against East wall mid-hall (photos #1, #2, #3!)
    add_box("Tourn_EastSofa_Seat", (x_div - 0.48, 12.15, 0.28), (0.78, 1.72, 0.34), mats["dark_leather"], tourn, bevel=0.03)
    add_box("Tourn_EastSofa_Back", (x_div - 0.16, 12.15, 0.60), (0.18, 1.72, 0.56), mats["dark_leather"], tourn, bevel=0.03)
    add_box("Tourn_TrashCan", (x_div - 0.32, 10.90, 0.38), (0.36, 0.36, 0.76), mats["concrete_floor"], tourn)

    # Framed anime playmats & art along West matte-black wall (north of Squirtle mural)
    for i in range(6):
        py = 8.45 + i * 1.55
        pmat = mats["card_accent_a"] if i % 3 == 0 else (mats["card_accent_b"] if i % 3 == 1 else mats["card_accent_c"])
        add_box(f"Tourn_Poster_W_{i}", (0.04, py, 1.62), (0.03, 0.62, 1.12), pmat, tourn)

    # Vertical Naruto/anime scrolls (Kakashi, Itachi, Gaara) along East wall north of Backroom doorway (photos #1 & #2)
    for i in range(6):
        py = 8.15 + i * 1.58
        add_box(f"Tourn_Scroll_E_{i}", (x_div - 0.10, py, 1.88), (0.03, 0.52, 1.18), mats["card_accent_b"] if i % 2 == 0 else mats["card_accent_c"], tourn)

    # Hanging white Japanese paper lanterns in rear corner + retro arcade & banners on North wall (photo #3!)
    for idx, (lx, ly) in enumerate(((2.9, 16.4), (3.4, 16.8), (3.1, 17.3), (3.6, 17.6))):
        add_cylinder(f"Tourn_Lantern_{idx}", (lx, ly, 2.58), 0.14, 0.32, mats["shoji_paper"], tourn, segments=14)
    add_box("Tourn_Arcade_Body", (x_div - 0.58, y_back - 0.32, 1.15), (0.72, 0.52, 1.65), mats["matte_black"], tourn)
    add_box("Tourn_Arcade_Screen", (x_div - 0.58, y_back - 0.59, 1.38), (0.50, 0.03, 0.44), mats["screen_glow"], tourn)
    for i in range(4):
        bx = 0.55 + i * 0.68
        bmat = mats["card_accent_c"] if i % 2 == 0 else mats["card_accent_b"]
        add_box(f"Tourn_BackBanner_{i}", (bx, y_back - 0.05, 1.45), (0.56, 0.04, 1.65), bmat, tourn)

    for rail_x in (1.15, 3.15):
        add_box(f"Track_Rail_{rail_x:.2f}", (rail_x, 10.5, cfg.ceiling_h - 0.06), (0.05, 14.5, 0.05), mats["matte_black"], tourn)
    for y_l in (3.0, 7.5, 11.5, 15.5):
        add_area_light(f"Light_LeftWing_{y_l:.1f}", (2.15, y_l, cfg.ceiling_h - 0.10), 210.0, (1.4, 2.2), tourn, color=(1.0, 0.96, 0.92))


def build_backroom(cfg: StoreConfig, mats: Dict[str, bpy.types.Material]) -> None:
    front_coll = ensure_collection("06_Backroom_Front_Vending_RipNShip")
    back_coll = ensure_collection("07_Backroom_Back_Podcast_Office_Stock")
    br_coll = ensure_collection("08_Bathroom_BR")

    x0 = cfg.x_div          # 4.27 m (14 ft)
    x1 = cfg.x_back_east    # 8.53 m (28 ft)
    y_fe = cfg.y_front_end  # 6.10 m (20 ft)
    y_part = cfg.y_partition
    y_back = cfg.y_back
    br_x0, br_y0, br_x1, br_y1 = cfg.br_bounds  # SE corner: X = 22..28 ft, Y = 20..26.5 ft

    # =========================================================================
    # 1. FIXED EXISTING BATHROOM (BR): X = 22..28 ft, Y = 20..26.5 ft
    # =========================================================================
    add_box("BR_Vanity", (br_x1 - 0.34, br_y1 - 0.62, 0.42), (0.48, 0.88, 0.84), mats["light_oak"], br_coll)
    add_box("BR_Sink", (br_x1 - 0.34, br_y1 - 0.62, 0.86), (0.36, 0.52, 0.08), mats["porcelain"], br_coll)
    add_box("BR_Mirror", (br_x1 - 0.09, br_y1 - 0.62, 1.48), (0.03, 0.72, 0.86), mats["chrome"], br_coll)
    add_box("BR_Toilet_Tank", (br_x1 - 0.42, br_y0 + 0.28, 0.62), (0.44, 0.22, 0.46), mats["porcelain"], br_coll)
    add_cylinder("BR_Toilet_Bowl", (br_x1 - 0.42, br_y0 + 0.56, 0.22), 0.20, 0.42, mats["porcelain"], br_coll, segments=16)
    add_point_light("Light_BR", ((br_x0 + br_x1) * 0.5, (br_y0 + br_y1) * 0.5, cfg.ceiling_h - 0.25), 55.0, 0.25, br_coll)

    # =========================================================================
    # 2. FRONT OF PARTITION (Y = 20..40 ft): VENDING + MICROWAVE + RIP N SHIP
    #    Positioned cleanly north of the unchanged Bathroom BR!
    # =========================================================================
    # Two Illuminated Vending Machines along East Wall immediately north of BR (Y = 27.5..34.2 ft)
    for idx, (vy, vmat, lmat) in enumerate(((br_y1 + 0.75, mats["neon_red"], mats["led_cool"]), (br_y1 + 1.88, mats["card_accent_a"], mats["led_warm"]))):
        add_box(f"Vending_Body_{idx}", (x1 - 0.44, vy, 1.02), (0.80, 1.00, 2.04), mats["matte_black"], front_coll, bevel=0.015)
        add_box(f"Vending_Window_{idx}", (x1 - 0.85, vy, 1.18), (0.03, 0.76, 1.26), mats["glass"], front_coll)
        add_box(f"Vending_Header_{idx}", (x1 - 0.85, vy, 1.92), (0.04, 0.84, 0.16), vmat, front_coll)
        add_box(f"Vending_Glow_{idx}", (x1 - 0.80, vy, 1.75), (0.03, 0.72, 0.03), lmat, front_coll)

    # Microwave & Refreshment Station along East Wall between Vending and Partition (Y = 34.8..39.2 ft)
    mw_y = y_part - 0.92
    add_box("Microwave_Cabinet", (x1 - 0.36, mw_y, 0.45), (0.64, 1.38, 0.90), mats["matte_black"], front_coll)
    add_box("Microwave_CounterTop", (x1 - 0.36, mw_y, 0.92), (0.68, 1.42, 0.04), mats["light_oak"], front_coll)
    add_box("Microwave_Unit", (x1 - 0.34, mw_y - 0.26, 1.12), (0.42, 0.54, 0.34), mats["chrome"], front_coll)
    add_box("Microwave_Door", (x1 - 0.56, mw_y - 0.26, 1.12), (0.02, 0.36, 0.26), mats["matte_black"], front_coll)
    add_box("Coffee_Kettle", (x1 - 0.32, mw_y + 0.32, 1.08), (0.24, 0.24, 0.28), mats["matte_black"], front_coll)
    add_box("Microwave_UpperShelf", (x1 - 0.18, mw_y, 1.72), (0.30, 1.30, 0.04), mats["light_oak"], front_coll)

    # Rip n Ship Live Streaming Studio (West side, Y = 31..38.8 ft)
    rns_cx, rns_cy = x0 + 1.30, y_part - 1.45
    add_box("RipNShip_DeskTop", (rns_cx, rns_cy, 0.76), (0.84, 1.85, 0.045), mats["light_oak"], front_coll, bevel=0.008)
    add_box("RipNShip_LegS", (rns_cx, rns_cy - 0.82, 0.38), (0.76, 0.06, 0.76), mats["matte_black"], front_coll)
    add_box("RipNShip_LegN", (rns_cx, rns_cy + 0.82, 0.38), (0.76, 0.06, 0.76), mats["matte_black"], front_coll)
    add_box("RipNShip_Playmat", (rns_cx, rns_cy, 0.79), (0.52, 0.96, 0.01), mats["card_accent_c"], front_coll)
    add_cylinder("RipNShip_RigPoleS", (rns_cx + 0.32, rns_cy - 0.65, 1.42), 0.02, 1.32, mats["matte_black"], front_coll, segments=10)
    add_cylinder("RipNShip_RigPoleN", (rns_cx + 0.32, rns_cy + 0.65, 1.42), 0.02, 1.32, mats["matte_black"], front_coll, segments=10)
    add_box("RipNShip_Crossbar", (rns_cx + 0.06, rns_cy, 2.05), (0.04, 1.36, 0.04), mats["matte_black"], front_coll)
    add_box("RipNShip_TopCam", (rns_cx, rns_cy, 1.98), (0.12, 0.14, 0.10), mats["matte_black"], front_coll)
    add_cylinder("RipNShip_RingLight", (rns_cx + 0.34, rns_cy, 1.62), 0.22, 0.04, mats["led_cool"], front_coll, segments=20, rotation=(0.0, math.pi * 0.5, 0.0))
    add_box("RipNShip_Mon1", (rns_cx + 0.24, rns_cy - 0.42, 1.08), (0.04, 0.54, 0.34), mats["screen_glow"], front_coll)
    add_box("RipNShip_Mon2", (rns_cx + 0.24, rns_cy + 0.42, 1.08), (0.04, 0.54, 0.34), mats["screen_glow"], front_coll)
    add_box("RipNShip_ChairSeat", (rns_cx - 0.68, rns_cy, 0.46), (0.50, 0.50, 0.08), mats["dark_leather"], front_coll)
    add_box("RipNShip_ChairBack", (rns_cx - 0.90, rns_cy, 0.92), (0.10, 0.46, 0.84), mats["shanks_red"], front_coll)
    add_box("RipNShip_BackShelf", (x0 + 0.24, rns_cy, 1.05), (0.34, 1.90, 2.10), mats["matte_black"], front_coll)
    add_box("RipNShip_Neon", (x0 + 0.16, rns_cy, 2.38), (0.04, 1.25, 0.26), mats["neon_cyan"], front_coll)
    add_area_light("Light_Backroom_Front", ((x0 + x1) * 0.5, (y_fe + y_part) * 0.5 + 0.5, cfg.ceiling_h - 0.10), 220.0, (2.0, 2.6), front_coll, color=(1.0, 0.95, 0.90))

    # =========================================================================
    # 3. BACK OF PARTITION (Y = 40..60 ft): PODCAST + OFFICE + STOCKROOM + GARAGE
    # =========================================================================
    pod_cx, pod_cy = x0 + 1.15, y_part + 1.45
    for s in range(14):
        sy = y_part + 0.25 + s * 0.18
        add_box(f"Pod_Slat_{s}", (x0 + 0.11, sy, 1.35), (0.04, 0.07, 2.55), mats["light_oak"], back_coll)
    add_box("Pod_FoamWall", (x0 + 0.09, pod_cy, 1.35), (0.02, 2.55, 2.55), mats["acoustic_foam"], back_coll)
    add_box("Pod_Neon", (x0 + 0.15, pod_cy, 2.25), (0.04, 1.15, 0.24), mats["neon_purple"], back_coll)
    add_box("Pod_GlassWall", (x0 + 2.25, pod_cy, 1.35), (0.04, 2.35, 2.55), mats["glass"], back_coll)
    add_box("Pod_GlassFrame", (x0 + 2.25, pod_cy, 2.64), (0.07, 2.40, 0.06), mats["matte_black"], back_coll)
    add_cylinder("Pod_TableTop", (pod_cx, pod_cy, 0.75), 0.66, 0.05, mats["warm_wood"], back_coll, segments=24)
    add_cylinder("Pod_TablePed", (pod_cx, pod_cy, 0.37), 0.16, 0.72, mats["matte_black"], back_coll, segments=16)
    for i in range(3):
        ang = math.radians(30.0 + i * 120.0)
        mx, my = pod_cx + math.cos(ang) * 0.42, pod_cy + math.sin(ang) * 0.42
        cx, cy = pod_cx + math.cos(ang) * 0.96, pod_cy + math.sin(ang) * 0.96
        add_cylinder(f"Pod_MicStand_{i}", (mx, my, 0.96), 0.015, 0.42, mats["matte_black"], back_coll, segments=8)
        add_cylinder(f"Pod_MicCap_{i}", (mx - math.cos(ang) * 0.08, my - math.sin(ang) * 0.08, 1.14), 0.032, 0.10, mats["matte_black"], back_coll, segments=10, rotation=(0.0, math.pi * 0.35, ang))
        add_box(f"Pod_ChairSeat_{i}", (cx, cy, 0.46), (0.44, 0.44, 0.07), mats["dark_leather"], back_coll, rotation_z=ang)
        add_box(f"Pod_ChairBack_{i}", (cx + math.cos(ang) * 0.18, cy + math.sin(ang) * 0.18, 0.76), (0.07, 0.42, 0.48), mats["dark_leather"], back_coll, rotation_z=ang)
    add_point_light("Light_Podcast_Warm", (pod_cx, pod_cy, 2.25), 75.0, 0.45, back_coll, color=(1.0, 0.78, 0.92))

    off_x, off_y = x1 - 0.95, y_part + 1.40
    add_box("Office_Desk_Main", (off_x, off_y, 0.75), (0.76, 1.60, 0.045), mats["warm_wood"], back_coll)
    add_box("Office_Desk_Return", (off_x + 0.35, off_y - 0.85, 0.75), (0.80, 0.62, 0.045), mats["warm_wood"], back_coll)
    add_box("Office_Pedestal", (off_x + 0.12, off_y + 0.52, 0.36), (0.50, 0.46, 0.70), mats["matte_black"], back_coll)
    add_box("Office_MonL", (off_x + 0.18, off_y - 0.25, 1.06), (0.04, 0.52, 0.32), mats["screen_glow"], back_coll)
    add_box("Office_MonR", (off_x + 0.18, off_y + 0.30, 1.06), (0.04, 0.52, 0.32), mats["screen_glow"], back_coll)
    add_box("Office_ChairSeat", (off_x - 0.58, off_y, 0.46), (0.48, 0.48, 0.07), mats["dark_leather"], back_coll)
    add_box("Office_ChairBack", (off_x - 0.80, off_y, 0.84), (0.08, 0.46, 0.68), mats["dark_leather"], back_coll)

    for side_tag, rx in (("W", x0 + 0.42), ("E", x1 - 0.42)):
        for r_idx in range(2):
            ry = y_part + 3.55 + r_idx * 1.48
            rw, rd, rh = 0.62, 1.38, 2.25
            for px in (-rw * 0.46, rw * 0.46):
                for py in (-rd * 0.46, rd * 0.46):
                    add_box(f"Rack_{side_tag}_{r_idx}_Post_{px:.2f}_{py:.2f}", (rx + px, ry + py, rh * 0.5), (0.04, 0.04, rh), mats["matte_black"], back_coll)
            for lvl in range(4):
                lz = 0.16 + lvl * 0.58
                add_box(f"Rack_{side_tag}_{r_idx}_Shelf_{lvl}", (rx, ry, lz), (rw, rd, 0.03), mats["matte_black"], back_coll)
                for bx in (-0.34, 0.0, 0.34):
                    add_box(f"Case_{side_tag}_{r_idx}_{lvl}_{bx:.2f}", (rx, ry + bx, lz + 0.21), (0.44, 0.30, 0.36), mats["cardboard"], back_coll)

    add_area_light("Light_Backroom_Rear", ((x0 + x1) * 0.5, y_part + 3.2, cfg.ceiling_h - 0.10), 240.0, (2.2, 3.2), back_coll, color=(1.0, 0.97, 0.94))
