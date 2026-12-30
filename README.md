# Color Detection with OpenCV

[![Tests](https://github.com/fawaz-almunashit/opencv-color-detection/actions/workflows/tests.yml/badge.svg)](https://github.com/fawaz-almunashit/opencv-color-detection/actions/workflows/tests.yml)

Finds the largest red, green, blue or yellow object in a live camera feed and draws a box around it. It also works on single images.

![Each color found in the same scene](docs/demo.jpg)

*Program output on a synthetic test scene, searched once for each color.*

## How it works

1. **Noise removal.** A 5 × 5 median filter replaces wrong pixels with the color around them.
2. **HSV conversion.** Hue separates the color from the brightness, so one range covers bright and dark shades.
3. **Masking.** `cv2.inRange` keeps the pixels of the chosen color. Red sits on both ends of OpenCV's hue scale, so it uses two ranges.
4. **Cleaning.** Morphological opening removes specks, and closing fills small holes.
5. **Detection.** The largest contour above 800 pixels gets the bounding box.

## Result: detection in noisy images

The first version had no noise filter. Wrong pixels left holes in the mask, and the opening step then erased the whole object. Adding the median filter raised correct detections from **58.7% to 100%** over 5,000 generated scenes.

| Noisy pixels | Without the filter | With the filter |
| --- | --- | --- |
| 0% | 100% | 100% |
| 5% | 100% | 100% |
| 10% | 93.5% | 100% |
| 20% | 0% | 100% |
| 30% | 0% | 100% |
| **All scenes** | **58.7%** | **100%** |

Each scene has one colored rectangle on a gray background, and noise replaces a share of the pixels with random colors. A detection is correct when all four box values are within 5 pixels. The filter adds 1 to 2 ms to each 640 × 480 frame. Run `python benchmark.py` to repeat the test.

## Run it

```bash
git clone https://github.com/fawaz-almunashit/opencv-color-detection.git
cd opencv-color-detection
pip install -r requirements.txt
python color_detection.py
```

| Key | Action |
| --- | --- |
| `r` `g` `b` `y` | Look for red, green, blue or yellow |
| `q` | Quit |

To process one image:

```bash
python color_detection.py --image docs/sample.jpg --color Blue --output result.jpg
# Blue: x=430 y=111 width=160 height=132
```

## Tests

```bash
pip install pytest
pytest
```

The tests draw scenes with known positions and check that each color is found within 2 pixels, that the other three colors and small specks are ignored, that the largest object wins, and that objects are still found with 10% and 30% noisy pixels.

## Limits

The benchmark uses generated scenes, not camera recordings. The HSV ranges are fixed, so strong colored light or very dark scenes can shift a color out of its range. Adjust `COLOR_RANGES` in `color_detection.py` for your lighting.

---

Built by [Fawaz Saeed Al Munashit](https://github.com/fawaz-almunashit) during the Robotics and AI internship at Smart Methods Est., 2026.
