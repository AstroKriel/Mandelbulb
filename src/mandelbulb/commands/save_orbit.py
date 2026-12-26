## { MODULE

##
## === DEPENDENCIES
##

## stdlib
import math
from pathlib import Path

## personal
from hlidskjalf import render_pictures
from hlidskjalf.scene_types import OrbitCamera
from huginn import manage_log, manage_shell

## local
from mandelbulb.mandelbulb_scene import MandelbulbScene
from mandelbulb.material_types import Material

##
## === GLOBAL PARAMS
##

NUM_PICTURES: int = 8
NUM_PIXELS: int = 800
## averaging smooths jagged edges, and the noise of blurred reflections
NUM_PASSES: int = 16
OUTPUT_DIR_NAME: str = "mandelbulb_orbit"

##
## === COMMAND
##


def render_and_save_picture(
    *,
    scene: MandelbulbScene,
    azimuth: float,
    file_path: Path,
) -> None:
    camera = OrbitCamera(
        target=(0.0, 0.0, 0.0),
        distance=3.0,
        azimuth=azimuth,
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
        file_path=file_path,
    )


def save_orbit(
    *,
    material: Material,
) -> None:
    """Save pictures from all the way around, in a folder inside the current one; pictures from an earlier run are replaced."""
    output_dir = Path.cwd() / OUTPUT_DIR_NAME
    manage_log.log_task(f"saving {NUM_PICTURES} pictures of the Mandelbulb in {output_dir}")
    scene = MandelbulbScene(material=material)
    for picture_index in range(NUM_PICTURES):
        file_path = output_dir / f"mandelbulb_{picture_index:04d}.png"
        manage_shell.run_fn(
            fn=render_and_save_picture,
            fn_kwargs={
                "scene": scene,
                "azimuth": 2.0 * math.pi * picture_index / NUM_PICTURES,
                "file_path": file_path,
            },
            purpose=f"render picture {picture_index + 1} of {NUM_PICTURES}",
            items={"file": file_path.name},
        )
    manage_log.log_outcome(
        "saved the pictures",
        status=manage_log.OutcomeStatus.SUCCESS,
    )


## } MODULE
