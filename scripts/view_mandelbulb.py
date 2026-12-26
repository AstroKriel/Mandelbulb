## { SCRIPT
"""
Open a window on the Mandelbulb; drag to rotate it, scroll to zoom, and press escape to stop.

Run it with `uv run scripts/view_mandelbulb.py`. The first picture takes a while, because the loops compile first.
"""

##
## === DEPENDENCIES
##

## stdlib
import math

## personal
from hlidskjalf import view_scenes
from hlidskjalf.scene_types import OrbitCamera
from huginn import manage_log

## local
from mandelbulb import mandelbulb_scene

##
## === GLOBAL PARAMS
##

## averaging a few pictures smooths the jagged edges, once the mouse rests
NUM_PASSES: int = 8

##
## === PROGRAM MAIN
##


def main() -> None:
    manage_log.set_log_file_path(log_file_path=None)
    manage_log.log_task("opening the Mandelbulb; press escape to stop")
    viewer = view_scenes.SceneViewer(
        mandelbulb_scene.MandelbulbScene(),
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
