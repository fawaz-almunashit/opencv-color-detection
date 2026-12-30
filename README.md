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

## Inside the code

The detector is two functions in [`color_detection.py`](color_detection.py), so other programs can import it. The first one turns a frame into a mask, the second one finds the object:

```python
smooth = cv2.medianBlur(frame, 5)
hsv = cv2.cvtColor(smooth, cv2.COLOR_BGR2HSV)
mask = np.zeros(hsv.shape[:2], dtype=np.uint8)
for lower, upper in COLOR_RANGES[color]:
    mask |= cv2.inRange(hsv, np.array(lower), np.array(upper))

mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, KERNEL)
return cv2.morphologyEx(mask, cv2.MORPH_CLOSE, KERNEL)
```

**Color ranges.** OpenCV stores the hue as 0 to 179, which is half of the angle on the color wheel:

| Color | Hue | Saturation | Value |
| --- | --- | --- | --- |
| Red | 0–10 and 170–179 | 120–255 | 70–255 |
| Yellow | 20–35 | 100–255 | 100–255 |
| Green | 35–85 | 70–255 | 50–255 |
| Blue | 90–130 | 80–255 | 50–255 |

**Median filter.** Each value becomes the median of the 25 values around it. Inside an area of one color, wrong pixels change the result only when they are the majority, so the filter removes them without blurring the edges.

**Opening and closing** with a 5 × 5 square $`B`$. Erosion $`\ominus`$ keeps a pixel only if the whole square around it is set, and dilation $`\oplus`$ sets a pixel if any pixel of the square is set:

```math
\text{open}(M) = (M \ominus B) \oplus B, \qquad \text{close}(M) = (M \oplus B) \ominus B
```

This explains the failure that the next section measures: a single hole in the mask makes the erosion delete all 25 pixels around it. With a hole in every few pixels, nothing is left for the dilation to grow back.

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
