# 17 cm Ruler

![17 cm ruler with a millimeter scale and cut-through name](ruler.png)

Parametric build123d model with a 170 mm scale and 5 mm of additional material at both scale ends. All dimensions are in millimeters.

## Geometry

- Overall dimensions: 180 × 30 × 2 mm
- Scale length: 170 mm in 1 mm increments
- End margins: 5 mm at both scale ends
- Outer corners: 1 mm radius on the four vertical corners
- Tick lengths: 3 mm, 5 mm at half centimeters, and 8 mm at whole centimeters
- Labels: 17 down to 0 from left to right in whole-centimeter increments
- Engraving depth for ticks and labels: 0.75 mm
- Text rotation: name and labels are rotated 180° around their own centers
- Construction: one `Compound` containing two connected `Part` objects, split at z = 1 mm
- Lower part: 1 mm thick, `plastics.petg(color="black")`
- Upper part: 1 mm thick, `plastics.petg(color="white")`
- Name: `Name` by default, cut through both parts
- Stencil bridges: 0.8 mm wide to keep enclosed letter islands connected to the body

The scale is located along the lower long edge of the top face. The name is positioned above it on the large face.

## Change the Name

Modify the final assignment in `ruler.py`:

```python
to_export = build_ruler(RulerConfig(name_text="John Doe"))
```

Additional parameters for material thickness, engraving depth, tick widths, corner radius, text rotation, and font size are available in `RulerConfig`. The default font is DejaVu Sans at `/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf`; change it with `RulerConfig(font_path=...)`.

## Tests

Run the automatic tests from the repository root:

```bash
python -m unittest discover -s ruler-17cm/tests -v
```

The tests cover dimensions, end margins, corner radii, scale positions, reversed label order, engraving depth, text rotation, through-openings, compound structure, part materials, and connected stencil geometry. The CI workflow runs the same tests before rendering.

## Rendering and Exports

The GitHub workflow executes `ruler.py`, temporarily exports `to_export` as STEP, and automatically generates `ruler.png`.

To create local STEP and STL files in the same directory:

```bash
python ruler-17cm/ruler.py
```
