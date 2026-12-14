# The female Kricketune: the male's script (kricketune.py, untouched) through the kit's variant(), with a shorter
# moustache: in her picture its curls end higher under the nose and the two together span some nine tenths of his.
# His moustache runs out to 0.125 and rolls into a curl about (0.185, 0.555) of radius 0.062; hers runs out to 0.11
# and rolls about (0.163, 0.578) at radius 0.052, the same thickness, so the whole stands in and up. Nothing else
# differs. Her skeleton is the male's.
#   blender --background --factory-startup --python sculpts/kricketunef.py -- <the export's Kricketune+f.glb> <out.glb>
# His moustache is left out by name and hers added in own(), kricketune.py's own build of it with those numbers.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, tube, args

GRAY = "#6A6A74"


def moustache():
    pts = [(0.015, -0.115, 0.64), (0.065, -0.13, 0.637), (0.11, -0.13, 0.62)]
    rad = [0.03, 0.04, 0.042]
    C = np.array([0.163, -0.125, 0.578])
    n = 22
    for i in range(1, n + 1):
        t = i / n
        a = math.radians(115 - 520 * t)
        r = 0.052 * (1 - 0.72 * t)
        pts.append((C[0] + r * math.cos(a), C[1] - 0.006 * t, C[2] + r * math.sin(a)))
        rad.append(0.04 - 0.024 * t)
    return tube(pts, rad, seg=20)


def shorter(k):
    k.add("moustache", moustache(), GRAY, "head", fuse=False, mirror=True)


variant("kricketune", None, *args(), skip=("moustache",), own=shorter)
