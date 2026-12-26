## { U-TEST

##
## === DEPENDENCIES
##

## stdlib
import unittest

## third-party
import numpy

## local
from mandelbulb import compute_film_colors
from mandelbulb.compute_film_colors import REFRACTIVE_INDEX, WAVELENGTHS

##
## === TEST SUITE
##


class TestFilmColor(unittest.TestCase):

    def test_vanishing_film_is_black(
        self,
    ) -> None:
        self.assertEqual(compute_film_colors.compute_film_color(1.0, 0.0), (0.0, 0.0, 0.0))

    def test_quarter_wave_film_is_brightest(
        self,
    ) -> None:
        ## face on, the two parts add up fully when the film is a quarter of the wavelength inside it
        for channel_index, wavelength in enumerate(WAVELENGTHS):
            film_color = compute_film_colors.compute_film_color(1.0, 0.25 * wavelength / REFRACTIVE_INDEX)
            self.assertAlmostEqual(film_color[channel_index], 1.0)

    def test_glancing_view_acts_like_a_thinner_film(
        self,
    ) -> None:
        cos_view_angle = 0.5
        cos_film_angle = numpy.sqrt(1.0 - 0.75 / REFRACTIVE_INDEX**2)
        numpy.testing.assert_allclose(
            compute_film_colors.compute_film_color(cos_view_angle, 400.0),
            compute_film_colors.compute_film_color(1.0, 400.0 * cos_film_angle),
        )


##
## === ENTRY POINT
##

if __name__ == "__main__":
    unittest.main()

## } U-TEST
