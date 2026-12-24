# Passimian (No. 766) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/passimian.py -- <the export's Passimian.glb> <out.glb>
# From its two pictures: a forward about to throw. A lemur on three feet with a hard green rind for a helmet, war paint and a hot stare,
# a white shaggy ruff, black sleeves marked with leaves, one hand on the fruit and the tail up like a pennant. In the
# picture's pixels (560) on latias.py's shortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
WHITE, WHITEDK, BLACK, BLACKLT, LIME, LIMELT, LIMEDK, LEAF, LEAFDK, ORANGE, YEL, INK = "#F2F1EE", "#BFBEC2", "#54504E", "#7C7876", "#C4D27A", "#E2ECA8", "#8C9A48", "#38A070", "#226A48", "#EE8038", "#F4C23A", "#17131A"
B = L_.Short(280, 548, 0.00182, 0.80); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def leaf(J, n, P, w, bone, col, thick=0.012, m="leaf", back=None):
    """A long leaf along points of the world, widest past its middle, pointed at both ends, a keel down it."""
    P = [np.array(p) for p in P]; f = np.linspace(0, len(P) - 1, 15); C = np.stack([np.interp(f, range(len(P)), [p[j] for p in P]) for j in range(3)], 1); C[1:-1] = (C[:-2] + C[1:-1] * 2 + C[2:]) / 4; t = np.gradient(C, axis=0); t = t / np.linalg.norm(t, axis=1)[:, None]; g_ = np.array(back if back is not None else N, float); s = np.cross(t, g_); s = s / np.linalg.norm(s, axis=1)[:, None]; m_ = np.cross(s, t); h = np.interp(np.linspace(0, 1, 15), [0, 0.12, 0.35, 0.62, 0.85, 1], [0.18, 0.45, 0.85, 1.0, 0.62, 0.02]) * w * Q; k_ = np.interp(np.linspace(0, 1, 15), [0, 0.5, 1], [0.7, 1, 0.1]) * thick
    V = np.concatenate([[c - a * r, c + b_ * k * 0.5, c + a * r, c - b_ * k * 0.5] for c, a, b_, r, k in zip(C, s, m_, h, k_)]); F = [[i * 4 + j, i * 4 + (j + 1) % 4, i * 4 + 4 + (j + 1) % 4, i * 4 + 4 + j] for i in range(14) for j in range(4)] + [[3, 2, 1, 0], [56, 57, 58, 59]]; J(n, (V, F), bone, col, m)


def shag(J, n, c, d, r, count, size, bone, colour, up=None, lift=0.35, flat=1.0, seed=0):
    """A ring of pointed tufts round c, lying along d (a direction) with their tips outward by lift."""
    d = unit(*d); s = unit(*np.cross(d, (0.3, 0.1, 1.0) if abs(d[2]) < 0.9 else (1.0, 0.2, 0.0))); t = np.cross(d, s); c = np.array(c); rs = np.random.RandomState(seed)
    for i in range(count):
        a = i * 2 * math.pi / count + 0.2 * rs.rand(); v = s * math.cos(a) + t * math.sin(a) * flat; w = size * (0.85 + 0.35 * rs.rand()); J(f"{n}{i}", tube([c + v * r * 0.75 - d * w * 0.5, c + v * r * (0.98 + lift * 0.25) + d * w * 0.25, c + v * r * (1 + lift * 0.6) + d * w], [w * 0.42, w * 0.32, 0.0014], seg=12, per=6), bone, colour, "fur")


