# Calyrex, Shadow Rider, sculpted again from nothing, from its two pictures: a black steed with a violet mane that streams
# in long waves, a pale forelock and tail, violet shins over hooves that float apart from them, and Calyrex on its back
# (calyrexice.py's seat).
#   blender --background --factory-startup --python sculpts/calyrexshadow.py -- <the export's Calyrex-Shadow.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
MAIN, COATLT, COATDK, MANE, MANELT, MANEDK, LILAC, LILACDK, HOOF, WHITE, INK = "#34363A", "#50545A", "#1E2024", "#5A48B0", "#8A78DC", "#3A2C80", "#CDB8E8", "#9C86C8", "#6A56C4", "#FAF8FE", "#17131A"
B = L_.Short(270, 535, 0.00186, 0.86); Q = B.q; at = lambda x, y, d: B.at(560 - x, y, d); E = -unit(*B.E); N = B.N; UP = np.array([0, 0, 1.0])


def calyrexshadow(src, out):
    k = Kit(src, coat="fur"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=MAIN: b.add(n, s, c, bone); T = lambda L, R, sg=28: tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=9); J = lambda n, s, bone, c, m="skin": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    X = lambda P: B.back(P)[0] * np.array([-1.0, 1.0]) + np.array([560.0, 0.0]); P2 = lambda O, soft=1.2: (lambda P: smoothstep(soft, -soft, U.apart(X(P), O)))
    def plate(n, O, z, bone, col, th=0.012, m="metal", lean=None):
        """A plate in the picture's plane, thick in its middle; z a depth, or a rule of X and Y."""
        O = np.array(O, float); c = O.mean(0); d = z if callable(z) else (lambda x, y: z); R = []
        for f, e in ((1.0, 0.0022), (0.55, th)):
            for x, y in c + (O - c) * f: R += [np.array(at(x, y, d(x, y))) + N * e, np.array(at(x, y, d(x, y))) - N * e]
        J(n, hull(R, merge=4), bone, col, m)
    def tuft(n, x, y, u, v, d, r, bone, col, e=0.0): J(n, T([(x, y, d), ((x + u) / 2 + 2, (y + v) / 2, d + 0.010 + e / 2), (u, v, d + e)], [r, r * 0.72, 0.9], 13), bone, col, "fur")
    def flat(n, L, R, bone, col, f=0.35, m="metal", sg=18):
        P = [at(*p) for p in L]; S = np.array(C.spline(P, per=14)); V, F = tube(P, [r * Q for r in R], seg=sg, per=9); V = np.array(V); i = np.argmin(((V[:, None] - S[None]) ** 2).sum(2), 1); o = (V - S[i]) @ N; J(n, (V - np.outer(o * (1 - f), N), F), bone, col, m)
    A("body", T([(186, 300, 0.0), (240, 304, 0.0), (300, 290, 0.0), (330, 276, 0.0)], [58, 54, 60, 54], 42)); M_ = lambda L: [(640 - p[0], *p[1:]) for p in L]; A("neck", T([(320, 270, 0.0), (338, 206, 0.0), (350, 150, 0.0), (358, 116, 0.0)], [56, 42, 33, 28], 34), "head"); A("skull", T(M_([(280, 108, 0.0), (256, 124, 0.0), (244, 142, 0.0)]), [33, 27, 20], 28), "head"); A("snout", T(M_([(250, 134, 0.0), (232, 166, 0.0), (224, 184, 0.0)]), [23, 17, 14], 26), "head")
    for s in (1, -1): J(f"ear{s}", T(M_([(276, 90, 0.034 * s), (276, 66, 0.044 * s), (270, 44, 0.044 * s)]), [11, 11, 0.9], 20), "head", COATDK, "fur"); J(f"nostril{s}", ell(at(416, 184, 0.022 * s), (4 * Q, 4 * Q, 5 * Q), sub=3), "head", COATDK)
    # the legs, violet from the shin, the hooves apart from them
    for t, L, R, bn, hf in (("L", [(306, 330, 0.055), (326, 400, 0.070), (344, 448, 0.072), (362, 484, 0.072)], [44, 24, 17, 18], "legL", (376, 526)), ("R", [(336, 316, -0.055), (396, 344, -0.070), (430, 366, -0.070), (408, 414, -0.070)], [40, 24, 17, 15], "legR", (384, 434)), ("hL", [(186, 316, 0.060), (182, 392, 0.076), (184, 432, 0.076), (184, 474, 0.076)], [52, 28, 18, 18], "hindL", (194, 504)), ("hR", [(214, 322, -0.060), (232, 390, -0.076), (246, 420, -0.076), (272, 452, -0.076)], [46, 26, 17, 16], "hindR", (276, 482))):
        A("limb" + t, T(L, R, 26), bn); x, y = hf; d = L[-1][2]; v = np.array([x - L[-1][0], y - L[-1][1]]) / max(1.0, np.hypot(x - L[-1][0], y - L[-1][1])); J("hoof" + t, lathe(at(x, y - 14, d), -UP, [(0, 0.0), (15 * Q, 0.0), (21 * Q, 8 * Q), (24 * Q, 22 * Q), (21 * Q, 27 * Q), (0, 27 * Q)], seg=28), bn, HOOF, "shell")
        if t in ("hL", "hR"):
            for i, (dy, ln) in enumerate(((0, 1.0), (12, 0.7))): J(f"wisp{t}{i}", T([(x - 6, y - 4 + dy, d), (x - 40 * ln, y - 16 + dy, d - 0.010), (x - 74 * ln, y - 4 + dy, d), (x - 110 * ln, y - 20 + dy, d - 0.008)], [11, 10, 7, 0.9], 16), bn, (HOOF, LILACDK)[i], "hair")
    # the mane: a crest down the neck, long locks streaming back in waves on both sides
    def wave(n, L, r, col=MANE, bone="head", tip=0.9): J(n, T(L, [r * 0.8] + [r] * (len(L) - 3) + [r * 0.62, tip], 18), bone, col, "hair")
    J("cap", T([(376, 92, 0.0), (346, 80, 0.0), (318, 100, 0.0), (300, 140, 0.0), (288, 190, 0.0)], [17, 35, 38, 34, 16], 32), "head", MANE, "hair")
    for i, L in enumerate(([(336, 108), (386, 140), (398, 176), (436, 196), (450, 236), (488, 262), (506, 298)], [(344, 130), (378, 176), (384, 216), (420, 240), (430, 278), (468, 300), (494, 326)], [(340, 156), (366, 206), (362, 244), (388, 272), (386, 304), (410, 330)], [(330, 140), (350, 190), (342, 230), (358, 262), (350, 296)])): [wave(f"stream{i}{e}", [(332 - (x - 330) * 0.52, y, e * (0.050 + 0.0045 * i + 0.075 * min(1, (y - 105) / 110))) for x, y in L], (17, 16, 14, 13)[i], MANE if i != 1 else "#6654C0") for e in (1, -1)]
    for i, (L, d) in enumerate((([(294, 98), (262, 160), (268, 210), (246, 252), (250, 296), (232, 336), (236, 372)], 0.082), ([(286, 100), (246, 156), (240, 208), (212, 244), (214, 286), (190, 322), (186, 352)], 0.074), ([(300, 116), (280, 190), (286, 238), (270, 280), (274, 320), (258, 356)], 0.094), ([(300, 104), (316, 170), (304, 220), (320, 262), (308, 306), (320, 340)], 0.096))): wave(f"fall{i}", [(612 - x, y, d + (0.022 if y > 220 else 0.0) * min(1, (y - 220) / 60)) for x, y in L], (16, 14, 15, 14)[i], MANE if i % 2 == 0 else "#6654C0"); wave(f"fallb{i}", [(608 - x, y, -d - (0.018 if y > 220 else 0.0)) for x, y in L], (16, 14, 15, 14)[i], MANE if i % 2 else MANEDK)
    wave("fore0", M_([(292, 78, 0.024), (262, 86, 0.044), (244, 118, 0.052), (250, 150, 0.056), (236, 178, 0.058), (246, 208, 0.056)]), 14, LILAC); wave("fore1", M_([(284, 80, 0.0), (254, 94, 0.016), (236, 128, 0.024), (238, 160, 0.030), (226, 186, 0.034)]), 12, LILAC); wave("brow", M_([(258, 116, 0.050), (276, 122, 0.064), (296, 118, 0.070), (312, 122, 0.066)]), 4.5, LILAC)
    # the tail
    wave("tail0", [(150, 274, 0.0), (120, 282, 0.0), (104, 312, 0.0), (112, 344, 0.0), (82, 368, 0.0), (76, 394, 0.0), (48, 408, 0.0)], 21, LILAC, "tail"); wave("tail1", [(150, 280, 0.02), (130, 312, 0.022), (130, 346, 0.022), (104, 372, 0.022), (100, 396, 0.02)], 15, LILACDK, "tail")
    ci = sibling("calyrexice"); ci.seat(k, b, at(196, 240, 0.0), 0.54)
    for s in (1, -1): J(f"riderleg{s}", T([(200, 252, 0.05 * s), (202, 276, 0.108 * s), (210, 314, 0.118 * s), (214, 334, 0.118 * s)], [8, 8, 7, 5], 18), "body", "#FAF8F4", "fur")
    ci.reins(b, T, [(402, 170, 0.040), (366, 206, 0.090), (312, 236, 0.122), (250, 240, 0.100), (206, 232, 0.02)])
    for t, y, s in (("L", 430, 0.4), ("R", 366, -0.4), ("hL", 428, 0.0), ("hR", 424, 0.3)): b.paint(lambda P, y=y, s=s: smoothstep(-1.5, 1.5, X(P)[:, 1] - y - 13 * np.abs(((X(P)[:, 0] / 22) % 1) * 2 - 1)), MANE, on=["limb" + t])
    b.paint(lambda P: 0.45 * smoothstep(320, 354, X(P)[:, 1]), COATDK, on=["body"]); b.paint(lambda P: 0.35 * smoothstep(262, 232, X(P)[:, 1]) * (X(P)[:, 1] > 200), COATLT, on=["body"])
    b.build(voxel=0.0086, smooth=4, band=0.0032, wband=0.036)
    EYE = [(-1.0, -0.35), (-0.3, 0.3), (0.5, 0.55), (1.0, 0.4), (0.5, -0.4), (-0.3, -0.6)]
    def look(u, v):
        c = np.tile(srgb(WHITE), (len(u), 1)); c[np.hypot((u + 0.05) / 0.34, v / 0.6) < 1] = srgb("#8A6EE0"); return c
    L_.eyes(b, k, B, [(at(378, 122, 0.0), N * 0.93 + E * 0.36), (at(378, 122, 0.0), -N * 0.93 + E * 0.36)], (0.031, 0.021), EYE, look, "#6654C0", rimwide=1.1, cut=(0.15, 0.3), shut=0.95, lw=0.22); k.export(out)


if __name__ == "__main__":
    calyrexshadow(*args())
