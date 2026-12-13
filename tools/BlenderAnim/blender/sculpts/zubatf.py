# The female Zubat: the male's script (zubat.py, untouched) through the kit's variant(), with smaller fangs: the same
# four white fangs at the same places on the mouth's rim, each a little shorter and thinner. Nothing else differs.
#   blender --background --factory-startup --python sculpts/zubatf.py -- <the export's Zubat+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, tube, args

WHITE = "#F6F4F2"
LONG, THIN = 0.75, 0.8         # her fangs' length and thickness, of his


def smaller(pts, radii):
    """His fang, shortened toward its root (the rim) and thinned."""
    P = np.array(pts, float)
    return [tuple(P[0] + (p - P[0]) * LONG) for p in P], [r * THIN for r in radii]


def fangs(k):
    # his fangs (zubat.py), smaller
    k.add("fang", tube(*smaller([(0.034, -0.072, 0.718), (0.036, -0.085, 0.695), (0.037, -0.092, 0.672)],
                                [0.011, 0.008, 0.0015])), WHITE, "head", fuse=False, mirror=True, surface="shell")
    k.add("lowfang", tube(*smaller([(0.032, -0.08, 0.594), (0.033, -0.089, 0.607), (0.034, -0.093, 0.622)],
                                   [0.009, 0.006, 0.0012])), WHITE, "body", fuse=False, mirror=True, surface="shell")


variant("zubat", None, *args(), skip=("fang", "lowfang"), own=fangs)
