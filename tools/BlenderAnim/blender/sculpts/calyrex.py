# Calyrex (No. 898) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/calyrex.py -- <the export's Calyrex.glb> <out.glb>
# From its two pictures: a small tired king under a very great crown. A bulb of deep green twice its own height, cleft and starred with lilac,
# held in four white antlers; a fine sheep's face looking down its nose, a ruff of green beads with blue facets, a skirt of
# petals and two thin legs. In the picture's pixels (560) on latias.py's shortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
GREEN, GREENLT, GREENDK, CREAM, CREAMDK, WHITE, LILAC, LILACDK, BLUE, BLUELT, GEM, INK = "#0E6A50", "#3E9478", "#08402F", "#F0EADC", "#C2B8A4", "#FAF8F4", "#B4B2E0", "#8682BE", "#1E4A9C", "#6E9AE0", "#A8C4F0", "#17131A"
B = L_.Short(278, 492, 0.0021, 0.94); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def stone(b, n, P, bone, base, light, dark, merge=3, surface="shell"):
    """A block with flat faces from its corners, each face shaded by the way it looks."""
    V, F = hull(P, merge=merge); V = np.array(V); K = np.zeros((len(V), 3)); L = unit(*(N * 0.55 - E * 0.25 + UP * 0.6))
    for f in F:
        q = V[list(f)]; m = np.cross(q[1] - q[0], q[2] - q[0]); a = float(np.clip((m / max(1e-12, np.linalg.norm(m))) @ L, -1, 1)); K[list(f)] = srgb(base) * (1 - abs(a)) + srgb(light if a > 0 else dark) * abs(a)
    b.add(n, (V, F), None, bone, tint=K, fuse=False, surface=surface)


def sharp(P, f=0.12):
    """A line's corners kept: each is two points close by."""
    P = [np.array(p, float) for p in P]; O = [P[0]]
    for a, p, c in zip(P, P[1:], P[2:]): O += [p + (a - p) * f, p + (c - p) * f]
    return O + [P[-1]]


def ringed(c, rs, zs, n=10, q=0.2, sq=1.0):
    return [np.array(c) + (E * math.cos(a) + N * math.sin(a) * sq) * r * Q - UP * z * Q for r, z in zip(rs, zs) for a in np.linspace(0, 2 * math.pi, n + 1)[:-1] + q]


