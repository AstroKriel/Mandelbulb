## { SCRIPT
"""
Save close-ups of gold that is dull, glossy, and a perfect mirror.

Run it with `uv run demos/demo_glossiness.py`; the pictures are saved next to it. To make the ones in `gallery/`, set `SAVE_TO_GALLERY` first.
"""

##
## === DEPENDENCIES
##

## stdlib
import dataclasses
import math
from pathlib import Path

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
NUM_PASSES: int = 16 if SAVE_TO_GALLERY else 4
GLOSSINESSES: tuple[float, ...] = (0.3, 0.8, 1.0)
CAMERA: OrbitCamera = OrbitCamera(
    target=(0.0, 0.0, 0.0),
    distance=2.0,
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
    for glossiness in GLOSSINESSES:
        manage_log.log_task(f"rendering gold with a glossiness of {glossiness}")
        render_pictures.save_picture(
            render_pictures.render_picture(
                MandelbulbScene(
                    material=dataclasses.replace(material_types.GOLD, glossiness=glossiness),
                ),
                camera=CAMERA,
                num_passes=NUM_PASSES,
            ),
            file_path=OUTPUT_DIR / f"glossiness_{glossiness}.png",
        )
    manage_log.log_outcome(
        f"saved the pictures in {OUTPUT_DIR}",
        status=manage_log.OutcomeStatus.SUCCESS,
    )


##
## === ENTRY POINT
##

if __name__ == "__main__":
    main()

## } SCRIPT
