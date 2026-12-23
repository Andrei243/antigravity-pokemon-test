# Turcanica's Tale Form (plan 46 · CP12b, the lament of Miorița, where the shepherd's death is told as a wedding):
# Turcanica's own sculpt (turcanica.py) as the bride of the lament:
#   blender --background --factory-startup --python sculpts/turcanicatale.py -- <the export's Turcanica-Tale.glb> <out.glb>
#
# The brief (CP12b): a bridal crown over the horns, the sun at one end and the moon at the other; the fleece the rose of
# dusk. So her fleece is dyed from blush at the crowns of its locks to plum in its creases, and on the curls between the
# horns sits a tall gilded crown of points and pearls, from whose sides two gilt boughs rise over the horns, one to a sun
# and one to a crescent moon, each with its own light. The crown is set out in the head's own frame, so that it stays on
# the curls however the base's head is carried. The body, the face and the bands are the base's.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import args, sibling, tube, ell, hull, lathe, axes, unit, outward

t, b = sibling("taleform"), sibling("turcanica")

DUSK = ("#EBC2C3", "#D8A1AB", "#B4778C", "#784863")
GILT, GILTD, PEARL, SUN, MOON, GEM = "#E3B24A", "#A97A2C", "#FFF4E6", "#FFC94A", "#DCE6FF", "#A8323A"


def crescent(c, n, r):
    """A crescent moon at c facing n, its horns up."""
    n = unit(*n); a = unit(*np.cross((0, 0, 1.0), n)); u = np.cross(n, a); T = np.radians(np.linspace(138, 402, 13))
    return b.la.tress([np.array(c, float) + (a * math.cos(x) + u * math.sin(x)) * r * 0.74 for x in T], [r * 0.3 * math.sin(math.pi * (0.03 + 0.94 * i / 12)) ** 0.8 for i in range(13)], n, 0.5, seg=12, per=3)[0]


def sun(c, n, r):
    """A sun at c facing n: a domed disc in a ring of long and short rays."""
    c, n = np.array(c, float), unit(*n); a, u = axes(n)[:2]; S = [lathe(c, n, [(0, -r * 0.16), (r * 0.62, -r * 0.16), (r * 0.66, 0), (r * 0.5, r * 0.2), (0, r * 0.27)], seg=28)]
    for i in range(12):
        x = 2 * math.pi * i / 12; e, f = math.cos(x) * a + math.sin(x) * u, -math.sin(x) * a + math.cos(x) * u; o = c + e * r * 0.58
        S.append(hull([o + f * r * 0.17 + n * r * 0.1, o - f * r * 0.17 + n * r * 0.1, o + f * r * 0.17 - n * r * 0.1, o - f * r * 0.17 - n * r * 0.1, c + e * r * (1.2 if i % 2 == 0 else 0.95)]))
    return t.joined(S)


def own(k, F):
    g = F.g; put = lambda *p: F.at(p); C = np.array([0, -0.02, 1.52]); ax = unit(0, -0.16, 1); e1 = np.array([1.0, 0, 0]); e2 = np.cross(ax, e1); at = lambda th, r, h: F.at(C + (e1 * math.sin(th) - e2 * math.cos(th)) * r + ax * h)
    ring = lambda r, h, w: outward(tube([at(x, r, h) for x in np.linspace(0, 2 * math.pi, 41)], [w * g] * 41, seg=10, per=2)); gilt, pearls, gems = [ring(0.98, 0.0, 0.1), ring(0.94, 0.24, 0.07)], [], []
    for i in range(13):
        x = 2 * math.pi * i / 13; h = 0.62 + 0.42 * max(math.cos(x), 0) ** 2 + 0.12 * (i % 2 == 0); gilt.append(hull([at(x - 0.19, 0.98, 0.0), at(x + 0.19, 0.98, 0.0), at(x - 0.15, 0.88, 0.0), at(x + 0.15, 0.88, 0.0), at(x - 0.19, 1.0, 0.24), at(x + 0.19, 1.0, 0.24), at(x, 1.1, 0.2), at(x, 1.1, h)]))
        pearls.append(ell(at(x, 1.12, h + 0.07), (0.12 * g,) * 3, sub=1)); gems.append(outward(ell(at(x, 1.09, 0.13), (0.095 * g,) * 3, sub=1)))
    look = F.way((0.35, -0.9, 0.2)); ends = {}
    for s in (1, -1):
        P = [put(s * x, y, z) for x, y, z in ((0.85, 0.0, 1.62), (1.02, 0.02, 2.2), (1.46, -0.02, 2.5), (1.96, -0.08, 2.52))]; gilt.append(outward(tube(P, [0.13 * g, 0.12 * g, 0.1 * g, 0.09 * g], seg=10))); ends[s] = put(s * 2.0, -0.1, 3.06)
        for j, (x, z) in enumerate(((1.0, 2.02), (1.3, 2.44))):                       # a leaf on each bough
            p = put(s * x, 0.08, z); gilt.append(outward(ell(p + F.way((s * -0.4, 0, 1)) * 0.17 * g, (0.07 * g, 0.05 * g, 0.2 * g), rot=(0, -s * 30, 0), sub=2)))
    k.add("tcrown", t.joined(gilt), GILT, "head", fuse=False, surface="metal"); k.add("tpearls", t.joined(pearls), PEARL, "head", fuse=False, surface="shell"); k.add("tgems", t.joined(gems), GEM, "head", fuse=False, surface="shell")
    k.add("tsun", outward(sun(ends[1], look, 0.8 * g)), SUN, "head", fuse=False, glow=SUN, surface="metal"); k.add("tmoon", outward(crescent(ends[-1], look, 0.74 * g)), MOON, "head", fuse=False, glow=MOON, surface="metal")


if __name__ == "__main__":
    src, out = args()
    b.turcanica(src, out, tones=DUSK, own=own)
