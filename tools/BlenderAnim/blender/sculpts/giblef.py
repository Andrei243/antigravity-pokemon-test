# The female Gible: the male's script (gible.py, untouched) through the kit's variant(), with her back fin whole: in
# her picture the fin on top of the head has no notch in its trailing edge below the tip, the edge running straight
# from the tip down to where his notch ends. His fin ("fin") is left out and hers made as his is, on his outline with
# the notch's inner point taken out, as thick at the root and as thin at the tip; everything else is his.
#   blender --background --factory-startup --python sculpts/giblef.py -- <the export's Gible+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, args, slab

BLUE = "#5A8DAE"                 # his fin's colour, as he writes it
# his outline (y back, z up) with (0.235, 0.925), the notch's inner point, left out
FIN = [(-0.17, 0.66), (-0.08, 0.76), (0.04, 0.85), (0.16, 0.93), (0.27, 0.985), (0.255, 0.9),
       (0.2, 0.86), (0.17, 0.79), (0.15, 0.7), (0.05, 0.62)]


def own(k):
    V, F = slab(FIN, (0, 0, 0), (0, 1, 0), (0, 0, 1), 0.075)
    V = np.array(V, float)
    V[:, 0] *= np.clip(1 - 0.75 * (V[:, 2] - 0.72) / 0.26, 0.25, 1)      # his taper: thick at the root, thin at the tip
    k.add("fin", (V, F), BLUE, "head", fuse=False, surface="scales")


variant("gible", None, *args(), skip=("fin",), own=own)
