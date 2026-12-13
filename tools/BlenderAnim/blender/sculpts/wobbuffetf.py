# The female Wobbuffet: the male's script (wobbuffet.py, untouched) through the kit's variant(), with red lips as her
# picture has them: a red patch over two teeth of the mouth's zigzag top edge, right of the middle, rising a little
# over the edge onto the blue; and a thick red crescent along the inside of the mouth's lower left rim, from its side
# down to its bottom. The red is the picture's #FD002A taken down as his blue is (#00D7F7 there, #4DB2E2 in his
# script). Patches over his mouth's patch, in its own frame; nothing else differs.
#   blender --background --factory-startup --python sculpts/wobbuffetf.py -- <the export's Wobbuffet+f.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, polygon, sibling, args

w = sibling("wobbuffet")
RED = "#E42A40"

# In the mouth's own u, v (mouth()'s outline: the top's teeth at v 0.4, the notches at 0.62, its bottom the arc
# (cos a, 0.3 + 1.3 sin a)): over the two teeth right of the middle, from the notch at u 0 to the one at 0.64, and a
# little over the edge (to v 0.76)
UPPER = [(0.0, 0.62), (0.16, 0.42), (0.48, 0.42), (0.64, 0.62), (0.6, 0.76), (0.04, 0.76)]


def crescent(a0, a1, inner=0.8, n=6):
    """A stretch of the band inside the arc's rim, from angle a0 to a1."""
    a = np.linspace(a0, a1, n)
    out = [(math.cos(t) * 0.99, 0.3 + 1.3 * 0.99 * math.sin(t)) for t in a]
    ins = [(math.cos(t) * inner, 0.3 + 1.3 * inner * math.sin(t)) for t in a[::-1]]
    return out + ins


def lips(k):
    nrm = w.MOUTH_N / np.linalg.norm(w.MOUTH_N)
    right = np.cross((0, 0, 1.0), nrm); right /= np.linalg.norm(right)
    up = np.cross(nrm, right)
    h = w.MOUTH_HALF
    # the lower left rim, from its side (a = pi + 0.3) to its bottom (3 pi / 2), in three stretches that overlap
    edges = np.linspace(math.pi + 0.15, 1.5 * math.pi + 0.15, 5)
    shapes = [UPPER] + [crescent(edges[i] - 0.06, edges[i + 1] + 0.06) for i in range(4)]
    for shape in shapes:
        P = np.array(shape)
        mid = P.mean(axis=0)
        c = w.MOUTH_C + right * mid[0] * h[0] + up * mid[1] * h[1]
        k.decal(c, w.MOUTH_N, h, RED, eps=0.005, outline=polygon(P - mid), rings=10, segs=80)


variant("wobbuffet", "wobbuffet", *args(), own=lips)
