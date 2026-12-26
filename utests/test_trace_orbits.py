## { U-TEST

##
## === DEPENDENCIES
##

## stdlib
import unittest

## third-party
import numpy

## local
from mandelbulb import trace_orbits

##
## === TEST SUITE
##


class TestOrbitCloseness(unittest.TestCase):

    def test_values_are_fractions(
        self,
    ) -> None:
        random_generator = numpy.random.default_rng(1)
        for power in [2.0, 8.0, 8.5]:
            for x, y, z in random_generator.uniform(-1.5, 1.5, size=(200, 3)):
                for closeness in trace_orbits.compute_orbit_closeness((x, y, z), power):
                    self.assertGreaterEqual(closeness, 0.0)
                    self.assertLessEqual(closeness, 1.0)

    def test_center_touches_every_shape(
        self,
    ) -> None:
        closeness = trace_orbits.compute_orbit_closeness((1e-6, 0.0, 0.0), 8.0)
        numpy.testing.assert_allclose(closeness, (1.0, 1.0, 1.0), atol=1e-5)

    def test_path_along_the_pole(
        self,
    ) -> None:
        ## with an even power, y = 0.9 goes to 0.9 - 0.9^8 = 0.46953, and then to 0.9 - 0.46953^8
        center_closeness, equator_closeness, meridian_closeness = trace_orbits.compute_orbit_closeness(
            (0.0, 0.9, 0.0),
            8.0,
        )
        self.assertAlmostEqual(center_closeness, 1.0 - 0.46953279**6)
        self.assertAlmostEqual(equator_closeness, (1.0 - 0.46953279)**2)
        self.assertAlmostEqual(meridian_closeness, 1.0)


##
## === ENTRY POINT
##

if __name__ == "__main__":
    unittest.main()

## } U-TEST
