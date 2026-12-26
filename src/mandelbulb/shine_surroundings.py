## { MODULE

##
## === DEPENDENCIES
##

## third-party
import numba
import numpy
from numpy.typing import NDArray

## local
from mandelbulb import vector_operators
from mandelbulb.light_types import Surroundings
from mandelbulb.vector_operators import Vector

##
## === TABLES FOR COMPILED LOOPS
##


def make_sky_colors(
    surroundings: Surroundings,
) -> NDArray[numpy.float64]:
    """Put the colours of the sky in an array of shape (2, 3): the horizon, then the zenith."""
    return numpy.array([surroundings.horizon_color, surroundings.zenith_color])


def make_bright_areas_table(
    surroundings: Surroundings,
    *,
    viewer_position: NDArray[numpy.float64],
) -> NDArray[numpy.float64]:
    """Put each bright area in one row, of shape (num_areas, 7): its direction, how sharp it is, and its colour."""
    viewer_azimuth = numpy.arctan2(viewer_position[1], viewer_position[0])
    bright_areas_table = numpy.zeros((len(surroundings.bright_areas), 7))
    for area_index, bright_area in enumerate(surroundings.bright_areas):
        azimuth = viewer_azimuth + bright_area.azimuth
        cos_elevation = numpy.cos(bright_area.elevation)
        bright_areas_table[area_index] = (
            cos_elevation * numpy.cos(azimuth),
            cos_elevation * numpy.sin(azimuth),
            numpy.sin(bright_area.elevation),
            ## solves cos(half_width)^exponent = 1/2
            numpy.log(0.5) / numpy.log(numpy.cos(bright_area.half_width)),
            *bright_area.color,
        )
    return bright_areas_table


##
## === LIGHT FROM THE SURROUNDINGS
##


@numba.njit(error_model="numpy")
def compute_surroundings_color(
    ray_direction: Vector,
    sky_colors: NDArray[numpy.float64],
    bright_areas_table: NDArray[numpy.float64],
) -> Vector:
    """Compute the light that arrives from far away, against the direction of a ray."""
    color = vector_operators.blend_vectors(
        (sky_colors[0, 0], sky_colors[0, 1], sky_colors[0, 2]),
        (sky_colors[1, 0], sky_colors[1, 1], sky_colors[1, 2]),
        max(ray_direction[2], 0.0),
    )
    for area_index in range(bright_areas_table.shape[0]):
        area = bright_areas_table[area_index]
        cos_angle = vector_operators.compute_dot(ray_direction, (area[0], area[1], area[2]))
        color = vector_operators.move_point(
            color,
            (area[4], area[5], area[6]),
            max(cos_angle, 0.0)**area[3],
        )
    return color


## } MODULE
