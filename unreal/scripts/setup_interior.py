"""Readable greybox: light flat materials per surface role, interior point lights per room, and the MPFB test
character placed in a few spots for scale. Re-runnable: it removes its own actors (labels L_* and Char_*) first.
Coordinates are given in Blender meters (x, y, absolute z) and converted: Unreal X = x, Y = -y, Z = z, cm.
Run: UnrealEditor-Cmd FalseBottom.uproject -unattended -nullrhi -ExecutePythonScript=<this file>
"""
import os
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
FBX = os.path.abspath(os.path.join(HERE, "..", "..", "blockout", "fbx", "characters", "MPFB_Test_Man_game_engine.fbx"))
log = open(os.path.join(HERE, "setup_interior_result.txt"), "w")

LIGHT_SCALE = float(os.environ.get("LIGHT_SCALE", "0.5"))
COOL = (200, 225, 255)
WARM = (255, 200, 140)
AMBER = (255, 170, 90)

# name, x, y, z, color, candela, attenuation radius m
LIGHTS = [
    ("laundromat_a", 1.0, 9.5, 3.4, COOL, 150, 9), ("laundromat_b", 1.0, 14.5, 3.4, COOL, 150, 9),
    ("passage_back", 4.6, 18.15, 2.4, WARM, 60, 5),
    ("stair_mid", 8.5, 16.2, -0.3, WARM, 60, 5), ("stair_low", 9.0, 14.5, -1.2, WARM, 60, 5),
    ("vestibule", 12.0, 15.7, -0.55, (255, 150, 110), 100, 7),
    ("slot_a", 17.0, 13.7, -0.55, AMBER, 140, 9), ("slot_b", 21.0, 13.7, -0.55, AMBER, 140, 9),
    ("slot_c", 25.0, 13.7, -0.55, AMBER, 140, 9),
    ("main_a", 32.5, 11.5, -0.5, WARM, 160, 9), ("main_b", 37.5, 11.5, -0.5, WARM, 160, 9),
    ("main_c", 42.5, 11.5, -0.5, WARM, 160, 9), ("main_d", 32.5, 16.5, -0.5, WARM, 160, 9),
    ("main_e", 37.5, 16.5, -0.5, WARM, 160, 9), ("main_f", 42.5, 16.5, -0.5, WARM, 160, 9),
    ("wing_a", 36.0, 24.5, -0.7, WARM, 100, 8), ("wing_b", 42.0, 24.5, -0.7, WARM, 100, 8),
    ("office", 49.5, 13.7, -0.6, WARM, 120, 8), ("boss", 51.3, 24.4, -0.7, AMBER, 120, 9),
    ("guard", 12.0, 21.4, -0.7, COOL, 80, 6), ("boiler", 24.8, 23.4, -0.7, COOL, 80, 8),
    ("kitchen", 34.0, 32.3, -0.7, COOL, 90, 6), ("restrooms", 42.3, 31.5, -0.7, COOL, 90, 6),
]

# name, x, y, floor z, facing yaw in Unreal degrees (-90 faces Blender +Y, toward the buildings)
CHARACTERS = [
    ("street", 2.5, 5.0, 0.15, -90), ("laundromat", 3.5, 12.0, 0.15, -90),
    ("slot_hall", 20.0, 15.5, -3.0, 0), ("main_hall", 36.0, 14.0, -3.0, 180),
]

# mesh role -> (color, roughness)
ROLES = {"Walls": ((0.72, 0.72, 0.70), 0.85), "Floors": ((0.30, 0.30, 0.31), 0.6),
         "Ceilings": ((0.82, 0.82, 0.80), 0.9), "Stairs": ((0.45, 0.43, 0.40), 0.8),
         "Columns": ((0.72, 0.72, 0.70), 0.85), "Props": ((0.55, 0.50, 0.42), 0.8)}


def say(text):
    log.write(text + "\n")
    log.flush()
    unreal.log(text)


def flat_material(name, color, rough):
    path = "/Game/FalseBottom/Environments/" + name
    if unreal.EditorAssetLibrary.does_asset_exist(path):
        unreal.EditorAssetLibrary.delete_asset(path)
    mat = unreal.AssetToolsHelpers.get_asset_tools().create_asset(name, "/Game/FalseBottom/Environments", unreal.Material,
                                                                  unreal.MaterialFactoryNew())
    lib = unreal.MaterialEditingLibrary
    c = lib.create_material_expression(mat, unreal.MaterialExpressionConstant3Vector, -400, 0)
    c.set_editor_property("constant", unreal.LinearColor(color[0], color[1], color[2], 1.0))
    r = lib.create_material_expression(mat, unreal.MaterialExpressionConstant, -400, 200)
    r.set_editor_property("r", rough)
    lib.connect_material_property(c, "", unreal.MaterialProperty.MP_BASE_COLOR)
    lib.connect_material_property(r, "", unreal.MaterialProperty.MP_ROUGHNESS)
    lib.recompile_material(mat)
    unreal.EditorAssetLibrary.save_loaded_asset(mat)
    return mat


