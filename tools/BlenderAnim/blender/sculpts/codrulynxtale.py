# Codrulynx's Tale Form (plan 46 · CP12b, the lord of the deep forest's tale): Codrulynx's own sculpt (codrulynx.py,
# untouched, run through variant()) as the forest's old lord:
#   blender --background --factory-startup --python sculpts/codrulynxtale.py -- <the export's Codrulynx-Tale.glb> <out.glb>
#
# The brief (CP12b): a bark-brown coat, a mantle of moss, boughs like antlers, foxfire caps. So: the green coat and its
# bars turned the browns of old bark, the fir mane a living moss green, two bare boughs rising from the brow like
# antlers, branched twice, and small foxfire caps glowing where the boughs fork and along the mantle. The face and eyes
# are the base's to the digit (its KIT: eyes.* lines). Codrulynx's script builds as it is read (L.lynx under its own
# __main__), so variant() runs it whole (function None). The form's export has the species' skeleton unchanged.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, args, sibling, tube, ell, lathe, unit

t = sibling("taleform")

RECOLOR = {
    "#426446": "#6E5236",      # the coat, old bark
    "#24382A": "#40301F",      # its bars
    "#18221C": "#2A1D12",      # the darkest bars and the brow
    "#22422C": "#4C7A2E",      # the mane, moss
    "#2E5836": "#62903A",
    "#8F9680": "#A69C82",      # the muzzle and underside, pale bark
}
BOUGH, BOUGH2 = "#4A3420", "#5C4128"
FOXFIRE = "#9CFFC0"


def cap(c, n, r):
    """A small mushroom cap facing n: a flattened dome."""
    return lathe(np.array(c, float), unit(*n), [(0, 0), (r, 0), (r * 0.9, r * 0.35), (r * 0.55, r * 0.62), (0, r * 0.7)],
                 seg=18)


def own(k):
    H = np.array((0, -0.415, 0.8))
    caps = []
    for s in (1, -1):
        # the beam rises from the brow between the ears, up and forward of them, and spreads only over their fir tops
        root = H + (0.036 * s, -0.045, 0.125)
        knee = root + (0.022 * s, -0.05, 0.15)
        top = knee + (0.075 * s, -0.005, 0.19)
        k.add(f"tbeam{s}", tube([root, root + (0.004 * s, -0.022, 0.07), knee, top], [0.03, 0.026, 0.021, 0.011]),
              BOUGH, "head", fuse=False, surface="shell")
        # tines: one forward and up from the knee, one up from high on the beam, one back at the top
        mid = knee + (0.028 * s, -0.004, 0.09)
        tips = []
        for j, (a, d, r) in enumerate(((knee, (0.035 * s, -0.085, 0.085), 0.016),
                                       (mid, (-0.028 * s, -0.03, 0.11), 0.013),
                                       (top - (0.025 * s, 0.012, 0.042), (0.0, 0.09, 0.07), 0.011))):
            a = np.array(a); e = a + np.array(d)
            k.add(f"ttine{s}{j}", tube([a, (a + e) / 2 + (0, 0, 0.012), e], [r, r * 0.8, r * 0.45]),
                  BOUGH2 if j % 2 else BOUGH, "head", fuse=False, surface="shell")
            tips.append(e)
        for e in tips[:2] + [top]:
            caps.append(cap(e - (0, 0, 0.012), (0.3 * s, 0, 1), 0.03))
    k.add("tfoxfire", t.joined(caps), FOXFIRE, "head", fuse=False, glow=FOXFIRE, surface="shell")
    caps = []
    # caps on the moss mantle, over the shoulders and down the back
    for (x, y) in ((0.14, -0.2), (-0.12, -0.14), (0.08, 0.02), (-0.1, 0.14), (0.05, 0.24), (0.17, 0.05)):
        z = t.top_at(k, x, y, "mane", "bough", reach=0.04)
        if z is None:
            continue
        caps.append(cap((x, y, z - 0.004), (x * 1.5, 0, 1), 0.028))
    k.add("tfoxfire2", t.joined(caps), FOXFIRE, "body", fuse=False, glow=FOXFIRE, surface="shell")


if __name__ == "__main__":
    src, out = args()
    variant("codrulynx", None, src, out, recolor=RECOLOR, own=own)
