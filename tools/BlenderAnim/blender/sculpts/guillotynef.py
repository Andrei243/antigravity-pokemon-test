# The female Guillotyne: the male's script (guillotyne.py, untouched) through the kit's variant(), with a fuller abdomen:
# his seven rings in the same place and at the same slope, WIDE across and DEEP from back to belly, a little longer.
# Nothing else differs.
#   blender --background --factory-startup --python sculpts/guillotynef.py -- <the export's Guillotyne+f.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, unit, sibling, args

sibling("guillotyne")
WIDE, DEEP, LONG = 1.38, 1.25, 1.06
A, B = np.array([0.0, 0.052, 0.44]), np.array([0.03, 0.335, 0.275])        # its axis (add_abdomen)


def abdomen(k):
    d = unit(*(B - A)); x = unit(*np.cross(d, (0, 0, 1))); u = np.cross(x, d)
    p = next(p for p in k.parts if p["name"] == "abdomen")
    q = p["V"] - A
    p["V"] = A + np.outer(q @ d * LONG, d) + np.outer(q @ x * WIDE, x) + np.outer(q @ u * DEEP, u)


if __name__ == "__main__":
    variant("guillotyne", "guillotyne", *args(), own=abdomen)
