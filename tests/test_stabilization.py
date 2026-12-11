import unittest
from types import SimpleNamespace
from unittest.mock import Mock

from gesturecanvas.geometry import Point
from gesturecanvas.tracking import HandObservation
from gesturecanvas.stabilization import HandStabilizer
from gesturecanvas.diagnostics import FrameMetrics
from gesturecanvas.overlay import CONNECTIONS, pixel, render_tracking
from gesturecanvas.__main__ import parser


def hand(x, label="Left"):
    return HandObservation(tuple(Point(x + i * .001, .2 + i * .002) for i in range(21)), label, .9)


class StabilizationTests(unittest.TestCase):
    def test_smoothing(self):
        s = HandStabilizer(alpha=.5)
        a = s.update([hand(.2)], 1)[0]
        b = s.update([hand(.3)], 2)[0]
        self.assertEqual(a.track_id, b.track_id)
        self.assertAlmostEqual(b.observation.landmarks[0].x, .25)

    def test_reordered_hands(self):
        s = HandStabilizer()
        a, b = s.update([hand(.2), hand(.8, "Right")], 1)
        y, x = s.update([hand(.79, "Right"), hand(.21)], 2)
        self.assertEqual((x.track_id, y.track_id), (a.track_id, b.track_id))

    def test_expiration(self):
        s = HandStabilizer(ttl_ms=10)
        a = s.update([hand(.2)], 1)[0]
        self.assertEqual(s.update([], 5), ())
        self.assertEqual(s.update([hand(.2)], 6)[0].track_id, a.track_id)
        self.assertNotEqual(s.update([hand(.2)], 17)[0].track_id, a.track_id)

    def test_distance_gate(self):
        s = HandStabilizer(max_distance=.1)
        a = s.update([hand(.1)], 1)[0]
        self.assertNotEqual(s.update([hand(.9)], 2)[0].track_id, a.track_id)

    def test_reset(self):
        s = HandStabilizer()
        a = s.update([hand(.2)], 50)[0]
        s.reset()
        self.assertNotEqual(s.update([hand(.2)], 1)[0].track_id, a.track_id)

    def test_validation(self):
        with self.assertRaises(ValueError):
            HandStabilizer(alpha=0)
        s = HandStabilizer()
        s.update([], 1)
        with self.assertRaises(ValueError):
            s.update([], 1)
        with self.assertRaises(ValueError):
            s.update([hand(.1)] * 3, 2)

    def test_distinct_tracks(self):
        s = HandStabilizer()
        s.update([hand(.2)], 1)
        a, b = s.update([hand(.2), hand(.21)], 2)
        self.assertNotEqual(a.track_id, b.track_id)
        self.assertLessEqual(len(s.tracks), 2)


class DiagnosticsTests(unittest.TestCase):
    def test_window(self):
        m = FrameMetrics(window=3)
        self.assertEqual(m.fps, 0)
        for t, p in [(0, 4), (20, 5), (40, 6), (60, 7)]:
            m.record(t, p)
        self.assertAlmostEqual(m.fps, 50)
        self.assertAlmostEqual(m.mean_processing_ms, 6)

    def test_invalid_time(self):
        m = FrameMetrics()
        m.record(10, 1)
        with self.assertRaises(ValueError):
            m.record(10, 1)
        with self.assertRaises(ValueError):
            m.record(11, -1)


class OverlayTests(unittest.TestCase):
    def test_clip(self):
        self.assertEqual(pixel(Point(-.2, 1.4), 100, 50), (0, 49))
        with self.assertRaises(ValueError):
            pixel(Point(0, 0), 0, 50)

    def test_render_calls(self):
        backend = Mock()
        frame = SimpleNamespace(shape=(480, 640, 3))
        hands = HandStabilizer().update([hand(.2)], 1)
        self.assertIs(render_tracking(frame, hands, FrameMetrics(), backend=backend), frame)
        self.assertEqual(backend.line.call_count, len(CONNECTIONS))
        self.assertEqual(backend.circle.call_count, 21)
        self.assertEqual(backend.putText.call_count, 2)

    def test_cli_requires_camera(self):
        with self.assertRaises(SystemExit):
            parser().parse_args([])
        self.assertEqual(parser().parse_args(["--camera", "0"]).camera, 0)


if __name__ == "__main__":
    unittest.main()
