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
from mandelbulb import light_types, shine_surroundings
from mandelbulb.light_types import BrightArea, Surroundings
from mandelbulb.vector_operators import Vector

##
## === HELPERS
##


def compute_color(
    ray_direction: Vector,
    *,
    surroundings: Surroundings,
) -> Vector:
    """Look at the surroundings from the +x side."""
    return shine_surroundings.compute_surroundings_color(
        ray_direction,
        shine_surroundings.make_sky_colors(surroundings),
        shine_surroundings.make_bright_areas_table(
            surroundings,
            viewer_position=numpy.array([3.0, 0.0, 0.5]),
        ),
    )


##
## === TEST SUITE
##


class TestSurroundingsColor(unittest.TestCase):

    def test_sky_blends_from_horizon_to_zenith(
        self,
    ) -> None:
        surroundings = Surroundings(
            horizon_color=(0.1, 0.2, 0.3),
            zenith_color=(0.5, 0.6, 0.7),
            bright_areas=(),
        )
        for ray_direction, expected_color in (
            ((0.0, 0.0, -1.0), (0.1, 0.2, 0.3)),
            ((1.0, 0.0, 0.0), (0.1, 0.2, 0.3)),
            ((0.0, 0.8, 0.6), (0.34, 0.44, 0.54)),
            ((0.0, 0.0, 1.0), (0.5, 0.6, 0.7)),
        ):
            numpy.testing.assert_allclose(
                compute_color(ray_direction, surroundings=surroundings),
                expected_color,
            )

    def test_bright_area_follows_viewer_and_fades(
        self,
    ) -> None:
        surroundings = Surroundings(
            horizon_color=(0.0, 0.0, 0.0),
            zenith_color=(0.0, 0.0, 0.0),
            bright_areas=(
                BrightArea(
                    azimuth=0.5 * math.pi,
                    elevation=0.0,
                    half_width=0.3,
                    color=(2.0, 1.0, 0.5),
                ),
            ),
        )
        ## a quarter turn anticlockwise from the viewer, who is at +x, is +y
        numpy.testing.assert_allclose(
            compute_color((0.0, 1.0, 0.0), surroundings=surroundings),
            (2.0, 1.0, 0.5),
        )
        numpy.testing.assert_allclose(
            compute_color((math.sin(0.3), math.cos(0.3), 0.0), surroundings=surroundings),
            (1.0, 0.5, 0.25),
        )
        self.assertEqual(
            compute_color((0.0, -1.0, 0.0), surroundings=surroundings),
            (0.0, 0.0, 0.0),
        )

    def test_empty_space_is_black(
        self,
    ) -> None:
        self.assertEqual(
            compute_color((0.0, 0.6, 0.8), surroundings=light_types.EMPTY_SPACE),
            (0.0, 0.0, 0.0),
        )


##
## === ENTRY POINT
##

if __name__ == "__main__":
    unittest.main()

## } U-TEST
