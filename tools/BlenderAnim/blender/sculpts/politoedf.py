# The female Politoed: the male's script (politoed.py, untouched) through the kit's variant(), with smaller blushes:
# the same pink on each cheek, on the same spot, 0.65 of his size each way (her picture's are about 14 by 24 pixels
# against his 22 by 35). The curl the hint names is the same in both pictures, so it stays his.
# His blush is a patch (a decal cannot be left out) that straddles the mouth's line, so it is covered by a patch of
# the face as it lies under it, green over the line and yellow under it, and hers is laid over that.
#   blender --background --factory-startup --python sculpts/politoedf.py -- <the export's Politoed+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, srgb, sibling, args

p = sibling("politoed")
SMALL = 0.65
HIS_HALF = (0.03, 0.022)                 # politoed()'s blush


def cheeks(k):
    cp, cn = p.pw.on_ell(p.HC, p.HR, p.CHEEK_DIR)
    G, Y = srgb(p.GREEN), srgb(p.YELLOW)
    half = (HIS_HALF[0] + 0.0015, HIS_HALF[1] + 0.0015)
    for m in (np.array([1.0, 1, 1]), np.array([-1.0, 1, 1])):
        c, n = cp * m, cn * m
        nrm = n / np.linalg.norm(n)
        right = np.cross((0, 0, 1.0), nrm); right /= np.linalg.norm(right)
        up = np.cross(nrm, right)
        def face(u, v, c=c, right=right, up=up):
            P = c[None] + np.outer(u * half[0], right) + np.outer(v * half[1], up)
            below = (P[:, 2] < p.mouth_line(P[:, 0])) & (P[:, 1] < -0.015)
            return np.where(below[:, None], Y[None], G[None])
        k.decal(c, n, half, face, eps=0.0045, rings=12, segs=44)
    k.decal(cp, cn, (HIS_HALF[0] * SMALL, HIS_HALF[1] * SMALL), p.BLUSH, eps=0.005, rings=10, segs=40, mirror=True)


variant("politoed", "politoed", *args(), own=cheeks)
