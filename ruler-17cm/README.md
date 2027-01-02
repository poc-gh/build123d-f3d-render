# 17 cm Ruler

![17 cm ruler with bold scale and two-color lettering](ruler.png)

Parametric build123d model with a 170 mm scale and 5 mm of additional material at both scale ends. All dimensions are in millimeters.

## Geometry

- Overall dimensions: 180 × 30 × 2 mm
- Scale length: 170 mm in 1 mm increments
- End margins: 5 mm at both scale ends
- Outer corners: 1 mm radius on the four vertical corners
- Tick lengths: 3 mm, 5 mm at half centimeters, and 8 mm at whole centimeters
- Labels: 17 down to 0 from left to right in whole-centimeter increments
- Cutout depth: 0.75 mm
- Font: DejaVu Sans Bold for labels and name
- Text rotation: name and labels are rotated 180° around their own centers
- Construction: builder mode with `BuildPart` and `BuildSketch`
- Assembly: one `Compound` containing exactly two `Part` objects
- Part interface: z = 1.25 mm, exactly at the bottom of all cutouts
- Lower part: closed 1.25 mm black background, `plastics.petg(color="black")`
- Upper part: 0.75 mm white layer, `plastics.petg(color="white")`
- Cutouts: ticks, labels, and name pass through the white upper part only
- Visible lettering: the closed black lower part shows through every upper cutout and forms the line and text color

The upper `Part` can contain multiple solids where enclosed letter shapes are separated by cutouts. These solids remain grouped in the single white `Part` and are supported by the continuous black lower `Part`.

The scale is located along the lower long edge of the top face. The name is positioned above it on the large face.

## Change the Name

Modify the final assignment in `ruler.py`:

```python
to_export = build_ruler(RulerConfig(name_text="John Doe"))
```

Additional parameters for material thickness, engraving depth, tick widths, corner radius, text rotation, and font size are available in `RulerConfig`. The default font is DejaVu Sans Bold at `/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf`; change it with `RulerConfig(font_path=...)`.

## Tests

Run the automatic tests from the repository root:

```bash
python -m unittest discover -s ruler-17cm/tests -v
```

The 20 tests cover dimensions, end margins, corner radii, scale positions, reversed label order, bold font geometry, text rotation, exact part boundaries, closed black background, visible cutouts, compound structure, part materials, and STEP color preservation. The CI workflow runs the same tests before rendering.

## Rendering and Exports

The GitHub workflow executes `ruler.py`, temporarily exports `to_export` as STEP, and automatically generates `ruler.png`.

To create local STEP and STL files in the same directory:

```bash
python ruler-17cm/ruler.py
```
