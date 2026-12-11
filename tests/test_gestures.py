import unittest
from types import SimpleNamespace

from gesturecanvas.geometry import Point
from gesturecanvas.gestures import Gesture, GestureConfig, GestureEngine, classify


def pattern(*values):
    return dict(zip(("thumb", "index", "middle", "ring", "little"), values))


def hand(track_id=1, ratio=.7, states=None):
    states = states if states is not None else pattern(True, True, True, True, True)
    observation = SimpleNamespace(
        landmarks=tuple(Point(.2, .3) for _ in range(21)),
        states=lambda aspect: states,
        pinch=lambda aspect: ratio,
    )
    return SimpleNamespace(track_id=track_id, observation=observation)


class ClassificationTests(unittest.TestCase):
    def test_shapes(self):
        for states, expected in [
            (pattern(True, True, True, True, True), Gesture.OPEN_PALM),
            (pattern(False, False, False, False, False), Gesture.FIST),
            (pattern(True, True, False, False, False), Gesture.POINT),
            (pattern(False, True, True, False, False), Gesture.VICTORY),
            (pattern(False, False, True, False, True), Gesture.OTHER),
        ]:
            self.assertEqual(classify(states, .7), expected)

    def test_pinch_priority(self):
        self.assertEqual(classify(pattern(True, True, True, True, True), .2), Gesture.PINCH)

    def test_hysteresis(self):
        states = pattern(True, True, True, True, True)
        self.assertEqual(classify(states, .34), Gesture.OPEN_PALM)
        self.assertEqual(classify(states, .34, pinching=True), Gesture.PINCH)
        self.assertEqual(classify(states, .41, pinching=True), Gesture.OPEN_PALM)

    def test_unknown(self):
        self.assertEqual(classify({}, .7), Gesture.UNKNOWN)
        self.assertEqual(classify({}, None), Gesture.UNKNOWN)
        self.assertEqual(classify({}, float("nan")), Gesture.UNKNOWN)

    def test_config(self):
        with self.assertRaises(ValueError):
            GestureConfig(pinch_enter=.5, pinch_exit=.4)
        with self.assertRaises(ValueError):
            GestureConfig(debounce_ms=-1)


class EngineTests(unittest.TestCase):
    def setUp(self):
        self.engine = GestureEngine(GestureConfig(debounce_ms=50))

    def test_activation_and_immediate_release(self):
        self.assertFalse(self.engine.update([hand(ratio=.2)], 0)[0].drawing)
        active = self.engine.update([hand(ratio=.2)], 50)[0]
        self.assertTrue(active.drawing)
        self.assertTrue(active.changed)
        released = self.engine.update([hand(ratio=.6)], 51)[0]
        self.assertFalse(released.drawing)
        self.assertEqual(released.stable, Gesture.UNKNOWN)

    def test_noisy_transition(self):
        self.engine.update([hand(ratio=.2)], 0)
        self.engine.update([hand(ratio=.6)], 20)
        self.assertFalse(self.engine.update([hand(ratio=.2)], 55)[0].drawing)

    def test_independent_hands(self):
        self.engine.update([hand(1, .2), hand(2, .7)], 0)
        a, b = self.engine.update([hand(1, .2), hand(2, .7)], 50)
        self.assertTrue(a.drawing)
        self.assertEqual(b.stable, Gesture.OPEN_PALM)
        self.assertFalse(b.drawing)

    def test_lost_hand_disarms(self):
        self.engine.update([hand(ratio=.2)], 0)
        self.engine.update([hand(ratio=.2)], 50)
        self.assertEqual(self.engine.update([], 51), ())
        self.assertFalse(self.engine.update([hand(ratio=.2)], 52)[0].drawing)

    def test_long_gap_disarms(self):
        self.engine.update([hand(ratio=.2)], 0)
        self.engine.update([hand(ratio=.2)], 50)
        self.assertFalse(self.engine.update([hand(ratio=.2)], 300)[0].drawing)

    def test_reset_and_invalid_input(self):
        self.engine.update([hand()], 5)
        with self.assertRaises(ValueError):
            self.engine.update([hand()], 5)
        with self.assertRaises(ValueError):
            self.engine.update([hand(), hand()], 6)
        self.engine.reset()
        self.assertEqual(self.engine.update([hand()], 0)[0].stable, Gesture.UNKNOWN)

    def test_unknown_immediate_disarm(self):
        self.engine.update([hand(ratio=.2)], 0)
        self.engine.update([hand(ratio=.2)], 50)
        self.assertFalse(self.engine.update([hand(ratio=None)], 51)[0].drawing)


if __name__ == "__main__":
    unittest.main()
