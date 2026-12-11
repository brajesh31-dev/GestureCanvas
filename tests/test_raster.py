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
