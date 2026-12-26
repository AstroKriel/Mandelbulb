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
from mandelbulb.commands import save_orbit, view_scene
from mandelbulb.material_types import Material

##
## === INPUT VALUE TYPES
##

DEFAULT_MATERIAL_NAME: str = "gold"
MATERIAL_NAMES_TEXT: str = ", ".join(material_types.MATERIALS)


def _convert_str_to_material(
    text: str,
) -> Material:
    if text not in material_types.MATERIALS:
        raise argparse.ArgumentTypeError(f"material must be one of {MATERIAL_NAMES_TEXT}; got `{text}`.")
    return material_types.MATERIALS[text]


class InputValueTypes(cmd_args.InputValueTypes):
    MATERIAL: ClassVar[cmd_args.InputValueType] = cmd_args.InputValueType(
        placeholder_name="material",
        convert_fn=_convert_str_to_material,
    )


##
## === SHARED ARGUMENTS
##

_MATERIAL_ARG = cmd_args.PositionalArgument(
    param_name="material",
    description=f"what the surface is made of: {MATERIAL_NAMES_TEXT} (default: {DEFAULT_MATERIAL_NAME})",
    input_value_type=InputValueTypes.MATERIAL,
    allowed_num_input_values=cmd_args.AllowedNumInputValues.ZERO_OR_ONE,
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
                    description="open a window; drag to rotate, scroll to zoom, and press escape to stop",
                    fn=view_scene.view_scene,
                    args=[_MATERIAL_ARG],
                ),
                manage_cli.Command(
                    name="save-orbit",
                    description=f"save pictures from all the way around, in ./{save_orbit.OUTPUT_DIR_NAME}/",
                    fn=save_orbit.save_orbit,
                    args=[_MATERIAL_ARG],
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
