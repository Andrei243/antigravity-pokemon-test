# The female Medicham: the male's script (medicham.py, untouched) through the kit's variant(), with a smaller pink
# bulb on her stalk: 0.8 as tall and 0.9 as broad (radii 0.05, 0.043, 0.062 for his 0.056, 0.048, 0.078), its foot on
# the stalk where his is, so it is the top that comes down. Nothing else differs.
#   blender --background --factory-startup --python sculpts/medichamf.py -- <the export's Medicham+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, ell, args

PINK = "#E8457E"                                     # as the male writes it


def drop(V):                                         # his bulb's narrowing toward the stalk
    V = V.copy()
    t = np.clip((V[:, 2] + 1) / 2, 0, 1)
    V[:, 0] *= 0.55 + 0.6 * t
    V[:, 1] *= 0.55 + 0.6 * t
    return V


def bulb(k):
    R = np.array([0.05, 0.043, 0.062])
    z = 1.005 - 0.078 + R[2]                          # his foot at 0.927 kept
    k.add("bulb", ell((0.02, 0.012, z), R, rot=(0, 10, 0), deform=drop), PINK, "head")


variant("medicham", None, *args(), skip=("bulb",), own=bulb)
