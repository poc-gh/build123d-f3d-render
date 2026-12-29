"""Fujitsu P27-9TQ als Build123d-Assembly mit konfigurierbaren Joints.

Aufbau (von unten nach oben):
  desk      - Referenz-Tischplatte (Root)
  foot      - runder Fuß ⌀275 x 25 mm, drehbar um Z (RevoluteJoint j_base_pan)
  arm       - Arm/Säule, fest mit dem Fuß verbunden (dreht mit dem Fuß mit)
  carriage  - Höhen-Schlitten am Arm (LinearJoint j_height, heb/senkbar)
  bracket   - Screen-Träger, drehbar um Z (RevoluteJoint j_screen_pan)
  screen    - 27"-Panel 613 x 365 mm, neigbar um X (RevoluteJoint j_tilt)

Pose konfigurierbar über das Dict POSE (Winkel in Grad, Höhe in mm):
    base_pan_deg   Fuß + Arm rotieren um Z relativ zur Platte
    height_mm      Screen-Hub am Arm (0..140 mm)
    screen_pan_deg Screen rotiert um Z relativ zum Arm
    tilt_deg       Neigung des Screens (-25..+10 Grad)

`to_export` ist die Gesamt-Ansicht als Compound (Render-Ziel für F3D).
"""
from build123d import *

# ------------------------------------------------------------- Pose (konfigurierbar)
POSE = {
    "base_pan_deg": 15.0,    # Fuß dreht mit Arm um Z
    "height_mm": 60.0,       # Hub des Carriage am Arm
    "screen_pan_deg": -10.0, # Screen dreht um Z
    "tilt_deg": 5.0,         # Screen-Neigung
}

# ------------------------------------------------------------- Abmessungen P27-9TQ
FOOT_DIA, FOOT_H = 275.0, 25.0
HUB_DIA, HUB_H = 90.0, 20.0
ARM_DIA, ARM_H = 60.0, 220.0
CARRIAGE_W, CARRIAGE_D, CARRIAGE_H = 100.0, 70.0, 50.0
HEIGHT_RANGE = (0.0, 140.0)
SCREEN_W, SCREEN_H, SCREEN_D = 613.0, 365.0, 45.0
VESA = 100.0
DESK_W, DESK_D, DESK_T = 500.0, 350.0, 5.0


