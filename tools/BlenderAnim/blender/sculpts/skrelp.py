# Skrelp (No. 690) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/skrelp.py -- <the export's Skrelp.glb> <out.glb>
# From its two pictures: a scrap of rotten weed with a grudge. A brown bulb of a hat pulled down over one big red eye, a lilac trunk of
# a nose, a small bent body in a leaf, clear blue bladders for fins and three limp fronds to finish. In the picture's
# pixels (560) on latias.py's shortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
BROWN, BROWNLT, BROWNDK, LILAC, LILACDK, GLASS, GLASSDK, EYE_, WHITE, INK = "#9A6E50", "#BE9474", "#6C4A34", "#CFA2D0", "#946A98", "#B8E2EE", "#86B8CC", "#D84450", "#FAFAF8", "#17131A"
B = L_.Short(275, 548, 0.00186, 0.86); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def leaf(J, n, P, w, bone, col, thick=0.012, m="leaf", back=None):
    """A long leaf along points of the world, widest past its middle, pointed at both ends, a keel down it."""
    P = [np.array(p) for p in P]; f = np.linspace(0, len(P) - 1, 15); C = np.stack([np.interp(f, range(len(P)), [p[j] for p in P]) for j in range(3)], 1); C[1:-1] = (C[:-2] + C[1:-1] * 2 + C[2:]) / 4; t = np.gradient(C, axis=0); t = t / np.linalg.norm(t, axis=1)[:, None]; g_ = np.array(back if back is not None else N, float); s = np.cross(t, g_); s = s / np.linalg.norm(s, axis=1)[:, None]; m_ = np.cross(s, t); h = np.interp(np.linspace(0, 1, 15), [0, 0.12, 0.35, 0.62, 0.85, 1], [0.18, 0.45, 0.85, 1.0, 0.62, 0.02]) * w * Q; k_ = np.interp(np.linspace(0, 1, 15), [0, 0.5, 1], [0.7, 1, 0.1]) * thick
    V = np.concatenate([[c - a * r, c + b_ * k * 0.5, c + a * r, c - b_ * k * 0.5] for c, a, b_, r, k in zip(C, s, m_, h, k_)]); F = [[i * 4 + j, i * 4 + (j + 1) % 4, i * 4 + 4 + (j + 1) % 4, i * 4 + 4 + j] for i in range(14) for j in range(4)] + [[3, 2, 1, 0], [56, 57, 58, 59]]; J(n, (V, F), bone, col, m)


def soft(P, n=2):
    """An outline with its corners rounded off."""
    P = [np.array(p, float) for p in P]
    for _ in range(n): P = [q for a, c in zip(P, P[1:] + P[:1]) for q in (a * 0.75 + c * 0.25, a * 0.25 + c * 0.75)]
    return [tuple(p) for p in P]


