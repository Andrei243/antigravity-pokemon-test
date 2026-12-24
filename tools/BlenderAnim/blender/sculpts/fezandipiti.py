# Fezandipiti (No. 1016) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/fezandipiti.py -- <the export's Fezandipiti.glb> <out.glb>
# From its two pictures: a pheasant in borrowed finery. A white neck out of a black cloak, crescents of gold for a crown, two long magenta plumes
# trailing from its brow, a chain of heavy magenta rings hung on its breast, and rust-red quills at wing and tail. In the
# picture's pixels (560) on latias.py's shortened Board, the picture turned about.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
BLACK, BLACKLT, BLACKDK, WHITE, WHITEDK, RUST, RUSTLT, RUSTDK, MAG, MAGLT, MAGDK, GOLD, GOLDLT, INK = "#3E3A3E", "#66626A", "#262328", "#F2EEF0", "#C2BCC4", "#B45420", "#DC8248", "#7C3410", "#D83CAC", "#F48CD4", "#98207A", "#E8BC2C", "#FAE68A", "#17131A"
B = L_.Short(280, 556, 0.00170, 0.80); Q = B.q; at = lambda x, y, d: B.at(560 - x, y, d); E = -unit(*B.E); N = B.N; UP = np.array([0, 0, 1.0]); MX = lambda P: [(560 - x, y) for x, y in P][::-1]


def leaf(J, n, P, w, bone, col, thick=0.012, m="leaf", back=None):
    """A long leaf along points of the world, widest past its middle, pointed at both ends, a keel down it."""
    P = [np.array(p) for p in P]; f = np.linspace(0, len(P) - 1, 15); C = np.stack([np.interp(f, range(len(P)), [p[j] for p in P]) for j in range(3)], 1); C[1:-1] = (C[:-2] + C[1:-1] * 2 + C[2:]) / 4; t = np.gradient(C, axis=0); t = t / np.linalg.norm(t, axis=1)[:, None]; g_ = np.array(back if back is not None else N, float); s = np.cross(t, g_); s = s / np.linalg.norm(s, axis=1)[:, None]; m_ = np.cross(s, t); h = np.interp(np.linspace(0, 1, 15), [0, 0.12, 0.35, 0.62, 0.85, 1], [0.18, 0.45, 0.85, 1.0, 0.62, 0.02]) * w * Q; k_ = np.interp(np.linspace(0, 1, 15), [0, 0.5, 1], [0.7, 1, 0.1]) * thick
    V = np.concatenate([[c - a * r, c + b_ * k * 0.5, c + a * r, c - b_ * k * 0.5] for c, a, b_, r, k in zip(C, s, m_, h, k_)]); F = [[i * 4 + j, i * 4 + (j + 1) % 4, i * 4 + 4 + (j + 1) % 4, i * 4 + 4 + j] for i in range(14) for j in range(4)] + [[3, 2, 1, 0], [56, 57, 58, 59]]; J(n, (V, F), bone, col, m)


