# Blockout

Blender scripts that build the P0 greybox: the Chinatown side street, laundromat, back passage, dogleg stairs and basement club (`docs/prototypes.md`). The scripts are the source of truth. Their output (`.blend`, `.fbx`, preview `.png`) is rebuilt by running them and is ignored by git.

Tested with Blender 5.2.2 LTS on macOS. Run every script from anywhere, outputs land next to the script. `--python-exit-code 1` makes Blender exit with an error code when a script raises:

```bash
blender --background --python-exit-code 1 --python blockout/make_blockout.py
blender --background --python-exit-code 1 --python blockout/make_props.py
blender --background --python-exit-code 1 --python blockout/export_fbx.py
blender --background --python-exit-code 1 --python blockout/check_fbx.py
```

| Script | Does | Output |
|---|---|---|
| `make_blockout.py` | Builds the zones in meters and renders a camera preview per view | `blockout.blend`, `cam_*.png` |
| `make_props.py` | Builds the laundromat props | `fbx/props/*.fbx`, `props.blend`, `props_preview.png` |
| `export_fbx.py` | Splits each zone by role (walls, floors, ceilings, stairs, columns, props), and each role into 10 m grid cells, one joined mesh per cell, named `SM_Greybox_<Zone>_<Role>_X<i>_Y<j>` (cell indices in Blender coordinates from (-30, -30)). Boxes wider than a cell (road, sidewalks, floors, building blocks) are cut into equal parts first. Lit signs and lanterns are separate roles so they can carry emissive materials. FBX unit scale so 1 m arrives as 100 uu in Unreal. Deletes old `SM_Greybox_*.fbx` once the `.blend` has opened. Needs `blockout.blend` from `make_blockout.py` | `fbx/SM_Greybox_*.fbx`, `fbx/sign_centers.json` |
| `check_fbx.py` | Re-imports the FBX files and prints their bounding boxes in meters | console only |
| `make_character_mpfb.py` | Test character with the MPFB `game_engine` rig. Needs the MPFB Blender extension; no clothes pack | `fbx/characters/*.fbx`, `character_mpfb_preview.png` |

`make_props.py` and `make_character_mpfb.py` are independent of the blockout. Run `make_blockout.py` before `export_fbx.py`.

Coordinates: Blender X runs along the street, Y goes into the block, Z is up. In Unreal, X is the same and Y is mirrored (`unreal_y = -blender_y`), units are centimeters.

Licensing of the MPFB output is in `docs/assets.md`. Nothing generated here is committed.
