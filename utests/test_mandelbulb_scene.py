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
from mandelbulb import mandelbulb_scene

##
## === HELPERS
##


def compute_color_at_center(
    lighting: mandelbulb_scene.Lighting,
) -> FloatArray:
    """Look at the middle of the fractal from the -y side."""
    return mandelbulb_scene.MandelbulbScene(lighting=lighting).compute_ray_colors(
        ray_origin=numpy.array([0.3, -3.0, 0.3]),
        ray_directions=numpy.array([[0.0, 1.0, 0.0]]),
    )


##
## === TEST SUITE
##


class TestMandelbulbScene(unittest.TestCase):

    def test_miss_is_black(
        self,
    ) -> None:
        ray_colors = mandelbulb_scene.MandelbulbScene().compute_ray_colors(
            ray_origin=numpy.array([0.0, -3.0, 0.0]),
            ray_directions=numpy.array([[1.0, 0.0, 0.0], [0.0, -1.0, 0.0]]),
        )
        numpy.testing.assert_array_equal(ray_colors, numpy.zeros((2, 3)))

    def test_lamp_behind_leaves_only_ambient_light(
        self,
    ) -> None:
        ambient_color = compute_color_at_center(
            mandelbulb_scene.Lighting(
                diffuse=0.0,
                specular=0.0,
            ),
        )
        lit_color = compute_color_at_center(mandelbulb_scene.Lighting(light_azimuth=0.0))
        shaded_color = compute_color_at_center(mandelbulb_scene.Lighting(light_azimuth=math.pi))
        self.assertGreater(lit_color[0, 0], ambient_color[0, 0] + 0.1)
        numpy.testing.assert_allclose(shaded_color, ambient_color, atol=0.1)

    def test_lamp_follows_viewer(
        self,
    ) -> None:
        lighting = mandelbulb_scene.Lighting(
            light_azimuth=0.5 * math.pi,
            light_height=1.0,
        )
        ## a quarter turn anticlockwise from above takes +x to +y
        light_position = lighting.compute_light_position(numpy.array([3.0, 0.0, 0.5]))
        numpy.testing.assert_allclose(light_position, (0.0, 3.0, 1.5), atol=1e-12)

    def test_fog_dims_the_surface(
        self,
    ) -> None:
        clear_color = compute_color_at_center(
            mandelbulb_scene.Lighting(
                fog_density=0.0,
                max_reflections=0,
            ),
        )
        foggy_color = compute_color_at_center(
            mandelbulb_scene.Lighting(
                fog_density=1.0,
                max_reflections=0,
            ),
        )
        self.assertGreater(foggy_color[0, 0], 0.0)
        ## the surface is between 1.7 and 3 away
        self.assertLess(foggy_color[0, 0], clear_color[0, 0] * numpy.exp(-1.7))
        self.assertGreater(foggy_color[0, 0], clear_color[0, 0] * numpy.exp(-3.0))

    def test_power_must_exceed_one(
        self,
    ) -> None:
        with self.assertRaisesRegex(ValueError, "`power`"):
            mandelbulb_scene.MandelbulbScene(power=1.0)


##
## === ENTRY POINT
##

if __name__ == "__main__":
    unittest.main()

## } U-TEST
