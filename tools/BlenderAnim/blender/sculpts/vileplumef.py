# The female Vileplume: the male's script (vileplume.py, untouched) through the kit's variant(), with bigger spots on
# her petals: in place of his eight small white spots a petal, four of a few sizes, the biggest a third of the
# petal across, out on its middle, a middling one to one side of it, two small ones nearer the flower's middle.
# His spots are decals, which variant() cannot leave out, so they are turned the petals' own colour, and hers are
# laid over them a hair further out.
#   blender --background --factory-startup --python sculpts/vileplumef.py -- <the export's Vileplume+f.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, sibling, args

v = sibling("vileplume")
# her spots on a petal: (across -1..1, along 0 inner .. 1 outer, half width), as vileplume.py writes his
SPOTS = ((-0.1, 0.6, 0.062), (0.58, 0.4, 0.032), (-0.6, 0.3, 0.02), (0.2, 0.12, 0.018))


def spots(k):
    PET_R, PET_OUT = v.PET_R, v.PET_OUT
    for t in v.ANGLES:
        M = v.petal_frame(t)
        for a, b, s in SPOTS:
            # placed on the petal as vileplume.py places his
            x = a * PET_R[0] * (1 - 0.3 * max(0.0, 1 - 2 * b)) * 0.9
            y = -PET_OUT + (0.5 - b) * 2 * PET_R[1] * 0.88
            q = np.array([x, y + PET_OUT, 0.0]) / PET_R
            z = PET_R[2] * math.sqrt(max(0.02, 1 - (q[:2] ** 2).sum()))
            p = np.array([x, y, z])
            nl = np.array([x / PET_R[0] ** 2, (y + PET_OUT) / PET_R[1] ** 2, z / PET_R[2] ** 2])
            nl = M @ (nl / np.linalg.norm(nl))
            k.decal(v.FC + M @ p, nl, (s, s * 0.85), v.SPOT, eps=0.005, rings=10, segs=40)


variant("vileplume", "vileplume", *args(), recolor={v.SPOT: v.PETAL}, own=spots)
