# The female Mamoswine: the male's script (mamoswine.py, untouched) through the kit's variant(), with her smaller
# tusks: her picture's tusks reach about four fifths as far out and up from their roots as his, as thick for their
# length. His tusks, as he adds them, are drawn in toward their root beside the snout; everything else is his.
#   blender --background --factory-startup --python sculpts/mamoswinef.py -- <the export's Mamoswine+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, args

ROOT = np.array([0.07, -0.385, 0.5])       # where his tusk leaves the face (his first point)
SHARE = 0.8


def own(k):
    for p in k.parts:
        if p["name"] in ("tuskR", "tuskL"):
            root = ROOT * np.array([1.0 if p["name"] == "tuskR" else -1.0, 1, 1])
            p["V"] = root + (p["V"] - root) * SHARE


variant("mamoswine", None, *args(), own=own)
