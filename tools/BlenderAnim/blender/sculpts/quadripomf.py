# The female Quadripom: the male's script (quadripom.py, untouched) through the kit's variant(), with a taller plume:
# every lock and strand of his tuft is there, from the same root on the crown, drawn up to TALL of its height and a
# little broader with it. Nothing else differs.
#   blender --background --factory-startup --python sculpts/quadripomf.py -- <the export's Quadripom+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, args

TALL, WIDE = 1.33, 1.08
ROOT = np.array([0.02, 0.012, 0.76])               # where the tuft leaves the crown; under it his place is kept


def plume(k):
    n = 0
    for p in k.parts:
        if p["name"].startswith(("sickle", "lock", "strand")):
            q = p["V"] - ROOT; up = q[:, 2] > 0
            p["V"] = ROOT + q * np.stack([np.where(up, WIDE, 1.0)] * 2 + [np.where(up, TALL, 1.0)], 1); n += 1
    assert n == 7, f"the tuft is {n} parts, not the 7 quadripom.py lays"


if __name__ == "__main__":
    variant("quadripom", "quadripom", *args(), own=plume)
