import numpy as np
import pytest

from pm_vision_manager.va_py_modules.feature_detect_functions.picture_reference_matcher import (
    PictureReferenceMatcherError,
    _ChamferSearchEngine,
)


def _engine(template):
    engine = _ChamferSearchEngine(
        edge_percentile=98.0,
        ignore_border=2,
        reference_keypoint=(50.0, 0.0),
    )
    engine.template = template
    return engine


def test_template_edges_use_interior_threshold_for_boundary_keypoint():
    template = np.full((100, 100), 100, dtype=np.uint8)
    template[0, :] = 255
    template[20:30, 45:55] = 120

    points = _engine(template).template_points(template)
    absolute_points = points + np.array([50.0, 50.0])

    assert len(points) > 0
    assert np.all(absolute_points[:, 1] >= 2)


def test_flat_boundary_keypoint_reports_matcher_error():
    template = np.full((100, 100), 100, dtype=np.uint8)

    with pytest.raises(PictureReferenceMatcherError, match="visible contrast"):
        _engine(template).template_points(template)


def _distinctive_reference():
    template = np.full((60, 40), 127, dtype=np.uint8)
    rng = np.random.default_rng(4)
    template[15:55, 5:35] = rng.choice(
        np.array([0, 255], dtype=np.uint8), size=(40, 30)
    )
    return template


def test_ncc_position_uses_features_far_from_reference_keypoint():
    template = _distinctive_reference()
    image = np.full((140, 180), 127, dtype=np.uint8)
    image[30:90, 70:110] = template
    engine = _ChamferSearchEngine(
        reference_keypoint=(20.0, 2.0),
        coarse_angle_min=0.0,
        coarse_angle_max=0.0,
    ).set_images(template, image)

    correlation, center_x, center_y, angle = engine.keypoint_ncc_seed(
        angle_step=1.0
    )

    assert correlation > 0.99
    assert center_x == pytest.approx(90.0, abs=1.0)
    assert center_y == pytest.approx(60.0, abs=1.0)
    assert angle == 0.0


def test_ncc_reports_spatially_distinct_ambiguous_match():
    template = _distinctive_reference()
    image = np.full((140, 220), 127, dtype=np.uint8)
    image[30:90, 30:70] = template
    image[30:90, 140:180] = template
    engine = _ChamferSearchEngine(
        reference_keypoint=(20.0, 2.0),
        coarse_angle_min=0.0,
        coarse_angle_max=0.0,
    ).set_images(template, image)

    engine.keypoint_ncc_seed(angle_step=1.0)

    assert engine.last_ncc_correlation > 0.99
    assert engine.last_ncc_second_correlation > 0.99
    assert engine.last_ncc_margin == pytest.approx(0.0, abs=1e-6)
