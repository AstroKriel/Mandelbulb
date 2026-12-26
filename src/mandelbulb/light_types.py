## { MODULE

##
## === DEPENDENCIES
##

## stdlib
import math
from dataclasses import dataclass

## personal
from hlidskjalf.scene_types import FloatArray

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


## } MODULE
