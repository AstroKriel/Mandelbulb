## { MODULE

##
## === DEPENDENCIES
##

## stdlib
import math
from dataclasses import dataclass

##
## === DATA TYPES
##


@dataclass(frozen=True)
class LightSource:
    """
    Where the light comes from; it is fixed in space, like the backdrop, so one side of the scene is lit and the other is in shadow.

    The angles mean the same as those of `OrbitCamera`: a viewer with the same two looks straight along the light.

    Fields
    ---
    - `azimuth`:
        Angle around the z axis, in radians; anticlockwise when seen from above, and zero on the -y side.

    - `elevation`:
        Angle above the horizontal plane, in radians.

    - `distance`:
        How far it is from the centre of the scene.
    """

    azimuth: float = 0.0
    elevation: float = 1.0
    distance: float = 5.0

    def compute_position(
        self,
    ) -> tuple[float, float, float]:
        horizontal_distance = self.distance * math.cos(self.elevation)
        return (
            horizontal_distance * math.sin(self.azimuth),
            -horizontal_distance * math.cos(self.azimuth),
            self.distance * math.sin(self.elevation),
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

    ambient: float = 0.5
    diffuse: float = 1.0
    shadow_sharpness: float = 16.0
    fog_density: float = 0.03
    max_reflections: int = 2


## } MODULE
