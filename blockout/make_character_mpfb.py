"""Test: a base MPFB human with the game_engine rig, exported to FBX, plus a preview render.
No clothes: the system asset pack is not installed. Run: Blender --background --python make_character_mpfb.py
"""
import math
import os
import bpy
from bl_ext.blender_org.mpfb.services.humanservice import HumanService
from bl_ext.blender_org.mpfb.services.targetservice import TargetService

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "fbx", "characters")
os.makedirs(OUT, exist_ok=True)

for ob in list(bpy.data.objects):
    bpy.data.objects.remove(ob)

info = TargetService.get_default_macro_info_dict()
print("macro keys:", sorted(info.keys()))
info["gender"] = 1.0
info["age"] = 0.6
info["muscle"] = 0.5
info["weight"] = 0.5
info["height"] = 0.55
info["proportions"] = 0.5

basemesh = HumanService.create_human(scale=0.1, macro_detail_dict=info, mask_helpers=True,
                                     detailed_helpers=False, extra_vertex_groups=False)
basemesh.name = "MPFB_Test_Man"
# Bake shape keys and remove the helper geometry (tongue, joint helpers) with MPFB's own export service
from bl_ext.blender_org.mpfb.services.exportservice import ExportService
basemesh = ExportService.create_character_copy(basemesh)
ExportService.bake_modifiers_remove_helpers(basemesh, bake_masks=True, bake_subdiv=False, remove_helpers=True)
basemesh.name = "MPFB_Test_Man"
rig = HumanService.add_builtin_rig(basemesh, "game_engine")
print("rig:", rig.name if rig else None, "bones:", len(rig.data.bones) if rig else None)
print("mesh dims (m):", tuple(round(v, 3) for v in basemesh.dimensions), "tris:",
      sum(len(p.vertices) - 2 for p in basemesh.data.polygons))

bpy.ops.object.select_all(action="DESELECT")
basemesh.select_set(True)
rig.select_set(True)
bpy.context.view_layer.objects.active = rig
bpy.ops.export_scene.fbx(
    filepath=os.path.join(OUT, "MPFB_Test_Man_game_engine.fbx"), use_selection=True,
    object_types={"MESH", "ARMATURE"}, apply_scale_options="FBX_SCALE_UNITS", global_scale=1.0,
    axis_forward="-Y", axis_up="Z", add_leaf_bones=False, bake_anim=False)

scene = bpy.context.scene
cam = bpy.data.cameras.new("cam")
cam.lens = 50
cam_ob = bpy.data.objects.new("cam", cam)
scene.collection.objects.link(cam_ob)
cam_ob.location = (0, -5.2, 1.0)
cam_ob.rotation_euler = (math.radians(90), 0, 0)
scene.camera = cam_ob
scene.render.engine = "BLENDER_WORKBENCH"
scene.render.resolution_x, scene.render.resolution_y = 600, 800
scene.display.shading.light = "STUDIO"
scene.display.shading.color_type = "SINGLE"
scene.display.shading.single_color = (0.75, 0.7, 0.65)
scene.world = bpy.data.worlds.new("w")
scene.world.color = (0.05, 0.05, 0.06)
scene.render.filepath = os.path.join(HERE, "character_mpfb_preview.png")
bpy.ops.render.render(write_still=True)
