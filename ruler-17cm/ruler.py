import math
from dataclasses import dataclass
from pathlib import Path

from build123d import (
    Align,
    Axis,
    Box,
    Compound,
    Keep,
    Part,
    Plane,
    Pos,
    Rot,
    Shape,
    Text,
    export_step,
    export_stl,
    extrude,
    fillet,
)
from bd_materials import plastics

DEFAULT_FONT_PATH = Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")
CUT_OVERSHOOT = 0.5


@dataclass(frozen=True)
class RulerConfig:
    scale_length: float = 170.0
    end_margin: float = 5.0
    width: float = 30.0
    thickness: float = 2.0
    engraving_depth: float = 0.75
    corner_radius: float = 1.0
    name_text: str = "Name"
    font_path: Path = DEFAULT_FONT_PATH
    tick_width: float = 0.35
    millimeter_tick_length: float = 3.0
    half_centimeter_tick_length: float = 5.0
    centimeter_tick_length: float = 8.0
    label_font_size: float = 4.0
    name_font_size: float = 9.0
    name_y: float = 5.0
    text_rotation: float = 180.0
    stencil_bridge_width: float = 0.8
    stencil_bridge_embed: float = 0.8

    @property
    def length(self) -> float:
        return self.scale_length + 2 * self.end_margin

    def validate(self) -> None:
        if self.scale_length != 170.0:
            raise ValueError("Scale length must be exactly 170 mm.")
        if self.end_margin < 0:
            raise ValueError("End margin cannot be negative.")
        if self.width <= 0 or self.thickness <= 0:
            raise ValueError("Width and thickness must be positive.")
        if not 0 < self.engraving_depth < self.thickness:
            raise ValueError("Engraving depth must be between zero and the thickness.")
        if not 0 <= self.corner_radius < self.width / 2:
            raise ValueError("Corner radius must be nonnegative and less than half the width.")
        if not self.name_text.strip():
            raise ValueError("Name cannot be empty.")
        if not self.font_path.is_file():
            raise ValueError(f"Font file not found: {self.font_path}")
        if self.tick_width <= 0:
            raise ValueError("Tick width must be positive.")
        if not (
            0
            < self.millimeter_tick_length
            < self.half_centimeter_tick_length
            < self.centimeter_tick_length
        ):
            raise ValueError("Tick lengths must be positive and increasing.")
        if self.centimeter_tick_length + self.label_font_size * 1.5 >= self.width / 2:
            raise ValueError("Scale is too large for the selected ruler width.")
        if self.stencil_bridge_width <= 0 or self.stencil_bridge_embed <= 0:
            raise ValueError("Stencil bridge width and embed must be positive.")


def base_body(config: RulerConfig) -> Shape:
    body = Box(
        config.length,
        config.width,
        config.thickness,
        align=(Align.CENTER, Align.CENTER, Align.MIN),
    )
    if config.corner_radius > 0:
        body = fillet(body.edges().filter_by(Axis.Z), config.corner_radius)
    return body


def text_cutter(
    text: str,
    font_size: float,
    height: float,
    z: float,
    config: RulerConfig,
) -> Shape:
    sketch = Text(
        text,
        font_size=font_size,
        font_path=str(config.font_path),
        align=(Align.CENTER, Align.CENTER),
    )
    return Pos(0, 0, z) * extrude(sketch, amount=height)


def rotate_around_z_center(shape: Shape, angle: float) -> Shape:
    if angle % 360 == 0:
        return shape
    bounds = shape.bounding_box()
    center_x = (bounds.min.X + bounds.max.X) / 2
    center_y = (bounds.min.Y + bounds.max.Y) / 2
    return (
        Pos(center_x, center_y, 0)
        * Rot(0, 0, angle)
        * Pos(-center_x, -center_y, 0)
        * shape
    )


def tick_cutters(config: RulerConfig) -> list[Shape]:
    cutters = []
    scale_start_x = -config.scale_length / 2
    scale_edge_y = -config.width / 2
    cutter_z = config.thickness - config.engraving_depth
    cutter_height = config.engraving_depth + CUT_OVERSHOOT

    for millimeter in range(int(config.scale_length) + 1):
        if millimeter % 10 == 0:
            tick_length = config.centimeter_tick_length
        elif millimeter % 5 == 0:
            tick_length = config.half_centimeter_tick_length
        else:
            tick_length = config.millimeter_tick_length

        x = scale_start_x + millimeter
        y = scale_edge_y + (tick_length - CUT_OVERSHOOT) / 2
        cutter = Pos(x, y, cutter_z) * Box(
            config.tick_width,
            tick_length + CUT_OVERSHOOT,
            cutter_height,
            align=(Align.CENTER, Align.CENTER, Align.MIN),
        )
        cutters.append(cutter)

    return cutters


def label_number(config: RulerConfig, scale_position: int) -> int:
    return int(config.scale_length / 10) - scale_position


