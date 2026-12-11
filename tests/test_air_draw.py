import runpy
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import cv2 as cv
import numpy as np


ROOT = Path(__file__).resolve().parents[1]
APP = runpy.run_path(str(ROOT / 'air-draw.py'))


class FakeCamera:
    def __init__(self, frame):
        self.frame = frame
        self.closed = False

    def read(self):
        return True, self.frame.copy()

    def release(self):
        self.closed = True


class FakeDetector:
    def __init__(self, missing=None, pinching=False, y=0.5):
        self.count = 0
        self.closed = False
        self.missing = missing
        self.pinching = pinching
        self.y = y

    def detect(self, image):
        self.count += 1
        if self.count == self.missing:
            return SimpleNamespace(hand_landmarks=[])
        x = 0.3 + self.count * 0.015
        hand = [SimpleNamespace(x=0.5, y=0.5) for _ in range(21)]
        hand[8] = SimpleNamespace(x=x, y=self.y)
        hand[4] = SimpleNamespace(x=x + 0.02 if self.pinching else 0.9, y=self.y)
        return SimpleNamespace(hand_landmarks=[hand])

    def close(self):
        self.closed = True


class AirDrawTests(unittest.TestCase):
    def run_app(self, keys, missing=None, pinching=False, y=0.5, fail=False):
        frame = np.full((480, 640, 3), 80, dtype=np.uint8)
        camera = FakeCamera(frame)
        detector = FakeDetector(missing, pinching, y)
        saved = []
        events = iter(ord(key) for key in keys)

        def save(path, image):
            saved.append(image.copy())
            return True

        def wait_key(delay):
            if fail:
                raise RuntimeError('Simulated processing error')
            return next(events)

        creator = APP['mp'].tasks.vision.HandLandmarker
        with patch.dict(APP['main'].__globals__, open_camera=lambda: camera), \
                patch.object(creator, 'create_from_model_path', return_value=detector), \
                patch.object(cv, 'imshow'), patch.object(cv, 'destroyAllWindows'), \
                patch.object(cv, 'waitKey', side_effect=wait_key), \
                patch.object(cv, 'imwrite', side_effect=save), patch.object(Path, 'mkdir'):
            if fail:
                with self.assertRaises(RuntimeError):
                    APP['main']()
            else:
                APP['main']()

        self.assertTrue(camera.closed)
        self.assertTrue(detector.closed)
        return saved

    def test_preview_preserves_strokes_without_mutating_layers(self):
        canvas = np.zeros((480, 640, 3), dtype=np.uint8)
        camera = np.full_like(canvas, 80)
        canvas[200, 300] = (0, 0, 255)
        for mode in ('Black', 'Camera', 'Foggy'):
            with self.subTest(mode=mode):
                preview = APP['drawing_preview'](canvas, camera, mode)
                np.testing.assert_array_equal(preview[200, 300], canvas[200, 300])
                self.assertFalse(np.shares_memory(preview, canvas))
                self.assertFalse(np.shares_memory(preview, camera))
                ok, encoded = cv.imencode('.png', preview)
                self.assertTrue(ok)
                np.testing.assert_array_equal(cv.imdecode(encoded, cv.IMREAD_COLOR), preview)
        canvas[200, 300] = 0
        np.testing.assert_array_equal(APP['drawing_preview'](canvas, camera, 'Camera'), camera)

    def test_status_area_excludes_whole_brush(self):
        for size in (2, 16, 60):
            self.assertFalse(APP['can_draw']((300, 105), size, 640, 480))
            self.assertFalse(APP['can_draw']((300, 105 + size // 2), size, 640, 480))
            self.assertTrue(APP['can_draw']((300, 240), size, 640, 480))

    def test_no_hidden_strokes_under_status_bar(self):
        saved = self.run_app(['s', 'q'], pinching=True, y=0.15)
        self.assertFalse(np.any(saved[0]))

    def test_pinch_drawing_still_works(self):
        saved = self.run_app(['s', 'q'], pinching=True)
        self.assertTrue(np.any(saved[0]))

    def test_index_marker_and_menu_pause(self):
        saved = self.run_app(['i', ' ', ' ', 's', 'm', ' ', 'm', 's', 'q'])
        self.assertTrue(np.any(saved[0]))
        np.testing.assert_array_equal(saved[0], saved[1])

    def test_tracking_loss_lifts_index_marker(self):
        saved = self.run_app(['i', ' ', 's', 's', 'q'], missing=3)
        self.assertFalse(np.any(saved[0]))
        self.assertFalse(np.any(saved[1]))

    def test_save_uses_selected_background_without_controls(self):
        for key, value in (('5', 0), ('6', 80), ('7', 145)):
            with self.subTest(key=key):
                saved = self.run_app(['m', key, 's', 'q'])
                self.assertTrue(np.all(saved[0] == value))

    def test_cleanup_after_error(self):
        self.run_app([], fail=True)


if __name__ == '__main__':
    unittest.main()
