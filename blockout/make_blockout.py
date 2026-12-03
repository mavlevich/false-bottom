"""P0 blockout: street corner, laundromat, back corridor, stairs, basement club.
Run: Blender --background --python make_blockout.py
Units are meters. X runs along the street, Y goes from the street into the block, Z is up.
"""
import math
import os
import bpy
from mathutils import Vector

OUT = os.path.dirname(os.path.abspath(__file__))

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

GROUND = 0.15          # sidewalk and laundromat floor
BASEMENT = -3.0        # basement floor
T = 0.3                # wall thickness


def collection(name):
    col = bpy.data.collections.new(name)
    scene.collection.children.link(col)
    return col


COLS = {n: collection(n) for n in ("street", "laundromat", "passage", "basement", "props", "cameras")}


def box(col, name, x0, y0, z0, x1, y1, z1, _bevel=None):  # _bevel is ignored in the greybox
    """Axis-aligned box from min to max corner."""
    bpy.ops.mesh.primitive_cube_add(size=1)
    ob = bpy.context.active_object
    ob.name = name
    ob.location = ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)
    ob.scale = (x1 - x0, y1 - y0, z1 - z0)
    for c in ob.users_collection:
        c.objects.unlink(ob)
    COLS[col].objects.link(ob)
    return ob


def cylinder(col, name, x, y, z0, z1, r):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=z1 - z0, vertices=24)
    ob = bpy.context.active_object
    ob.name = name
    ob.location = (x, y, (z0 + z1) / 2)
    for c in ob.users_collection:
        c.objects.unlink(ob)
    COLS[col].objects.link(ob)
    return ob


# Street: road, sidewalks, opposite block, neighbors, floors above the laundromat
box("street", "road", -20, -9.4, -0.3, 56, 2, 0)
box("street", "sidewalk_south", -20, -12.4, -0.3, 56, -9.4, GROUND)
box("street", "sidewalk_north", -20, 2, -0.3, 56, 7, GROUND)
box("street", "above_laundromat", -3, 7, 3.6 + GROUND, 5, 19, 12)

# The rest of the street. Window panels are colored by their light so the plan doubles as a light sketch:
# warm = shop interior light, blue-white = fluorescent, pink or green = neon, dark = closed.
COLOR_OVERRIDES = []


def tint(ob, color):
    COLOR_OVERRIDES.append((ob, color))
    return ob


DARK = (0.06, 0.06, 0.07)
UNITS = [  # name, x0, x1, height, window light, sign light
    ("pawn_shop", -20, -12, 9.0, (1.0, 0.75, 0.45), (1.0, 0.2, 0.3)),
    ("noodle_house", -12, -3, 11.0, (1.0, 0.85, 0.5), None),
    ("herbal_shop", 5, 12, 9.0, None, None),
    ("grocery", 12, 22, 12.0, (0.6, 0.8, 1.0), (0.2, 0.9, 0.5)),
    ("closed_shop", 22, 30, 10.0, None, None),
    ("warehouse", 30, 46, 8.0, None, None),
    ("apartments_entrance", 46, 56, 12.0, (1.0, 0.8, 0.5), None),
]
for name, x0, x1, h, win, sign in UNITS:
    w = x1 - x0
    box("street", "block_north_" + name, x0, 7, GROUND, x1, 19, h)
    for k, (a, b) in enumerate([(0.8, w * 0.45), (w * 0.55, w - 0.8)]):
        tint(box("street", "window_%s_%d" % (name, k), x0 + a, 6.8, GROUND + 0.9, x0 + b, 7.0, GROUND + 2.8, 0),
             win or DARK)
    box("street", "awning_" + name, x0 + 0.3, 4.4, GROUND + 3.0, x1 - 0.3, 7.0, GROUND + 3.15, 0)
    tint(box("street", "sign_" + name, (x0 + x1) / 2 - 1.4, 6.7, GROUND + 3.4, (x0 + x1) / 2 + 1.4, 7.0,
             GROUND + 4.2, 0), sign or DARK)

SOUTH = [("south_warehouse", -20, -8, 8.0), ("south_depot", -5.5, 14, 6.0), ("south_block", 24, 56, 10.0)]
for name, x0, x1, h in SOUTH:
    box("street", "block_" + name, x0, -24, GROUND, x1, -12.4, h)
