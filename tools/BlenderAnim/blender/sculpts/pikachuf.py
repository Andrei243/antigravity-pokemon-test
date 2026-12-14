# The female Pikachu: the male's script (pikachu.py, untouched) through the kit's variant(), the broad end of her
# tail's bolt notched like the top of a heart: two round lobes, each a little proud of his straight end, with a
# shallow V between them. The rest of the bolt is his outline to the point, in his plane; nothing else differs.
#   blender --background --factory-startup --python sculpts/pikachuf.py -- <the export's Pikachu+f.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, slab, unit, args

YELLOW = "#F8D23A"
# His bolt (pikachu.py): its plane, the zigzag it is drawn round and the half-width at each corner
TO = np.array([0.016, 0.104, 0.15])
TU = np.array([0, 0, 1.0])
TD = unit(0.6, 0.8, 0)
ZIG = [(0.04, 0.06), (0.005, 0.085), (0.1, 0.18), (0.05, 0.212), (0.2, 0.36)]
WID = [0.018, 0.026, 0.036, 0.044, 0.07]
LONGEST = 2.6


def outline():
    """His outline round the zigzag (corners mitred as pikachu.py mitres them), its broad end notched."""
    line = np.array(ZIG, float)
    n = len(line)
    seg = [(line[i + 1] - line[i]) / np.linalg.norm(line[i + 1] - line[i]) for i in range(n - 1)]
    left = lambda t: np.array([-t[1], t[0]])
    L, R = [], []
    for i in range(n - 1):
        w = WID[i]
        if i == 0:
            m = left(seg[0]); kk = 1.0
            p = line[0] - seg[0] * w * 0.3
        else:
            m = left(seg[i - 1]) + left(seg[i]); m /= np.linalg.norm(m)
            kk = min(1 / max(np.dot(m, left(seg[i])), 1e-3), LONGEST)
            p = line[i]
        L.append(p + m * w * kk); R.append(p - m * w * kk)
    # the broad end: his ran straight across from p + m w to p - m w; hers is two lobes and a notch
    t, w = seg[-1], WID[-1]
    m = left(t)
    p = line[-1] + t * w * 0.3
    half = w / 2                                   # each lobe spans half the end
    bulge = 0.75                                   # how far a lobe stands proud, of its half-span
    notch = p - t * 0.006                          # the V dips a little behind his straight end
    end = []
    for s in (1, -1):                              # the lobe on the m side, then the one on the -m side
        c = p + m * half * s
        a = np.linspace(0, math.pi, 13)
        pts = [c + half * (math.cos(x) * m * s) + half * bulge * math.sin(x) * t for x in a]
        pts = pts[1:-1] if s == 1 else pts[1:-1][::-1]   # always from the m corner round toward the -m one
        end += pts
        if s == 1:
            end.append(notch)
    return [tuple(q) for q in L + [p + m * w] + end + [p - m * w] + R[::-1]]


def bolt(k):
    k.add("tailbolt", slab(outline(), TO, TD, TU, 0.016), YELLOW, "tail", fuse=False)


variant("pikachu", None, *args(), skip=("tailbolt",), own=bolt)
