"""Step 2 of the build ladder: wet street. A material with procedural puddles (world-space noise drives roughness
and darkness) on the street floor mesh, plus a few warm shop lights on the sidewalk so the puddles have something to
reflect. Re-runnable. Coordinates are Blender meters, converted like in setup_interior.py.
Run: UnrealEditor-Cmd FalseBottom.uproject -unattended -nullrhi -ExecutePythonScript=<this file>
"""
import os
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
log = open(os.path.join(HERE, "setup_wet_street_result.txt"), "w")
MESH_DIR = "/Game/FalseBottom/Environments/Meshes"

PUDDLE_SIZE_M = float(os.environ.get("PUDDLE_SIZE_M", "3.0"))        # noise feature size
PUDDLE_THRESHOLD = float(os.environ.get("PUDDLE_THRESHOLD", "0.58"))  # higher = fewer puddles
RIPPLE_CELL_CM = float(os.environ.get("RIPPLE_CELL_CM", "45"))   # one ring per grid cell
RIPPLE_STRENGTH = float(os.environ.get("RIPPLE_STRENGTH", "0.6"))
WARM = (255, 200, 140)
# name, x, y, z, color, candela, radius m: shop windows along the north sidewalk, lit from inside
STREET_LIGHTS = [("street_a", -12.0, 5.0, 2.6, WARM, 120, 12), ("street_b", 8.0, 5.0, 2.6, (255, 170, 90), 120, 12),
                 ("street_c", 20.0, 5.0, 2.6, WARM, 120, 12)]


def say(text):
    log.write(text + "\n")
    log.flush()
    unreal.log(text)


def node(mat, cls, x, y):
    return unreal.MaterialEditingLibrary.create_material_expression(mat, cls, x, y)


def link(src, src_pin, dst, dst_pin):
    if not unreal.MaterialEditingLibrary.connect_material_expressions(src, src_pin, dst, dst_pin):
        raise RuntimeError("could not connect %s -> %s pin %r" % (src.get_name(), dst.get_name(), dst_pin))


def const(mat, value, x, y):
    n = node(mat, unreal.MaterialExpressionConstant, x, y)
    n.set_editor_property("r", value)
    return n


def op(mat, cls, a, b, x, y):
    n = node(mat, cls, x, y)
    link(a, "", n, "A")
    link(b, "", n, "B")
    return n


def fn(mat, cls, a, x, y):
    n = node(mat, cls, x, y)
    link(a, "", n, "")
    return n


def channels(mat, src, letters, x, y):
    m = node(mat, unreal.MaterialExpressionComponentMask, x, y)
    for c in "rgba":
        m.set_editor_property(c, c in letters)
    link(src, "", m, "")
    return m


def cell_noise(mat, cell_id, mul, add, x, y):
    """Random value per grid cell. Gradient noise is zero on integer lattice points, so the integer cell id is
    shifted off the lattice first."""
    shifted = op(mat, unreal.MaterialExpressionAdd, op(mat, unreal.MaterialExpressionMultiply, cell_id,
                                                      const(mat, mul, x, y + 80), x + 100, y),
                 const(mat, add, x, y + 160), x + 200, y)
    pos3 = node(mat, unreal.MaterialExpressionAppendVector, x + 300, y)
    link(shifted, "", pos3, "A")
    link(const(mat, 0.17, x + 200, y + 240), "", pos3, "B")
    noise = node(mat, unreal.MaterialExpressionNoise, x + 400, y)
    for k, v in (("scale", 1.0), ("quality", 1), ("levels", 2), ("output_min", 0.0), ("output_max", 1.0),
                 ("turbulence", False)):
        noise.set_editor_property(k, v)
    link(pos3, "", noise, "")
    return noise


