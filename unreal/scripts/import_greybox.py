"""Import the greybox FBX meshes into /Game/FalseBottom/Environments, build a simple level and report bounds in meters.
Run: UnrealEditor-Cmd FalseBottom.uproject -unattended -nullrhi -ExecutePythonScript=<this file>
Results go to scripts/import_greybox_result.txt next to this file.
"""
import glob
import os
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
FBX_DIR = os.path.join(HERE, "..", "..", "blockout", "fbx")
RESULT = os.path.join(HERE, "import_greybox_result.txt")
MESH_DIR = "/Game/FalseBottom/Environments/Meshes"
LEVEL = "/Game/FalseBottom/Maps/L_ChinatownSlice"

log = open(RESULT, "w")


def say(text):
    log.write(text + "\n")
    log.flush()
    unreal.log(text)


def make_material():
    path = "/Game/FalseBottom/Environments/M_Greybox"
    if unreal.EditorAssetLibrary.does_asset_exist(path):
        return unreal.EditorAssetLibrary.load_asset(path)
    tools = unreal.AssetToolsHelpers.get_asset_tools()
    mat = tools.create_asset("M_Greybox", "/Game/FalseBottom/Environments", unreal.Material, unreal.MaterialFactoryNew())
    lib = unreal.MaterialEditingLibrary
    color = lib.create_material_expression(mat, unreal.MaterialExpressionConstant3Vector, -400, 0)
    color.set_editor_property("constant", unreal.LinearColor(0.45, 0.45, 0.45, 1.0))
    rough = lib.create_material_expression(mat, unreal.MaterialExpressionConstant, -400, 200)
    rough.set_editor_property("r", 0.85)
    lib.connect_material_property(color, "", unreal.MaterialProperty.MP_BASE_COLOR)
    lib.connect_material_property(rough, "", unreal.MaterialProperty.MP_ROUGHNESS)
    lib.recompile_material(mat)
    unreal.EditorAssetLibrary.save_loaded_asset(mat)
    return mat


def import_meshes():
    tasks = []
    for path in sorted(glob.glob(os.path.join(FBX_DIR, "SM_Greybox_*.fbx"))):
        task = unreal.AssetImportTask()
        task.set_editor_property("filename", os.path.abspath(path))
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
    return [t.get_editor_property("imported_object_paths") for t in tasks]


def main():
    say("engine %s" % unreal.SystemLibrary.get_engine_version())
    material = make_material()
    imported = import_meshes()
    say("imported %d files" % len(imported))

    level_sub = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    actor_sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    level_sub.new_level(LEVEL)

    for paths in imported:
        for obj_path in paths:
            mesh = unreal.EditorAssetLibrary.load_asset(obj_path)
            if not isinstance(mesh, unreal.StaticMesh):
                continue
            body = mesh.get_editor_property("body_setup")
            if body is not None:
                body.set_editor_property("collision_trace_flag", unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
            for slot in range(len(mesh.static_materials)):
                mesh.set_material(slot, material)
            unreal.EditorAssetLibrary.save_loaded_asset(mesh)
            actor = actor_sub.spawn_actor_from_object(mesh, unreal.Vector(0, 0, 0))
            actor.set_actor_label(mesh.get_name())
            origin, extent = actor.get_actor_bounds(False)
            lo = (origin.x - extent.x, origin.y - extent.y, origin.z - extent.z)
            hi = (origin.x + extent.x, origin.y + extent.y, origin.z + extent.z)
            say("BOUNDS_M %s min=(%.2f, %.2f, %.2f) max=(%.2f, %.2f, %.2f)" % (
                mesh.get_name(), lo[0] / 100, lo[1] / 100, lo[2] / 100, hi[0] / 100, hi[1] / 100, hi[2] / 100))

    level_sub.save_current_level()
    say("level saved: %s" % LEVEL)


try:
    main()
except Exception:
    say("FAILED\n" + traceback.format_exc())
finally:
    log.close()
    unreal.SystemLibrary.execute_console_command(None, "QUIT_EDITOR")
