import unittest
from gesturecanvas.geometry import Point, extension_states, joint_angle, pinch_ratio


class GeometryTests(unittest.TestCase):
    def test_angles(self):
        self.assertAlmostEqual(joint_angle(Point(0, 0), Point(1, 0), Point(2, 0)), 180)
        self.assertAlmostEqual(joint_angle(Point(0, 0), Point(1, 0), Point(1, 1)), 90)
        self.assertIsNone(joint_angle(Point(0, 0), Point(0, 0), Point(1, 0)))

    def test_aspect_correction(self):
        self.assertAlmostEqual(joint_angle(Point(1, 1), Point(0, 0), Point(1, -1), aspect=1), 90)
        self.assertLess(joint_angle(Point(1, 1), Point(0, 0), Point(1, -1), aspect=2), 90)

    def test_invalid_input(self):
        with self.assertRaises(ValueError):
            Point(float("nan"), 0)
        with self.assertRaises(ValueError):
            extension_states([])
        with self.assertRaises(ValueError):
            joint_angle(Point(0, 0), Point(1, 0), Point(2, 0), 0)

    def test_extension(self):
        points = [Point(0, 0)] + [Point(i // 4 + 1, i % 4) for i in range(20)]
        self.assertTrue(all(extension_states(points).values()))
        points[8] = Point(points[7].x + 1, points[7].y)
        self.assertFalse(extension_states(points)["index"])

    def test_unknown_landmarks(self):
        points = [Point(0, 0)] * 21
        self.assertTrue(all(v is None for v in extension_states(points).values()))
        self.assertIsNone(pinch_ratio(points))

    def test_pinch(self):
        points = [Point(0, 0)] * 21
        points[9] = Point(0, 2)
        points[4] = Point(0, 1)
        points[8] = Point(1, 1)
        self.assertAlmostEqual(pinch_ratio(points), .5)


if __name__ == "__main__":
    unittest.main()
