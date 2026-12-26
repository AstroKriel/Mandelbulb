## { MODULE

##
## === DEPENDENCIES
##

## stdlib
from typing import NamedTuple, TypeAlias

## third-party
import numba
import numpy
from numpy.typing import NDArray

## local
from mandelbulb.estimate_distances import estimate_distance

##
## === GLOBAL PARAMS
##

MAX_SURFACE_STEPS: int = 300
MAX_SHADOW_STEPS: int = 64
NUM_OCCLUSION_SAMPLES: int = 5
MAX_OCCLUSION_DISTANCE: float = 1.0
## a mirrored ray starts inside the bounding ball, so it has left the ball after one diameter
MAX_BOUNCE_DISTANCE: float = 4.0

Vector: TypeAlias = tuple[float, float, float]


class LightingParams(NamedTuple):
    """Where the light source is, and the fields of `light_types.Lighting`, in a form that compiled loops can read; numba cannot pass a tuple inside a tuple to a parallel loop."""

    light_x: float
    light_y: float
    light_z: float
    ambient: float
    diffuse: float
    shadow_sharpness: float
    fog_density: float
    max_reflections: int


class MaterialParams(NamedTuple):
    """The fields of `material_types.Material`, in a form that compiled loops can read."""

    specular: float
    shininess: float
    reflection: float


##
## === VECTORS
##


@numba.njit(error_model="numpy")
def _compute_dot(
    vector_a: Vector,
    vector_b: Vector,
) -> float:
    return vector_a[0] * vector_b[0] + vector_a[1] * vector_b[1] + vector_a[2] * vector_b[2]


