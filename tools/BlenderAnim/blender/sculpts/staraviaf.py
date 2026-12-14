# The female Staravia: the male's script (staravia.py, untouched) through the kit's variant(), with a smaller pale grey
# spot on her forehead: his spot (half sizes 0.06 by 0.045) is three quarters as wide and some six sevenths as tall on
# her (0.045 by 0.039), its lower edge kept at his, over the brow. Her picture's spot is the same grey. Nothing else
# differs. Her skeleton is the male's.
#   blender --background --factory-startup --python sculpts/staraviaf.py -- <the export's Staravia+f.glb> <out.glb>
# His spot is a decal, which variant() cannot leave out by name, so own() finds it in the kit's list of decals by its
# middle (staravia.py's: the head's centre H and the direction it is laid along) and lays hers in its place.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, unit, args

H = np.array([0, -0.1, 0.63])                 # staravia.py's head centre
N = unit(0, -0.62, 0.78)                      # staravia.py's spot direction
AT = H + N * 0.135                            # his spot's middle
HALF = (0.045, 0.039)                         # hers, for his (0.06, 0.045)


def spot(k):
    hit = [d for d in k.decals if np.abs(d["c"] - AT).max() < 1e-6 and not d["mx"]]
    assert len(hit) == 1, "his forehead spot was not where staravia.py lays it"
    d = hit[0]
    up = np.array([0, 0, 1.0]) - N * N[2]
    up /= np.linalg.norm(up)
    d["c"] = AT - up * (d["half"][1] - HALF[1])          # the lower edge where his is
    d["half"] = HALF


variant("staravia", None, *args(), own=spot)
