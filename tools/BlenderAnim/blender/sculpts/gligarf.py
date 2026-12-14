# The female Gligar: the male's script (gligar.py, untouched) through the kit's variant(), with a smaller stinger: the
# hooked point on the bulb at the tail's end is three quarters as long and as thick as his, on the same root and
# hooked the same way. The bulb it grows from, and everything else, is his.
#   blender --background --factory-startup --python sculpts/gligarf.py -- <the export's Gligar+f.glb> <out.glb>
# gligar.py builds as it is read, so the tail's line is written again here by its own numbers (CURVE and along are
# gligar.py's), to find where the stinger stands.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, tube, srgb, args

DARK = "#B565B8"                    # his stinger's colour, as he writes it
CURVE = np.array([(0, 0.06, 0.4), (0, 0.17, 0.35), (0.01, 0.27, 0.27), (0.04, 0.33, 0.16), (0.08, 0.31, 0.07),
                  (0.12, 0.24, 0.05)])
SIZE = 0.75                         # hers against his


def along(t):
    """gligar.py's: a point at t (0..1) of the tail's line, by Catmull-Rom through CURVE."""
    n = len(CURVE) - 1
    i = min(int(t * n), n - 1); f = t * n - i
    p0 = CURVE[max(i - 1, 0)]; p1 = CURVE[i]; p2 = CURVE[i + 1]; p3 = CURVE[min(i + 2, n)]
    return 0.5 * (2 * p1 + (-p0 + p2) * f + (2 * p0 - 5 * p1 + 4 * p2 - p3) * f * f + (-p0 + 3 * p1 - 3 * p2 + p3) * f ** 3)


def sting(k):
    ST = along(1.0) + np.array([0.015, -0.03, 0.01])      # the bulb's middle (his)
    root = ST + np.array([0.0, -0.03, 0.03])               # where his point leaves the bulb
    pts = [root, root + np.array([0.0, -0.03, 0.04]) * SIZE, root + np.array([-0.01, -0.03, 0.08]) * SIZE]
    k.add("sting", tube(pts, [0.025 * SIZE, 0.013 * SIZE, 0.003]), srgb(DARK), "tail", fuse=False)


variant("gligar", None, *args(), skip=("sting",), own=sting)