box("street", "vacant_lot_fence", 14, -12.6, GROUND, 24, -12.4, GROUND + 2.0, 0)   # vacant lot between the depot and the block
box("props", "alley_dumpster", -7.6, -15.0, GROUND, -5.8, -13.8, GROUND + 1.3, 0.01)  # alley south of the street

for i, x in enumerate((-16, -4, 8, 20, 32, 44)):                                 # street lamps, south sidewalk
    box("street", "lamp_pole_%d" % i, x - 0.1, -10.9, GROUND, x + 0.1, -10.7, GROUND + 5.5, 0)
    box("street", "lamp_arm_%d" % i, x - 0.1, -10.9, GROUND + 5.3, x + 0.1, -8.8, GROUND + 5.5, 0)
    tint(box("street", "lamp_head_%d" % i, x - 0.3, -9.4, GROUND + 5.2, x + 0.3, -8.6, GROUND + 5.3, 0),
         (1.0, 0.7, 0.3))
cylinder("props", "fire_hydrant", 9.5, 2.6, GROUND, GROUND + 0.7, 0.18)
tint(box("props", "payphone_booth", -4.4, 5.0, GROUND, -3.6, 5.8, GROUND + 2.2, 0.01), (0.7, 0.9, 1.0))
box("props", "bus_bench", 21.0, 5.3, GROUND, 23.0, 5.8, GROUND + 0.5, 0.01)
for i, (x, y) in enumerate([(-16, 1.0), (-9, 1.0), (14, 1.0), (-12, -8.2), (3, -8.2), (26, -8.2)]):
    box("props", "parked_car_%d" % i, x - 2.3, y - 0.9, 0.0, x + 2.3, y + 0.9, 1.4, 0.05)
    box("props", "parked_car_cabin_%d" % i, x - 1.2, y - 0.8, 1.4, x + 1.0, y + 0.8, 1.9, 0.05)

# Chinatown character: strings of paper lanterns across the street, vertical blade signs, an arrival car
LANTERN = (1.0, 0.15, 0.08)
for x in (-15, -1, 10, 25):
    y0, y1, z_top, sag, n = 5.2, -10.8, 6.8, 1.4, 14
    for i in range(n):
        t, t2 = i / n, (i + 1) / n
        za = z_top - sag * 4 * t * (1 - t)
        zb = z_top - sag * 4 * t2 * (1 - t2)
        box("street", "lantern_cable_%d_%d" % (int(x), i), x - 0.02, y0 + (y1 - y0) * t2, min(za, zb) - 0.03,
            x + 0.02, y0 + (y1 - y0) * t, max(za, zb))
        tm = (t + t2) / 2
        zm = z_top - sag * 4 * tm * (1 - tm)
        ym = y0 + (y1 - y0) * tm
        tint(box("street", "lantern_%d_%d" % (int(x), i), x - 0.2, ym - 0.2, zm - 0.55, x + 0.2, ym + 0.2, zm - 0.05),
             LANTERN)
BLADE = {"pawn_shop": (1.0, 0.8, 0.2), "noodle_house": (0.9, 0.1, 0.1), "herbal_shop": (0.1, 0.7, 0.4),
         "grocery": (0.9, 0.1, 0.1), "closed_shop": DARK, "warehouse": DARK, "apartments_entrance": (1.0, 0.8, 0.2)}
for name, x0, x1, h, win, sign in UNITS:
    tint(box("street", "blade_sign_" + name, x0 + 0.8, 5.7, GROUND + 3.7, x0 + 0.92, 7.0, GROUND + 6.1), BLADE[name])
tint(box("street", "blade_sign_laundromat", -2.2, 5.7, GROUND + 3.7, -2.08, 7.0, GROUND + 6.1), (0.55, 0.75, 1.0))

# Market life on the wide sidewalk: produce stalls with canopies in front of the shops, steam vents
STALLS = [(-10.5, -8.1), (-7.0, -4.6), (13.0, 15.4), (16.0, 18.4), (19.0, 21.4), (6.0, 8.4)]
for i, (a, b) in enumerate(STALLS):
    tint(box("props", "stall_table_%d" % i, a, 5.4, GROUND, b, 6.4, GROUND + 0.9), (0.4, 0.7, 0.3))
    box("props", "stall_crates_%d" % i, a + 0.2, 5.5, GROUND + 0.9, b - 0.2, 6.3, GROUND + 1.25)
    tint(box("props", "stall_canopy_%d" % i, a - 0.2, 5.1, GROUND + 2.3, b + 0.2, 6.7, GROUND + 2.4), (0.9, 0.15, 0.1))
    for cx in (a, b):
        box("props", "stall_pole_%d_%d" % (i, int(cx * 10)), cx - 0.03, 5.45, GROUND, cx + 0.03, 5.5, GROUND + 2.3)
