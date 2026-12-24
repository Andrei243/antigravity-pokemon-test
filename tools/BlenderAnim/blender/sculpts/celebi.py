# Celebi (No. 251) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/celebi.py -- <the export's Celebi.glb> <out.glb>
# From its two pictures: an onion with a child's face, flying. A great drop of a head drawn up into a leaf's point, two
# long feelers dipped in blue, eyes ringed like a panda's, and under it a scrap of a body with its arms flung wide. In the
# picture's pixels (560) on latias.py's shortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
GREEN, GREENLT, GREENDK, LEAF, BLUE, TEAL, WING, WHITE, BLACK, INK = "#B8DC82", "#E2F4B8", "#7EA850", "#6CAE3E", "#2E9AC4", "#3AA0C8", "#EAF4F4", "#FCFCFA", "#1C1A20", "#17131A"
B = L_.Short(262, 512, 0.0019, 0.86); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def celebi(src, out):
    k = Kit(src, coat="skin"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=GREEN: b.add(n, s, c, bone); T = lambda L, R, sg=30: tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=10); J = lambda n, s, bone, c, m="skin": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    A("head", ell(at(222, 318, 0.0), (122 * Q, 114 * Q, 112 * Q), sub=5), "head"); A("drop", T([(236, 280, 0.0), (270, 214, 0.0), (300, 160, 0.0), (322, 112, 0.0), (336, 64, 0.0)], [106, 84, 52, 28, 2], 44), "head")
    for n, L in (("feelerL", [(126, 296, 0.05), (74, 246, 0.07), (48, 178, 0.075), (78, 112, 0.075), (138, 106, 0.07)]), ("feelerR", [(222, 316, 0.21), (246, 256, 0.235), (276, 200, 0.23), (296, 152, 0.215), (309, 116, 0.205)])):
        P = [at(*p) for p in L]; V, F = outward(tube(P, [r * Q for r in (11, 10, 9.5, 8, 1.2)], seg=18, per=10)); S = np.array(C.spline(P, per=14)); t = np.argmin(((V[:, None] - S[None]) ** 2).sum(2), 1) / (len(S) - 1); w = smoothstep(0.66, 0.76, t)[:, None]; b.add(n, (V, F), None, "head", tint=srgb(GREENLT) * (1 - w) + srgb(BLUE) * w, fuse=False, surface="skin")
    A("body", T([(236, 410, -0.004), (250, 440, 0.0), (254, 458, 0.0)], [40, 40, 34])); A("legL", T([(238, 456, 0.02), (222, 484, 0.04)], [24, 19]), "legL", LEAF); A("legR", T([(272, 454, -0.01), (298, 474, -0.01), (302, 484, -0.01)], [26, 25, 18]), "legR", LEAF)
    A("armR", T([(272, 416, 0.03), (340, 416, 0.05), (410, 404, 0.06), (466, 394, 0.065)], [21, 23, 19, 15]), "armR"); A("armL", T([(196, 420, -0.04), (138, 396, -0.08), (92, 362, -0.10), (66, 338, -0.105)], [20, 20, 17, 14]), "armL")
    for t, p, d, FG in (("R", (474, 394), 0.066, ((492, 360), (524, 382), (512, 424))), ("L", (62, 334), -0.106, ((66, 302), (36, 310), (38, 348)))):
        for i, (x, y) in enumerate(FG):
            A(f"finger{t}{i}", T([(*p, d), ((p[0] + x) / 2, (p[1] + y) / 2, d), (x, y, d)], [14, 9, 3], 18), "arm" + t)
    def wing(n, root, d, L, W, bone):
        d = unit(*d); f = unit(*np.cross(d, UP)); f = f if f @ N > 0 else -f; s = np.cross(d, f); O = np.array(root); t = np.linspace(0, 2 * math.pi, 41)[:-1]; R = [O + d * L * (0.5 - 0.5 * math.cos(q)) + s * W * math.sin(q) * (0.6 + 0.4 * (0.5 - 0.5 * math.cos(q))) for q in t]; b.add(n, hull([r + f * h for r in R for h in (0.004, -0.004)], merge=1), WING, bone, fuse=False, surface="skin")
    for s, bone, e in ((1, "wingR", E), (-1, "wingL", -E)):
        o = at(262 if s > 0 else 226, 416, -0.07 if s > 0 else -0.10); wing(f"wing{s}a", o, e * 0.85 - N * (0.12 if s > 0 else 0.5) + UP * 0.62, 0.30, 0.048, bone); wing(f"wing{s}b", o, e * 0.9 - N * 0.4 + UP * 0.12, 0.22, 0.038, bone)
    X = lambda P: B.back(P)[0]; dep = lambda P: P @ N; HD = ["head", "drop"]; up = lambda P: smoothstep(230, 90, X(P)[:, 1])
    b.paint(lambda P: 0.95 * up(P) * smoothstep(0.35, 0.9, 0.5 + 0.5 * np.cos(9 * np.arctan2(P @ N, (X(P)[:, 0] - 300) * Q))) + 0.35 * up(P), LEAF, on=["drop"]); b.paint(lambda P: 0.45 * smoothstep(0.02, -0.2, dep(P)), GREENDK, on=HD); b.paint(lambda P: 0.4 * smoothstep(380, 430, X(P)[:, 1]), GREENDK, on=["head"]); b.paint(lambda P: 0.6 * np.exp(-((X(P)[:, 0] - 196) / 34) ** 2 - ((X(P)[:, 1] - 244) / 16) ** 2) * (dep(P) > 0), GREENLT, on=HD)
    tree = b.skin(0.007, 4); Z = sibling("zekrom"); Z.B, Z.Q, Z.at = B, Q, at; Z.seams(k, tree, [[(134, 396), (152, 410), (176, 412)]], 0.0, "head", 0.0026)
    b.build(voxel=0.0068, smooth=4, band=0.004, wband=0.034)
    a = np.linspace(0, 2 * math.pi, 29)[:-1]; EYE = [(math.cos(t) * (1 + 0.1 * math.sin(t)) + 0.16 * math.sin(t), math.sin(t)) for t in a]
    def look(u, v):
        c = np.tile(srgb(BLACK), (len(u), 1)); w = u - 0.16 * v; c[np.hypot((w - 0.06) / 0.62, (v - 0.02) / 0.74) < 1] = srgb(WHITE); q = np.hypot((w + 0.1) / 0.44, (v + 0.08) / 0.56); c[q < 1] = srgb(TEAL); c[q < 0.5] = srgb("#1E5A7E"); c[np.hypot(w + 0.16, v - 0.22) < 0.13] = srgb("#FFFFFF"); return c
    L_.eyes(b, k, B, [(at(276, 350, 0.0), N * 0.9 + E * 0.42), (at(118, 342, 0.0), N * 0.52 - E * 0.85)], (0.084, 0.112), EYE, look, GREEN, rimwide=1.0, cut=(0.15, 0.4), shut=0.7, lw=0.16); k.export(out)


if __name__ == "__main__":
    celebi(*args())