def calyrex(src, out):
    k = Kit(src, coat="fur"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=CREAM: b.add(n, s, c, bone); T = lambda L, R, sg=28: tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=9); J = lambda n, s, bone, c, m="skin": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    A("bulbA", ell(at(238, 168, 0.0), (94 * Q, 104 * Q, 95 * Q), sub=6), "head", GREEN); A("bulbB", ell(at(316, 166, 0.0), (92 * Q, 104 * Q, 95 * Q), sub=6), "head", GREEN)
    A("head", ell(at(280, 286, 0.0), (34 * Q, 33 * Q, 31 * Q), sub=5), "head"); A("snout", T([(268, 286, 0.035), (246, 292, 0.055), (236, 295, 0.066)], [20, 12, 7], 26), "head"); J("nose", ell(at(233, 292, 0.072), (4.5 * Q, 4 * Q, 3.6 * Q), sub=3), "head", BLUE, "skin"); A("neck", T([(280, 300, 0.0), (280, 340, 0.0)], [16, 20], 24)); A("body", ell(at(280, 350, 0.0), (29 * Q, 28 * Q, 27 * Q), sub=5))
    # antlers
    for i, (L, r) in enumerate((([(262, 264, 0.04), (220, 250, 0.08), (164, 212, 0.10), (142, 180, 0.09), (131, 148, 0.08)], 10), ([(286, 262, 0.05), (308, 238, 0.13), (326, 190, 0.215), (336, 148, 0.225), (341, 106, 0.205)], 12), ([(296, 264, -0.02), (340, 250, -0.02), (392, 210, -0.02), (416, 180, -0.02), (430, 146, -0.02)], 10), ([(274, 264, -0.05), (250, 238, -0.13), (232, 190, -0.215), (222, 150, -0.225), (216, 110, -0.205)], 12))): J(f"antler{i}", T(L, [r * 0.8, r * 1.1, r * 1.1, r * 0.95, 0.9], 24), "head", CREAM, "shell"); J(f"tip{i}", T([L[3], ((L[3][0] + L[4][0]) / 2, (L[3][1] + L[4][1]) / 2, (L[3][2] + L[4][2]) / 2 + 0.001), L[4]], [r * 0.99, r * 0.60, 0.95], 22), "head", WHITE, "shell")
    # the ruff of beads, each with its blue facets
    n_ = 11; c = np.array(at(282, 306, 0.0))
    for i in range(n_):
        a = i * 2 * math.pi / n_ + 0.18; v = E * math.cos(a) + N * math.sin(a); p = c + v * 39 * Q + UP * (0.36 * (v @ E) * 38 - 15) * Q; r = (16.5 + 2.5 * (v @ E)) * Q; J(f"bead{i}", ell(p, (r, r, r), sub=4), "body", GREEN, "shell"); t = unit(*np.cross(UP, v)); o = p + v * r * 0.42 
        stone(b, f"gem{i}", [o + (t * math.cos(h) + UP * math.sin(h)) * r * 0.98 for h in (math.pi / 2, math.pi / 2 + 2.094, math.pi / 2 + 4.189)] + [o + v * r * 0.78], "body", BLUE, GEM, BLUE, 1)
    # arms, skirt, legs
    J("armL", T([(258, 326, 0.04), (246, 344, 0.05), (247, 366, 0.055)], [10, 11, 9], 20), "armL", GREEN, "fur"); J("handL", ell(at(248, 370, 0.056), (7 * Q, 7 * Q, 8 * Q), sub=3), "armL", WHITE, "fur"); J("armR", T([(302, 322, 0.02), (322, 324, 0.03), (340, 324, 0.03)], [10, 11, 9], 20), "armR", GREEN, "fur"); J("handR", ell(at(344, 324, 0.03), (8 * Q, 7 * Q, 7 * Q), sub=3), "armR", WHITE, "fur")
    for i in range(8):
        a = i * 2 * math.pi / 8 + 0.36; v = E * math.cos(a) + N * math.sin(a); t = unit(*np.cross(UP, v)); d_ = unit(*(v * 0.80 - UP * (0.62 if i % 2 else 0.32))); f = unit(*np.cross(t, d_)); o = np.array(at(280, 338, 0.0)) + v * 16 * Q; ln = 74 * Q
        for nm, w, lo, hi, z, col in (("rim", 17, 0.0, 1.0, 0.0, BLUE), ("petal", 12.5, 0.06, 0.86, 0.0022, LILAC), ("vein", 5, 0.10, 0.62, 0.0040, WHITE)): O = [(0.0, lo), (0.7, lo + 0.28 * (hi - lo)), (1.0, lo + 0.55 * (hi - lo)), (0.62, lo + 0.80 * (hi - lo)), (0.0, hi), (-0.62, lo + 0.80 * (hi - lo)), (-1.0, lo + 0.55 * (hi - lo)), (-0.7, lo + 0.28 * (hi - lo))]; J(f"{nm}{i}", hull([o + t * x * w * Q + d_ * y * ln + f * (z + 0.0045) * g_ for x, y in O for g_ in (-1, 1)], merge=1), "body", col, "leaf")
    for s, x, u in (("L", 267, 264), ("R", 293, 291)): A("leg" + s, T([(x, 366, 0.0), (x, 420, 0.0), (u, 486, 0.004)], [10, 7.5, 7], 20), "leg" + s, WHITE)
    X = lambda P: B.back(P)[0]; dep = lambda P: P @ N; poly = lambda O, front=0.0, soft=1.3: (lambda P: smoothstep(soft, -soft, U.apart(X(P), O)) * (P @ N > front))
    ax = lambda P: np.stack([(P - np.array(at(277, 74, 0.0))) @ E, (P - np.array(at(277, 74, 0.0))) @ N], 1) / Q; an = lambda P: np.arctan2(ax(P)[:, 1], ax(P)[:, 0]); st = lambda P, r0: np.hypot(*ax(P).T) - r0 - 20 * np.cos(an(P) * 4 + 0.6); top = lambda P: (X(P)[:, 1] < 130); b.paint(lambda P: smoothstep(1.4, -1.4, st(P, 56)) * top(P), BLUE, on=["bulb"]); b.paint(lambda P: smoothstep(1.4, -1.4, st(P, 50)) * top(P), LILAC, on=["bulb"]); b.paint(lambda P: 0.5 * smoothstep(190, 256, X(P)[:, 1]), GREENDK, on=["bulb"]); b.paint(lambda P: 0.45 * smoothstep(352, 378, X(P)[:, 1]), CREAMDK, on=["body"]); b.paint(poly([(238, 292), (262, 280), (276, 292), (272, 312), (250, 312), (238, 306)], -9), WHITE, on=["head", "snout"])
    b.build(voxel=0.0062, smooth=4, band=0.0028, wband=0.030)
    EYE = [(-0.95, -0.2), (-0.3, 0.45), (0.5, 0.6), (0.98, 0.35), (0.6, -0.35), (-0.2, -0.6)]
    def look(u, v):
        q = np.hypot((u + 0.08) / 0.5, v / 0.62); c = np.tile(srgb(WHITE), (len(u), 1)); c[q < 1] = srgb("#3C68C4"); c[q < 0.5] = srgb("#16285C"); return c
    L_.eyes(b, k, B, [(at(277, 281, 0.05), N * 0.95 + E * 0.05), (at(248, 282, 0.03), N * 0.45 - E * 0.9)], (0.027, 0.020), EYE, look, CREAM, rimwide=1.08, cut=(0.2, 0.25), shut=0.95, lw=0.24); k.export(out)


if __name__ == "__main__":
    calyrex(*args())
