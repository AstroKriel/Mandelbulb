## { MODULE

##
## === DEPENDENCIES
##

## third-party
import numba
import numpy

## local
from mandelbulb.vector_operators import Vector

##
## === GLOBAL PARAMS
##

## how much slower light travels in the film than in air; soapy water is 1.33, and beetle shell about 1.56
REFRACTIVE_INDEX: float = 1.4
## one wavelength stands for each of red, green, and blue; in nanometres
WAVELENGTHS: Vector = (650.0, 540.0, 450.0)

##
## === THIN FILMS
##


@numba.njit(error_model="numpy")
def compute_film_color(
    cos_view_angle: float,
    film_thickness: float,
) -> Vector:
    """
    Compute how much of each colour a thin film sends back, from 0 to 1.

    Light bounces off both faces of the film, and the two parts add up or cancel, depending on how much further one of them travels compared to its wavelength. That detour is shorter at a glancing angle, so the colour shifts as the view changes.

    Parameters
    ---
    - `cos_view_angle`:
        The cosine of the angle between the view and the way the surface faces; 1 is face on.

    - `film_thickness`:
        In nanometres.
    """
    ## Snell's law: sin(angle in film) = sin(view angle) / index
    cos_film_angle = numpy.sqrt(1.0 - (1.0 - cos_view_angle**2) / REFRACTIVE_INDEX**2)
    detour = 2.0 * REFRACTIVE_INDEX * film_thickness * cos_film_angle
    ## the outer bounce flips the wave, so a detour of no length cancels
    return (
        numpy.sin(numpy.pi * detour / WAVELENGTHS[0])**2,
        numpy.sin(numpy.pi * detour / WAVELENGTHS[1])**2,
        numpy.sin(numpy.pi * detour / WAVELENGTHS[2])**2,
    )


## } MODULE
