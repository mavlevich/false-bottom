"""Step 5 of the build ladder: neon and lanterns. Re-imports the street walls (without lanterns and lit signs),
imports lanterns and four sign groups as their own meshes, gives them emissive materials (signs flicker with rare
dips, lanterns breathe slowly) and adds a shadowless colored glow light in front of every lit sign and along each
lantern string so the wet street has something to reflect. Re-runnable.
Run: UnrealEditor-Cmd FalseBottom.uproject -unattended -nullrhi -ExecutePythonScript=<this file>
"""
import json
import os
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
FBX_DIR = os.path.abspath(os.path.join(HERE, "..", "..", "blockout", "fbx"))
MESH_DIR = "/Game/FalseBottom/Environments/Meshes"
log = open(os.path.join(HERE, "setup_neon_result.txt"), "w")

# group -> (emissive linear color, strength, glow light color, glow candela)
GROUPS = {
    "SignsAmber": ((1.0, 0.55, 0.12), 5.0, (255, 190, 80), 150),
    "SignsRed": ((1.0, 0.04, 0.03), 5.0, (255, 40, 30), 150),
    "SignsGreen": ((0.05, 1.0, 0.35), 5.0, (40, 255, 120), 150),
    "SignsBlue": ((0.45, 0.65, 1.0), 4.0, (140, 190, 255), 120),
    "Lanterns": ((1.0, 0.12, 0.04), 2.5, (255, 60, 25), 100),
}
LANTERN_STRINGS_X = (-15, -1, 10, 25)   # from make_blockout.py: x of each string, mid-span at y = -2.8, z about 5.8


def say(text):
    log.write(text + "\n")
    log.flush()
    unreal.log(text)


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


def emissive_material(name, color, strength, flicker):
    path = "/Game/FalseBottom/Environments/" + name
    if unreal.EditorAssetLibrary.does_asset_exist(path):
        unreal.EditorAssetLibrary.delete_asset(path)
    mat = unreal.AssetToolsHelpers.get_asset_tools().create_asset(name, "/Game/FalseBottom/Environments", unreal.Material,
                                                                  unreal.MaterialFactoryNew())
    lib = unreal.MaterialEditingLibrary
    t = node(mat, unreal.MaterialExpressionTime, -1400, 0)
    col = node(mat, unreal.MaterialExpressionConstant3Vector, -600, -200)
    col.set_editor_property("constant", unreal.LinearColor(color[0] * strength, color[1] * strength, color[2] * strength, 1))
    if flicker:
        # mostly 1.0 with short dips: product of two fast sines, thresholded
        s1 = node(mat, unreal.MaterialExpressionSine, -1000, 0)
        link(binop(mat, unreal.MaterialExpressionMultiply, t, const(mat, 23.0, -1400, 100), -1200, 0), s1, "")
        s2 = node(mat, unreal.MaterialExpressionSine, -1000, 200)
        link(binop(mat, unreal.MaterialExpressionMultiply, t, const(mat, 5.3, -1400, 200), -1200, 200), s2, "")
        prod = binop(mat, unreal.MaterialExpressionMultiply, s1, s2, -800, 100)
        over = binop(mat, unreal.MaterialExpressionSubtract, prod, const(mat, 0.8, -800, 300), -600, 100)
        scaled = binop(mat, unreal.MaterialExpressionMultiply, over, const(mat, 10.0, -600, 300), -400, 100)
        sat = node(mat, unreal.MaterialExpressionSaturate, -200, 100)
        link(scaled, sat, "")
        dip = binop(mat, unreal.MaterialExpressionMultiply, sat, const(mat, 0.6, -200, 300), 0, 100)
        factor = node(mat, unreal.MaterialExpressionOneMinus, 200, 100)
        link(dip, factor, "")
    else:
        s1 = node(mat, unreal.MaterialExpressionSine, -1000, 0)
        link(binop(mat, unreal.MaterialExpressionMultiply, t, const(mat, 1.7, -1400, 100), -1200, 0), s1, "")
        wobble = binop(mat, unreal.MaterialExpressionMultiply, s1, const(mat, 0.15, -1000, 200), -800, 0)
        factor = binop(mat, unreal.MaterialExpressionAdd, wobble, const(mat, 0.85, -800, 200), -600, 0)
    emissive = binop(mat, unreal.MaterialExpressionMultiply, col, factor, 400, 0)
    lib.connect_material_property(emissive, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    base = node(mat, unreal.MaterialExpressionConstant3Vector, 400, 200)
    base.set_editor_property("constant", unreal.LinearColor(0.02, 0.02, 0.02, 1))
    lib.connect_material_property(base, "", unreal.MaterialProperty.MP_BASE_COLOR)
    lib.recompile_material(mat)
    unreal.EditorAssetLibrary.save_loaded_asset(mat)
    return mat


def import_street_meshes():
    files = ["SM_Greybox_Street_Walls.fbx", "SM_Greybox_Street_Lanterns.fbx"] + [
        "SM_Greybox_Street_%s.fbx" % g for g in GROUPS if g.startswith("Signs")]
    tasks = []
    for f in files:
        task = unreal.AssetImportTask()
        task.set_editor_property("filename", os.path.join(FBX_DIR, f))
        task.set_editor_property("destination_path", MESH_DIR)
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
        tasks.append(task)
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks(tasks)
    return files


def uu(x, y, z):
    return unreal.Vector(x * 100.0, -y * 100.0, z * 100.0)


def add_glow(label, pos, color, candela, radius_m):
    actor = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).spawn_actor_from_class(unreal.PointLight, pos)
    actor.set_actor_label(label)
    comp = actor.get_component_by_class(unreal.PointLightComponent)
    comp.set_mobility(unreal.ComponentMobility.MOVABLE)
    comp.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
    comp.set_editor_property("intensity", float(candela))
    comp.set_editor_property("light_color", unreal.Color(r=color[0], g=color[1], b=color[2], a=255))
    comp.set_editor_property("attenuation_radius", radius_m * 100.0)
    comp.set_editor_property("source_radius", 8.0)
    comp.set_editor_property("cast_shadows", False)


