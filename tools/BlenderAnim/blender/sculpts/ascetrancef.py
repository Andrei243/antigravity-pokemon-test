# The female Ascetrance: the male's script (ascetrance.py, untouched) through the kit's variant(), with larger balls at the
# sides of her head: ball, gold bands and scallops BIG of his, grown outward from where each meets the head.
# Nothing else differs.
#   blender --background --factory-startup --python sculpts/ascetrancef.py -- <the export's Ascetrance+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, sibling, args

sibling("ascetrance")
BIG = 1.38
ROOT = np.array([0.066, 0.003, 0.897])       # where his ball meets the side of the skull


def balls(k):
    n = 0
    for p in k.parts:
        if p["name"].startswith(("ball", "bandinner", "bandouter", "scallop")):
            o = ROOT * (1 if p["name"].endswith("R") else -1, 1, 1)
            p["V"] = o + (p["V"] - o) * BIG; n += 1
    assert n == 18, n


if __name__ == "__main__":
    variant("ascetrance", "ascetrance", *args(), own=balls)
