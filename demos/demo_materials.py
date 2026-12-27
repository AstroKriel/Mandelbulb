## { SCRIPT
"""
Save a figure of the Mandelbulb in three of the ready-made materials, side by side.

Run it with `uv run demos/demo_materials.py`; the figure is saved next to it. To make the one in `gallery/`, set `SAVE_TO_GALLERY` first.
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
from hlidskjalf import render_pictures
from hlidskjalf.scene_types import OrbitCamera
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
MATERIAL_NAMES: tuple[str, ...] = ("silver", "coral", "copper")
DOTS_PER_INCH: int = 100
## as a fraction of the width of a panel
LABEL_HEIGHT: float = 0.07
LABEL_MARGIN: float = 0.04
CAMERA: OrbitCamera = OrbitCamera(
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


def main() -> None:
    manage_log.set_log_file_path(log_file_path=None)
    panel_inches = NUM_PIXELS / DOTS_PER_INCH
    fig, axs = mpl_plot.subplots(
        ncols=len(MATERIAL_NAMES),
        figsize=(len(MATERIAL_NAMES) * panel_inches, panel_inches),
        gridspec_kw={
            "left": 0.0,
            "right": 1.0,
            "bottom": 0.0,
            "top": 1.0,
            "wspace": 0.0,
        },
    )
    for ax, material_name in zip(axs, MATERIAL_NAMES, strict=True):
        manage_log.log_task(f"rendering {material_name}")
        picture = render_pictures.render_picture(
            MandelbulbScene(material=material_types.MATERIALS[material_name]),
            camera=CAMERA,
            num_passes=NUM_PASSES,
        )
        ax.imshow(numpy.clip(picture, 0.0, 1.0))
        ax.axis("off")
        ax.text(
            LABEL_MARGIN,
            1.0 - LABEL_MARGIN,
            material_name,
            transform=ax.transAxes,
            ha="left",
            va="top",
            color="white",
            fontsize=72.0 * LABEL_HEIGHT * panel_inches,  # there are 72 points in an inch
        )
    figure_path = OUTPUT_DIR / "materials.png"
    fig.savefig(figure_path, dpi=DOTS_PER_INCH)
    mpl_plot.close(fig)
    manage_log.log_outcome(
        f"saved {figure_path}",
        status=manage_log.OutcomeStatus.SUCCESS,
    )


##
## === ENTRY POINT
##

if __name__ == "__main__":
    main()

## } SCRIPT
