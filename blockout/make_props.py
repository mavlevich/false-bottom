"""Own props for the P0 route: laundromat machines, tables, counter, a neon sign.
Every prop is built around its base center (origin at floor level), front facing -Y in Blender.
Meters. Each prop is exported as its own FBX and arranged in a preview scene that is rendered.
Run: Blender --background --python make_props.py
"""
import math
import os
import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "fbx", "props")
os.makedirs(OUT, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.cursor.location = (0, 0, 0)


def material(name, color, metallic=0.0, roughness=0.5, emission=None, strength=0.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*color, 1)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    if emission:
        bsdf.inputs["Emission Color"].default_value = (*emission, 1)
        bsdf.inputs["Emission Strength"].default_value = strength
    mat.diffuse_color = (*color, 1)  # shown by the Workbench preview
    return mat


M = {
    "white": material("M_Appliance_White", (0.82, 0.82, 0.78), roughness=0.35),
    "cream": material("M_Appliance_Cream", (0.78, 0.72, 0.58), roughness=0.4),
    "steel": material("M_Steel", (0.55, 0.56, 0.58), metallic=1.0, roughness=0.35),
    "glass": material("M_Door_Glass_Dark", (0.03, 0.04, 0.05), roughness=0.05),
    "panel": material("M_Control_Panel", (0.12, 0.12, 0.13), roughness=0.6),
    "laminate": material("M_Laminate_Gray", (0.45, 0.46, 0.44), roughness=0.5),
    "wood": material("M_Wood_Dark", (0.17, 0.09, 0.05), roughness=0.55),
    "felt": material("M_Felt_Green", (0.02, 0.22, 0.09), roughness=0.95),
    "neon": material("M_Neon_Pink", (1.0, 0.15, 0.45), roughness=0.2, emission=(1.0, 0.1, 0.4), strength=8.0),
    "backing": material("M_Sign_Backing", (0.02, 0.02, 0.03), roughness=0.7),
}

parts = []


def finish(ob, mat, bevel):
    ob.data.materials.append(M[mat])
    if bevel:
        mod = ob.modifiers.new("bevel", "BEVEL")
        mod.width = bevel
        mod.segments = 2
        mod.limit_method = "ANGLE"
        bpy.context.view_layer.objects.active = ob
        bpy.ops.object.modifier_apply(modifier="bevel")
    for c in list(ob.users_collection):
        c.objects.unlink(ob)
    scene.collection.objects.link(ob)
    parts.append(ob)
    return ob


def box(x0, y0, z0, x1, y1, z1, mat, bevel=0.01):
    bpy.ops.mesh.primitive_cube_add(size=1)
    ob = bpy.context.active_object
    ob.scale = (x1 - x0, y1 - y0, z1 - z0)
    ob.location = ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    return finish(ob, mat, bevel)


def cyl_y(x, y, z, r, depth, mat):
    """Cylinder whose axis is Y (a round door)."""
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=depth, vertices=40)
    ob = bpy.context.active_object
    ob.rotation_euler = (math.pi / 2, 0, 0)
    ob.location = (x, y, z)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    return finish(ob, mat, 0)


def torus_y(x, y, z, major, minor, mat):
    bpy.ops.mesh.primitive_torus_add(major_radius=major, minor_radius=minor,
                                     major_segments=40, minor_segments=14)
    ob = bpy.context.active_object
    ob.rotation_euler = (math.pi / 2, 0, 0)
    ob.location = (x, y, z)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    return finish(ob, mat, 0)


def cyl_z(x, y, z0, z1, r, mat, verts=40):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=z1 - z0, vertices=verts)
    ob = bpy.context.active_object
    ob.location = (x, y, (z0 + z1) / 2)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    return finish(ob, mat, 0)


def join(name):
    bpy.ops.object.select_all(action="DESELECT")
    for ob in parts:
        ob.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.join()
    ob = bpy.context.active_object
    ob.name = name
    ob.data.name = name
    bpy.ops.object.origin_set(type="ORIGIN_CURSOR")
    bpy.ops.object.shade_smooth()
    parts.clear()
    return ob


def export(ob):
    bpy.ops.object.select_all(action="DESELECT")
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.export_scene.fbx(
        filepath=os.path.join(OUT, ob.name + ".fbx"), use_selection=True, object_types={"MESH"},
        apply_scale_options="FBX_SCALE_UNITS", global_scale=1.0, axis_forward="-Y", axis_up="Z",
        mesh_smooth_type="FACE", add_leaf_bones=False)


