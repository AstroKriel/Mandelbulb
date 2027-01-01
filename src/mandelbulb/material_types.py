## { MODULE

##
## === DEPENDENCIES
##

## stdlib
from dataclasses import dataclass

## personal
from hlidskjalf.scenes.surfaces.material_types import Material
from hlidskjalf.vector_operators import Vector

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
class MulticoloredMaterial(Material):
    """
    A material whose colour varies over the fractal, as `palette` says; its glow is strongest in the crevices between bulbs.

    The other fields are those of `Material`, whose `color` tints the whole palette.
    """

    palette: Palette = WHITE
    glossiness: float = 0.75
    highlight_strength: float = 0.4
    reflected_fraction: float = 0.3


##
## === READY-MADE MATERIALS
##

## the colours are chosen by eye
PLAIN: MulticoloredMaterial = MulticoloredMaterial()
GOLD: MulticoloredMaterial = MulticoloredMaterial(
    palette=Palette(
        base_color=(1.0, 0.72, 0.28),
        meridian_color=(0.95, 0.52, 0.16),
        equator_color=(1.0, 0.86, 0.50),
        center_color=(0.62, 0.22, 0.09),
    ),
    glossiness=0.8,
    highlight_strength=2.0,
    reflected_fraction=0.35,
    metalness=1.0,
)
CORAL: MulticoloredMaterial = MulticoloredMaterial(
    palette=Palette(
        base_color=(0.96, 0.45, 0.36),
        meridian_color=(0.98, 0.72, 0.52),
        equator_color=(0.18, 0.72, 0.74),
        center_color=(0.24, 0.30, 0.62),
    ),
    glossiness=0.9,
    highlight_strength=0.4,
    reflected_fraction=0.25,
)
COPPER: MulticoloredMaterial = MulticoloredMaterial(
    palette=Palette(
        base_color=(1.0, 0.56, 0.36),
        meridian_color=(0.94, 0.42, 0.24),
        equator_color=(1.0, 0.74, 0.54),
        center_color=(0.50, 0.18, 0.10),
    ),
    glossiness=0.8,
    highlight_strength=2.0,
    reflected_fraction=0.35,
    metalness=1.0,
)
SILVER: MulticoloredMaterial = MulticoloredMaterial(
    palette=Palette(
        base_color=(0.93, 0.93, 0.95),
        meridian_color=(0.78, 0.80, 0.85),
        equator_color=(1.0, 0.99, 0.96),
        center_color=(0.42, 0.44, 0.50),
    ),
    glossiness=0.85,
    highlight_strength=2.0,
    reflected_fraction=0.35,
    metalness=1.0,
)
PORCELAIN: MulticoloredMaterial = MulticoloredMaterial(
    palette=Palette(
        base_color=(0.98, 0.97, 0.94),
        meridian_color=(0.96, 0.95, 0.93),
        equator_color=(1.0, 0.99, 0.97),
        center_color=(0.80, 0.85, 0.94),
    ),
    glossiness=0.95,
    highlight_strength=0.5,
    reflected_fraction=0.15,
)
OBSIDIAN: MulticoloredMaterial = MulticoloredMaterial(
    palette=Palette(
        base_color=(0.06, 0.06, 0.07),
        meridian_color=(0.05, 0.05, 0.06),
        equator_color=(0.10, 0.08, 0.11),
        center_color=(0.02, 0.02, 0.03),
    ),
    glossiness=0.85,
    highlight_strength=1.5,
    reflected_fraction=0.5,
)
LAVA: MulticoloredMaterial = MulticoloredMaterial(
    palette=Palette(
        base_color=(0.20, 0.16, 0.15),
        meridian_color=(0.16, 0.13, 0.12),
        equator_color=(0.24, 0.20, 0.18),
        center_color=(0.12, 0.09, 0.08),
    ),
    glossiness=0.4,
    highlight_strength=0.2,
    reflected_fraction=0.0,
    glow_color=(5.0, 1.2, 0.15),
)
SOAP_FILM: MulticoloredMaterial = MulticoloredMaterial(
    palette=Palette(
        base_color=(0.95, 0.95, 0.95),
        meridian_color=(0.95, 0.95, 0.95),
        equator_color=(0.95, 0.95, 0.95),
        center_color=(0.95, 0.95, 0.95),
    ),
    glossiness=0.95,
    highlight_strength=0.6,
    reflected_fraction=0.3,
    film_thickness=700.0,
)
BEETLE_SHELL: MulticoloredMaterial = MulticoloredMaterial(
    palette=Palette(
        base_color=(0.75, 0.75, 0.75),
        meridian_color=(0.70, 0.70, 0.70),
        equator_color=(0.85, 0.85, 0.85),
        center_color=(0.35, 0.35, 0.35),
    ),
    glossiness=0.85,
    highlight_strength=1.5,
    reflected_fraction=0.3,
    film_thickness=310.0,
)

MATERIALS: dict[str, MulticoloredMaterial] = {
    "plain": PLAIN,
    "gold": GOLD,
    "coral": CORAL,
    "copper": COPPER,
    "silver": SILVER,
    "porcelain": PORCELAIN,
    "obsidian": OBSIDIAN,
    "lava": LAVA,
    "soap_film": SOAP_FILM,
    "beetle_shell": BEETLE_SHELL,
}

## } MODULE
