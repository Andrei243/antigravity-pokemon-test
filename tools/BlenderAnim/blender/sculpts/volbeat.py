# Volbeat (No. 313) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/volbeat.py -- <the export's Volbeat.glb> <out.glb>
# From its two pictures: a firefly with stage fright. A striped front and a black coat, a red hood blown wide round a worried
# face, its fists at its mouth, feelers in two loops and the lamp behind it lit all the same. In the picture's pixels
# (560) on latias.py's shortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
BLUE, BLUELT, BLUEDK, RED, REDDK, BLACK, BLACKLT, YELLOW, LAMP, WING, WHITE, INK = "#7E9AC6", "#AEC4E4", "#54709C", "#D8364C", "#961E34", "#34323A", "#5C5A66", "#F4CC4E", "#FFF0A0", "#D6E0F2", "#FAFAF8", "#17131A"
B = L_.Short(275, 548, 0.0019, 0.88); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def feeler(b, n, L, bands, bone, r=8.5):
    """A feeler through the points L, black where a band (its two ends along it) says."""
    P = [at(*p) for p in L]; V, F = outward(tube(P, [r * Q] * len(P), seg=18, per=12)); S = np.array(C.spline(P, per=12)); t = np.argmin(((V[:, None] - S[None]) ** 2).sum(2), 1) / (len(S) - 1); w = np.zeros(len(V))
    for a, c in bands:
        w = np.maximum(w, smoothstep(a - 0.008, a + 0.008, t) * smoothstep(c + 0.008, c - 0.008, t))
    b.add(n, (V, F), None, bone, tint=srgb(YELLOW) * (1 - w[:, None]) + srgb(BLACK) * w[:, None], fuse=False, surface="skin")


