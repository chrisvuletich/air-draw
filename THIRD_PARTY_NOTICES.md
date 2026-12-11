# Third-party notices

## MediaPipe Hand Landmarker model

`hand_landmarker.task` is Google's MediaPipe Hand Landmarker (full), float16,
version 1. The bundled file is byte-identical to the official download checked
on December 11, 2026.

- Provider: Google / MediaPipe.
- [Official model download](https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task).
- [Hand Landmarker documentation](https://developers.google.com/edge/mediapipe/solutions/vision/hand_landmarker).
- [Google model card](https://storage.googleapis.com/mediapipe-assets/Model%20Card%20Hand%20Tracking%20%28Lite_Full%29%20with%20Fairness%20Oct%202021.pdf), which identifies the model license as Apache License, Version 2.0.
- License: [Apache License, Version 2.0](third_party/Apache-2.0.txt).
- SHA-256: `fbc2a30080c3c557093b5ddfc334698132eb341044ccee322ccf8bcf3607cde1`.

The model is redistributed without modification. AirDraw's MIT license does not
replace the model's license.

## Python dependencies

MediaPipe, OpenCV, NumPy, and their dependencies retain their own licenses and
notices, distributed with their respective packages. They are installed through
`requirements.txt`; their package source is not included in this repository.