def appliance(name, body_mat, door_r, ring_mat):
    """Front-loading machine, 0.68 x 0.72 x 0.98 m, door on the -Y face."""
    w, d, h = 0.68, 0.72, 0.98
    box(-w / 2, -d / 2, 0.05, w / 2, d / 2, h, body_mat, 0.02)
    box(-w / 2 + 0.03, -d / 2 + 0.03, 0.0, w / 2 - 0.03, d / 2 - 0.03, 0.05, "panel", 0.005)  # plinth
    box(-w / 2 + 0.02, -d / 2 - 0.012, h - 0.17, w / 2 - 0.02, -d / 2 + 0.02, h - 0.02, "panel", 0.008)
    box(0.18, -d / 2 - 0.02, h - 0.12, 0.27, -d / 2, h - 0.07, "steel", 0.004)  # coin slot
    cz = 0.48
    torus_y(0, -d / 2 - 0.005, cz, door_r, 0.035, ring_mat)
    cyl_y(0, -d / 2 + 0.005, cz, door_r - 0.01, 0.05, "glass")
    return join(name)


def folding_table():
    box(-0.9, -0.4, 0.86, 0.9, 0.4, 0.9, "laminate", 0.006)
    for sx in (-0.86, 0.82):
        for sy in (-0.36, 0.32):
            box(sx, sy, 0.0, sx + 0.04, sy + 0.04, 0.86, "steel", 0.004)
    box(-0.86, -0.36, 0.25, 0.86, 0.36, 0.28, "steel", 0.004)
    return join("SM_Table_Folding")


def counter():
    box(-1.1, -0.35, 0.08, 1.1, 0.35, 1.0, "wood", 0.012)
    box(-1.15, -0.42, 1.0, 1.15, 0.42, 1.05, "laminate", 0.01)
    box(-1.05, -0.3, 0.0, 1.05, 0.3, 0.08, "panel", 0.004)
    return join("SM_Counter_Service")


def card_table():
    cyl_z(0, 0, 0.0, 0.04, 0.3, "steel")
    cyl_z(0, 0, 0.04, 0.72, 0.06, "steel")
    cyl_z(0, 0, 0.72, 0.78, 0.55, "wood")
    cyl_z(0, 0, 0.78, 0.785, 0.5, "felt")
    bpy.ops.mesh.primitive_torus_add(major_radius=0.525, minor_radius=0.03, major_segments=48, minor_segments=12)
    ob = bpy.context.active_object
    ob.location = (0, 0, 0.8)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    finish(ob, "wood", 0)
    return join("SM_Table_Card_Round")


def neon_sign(text="LAUNDRY"):
    """Outlined neon letters on a dark backing board, centered, bottom edge at z=0."""
    curve = bpy.data.curves.new("neon", "FONT")
    curve.body = text
    curve.size = 0.42
    curve.align_x = "CENTER"
    curve.fill_mode = "NONE"
    curve.bevel_depth = 0.011
    curve.bevel_resolution = 3
    ob = bpy.data.objects.new("neon", curve)
    scene.collection.objects.link(ob)
    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)
    ob.rotation_euler = (math.pi / 2, 0, 0)
    ob.location = (0, -0.045, 0.1)
    bpy.ops.object.convert(target="MESH")
    ob = bpy.context.active_object
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    finish(ob, "neon", 0)
    width = 0.42 * 0.62 * len(text) + 0.3
    box(-width / 2, -0.02, 0.0, width / 2, 0.02, 0.7, "backing", 0.01)
    return join("SM_Sign_Neon_Laundry")


props = [
    appliance("SM_Washer_FrontLoad", "white", 0.24, "steel"),
    appliance("SM_Dryer_FrontLoad", "cream", 0.26, "steel"),
    folding_table(),
    counter(),
    card_table(),
    neon_sign(),
]
for ob in props:
    export(ob)
    print("exported", ob.name, len(ob.data.polygons), "faces",
          tuple(round(v, 2) for v in ob.dimensions))

# Preview: props in a row on a dark floor
x = -4.3
for ob in props:
    ob.location.x = x
    ob.location.z = 1.1 if "Sign" in ob.name else 0.0
    x += 1.75
bpy.ops.mesh.primitive_plane_add(size=30, location=(0, 0, -0.001))
floor = bpy.context.active_object
floor.data.materials.append(material("M_Preview_Floor", (0.1, 0.1, 0.11)))
cam = bpy.data.cameras.new("cam")
cam.lens = 35
cam_ob = bpy.data.objects.new("cam", cam)
scene.collection.objects.link(cam_ob)
cam_ob.location = (0.2, -11.5, 2.3)
cam_ob.rotation_euler = (math.radians(86), 0, 0)
scene.camera = cam_ob
scene.render.engine = "BLENDER_WORKBENCH"
scene.render.resolution_x, scene.render.resolution_y = 1400, 600
scene.display.shading.light = "STUDIO"
scene.display.shading.color_type = "MATERIAL"
scene.display.shading.show_cavity = False
scene.world = bpy.data.worlds.new("w")
scene.world.color = (0.03, 0.03, 0.035)
scene.view_settings.view_transform = "Standard"
scene.render.filepath = os.path.join(HERE, "props_preview.png")
bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "props.blend"))
