## { U-TEST

##
## === DEPENDENCIES
##

## stdlib
import unittest

## local
from mandelbulb import material_types

##
## === TEST SUITE
##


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
