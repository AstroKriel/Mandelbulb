## { MODULE

##
## === DEPENDENCIES
##

## stdlib
from dataclasses import dataclass, field

## third-party
import numpy

## personal
from hlidskjalf import compute_intersections
from hlidskjalf.backdrop import Backdrop, BackdropNoise
from hlidskjalf.scene_types import Ball, FloatArray

## local
from mandelbulb import _follow_rays, _shade_surface, estimate_distances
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
## dim, so that the surface stands out; without the noise, it would look the same from every side
DEFAULT_BACKDROP: Backdrop = Backdrop(
    zenith_color=(0.55, 0.62, 0.74),
    horizon_color=(0.06, 0.07, 0.10),
    noise=BackdropNoise(),
)

##
## === SCENE
##


@dataclass(frozen=True)
class MandelbulbScene:
    """
    The Mandelbulb, lit by one light source, in front of a backdrop.

    The backdrop is seen behind the surface and in its reflections, but does not light it: ambient light is set in `Lighting`.

    Fields
    ---
    - `power`:
        The power that the map raises points to; larger values give more bulbs. Must be more than 1.

    - `hit_tolerance`:
        How close a ray must get to count as a hit, as a fraction of the distance it has travelled.

    - `random_generator`:
        Tilts the mirrored rays, for a glossiness below 1. It moves on with every picture, so that no two have the same noise.
    """

    power: float = 8.0
    material: Material = Material()
    light_source: LightSource = LightSource()
    lighting: Lighting = Lighting()
    backdrop: Backdrop = DEFAULT_BACKDROP
    hit_tolerance: float = 5e-4
    random_generator: numpy.random.Generator = field(default_factory=lambda: numpy.random.default_rng(0))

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
        """Compute the colour seen along each ray, which may be brighter than 1; shape (num_rays, 3)."""
        enter_distances, exit_distances = compute_intersections.compute_ball_interval(
            ray_origin=ray_origin,
            ray_directions=ray_directions,
            ball=BOUNDING_BALL,
        )
        light_x, light_y, light_z = self.light_source.compute_position(ray_origin)
        palette = self.material.palette
        glow_red, glow_green, glow_blue = self.material.glow_color
        return _follow_rays.compute_ray_colors(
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
                reflection_exponent=self.material.reflection_exponent,
                highlight_exponent=self.material.highlight_exponent,
                highlight_brightness=self.material.highlight_brightness,
                reflection=self.material.reflection,
                metalness=self.material.metalness,
                film_thickness=self.material.film_thickness,
                glow_red=glow_red,
                glow_green=glow_green,
                glow_blue=glow_blue,
            ),
            palette_colors=numpy.array(
                [
                    palette.base_color,
                    palette.meridian_color,
                    palette.equator_color,
                    palette.center_color,
                ],
            ),
            backdrop_params=self.backdrop.params,
            ray_seeds=self.random_generator.integers(
                low=0,
                high=2**32,
                size=ray_directions.shape[0],
            ),
        )


## } MODULE
