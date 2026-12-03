"""Make the greybox readable at night: brighter moon key, a skylight with a real cubemap (the level has no sky,
so a captured skylight is black), and an unbound post process volume with manual exposure so the frame does not
depend on eye adaptation time. Values are a starting point to be tuned from screenshots. Note: unreal.Color positional arguments are
not in r,g,b,a order (the channels came out swapped), so always pass keywords.
Run: UnrealEditor-Cmd FalseBottom.uproject -unattended -nullrhi -ExecutePythonScript=<this file>
"""
import os
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
log = open(os.path.join(HERE, "setup_lighting_result.txt"), "w")

SUN_LUX = float(os.environ.get("SUN_LUX", "12"))
SKY_INTENSITY = float(os.environ.get("SKY_INTENSITY", "0.3"))
EXPOSURE_BIAS = float(os.environ.get("EXPOSURE_BIAS", "7.5"))


def say(text):
    log.write(text + "\n")
    log.flush()


def main():
    level_sub = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    actor_sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    level_sub.load_level("/Game/FalseBottom/Maps/L_ChinatownSlice")
    ppv = None
    for a in actor_sub.get_all_level_actors():
        label = a.get_actor_label()
        if label == "NightKey_Directional":
            comp = a.get_component_by_class(unreal.DirectionalLightComponent)
            comp.set_editor_property("intensity", SUN_LUX)
            comp.set_editor_property("light_color", unreal.Color(r=150, g=175, b=255, a=255))
        elif label == "NightSky":
            comp = a.get_component_by_class(unreal.SkyLightComponent)
            comp.set_editor_property("source_type", unreal.SkyLightSourceType.SLS_SPECIFIED_CUBEMAP)
            cube = unreal.EditorAssetLibrary.load_asset("/Engine/MapTemplates/Sky/DaylightAmbientCubemap")
            say("cubemap: %s" % cube)
            comp.set_editor_property("cubemap", cube)
            comp.set_editor_property("intensity", SKY_INTENSITY)
            comp.set_editor_property("light_color", unreal.Color(r=150, g=175, b=255, a=255))
        elif label == "NightExposure_PPV":
            ppv = a
    if ppv is None:
        ppv = actor_sub.spawn_actor_from_class(unreal.PostProcessVolume, unreal.Vector(0, 0, 0))
        ppv.set_actor_label("NightExposure_PPV")
    ppv.set_editor_property("unbound", True)
    s = ppv.get_editor_property("settings")
    s.set_editor_property("override_auto_exposure_method", True)
    s.set_editor_property("auto_exposure_method", unreal.AutoExposureMethod.AEM_MANUAL)
    s.set_editor_property("override_auto_exposure_bias", True)
    s.set_editor_property("auto_exposure_bias", EXPOSURE_BIAS)
    ppv.set_editor_property("settings", s)
    level_sub.save_current_level()
    say("lighting set: sun %.2f lux, sky %.2f, exposure bias %.1f" % (SUN_LUX, SKY_INTENSITY, EXPOSURE_BIAS))


try:
    main()
except Exception:
    say("FAILED\n" + traceback.format_exc())
finally:
    log.close()
    unreal.SystemLibrary.execute_console_command(None, "QUIT_EDITOR")
