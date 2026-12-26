## { MODULE

##
## === DEPENDENCIES
##

## stdlib
import math
from dataclasses import dataclass, field

## third-party
import numpy

## personal
from hlidskjalf import compute_intersections
from hlidskjalf.scene_types import Ball, FloatArray

## local
from mandelbulb import _shade_surface, estimate_distances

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
class Lighting:
    """
    How the surface is lit; brightness is between 0 and 1, and brighter is clipped.

    The lamp follows the viewer, so there is no dark side to rotate into.

    Fields
    ---
    - `light_azimuth`:
        How far the lamp is turned from the viewer about the z axis, in radians; anticlockwise from above.

    - `light_height`:
        How far the lamp is above the viewer.

    - `shininess`:
        Larger values give smaller highlights.

    - `shadow_sharpness`:
        Larger values give shadows with harder edges.

    - `fog_density`:
        How quickly the surface fades with distance, in inverse length.

    - `reflection`:
        The fraction of the brightness that comes from the mirrored ray.

    - `max_reflections`:
        How many times a ray may bounce.
    """

    light_azimuth: float = -0.6
    light_height: float = 1.5
    ambient: float = 0.25
    diffuse: float = 1.0
    specular: float = 0.4
    shininess: float = 30.0
    shadow_sharpness: float = 16.0
    fog_density: float = 0.03
    reflection: float = 0.3
    max_reflections: int = 2

    def compute_light_position(
        self,
        viewer_position: FloatArray,
    ) -> tuple[float, float, float]:
        cos_azimuth = math.cos(self.light_azimuth)
        sin_azimuth = math.sin(self.light_azimuth)
        viewer_x, viewer_y, viewer_z = viewer_position
        return (
            float(cos_azimuth * viewer_x - sin_azimuth * viewer_y),
            float(sin_azimuth * viewer_x + cos_azimuth * viewer_y),
            float(viewer_z + self.light_height),
        )


@dataclass(frozen=True)
class MandelbulbScene:
    """
    The Mandelbulb, lit by one lamp, on a black background.

    Fields
    ---
    - `power`:
        The power that the map raises points to; larger values give more bulbs. Must be more than 1.

    - `hit_tolerance`:
        How close a ray must get to count as a hit, as a fraction of the distance it has travelled.
    """

    power: float = 8.0
    lighting: Lighting = field(default_factory=Lighting)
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
        """Compute the shade of gray seen along each ray; shape (num_rays, 3)."""
        enter_distances, exit_distances = compute_intersections.compute_ball_interval(
            ray_origin=ray_origin,
            ray_directions=ray_directions,
            ball=BOUNDING_BALL,
        )
        light_x, light_y, light_z = self.lighting.compute_light_position(ray_origin)
        brightnesses = _shade_surface.compute_brightnesses(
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
                specular=self.lighting.specular,
                shininess=self.lighting.shininess,
                shadow_sharpness=self.lighting.shadow_sharpness,
                fog_density=self.lighting.fog_density,
                reflection=self.lighting.reflection,
                max_reflections=self.lighting.max_reflections,
            ),
        )
        return numpy.repeat(numpy.minimum(brightnesses, 1.0)[:, numpy.newaxis], 3, axis=1)


## } MODULE
