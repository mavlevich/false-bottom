# Unreal scripts

Editor Python scripts that rebuild the P0 slice from the FBX files in `blockout/fbx` (see `blockout/README.md`) on top of the project in `unreal/FalseBottom/`. They own the assets they create: a rerun overwrites those assets and actors, so edit the script, not the result, or the change is lost. Hand-made work (for example Niagara effects) goes into assets these scripts do not touch.

Run one script headless (no window, setup only):

```bash
"/Users/Shared/Epic Games/UE_5.8/Engine/Binaries/Mac/UnrealEditor-Cmd" unreal/FalseBottom/FalseBottom.uproject -unattended -nullrhi -ExecutePythonScript="$PWD/unreal/scripts/<script>.py"
```

Each script writes `<script>_result.txt` next to itself and quits the editor. The Windows path to the editor differs.

## Build order

Each step starts from the result of the previous one. Run in this order on a project that has only the Epic ThirdPerson template content:

| Script | Adds |
|---|---|
| `import_greybox.py` | Greybox meshes, base material, the map `L_ChinatownSlice` |
| `setup_level.py` | Player start, minimal night light |
| `setup_lighting.py` | Moon key, skylight with a real cubemap, unbound post process volume with manual exposure |
| `setup_interior.py` | Flat materials per surface role, interior point lights, MPFB test characters (needs `blockout/fbx/characters`) |
| `setup_wet_street.py` | Wet street material with procedural puddles and ripples, street lights |
| `setup_haze.py` | Exponential height fog with volumetric fog |
| `setup_look.py` | Bloom, vignette, chromatic fringe, grade on the post process volume |
| `setup_neon.py` | Emissive signs and lanterns with glow lights |
| `setup_steam.py` | Steam over the two vents (a placeholder: a translucent engine cylinder, to be replaced by Niagara) |

`import_greybox.py` replaces meshes by name and does not delete meshes the export no longer produces. When the export grouping changes, delete the old `SM_Greybox_*` assets before running it.

Look values (fog density, puddle size, steam opacity and so on) are environment variables with defaults in each script; they are starting points, tuned from screenshots.

## Screenshots and measuring

Both run in the graphical editor, which `-RenderOffScreen` can hide:

```bash
VIEWS_LABEL=check VIEWS_WARMUP=60 "/Users/Shared/Epic Games/UE_5.8/Engine/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor" unreal/FalseBottom/FalseBottom.uproject -RenderOffScreen -ExecCmds="py $PWD/unreal/scripts/shoot_views.py"
```

- `shoot_views.py` shoots fixed cameras into `unreal/views/<VIEWS_LABEL>/`. On Metal, new or changed materials take long to compile and translucent surfaces are missing from early frames, so raise `VIEWS_WARMUP` (60 to 90 s worked here).
- `measure_route.py` flies a fixed route twice and writes frame times to `unreal/measure/<run>/`. Use a visible, windowed editor for numbers: `-RenderOffScreen` frame times were not comparable to windowed ones. Protocol: `docs/quality.md`.

`unreal/views/` and `unreal/measure/` and the result files are ignored by git.
