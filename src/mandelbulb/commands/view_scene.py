## { MODULE

##
## === DEPENDENCIES
##

## stdlib
import math

## personal
from hlidskjalf.scene_types import OrbitCamera
from hlidskjalf.views import view_scenes
from huginn import manage_log

## local
from mandelbulb import mandelbulb_scene
from mandelbulb.material_types import MandelbulbMaterial

##
## === GLOBAL PARAMS
##

## averaging pictures while the mouse rests smooths jagged edges, and the noise of blurred reflections
NUM_PASSES: int = 32

##
## === COMMAND
##


def view_scene(
    *,
    material: MandelbulbMaterial,
) -> None:
    """Open a window on the Mandelbulb, and wait until it is closed."""
    manage_log.log_task("opening the Mandelbulb; drag to rotate, drag with the right button to pan, scroll to zoom, and press escape to stop")
    manage_log.log_note("the first picture takes a while, because the loops compile first")
    viewer = view_scenes.SceneViewer(
        mandelbulb_scene.MandelbulbScene(material=material),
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


## } MODULE
