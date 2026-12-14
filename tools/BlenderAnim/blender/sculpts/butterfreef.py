# The female Butterfree: the male's script (butterfree.py, untouched) through the kit's variant(), with a black spot
# on each lower wing: the wing's inner part, from its root out to some three fifths of the way to its rim, filled in
# the black of its veins and rim, so that only a fringe of white cells is left round it. Nothing else differs.
# The spot is a black plate a little thicker than his white cells, laid in the lower wing's own plane over them.
#   blender --background --factory-startup --python sculpts/butterfreef.py -- <the export's Butterfree+f.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, slab, args

BLACK = "#24222C"                                             # his veins' and rim's black
# His lower wing (butterfree.py): its outline's radius by angle, its frame and its sweep
LOWER = np.array([(-96, 0.07), (-92, 0.09), (-84, 0.195), (-72, 0.227), (-52, 0.236), (-23, 0.196), (-4, 0.159),
                  (-1, 0.14)])
ORIGIN = np.array([0.034, 0.036, 0.31]) + np.array([0, 0.014, -0.004])
EX = (math.cos(math.radians(36)), math.sin(math.radians(36)), 0.0)
EZ = (0.0, 0.14, 1.0)
SHARE = 0.6                                                   # how far out the spot reaches, of the wing's radius


def spot(k):
    th = np.arange(-93, -3.5, 1.5)
    r = np.interp(th, LOWER[:, 0], LOWER[:, 1]) * SHARE
    for _ in range(4):                                         # a rounder edge than the wing's own
        r[1:-1] = (r[:-2] + 2 * r[1:-1] + r[2:]) / 4
    a = np.radians(th)
    rim = np.stack([r * np.cos(a), r * np.sin(a)], 1)
    outline = np.vstack([[[0.012, -0.004]], rim])
    k.add("lowerspot", slab(outline, ORIGIN, EX, EZ, 0.0135), BLACK, "wing{s}", fuse=False, mirror=True)


variant("butterfree", None, *args(), own=spot)
