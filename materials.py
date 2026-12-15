"""
Procedural PBR materials & interior/exterior lighting setup for 777 Card Factory (Blender 4.x / 3.6).
Uses Object-space procedural shaders so zero external image textures are needed in Colab.
"""

import math
from typing import Dict, Iterable, Tuple

import bpy


def _set_input(node: bpy.types.Node, names: Iterable[str], value) -> None:
    for n in names:
        if n in node.inputs:
            node.inputs[n].default_value = value
            return


def _new_material(name: str):
    if name in bpy.data.materials:
        mat = bpy.data.materials[name]
        mat.node_tree.nodes.clear()
    else:
        mat = bpy.data.materials.new(name=name)
        mat.use_nodes = True
        mat.node_tree.nodes.clear()
    nt = mat.node_tree
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    out.location = (520, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.location = (180, 0)
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat, nt, bsdf, out


def _add_vein_or_noise(
    nt: bpy.types.NodeTree,
    bsdf: bpy.types.Node,
    scale: float,
    detail: float,
    bump_strength: float,
    color_a: Tuple[float, float, float, float],
    color_b: Tuple[float, float, float, float],
    stretch: Tuple[float, float, float] = (1.0, 1.0, 1.0),
    wave: bool = False,
) -> None:
    tc = nt.nodes.new("ShaderNodeTexCoord")
    tc.location = (-860, 0)
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.location = (-660, 0)
    mp.inputs["Scale"].default_value = stretch
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])

    if wave:
        tex = nt.nodes.new("ShaderNodeTexWave")
        tex.wave_type = "BANDS"
        tex.bands_direction = "DIAGONAL"
        tex.inputs["Scale"].default_value = scale
        tex.inputs["Distortion"].default_value = 9.0
        tex.inputs["Detail"].default_value = detail
        nt.links.new(mp.outputs["Vector"], tex.inputs["Vector"])
        fac_out = tex.outputs["Fac"]
    else:
        tex = nt.nodes.new("ShaderNodeTexNoise")
        tex.inputs["Scale"].default_value = scale
        tex.inputs["Detail"].default_value = detail
        tex.inputs["Roughness"].default_value = 0.62
        nt.links.new(mp.outputs["Vector"], tex.inputs["Vector"])
        fac_out = tex.outputs["Fac"]
    tex.location = (-440, 0)

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.location = (-180, 120)
    ramp.color_ramp.elements[0].position = 0.28
    ramp.color_ramp.elements[0].color = color_a
    ramp.color_ramp.elements[1].position = 0.78
    ramp.color_ramp.elements[1].color = color_b
    nt.links.new(fac_out, ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])

    if bump_strength > 0.0:
        bump = nt.nodes.new("ShaderNodeBump")
        bump.location = (-120, -140)
        bump.inputs["Strength"].default_value = bump_strength
        bump.inputs["Distance"].default_value = 0.015
        nt.links.new(fac_out, bump.inputs["Height"])
        nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])


def _simple_mat(
    name: str,
    color: Tuple[float, float, float, float],
    roughness: float = 0.5,
    metallic: float = 0.0,
) -> bpy.types.Material:
    mat, _, bsdf, _ = _new_material(name)
    bsdf.inputs["Base Color"].default_value = color
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    return mat


def _emissive_mat(
    name: str,
    color: Tuple[float, float, float, float],
    strength: float = 6.0,
) -> bpy.types.Material:
    mat, _, bsdf, _ = _new_material(name)
    bsdf.inputs["Base Color"].default_value = color
    _set_input(bsdf, ["Emission Color", "Emission"], color)
    _set_input(bsdf, ["Emission Strength"], strength)
    bsdf.inputs["Roughness"].default_value = 0.2
    return mat


