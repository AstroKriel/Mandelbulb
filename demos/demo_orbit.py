## { SCRIPT
"""
Look at the Mandelbulb: save an animation that goes around it once, from its lit side to its shadowed side and back, save one picture, or explore it in a window.

Run it with `uv run demos/demo_orbit.py`; `VIEW` chooses what it does, and the files are saved next to it. When the window closes, the script prints the view it was left at, to paste into `ORBITAL_CAMERA`. To make the animation in `gallery/`, keep the orbit and set `SAVE_TO_GALLERY`.
"""

##
## === DEPENDENCIES
##

## stdlib
import math

from pathlib import Path

## personal
from hlidskjalf.scene_types import OrbitalCamera
from hlidskjalf.scenes.surfaces.light_types import LightSource
from hlidskjalf.views import (
    camera_info,
    choose_view,
    window_controls,
)
from hlidskjalf.views.choose_view import Views
from huginn import manage_log

## local
from mandelbulb import material_types
from mandelbulb.mandelbulb_scene import MandelbulbScene

##
## === GLOBAL PARAMS
##

## one picture, a window to explore, or an animation; see `Views`
VIEW: Views = Views.ORBIT
## write the view in the top left corner
SHOW_CAMERA_INFO: bool = False
## larger pictures, averaged over more passes, for the gallery
SAVE_TO_GALLERY: bool = False
OUTPUT_DIR: Path = Path(__file__).parent.parent / "gallery" if SAVE_TO_GALLERY else Path(__file__).parent
NUM_PIXELS: int = 400 if SAVE_TO_GALLERY else 200
NUM_PASSES: int = 4 if SAVE_TO_GALLERY else 2
NUM_FRAMES: int = 72 if SAVE_TO_GALLERY else 48
ORBIT_SECONDS: float = 7.2
ORBITAL_CAMERA: OrbitalCamera = OrbitalCamera(
    target=(0.0, 0.0, 0.0),
    distance=3.0,
    azimuth=0.0,
    elevation=0.3,
    field_of_view=math.radians(50.0),
    num_pixels_x=NUM_PIXELS,
    num_pixels_z=NUM_PIXELS,
)
## a quarter turn apart, so that both colours fall on the side that the orbit starts from; the far side is in shadow
LIGHT_SOURCES: tuple[LightSource, ...] = (
    LightSource(
        azimuth=math.radians(-45.0),
        elevation=0.5,
        color=(1.0, 0.46, 0.08),
        brightness=1.1,
    ),
    LightSource(
        azimuth=math.radians(45.0),
        elevation=0.5,
        color=(0.08, 0.2, 1.0),
        brightness=3.2,  # copper absorbs most of the blue light
    ),
)

##
## === PROGRAM MAIN
##


def main() -> None:
    manage_log.set_log_file_path(log_file_path=None)
    if VIEW is Views.INTERACTIVE:
        manage_log.log_task("opening window: Mandelbulb")
        manage_log.log_note("controls", items=window_controls.describe_controls())
        manage_log.log_note("window is black while the rendering code compiles")
    else:
        manage_log.log_task(f"rendering {VIEW.value}: Mandelbulb")
    last_orbital_camera = choose_view.show_scene(
        MandelbulbScene(
            material=material_types.COPPER,
            light_sources=LIGHT_SOURCES,
        ),
        orbital_camera=ORBITAL_CAMERA,
        view=VIEW,
        output_dir=OUTPUT_DIR,
        scene_name="mandelbulb",
        num_passes=NUM_PASSES,
        show_camera_info=SHOW_CAMERA_INFO,
        num_orbit_frames=NUM_FRAMES,
        orbit_seconds=ORBIT_SECONDS,
    )
    if VIEW is Views.INTERACTIVE:
        manage_log.log_outcome("window closed", status=manage_log.OutcomeStatus.SUCCESS)
        manage_log.log_note("to save this view, change `VIEW` and paste these lines into `ORBITAL_CAMERA`")
        manage_log.log_return(camera_info.format_camera_lines(last_orbital_camera))
    else:
        manage_log.log_outcome(
            f"rendered {VIEW.value}: Mandelbulb",
            status=manage_log.OutcomeStatus.SUCCESS,
            items={
                "file": choose_view.create_view_path(
                    view=VIEW,
                    output_dir=OUTPUT_DIR,
                    scene_name="mandelbulb",
                ),
            },
        )


##
## === ENTRY POINT
##

if __name__ == "__main__":
    main()

## } SCRIPT
