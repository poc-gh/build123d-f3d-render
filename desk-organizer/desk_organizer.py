"""Schreibtisch-Organizer als Unterbau für zwei Monitore (Build123d, Builder-Mode).

Layout auf der Schreibtischplatte 1800 x 900 x 25 mm (3 Löcher ⌀90 mm bei
X=450/900/1350, Y=20):
  - links: stapelbare DIN-A4-Papierfächer
  - Mitte: 38" Curved (Dell U3818DW) am Arm durch das mittlere Plattenloch
  - daneben: 27" (Fujitsu P27-9TQ) auf ⌀275-mm-Fuß im Nest
  - rechts: 14" Laptop im vertikalen Ständer
  - darunter: eine Reihe Schubladen mit grid-finity-Inlay
  - Deckplatte mit Einzügen: Lampe ⌀70x10, Mikrofon 100x100x8 + USB-C,
    USB-C-Dock 160x96x10 + Kabelschlitz

Max. Druckmaß je Teil 238 x 256 mm -> Zellenraster 8 x 3 à 225 x 200 x 120 mm.

Dieses Skript ist self-contained: `to_export` ist die Gesamt-Ansicht (Render).
 lokal mit `python3 desk_organizer.py` werden alle STL-Einzelteile exportiert.
"""
import os
from build123d import *

# ------------------------------------------------------------------ config
DESK_X, DESK_Y, DESK_Z = 1800.0, 900.0, 25.0
HOLE_DIA, HOLE_Y = 90.0, 20.0
HOLE_XS = (450.0, 900.0, 1350.0)
CENTER_HOLE_X = 900.0

ORG_X, ORG_Y, ORG_Z = DESK_X, 600.0, 120.0   # 12 cm Bauhöhe
WALL, BOTTOM_T, TOP_T = 4.0, 5.0, 10.0
COL_W, N_COLS = 225.0, 8
ROW_D, N_ROWS = 200.0, 3
MAX_PRINT_X, MAX_PRINT_Y = 238.0, 256.0

MON27_FOOT_DIA = 275.0
MON27_FOOT_X, MON27_FOOT_Y = 560.0, 120.0
LAPTOP_STAND_X, LAPTOP_STAND_Y = 1560.0, 140.0

A4_W, A4_D = 210.0, 297.0
TRAY_WALL, TRAY_H = 5.0, 45.0
TRAY_TOWER_X, TRAY_TOWER_Y = 115.0, 120.0

LIGHT_DIA, LIGHT_RECESS, LIGHT_X, LIGHT_Y = 70.0, 10.0, 720.0, 60.0
MIC_SIZE, MIC_RECESS, MIC_CORNER_R, MIC_USB_DIA = 100.0, 8.0, 12.0, 8.0
MIC_X, MIC_Y = 1140.0, 60.0
DOCK_W, DOCK_D, DOCK_SLOT_W, DOCK_SLOT_H = 160.0, 96.0, 30.0, 8.0
DOCK_X, DOCK_Y = 1500.0, 60.0

DRAWER_CLEAR, DRAWER_H, FRONT_T = 2.0, 100.0, 5.0
HANDLE_W, HANDLE_H, HANDLE_DEPTH = 80.0, 12.0, 6.0
GRID_PITCH, GRID_WALL, GRID_H = 25.0, 1.5, 30.0
PIN_DIA, PIN_OFFSET = 6.0, 15.0
CABLE_HOLE_DIA = 40.0


# ------------------------------------------------------------------ helpers
def _cyl(x, y, dia, z0, z1):
    return Cylinder(dia / 2, z1 - z0, align=(Align.CENTER, Align.CENTER, Align.MIN)).moved(
        Location((x, y, z0)))


def _box(x0, x1, y0, y1, z0, z1):
    return Box(x1 - x0, y1 - y0, z1 - z0,
               align=(Align.CENTER, Align.CENTER, Align.MIN)).moved(
        Location(((x0 + x1) / 2, (y0 + y1) / 2, z0)))


