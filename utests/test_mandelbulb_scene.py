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
from hlidskjalf import create_camera_rays
from hlidskjalf.backdrop import Backdrop, create_solid_backdrop
from hlidskjalf.scene_types import FloatArray, OrbitalCamera
from hlidskjalf.scenes.surfaces.light_types import Lighting, LightSource

## local
from mandelbulb import mandelbulb_scene
from mandelbulb.material_types import MandelbulbMaterial, Palette

##
## === GLOBAL PARAMS
##

RED: Palette = Palette(
    base_color=(1.0, 0.0, 0.0),
    meridian_color=(1.0, 0.0, 0.0),
    equator_color=(1.0, 0.0, 0.0),
    center_color=(1.0, 0.0, 0.0),
)
BLACK_BACKDROP: Backdrop = create_solid_backdrop((0.0, 0.0, 0.0))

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


def compute_colors_across(
    scene: mandelbulb_scene.MandelbulbScene,
) -> FloatArray:
    """Look at the whole fractal, with 100 x 100 rays."""
    orbital_camera = OrbitalCamera(
        target=(0.0, 0.0, 0.0),
        distance=3.0,
        azimuth=0.6,
        elevation=0.3,
        field_of_view=0.9,
        num_pixels_x=100,
        num_pixels_z=100,
    )
    return scene.compute_ray_colors(
        ray_origin=create_camera_rays.compute_camera_position(orbital_camera),
        ray_directions=create_camera_rays.create_camera_rays(orbital_camera),
    )


##
## === TEST SUITE
##


class TestMandelbulbScene(unittest.TestCase):

    def test_miss_shows_the_backdrop(
        self,
    ) -> None:
        scene = mandelbulb_scene.MandelbulbScene()
        ray_directions = numpy.array([[1.0, 0.0, 0.0], [0.0, -0.6, 0.8]])
        ray_colors = scene.compute_ray_colors(
            ray_origin=numpy.array([0.0, -3.0, 0.0]),
            ray_directions=ray_directions,
        )
        numpy.testing.assert_allclose(ray_colors, scene.backdrop.compute_colors(ray_directions))

    def test_backdrop_is_reflected_but_lights_nothing(
        self,
    ) -> None:
        dark_backdrop, bright_backdrop = (
            create_solid_backdrop((brightness, brightness, brightness)) for brightness in (0.0, 1.0)
        )
        for reflected_fraction, is_brighter in [(0.0, False), (0.5, True)]:
            dark_color, bright_color = (
                compute_color_at_center(
                    mandelbulb_scene.MandelbulbScene(
                        material=MandelbulbMaterial(reflected_fraction=reflected_fraction),
                        backdrop=backdrop,
                    ),
                )[0, 0] for backdrop in (dark_backdrop, bright_backdrop)
            )
            self.assertEqual(bool(bright_color > dark_color), is_brighter)

    def test_light_source_behind_leaves_only_ambient_light(
        self,
    ) -> None:
        ambient_color = compute_color_at_center(
            mandelbulb_scene.MandelbulbScene(
                material=MandelbulbMaterial(highlight_strength=0.0),
                light_sources=[],
                lighting=Lighting(),
            ),
        )
        lit_color = compute_color_at_center(
            mandelbulb_scene.MandelbulbScene(light_sources=[LightSource(azimuth=0.0)]),
        )
        shaded_color = compute_color_at_center(
            mandelbulb_scene.MandelbulbScene(light_sources=[LightSource(azimuth=math.pi)]),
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

    def test_only_metals_tint_highlights(
        self,
    ) -> None:
        for metalness in [0.0, 1.0]:
            matte_color, shiny_color = (
                compute_color_at_center(
                    mandelbulb_scene.MandelbulbScene(
                        material=MandelbulbMaterial(
                            palette=RED,
                            glossiness=0.0,
                            highlight_strength=highlight_strength,
                            metalness=metalness,
                        ),
                        lighting=Lighting(max_reflections=0),
                    ),
                )[0] for highlight_strength in (0.0, 1.0)
            )
            highlight = shiny_color - matte_color
            self.assertGreater(highlight[0], 0.0)
            numpy.testing.assert_allclose(matte_color[1:], 0.0)
            numpy.testing.assert_allclose(highlight[1:], (1.0 - metalness) * highlight[0])

    def test_glow_needs_no_light_source(
        self,
    ) -> None:
        glow_color = (2.0, 1.0, 0.5)
        ray_colors = compute_colors_across(
            mandelbulb_scene.MandelbulbScene(
                material=MandelbulbMaterial(
                    highlight_strength=0.0,
                    glow_color=glow_color,
                ),
                light_sources=[],
                lighting=Lighting(
                    ambient_brightness=0.0,
                    max_reflections=0,
                ),
                backdrop=BLACK_BACKDROP,
            ),
        )
        self.assertGreater(float(numpy.max(ray_colors)), 0.5)
        ## every point glows in the same colour, only more or less strongly
        numpy.testing.assert_allclose(ray_colors[:, 1], 0.5 * ray_colors[:, 0])
        numpy.testing.assert_allclose(ray_colors[:, 2], 0.25 * ray_colors[:, 0])

    def test_film_only_takes_colours_away(
        self,
    ) -> None:
        bare_colors, film_colors = (
            compute_colors_across(
                mandelbulb_scene.MandelbulbScene(
                    material=MandelbulbMaterial(film_thickness=film_thickness),
                    lighting=Lighting(max_reflections=0),
                    backdrop=BLACK_BACKDROP,
                ),
            ) for film_thickness in (0.0, 400.0)
        )
        self.assertTrue(numpy.all(film_colors <= bare_colors))
        ## white light comes back coloured
        self.assertGreater(
            float(
                numpy.max(
                    numpy.ptp(
                        film_colors,
                        axis=1,
                    ),
                ),
            ),
            0.1,
        )

    def test_only_full_gloss_is_free_of_noise(
        self,
    ) -> None:
        for glossiness, is_noisy in [(1.0, False), (0.5, True)]:
            scene = mandelbulb_scene.MandelbulbScene(
                material=MandelbulbMaterial(
                    glossiness=glossiness,
                    reflected_fraction=1.0,
                ),
            )
            first_picture, second_picture = (compute_colors_across(scene) for _ in range(2))
            pictures_differ = not numpy.array_equal(first_picture, second_picture)
            self.assertEqual(pictures_differ, is_noisy)

    def test_light_is_never_negative(
        self,
    ) -> None:
        ray_colors = compute_colors_across(mandelbulb_scene.MandelbulbScene())
        self.assertGreaterEqual(float(numpy.min(ray_colors)), 0.0)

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
