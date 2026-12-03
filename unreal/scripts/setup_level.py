"""Add a player start at the arrival point and a minimal night light to /Game/FalseBottom/Maps/L_ChinatownSlice.
Unreal coordinates in cm: X = Blender X, Y = -Blender Y, Z = Blender Z.
Run: UnrealEditor-Cmd FalseBottom.uproject -unattended -nullrhi -ExecutePythonScript=<this file>
"""
import os
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
log = open(os.path.join(HERE, "setup_level_result.txt"), "w")


def say(text):
    log.write(text + "\n")
    log.flush()
    unreal.log(text)


def main():
    level_sub = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    actor_sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    level_sub.load_level("/Game/FalseBottom/Maps/L_ChinatownSlice")
    # Arrival point on the north sidewalk in front of the laundromat door, facing the door (Blender +Y = Unreal -Y)
    start = actor_sub.spawn_actor_from_class(unreal.PlayerStart, unreal.Vector(250, -350, 112), unreal.Rotator(0, 0, -90))
    start.set_actor_label("PlayerStart_Arrival")
    sun = actor_sub.spawn_actor_from_class(unreal.DirectionalLight, unreal.Vector(0, 0, 2000), unreal.Rotator(0, -50, -30))
    sun.set_actor_label("NightKey_Directional")
    comp = sun.get_component_by_class(unreal.DirectionalLightComponent)
    comp.set_editor_property("intensity", 0.8)
    comp.set_editor_property("light_color", unreal.Color(r=150, g=175, b=255, a=255))
    sky = actor_sub.spawn_actor_from_class(unreal.SkyLight, unreal.Vector(0, 0, 2000))
    sky.set_actor_label("NightSky")
    sky.get_component_by_class(unreal.SkyLightComponent).set_editor_property("intensity", 0.3)
    level_sub.save_current_level()
    say("actors in level: %d" % len(actor_sub.get_all_level_actors()))
    say("level saved with player start, one directional light and a sky light")


try:
    main()
except Exception:
    say("FAILED\n" + traceback.format_exc())
finally:
    log.close()
    unreal.SystemLibrary.execute_console_command(None, "QUIT_EDITOR")
