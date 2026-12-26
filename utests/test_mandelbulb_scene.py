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
from mandelbulb.light_types import Lighting, LightSource
from mandelbulb.material_types import Material, Palette

##
## === HELPERS
##


def compute_color_at_center(
    scene: mandelbulb_scene.MandelbulbScene,
) -> FloatArray:
    """Look at the middle of the fractal from the -y side."""
    return scene.compute_ray_colors(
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

    def test_light_source_behind_leaves_only_ambient_light(
        self,
    ) -> None:
        ambient_color = compute_color_at_center(
            mandelbulb_scene.MandelbulbScene(
                material=Material(specular=0.0),
                lighting=Lighting(diffuse=0.0),
            ),
        )
        lit_color = compute_color_at_center(
            mandelbulb_scene.MandelbulbScene(light_source=LightSource(azimuth=0.0)),
        )
        shaded_color = compute_color_at_center(
            mandelbulb_scene.MandelbulbScene(light_source=LightSource(azimuth=math.pi)),
        )
        self.assertGreater(lit_color[0, 0], ambient_color[0, 0] + 0.1)
        numpy.testing.assert_allclose(shaded_color, ambient_color, atol=0.1)

    def test_fog_dims_the_surface(
        self,
    ) -> None:
        clear_color = compute_color_at_center(
            mandelbulb_scene.MandelbulbScene(
                lighting=Lighting(
                    fog_density=0.0,
                    max_reflections=0,
                ),
            ),
        )
        foggy_color = compute_color_at_center(
            mandelbulb_scene.MandelbulbScene(
                lighting=Lighting(
                    fog_density=1.0,
                    max_reflections=0,
                ),
            ),
        )
        self.assertGreater(foggy_color[0, 0], 0.0)
        ## the surface is between 1.7 and 3 away
        self.assertLess(foggy_color[0, 0], clear_color[0, 0] * numpy.exp(-1.7))
        self.assertGreater(foggy_color[0, 0], clear_color[0, 0] * numpy.exp(-3.0))

    def test_palette_tints_all_but_the_highlight(
        self,
    ) -> None:
        red = (1.0, 0.0, 0.0)
        red_palette = Palette(
            base_color=red,
            meridian_color=red,
            equator_color=red,
            center_color=red,
        )
        lighting = Lighting(max_reflections=0)
        dull_color = compute_color_at_center(
            mandelbulb_scene.MandelbulbScene(
                material=Material(
                    palette=red_palette,
                    specular=0.0,
                ),
                lighting=lighting,
            ),
        )
        shiny_color = compute_color_at_center(
            mandelbulb_scene.MandelbulbScene(
                material=Material(
                    palette=red_palette,
                    specular=0.4,
                    shininess=1.0,
                ),
                lighting=lighting,
            ),
        )
        white_color = compute_color_at_center(
            mandelbulb_scene.MandelbulbScene(
                material=Material(specular=0.0),
                lighting=lighting,
            ),
        )
        numpy.testing.assert_allclose(dull_color[0], (white_color[0, 0], 0.0, 0.0))
        self.assertGreater(shiny_color[0, 1], 0.0)
        self.assertAlmostEqual(shiny_color[0, 1], shiny_color[0, 2])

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