def build_monitor(pose=None):
    p = dict(POSE, **(pose or {}))

    with BuildPart() as desk:
        Box(DESK_W, DESK_D, DESK_T, align=(Align.CENTER, Align.CENTER, Align.MIN))

    with BuildPart() as foot:
        Cylinder(FOOT_DIA / 2, FOOT_H, align=(Align.CENTER, Align.CENTER, Align.MIN))
        Cylinder(HUB_DIA / 2, HUB_H, align=(Align.CENTER, Align.CENTER, Align.MIN)).moved(
            Location((0, 0, FOOT_H)))
        fillet(foot.edges().group_by(Axis.Z)[0], 3.0)

    with BuildPart() as arm:
        Cylinder(ARM_DIA / 2, ARM_H, align=(Align.CENTER, Align.CENTER, Align.MIN))
        Box(ARM_DIA + 30, ARM_DIA + 30, 12, align=(Align.CENTER, Align.CENTER, Align.MIN)).moved(
            Location((0, 0, ARM_H - 12)))

    with BuildPart() as carriage:
        Box(CARRIAGE_W, CARRIAGE_D, CARRIAGE_H, align=(Align.CENTER, Align.CENTER, Align.MIN))
        Box(CARRIAGE_W + 10, 20, CARRIAGE_H, align=(Align.CENTER, Align.CENTER, Align.MIN)).moved(
            Location((0, -CARRIAGE_D / 2 - 10, 0)))

    with BuildPart() as bracket:
        Box(VESA + 40, 24, 200, align=(Align.CENTER, Align.CENTER, Align.MIN))
        # VESA-Lochbild 100 x 100 auf der Rückseite
        for dx in (-VESA / 2, VESA / 2):
            for dz in (-VESA / 2, VESA / 2):
                Cylinder(2.5, 30, align=(Align.CENTER, Align.CENTER, Align.CENTER),
                         mode=Mode.SUBTRACT).moved(
                    Location((dx, -12, 100 + dz), (1, 0, 0), 90))

    with BuildPart() as screen:
        Box(SCREEN_W, SCREEN_D, SCREEN_H, align=(Align.CENTER, Align.CENTER, Align.MIN))
        # Blende/Panel auf der Front
        Box(SCREEN_W - 16, 3, SCREEN_H - 16, align=(Align.CENTER, Align.CENTER, Align.MIN)).moved(
            Location((0, SCREEN_D / 2 + 1, 0)))
        # VESA-Platte hinten
        Box(VESA, 4, VESA, align=(Align.CENTER, Align.CENTER, Align.MIN)).moved(
            Location((0, -SCREEN_D / 2 - 2, SCREEN_H / 2 - VESA / 2)))

    # -------------------------------------------------- Joints (frei -> platziert -> gebunden)
    desk.joints["j_base_pan"] = Pos(0, 0, DESK_T) * RevoluteJoint(
        "j_base_pan", axis=Axis.Z, angular_range=(-180, 180))
    foot.joints["j_foot"] = RigidJoint("j_foot", joint_location=Location((0, 0, FOOT_H)))
    foot.joints["j_foot_top"] = RigidJoint("j_foot_top",
                                           joint_location=Location((0, 0, FOOT_H + HUB_H)))
    arm.joints["j_arm"] = RigidJoint("j_arm", joint_location=Location((0, 0, 0)))
    arm.joints["j_height"] = Pos(0, 0, 40) * LinearJoint(
        "j_height", axis=Axis.Z, linear_range=HEIGHT_RANGE)
    carriage.joints["j_carriage"] = RigidJoint("j_carriage",
                                               joint_location=Location((0, 0, CARRIAGE_H / 2)))
    carriage.joints["j_screen_pan"] = Pos(0, -CARRIAGE_D / 2 - 10, CARRIAGE_H) * RevoluteJoint(
        "j_screen_pan", axis=Axis.Z, angular_range=(-180, 180))
    bracket.joints["j_bracket"] = RigidJoint("j_bracket",
                                             joint_location=Location((0, 0, 100)))
    bracket.joints["j_tilt"] = Pos(0, -12, 100) * RevoluteJoint(
        "j_tilt", axis=Axis.X, angular_range=(-25, 10))
    screen.joints["j_screen"] = RigidJoint("j_screen",
                                           joint_location=Location((0, -SCREEN_D / 2 - 2, SCREEN_H / 2)))

    # -------------------------------------------------- Kette verbinden (Pose anwenden)
    desk.joints["j_base_pan"].attach(foot.joints["j_foot"], angle=p["base_pan_deg"])
    foot.joints["j_foot_top"].attach(arm.joints["j_arm"])
    arm.joints["j_height"].attach(carriage.joints["j_carriage"], position=p["height_mm"])
    carriage.joints["j_screen_pan"].attach(bracket.joints["j_bracket"], angle=p["screen_pan_deg"])
    bracket.joints["j_tilt"].attach(screen.joints["j_screen"], angle=p["tilt_deg"])

    parts = [desk, foot, arm, carriage, bracket, screen]
    return parts, Compound([b.part for b in parts])


_parts, to_export = build_monitor(POSE)

if __name__ == "__main__":
    import os
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "stl")
    os.makedirs(out, exist_ok=True)
    for b in _parts:
        export_stl(b.part, os.path.join(out, f"{b.part.label or 'part'}.stl"))
    export_step(to_export, os.path.join(out, "assembly.step"))
    bb = to_export.bounding_box()
    print(f"Assembly: {bb.size.X:.0f} x {bb.size.Y:.0f} x {bb.size.Z:.0f} mm -> {out}")
