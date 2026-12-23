# Hategant, the island giant (Carpathia No. 10144), sculpted from nothing on the skeleton and clips of the game's own export
# of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/hategant.py -- <the export's Hategant.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10144-Hategant.jpg) and its brief (CP-dex-3-river-and-caves.md,
# 144): Minisaur grown (its trunk, pillar legs with nails and long curling tail are minisaur.py's, at 1.3 times the size),
# the neck longer and carried proudly forward, the head long with a heavy muzzle, a small calm eye under a stone brow and a
# smile. Its back is a hillside: a dome of deep green moss set with round cobbles in staggered rows, its hem hanging down
# the flanks in ragged points, ferns drooping from it and sprigs about its top; cobbles on its crown and down its nape.
#
# minisaur.py's sauropod(..., big=True) builds the animal and calls old_back here for what the island has laid on it.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import ell, unit, spread, sibling, args

HILL = (0.055, 0.395)                                         # how far back the hill's middle stands, and how high
HILLR = (0.19, 0.285, 0.285)
POINTS = ((68, 15, 12), (90, 27, 13), (112, 24, 12), (134, 20, 12), (160, 6, 12), (-56, 20, 13), (-82, 27, 13), (-110, 24, 12), (-133, 20, 12), (-160, 6, 12))        # where moss hangs down in a point


def hem(a):
    """How far down the moss hangs, a degrees round from the breast (90 the +X flank): the lowest angle, in degrees from level."""
    t = math.radians(a); return -13 + 48 * max(0, math.cos(t)) ** 3 + 8 * max(0, -math.cos(t)) ** 4 - max(d * max(0, 1 - abs((a - q + 180) % 360 - 180) / w) for q, d, w in POINTS)


