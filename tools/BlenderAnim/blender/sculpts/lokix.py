# Lokix (No. 920) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/lokix.py -- <the export's Lokix.glb> <out.glb>
# From its two pictures: a masked rider of a locust. A black visor with two slashes of amber, a silver bow at the belt, slate limbs in black
# plate barbed with orange, and its great jumping legs folded away at its back like a scooter's fairings. In the picture's
# pixels (560) on latias.py's shortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
BLACK, BLACKLT, BLACKDK, SLATE, SLATELT, SLATEDK, SILVER, AMBER, AMBERDK, WHITE, INK = "#46464A", "#6E6E74", "#2C2C30", "#52687C", "#7C94A8", "#364858", "#E2E4EA", "#F4A028", "#B86E10", "#F4F4F6", "#17131A"
B = L_.Short(258, 548, 0.00172, 0.86); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def strk(P, pts, w, soft=1.1):
    """How much of a drawn line lies on each point of the picture."""
    m = np.full(len(P), 1e9)
    for a, c in zip(pts, pts[1:]): a, c = np.array(a, float), np.array(c, float); f = np.clip(((P - a) @ (c - a)) / ((c - a) @ (c - a)), 0, 1); m = np.minimum(m, np.linalg.norm(P - a - f[:, None] * (c - a), axis=1))
    return smoothstep(soft, -soft, m - w)