for i, (x, y) in enumerate([(6.5, 0.3), (-13.0, -0.5)]):
    cylinder("props", "steam_vent_%d" % i, x, y, 0.0, 0.03, 0.5)
    tint(cylinder("props", "steam_puff_%d" % i, x, y, 0.03, 1.8, 0.35), (0.85, 0.85, 0.9))
# Arrival car at the north curb in front of the laundromat, facing west so its passenger door opens to the sidewalk
box("props", "arrival_car", -1.1, 0.1, 0.0, 3.5, 1.9, 1.4)
box("props", "arrival_car_cabin", 0.0, 0.2, 1.4, 2.4, 1.8, 1.9)
box("props", "arrival_car_door_open", 0.55, 1.9, 0.35, 0.67, 3.0, 1.3)


# Laundromat unit: x -3..5, y 7..17, floor GROUND, ceiling 3.6 above it
Z1 = GROUND + 3.6
box("laundromat", "floor", -3, 7, -0.3, 5, 17, GROUND)
box("laundromat", "ceiling", -3, 7, Z1, 5, 17, Z1 + T)
box("laundromat", "wall_west", -3 - T, 7, GROUND, -3, 17, Z1)
box("laundromat", "wall_east", 5, 7, GROUND, 5 + T, 17, Z1)
# Storefront wall (y 7): window x -2.4..1.6, door x 2.0..3.1
box("laundromat", "front_pier_w", -3, 7 - T, GROUND, -2.4, 7, Z1)
box("laundromat", "front_sill", -2.4, 7 - T, GROUND, 1.6, 7, GROUND + 0.75)
box("laundromat", "front_head", -2.4, 7 - T, GROUND + 2.65, 1.6, 7, Z1)
box("laundromat", "front_pier_m", 1.6, 7 - T, GROUND, 2.0, 7, Z1)
box("laundromat", "front_door_head", 2.0, 7 - T, GROUND + 2.2, 3.1, 7, Z1)
box("laundromat", "front_pier_e", 3.1, 7 - T, GROUND, 5, 7, Z1)
# Back wall (y 17) with a staff door at x 2.8..4.2
box("laundromat", "back_w", -3, 17, GROUND, 2.8, 17 + T, Z1)
box("laundromat", "back_head", 2.8, 17, GROUND + 2.1, 4.2, 17 + T, Z1)
box("laundromat", "back_e", 4.2, 17, GROUND, 5, 17 + T, Z1)

# Laundromat props (scale and sight lines only)
for i in range(5):
    box("props", "washer_%d" % i, -2.7 + i * 0.85, 7.6, GROUND, -2.0 + i * 0.85, 8.3, GROUND + 1.0)
for i in range(5):
    box("props", "dryer_%d" % i, -2.7 + i * 0.85, 8.3, GROUND, -2.0 + i * 0.85, 9.0, GROUND + 1.0)
    box("props", "dryer_top_%d" % i, -2.7 + i * 0.85, 8.3, GROUND + 1.0, -2.0 + i * 0.85, 9.0, GROUND + 2.0)
box("props", "island_machines", -1.2, 11.0, GROUND, 1.8, 12.4, GROUND + 1.0)
box("props", "folding_table", -2.6, 14.0, GROUND, -0.6, 15.0, GROUND + 0.9)
box("props", "counter", 0.2, 15.6, GROUND, 2.4, 16.6, GROUND + 1.05)