def main():
    level_sub = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    actor_sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    level_sub.load_level("/Game/FalseBottom/Maps/L_ChinatownSlice")
    import_street_meshes()
    walls_mat = unreal.EditorAssetLibrary.load_asset("/Game/FalseBottom/Environments/M_Walls")

    existing = {a.get_actor_label(): a for a in actor_sub.get_all_level_actors()}
    for a in existing.values():
        if a.get_actor_label().startswith("L_neon_") or a.get_actor_label().startswith("L_lantern_"):
            actor_sub.destroy_actor(a)

    walls = unreal.EditorAssetLibrary.load_asset(MESH_DIR + "/SM_Greybox_Street_Walls")
    for slot in range(len(walls.static_materials)):
        walls.set_material(slot, walls_mat)
    walls.get_editor_property("body_setup").set_editor_property(
        "collision_trace_flag", unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
    unreal.EditorAssetLibrary.save_loaded_asset(walls)

    for group, (color, strength, light_col, cd) in GROUPS.items():
        mat = emissive_material("M_Neon_" + group, color, strength, flicker=group.startswith("Signs"))
        mesh = unreal.EditorAssetLibrary.load_asset("%s/SM_Greybox_Street_%s" % (MESH_DIR, group))
        for slot in range(len(mesh.static_materials)):
            mesh.set_material(slot, mat)
        body = mesh.get_editor_property("body_setup")
        if body is not None:
            body.set_editor_property("collision_trace_flag", unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
        unreal.EditorAssetLibrary.save_loaded_asset(mesh)
        label = mesh.get_name()
        if label not in existing:
            actor_sub.spawn_actor_from_object(mesh, unreal.Vector(0, 0, 0)).set_actor_label(label)
        say("group %s ready" % group)

    centers = json.load(open(os.path.join(FBX_DIR, "sign_centers.json")))
    for name, info in centers.items():
        cx, cy, cz = info["center"]
        color, cd = GROUPS[info["group"]][2], GROUPS[info["group"]][3]
        # a little toward the street (smaller Blender y) so the light sits in front of the sign
        add_glow("L_neon_" + name, uu(cx, cy - 1.2, cz), color, cd, 8)
    for x in LANTERN_STRINGS_X:
        add_glow("L_lantern_%d" % x, uu(x, -2.8, 5.6), GROUPS["Lanterns"][2], GROUPS["Lanterns"][3], 10)
    level_sub.save_current_level()
    say("saved: %d sign glows, %d lantern glows" % (len(centers), len(LANTERN_STRINGS_X)))


try:
    main()
except Exception:
    say("FAILED\n" + traceback.format_exc())
finally:
    log.close()
    unreal.SystemLibrary.execute_console_command(None, "QUIT_EDITOR")
