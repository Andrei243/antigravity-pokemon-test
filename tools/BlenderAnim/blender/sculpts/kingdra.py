# Kingdra (No. 230) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/kingdra.py -- <the export's Kingdra.glb> <out.glb>
# From its two pictures: a dragon with a seahorse's body. A long tube of a snout from a high round brow, a frown over a red eye,
# two antlers like coral, a leaf of armour swept back from the cheek with a white fin under it; a neck that swells into a great
# plated breast with a yellow belly, a tail rolled up in one round coil, and from the back three horns with a white sail.
# Laid out in the 3D picture's own pixels on the plane the front camera sees (lugia.py's Board); the head comes round a little
# to the viewer.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, blade, inside, smoothstep, unit, srgb, spline, outward, args, sibling

lu = sibling("lugia"); nk = sibling("nidoking"); ramp = nk.ramp
BLUE, BLUELT, BLUEDK, SEAM = "#46AEDC", "#6CCBF0", "#2C84B4", "#276484"
GOLD, GOLDDK, GOLDLINE, WHITE, WHITEDK, INK = "#EDB32E", "#CC8E1C", "#8E6216", "#DDE2EA", "#B4BCCB", "#171A22"
B = lu.Board(272, 500, 0.00203, 0.012); Q = B.q; TURN = 0.42
L = lambda pts, d=0.0: [B.at(p[0], p[1], (p[2] if len(p) > 2 else 0.0) + d) for p in pts]


def hd(X, Y, w=0.0):
    """A place on the head: w to its side toward the viewer; the snout comes forward as it goes to the left."""
    f = (250 - X) * Q; a = unit(-1, TURN, 0); e = np.array([a[1], -a[0]]); p = np.array([(250 - B.X0) * Q, 0.0]) + a[:2] * f + e * w * np.array([1, 1]); return B.E * p[0] + B.N * p[1] + np.array([0, 0, (B.ground - Y) * Q + B.z0])


def add_body(b):
    A = lambda n, s, bone="body", **kw: b.add(n, s, BLUE, bone, **kw)
    A("trunk", tube(L([(238, 198, 0.02), (252, 240, 0.01), (285, 288), (330, 318), (376, 324), (402, 342)]), [r * Q for r in (30, 37, 56, 69, 60, 44)], seg=34, per=8))
    c = np.array([388, 436]); T = np.radians(np.linspace(-52, 560, 26)); R = np.interp(np.linspace(0, 1, 26), [0, 0.2, 0.55, 1], [48, 34, 26, 5]); S = [(402, 342, 0.0), (414, 372, 0.0)] + [(c[0] + r * math.cos(t), c[1] + r * math.sin(t), 0.0) for i, (t, r) in enumerate(zip(T, R))]
    A("coil", tube(L(S), [44 * Q, 38 * Q] + list(np.interp(np.linspace(0, 1, 26), [0, 0.12, 0.4, 0.7, 1], [33, 29, 26, 16, 7]) * Q), seg=26, per=3), bone="tail")