def assign_materials():
    mats = {role: flat_material("M_" + role, *spec) for role, spec in ROLES.items()}
    for path in unreal.EditorAssetLibrary.list_assets("/Game/FalseBottom/Environments/Meshes"):
        mesh = unreal.EditorAssetLibrary.load_asset(path)
        if not isinstance(mesh, unreal.StaticMesh):
            continue
        # SM_Greybox_<Zone>_<Role>[_X<cell>_Y<cell>]; props have no role part, the zone is Props
        role = next((part for part in mesh.get_name().split("_")[2:] if part in mats), None)
        # Meshes with their own material from a later step (wet street floor, neon signs, lanterns) are left alone
        if role is None or mesh.get_name().startswith("SM_Greybox_Street_Floors"):
            continue
        for slot in range(len(mesh.static_materials)):
            mesh.set_material(slot, mats[role])
        unreal.EditorAssetLibrary.save_loaded_asset(mesh)
        say("material %s -> %s" % (mesh.get_name(), role))
    return mats


def import_character():
    tools = unreal.AssetToolsHelpers.get_asset_tools()
    task = unreal.AssetImportTask()
    task.set_editor_property("filename", FBX)
    task.set_editor_property("destination_path", "/Game/FalseBottom/Characters/MPFB")
    task.set_editor_property("automated", True)
    task.set_editor_property("replace_existing", True)
    task.set_editor_property("save", True)
    options = unreal.FbxImportUI()
    options.set_editor_property("import_mesh", True)
    options.set_editor_property("import_as_skeletal", True)
    options.set_editor_property("import_materials", False)
    options.set_editor_property("import_textures", False)
    options.set_editor_property("import_animations", False)
    task.set_editor_property("options", options)
    tools.import_asset_tasks([task])
    for obj_path in task.get_editor_property("imported_object_paths"):
        obj = unreal.EditorAssetLibrary.load_asset(obj_path)
        if isinstance(obj, unreal.SkeletalMesh):
            return obj
    raise RuntimeError("no skeletal mesh imported: %s" % task.get_editor_property("imported_object_paths"))


def uu(x, y, z):
    return unreal.Vector(x * 100.0, -y * 100.0, z * 100.0)


def main():
    level_sub = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    actor_sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    level_sub.load_level("/Game/FalseBottom/Maps/L_ChinatownSlice")
    for a in actor_sub.get_all_level_actors():
        if a.get_actor_label().startswith(("L_", "Char_")):
            actor_sub.destroy_actor(a)

    assign_materials()
    skin = flat_material("M_Skin", (0.45, 0.33, 0.27), 0.7)

    for name, x, y, z, col, cd, radius in LIGHTS:
        actor = actor_sub.spawn_actor_from_class(unreal.PointLight, uu(x, y, z))
        actor.set_actor_label("L_" + name)
        comp = actor.get_component_by_class(unreal.PointLightComponent)
        comp.set_mobility(unreal.ComponentMobility.MOVABLE)
        comp.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
        comp.set_editor_property("intensity", float(cd) * LIGHT_SCALE)
        comp.set_editor_property("light_color", unreal.Color(r=col[0], g=col[1], b=col[2], a=255))
        comp.set_editor_property("attenuation_radius", radius * 100.0)
        comp.set_editor_property("source_radius", 8.0)
    say("lights: %d" % len(LIGHTS))

    mesh = import_character()
    for name, x, y, z, yaw in CHARACTERS:
        actor = actor_sub.spawn_actor_from_object(mesh, uu(x, y, z), unreal.Rotator(0, 0, yaw))
        actor.set_actor_label("Char_" + name)
        comp = actor.skeletal_mesh_component
        for slot in range(len(comp.get_materials())):
            comp.set_material(slot, skin)
        origin, ext = actor.get_actor_bounds(False)
        say("character %s height %.2f m, bottom z %.2f m" % (name, ext.z * 2 / 100, (origin.z - ext.z) / 100))
    level_sub.save_current_level()
    say("saved")


try:
    main()
except Exception:
    say("FAILED\n" + traceback.format_exc())
finally:
    log.close()
    unreal.SystemLibrary.execute_console_command(None, "QUIT_EDITOR")
