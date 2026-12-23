# The female Siegephant: the male's script (siegephant.py, untouched) through the kit's variant(), with shorter tusks: the
# same ivory from the same roots and as thick there, SHORT of his length, the steel cuff at the same share of it.
# Nothing else differs.
#   blender --background --factory-startup --python sculpts/siegephantf.py -- <the export's Siegephant+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, tube, lathe, spline, unit, outward, sibling, args

si = sibling("siegephant")
SHORT = 0.55                                 # her tusks' length, of his


def tusks(k):
    # his tusk and cuff (siegephant.py's add_head), her length
    P = np.array([(0.07, -0.34, 0.325), (0.094, -0.372, 0.258), (0.124, -0.418, 0.21), (0.146, -0.468, 0.205), (0.152, -0.505, 0.232)])
    P = P[0] + (P - P[0]) * SHORT
    k.add("tusk", outward(tube(P, [0.029, 0.0275, 0.024, 0.0175, 0.0015], seg=14, per=6)), si.IVORY, "head", fuse=False, mirror=True, surface="shell")
    L = spline(P, n=41); c, t = L[23], unit(*(L[25] - L[21]))
    k.add("tuskcuff", lathe(c - t * 0.013, t, [(0, 0), (0.03, 0.0), (0.0325, 0.004), (0.031, 0.024), (0.027, 0.027), (0, 0.027)], seg=20), si.STEEL, "head", fuse=False, mirror=True, surface="metal")


if __name__ == "__main__":
    variant("siegephant", "siegephant", *args(), skip=("tusk", "tuskcuff"), own=tusks)
