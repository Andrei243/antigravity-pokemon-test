# Grumpig (No. 326) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/grumpig.py -- <the export's Grumpig.glb> <out.glb>
# From its two pictures: a fat conjuror mid-step. A lilac pig in a black suit cut open to the belt, three black pearls to
# work its tricks with, great ears lined in pink and a tail like a dropped spring. In the picture's pixels (560) on
# latias.py's shortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
LILAC, LILACLT, LILACDK, SUIT, SUITLT, SUITDK, PINK, PINKDK, PEARL, WHITE, INK = "#D6BCDC", "#EEDCF0", "#9C7EA8", "#56545E", "#82808C", "#34323C", "#F0A0B0", "#C06C84", "#1C1A22", "#FAFAF8", "#17131A"
B = L_.Short(250, 548, 0.0018, 0.86); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def grumpig(src, out):
    k = Kit(src, coat="skin"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=LILAC: b.add(n, s, c, bone); T = lambda L, R, sg=28: tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=9); J = lambda n, s, bone, c, m="skin": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    A("belly", ell(at(236, 406, 0.0), (122 * Q, 112 * Q, 104 * Q), sub=5)); A("chest", T([(238, 380, 0.0), (240, 320, 0.0), (240, 266, 0.0)], [108, 88, 66], 44)); A("skull", ell(at(236, 202, 0.0), (70 * Q, 66 * Q, 62 * Q), sub=5), "head"); A("throat", T([(236, 210, 0.0), (240, 262, 0.0)], [62, 64], 36), "head"); A("muzzle", T([(206, 196, 0.05), (176, 190, 0.082)], [38, 26], 28), "head")
    A("thighR", ell(at(322, 430, 0.05), (74 * Q, 70 * Q, 70 * Q), sub=5), "legR", SUIT); A("thighL", ell(at(146, 436, 0.0), (56 * Q, 58 * Q, 66 * Q), sub=5), "legL", SUIT); A("footL", T([(208, 496, 0.02), (198, 528, 0.05), (182, 536, 0.07)], [34, 22, 14], 24), "legL", SUIT); A("footR", T([(352, 488, 0.05), (344, 512, 0.085), (320, 510, 0.11)], [32, 25, 18], 24), "legR", SUIT)
    A("armR", T([(312, 286, 0.05), (360, 310, 0.09), (342, 336, 0.14), (296, 328, 0.17)], [36, 38, 34, 25], 28), "armR", SUIT); A("handR", ell(at(276, 322, 0.18), (24 * Q, 21 * Q, 17 * Q)), "armR"); A("armL", T([(166, 270, 0.0), (116, 268, 0.02), (80, 294, 0.05)], [34, 32, 24], 28), "armL", SUIT); A("handL", ell(at(66, 314, 0.06), (24 * Q, 21 * Q, 17 * Q)), "armL")
    for t, x, y, d, bn in (("R", 276, 334, 0.185, "armR"), ("L", 64, 326, 0.066, "armL")):
        for i in (-1, 0, 1):
            A(f"trotter{t}{i}", ell(at(x + i * 15, y + 3, d + 0.012), (9.5 * Q, 10 * Q, 13 * Q)), bn)
    for t, x, y, d, bn in (("R", 306, 496, 0.13, "legR"), ("L", 170, 536, 0.09, "legL")):
        for i in (-1, 1):
            J(f"toe{t}{i}", T([(x + i * 11 + 8, y - 6, d - 0.012), (x + i * 13 - 3, y + 7, d + 0.012)], [13, 9], 18), bn, LILACLT, "shell")
    # ears: a dark cup with a pink lining
    for n, O, I, d, bn in (("earR", [(284, 196), (300, 160), (336, 136), (388, 120), (380, 170), (356, 220), (322, 254), (296, 244)], [(308, 230), (322, 184), (352, 150), (374, 134), (366, 172), (344, 208)], 0.02, "earR"), ("earL", [(170, 160), (176, 118), (182, 84), (208, 108), (232, 140), (210, 162)], None, -0.05, "earL")):
        pad(b, B, n, O, lambda u, v, d=d: d + 0.0005 * (u - 290) * (1 if d > 0 else 0), SUIT, bn, thick=0.05, fields=[(I, PINK)] if I else ())
    J("snout", T([(172, 188, 0.082), (160, 184, 0.104), (154, 182, 0.112)], [28, 28, 23], 30), "head", PINK)
    J("tail", T([(352, 420, -0.09), (400, 402, -0.11), (442, 420, -0.12), (456, 462, -0.12), (428, 490, -0.12), (400, 452, -0.13), (394, 394, -0.15), (432, 350, -0.155), (482, 384, -0.15), (504, 456, -0.14), (494, 520, -0.13)], [13, 11, 11, 11, 11, 11, 11, 11.5, 12, 13, 12], 20), "tail", PINK)
    X = lambda P: B.back(P)[0]; dep = lambda P: P @ N; poly = lambda O, front=0.0, soft=1.3: (lambda P: smoothstep(soft, -soft, U.apart(X(P), O)) * (P @ N > front))
    BL = [(178, 280), (300, 280), (312, 350), (300, 402), (262, 440), (226, 442), (190, 416), (160, 372), (156, 420), (140, 440), (118, 420), (128, 356), (150, 310)]; sk = poly(BL, 0.0); SU = ["belly", "chest"]; b.paint(lambda P: smoothstep(1.2, -1.2, 292 - X(P)[:, 1]) * (1 - sk(P)) + smoothstep(0.003, -0.003, dep(P) + 0.02) * (X(P)[:, 1] > 150) * (X(P)[:, 1] < 292), SUIT, on=SU + ["throat"]); b.paint(lambda P: smoothstep(0.003, -0.003, dep(P) + 0.03), SUIT, on=["skull", "throat"])
    b.paint(lambda P: 0.45 * smoothstep(430, 505, X(P)[:, 1]), SUITDK, on=["belly", "thigh"]); b.paint(lambda P: 0.45 * np.exp(-((X(P)[:, 0] - 310) / 36) ** 2 - ((X(P)[:, 1] - 392) / 18) ** 2) * (dep(P) > 0.05), SUITLT, on=["thighR"]); b.paint(lambda P: 0.35 * smoothstep(230, 262, X(P)[:, 1]) * smoothstep(300, 270, X(P)[:, 1]) * (dep(P) > 0), LILACDK, on=["throat", "chest"])
    b.paint(poly([(158, 226), (176, 228), (200, 216), (198, 228), (184, 236), (168, 236)], 0.0), WHITE, on=["skull", "muzzle", "throat"])
    from mathutils import Vector
    tree = b.skin(0.007, 4); on = lambda x, y: (lambda h: 0.0 if h is None else 0.6 - (Vector(at(x, y, 0.6)) - h).length)(tree.ray_cast(Vector(at(x, y, 0.6)), Vector(-N))[0]); Z = sibling("zekrom"); Z.B, Z.Q, Z.at = B, Q, at
    Z.seams(k, tree, [[(154, 226), (172, 228), (190, 222), (204, 212)], [(158, 228), (170, 238), (186, 237), (200, 226)]], 0.0, "head", 0.0026)
    for i, (x, y, rx, ry) in enumerate(((196, 140, 14.5, 14.5), (236, 134, 13.5, 13.5), (154, 364, 16, 20))):
        J(f"pearl{i}", ell(at(x, y, (on(x, y) if i == 2 else 0.03 + 0.012 * (1 - i)) + 0.004), (rx * Q, rx * Q, ry * Q), sub=4), "head" if i < 2 else "body", PEARL, "shell")
    for x in (150, 163):
        J(f"nostril{x}", ell(np.array(at(x, 180, 0.1545 - (x - 150) * 0.0003)), (3.4 * Q, 3 * Q, 9 * Q)), "head", INK)
    b.build(voxel=0.0066, smooth=4, band=0.0032, wband=0.036)
    EYE = [(-0.95, 0.35), (-0.2, 0.9), (0.6, 0.8), (1.0, 0.2), (0.6, -0.7), (-0.2, -0.95), (-0.8, -0.5)]
    def look(u, v):
        c = np.tile(srgb(WHITE), (len(u), 1)); c[np.hypot((u + 0.3) / 0.5, v / 0.8) < 1] = srgb(INK); c[np.hypot(u + 0.42, v - 0.36) < 0.17] = srgb(WHITE); return c
    L_.eyes(b, k, B, [(at(242, 188, 0.0), N * 0.95 + E * 0.26 + UP * 0.1), (at(180, 176, 0.0), N * 0.35 - E * 0.9 + UP * 0.2)], (0.0385, 0.027), EYE, look, LILAC, rimwide=1.1, cut=(0.2, 0.45), shut=0.85, lw=0.2); k.export(out)


if __name__ == "__main__":
    grumpig(*args())
