# Zburator's Tale Form (plan 46 · CP12a, the Zmeu's sun that cannot set): Zburator's own sculpt (zburator.py,
# untouched, run through variant()) as the sun that will not go down:
#   blender --background --factory-startup --python sculpts/zburatortale.py -- <the export's Zburator-Tale.glb> <out.glb>
#
# The brief (CP12a): a ring of sun fire round it, flames running round the ring, its coal gone to glowing embers. So: its
# near-black coal a deep ember red split by pale gold, and behind it a great ring of sun fire that both of the game's
# cameras see whole, a pale core in it and tongues of flame running all one way round its rim. The face and eyes are the
# base's to the digit (its KIT: eyes.* lines, a little higher with the skeleton). The form's skeleton stands 0.053 higher
# than the species'; zburator.py measures from the body's joint, so nothing is moved here. The embers go in through the
# base's own palette, and the ring is laid out on the base's own picture (its Place).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, args, sibling, torus

zb = sibling("zburator")

EMBERS = dict(zb.PALE, coal="#8E2A16", dark="#6A1D12", ridge="#C2481C", crack="#FFE27A", crackglow="#FFC23C", covert=("#7A2414", "#B8401A", "#F0701E"), edge="#FFB02C", stone="#C24A1A")
SUNFIRE, SUNGLOW, WHITEHOT = "#FFA834", "#FFB43C", "#FFECAA"
MIDDLE, R, BACK = (520, 500), 0.335, -0.17            # the ring's middle on the picture, how wide it is, how far behind


def own(k):
    at = zb.Place(k); c = at(*MIDDLE, BACK)
    k.add("tring", torus(c, zb.TOWARD, R, 0.0205, seg=96, rseg=12), SUNFIRE, "body", fuse=False, glow=SUNGLOW, surface="shell")
    k.add("tringheart", torus(c, zb.TOWARD, R - 0.029, 0.0095, seg=96, rseg=8), WHITEHOT, "body", fuse=False, glow=WHITEHOT, surface="shell")
    d = zb.Dress(k, 0); n = 22
    for i in range(n):
        a = 2 * math.pi * i / n; L = (0.13, 0.092, 0.11)[i % 3]
        o = zb.RIGHT * math.cos(a) + zb.UP * math.sin(a); t = zb.RIGHT * -math.sin(a) + zb.UP * math.cos(a)
        p = c + o * (R + 0.004)
        if (p + o * L * 0.5)[2] < 0.02:                # none down into the ground under it
            continue
        for sg in (1, -1):
            q = p + zb.TOWARD * 0.007 * sg
            zb.fire.plume(d, f"tringfire{i}{sg}", "body", [q - t * 0.03, q + t * L * 0.3 + o * L * 0.12, q + t * L * 0.68 + o * L * 0.3, q + t * L * 0.95 + o * L * 0.62], 0.0225 if i % 3 != 1 else 0.018,
                          [(0, SUNFIRE), (0.5, "#FF8E24"), (1, "#F2571E")], face=zb.TOWARD * sg, thick=0.014, n=13, shape=zb.LEAF, heart=[(0, WHITEHOT), (0.5, "#FFD054"), (1, "#FF8E24")], glow=SUNGLOW)


if __name__ == "__main__":
    src, out = args()
    variant("zburator", "zburator", src, out, own=own, pal=EMBERS)
