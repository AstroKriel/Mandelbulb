## { MODULE

##
## === DEPENDENCIES
##

## third-party
import numba
import numpy

## personal
from hlidskjalf.vector_operators import Vector

## local
from mandelbulb import estimate_distances

##
## === GLOBAL PARAMS
##

## later steps of the map change over distances smaller than a pixel, so they would only add speckle
NUM_TRACED_STEPS: int = 2

##
## === ORBITS
##


@numba.njit(error_model="numpy")
def compute_orbit_closeness(
    start_point: Vector,
    power: float,
) -> Vector:
    """
    Compute how close the path of a point comes to three shapes as the map is applied (an orbit trap).

    Each value runs from 0, for a path that stays a distance of 1 or more away, to 1, for a path that touches the shape. In order, the shapes are the centre, the equator (the plane y = 0), and the meridians (the planes x = 0 and z = 0).
    """
    point = start_point
    min_radius = 1.0
    min_equator_distance = 1.0
    min_meridian_distance = 1.0
    for _ in range(NUM_TRACED_STEPS):
        radius = numpy.sqrt(point[0]**2 + point[1]**2 + point[2]**2)
        if radius > estimate_distances.ESCAPE_RADIUS or radius == 0.0:
            break
        ## the start is left out, because where a point sits says nothing about the fractal
        point = estimate_distances.apply_map(point, start_point, radius, radius**power, power)
        min_radius = min(min_radius, numpy.sqrt(point[0]**2 + point[1]**2 + point[2]**2))
        min_equator_distance = min(min_equator_distance, abs(point[1]))
        min_meridian_distance = min(min_meridian_distance, abs(point[0]), abs(point[2]))
    ## paths from the surface rarely come near the centre, so a high power is needed to tell them apart
    return (
        1.0 - min_radius**6,
        (1.0 - min_equator_distance)**2,
        (1.0 - min_meridian_distance)**2,
    )


## } MODULE
