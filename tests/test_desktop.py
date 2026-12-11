import unittest

from gesturecanvas.canvas import Canvas, DrawingController, PALETTE
from gesturecanvas.desktop import BUTTONS, DesktopControls, fit_viewport, hit_test, keyboard_action


class DesktopTests(unittest.TestCase):
    def setUp(self):
        self.drawing = DrawingController(Canvas())
        self.ui = DesktopControls(self.drawing)

    def test_button_centers_and_unique_actions(self):
        self.assertEqual(len({b.action for b in BUTTONS}),len(BUTTONS))
        for b in BUTTONS:
            self.assertEqual(hit_test(b.x+b.width//2,b.y+b.height//2),b.action)
        self.assertIsNone(hit_test(100,100))

    def test_keyboard(self):
        self.assertEqual(keyboard_action(ord("3")),"color:2")
        self.assertEqual(keyboard_action(27),"quit")
        self.assertEqual(keyboard_action(ord("v")),"view")
        self.assertIsNone(keyboard_action(255))

    def test_draw_erase_and_palette(self):
        self.ui.apply("draw")
        self.assertTrue(self.drawing.enabled)
        self.ui.apply("erase")
        self.assertTrue(self.drawing.brush.erase)
        self.ui.apply("color:1")
        self.assertEqual(self.drawing.brush.rgb,PALETTE[1])
        self.assertFalse(self.drawing.brush.erase)

    def test_size_limits(self):
        for _ in range(100):
            self.ui.apply("larger")
        self.assertEqual(self.drawing.brush.size,64)
        for _ in range(100):
            self.ui.apply("smaller")
        self.assertEqual(self.drawing.brush.size,1)

    def test_view_and_overlay(self):
        self.ui.apply("view")
        self.assertTrue(self.ui.artwork_only)
        self.ui.apply("overlay")
        self.assertFalse(self.ui.show_landmarks)

    def test_clear_confirmation(self):
        from gesturecanvas.geometry import Point
        from gesturecanvas.canvas import Brush
        canvas = self.drawing.canvas
        canvas.begin(Point(.5,.5),Brush())
        canvas.end()
        self.ui.apply("draw")
        self.ui.apply("clear")
        self.assertFalse(self.drawing.enabled)
        self.assertEqual(len(canvas.done),1)
        self.ui.apply("overlay")
        self.assertFalse(self.ui.confirm_clear)
        self.ui.apply("clear")
        self.ui.apply("clear")
        self.assertEqual(len(canvas.done),0)

    def test_effect_actions(self):
        self.assertEqual(self.ui.apply("save"),"save")
        self.assertEqual(self.ui.apply("reset"),"reset")
        self.assertEqual(self.ui.apply("quit"),"quit")

    def test_fit(self):
        for w,h in [(1280,720),(480,640),(640,480),(1,1)]:
            x,y,fw,fh = fit_viewport(w,h)
            self.assertTrue(x>=20 and y>=82 and x+fw<=800 and y+fh<=650)
            self.assertLessEqual(abs(fw/fh-w/h),max(1,w/h)*.01)
        with self.assertRaises(ValueError):
            fit_viewport(0,1)

    def test_clear_key_repeat_does_not_confirm(self):
        from gesturecanvas.geometry import Point
        from gesturecanvas.canvas import Brush
        c = self.drawing.canvas
        c.begin(Point(.5,.5),Brush())
        c.end()
        self.ui.apply(keyboard_action(ord("c")))
        self.ui.apply(keyboard_action(ord("c")))
        self.assertEqual(len(c.done),1)
        self.ui.apply(keyboard_action(13))
        self.assertEqual(len(c.done),0)
