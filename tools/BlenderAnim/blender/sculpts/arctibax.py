# Arctibax (No. 997) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/arctibax.py -- <the export's Arctibax.glb> <out.glb>
# From its two pictures: a young dragon that wears the winter. A round blue head shut in a beak of ice, one frowning yellow eye, spikes of
# clear ice standing against a dark sail at the back, and a pair of orange blades folded at each wrist. In the picture's
# pixels (560) on latias.py's shortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
BLUE, BLUELT, BLUEDK, ICE, ICELT, ICEDK, SAIL, GOLD, GOLDDK, YEL, PALE, WHITE, INK = "#6088A4", "#90B4CC", "#3E5E78", "#BCE4EE", "#EAFAFE", "#7CB0C8", "#3C4E68", "#F0A428", "#B0700C", "#F6D030", "#A8C4D0", "#FAFCFE", "#17131A"
B = L_.Short(258, 519, 0.00182, 0.84); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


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


def arctibax(src, out):
    k = Kit(src, coat="scales"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=BLUE: b.add(n, s, c, bone); T = lambda L, R, sg=28: tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=9); J = lambda n, s, bone, c, m="skin": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    P3 = lambda G: [np.array(at(*p)) for p in G]; ice = lambda n, G, bone, mg=2: stone(b, n, P3(G), bone, ICE, ICELT, ICEDK, mg)
    A("head", ell(at(122, 164, 0.0), (86 * Q, 76 * Q, 80 * Q), sub=6), "head"); A("neck", T([(142, 188, 0.0), (186, 246, 0.0), (228, 300, 0.0)], [62, 56, 64], 40), "head"); A("body", T([(214, 306, 0.0), (270, 344, 0.0), (330, 354, 0.0)], [74, 86, 70], 44)); A("tail", T([(320, 338, 0.0), (400, 304, 0.0), (480, 298, 0.0), (556, 322, 0.0)], [70, 47, 25, 1.5], 38), "tail")
    # the beak of ice: an upper mask, a hooked jaw
    for s in (1, -1): ice(f"mask{s}", [(18, 156, 0.010 * s), (40, 132, 0.030 * s), (50, 166, 0.085 * s), (92, 178, 0.128 * s), (156, 198, 0.140 * s), (142, 228, 0.128 * s), (92, 236, 0.132 * s), (40, 238, 0.090 * s), (6, 222, 0.015 * s), (4, 192, 0.0), (60, 190, 0.118 * s), (10, 236, 0.0), (90, 210, 0.05 * s)], "head"); ice(f"jaw{s}", [(8, 234, 0.004 * s), (46, 242, 0.084 * s), (96, 238, 0.118 * s), (92, 256, 0.090 * s), (64, 284, 0.022 * s), (62, 288, 0.0), (28, 262, 0.032 * s), (8, 234, 0.0), (96, 240, 0.0)], "head")
    for s in (1, -1): ice(f"brow{s}", [(72, 164, 0.140 * s), (84, 142, 0.142 * s), (120, 122, 0.132 * s), (142, 124, 0.120 * s), (120, 140, 0.146 * s), (92, 160, 0.152 * s), (84, 158, 0.115 * s), (124, 134, 0.105 * s)], "head")
    # the sail and its spikes
    J("sail", hull(P3([(238, 236, 0.030), (238, 236, -0.030), (250, 180, 0.028), (250, 180, -0.028), (286, 120, 0.024), (286, 120, -0.024), (326, 96, 0.020), (326, 96, -0.020), (356, 110, 0.020), (356, 110, -0.020), (382, 170, 0.022), (382, 170, -0.022), (394, 244, 0.026), (394, 244, -0.026), (388, 292, 0.026), (388, 292, -0.026), (260, 290, 0.03), (260, 290, -0.03)]), merge=8), "body", SAIL, "shell")
    for s in (1, -1): [ice(f"spike{s}{i}", [(x0, y0, 0.036 * s), (x1, y1, 0.036 * s), ((x0 + x1) / 2 - 2, (y0 + y1) / 2, 0.088 * s), ((x0 * 2 + x1) / 3 + (u - (x0 + x1) / 2) * 0.4, (y0 + y1) / 2 + (v - (y0 + y1) / 2) * 0.4, 0.074 * s), (u, v, w * s)], "body") for i, (x0, y0, x1, y1, u, v, w) in enumerate(((246, 244, 304, 262, 240, 96, 0.042), (286, 262, 366, 262, 362, 40, 0.040), (328, 250, 380, 272, 412, 202, 0.048)))]
    # arms and their blades
    for t, L, G, d, bn in (("L", [(196, 344, 0.080), (222, 378, 0.105), (208, 404, 0.120), (190, 412, 0.128)], [(100, 408), (166, 392), (182, 404), (150, 496), (142, 494), (150, 420), (110, 420)], 0.150, "armL"), ("R", [(150, 330, -0.055), (134, 366, -0.070), (116, 386, -0.070), (108, 396, -0.068)], [(84, 392), (92, 378), (98, 394), (76, 470), (66, 468), (72, 430), (78, 410)], -0.055, "armR")):
        A("arm" + t, T(L, [37, 30, 23, 18], 28), bn); O = G; J("bladeA" + t, hull(P3([(x, y, d + z) for x, y in ((O[0][0], O[0][1]), (O[1][0], O[1][1]), (O[2][0], O[2][1]), (O[6][0], O[6][1])) for z in (0.011, -0.011)]), merge=1), bn, GOLD, "shell"); J("bladeB" + t, hull(P3([(x, y, d + z) for x, y in ((O[1][0], O[1][1]), (O[2][0], O[2][1]), (O[5][0], O[5][1])) for z in (0.012, -0.012)] + [(x, y, d + 0.004) for x, y in ((O[3][0], O[3][1]), (O[4][0], O[4][1]))]), merge=1), bn, GOLD, "shell"); x, y, z = L[3]; [J(f"nail{t}{i}", T([(x - 4 + 9 * i, y + 4, z), (x - 10 + 9 * i, y + 24, z + 0.012), (x - 6 + 9 * i, y + 38, z + 0.012)], [7, 6, 0.9], 12), bn, ICE, "shell") for i in (-1, 0, 1)]
    # legs
    for t, L, fx, fy, d, bn, r in (("L", [(312, 380, 0.075), (320, 424, 0.095), (350, 456, 0.095), (326, 486, 0.100)], 312, 494, 0.105, "legL", 1.0), ("R", [(246, 400, -0.065), (250, 434, -0.080), (252, 458, -0.080), (244, 474, -0.080)], 236, 482, -0.075, "legR", 0.72)): A("leg" + t, T(L, [66 * r, 52 * r, 30 * r, 30 * r], 34), bn); A("foot" + t, T([L[3], (fx, fy, d + 0.008)], [30 * r, 25 * r], 26), bn); [J(f"claw{t}{i}", T([(fx + 2 + 14 * i * r, fy + 4, d + 0.026 + 0.022 * i), (fx - 16 * r + 14 * i * r, fy + 8, d + 0.036 + 0.026 * i), (fx - 34 * r + 14 * i * r, fy + 18 * r + 2, d + 0.036 + 0.028 * i)], [13 * r, 12 * r, 1.4], 16), bn, ICE, "shell") for i in (-1, 0, 1)]
    X = lambda P: B.back(P)[0]; dep = lambda P: P @ N; poly = lambda O, front=0.0, soft=1.3: (lambda P: smoothstep(soft, -soft, U.apart(X(P), O)) * (P @ N > front))
    b.paint(poly([(140, 326), (168, 290), (190, 320), (188, 356), (170, 366)], -0.02), PALE, on=["neck", "body"]); b.paint(poly([(214, 400), (260, 398), (262, 424), (236, 424)], -9), PALE, on=["body"]); b.paint(lambda P: 0.40 * smoothstep(340, 420, X(P)[:, 1]) * (X(P)[:, 0] < 300), BLUEDK, on=["body"]); b.paint(poly([(12, 186), (60, 176), (158, 206), (150, 232), (100, 246), (40, 246), (6, 230)], -9), ICE, on=["head", "neck"])
    b.build(voxel=0.0072, smooth=4, band=0.003, wband=0.036)
    EYE = [(-0.90, -0.60), (-0.95, 0.05), (-0.2, 0.40), (0.6, 0.80), (0.95, 0.45), (0.90, -0.40), (0.45, -0.85), (-0.35, -0.90)]
    def look(u, v):
        c = np.tile(srgb(YEL), (len(u), 1)); c[np.hypot((u + 0.18) / 0.34, (v + 0.02) / 0.52) < 1] = srgb(INK); return c
    L_.eyes(b, k, B, [(at(106, 178, 0.0), N * 0.96 - E * 0.24 + UP * 0.05), (at(106, 178, 0.0), -N * 0.96 - E * 0.24 + UP * 0.05)], (0.046, 0.044), EYE, look, BLUELT, rimwide=1.08, cut=(0.15, 0.2), shut=0.9, lw=0.2); k.export(out)


if __name__ == "__main__":
    arctibax(*args())
