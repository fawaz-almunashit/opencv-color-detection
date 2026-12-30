"""Measure how well the detector finds objects in noisy images.

Each scene has one colored rectangle of random size and position on a gray
background. Noise replaces a share of the pixels with random colors. A
detection counts as correct when all four box values are within 5 pixels.

Usage: python benchmark.py
"""

import cv2
import numpy as np

import color_detection as detector

SCENES = 1000
NOISE_LEVELS = (0.0, 0.05, 0.10, 0.20, 0.30)
TOLERANCE = 5
BGR = {
    "Red": (30, 30, 220),
    "Green": (40, 170, 40),
    "Blue": (200, 80, 30),
    "Yellow": (30, 210, 230),
}


def make_scene(rng, noise, height=480, width=640):
    """Return (frame, color name, true box)."""
    frame = np.full((height, width, 3), int(rng.integers(60, 160)), np.uint8)
    color = str(rng.choice(list(BGR)))
    w, h = int(rng.integers(50, 201)), int(rng.integers(50, 201))
    x, y = int(rng.integers(0, width - w)), int(rng.integers(0, height - h))
    cv2.rectangle(frame, (x, y), (x + w - 1, y + h - 1), BGR[color], -1)

    hit = rng.random((height, width)) < noise
    frame[hit] = rng.integers(0, 256, (int(hit.sum()), 3), dtype=np.uint8)
    return frame, color, (x, y, w, h)


def is_correct(found, true):
    return found is not None and all(
        abs(a - b) <= TOLERANCE for a, b in zip(found, true)
    )


def score(noise, scenes=SCENES, seed=2026):
    """Return the share of scenes with a correct box."""
    rng = np.random.default_rng(seed)
    correct = 0
    for _ in range(scenes):
        frame, color, box = make_scene(rng, noise)
        mask = detector.build_mask(frame, color)
        correct += is_correct(detector.find_largest_object(mask), box)
    return correct / scenes


def main():
    scores = [score(noise) for noise in NOISE_LEVELS]
    for noise, value in zip(NOISE_LEVELS, scores):
        print(f"{noise:4.0%} noisy pixels: {value:.1%} correct")
    print(f"All {SCENES * len(NOISE_LEVELS):,} scenes: {np.mean(scores):.1%} correct")


if __name__ == "__main__":
    main()