def passimian(src, out):
    k = Kit(src, coat="fur"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=WHITE: b.add(n, s, c, bone); T = lambda L, R, sg=28: tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=9); J = lambda n, s, bone, c, m="skin": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    hat = lambda x, y, d: at(x, y, d + 0.095); TH = lambda L, R, sg=28: T([(x, y, d + 0.095) for x, y, d in L], R, sg); A("chest", T([(150, 300, 0.0), (190, 286, 0.0), (230, 262, 0.0)], [48, 64, 60], 40), c=BLACK); A("back", T([(222, 262, 0.0), (266, 246, 0.0), (296, 246, 0.0)], [58, 50, 50], 38)); A("nape", T([(176, 280, 0.02), (146, 272, 0.05)], [46, 38], 30), "head", BLACK); A("head", ell(hat(126, 268, 0.0), (48 * Q, 46 * Q, 48 * Q), sub=5), "head"); A("snout", TH([(112, 286, 0.02), (104, 298, 0.032)], [28, 21], 26), "head", BLACK)
    # the helmet of rind, its two leaves, the ruff
    def dome(V): V = V.copy(); V[:, 2] = np.where(V[:, 2] < 0, V[:, 2] * 0.22, V[:, 2]); return V
    J("rind", ell(hat(128, 256, 0.004), (55 * Q, 52 * Q, 54 * Q), deform=dome, sub=5), "head", LIME, "shell"); leaf(J, "sprigA", [hat(148, 212, -0.01), hat(140, 176, 0.0), hat(138, 142, 0.0)], 13, "head", LEAF, 0.02); leaf(J, "sprigB", [hat(148, 212, -0.01), hat(166, 172, -0.01), hat(176, 132, -0.01)], 13, "head", LEAF, 0.02)
    for i, (x, y, u, v, z, r) in enumerate(((86, 258, 52, 240, 0.015, 17), (84, 276, 48, 272, 0.015, 16), (92, 296, 62, 304, 0.015, 15), (168, 260, 204, 242, 0.015, 18), (168, 280, 210, 276, 0.015, 17), (160, 298, 192, 308, 0.015, 16), (88, 266, 62, 256, -0.055, 15), (90, 290, 66, 296, -0.055, 14), (164, 264, 196, 256, -0.055, 16), (162, 288, 194, 292, -0.055, 16), (166, 236, 192, 208, 0.02, 16), (172, 232, 204, 222, -0.02, 16), (168, 236, 186, 204, -0.05, 14), (118, 310, 104, 330, 0.01, 14), (142, 310, 150, 334, 0.01, 15))): J(f"ruff{i}", TH([(x, y, z * 0.7), ((x + u) / 2, (y + v) / 2, z), (u, v, z)], [r, r * 0.8, 0.9], 18), "head", WHITE, "fur")
    # the near arm down to the fruit
    A("armR", T([(200, 292, 0.04), (178, 340, 0.075), (150, 382, 0.105), (126, 424, 0.125), (108, 446, 0.13)], [52, 45, 37, 30, 20], 34), "armR"); J("palmR", ell(at(96, 460, 0.13), (30 * Q, 27 * Q, 22 * Q), sub=4), "armR", BLACK, "skin"); o = np.array(at(95, 498, 0.13)); J("fruit", ell(o, (50 * Q,) * 3, sub=5), "armR", LIME, "shell")
    for i, (a, l) in enumerate(((-1.15, 0.75), (-0.45, 0.95), (0.2, 1.0), (0.8, 0.9), (1.9, 0.6))): v = E * math.sin(a) + N * math.cos(a); J(f"fingR{i}", tube([o + (UP * math.cos(t_) + v * math.sin(t_)) * 53 * Q for t_ in np.linspace(0.25, 0.35 + 1.25 * l, 5)], [11 * Q, 11 * Q, 10.5 * Q, 10 * Q, 6 * Q], seg=18, per=5), "armR", BLACK, "skin")
    [J(f"score{i}", tube([o + (UP * math.cos(t_) + (E * math.sin(a) + N * math.cos(a)) * math.sin(t_)) * 50.4 * Q for t_ in np.linspace(1.7, 2.3, 5)], [0.0008, 0.0026, 0.0028, 0.0026, 0.0008], seg=8, per=4), "armR", LIMEDK) for i, a in enumerate((-0.6, 0.1, 0.9, 2.6, 3.8, 5.0))]
    A("armL", T([(134, 308, -0.075), (100, 332, -0.10), (90, 362, -0.09), (98, 392, -0.075)], [40, 27, 20, 17], 28), "armL"); [J(f"fingL{i}", T([(98, 388, -0.075), (u - 3, v - 14, z), (u, v, z)], [12, 9, 5], 16), "armL", BLACK, "skin") for i, (u, v, z) in enumerate(((82, 410, -0.065), (94, 424, -0.05), (110, 426, -0.06), (122, 414, -0.085)))]
    # hind legs, long black feet
    for t, L, FT, d in (("R", [(290, 260, 0.055), (298, 300, 0.075), (300, 330, 0.08), (326, 376, 0.075), (344, 420, 0.075)], ((314, 438), (328, 442), (342, 442), (356, 438)), 0.075), ("L", [(262, 262, -0.055), (240, 306, -0.075), (226, 340, -0.08), (240, 372, -0.08), (244, 398, -0.08)], ((206, 402), (220, 408), (236, 410), (252, 406)), -0.08)):
        A("leg" + t, T(L, [48, 45, 38, 20, 14], 32), "leg" + t); x, y, _ = L[4]; J("foot" + t, T([(x + 2, y - 6, d), (x - 8, y + 8, d + 0.012)], [17, 17], 22), "leg" + t, BLACK, "skin"); [J(f"toe{t}{i}", T([(x - 6, y + 6, d + 0.01), (u, v - 4, d + 0.012 * i), (u - 6, v, d + 0.014 * i)], [11, 9, 7], 16), "leg" + t, BLACK, "skin") for i, (u, v) in enumerate(FT)]
    # the pennant of a tail
    L = [(290, 208, -0.02), (330, 170, -0.02), (376, 128, -0.02), (430, 98, -0.02), (476, 92, -0.02), (504, 100, -0.02)]; V, F = outward(T(L, [22, 26, 30, 34, 34, 26], 34)); V = np.array(V); x_ = B.back(V)[0][:, 0]; w = smoothstep(-1.2, 1.2, x_ - 444 - 5 * np.sin(B.back(V)[0][:, 1] / 5.0)) * smoothstep(1.2, -1.2, x_ - 504 - 5 * np.sin(B.back(V)[0][:, 1] / 5.0)); b.add("tail", (V, F), None, "tail", tint=srgb(BLACK) * (1 - w[:, None]) + srgb(WHITE) * w[:, None], fuse=False, surface="fur")
    X = lambda P: B.back(P)[0]; dep = lambda P: P @ N; poly = lambda O, front=0.0, soft=1.3: (lambda P: smoothstep(soft, -soft, U.apart(X(P), O)) * (P @ N > front))
    zz = lambda P, y, a_, k_: X(P)[:, 1] + k_ * (X(P)[:, 0] - 170) - (y + a_ * np.abs(((X(P)[:, 0] / 22) % 1) * 2 - 1)); b.paint(lambda P: smoothstep(1.3, -1.3, zz(P, 350, 14, 0.45)), BLACK, on=["armR"]); b.paint(lambda P: smoothstep(-1.3, 1.3, X(P)[:, 1] - 350 - 0.1 * (X(P)[:, 0] - 300)), BLACK, on=["legR"]); b.paint(lambda P: smoothstep(-1.3, 1.3, X(P)[:, 1] - 338), BLACK, on=["legL"]); b.paint(lambda P: smoothstep(-1.3, 1.3, X(P)[:, 1] - 358), BLACK, on=["armL"]); b.paint(lambda P: 0.4 * smoothstep(0.02, -0.14, dep(P)), WHITEDK, on=["back", "leg", "head"]); b.paint(lambda P: 0.4 * smoothstep(250, 330, X(P)[:, 1]) * (X(P)[:, 1] < 340), WHITEDK, on=["leg"])
    b.paint(poly([(92, 262), (122, 264), (154, 262), (150, 282), (134, 290), (126, 306), (100, 306), (94, 286)], 0.0), BLACK, on=["head"]); [b.paint(poly(O, 0.0), LEAF, on=["armR", "chest"]) for O in ([(172, 268), (180, 244), (202, 238), (196, 262), (174, 278)], [(136, 318), (152, 314), (172, 326), (158, 334), (142, 330)])]
    from mathutils import Vector
    tree = b.skin(0.007, 4); on = lambda x, y: (lambda h: 0.0 if h is None else 0.6 - (Vector(at(x, y, 0.6)) - h).length)(tree.ray_cast(Vector(at(x, y, 0.6)), Vector(-N))[0]); Z = sibling("zekrom"); Z.B, Z.Q, Z.at = B, Q, at
    for i, G in enumerate(([(104, 238), (108, 250), (106, 262)], [(114, 226), (114, 244), (112, 262)], [(124, 236), (118, 250), (118, 262)])): P_ = [np.array(hat(x, y, 0.0)) for x, y in G]; R_ = [p + N * math.sqrt(max(0.0, 1 - ((x - 128) * Q * 0.8 / (55 * Q)) ** 2 - ((256 - y) / 54.0 if y < 256 else 0.0) ** 2)) * 53.5 * Q for p, (x, y) in zip(P_, G)]; J(f"paint{i}", tube(R_, [1.0 * Q, 5.5 * Q, 4.5 * Q], seg=12, per=6), "head", ORANGE, "shell")
    b.build(voxel=0.007, smooth=4, band=0.0032, wband=0.036)
    EYE = [(-0.95, -0.5), (0.0, 0.1), (0.95, 0.65), (0.95, 0.0), (0.5, -0.7), (-0.3, -0.9)]
    def look(u, v):
        c = np.tile(srgb(YEL), (len(u), 1)); q = np.hypot((u + 0.02) / 0.42, (v + 0.12) / 0.5); c[q < 1] = srgb(ORANGE); c[q < 0.5] = srgb(INK); return c
    L_.eyes(b, k, B, [(hat(144, 272, 0.03), N * 0.94 + E * 0.25), (hat(102, 272, 0.03), N * 0.90 - E * 0.4)], (0.036, 0.031), EYE, look, BLACKLT, rimwide=1.08, cut=(0.2, 0.3), shut=0.9, lw=0.24); k.export(out)


if __name__ == "__main__":
    passimian(*args())
