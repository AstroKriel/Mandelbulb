## { MODULE

##
## === DEPENDENCIES
##

## stdlib
from typing import TypeAlias

## third-party
import numba

##
## === TYPE ALIASES
##

Vector: TypeAlias = tuple[float, float, float]

##
## === VECTORS
##


@numba.njit(error_model="numpy")
def compute_dot(
    vector_a: Vector,
    vector_b: Vector,
) -> float:
    return vector_a[0] * vector_b[0] + vector_a[1] * vector_b[1] + vector_a[2] * vector_b[2]


@numba.njit(error_model="numpy")
def move_point(
    point: Vector,
    direction: Vector,
    distance: float,
) -> Vector:
    return (
        point[0] + distance * direction[0],
        point[1] + distance * direction[1],
        point[2] + distance * direction[2],
    )


@numba.njit(error_model="numpy")
def mirror_direction(
    direction: Vector,
    normal: Vector,
) -> Vector:
    """Reverse the part of the direction that is along the normal."""
    return move_point(direction, normal, -2.0 * compute_dot(direction, normal))


@numba.njit(error_model="numpy")
def multiply_vectors(
    vector_a: Vector,
    vector_b: Vector,
) -> Vector:
    """Multiply component by component, as when a coloured surface tints light."""
    return (vector_a[0] * vector_b[0], vector_a[1] * vector_b[1], vector_a[2] * vector_b[2])


@numba.njit(error_model="numpy")
def blend_vectors(
    vector_a: Vector,
    vector_b: Vector,
    weight: float,
) -> Vector:
    """Move from the first vector, at weight 0, to the second, at weight 1."""
    return (
        vector_a[0] + weight * (vector_b[0] - vector_a[0]),
        vector_a[1] + weight * (vector_b[1] - vector_a[1]),
        vector_a[2] + weight * (vector_b[2] - vector_a[2]),
    )


## } MODULE