def old_back(k, tree, H, pal, y):
    """The hill on the back and the cobbles on the head and nape. y: minisaur.py, whose helpers and measures these are."""
    c = y.body(0, HILL[0], HILL[1]); R = np.array(HILLR); dome = ell((0, 0, 0), HILLR, sub=4, deform=lambda V: V * np.stack([np.ones(len(V)), np.ones(len(V)), np.where(V[:, 2] < 0, 0.3, 1)], 1)); dome = (dome[0] @ y.ROT.T + c, dome[1]); hill = y.tree_of(dome)
    def on(a, e):
        """The hill's surface or the skin, whichever stands out, a degrees round and e up."""
        a, e = math.radians(a), math.radians(e); d = y.body(math.sin(a) * math.cos(e) * 0.8, -math.cos(a) * math.cos(e), math.sin(e))
        best = None
        for t in (hill, tree):
            p, n = y.met(t, c, d)
            if p is not None and (best is None or np.linalg.norm(p - c) > np.linalg.norm(best[0] - c)):
                best = (p, n)
        return best
    M = y.Moss(8); rs = np.random.RandomState(3)
    places = [(math.degrees(math.atan2(d[0], -d[1])) % 360, math.degrees(math.asin(np.clip(d[2], -1, 1)))) for d in spread(420, 0.3)]
    places += [(q + w * f, hem(q + w * f) + 1 + 9 * g) for q, d, w in POINTS for f in (-0.6, -0.3, 0, 0.3, 0.6) for g in range(int(d * (1 - abs(f)) / 9) + 1)]
    for a, e in places:
        if e < hem(a): continue
        p, n = on(a, e)
        if (p @ y.ROT)[1] > 0.37: continue                          # not out along the tail
        M.put(p, n, rs.uniform(0.024, 0.036) * (0.8 if e < hem(a) + 9 else 1.0))
    M.lay(k, "hill", pal, core=[(dome[0] * 0.985 + c * 0.015, dome[1])], voxel=0.0086)
    # the cobbles, in rows that stagger
    n = 0
    for e, count, r, turn in ((84, 1, 0.056, 0), (60, 6, 0.056, 20), (38, 9, 0.056, 4), (17, 11, 0.052, 20), (-3, 13, 0.044, 6)):
        for i in range(count):
            a = turn + 360 * i / count + rs.uniform(-4, 4); w = e + rs.uniform(-3, 3)
            q = abs((a + 180) % 360 - 180)
            if (w < 45 and q < 26) or w < hem(a) + 7 or (w < 0 and q > 158): continue
            p, nn = on(a, w); g = r * rs.uniform(0.84, 1.12)
            s = y.rockbit(p + nn * g * 0.16, (g, g * 0.9, g * 0.62), y.stand(nn, rs.uniform(0, 180)), 40 + n, square=2.7, rough=0.03, merge=19.0, taper=0.82, n=24)
            y.tint(k, f"cobble{n}", s, y.stone_tone(s, pal), "body", surface="shell"); n += 1
    B = y.Bunch()
    # fronds that droop from the hem on both flanks and stand out behind
    for a, e, way, L, wide in ((74, -4, (0.42, -0.2, -1.0), 0.17, 0.052), (106, -8, (0.4, 0.25, -1.0), 0.14, 0.045), (-70, -4, (-0.42, -0.1, -1.0), 0.17, 0.052), (-104, -6, (-0.4, 0.25, -1.0), 0.15, 0.048),
                               (150, 14, (0.72, 0.5, 0.35), 0.14, 0.048), (166, 34, (0.5, 0.35, 0.85), 0.15, 0.048), (-136, -6, (-0.25, 0.4, -1.0), 0.14, 0.046)):
        p, nn = on(a, e); d = unit(*way); p = p + nn * 0.02; droop = np.array([0, 0, -1.0]) * (0.0 if way[2] < 0 else 0.3) + (nn * -0.25 if way[2] < 0 else 0)
        face = y.FRONT if (nn @ y.FRONT) > 0 or way[2] > 0 else -y.FRONT
        y.frond(B, [p - d * 0.02, p + d * L * 0.4 + nn * 0.012 + droop * 0.01, p + d * L * 0.72 + droop * L * 0.2, p + d * L + droop * L * 0.5], wide, pal["fern"], pal["fernd"], face=face, pairs=6, stem=0.1, r=0.0055, fat=0.44)
    for a, e, d, L in ((20, 52, (-0.5, -0.5, 1.0), 0.085), (-20, 40, (-0.75, -0.55, 0.85), 0.075), (178, 70, (0.35, 0.3, 1.0), 0.09), (100, 74, (0.4, 0.0, 1.0), 0.065), (170, 6, (0.6, 0.7, 0.5), 0.075), (-90, 66, (-0.45, 0.1, 1.0), 0.07)):
        p, nn = on(a, e); y.sprout(B, p + nn * 0.008, d, L, pal["fern"], pal["fernd"], size=0.52)
    B.put(k, "ferns", "body")
    # the crown, the brows and the nape
    places = [((0.05, -0.05, 1.0), 0.3), ((0.6, 0.35, 0.8), 0.24), ((-0.6, 0.35, 0.8), 0.24), ((0.52, -0.55, 0.72), 0.2), ((-0.52, -0.55, 0.72), 0.2), ((0.0, 0.7, 0.75), 0.27), ((0.85, 0.35, 0.18), 0.17), ((-0.85, 0.35, 0.18), 0.17)]
    for i, (d, r) in enumerate(places):
        o = H.at(0, -0.1, 0.0); p, nn = y.met(tree, o, H.way(*d))
        if p is None: continue
        g = r * H.s; s = y.rockbit(p + nn * g * 0.05, (g, g * 0.86, g * 0.62), y.stand(nn, 40 * i), 90 + i, square=2.6, rough=0.03, merge=19.0, taper=0.8, n=20)
        y.tint(k, f"crown{i}", s, y.stone_tone(s, pal), "head", surface="shell")
    P = [y.mid(px, py) for px, py, *_ in y.NECKBIG]
    from sculptkit import spline
    for i, p in enumerate(spline(P[4:], n=9)[-2:1:-1][:6]):
        q, nn = y.met(tree, p, y.body(0.1 * (-1) ** i, 1, 0.25)); g = (0.032, 0.031, 0.029, 0.027, 0.024, 0.02)[i]
        if q is None: continue
        s = y.rockbit(q + nn * g * 0.05, (g, g * 0.86, g * 0.62), y.stand(nn, 50 * i), 120 + i, square=2.6, rough=0.03, merge=19.0, taper=0.8, n=20)
        y.tint(k, f"nape{i}", s, y.stone_tone(s, pal), "head", surface="shell")


def hategant(src, out, pal=None):
    sibling("minisaur").sauropod(src, out, big=True, pal=pal)


if __name__ == "__main__":
    hategant(*args())
