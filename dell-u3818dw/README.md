# DELL U3818DW — 38" Curved Monitor als Assembly mit konfigurierbaren Joints

<img src="dell-u3818dw/dell_u3818dw.png" alt="DELL U3818DW assembly" width="600"/>

Build123d-Assembly (Builder-Mode + Joints) für den DELL U3818DW
(37,5" 21:9, 3800R, Blende ~894 × 378 mm, Screen-Sehne ~816 mm, VESA 100 × 100).

## Aufbau & Joints

| Part | Joint(s) | Achse / Bereich |
|---|---|---|
| `desk` (Platte 500×350×25 mit ⌀90-Loch) | `j_mount` RigidJoint | Arm fest mit der Platte verschraubt |
| `arm` (Klemmblock + Säule ⌀60 × 250) | `j_arm` RigidJoint, `j_height` LinearJoint | Z, 0–150 mm — heb/senkbar |
| `lifter` (Hub-Schlitten) | `j_lifter` RigidJoint, `j_pan` RevoluteJoint | Z, ±180° — Screen drehbar |
| `bracket` (VESA-Träger 100×100) | `j_bracket` RigidJoint, `j_tilt` RevoluteJoint | X, −20…+10° — neigbar |
| `screen` (gekrümmtes Panel 3800R) | `j_screen` RigidJoint | — |

## Pose konfigurieren

```python
POSE = {
    "height_mm": 80.0,  # Hub am Arm (0..150)
    "pan_deg": 10.0,     # Screen um Z (±180)
    "tilt_deg": -5.0,   # Neigung (−20..+10)
}
```

Alternativ: `build_monitor({"height_mm": 150, "pan_deg": 90, "tilt_deg": 10})`.
`to_export` = Compound aller Parts (F3D-Render-Ziel);
`python3 dell_u3818dw.py` exportiert Einzel-STLs + `assembly.step` nach `stl/`.
