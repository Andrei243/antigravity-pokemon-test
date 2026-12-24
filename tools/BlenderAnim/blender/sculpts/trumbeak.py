# Trumbeak (No. 732) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/trumbeak.py -- <the export's Trumbeak.glb> <out.glb>
# From its two pictures: a woodpecker in the middle of an argument. A long hot bill going from ember to soot, a crest streaming back, a
# red scarf cut in points over a grey bib, one wing flung forward to show its white side. In the picture's pixels (560) on
# latias.py's shortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
BLACK, BLACKLT, BLACKDK, WHITE, WHITEDK, ORANGE, ORANGELT, RED, REDDK, GREY, LEG, LEGDK, BLUE, INK = "#4A4A4E", "#74747A", "#2E2E32", "#F6F6F6", "#C4C4CC", "#EE8A40", "#F8B47C", "#DE4C34", "#9C2A1A", "#A6A6AA", "#7E9CB0", "#506C80", "#48A8D8", "#17131A"
B = L_.Short(310, 548, 0.0020, 0.80); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def soft(P, n=2):
    """An outline with its corners rounded off."""
    P = [np.array(p, float) for p in P]
    for _ in range(n): P = [q for a, c in zip(P, P[1:] + P[:1]) for q in (a * 0.75 + c * 0.25, a * 0.25 + c * 0.75)]
    return [tuple(p) for p in P]