# Passage: ground-level corridor behind the laundromat back door, then a dogleg stair (two flights and a
# landing) going east and turning back toward the street under the neighboring building.
PY0, PY1 = 17.3, 19.0        # corridor and first flight, 1.7 m wide
CX0, CX1 = 2.4, 5.6          # ground-level corridor
run = 0.28
STEPS = 8                    # steps per flight, 16 in total
rise = (GROUND - BASEMENT) / (2 * STEPS)
ZC = GROUND + 2.6            # stairwell ceiling: the ground floor ceiling
FX1 = CX1 + run * STEPS      # end of flight 1 (x 7.84)
LX0, LX1 = FX1, 9.2          # landing and flight 2 x span (1.36 m)
FY0 = PY0 - run * STEPS      # foot of flight 2 (y 15.06)
box("passage", "corridor_floor", CX0, PY0, -0.3, CX1, PY1, GROUND)
box("passage", "corridor_wall_w", CX0 - T, PY0, GROUND, CX0, PY1 + T, ZC)
box("passage", "corridor_wall_n", 5, PY0 - T, BASEMENT, FX1, PY0, ZC)
box("passage", "corridor_wall_s", CX0, PY1, BASEMENT, 9.5, PY1 + T, ZC)
box("passage", "ceiling_stairwell", CX0 - T, PY0 - T, ZC, 9.5, PY1 + T, ZC + T)
for i in range(STEPS):
    box("passage", "flight1_step_%02d" % i, CX1 + run * i, PY0, BASEMENT - 0.3, CX1 + run * (i + 1), PY1,
        GROUND - rise * (i + 1))
landing_top = GROUND - rise * STEPS
box("passage", "landing", LX0, PY0, BASEMENT - 0.3, LX1, PY1, landing_top)
for j in range(STEPS):
    y1 = PY0 - run * j
    box("passage", "flight2_step_%02d" % j, LX0, y1 - run, BASEMENT - 0.3, LX1, y1, landing_top - rise * (j + 1))
box("passage", "stair_wall_w2", LX0 - T, 13.0, BASEMENT, LX0, PY0, ZC)
box("passage", "stair_wall_e2", LX1, FY0, BASEMENT, 9.5, PY1 + T, ZC)
box("passage", "ceiling_stair_shaft", LX0 - T, FY0, ZC, 9.5, PY0, ZC + T)
# Stair foot lobby (x 7.84..9.5, y 13..15.06) under the low ceiling, with a lintel over the end of the shaft
box("passage", "lobby_floor", LX0, 13.0, BASEMENT - 0.3, 9.5, FY0, BASEMENT)
box("passage", "ceiling_lobby", LX0 - T, 12.7, BASEMENT + 2.6, 9.5, FY0, BASEMENT + 2.6 + T)
box("passage", "lobby_north", LX0 - T, 12.7, BASEMENT, 9.5, 13.0, BASEMENT + 2.6)
box("passage", "lobby_lintel", LX0, FY0 - 0.16, BASEMENT + 2.6, LX1, FY0, ZC)
stairs_end = 9.5

# Basement club under the row of buildings (y 8.2..19.3) and a wing under the yard behind it.
# Sections: vestibule with a weapons check -> slot hall (low) -> main hall (columns, beams) with a bar,
# roulette and card tables -> owner's office at the east end; a dining wing south of the main hall.
ZV, ZS, ZM, ZD = BASEMENT + 2.7, BASEMENT + 2.8, BASEMENT + 3.0, BASEMENT + 2.8
YN, YS = 8.2, 19.0           # front and back basement wall lines (outer faces at YN and YS + T)
box("basement", "floor_main", 9.5, YN, BASEMENT - 0.3, 52.6, YS + T, BASEMENT)
box("basement", "floor_wing", 29.7, YS + T, BASEMENT - 0.3, 46.3, 29.6, BASEMENT)
box("basement", "ceiling_vestibule", 9.5, 12.2, ZV, 14.5, YS + T, ZV + T)
box("basement", "ceiling_slot_hall", 14.2, YN, ZS, 26.8, YS + T, ZS + T)
box("basement", "ceiling_main_hall", 26.2, YN, ZM, 46.3, YS + T, ZM + T)
box("basement", "ceiling_wing", 29.7, YS + T, ZD, 46.3, 29.6, ZD + T)
box("basement", "ceiling_office", 46.0, YN, ZM, 52.6, YS + T, ZM + T)
for i, x in enumerate((30, 35, 40, 45)):
    box("basement", "ceiling_beam_%d" % i, x - 0.15, YN + 0.3, ZM - 0.3, x + 0.15, YS, ZM)
box("basement", "ceiling_pipe_a", 26.8, 9.0, ZM - 0.55, 46.0, 9.15, ZM - 0.4)
box("basement", "ceiling_pipe_b", 26.8, 18.3, ZM - 0.55, 46.0, 18.45, ZM - 0.4)

