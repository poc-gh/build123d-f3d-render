"""DELL U3818DW (38" Curved, 21:9, 3800R) als Build123d-Assembly mit Joints.

Aufbau:
  desk    - Tischplatte 500 x 350 x 25 mm mit ⌀90-mm-Loch (Arm-Durchlass)
  arm     - durch die Platte geklemmter Arm (fest mit der Platte verbunden),
            Säule mit LinearJoint j_height (heb/senkbar)
  lifter  - Hub-Schlitten am Arm, RevoluteJoint j_pan (Screen drehbar um Z)
  bracket - VESA-100x100-Träger, RevoluteJoint j_tilt (neigbar um X)
  screen  - gekrümmtes Panel 3800R (Blende 894 mm + Screen 816 mm Sehne)

Pose konfigurierbar über POSE (Winkel in Grad, Höhe in mm):
    height_mm  Hub am Arm (0..150)
    pan_deg    Screen dreht um Z relativ zum Arm (±180)
    tilt_deg   Neigung des Screens (−20..+10)

`to_export` = Compound aller Parts (Render-Ziel für F3D).
"""
from build123d import *

# ------------------------------------------------------------- Pose (konfigurierbar)
POSE = {
    "height_mm": 80.0,   # Hub am Arm
    "pan_deg": 10.0,     # Screen um Z
    "tilt_deg": -5.0,    # Neigung
}

# ------------------------------------------------------------- Abmessungen
DESK_W, DESK_D, DESK_T = 500.0, 350.0, 25.0
HOLE_DIA = 90.0
ARM_CLAMP = 120.0
ARM_DIA, ARM_H = 60.0, 250.0
HEIGHT_RANGE = (0.0, 150.0)
VESA = 100.0
# 37.5" 21:9: Screen-Sehne ~816 mm, Blende ~894 mm, Krümmung 3800R
BEZEL_CHORD, BEZEL_H, BEZEL_R = 894.0, 378.0, 3830.0
SCREEN_CHORD, SCREEN_H, SCREEN_R = 816.0, 346.0, 3800.0


def build_monitor(pose=None):
    p = dict(POSE, **(pose or {}))

    with BuildPart() as desk:
        Box(DESK_W, DESK_D, DESK_T, align=(Align.CENTER, Align.CENTER, Align.MIN))
        Cylinder(HOLE_DIA / 2, DESK_T + 2, align=(Align.CENTER, Align.CENTER, Align.MIN),
                 mode=Mode.SUBTRACT)

    with BuildPart() as arm:
        Box(ARM_CLAMP, ARM_CLAMP, 30, align=(Align.CENTER, Align.CENTER, Align.MIN)).moved(
            Location((0, 0, -30)))
        Cylinder(ARM_DIA / 2, ARM_H, align=(Align.CENTER, Align.CENTER, Align.MIN))

    with BuildPart() as lifter:
        Box(80, 60, 40, align=(Align.CENTER, Align.CENTER, Align.MIN))

    with BuildPart() as bracket:
        Box(VESA + 40, 12, VESA + 40, align=(Align.CENTER, Align.CENTER, Align.MIN))
        for dx in (-VESA / 2, VESA / 2):
            for dz in (-VESA / 2, VESA / 2):
                Cylinder(2.5, 20, align=(Align.CENTER, Align.CENTER, Align.CENTER),
                         mode=Mode.SUBTRACT).moved(
                    Location((dx, -6, VESA / 2 + 20 + dz), (1, 0, 0), 90))

    with BuildPart() as screen:
        with BuildSketch(Plane.XY.offset(-BEZEL_H / 2)) as sk:
            with BuildLine() as ln:
                RadiusArc((-BEZEL_CHORD / 2, -14), (BEZEL_CHORD / 2, -14), BEZEL_R)
                Line((BEZEL_CHORD / 2, -14), (-BEZEL_CHORD / 2, -14))
            make_face()
        extrude(amount=BEZEL_H)
        with BuildSketch(Plane.XY.offset(-SCREEN_H / 2 + 16)) as sk2:
            with BuildLine() as ln2:
                RadiusArc((-SCREEN_CHORD / 2, 2), (SCREEN_CHORD / 2, 2), SCREEN_R)
                Line((SCREEN_CHORD / 2, 2), (-SCREEN_CHORD / 2, 2))
            make_face()
        extrude(amount=SCREEN_H)

    # -------------------------------------------------- Joints
    desk.joints["j_mount"] = RigidJoint("j_mount", joint_location=Location((0, 0, DESK_T)))
    arm.joints["j_arm"] = RigidJoint("j_arm", joint_location=Location((0, 0, 0)))
    arm.joints["j_height"] = Pos(0, 0, 40) * LinearJoint(
        "j_height", axis=Axis.Z, linear_range=HEIGHT_RANGE)
    lifter.joints["j_lifter"] = RigidJoint("j_lifter",
                                            joint_location=Location((0, 0, 20)))
    lifter.joints["j_pan"] = Pos(0, 0, 40) * RevoluteJoint(
        "j_pan", axis=Axis.Z, angular_range=(-180, 180))
    bracket.joints["j_bracket"] = RigidJoint("j_bracket",
                                              joint_location=Location((0, 0, VESA / 2 + 20)))
    bracket.joints["j_tilt"] = Pos(0, -6, VESA / 2 + 20) * RevoluteJoint(
        "j_tilt", axis=Axis.X, angular_range=(-20, 10))
    screen.joints["j_screen"] = RigidJoint(
        "j_screen", joint_location=Location((0, -14, 0)))

    # -------------------------------------------------- Kette verbinden (Pose anwenden)
    desk.joints["j_mount"].attach(arm.joints["j_arm"])
    arm.joints["j_height"].attach(lifter.joints["j_lifter"], position=p["height_mm"])
    lifter.joints["j_pan"].attach(bracket.joints["j_bracket"], angle=p["pan_deg"])
    bracket.joints["j_tilt"].attach(screen.joints["j_screen"], angle=p["tilt_deg"])

    parts = [desk, arm, lifter, bracket, screen]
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