def ripple_normal(mat, wp, puddle_mask):
    """World-space normal with expanding rings in puddles. Each cell of a grid has one ring that grows from the cell
    center, fades and restarts with a random phase; about half of the cells are active."""
    xy = channels(mat, wp, "rg", -2400, 700)
    p = op(mat, unreal.MaterialExpressionMultiply, xy, const(mat, 1.0 / RIPPLE_CELL_CM, -2400, 800), -2200, 700)
    cell_id = fn(mat, unreal.MaterialExpressionFloor, p, -2000, 700)
    local = op(mat, unreal.MaterialExpressionSubtract, fn(mat, unreal.MaterialExpressionFrac, p, -2000, 850),
               const(mat, 0.5, -2000, 950), -1800, 850)
    rnd_phase = cell_noise(mat, cell_id, 0.37, 0.13, -2000, 1100)
    rnd_on = cell_noise(mat, cell_id, 0.71, 5.3, -2000, 1500)
    t = node(mat, unreal.MaterialExpressionTime, -1400, 1100)
    phase = fn(mat, unreal.MaterialExpressionFrac,
               op(mat, unreal.MaterialExpressionAdd,
                  op(mat, unreal.MaterialExpressionMultiply, t, const(mat, 0.8, -1400, 1200), -1300, 1100),
                  op(mat, unreal.MaterialExpressionMultiply, rnd_phase, const(mat, 4.0, -1400, 1300), -1300, 1250),
                  -1100, 1100), -900, 1100)
    dist = fn(mat, unreal.MaterialExpressionSquareRoot,
              op(mat, unreal.MaterialExpressionDotProduct, local, local, -1600, 850), -1400, 850)
    radius = op(mat, unreal.MaterialExpressionMultiply, phase, const(mat, 0.5, -900, 1250), -700, 1200)
    delta = op(mat, unreal.MaterialExpressionSubtract, dist, radius, -500, 1000)
    wave = fn(mat, unreal.MaterialExpressionSine,
              op(mat, unreal.MaterialExpressionMultiply, delta, const(mat, 26.0, -500, 1100), -300, 1000), -100, 1000)
    envelope = fn(mat, unreal.MaterialExpressionSaturate,
                  fn(mat, unreal.MaterialExpressionOneMinus,
                     op(mat, unreal.MaterialExpressionDivide, fn(mat, unreal.MaterialExpressionAbs, delta, -300, 1250),
                        const(mat, 0.18, -300, 1350), -100, 1250), 100, 1250), 300, 1250)
    fade_base = fn(mat, unreal.MaterialExpressionOneMinus, phase, -900, 1400)
    fade = op(mat, unreal.MaterialExpressionMultiply, fade_base, fade_base, -700, 1400)
    active = fn(mat, unreal.MaterialExpressionSaturate,
                op(mat, unreal.MaterialExpressionMultiply,
                   op(mat, unreal.MaterialExpressionSubtract, rnd_on, const(mat, 0.45, -1000, 1600), -800, 1600),
                   const(mat, 12.0, -800, 1700), -600, 1600), -400, 1600)
    amp = op(mat, unreal.MaterialExpressionMultiply,
             op(mat, unreal.MaterialExpressionMultiply,
                op(mat, unreal.MaterialExpressionMultiply,
                   op(mat, unreal.MaterialExpressionMultiply, wave, envelope, 500, 1000), fade, 700, 1000),
                active, 900, 1000),
             op(mat, unreal.MaterialExpressionMultiply, puddle_mask, const(mat, RIPPLE_STRENGTH, 900, 1150),
                1100, 1100), 1300, 1000)
    direction = op(mat, unreal.MaterialExpressionDivide, local,
                   op(mat, unreal.MaterialExpressionAdd, dist, const(mat, 0.001, -1400, 950), -1200, 950), -1000, 850)
    offset = op(mat, unreal.MaterialExpressionMultiply, direction, amp, 1500, 900)
    raw = node(mat, unreal.MaterialExpressionAppendVector, 1700, 900)
    link(offset, "", raw, "A")
    link(const(mat, 1.0, 1500, 1050), "", raw, "B")
    return fn(mat, unreal.MaterialExpressionNormalize, raw, 1900, 900)


