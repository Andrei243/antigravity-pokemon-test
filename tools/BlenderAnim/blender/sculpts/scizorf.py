# The female Scizor: the male's script (scizor.py, untouched) through the kit's variant(), with a bigger abdomen: his
# abdomen grown by a twelfth every way about its own middle, at the same tilt, and its dark chevron band laid by his
# rule grown the same (his band, painted by his numbers, is first painted out in red so that only hers shows).
# Nothing else differs.
#   blender --background --factory-startup --python sculpts/scizorf.py -- <the export's Scizor+f.glb> <out.glb>
# scizor.py builds as it is read, so its abdomen's numbers and band are written again here (scizor.py's).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, ell, inside, args

RED, DARK = "#D9323C", "#3C3C46"                                     # his colours
AB_C, AB_R, AB_TILT = np.array([0.0, 0.02, 0.375]), np.array([0.064, 0.066, 0.086]), 22    # his abdomen
GROW = 1.08                                                          # hers against his


def band(g):
    """scizor.py's chevron band across the abdomen's top, its numbers grown by g."""
    a_ = math.radians(AB_TILT)
    ax = np.array([0.0, -math.sin(a_), math.cos(a_)])
    def m(P):
        a = (P - AB_C) @ ax
        dip = 0.03 * g * np.clip(1 - np.abs(P[:, 0]) / (0.06 * g), 0, 1) * (P[:, 1] < AB_C[1])
        top = AB_R[2] * g * 0.82 - dip
        return inside(np.abs(a - (top - 0.026 * g)) - 0.024 * g, 0.003)
    return m


def abdomen(k):
    k.add("abdomen", ell(AB_C, tuple(AB_R * GROW), rot=(AB_TILT, 0, 0)), RED, "body")
    k.paint(band(1.0), RED, on=["abdomen"])
    k.paint(band(GROW), DARK, on=["abdomen"])


variant("scizor", None, *args(), skip=("abdomen",), own=abdomen)
