## { MODULE

##
## === DEPENDENCIES
##

## third-party
import numba
import numpy
from numpy.typing import NDArray

## local
from mandelbulb import (
    _shade_surface,
    compute_film_colors,
    sample_reflections,
    shine_surroundings,
    trace_orbits,
    vector_operators,
)
from mandelbulb._shade_surface import LightingParams, MaterialParams
from mandelbulb.vector_operators import Vector

##
## === GLOBAL PARAMS
##

## a mirrored ray starts inside the bounding ball, so it has left the ball after one diameter
MAX_BOUNCE_DISTANCE: float = 4.0
## larger values keep the glow to the points whose path comes closest to the centre, which lie in the crevices
GLOW_EXPONENT: float = 3.0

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
        distance = _shade_surface.find_surface(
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
        normal = _shade_surface.estimate_normal(point, power, offset)
        mirrored_fraction = material_params.reflection
        if bounce_index == lighting_params.max_reflections:
            mirrored_fraction = 0.0
        orbit_closeness = trace_orbits.compute_orbit_closeness(point, power)
        surface_color = _shade_surface.blend_palette(orbit_closeness, palette_colors)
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
        point_color = _shade_surface.shade_point(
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
