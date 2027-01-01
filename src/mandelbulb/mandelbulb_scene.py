## { MODULE

##
## === DEPENDENCIES
##

## stdlib
from collections.abc import Sequence
from dataclasses import dataclass, field
from functools import cached_property

## third-party
import numpy

## personal
from hlidskjalf.backdrop import Backdrop, BackdropNoise
from hlidskjalf.scene_types import Ball, FloatArray
from hlidskjalf.scenes.surfaces.light_types import Lighting, LightSource
from hlidskjalf.scenes.surfaces.surface_scene import SurfaceScene
from hlidskjalf.scenes.surfaces.surface_types import Surface

## local
from mandelbulb import color_surface, estimate_distances
from mandelbulb.material_types import MulticoloredMaterial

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
    backdrop_noise=BackdropNoise(),
)
## a little fog, so that parts further away look further away
DEFAULT_LIGHTING: Lighting = Lighting(fog_density=0.03)

##
## === DATA TYPES
##


@dataclass(frozen=True)
class MandelbulbScene:
    """
    The Mandelbulb, lit by any number of light sources, in front of a backdrop.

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
    material: MulticoloredMaterial = MulticoloredMaterial()
    light_sources: Sequence[LightSource] = (LightSource(), )
    lighting: Lighting = DEFAULT_LIGHTING
    backdrop: Backdrop = DEFAULT_BACKDROP
    hit_tolerance: float = 5e-4
    random_generator: numpy.random.Generator = field(default_factory=lambda: numpy.random.default_rng(0))

    def __post_init__(
        self,
    ) -> None:
        if not self.power > 1.0:
            raise ValueError(f"`power` must be more than 1; got {self.power}.")

    @cached_property
    def surface_scene(
        self,
    ) -> SurfaceScene:
        """The same scene, in the form that `hlidskjalf` renders."""
        palette = self.material.palette
        palette_colors = numpy.array(
            [
                palette.base_color,
                palette.meridian_color,
                palette.equator_color,
                palette.center_color,
            ],
        )
        surface = Surface(
            signed_distance_fn=estimate_distances.estimate_distance,
            signed_distance_params=(self.power, ),
            bounding_ball=BOUNDING_BALL,
            material=self.material,
            color_fn=color_surface.compute_surface_color,
            color_params=(self.power, palette_colors),
            glow_fn=color_surface.compute_glow_strength,
            glow_params=(self.power, ),
        )
        return SurfaceScene(
            surfaces=[surface],
            light_sources=self.light_sources,
            lighting=self.lighting,
            backdrop=self.backdrop,
            hit_tolerance=self.hit_tolerance,
            random_generator=self.random_generator,
        )

    def compute_ray_colors(
        self,
        *,
        ray_origin: FloatArray,
        ray_directions: FloatArray,
    ) -> FloatArray:
        """Compute the colour seen along each ray, which may be brighter than 1; shape (num_rays, 3)."""
        return self.surface_scene.compute_ray_colors(
            ray_origin=ray_origin,
            ray_directions=ray_directions,
        )


## } MODULE