def wet_material():
    path = "/Game/FalseBottom/Environments/M_WetStreet"
    if unreal.EditorAssetLibrary.does_asset_exist(path):
        unreal.EditorAssetLibrary.delete_asset(path)
    mat = unreal.AssetToolsHelpers.get_asset_tools().create_asset("M_WetStreet", "/Game/FalseBottom/Environments", unreal.Material,
                                                                  unreal.MaterialFactoryNew())
    lib = unreal.MaterialEditingLibrary
    pos = node(mat, unreal.MaterialExpressionWorldPosition, -1400, 0)
    scale = node(mat, unreal.MaterialExpressionConstant, -1400, 160)
    scale.set_editor_property("r", 1.0 / (PUDDLE_SIZE_M * 100.0))
    scaled = node(mat, unreal.MaterialExpressionMultiply, -1200, 0)
    link(pos, "", scaled, "A")
    link(scale, "", scaled, "B")
    noise = node(mat, unreal.MaterialExpressionNoise, -1000, 0)
    noise.set_editor_property("scale", 1.0)
    noise.set_editor_property("quality", 1)
    noise.set_editor_property("levels", 3)
    noise.set_editor_property("output_min", 0.0)
    noise.set_editor_property("output_max", 1.0)
    noise.set_editor_property("turbulence", False)
    link(scaled, "", noise, "")   # the first input pin of the noise node has an empty name
    thr = node(mat, unreal.MaterialExpressionConstant, -1000, 200)
    thr.set_editor_property("r", PUDDLE_THRESHOLD)
    over = node(mat, unreal.MaterialExpressionSubtract, -800, 0)
    link(noise, "", over, "A")
    link(thr, "", over, "B")
    gain = node(mat, unreal.MaterialExpressionConstant, -800, 200)
    gain.set_editor_property("r", 12.0)
    edged = node(mat, unreal.MaterialExpressionMultiply, -600, 0)
    link(over, "", edged, "A")
    link(gain, "", edged, "B")
    mask = node(mat, unreal.MaterialExpressionSaturate, -400, 0)
    link(edged, "", mask, "")

    dry_rough = node(mat, unreal.MaterialExpressionConstant, -400, 160)
    dry_rough.set_editor_property("r", 0.38)          # wet asphalt, not dry
    pud_rough = node(mat, unreal.MaterialExpressionConstant, -400, 240)
    pud_rough.set_editor_property("r", 0.04)
    rough = node(mat, unreal.MaterialExpressionLinearInterpolate, -200, 160)
    link(dry_rough, "", rough, "A")
    link(pud_rough, "", rough, "B")
    link(mask, "", rough, "Alpha")

    dry_col = node(mat, unreal.MaterialExpressionConstant3Vector, -400, 340)
    dry_col.set_editor_property("constant", unreal.LinearColor(0.16, 0.16, 0.17, 1.0))
    pud_col = node(mat, unreal.MaterialExpressionConstant3Vector, -400, 440)
    pud_col.set_editor_property("constant", unreal.LinearColor(0.04, 0.04, 0.045, 1.0))
    col = node(mat, unreal.MaterialExpressionLinearInterpolate, -200, 340)
    link(dry_col, "", col, "A")
    link(pud_col, "", col, "B")
    link(mask, "", col, "Alpha")

    mat.set_editor_property("tangent_space_normal", False)   # ring offsets are computed in world space
    lib.connect_material_property(ripple_normal(mat, pos, mask), "", unreal.MaterialProperty.MP_NORMAL)
    lib.connect_material_property(col, "", unreal.MaterialProperty.MP_BASE_COLOR)
    lib.connect_material_property(rough, "", unreal.MaterialProperty.MP_ROUGHNESS)
    lib.recompile_material(mat)
    unreal.EditorAssetLibrary.save_loaded_asset(mat)
    say("material expressions: %d" % lib.get_num_material_expressions(mat))
    return mat


def uu(x, y, z):
    return unreal.Vector(x * 100.0, -y * 100.0, z * 100.0)


def main():
    level_sub = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    actor_sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    level_sub.load_level("/Game/FalseBottom/Maps/L_ChinatownSlice")
    for a in actor_sub.get_all_level_actors():
        if a.get_actor_label().startswith("L_street_"):
            actor_sub.destroy_actor(a)

    mat = wet_material()
    floors = [p for p in unreal.EditorAssetLibrary.list_assets(MESH_DIR)
              if p.rsplit("/", 1)[1].startswith("SM_Greybox_Street_Floors")]
    for path in floors:
        mesh = unreal.EditorAssetLibrary.load_asset(path)
        for slot in range(len(mesh.static_materials)):
            mesh.set_material(slot, mat)
        unreal.EditorAssetLibrary.save_loaded_asset(mesh)
        say("assigned to %s" % mesh.get_name())
    if not floors:
        raise RuntimeError("no street floor meshes under " + MESH_DIR)

    for name, x, y, z, col, cd, radius in STREET_LIGHTS:
        actor = actor_sub.spawn_actor_from_class(unreal.PointLight, uu(x, y, z))
        actor.set_actor_label("L_" + name)
        comp = actor.get_component_by_class(unreal.PointLightComponent)
        comp.set_mobility(unreal.ComponentMobility.MOVABLE)
        comp.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
        comp.set_editor_property("intensity", float(cd))
        comp.set_editor_property("light_color", unreal.Color(r=col[0], g=col[1], b=col[2], a=255))
        comp.set_editor_property("attenuation_radius", radius * 100.0)
        comp.set_editor_property("source_radius", 8.0)
    level_sub.save_current_level()
    say("saved, street lights: %d" % len(STREET_LIGHTS))


try:
    main()
except Exception:
    say("FAILED\n" + traceback.format_exc())
finally:
    log.close()
    unreal.SystemLibrary.execute_console_command(None, "QUIT_EDITOR")