def label_cutters(config: RulerConfig) -> list[Shape]:
    cutters = []
    scale_start_x = -config.scale_length / 2
    label_y = (
        -config.width / 2
        + config.centimeter_tick_length
        + config.label_font_size * 0.75
    )
    cutter_z = config.thickness - config.engraving_depth
    cutter_height = config.engraving_depth + CUT_OVERSHOOT
    last_centimeter = int(config.scale_length / 10)
    body_start_x = -config.length / 2
    body_end_x = config.length / 2
    edge_margin = 0.8

    for centimeter in range(last_centimeter + 1):
        x = scale_start_x + centimeter * 10
        label = text_cutter(
            str(label_number(config, centimeter)),
            config.label_font_size,
            cutter_height,
            cutter_z,
            config,
        )
        label = Pos(x, label_y, 0) * label
        label = rotate_around_z_center(label, config.text_rotation)
        bounds = label.bounding_box()

        if bounds.min.X < body_start_x + edge_margin:
            label = Pos(body_start_x + edge_margin - bounds.min.X, 0, 0) * label
        elif bounds.max.X > body_end_x - edge_margin:
            label = Pos(body_end_x - edge_margin - bounds.max.X, 0, 0) * label

        cutters.append(label)

    return cutters


def name_cutter(config: RulerConfig) -> Shape:
    cutter = text_cutter(
        config.name_text,
        config.name_font_size,
        config.thickness + 2 * CUT_OVERSHOOT,
        -CUT_OVERSHOOT,
        config,
    )
    cutter = Pos(0, config.name_y, 0) * cutter
    cutter = rotate_around_z_center(cutter, config.text_rotation)
    bounds = cutter.bounding_box()
    margin = 2.0

    if (
        bounds.min.X < -config.length / 2 + margin
        or bounds.max.X > config.length / 2 - margin
    ):
        raise ValueError("Name is too wide for the ruler.")
    if (
        bounds.min.Y
        <= -config.width / 2 + config.centimeter_tick_length + config.label_font_size
    ):
        raise ValueError("Name overlaps the scale.")
    if bounds.max.Y >= config.width / 2 - margin:
        raise ValueError("Name is too tall for the ruler width.")

    return cutter


def connect_text_islands(ruler: Shape, config: RulerConfig) -> Shape:
    solids = sorted(ruler.solids(), key=lambda solid: solid.volume, reverse=True)
    if len(solids) == 1:
        return ruler

    main = solids[0]
    bridges = []
    for island in solids[1:]:
        distance, on_main, on_island = main.distance_to_with_closest_points(island)
        delta_x = on_main.X - on_island.X
        delta_y = on_main.Y - on_island.Y
        angle = math.degrees(math.atan2(delta_y, delta_x))
        midpoint_x = (on_main.X + on_island.X) / 2
        midpoint_y = (on_main.Y + on_island.Y) / 2
        bridge_length = distance + 2 * config.stencil_bridge_embed
        bridge = (
            Pos(midpoint_x, midpoint_y, 0)
            * Rot(0, 0, angle)
            * Box(
                bridge_length,
                config.stencil_bridge_width,
                config.thickness,
                align=(Align.CENTER, Align.CENTER, Align.MIN),
            )
        )
        bridges.append(bridge)

    return ruler.fuse(*bridges).clean()


def build_ruler_solid(config: RulerConfig = RulerConfig()) -> Shape:
    config.validate()
    body = base_body(config)
    cutters = [
        *tick_cutters(config),
        *label_cutters(config),
        name_cutter(config),
    ]
    ruler = body.cut(*cutters).clean()
    ruler = connect_text_islands(ruler, config)

    if not ruler.is_valid:
        raise RuntimeError("Generated ruler is geometrically invalid.")
    if len(ruler.solids()) != 1:
        raise RuntimeError("Ruler must contain exactly one connected solid.")

    bounds = ruler.bounding_box()
    expected_size = (config.length, config.width, config.thickness)
    actual_size = (bounds.size.X, bounds.size.Y, bounds.size.Z)
    if any(
        abs(actual - expected) > 1e-6
        for actual, expected in zip(actual_size, expected_size)
    ):
        raise RuntimeError("Text bridges changed the outer dimensions.")

    return ruler


def build_ruler(config: RulerConfig = RulerConfig()) -> Compound:
    solid = build_ruler_solid(config).solids()[0]
    split_z = config.thickness / 2
    pieces = solid.split(Plane.XY.offset(split_z), keep=Keep.ALL)
    if len(pieces) != 2 or any(len(piece.solids()) != 1 for piece in pieces):
        raise RuntimeError("Ruler split must produce exactly two connected parts.")

    pieces = sorted(pieces, key=lambda piece: piece.bounding_box().min.Z)
    lower_part = Part(
        pieces[0].wrapped,
        material=plastics.petg(color="black"),
    )
    upper_part = Part(
        pieces[1].wrapped,
        material=plastics.petg(color="white"),
    )
    compound = Compound(children=[lower_part, upper_part])
    if not compound.is_valid:
        raise RuntimeError("Generated two-part compound is geometrically invalid.")
    return compound


to_export = build_ruler()


def main() -> None:
    output_dir = Path(__file__).resolve().parent
    export_step(to_export, output_dir / "ruler-17cm.step")
    export_stl(
        to_export,
        output_dir / "ruler-17cm.stl",
        tolerance=0.03,
        angular_tolerance=0.08,
    )


if __name__ == "__main__":
    main()
