# The female Nuzleaf: the male's script (nuzleaf.py, untouched) through the kit's variant(), with a smaller leaf on
# her head: the same plate from the same root along the same line, but 0.88 as long (0.229 for his 0.26) and 0.75
# as broad (0.047 for his 0.062), its darker rib shortened with it. The stem is his. Nothing else differs.
#   blender --background --factory-startup --python sculpts/nuzleaff.py -- <the export's Nuzleaf+f.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, unit, slab, args

GREEN, GREEN_D = "#4FB054", "#3A8E42"                 # as the male writes them
HEAD_C = np.array([0.0, -0.012, 0.492])
LONG, BROAD = 0.88, 0.75


def her_leaf(k):
    base = HEAD_C + np.array([0.025, 0.035, 0.135])
    d = unit(0.82, 0.38, 0.42)
    ez = np.cross(unit(0.1, -1, 0.35), d)
    L, W = 0.26 * LONG, 0.062 * BROAD
    out = []
    for t in np.linspace(0, 1, 24):
        out.append((t * L, W * math.sin(math.pi * t ** 0.8) * (1 - 0.15 * t)))
    for t in np.linspace(1, 0, 24)[1:-1]:
        out.append((t * L, -W * math.sin(math.pi * t ** 0.8) * (1 - 0.15 * t)))
    k.add("leaf", slab(out, base, d, ez, 0.018), GREEN, "head", fuse=False, surface="leaf")
    rib = [(0.01, 0.004 * BROAD), (0.24 * LONG, 0.0015), (0.24 * LONG, -0.0015), (0.01, -0.004 * BROAD)]
    k.add("leafrib", slab(rib, base, d, ez, 0.022), GREEN_D, "head", fuse=False, surface="leaf")


variant("nuzleaf", "nuzleaf", *args(), skip=("leaf", "leafrib"), own=her_leaf)
