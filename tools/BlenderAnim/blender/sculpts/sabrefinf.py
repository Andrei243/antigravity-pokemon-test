# The female Sabrefin: the male's script (sabrefin.py, untouched) through the kit's variant(), with a shorter lance: the
# same ivory from the same root, as thick there and leaning the same way, SHORT of his length, its one groove wound
# at his pitch and so in fewer turns. Without his lance the body stands larger in the game's cell and its tail's streamers
# came to the edge, so the tail fin is drawn in sideways by a quarter, as tall as his. Nothing else differs.
#   blender --background --factory-startup --python sculpts/sabrefinf.py -- <the export's Sabrefin+f.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, tube, outward, axes, unit, sibling, args

sa = sibling("sabrefin")
SHORT = 0.65                   # her lance's length, of his
TAIL = (0.74, 0.9, 1.0)          # her tail fin, of his: across, back, up


def lance(k):
    # his lance and groove (sabrefin.py's add_head), her length
    b = sa.skin(0.085, 0)[0] - sa.UP[8] * 0.016; d = unit(-0.1, -0.68, 0.72); L = 0.47 * SHORT
    R = [0.036, 0.0215, 0.0025]
    k.add("lance", outward(tube([b, b + d * L * 0.5, b + d * L], R, seg=22, per=8)), sa.HORN, "head", fuse=False, surface="shell")
    a, c = axes(d); h = []
    for t in np.linspace(0.12, 0.88, 60):
        q = 2 * math.pi * 6.2 * SHORT * t ** 0.86; r = np.interp(t, [0, 0.5, 1], R)
        h.append((b + d * L * t + (a * math.cos(q) + c * math.sin(q)) * r * 0.985, max(r * 0.15, 0.0016)))
    k.add("groove", outward(tube([p for p, _ in h], [r for _, r in h], seg=6, per=2)), sa.HORN2, "head", fuse=False, surface="shell")
    e = np.array(sa.SPINE[8])
    for p in k.parts:
        if p["name"].startswith(("tailup", "taillow")):
            p["V"] = e + (p["V"] - e) * TAIL


if __name__ == "__main__":
    variant("sabrefin", "sabrefin", *args(), skip=("lance", "groove"), own=lance)
