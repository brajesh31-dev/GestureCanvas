import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace as NS
from unittest.mock import Mock

from gesturecanvas.camera import Camera, CameraConfig, FrameClock
from gesturecanvas.tracking import Tracker, TrackingConfig, parse_result


class CameraTests(unittest.TestCase):
    def backend(self):
        cap = Mock()
        cap.isOpened.return_value = True
        cap.read.return_value = (True, NS(size=10))
        return cap, NS(VideoCapture=Mock(return_value=cap), CAP_PROP_FRAME_WIDTH=1,
                       CAP_PROP_FRAME_HEIGHT=2, CAP_PROP_FPS=3)

    def test_open_read_release(self):
        cap, backend = self.backend()
        with Camera(CameraConfig(index=2), backend=backend) as camera:
            self.assertEqual(camera.read().size, 10)
            backend.VideoCapture.assert_called_once_with(2)
        cap.release.assert_called_once()

    def test_failed_open_releases(self):
        cap, backend = self.backend()
        cap.isOpened.return_value = False
        with self.assertRaises(RuntimeError):
            with Camera(backend=backend):
                pass
        cap.release.assert_called_once()

    def test_failed_read_releases(self):
        cap, backend = self.backend()
        cap.read.return_value = (False, None)
        with self.assertRaises(RuntimeError):
            with Camera(backend=backend) as camera:
                camera.read()
        cap.release.assert_called_once()

    def test_failed_configuration_releases(self):
        cap, backend = self.backend()
        cap.set.side_effect = RuntimeError("mock failure")
        with self.assertRaises(RuntimeError):
            with Camera(backend=backend):
                pass
        cap.release.assert_called_once()

    def test_clock(self):
        values = iter([10_000_000, 10_000_000, 9_000_000, 20_000_000])
        clock = FrameClock(lambda: next(values))
        self.assertEqual([clock.next_ms() for _ in range(4)], [10, 11, 12, 20])

    def test_invalid_config(self):
        with self.assertRaises(ValueError):
            CameraConfig(width=0)


class TrackerTests(unittest.TestCase):
    def fixture(self):
        return [NS(x=i / 30, y=i / 40) for i in range(21)]

    def test_parse_two_hands_and_missing_metadata(self):
        hands = parse_result(NS(hand_landmarks=[self.fixture(), self.fixture()],
                                handedness=[[NS(category_name="Left", score=.9)]]))
        self.assertEqual([h.handedness for h in hands], ["Left", "Unknown"])
        self.assertAlmostEqual(hands[0].confidence, .9)
        self.assertIsNone(hands[1].confidence)

    def test_skip_bad_landmarks(self):
        bad = self.fixture()
        bad[0].x = float("nan")
        self.assertEqual(parse_result(NS(hand_landmarks=[bad, []])), ())

    def test_missing_model(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(FileNotFoundError):
                with Tracker(TrackingConfig(Path(tmp) / "missing.task"), backend=Mock()):
                    pass

    def test_video_adapter(self):
        detector = Mock()
        detector.detect_for_video.return_value = NS(hand_landmarks=[self.fixture()])
        options = Mock()
        vision = NS(HandLandmarkerOptions=options, RunningMode=NS(VIDEO="video"),
                    HandLandmarker=NS(create_from_options=Mock(return_value=detector)))
        backend = NS(tasks=NS(BaseOptions=Mock(), vision=vision), Image=Mock(),
                     ImageFormat=NS(SRGB="rgb"))
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "model.task"
            path.touch()
            with Tracker(TrackingConfig(path), backend=backend) as tracker:
                self.assertEqual(len(tracker.detect(object(), 1)), 1)
                self.assertEqual(options.call_args.kwargs["running_mode"], "video")
                self.assertEqual(options.call_args.kwargs["num_hands"], 2)
                with self.assertRaises(ValueError):
                    tracker.detect(object(), 1)
            detector.close.assert_called_once()
            detector.detect_for_video.assert_called_once()

    def test_invalid_tracking_config(self):
        with self.assertRaises(ValueError):
            TrackingConfig(Path("x"), max_hands=3)
        with self.assertRaises(ValueError):
            TrackingConfig(Path("x"), min_detection=float("nan"))


if __name__ == "__main__":
    unittest.main()
