## { MODULE

##
## === DEPENDENCIES
##

## third-party
import numba
import numpy

from numpy.typing import NDArray

## personal
from hlidskjalf import vector_operators
from hlidskjalf.vector_operators import Vector

## local
from mandelbulb import trace_orbits

##
## === GLOBAL PARAMS
##

## larger values keep the glow to the points whose path comes closest to the centre, which lie in the crevices
GLOW_EXPONENT: float = 3.0

##
## === COLOUR AND GLOW
##


@numba.njit(error_model="numpy")
def compute_surface_color(
    position_x: float,
    position_y: float,
    position_z: float,
    power: float,
    palette_colors: NDArray[numpy.float64],
) -> Vector:
    """
    Blend the palette by where the map takes a point; see `trace_orbits.compute_orbit_closeness`.

    `palette_colors` has shape (4, 3), and holds the fields of `material_types.Palette`, in order.
    """
    center_closeness, equator_closeness, meridian_closeness = trace_orbits.compute_orbit_closeness(
        (position_x, position_y, position_z),
        power,
    )
    color = (palette_colors[0, 0], palette_colors[0, 1], palette_colors[0, 2])
    for color_index, closeness in (
        (1, meridian_closeness),
        (2, equator_closeness),
        (3, center_closeness),
    ):
        next_color = (
            palette_colors[color_index, 0],
            palette_colors[color_index, 1],
            palette_colors[color_index, 2],
        )
        color = vector_operators.blend_vectors(color, next_color, closeness)
    return color


@numba.njit(error_model="numpy")
def compute_glow_strength(
    position_x: float,
    position_y: float,
    position_z: float,
    power: float,
) -> float:
    """Compute how strongly a point glows, from 0 to 1."""
    center_closeness, _, _ = trace_orbits.compute_orbit_closeness(
        (position_x, position_y, position_z),
        power,
    )
    return center_closeness**GLOW_EXPONENT


## } MODULE
