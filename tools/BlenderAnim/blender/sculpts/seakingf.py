# The female Seaking: the male's script (seaking.py, untouched) through the kit's variant(), with a smaller horn: the
# same tan horn from the same darker ring on the forehead, leaning the same way, some seven tenths as long and a
# little thinner. Nothing else differs.
#   blender --background --factory-startup --python sculpts/seakingf.py -- <the export's Seaking+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, tube, args

HORN = "#E6D2A6"
LONG, THIN = 0.7, 0.92         # her horn's length and thickness, of his


def horn(k):
    # his horn (seaking.py), shortened toward its root
    P = np.array([(0, -0.12, 0.47), (0, -0.152, 0.53), (0, -0.188, 0.59), (0, -0.205, 0.615)])
    R = [0.033, 0.022, 0.009, 0.0015]
    k.add("horn", tube([tuple(P[0] + (p - P[0]) * LONG) for p in P], [r * THIN for r in R], seg=20), HORN, "head",
          fuse=False, surface="shell")


variant("seaking", None, *args(), skip=("horn",), own=horn)
