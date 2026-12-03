"""Step 6 of the build ladder, part 1: steam at the two street vents. Re-imports the props mesh without the grey
placeholder cylinders, then puts an engine cylinder with a translucent material over each vent. The material is
custom because the engine Local Fog Volume did not render in this project (volumes reached the tile debug view, but
no fog appeared at any extinction, radius or start distance). Noise scrolls upward, opacity fades with height and at
the silhouette. No collision, no shadow. Re-runnable.
Vents in Blender meters: (6.5, 0.3) and (-13.0, -0.5), from make_blockout.py.
Run: UnrealEditor-Cmd FalseBottom.uproject -unattended -nullrhi -ExecutePythonScript=<this file>
"""
import os
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
FBX = os.path.abspath(os.path.join(HERE, "..", "..", "blockout", "fbx", "SM_Greybox_Props.fbx"))
log = open(os.path.join(HERE, "setup_steam_result.txt"), "w")

VENTS = [("steam_a", 6.5, 0.3), ("steam_b", -13.0, -0.5)]
DIAMETER_CM = float(os.environ.get("STEAM_DIAMETER_CM", "90"))
HEIGHT_CM = float(os.environ.get("STEAM_HEIGHT_CM", "220"))
OPACITY = float(os.environ.get("STEAM_OPACITY", "0.7"))
BRIGHTNESS = float(os.environ.get("STEAM_BRIGHTNESS", "0.25"))
FEATURE_M = float(os.environ.get("STEAM_FEATURE_M", "0.8"))   # noise feature size
RISE_SPEED = float(os.environ.get("STEAM_RISE", "0.25"))       # noise units per second


def say(text):
    log.write(text + "\n")
    log.flush()
    unreal.log(text)


def setp(obj, name, value):
    try:
        obj.set_editor_property(name, value)
    except Exception as exc:
        say("could not set %s: %s" % (name, exc))


def link(src, dst, pin="A"):
    if not unreal.MaterialEditingLibrary.connect_material_expressions(src, "", dst, pin):
        raise RuntimeError("could not connect %s -> %s pin %r" % (src.get_name(), dst.get_name(), pin))


def node(mat, cls, x, y):
    return unreal.MaterialEditingLibrary.create_material_expression(mat, cls, x, y)


def const(mat, value, x, y):
    n = node(mat, unreal.MaterialExpressionConstant, x, y)
    n.set_editor_property("r", value)
    return n


def binop(mat, cls, a, b, x, y):
    n = node(mat, cls, x, y)
    link(a, n, "A")
    link(b, n, "B")
    return n


def unary(mat, cls, a, x, y):
    n = node(mat, cls, x, y)
    link(a, n, "")
    return n


def channel(mat, src, name, x, y):
    m = node(mat, unreal.MaterialExpressionComponentMask, x, y)
    for c in "rgba":
        m.set_editor_property(c, c == name)
    link(src, m, "")
    return m


