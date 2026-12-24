# Seismitoad (No. 537) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/seismitoad.py -- <the export's Seismitoad.glb> <out.glb>
# From its two pictures: a drum kit with a smile. A great blue toad with a skin stretched over its belly and beaters all over it,
# two on its brow like headlamps, one to each shoulder and fist, tired red eyes under a grin from ear to ear. In the
# picture's pixels (560) on latias.py's shortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
BLUE, BLUELT, BLUEDK, DARK, DARKLT, TEAL, TEALLT, RED, WHITE, INK = "#3A78BE", "#6CA8E4", "#1E4A80", "#4C484C", "#726E74", "#8ED4CC", "#C6F0EA", "#D84450", "#FAFAF8", "#17131A"
B = L_.Short(285, 548, 0.00188, 0.86); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def seismitoad(src, out):
    k = Kit(src, coat="skin"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=BLUE: b.add(n, s, c, bone); T = lambda L, R, sg=28: tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=9); J = lambda n, s, bone, c, m="skin": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    A("belly", ell(at(280, 362, 0.0), (134 * Q, 122 * Q, 112 * Q), sub=5)); A("back", ell(at(292, 270, -0.05), (130 * Q, 104 * Q, 92 * Q), sub=5)); A("head", ell(at(270, 226, 0.09), (104 * Q, 84 * Q, 56 * Q), sub=5), "head"); A("crown", ell(at(268, 184, 0.06), (72 * Q, 62 * Q, 46 * Q), sub=5), "head")
    def beat(n, x, y, d, r, bone, dr, cap=0.62):
        """A beater: a dark ball with a pale boss on the side that strikes."""
        c = np.array(at(x, y, d)); V, F = outward(ell(c, (r * Q,) * 3, sub=5)); V = np.array(V); u = unit(*dr); w = smoothstep(math.cos(cap) - 0.02, math.cos(cap) + 0.02, (V - c) @ u / (r * Q)); V = V + np.outer(w, u) * r * Q * 0.05; b.add(n, (V, F), None, bone, tint=srgb(DARK) * (1 - w[:, None]) + srgb(TEAL) * w[:, None], fuse=False, surface="shell")
    beat("lampL", 213, 160, 0.115, 51, "head", N * 0.62 + UP * 0.66 - E * 0.35, 0.80); beat("lampR", 316, 164, 0.115, 53, "head", N * 0.62 + UP * 0.62 + E * 0.42, 0.80)
    A("armR", T([(404, 240, 0.0), (438, 284, 0.02), (452, 340, 0.05), (470, 410, 0.09), (456, 456, 0.11)], [62, 46, 37, 50, 40], 32), "armR"); A("armL", T([(158, 246, 0.0), (120, 286, 0.02), (98, 330, 0.04), (80, 388, 0.07), (78, 416, 0.08)], [50, 34, 24, 42, 32], 30), "armL")
    beat("drumR", 424, 216, 0.05, 45, "armR", N * 0.88 + E * 0.42 + UP * 0.15, 0.62); beat("drumL", 132, 214, 0.02, 42, "armL", -E * 0.8 + N * 0.55 + UP * 0.2, 0.75); beat("fistR", 482, 424, 0.12, 46, "armR", N * 0.9 + E * 0.4, 0.62); beat("fistL", 62, 376, 0.06, 38, "armL", -E * 0.95 + N * 0.1, 0.6)
    for n, x, y, d, r, dr in (("bA", 380, 210, -0.13, 32, -N * 0.8 + E * 0.35 + UP * 0.4), ("bB", 250, 220, -0.19, 32, -N * 0.85 + UP * 0.45), ("bC", 414, 330, -0.10, 30, E * 0.8 - N * 0.55), ("bD", 306, 330, -0.215, 32, -N)):
        beat(n, x, y, d, r, "body", dr, 0.95)
    def digits(n, p, L, r, bone):
        for i, (x, y, d) in enumerate(L):
            A(f"{n}{i}", T([p, ((p[0] + x) / 2, (p[1] + y) / 2, (p[2] + d) / 2 + 0.006), (x, y, d)], [r * 1.05, r * 0.72, r], 20), bone); A(f"{n}{i}k", ell(at(x, y, d), (r * 1.35 * Q,) * 3, sub=4), bone)
    digits("fingR", (446, 456, 0.12), ((390, 474, 0.15), (404, 506, 0.165), (440, 520, 0.165), (478, 502, 0.14)), 13, "armR"); digits("fingL", (76, 416, 0.09), ((48, 440, 0.10), (74, 454, 0.125), (106, 438, 0.12)), 12, "armL")
    for t, L in (("R", [(372, 446, 0.05), (398, 470, 0.09), (404, 492, 0.10)]), ("L", [(192, 446, 0.05), (176, 464, 0.08), (178, 480, 0.09)])):
        A("leg" + t, T(L, [56, 36, 24], 28), "leg" + t)
    digits("toeR", (402, 492, 0.10), ((374, 532, 0.15), (424, 526, 0.13), (446, 508, 0.08)), 14, "legR"); digits("toeL", (178, 482, 0.09), ((142, 496, 0.09), (178, 516, 0.14), (214, 490, 0.13)), 13, "legL")
    X = lambda P: B.back(P)[0]; dep = lambda P: P @ N; poly = lambda O, front=0.0, soft=1.3: (lambda P: smoothstep(soft, -soft, U.apart(X(P), O)) * (P @ N > front))
    BD = ["belly", "back"]; r = lambda P, a, c: np.hypot((X(P)[:, 0] - 274) / a, (X(P)[:, 1] - 352) / c); b.paint(lambda P: 0.45 * smoothstep(0.02, -0.18, dep(P)), BLUEDK); b.paint(lambda P: 0.4 * smoothstep(420, 500, X(P)[:, 1]), BLUEDK, on=["belly", "leg"]); b.paint(lambda P: smoothstep(1.016, 0.99, r(P, 98, 103)) * (dep(P) > 0.02), DARK, on=BD); b.paint(lambda P: smoothstep(1.018, 0.988, r(P, 82, 89)) * (dep(P) > 0.02), TEAL, on=BD); b.paint(lambda P: 0.5 * np.exp(-((X(P)[:, 0] - 250) / 26) ** 2 - ((X(P)[:, 1] - 300) / 20) ** 2) * (dep(P) > 0.05), TEALLT, on=BD)
    from mathutils import Vector
    tree = b.skin(0.007, 4); on = lambda x, y: (lambda h: 0.0 if h is None else 0.6 - (Vector(at(x, y, 0.6)) - h).length)(tree.ray_cast(Vector(at(x, y, 0.6)), Vector(-N))[0]); Z = sibling("zekrom"); Z.B, Z.Q, Z.at = B, Q, at
    dl = lambda x, y: max(on(x, y), 0.04); LP = [(166, 218), (176, 240), (206, 262), (256, 272), (308, 268), (348, 244), (362, 214)]; J("lip", T([(x, y, dl(min(max(x, 178), 352), y) - (0.012 if 0 < i < 6 else 0.03)) for i, (x, y) in enumerate(LP)], [4, 11, 14, 14, 14, 11, 4], 20), "head", TEALLT); Z.seams(k, tree, [[(250, 256), (254, 252)], [(270, 256), (274, 252)]], 0.0, "head", 0.0028)
    b.build(voxel=0.0079, smooth=4, band=0.0035, wband=0.04)
    EYE = [(-0.95, 0.75), (0.0, 0.45), (0.95, -0.05), (0.8, -0.6), (0.0, -0.9), (-0.8, -0.4)]
    def look(u, v):
        c = np.tile(srgb(RED), (len(u), 1)); c[np.hypot((u + 0.1) / 0.3, (v - 0.12) / 0.4) < 1] = srgb(INK); c[np.hypot(u + 0.2, v - 0.2) < 0.12] = srgb(WHITE); return c
    L_.eyes(b, k, B, [(at(297, 222, 0.0), N * 0.97 + E * 0.18), (at(231, 221, 0.0), N * 0.97 - E * 0.18)], (0.041, 0.037), EYE, look, BLUE, rimwide=1.1, cut=(0.3, 0.3), shut=0.9, lw=0.22); k.export(out)


if __name__ == "__main__":
    seismitoad(*args())
