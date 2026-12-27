## { SCRIPT
"""
Save a picture of the Mandelbulb in each ready-made material.

Run it with `uv run demos/demo_materials.py`; the pictures are saved next to it. To make the ones in `gallery/`, set `SAVE_TO_GALLERY` first.
"""

##
## === DEPENDENCIES
##

## stdlib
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
NUM_PIXELS: int = 400 if SAVE_TO_GALLERY else 200
NUM_PASSES: int = 12 if SAVE_TO_GALLERY else 4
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
    for material_name, material in material_types.MATERIALS.items():
        manage_log.log_task(f"rendering {material_name.replace('_', ' ')}")
        render_pictures.save_picture(
            render_pictures.render_picture(
                MandelbulbScene(material=material),
                camera=CAMERA,
                num_passes=NUM_PASSES,
            ),
            file_path=OUTPUT_DIR / f"material_{material_name}.png",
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
