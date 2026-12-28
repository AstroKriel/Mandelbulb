## { SCRIPT
"""
Save an animation that goes around the Mandelbulb once, from its lit side to its shadowed side and back.

Run it with `uv run demos/demo_orbit.py`; the animation is saved next to it. To make the one in `gallery/`, set `SAVE_TO_GALLERY` first.
"""

##
## === DEPENDENCIES
##

## stdlib
import dataclasses
import math
from pathlib import Path

## third-party
import numpy
from PIL import Image

## personal
from hlidskjalf.scene_types import OrbitCamera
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
NUM_PIXELS: int = 400 if SAVE_TO_GALLERY else 200
NUM_PASSES: int = 4 if SAVE_TO_GALLERY else 2
NUM_FRAMES: int = 36 if SAVE_TO_GALLERY else 24
ORBIT_SECONDS: float = 4.8
CAMERA: OrbitCamera = OrbitCamera(
    target=(0.0, 0.0, 0.0),
    distance=3.0,
    azimuth=0.0,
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
    manage_log.log_task(f"rendering {NUM_FRAMES} frames of an orbit")
    scene = MandelbulbScene(material=material_types.GOLD)
    frames: list[Image.Image] = []
    for frame_index in range(NUM_FRAMES):
        picture = render_pictures.render_picture(
            scene,
            camera=dataclasses.replace(CAMERA, azimuth=2.0 * math.pi * frame_index / NUM_FRAMES),
            num_passes=NUM_PASSES,
        )
        pixels = numpy.round(255.0 * numpy.clip(picture, 0.0, 1.0)).astype(numpy.uint8)
        frames.append(Image.fromarray(pixels))
    frames[0].save(
        OUTPUT_DIR / "orbit.gif",
        save_all=True,
        append_images=frames[1:],
        duration=1000.0 * ORBIT_SECONDS / NUM_FRAMES,
        loop=0,  # forever
    )
    manage_log.log_outcome(
        f"saved the animation in {OUTPUT_DIR}",
        status=manage_log.OutcomeStatus.SUCCESS,
    )


##
## === ENTRY POINT
##

if __name__ == "__main__":
    main()

## } SCRIPT