# Vestibule x 9.8..14.2, y 12.5..19: the stairs arrive in its west wall, the weapons check is here
box("basement", "vest_west_a", 9.5, 12.2, BASEMENT, 9.8, 13.4, ZV)
box("basement", "vest_west_b", 9.5, 14.8, BASEMENT, 9.8, YS + T, ZV)
box("basement", "vest_west_head", 9.5, 13.4, BASEMENT + 2.2, 9.8, 14.8, ZV)
box("basement", "vest_north", 9.5, 12.2, BASEMENT, 14.2, 12.5, ZV)
box("basement", "vest_south_a", 9.5, YS, BASEMENT, 11.0, YS + T, ZV)
box("basement", "vest_south_b", 12.2, YS, BASEMENT, 14.5, YS + T, ZV)
box("basement", "vest_south_head", 11.0, YS, BASEMENT + 2.2, 12.2, YS + T, ZV)
# Slot hall west wall x 14.2..14.5 with the inner door at y 15.5..16.7
box("basement", "slot_west_a", 14.2, YN, BASEMENT, 14.5, 15.5, ZS)
box("basement", "slot_west_b", 14.2, 16.7, BASEMENT, 14.5, YS + T, ZS)
box("basement", "slot_door_head", 14.2, 15.5, BASEMENT + 2.2, 14.5, 16.7, ZS)
box("basement", "slot_front", 14.5, YN, BASEMENT, 26.8, YN + T, ZS)
box("basement", "slot_back", 14.5, YS, BASEMENT, 26.8, YS + T, ZS)
# Party wall between the buildings (0.6 m) with a brick arch opening y 13.5..17.5, 2.4 m high
box("basement", "arch_wall_a", 26.2, YN, BASEMENT, 26.8, 13.5, ZM)
box("basement", "arch_wall_b", 26.2, 17.5, BASEMENT, 26.8, YS + T, ZM)
box("basement", "arch_head", 26.2, 13.5, BASEMENT + 2.4, 26.8, 17.5, ZM)
# Main hall x 26.8..46, y 8.5..19
box("basement", "main_front", 26.8, YN, BASEMENT, 46.3, YN + T, ZM)
box("basement", "main_back_w", 26.8, YS, BASEMENT, 30.0, YS + T, ZM)
box("basement", "main_back_e", 46.0, YS, BASEMENT, 46.3, YS + T, ZM)
# Dining wing under the yard
box("basement", "wing_west_a", 29.7, YS + T, BASEMENT, 30.0, 21.0, ZD)
box("basement", "wing_west_b", 29.7, 22.2, BASEMENT, 30.0, 29.6, ZD)
box("basement", "wing_west_head", 29.7, 21.0, BASEMENT + 2.2, 30.0, 22.2, ZD)
box("basement", "wing_east_a", 46.0, YS + T, BASEMENT, 46.3, 24.0, ZD)
box("basement", "wing_east_b", 46.0, 25.2, BASEMENT, 46.3, 29.6, ZD)
box("basement", "wing_east_head", 46.0, 24.0, BASEMENT + 2.2, 46.3, 25.2, ZD)
for n, (a, b) in enumerate([(29.7, 33.0), (34.2, 39.6), (40.7, 43.5), (44.6, 46.3)]):
    box("basement", "wing_south_%d" % n, a, 29.3, BASEMENT, b, 29.6, ZD)
for n, (a, b) in enumerate([(33.0, 34.2), (39.6, 40.7), (43.5, 44.6)]):
    box("basement", "wing_south_head_%d" % n, a, 29.3, BASEMENT + 2.2, b, 29.6, ZD)
# Office x 46.3..52.3, door from the main hall at y 13..14.2
box("basement", "office_door_a", 46.0, YN, BASEMENT, 46.3, 13.0, ZM)
box("basement", "office_door_b", 46.0, 14.2, BASEMENT, 46.3, YS + T, ZM)
box("basement", "office_door_head", 46.0, 13.0, BASEMENT + 2.2, 46.3, 14.2, ZM)
box("basement", "office_front", 46.3, YN, BASEMENT, 52.6, YN + T, ZM)
box("basement", "office_back_a", 46.3, YS, BASEMENT, 48.0, YS + T, ZM)
box("basement", "office_back_b", 49.2, YS, BASEMENT, 52.6, YS + T, ZM)
box("basement", "office_back_head", 48.0, YS, BASEMENT + 2.2, 49.2, YS + T, ZM)
box("basement", "office_east", 52.3, YN, BASEMENT, 52.6, YS + T, ZM)
for cx in (30, 35, 40, 45):
    box("basement", "column_%d" % cx, cx - 0.2, 13.55, BASEMENT, cx + 0.2, 13.95, ZM)
