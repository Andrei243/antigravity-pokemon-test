# Medicham (No. 308) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/medicham.py -- <the export's Medicham.glb> <out.glb>
# From its two pictures: a dancer in balloons, held in the air by its own thinking. Two great pink breeches of different
# heights with a needle of a foot under each, a waist one could close a hand on, arms like bent wire, one hand laid to
# its brow and the other offered. The female's bulb is the smaller. In the picture's pixels (560) on latias.py's Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
SKIN, SKINDK, PINK, PINKLT, PINKDK, GOLD, WHITE, INK = "#E8E4E8", "#AAA2B4", "#E04878", "#F48CAA", "#A02650", "#F6D468", "#FCFCFA", "#17131A"
B = L_.Short(290, 548, 0.00182, 0.92); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def medicham(src, out, female=False):
    k = Kit(src, coat="skin"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=SKIN: b.add(n, s, c, bone); T = lambda L, R, sg=28: tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=9); J = lambda n, s, bone, c, m="skin": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    A("face", ell(at(296, 230, 0.004), (45 * Q, 43 * Q, 46 * Q), sub=5), "head"); A("cap", ell(at(302, 206, 0.0), (52 * Q, 50 * Q, 44 * Q), sub=5), "head", PINK); A("bunL", ell(at(238, 214, -0.02), (25 * Q, 19 * Q, 21 * Q), sub=4), "head", PINK); A("bunR", ell(at(364, 222, 0.0), (22 * Q, 19 * Q, 29 * Q), sub=4), "head", PINK)
    s = 0.8 if female else 1.0; J("bulb", T([(308, 166, 0.0), (312, 166 - 22 * s, 0.0), (320, 166 - 50 * s, 0.0), (324, 166 - 70 * s, 0.0)], [11, 14 * s ** 0.5, 26 * s, 25 * s], 30), "head", PINK)
    A("neck", T([(296, 262, 0.0), (295, 296, 0.0), (293, 326, 0.0), (290, 366, 0.0)], [11, 12, 20, 32], 26))
    A("pantL", T([(266, 356, 0.0), (258, 410, 0.0), (256, 452, 0.0)], [44, 66, 66], 44), "legL", PINK); A("pantLl", ell(at(256, 446, 0.0), (70 * Q, 67 * Q, 73 * Q), sub=5), "legL", PINK); A("pantR", ell(at(350, 408, 0.045), (63 * Q, 62 * Q, 70 * Q), sub=5), "legR", PINK); A("pantRr", T([(316, 358, 0.02), (344, 396, 0.045)], [34, 58], 36), "legR", PINK)
    A("footL", T([(286, 500, 0.0), (288, 526, 0.0), (284, 546, 0.004)], [15, 9.5, 5], 18), "legL"); A("footR", T([(338, 462, 0.045), (340, 484, 0.045), (339, 502, 0.05)], [15, 10, 5], 18), "legR")
    A("armR", T([(300, 300, 0.01), (346, 270, 0.04), (394, 230, 0.06), (366, 196, 0.075), (340, 178, 0.085)], [8.5, 8, 9.5, 12, 14], 18), "armR"); A("armL", T([(290, 302, 0.01), (242, 310, 0.04), (206, 270, 0.06), (184, 262, 0.066)], [8.5, 8, 12, 14], 18), "armL")
    for t, p, d, FG in (("R", (328, 184), 0.09, ((302, 186), (310, 200), (322, 210), (326, 160))), ("L", (176, 262), 0.068, ((148, 260), (152, 276), (166, 282), (160, 252)))):
        for i, (x, y) in enumerate(FG):
            A(f"finger{t}{i}", T([(*p, d), ((p[0] + x) / 2, (p[1] + y) / 2 - 2, d + 0.008), (x, y, d + 0.004)], [12, 8, 6.5], 16), "arm" + t)
    J("sash", T([(254, 334, 0.045), (268, 366, 0.085), (289, 396, 0.095), (314, 366, 0.105), (346, 344, 0.082)], [9, 11, 10, 11, 9], 18), "body", GOLD, "cloth"); J("sashb", T([(346, 344, 0.082), (362, 344, 0.02), (334, 340, -0.048), (284, 338, -0.066), (244, 338, -0.03), (254, 334, 0.045)], [9, 9, 9, 9, 9, 9], 18), "body", GOLD, "cloth"); J("lips", ell(at(291, 266, 0.076), (14 * Q, 9 * Q, 8 * Q)), "head", PINK)
    X = lambda P: B.back(P)[0]; dep = lambda P: P @ N; poly = lambda O, front=0.0, soft=1.3: (lambda P: smoothstep(soft, -soft, U.apart(X(P), O)) * (P @ N > front))
    HD = ["face", "cap", "bun"]; rim = lambda P: 226 - 10 * np.cos((X(P)[:, 0] - 292) / 15) * (dep(P) > 0); b.paint(lambda P: smoothstep(1.3, -1.3, X(P)[:, 1] - rim(P)), PINK, on=HD); b.paint(lambda P: smoothstep(-1.3, 1.3, X(P)[:, 1] - rim(P)) * (np.abs(X(P)[:, 0] - 298) < 46), SKIN, on=["face", "cap"])
    b.paint(lambda P: 0.45 * smoothstep(440, 520, X(P)[:, 1]) + 0.35 * smoothstep(0.0, -0.12, dep(P)), PINKDK, on=["pant"]); b.paint(lambda P: 0.5 * np.exp(-((X(P)[:, 0] - 246) / 22) ** 2 - ((X(P)[:, 1] - 396) / 16) ** 2) * (dep(P) > 0.05), PINKLT, on=["pantL"]); b.paint(lambda P: 0.45 * smoothstep(0.0, -0.08, dep(P)), PINKDK, on=["cap", "bun"])
    from mathutils import Vector
    tree = b.skin(0.007, 4); on = lambda x, y: (lambda h: 0.0 if h is None else 0.6 - (Vector(at(x, y, 0.6)) - h).length)(tree.ray_cast(Vector(at(x, y, 0.6)), Vector(-N))[0]); Z = sibling("zekrom"); Z.B, Z.Q, Z.at = B, Q, at
    from sculptkit import unit as un
    def dot(n, x, y, r, dr, bone, ry=None):
        n_ = un(*dr); h = np.array(tree.ray_cast(Vector(np.array(at(x, y, 0.0)) + n_ * 0.4), Vector(-n_))[0]); b.paint(lambda P: smoothstep(r * Q + 0.0016, r * Q - 0.0016, np.linalg.norm((P - h) * [1, 1, r / (ry or r)], axis=1)), GOLD)
    dot("a", 272, 205, 8, N * 0.95 - E * 0.3 + UP * 0.2, "head"); dot("b", 291, 218, 8, N + UP * 0.1, "head"); dot("c", 315, 208, 8, N * 0.97 + E * 0.2 + UP * 0.2, "head"); dot("d", 368, 432, 22, N * 0.95 + E * 0.3 - UP * 0.1, "legR"); dot("e", 214, 456, 24, N * 0.6 - E * 0.8, "legL")
    b.build(voxel=0.0062, smooth=4, band=0.003, wband=0.026)
    a = np.linspace(0, 2 * math.pi, 21)[:-1]; EYE = [(math.cos(t), min(math.sin(t), 0.55 + 0.45 * math.cos(t))) for t in a]
    def look(u, v):
        c = np.tile(srgb(WHITE), (len(u), 1)); c[np.hypot(u + 0.02, v - 0.05) < 0.56] = srgb(INK); c[np.hypot(u + 0.22, v - 0.26) < 0.16] = srgb(WHITE); return c
    L_.eyes(b, k, B, [(at(318, 243, 0.0), N * 0.92 + E * 0.38), (at(272, 243, 0.0), N * 0.92 - E * 0.38)], (0.0265, 0.0235), EYE, look, SKIN, rimwide=1.1, cut=(0.2, 0.5), shut=0.9, lw=0.22); k.export(out)


if __name__ == "__main__":
    medicham(*args())
