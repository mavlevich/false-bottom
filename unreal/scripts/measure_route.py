"""Editor baseline: fly the editor viewport camera along a fixed route twice (first pass, warmed-up pass)
and record wall-clock frame times, then take screenshots at fixed points. Results go to ../measure/<run>/.
Run inside the graphical editor: UnrealEditor <uproject> -ExecCmds="py <this file>" (-ExecutePythonScript quits the GUI).
Keep the editor window visible and in front while it runs, otherwise macOS may throttle rendering.
Settings come from environment variables: MEASURE_LABEL, MEASURE_CMDS (console commands separated by ";"),
MEASURE_PASSES (0 = screenshots only), MEASURE_WARMUP (seconds), MEASURE_PROFILEGPU (1 = ProfileGPU at two points), MEASURE_NOSHADOW (1 = interior point lights cast no shadows).
Coordinates: Unreal X = Blender X, Y = -Blender Y, centimeters.
"""
import json
import math
import os
import time
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
LABEL = os.environ.get("MEASURE_LABEL", "baseline")
RUN = time.strftime("%Y%m%d_%H%M%S") + "_" + LABEL
OUT = os.path.join(HERE, "..", "measure", RUN)
os.makedirs(OUT, exist_ok=True)
LOG = open(os.path.join(OUT, "run.log"), "w")

EYE = 1.6          # meters above the floor
SPEED = 2.0        # meters per second along the route
LOOK_AHEAD = 3.0   # meters
WARMUP_SECONDS = float(os.environ.get("MEASURE_WARMUP", "45"))
PASSES = int(os.environ.get("MEASURE_PASSES", "2"))
CMDS = [c.strip() for c in os.environ.get("MEASURE_CMDS", "").split(";") if c.strip()]
PROFILE_GPU = os.environ.get("MEASURE_PROFILEGPU", "0") == "1"
NO_POINT_SHADOWS = os.environ.get("MEASURE_NOSHADOW", "0") == "1"   # interior lights (labels L_*) cast no shadows
PROFILE_POINTS = [3, 17]   # street, basement
SHOT_POINTS = [0, 3, 7, 12, 17, 22, 26]   # indices into WAYPOINTS for screenshots

# Blender coordinates (x, y, floor z) along the route
WAYPOINTS = [
    (2.5, 3.5, 0.15), (2.55, 6.5, 0.15), (2.8, 9.0, 0.15), (3.5, 16.0, 0.15), (3.5, 17.6, 0.15),
    (4.6, 18.15, 0.15), (5.6, 18.15, 0.15), (7.84, 18.15, -1.425), (8.5, 18.15, -1.425),
    (8.5, 17.3, -1.425), (8.5, 15.06, -3.0), (8.6, 14.1, -3.0), (11.0, 14.1, -3.0), (13.0, 15.0, -3.0),
    (14.35, 16.1, -3.0), (16.0, 15.6, -3.0), (24.0, 15.6, -3.0), (26.5, 15.5, -3.0), (30.0, 15.5, -3.0),
    (38.0, 15.2, -3.0), (43.0, 15.2, -3.0),
]
# Screenshot points are indices above; pad so every index in SHOT_POINTS exists
SHOT_POINTS = [i for i in SHOT_POINTS if i < len(WAYPOINTS)]


def say(text):
    LOG.write(text + "\n")
    LOG.flush()
    unreal.log(text)


def to_unreal(p):
    return (p[0] * 100.0, -p[1] * 100.0, (p[2] + EYE) * 100.0)


POINTS = [to_unreal(p) for p in WAYPOINTS]
SEG = []
total = 0.0
for a, b in zip(POINTS[:-1], POINTS[1:]):
    length = math.dist(a, b) / 100.0
    SEG.append((total, length))
    total += length
ROUTE_LENGTH = total


def position_at(s):
    s = max(0.0, min(ROUTE_LENGTH, s))
    for i, (start, length) in enumerate(SEG):
        if s <= start + length or i == len(SEG) - 1:
            t = 0.0 if length == 0 else (s - start) / length
            a, b = POINTS[i], POINTS[i + 1]
            return tuple(a[k] + (b[k] - a[k]) * t for k in range(3))
    return POINTS[-1]


def camera_at(s):
    pos = position_at(s)
    target = position_at(min(ROUTE_LENGTH, s + LOOK_AHEAD))
    dx, dy, dz = target[0] - pos[0], target[1] - pos[1], target[2] - pos[2]
    if abs(dx) + abs(dy) < 1e-3:
        yaw, pitch = 0.0, 0.0
    else:
        yaw = math.degrees(math.atan2(dy, dx))
        pitch = math.degrees(math.atan2(dz, math.hypot(dx, dy)))
    return pos, yaw, max(-35.0, min(35.0, pitch))


def stats(ms):
    s = sorted(ms)
    n = len(s)

    def pct(p):
        return s[min(n - 1, int(math.ceil(p / 100.0 * n)) - 1)]
    return {"frames": n, "seconds": round(sum(s) / 1000.0, 2), "avg_ms": round(sum(s) / n, 2),
            "p50_ms": round(pct(50), 2), "p95_ms": round(pct(95), 2), "p99_ms": round(pct(99), 2),
            "max_ms": round(s[-1], 2), "frames_over_33ms": sum(1 for x in s if x > 33.3),
            "frames_over_50ms": sum(1 for x in s if x > 50.0)}


