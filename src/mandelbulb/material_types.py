## { MODULE

##
## === DEPENDENCIES
##

## stdlib
import math
from dataclasses import dataclass

## local
from mandelbulb.vector_operators import Vector

##
## === GLOBAL PARAMS
##

## a light source is not a point, so even a perfect mirror shows a highlight a few degrees wide
SHARPEST_HIGHLIGHT_EXPONENT: float = 300.0
## the highlight that `specular` describes; about what the default glossiness gives
REFERENCE_HIGHLIGHT_EXPONENT: float = 30.0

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
        The colours of the surface itself.

    - `glossiness`:
        How smooth the surface is, from 0 (rough) to 1 (a mirror); sets the size of highlights and the blur of reflections together. Below 1, each picture is noisy, and averaging many gives the right answer.

    - `specular`:
        How bright the highlights are at the default glossiness. Smoother surfaces gather the same light into smaller, brighter highlights.

    - `reflection`:
        The fraction of the brightness that comes from the mirrored ray, between 0 and 1.

    - `metalness`:
        How strongly the surface tints its highlights and reflections, from 0 (like glazed ceramic) to 1 (like metal).
    """

    palette: Palette = WHITE
    glossiness: float = 0.75
    specular: float = 0.4
    reflection: float = 0.3
    metalness: float = 0.0

    def __post_init__(
        self,
    ) -> None:
        for param_name, value in (
            ("glossiness", self.glossiness),
            ("reflection", self.reflection),
            ("metalness", self.metalness),
        ):
            if not 0.0 <= value <= 1.0:
                raise ValueError(f"`{param_name}` must be between 0 and 1; got {value}.")

    @property
    def reflection_exponent(
        self,
    ) -> float:
        """The power of the cosine that describes how far reflections spread; infinite for a mirror."""
        roughness = 1.0 - self.glossiness
        if roughness == 0.0:
            return math.inf
        else:
            return 2.0 / roughness**2

    @property
    def highlight_exponent(
        self,
    ) -> float:
        """The same for highlights, which are also spread by the size of the light source."""
        return 1.0 / (1.0 / self.reflection_exponent + 1.0 / SHARPEST_HIGHLIGHT_EXPONENT)

    @property
    def highlight_brightness(
        self,
    ) -> float:
        """The brightness at the middle of a highlight; it changes with glossiness so that the total light does not."""
        ## the light in a highlight goes as peak / (exponent + 2)
        return self.specular * (self.highlight_exponent + 2.0) / (REFERENCE_HIGHLIGHT_EXPONENT + 2.0)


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
    glossiness=0.8,
    specular=2.0,
    reflection=0.35,
    metalness=1.0,
)
CORAL: Material = Material(
    palette=Palette(
        base_color=(0.96, 0.45, 0.36),
        meridian_color=(0.98, 0.72, 0.52),
        equator_color=(0.18, 0.72, 0.74),
        center_color=(0.24, 0.30, 0.62),
    ),
    glossiness=0.9,
    specular=0.4,
    reflection=0.25,
)

MATERIALS: dict[str, Material] = {
    "plain": PLAIN,
    "gold": GOLD,
    "coral": CORAL,
}

## } MODULE
