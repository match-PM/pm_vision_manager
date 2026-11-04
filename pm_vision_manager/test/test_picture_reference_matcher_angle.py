import pytest

from pm_vision_manager.va_py_modules.image_processing_handler import (
    ImageProcessingHandler,
)


@pytest.mark.parametrize("axis_1_angle", [0.0, 37.0, -90.0])
def test_cv_angle_is_negated_for_counter_clockwise_camera_axes(axis_1_angle):
    handler = ImageProcessingHandler()
    handler.camera_axis_1_angle = axis_1_angle
    handler.camera_axis_2_angle = "+"

    assert handler.CS_CV_Angle_TO_Camera(12.5) == -12.5
    assert handler.CS_CV_Angle_TO_Camera(-12.5) == 12.5


@pytest.mark.parametrize("axis_2_angle", ["-", "++"])
def test_cv_angle_is_preserved_for_reversed_second_axis(axis_2_angle):
    handler = ImageProcessingHandler()
    handler.camera_axis_1_angle = 23.0
    handler.camera_axis_2_angle = axis_2_angle

    assert handler.CS_CV_Angle_TO_Camera(12.5) == 12.5


def test_cv_angle_rejects_unknown_axis_orientation():
    handler = ImageProcessingHandler()
    handler.camera_axis_2_angle = "invalid"

    with pytest.raises(ValueError, match="camera_axis_2_angle"):
        handler.CS_CV_Angle_TO_Camera(12.5)
