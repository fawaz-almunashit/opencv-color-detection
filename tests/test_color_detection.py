import cv2
import numpy as np
import pytest

from benchmark import score
from color_detection import COLOR_RANGES, annotate, build_mask, find_largest_object

BGR = {
    "Red": (30, 30, 220),
    "Green": (40, 170, 40),
    "Blue": (200, 80, 30),
    "Yellow": (30, 210, 230),
}


def scene(color, box=(200, 120, 90, 60)):
    """Gray background with one colored rectangle."""
    frame = np.full((360, 480, 3), 90, np.uint8)
    x, y, w, h = box
    cv2.rectangle(frame, (x, y), (x + w - 1, y + h - 1), BGR[color], -1)
    return frame


@pytest.mark.parametrize("color", COLOR_RANGES)
def test_box_matches_the_object(color):
    found = find_largest_object(build_mask(scene(color), color))
    assert found == pytest.approx((200, 120, 90, 60), abs=2)


@pytest.mark.parametrize("color", COLOR_RANGES)
def test_other_colors_are_ignored(color):
    for other in set(COLOR_RANGES) - {color}:
        assert find_largest_object(build_mask(scene(other), color)) is None


def test_red_is_found_on_both_ends_of_the_hue_scale():
    for hue in (3, 176):
        hsv = np.full((200, 200, 3), (hue, 220, 200), np.uint8)
        frame = cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)
        assert build_mask(frame, "Red").all()


def test_small_specks_are_ignored():
    frame = scene("Green", box=(100, 100, 12, 12))
    assert find_largest_object(build_mask(frame, "Green")) is None


def test_largest_object_wins():
    frame = scene("Blue", box=(20, 200, 40, 40))
    cv2.rectangle(frame, (250, 100), (369, 199), BGR["Blue"], -1)
    x, _, w, _ = annotate(frame, "Blue")
    assert (x, w) == pytest.approx((250, 120), abs=2)


@pytest.mark.parametrize("noise", (0.1, 0.3))
def test_noisy_images(noise):
    assert score(noise, scenes=40) == 1
