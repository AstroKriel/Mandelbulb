## { MODULE

##
## === DEPENDENCIES
##

## stdlib
import math
from dataclasses import dataclass

## personal
from hlidskjalf.scene_types import FloatArray

## local
from mandelbulb.vector_operators import Vector

##
## === DATA TYPES
##


@dataclass(frozen=True)
class LightSource:
    """
    Where the light comes from; it follows the viewer, so there is no dark side to rotate into.

    Fields
    ---
    - `azimuth`:
        How far the light source is turned from the viewer about the z axis, in radians; anticlockwise from above.

    - `height`:
        How far the light source is above the viewer.
    """

    azimuth: float = -0.6
    height: float = 1.5

    def compute_position(
        self,
        viewer_position: FloatArray,
    ) -> tuple[float, float, float]:
        cos_azimuth = math.cos(self.azimuth)
        sin_azimuth = math.sin(self.azimuth)
        viewer_x, viewer_y, viewer_z = viewer_position
        return (
            float(cos_azimuth * viewer_x - sin_azimuth * viewer_y),
            float(sin_azimuth * viewer_x + cos_azimuth * viewer_y),
            float(viewer_z + self.height),
        )


@dataclass(frozen=True)
class Lighting:
    """
    How light behaves in the scene, whatever it falls on; a brightness of 1 is white, and pictures clip anything brighter.

    Fields
    ---
    - `ambient`:
        The brightness that arrives from all around.

    - `diffuse`:
        The brightness that arrives straight from the light source.

    - `shadow_sharpness`:
        Larger values give shadows with harder edges.

    - `fog_density`:
        How quickly the surface fades with distance, in inverse length.

    - `max_reflections`:
        How many times a ray may bounce.
    """

    ambient: float = 0.25
    diffuse: float = 1.0
    shadow_sharpness: float = 16.0
    fog_density: float = 0.03
    max_reflections: int = 2


@dataclass(frozen=True)
class BrightArea:
    """
    A soft patch of light in the surroundings, such as a window; it follows the viewer, like the light source.

    Fields
    ---
    - `azimuth`:
        How far it is turned from the viewer about the z axis, in radians; anticlockwise from above.

    - `elevation`:
        Its angle above the horizon, in radians.

    - `half_width`:
        The angle from its middle to where it is half as bright, in radians, between 0 and pi/2.

    - `color`:
        The light from its middle; may be brighter than 1.
    """

    azimuth: float
    elevation: float
    half_width: float
    color: Vector

    def __post_init__(
        self,
    ) -> None:
        if not 0.0 < self.half_width < 0.5 * math.pi:
            raise ValueError(f"`half_width` must be between 0 and pi/2; got {self.half_width}.")


@dataclass(frozen=True)
class Surroundings:
    """
    What the surface can reflect besides itself; seen only in reflections, so the background stays black.

    It lights nothing else: ambient light is set in `Lighting`.

    Fields
    ---
    - `horizon_color`:
        The sky at the horizon, and everything below it.

    - `zenith_color`:
        The sky straight up.
    """

    horizon_color: Vector = (0.10, 0.11, 0.14)
    zenith_color: Vector = (0.40, 0.45, 0.54)
    bright_areas: tuple[BrightArea, ...] = (
        BrightArea(
            azimuth=-0.6,
            elevation=0.9,
            half_width=0.33,
            color=(2.0, 1.95, 1.9),
        ),
        BrightArea(
            azimuth=-1.5,
            elevation=0.3,
            half_width=0.26,
            color=(1.6, 1.3, 1.0),
        ),
    )


EMPTY_SPACE: Surroundings = Surroundings(
    horizon_color=(0.0, 0.0, 0.0),
    zenith_color=(0.0, 0.0, 0.0),
    bright_areas=(),
)

## } MODULE
