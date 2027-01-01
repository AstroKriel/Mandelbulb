## { MODULE

##
## === DEPENDENCIES
##

## stdlib
import math

from pathlib import Path

## personal
from hlidskjalf.scene_types import OrbitalCamera
from hlidskjalf.views import move_camera, render_pictures
from huginn import manage_log, manage_shell

## local
from mandelbulb import material_types
from mandelbulb.mandelbulb_scene import MandelbulbScene
from mandelbulb.material_types import MulticoloredMaterial

##
## === GLOBAL PARAMS
##

DEFAULT_NUM_FRAMES: int = 8
NUM_PIXELS: int = 800
## averaging smooths jagged edges, and the noise of blurred reflections
NUM_PASSES: int = 16

## in the repository, wherever the command is run from; git ignores what is saved there
FIGURES_DIR: Path = Path(__file__).resolve().parents[3] / "figures"

##
## === COMMAND
##


def get_material_name(
    material: MulticoloredMaterial,
) -> str:
    for material_name, named_material in material_types.MATERIALS.items():
        if material == named_material:
            return material_name
    raise ValueError(
        "`material` must be one of the ready-made materials, since its name is part of the folder name.",
    )


def render_and_save_frame(
    *,
    scene: MandelbulbScene,
    orbital_camera: OrbitalCamera,
    file_path: Path,
) -> None:
    render_pictures.save_picture(
        render_pictures.render_picture(
            scene,
            orbital_camera=orbital_camera,
            num_passes=NUM_PASSES,
        ),
        file_path=file_path,
    )


def render_orbit(
    *,
    material: MulticoloredMaterial,
    num_frames: int,
) -> None:
    """
    Save frames spread evenly over one orbit, in a folder inside `figures/mandelbulb_orbit/`.

    The material and the number of frames are one level each, so that two orbits never mix; the same two again replace the frames.
    """
    material_name = get_material_name(material)
    output_dir = FIGURES_DIR / "mandelbulb_orbit" / f"material={material_name}" / f"num_frames={num_frames}"
    manage_log.log_task(f"rendering {num_frames} frames")
    scene = MandelbulbScene(material=material)
    first_orbital_camera = OrbitalCamera(
        target=(0.0, 0.0, 0.0),
        distance=3.0,
        azimuth=0.0,
        elevation=math.radians(20.0),
        field_of_view=math.radians(50.0),
        num_pixels_x=NUM_PIXELS,
        num_pixels_z=NUM_PIXELS,
    )
    orbit_cameras = move_camera.create_orbit_cameras(first_orbital_camera, num_frames=num_frames)
    for frame_index, orbital_camera in enumerate(orbit_cameras):
        file_path = output_dir / f"mandelbulb_{frame_index:04d}.png"
        manage_shell.run_fn(
            fn=render_and_save_frame,
            fn_kwargs={
                "scene": scene,
                "orbital_camera": orbital_camera,
                "file_path": file_path,
            },
            purpose=f"rendering frame {frame_index + 1} of {num_frames}",
            items={"file": file_path.name},
        )
    manage_log.log_outcome(
        f"rendered {num_frames} frames",
        status=manage_log.OutcomeStatus.SUCCESS,
        items={"folder": output_dir},
    )


## } MODULE
