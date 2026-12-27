## { U-TEST

##
## === DEPENDENCIES
##

## stdlib
import unittest

## third-party
import numpy

## personal
from hlidskjalf import create_camera_rays
from hlidskjalf.scene_types import OrbitCamera

## local
from mandelbulb import light_types

##
## === TEST SUITE
##


class TestLightSource(unittest.TestCase):

    def test_angles_match_the_camera(
        self,
    ) -> None:
        for azimuth, elevation in [(0.0, 0.0), (0.6, 0.3), (4.0, -1.2)]:
            light_source = light_types.LightSource(
                azimuth=azimuth,
                elevation=elevation,
                distance=2.5,
            )
            camera = OrbitCamera(
                target=(0.0, 0.0, 0.0),
                distance=2.5,
                azimuth=azimuth,
                elevation=elevation,
                field_of_view=1.0,
                num_pixels_x=1,
                num_pixels_z=1,
            )
            numpy.testing.assert_allclose(
                light_source.compute_position(),
                create_camera_rays.compute_camera_position(camera),
                atol=1e-12,
            )


##
## === ENTRY POINT
##

if __name__ == "__main__":
    unittest.main()

## } U-TEST
