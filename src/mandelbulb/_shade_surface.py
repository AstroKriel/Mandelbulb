## { MODULE

##
## === DEPENDENCIES
##

## stdlib
from typing import NamedTuple

## third-party
import numba
import numpy
from numpy.typing import NDArray

## local
from mandelbulb import (
    compute_film_colors,
    sample_reflections,
    shine_surroundings,
    trace_orbits,
    vector_operators,
)
from mandelbulb.estimate_distances import estimate_distance
from mandelbulb.vector_operators import Vector

##
## === GLOBAL PARAMS
##

MAX_SURFACE_STEPS: int = 300
MAX_SHADOW_STEPS: int = 64
NUM_OCCLUSION_SAMPLES: int = 5
MAX_OCCLUSION_DISTANCE: float = 1.0
## a mirrored ray starts inside the bounding ball, so it has left the ball after one diameter
MAX_BOUNCE_DISTANCE: float = 4.0
## larger values keep the glow to the points whose path comes closest to the centre, which lie in the crevices
GLOW_EXPONENT: float = 3.0

##
## === DATA TYPES
##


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
    """The numbers that describe a `material_types.Material`, in a form that compiled loops can read."""

    reflection_exponent: float
    highlight_exponent: float
    highlight_brightness: float
    reflection: float
    metalness: float
    film_thickness: float
    glow_red: float
    glow_green: float
    glow_blue: float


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
        point = vector_operators.move_point(ray_origin, ray_direction, distance)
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


@numba.njit(error_model="numpy")
def _blend_palette(
    orbit_closeness: Vector,
    palette_colors: NDArray[numpy.float64],
) -> Vector:
    """Blend the palette by where the map takes a point; see `trace_orbits.compute_orbit_closeness`."""
    center_closeness, equator_closeness, meridian_closeness = orbit_closeness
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
        shadow_point = vector_operators.move_point(point, light_direction, distance)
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
        sample_point = vector_operators.move_point(point, normal, height)
        gap = estimate_distance(sample_point[0], sample_point[1], sample_point[2], power)
        total_occlusion += (height - min(gap, height)) / height
    ## gaps inside the fractal are negative, which could block more than all of the light
    return max(1.0 - total_occlusion / NUM_OCCLUSION_SAMPLES, 0.0)


@numba.njit(error_model="numpy")
def _shade_point(
    point: Vector,
    ray_direction: Vector,
    normal: Vector,
    power: float,
    offset: float,
    lighting_params: LightingParams,
    material_params: MaterialParams,
    surface_color: Vector,
    mirror_color: Vector,
) -> Vector:
    """Compute how a point on the surface looks; `surface_color` tints the ambient and diffuse light, and `mirror_color` the highlight (the Phong model)."""
    light_position = (lighting_params.light_x, lighting_params.light_y, lighting_params.light_z)
    to_light = vector_operators.move_point(light_position, point, -1.0)
    light_distance = numpy.sqrt(
        vector_operators.compute_dot(
            to_light,
            to_light,
        ),
    )
    light_direction = vector_operators.move_point((0.0, 0.0, 0.0), to_light, 1.0 / light_distance)
    tinted_brightness = lighting_params.ambient * _compute_openness(point, normal, power)
    cos_light_angle = vector_operators.compute_dot(normal, light_direction)
    ## a surface that faces away from the light only gets the ambient part
    if cos_light_angle <= 0.0:
        return vector_operators.move_point((0.0, 0.0, 0.0), surface_color, tinted_brightness)
    mirrored_direction = vector_operators.mirror_direction(ray_direction, normal)
    cos_mirror_angle = max(vector_operators.compute_dot(mirrored_direction, light_direction), 0.0)
    visible_fraction = _compute_shadow(
        point,
        light_direction,
        light_distance,
        power,
        lighting_params.shadow_sharpness,
        10.0 * offset,
    )
    tinted_brightness += visible_fraction * lighting_params.diffuse * cos_light_angle
    highlight = (
        visible_fraction * material_params.highlight_brightness *
        cos_mirror_angle**material_params.highlight_exponent
    )
    return vector_operators.move_point(
        vector_operators.move_point((0.0, 0.0, 0.0), mirror_color, highlight),
        surface_color,
        tinted_brightness,
    )


##
## === RAYS
##


