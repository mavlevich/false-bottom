"""Export the blockout zones as one FBX per zone, ready to import into Unreal.
Each zone is joined into one mesh whose origin is the world origin, so importing all files
at (0,0,0) in Unreal reproduces the layout. Unreal units are centimeters, Blender meters:
the exporter writes FBX unit scale so 1 m arrives as 100 uu.
Run: Blender --background --python export_fbx.py
"""
import os
import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "fbx")
os.makedirs(OUT, exist_ok=True)

bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, "blockout.blend"))
scene = bpy.context.scene
scene.cursor.location = (0, 0, 0)

ZONES = {"street": "SM_Greybox_Street", "laundromat": "SM_Greybox_Laundromat",
         "passage": "SM_Greybox_Passage", "basement": "SM_Greybox_Basement",
         "props": "SM_Greybox_Props"}

SIGN_GROUPS = {"pawn_shop": "SignsAmber", "apartments_entrance": "SignsAmber", "noodle_house": "SignsRed",
               "grocery": "SignsRed", "herbal_shop": "SignsGreen", "laundromat": "SignsBlue"}


def group_of(obj_name):
    """Split a zone by role so Lumen gets reasonably sized meshes, not one merged interior. Lanterns and the lit
    blade signs get their own meshes so they can carry emissive materials (closed shops stay plain walls)."""
    n = obj_name.lower()
    if n.startswith("lantern_") and "cable" not in n:
        return "Lanterns"
    if n.startswith("blade_sign_") and n[len("blade_sign_"):] in SIGN_GROUPS:
        return SIGN_GROUPS[n[len("blade_sign_"):]]
    if "ceiling" in n:
        return "Ceilings"
    if "floor" in n or "landing" in n or "road" in n or "sidewalk" in n or "lobby_floor" in n:
        return "Floors"
    if "step" in n:
        return "Stairs"
    if "column" in n:
        return "Columns"
    return "Walls"


# Sign centers (Blender meters) so Unreal can put a glow light in front of each lit sign
import json
from mathutils import Vector
centers = {}
for o in bpy.data.collections["street"].objects:
    n = o.name.lower()
    if n.startswith("blade_sign_") and n[len("blade_sign_"):] in SIGN_GROUPS:
        c = sum((o.matrix_world @ Vector(v) for v in o.bound_box), Vector()) / 8
        centers[n[len("blade_sign_"):]] = {"group": SIGN_GROUPS[n[len("blade_sign_"):]], "center": [round(c.x, 3), round(c.y, 3), round(c.z, 3)]}
json.dump(centers, open(os.path.join(OUT, "sign_centers.json"), "w"), indent=2)

for zone, name in ZONES.items():
    # The grey steam_puff cylinders are only placeholders for the steam effect, which is built in Unreal now
    objs = [o for o in bpy.data.collections[zone].objects if o.type == "MESH" and not o.name.startswith("steam_puff")]
    groups = {}
    for o in objs:
        groups.setdefault("Props" if zone == "props" else group_of(o.name), []).append(o)
    for group, members in groups.items():
        bpy.ops.object.select_all(action="DESELECT")
        for o in members:
            o.select_set(True)
        bpy.context.view_layer.objects.active = members[0]
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
        if len(members) > 1:
            bpy.ops.object.join()
        joined = bpy.context.active_object
        mesh_name = name if zone == "props" else "%s_%s" % (name, group)
        joined.name = mesh_name
        joined.data.name = mesh_name
        bpy.ops.object.origin_set(type="ORIGIN_CURSOR")
        bpy.ops.export_scene.fbx(
            filepath=os.path.join(OUT, mesh_name + ".fbx"),
            use_selection=True,
            object_types={"MESH"},
            apply_scale_options="FBX_SCALE_UNITS",
            global_scale=1.0,
            axis_forward="-Y",
            axis_up="Z",
            mesh_smooth_type="FACE",
            add_leaf_bones=False,
        )
        print("exported", mesh_name, len(joined.data.polygons), "faces")
