# The female Mimicedar: the male's script (mimicedar.py, untouched) through the kit's variant(), with a smaller crown on
# her head: SMALL of his each way, of leaves as large as his and so fewer of them, sunk onto the trunk's head, and the
# branches that carry it drawn in under it. The crowns on her boughs are his. Nothing else differs.
#   blender --background --factory-startup --python sculpts/mimicedarf.py -- <the export's Mimicedar+f.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, sibling, args

mi = sibling("mimicedar")
SMALL = 0.62


def crown(k):
    n = len(k.parts)
    r = np.array((0.212, 0.178, 0.128)) * SMALL
    mi.crown(mi.Bird(k), "crown", (0.0, 0.012, 0.975), r, "head", 34, 3, size=0.066, open_=(0, -0.55, -1))
    new, k.parts[n:] = k.parts[n:], []
    for p in new:                                                          # in his crown's place, so that its leaves keep their colours
        next(q for q in k.parts if q["name"] == p["name"]).update(p)
    for p in k.parts:
        if p["name"].startswith("branch"):
            V = p["V"]
            V[:, :2] *= np.interp(V[:, 2], [0.87, 0.95, 1.02], [1.0, 0.68, 0.45])[:, None]
            V[:, 2] = np.where(V[:, 2] > 0.9, 0.9 + (V[:, 2] - 0.9) * 0.7, V[:, 2])


if __name__ == "__main__":
    variant("mimicedar", "mimicedar", *args(), own=crown)
