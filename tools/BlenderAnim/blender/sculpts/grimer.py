# Grimer (No. 88) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/grimer.py -- <the export's Grimer.glb> <out.glb>
# From its two pictures: a living heap of sludge that flows out into a wavy skirt. A blunt head juts over a great open mouth
# with a pale tongue and a dripping lip, two round white eyes with pinpoint pupils, two soft arms held out with blunt
# fingers, and dark ripples that run through it all. Laid out in the picture's pixels on lugia.py's Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, inside, smoothstep, unit, srgb, args, sibling

U = sibling("lugia"); D = U.D; C = U.C; g = D.g
SLUDGE, LIGHT, DARK, RIPPLE, MAW, TONGUE, TONGUEDK, INK = "#A184C6", "#BFA6DE", "#7F62A6", "#6A4D92", "#1B1520", "#E9B9DC", "#C58DBB", "#1A151F"


def pool(c, rx, ry, rz, waves=7, deep=0.1, turn=0.0, seed=0.0):
    """A flat roll of sludge with a wavy rim; ry its radius toward the viewer, in metres like the others."""
    def f(V):
        a = np.arctan2(V[:, 1], V[:, 0]); r = np.hypot(V[:, 0], V[:, 1]); w = 1 + deep * r ** 2 * (0.6 * np.sin(waves * a + seed) + 0.4 * np.sin((waves - 3) * a + 2.1 * seed + 1)); x, y = V[:, 0] * w * rx, V[:, 1] * w * ry; q = turn
        return np.stack([x * math.cos(q) - y * math.sin(q), x * math.sin(q) + y * math.cos(q), V[:, 2] * rz * (1 - 0.12 * r ** 4)], 1) + np.array(c)
    return ell((0, 0, 0), (1, 1, 1), deform=f, sub=5)


TURN = math.atan2(0.522, 0.853)                                                        # the picture's plane, as a turn about the upright


def ripples(B, lines, wide=5.0):
    """Dark ripples drawn in the picture's pixels, each a line of points: a mask that thins toward the ends of each."""
    L = [np.array(C.spline([(*p, 0) for p in l], per=14))[:, :2] for l in lines]
    def f(P):
        X, d = B.back(P); m = np.zeros(len(P))
        for S in L:
            q = np.hypot(X[:, None, 0] - S[None, :, 0], X[:, None, 1] - S[None, :, 1]); j = q.argmin(1); t = j / (len(S) - 1); m = np.maximum(m, smoothstep(1.6, -1.6, q.min(1) - wide * np.sin(np.clip(t, 0.02, 0.98) * math.pi) ** 0.5))
        return m
    return f


def grounded(shape):
    """Nothing of the heap goes under the ground it lies on."""
    V, F = shape; V = V.copy(); V[:, 2] = np.maximum(V[:, 2], 0.004); return V, F


def blunt(b, name, e, tips, r, bone, col=SLUDGE):
    for i, p in enumerate(tips):
        e, p = np.array(e, float), np.array(p, float); b.add(f"{name}{i}", tube([e, (e + p) / 2 + np.array([0, 0, 0.004]), p], [r * 1.15, r, r * 0.95], seg=18, per=6), col, bone)


