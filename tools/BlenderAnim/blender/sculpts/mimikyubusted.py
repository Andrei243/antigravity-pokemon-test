# Mimikyu-Busted, its disguise's neck broken, grown from mimikyu.py on the form's own export (sculptkit.py):
#   blender --background --factory-startup --python sculpts/mimikyubusted.py -- <the export's Mimikyu-Busted.glb> <out.glb>
#
# From the references (the drawing and the 3D picture): the same rag as Mimikyu's, the bell of cloth, its ragged hem,
# its claws and its own two dark dashes of eyes kept exactly; what the bust changes is the disguise's head, which has
# snapped over and hangs on its side beside the body, held only by a fold of cloth from the bell's top. Its top (and
# the upright ear) points out to the side, the drooping ear hangs down to the ground, and the drawn face (ring eyes,
# zigzag mouth, orange cheeks) lies turned some 90 degrees with it. The pictures put the stick of a tail on the other
# side from the head; the head goes to +X, where the game's front camera sees its face, and the stick to -X, where the
# back camera sees it. The base's functions are used as they are, through sibling, with the head's place and roll set.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
import mathutils
from sculptkit import Kit, tube, slab, args, sibling

m = sibling("mimikyu")

ROLL = 92.0                                 # the head lies on its side, its top toward +X
m.H = np.array([0.112, -0.014, 0.222])
m.ROLL = ROLL
m.M = np.array(mathutils.Euler([0, math.radians(ROLL), 0]).to_matrix())


def fold(k):
    """The cloth from the bell's top over into the hanging head: one bent tube, fused."""
    k.add("fold", tube([(0.0, 0.004, 0.18), (0.02, 0.0, 0.222), (0.055, -0.006, 0.236), (0.085, -0.01, 0.222)],
                       [0.046, 0.044, 0.045, 0.05]), m.CLOTH, "head")


def tail(k):
    """The base's zigzag stick, its outline the same, turned to the -X side (behind the body, away from the head)."""
    line = np.array([(0.03, 0.045), (0.088, 0.07), (0.122, 0.132), (0.094, 0.146), (0.16, 0.214)])
    w = [0.011, 0.013, 0.014, 0.015, 0.019]
    seg = [(line[i + 1] - line[i]) / np.linalg.norm(line[i + 1] - line[i]) for i in range(len(line) - 1)]
    left = lambda t: np.array([-t[1], t[0]])
    L, Rr = [], []
    for i, p in enumerate(line):
        if i == 0 or i == len(line) - 1:
            mm, kk = left(seg[0] if i == 0 else seg[-1]), 1.0
        else:
            mm = left(seg[i - 1]) + left(seg[i]); mm /= np.linalg.norm(mm)
            kk = min(1 / max(np.dot(mm, left(seg[i])), 1e-3), 2.2)
        L.append(p + mm * w[i] * kk); Rr.append(p - mm * w[i] * kk)
    outline = [tuple(p) for p in L + Rr[::-1]]
    k.add("stick", slab(outline, (0, 0.1, 0), (-1, 0, 0), (0, 0, 1), 0.026), m.STICK, "tail", fuse=False)


def mimikyubusted(src, out_path):
    k = Kit(src, coat="fur")
    m.body(k)
    fold(k)
    m.head(k)
    tail(k)
    m.face(k)
    k.build(voxel=m.VOXEL, band=0.005, wband=0.04)
    m.eyes(k)
    k.export(out_path)


if __name__ == "__main__":
    mimikyubusted(*args())
