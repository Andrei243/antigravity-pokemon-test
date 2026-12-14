# The female Weavile: the male's script (weavile.py, untouched) through the kit's variant(), with her shorter ear
# feathers. The hint said a shorter crest, but her picture overrules it: the red fan behind her head is his, and what
# is shorter is the red feather out of each side of her head, reaching about seven tenths as far past the cheek as his
# and as much less deep. His ear feathers ("earfeather", each side) are drawn in toward their roots by SHARE; the fan,
# the crest and everything else are his.
#   blender --background --factory-startup --python sculpts/weavilef.py -- <the export's Weavile+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, args

OLD = np.array([0, -0.035, 0.735])          # his head's growth, as he writes it
H = OLD + np.array([0, 0, 0.012])
ROOT = H + (np.array([0.092, 0.0, 0.715]) - OLD) * 1.12      # his feather's first point, on the side of the head
SHARE = 0.72


def own(k):
    for p in k.parts:
        if p["name"] in ("earfeatherR", "earfeatherL"):
            root = ROOT * np.array([1.0 if p["name"].endswith("R") else -1.0, 1, 1])
            p["V"] = root + (p["V"] - root) * SHARE


variant("weavile", None, *args(), own=own)
