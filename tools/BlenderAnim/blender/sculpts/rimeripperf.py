# The female Rimeripper: the male's script (rimeripper.py, untouched) through the kit's variant(), with a shorter crest:
# his three feathers from the same place on the brow, SHORT of their length and a little narrower, the frost at their
# ends with them. Nothing else differs.
#   blender --background --factory-startup --python sculpts/rimeripperf.py -- <the export's Rimeripper+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, sibling, args

ri = sibling("rimeripper")
SHORT, NARROW = 0.62, 0.86


class Feathers:
    """Takes what add_crest lays."""
    def __init__(self):
        self.V = {}

    def add(self, name, shape, colour, bone, **kw):
        self.V[name] = shape[0]


def crest(k):
    # his plumes drawn again along shorter lines: as many points as his, so each keeps its tints
    f, plume = Feathers(), ri.plume
    def short(b, name, pts, wide, *a, **kw):
        P = np.array(pts, float); plume(b, name, P[0] + (P - P[0]) * SHORT, np.array(wide) * NARROW, *a, **kw)
    ri.plume = short; ri.add_crest(f); ri.plume = plume
    n = 0
    for p in k.parts:
        if p["name"] in f.V:
            assert p["V"].shape == f.V[p["name"]].shape, "his crest is not laid as rimeripper.py lays it"
            p["V"] = f.V[p["name"]]; n += 1
    assert n == 3, f"the crest is {n} feathers, not his 3"


if __name__ == "__main__":
    variant("rimeripper", "rimeripper", *args(), own=crest)
