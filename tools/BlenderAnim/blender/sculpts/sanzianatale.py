# Sanziana's Tale Form (plan 46 · CP12a, the Sanziene's midsummer night): Sanziana's own sculpt (sanziana.py,
# untouched, run through variant()) in the tale's gold, with what the tale lights:
#   blender --background --factory-startup --python sculpts/sanzianatale.py -- <the export's Sanziana-Tale.glb> <out.glb>
#
# The brief (CP12a): a lit wreath of bedstraw sprigs, gold hair and gold wings. So: the clear wings turned midsummer
# gold with deeper gold veins, the hair a brighter gold, and all round the bedstraw crown lit sprigs standing out of its
# clusters, a glowing star-flower on each, tall and low by turns. The face, skin, dress and eyes are the base's to the
# digit (its KIT: eyes.* lines). The colours go in as the base's palette, since its hair and wings are shaded point by
# point, and the wreath stands on the base's own crown().
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, args, ell, tube, outward, sibling

t, b = sibling("taleform"), sibling("sanziana")

GOLD = dict(b.PAL, wing="#F8DA6A", vein="#DDA92E", hair="#F7C42E", hairlt="#FFE88C", hairdk="#CC911C")
LIT, STARLIT = "#FFD24A", "#FFF0A0"     # the wreath's light


def own(k):
    H = b.head(); C = b.crown(H); U = b.AT.U; sprigs, flowers = [], []
    for i in range(10):
        a = 2 * math.pi * (i + 0.5) / 10; tall = i % 2; root = C(a, 0.1, 0.08); d = H.way(math.sin(a), -math.cos(a), 0); out = d * (0.62 if tall else 1.0) + b.UP * (0.9 if tall else 0.42); out /= np.linalg.norm(out); L = (30 if tall else 20) * U
        sprigs.append(outward(tube([root, root + out * L * 0.6 + d * 2 * U, root + out * L], np.array([3.4, 2.8, 2.6]) * U, seg=6, per=2))); sprigs.append(ell(root + out * L, (6.5 * U,) * 3, sub=1))
        flowers.append(t.star(root + out * (L + 4 * U), out * 0.35 + d * 0.75, (23 if tall else 19) * U, thick=0.006, turn=i * 0.7))
    k.add("talewreath", outward(t.joined(sprigs)), LIT, "head", fuse=False, glow=LIT, surface="leaf")
    k.add("talewreathstars", outward(t.joined(flowers)), STARLIT, "head", fuse=False, glow=STARLIT, surface="leaf")


if __name__ == "__main__":
    src, out = args()
    variant("sanziana", "sanziana", src, out, own=own, pal=GOLD)
