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
from mandelbulb.commands import render_orbit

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

    def test_every_cmd_is_in_a_group(
        self,
    ) -> None:
        listed_cmds = user_interface.COMMAND_LINE_TOOL.all_cmds
        module_values: list[object] = list(vars(user_interface).values())
        for value in module_values:
            if isinstance(value, manage_cli.Command):
                self.assertIn(value, listed_cmds, value.name)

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
    ) -> material_types.MulticoloredMaterial:
        """Run `render-orbit` without rendering, and return the material that the scene is made with."""
        with mock.patch.object(render_orbit, "MandelbulbScene") as scene_class:
            run_tool("--dry-run", "render-orbit", *argv)
        return scene_class.call_args.kwargs["material"]

    def test_name_becomes_material(
        self,
    ) -> None:
        for material_name, material in material_types.MATERIALS.items():
            self.assertIs(self.get_material("--material", material_name), material)

    def test_gold_without_a_name(
        self,
    ) -> None:
        self.assertIs(self.get_material(), material_types.GOLD)

    def test_wrong_name_lists_the_options(
        self,
    ) -> None:
        output = run_tool("render-orbit", "--material", "glod")
        self.assertIn(f"material must be one of {', '.join(material_types.MATERIALS)}; got `glod`.", output)


class TestRenderOrbit(unittest.TestCase):

    def test_saves_the_requested_number_of_frames(
        self,
    ) -> None:
        with (
            tempfile.TemporaryDirectory() as temporary_dir,
            tempfile.TemporaryDirectory() as current_dir,
            contextlib.chdir(current_dir),
            mock.patch.multiple(
                render_orbit,
                NUM_PIXELS=8,
                NUM_PASSES=1,
                FIGURES_DIR=Path(temporary_dir),
            ),
        ):
            run_tool("--dry-run", "render-orbit", "--num-frames", "3")
            self.assertEqual(list(Path(temporary_dir).iterdir()), [])
            run_tool("render-orbit", "--num-frames", "3")
            output_dir = Path(temporary_dir) / "mandelbulb_orbit" / "material=gold" / "num_frames=3"
            self.assertEqual(
                sorted(_file_path.name for _file_path in output_dir.iterdir()),
                ["mandelbulb_0000.png", "mandelbulb_0001.png", "mandelbulb_0002.png"],
            )
            ## nothing lands where the command is run from
            self.assertEqual(list(Path(current_dir).iterdir()), [])

    def test_each_material_gets_its_own_folder(
        self,
    ) -> None:
        with (
            tempfile.TemporaryDirectory() as temporary_dir,
            tempfile.TemporaryDirectory() as current_dir,
            contextlib.chdir(current_dir),
            mock.patch.multiple(
                render_orbit,
                NUM_PIXELS=8,
                NUM_PASSES=1,
                FIGURES_DIR=Path(temporary_dir),
            ),
        ):
            for material_name in material_types.MATERIALS:
                run_tool("render-orbit", "--material", material_name, "--num-frames", "1")
            num_folders = len(list((Path(temporary_dir) / "mandelbulb_orbit").iterdir()))
            self.assertEqual(num_folders, len(material_types.MATERIALS))

    def test_number_of_frames_must_be_positive(
        self,
    ) -> None:
        for text in ["0", "-3", "2.5", "many"]:
            output = run_tool("render-orbit", f"--num-frames={text}")
            self.assertIn(f"number of frames must be a whole number above 0; got `{text}`.", output)


##
## === ENTRY POINT
##

if __name__ == "__main__":
    unittest.main()

## } U-TEST
