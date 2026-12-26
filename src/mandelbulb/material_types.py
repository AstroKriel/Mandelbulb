## { MODULE

##
## === DEPENDENCIES
##

## stdlib
from dataclasses import dataclass

## local
from mandelbulb.vector_operators import Vector

##
## === DATA TYPES
##


@dataclass(frozen=True)
class Palette:
    """
    The colours that a surface blends between; each is red, green, and blue, between 0 and 1.

    Which colour a point gets depends on where the map takes it; see `trace_orbits.compute_orbit_closeness`.

    Fields
    ---
    - `base_color`:
        For points whose path stays away from the other three.

    - `meridian_color`, `equator_color`, `center_color`:
        For points whose path comes close to that shape; later ones cover earlier ones.
    """

    base_color: Vector
    meridian_color: Vector
    equator_color: Vector
    center_color: Vector

    def __post_init__(
        self,
    ) -> None:
        for color in (self.base_color, self.meridian_color, self.equator_color, self.center_color):
            if not (min(color) >= 0.0 and max(color) <= 1.0):
                raise ValueError(f"colours must be between 0 and 1; got {color}.")


WHITE: Palette = Palette(
    base_color=(1.0, 1.0, 1.0),
    meridian_color=(1.0, 1.0, 1.0),
    equator_color=(1.0, 1.0, 1.0),
    center_color=(1.0, 1.0, 1.0),
)


@dataclass(frozen=True)
class Material:
    """
    What the surface is made of.

    Fields
    ---
    - `palette`:
        The colours of the surface itself; highlights keep the colour of the light.

    - `specular`:
        How bright the highlights are.

    - `shininess`:
        Larger values give smaller highlights.

    - `reflection`:
        The fraction of the brightness that comes from the mirrored ray, between 0 and 1.
    """

    palette: Palette = WHITE
    specular: float = 0.4
    shininess: float = 30.0
    reflection: float = 0.3

    def __post_init__(
        self,
    ) -> None:
        if not 0.0 <= self.reflection <= 1.0:
            raise ValueError(f"`reflection` must be between 0 and 1; got {self.reflection}.")


##
## === READY-MADE MATERIALS
##

## the colours are chosen by eye
PLAIN: Material = Material()
GOLD: Material = Material(
    palette=Palette(
        base_color=(1.0, 0.72, 0.28),
        meridian_color=(0.95, 0.52, 0.16),
        equator_color=(1.0, 0.86, 0.50),
        center_color=(0.62, 0.22, 0.09),
    ),
)
CORAL: Material = Material(
    palette=Palette(
        base_color=(0.96, 0.45, 0.36),
        meridian_color=(0.98, 0.72, 0.52),
        equator_color=(0.18, 0.72, 0.74),
        center_color=(0.24, 0.30, 0.62),
    ),
)

MATERIALS: dict[str, Material] = {
    "plain": PLAIN,
    "gold": GOLD,
    "coral": CORAL,
}

## } MODULE
