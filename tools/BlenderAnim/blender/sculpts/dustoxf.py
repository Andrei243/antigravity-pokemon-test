# The female Dustox: the male's script (dustox.py, untouched) through the kit's variant(), with smaller feelers: each
# antenna about 0.85 as long from the same root and its stalk and beads a little thinner (0.92). Nothing else differs.
#   blender --background --factory-startup --python sculpts/dustoxf.py -- <the export's Dustox+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, ell, tube, args

YELLOW, BROWN = "#F4D93C", "#8C6A1C"                                   # as the male writes them
B0, E0 = np.array([0.045, -0.075, 0.42]), np.array([0.135, -0.09, 0.555])   # his antenna's root and tip
LONG, THIN = 0.85, 0.92


def antennae(k):
    b, e = B0, B0 + (E0 - B0) * LONG
    d = (e - b) / np.linalg.norm(e - b)
    L = np.linalg.norm(e - b)
    k.add("astem", tube([b - d * 0.02, e - d * 0.02], [0.014 * THIN, 0.008 * THIN]), BROWN, "ear{s}", fuse=False,
          mirror=True)
    for i in range(4):
        cen = b + d * L * (0.1 + 0.22 * i + (0.04 if i == 3 else 0))
        r = (0.031 - 0.0035 * i) * THIN
        length = L * 0.135 if i < 3 else L * 0.2

        def pointy(V, last=(i == 3)):
            V = V.copy()
            if last:
                s = 1 - 0.75 * np.clip(V[:, 2], 0, 1) ** 1.5
                V[:, 0] *= s; V[:, 1] *= s
            return V
        V, F = ell((0, 0, 0), (r, r, length), deform=pointy)
        z = np.array([0, 0, 1.0]); ax = np.cross(z, d); s_ = np.linalg.norm(ax); c_ = d @ z
        K = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]])
        Rm = np.eye(3) + K + K @ K * ((1 - c_) / (s_ * s_))
        k.add(f"aseg{i}", (V @ Rm.T + cen, F), YELLOW, "ear{s}", fuse=False, mirror=True)


variant("dustox", None, *args(), skip=("astem", "aseg*"), own=antennae)
