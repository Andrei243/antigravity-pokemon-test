# The female Glaciarbor: the male's script (glaciarbor.py, untouched) through the kit's variant(), with longer fur at her
# chest: what hangs over his chest is his beard, and hers falls from the same chin LONG of its length, past the waist to
# between the knees, a little fuller as it goes down. Nothing else differs.
#   blender --background --factory-startup --python sculpts/glaciarborf.py -- <the export's Glaciarbor+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, args

LONG, FULL = 1.36, 1.16
TOP = 0.7                      # the chin: over it every lock is where his is


def beard(k):
    n = 0
    for p in k.parts:
        if p["name"].startswith("beard"):
            V = p["V"].copy(); d = np.maximum(TOP - V[:, 2], 0)
            V[:, 2] -= d * (LONG - 1); V[:, 0] *= 1 + (FULL - 1) * np.minimum(d / 0.2, 1); p["V"] = V; n += 1
    assert n == 21, f"the beard is {n} locks, not the 21 glaciarbor.py lays"


if __name__ == "__main__":
    variant("glaciarbor", "glaciarbor", *args(), own=beard)