for cx in (34, 42):
    box("basement", "wing_column_%d" % cx, cx - 0.2, 23.8, BASEMENT, cx + 0.2, 24.2, ZD)

# Props. Weapons check in the vestibule, slot machines, bar, roulette, card tables, dining tables, office
box("props", "weapon_check_counter", 10.1, 12.6, BASEMENT, 13.9, 13.4, BASEMENT + 1.1)
box("props", "door_guard_desk", 12.6, 17.2, BASEMENT, 13.6, 18.4, BASEMENT + 0.9)
for row_y in (9.0, 11.4, 12.2, 18.3):
    for i in range(16):
        x = 15.0 + i * 0.7
        box("props", "slot_%.1f_%d" % (row_y, i), x, row_y - 0.3, BASEMENT, x + 0.6, row_y + 0.3, BASEMENT + 1.8)
box("props", "back_bar", 30, 8.5, BASEMENT, 42, 9.1, BASEMENT + 2.0)
box("props", "bar_counter", 30, 10.2, BASEMENT, 42, 11.3, BASEMENT + 1.1)
for n, (x, y) in enumerate([(32.5, 16.8), (38.0, 16.8)]):
    box("props", "roulette_%d" % n, x - 1.4, y - 0.7, BASEMENT, x + 1.4, y + 0.7, BASEMENT + 0.85)
for n, (x, y) in enumerate([(43.5, 16.8), (43.5, 11.5), (34.5, 12.6), (40.5, 12.6), (29.5, 16.8)]):
    cylinder("props", "card_table_%d" % n, x, y, BASEMENT, BASEMENT + 0.8, 0.65)
for n, (x, y) in enumerate([(32.5, 22.5), (36.5, 22.5), (40.5, 22.5), (44.0, 22.5),
                            (32.5, 26.5), (36.5, 26.5), (40.5, 26.5), (44.0, 26.5)]):
    cylinder("props", "dining_table_%d" % n, x, y, BASEMENT, BASEMENT + 0.75, 0.55)
box("props", "office_desk", 48, 10.5, BASEMENT, 50.5, 11.7, BASEMENT + 0.8)
box("props", "office_safe", 51.3, 17.8, BASEMENT, 52.0, 18.9, BASEMENT + 1.0)


def room(name, x0, y0, x1, y1, zc, skip=(), gaps=None):
    """Rectangular room: floor, ceiling and walls inside the bounds. skip lists sides that already
    have a wall (N is the y0 side, S the y1 side, W the x0 side, E the x1 side). gaps maps a side to a
    door gap (a, b) along that wall."""
    gaps = gaps or {}
    box("basement", "floor_" + name, x0, y0, BASEMENT - 0.3, x1, y1, BASEMENT)
    box("basement", "ceiling_" + name, x0, y0, zc, x1, y1, zc + T)
    spans = {"N": (x0, y0, x1, y0 + T), "S": (x0, y1 - T, x1, y1),
             "W": (x0, y0, x0 + T, y1), "E": (x1 - T, y0, x1, y1)}
    for side, (wx0, wy0, wx1, wy1) in spans.items():
        if side in skip:
            continue
        horizontal = side in ("N", "S")
        lo, hi = (wx0, wx1) if horizontal else (wy0, wy1)
        if side in gaps:
            a, b = gaps[side]
            pieces = [(lo, a), (b, hi)]
            head = (a, b)
        else:
            pieces, head = [(lo, hi)], None
        for i, (p0, p1) in enumerate(pieces):
            if horizontal:
                box("basement", "wall_%s_%s%d" % (name, side, i), p0, wy0, BASEMENT, p1, wy1, zc)
            else:
                box("basement", "wall_%s_%s%d" % (name, side, i), wx0, p0, BASEMENT, wx1, p1, zc)
        if head:
            if horizontal:
                box("basement", "wall_%s_%s_head" % (name, side), head[0], wy0, BASEMENT + 2.2, head[1], wy1, zc)
            else:
                box("basement", "wall_%s_%s_head" % (name, side), wx0, head[0], BASEMENT + 2.2, wx1, head[1], zc)


