import pytest
import yaml
from types import SimpleNamespace

from pm_vision_manager.va_py_modules.image_processing_handler import (
    ImageProcessingHandler,
)


class FakeCameraInterface:
    def __init__(self, setter_name):
        self.config = None
        setattr(self, setter_name, lambda *args: args)

    def init(self, config):
        self.config = config


def make_camera_interfaces():
    return SimpleNamespace(
        exposure_time_interface=FakeCameraInterface("set_camera_exposure_time"),
        set_coax_light_bool_interface=FakeCameraInterface("set_coax_light"),
        set_coax_light_interface=FakeCameraInterface("set_coax_light"),
        set_ring_light_interfaces=FakeCameraInterface("set_ring_light"),
    )


def test_set_camera_parameter_from_file(tmp_path):
    config_path = tmp_path / "camera.yaml"
    config_path.write_text(
        yaml.safe_dump(
            {
                "camera_params": {
                    "pixelsize": 2.2,
                    "magnification": 0.5,
                    "camera_axis_1": "x",
                    "camera_axis_2": "y",
                    "camera_axis_1_angle": 0,
                    "camera_axis_2_angle": "+",
                    "subscription_topic": "camera/image_raw",
                }
            }
        ),
        encoding="utf-8",
    )
    handler = ImageProcessingHandler()

    handler.set_camera_parameter_from_file(config_path)

    assert handler.pixelsize == 2.2
    assert handler.magnification == 0.5
    assert handler.camera_axis_1 == "x"
    assert handler.camera_axis_2 == "y"
    assert handler.camera_axis_1_angle == 0
    assert handler.camera_axis_2_angle == "+"


def test_set_camera_parameter_from_file_reports_missing_parameters(tmp_path):
    config_path = tmp_path / "camera.yaml"
    config_path.write_text(
        yaml.safe_dump({"camera_params": {"pixelsize": 2.2}}),
        encoding="utf-8",
    )
    handler = ImageProcessingHandler()

    with pytest.raises(ValueError, match="magnification"):
        handler.set_camera_parameter_from_file(config_path)


def test_set_camera_parameter_from_file_initializes_camera_interfaces(tmp_path):
    config_path = tmp_path / "camera.yaml"
    config_path.write_text(
        yaml.safe_dump(
            {
                "camera_params": {
                    "pixelsize": 2.2,
                    "magnification": 0.5,
                    "camera_axis_1": "x",
                    "camera_axis_2": "y",
                    "camera_axis_1_angle": 0,
                    "camera_axis_2_angle": "+",
                    "exposure_time": {"srv_client_name": "/exposure"},
                    "set_coax_light_bool": {"srv_client_name": "/coax_bool"},
                    "set_coax_light": {"srv_client_name": "/coax"},
                    "ring_light": {"srv_client_name": "/ring"},
                }
            }
        ),
        encoding="utf-8",
    )
    interfaces = make_camera_interfaces()
    handler = ImageProcessingHandler(ros_camera_interfaces=interfaces)

    handler.set_camera_parameter_from_file(config_path)

    assert interfaces.exposure_time_interface.config == {
        "srv_client_name": "/exposure"
    }
    assert interfaces.set_coax_light_bool_interface.config == {
        "srv_client_name": "/coax_bool"
    }
    assert interfaces.set_coax_light_interface.config == {
        "srv_client_name": "/coax"
    }
    assert interfaces.set_ring_light_interfaces.config == {
        "srv_client_name": "/ring"
    }
    assert handler.set_camera_exposure_time(50) == (50,)
    assert handler.set_camera_coax_light_bool(True) == (True,)
    assert handler.set_camera_coax_light(75) == (75,)
    assert handler.set_ring_light([True], [100]) == ([True], [100])