# ------------------------------------------------------------------ features (global)
def all_cutters():
    out = [_cyl(CENTER_HOLE_X, HOLE_Y, HOLE_DIA + 6, 0, ORG_Z)]          # Armkanal
    for x in HOLE_XS:
        if x != CENTER_HOLE_X:
            out.append(_cyl(x, HOLE_Y, CABLE_HOLE_DIA, 0, ORG_Z))          # Kabel
    out.append(_cyl(LIGHT_X, LIGHT_Y, LIGHT_DIA, ORG_Z - LIGHT_RECESS, ORG_Z + 1))
    # Mikrofon-Tasche (gerundet) + USB-C-Loch
    with BuildPart() as bp:
        with BuildSketch(Plane.XY.offset(ORG_Z - MIC_RECESS)) as sk:
            Rectangle(MIC_SIZE, MIC_SIZE)
            fillet(sk.vertices(), MIC_CORNER_R)
        extrude(amount=MIC_RECESS + 1)
    out.append(bp.part.moved(Location((MIC_X, MIC_Y, 0))))
    out.append(_cyl(MIC_X, MIC_Y - MIC_SIZE / 2 + 4, MIC_USB_DIA,
                    ORG_Z - TOP_T - 10, ORG_Z + 1))
    out += [_box(DOCK_X - DOCK_W / 2, DOCK_X + DOCK_W / 2,
                 DOCK_Y - DOCK_D / 2, DOCK_Y + DOCK_D / 2, ORG_Z - 10, ORG_Z + 1),
            _box(DOCK_X - DOCK_SLOT_W / 2, DOCK_X + DOCK_SLOT_W / 2,
                 DOCK_Y - DOCK_D / 2, DOCK_Y - DOCK_D / 2 + DOCK_SLOT_H, ORG_Z - 10, ORG_Z + 1)]
    out.append(_cyl(MON27_FOOT_X, MON27_FOOT_Y, MON27_FOOT_DIA + 10, ORG_Z - 5, ORG_Z + 1))
    return out


# ------------------------------------------------------------------ cell
def _base_cell():
    outer = Box(COL_W, ROW_D, ORG_Z, align=(Align.MIN, Align.MIN, Align.MIN))
    inner = Box(COL_W - 2 * WALL, ROW_D - WALL, ORG_Z - BOTTOM_T - TOP_T,
                align=(Align.MIN, Align.MIN, Align.MIN)).moved(Location((WALL, WALL, BOTTOM_T)))
    return outer - inner


def _pin_holes():
    holes = []
    z = BOTTOM_T + 20
    for y in (PIN_OFFSET, ROW_D - PIN_OFFSET):
        for x in (-1, COL_W + 1):
            holes.append(Cylinder(PIN_DIA / 2, WALL + 2,
                                  align=(Align.CENTER, Align.CENTER, Align.CENTER))
                         .moved(Location((x, y, z), (0, 1, 0), 90)))
    for x in (PIN_OFFSET, COL_W - PIN_OFFSET):
        holes.append(Cylinder(PIN_DIA / 2, WALL + 2,
                              align=(Align.CENTER, Align.CENTER, Align.CENTER))
                     .moved(Location((x, -1, z), (1, 0, 0), 90)))
    for x in (PIN_OFFSET, COL_W - PIN_OFFSET):
        for y in (PIN_OFFSET, ROW_D - PIN_OFFSET):
            holes.append(Cylinder(PIN_DIA / 2, BOTTOM_T + TOP_T + 4,
                                  align=(Align.CENTER, Align.CENTER, Align.MIN))
                         .moved(Location((x, y, -2))))
    return holes


def make_cell(col, row):
    part = _base_cell()
    ox, oy = col * COL_W, row * ROW_D
    for c in all_cutters():
        part = part - c.moved(Location((-ox, -oy, 0)))
    for h in _pin_holes():
        part = part - h
    return part


# ------------------------------------------------------------------ drawer
def _drawer_dims():
    return (COL_W - 2 * WALL - 2 * DRAWER_CLEAR,
            ROW_D - WALL - FRONT_T - 2 * DRAWER_CLEAR,
            DRAWER_H)


