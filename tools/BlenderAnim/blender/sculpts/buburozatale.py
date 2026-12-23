# Buburoza's Tale Form (plan 46 · CP12a, the Sânziene's midsummer night), her species' own sculpt in other colours with a
# wreath of its own:
#   blender --background --factory-startup --python sculpts/buburozatale.py -- <the export's Buburoza-Tale.glb> <out.glb>
#
# The brief: her wing cases the gold of bedstraw with their spots alight, and a wreath of blooms on her head, as girls wear
# on the Sânziene's night. So: buburoza.py's LOOK with the cases' reds turned to golds, the wings to pale honey and the
# spots lit (pieces of their own, before and behind), a green band laid round the crown in the head's own frame, behind the
# feelers, and thirteen of the bouquet's flowers along it with leaves between.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import ell, tube, outward, unit, sibling, args

b = sibling("buburoza")
LOOK = dict(b.LOOK, red="#EDBB38", redd="#BE8620", redl="#FBE08C", under="#D09A2A", gold="#FFF6C2", goldd="#F7D968", spotglow="#FFE36A", pink="#FAE6AE", vein="#C4933A", rim="#B07F2C")
TILT, HIGH, ROUND = 0.2, 0.62, 0.86                                             # the wreath: how far it leans back, how high on the head, how wide


def wreath(k, g, F):
    s = F.g; M = F.M
    def at(a, out=0.0, up=0.0):
        """A place on the wreath in the picture's own space, and its way out of the head."""
        q = np.array((math.cos(a) * (ROUND + out), math.sin(a) * (ROUND + out) * 0.95, HIGH + up + TILT * 0.6 * math.sin(a))); n = unit(math.cos(a) * 0.8, math.sin(a) * 0.8, 0.62); return F.c + M @ (q * s), M @ n
    k.add("wreathband", outward(tube([at(a, -0.02)[0] for a in np.linspace(0, 2 * math.pi, 33)], np.full(33, 0.075 * s), seg=8, per=1)), LOOK["leafd"], "head", fuse=False, surface="leaf")
    n = 13; kinds = ("yellow", "white", "yellow", "pink"); big = (0.27, 0.215, 0.24, 0.2)
    for i in range(n):
        a = -math.pi / 2 + (i + 0.5) * 2 * math.pi / n; c, d = at(a, 0.045, 0.03 * (-1) ** i); j = i % 4; b.bloom(k, f"wreath{i}", c, d, big[j] * s, kinds[j], "head", petals=6 if j != 3 else 5, up=unit(0.2 * (i % 3), 0.1, 1), fine=7, h=(0.0, 0.3, 0.6, 0.85, 1.0))
        a += math.pi / n; c, d = at(a, 0.03); e, _ = at(a + 0.1, 0.16, -0.17 if i % 2 else 0.2); k.add(f"wreathleaf{i}", outward(tube([c, c * 0.5 + e * 0.5 + d * 0.03 * s, e], [0.05 * s, 0.075 * s, 0.012 * s], seg=8, per=4)), LOOK["leaf"], "head", fuse=False, surface="leaf")


def buburozatale(src, out):
    b.buburoza(src, out, look=LOOK, own=wreath)


if __name__ == "__main__":
    buburozatale(*args())
