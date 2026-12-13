# The female Eevee: the male's script (eevee.py, untouched) through the kit's variant(), with the cream of her tail's
# tip meeting the brown in round scallops like a heart's top (one round lobe down each side of the tail, the two
# meeting in a point above and below it) where his meets it in sharp teeth. The cream is also the ruff's, and the tip
# is a paint, so his tip is painted brown again and hers laid over it: from 0.68 of the tail's length at the points
# to 0.48 at the lobes' lowest, where his teeth reach from 0.54 to 0.66.
#   blender --background --factory-startup --python sculpts/eeveef.py -- <the export's Eevee+f.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, inside, args

# His numbers (eevee.py builds as it is read): the colours and the tail's line
BROWN, CREAM = "#C8894C", "#F3E3B6"
TAIL = [(0.0, 0.13, 0.205), (0.03, 0.175, 0.245), (0.075, 0.205, 0.305), (0.105, 0.215, 0.37), (0.125, 0.21, 0.43)]


def along(P, pts, n=200):
    """eevee.py's: the nearest place on a polyline, its share of the length and the offset."""
    pts = np.array(pts, float)
    seg = np.linalg.norm(np.diff(pts, axis=0), axis=1)
    cum = np.concatenate([[0], np.cumsum(seg)]); L = cum[-1]
    s = np.linspace(0, L, n)
    line = np.stack([np.interp(s, cum, pts[:, i]) for i in range(3)], axis=1)
    Q = P.copy(); Q[:, 0] = np.abs(Q[:, 0])
    j = np.concatenate([((Q[a:a + 4000, None, :] - line[None]) ** 2).sum(2).argmin(1) for a in range(0, len(Q), 4000)])
    return s[j] / L, Q - line[j]


def tip(k):
    def near(P):
        t, off = along(P, TAIL)
        return t, off, (np.linalg.norm(off, axis=1) < 0.1) * (P[:, 1] > 0.15)
    def his(P):                       # everything his teeth could reach, brown again
        t, off, m = near(P)
        return inside(0.52 - t, 0.004) * m
    def hers(P):                      # two round lobes, one on each side, bulging toward the root
        t, off, m = near(P)
        s = np.mod(np.arctan2(off[:, 2], off[:, 0] + 1e-9) / math.pi + 0.5, 1.0)
        edge = 0.68 - 0.2 * np.sqrt(np.clip(1 - (2 * s - 1) ** 2, 0, 1))
        return inside(edge - t, 0.004) * m
    k.paint(his, BROWN, on=["tail"])
    k.paint(hers, CREAM, on=["tail"])


variant("eevee", None, *args(), own=tip)
