"""Real-time color detection with OpenCV.

Finds the largest red, green, blue or yellow object in a camera feed or in a
single image and draws a box around it.
"""

import argparse
import sys

import cv2
import numpy as np

# HSV ranges. OpenCV stores hue as 0-179, and red sits on both ends of that
# scale, so it needs two ranges.
COLOR_RANGES = {
    "Red": [
        ((0, 120, 70), (10, 255, 255)),
        ((170, 120, 70), (179, 255, 255)),
    ],
    "Green": [((35, 70, 50), (85, 255, 255))],
    "Blue": [((90, 80, 50), (130, 255, 255))],
    "Yellow": [((20, 100, 100), (35, 255, 255))],
}

COLOR_KEYS = {
    ord("r"): "Red",
    ord("g"): "Green",
    ord("b"): "Blue",
    ord("y"): "Yellow",
}

MIN_AREA = 800  # pixels; smaller blobs are treated as noise
KERNEL = np.ones((5, 5), np.uint8)
WHITE = (255, 255, 255)


def build_mask(frame, color):
    """Return a clean binary mask of the pixels that match the color."""
    # The median filter repairs wrong pixels inside the object. Without it,
    # they leave holes that make the opening step erase the whole object.
    smooth = cv2.medianBlur(frame, 5)
    hsv = cv2.cvtColor(smooth, cv2.COLOR_BGR2HSV)
    mask = np.zeros(hsv.shape[:2], dtype=np.uint8)
    for lower, upper in COLOR_RANGES[color]:
        mask |= cv2.inRange(hsv, np.array(lower), np.array(upper))

    # Opening removes isolated specks, closing fills small holes.
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, KERNEL)
    return cv2.morphologyEx(mask, cv2.MORPH_CLOSE, KERNEL)


def find_largest_object(mask, min_area=MIN_AREA):
    """Return (x, y, width, height) of the largest blob, or None."""
    contours, _ = cv2.findContours(
        mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE
    )
    if not contours:
        return None
    largest = max(contours, key=cv2.contourArea)
    if cv2.contourArea(largest) <= min_area:
        return None
    return cv2.boundingRect(largest)


def write_text(frame, text, position):
    cv2.putText(
        frame, text, position, cv2.FONT_HERSHEY_SIMPLEX, 0.8, WHITE, 2
    )


def annotate(frame, color):
    """Detect the color, draw the result on the frame and return the box."""
    box = find_largest_object(build_mask(frame, color))
    if box:
        x, y, w, h = box
        cv2.rectangle(frame, (x, y), (x + w, y + h), WHITE, 2)
        write_text(frame, f"{color} detected", (x, max(y - 10, 25)))
    write_text(frame, f"Color: {color}", (20, 35))
    return box


def run_camera(index, color):
    camera = cv2.VideoCapture(index)
    if not camera.isOpened():
        sys.exit(f"Could not open camera {index}.")

    try:
        while True:
            success, frame = camera.read()
            if not success:
                break

            frame = cv2.flip(frame, 1)
            annotate(frame, color)
            cv2.imshow("Color Detection", frame)

            key = cv2.waitKey(1) & 0xFF
            if key == ord("q"):
                break
            color = COLOR_KEYS.get(key, color)
    finally:
        camera.release()
        cv2.destroyAllWindows()


def run_image(path, color, output):
    frame = cv2.imread(path)
    if frame is None:
        sys.exit(f"Could not read {path}.")

    box = annotate(frame, color)
    if box:
        print("{}: x={} y={} width={} height={}".format(color, *box))
    else:
        print(f"{color}: not found")
    if output:
        cv2.imwrite(output, frame)


def parse_args():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--color", choices=COLOR_RANGES, default="Red")
    parser.add_argument("--camera", type=int, default=0, help="camera index")
    parser.add_argument("--image", help="process one image instead of a camera")
    parser.add_argument("--output", help="where to save the annotated image")
    return parser.parse_args()


def main():
    args = parse_args()
    if args.image:
        run_image(args.image, args.color, args.output)
    else:
        run_camera(args.camera, args.color)


if __name__ == "__main__":
    main()
