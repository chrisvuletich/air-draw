# v1.0 release review

This branch prepares the release. It does not change repository visibility,
close issues, publish a release, or upload anything to LinkedIn.

## Included changes

- Prevent drawing beneath the status bar; entering it resets the stroke.
- Ignore local artifacts, Python caches, and macOS metadata; remove tracked metadata while retaining local files.
- Add one intentionally selected, sped-up demo GIF under `docs/media/`.
- Specify Python 3.12 setup and document tracking limitations.
- Add an MIT license for AirDraw and Apache 2.0 attribution for the unmodified Google model.
- Add camera-free regression checks. Test saves and webcam input are mocked.

## Automated validation

- Eight regression tests pass in the existing development environment and a fresh Python 3.9.6 environment installed from `requirements.txt`.
- The fresh environment passes `pip check`; preview PNGs round-trip correctly through OpenCV encoding/decoding.
- Local documentation links and the demo asset resolve.
- The bundled model SHA-256 matches Google's official version 1 download.
- The real bundled model initializes, processes a blank RGB image, and closes in the fresh environment. This required macOS graphics access outside the sandbox; no webcam was opened.
- Python 3.12 environment creation was attempted but this computer's Homebrew Python has a broken `pyexpat`/system `libexpat` linkage. It fails before AirDraw dependencies install. Python 3.12 setup remains unverified here; the README does not claim otherwise. The existing interpreter was not modified.

These checks do not replace the live webcam review below.

## Required live review

- [ ] Launch, draw a continuous stroke, release, and start elsewhere without a connecting line.
- [ ] Switch to index mode; Space lifts/lowers the marker. Tracking loss and opening the menu lift it.
- [ ] Test all four colors, size limits, erasing, and clear.
- [ ] Cross into the status bar while drawing; no hidden stroke should appear in an exported PNG.
- [ ] Switch between black, camera, and foggy backgrounds without losing artwork.
- [ ] Save each background; compare PNGs with the drawing view and confirm controls are absent.
- [ ] Quit and relaunch to confirm camera release.
- [ ] Review README, demo, license choice, and third-party notices.

## GitHub issue reconciliation after approval

Issues are repository-wide, not branch-specific. These updates are proposed for
after this branch is approved, so the live roadmap remains untouched during review.

| Issue | Proposed action |
| --- | --- |
| #1 — Roadmap | Replace the old feature list with the shipped v1.0 tools; link to this checklist and mark remaining ideas as deferred. |
| #2 — Pinch-controlled color palette | Defer beyond v1.0. Keyboard colors are implemented; the gesture palette is not. |
| #3 — Fingertip cursors | Close as completed. Distinct index/thumb cursors and the eraser outline are implemented. |
| #4 — Solid background colors | Defer beyond v1.0. Black/camera/foggy selection is implemented, but arbitrary light/dark solid colors are not. |
| #5 — Live camera overlay | Close as completed. Camera composition and background switching are implemented. Face tracking remains outside scope. |
| #6 — Multiple brush styles | Defer beyond v1.0. Adjustable round brush size is implemented; other styles are not. |

## Publication after approval

- [ ] Merge the reviewed branch.
- [ ] Make the repository public when ready to share its link.
- [ ] Create a `v1.0.0` tag and release describing the working functionality and known limitations.
- [ ] Upload the chosen demo and post text to LinkedIn manually.

Once the live checks pass, no additional feature work is required for v1.0.
