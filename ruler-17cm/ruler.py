from dataclasses import dataclass
from pathlib import Path

from build123d import (
    Align,
    Axis,
    BasePartObject,
    BuildPart,
    BuildSketch,
    Compound,
    Locations,
    Mode,
    Plane,
    Rectangle,
    Text,
    export_step,
    export_stl,
    extrude,
    fillet,
)
from bd_materials import plastics

DEFAULT_FONT_PATH = Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")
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

    @property
    def length(self) -> float:
        return self.scale_length + 2 * self.end_margin

    @property
    def cutout_start_z(self) -> float:
        return self.thickness - self.engraving_depth

    def validate(self) -> None:
        if self.scale_length != 170.0:
            raise ValueError("Scale length must be exactly 170 mm.")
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
        if self.label_font_size <= 0 or self.name_font_size <= 0:
            raise ValueError("Font sizes must be positive.")
        if self.end_margin < self.label_font_size:
            raise ValueError("End margin must be at least the label font size.")
        if not (
            0
            < self.millimeter_tick_length
            < self.half_centimeter_tick_length
            < self.centimeter_tick_length
        ):
            raise ValueError("Tick lengths must be positive and increasing.")
        if self.centimeter_tick_length + self.label_font_size * 1.5 >= self.width / 2:
            raise ValueError("Scale is too large for the selected ruler width.")


def tick_placements(config: RulerConfig) -> list[tuple[float, float, float, float]]:
    placements = []
    scale_start_x = -config.scale_length / 2
    scale_edge_y = -config.width / 2

    for millimeter in range(int(config.scale_length) + 1):
        if millimeter % 10 == 0:
            tick_length = config.centimeter_tick_length
        elif millimeter % 5 == 0:
            tick_length = config.half_centimeter_tick_length
        else:
            tick_length = config.millimeter_tick_length

        x = scale_start_x + millimeter
        y = scale_edge_y + (tick_length - CUT_OVERSHOOT) / 2
        placements.append((x, y, config.tick_width, tick_length + CUT_OVERSHOOT))

    return placements


def label_number(config: RulerConfig, scale_position: int) -> int:
    return int(config.scale_length / 10) - scale_position


def label_placements(config: RulerConfig) -> list[tuple[float, float, str]]:
    scale_start_x = -config.scale_length / 2
    label_y = (
        -config.width / 2
        + config.centimeter_tick_length
        + config.label_font_size * 0.75
    )
    last_centimeter = int(config.scale_length / 10)
    return [
        (
            scale_start_x + centimeter * 10,
            label_y,
            str(label_number(config, centimeter)),
        )
        for centimeter in range(last_centimeter + 1)
    ]


def add_text(
    text: str,
    font_size: float,
    config: RulerConfig,
    rotation: float,
) -> None:
    Text(
        text,
        font_size=font_size,
        font_path=str(config.font_path),
        align=(Align.CENTER, Align.CENTER),
        rotation=rotation,
    )


def validate_name_fit(config: RulerConfig) -> None:
    with BuildSketch() as sketch:
        add_text(
            config.name_text,
            config.name_font_size,
            config,
            config.text_rotation,
        )
    bounds = sketch.sketch.bounding_box()
    margin = 2.0
    name_min_y = bounds.min.Y + config.name_y
    name_max_y = bounds.max.Y + config.name_y
    scale_top_y = (
        -config.width / 2 + config.centimeter_tick_length + config.label_font_size
    )

    if (
        bounds.min.X < -config.length / 2 + margin
        or bounds.max.X > config.length / 2 - margin
    ):
        raise ValueError("Name is too wide for the ruler.")
    if name_min_y <= scale_top_y:
        raise ValueError("Name overlaps the scale.")
    if name_max_y >= config.width / 2 - margin:
        raise ValueError("Name is too tall for the ruler width.")


class BuildLowerPart(BasePartObject):
    def __init__(self, config: RulerConfig, mode: Mode = Mode.ADD):
        self.config = config
        with BuildPart() as builder:
            with BuildSketch(Plane.XY):
                Rectangle(config.length, config.width)
            extrude(amount=config.cutout_start_z)
            if config.corner_radius > 0:
                fillet(
                    builder.edges().filter_by(Axis.Z),
                    radius=config.corner_radius,
                )
        super().__init__(part=builder.part, mode=mode)
        self.material = plastics.petg(color="black")


class BuildUpperPart(BasePartObject):
    def __init__(self, config: RulerConfig, mode: Mode = Mode.ADD):
        self.config = config
        with BuildPart() as builder:
            with BuildSketch(Plane.XY.offset(config.cutout_start_z)):
                Rectangle(config.length, config.width)
            extrude(amount=config.engraving_depth)
            if config.corner_radius > 0:
                fillet(
                    builder.edges().filter_by(Axis.Z),
                    radius=config.corner_radius,
                )

            with BuildSketch(Plane.XY.offset(config.thickness)):
                for x, y, width, height in tick_placements(config):
                    with Locations((x, y)):
                        Rectangle(width, height)
                for x, y, text in label_placements(config):
                    with Locations((x, y)):
                        add_text(
                            text,
                            config.label_font_size,
                            config,
                            config.text_rotation,
                        )
                with Locations((0, config.name_y)):
                    add_text(
                        config.name_text,
                        config.name_font_size,
                        config,
                        config.text_rotation,
                    )
            extrude(amount=-config.engraving_depth, mode=Mode.SUBTRACT)
        super().__init__(part=builder.part, mode=mode)
        self.material = plastics.petg(color="white")


class BuildRuler(Compound):
    def __init__(self, config: RulerConfig = RulerConfig()):
        self.config = config
        config.validate()
        validate_name_fit(config)
        lower_part = BuildLowerPart(config)
        upper_part = BuildUpperPart(config)

        if not lower_part.is_valid or not upper_part.is_valid:
            raise RuntimeError("Generated ruler parts are geometrically invalid.")
        if len(lower_part.solids()) != 1 or not upper_part.solids():
            raise RuntimeError(
                "Ruler requires one lower solid and a nonempty upper part."
            )

        super().__init__(children=[lower_part, upper_part])
        if not self.is_valid:
            raise RuntimeError("Generated two-part compound is geometrically invalid.")


to_export = BuildRuler()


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
