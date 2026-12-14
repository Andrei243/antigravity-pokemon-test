# The female Gabite: the male's script (gabite.py, untouched) through the kit's variant(), with her dorsal fin whole:
# in her picture the fin on her back has no notch in its trailing edge below the tip, the edge running straight from
# the tip to where his notch ends. His fin ("dorsal") is left out and hers made as his is, on his outline with the
# notch's inner point taken out, with his taper; everything else is his.
#   blender --background --factory-startup --python sculpts/gabitef.py -- <the export's Gabite+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, args, slab

BLUE = "#5585BA"                 # his fin's colour, as he writes it
# his outline (y back, z up) with (0.37, 0.93), the notch's inner point, left out
DF = [(0.04, 0.84), (0.2, 0.96), (0.42, 1.07), (0.4, 0.9), (0.3, 0.76), (0.17, 0.6), (0.08, 0.66)]


def own(k):
    V, F = slab(DF, (0, 0, 0), (0, 1, 0), (0, 0, 1), 0.05)
    V = np.array(V, float)
    V[:, 0] *= np.clip(1 - 0.75 * (V[:, 1] - 0.12) / 0.3, 0.3, 1)      # his taper
    k.add("dorsal", (V, F), BLUE, "body", fuse=False, surface="scales")


variant("gabite", None, *args(), skip=("dorsal",), own=own)
