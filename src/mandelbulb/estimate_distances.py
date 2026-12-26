## { MODULE

##
## === DEPENDENCIES
##

## third-party
import numba
import numpy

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

    The map raises a point to a power in spherical coordinates and adds the starting point, over and over. How fast the radius grows as the starting point moves says how far away the edge is. The poles of the fractal lie along the y axis, as they always have in this project.
    """
    iterated_x = position_x
    iterated_y = position_y
    iterated_z = position_z
    radius = 0.0
    radius_derivative = 1.0
    for _ in range(NUM_ITERATIONS):
        radius = numpy.sqrt(iterated_x**2 + iterated_y**2 + iterated_z**2)
        if radius > ESCAPE_RADIUS or radius == 0.0:
            break
        axis_distance = numpy.sqrt(iterated_x**2 + iterated_z**2)
        cos_polar, sin_polar = _multiply_angle(-iterated_y / radius, axis_distance / radius, power)
        cos_azimuthal, sin_azimuthal = 1.0, 0.0
        ## the azimuth is undefined on the axis, where it makes no difference
        if axis_distance > 0.0:
            cos_azimuthal, sin_azimuthal = _multiply_angle(
                iterated_x / axis_distance,
                iterated_z / axis_distance,
                power,
            )
        radius_growth = radius**(power - 1.0)
        radius_derivative = power * radius_growth * radius_derivative + 1.0
        powered_radius = radius_growth * radius
        iterated_x = position_x + powered_radius * sin_polar * cos_azimuthal
        iterated_y = position_y - powered_radius * cos_polar
        iterated_z = position_z + powered_radius * sin_polar * sin_azimuthal
    if radius == 0.0:
        return 0.0
    return 0.5 * numpy.log(radius) * radius / radius_derivative


## } MODULE
