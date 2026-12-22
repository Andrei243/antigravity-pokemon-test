# Maiastra's Tale Form (plan 46 · CP12b, the tale of the wonder bird whose song is sought for the king at midsummer):
# Maiastra's own sculpt (maiastra.py, untouched, run through variant()) in its song:
#   blender --background --factory-startup --python sculpts/maiastratale.py -- <the export's Maiastra-Tale.glb> <out.glb>
#
# The brief (CP12b): the train fanned in a wheel of midsummer gold. So: the train that arched and fell behind left out,
# and in its place the same plumes raised and spread behind the bird in a great wheel, gold and pale gold by turns with
# slim flames between them, a glowing midsummer sun with its rays at each plume's end. The wheel stands in the plane both
# of the game's cameras see broad and leans to the bird's right, so that from behind the head still sings beside it. The
# face and eyes are the base's to the digit (its KIT: eyes.* lines). The form's export has the species' skeleton
# unchanged. The root of the wheel, its plumes, their colours and the plane are all maiastra.py's own.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, args, sibling, lathe

mt = sibling("maiastra")
t = sibling("taleform")

SUN, SUNHEART = "#FFB81E", "#FFE88A"
UP = np.array([0, 0, 1.0])
FAN, COUNT = (-30, 132), 9                     # degrees from straight up toward the bird's right, and how many plumes


def reach(a):
    """How long the plume at a stands: short on the head's side, full overhead and on the other."""
    return 0.44 + 0.17 * np.clip((a + 52) / 70, 0, 1) - 0.05 * np.clip((a - 90) / 40, 0, 1)


def own(k):
    d, w = mt.Dress(k, mt.YAW), mt.Dress(k)
    root = d.out(mt.TROOT) + UP * 0.035
    way = lambda a: mt.RIGHT * math.sin(math.radians(a)) + UP * math.cos(math.radians(a))
    suns, hearts = [], []
    step = (FAN[1] - FAN[0]) / (COUNT - 1)
    broad = ((0, 0.24), (0.25, 0.5), (0.55, 0.86), (0.78, 1), (0.92, 0.72), (1, 0.12))
    for i in range(COUNT):
        a = FAN[0] + step * i; L = reach(a); e, s = way(a), way(a + 90)
        back = -mt.TOWARD * (0.03 + 0.014 * (i % 2))
        P = [root + back * 0.5, root + e * L * 0.35 + back - s * L * 0.02, root + e * L * 0.7 + back * 1.1 + s * L * 0.02, root + e * L + back]
        mt.train_plume(w, f"wheel{i}", P, 0.066, (mt.G1 if i % 2 else mt.G2), seed=i, shape=broad)
        if i < COUNT - 1:                                                        # a slim flame between this plume and the next
            b = a + step / 2; L2 = (L + reach(a + step)) * 0.5 * 1.03; e2, s2 = way(b), way(b + 90)
            Q = [root + e2 * 0.1, root + e2 * L2 * 0.45 + s2 * 0.012, root + e2 * L2 * 0.78 - s2 * 0.012, root + e2 * L2 + s2 * 0.02]
            for sg, off in ((1, 0.0), (-1, -0.085)):
                mt.train_plume(w, f"ray{i}{sg}", [q + mt.TOWARD * off for q in Q], 0.021, mt.STREAK, licks=False, shape=((0, 0.1), (0.4, 0.6), (0.7, 1), (0.88, 0.6), (1, 0.02)))
        c = root + e * L * 0.86 + back
        suns.append(t.star(c, mt.TOWARD, 0.062, points=9, depth=0.66, thick=0.04, turn=math.radians(a)))
        hearts.append(lathe(c, mt.TOWARD, [(0, -0.0265), (0.024, -0.0265), (0.029, -0.021), (0.029, 0.021), (0.024, 0.0265), (0, 0.0265)], seg=20))
    k.add("tsuns", t.joined(suns), SUN, "tail", fuse=False, glow=SUN)
    k.add("tsunhearts", t.joined(hearts), SUNHEART, "tail", fuse=False, glow=SUNHEART)


if __name__ == "__main__":
    src, out = args()
    variant("maiastra", "maiastra", src, out, skip=("plume*",), own=own)