def lokix(src, out):
    k = Kit(src, coat="shell"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=BLACK: b.add(n, s, c, bone); T = lambda L, R, sg=28: tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=9); J = lambda n, s, bone, c, m="skin": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    P3 = lambda G: [np.array(at(*p)) for p in G]; barb = lambda n, x, y, u, v, d, r, bone, e=0.0: J(n, T([(x, y, d), (u, v, d + e)], [r, 0.8], 12), bone, AMBER, "shell")
    A("head", ell(at(248, 118, 0.02), (54 * Q, 50 * Q, 54 * Q), sub=6), "head"); A("hood", T([(268, 96, -0.03), (274, 130, -0.03), (270, 170, -0.02)], [42, 47, 46], 34), "head", BLACK); A("throat", T([(256, 160, 0.0), (252, 184, 0.0)], [40, 44], 30), "head", SLATE); A("chest", T([(246, 186, 0.0), (244, 220, 0.0), (246, 258, 0.0)], [56, 64, 56], 40)); A("belly", T([(248, 266, 0.0), (252, 320, 0.0), (254, 366, 0.0)], [52, 57, 56], 38), "body", SLATE); A("tip", T([(256, 366, 0.0), (266, 420, -0.01), (274, 460, -0.015), (280, 484, -0.02)], [55, 43, 23, 6], 36))
    # antennae in two joints, banded
    for s, L in ((-1, [(206, 92, 0.03), (186, 92, 0.03), (184, 82, 0.03), (194, 40, 0.02), (201, 4, 0.02)]), (1, [(240, 86, 0.05), (232, 78, 0.05), (236, 68, 0.05), (256, 32, 0.04), (276, 0, 0.04)])):
        J(f"ant{s}", T(L, [9, 9, 9.5, 7.5, 1.2], 16), "head", BLACK, "shell"); a, c = np.array(at(*L[3])), np.array(at(*L[4])); [J(f"ring{s}{i}", tube([a + (c - a) * f, a + (c - a) * (f + 0.10)], [q * Q] * 2, seg=14, per=2), "head", SILVER, "shell") for i, (f, q) in enumerate(((0.02, 8.6), (0.30, 6.6)))]
    # the folded legs at its back
    for s, x0, y0, x1, y1, d, bn in ((1, 352, 146, 336, 312, -0.055, "legR"), (-1, 196, 176, 186, 312, -0.115, "legL")):
        V, F = T([(x0, y0, d), ((x0 + x1) / 2, (y0 + y1) / 2, d), (x1, y1, d)], [33, 32, 27], 30); V = np.array(V); o = np.array(at((x0 + x1) / 2, (y0 + y1) / 2, d)); V = V - N * ((V - o) @ N)[:, None] * 0.30; J(f"fold{s}", (V, F), bn, BLACK, "shell"); V, F = T([(x0 - 14, y0 + 6, d + 0.018), (x1 - 13, y1 - 4, d + 0.018)], [24, 19], 24); V = np.array(V); J(f"foldb{s}", (V, F), bn, BLACKDK, "shell"); [barb(f"fb{s}{i}", x0 + (x1 - x0) * f + 26 * s, y0 + (y1 - y0) * f, x0 + (x1 - x0) * f + 42 * s, y0 + (y1 - y0) * f - 26, d, 10, bn) for i, f in enumerate((0.42, 0.66, 0.90))]
    c = np.array(at(358, 148, 0.006)); J("badge", tube([c + (E * math.cos(a) * 10 + UP * math.sin(a) * 22) * Q for a in np.linspace(0, 2 * math.pi, 41)], [2.2 * Q] * 41, seg=8, per=1), "legR", SILVER, "shell"); J("slash", T([(352, 160, 0.006), (364, 136, 0.006)], [2, 2], 8), "legR", SILVER, "shell")
    # the bow and the belt
    for i, (u, v, w) in enumerate(((184, 236, 10), (262, 230, 12), (252, 308, 13), (206, 312, 8))): V, F = T([(222, 270, 0.094), ((222 + u) / 2, (270 + v) / 2, 0.112), (u, v, 0.096)], [4, w, 0.9], 20); J(f"bow{i}", (V, F), "body", SILVER, "shell")
    J("belt", tube([np.array(at(248, 268, 0.0)) + (E * math.cos(a) + N * math.sin(a)) * 56.5 * Q for a in np.linspace(0, 2 * math.pi, 49)], [4 * Q] * 49, seg=10, per=1), "body", SILVER, "shell")
    # arms: slate sleeves in black plate
    for t, S_, H_, bn, w in (("R", [(292, 204, 0.02), (330, 222, 0.035), (372, 248, 0.05)], [(364, 246, 0.05), (398, 276, 0.065), (424, 306, 0.07), (434, 318, 0.07)], "armR", 1), ("L", [(196, 206, 0.02), (182, 244, 0.035), (166, 274, 0.05)], [(168, 268, 0.05), (152, 304, 0.065), (142, 338, 0.07), (138, 350, 0.07)], "armL", -1)):
        J("sleeve" + t, T(S_, [22, 16, 9], 22), bn, SLATE, "shell"); J("plate" + t, T(H_, [10, 24, 19, 8], 26), bn, BLACK, "shell"); x, y, z = H_[2]; barb("elb" + t, x + 8 * w, y - 14, x + (24 if w > 0 else -30), y - (22 if w > 0 else 14), z, 9, bn); [J(f"claw{t}{i}", T([(H_[3][0] + 6 * i, H_[3][1] - 4, z + 0.004 * i), (H_[3][0] + 6 * i + 5 * w, H_[3][1] + 22, z + 0.008)], [6, 0.9], 12), bn, WHITE, "shell") for i in (-1, 1)]
    # legs
    for t, G, bn, w in (("L", [(202, 350, 0.02), (176, 392, 0.035), (152, 428, 0.045)], "legL", 1), ("R", [(298, 326, 0.03), (300, 380, 0.045), (302, 428, 0.05)], "legR", 1)):
        J("thigh" + t, T(G, [19, 13, 9], 22), bn, SLATE, "shell"); x, y, z = G[2]; u = (188, 492) if t == "L" else (308, 494); f_ = (178, 532) if t == "L" else (306, 534); J("shin" + t, hull(P3([(x - 7, y - 6, z + 0.010), (x + 8, y - 8, z + 0.010), (x - 7, y - 6, z - 0.010), (x + 8, y - 8, z - 0.010), (u[0] - 12, u[1], z + 0.020), (u[0] + 15, u[1] - 8, z + 0.018), (u[0] - 12, u[1], z - 0.020), (u[0] + 15, u[1] - 8, z - 0.018), (f_[0] - 9, f_[1], z + 0.022), (f_[0] + 14, f_[1], z + 0.020), (f_[0] - 9, f_[1], z - 0.018), (f_[0] + 14, f_[1], z - 0.018)]), merge=6), bn, BLACK, "shell"); [barb(f"sb{t}{i}", u[0] + 10 - 6 * i, u[1] - 8 - 18 * i, u[0] + 16 - 8 * i, u[1] - 40 - 20 * i, z - 0.004, 9, bn) for i in (0, 1)]; J("hoof" + t, hull(P3([(f_[0] - 8, f_[1] - 6, z + 0.028), (f_[0] + 10, f_[1] - 6, z + 0.028), (f_[0], f_[1] - 20, z + 0.024), (f_[0] - 6, f_[1] + 12, z + 0.044), (f_[0] + 6, f_[1] + 12, z + 0.044), (f_[0] - 8, f_[1] + 10, z), (f_[0] + 10, f_[1] + 10, z)]), merge=2), bn, WHITE, "shell")
    X = lambda P: B.back(P)[0]; dep = lambda P: P @ N; poly = lambda O, front=0.0, soft=1.3: (lambda P: smoothstep(soft, -soft, U.apart(X(P), O)) * (P @ N > front))
    b.paint(poly([(280, 92), (302, 100), (306, 150), (296, 176), (262, 184), (236, 176), (262, 166), (282, 146), (290, 120)], 0.0), SLATE, on=["head", "hood", "throat"]); zz = lambda P: 16 * np.abs(((X(P)[:, 0] / 38) % 1) * 2 - 1); b.paint(lambda P: smoothstep(-1.2, 1.2, X(P)[:, 1] - 362 - zz(P)), BLACK, on=["belly"]); b.paint(lambda P: smoothstep(1.2, -1.2, X(P)[:, 1] - 362 - zz(P)), SLATE, on=["tip"]); b.paint(lambda P: 0.7 * smoothstep(1.4, -0.2, np.abs(X(P)[:, 1] - 404 - zz(P))), BLACKDK, on=["tip"]); b.paint(lambda P: 0.8 * smoothstep(1.4, -0.2, np.abs(X(P)[:, 1] - 212)), BLACKDK, on=["chest"])
    b.build(voxel=0.0060, smooth=4, band=0.0026, wband=0.030)
    EYE = [(-0.98, -0.62), (0.0, 0.10), (0.98, 0.90), (0.98, -0.20), (0.75, -0.55), (0.0, -0.70)]
    def look(u, v):
        c = np.tile(srgb(AMBER), (len(u), 1)); c[v > 0.42 * u + 0.34] = srgb("#FFD070"); return c
    L_.eyes(b, k, B, [(at(262, 116, 0.1), N * 0.96 + E * 0.25), (at(210, 124, 0.1), N * 0.80 - E * 0.60)], (0.036, 0.027), EYE, look, BLACKLT, rimwide=1.0, cut=(0.15, 0.2), shut=0.9, lw=0.22); k.export(out)


if __name__ == "__main__":
    lokix(*args())
