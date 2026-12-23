# The female Tanglewood: the male's script (tanglewood.py, untouched) through the kit's variant(), with bigger hands:
# his arms no longer end in red fingers but in a spray of roots with buds, and hers are BIG of his about the wrist, the
# buds BUD of his. The hand that hangs is raised by what it grew, so that it ends where his does. Nothing else differs.
#   blender --background --factory-startup --python sculpts/tanglewoodf.py -- <the export's Tanglewood+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, sibling, args

ta = sibling("tanglewood")
BIG, BUD = 1.35, 1.55


def hands(k):
    # the arms are laid after the body is built: hers are changed as their own build begins
    build = k.build
    def later(*a, **kw):
        if kw.get("name") == "arms":
            grown(k)
        return build(*a, **kw)
    k.build = later


def grown(k):
    for side, (P, _) in (("R", ta.ARMR), ("L", ta.ARML)):
        e = np.array(P[-1]); H = [p for p in k.parts if p["name"].startswith((f"spray{side}", f"bud{side}"))]
        assert len(H) == (4 if side == "R" else 7), "his hands are not laid as tanglewood.py lays them"
        low = min(p["V"][:, 2].min() for p in H)
        for p in H:
            V = p["V"]
            if p["name"].startswith("bud"):
                c = V[np.argmin(((V - e) ** 2).sum(1))]          # its stalk's end
                p["V"] = e + (c - e) * BIG + (V - c) * BUD
            else:
                p["V"] = e + (V - e) * BIG
        up = max(low - min(p["V"][:, 2].min() for p in H), 0) if side == "R" else 0
        for p in H:
            p["V"] = p["V"] + (0, 0, up)


if __name__ == "__main__":
    variant("tanglewood", "tanglewood", *args(), own=hands)
