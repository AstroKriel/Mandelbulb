## { MODULE

##
## === DEPENDENCIES
##

## stdlib
from dataclasses import dataclass

##
## === DATA TYPES
##


@dataclass(frozen=True)
class Material:
    """
    What the surface is made of.

    Fields
    ---
    - `specular`:
        How bright the highlights are.

    - `shininess`:
        Larger values give smaller highlights.

    - `reflection`:
        The fraction of the brightness that comes from the mirrored ray, between 0 and 1.
    """

    specular: float = 0.4
    shininess: float = 30.0
    reflection: float = 0.3

    def __post_init__(
        self,
    ) -> None:
        if not 0.0 <= self.reflection <= 1.0:
            raise ValueError(f"`reflection` must be between 0 and 1; got {self.reflection}.")


## } MODULE
