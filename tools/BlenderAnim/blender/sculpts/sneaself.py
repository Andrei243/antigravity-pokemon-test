# The female Sneasel: the male's script (sneasel.py, untouched) through the kit's variant(), with a shorter feather off
# her ear: his feather's line from the same root, drawn up and out to a little over half his length (0.55), as broad
# as his where it is broadest, so it is a short wide plume. Nothing else differs.
#   blender --background --factory-startup --python sculpts/sneaself.py -- <the export's Sneasel+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, blade, args

PINK = "#EC5A74"                                       # his feather's colour
FEATHER = np.array([(0.085, 0.008, 0.74), (0.125, 0.015, 0.775), (0.175, 0.022, 0.81), (0.22, 0.028, 0.84),
                    (0.26, 0.034, 0.865)])            # his feather's line, root to tip
SHORT = 0.55                                           # hers against his


def feather(k):
    pts = FEATHER[0] + (FEATHER - FEATHER[0]) * SHORT
    k.add("feather", blade(pts, [0.024, 0.042, 0.044, 0.031, 0.004], (0, 1, 0.1), 0.25), PINK, "earR", fuse=False,
          surface="fur")


variant("sneasel", None, *args(), skip=("feather",), own=feather)
