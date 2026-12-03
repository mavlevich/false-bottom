"""Export the blockout as FBX files, ready to import into Unreal.
Each zone is split by role (walls, floors, ceilings, ...) and each role into square cells of CELL meters in the
XY plane. Every FBX is the geometry of one cell joined into one mesh whose origin is the world origin, so importing
all files at (0,0,0) in Unreal reproduces the layout. Unreal units are centimeters, Blender meters: the exporter
writes FBX unit scale so 1 m arrives as 100 uu.
Why cells: software Lumen traces mesh distance fields, and Epic's Lumen documentation asks for modular geometry
(walls, floors and ceilings as separate meshes) because a large single mesh gets a coarse distance field and
self-occludes. One mesh per role and zone was up to 76 m wide. A box wider than a cell (the road, the basement
floor, building blocks) is first cut into equal parts of at most CELL, so no source object is wider than a cell.
Parts and small objects are then joined by the cell of their bounding box center, which keeps a joined mesh within
2 * CELL (parts are cut in equal shares, not on cell borders, so a cut never leaves a thin sliver).
Run: Blender --background --python export_fbx.py
"""
import glob
import itertools
import json
import math
import os
import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "fbx")
os.makedirs(OUT, exist_ok=True)

CELL = 10.0                   # meters
GRID_ORIGIN = (-30.0, -30.0)  # below every object, so cell indices are positive and do not shift when objects move

bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, "blockout.blend"))
scene = bpy.context.scene
scene.cursor.location = (0, 0, 0)
# Stale files from an earlier grouping would be imported by Unreal along with the new ones. Cleared only after the
# .blend opened, so a missing or broken source does not destroy the previous export.
for old in glob.glob(os.path.join(OUT, "SM_Greybox_*.fbx")):
    os.remove(old)

ZONES = {"street": "SM_Greybox_Street", "laundromat": "SM_Greybox_Laundromat",
         "passage": "SM_Greybox_Passage", "basement": "SM_Greybox_Basement",
         "props": "SM_Greybox_Props"}

SIGN_GROUPS = {"pawn_shop": "SignsAmber", "apartments_entrance": "SignsAmber", "noodle_house": "SignsRed",
               "grocery": "SignsRed", "herbal_shop": "SignsGreen", "laundromat": "SignsBlue"}


def group_of(obj_name):
    """Role of an object. Lanterns and the lit blade signs get their own meshes so they can carry emissive
    materials (closed shops stay plain walls)."""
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


def bbox_center(obj):
    """Center of the world-space bounding box, read from the vertices: obj.bound_box is stale on a mesh whose
    vertices were moved in a background run."""
    pts = [obj.matrix_world @ v.co for v in obj.data.vertices]
    lo = Vector(min(p[i] for p in pts) for i in range(3))
    hi = Vector(max(p[i] for p in pts) for i in range(3))
    return (lo + hi) / 2


def cell_of(obj):
    """Grid cell of the object's bounding box center, in Blender meters."""
    c = bbox_center(obj)
    return (int((c.x - GRID_ORIGIN[0]) // CELL), int((c.y - GRID_ORIGIN[1]) // CELL))


def split_wide(obj):
    """Cut a wide axis-aligned box into equal parts of at most CELL along X and Y. Returns the objects that replace
    it (the object itself when it is narrow enough). The blockout is built from boxes only, so a box is assumed and
    checked: parts are made by moving the box faces, which stays exact and never leaves a sliver."""
    if max(obj.dimensions.x, obj.dimensions.y) <= CELL:
        return [obj]
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    if len(obj.data.vertices) != 8 or len(obj.data.polygons) != 6:
        raise RuntimeError("%s is wider than %g m and is not a box, cut it in the blockout" % (obj.name, CELL))
    base = obj.name
    counter = itertools.count()
    parts = [obj]
    for axis in (0, 1):
        lo = min(v.co[axis] for part in parts for v in part.data.vertices)
        hi = max(v.co[axis] for part in parts for v in part.data.vertices)
        n = math.ceil((hi - lo) / CELL - 1e-6)
        if n <= 1:
            continue
        step = (hi - lo) / n
        cut = []
        for part in parts:
            for i in range(n):
                piece = part.copy()
                piece.data = part.data.copy()
                for c in part.users_collection:
                    c.objects.link(piece)
                for v in piece.data.vertices:
                    v.co[axis] = lo + step * (i + (1 if v.co[axis] > (lo + hi) / 2 else 0))
                piece.data.update()
                piece.name = "%s_cut%d" % (base, next(counter))
                cut.append(piece)
        for part in parts:
            bpy.data.objects.remove(part, do_unlink=True)
        parts = cut
    return parts


# Sign centers (Blender meters) so Unreal can put a glow light in front of each lit sign
centers = {}
for o in bpy.data.collections["street"].objects:
    n = o.name.lower()
    if n.startswith("blade_sign_") and n[len("blade_sign_"):] in SIGN_GROUPS:
        c = bbox_center(o)
        centers[n[len("blade_sign_"):]] = {"group": SIGN_GROUPS[n[len("blade_sign_"):]], "center": [round(c.x, 3), round(c.y, 3), round(c.z, 3)]}
json.dump(centers, open(os.path.join(OUT, "sign_centers.json"), "w"), indent=2)

for zone, name in ZONES.items():
    # The grey steam_puff cylinders are only placeholders for the steam effect, which is built in Unreal now
    objs = [o for o in bpy.data.collections[zone].objects if o.type == "MESH" and not o.name.startswith("steam_puff")]
    objs = [part for o in objs for part in split_wide(o)]
    groups = {}
    for o in objs:
        role = "Props" if zone == "props" else group_of(o.name)
        groups.setdefault((role, cell_of(o)), []).append(o)
    for (role, cell), members in groups.items():
        bpy.ops.object.select_all(action="DESELECT")
        for o in members:
            o.select_set(True)
        bpy.context.view_layer.objects.active = members[0]
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
        if len(members) > 1:
            bpy.ops.object.join()
        joined = bpy.context.active_object
        mesh_name = name if zone == "props" else "%s_%s" % (name, role)
        mesh_name += "_X%02d_Y%02d" % cell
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
