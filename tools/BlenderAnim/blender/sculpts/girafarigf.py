# The female Girafarig: the male's script (girafarig.py, untouched) through the kit's variant(), with the brown of her
# hindquarters reaching further forward: the larger of his two yellow spots on the brown flank, the one nearest the line
# between yellow and brown, is brown on her (her picture has brown there). His smaller spot behind it stays. Nothing
# else differs.
#   blender --background --factory-startup --python sculpts/girafarigf.py -- <the export's Girafarig+f.glb> <out.glb>
# girafarig.py builds as it is read, so its spot is written again here, by its own numbers (convex and spot are
# girafarig.py's): the same mask, painted brown after his yellow.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, inside, args

BROWN = "#55321E"           # his brown, as he writes it
SIDE = 0.03                 # his spots lie on the flanks, past this far from the middle


def convex(pts):
    """girafarig.py's: a mask of a convex polygon in (y, z)."""
    pts = np.array(pts, float)
    c = pts.mean(0)
    edges = []
    for a, b in zip(pts, np.roll(pts, -1, axis=0)):
        e = b - a
        n = np.array([e[1], -e[0]]); n /= np.linalg.norm(n)
        if np.dot(c - a, n) > 0:
            n = -n
        edges.append((a, n))
    def d(P):
        q = P[:, 1:3]
        return np.max([(q - a) @ n for a, n in edges], axis=0)
    return d


def spot(cy, cz, s, turn, seed):
    """girafarig.py's: a five-cornered spot, its corners drawn by its own seed."""
    rs = np.random.RandomState(seed)
    pts = []
    for i, a in enumerate(np.linspace(0, 2 * math.pi, 5, endpoint=False)):
        r = s * (0.8 + 0.35 * rs.rand())
        pts.append((cy + r * math.cos(a + turn), cz + r * 1.15 * math.sin(a + turn)))
    return convex(pts)


def brown_flank(k):
    d = spot(0.1, 0.6, 0.036, 0.3, 6)           # his first yellow spot on the brown
    # 5 mm past his spot's edge every way, so the soft rim of his yellow is covered too (brown on brown elsewhere)
    k.paint(lambda P: inside(d(P) - 0.005, 0.0025) * inside(SIDE - 0.005 - np.abs(P[:, 0]), 0.004), BROWN,
            on=["barrel", "rump"])


variant("girafarig", None, *args(), own=brown_flank)
