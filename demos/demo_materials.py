## { SCRIPT
"""
Save a figure of the Mandelbulb in each of three ready-made materials, named after the material.

Run it with `uv run demos/demo_materials.py`; the figures are saved next to it. To make the ones in `gallery/`, set `SAVE_TO_GALLERY` first.
"""

##
## === DEPENDENCIES
##

## stdlib
import math

from pathlib import Path

## third-party
import matplotlib.pyplot as mpl_plot
import numpy

## personal
from hlidskjalf.scene_types import FloatArray, OrbitalCamera
from hlidskjalf.views import render_pictures
from huginn import manage_log

## local
from mandelbulb import material_types
from mandelbulb.mandelbulb_scene import MandelbulbScene

##
## === GLOBAL PARAMS
##

## larger pictures, averaged over more passes, for the gallery
SAVE_TO_GALLERY: bool = False
OUTPUT_DIR: Path = Path(__file__).parent.parent / "gallery" if SAVE_TO_GALLERY else Path(__file__).parent
NUM_PIXELS: int = 600 if SAVE_TO_GALLERY else 300
NUM_PASSES: int = 12 if SAVE_TO_GALLERY else 4
MATERIAL_NAMES: tuple[str, ...] = ("silver", "coral", "obsidian")
DOTS_PER_INCH: int = 100
## as a fraction of the width of the figure
LABEL_HEIGHT: float = 0.07
LABEL_MARGIN: float = 0.04
ORBITAL_CAMERA: OrbitalCamera = OrbitalCamera(
    target=(0.0, 0.0, 0.0),
    distance=3.0,
    azimuth=0.6,
    elevation=0.3,
    field_of_view=math.radians(50.0),
    num_pixels_x=NUM_PIXELS,
    num_pixels_z=NUM_PIXELS,
)

##
## === PROGRAM MAIN
##


def save_figure(
    *,
    picture: FloatArray,
    label: str,
    figure_path: Path,
) -> None:
    """Save a picture on its own, with its label in the top left."""
    figure_inches = NUM_PIXELS / DOTS_PER_INCH
    fig, ax = mpl_plot.subplots(
        figsize=(figure_inches, figure_inches),
        gridspec_kw={
            "left": 0.0,
            "right": 1.0,
            "bottom": 0.0,
            "top": 1.0,
        },
    )
    ax.imshow(numpy.clip(picture, 0.0, 1.0))
    ax.axis("off")
    ax.text(
        LABEL_MARGIN,
        1.0 - LABEL_MARGIN,
        label,
        transform=ax.transAxes,
        ha="left",
        va="top",
        color="white",
        fontsize=72.0 * LABEL_HEIGHT * figure_inches,  # there are 72 points in an inch
    )
    fig.savefig(figure_path, dpi=DOTS_PER_INCH)
    mpl_plot.close(fig)


def main() -> None:
    manage_log.set_log_file_path(log_file_path=None)
    for material_name in MATERIAL_NAMES:
        manage_log.log_task(f"rendering material: {material_name}")
        picture = render_pictures.render_picture(
            MandelbulbScene(material=material_types.MATERIALS[material_name]),
            orbital_camera=ORBITAL_CAMERA,
            num_passes=NUM_PASSES,
        )
        figure_path = OUTPUT_DIR / f"mandelbulb-material={material_name}.png"
        save_figure(
            picture=picture,
            label=material_name,
            figure_path=figure_path,
        )
        manage_log.log_outcome(
            f"rendered material: {material_name}",
            status=manage_log.OutcomeStatus.SUCCESS,
            items={"file": figure_path},
        )


##
## === ENTRY POINT
##

if __name__ == "__main__":
    main()

## } SCRIPT
