# Hategant's Tale Form (plan 46 · CP12a, the giant of Hațeg's tale): Hategant's own sculpt (hategant.py, which is
# minisaur.py's sauropod at its great size, untouched, run through variant()) turned to standing stone:
#   blender --background --factory-startup --python sculpts/hateganttale.py -- <the export's Hategant-Tale.glb> <out.glb>
#
# The brief (CP12a): a hide of lichened stone, a menhir and standing stones, a dolmen on its back. So: the green hide
# turned grey stone, the hill of moss on its back a crust of yellow-green lichen, its ferns dry, a dolmen (two
# uprights and a capstone) on the hill's top, a tall menhir before it and a ring of low standing stones round it.
# The face and eyes are the base's to the digit (its KIT: eyes.* lines). The form's export has the species'
# skeleton unchanged.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, args, sibling, hull

t = sibling("taleform")

RECOLOR = {
    "#8FA65E": "#9B978D",      # the hide, stone
    "#5C8A32": "#8E9A4E",      # the hill, lichen
    "#7EA846": "#A8AE5A",
    "#6CAE3A": "#9A8F5A",      # the ferns, dry
    "#4E8A2A": "#7C734A",
}
MEGALITH, MEGALITH2 = "#7E7A72", "#6A665F"


def block(c, w, d, h, rs, lean=0.0):
    x, y, z = c
    P = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            for sz, f in ((0, 1.0), (1, 0.8)):
                P.append((x + sx * w * f * (0.85 + 0.3 * rs.rand()) + lean * sz * h, y + sy * d * f * (0.85 + 0.3 * rs.rand()),
                          z + sz * h * (0.92 + 0.12 * rs.rand())))
    return hull(P)


def own(k):
    rs = np.random.RandomState(8)
    top = t.top_at(k, 0.0, 0.03, "hill") - 0.03
    near, far = [], []
    near.append(block((-0.07, 0.04, top), 0.022, 0.03, 0.1, rs))          # the dolmen's uprights
    near.append(block((0.07, 0.04, top), 0.022, 0.03, 0.1, rs))
    near.append(block((0.0, 0.04, top + 0.095), 0.11, 0.065, 0.028, rs))  # its capstone
    far.append(block((0.0, -0.17, t.top_at(k, 0.0, -0.17, "hill") - 0.03), 0.024, 0.02, 0.14, rs))   # the menhir
    for x, y in ((-0.17, -0.08), (0.17, -0.07), (-0.18, 0.15), (0.18, 0.16), (0.0, 0.25)):
        z = t.top_at(k, x, y, "hill", "drape")
        far.append(block((x, y, z - 0.02), 0.016, 0.014, 0.05, rs))
    k.add("taledolmen", t.joined(near), MEGALITH, "body", fuse=False, surface="shell")
    k.add("talestones", t.joined(far), MEGALITH2, "body", fuse=False, surface="shell")


if __name__ == "__main__":
    src, out = args()
    variant("minisaur", "sauropod", src, out, recolor=RECOLOR, own=own, big=True)
