# Exploud (No. 295) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/exploud.py -- <the export's Exploud.glb> <out.glb>
# From its two pictures: a mouth with an organ on its back. The jaw drops to its feet and one could walk in; pipes stand
# out of its skull, its cheeks and its two tails, brass at the lip and black within. In the picture's pixels (560) on
# latias.py's shortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
PURPLE, PURPLELT, PURPLEDK, BRASS, BRASSDK, MOUTH, THROAT, TONGUE, PINK, WHITE, INK = "#7A78C2", "#A6A4E0", "#4C4A8C", "#F0CC5C", "#C49A34", "#9C2A40", "#3A1420", "#F08088", "#F07C96", "#F6F4F0", "#17131A"
B = L_.Short(280, 548, 0.0018, 0.86); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def pipe(b, n, p, q, r, bone, brass=0.42):
    """An organ pipe from p to q: skin, then a brass collar with a dark bore."""
    p, q = np.array(p), np.array(q); d = q - p; L = np.linalg.norm(d); d = d / L; m = p + d * L * (1 - brass); r = r * Q; b.add(n, outward(tube([p, (p + m) / 2, m - d * r * 0.75], [r * 1.12, r * 0.98, r * 0.96], seg=26, per=8)), PURPLE, bone, fuse=False, surface="skin")
    b.add(n + "b", lathe(m, d, [(0, 0), (r * 1.02, 0), (r * 1.08, L * brass * 0.5), (r * 1.05, L * brass * 0.94), (r * 0.98, L * brass), (r * 0.6, L * brass), (r * 0.56, L * brass * 0.8), (0, L * brass * 0.8)], seg=36), BRASS, bone, fuse=False, surface="metal"); b.add(n + "c", lathe(m + d * L * brass * 0.8, d, [(0, 0), (r * 0.55, 0), (r * 0.55, 0.0016), (0, 0.0016)], seg=30), INK, bone, fuse=False, surface="skin")


