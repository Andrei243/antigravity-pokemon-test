# Harciogre's Tale Form (plan 46 · CP12a, the hoarding sprite's tale): Harciogre's own sculpt (harciogre.py,
# untouched, run through variant()) with the tale's sack and cap:
#   blender --background --factory-startup --python sculpts/harciogretale.py -- <the export's Harciogre-Tale.glb> <out.glb>
#
# The brief (CP12a): its sack red and spilling coins, the sprite's red cap on its head. So: the burlap sack turned red
# cloth, its mouth heaped with gold coins and coins spilling down its side, and a sprite's red cap on the crown
# between the ears, its tip falling back to a gold tassel. The face and eyes are the base's to the digit (its KIT:
# eyes.* lines). The form's export has the species' skeleton unchanged.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, args, sibling, tube, ell, lathe, outward, unit

t = sibling("taleform")

RECOLOR = {
    "#B49866": "#B8302C",      # the sack, red cloth
    "#D9BE7C": "#EAC046",      # the grain at its mouth, coins
}
CAP, CAP2, GOLD = "#C8302A", "#9E2420", "#E8BE3E"


def coin(c, n, r=0.022, th=0.006):
    return lathe(c, n, [(0, -th), (r, -th), (r, th), (0, th)], seg=20)


def own(k):
    # the cap on the crown, between the ears, its tip falling back
    lo, hi, mid = t.box(k, "head")
    top = np.array([0.0, mid[1] + 0.01, hi[2] - 0.035])
    pts = [top, top + (0, 0.02, 0.07), top + (0, 0.07, 0.12), top + (0, 0.14, 0.12), top + (0, 0.18, 0.08)]
    k.add("talecap", outward(tube(pts, [0.125, 0.085, 0.05, 0.028, 0.016])), CAP, "head", fuse=False, surface="cloth")
    k.add("talecapband", outward(lathe(top + (0, 0, 0.005), (0, 0.15, 1), [(0, -0.018), (0.131, -0.018), (0.131, 0.018),
                                                                          (0, 0.018)], seg=48)),
          CAP2, "head", fuse=False, surface="cloth")
    k.add("taletassel", outward(ell(pts[-1] + (0, 0.008, -0.012), (0.026, 0.026, 0.026), sub=3)), GOLD, "head",
          fuse=False, surface="cloth")
    # coins spilling from the sack's mouth down its +X side
    slo, shi, smid = t.box(k, "sackneck")
    coins = []
    rs = np.random.RandomState(14)
    path = [np.array([shi[0] - 0.01, smid[1] - 0.03, shi[2] - 0.02]), np.array([shi[0] + 0.05, smid[1] - 0.05, 0.6]),
            np.array([shi[0] + 0.07, smid[1] - 0.04, 0.35]), np.array([shi[0] + 0.06, smid[1] - 0.06, 0.03])]
    for i in range(9):
        f = i / 8
        seg = min(int(f * 3), 2)
        u = f * 3 - seg
        c = path[seg] * (1 - u) + path[seg + 1] * u + rs.randn(3) * 0.01
        n = unit(*(rs.randn(3) + (0.6, -0.4, 0.5)))
        coins.append(coin(c, n))
    for j in range(5):         # a little heap where they land
        a = 2 * math.pi * j / 5
        coins.append(coin(path[-1] + (0.035 * math.cos(a), 0.035 * math.sin(a), -0.02), (0.1 * math.cos(a), 0.1, 1)))
    k.add("talecoins", outward(t.joined(coins)), GOLD, "body", fuse=False, surface="metal")


if __name__ == "__main__":
    src, out = args()
    variant("harciogre", "harciogre", src, out, recolor=RECOLOR, own=own)
