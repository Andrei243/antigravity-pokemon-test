# Seadra (No. 117) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/seadra.py -- <the export's Seadra.glb> <out.glb>
# From its two pictures: a sea horse with a temper. A trumpet of a snout, a cross eye under a swept brow, fins like
# spread claws with bone at their points, a plated cream breast and a tail wound up like a watch spring. In the picture's
# pixels (560) on latias.py's shortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, smoothstep, unit, outward, srgb, args, sibling, hull

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
BLUE, BLUELT, BLUEDK, CREAM, CREAMDK, WHITE, BLACK, INK = "#4AAEE0", "#8AD2F2", "#2674A4", "#F0E6B4", "#C4B47C", "#FAFAF8", "#1A1A20", "#17131A"
B = L_.Short(290, 488, 0.0019, 0.9); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def seadra(src, out):
    k = Kit(src, coat="scales"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=BLUE: b.add(n, s, c, bone); T = lambda L, R: tube([at(*p) for p in L], [r * Q for r in R], seg=36, per=9)
    A("head", ell(at(214, 176, 0.0), (58 * Q, 50 * Q, 50 * Q), sub=5), "head"); A("snout", T([(190, 180, 0.0), (150, 172, 0.0), (108, 156, 0.0), (84, 146, 0.0), (72, 142, 0.0)], [44, 32, 23, 27, 33]), "head")
    A("trunk", T([(232, 214, 0.0), (240, 260, 0.0), (250, 306, 0.0), (276, 344, 0.0)], [48, 54, 58, 50])); A("back", T([(276, 270, 0.0), (318, 306, -0.01), (350, 350, -0.01)], [44, 36, 26]))
    # the tail, a watch spring
    a = np.linspace(-0.95, -0.95 + 2 * math.pi * 2.35, 60); u = (a + 0.95) / (2 * math.pi); r = 74 * 0.44 ** u; P = [at(304 + q * math.cos(t), 411 + q * math.sin(t), 0.004 + 0.008 * s) for q, t, s in zip(r, a, u)]; V, F = outward(tube(P, 29 * Q * 0.58 ** u, seg=22, per=2)); S = np.array(P); i = np.argmin(((V[:, None] - S[None]) ** 2).sum(2), 1); o = V - S[i]; w = (0.7 * smoothstep(0.55, 1.0, np.abs((o * (S[i] - at(304, 411, 0.0))).sum(1)) / np.maximum(1e-9, np.linalg.norm(o, axis=1) * np.linalg.norm(S[i] - at(304, 411, 0.0), axis=1))))[:, None]; b.add("coil", (V, F), None, "tail", tint=srgb(BLUE) * (1 - w) + srgb(BLUEDK) * w, fuse=False, surface="scales")
    # fins and crest
    tips = [[(385, 100), (540, 100), (540, 350), (390, 350), (404, 300), (386, 268), (410, 240), (386, 205)]]
    pad(b, B, "finR", [(262, 256), (330, 244), (398, 176), (455, 125), (412, 212), (518, 212), (408, 262), (467, 331), (352, 306), (282, 312)], lambda u, v: -0.02 - 0.00035 * (u - 262), BLUE, "fin", thick=0.026, fields=[(tips[0], CREAM)]); pad(b, B, "finL", [(270, 210), (296, 140), (323, 77), (334, 128), (372, 122), (340, 170), (330, 230)], lambda u, v: -0.07 - 0.0006 * (u - 262), CREAM, "fin", thick=0.024)
    for s, n in ((1, "N"), (-1, "F")):
        dd = (lambda u, v, s=s: s * (0.06 + 0.00035 * (u - 221))); pad(b, B, "ear" + n, [(214, 226), (236, 196), (290, 186), (411, 173), (340, 218), (356, 257), (298, 240), (266, 291), (250, 252), (232, 262)], dd, BLUE, "head", thick=0.03)
    pad(b, B, "crest", [(166, 146), (184, 122), (212, 108), (252, 102), (308, 106), (268, 122), (324, 126), (284, 142), (378, 147), (296, 166), (244, 180), (200, 166)], 0.012, BLUE, "head", thick=0.05)
    a = np.linspace(0, 2 * math.pi, 25); R0 = [at(43, 142, 0.0) + (N * math.cos(t) + UP * math.sin(t)) * 27 * Q for t in a]; b.add("rim", outward(tube(R0, [8 * Q] * 25, seg=14, per=2)), BLUE, "head", fuse=False, surface="scales"); b.add("bore", hull([at(x, 142, 0.0) + (N * math.cos(t) + UP * math.sin(t)) * q * Q for x, q in ((60, 26), (37, 25)) for t in a[:-1]], merge=1), BLACK, "head", fuse=False, surface="skin")
    X = lambda P: B.back(P)[0]; dep = lambda P: P @ N; BE = [(176, 216), (214, 224), (244, 246), (262, 286), (276, 330), (270, 378), (236, 392), (180, 350), (168, 270)]; bel = lambda P: smoothstep(1.4, -1.4, U.apart(X(P), BE)); b.paint(bel, CREAM, on=["trunk", "back"])
    for y in (252, 282, 312, 342):
        b.paint(lambda P, y=y: 0.7 * bel(P) * smoothstep(2.6, 0.9, np.abs(X(P)[:, 1] - y - 0.004 * (X(P)[:, 0] - 224) ** 2 * 0.5)), CREAMDK, on=["trunk"])
    b.paint(lambda P: 0.5 * smoothstep(196, 226, X(P)[:, 1]), BLUEDK, on=["head", "snout"]); b.paint(lambda P: 0.55 * np.exp(-((X(P)[:, 0] - 190) / 34) ** 2 - ((X(P)[:, 1] - 140) / 9) ** 2), BLUELT, on=["head", "snout"])
    b.build(voxel=0.0064, smooth=4, band=0.004, wband=0.034)
    EYE = [(-1.0, 0.1), (-0.2, 0.5), (1.0, 0.75), (0.75, -0.35), (0.1, -0.9), (-0.6, -0.55)]
    def look(u, v):
        c = np.tile(srgb(WHITE), (len(u), 1)); c[np.hypot((u + 0.38) / 0.24, (v - 0.0) / 0.42) < 1] = srgb(INK); return c
    L_.eyes(b, k, B, [(at(204, 170, 0.0), N * 0.97 - E * 0.1 + UP * 0.12), (at(204, 170, 0.0), -N * 0.97 - E * 0.1 + UP * 0.12)], (0.04, 0.0265), EYE, look, BLUE, rimwide=1.12, cut=(0.2, 0.5), shut=0.9, lw=0.2); k.export(out)


if __name__ == "__main__":
    seadra(*args())
