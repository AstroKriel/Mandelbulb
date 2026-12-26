## { U-TEST

##
## === DEPENDENCIES
##

## stdlib
import dataclasses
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

    def test_reflection_must_be_a_fraction(
        self,
    ) -> None:
        for reflection in [-0.1, 1.1]:
            with self.assertRaisesRegex(ValueError, "`reflection`"):
                material_types.Material(reflection=reflection)


##
## === ENTRY POINT
##

if __name__ == "__main__":
    unittest.main()

## } U-TEST
