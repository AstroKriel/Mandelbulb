## { SCRIPT
"""
Save pictures of the Mandelbulb from all the way around it, to `gallery/orbit/`.

Run it with `uv run scripts/render_orbit.py`, or add the name of a material, such as `coral`.
"""

##
## === DEPENDENCIES
##

## stdlib
import argparse
import math
from pathlib import Path

## personal
from hlidskjalf import render_pictures
from hlidskjalf.scene_types import OrbitCamera
from huginn import manage_log

## local
from mandelbulb import mandelbulb_scene, material_types

##
## === GLOBAL PARAMS
##

NUM_FRAMES: int = 8
NUM_PIXELS: int = 800
## averaging smooths jagged edges, and the noise of blurred reflections
NUM_PASSES: int = 16
OUTPUT_DIR: Path = Path(__file__).parent.parent / "gallery" / "orbit"

##
## === PROGRAM MAIN
##


def main() -> None:
    parser = argparse.ArgumentParser(description="Save pictures of the Mandelbulb from all the way around it.")
    parser.add_argument(
        "material_name",
        nargs="?",
        choices=list(material_types.MATERIALS),
        default="gold",
    )
    material_name: str = parser.parse_args().material_name
    manage_log.set_log_file_path(log_file_path=None)
    manage_log.log_task(f"rendering {NUM_FRAMES} pictures of the Mandelbulb")
    scene = mandelbulb_scene.MandelbulbScene(material=material_types.MATERIALS[material_name])
    for frame_index in range(NUM_FRAMES):
        camera = OrbitCamera(
            target=(0.0, 0.0, 0.0),
            distance=3.0,
            azimuth=2.0 * math.pi * frame_index / NUM_FRAMES,
            elevation=math.radians(20.0),
            field_of_view=math.radians(50.0),
            num_pixels_x=NUM_PIXELS,
            num_pixels_z=NUM_PIXELS,
        )
        render_pictures.save_picture(
            render_pictures.render_picture(
                scene,
                camera=camera,
                num_passes=NUM_PASSES,
            ),
            file_path=OUTPUT_DIR / f"mandelbulb_{frame_index:04d}.png",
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
