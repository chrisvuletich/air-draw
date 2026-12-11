# AirDraw

Draw in the air with your webcam and hand gestures. AirDraw is a Python desktop project built with OpenCV, MediaPipe, and NumPy: your index fingertip becomes the brush, and a pinch puts it onto the canvas.

An optional index mode lets you position your finger freely and use Space to lift or lower the marker. Keyboard shortcuts handle colors, tool size, erasing, and saving.

![AirDraw demo showing hand-controlled drawing and camera backgrounds](docs/media/airdraw-demo.gif)

The demo is sped up to approximately 1.67×; the application runs in real time.

## Features

- Continuous strokes controlled by your index fingertip.
- Pinch-to-draw by default, with an optional index-only mode.
- Four drawing colors: white, red, green, and blue.
- Adjustable brush and eraser size, from 2 to 60 pixels.
- Eraser outline to preview the area you will erase.
- On-screen controls menu that pauses drawing.
- Black, live camera, and foggy camera drawing backgrounds.
- PNG export of your artwork without cursors or interface text.

## Setup

Use **64-bit Python 3.12** for the setup below, a working webcam, and a desktop session that can display OpenCV windows. The pinned MediaPipe version provides Python 3.9–3.12 packages; Python 3.13 and newer are not supported by this setup. Live drawing and a fresh dependency installation have been tested on macOS with Python 3.9.6. Python 3.12 setup and Windows/Linux webcam behavior have not yet been verified here. See the [release checklist](docs/release-checklist.md) for validation details.

Clone the repository:

```bash
git clone https://github.com/chrisvuletich/air-draw.git
cd air-draw
```

Create a virtual environment:

```bash
python3.12 -m venv .venv
```

Activate it on macOS or Linux:

```bash
source .venv/bin/activate
```

On Windows PowerShell, create and activate it with:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Install the versions used during development:

```bash
python -m pip install -r requirements.txt
python -m pip check
```

The `opencv-contrib-python` package provides the `cv2` import and desktop windows. Keep the included `hand_landmarker.task` model beside `air-draw.py`.

If PowerShell blocks activation, use `.\.venv\Scripts\python.exe` in place of `python` in the install and run commands. Recreate the environment on each computer instead of copying `.venv`.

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
| `5` / `6` / `7` (menu open) | Select black / live camera / foggy camera background |
| `q` | Quit |

Brush and eraser share a size setting. Clearing removes the drawing without changing your selected color or tool. Quitting does not automatically save.

The top status area is reserved for controls. Move the whole brush below it to draw; entering that area lifts the stroke so hidden marks are not saved.

Press `m` to open controls and settings, choose `5` for black, `6` for the live camera, or `7` for a blurred, translucent-looking camera background, then press `m` again to draw. Switching backgrounds preserves your artwork. Strokes stay fixed on screen; they do not follow your face. Erasing reveals the selected background. PNG saves include the selected background.

## Saved artwork

Pressing `s` creates an `artwork/` folder beside the script if needed and saves a timestamped file, for example:

```text
artwork/airdraw_20261208_193045_123456.png
```

The terminal reports the saved path or an error. Exports contain the colored strokes over the selected black, live camera, or foggy camera background, without pointers, menus, or status labels. Camera modes capture the camera frame shown when you press `s`.

## How it works

OpenCV captures and mirrors each webcam frame. MediaPipe detects hand landmarks, and the application converts the index and thumb positions into pixel coordinates. A pinch is detected from the distance between the fingertips. Consecutive index positions are joined with lines on a persistent NumPy canvas.

The artwork is composited with the selected background each frame, then copied before adding temporary cursors and text. Saving uses the composite without interface overlays. Erasing paints black onto the stroke canvas, revealing the selected background in the composite. The application processes the first detected hand.

## Limitations and troubleshooting

- **Wobbly lines or unreliable pinches:** use even lighting, keep your hand visible, and avoid fast movement. There is no position smoothing; pinch detection uses a fixed 70-pixel threshold, so sensitivity changes with camera resolution and hand distance. Index mode is an alternative to holding a pinch.
- **Camera cannot open:** allow camera access and close other apps using it. AirDraw currently opens camera index `0`.
- **Keys do not respond:** focus an OpenCV window and use lowercase letters. Tap toggle keys; holding them may repeat the action.
- **Index marker lifts unexpectedly:** losing tracking or opening the menu lifts it intentionally. Tap Space to lower it again after your hand is detected.
- **Installation fails:** check that you are using 64-bit Python 3.12 and the provided requirements. Do not install another OpenCV package alongside `opencv-contrib-python` in the same environment.
- **Model cannot be found:** keep `hand_landmarker.task` beside the script. Its path does not depend on your terminal's working directory.
- **Save fails:** check the terminal error and write access to the folder containing the script. Camera and foggy modes include the current webcam image in the saved PNG.

The current application uses separate webcam and drawing windows. Processing happens locally; there are no accounts or cloud services. New background types, gesture menus, and additional brush styles are outside the v1.0 scope.

## Validation

Run the camera-free regression checks from the repository root:

```bash
python -m unittest discover -s tests -v
```

For release review and the final live-camera checks, see [the release checklist](docs/release-checklist.md).

## License and credits

AirDraw code and documentation are available under the [MIT License](LICENSE). The bundled Google MediaPipe model retains its Apache 2.0 license; see [third-party notices](THIRD_PARTY_NOTICES.md) for its source, checksum, and license text.
