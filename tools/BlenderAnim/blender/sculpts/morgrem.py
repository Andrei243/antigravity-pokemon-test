# Morgrem (No. 860) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/morgrem.py -- <the export's Morgrem.glb> <out.glb>
# From its two pictures: an imp that means every bit of it. A nose like a stiletto pointed at the sky, one white eye out from under a curtain of
# ink-blue hair, bat's ears lined in red, a fang, magenta skin over green legs, claws all at the ready and a barbed tail.
# In the picture's pixels (560) on latias.py's shortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
SKIN, SKINLT, SKINDK, HAIR, HAIRLT, GREEN, GREENLT, GREENDK, LINING, MOUTH, WHITE, SLIT, INK = "#E03078", "#F478A8", "#9A1E54", "#46407A", "#6C66A8", "#22C884", "#7CE8B4", "#148058", "#F0484E", "#322C58", "#FAFAF6", "#D8342E", "#17131A"
B = L_.Short(280, 546, 0.00190, 0.88); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def soft(P, n=2):
    """An outline with its corners rounded off."""
    P = [np.array(p, float) for p in P]
    for _ in range(n): P = [q for a, c in zip(P, P[1:] + P[:1]) for q in (a * 0.75 + c * 0.25, a * 0.25 + c * 0.75)]
    return [tuple(p) for p in P]


def strk(P, pts, w, soft=1.1):
    """How much of a drawn line lies on each point of the picture."""
    m = np.full(len(P), 1e9)
    for a, c in zip(pts, pts[1:]): a, c = np.array(a, float), np.array(c, float); f = np.clip(((P - a) @ (c - a)) / ((c - a) @ (c - a)), 0, 1); m = np.minimum(m, np.linalg.norm(P - a - f[:, None] * (c - a), axis=1))
    return smoothstep(soft, -soft, m - w)