def volbeat(src, out):
    k = Kit(src, coat="shell"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=BLACK: b.add(n, s, c, bone); T = lambda L, R, sg=28: tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=9); J = lambda n, s, bone, c, m="skin": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    A("coat", ell(at(262, 428, -0.01), (66 * Q, 68 * Q, 86 * Q), sub=5)); A("front", T([(212, 366, 0.05), (198, 420, 0.06), (204, 470, 0.055)], [46, 58, 48], 36), c=BLUE); A("neck", T([(240, 370, 0.0), (262, 320, 0.0)], [48, 46], 30))
    A("face", ell(at(264, 284, 0.066), (82 * Q, 58 * Q, 58 * Q), rot=(0, 8, 0), sub=5), "head", BLUE); A("hood", ell(at(284, 292, -0.02), (92 * Q, 80 * Q, 68 * Q), rot=(0, 8, 0), sub=5), "head", RED)
    J("rim", T([(206, 338, 0.10), (182, 312, 0.085), (180, 276, 0.07), (202, 246, 0.06), (244, 230, 0.055), (300, 234, 0.055), (352, 254, 0.06), (378, 290, 0.075), (370, 330, 0.09), (330, 350, 0.115), (280, 346, 0.135), (234, 334, 0.145)], [5, 11, 14, 15, 15, 18, 24, 30, 33, 32, 21, 6], 26), "head", RED)
    J("nose", ell(at(224, 302, 0.150), (12 * Q, 9 * Q, 9 * Q)), "head", BLUEDK)
    # fists at its mouth, feet turned in, red cuffs
    for n, L, R, bn, cf in (("armR", [(262, 418, 0.06), (232, 410, 0.12), (226, 376, 0.15), (230, 350, 0.155)], [26, 25, 23, 9], "armR", ((228, 402, 0.125), 26)), ("armL", [(204, 384, 0.02), (174, 368, 0.05), (178, 344, 0.075), (188, 330, 0.08)], [22, 23, 20, 8], "armL", None), ("legR", [(258, 484, 0.05), (222, 502, 0.10), (200, 526, 0.12), (190, 544, 0.125)], [36, 32, 25, 8], "legR", ((226, 496, 0.09), 30)), ("legL", [(286, 494, -0.03), (276, 520, -0.02), (268, 544, -0.015)], [30, 24, 7], "legL", None)):
        A(n, T(L, R, 26), bn)
        if cf:
            c, r = cf; i = 1; d = unit(*(np.array(at(*L[2])) - np.array(at(*L[0])))); s = unit(*np.cross(d, UP * 0.3 + N)); t = np.cross(d, s); o = np.array(at(*c)); J("cuff" + n, tube([o + (s * math.cos(a) + t * math.sin(a)) * r * Q for a in np.linspace(0, 2 * math.pi, 22)], [9 * Q] * 22, seg=16, per=2), bn, RED)
    b.add("lamp", outward(ell(at(312, 482, -0.02), (32 * Q, 30 * Q, 27 * Q), sub=4)), YELLOW, "body", fuse=False, glow="#F4CC4E")
    for i, (O, d, bn) in enumerate((([(284, 372), (330, 372), (374, 402), (390, 450), (340, 438), (300, 410)], -0.02, "wingR"), ([(300, 358), (352, 352), (396, 376), (430, 408), (372, 408), (324, 388)], -0.05, "wingR"), ([(268, 376), (310, 384), (352, 420), (366, 462), (318, 446), (282, 412)], -0.135, "wingL"))):
        pad(b, B, f"wing{i}", O, lambda u, v, d=d: d - 0.0004 * (u - 290), WING, bn, thick=0.014)
    feeler(b, "feelerL", [(242, 246, 0.075), (222, 206, 0.08), (212, 168, 0.075), (228, 136, 0.07), (258, 142, 0.065), (260, 174, 0.07), (226, 190, 0.085), (194, 176, 0.09), (174, 152, 0.09)], ((0.70, 0.79), (0.89, 1.1)), "earL"); feeler(b, "feelerR", [(296, 252, 0.06), (302, 222, 0.06), (332, 198, 0.055), (374, 192, 0.05), (394, 208, 0.05), (376, 226, 0.055), (346, 214, 0.065), (334, 176, 0.07), (348, 124, 0.07)], ((0.71, 0.79), (0.88, 1.1)), "earR")
    X = lambda P: B.back(P)[0]; dep = lambda P: P @ N; poly = lambda O, front=0.0, soft=1.3: (lambda P: smoothstep(soft, -soft, U.apart(X(P), O)) * (P @ N > front))
    bd = lambda P: X(P)[:, 1] + 0.0016 * (X(P)[:, 0] - 200) ** 2 - 0.12 * (X(P)[:, 0] - 200); BO = ["front", "coat", "neck"]; fr = lambda P: smoothstep(1.4, -1.4, X(P)[:, 0] - 224 - 0.0010 * (X(P)[:, 1] - 420) ** 2 * -1 - 6) * (dep(P) > -0.05)
    b.paint(lambda P: fr(P), BLUE, on=BO); b.paint(lambda P: 1 - fr(P), BLACK, on=BO)
    for lo, hi in ((364, 410), (470, 508)):
        b.paint(lambda P, lo=lo, hi=hi: fr(P) * smoothstep(lo - 1.3, lo + 1.3, bd(P)) * smoothstep(hi + 1.3, hi - 1.3, bd(P)), YELLOW, on=BO)
    b.paint(lambda P: 0.5 * np.exp(-((X(P)[:, 0] - 262) / 34) ** 2 - ((X(P)[:, 1] - 248) / 10) ** 2) * (dep(P) > 0), BLUELT, on=["face"]); b.paint(lambda P: 0.45 * smoothstep(0.0, -0.1, dep(P)), REDDK, on=["hood"])
    from mathutils import Vector
    tree = b.skin(0.007, 4); on = lambda x, y: (lambda h: 0.0 if h is None else 0.6 - (Vector(at(x, y, 0.6)) - h).length)(tree.ray_cast(Vector(at(x, y, 0.6)), Vector(-N))[0]); Z = sibling("zekrom"); Z.B, Z.Q, Z.at = B, Q, at
    Z.seams(k, tree, [[(206, 326), (216, 322), (228, 328)]], 0.0, "head", 0.0028)
    b.build(voxel=0.0062, smooth=4, band=0.003, wband=0.03)
    EYE = [tuple(p[:2]) for p in C.spline([(x, y, 0) for x, y in ((-0.9, 0.75), (0.1, 0.75), (0.95, 0.1), (0.8, -0.65), (0.0, -0.85), (-0.8, -0.35))], per=3, closed=True)]
    def look(u, v):
        c = np.tile(srgb(WHITE), (len(u), 1)); q = np.hypot((u + 0.2) / 0.5, (v + 0.02) / 0.72); c[q < 1] = srgb(YELLOW); c[np.hypot((u + 0.2) / 0.13, (v + 0.02) / 0.4) < 1] = srgb(INK); return c
    L_.eyes(b, k, B, [(at(274, 304, 0.0), N * 0.98 + E * 0.02 - UP * 0.1), (at(214, 272, 0.0), N * 0.86 - E * 0.5)], (0.0405, 0.0285), EYE, look, BLUE, rimwide=1.08, cut=(0.2, 0.45), shut=0.9, lw=0.2); k.export(out)


if __name__ == "__main__":
    volbeat(*args())
