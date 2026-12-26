## { SCRIPT
"""
Open a window on the Mandelbulb; drag to rotate it, scroll to zoom, and press escape to stop.

Run it with `uv run scripts/view_mandelbulb.py`, or add the name of a material, such as `coral`. The first picture takes a while, because the loops compile first.
"""

##
## === DEPENDENCIES
##

## stdlib
import argparse
import math

## personal
from hlidskjalf import view_scenes
from hlidskjalf.scene_types import OrbitCamera
from huginn import manage_log

## local
from mandelbulb import mandelbulb_scene, material_types

##
## === GLOBAL PARAMS
##

## averaging pictures while the mouse rests smooths jagged edges, and the noise of blurred reflections
NUM_PASSES: int = 32

##
## === PROGRAM MAIN
##


def main() -> None:
    parser = argparse.ArgumentParser(description="Open a window on the Mandelbulb.")
    parser.add_argument(
        "material_name",
        nargs="?",
        choices=list(material_types.MATERIALS),
        default="gold",
    )
    material_name: str = parser.parse_args().material_name
    manage_log.set_log_file_path(log_file_path=None)
    manage_log.log_task("opening the Mandelbulb; press escape to stop")
    viewer = view_scenes.SceneViewer(
        mandelbulb_scene.MandelbulbScene(material=material_types.MATERIALS[material_name]),
        camera=OrbitCamera(
            target=(0.0, 0.0, 0.0),
            distance=3.0,
            azimuth=0.6,
            elevation=0.3,
            field_of_view=math.radians(50.0),
            num_pixels_x=800,
            num_pixels_z=600,
        ),
        num_passes=NUM_PASSES,
        title="Mandelbulb",
    )
    viewer.run()
    manage_log.log_outcome(
        "closed the window",
        status=manage_log.OutcomeStatus.SUCCESS,
    )


##
## === ENTRY POINT
##

if __name__ == "__main__":
    main()

## } SCRIPT