def skrelp(src, out):
    k = Kit(src, coat="leather"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=BROWN: b.add(n, s, c, bone); T = lambda L, R, sg=28: tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=9); J = lambda n, s, bone, c, m="skin": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    A("face", ell(at(244, 256, 0.0), (74 * Q, 62 * Q, 52 * Q), sub=5), "head", LILAC); A("trunk", T([(214, 290, 0.0), (172, 304, 0.0), (136, 304, 0.0), (118, 296, 0.0)], [34, 21, 17, 19], 28), "head", LILAC)
    # the hat: a bulb drawn to a point, its folds, its two brims, the lappet over the eye
    A("hat", T([(232, 206, 0.0), (244, 164, 0.0), (268, 110, 0.0), (286, 76, 0.0)], [88, 76, 40, 13], 44), "head"); A("brow", T([(270, 224, 0.03), (218, 240, 0.055), (176, 262, 0.035)], [36, 32, 20], 28), "head"); A("browb", T([(270, 224, -0.03), (218, 240, -0.055), (176, 262, -0.035)], [36, 32, 20], 28), "head"); A("lappet", T([(188, 236, 0.0), (168, 262, 0.0), (166, 278, 0.0)], [30, 20, 15], 26), "head")
    for i, (L, r) in enumerate((([(286, 84, 0.012), (246, 140, 0.110), (218, 200, 0.140), (212, 238, 0.110)], 15), ([(290, 88, 0.004), (296, 150, 0.075), (296, 210, 0.095), (276, 244, 0.095)], 14), ([(286, 84, -0.012), (246, 140, -0.110), (218, 200, -0.140), (212, 238, -0.110)], 15), ([(290, 88, -0.004), (296, 150, -0.075), (296, 210, -0.095), (276, 244, -0.095)], 14))): A(f"fold{i}", T(L, [5, r, r * 1.2, r * 0.8], 20), "head")
    pad(b, B, "brimR", soft([(284, 246), (296, 206), (328, 184), (382, 188), (370, 214), (338, 238), (304, 250)]), lambda u, v: 0.055 + 0.0007 * (u - 284), BROWN, "head", thick=0.028); pad(b, B, "brimL", soft([(172, 176), (138, 178), (100, 186), (106, 206), (124, 224), (158, 232), (182, 226)]), lambda u, v: -0.03 - 0.0006 * (180 - u), BROWN, "head", thick=0.028)
    J("stalk", T([(300, 180, 0.0), (318, 146, 0.0), (332, 126, 0.0), (352, 118, 0.0)], [7, 6.5, 6.5, 7], 18), "head", BROWN, "leather"); pad(b, B, "bladder", soft([(344, 124), (358, 96), (396, 76), (440, 70), (466, 78), (462, 104), (436, 124), (392, 132), (360, 134)]), 0.0, GLASS, "head", thick=0.03, fields=[([(372, 110), (400, 90), (440, 80), (436, 88), (402, 100)], WHITE)])
    # the body in its leaf
    M = [(306, 284), (336, 326), (360, 372), (360, 420), (348, 464), (342, 486)]; R = [13, 38, 44, 30, 15, 9]; A("body", T([(*p, 0.0) for p in M], R, 36)); J("sprout", T([(362, 330, 0.0), (378, 290, 0.0), (382, 258, 0.0)], [22, 14, 7], 22), "body", BROWN, "leather"); A("neck", T([(280, 272, 0.0), (312, 290, 0.0)], [22, 13], 22), "head", LILAC)
    for t, P, s in (("R", [(368, 360), (400, 362), (440, 372), (466, 396), (456, 420), (424, 424), (398, 404), (378, 380)], 1), ("L", [(330, 380), (304, 374), (274, 380), (264, 398), (278, 416), (306, 414), (326, 398)], -1)): pad(b, B, "fin" + t, soft(P), lambda u, v, s=s: s * (0.075 + 0.0006 * abs(u - 350)), GLASS, "body", thick=0.02, fields=[([(P[1][0], P[1][1] + 8), (P[2][0], P[2][1] + 10), (P[3][0] - 8 * s, P[3][1] + 4), (P[2][0], P[2][1] + 18)], WHITE)])
    for i, (P, d) in enumerate((([(342, 478), (322, 486), (296, 478), (276, 456), (258, 440), (240, 440), (232, 458), (244, 480), (270, 494), (304, 498), (336, 494)], 0.035), ([(340, 484), (324, 500), (304, 506), (274, 502), (250, 510), (254, 528), (274, 546), (298, 540), (314, 520), (342, 498)], 0.015), ([(346, 482), (352, 500), (366, 496), (392, 498), (412, 480), (430, 462), (444, 466), (440, 492), (416, 514), (388, 520), (360, 512), (346, 500)], -0.03))): pad(b, B, f"frond{i}", soft(P, 1), d, BROWN, "body", thick=0.026)
    X = lambda P: B.back(P)[0]; dep = lambda P: P @ N; poly = lambda O, front=0.0, soft=1.3: (lambda P: smoothstep(soft, -soft, U.apart(X(P), O)) * (P @ N > front))
    b.paint(lambda P: smoothstep(1.4, -1.4, U.apart(X(P), [(308, 296), (330, 330), (346, 372), (342, 420), (346, 470), (338, 470), (326, 424), (318, 390), (304, 348), (296, 310)])), LILAC, on=["body"]); b.paint(lambda P: 0.55 * smoothstep(1.7, 0.4, np.abs((X(P)[:, 1] - 338 + 0.4 * (X(P)[:, 0] - 330)) % 34 - 17)) * (X(P)[:, 0] < 346), LILACDK, on=["body"])
    b.paint(lambda P: 0.45 * smoothstep(0.02, -0.12, dep(P)), BROWNDK, on=["hat", "fold", "body"]); b.paint(lambda P: 0.4 * smoothstep(306, 326, X(P)[:, 1]), LILACDK, on=["trunk", "face"])
    b.build(voxel=0.0066, smooth=5, band=0.0032, wband=0.036)
    a = np.linspace(0, 2 * math.pi, 25)[:-1]; EYE = [(max(-0.95, math.cos(t)), min(math.sin(t), 0.35 + 0.25 * math.cos(t))) for t in a]
    def look(u, v):
        q = np.hypot(u, v); c = np.tile(srgb(EYE_), (len(u), 1)); c[np.hypot((u + 0.18) / 0.2, (v + 0.02) / 0.34) < 1] = srgb(INK); c[q > 0.8] = srgb(INK); c[np.hypot(u + 0.05, v - 0.22) < 0.1] = srgb(WHITE); return c
    L_.eyes(b, k, B, [(at(232, 276, 0.0), N * 0.97 - E * 0.15 - UP * 0.12), (at(232, 276, 0.0), -N * 0.97 - E * 0.15 - UP * 0.12)], (0.060, 0.056), EYE, look, LILAC, rimwide=1.0, cut=(0.15, 0.35), shut=0.8, lw=0.2); k.export(out)


if __name__ == "__main__":
    skrelp(*args())
