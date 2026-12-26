## { MODULE

##
## === DEPENDENCIES
##

## stdlib
from dataclasses import dataclass

## third-party
import numpy

## personal
from hlidskjalf import compute_intersections
from hlidskjalf.scene_types import Ball, FloatArray

## local
from mandelbulb import _shade_surface, estimate_distances
from mandelbulb.light_types import Lighting, LightSource
from mandelbulb.material_types import Material

##
## === GLOBAL PARAMS
##

## rays that miss this ball miss the fractal too
BOUNDING_BALL: Ball = Ball(
    center=(0.0, 0.0, 0.0),
    radius=estimate_distances.ESCAPE_RADIUS,
)

##
## === SCENE
##


@dataclass(frozen=True)
class MandelbulbScene:
    """
    The Mandelbulb, lit by one light source, on a black background.

    Fields
    ---
    - `power`:
        The power that the map raises points to; larger values give more bulbs. Must be more than 1.

    - `hit_tolerance`:
        How close a ray must get to count as a hit, as a fraction of the distance it has travelled.
    """

    power: float = 8.0
    material: Material = Material()
    light_source: LightSource = LightSource()
    lighting: Lighting = Lighting()
    hit_tolerance: float = 5e-4

    def __post_init__(
        self,
    ) -> None:
        if not self.power > 1.0:
            raise ValueError(f"`power` must be more than 1; got {self.power}.")
        if not self.hit_tolerance > 0.0:
            raise ValueError(f"`hit_tolerance` must be positive; got {self.hit_tolerance}.")

    def compute_ray_colors(
        self,
        *,
        ray_origin: FloatArray,
        ray_directions: FloatArray,
    ) -> FloatArray:
        """Compute the colour seen along each ray; shape (num_rays, 3)."""
        enter_distances, exit_distances = compute_intersections.compute_ball_interval(
            ray_origin=ray_origin,
            ray_directions=ray_directions,
            ball=BOUNDING_BALL,
        )
        light_x, light_y, light_z = self.light_source.compute_position(ray_origin)
        palette = self.material.palette
        ray_colors = _shade_surface.compute_ray_colors(
            ray_origin=ray_origin,
            ray_directions=ray_directions,
            enter_distances=enter_distances,
            exit_distances=exit_distances,
            power=self.power,
            hit_tolerance=self.hit_tolerance,
            lighting_params=_shade_surface.LightingParams(
                light_x=light_x,
                light_y=light_y,
                light_z=light_z,
                ambient=self.lighting.ambient,
                diffuse=self.lighting.diffuse,
                shadow_sharpness=self.lighting.shadow_sharpness,
                fog_density=self.lighting.fog_density,
                max_reflections=self.lighting.max_reflections,
            ),
            material_params=_shade_surface.MaterialParams(
                specular=self.material.specular,
                shininess=self.material.shininess,
                reflection=self.material.reflection,
            ),
            palette_colors=numpy.array(
                [
                    palette.base_color,
                    palette.meridian_color,
                    palette.equator_color,
                    palette.center_color,
                ],
            ),
        )
        return numpy.minimum(ray_colors, 1.0)


## } MODULE