def trumbeak(src, out):
    k = Kit(src, coat="fur"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=BLACK: b.add(n, s, c, bone); T = lambda L, R, sg=28: tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=9); J = lambda n, s, bone, c, m="skin": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    A("head", ell(at(296, 216, 0.0), (45 * Q, 42 * Q, 42 * Q), sub=5), "head", WHITE); A("neck", T([(296, 240, 0.0), (300, 290, 0.0), (312, 330, 0.0)], [28, 27, 42], 32), "head", WHITE); A("body", T([(312, 338, 0.0), (340, 384, 0.0), (376, 414, 0.0), (416, 412, 0.0), (450, 396, 0.0)], [42, 60, 60, 40, 18], 42))
    # the bill in its colours
    for i, (p, q, r0, r1, c) in enumerate((((272, 212), (218, 200), 28, 23, ORANGE), ((219, 200), (190, 194), 23, 19.5, ORANGELT), ((191, 194), (152, 187), 19.5, 14, RED), ((153, 187), (100, 180), 14, 0.9, BLACK))): J(f"bill{i}", T([(*p, 0.0), ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2, 0.0), (*q, 0.0)], [r0, (r0 + r1) / 2, r1], 28), "head", c, "shell")
    # crest
    for i, (L, R) in enumerate((([(292, 192, 0.0), (344, 184, 0.0), (410, 200, 0.0), (478, 230, 0.0)], [28, 34, 24, 0.9]), ([(312, 206, 0.012), (366, 216, 0.02), (430, 246, 0.016)], [30, 30, 0.9]), ([(318, 222, 0.014), (356, 244, 0.026), (390, 278, 0.018)], [24, 22, 0.9]), ([(322, 232, 0.0), (340, 254, 0.0), (354, 282, 0.0)], [20, 17, 0.9]), ([(312, 206, -0.02), (366, 214, -0.04), (424, 240, -0.035)], [30, 28, 0.9]), ([(262, 188, 0.0), (292, 178, 0.0), (330, 180, 0.0)], [3, 14, 26]))): J(f"crest{i}", T(L, R, 26), "head", BLACK, "fur")
    for i, a in enumerate(np.linspace(0, 2 * math.pi, 9)[:-1]): v = E * math.cos(a) + N * math.sin(a); g_ = np.cross(v, UP); o = np.array(at(301, 298, 0.0)); J(f"scarf{i}", hull([o + v * 25 * Q + g_ * w * Q + UP * z * Q for w, z in ((-14, 6), (14, 6), (0, 26), (-9, 22), (9, 22))] + [o + v * 32 * Q + UP * 2 * Q, o + v * 34 * Q - UP * (26 + 6 * (i % 2)) * Q], merge=2), "head", RED, "fur")
    # the near wing folded, the far one thrown forward
    A("wingRb", T([(340, 334, 0.085), (384, 372, 0.105), (424, 410, 0.095)], [36, 48, 38], 34), "wingR"); [J(f"prim{i}", T([(400, y - 10, z), (450, y + 4, z + 0.006), (u, v, z - 0.01)], [24, 17, 0.9], 20), "wingR", BLACK, "fur") for i, (y, z, u, v) in enumerate(((390, 0.10, 512, 378), (412, 0.095, 498, 398), (424, 0.08, 474, 416)))]
    pad(b, B, "wingL", [(280, 326), (250, 330), (214, 346), (178, 340), (140, 322), (106, 290), (82, 254), (68, 246), (64, 272), (78, 316), (96, 344), (66, 340), (38, 354), (46, 372), (90, 382), (116, 388), (90, 408), (78, 430), (100, 436), (136, 420), (158, 414), (150, 434), (164, 444), (186, 428), (206, 412), (240, 406), (236, 424), (246, 430), (262, 412), (274, 388), (282, 356)], lambda u, v: -0.06 - 0.00008 * (280 - u), WHITE, "wingL", thick=0.024); J("wingLb", T([(286, 330, -0.075), (246, 326, -0.083), (212, 340, -0.086), (174, 334, -0.09), (134, 312, -0.093), (98, 274, -0.096), (70, 244, -0.098)], [15, 9, 9, 9, 8, 7, 0.9], 18), "wingL", BLACK, "fur"); pad(b, B, "wingLc", [(280, 326), (214, 342), (140, 318), (82, 250), (70, 276), (100, 342), (50, 358), (120, 386), (92, 426), (164, 410), (168, 438), (212, 406), (274, 388)], lambda u, v: -0.080 - 0.00008 * (280 - u), BLACK, "wingL", thick=0.016)
    for i, (L, r) in enumerate((([(430, 388, -0.02), (466, 350, -0.03), (512, 314, -0.03)], 17), ([(434, 392, 0.0), (478, 364, 0.0), (524, 322, 0.0)], 17), ([(432, 396, -0.04), (476, 376, -0.05), (516, 346, -0.05)], 15))): J(f"tail{i}", T(L, [r, r * 0.95, 2], 20), "tail", BLACK, "fur")
    for t, L, d in (("L", [(324, 432, -0.03), (330, 462, -0.03), (346, 484, -0.03), (322, 512, -0.03)], -0.03), ("R", [(384, 434, 0.035), (384, 462, 0.035), (396, 488, 0.035), (366, 520, 0.035)], 0.035)):
        A("thigh" + t, T([(L[0][0] + 4, L[0][1] - 14, d), L[1]], [38, 20], 28), "leg" + t); J("shin" + t, T([(L[1][0] + 4, L[1][1] - 4, d), L[2], L[3]], [9, 8.5, 9], 18), "leg" + t, LEG, "scales"); x, y = L[3][:2]
        for i, (u, v, z) in enumerate(((-72, 14, 0.0), (-60, 24, 0.04), (-28, 28, 0.06), (30, 16, -0.02))): J(f"toe{t}{i}", T([(x, y, d), (x + u * 0.5, y + v * 0.45, d + z * 0.7), (x + u, y + v, d + z)], [9, 8, 1.2], 16), "leg" + t, LEG, "scales")
    X = lambda P: B.back(P)[0]; dep = lambda P: P @ N; poly = lambda O, front=0.0, soft=1.3: (lambda P: smoothstep(soft, -soft, U.apart(X(P), O)) * (P @ N > front))
    b.paint(lambda P: smoothstep(1.4, -1.4, X(P)[:, 1] - 386 + 8 * np.cos((X(P)[:, 0] - 300) / 9.0)) * smoothstep(1.4, -1.4, X(P)[:, 0] - 324 - 0.4 * (X(P)[:, 1] - 330)) * (X(P)[:, 1] > 300), GREY, on=["neck", "body"]); b.paint(lambda P: smoothstep(-1.3, 1.3, X(P)[:, 0] - 322 + 0.35 * (X(P)[:, 1] - 216)) * (X(P)[:, 1] < 300), BLACK, on=["head", "neck"]); b.paint(lambda P: smoothstep(-1.3, 1.3, X(P)[:, 0] - 312 - 0.45 * (X(P)[:, 1] - 300)) * (X(P)[:, 1] >= 300), BLACK, on=["neck"]); b.paint(lambda P: 0.35 * np.exp(-((X(P)[:, 0] - 386) / 34) ** 2 - ((X(P)[:, 1] - 350) / 18) ** 2), BLACKLT, on=["wingRb"])
    b.paint(poly([(274, 196), (300, 188), (322, 192), (320, 204), (296, 202), (278, 210)], -9), GREY, on=["head"])
    b.build(voxel=0.0066, smooth=4, band=0.003, wband=0.034)
    EYE = [(-0.85, 0.35), (0.0, 0.55), (0.75, 0.75), (0.98, 0.1), (0.7, -0.7), (0.0, -1.0), (-0.65, -0.72), (-0.95, -0.15)]
    def look(u, v):
        c = np.tile(srgb(BLUE), (len(u), 1)); c[np.hypot((u + 0.22) / 0.42, (v + 0.05) / 0.62) < 1] = srgb(INK); c[np.hypot(u + 0.42, v - 0.24) < 0.17] = srgb(WHITE); return c
    L_.eyes(b, k, B, [(at(296, 218, 0.0), N * 0.97 - E * 0.12), (at(296, 218, 0.0), -N * 0.97 - E * 0.12)], (0.037, 0.042), EYE, look, WHITE, rimwide=1.08, cut=(0.25, 0.35), shut=0.85, lw=0.2); k.export(out)


if __name__ == "__main__":
    trumbeak(*args())
