## { MODULE

##
## === DEPENDENCIES
##

## third-party
import numba
import numpy

## local
from mandelbulb import vector_operators
from mandelbulb.vector_operators import Vector

##
## === RANDOM TILTS
##


@numba.njit(error_model="numpy")
def _tilt_direction(
    direction: Vector,
    exponent: float,
) -> Vector:
    """Turn a direction by a random angle, towards a random side; angles come up as often as `cos(angle)^exponent` says."""
    cos_angle = numpy.random.random()**(1.0 / (exponent + 1.0))
    sin_angle = numpy.sqrt(1.0 - cos_angle**2)
    side_angle = 2.0 * numpy.pi * numpy.random.random()
    side_a = sin_angle * numpy.cos(side_angle)
    side_b = sin_angle * numpy.sin(side_angle)
    x, y, z = direction
    ## two unit vectors at right angles to the direction, and to each other (Duff et al., 2017)
    z_sign = 1.0
    if z < 0.0:
        z_sign = -1.0
    shared_a = -1.0 / (z_sign + z)
    shared_b = x * y * shared_a
    return (
        cos_angle * x + side_a * (1.0 + z_sign * x * x * shared_a) + side_b * shared_b,
        cos_angle * y + side_a * z_sign * shared_b + side_b * (z_sign + y * y * shared_a),
        cos_angle * z - side_a * z_sign * x - side_b * y,
    )


##
## === REFLECTIONS
##


@numba.njit(error_model="numpy")
def sample_reflected_direction(
    ray_direction: Vector,
    normal: Vector,
    exponent: float,
) -> Vector:
    """
    Reflect a ray off a surface that may be rough; an infinite `exponent` is a perfect mirror.

    The spread is the shape of a Phong highlight, so averaging many samples blurs the reflection by as much as the highlight.
    """
    mirrored_direction = vector_operators.mirror_direction(ray_direction, normal)
    if numpy.isinf(exponent):
        return mirrored_direction
    reflected_direction = _tilt_direction(mirrored_direction, exponent)
    ## a wide tilt can point into the surface; flip it back out
    if vector_operators.compute_dot(reflected_direction, normal) < 0.0:
        reflected_direction = vector_operators.mirror_direction(reflected_direction, normal)
    return reflected_direction


## } MODULE
