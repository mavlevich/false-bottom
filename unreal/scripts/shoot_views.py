"""Take screenshots from hand-placed cameras so the rooms can be judged by eye, not along the measurement route.
Output: ../views/<label>/<name>.png. Env: VIEWS_LABEL (folder name), VIEWS_CMDS (console commands, separated by ";"),
VIEWS_ONLY (comma separated view names to shoot). Run in the graphical editor with -ExecCmds="py <this file>".
Coordinates are Blender meters (x, y, absolute z); Unreal X = x, Y = -y, Z = z, cm.
"""
import math
import os
import time
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
LABEL = os.environ.get("VIEWS_LABEL", "default")
OUT = os.path.abspath(os.path.join(HERE, "..", "views", LABEL))
os.makedirs(OUT, exist_ok=True)
CMDS = [c.strip() for c in os.environ.get("VIEWS_CMDS", "").split(";") if c.strip()]
ONLY = [n for n in os.environ.get("VIEWS_ONLY", "").split(",") if n]
SETTLE_FRAMES = 90   # let Lumen and the temporal upscaler converge before the shot
WARMUP_SECONDS = float(os.environ.get("VIEWS_WARMUP", "20"))
SIZE = "1600x900"

# name, eye, target, hide_roofs
VIEWS = [
    ("01_street_arrival", (2.5, 1.5, 1.7), (2.5, 8.0, 1.5), False),
    ("02_street_wide", (-14.0, 1.5, 3.0), (10.0, 8.0, 2.0), False),
    ("03_laundromat_high_corner", (4.5, 8.0, 3.2), (-1.5, 15.5, 0.8), False),
    ("04_laundromat_from_back", (3.5, 16.2, 1.8), (0.5, 8.0, 1.5), False),
    ("05_passage_top_of_stairs", (5.0, 18.15, 1.75), (8.5, 18.15, -1.2), False),
    ("06_stairs_lower_flight", (8.5, 17.3, 0.2), (8.5, 14.5, -2.2), False),
    ("07_vestibule", (10.2, 15.7, -1.4), (14.0, 15.9, -1.6), False),
    ("08_slot_hall", (14.8, 15.9, -1.4), (26.0, 13.5, -1.6), False),
    ("09_main_hall", (27.5, 14.0, -1.4), (45.0, 14.0, -1.5), False),
    ("10_main_hall_back", (46.0, 17.5, -1.4), (30.0, 11.0, -1.8), False),
    ("11_dining_wing", (30.5, 22.0, -1.4), (45.0, 25.0, -1.6), False),
    ("14_street_puddles_low", (8.0, 0.0, 0.5), (-12.0, -0.5, 0.6), False),
    ("15_street_signs_lanterns", (8.0, -1.0, 1.6), (-12.0, 6.0, 5.0), False),
    ("16_steam_vent_a", (3.0, -3.0, 1.5), (6.5, 0.3, 1.2), False),
    ("17_steam_vent_b", (-9.0, -4.0, 1.5), (-13.0, -0.5, 1.2), False),
    ("18_puddle_close", (3.0, -3.0, 0.9), (4.3, -1.6, 0.0), False),
    ("12_plan_basement", (32.0, 22.0, 40.0), None, True),
    ("13_plan_ground", (4.0, 14.0, 20.0), None, True),
]


def say(text):
    unreal.log(text)
    print(text)


def uu(p):
    return unreal.Vector(p[0] * 100.0, -p[1] * 100.0, p[2] * 100.0)


def look(eye, target):
    if target is None:
        return unreal.Rotator(0.0, -90.0, 0.0)
    dx, dy, dz = target[0] - eye[0], -(target[1] - eye[1]), target[2] - eye[2]
    return unreal.Rotator(0.0, math.degrees(math.atan2(dz, math.hypot(dx, dy))), math.degrees(math.atan2(dy, dx)))


editor_sub = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
actor_sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
roofs = [a for a in actor_sub.get_all_level_actors()
         if "_Ceilings" in a.get_actor_label() or a.get_actor_label().startswith("SM_Greybox_Street_Walls")]
views = [v for v in VIEWS if not ONLY or v[0] in ONLY]
state = {"i": 0, "frame": -1, "t0": time.perf_counter(), "cmds": False, "hidden": False}


def hide_roofs(flag):
    for a in roofs:
        a.set_is_temporarily_hidden_in_editor(flag)
    state["hidden"] = flag


def tick(delta):
    try:
        if time.perf_counter() - state["t0"] < WARMUP_SECONDS:
            if not state["cmds"]:
                for c in CMDS:
                    unreal.SystemLibrary.execute_console_command(None, c)
                state["cmds"] = True
            return
        if state["i"] >= len(views):
            unreal.unregister_slate_post_tick_callback(handle)
            unreal.SystemLibrary.execute_console_command(None, "QUIT_EDITOR")
            return
        name, eye, target, roof = views[state["i"]]
        if state["frame"] < 0:
            hide_roofs(roof)
            state["frame"] = 0
        editor_sub.set_level_viewport_camera_info(uu(eye), look(eye, target))
        state["frame"] += 1
        if state["frame"] == SETTLE_FRAMES:
            unreal.SystemLibrary.execute_console_command(
                None, 'HighResShot %s filename="%s"' % (SIZE, os.path.join(OUT, name + ".png")))
            say("shot " + name)
        if state["frame"] >= SETTLE_FRAMES + 30:
            state.update(i=state["i"] + 1, frame=-1)
    except Exception:
        say("FAILED\n" + traceback.format_exc())
        unreal.unregister_slate_post_tick_callback(handle)
        unreal.SystemLibrary.execute_console_command(None, "QUIT_EDITOR")


handle = unreal.register_slate_post_tick_callback(tick)