# Internal rooms. Each opens from a hall through a door that already exists in the hall wall.
room("guard_room", 9.5, 19.3, 14.5, 23.5, ZV, skip=("N",))                       # weapons store and monitors
room("boiler_room", 20.0, 19.3, 29.7, 27.5, ZS, skip=("N", "E"))                  # real basement: boiler, pipes
room("kitchen", 30.3, 29.6, 38.0, 35.0, ZV, skip=("N",))
room("restrooms", 38.3, 29.6, 46.3, 33.5, ZV, skip=("N",))
box("basement", "restroom_partition", 42.2, 29.6, BASEMENT, 42.4, 33.5, ZV)
room("boss_room", 46.3, 19.3, 56.3, 29.6, ZD, skip=("N", "W"), gaps={"E": (24.8, 26.4)})
box("basement", "boss_north_ext", 52.6, 19.0, BASEMENT, 56.3, 19.3, ZD)

# Secret exit: behind a bookcase in the boss room, a narrow tunnel east, then stairs up into a yard shed
TY0, TY1 = 24.8, 26.4   # 1.6 m wide for a shoulder camera
box("basement", "tunnel_floor", 56.3, TY0, BASEMENT - 0.3, 66.0, TY1, BASEMENT)
box("basement", "ceiling_tunnel", 56.3, TY0 - T, BASEMENT + 2.4, 66.0, TY1 + T, BASEMENT + 2.4 + T)
box("basement", "tunnel_wall_n", 56.3, TY0 - T, BASEMENT, 66.0, TY0, BASEMENT + 2.4)
box("basement", "tunnel_wall_s", 56.3, TY1, BASEMENT, 66.0, TY1 + T, BASEMENT + 2.4)
ZSH = GROUND + 2.4
rise_t = (GROUND - BASEMENT) / 15
for i in range(15):
    box("basement", "exit_step_%02d" % i, 66.0 + run * i, TY0, BASEMENT - 0.3, 66.0 + run * (i + 1), TY1,
        BASEMENT + rise_t * (i + 1))
box("basement", "exit_landing", 70.2, TY0, -0.3, 72.5, TY1, GROUND)
box("basement", "ceiling_exit_shed", 66.0, TY0 - T, ZSH, 72.5, TY1 + T, ZSH + T)
box("basement", "exit_shed_wall_n", 66.0, TY0 - T, BASEMENT, 72.5, TY0, ZSH)
box("basement", "exit_shed_wall_s", 66.0, TY1, BASEMENT, 72.5, TY1 + T, ZSH)
box("basement", "exit_shed_door_a", 72.2, TY0, GROUND, 72.5, 25.0, ZSH)
box("basement", "exit_shed_door_b", 72.2, 26.0, GROUND, 72.5, TY1, ZSH)
box("basement", "exit_shed_door_head", 72.2, 25.0, GROUND + 2.0, 72.5, 26.0, ZSH)
# Cashier cage (chip exchange) in the west corner of the main hall
box("basement", "cashier_cage_e", 29.4, YN + T, BASEMENT, 29.6, 11.8, BASEMENT + 2.4)
box("basement", "cashier_cage_s", 27.0, 11.6, BASEMENT, 29.6, 11.8, BASEMENT + 2.4)

# Props for the new rooms
box("props", "guard_monitor_desk", 10.0, 20.0, BASEMENT, 12.6, 20.9, BASEMENT + 0.8)
box("props", "weapons_locker", 13.5, 19.7, BASEMENT, 14.2, 22.6, BASEMENT + 2.0)
cylinder("props", "boiler", 23.0, 22.5, BASEMENT, BASEMENT + 1.9, 0.6)
cylinder("props", "water_tank", 26.8, 25.0, BASEMENT, BASEMENT + 1.6, 0.5)
box("props", "ceiling_pipe_boiler", 20.3, 21.0, ZS - 0.5, 29.4, 21.15, ZS - 0.35)
box("props", "kitchen_stove", 30.6, 33.8, BASEMENT, 32.4, 34.7, BASEMENT + 0.9)
box("props", "kitchen_counter", 33.5, 33.8, BASEMENT, 37.5, 34.7, BASEMENT + 0.9)
box("props", "kitchen_fridge", 36.6, 30.0, BASEMENT, 37.6, 31.0, BASEMENT + 1.9)
box("props", "boss_desk", 50.0, 22.0, BASEMENT, 53.0, 23.2, BASEMENT + 0.8)
box("props", "boss_sofa", 47.0, 25.5, BASEMENT, 48.1, 28.3, BASEMENT + 0.85)
cylinder("props", "boss_coffee_table", 49.6, 26.9, BASEMENT, BASEMENT + 0.45, 0.45)
box("props", "boss_safe", 54.6, 27.9, BASEMENT, 55.9, 29.0, BASEMENT + 1.1)
box("props", "bookcase_secret_door", 55.4, 24.7, BASEMENT, 56.0, 26.5, BASEMENT + 2.1)
box("props", "cashier_counter", 27.2, 11.9, BASEMENT, 29.2, 12.5, BASEMENT + 1.1)