editor_sub = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
state = {"phase": "warmup", "t0": time.perf_counter(), "last": None, "ms": [], "pass": 0, "results": [],
         "shot": 0, "shot_wait": 0, "route_t": 0.0}


def set_view(s):
    pos, yaw, pitch = camera_at(s)
    editor_sub.set_level_viewport_camera_info(unreal.Vector(*pos), unreal.Rotator(0.0, pitch, yaw))


def finish():
    summary = {"run": RUN, "label": LABEL, "cmds": CMDS, "route_length_m": round(ROUTE_LENGTH, 1), "speed_mps": SPEED, "eye_m": EYE,
               "passes": state["results"], "engine": str(unreal.SystemLibrary.get_engine_version())}
    json.dump(summary, open(os.path.join(OUT, "summary.json"), "w"), indent=2)
    say("SUMMARY " + json.dumps(summary))
    LOG.close()
    unreal.SystemLibrary.execute_console_command(None, "QUIT_EDITOR")


def tick(delta):
    try:
        now = time.perf_counter()
        phase = state["phase"]
        if phase == "warmup":
            set_view(0.0)
            if not state.get("cmds_done"):
                for c in CMDS:
                    unreal.SystemLibrary.execute_console_command(None, c)
                    say("cmd: " + c)
                if NO_POINT_SHADOWS:
                    n = 0
                    for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
                        if a.get_actor_label().startswith("L_"):
                            a.get_component_by_class(unreal.PointLightComponent).set_editor_property("cast_shadows", False)
                            n += 1
                    say("point light shadows off on %d lights" % n)
                state["cmds_done"] = True
            if now - state["t0"] >= WARMUP_SECONDS:
                say("warmup done, route %.1f m, %.0f s per pass" % (ROUTE_LENGTH, ROUTE_LENGTH / SPEED))
                if PASSES == 0:
                    state.update(phase="shots", shot=0, shot_wait=0)
                else:
                    state.update(phase="pass", last=None, ms=[], route_t=0.0)
        elif phase == "pass":
            if state["last"] is not None:
                state["ms"].append((now - state["last"]) * 1000.0)
                state["route_t"] += now - state["last"]
            state["last"] = now
            s = state["route_t"] * SPEED
            set_view(s)
            if s >= ROUTE_LENGTH:
                res = stats(state["ms"])
                res["pass"] = state["pass"] + 1
                res["label"] = "first pass" if state["pass"] == 0 else "warmed-up pass"
                state["results"].append(res)
                say("PASS %d %s" % (res["pass"], json.dumps(res)))
                state["pass"] += 1
                if state["pass"] >= PASSES:
                    unreal.SystemLibrary.execute_console_command(None, "CsvProfile Stop")
                    state.update(phase="shots", shot=0, shot_wait=0)
                else:
                    state.update(last=None, ms=[], route_t=0.0, phase="pause", t0=now)
        elif phase == "pause":
            set_view(0.0)
            if now - state["t0"] > 2.0:
                state.update(phase="pass", last=None, ms=[], route_t=0.0)
                if state["pass"] == 1:
                    unreal.SystemLibrary.execute_console_command(None, "CsvProfile Start")
        elif phase == "profile":
            if state["shot"] >= len(PROFILE_POINTS):
                unreal.unregister_slate_post_tick_callback(handle)
                finish()
                return
            idx = PROFILE_POINTS[state["shot"]]
            set_view(SEG[idx - 1][0] + SEG[idx - 1][1] if idx > 0 else 0.0)
            state["shot_wait"] += 1
            if state["shot_wait"] == 90:
                say("ProfileGPU at waypoint %d" % idx)
                unreal.SystemLibrary.execute_console_command(None, "ProfileGPU")
            if state["shot_wait"] >= 150:
                state["shot"] += 1
                state["shot_wait"] = 0
        elif phase == "shots":
            if state["shot"] >= len(SHOT_POINTS):
                if PROFILE_GPU:
                    unreal.SystemLibrary.execute_console_command(None, "r.ProfileGPU.ShowUI 0")
                    state.update(phase="profile", shot=0, shot_wait=0)
                    return
                unreal.unregister_slate_post_tick_callback(handle)
                finish()
                return
            idx = SHOT_POINTS[state["shot"]]
            start = SEG[idx - 1][0] + SEG[idx - 1][1] if idx > 0 else 0.0
            set_view(start)
            state["shot_wait"] += 1
            if state["shot_wait"] == 60:
                name = "shot_%02d" % state["shot"]
                # first shot at the real viewport size (multiplier 1) records the measured resolution
                size = "1" if state["shot"] == 0 else "1280x720"
                unreal.SystemLibrary.execute_console_command(
                    None, 'HighResShot %s filename="%s"' % (size, os.path.abspath(os.path.join(OUT, name + ".png"))))
            if state["shot_wait"] >= 150:
                state["shot"] += 1
                state["shot_wait"] = 0
    except Exception:
        say("FAILED\n" + traceback.format_exc())
        try:
            unreal.unregister_slate_post_tick_callback(handle)
        except Exception:
            pass
        LOG.close()
        unreal.SystemLibrary.execute_console_command(None, "QUIT_EDITOR")


say("route length %.1f m, speed %.1f m/s, passes %d" % (ROUTE_LENGTH, SPEED, PASSES))
handle = unreal.register_slate_post_tick_callback(tick)