@numba.njit(error_model="numpy")
def _move_point(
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
def _mirror_direction(
    direction: Vector,
    normal: Vector,
) -> Vector:
    """Reverse the part of the direction that is along the normal."""
    return _move_point(direction, normal, -2.0 * _compute_dot(direction, normal))


##
## === SURFACE
##


@numba.njit(error_model="numpy")
def _find_surface(
    ray_origin: Vector,
    ray_direction: Vector,
    enter_distance: float,
    exit_distance: float,
    power: float,
    hit_tolerance: float,
) -> float:
    """
    Step along a ray until it reaches the fractal; return the distance, or -1 for a miss.

    Each step is as long as the estimated distance, so it should not jump over the surface. A hit is judged relative to the distance travelled, which shows more detail as the camera gets closer.
    """
    distance = enter_distance
    for _ in range(MAX_SURFACE_STEPS):
        if distance >= exit_distance:
            break
        point = _move_point(ray_origin, ray_direction, distance)
        gap = estimate_distance(point[0], point[1], point[2], power)
        if gap < hit_tolerance * distance:
            return distance
        distance += gap
    return -1.0


@numba.njit(error_model="numpy")
def _estimate_normal(
    point: Vector,
    power: float,
    offset: float,
) -> Vector:
    """Estimate which way the surface faces, from how the distance changes on either side of the point."""
    x, y, z = point
    slope_x = estimate_distance(x + offset, y, z, power) - estimate_distance(x - offset, y, z, power)
    slope_y = estimate_distance(x, y + offset, z, power) - estimate_distance(x, y - offset, z, power)
    slope_z = estimate_distance(x, y, z + offset, power) - estimate_distance(x, y, z - offset, power)
    slope_magn = numpy.sqrt(slope_x**2 + slope_y**2 + slope_z**2)
    if slope_magn == 0.0:
        return (0.0, 0.0, 1.0)
    return (slope_x / slope_magn, slope_y / slope_magn, slope_z / slope_magn)


##
## === LIGHT
##


@numba.njit(error_model="numpy")
def _compute_shadow(
    point: Vector,
    light_direction: Vector,
    light_distance: float,
    power: float,
    sharpness: float,
    start_distance: float,
) -> float:
    """Compute the fraction of the light that is not blocked; a ray that only just misses is partly in shadow."""
    visible_fraction = 1.0
    distance = start_distance
    for _ in range(MAX_SHADOW_STEPS):
        if distance >= light_distance:
            break
        shadow_point = _move_point(point, light_direction, distance)
        gap = estimate_distance(shadow_point[0], shadow_point[1], shadow_point[2], power)
        visible_fraction = min(visible_fraction, sharpness * gap / distance)
        if gap < 0.1 * start_distance:
            return 0.0
        distance += gap
    return max(visible_fraction, 0.0)


@numba.njit(error_model="numpy")
def _compute_openness(
    point: Vector,
    normal: Vector,
    power: float,
) -> float:
    """Compute how open the surroundings are, from 0 in a crevice to 1 on open ground."""
    total_occlusion = 0.0
    for sample_index in range(NUM_OCCLUSION_SAMPLES):
        height = (sample_index + 1) * MAX_OCCLUSION_DISTANCE / NUM_OCCLUSION_SAMPLES
        sample_point = _move_point(point, normal, height)
        gap = estimate_distance(sample_point[0], sample_point[1], sample_point[2], power)
        total_occlusion += (height - min(gap, height)) / height
    return 1.0 - total_occlusion / NUM_OCCLUSION_SAMPLES


@numba.njit(error_model="numpy")
def _shade_point(
    point: Vector,
    ray_direction: Vector,
    normal: Vector,
    power: float,
    offset: float,
    lighting_params: LightingParams,
    material_params: MaterialParams,
) -> float:
    """Compute how bright a point on the surface looks: ambient, diffuse, and specular light (the Phong model)."""
    light_position = (lighting_params.light_x, lighting_params.light_y, lighting_params.light_z)
    to_light = _move_point(light_position, point, -1.0)
    light_distance = numpy.sqrt(
        _compute_dot(
            to_light,
            to_light,
        ),
    )
    light_direction = _move_point((0.0, 0.0, 0.0), to_light, 1.0 / light_distance)
    brightness = lighting_params.ambient * _compute_openness(point, normal, power)
    cos_light_angle = _compute_dot(normal, light_direction)
    ## a surface that faces away from the light only gets the ambient part
    if cos_light_angle <= 0.0:
        return brightness
    cos_mirror_angle = max(_compute_dot(_mirror_direction(ray_direction, normal), light_direction), 0.0)
    direct_brightness = (
        lighting_params.diffuse * cos_light_angle +
        material_params.specular * cos_mirror_angle**material_params.shininess
    )
    visible_fraction = _compute_shadow(
        point,
        light_direction,
        light_distance,
        power,
        lighting_params.shadow_sharpness,
        10.0 * offset,
    )
    return brightness + visible_fraction * direct_brightness


##
## === RAYS
##


@numba.njit(error_model="numpy")
def _compute_ray_brightness(
    ray_origin: Vector,
    ray_direction: Vector,
    enter_distance: float,
    exit_distance: float,
    power: float,
    hit_tolerance: float,
    lighting_params: LightingParams,
    material_params: MaterialParams,
) -> float:
    """Follow one ray to the surface and through its reflections; a ray that hits nothing is black."""
    ray_brightness = 0.0
    ray_weight = 1.0
    for bounce_index in range(lighting_params.max_reflections + 1):
        distance = _find_surface(
            ray_origin,
            ray_direction,
            enter_distance,
            exit_distance,
            power,
            hit_tolerance,
        )
        if distance < 0.0:
            break
        offset = hit_tolerance * distance
        point = _move_point(ray_origin, ray_direction, distance)
        normal = _estimate_normal(point, power, offset)
        ray_weight *= numpy.exp(-lighting_params.fog_density * distance)
        mirrored_fraction = material_params.reflection
        if bounce_index == lighting_params.max_reflections:
            mirrored_fraction = 0.0
        surface_brightness = _shade_point(
            point,
            ray_direction,
            normal,
            power,
            offset,
            lighting_params,
            material_params,
        )
        ray_brightness += ray_weight * (1.0 - mirrored_fraction) * surface_brightness
        ray_weight *= mirrored_fraction
        if ray_weight == 0.0:
            break
        ## start the mirrored ray just off the surface, so that it does not hit where it left
        ray_origin = _move_point(point, normal, 2.0 * offset)
        ray_direction = _mirror_direction(ray_direction, normal)
        enter_distance = 10.0 * offset
        exit_distance = MAX_BOUNCE_DISTANCE
    return ray_brightness


@numba.njit(
    parallel=True,
    error_model="numpy",
)
def compute_brightnesses(
    ray_origin: NDArray[numpy.float64],
    ray_directions: NDArray[numpy.float64],
    enter_distances: NDArray[numpy.float64],
    exit_distances: NDArray[numpy.float64],
    power: float,
    hit_tolerance: float,
    lighting_params: LightingParams,
    material_params: MaterialParams,
) -> NDArray[numpy.float64]:
    """Compute the brightness seen along each ray; rays run in parallel."""
    num_rays = ray_directions.shape[0]
    brightnesses = numpy.zeros(num_rays)
    for ray_index in numba.prange(num_rays):
        brightnesses[ray_index] = _compute_ray_brightness(
            (ray_origin[0], ray_origin[1], ray_origin[2]),
            (ray_directions[ray_index, 0], ray_directions[ray_index, 1], ray_directions[ray_index, 2]),
            enter_distances[ray_index],
            exit_distances[ray_index],
            power,
            hit_tolerance,
            lighting_params,
            material_params,
        )
    return brightnesses


## } MODULE
