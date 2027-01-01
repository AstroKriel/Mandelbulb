## { MODULE

##
## === DEPENDENCIES
##

## stdlib
import math

from pathlib import Path

## personal
from hlidskjalf.scene_types import OrbitalCamera
from hlidskjalf.views import choose_view, window_controls
from hlidskjalf.views.choose_view import Views
from huginn import manage_log

## local
from mandelbulb import mandelbulb_scene
from mandelbulb.material_types import MulticoloredMaterial

##
## === GLOBAL PARAMS
##

## averaging pictures while the mouse rests smooths jagged edges, and the noise of blurred reflections
NUM_PASSES: int = 32
## write the view in the top left corner
SHOW_CAMERA_INFO: bool = False

##
## === COMMAND
##


def view_scene(
    *,
    material: MulticoloredMaterial,
) -> None:
    """Open a window on the Mandelbulb, and wait until it is closed."""
    manage_log.log_task("opening window: Mandelbulb")
    manage_log.log_note("controls", items=window_controls.describe_controls())
    manage_log.log_note("window is black while the rendering code compiles")
    choose_view.show_scene(
        mandelbulb_scene.MandelbulbScene(material=material),
        orbital_camera=OrbitalCamera(
            target=(0.0, 0.0, 0.0),
            distance=3.0,
            azimuth=0.6,
            elevation=0.3,
            field_of_view=math.radians(50.0),
            num_pixels_x=800,
            num_pixels_z=600,
        ),
        view=Views.INTERACTIVE,
        output_dir=Path.cwd(),  # the window saves nothing
        scene_name="Mandelbulb",
        num_passes=NUM_PASSES,
        show_camera_info=SHOW_CAMERA_INFO,
    )
    manage_log.log_outcome("window closed", status=manage_log.OutcomeStatus.SUCCESS)


## } MODULE
