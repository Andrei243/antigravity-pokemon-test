# The female Venomsensei: the male's script (venomsensei.py, untouched) through the kit's variant(), with a smaller throat
# sac: his, SMALL of its size about the place it hangs from under the jaw. Nothing else differs.
#   blender --background --factory-startup --python sculpts/venomsenseif.py -- <the export's Venomsensei+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, args

SMALL = 0.65
HANGS = np.array([0, -0.165, 0.868])


def sac(k):
    p, = [p for p in k.parts if p["name"] == "sac"]
    p["V"] = HANGS + (p["V"] - HANGS) * SMALL


if __name__ == "__main__":
    variant("venomsensei", "venomsensei", *args(), own=sac)
