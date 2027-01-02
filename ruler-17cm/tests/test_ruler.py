import importlib.util
import sys
import unittest
from dataclasses import replace
from pathlib import Path

from build123d import Compound, GeomType, Part, Pos, Rot
from bd_materials import plastics

MODULE_PATH = Path(__file__).resolve().parents[1] / "ruler.py"
SPEC = importlib.util.spec_from_file_location("ruler_17cm_model", MODULE_PATH)
ruler = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = ruler
SPEC.loader.exec_module(ruler)


def shape_volume(shape) -> float:
    return sum(solid.volume for solid in shape.solids())


class RulerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.config = ruler.RulerConfig()
        cls.ruler = ruler.to_export

    def assert_same_geometry(self, first, second) -> None:
        difference = shape_volume(first.cut(second)) + shape_volume(second.cut(first))
        self.assertAlmostEqual(difference, 0.0, delta=1e-4)

    def test_overall_dimensions(self) -> None:
        bounds = self.ruler.bounding_box()
        self.assertAlmostEqual(bounds.size.X, 180.0, delta=1e-5)
        self.assertAlmostEqual(bounds.size.Y, 30.0, delta=1e-5)
        self.assertAlmostEqual(bounds.size.Z, 2.0, delta=1e-5)
        self.assertAlmostEqual(bounds.min.Z, 0.0, delta=1e-5)

    def test_five_mm_end_margins(self) -> None:
        bounds = self.ruler.bounding_box()
        ticks = ruler.tick_cutters(self.config)
        first_tick_x = ticks[0].bounding_box().center().X
        last_tick_x = ticks[-1].bounding_box().center().X
        self.assertAlmostEqual(first_tick_x, -85.0, delta=1e-5)
        self.assertAlmostEqual(last_tick_x, 85.0, delta=1e-5)
        self.assertAlmostEqual(first_tick_x - bounds.min.X, 5.0, delta=1e-5)
        self.assertAlmostEqual(bounds.max.X - last_tick_x, 5.0, delta=1e-5)

    def test_valid_compound_with_two_parts(self) -> None:
        self.assertTrue(self.ruler.is_valid)
        self.assertIsInstance(self.ruler, Compound)
        self.assertEqual(len(self.ruler.children), 2)
        self.assertEqual(len(self.ruler.solids()), 2)
        for part in self.ruler.children:
            self.assertIsInstance(part, Part)
            self.assertEqual(len(part.solids()), 1)

    def test_part_materials_and_layer_order(self) -> None:
        parts = sorted(
            self.ruler.children,
            key=lambda part: part.bounding_box().min.Z,
        )
        lower, upper = parts
        self.assertAlmostEqual(lower.bounding_box().min.Z, 0.0, delta=1e-5)
        self.assertAlmostEqual(lower.bounding_box().max.Z, 1.0, delta=1e-5)
        self.assertAlmostEqual(upper.bounding_box().min.Z, 1.0, delta=1e-5)
        self.assertAlmostEqual(upper.bounding_box().max.Z, 2.0, delta=1e-5)
        for part, color in [(lower, "black"), (upper, "white")]:
            expected = plastics.petg(color=color)
            self.assertEqual(part.material.material.name, expected.material.name)
            self.assertEqual(part.material.color, expected.color)

    def test_millimeter_and_centimeter_scale(self) -> None:
        ticks = ruler.tick_cutters(self.config)
        labels = ruler.label_cutters(self.config)
        self.assertEqual(len(ticks), 171)
        self.assertEqual(len(labels), 18)
        self.assertAlmostEqual(ticks[0].bounding_box().min.Z, 1.25, delta=1e-5)
        self.assertAlmostEqual(labels[0].bounding_box().min.Z, 1.25, delta=1e-5)

    def test_label_order_is_reversed(self) -> None:
        positions = range(int(self.config.scale_length / 10) + 1)
        numbers = [ruler.label_number(self.config, position) for position in positions]
        self.assertEqual(numbers, list(range(17, -1, -1)))

    def test_scale_engraving_is_075_mm_deep(self) -> None:
        solids = self.ruler.solids()
        self.assertFalse(any(solid.is_inside((0, -14, 1.35)) for solid in solids))
        self.assertTrue(any(solid.is_inside((0, -14, 1.15)) for solid in solids))

    def test_name_has_through_openings(self) -> None:
        body = ruler.base_body(self.config)
        text_in_body = Compound(body.intersect(ruler.name_cutter(self.config)))
        openings = text_in_body.cut(self.ruler)
        self.assertGreater(openings.volume, 0.0)
        self.assertAlmostEqual(openings.bounding_box().min.Z, 0.0, delta=1e-5)
        self.assertAlmostEqual(
            openings.bounding_box().max.Z,
            self.config.thickness,
            delta=1e-5,
        )

    def test_labels_are_rotated_180_degrees(self) -> None:
        plain_config = replace(self.config, text_rotation=0)
        plain = ruler.label_cutters(plain_config)[6]
        rotated = ruler.label_cutters(self.config)[6]
        bounds = plain.bounding_box()
        center_x = (bounds.min.X + bounds.max.X) / 2
        center_y = (bounds.min.Y + bounds.max.Y) / 2
        expected = (
            Pos(center_x, center_y, 0)
            * Rot(0, 0, 180)
            * Pos(-center_x, -center_y, 0)
            * plain
        )
        self.assert_same_geometry(rotated, expected)
        self.assertGreater(shape_volume(plain.cut(rotated)), 0.001)

    def test_name_is_rotated_180_degrees(self) -> None:
        plain_config = replace(self.config, text_rotation=0)
        plain = ruler.name_cutter(plain_config)
        rotated = ruler.name_cutter(self.config)
        bounds = plain.bounding_box()
        center_x = (bounds.min.X + bounds.max.X) / 2
        center_y = (bounds.min.Y + bounds.max.Y) / 2
        expected = (
            Pos(center_x, center_y, 0)
            * Rot(0, 0, 180)
            * Pos(-center_x, -center_y, 0)
            * plain
        )
        self.assert_same_geometry(rotated, expected)
        self.assertGreater(shape_volume(plain.cut(rotated)), 0.001)

    def test_outer_corners_have_one_mm_radius(self) -> None:
        body = ruler.base_body(self.config)
        cylinders = [
            face for face in body.faces() if face.geom_type == GeomType.CYLINDER
        ]
        self.assertEqual(len(cylinders), 4)
        for face in cylinders:
            self.assertAlmostEqual(face.radius, 1.0, delta=1e-5)

    def test_custom_name_remains_two_part_compound(self) -> None:
        custom = ruler.build_ruler(ruler.RulerConfig(name_text="John Doe"))
        self.assertTrue(custom.is_valid)
        self.assertIsInstance(custom, Compound)
        self.assertEqual(len(custom.children), 2)
        self.assertEqual(len(custom.solids()), 2)

    def test_invalid_engraving_depth_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            ruler.RulerConfig(engraving_depth=2.0).validate()

    def test_empty_name_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            ruler.RulerConfig(name_text=" ").validate()

    def test_invalid_scale_length_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            ruler.RulerConfig(scale_length=160.0).validate()


if __name__ == "__main__":
    unittest.main()
