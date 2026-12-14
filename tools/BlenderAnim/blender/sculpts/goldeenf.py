# The female Goldeen: the male's script (goldeen.py, untouched) through the kit's variant(), with a smaller horn: the
# same ivory cone from the same root on the forehead, leaning the same way, some seven tenths as long and a little
# thinner. Nothing else differs.
#   blender --background --factory-startup --python sculpts/goldeenf.py -- <the export's Goldeen+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, tube, args

HORN = "#E8E0D2"
LONG, THIN = 0.7, 0.9          # her horn's length and thickness, of his


def horn(k):
    # his horn (goldeen.py), shortened toward its root
    P = np.array([(0, -0.072, 0.37), (0, -0.088, 0.43), (0, -0.104, 0.49), (0, -0.112, 0.52)])
    R = [0.026, 0.017, 0.007, 0.0015]
    k.add("horn", tube([tuple(P[0] + (p - P[0]) * LONG) for p in P], [r * THIN for r in R], seg=20), HORN, "head",
          fuse=False, surface="shell")


variant("goldeen", None, *args(), skip=("horn",), own=horn)
