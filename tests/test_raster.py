import tempfile
import unittest
from pathlib import Path
from gesturecanvas.canvas import Canvas, Brush
from gesturecanvas.geometry import Point
from gesturecanvas.raster import CanvasRenderer

try:
    import cv2
    import numpy as np
except ImportError:
    cv2 = None


@unittest.skipIf(cv2 is None, "Raster tests require OpenCV and NumPy")
class RasterTests(unittest.TestCase):
    def test_black_is_opaque_and_eraser_is_transparent(self):
        c,r=Canvas(),CanvasRenderer()
        p=Point(.5,.5)
        c.begin(p,Brush(rgb=(0,0,0),size=64))
        c.end()
        layer=r.render(c,101,101)
        self.assertEqual(layer[50,50].tolist(),[0,0,0,255])
        self.assertIs(r.render(c,101,101),layer)
        frame=np.full((101,101,3),150,dtype=np.uint8)
        r.composite(frame,c)
        self.assertEqual(frame[50,50].tolist(),[0,0,0])
        self.assertEqual(frame[0,0].tolist(),[150,150,150])
        c.begin(p,Brush(size=64,erase=True))
        c.end()
        self.assertEqual(r.render(c,101,101)[50,50,3],0)
        c.undo()
        self.assertEqual(r.render(c,101,101)[50,50,3],255)

    def test_png_artwork_only_no_overwrite(self):
        c,r=Canvas(),CanvasRenderer()
        c.begin(Point(.5,.5),Brush(rgb=(255,0,0),size=64))
        c.end()
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"art.png"
            r.export_png(c,101,101,p)
            image=cv2.imread(str(p),cv2.IMREAD_UNCHANGED)
            self.assertEqual(image.shape,(101,101,4))
            self.assertEqual(image[50,50].tolist(),[0,0,255,255])
            self.assertEqual(image[0,0].tolist(),[0,0,0,0])
            with self.assertRaises(FileExistsError):
                r.export_png(c,101,101,p)

    def test_desktop_dashboard(self):
        from gesturecanvas.desktop import DesktopControls, render_dashboard, fit_viewport
        from gesturecanvas.canvas import DrawingController
        from gesturecanvas.diagnostics import FrameMetrics
        frame = np.full((480,640,3),100,dtype=np.uint8)
        controls = DesktopControls(DrawingController(Canvas()))
        board = render_dashboard(frame,controls,(),(),FrameMetrics())
        self.assertEqual(board.shape,(720,1120,3))
        x,y,w,h=fit_viewport(640,480)
        self.assertTrue(np.all(board[y:y+h,x:x+w] == 100))
        self.assertTrue(np.all(frame == 100))

    def test_incremental_matches_full_rebuild(self):
        c,r=Canvas(),CanvasRenderer()
        def compare(width=160,height=90):
            actual=r.render(c,width,height)
            expected=CanvasRenderer().render(c,width,height)
            np.testing.assert_array_equal(actual,expected)
        c.begin(Point(.1,.2),Brush(size=32))
        compare()
        for i in range(1,20):
            c.append(Point(.1+i*.03,.2+i*.02))
            compare()
        self.assertEqual(r.segments_rendered,19)
        self.assertEqual(r.rebuilds,1)
        c.end()
        c.begin(Point(.2,.3),Brush(size=64,erase=True))
        c.append(Point(.8,.6))
        compare()
        c.end()
        c.begin(Point(.4,.7),Brush(rgb=(0,0,0)))
        c.append(Point(.8,.8))
        c.end()
        compare()
        c.undo()
        compare()
        c.redo()
        compare()
        compare(320,180)
        c.clear()
        compare(320,180)
        self.assertFalse(r.layer.any())

    def test_multiple_strokes_between_frames_and_mask_refresh(self):
        c,r=Canvas(),CanvasRenderer()
        c.begin(Point(.5,.5),Brush(rgb=(0,0,0),size=64))
        r.render(c,100,100)
        c.append(Point(.6,.6))
        c.end()
        c.begin(Point(.3,.3),Brush(size=64))
        c.end()
        c.begin(Point(.5,.5),Brush(size=64,erase=True))
        frame=np.full((100,100,3),200,dtype=np.uint8)
        r.composite(frame,c)
        expected=np.full_like(frame,200)
        CanvasRenderer().composite(expected,c)
        np.testing.assert_array_equal(frame,expected)
        mask=r.mask
        r.composite(np.zeros_like(frame),c)
        self.assertIs(r.mask,mask)
        c.append(Point(.6,.6))
        r.composite(np.zeros_like(frame),c)
        self.assertIsNot(r.mask,mask)

    def test_renderer_switches_canvas(self):
        a,b=Canvas(),Canvas()
        a.begin(Point(.5,.5),Brush())
        b.begin(Point(.2,.2),Brush())
        r=CanvasRenderer()
        r.render(a,100,100)
        np.testing.assert_array_equal(r.render(b,100,100),CanvasRenderer().render(b,100,100))