def fezandipiti(src, out):
    k = Kit(src, coat="fur"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=BLACK: b.add(n, s, c, bone); T = lambda L, R, sg=28: tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=9); J = lambda n, s, bone, c, m="skin": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    X = lambda P: B.back(P)[0] * np.array([-1.0, 1.0]) + np.array([560.0, 0.0])
    A("body", T([(258, 238, 0.0), (292, 300, 0.0), (330, 372, 0.0)], [66, 82, 62], 42)); A("neck", T([(246, 238, 0.02), (232, 190, 0.02), (222, 142, 0.02), (226, 110, 0.02)], [48, 28, 21, 23], 32), "neck", WHITE); A("head", ell(at(236, 72, 0.02), (44 * Q, 38 * Q, 40 * Q), sub=5), "head"); A("face", T([(236, 92, 0.025), (262, 98, 0.03), (278, 100, 0.03)], [27, 17, 9], 28), "head", WHITE); J("bill", T([(270, 94, 0.030), (282, 100, 0.032), (286, 112, 0.032)], [10, 9, 1], 18), "head", MAG, "shell")
    # the crown of crescents
    for i, (L, r) in enumerate((([(222, 40, 0.03), (194, 34, 0.03), (188, 14, 0.03), (214, 2, 0.03)], 15), ([(206, 54, 0.03), (176, 54, 0.03), (160, 40, 0.03), (158, 24, 0.03)], 14), ([(202, 72, 0.03), (176, 84, 0.03), (160, 80, 0.03), (152, 70, 0.03)], 13), ([(232, 40, 0.0), (226, 26, 0.0), (228, 14, 0.0)], 9), ([(262, 78, 0.02), (284, 74, 0.02), (290, 52, 0.02), (270, 28, 0.02)], 14))): J(f"gold{i}", T(L, [r * 0.9, r * 1.1] + [r * 0.85] * (len(L) - 3) + [1], 22), "head", GOLD, "metal")
    # plumes of magenta from the brow
    for s, d in ((1, 0.0), (-1, -0.10)):
        z = 0.085 if s > 0 else -0.045; G = [(262, 84, z), (232, 74, z + 0.012), (206, 82, z + 0.012), (184, 110, z), (170, 142, z - 0.004), (146, 164, z - 0.004), (116, 158, z - 0.004)]; G = [(x + (72 if s < 0 and i > 2 else 0), y + (4 if s < 0 else 0), q) for i, (x, y, q) in enumerate(G)]; J(f"plume{s}", T(G, [2, 9, 10, 9, 9, 13, 9], 20), "head", MAG, "fur"); e = G[6]; [J(f"curl{s}{i}", T([(e[0] + 18 * i, e[1] + 2, e[2]), (e[0] - 10 + 18 * i, e[1] - 14, e[2]), (e[0] - 8 + 20 * i, e[1] - 30, e[2])], [9, 8, 0.9], 14), "head", MAG, "fur") for i in (0, 1)]
        J(f"tuft{s}", T([(226, 76, z + 0.006), (218, 62, z + 0.006), (214, 50, z)], [8, 6, 0.9], 14), "head", MAG, "fur"); J(f"tuftb{s}", T([(242, 76, z + 0.006), (238, 62, z + 0.006), (236, 54, z)], [7, 5, 0.9], 14), "head", MAG, "fur")
    # the cloak: folded near wing, quills; the far wing half open
    flat = lambda n, G, W_, c, bone, f_=0.6, m="fur": J(n, (lambda V, F: (np.array(V) - N * ((np.array(V) - np.array(at(*G[1]))) @ N)[:, None] * f_, F))(*T(G, W_, 26)), bone, c, m)
    flat("wingL", [(288, 200, 0.090), (318, 250, 0.135), (366, 320, 0.130), (410, 382, 0.110)], [26, 64, 62, 14], BLACK, "wingL", 0.45); [flat(f"quillL{i}", [(372, 356 + 6 * i, 0.115), (430, 346 + 10 * i, 0.120), (u, v, 0.115)], [12, 17, 5], RUST, "wingL", 0.6) for i, (u, v) in enumerate(((494, 338), (498, 354), (486, 372)))]
    flat("wingR", [(196, 216, -0.05), (152, 250, -0.075), (106, 246, -0.09), (92, 226, -0.095)], [22, 36, 40, 30], BLACK, "wingR"); flat("hand", [(150, 190, -0.095), (112, 206, -0.095), (76, 252, -0.095), (52, 300, -0.095)], [5, 30, 36, 26], BLACK, "wingR"); [flat(f"quillR{i}", [(x, y, -0.092 + 0.004 * i), ((x + u) / 2 - 4, (y + v) / 2, -0.092 + 0.004 * i), (u, v, -0.092 + 0.004 * i)], [18, 17, 5], RUST, "wingR", 0.6) for i, (x, y, u, v) in enumerate(((62, 270, 10, 402), (84, 282, 40, 360), (104, 280, 74, 342), (126, 278, 102, 338), (148, 274, 130, 334), (168, 268, 154, 326)))]
    # rust hems at the neck, magenta sash, skirts
    J("hemL", T([(184, 214, 0.03), (206, 238, 0.10), (222, 246, 0.115), (252, 226, 0.115), (284, 198, 0.085)], [3, 6, 6, 6, 3], 14), "body", RUST, "fur"); J("sash", T([(212, 244, 0.112), (214, 280, 0.135), (222, 316, 0.140)], [6, 21, 8], 24), "body", MAG, "fur"); J("sashb", T([(200, 284, 0.10), (232, 292, 0.13), (270, 312, 0.13)], [14, 17, 12], 22), "body", MAG, "fur")
    for i, (x, y, u, v, z) in enumerate(((262, 340, 288, 420, 0.07), (300, 360, 322, 424, 0.075), (340, 350, 364, 426, 0.06), (372, 350, 398, 424, 0.035), (276, 350, 296, 414, -0.06), (330, 360, 350, 420, -0.07))): flat(f"skirt{i}", [(x, y - 20, z), ((x + u) / 2, (y + v) / 2 - 6, z), (u, v, z)], [28, 28, 17], BLACK, "body", 0.5)
    # the chain of rings
    ring = lambda n, x, y, z, rx, ry, w, tl: (lambda o, a1, a2: J(n, tube([o + (a1 * math.cos(a) * rx + a2 * math.sin(a) * ry) * Q for a in np.linspace(0, 2 * math.pi, 41)], [w * Q] * 41, seg=16, per=1), "body", MAG, "metal"))(np.array(at(x, y, z)), E * math.cos(tl) + UP * math.sin(tl), -E * math.sin(tl) + UP * math.cos(tl)); ring("rA", 184, 322, 0.165, 15, 20, 7, -0.4); ring("rB", 162, 370, 0.185, 22, 26, 10, -0.2); ring("rC", 254, 324, 0.170, 16, 21, 7, 0.4); ring("rD", 274, 370, 0.190, 26, 24, 10, 0.3)
    [J(f"stud{i}", T([(x, y, z), (u, v, z)], [9, 11], 18), "body", MAG, "metal") for i, (x, y, u, v, z) in enumerate(((146, 390, 130, 400, 0.185), (164, 398, 164, 418, 0.185), (274, 396, 276, 414, 0.190), (298, 384, 318, 390, 0.190)))]
    # the tail
    flat("trainb", [(330, 380, -0.02), (356, 420, -0.02), (380, 440, -0.02)], [36, 34, 26], BLACK, "tail", 0.45); flat("train", [(366, 420, -0.02), (396, 480, -0.02), (442, 520, -0.02), (506, 522, -0.02)], [38, 32, 17, 8], RUST, "tail", 0.5); J("trainw", T([(442, 521, -0.02), (482, 522, -0.02)], [15, 10], 20), "tail", WHITE, "fur"); J("trainc", T([(480, 520, -0.02), (526, 516, -0.02), (534, 496, -0.02), (548, 506, -0.02), (550, 524, -0.02)], [10, 11, 11, 10, 1], 20), "tail", RUST, "fur"); J("traind", T([(520, 512, -0.02), (502, 496, -0.02), (504, 482, -0.02), (520, 478, -0.02)], [8, 9, 8, 1], 18), "tail", RUST, "fur")
    for t, L, d, bn in (("L", [(312, 410, 0.045), (302, 460, 0.055), (300, 508, 0.055)], 0.06, "legL"), ("R", [(290, 410, -0.030), (284, 456, -0.035), (276, 500, -0.035)], -0.03, "legR")):
        J("shank" + t, T(L, [15, 11, 10], 20), bn, RUST, "shell"); (x1, y1, z1), (x2, y2, z2) = L[1], L[2]; J("band" + t, T([(x1 * 0.8 + x2 * 0.2, y1 * 0.8 + y2 * 0.2, z1), (x1 * 0.15 + x2 * 0.85, y1 * 0.15 + y2 * 0.85, z2)], [12.5, 12], 20), bn, WHITE, "shell"); x, y, _z = L[2]
        for i, (u, v, w) in enumerate(((-54, 26, 0.0), (-22, 38, 0.035), (26, 32, 0.03))): J(f"toe{t}{i}", T([(x, y, d), (x + u * 0.5, y + v * 0.5, d + w * 0.6), (x + u, y + v, d + w)], [12, 10, 8], 18), bn, RUST, "shell"); J(f"claw{t}{i}", T([(x + u, y + v - 1, d + w), (x + u * 1.22, y + v * 1.0 + 1, d + w * 1.2), (x + u * 1.36, y + v + 14, d + w * 1.3)], [8, 7, 0.9], 14), bn, BLACK, "shell")
    dep = lambda P: P @ N; poly = lambda O, front=0.0, soft=1.3: (lambda P: smoothstep(soft, -soft, U.apart(X(P), O)) * (P @ N > front))
    b.paint(poly([(206, 96), (232, 100), (272, 88), (292, 92), (292, 130), (200, 130)], -9), WHITE, on=["head", "face"]); b.paint(poly([(192, 200), (222, 252), (270, 232), (296, 196), (240, 180)], 0.03), WHITE, on=["body"])
    from mathutils import Vector
    tree = b.skin(0.007, 4); on = lambda x, y: (lambda h: 0.0 if h is None else 0.6 - (Vector(at(x, y, 0.6)) - h).length)(tree.ray_cast(Vector(at(x, y, 0.6)), Vector(-N))[0]); Z = sibling("zekrom"); Z.B, Z.Q, Z.at = B, Q, at
    def line(n, pts, r, col, bone, s=1, up=0.0006, rays=None):
        R = [tree.ray_cast(Vector(np.array(at(x, y, 0.0)) + N * 0.5 * s), Vector(-N * s))[0] for x, y in pts]; R = [np.array(p) + N * s * up for p in R if p is not None]; J(n, tube(R, [r] * len(R), seg=8, per=5), bone, col)
    [line(f"rim{s}", [(212, 90), (232, 96), (254, 94), (270, 88)], 0.0040, RUST, "head", s) for s in (1, -1)]; [line(f"smile{s}", [(250, 106), (262, 108), (274, 104)], 0.0018, INK, "head", s) for s in (1, -1)]
    b.build(voxel=0.0060, smooth=4, band=0.0026, wband=0.030)
    EYE = [(-0.98, 0.10), (-0.5, 0.42), (0.1, 0.40), (0.98, -0.35), (0.4, -0.52), (-0.2, -0.50), (-0.7, -0.30)]
    def look(u, v):
        c = np.tile(srgb(INK), (len(u), 1)); c[np.hypot((u + 0.10) / 0.20, (v + 0.02) / 0.24) < 1] = srgb("#FFFFFF"); return c
    L_.eyes(b, k, B, [(at(242, 82, 0.02), N * 0.96 + E * 0.24), (at(242, 82, 0.02), -N * 0.96 + E * 0.24)], (0.030, 0.022), EYE, look, BLACKLT, rimwide=1.10, cut=(0.15, 0.15), shut=0.9, lw=0.24); k.export(out)


if __name__ == "__main__":
    fezandipiti(*args())
