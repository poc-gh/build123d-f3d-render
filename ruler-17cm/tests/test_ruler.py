import importlib.util
import math
import sys
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path

from build123d import (
    BasePartObject,
    BuildSketch,
    Color,
    Compound,
    GeomType,
    Part,
    Pos,
    Rot,
    export_step,
    import_step,
)
from bd_materials import plastics

MODULE_PATH = Path(__file__).resolve().parents[1] / "ruler.py"
SPEC = importlib.util.spec_from_file_location("ruler_17cm_model", MODULE_PATH)
ruler = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = ruler
SPEC.loader.exec_module(ruler)


def shape_area(shape) -> float:
    return sum(face.area for face in shape.faces())


class RulerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.config = ruler.RulerConfig()
        cls.ruler = ruler.to_export
        cls.lower, cls.upper = sorted(
            cls.ruler.children,
            key=lambda part: part.bounding_box().min.Z,
        )

    def assert_same_geometry(self, first, second) -> None:
        difference = shape_area(first.cut(second)) + shape_area(second.cut(first))
        self.assertAlmostEqual(difference, 0.0, delta=1e-4)

    def assert_text_rotation(self, text: str, font_size: float) -> None:
        with BuildSketch() as plain:
            ruler.add_text(text, font_size, self.config, 0)
        with BuildSketch() as rotated:
            ruler.add_text(
                text,
                font_size,
                self.config,
                self.config.text_rotation,
            )
        bounds = plain.sketch.bounding_box()
        center_x = (bounds.min.X + bounds.max.X) / 2
        center_y = (bounds.min.Y + bounds.max.Y) / 2
        expected = (
            Pos(center_x, center_y, 0)
            * Rot(0, 0, self.config.text_rotation)
            * Pos(-center_x, -center_y, 0)
            * plain.sketch
        )
        self.assert_same_geometry(rotated.sketch, expected)
        self.assertGreater(shape_area(plain.sketch.cut(rotated.sketch)), 0.001)

    def test_overall_dimensions(self) -> None:
        bounds = self.ruler.bounding_box()
        self.assertAlmostEqual(bounds.size.X, 180.0, delta=1e-5)
        self.assertAlmostEqual(bounds.size.Y, 30.0, delta=1e-5)
        self.assertAlmostEqual(bounds.size.Z, 2.0, delta=1e-5)
        self.assertAlmostEqual(bounds.min.Z, 0.0, delta=1e-5)

    def test_five_mm_end_margins(self) -> None:
        bounds = self.ruler.bounding_box()
        placements = ruler.tick_placements(self.config)
        first_tick_x = placements[0][0]
        last_tick_x = placements[-1][0]
        self.assertAlmostEqual(first_tick_x, -85.0, delta=1e-5)
        self.assertAlmostEqual(last_tick_x, 85.0, delta=1e-5)
        self.assertAlmostEqual(first_tick_x - bounds.min.X, 5.0, delta=1e-5)
        self.assertAlmostEqual(bounds.max.X - last_tick_x, 5.0, delta=1e-5)

    def test_valid_compound_with_two_parts(self) -> None:
        self.assertTrue(self.ruler.is_valid)
        self.assertIsInstance(self.ruler, Compound)
        self.assertEqual(len(self.ruler.children), 2)
        for part in self.ruler.children:
            self.assertIsInstance(part, Part)
            self.assertTrue(part.is_valid)
        self.assertEqual(len(self.lower.solids()), 1)
        self.assertGreater(len(self.upper.solids()), 0)
        self.assertEqual(
            len(self.ruler.solids()),
            len(self.lower.solids()) + len(self.upper.solids()),
        )

    def test_specialized_class_structure(self) -> None:
        self.assertIsInstance(self.ruler, ruler.BuildRuler)
        self.assertIsInstance(self.ruler, Compound)
        self.assertIsInstance(self.lower, ruler.BuildLowerPart)
        self.assertIsInstance(self.upper, ruler.BuildUpperPart)
        self.assertIsInstance(self.lower, BasePartObject)
        self.assertIsInstance(self.upper, BasePartObject)

    def test_parts_meet_exactly_at_cutout_start(self) -> None:
        split_z = self.config.cutout_start_z
        self.assertAlmostEqual(split_z, 1.25, delta=1e-5)
        self.assertAlmostEqual(self.lower.bounding_box().min.Z, 0.0, delta=1e-5)
        self.assertAlmostEqual(self.lower.bounding_box().max.Z, split_z, delta=1e-5)
        self.assertAlmostEqual(self.upper.bounding_box().min.Z, split_z, delta=1e-5)
        self.assertAlmostEqual(
            self.upper.bounding_box().max.Z,
            self.config.thickness,
            delta=1e-5,
        )

    def test_part_materials(self) -> None:
        for part, color in [(self.lower, "black"), (self.upper, "white")]:
            expected = plastics.petg(color=color)
            self.assertEqual(part.material.material.name, expected.material.name)
            self.assertEqual(part.material.color, expected.color)

    def test_step_export_preserves_part_colors(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            step_path = Path(directory) / "ruler.step"
            export_step(self.ruler, step_path)
            imported = import_step(step_path)
        children = sorted(
            imported.children,
            key=lambda child: child.bounding_box().min.Z,
        )
        self.assertTrue(imported.is_valid)
        self.assertEqual(len(children), 2)
        self.assertEqual(
            [child.color for child in children],
            [Color("black"), Color("white")],
        )
        self.assertEqual(len(imported.solids()), len(self.ruler.solids()))

    def test_lower_part_is_closed_black_background(self) -> None:
        rounded_area = (
            self.config.length * self.config.width
            - (4 - math.pi) * self.config.corner_radius**2
        )
        expected_volume = rounded_area * self.config.cutout_start_z
        self.assertAlmostEqual(self.lower.volume, expected_volume, delta=1e-3)

    def test_scale_cutouts_reveal_black_base(self) -> None:
        self.assertTrue(self.lower.is_inside((0, -14, 1.0)))
        self.assertFalse(
            any(solid.is_inside((0, -14, 1.5)) for solid in self.upper.solids())
        )

    def test_millimeter_and_centimeter_scale(self) -> None:
        self.assertEqual(len(ruler.tick_placements(self.config)), 171)
        self.assertEqual(len(ruler.label_placements(self.config)), 18)

    def test_label_order_is_reversed(self) -> None:
        labels = [text for _, _, text in ruler.label_placements(self.config)]
        self.assertEqual(labels, [str(number) for number in range(17, -1, -1)])

    def test_bold_font_increases_label_area(self) -> None:
        regular_config = replace(
            self.config,
            font_path=Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"),
        )
        with BuildSketch() as bold:
            ruler.add_text("17", self.config.label_font_size, self.config, 0)
        with BuildSketch() as regular:
            ruler.add_text("17", self.config.label_font_size, regular_config, 0)
        self.assertEqual(self.config.font_path.name, "DejaVuSans-Bold.ttf")
        self.assertGreater(bold.sketch.area, regular.sketch.area)

    def test_labels_are_rotated_180_degrees(self) -> None:
        self.assertEqual(self.config.text_rotation, 180.0)
        self.assert_text_rotation("6", self.config.label_font_size)

    def test_name_is_rotated_180_degrees(self) -> None:
        self.assertEqual(self.config.text_rotation, 180.0)
        self.assert_text_rotation(self.config.name_text, self.config.name_font_size)

    def test_name_cutout_reveals_closed_black_base(self) -> None:
        config = ruler.RulerConfig(name_text="I")
        custom = ruler.BuildRuler(config)
        lower, upper = sorted(
            custom.children,
            key=lambda part: part.bounding_box().min.Z,
        )
        with BuildSketch() as name:
            ruler.add_text("I", config.name_font_size, config, config.text_rotation)
        face = name.sketch.faces()[0]
        center = face.center()
        self.assertTrue(face.is_inside((center.X, center.Y)))
        point_x = center.X
        point_y = center.Y + config.name_y
        self.assertTrue(lower.is_inside((point_x, point_y, 1.0)))
        self.assertFalse(
            any(solid.is_inside((point_x, point_y, 1.5)) for solid in upper.solids())
        )

    def test_outer_corners_have_one_mm_radius(self) -> None:
        for part in [self.lower, self.upper]:
            radii = [
                face.radius
                for face in part.faces()
                if face.geom_type == GeomType.CYLINDER
                and abs(face.radius - self.config.corner_radius) < 1e-5
            ]
            self.assertGreaterEqual(len(radii), 4)

    def test_custom_name_remains_two_part_compound(self) -> None:
        custom = ruler.BuildRuler(ruler.RulerConfig(name_text="John Doe"))
        self.assertTrue(custom.is_valid)
        self.assertIsInstance(custom, ruler.BuildRuler)
        self.assertIsInstance(custom, Compound)
        self.assertEqual(len(custom.children), 2)
        for part in custom.children:
            self.assertIsInstance(part, Part)

    def test_invalid_engraving_depth_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            ruler.RulerConfig(engraving_depth=2.0).validate()

    def test_empty_name_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            ruler.RulerConfig(name_text=" ").validate()

    def test_invalid_scale_length_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            ruler.RulerConfig(scale_length=160.0).validate()

    def test_small_end_margin_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            ruler.RulerConfig(end_margin=1.0).validate()


if __name__ == "__main__":
    unittest.main()
