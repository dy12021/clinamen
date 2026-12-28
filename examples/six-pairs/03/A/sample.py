from bird import *
from movement import camera
from landscape import *
from grove import *
import time
import sys

for arg in sys.argv[1:]:
    st = time.time()
    f = int(arg)
    cam, zoom = camera(f)
    S = begin(1200, bg="2a8384")
    save(600 + 600j, 0, zoom)
    save(-cam)
    draw_sky(f, cam)
    river(f, cam)
    haze(f, cam)
    reeds(f, cam, False)
    falling(f, cam, False)
    perch(f, cam)
    bird(f)
    reeds(f, cam, True)
    canopy(f, cam)
    falling(f, cam, True)
    restore()
    restore()
    print(f, time.time() - st)
    png(S, "still%03d.png" % f)