def add_head(b):
    A = lambda n, s, c=BLUE, **kw: b.add(n, s, c, "head", **kw); m = Q * 1.0
    A("skull", ell(hd(208, 148), (0.083, 0.083, 0.083), sub=5)); A("brow", ell(hd(196, 138), (0.07, 0.07, 0.062))); A("cheek", ell(hd(212, 170), (0.074, 0.074, 0.046)))
    A("throat", tube([hd(172, 196), hd(208, 205), hd(236, 210)], [20 * m, 25 * m, 27 * m], seg=22)); A("snout", tube([hd(186, 166), hd(150, 177), hd(110, 185), hd(74, 191), hd(56, 193)], [40 * m, 24 * m, 15 * m, 12.5 * m, 14 * m], seg=26, per=8))
    for t, s in (("R", 1), ("L", -1)):
        # the leaf of armour from the cheek, forked at its end
        P = [hd(228, 156, 0.05 * s), hd(262, 138, 0.062 * s), hd(288, 128, 0.064 * s), hd(318, 134, 0.064 * s)]; A("leaf" + t, blade(P, [0.05, 0.034, 0.025, 0.003], hd(0, 0, 1) - hd(0, 0, 0), 0.5)); P = [hd(270, 134, 0.063 * s), hd(286, 122, 0.064 * s), hd(299, 108, 0.064 * s)]; A("fork" + t, blade(P, [0.028, 0.019, 0.003], hd(0, 0, 1) - hd(0, 0, 0), 0.55))
        # an antler: a straight stalk, and a branch that wanders back from it
        o = 0.034 * s; x = 6 if s > 0 else -20; y = 0 if s > 0 else 14; A("stalk" + t, tube([hd(214 + x, 108 + y, o), hd(216 + x, 70 + y, o * 1.4), hd(217 + x, 22 + y, o * 1.8)], [15 * m, 9 * m, 8.8 * m], seg=16)); A("branch" + t, tube([hd(217 + x, 62 + y, o * 1.4), hd(246 + x, 55 + y, o * 1.6), hd(268 + x, 66 + y, o * 1.8), hd(288 + x, 60 + y, o * 2), hd(304 + x, 38 + y, o * 2.1), hd(330 + x, 28 + y, o * 2.2)], [8 * m, 7.6 * m, 7.4 * m, 7.2 * m, 7 * m, 6.8 * m], seg=14, per=6))
        V, F = tube([hd(240, 170, 0.066 * s), hd(262, 174, 0.082 * s), hd(290, 178, 0.092 * s), hd(312, 178, 0.094 * s)], [6 * m, 14 * m, 16.5 * m, 13 * m], seg=22, per=8); n = unit(*(hd(0, 0, 1) - hd(0, 0, 0))); c = hd(280, 177, 0.085 * s); d = (V - c) @ n; V = V - np.outer(d * 0.62, n); u = (V - hd(240, 170, 0.066 * s)) @ B.E / (75 * Q)
        b.add("ear" + t, outward((V, F)), None, "head", tint=ramp(np.clip(u, 0, 1), [(0, WHITEDK), (0.35, WHITE), (1, "#E6EAF0")]), fuse=False, surface="skin")
    e = unit(*(hd(40, 195) - hd(80, 189))); b.add("spout", outward(tube([hd(60, 192), hd(60, 192) + e * (17.2 * Q)], [6 * m, 5 * m], seg=16, per=3)), INK, "head", fuse=False)


SAIL = [(388, 270), (371, 238), (357, 200), (354, 165), (362, 132), (378, 131), (396, 146), (410, 172), (428, 190), (436, 210), (424, 240), (404, 266)]


def add_sail(b):
    """Three horns of coral out of the back with the white skin between them; it leans back, and is broad from both sides."""
    A = lambda n, P, r: b.add(n, tube(L([(*p, -0.045 - 0.0006 * max(270 - p[1], 0) * 0.3) for p in P]), [x * Q for x in r], seg=16, per=7), BLUE, "fin")
    A("horn0", [(376, 282), (362, 240), (347, 196), (350, 150), (336, 116), (333, 92), (343, 66)], [15, 11.5, 9.5, 9, 8, 7.5, 7]); A("horn1", [(350, 152), (358, 118), (375, 70)], [8.5, 7.2, 7]); A("horn2", [(386, 286), (408, 268), (430, 234), (446, 210), (466, 204)], [14, 10, 8.4, 7.6, 7])
    def at(u, v, l):
        u, v, l = (np.ravel(a) for a in np.broadcast_arrays(u, v, l)); d = -0.045 - 0.00018 * np.maximum(270 - v, 0) - 0.012 * np.sin(np.clip((u - 360) / 70, 0, 1) * math.pi); return np.outer((u - B.X0) * Q, B.E) + np.outer((B.ground - v) * Q + B.z0, (0, 0, 1.0)) + np.outer(d + l, B.N)
    (V, F), C = nk.fr.cushion(at, SAIL, WHITE, lines=[([(371, 232), (373, 190), (381, 152)], 3.0, WHITEDK), ([(388, 262), (402, 230), (419, 200)], 3.0, WHITEDK)], thick=0.0075, edge=0.003, round_=10.0, step=7.0); b.add("sail", outward((V, F)), None, "fin", tint=C, fuse=False, surface="skin")


