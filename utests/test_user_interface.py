## { U-TEST

##
## === DEPENDENCIES
##

## stdlib
import contextlib
import inspect
import io
import tempfile
import unittest
from pathlib import Path
from unittest import mock

## personal
from huginn import manage_cli, manage_log

## local
from mandelbulb import material_types, user_interface
from mandelbulb.commands import save_orbit

##
## === HELPERS
##


def run_tool(
    *argv: str,
) -> str:
    """Run the tool, and return everything it prints."""
    output = io.StringIO()
    manage_log.set_log_file_path(log_file_path=None)
    with (
        contextlib.redirect_stdout(output),
        contextlib.redirect_stderr(output),
        contextlib.suppress(SystemExit),
    ):
        manage_cli.run_cli(
            command_line_tool=user_interface.COMMAND_LINE_TOOL,
            argv=argv,
        )
    return output.getvalue()


##
## === TEST SUITE
##


class TestCommandTable(unittest.TestCase):

    def test_every_cmd_fn_takes_exactly_its_args(
        self,
    ) -> None:
        for cmd in user_interface.COMMAND_LINE_TOOL.all_cmds:
            fn_param_names = set(inspect.signature(cmd.fn).parameters)
            self.assertEqual(fn_param_names, {_arg.param_name for _arg in cmd.args}, cmd.name)

    def test_help_lists_every_material(
        self,
    ) -> None:
        for cmd in user_interface.COMMAND_LINE_TOOL.all_cmds:
            help_text = run_tool(cmd.name, "--help")
            for material_name in material_types.MATERIALS:
                self.assertIn(material_name, help_text)


class TestMaterialArgument(unittest.TestCase):

    def get_material(
        self,
        *argv: str,
    ) -> material_types.Material:
        """Run `save-orbit` without rendering, and return the material that the scene is made with."""
        with (
            mock.patch.object(save_orbit, "MandelbulbScene") as scene_class,
            mock.patch.object(save_orbit, "NUM_PICTURES", 0),
        ):
            run_tool("save-orbit", *argv)
        return scene_class.call_args.kwargs["material"]

    def test_name_becomes_material(
        self,
    ) -> None:
        for material_name, material in material_types.MATERIALS.items():
            self.assertIs(self.get_material(material_name), material)

    def test_gold_without_a_name(
        self,
    ) -> None:
        self.assertIs(self.get_material(), material_types.GOLD)

    def test_wrong_name_lists_the_options(
        self,
    ) -> None:
        output = run_tool("save-orbit", "glod")
        self.assertIn("material must be one of plain, gold, coral; got `glod`.", output)


class TestSaveOrbit(unittest.TestCase):

    def test_saves_in_the_current_folder(
        self,
    ) -> None:
        with (
            tempfile.TemporaryDirectory() as temporary_dir,
            contextlib.chdir(temporary_dir),
            mock.patch.multiple(save_orbit, NUM_PICTURES=2, NUM_PIXELS=8, NUM_PASSES=1),
        ):
            run_tool("--dry-run", "save-orbit")
            self.assertEqual(list(Path(temporary_dir).iterdir()), [])
            run_tool("save-orbit")
            file_paths = sorted((Path(temporary_dir) / save_orbit.OUTPUT_DIR_NAME).iterdir())
            self.assertEqual(
                [_file_path.name for _file_path in file_paths],
                ["mandelbulb_0000.png", "mandelbulb_0001.png"],
            )


##
## === ENTRY POINT
##

if __name__ == "__main__":
    unittest.main()

## } U-TEST
