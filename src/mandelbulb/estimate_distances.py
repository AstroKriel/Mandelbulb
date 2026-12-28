## { MODULE

##
## === DEPENDENCIES
##

## third-party
import numba
import numpy

## personal
from hlidskjalf.vector_operators import Vector

##
## === GLOBAL PARAMS
##

NUM_ITERATIONS: int = 10
## a point that gets further out than this never comes back, so it is outside the fractal
ESCAPE_RADIUS: float = 2.0

##
## === ANGLES
##


@numba.njit(error_model="numpy")
def _multiply_angle(
    cos_angle: float,
    sin_angle: float,
    power: float,
) -> tuple[float, float]:
    """
    Compute the cosine and sine of `power` times an angle, from the cosine and sine of the angle.

    A whole power needs no trigonometry, which is most of the cost of a picture: `(cos + i sin)^n` is `cos(n angle) + i sin(n angle)`, and squaring over and over reaches the nth power in about log2(n) steps.
    """
    if power != numpy.floor(power):
        multiplied_angle = power * numpy.arctan2(sin_angle, cos_angle)
        return numpy.cos(multiplied_angle), numpy.sin(multiplied_angle)
    cos_result = 1.0
    sin_result = 0.0
    remaining_power = int(power)
    while remaining_power > 0:
        if remaining_power % 2 == 1:
            cos_result, sin_result = (
                cos_result * cos_angle - sin_result * sin_angle,
                cos_result * sin_angle + sin_result * cos_angle,
            )
        cos_angle, sin_angle = cos_angle**2 - sin_angle**2, 2.0 * cos_angle * sin_angle
        remaining_power //= 2
    return cos_result, sin_result


##
## === MAP
##


@numba.njit(error_model="numpy")
def apply_map(
    point: Vector,
    start_point: Vector,
    radius: float,
    powered_radius: float,
    power: float,
) -> Vector:
    """
    Raise a point to a power in spherical coordinates, and add the starting point.

    The poles of the fractal lie along the y axis, as they always have in this project. `radius` is the length of `point`, which must not be zero, and `powered_radius` is `radius^power`; the caller needs both anyway.
    """
    x, y, z = point
    axis_distance = numpy.sqrt(x**2 + z**2)
    cos_polar, sin_polar = _multiply_angle(-y / radius, axis_distance / radius, power)
    cos_azimuthal, sin_azimuthal = 1.0, 0.0
    ## the azimuth is undefined on the axis, where it makes no difference
    if axis_distance > 0.0:
        cos_azimuthal, sin_azimuthal = _multiply_angle(x / axis_distance, z / axis_distance, power)
    return (
        start_point[0] + powered_radius * sin_polar * cos_azimuthal,
        start_point[1] - powered_radius * cos_polar,
        start_point[2] + powered_radius * sin_polar * sin_azimuthal,
    )


##
## === DISTANCE TO THE FRACTAL
##


@numba.njit(error_model="numpy")
def estimate_distance(
    position_x: float,
    position_y: float,
    position_z: float,
    power: float,
) -> float:
    """
    Estimate how far a point is from the Mandelbulb; zero or less inside.

    The map is applied over and over. How fast the radius grows as the starting point moves says how far away the edge is.
    """
    start_point = (position_x, position_y, position_z)
    point = start_point
    radius = 0.0
    radius_derivative = 1.0
    for _ in range(NUM_ITERATIONS):
        radius = numpy.sqrt(point[0]**2 + point[1]**2 + point[2]**2)
        if radius > ESCAPE_RADIUS or radius == 0.0:
            break
        radius_growth = radius**(power - 1.0)
        radius_derivative = power * radius_growth * radius_derivative + 1.0
        point = apply_map(point, start_point, radius, radius_growth * radius, power)
    if radius == 0.0:
        return 0.0
    return 0.5 * numpy.log(radius) * radius / radius_derivative


## } MODULE
