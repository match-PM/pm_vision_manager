import numpy as np
import pytest

from pm_vision_manager.va_py_modules.feature_detect_functions.picture_reference_matcher import (
    PictureReferenceMatcherError,
    _ChamferSearchEngine,
)


def _focused_engine(template):
    engine = _ChamferSearchEngine(
        edge_percentile=98.0,
        ignore_border=2,
        reference_keypoint=(50.0, 0.0),
    )
    engine.template = template
    engine._keypoint_focus_radius = 48.0
    return engine


def test_template_edges_use_interior_threshold_for_boundary_keypoint():
    template = np.full((100, 100), 100, dtype=np.uint8)
    template[0, :] = 255
    template[20:30, 45:55] = 120

    points = _focused_engine(template).template_points(template)
    absolute_points = points + np.array([50.0, 50.0])

    assert len(points) > 0
    assert np.all(absolute_points[:, 1] >= 2)


def test_flat_boundary_keypoint_reports_matcher_error():
    template = np.full((100, 100), 100, dtype=np.uint8)

    with pytest.raises(PictureReferenceMatcherError, match="visible contrast"):
        _focused_engine(template).template_points(template)
