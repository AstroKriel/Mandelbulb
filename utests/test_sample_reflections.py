## { U-TEST

##
## === DEPENDENCIES
##

## stdlib
import math
import unittest

## third-party
import numpy

## personal
from hlidskjalf.scene_types import FloatArray

## local
from mandelbulb import sample_reflections, vector_operators
from mandelbulb.vector_operators import Vector

##
## === GLOBAL PARAMS
##

NUM_SAMPLES: int = 20_000
UP: Vector = (0.0, 0.0, 1.0)

##
## === HELPERS
##


def sample_directions(
    ray_direction: Vector,
    *,
    exponent: float,
) -> FloatArray:
    """Reflect one ray many times off a level surface; shape (NUM_SAMPLES, 3)."""
    return numpy.array(
        [
            sample_reflections.sample_reflected_direction(ray_direction, UP, exponent)
            for _ in range(NUM_SAMPLES)
        ],
    )


##
## === TEST SUITE
##


class TestReflectedDirection(unittest.TestCase):

    def test_infinite_exponent_is_a_mirror(
        self,
    ) -> None:
        ray_direction = (0.6, 0.0, -0.8)
        self.assertEqual(
            sample_reflections.sample_reflected_direction(ray_direction, UP, math.inf),
            vector_operators.mirror_direction(ray_direction, UP),
        )

    def test_spread_matches_highlight(
        self,
    ) -> None:
        ## for angles that come up as often as cos^n says, the average cosine is (n + 1) / (n + 2)
        for exponent in [2.0, 30.0]:
            directions = sample_directions((0.0, 0.0, -1.0), exponent=exponent)
            numpy.testing.assert_allclose(numpy.linalg.norm(directions, axis=1), 1.0, atol=1e-12)
            numpy.testing.assert_allclose(
                numpy.mean(directions, axis=0),
                (0.0, 0.0, (exponent + 1.0) / (exponent + 2.0)),
                atol=0.02,
            )

    def test_never_points_into_the_surface(
        self,
    ) -> None:
        directions = sample_directions((0.995, 0.0, -math.sqrt(1.0 - 0.995**2)), exponent=2.0)
        self.assertGreaterEqual(float(numpy.min(directions[:, 2])), 0.0)


##
## === ENTRY POINT
##

if __name__ == "__main__":
    unittest.main()

## } U-TEST
