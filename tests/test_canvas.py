import unittest
from types import SimpleNamespace as NS
from gesturecanvas.canvas import Brush, Canvas, DrawingController
from gesturecanvas.geometry import Point


def g(i=1,x=.3,y=.4,drawing=True):
    return NS(track_id=i,cursor=Point(x,y),drawing=drawing)


class CanvasTests(unittest.TestCase):
    def setUp(self):
        self.c = Canvas()
        self.d = DrawingController(self.c)
        self.d.set_enabled(True)
        self.d.update([])

    def test_continuous_stroke(self):
        self.d.update([g()])
        self.d.update([g(x=.5)])
        self.d.update([])
        self.assertEqual(len(self.c.done),1)
        self.assertEqual(len(self.c.done[0].points),2)

    def test_undo_redo(self):
        self.d.update([g()])
        self.d.update([])
        self.c.undo()
        self.assertEqual(self.c.strokes(),())
        self.c.redo()
        self.assertEqual(len(self.c.strokes()),1)

    def test_new_stroke_discards_redo(self):
        self.d.update([g()])
        self.d.update([])
        self.c.undo()
        self.d.update([g()])
        self.d.update([])
        self.assertEqual(self.c.redo_stack,[])

    def test_release_after_hand_loss(self):
        self.d.update([g(1),g(2)])
        self.d.update([g(2)])
        self.d.update([g(2)])
        self.assertEqual(len(self.c.done),1)
        self.assertFalse(self.c.active)
        self.d.update([])
        self.d.update([g(2)])
        self.assertTrue(self.c.active)

    def test_enable_requires_release(self):
        self.d.set_enabled(False)
        self.d.set_enabled(True)
        self.d.update([g()])
        self.assertFalse(self.c.active)
        self.d.update([])
        self.d.update([g()])
        self.assertTrue(self.c.active)

    def test_outside_interrupts(self):
        self.d.update([g()])
        self.d.update([g(x=1.2)])
        self.assertFalse(self.c.active)
        self.d.update([g()])
        self.assertFalse(self.c.active)

    def test_brush_change_interrupts(self):
        self.d.update([g()])
        self.d.set_brush(Brush(erase=True))
        self.d.update([g()])
        self.assertFalse(self.c.active)
        self.d.update([])
        self.d.update([g()])
        self.d.update([])
        self.assertTrue(self.c.done[-1].brush.erase)

    def test_clear_removes_history(self):
        self.d.update([g()])
        self.d.interrupt()
        self.c.clear()
        self.c.undo()
        self.assertEqual(self.c.strokes(),())

    def test_limits(self):
        c=Canvas(max_strokes=1,max_points=1)
        p=Point(.2,.2)
        self.assertTrue(c.begin(p,Brush()))
        self.assertFalse(c.append(Point(.3,.3)))
        c.end()
        self.assertFalse(c.begin(p,Brush()))

    def test_invalid_brush(self):
        with self.assertRaises(ValueError):
            Brush(size=0)
        with self.assertRaises(ValueError):
            Brush(rgb=(256,0,0))

    def test_pending_pinch_cannot_arm_on_enable(self):
        self.d.set_enabled(True)
        pending = g(drawing=False)
        pending.raw = "Pinch"
        self.d.update([pending])
        self.d.update([g()])
        self.assertFalse(self.c.active)
        self.d.update([])
        self.d.update([g()])
        self.assertTrue(self.c.active)

    def test_pending_second_hand_cannot_take_over(self):
        self.d.update([g()])
        pending = g(2,drawing=False)
        pending.raw = "Pinch"
        self.d.update([pending])
        self.d.update([g(2)])
        self.assertFalse(self.c.active)