def morgrem(src, out):
    k = Kit(src, coat="skin"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=SKIN: b.add(n, s, c, bone); T = lambda L, R, sg=28: tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=9); J = lambda n, s, bone, c, m="skin": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    A("head", ell(at(272, 236, 0.02), (57 * Q, 52 * Q, 54 * Q), sub=6), "head"); A("chin", ell(at(270, 270, 0.05), (42 * Q, 34 * Q, 24 * Q), sub=5), "head"); A("nose", T([(258, 252, 0.10), (236, 236, 0.155), (224, 206, 0.18), (212, 158, 0.18)], [25, 22, 14, 1.2], 30), "head"); A("trunk", T([(290, 300, 0.0), (290, 334, 0.0), (290, 372, 0.0), (292, 400, 0.0)], [18, 36, 29, 27], 34))
    for w, L, r in ((1, [(318, 250, 0.0), (358, 236, 0.0), (376, 196, 0.0), (350, 122, 0.0)], (16, 36, 34, 1.2)), (-1, [(228, 262, -0.01), (178, 264, -0.02), (156, 236, -0.02), (142, 186, -0.02)], (14, 34, 27, 1.2))):
        G = np.array([at(*p) for p in L]); V, F = tube([p for p in G], [q * Q for q in r], seg=26, per=9); V = np.array(V); o = np.array(at(L[1][0], L[1][1], L[1][2])); V = V - N * ((V - o) @ N)[:, None] * 0.62; J(f"ear{w}", (V, F), "head", SKIN, "skin"); V, F = tube([p + N * 0.020 for p in (G[0] * 0.4 + G[1] * 0.6, G[1] * 0.75 + G[2] * 0.25, G[2] * 0.85 + G[3] * 0.15, G[2] * 0.5 + G[3] * 0.5)], [6 * Q, 21 * Q, 17 * Q, 1 * Q], seg=20, per=8); V = np.array(V); V = V - N * ((V - o - N * 0.020) @ N)[:, None] * 0.75; J(f"earin{w}", (V, F), "head", LINING, "skin")
    # the hair: a cap, a curtain over one eye, locks down the back
    J("cap", ell(at(276, 218, -0.012), (63 * Q, 60 * Q, 54 * Q), sub=6), "head", HAIR, "fur")
    for i, (L, R) in enumerate((([(270, 176, 0.075), (232, 206, 0.105), (214, 262, 0.100), (214, 316, 0.095), (226, 344, 0.09), (218, 356, 0.09)], (12, 24, 23, 17, 9, 1)), ([(280, 172, 0.08), (312, 184, 0.09), (330, 214, 0.07), (334, 250, 0.055)], (10, 20, 16, 2)), ([(246, 180, 0.06), (212, 216, 0.05), (200, 270, 0.045), (204, 318, 0.04)], (12, 20, 18, 1)), ([(324, 230, -0.02), (344, 290, -0.02), (352, 340, -0.02), (362, 374, -0.02)], (20, 24, 17, 1)), ([(312, 250, -0.05), (326, 310, -0.06), (330, 360, -0.06), (344, 368, -0.06)], (26, 28, 15, 1)), ([(276, 240, -0.075), (278, 310, -0.085), (276, 370, -0.085), (268, 416, -0.08)], (40, 42, 28, 1)), ([(240, 250, -0.055), (238, 320, -0.06), (246, 380, -0.055), (244, 432, -0.05)], (30, 30, 16, 1)))): J(f"lock{i}", T(L, R, 24), "head", HAIR, "fur")
    # a grin with a fang in it
    J("fang", T([(300, 256, 0.110), (299, 270, 0.122), (296, 292, 0.118)], [8, 7, 0.9], 18), "head", WHITE, "shell")
    # arms
    A("armL", T([(258, 330, 0.0), (236, 366, 0.02), (206, 392, 0.05), (164, 396, 0.08), (134, 384, 0.10)], [15, 13, 14, 16, 15], 24), "armL"); A("armR", T([(322, 330, 0.0), (344, 368, 0.02), (376, 408, 0.05), (414, 430, 0.075), (436, 446, 0.085)], [15, 12, 12, 15, 14], 24), "armR")
    for i, (L, bn) in enumerate((([(130, 380, 0.10), (108, 362, 0.115), (92, 366, 0.12)], "armL"), ([(134, 378, 0.105), (118, 352, 0.125), (112, 336, 0.125)], "armL"), ([(142, 378, 0.10), (138, 350, 0.12), (150, 328, 0.12)], "armL"), ([(150, 384, 0.085), (166, 366, 0.10), (164, 348, 0.10)], "armL"), ([(438, 448, 0.09), (464, 476, 0.10), (466, 526, 0.095)], "armR"), ([(434, 452, 0.10), (446, 484, 0.12), (440, 526, 0.115)], "armR"), ([(426, 450, 0.10), (424, 484, 0.12), (412, 512, 0.115)], "armR"))): A(f"finger{i}", T(L, [9.5, 9, 2.2], 16), bn)
    # legs and feet
    for t, L, fx, fy, d, dr in (("L", [(276, 398, 0.0), (254, 430, 0.02), (240, 466, 0.02), (234, 512, 0.02)], 216, 526, 0.04, -1), ("R", [(308, 398, 0.0), (330, 434, 0.02), (334, 470, 0.0), (328, 508, 0.0)], 352, 516, 0.03, 1)): A("leg" + t, T(L, [26, 20, 14, 15], 26), "leg" + t, GREEN); A("foot" + t, T([(L[3][0], fy - 8, d - 0.01), (fx, fy, d + 0.01)], [19, 18], 24), "leg" + t, GREEN); [A(f"toe{t}{i}", T([(fx, fy + 2, d + 0.01 + 0.012 * i), (fx + 22 * dr, fy + 6 + 2 * i, d + 0.03 + 0.024 * i), (fx + 46 * dr, fy + 9 + 3 * i, d + 0.04 + 0.034 * i)], [10, 9, 2.4], 16), "leg" + t, GREEN) for i in (-1, 0, 1)]
    J("tail", T([(284, 396, -0.05), (262, 440, -0.08), (222, 478, -0.09), (170, 492, -0.09), (128, 490, -0.09), (92, 480, -0.09)], [8, 11, 14, 15, 10, 0.9], 24), "tail", HAIR, "skin"); [J(f"barb{i}", T(L, [11, 10, 8, 0.9], 20), "tail", HAIR, "skin") for i, L in enumerate(([(180, 492, -0.09), (176, 462, -0.09), (150, 438, -0.09), (128, 448, -0.09)], [(180, 492, -0.09), (180, 460, -0.09), (200, 434, -0.09), (226, 444, -0.09)]))]
    X = lambda P: B.back(P)[0]; dep = lambda P: P @ N; poly = lambda O, front=0.0, soft=1.3: (lambda P: smoothstep(soft, -soft, U.apart(X(P), O)) * (P @ N > front))
    P2 = lambda O, z=0.0: poly(O, z); b.paint(lambda P: smoothstep(-1.4, 1.4, X(P)[:, 1] - 368 - 0.95 * np.abs(X(P)[:, 0] - 290) * (P @ N > 0) + 14 * (P @ N <= 0)), GREEN, on=["trunk"]); b.paint(P2([(222, 262), (254, 268), (288, 260), (320, 236), (324, 252), (312, 276), (288, 296), (252, 299), (228, 288)]), LINING, on=["head", "chin", "nose"]); b.paint(P2([(232, 276), (260, 280), (290, 270), (312, 256), (300, 280), (282, 291), (254, 294), (236, 286)]), MOUTH, on=["head", "chin"]); b.paint(P2([(230, 208), (238, 222), (234, 234), (226, 230), (226, 218)], 0.05), LINING, on=["nose"])
    b.build(voxel=0.0062, smooth=4, band=0.0026, wband=0.030)
    EYE = [(-0.98, 0.15), (-0.5, 0.55), (0.2, 0.75), (0.95, 0.6), (0.98, 0.0), (0.6, -0.6), (0.0, -0.8), (-0.6, -0.55)]
    def look(u, v):
        c = np.tile(srgb(WHITE), (len(u), 1)); c[np.hypot((u + 0.15) / 0.15, (v + 0.1) / 0.46) < 1] = srgb(SLIT); return c
    L_.eyes(b, k, B, [(at(296, 224, 0.10), N * 0.92 + E * 0.38)], (0.042, 0.033), EYE, look, SKIN, rimwide=1.05, cut=(0.15, 0.2), shut=0.9, lw=0.2); k.export(out)


if __name__ == "__main__":
    morgrem(*args())