GOLDEN = [(246, 288), (250, 280), (260, 281), (284, 312), (312, 342), (348, 366), (384, 380), (346, 400), (290, 392), (250, 356), (238, 320)]


def line(b, tree, name, P, colour, r=0.0032, bone="body"):
    """A plate's edge on both flanks, cast from each side along the picture's plane."""
    S = np.array(spline([(*p, 0) for p in P], per=8))[:, :2]
    for s in (1, -1):
        H = [nk.hit(tree, B.at(x, y, 0.5 * s), -B.N * s)[0] for x, y in S]; H = [h for h in H if h is not None]; m = len(H)
        if m > 3:
            b.add(f"{name}{s}", outward(tube(H, [r * min(1, 0.3 + 4 * min(i, m - 1 - i) / m) for i in range(m)], seg=8, per=1)), colour, bone, fuse=False)


EYE = [(-1.0, -0.72), (-0.45, 0.02), (0.1, 0.46), (0.74, 0.8), (1.0, 0.28), (0.45, -0.12), (-0.3, -0.5)]


def look(u, v):
    c = np.tile(srgb("#EFF1F4"), (len(u), 1)); c[u < 0.02] = srgb("#D8263A"); c[u < -0.38] = srgb(INK); return c


def kingdra(src, out):
    k = Kit(src, coat="scales"); b = nk.Titan(k); b.hide = BLUE; add_body(b); add_head(b); add_sail(b)
    depth = lambda P: P @ B.N; b.paint(lambda P: 0.45 * smoothstep(0.34, 0.12, P[:, 2]), BLUEDK); b.paint(lambda P: 0.5 * smoothstep(0.55, 0.82, P[:, 2]), BLUELT)
    gold = lambda P: inside(lu.apart(B.back(P)[0], GOLDEN) * Q, 0.0045); b.paint(gold, GOLD, on=["trunk"]); b.paint(lambda P: 0.5 * gold(P) * smoothstep(0.36, 0.24, P[:, 2]), GOLDDK, on=["trunk"])
    tree = nk.rh.only(b, ("trunk", "coil"))
    for i, P in enumerate(([(350, 252), (355, 282), (342, 312), (322, 338)], [(388, 276), (390, 302), (378, 332), (358, 362)], [(414, 308), (408, 334), (394, 356), (378, 372)], [(432, 360), (420, 380), (400, 392)], [(438, 392), (426, 408), (410, 413)], [(354, 282), (372, 292), (389, 301)], [(408, 396), (413, 422), (403, 446), (388, 447), (381, 432), (388, 420)])):
        line(b, tree, f"plate{i}", P, SEAM, bone="tail" if i in (3, 4, 6) else "body")
    for i, P in enumerate(([(250, 320), (262, 324), (284, 312)], [(260, 358), (284, 361), (312, 344)], [(300, 384), (326, 382), (348, 368)])):
        line(b, tree, f"scute{i}", P, GOLDLINE)
    b.build(voxel=0.0078, smooth=4, band=0.005, wband=0.035)
    from mathutils.bvhtree import BVHTree
    V, F, _ = k.surfaces[k.name]; T = BVHTree.FromPolygons(V.tolist(), F); n = unit(*(hd(0, 0, 1) - hd(0, 0, 0))); f = unit(*(hd(0, 0) - hd(100, 0))); E = []
    for s in (1, -1):
        w = unit(*(n * s * 0.9 + f * 0.35 + np.array([0, 0, 0.12]))); p = nk.hit(T, hd(194, 143, 0.03 * s) + w * 0.4, -w)[0]; E.append((p, w))
    nk.eyes5(b, k.name, E, (0.047, 0.027), EYE, look, "#58BCE6", INK, rim=INK, rimwide=1.13, cut=(0.25, 0.5), shut=0.85, lw=0.22)
    k.export(out)


if __name__ == "__main__":
    kingdra(*args())