def build_materials() -> Dict[str, bpy.types.Material]:
    mats: Dict[str, bpy.types.Material] = {}

    # Glossy white veined marble porcelain tile (Lobby + Lounge + Tournament floor)
    mat, nt, bsdf, _ = _new_material("Marble_White")
    _add_vein_or_noise(nt, bsdf, 1.8, 6.0, 0.02, (0.68, 0.70, 0.73, 1.0), (0.94, 0.94, 0.95, 1.0), stretch=(0.7, 0.7, 1.0), wave=True)
    bsdf.inputs["Roughness"].default_value = 0.09
    _set_input(bsdf, ["Coat Weight", "Clearcoat"], 0.65)
    mats["marble_white"] = mat

    # Dark veined charcoal marble (Relocated old front desk in Lounge)
    mat, nt, bsdf, _ = _new_material("Marble_Dark")
    _add_vein_or_noise(nt, bsdf, 2.8, 7.0, 0.03, (0.04, 0.045, 0.055, 1.0), (0.28, 0.29, 0.32, 1.0), stretch=(1.2, 1.2, 1.2), wave=True)
    bsdf.inputs["Roughness"].default_value = 0.16
    _set_input(bsdf, ["Coat Weight", "Clearcoat"], 0.55)
    mats["marble_dark"] = mat

    # Polished light-grey concrete (Back Room & Stockroom floor)
    mat, nt, bsdf, _ = _new_material("Concrete_Backroom")
    _add_vein_or_noise(nt, bsdf, 3.2, 6.0, 0.08, (0.40, 0.42, 0.44, 1.0), (0.50, 0.52, 0.54, 1.0))
    bsdf.inputs["Roughness"].default_value = 0.45
    mats["concrete_floor"] = mat

    # Light natural oak (New front desk, floating shelves, stepped slab island, podcast slats)
    mat, nt, bsdf, _ = _new_material("Light_Oak")
    _add_vein_or_noise(nt, bsdf, 6.0, 7.0, 0.06, (0.56, 0.41, 0.25, 1.0), (0.74, 0.58, 0.39, 1.0), stretch=(1.0, 6.0, 1.0))
    bsdf.inputs["Roughness"].default_value = 0.36
    mats["light_oak"] = mat

    # Warm walnut / tournament tabletop wood
    mat, nt, bsdf, _ = _new_material("Warm_Wood")
    _add_vein_or_noise(nt, bsdf, 5.5, 6.0, 0.07, (0.34, 0.22, 0.12, 1.0), (0.52, 0.36, 0.20, 1.0), stretch=(1.0, 5.5, 1.0))
    bsdf.inputs["Roughness"].default_value = 0.38
    mats["warm_wood"] = mat

    # Walls & architectural finishes
    mats["wall_taupe"] = _simple_mat("Wall_Taupe", (0.58, 0.54, 0.50, 1.0), roughness=0.78)
    mats["wall_soffit"] = _simple_mat("Wall_Soffit", (0.45, 0.42, 0.40, 1.0), roughness=0.72)
    mats["wall_black"] = _simple_mat("Wall_Black", (0.045, 0.048, 0.055, 1.0), roughness=0.68)
    mats["ceiling_tile"] = _simple_mat("Ceiling_Tile", (0.87, 0.87, 0.88, 1.0), roughness=0.86)
    mats["terracotta_ext"] = _simple_mat("Terracotta_Ext", (0.46, 0.22, 0.14, 1.0), roughness=0.85)
    mats["cream_ext"] = _simple_mat("Cream_Ext", (0.76, 0.71, 0.61, 1.0), roughness=0.82)
    mats["olive_trim"] = _simple_mat("Olive_Trim", (0.24, 0.28, 0.18, 1.0), roughness=0.68)
    mats["stucco_white"] = _simple_mat("Stucco_White", (0.92, 0.92, 0.91, 1.0), roughness=0.72)
    mats["matte_black"] = _simple_mat("Matte_Black", (0.04, 0.042, 0.048, 1.0), roughness=0.35, metallic=0.25)
    mats["chrome"] = _simple_mat("Chrome", (0.86, 0.88, 0.90, 1.0), roughness=0.14, metallic=0.95)
    mats["brushed_gold"] = _simple_mat("Brushed_Gold", (0.82, 0.64, 0.28, 1.0), roughness=0.24, metallic=0.88)
    mats["dark_leather"] = _simple_mat("Dark_Leather", (0.05, 0.05, 0.06, 1.0), roughness=0.32)
    mats["red_velvet"] = _simple_mat("Red_Display_Back", (0.48, 0.05, 0.06, 1.0), roughness=0.65)
    mats["shoji_paper"] = _simple_mat("Shoji_Paper", (0.94, 0.91, 0.86, 1.0), roughness=0.85)
    mats["acoustic_foam"] = _simple_mat("Acoustic_Foam", (0.10, 0.11, 0.14, 1.0), roughness=0.92)
    mats["garage_metal"] = _simple_mat("Garage_Metal", (0.76, 0.78, 0.80, 1.0), roughness=0.38, metallic=0.45)
    mats["cardboard"] = _simple_mat("Cardboard_Case", (0.52, 0.39, 0.24, 1.0), roughness=0.88)
    mats["asphalt"] = _simple_mat("Asphalt", (0.11, 0.115, 0.125, 1.0), roughness=0.92)
    mats["tile_br"] = _simple_mat("Bathroom_Tile", (0.80, 0.83, 0.85, 1.0), roughness=0.28)
    mats["porcelain"] = _simple_mat("Porcelain", (0.96, 0.96, 0.97, 1.0), roughness=0.12)

    # Pokémon mural palette & Shanks colors
    mats["mural_charmander"] = _simple_mat("Mural_Charmander", (0.90, 0.42, 0.12, 1.0), roughness=0.65)
    mats["mural_pikachu"] = _simple_mat("Mural_Pikachu", (0.95, 0.78, 0.10, 1.0), roughness=0.65)
    mats["mural_bulbasaur"] = _simple_mat("Mural_Bulbasaur", (0.36, 0.68, 0.36, 1.0), roughness=0.65)
    mats["mural_squirtle"] = _simple_mat("Mural_Squirtle", (0.28, 0.56, 0.78, 1.0), roughness=0.65)
    mats["shanks_red"] = _simple_mat("Shanks_Red", (0.68, 0.10, 0.10, 1.0), roughness=0.45)
    mats["skin_tone"] = _simple_mat("Skin_Tone", (0.84, 0.65, 0.52, 1.0), roughness=0.55)
    mats["straw_yellow"] = _simple_mat("Straw_Yellow", (0.86, 0.72, 0.28, 1.0), roughness=0.65)

    # TCG Product / Card pack accents
    mats["card_accent_a"] = _simple_mat("Card_Accent_Blue", (0.16, 0.44, 0.84, 1.0), roughness=0.22)
    mats["card_accent_b"] = _simple_mat("Card_Accent_Gold", (0.88, 0.64, 0.16, 1.0), roughness=0.22)
    mats["card_accent_c"] = _simple_mat("Card_Accent_Magenta", (0.76, 0.18, 0.48, 1.0), roughness=0.22)
    mats["green_partition"] = _simple_mat("Partition_Accent", (0.14, 0.58, 0.38, 1.0), roughness=0.35)

    # Shadow-transparent architectural glass (avoids Cycles interior shadow blocking)
    mat, nt, bsdf, out = _new_material("Arch_Glass")
    bsdf.inputs["Base Color"].default_value = (0.90, 0.96, 1.0, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.03
    _set_input(bsdf, ["Transmission Weight", "Transmission"], 0.92)
    bsdf.inputs["IOR"].default_value = 1.48
    transp = nt.nodes.new("ShaderNodeBsdfTransparent")
    transp.location = (180, -220)
    lp = nt.nodes.new("ShaderNodeLightPath")
    lp.location = (-80, -340)
    mix = nt.nodes.new("ShaderNodeMixShader")
    mix.location = (400, -40)
    nt.links.new(lp.outputs["Is Shadow Ray"], mix.inputs["Fac"])
    nt.links.new(bsdf.outputs["BSDF"], mix.inputs[1])
    nt.links.new(transp.outputs["BSDF"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    mats["glass"] = mat

    # Emissive LEDs & Neon signs
    mats["led_warm"] = _emissive_mat("LED_Warm", (1.0, 0.86, 0.62, 1.0), strength=6.5)
    mats["led_gold"] = _emissive_mat("LED_Gold", (1.0, 0.78, 0.35, 1.0), strength=8.0)
    mats["led_cool"] = _emissive_mat("LED_Cool", (0.82, 0.92, 1.0, 1.0), strength=7.0)
    mats["neon_gold"] = _emissive_mat("Neon_Gold", (1.0, 0.78, 0.22, 1.0), strength=12.0)
    mats["neon_red"] = _emissive_mat("Neon_Red", (1.0, 0.16, 0.14, 1.0), strength=12.0)
    mats["neon_cyan"] = _emissive_mat("Neon_Cyan", (0.14, 0.86, 1.0, 1.0), strength=10.0)
    mats["neon_purple"] = _emissive_mat("Neon_Purple", (0.76, 0.24, 1.0, 1.0), strength=9.5)
    mats["screen_glow"] = _emissive_mat("Screen_Glow", (0.35, 0.68, 1.0, 1.0), strength=3.5)

    return mats


def setup_world_lighting(mood: str = "evening_storefront") -> None:
    scene = bpy.context.scene
    if not scene.world:
        scene.world = bpy.data.worlds.new("World")
    world = scene.world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "NISHITA"
    sky.sun_disc = True

    if mood == "daylight":
        sky.sun_elevation = math.radians(48.0)
        sky.sun_rotation = math.radians(150.0)
        bg.inputs["Strength"].default_value = 0.85
    elif mood == "night_neon":
        sky.sun_elevation = math.radians(-2.0)
        sky.sun_rotation = math.radians(220.0)
        bg.inputs["Strength"].default_value = 0.15
    else:  # evening_storefront (matches IMG_2546 dusk vibe!)
        sky.sun_elevation = math.radians(8.5)
        sky.sun_rotation = math.radians(205.0)
        bg.inputs["Strength"].default_value = 0.45

    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
