# The female Roselia: the male's script (roselia.py, untouched) through the kit's variant(), with the green leaf of
# her front a little longer: the pale leaf wrapped round her foot starts 0.03 lower on every side (its edge at 0.145
# where his is at 0.175 in front, rising to +X as his does), so the green comes further down, and the yellow wedge down
# her chest is longer with it (half sizes 0.026 by 0.062 for his 0.026 by 0.055, its top where his is). The green is
# painted back over the band his pale paint took; his wedge is a decal, which variant() cannot leave out, so own()
# finds it in the kit's list of decals by its middle and lengthens it. (The green is laid up to 0.008 over his edge,
# so that no pale seam of his soft edge is left between the two.) Nothing else differs.
#   blender --background --factory-startup --python sculpts/roseliaf.py -- <the export's Roselia+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, inside, args

GREEN = "#5FB34A"                                    # as the male writes it
E = 0.0035                                           # his paint's edge
DROP = 0.03


def edge(P, base):                                   # his pale leaf's edge, rising to the +X side
    return base + 0.9 * np.clip(P[:, 0], 0, 0.1) - 0.25 * np.clip(-P[:, 0], 0, 0.1)


def front(k):
    k.paint(lambda P: inside(edge(P, 0.175 - DROP) - P[:, 2], E) * inside(P[:, 2] - edge(P, 0.175 + 0.008), E), GREEN,
            on=["body"])
    hit = 0
    for d in k.decals:
        if np.abs(d["c"] - np.array([0, -0.075, 0.29])).max() < 1e-6:
            d["half"] = (0.026, 0.062)
            d["c"] = d["c"] - np.array([0, 0, 0.062 - 0.055])
            hit += 1
    assert hit == 1, "his wedge was not where roselia.py lays it"


variant("roselia", None, *args(), own=front)
