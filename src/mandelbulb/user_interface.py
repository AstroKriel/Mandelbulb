## { MODULE

##
## === DEPENDENCIES
##

## stdlib
import argparse

from typing import ClassVar

## personal
from huginn import (
    cmd_args,
    manage_cli,
    manage_log,
)

## local
from mandelbulb import material_types
from mandelbulb.commands import render_orbit, view_scene
from mandelbulb.material_types import MandelbulbMaterial

##
## === INPUT VALUE TYPES
##

DEFAULT_MATERIAL_NAME: str = "gold"
MATERIAL_NAMES_TEXT: str = ", ".join(material_types.MATERIALS)


def _convert_str_to_material(
    text: str,
) -> MandelbulbMaterial:
    if text not in material_types.MATERIALS:
        raise argparse.ArgumentTypeError(f"material must be one of {MATERIAL_NAMES_TEXT}; got `{text}`.")
    return material_types.MATERIALS[text]


def _convert_str_to_num_frames(
    text: str,
) -> int:
    ## `isdecimal` also rejects a minus sign and a decimal point
    if text.isdecimal():
        num_frames_is_valid = int(text) > 0
    else:
        num_frames_is_valid = False
    if not num_frames_is_valid:
        raise argparse.ArgumentTypeError(f"number of frames must be a whole number above 0; got `{text}`.")
    return int(text)


class InputValueTypes(cmd_args.InputValueTypes):
    MATERIAL: ClassVar[cmd_args.InputValueType] = cmd_args.InputValueType(
        placeholder_name="name",
        convert_fn=_convert_str_to_material,
    )
    NUM_FRAMES: ClassVar[cmd_args.InputValueType] = cmd_args.InputValueType(
        placeholder_name="number",
        convert_fn=_convert_str_to_num_frames,
    )


##
## === SHARED ARGUMENTS
##

_MATERIAL_ARG = cmd_args.NamedArgument(
    long_arg_name="material",
    description=f"what the surface is made of: {MATERIAL_NAMES_TEXT} (default: {DEFAULT_MATERIAL_NAME})",
    input_value_type=InputValueTypes.MATERIAL,
    default_value=material_types.MATERIALS[DEFAULT_MATERIAL_NAME],
)

##
## === COMMAND TABLE
##

COMMAND_LINE_TOOL = manage_cli.CommandLineTool(
    name="mandelbulb",
    description="render the Mandelbulb fractal, and move around it",
    cmd_groups=[
        manage_cli.CommandGroup(
            title="Looking at the Mandelbulb",
            cmds=[
                manage_cli.Command(
                    name="view-scene",
                    description=
                    "open a window; drag to rotate, drag with the right button to pan, scroll to zoom, and press escape to stop",
                    fn=view_scene.view_scene,
                    args=[_MATERIAL_ARG],
                ),
                manage_cli.Command(
                    name="render-orbit",
                    description="save frames from all the way around, in a folder inside the current one",
                    fn=render_orbit.render_orbit,
                    args=[
                        _MATERIAL_ARG,
                        cmd_args.NamedArgument(
                            long_arg_name="num-frames",
                            description=
                            f"how many frames to spread over the orbit (default: {render_orbit.DEFAULT_NUM_FRAMES})",
                            input_value_type=InputValueTypes.NUM_FRAMES,
                            default_value=render_orbit.DEFAULT_NUM_FRAMES,
                        ),
                    ],
                ),
            ],
        ),
    ],
)

##
## === ENTRY POINT
##


def main() -> None:
    ## a picture on screen or on disk is its own record, so there is nothing to log to a file
    manage_log.set_log_file_path(log_file_path=None)
    manage_cli.run_cli(command_line_tool=COMMAND_LINE_TOOL)


## } MODULE
