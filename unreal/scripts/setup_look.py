"""Step 4 of the build ladder: post process look on the existing unbound NightExposure_PPV (it already holds the
manual exposure): bloom, vignette, slight chromatic fringe, a flatter and more contrasty grade.
No custom LUT texture yet: the grade is set with the volume's own controls. Re-runnable, values are a starting point.
Run: UnrealEditor-Cmd FalseBottom.uproject -unattended -nullrhi -ExecutePythonScript=<this file>
"""
import os
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
log = open(os.path.join(HERE, "setup_look_result.txt"), "w")

# property name -> value; each gets its override flag set too
LOOK = {
    "bloom_intensity": 1.0,
    "vignette_intensity": 0.5,
    "scene_fringe_intensity": 0.4,
    "color_contrast": unreal.Vector4(1.1, 1.1, 1.1, 1.0),
    "color_saturation": unreal.Vector4(1.0, 1.0, 1.0, 0.9),
}


def say(text):
    log.write(text + "\n")
    log.flush()
    unreal.log(text)


def main():
    level_sub = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    actor_sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    level_sub.load_level("/Game/FalseBottom/Maps/L_ChinatownSlice")
    ppv = next(a for a in actor_sub.get_all_level_actors() if a.get_actor_label() == "NightExposure_PPV")
    s = ppv.get_editor_property("settings")
    # Film grain is not wanted (owner, 3 Dec 2026): force it to zero instead of trusting the default
    s.set_editor_property("override_film_grain_intensity", True)
    s.set_editor_property("film_grain_intensity", 0.0)
    for name, value in LOOK.items():
        try:
            s.set_editor_property("override_" + name, True)
            s.set_editor_property(name, value)
            say("set %s" % name)
        except Exception as exc:
            say("could not set %s: %s" % (name, exc))
    ppv.set_editor_property("settings", s)
    level_sub.save_current_level()
    say("saved")


try:
    main()
except Exception:
    say("FAILED\n" + traceback.format_exc())
finally:
    log.close()
    unreal.SystemLibrary.execute_console_command(None, "QUIT_EDITOR")
