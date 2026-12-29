# Fujitsu P27-9TQ — Monitor-Assembly mit konfigurierbaren Joints

<img src="fujitsu-p27-9tq/fujitsu_p27_9tq.png" alt="Fujitsu P27-9TQ assembly" width="600"/>

Build123d-Assembly (Builder-Mode + Joints) für den 27"-Monitor Fujitsu P27-9TQ
(Panel 613 × 365 × 45 mm, VESA 100 × 100, Fuß ⌀275 × 25 mm).

## Aufbau & Joints

| Part | Joint(s) | Achse / Bereich |
|---|---|---|
| `desk` (Referenzplatte) | `j_base_pan` RevoluteJoint | Z, ±180° — Fuß dreht sich mit Arm |
| `foot` (runder Fuß ⌀275) | `j_foot`, `j_foot_top` RigidJoint | fest am Arm |
| `arm` (Säule ⌀60 × 220) | `j_arm` RigidJoint, `j_height` LinearJoint | Z, 0–140 mm — heb/senkbar |
| `carriage` (Schlitten) | `j_carriage` RigidJoint, `j_screen_pan` RevoluteJoint | Z, ±180° — Screen drehbar |
| `bracket` (VESA-Träger) | `j_bracket` RigidJoint, `j_tilt` RevoluteJoint | X, −25…+10° — neigbar |
| `screen` (Panel) | `j_screen` RigidJoint | — |

## Pose konfigurieren

Im Skript oben das Dict `POSE` anpassen (Winkel in Grad, Höhe in mm):

```python
POSE = {
    "base_pan_deg": 15.0,    # Fuß + Arm um Z
    "height_mm": 60.0,       # Hub am Arm (0..140)
    "screen_pan_deg": -10.0, # Screen um Z
    "tilt_deg": 5.0,         # Neigung (−25..+10)
}
```

Alternativ: `build_monitor({"tilt_deg": -20, ...})` aufrufen.
`to_export` ist die Gesamt-Ansicht als Compound (F3D-Render-Ziel);
`python3 fujitsu_p27_9tq.py` exportiert Einzel-STLs + `assembly.step` nach `stl/`.
