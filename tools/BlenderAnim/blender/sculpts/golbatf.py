# The female Golbat: the male's script (golbat.py, untouched) through the kit's variant(), with smaller fangs: the same
# four white fangs at the same places on the mouth's rim, each a little shorter and thinner. Nothing else differs.
#   blender --background --factory-startup --python sculpts/golbatf.py -- <the export's Golbat+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, tube, args

WHITE = "#F6F4F2"
LONG, THIN = 0.65, 0.8         # her fangs' length and thickness, of his


def smaller(pts, radii):
    """His fang, shortened toward its root (the rim) and thinned."""
    P = np.array(pts, float)
    return [tuple(P[0] + (p - P[0]) * LONG) for p in P], [r * THIN for r in radii]


def fangs(k):
    # his fangs (golbat.py), smaller
    k.add("fang", tube(*smaller([(0.052, -0.108, 0.665), (0.055, -0.125, 0.638), (0.056, -0.132, 0.612)],
                                [0.014, 0.01, 0.0018])), WHITE, "head", fuse=False, mirror=True, surface="shell")
    k.add("lowfang", tube(*smaller([(0.045, -0.13, 0.41), (0.047, -0.14, 0.428), (0.048, -0.145, 0.447)],
                                   [0.012, 0.008, 0.0015])), WHITE, "body", fuse=False, mirror=True, surface="shell")


variant("golbat", None, *args(), skip=("fang", "lowfang"), own=fangs)
