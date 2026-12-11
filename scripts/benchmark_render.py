"""Benchmark artwork rasterization only; no camera, model or network."""
import json
import platform
import statistics
import sys
from pathlib import Path
from time import perf_counter

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import cv2
import numpy as np
from gesturecanvas.canvas import Brush, Canvas
from gesturecanvas.geometry import Point
from gesturecanvas.raster import CanvasRenderer


def benchmark(width=1280,height=720,history=80,points=80,updates=100):
    canvas=Canvas()
    for i in range(history):
        canvas.begin(Point(0.1,(i+1)/(history+2)),Brush())
        for j in range(1,points):
            canvas.append(Point(.1+.8*j/points,(i+1)/(history+2)))
        canvas.end()
    incremental=CanvasRenderer()
    incremental.render(canvas,width,height)
    initial=incremental.segments_rendered
    fast, full=[],[]
    baseline_segments=0
    canvas.begin(Point(.1,.5),Brush(erase=True))
    for i in range(1,updates+1):
        canvas.append(Point(.1+.8*i/updates,.5))
        start=perf_counter()
        a=incremental.render(canvas,width,height)
        fast.append((perf_counter()-start)*1000)
        start=perf_counter()
        baseline=CanvasRenderer()
        b=baseline.render(canvas,width,height)
        full.append((perf_counter()-start)*1000)
        baseline_segments+=baseline.segments_rendered
        np.testing.assert_array_equal(a,b)
    assert incremental.segments_rendered-initial==updates
    assert incremental.rebuilds==1
    return {"resolution":[width,height],"history_strokes":history,"points_per_stroke":points,
            "updates":updates,"incremental_segments":incremental.segments_rendered-initial,
            "full_rebuild_segments":baseline_segments,"incremental_median_ms":round(statistics.median(fast),4),
            "full_rebuild_median_ms":round(statistics.median(full),4),
            "python":platform.python_version(),"opencv":cv2.__version__,"numpy":np.__version__}


if __name__=="__main__":
    print("PERF "+json.dumps(benchmark(),sort_keys=True))
