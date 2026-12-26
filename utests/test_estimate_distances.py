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
from mandelbulb import estimate_distances

##
## === HELPERS
##


def estimate_distance_with_vectors(
    position: tuple[float, float, float],
    *,
    power: float,
) -> float:
    """Repeat the estimate as the first version of this project wrote it, where the poles were along z."""
    start_vector = numpy.array([position[0], position[2], -position[1]])
    vector = start_vector.copy()
    radius = 0.0
    radius_derivative = 1.0
    for _ in range(estimate_distances.NUM_ITERATIONS):
        radius = float(numpy.linalg.norm(vector))
        if radius > estimate_distances.ESCAPE_RADIUS:
            break
        polar_angle = power * math.acos(vector[2] / radius)
        azimuthal_angle = power * math.atan2(vector[1], vector[0])
        radius_derivative = power * radius**(power - 1.0) * radius_derivative + 1.0
        unit_vector = numpy.array(
            [
                math.sin(polar_angle) * math.cos(azimuthal_angle),
                math.sin(polar_angle) * math.sin(azimuthal_angle),
                math.cos(polar_angle),
            ],
        )
        vector = start_vector + radius**power * unit_vector
    return 0.5 * math.log(radius) * radius / radius_derivative


##
## === TEST SUITE
##


class TestEstimateDistance(unittest.TestCase):

    def test_matches_first_version(
        self,
    ) -> None:
        random_generator = numpy.random.default_rng(1)
        for power in [2.0, 7.0, 8.0, 8.5]:
            for x, y, z in random_generator.uniform(-1.5, 1.5, size=(200, 3)):
                expected_distance = estimate_distance_with_vectors((x, y, z), power=power)
                distance = estimate_distances.estimate_distance(x, y, z, power)
                self.assertAlmostEqual(distance, expected_distance, places=9)

    def test_sign_inside_and_outside(
        self,
    ) -> None:
        self.assertLessEqual(estimate_distances.estimate_distance(0.1, 0.1, 0.1, 8.0), 0.0)
        self.assertGreater(estimate_distances.estimate_distance(1.5, 0.0, 0.0, 8.0), 0.0)

    def test_center_is_defined(
        self,
    ) -> None:
        self.assertEqual(estimate_distances.estimate_distance(0.0, 0.0, 0.0, 8.0), 0.0)


##
## === ENTRY POINT
##

if __name__ == "__main__":
    unittest.main()

## } U-TEST
