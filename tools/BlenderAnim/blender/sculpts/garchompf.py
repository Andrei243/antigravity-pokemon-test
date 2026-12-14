# The female Garchomp: the male's script (garchomp.py, untouched) through the kit's variant(), with her dorsal fin
# whole, from the hint, not a picture: the pictures face the front and the fin behind the shoulders doesn't show
# (only a spike under one arm differs by a few pixels, which is the render's, not hers). Her fin has no notch in its
# trailing edge below the tip, the edge running straight from the tip to where his notch ends. His fin ("dorsal") is
# left out and hers made as his is, on his outline with the notch's inner point taken out, with his taper.
#   blender --background --factory-startup --python sculpts/garchompf.py -- <the export's Garchomp+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, args, slab

NAVY = "#4F5594"                 # his fin's colour, as he writes it
# his outline (y back, z up) with (0.4, 0.94), the notch's inner point, left out
DF = [(0.04, 0.86), (0.2, 0.98), (0.48, 1.06), (0.44, 0.9), (0.32, 0.76), (0.18, 0.6), (0.08, 0.68)]


def own(k):
    V, F = slab(DF, (0, 0, 0), (0, 1, 0), (0, 0, 1), 0.05)
    V = np.array(V, float)
    V[:, 0] *= np.clip(1 - 0.75 * (V[:, 1] - 0.12) / 0.34, 0.3, 1)      # his taper
    k.add("dorsal", (V, F), NAVY, "body", fuse=False, surface="scales")


variant("garchomp", None, *args(), skip=("dorsal",), own=own)