def camera(name, loc, target, lens=28):
    cam = bpy.data.cameras.new(name)
    cam.lens = lens
    ob = bpy.data.objects.new(name, cam)
    COLS["cameras"].objects.link(ob)
    ob.location = loc
    direction = Vector(target) - Vector(loc)
    ob.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    return ob


cams = [
    camera("cam_street", (-13, -11.0, GROUND + 1.7), (1.5, 7, GROUND + 1.4)),
    camera("cam_street_wide", (-19, 2.0, GROUND + 3.0), (10, 7, GROUND + 2.5), lens=24),
    camera("cam_arrival", (8.0, 3.8, GROUND + 1.7), (2.5, 7, GROUND + 1.6), lens=24),
    camera("cam_laundromat", (2.5, 7.4, GROUND + 1.6), (3.5, 17, GROUND + 1.3)),
    camera("cam_stairs", (CX1 - 0.3, 18.15, GROUND + 1.6), (FX1 + 0.5, 18.15, landing_top + 0.4)),
    camera("cam_stair_landing", (8.5, 18.6, landing_top + 1.6), (8.5, 14.2, BASEMENT + 0.9), lens=24),
    camera("cam_vestibule", (10.2, 18.2, BASEMENT + 1.6), (13.5, 14.5, BASEMENT + 1.3), lens=24),
    camera("cam_slot_hall", (14.9, 16.1, BASEMENT + 1.6), (26, 15, BASEMENT + 1.3), lens=24),
    camera("cam_main_hall", (27.5, 15.5, BASEMENT + 1.6), (40, 12, BASEMENT + 1.3), lens=24),
    camera("cam_boss_room", (47.0, 21.3, BASEMENT + 1.6), (54, 25.5, BASEMENT + 1.3), lens=24),
    camera("cam_secret_tunnel", (57.0, 25.6, BASEMENT + 1.4), (68, 25.6, BASEMENT + 1.0), lens=24),
]

# Top view and a section along the route (side view along X is not enough, so use one oblique)
top = bpy.data.cameras.new("cam_top")
top.type = "ORTHO"
top.ortho_scale = 110
top_ob = bpy.data.objects.new("cam_top", top)
COLS["cameras"].objects.link(top_ob)
top_ob.location = (24, 12, 80)
top_ob.rotation_euler = (0, 0, 0)

scene.render.engine = "BLENDER_WORKBENCH"
scene.render.resolution_x = 960
scene.render.resolution_y = 540
scene.display.shading.light = "STUDIO"
scene.display.shading.color_type = "OBJECT"
scene.display.shading.show_cavity = True
scene.display.shading.show_object_outline = True
scene.world = bpy.data.worlds.new("w")
scene.world.color = (0.05, 0.05, 0.06)
scene.view_settings.view_transform = "Standard"

# Slightly different grays per area so the zones read in renders
shades = {"street": 0.55, "laundromat": 0.75, "passage": 0.45, "basement": 0.6, "props": 0.9}
for name, g in shades.items():
    for ob in COLS[name].objects:
        ob.color = (g, g, g, 1)

for ob, c in COLOR_OVERRIDES:
    ob.color = (*c, 1)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "blockout.blend"))

for ob in cams + [top_ob]:
    scene.camera = ob
    # Hide the roof-like objects in the top view so the plan is readable
    hidden = []
    if ob.name == "cam_top":
        for n in ("above_laundromat", "block_", "awning_", "ceiling", "corridor_ceiling"):
            for o in bpy.data.objects:
                if o.name == n or o.name.startswith(n):
                    if not o.hide_render:
                        o.hide_render = True
                        hidden.append(o)
        scene.render.resolution_x = scene.render.resolution_y = 960
    else:
        scene.render.resolution_x, scene.render.resolution_y = 960, 540
    scene.render.filepath = os.path.join(OUT, ob.name + ".png")
    bpy.ops.render.render(write_still=True)
    for o in hidden:
        o.hide_render = False
print("stairs_end_y", stairs_end, "step rise", rise)
