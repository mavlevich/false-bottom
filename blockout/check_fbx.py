"""Re-import the exported FBX files into an empty scene and print their bounding boxes in meters.
Run: Blender --background --python check_fbx.py
"""
import glob
import os
import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
bpy.ops.wm.read_factory_settings(use_empty=True)
for path in sorted(glob.glob(os.path.join(HERE, "fbx", "*.fbx"))):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=path)
    for ob in set(bpy.data.objects) - before:
        if ob.type != "MESH":
            continue
        corners = [ob.matrix_world @ __import__("mathutils").Vector(c) for c in ob.bound_box]
        lo = [round(min(c[i] for c in corners), 2) for i in range(3)]
        hi = [round(max(c[i] for c in corners), 2) for i in range(3)]
        print("CHECK", os.path.basename(path), "min", lo, "max", hi, "scale", tuple(round(s, 3) for s in ob.scale))
