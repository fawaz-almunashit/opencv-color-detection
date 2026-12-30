# Color Detection with OpenCV

[![Tests](https://github.com/fawaz-almunashit/opencv-color-detection/actions/workflows/tests.yml/badge.svg)](https://github.com/fawaz-almunashit/opencv-color-detection/actions/workflows/tests.yml)

Finds the largest red, green, blue or yellow object in a live camera feed and draws a box around it. It also works on single images.

![Each color found in the same scene](docs/demo.jpg)

*Program output on a synthetic test scene, searched once for each color.*

## How it works

1. **HSV conversion.** Hue separates the color from the brightness, so one range covers bright and dark shades.
2. **Masking.** `cv2.inRange` keeps the pixels of the chosen color. Red sits on both ends of OpenCV's hue scale, so it uses two ranges.
3. **Cleaning.** Morphological opening removes specks, and closing fills small holes.
4. **Detection.** The largest contour above 800 pixels gets the bounding box.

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
# Blue: x=430 y=110 width=161 height=133
```

## Tests

```bash
pip install pytest
pytest
```

The tests draw scenes with known positions and check that each color is found within 2 pixels, that the other three colors and small specks are ignored, and that the largest object wins.

## Limits

The HSV ranges are fixed, so strong colored light or very dark scenes can shift a color out of its range. Adjust `COLOR_RANGES` in `color_detection.py` for your lighting.

---

Built by [Fawaz Saeed Al Munashit](https://github.com/fawaz-almunashit) during the Robotics and AI internship at Smart Methods Est., 2026.
