## { U-TEST

##
## === DEPENDENCIES
##

## stdlib
import math
import unittest

## third-party
import numpy

## local
from mandelbulb import light_types

##
## === TEST SUITE
##


class TestLightSource(unittest.TestCase):

    def test_follows_viewer(
        self,
    ) -> None:
        light_source = light_types.LightSource(
            azimuth=0.5 * math.pi,
            height=1.0,
        )
        ## a quarter turn anticlockwise from above takes +x to +y
        light_position = light_source.compute_position(numpy.array([3.0, 0.0, 0.5]))
        numpy.testing.assert_allclose(light_position, (0.0, 3.0, 1.5), atol=1e-12)


class TestBrightArea(unittest.TestCase):

    def test_half_width_must_be_an_acute_angle(
        self,
    ) -> None:
        for half_width in [0.0, 0.5 * math.pi]:
            with self.assertRaisesRegex(ValueError, "`half_width`"):
                light_types.BrightArea(
                    azimuth=0.0,
                    elevation=0.0,
                    half_width=half_width,
                    color=(1.0, 1.0, 1.0),
                )


##
## === ENTRY POINT
##

if __name__ == "__main__":
    unittest.main()

## } U-TEST