@numba.njit(error_model="numpy")
def _compute_ray_color(
    ray_origin: Vector,
    ray_direction: Vector,
    enter_distance: float,
    exit_distance: float,
    power: float,
    hit_tolerance: float,
    lighting_params: LightingParams,
    material_params: MaterialParams,
    palette_colors: NDArray[numpy.float64],
    sky_colors: NDArray[numpy.float64],
    bright_areas_table: NDArray[numpy.float64],
) -> Vector:
    """Follow one ray to the surface and through its reflections; a ray that hits nothing at first is black. Metals tint what they mirror."""
    ray_color = (0.0, 0.0, 0.0)
    ray_weight = (1.0, 1.0, 1.0)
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
            ## the viewer looks at a black background, so only mirrored rays see the surroundings
            if bounce_index > 0:
                surroundings_color = shine_surroundings.compute_surroundings_color(
                    ray_direction,
                    sky_colors,
                    bright_areas_table,
                )
                ray_color = vector_operators.move_point(
                    ray_color,
                    vector_operators.multiply_vectors(ray_weight, surroundings_color),
                    1.0,
                )
            break
        offset = hit_tolerance * distance
        point = vector_operators.move_point(ray_origin, ray_direction, distance)
        normal = _estimate_normal(point, power, offset)
        mirrored_fraction = material_params.reflection
        if bounce_index == lighting_params.max_reflections:
            mirrored_fraction = 0.0
        orbit_closeness = trace_orbits.compute_orbit_closeness(point, power)
        surface_color = _blend_palette(orbit_closeness, palette_colors)
        mirror_color = vector_operators.blend_vectors(
            (1.0, 1.0, 1.0),
            surface_color,
            material_params.metalness,
        )
        if material_params.film_thickness > 0.0:
            cos_view_angle = min(abs(vector_operators.compute_dot(ray_direction, normal)), 1.0)
            film_color = compute_film_colors.compute_film_color(
                cos_view_angle,
                material_params.film_thickness,
            )
            surface_color = vector_operators.multiply_vectors(surface_color, film_color)
            mirror_color = vector_operators.multiply_vectors(mirror_color, film_color)
        point_color = _shade_point(
            point,
            ray_direction,
            normal,
            power,
            offset,
            lighting_params,
            material_params,
            surface_color,
            mirror_color,
        )
        ## a glow needs no light source, so shadows leave it alone
        point_color = vector_operators.move_point(
            point_color,
            (material_params.glow_red, material_params.glow_green, material_params.glow_blue),
            orbit_closeness[0]**GLOW_EXPONENT,
        )
        fog_transmittance = numpy.exp(-lighting_params.fog_density * distance)
        ray_color = vector_operators.move_point(
            ray_color,
            vector_operators.multiply_vectors(ray_weight, point_color),
            fog_transmittance * (1.0 - mirrored_fraction),
        )
        if mirrored_fraction == 0.0:
            break
        ray_weight = vector_operators.move_point(
            (0.0, 0.0, 0.0),
            vector_operators.multiply_vectors(ray_weight, mirror_color),
            fog_transmittance * mirrored_fraction,
        )
        ## start the mirrored ray just off the surface, so that it does not hit where it left
        ray_origin = vector_operators.move_point(point, normal, 2.0 * offset)
        ray_direction = sample_reflections.sample_reflected_direction(
            ray_direction,
            normal,
            material_params.reflection_exponent,
        )
        enter_distance = 10.0 * offset
        exit_distance = MAX_BOUNCE_DISTANCE
    return ray_color


@numba.njit(
    parallel=True,
    error_model="numpy",
)
def compute_ray_colors(
    ray_origin: NDArray[numpy.float64],
    ray_directions: NDArray[numpy.float64],
    enter_distances: NDArray[numpy.float64],
    exit_distances: NDArray[numpy.float64],
    power: float,
    hit_tolerance: float,
    lighting_params: LightingParams,
    material_params: MaterialParams,
    palette_colors: NDArray[numpy.float64],
    sky_colors: NDArray[numpy.float64],
    bright_areas_table: NDArray[numpy.float64],
    ray_seeds: NDArray[numpy.int64],
) -> NDArray[numpy.float64]:
    """
    Compute the colour seen along each ray; rays run in parallel, and the shape is (num_rays, 3).

    Parameters
    ---
    - `palette_colors`:
        Shape (4, 3); the fields of `material_types.Palette`, in order.

    - `sky_colors`, `bright_areas_table`:
        From the functions of the same names in `shine_surroundings`.

    - `ray_seeds`:
        One for each ray, so that the random tilts do not depend on which thread follows it.
    """
    num_rays = ray_directions.shape[0]
    ray_colors = numpy.zeros((num_rays, 3))
    for ray_index in numba.prange(num_rays):
        numpy.random.seed(ray_seeds[ray_index])
        ray_color = _compute_ray_color(
            (ray_origin[0], ray_origin[1], ray_origin[2]),
            (ray_directions[ray_index, 0], ray_directions[ray_index, 1], ray_directions[ray_index, 2]),
            enter_distances[ray_index],
            exit_distances[ray_index],
            power,
            hit_tolerance,
            lighting_params,
            material_params,
            palette_colors,
            sky_colors,
            bright_areas_table,
        )
        for channel_index in range(3):
            ray_colors[ray_index, channel_index] = ray_color[channel_index]
    return ray_colors


## } MODULE