def grimer(src, out):
    B = U.Board(258, 500, 0.00195, 0.0); Q = B.q; at = lambda X, Y, d=0.0: B.at(255 + (X - 255) * 0.86, Y, d); k = Kit(src, coat="skin"); b = g.Bird(k); A = lambda n, s, bone="body": b.add(n, grounded(s), SLUDGE, bone)
    A("skirt", pool(at(298, 470), 146 * Q, 124 * Q, 40 * Q, 8, 0.12, TURN, 0.4)); A("roll", pool(at(296, 426), 112 * Q, 104 * Q, 38 * Q, 6, 0.07, TURN, 1.7)); A("roll2", pool(at(352, 398, -0.04), 62 * Q, 70 * Q, 30 * Q, 5, 0.07, TURN, 0.9))
    A("heap", tube([at(292, 425), at(282, 370), at(268, 312), at(256, 262)], [100 * Q, 91 * Q, 80 * Q, 68 * Q], seg=36, per=8)); A("shoulder", tube([at(348, 392, -0.03), at(330, 330, -0.02), at(292, 262, 0.0)], [60 * Q, 60 * Q, 46 * Q], seg=26))
    A("head", ell(at(244, 246, 0.035), (76 * Q, 76 * Q, 43 * Q), sub=5)); A("lip", tube([at(170, 282, 0.12), at(212, 291, 0.152), at(262, 283, 0.12)], [15 * Q, 17 * Q, 14 * Q], seg=18))
    A("chin", tube([at(178, 292, 0.105), at(170, 340, 0.13), at(186, 376, 0.15), at(220, 386, 0.16), at(252, 370, 0.145), at(266, 332, 0.12), at(264, 292, 0.105)], [10 * Q, 14 * Q, 16 * Q, 17 * Q, 16 * Q, 14 * Q, 10 * Q], seg=18, per=8)); A("drip", tube([at(214, 386, 0.166), at(219, 402, 0.17), at(221, 411, 0.17)], [11 * Q, 8 * Q, 6.5 * Q], seg=14))
    A("armR", tube([at(318, 332, 0.06), at(352, 360, 0.1), at(348, 402, 0.15), at(306, 420, 0.19)], [43 * Q, 42 * Q, 36 * Q, 30 * Q], seg=24, per=8), "armR"); blunt(b, "fingerR", at(302, 418, 0.195), (at(264, 394, 0.215), at(254, 426, 0.24), at(300, 444, 0.235)), 14.5 * Q, "armR")
    A("armL", tube([at(196, 338, 0.02), at(168, 356, 0.06), at(146, 384, 0.115), at(126, 395, 0.145)], [34 * Q, 36 * Q, 32 * Q, 27 * Q], seg=24, per=8), "armL"); blunt(b, "fingerL", at(124, 394, 0.145), (at(94, 368, 0.155), at(82, 404, 0.17), at(118, 418, 0.195)), 14.5 * Q, "armL")
    b.paint(lambda P: 0.5 * smoothstep(0.13, 0.0, P[:, 2]) + 0.4 * smoothstep(0.02, -0.13, P @ B.N), DARK); b.paint(lambda P: 0.7 * np.exp(-((B.back(P)[0] - np.array([232, 222])) ** 2).sum(1) / 1100) * (P @ B.N > -0.02), LIGHT, on=["head"])
    R = [[(222, 212), (262, 206), (300, 222)], [(268, 268), (300, 262), (326, 276)], [(286, 306), (322, 312), (352, 306)], [(168, 268), (182, 262), (200, 268)], [(302, 352), (330, 340), (366, 352)], [(320, 384), (346, 376), (380, 384)], [(120, 366), (138, 384), (134, 410)], [(150, 352), (166, 372), (160, 396)], [(180, 428), (222, 420), (262, 432)], [(330, 424), (372, 412), (412, 424)], [(160, 470), (214, 458), (270, 470), (300, 462)], [(326, 470), (372, 456), (430, 462)], [(240, 446), (270, 452), (300, 446)]]
    b.paint(ripples(B, [[(255 + (x - 255) * 0.86, y) for x, y in l] for l in R]), RIPPLE); tree = b.skin(0.0072, 4)
    n = unit(*(B.N * 1.0 - B.E * 0.18 + np.array([0, 0, 0.05]))); p = np.array(tree.ray_cast(Vector(at(219, 334, 0.6)), Vector(-B.N))[0]); O = [(-0.86, 0.98), (0, 1.0), (0.9, 0.98), (0.98, 0.2), (0.8, -0.5), (0.42, -0.92), (-0.1, -1.0), (-0.6, -0.8), (-0.94, -0.3), (-1.0, 0.4)]
    def mouth(u, v):
        c = np.tile(srgb(MAW), (len(u), 1)); m = smoothstep(0.05, -0.05, np.hypot((u - 0.02) / 0.74, (v + 0.52) / 0.74) - 1)[:, None]; t = srgb(TONGUE)[None] * (1 - 0.35 * np.exp(-((u - 0.02) / 0.07) ** 2))[:, None]; return c * (1 - m) + t * m
    C.patch(k, tree, p, n, (0.083, 0.094), O, mouth, eps=0.005, rings=40, segs=120)
    b.build(voxel=0.0072, smooth=6, band=0.004, wband=0.04)
    V, F, _ = k.surfaces[k.name]; tree = BVHTree.FromPolygons(V.tolist(), F); E = []
    for x, y, s in ((259, 246, 0.3), (179, 243, -0.62)):
        m = unit(*(B.N + B.E * s + np.array([0, 0, 0.12]))); E.append((np.array(tree.ray_cast(Vector(at(x, y, 0.03) + m * 0.5), Vector(-m))[0]), m))
    EYE = [(math.cos(a), math.sin(a)) for a in np.linspace(0, 2 * math.pi, 28, endpoint=False)]
    def look(u, v):
        c = np.tile(srgb("#F6F5F8"), (len(u), 1)); c[np.hypot((u + 0.12) / 0.17, (v - 0.0) / 0.17) < 1] = srgb(INK); return c
    D.eyes5(b, k.name, E, (0.034, 0.036), EYE, look, SLUDGE, INK, rim=INK, rimwide=1.1, cut=(0.2, 0.45), shut=0.9, lw=0.16)
    k.export(out)


if __name__ == "__main__":
    grimer(*args())
