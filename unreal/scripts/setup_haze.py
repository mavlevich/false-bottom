"""Step 3 of the build ladder: haze. One ExponentialHeightFog with volumetric fog so lights get visible shafts.
Fog is densest near and below z = 0, so the basement (floor at -3 m) is hazier than the street, like cigarette
smoke. Re-runnable. Values are a starting point to be tuned from screenshots.
Run: UnrealEditor-Cmd FalseBottom.uproject -unattended -nullrhi -ExecutePythonScript=<this file>
"""
import os
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
log = open(os.path.join(HERE, "setup_haze_result.txt"), "w")

DENSITY = float(os.environ.get("FOG_DENSITY", "0.15"))
FALLOFF = float(os.environ.get("FOG_FALLOFF", "0.15"))


def say(text):
    log.write(text + "\n")
    log.flush()
    unreal.log(text)


def setp(obj, name, value):
    try:
        obj.set_editor_property(name, value)
    except Exception as exc:
        say("could not set %s: %s" % (name, exc))


def main():
    level_sub = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    actor_sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    level_sub.load_level("/Game/FalseBottom/Maps/L_ChinatownSlice")
    for a in actor_sub.get_all_level_actors():
        if a.get_actor_label() == "Haze_Fog":
            actor_sub.destroy_actor(a)
    fog = actor_sub.spawn_actor_from_class(unreal.ExponentialHeightFog, unreal.Vector(0, 0, 0))
    fog.set_actor_label("Haze_Fog")
    comp = fog.get_component_by_class(unreal.ExponentialHeightFogComponent)
    setp(comp, "fog_density", DENSITY)
    setp(comp, "fog_height_falloff", FALLOFF)
    setp(comp, "fog_inscattering_luminance", unreal.LinearColor(0.02, 0.03, 0.06, 1.0))
    setp(comp, "start_distance", 0.0)
    setp(comp, "fog_max_opacity", 0.9)
    setp(comp, "enable_volumetric_fog", True)
    setp(comp, "volumetric_fog_scattering_distribution", 0.25)
    setp(comp, "volumetric_fog_albedo", unreal.Color(r=210, g=215, b=225, a=255))
    setp(comp, "volumetric_fog_extinction_scale", 1.0)
    setp(comp, "volumetric_fog_distance", 6000.0)
    level_sub.save_current_level()
    say("haze saved: density %.4f falloff %.3f" % (DENSITY, FALLOFF))


try:
    main()
except Exception:
    say("FAILED\n" + traceback.format_exc())
finally:
    log.close()
    unreal.SystemLibrary.execute_console_command(None, "QUIT_EDITOR")
