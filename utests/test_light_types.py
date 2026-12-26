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


##
## === ENTRY POINT
##

if __name__ == "__main__":
    unittest.main()

## } U-TEST
