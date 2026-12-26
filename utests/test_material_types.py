## { U-TEST

##
## === DEPENDENCIES
##

## stdlib
import dataclasses
import itertools
import math
import unittest

## local
from mandelbulb import material_types

##
## === TEST SUITE
##


class TestPalette(unittest.TestCase):

    def test_colors_must_be_fractions(
        self,
    ) -> None:
        with self.assertRaisesRegex(ValueError, "colours"):
            dataclasses.replace(material_types.WHITE, center_color=(0.0, 1.2, 0.0))


class TestMaterial(unittest.TestCase):

    def test_settings_must_be_fractions(
        self,
    ) -> None:
        for param_name in ["glossiness", "reflection", "metalness"]:
            for value in [-0.1, 1.1]:
                with self.assertRaisesRegex(ValueError, f"`{param_name}`"):
                    dataclasses.replace(material_types.PLAIN, **{param_name: value})

    def test_film_and_glow_must_not_be_negative(
        self,
    ) -> None:
        with self.assertRaisesRegex(ValueError, "`film_thickness`"):
            material_types.Material(film_thickness=-1.0)
        with self.assertRaisesRegex(ValueError, "`glow_color`"):
            material_types.Material(glow_color=(1.0, -0.1, 0.0))

    def test_full_gloss_is_a_mirror_with_a_highlight(
        self,
    ) -> None:
        mirror = material_types.Material(glossiness=1.0)
        self.assertEqual(mirror.reflection_exponent, math.inf)
        self.assertAlmostEqual(mirror.highlight_exponent, material_types.SHARPEST_HIGHLIGHT_EXPONENT)

    def test_less_gloss_gives_wider_and_dimmer_highlights(
        self,
    ) -> None:
        materials = [material_types.Material(glossiness=glossiness) for glossiness in (0.0, 0.5, 0.9, 1.0)]
        for duller, glossier in itertools.pairwise(materials):
            self.assertLess(duller.reflection_exponent, glossier.reflection_exponent)
            self.assertLess(duller.highlight_exponent, glossier.highlight_exponent)
            self.assertLess(duller.highlight_brightness, glossier.highlight_brightness)


##
## === ENTRY POINT
##

if __name__ == "__main__":
    unittest.main()

## } U-TEST