def make_drawer():
    w, d, h = _drawer_dims()
    wall = 3.0
    body = Box(w, d, h, align=(Align.MIN, Align.MIN, Align.MIN)) - \
        Box(w - 2 * wall, d - wall, h - wall, align=(Align.MIN, Align.MIN, Align.MIN)).moved(
            Location((wall, wall, wall)))
    front = Box(w + 2 * WALL, FRONT_T, h, align=(Align.MIN, Align.MIN, Align.MIN)).moved(
        Location((-WALL, -FRONT_T, 0)))
    with BuildPart() as grip:
        with BuildSketch(Plane.XZ.offset(-FRONT_T - 0.5)) as sk:
            Rectangle(HANDLE_W, HANDLE_H)
            fillet(sk.vertices(), HANDLE_H / 2)
        extrude(amount=-HANDLE_DEPTH)
    return body + front - grip.part.moved(Location((w / 2 + WALL, 0, h / 2)))


def make_inlay():
    w, d, _ = _drawer_dims()
    iw, id_ = w - 8.0, d - 8.0
    base = Box(iw, id_, 2.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    walls = None
    for i in range(1, int(iw // GRID_PITCH)):
        p = Box(GRID_WALL, id_, GRID_H, align=(Align.CENTER, Align.CENTER, Align.MIN)).moved(
            Location((-iw / 2 + i * GRID_PITCH, 0, 2.0)))
        walls = p if walls is None else walls + p
    for j in range(1, int(id_ // GRID_PITCH)):
        p = Box(iw, GRID_WALL, GRID_H, align=(Align.CENTER, Align.CENTER, Align.MIN)).moved(
            Location((0, -id_ / 2 + j * GRID_PITCH, 2.0)))
        walls = p if walls is None else walls + p
    return base + walls


# ------------------------------------------------------------------ paper tray (2 halves)
TRAY_OUT_W = A4_W + 2 * TRAY_WALL + 4.0
TRAY_OUT_D = A4_D + 2 * TRAY_WALL + 4.0
HALF_D = TRAY_OUT_D / 2
POST_DIA, POST_H = 8.0, 5.0


def _tray_half(sign):
    w, d, h, wall = TRAY_OUT_W, HALF_D, TRAY_H, TRAY_WALL
    part = Box(w, d, h, align=(Align.CENTER, Align.MIN, Align.MIN)) - \
        Box(w - 2 * wall, d - wall, h - wall, align=(Align.CENTER, Align.MIN, Align.MIN)).moved(
            Location((0, wall, wall)))
    y_edge = 0.0 if sign < 0 else d
    for x in (-w / 4, w / 4):
        part = part - Cylinder(POST_DIA / 2 + 0.5, wall + 2,
                               align=(Align.CENTER, Align.CENTER, Align.CENTER)).moved(
            Location((x, y_edge, h / 2), (1, 0, 0), 90))
    for x in (-w / 4, w / 4):
        for yy in (wall + 4, d - wall - 4):
            part = part + Cylinder(POST_DIA / 2, POST_H,
                                   align=(Align.CENTER, Align.CENTER, Align.MIN)).moved(
                Location((x, yy, h)))
            part = part - Cylinder(POST_DIA / 2 + 0.5, wall + 2,
                                   align=(Align.CENTER, Align.CENTER, Align.MIN)).moved(
                Location((x, yy, -2)))
    return part


def make_tray_front():
    part = _tray_half(-1)
    with BuildPart() as grip:
        with BuildSketch(Plane.XZ.offset(0)) as sk:
            Rectangle(60, 10)
            fillet(sk.vertices(), 5)
        extrude(amount=-TRAY_WALL - 1)
    return part - grip.part.moved(Location((0, 0, TRAY_H / 2)))


def make_tray_back():
    return _tray_half(+1)


# ------------------------------------------------------------------ laptop stand
BASE_W, BASE_D, BASE_T = 300.0, 220.0, 8.0
CHEEK_T, CHEEK_H, SLOT_W = 8.0, 230.0, 6.0


def make_base_half(side):
    w = BASE_W / 2
    part = Box(w, BASE_D, BASE_T, align=(Align.CENTER, Align.CENTER, Align.MIN))
    for yy in (BASE_D / 4, 3 * BASE_D / 4):
        part = part - Cylinder(3.0, BASE_T + 2,
                               align=(Align.CENTER, Align.CENTER, Align.MIN)).moved(
            Location((0, yy, -1)))
    x_w = side * (BASE_W / 2 - CHEEK_T / 2)
    return part - Box(CHEEK_T + 2, BASE_D - 40, BASE_T + 2,
                      align=(Align.CENTER, Align.CENTER, Align.MIN)).moved(
        Location((x_w, BASE_D / 2, -1)))


def make_cheek(side):
    part = Box(CHEEK_T, BASE_D, CHEEK_H, align=(Align.CENTER, Align.MIN, Align.MIN))
    part = part - Box(SLOT_W, BASE_D - 30, CHEEK_H - 40,
                      align=(Align.CENTER, Align.MIN, Align.MIN)).moved(
        Location((-side * (SLOT_W / 2 + 0.5), 15, 30)))
    return part + Box(CHEEK_T + 20, 30, 8, align=(Align.CENTER, Align.MIN, Align.MIN)).moved(
        Location((-side * 10, 15, 22)))


# ------------------------------------------------------------------ assembly (render target)
def build_assembly():
    assy = None
    for col in range(N_COLS):
        for row in range(N_ROWS):
            p = make_cell(col, row).moved(Location((col * COL_W, row * ROW_D, 0)))
            assy = p if assy is None else assy + p
    for col in range(N_COLS):                                   # Schubladen
        for row in range(N_ROWS):
            d = make_drawer().moved(Location((col * COL_W + WALL + DRAWER_CLEAR,
                                              row * ROW_D + ROW_D - FRONT_T, BOTTOM_T)))
            assy = assy + d
    for i in range(4):                                          # 4 Papierfächer links
        z = ORG_Z + i * (TRAY_H + 1)
        assy = assy + make_tray_back().moved(Location((TRAY_TOWER_X, TRAY_TOWER_Y, z)))
        assy = assy + make_tray_front().moved(
            Location((TRAY_TOWER_X, TRAY_TOWER_Y + A4_D / 2 + 8, z)))
    assy = assy + make_base_half(-1).moved(Location((LAPTOP_STAND_X - 150, LAPTOP_STAND_Y, ORG_Z)))
    assy = assy + make_base_half(1).moved(Location((LAPTOP_STAND_X, LAPTOP_STAND_Y, ORG_Z)))
    assy = assy + make_cheek(-1).moved(
        Location((LAPTOP_STAND_X - 150 + 4, LAPTOP_STAND_Y, ORG_Z + 8)))
    assy = assy + make_cheek(1).moved(
        Location((LAPTOP_STAND_X + 150 - 4 - 8, LAPTOP_STAND_Y, ORG_Z + 8)))
    return assy


to_export = build_assembly()


# ------------------------------------------------------------------ local STL export
if __name__ == "__main__":
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "stl")
    os.makedirs(out, exist_ok=True)
    n = 0
    for col in range(N_COLS):
        for row in range(N_ROWS):
            p = make_cell(col, row)
            bb = p.bounding_box()
            assert bb.size.X <= MAX_PRINT_X + .5 and bb.size.Y <= MAX_PRINT_Y + .5
            export_stl(p, os.path.join(out, f"cell_c{col}_r{row}.stl"))
            n += 1
    export_stl(make_drawer(), os.path.join(out, "drawer.stl"))
    export_stl(make_inlay(), os.path.join(out, "inlay.stl"))
    export_stl(make_tray_front(), os.path.join(out, "tray_front.stl"))
    export_stl(make_tray_back(), os.path.join(out, "tray_back.stl"))
    for side, nm in ((-1, "left"), (1, "right")):
        export_stl(make_base_half(side), os.path.join(out, f"stand_base_{nm}.stl"))
        export_stl(make_cheek(side), os.path.join(out, f"stand_cheek_{nm}.stl"))
    export_step(to_export, os.path.join(out, "assembly.step"))
    print(f"Fertig: {n} Zellen + Zubehör -> {out}")