def steam_material():
    path = "/Game/FalseBottom/Environments/M_Steam"
    if unreal.EditorAssetLibrary.does_asset_exist(path):
        unreal.EditorAssetLibrary.delete_asset(path)
    mat = unreal.AssetToolsHelpers.get_asset_tools().create_asset("M_Steam", "/Game/FalseBottom/Environments", unreal.Material,
                                                                  unreal.MaterialFactoryNew())
    lib = unreal.MaterialEditingLibrary
    mat.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
    mat.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
    mat.set_editor_property("two_sided", True)

    # noise sampled in world space, drifting down in the sample space so the shapes appear to rise
    wp = node(mat, unreal.MaterialExpressionWorldPosition, -1800, 0)
    scaled = binop(mat, unreal.MaterialExpressionMultiply, wp, const(mat, 1.0 / (FEATURE_M * 100.0), -1800, 150),
                   -1600, 0)
    t = node(mat, unreal.MaterialExpressionTime, -1800, 300)
    drift = binop(mat, unreal.MaterialExpressionMultiply, t, const(mat, -RISE_SPEED, -1800, 450), -1600, 300)
    drift_vec = node(mat, unreal.MaterialExpressionAppendVector, -1400, 300)
    zero = const(mat, 0.0, -1600, 450)
    xy = node(mat, unreal.MaterialExpressionAppendVector, -1500, 400)
    link(zero, xy, "A")
    link(zero, xy, "B")
    link(xy, drift_vec, "A")
    link(drift, drift_vec, "B")
    pos = binop(mat, unreal.MaterialExpressionAdd, scaled, drift_vec, -1200, 100)
    noise = node(mat, unreal.MaterialExpressionNoise, -1000, 100)
    for k, v in (("scale", 1.0), ("quality", 1), ("levels", 3), ("output_min", 0.0), ("output_max", 1.0),
                 ("turbulence", False)):
        noise.set_editor_property(k, v)
    link(pos, noise, "")   # the first input pin of the noise node has an empty name
    # sharpen: values below 0.35 become empty gaps
    shaped = unary(mat, unreal.MaterialExpressionSaturate,
                   binop(mat, unreal.MaterialExpressionMultiply,
                         binop(mat, unreal.MaterialExpressionSubtract, noise, const(mat, 0.35, -800, 250), -800, 100),
                         const(mat, 3.0, -800, 350), -600, 100), -400, 100)

    # height fade: 0 at the base is soft, 0 again at the top
    obj = node(mat, unreal.MaterialExpressionObjectPositionWS, -1800, -400)
    obj_z = channel(mat, obj, "b", -1600, -400)
    wp_z = channel(mat, wp, "b", -1600, -250)
    base_z = binop(mat, unreal.MaterialExpressionSubtract, obj_z, const(mat, HEIGHT_CM * 0.5, -1400, -350), -1200, -400)
    h = unary(mat, unreal.MaterialExpressionSaturate,
              binop(mat, unreal.MaterialExpressionDivide,
                    binop(mat, unreal.MaterialExpressionSubtract, wp_z, base_z, -1000, -300),
                    const(mat, HEIGHT_CM, -1000, -150), -800, -300), -600, -300)
    top = unary(mat, unreal.MaterialExpressionOneMinus, h, -400, -300)
    foot = unary(mat, unreal.MaterialExpressionSaturate,
                 binop(mat, unreal.MaterialExpressionMultiply, h, const(mat, 6.0, -600, -150), -400, -150), -200, -150)
    height_fade = binop(mat, unreal.MaterialExpressionMultiply, top, foot, 0, -250)

    # silhouette fade: facing parts of the cylinder opaque, grazing parts transparent
    fres = node(mat, unreal.MaterialExpressionFresnel, -600, 300)
    setp(fres, "exponent", float(os.environ.get("STEAM_EDGE", "0.5")))
    edge = unary(mat, unreal.MaterialExpressionOneMinus, fres, -400, 300)

    alpha = binop(mat, unreal.MaterialExpressionMultiply,
                  binop(mat, unreal.MaterialExpressionMultiply, shaped, height_fade, 200, 0), edge, 400, 0)
    opacity = binop(mat, unreal.MaterialExpressionMultiply, alpha, const(mat, OPACITY, 400, 150), 600, 0)
    color = node(mat, unreal.MaterialExpressionConstant3Vector, 600, -200)
    color.set_editor_property("constant", unreal.LinearColor(BRIGHTNESS * 0.9, BRIGHTNESS * 0.95, BRIGHTNESS, 1))
    lib.connect_material_property(color, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    lib.connect_material_property(opacity, "", unreal.MaterialProperty.MP_OPACITY)
    lib.recompile_material(mat)
    unreal.EditorAssetLibrary.save_loaded_asset(mat)
    return mat


def reimport_props():
    task = unreal.AssetImportTask()
    task.set_editor_property("filename", FBX)
    task.set_editor_property("destination_path", "/Game/FalseBottom/Environments/Meshes")
    task.set_editor_property("automated", True)
    task.set_editor_property("replace_existing", True)
    task.set_editor_property("save", True)
    options = unreal.FbxImportUI()
    options.set_editor_property("import_mesh", True)
    options.set_editor_property("import_materials", False)
    options.set_editor_property("import_textures", False)
    options.set_editor_property("import_as_skeletal", False)
    data = options.static_mesh_import_data
    data.set_editor_property("combine_meshes", True)
    data.set_editor_property("generate_lightmap_u_vs", False)
    data.set_editor_property("auto_generate_collision", False)
    data.set_editor_property("build_nanite", False)
    task.set_editor_property("options", options)
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    mesh = unreal.EditorAssetLibrary.load_asset("/Game/FalseBottom/Environments/Meshes/SM_Greybox_Props")
    mat = unreal.EditorAssetLibrary.load_asset("/Game/FalseBottom/Environments/M_Props")
    for slot in range(len(mesh.static_materials)):
        mesh.set_material(slot, mat)
    mesh.get_editor_property("body_setup").set_editor_property(
        "collision_trace_flag", unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
    unreal.EditorAssetLibrary.save_loaded_asset(mesh)


def main():
    level_sub = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    actor_sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    level_sub.load_level("/Game/FalseBottom/Maps/L_ChinatownSlice")
    reimport_props()
    mat = steam_material()
    cylinder = unreal.EditorAssetLibrary.load_asset("/Engine/BasicShapes/Cylinder")
    for a in actor_sub.get_all_level_actors():
        if a.get_actor_label().startswith("Steam_"):
            actor_sub.destroy_actor(a)
    for name, x, y in VENTS:
        # the engine cylinder is 100 cm wide and 100 cm tall around its center; the bottom sits on the vent
        pos = unreal.Vector(x * 100.0, -y * 100.0, HEIGHT_CM * 0.5)
        actor = actor_sub.spawn_actor_from_class(unreal.StaticMeshActor, pos)
        actor.set_actor_label("Steam_" + name)
        actor.set_actor_scale3d(unreal.Vector(DIAMETER_CM / 100.0, DIAMETER_CM / 100.0, HEIGHT_CM / 100.0))
        comp = actor.static_mesh_component
        comp.set_mobility(unreal.ComponentMobility.MOVABLE)
        comp.set_static_mesh(cylinder)
        comp.set_material(0, mat)
        comp.set_cast_shadow(False)
        comp.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
    level_sub.save_current_level()
    say("steam saved: %d vents, diameter %.0f cm, height %.0f cm, opacity %.2f, brightness %.2f" % (
        len(VENTS), DIAMETER_CM, HEIGHT_CM, OPACITY, BRIGHTNESS))


try:
    main()
except Exception:
    say("FAILED\n" + traceback.format_exc())
finally:
    log.close()
    unreal.SystemLibrary.execute_console_command(None, "QUIT_EDITOR")
