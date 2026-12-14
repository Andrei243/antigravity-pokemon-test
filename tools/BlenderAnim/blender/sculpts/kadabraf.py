# The female Kadabra: the male's script (kadabra.py, untouched) through the kit's variant(), with a shorter
# moustache: the same two flat gold whiskers from under the nose, along the same curve, ending some three fifths of
# the way down his, tapered to their points there. Nothing else differs.
#   blender --background --factory-startup --python sculpts/kadabraf.py -- <the export's Kadabra+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, blade, args

GOLD = "#D9A630"
# his moustache (kadabra.py): its line and its widths
LINE = [(0.012, -0.228, 0.866), (0.03, -0.226, 0.835), (0.058, -0.214, 0.77), (0.083, -0.2, 0.69),
        (0.102, -0.188, 0.61), (0.112, -0.18, 0.55)]
WIDE = [0.012, 0.017, 0.016, 0.012, 0.007, 0.0015]
SHARE = 0.6                    # how much of his length hers keeps


def cut(line, widths, share):
    """The first share of a line by length, its widths eased down to a point at the new end."""
    P = np.array(line, float)
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    end = s[-1] * share
    keep = [i for i in range(len(P)) if s[i] < end]
    pts = [P[i] for i in keep] + [np.array([np.interp(end, s, P[:, j]) for j in range(3)])]
    w = [widths[i] for i in keep]
    # taper what is kept to his tip's width, as his tapers over its last part
    n = len(w)
    w = [x * (1 - 0.55 * (i / max(n - 1, 1)) ** 2) for i, x in enumerate(w)] + [widths[-1]]
    return [tuple(p) for p in pts], w


def moustache(k):
    pts, w = cut(LINE, WIDE, SHARE)
    k.add("moustache", blade(pts, w, (0, 1, 0), 0.45), GOLD, "head", fuse=False, mirror=True)


variant("kadabra", None, *args(), skip=("moustache",), own=moustache)
