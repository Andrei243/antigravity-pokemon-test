# The female Lumineon: the male's script (lumineon.py, untouched) through the kit's variant(), with her longer side
# fins. In the two pictures the wings, the belly's two-lobed fins and the tail are the same; what differs is the thin
# pale fin hanging from each side of the body behind the pale ring: his is a short stub (his script leaves it out),
# hers reaches down and back past the belly, a flat paddle widening to a rounded end, about a third as wide as long.
# Hers are added, one a side, on the belly fins' bones; everything else is his.
#   blender --background --factory-startup --python sculpts/lumineonf.py -- <the export's Lumineon+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, args, tube

SKY = "#9ED8F2"                  # his pale, as he writes it


def own(k):
    # from low on the side of the body (his body: axis z 0.256, half widths 0.064, 0.108, 0.114) trailing down and
    # back, widening to a rounded end, a flat paddle: the tube pressed to under half its depth across the body (x)
    path = [(0.05, 0.03, 0.175), (0.056, 0.075, 0.148), (0.06, 0.118, 0.124), (0.062, 0.148, 0.11)]   # trailing back more than down: hung lower, they read as legs and set her height
    V, F = tube(path, [0.008, 0.013, 0.019, 0.016], seg=18, per=6)
    ys = np.array([q[1] for q in path])
    xs = np.array([q[0] for q in path])
    mid = np.interp(V[:, 1], ys, xs)
    V = V.copy()
    V[:, 0] = mid + (V[:, 0] - mid) * 0.45
    k.add("sidefin", (V, F), SKY, "fin2{s}", fuse=False, mirror=True, surface="scales")


variant("lumineon", None, *args(), own=own)