def exploud(src, out):
    k = Kit(src, coat="skin"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=PURPLE: b.add(n, s, c, bone); T = lambda L, R, sg=28: tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=9); J = lambda n, s, bone, c, m="skin": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    A("skull", ell(at(182, 222, 0.03), (104 * Q, 94 * Q, 58 * Q), sub=5), "head"); A("brow", T([(110, 226, 0.09), (160, 214, 0.125), (214, 210, 0.115), (250, 220, 0.07)], [28, 32, 32, 26]), "head"); A("nose", T([(112, 248, 0.11), (96, 262, 0.13)], [30, 22]), "head"); A("maw", T([(184, 270, 0.03), (184, 340, 0.045), (178, 400, 0.05), (172, 436, 0.05)], [80, 78, 74, 56], 40), "head")
    A("trunk", T([(240, 250, -0.03), (288, 320, -0.03), (312, 390, -0.02)], [92, 104, 84], 40)); A("belly", ell(at(270, 412, 0.0), (92 * Q, 86 * Q, 62 * Q), sub=5))
    A("thighR", T([(332, 420, 0.03), (348, 470, 0.06)], [58, 42]), "legR"); A("footR", T([(350, 492, 0.06), (358, 518, 0.10)], [44, 34]), "legR"); A("thighL", T([(200, 440, -0.02), (160, 480, -0.02), (124, 494, 0.0)], [50, 36, 28]), "legL")
    for t, L, bn in (("R", ((332, 534, 0.135), (360, 536, 0.145), (387, 532, 0.135)), "legR"), ("L", ((92, 502, 0.02), (112, 512, 0.035), (134, 514, 0.045)), "legL")):
        for i, (x, y, d) in enumerate(L):
            J(f"nail{t}{i}", ell(at(x, y, d), (13 * Q, 15 * Q, 18 * Q)), bn, WHITE, "shell")
    A("armR", T([(312, 262, 0.05), (350, 266, 0.10), (376, 296, 0.13), (368, 346, 0.15), (356, 384, 0.155)], [32, 30, 28, 26, 26]), "armR"); A("fistR", ell(at(348, 404, 0.16), (37 * Q, 33 * Q, 30 * Q), sub=5), "armR"); A("armL", T([(120, 300, -0.07), (92, 330, -0.07), (76, 372, -0.06)], [30, 26, 25]), "armL"); A("fistL", ell(at(72, 404, -0.055), (35 * Q, 32 * Q, 30 * Q), sub=5), "armL")
    # two tails, brass at the end like the rest
    for n, L, R, a in (("tail", [(330, 400, -0.06), (396, 350, -0.09), (438, 296, -0.11), (484, 244, -0.12)], [72, 56, 48, 50], 0.62), ("tail2", [(290, 330, -0.13), (318, 280, -0.17), (346, 232, -0.19)], [56, 44, 44], 0.55)):
        P = [at(*p) for p in L]; V, F = outward(tube(P, [r * Q for r in R], seg=36, per=9)); S = np.array(C.spline(P, per=14)); t = np.argmin(((V[:, None] - S[None]) ** 2).sum(2), 1) / (len(S) - 1); w = smoothstep(a - 0.01, a + 0.01, t)[:, None]; b.add(n, (V, F), None, "tail", tint=srgb(PURPLE) * (1 - w) + srgb(BRASS) * w, fuse=False, surface="skin")
    for i, (p, q, r) in enumerate((((178, 196, 0.03), (180, 84, 0.035), 29), ((214, 200, 0.02), (262, 98, 0.02), 27), ((150, 200, -0.05), (138, 112, -0.06), 21), ((236, 224, 0.05), (308, 186, 0.10), 23), ((112, 214, -0.03), (80, 182, -0.05), 18), ((246, 300, 0.05), (306, 296, 0.165), 21), ((120, 306, -0.05), (78, 306, -0.10), 17))):
        pipe(b, f"pipe{i}", at(*p), at(*q), r, "head", 0.4 if i < 3 else 0.5)
    X = lambda P: B.back(P)[0]; dep = lambda P: P @ N; poly = lambda O, front=0.0, soft=1.3: (lambda P: smoothstep(soft, -soft, U.apart(X(P), O)) * (P @ N > front))
    OP = [(120, 278), (146, 272), (180, 268), (222, 266), (246, 276), (252, 316), (249, 372), (242, 424), (236, 454), (204, 466), (160, 470), (116, 466), (112, 440), (118, 384), (122, 330)]; HD = ["maw", "skull", "brow", "nose", "trunk", "belly"]
    b.paint(lambda P: 0.45 * smoothstep(0.0, -0.18, dep(P)), PURPLEDK); b.paint(lambda P: 0.5 * np.exp(-((X(P)[:, 0] - 190) / 44) ** 2 - ((X(P)[:, 1] - 186) / 12) ** 2) * (dep(P) > 0.03), PURPLELT, on=["brow", "skull"]); b.paint(poly(OP, 0.06), MOUTH, on=HD); b.paint(poly([(180, 280), (222, 276), (240, 290), (242, 330), (226, 352), (196, 344), (182, 318)], 0.06, 14), THROAT, on=HD)
    from mathutils import Vector
    tree = b.skin(0.0072, 4); on = lambda x, y: (lambda h: 0.0 if h is None else 0.6 - (Vector(at(x, y, 0.6)) - h).length)(tree.ray_cast(Vector(at(x, y, 0.6)), Vector(-N))[0]); lip = lambda x, y: on(184 + (x - 184) * 1.04, 370 + (y - 370) * 1.02)
    D0 = [max(lip(x, y), 0.10) for x, y in OP]; D0 = [(D0[i - 1] + D0[i] + D0[(i + 1) % len(D0)]) / 3 for i in range(len(D0))]; J("lip", tube([at(x, y, d + 0.004) for (x, y), d in zip(OP + OP[:2], D0 + D0[:2])], [10.5 * Q] * (len(OP) + 2), seg=16, per=6), "head", PURPLE)
    J("tongue", ell(np.array(at(184, 420, on(184, 420) - 0.03)), (54 * Q, 44 * Q, 48 * Q), sub=5), "head", TONGUE)
    for i, (x, y, r, s) in enumerate(((170, 272, 11, 1), (98, 284, 9, 1), (120, 462, 11, -1), (212, 460, 12, -1))):
        d = max(on(x, y + 6 * s), 0.10) + 0.012; J(f"tooth{i}", T([(x, y, d), (x, y + 12 * s, d + 0.004), (x, y + 24 * s, d + 0.002)], [r, r * 0.95, r * 0.7], 16), "head", WHITE, "shell")
    Z = sibling("zekrom"); Z.B, Z.Q, Z.at = B, Q, at
    for y in (326, 344, 362):
        Z.seams(k, tree, [[(362, y), (378, y + 5), (392, y + 4)]], 0.0, "armR", 0.0028)
    J("bore", ell(at(346, 470, on(346, 470)), (15 * Q, 5 * Q, 8 * Q)), "legR", INK)
    b.build(voxel=0.0072, smooth=4, band=0.004, wband=0.036)
    EYE = [(-1.0, -0.35), (-0.4, 0.2), (0.4, 0.75), (1.0, 0.9), (0.95, 0.0), (0.4, -0.75), (-0.5, -0.8)]
    def look(u, v):
        c = np.tile(srgb(PINK), (len(u), 1)); c[np.hypot((u + 0.08) / 0.15, v / 0.42) < 1] = srgb(INK); return c
    L_.eyes(b, k, B, [(at(158, 236, 0.0), N * 0.97 + E * 0.05 + UP * 0.2), (at(92, 236, 0.0), N * 0.62 - E * 0.75 + UP * 0.2)], (0.044, 0.031), EYE, look, PURPLE, rimwide=1.1, cut=(0.18, 0.5), shut=0.9, lw=0.2); k.export(out)


if __name__ == "__main__":
    exploud(*args())
