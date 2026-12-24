# Dracozolt (No. 880) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/dracozolt.py -- <the export's Dracozolt.glb> <out.glb>
# From its two pictures: two fossils that were never one animal. A dragon's back half, green under a torn red mantle, with rows of pink sails and
# a tail like a sail boat's boom, and where its neck should be a laughing yellow bird bursts out of it in a ruff of cream
# feathers. In the picture's pixels (560) on latias.py's shortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
GREEN, GREENLT, GREENDK, RED, REDDK, PINK, PINKDK, YEL, YELLT, YELDK, CREAM, ORANGE, MOUTH, INK = "#0F7A66", "#3EA48E", "#0A4C40", "#DC3E50", "#982434", "#F28C98", "#C05A6A", "#F0CC2E", "#FAE888", "#C09418", "#F8EEB4", "#F09A5C", "#E8704A", "#17131A"
B = L_.Short(262, 548, 0.0019, 0.76); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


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


def dracozolt(src, out):
    k = Kit(src, coat="scales"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=GREEN: b.add(n, s, c, bone); T = lambda L, R, sg=28: tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=9); J = lambda n, s, bone, c, m="skin": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    A("belly", T([(140, 372, 0.03), (188, 366, 0.0), (240, 344, -0.02)], [76, 86, 74], 46)); A("tail", T([(210, 326, -0.01), (280, 288, -0.02), (360, 262, -0.02), (450, 258, -0.01), (546, 284, 0.0)], [78, 62, 45, 28, 1.5], 42), "tail")
    for t, L, fx, fy, d, bn, r in (("L", [(222, 382, 0.075), (228, 436, 0.090), (244, 484, 0.085), (232, 512, 0.090)], 214, 524, 0.092, "legL", 1.0), ("R", [(104, 400, -0.03), (112, 444, -0.045), (142, 474, -0.05), (124, 494, -0.045)], 104, 500, -0.040, "legR", 0.86)): A("leg" + t, T(L, [60 * r, 48 * r, 28 * r, 23 * r], 34), bn); A("foot" + t, T([L[3], (fx, fy, d + 0.01)], [24 * r, 20 * r], 26), bn); [J(f"claw{t}{i}", T([(fx - 2 + 4 * i, fy + 3, d + 0.018 + 0.026 * i), (fx - 18 + 6 * i, fy + 9, d + 0.026 + 0.030 * i), (fx - 36 + 7 * i, fy + 22, d + 0.028 + 0.032 * i)], [12, 12, 1.4], 18), bn, PINK, "shell") for i in (-1, 0, 1)]
    # the sails
    for i, (x, y, u, v, z, w) in enumerate(((166, 318, 190, 226, 0.055, 24), (250, 278, 272, 184, 0.045, 25), (342, 244, 364, 168, 0.030, 21), (112, 304, 119, 226, -0.055, 17), (186, 270, 212, 184, -0.055, 25), (296, 238, 320, 166, -0.045, 21))):
        G = [(x - w, y + 6), (x - w * 0.72, y - (y - v) * 0.38), (u - w * 0.42, v + (y - v) * 0.26), (u, v), (u + 1, v + (y - v) * 0.45), (x + w, y + 4), (x, y + 14)]; J(f"sail{i}", hull([np.array(at(a, c, z + e * (0.016 if 0 < c - v else 0.0006))) for a, c in G for e in (-1, 1)], merge=1), "body" if i in (0, 3, 4) else "tail", PINK, "shell")
    # the bird: neck, head, crest, ruff, arms
    A("bneck", T([(128, 384, 0.10), (112, 346, 0.115), (78, 326, 0.11), (62, 306, 0.10)], [38, 26, 18, 24], 32), "head", YEL); A("bhead", ell(at(62, 298, 0.10), (28 * Q, 26 * Q, 25 * Q), sub=5), "head", YEL); J("beakT", T([(50, 296, 0.115), (30, 296, 0.13), (16, 298, 0.14)], [16, 11, 5], 22), "head", YEL, "skin"); J("beakN", T([(24, 288, 0.142), (18, 284, 0.146), (13, 290, 0.146)], [5, 5, 4], 14), "head", YELLT, "skin"); J("beakB", T([(56, 316, 0.115), (44, 328, 0.125), (33, 336, 0.13)], [11, 9, 4], 20), "head", YEL, "skin"); J("tongue", T([(52, 308, 0.125), (40, 318, 0.135), (34, 326, 0.138)], [9, 7, 3], 18), "head", MOUTH, "skin")
    for i, (u, v, z) in enumerate(((36, 250, 0.09), (56, 242, 0.08), (78, 240, 0.075), (96, 254, 0.07), (110, 272, 0.07), (118, 292, 0.07), (106, 308, 0.08), (100, 322, 0.10))): J(f"crest{i}", T([(66, 294, 0.092), ((66 + u) / 2 + 2, (294 + v) / 2, z + 0.02), (u, v, z)], [12, 11, 0.9], 16), "head", YELLT, "fur")
    for i, (x, y, u, v, z, r) in enumerate(((158, 398, 208, 302, 0.150, 22), (140, 380, 178, 336, 0.140, 18), (70, 384, 40, 334, 0.085, 17), (74, 398, 48, 368, 0.085, 15), (84, 372, 62, 322, 0.10, 14))): J(f"ruff{i}", T([(x, y, z), ((x + u) / 2 + (6 if u > x else -4), (y + v) / 2 + 8, z + 0.008), (u, v, z)], [r, r * 0.8, 0.9], 18), "head" if i > 1 else "body", CREAM, "fur")
    for t, L, bn in (("L", [(130, 366, 0.175), (138, 392, 0.195), (118, 402, 0.215), (106, 412, 0.22)], "armL"), ("R", [(92, 366, 0.14), (96, 388, 0.165), (82, 394, 0.18), (74, 402, 0.18)], "armR")): J("barm" + t, T(L, [13, 13, 10, 8], 22), bn, YEL, "fur"); [J(f"bclaw{t}{i}", T([(L[3][0] + 6 * i, L[3][1] - 3, L[3][2]), (L[3][0] - 2 + 8 * i, L[3][1] + 6, L[3][2] + 0.004), (L[3][0] - 1 + 7 * i, L[3][1] + 15, L[3][2] - 0.002)], [5, 4.5, 0.9], 12), bn, YELDK, "shell") for i in (-1, 0, 1)]
    X = lambda P: B.back(P)[0]; dep = lambda P: P @ N; poly = lambda O, front=0.0, soft=1.3: (lambda P: smoothstep(soft, -soft, U.apart(X(P), O)) * (P @ N > front))
    line_ = lambda P: np.interp(X(P)[:, 0], [120, 170, 230, 300, 380, 460, 546], [330, 300, 292, 262, 238, 244, 284]); saw = lambda P, w_: 1 - np.abs(((X(P)[:, 0] / w_) % 1) * 2 - 1); b.paint(lambda P: smoothstep(1.4, -1.4, X(P)[:, 1] - line_(P) - 52 * np.maximum(0, saw(P, 64) - 0.62) / 0.38 * np.interp(X(P)[:, 0], [140, 520], [1.2, 0.5])), RED, on=["belly", "tail"]); [b.paint(lambda P, O=O: smoothstep(1.3, -1.3, U.apart(X(P), O)) * (P @ N > -0.02), RED, on=["legL", "belly"]) for O in ([(178, 392), (214, 396), (256, 372), (240, 346), (222, 366)], [(172, 414), (206, 420), (240, 414), (268, 394), (256, 410), (232, 430)], [(186, 440), (222, 452), (240, 448), (212, 462)])]; b.paint(lambda P: smoothstep(1.3, -1.3, np.abs(X(P)[:, 1] - 412) - 7) * (P @ N < 0), RED, on=["legR"])
    el = lambda P: np.hypot((X(P)[:, 0] - 128) / 58, (X(P)[:, 1] - 392) / 70); fr = lambda P: (P @ N > 0.02); [b.paint(lambda P, r=r: smoothstep(0.03, -0.03, el(P) - r) * fr(P), c, on=["belly"]) for r, c in ((1.0, ORANGE), (0.86, CREAM), (0.62, ORANGE), (0.44, CREAM))]; b.paint(lambda P: 0.4 * smoothstep(300, 330, X(P)[:, 1]) * (X(P)[:, 0] > 280), GREENDK, on=["tail"]); b.paint(poly([(50, 300), (62, 300), (66, 314), (54, 326), (44, 316)], 0.0), MOUTH, on=["bhead", "bneck"])
    b.build(voxel=0.0068, smooth=4, band=0.0026, wband=0.032)
    EYE = [(math.cos(t), math.sin(t)) for t in np.linspace(0, 2 * math.pi, 25)[:-1]]
    def look(u, v):
        c = np.tile(srgb(YEL), (len(u), 1)); c[np.abs(v - (0.42 - 0.95 * u * u)) < 0.22] = srgb(INK); c[np.hypot((u - 0.52) / 0.40, (v + 0.52) / 0.36) < 1] = srgb("#E8543A"); return c
    L_.eyes(b, k, B, [(at(70, 297, 0.12), N * 0.98 + E * 0.05), (at(44, 296, 0.09), N * 0.3 - E * 0.95)], (0.026, 0.026), EYE, look, YEL, rimwide=1.0, cut=(0.2, 0.3), shut=0.9, lw=0.2); k.export(out)


if __name__ == "__main__":
    dracozolt(*args())
