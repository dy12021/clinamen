from bird import *
from movement import camera
import sys

for arg in sys.argv[1:]:
    f = int(arg)
    cam, zoom = camera(f)
    S = begin(1200, bg="fff1c4")
    save(600 + 600j, 0, zoom)
    save(-cam)
    line(-3000, 9000, "258ca1", 3)
    bird(f)
    restore()
    restore()
    png(S, "study%03d.png" % f)
