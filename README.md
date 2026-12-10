# AirDraw

Draw in the air with your webcam and hand gestures. AirDraw is a Python desktop project built with OpenCV, MediaPipe, and NumPy: your index fingertip becomes the brush, and a pinch puts it onto the canvas.

An optional index mode lets you position your finger freely and use Space to lift or lower the marker. Keyboard shortcuts handle colors, tool size, erasing, and saving.

## Features

- Continuous strokes controlled by your index fingertip.
- Pinch-to-draw by default, with an optional index-only mode.
- Four drawing colors: white, red, green, and blue.
- Adjustable brush and eraser size, from 2 to 60 pixels.
- Eraser outline to preview the area you will erase.
- On-screen controls menu that pauses drawing.
- PNG export of your artwork without cursors or interface text.

## Setup

You need Python, a working webcam, and a desktop session that can display OpenCV windows. The development environment has been tested on macOS with Python 3.9.6 and the package versions below. Other environments have not yet been verified.

Clone the repository:

```bash
git clone https://github.com/chrisvuletich/air-draw.git
cd air-draw
```

Create a virtual environment:

```bash
python3 -m venv .venv
```

Activate it on macOS or Linux:

```bash
source .venv/bin/activate
```

On Windows PowerShell, create and activate it with:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Install the versions used during development:

```bash
python -m pip install mediapipe==0.10.21 opencv-contrib-python==4.11.0.86 numpy==1.26.4
```

The `opencv-contrib-python` package provides the `cv2` import and desktop windows. Keep the included `hand_landmarker.task` model beside `air-draw.py`.

Run:

```bash
python air-draw.py
```

Allow camera access if prompted. Two windows open: `frame` shows the mirrored webcam and fingertip markers; `canvas` shows the drawing, tool status, and controls.

## Drawing your first picture

1. Keep one hand clearly visible in front of the camera.
2. Bring your thumb and index fingertip together to draw. Separate them to lift the brush.
3. Use keys `1`–`4` to choose a color and `-` / `=` to change size.
4. Press `e` to erase with the same gesture; press it again to return to your selected brush color.
5. Press `s` to save the artwork before quitting with `q`.

For index mode, press `i`, then tap Space once to lower the marker. Move your index finger to draw, and tap Space again to lift it. You do not need to pinch in this mode. Switching modes, opening the menu, or losing hand tracking lifts the index-mode marker.

## Controls

Focus an OpenCV window before using the keyboard. Use lowercase letters and tap toggle keys rather than holding them.

| Control | Action |
| --- | --- |
| Pinch / release | Draw or erase / lift in pinch mode |
| `i` | Switch between pinch and index mode |
| Space | Toggle marker down/up in index mode |
| `1` | White |
| `2` | Red |
| `3` | Green |
| `4` | Blue |
| `-` / `=` | Decrease / increase active tool size |
| `e` | Toggle brush / eraser |
| `c` | Clear the canvas immediately |
| `s` | Save artwork as a PNG |
| `m` | Show / hide controls; drawing pauses while open |
| `q` | Quit |

Brush and eraser share a size setting. Clearing removes the drawing without changing your selected color or tool. Quitting does not automatically save.

## Saved artwork

Pressing `s` creates an `artwork/` folder beside the script if needed and saves a timestamped file, for example:

```text
artwork/airdraw_20261208_193045_123456.png
```

The terminal reports the saved path or an error. Exports contain the colored strokes on a black background, without webcam footage, pointers, menus, or status labels.

## How it works

OpenCV captures and mirrors each webcam frame. MediaPipe detects hand landmarks, and the application converts the index and thumb positions into pixel coordinates. A pinch is detected from the distance between the fingertips. Consecutive index positions are joined with lines on a persistent NumPy canvas.

The canvas preview is copied each frame before adding temporary cursors and text. Saving uses the original canvas. Erasing paints black onto that canvas. The application processes the first detected hand.

## Limitations and troubleshooting

- **Wobbly strokes or missed pinches:** use even lighting, keep your hand in view, and avoid rapid movement. The current version has no position smoothing and uses a fixed 70-pixel pinch threshold, so sensitivity varies with hand distance and camera resolution.
- **Camera will not open:** check camera permissions and whether another application is using it. The script currently opens camera index `0`.
- **Keys do not respond:** focus one of the OpenCV windows. Holding a toggle key can repeat the action.
- **Index mode stops after your hand leaves view:** this is intentional. Bring your hand back and tap Space to lower the marker again.
- **Model cannot be found:** confirm `hand_landmarker.task` is beside the script.
- **Package installation fails:** check your Python version and platform against the pinned packages. Do not copy a virtual environment between computers; create a new one.

The current interface uses separate camera and canvas windows. Camera-background drawing, image backgrounds, and additional brush styles are outside this version.
