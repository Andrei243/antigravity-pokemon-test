# The female Rhyperior: the male's script (rhyperior.py, untouched) through the kit's variant(), with her smaller
# upper horn: in her picture the pale horn over the drill stands about three quarters as long as his and a little
# narrower at its foot. His horn, as he adds it ("horn2"), is drawn in toward its foot on the crown: to 0.8 across
# its length, but only to 0.88 along it, since it is his highest point and drawn in further it lowers the model
# enough to push the board's "across" from his 0.88 over 0.90. The drill on the nose and everything else is his.
#   blender --background --factory-startup --python sculpts/rhyperiorf.py -- <the export's Rhyperior+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, args

FOOT = np.array([0.0, -0.15, 0.81])        # a little under his horn's first point, inside the crown
AXIS = np.array([0.0, 0.01, 0.12]); AXIS /= np.linalg.norm(AXIS)      # his horn's way up, foot to tip
ALONG, ACROSS = 0.88, 0.8


def own(k):
    for p in k.parts:
        if p["name"] == "horn2":
            d = p["V"] - FOOT
            a = d @ AXIS
            p["V"] = FOOT + np.outer(a * ALONG, AXIS) + (d - np.outer(a, AXIS)) * ACROSS


variant("rhyperior", None, *args(), own=own)
