# Grafaiai (No. 945) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/grafaiai.py -- <the export's Grafaiai.glb> <out.glb>
# From its two pictures: a lemur that signs walls. A skull of a mask with enormous green lenses rimmed in violet, a blond spike of hair, bat's ears,
# a black hooded top over teal limbs in white bands, and its fingers dipped in pink with a string of blue still running
# from its mouth. In the picture's pixels (560) on latias.py's shortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
DARK, DARKLT, DARKDK, TEAL, TEALLT, TEALDK, WHITE, WHITEDK, HAIR, HAIRDK, VIOLET, LENS, LENSLT, PINK, SLIME, INK = "#46424E", "#6E6A78", "#2A2632", "#4C6C70", "#7A9CA0", "#30484C", "#F0EEF0", "#BEBAC4", "#B4B08C", "#88845E", "#5A34B0", "#7CD8A8", "#C0F4D4", "#EC2E72", "#2CA8D0", "#17131A"
B = L_.Short(288, 524, 0.00190, 0.82); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def leaf(J, n, P, w, bone, col, thick=0.012, m="leaf", back=None):
    """A long leaf along points of the world, widest past its middle, pointed at both ends, a keel down it."""
    P = [np.array(p) for p in P]; f = np.linspace(0, len(P) - 1, 15); C = np.stack([np.interp(f, range(len(P)), [p[j] for p in P]) for j in range(3)], 1); C[1:-1] = (C[:-2] + C[1:-1] * 2 + C[2:]) / 4; t = np.gradient(C, axis=0); t = t / np.linalg.norm(t, axis=1)[:, None]; g_ = np.array(back if back is not None else N, float); s = np.cross(t, g_); s = s / np.linalg.norm(s, axis=1)[:, None]; m_ = np.cross(s, t); h = np.interp(np.linspace(0, 1, 15), [0, 0.12, 0.35, 0.62, 0.85, 1], [0.18, 0.45, 0.85, 1.0, 0.62, 0.02]) * w * Q; k_ = np.interp(np.linspace(0, 1, 15), [0, 0.5, 1], [0.7, 1, 0.1]) * thick
    V = np.concatenate([[c - a * r, c + b_ * k * 0.5, c + a * r, c - b_ * k * 0.5] for c, a, b_, r, k in zip(C, s, m_, h, k_)]); F = [[i * 4 + j, i * 4 + (j + 1) % 4, i * 4 + 4 + (j + 1) % 4, i * 4 + 4 + j] for i in range(14) for j in range(4)] + [[3, 2, 1, 0], [56, 57, 58, 59]]; J(n, (V, F), bone, col, m)


def strk(P, pts, w, soft=1.1):
    """How much of a drawn line lies on each point of the picture."""
    m = np.full(len(P), 1e9)
    for a, c in zip(pts, pts[1:]): a, c = np.array(a, float), np.array(c, float); f = np.clip(((P - a) @ (c - a)) / ((c - a) @ (c - a)), 0, 1); m = np.minimum(m, np.linalg.norm(P - a - f[:, None] * (c - a), axis=1))
    return smoothstep(soft, -soft, m - w)


def grafaiai(src, out):
    k = Kit(src, coat="fur"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=DARK: b.add(n, s, c, bone); T = lambda L, R, sg=28: tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=9); J = lambda n, s, bone, c, m="skin": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    A("hood", ell(at(250, 236, 0.02), (100 * Q, 86 * Q, 90 * Q), sub=6), "head"); A("face", ell(at(236, 238, 0.055), (92 * Q, 78 * Q, 78 * Q), sub=6), "head", WHITE); A("snout", T([(206, 248, 0.20), (194, 252, 0.235), (190, 260, 0.245)], [34, 34, 22], 32), "head", DARK); A("top", T([(296, 300, 0.0), (300, 350, 0.0), (296, 400, 0.0), (294, 420, 0.0)], [34, 48, 52, 44], 36)); A("hips", ell(at(290, 418, -0.01), (56 * Q, 50 * Q, 36 * Q), sub=5), "body", TEAL)
    # hair, ears
    for i, (x, y, u, v, r, d) in enumerate(((172, 196, 88, 126, 30, 0.03), (200, 170, 124, 78, 34, 0.03), (248, 156, 238, 36, 38, 0.02), (296, 170, 306, 56, 32, 0.0), (224, 164, 186, 110, 26, -0.04), (276, 164, 276, 86, 28, -0.05))): J(f"hair{i}", T([(x, y, d), ((x + u) / 2 + 3, (y + v) / 2, d), (u, v, d)], [r, r * 0.74, 1.2], 24), "head", HAIR, "fur")
    for s, G, w in ((1, [(322, 238, -0.02), (386, 200, -0.03), (446, 152, -0.035), (512, 90, -0.04)], (18, 74, 68, 5)), (-1, [(172, 262, 0.0), (120, 256, -0.02), (70, 230, -0.03), (6, 200, -0.035)], (16, 60, 50, 4))): V, F = T(G, w, 30); V = np.array(V); o = np.array(at(*G[1])); V = V - N * ((V - o) @ N)[:, None] * 0.80; bn = "earL" if s < 0 else "earR"; J(f"ear{s}", (V, F), bn, DARK, "fur"); V, F = T([(G[0][0] * 0.5 + G[1][0] * 0.5, G[0][1] * 0.5 + G[1][1] * 0.5, G[1][2] + 0.024), (G[1][0] * 0.6 + G[2][0] * 0.4, G[1][1] * 0.6 + G[2][1] * 0.4 + 6, G[1][2] + 0.026), (G[2][0], G[2][1], G[2][2] + 0.022)], (4, 30, 3), 22); V = np.array(V); o = np.array(at(G[1][0], G[1][1], G[1][2] + 0.024)); V = V - N * ((V - o) @ N)[:, None] * 0.80; J(f"earin{s}", (V, F), bn, DARKDK, "fur")
    # hands: one at its mouth, one on the ground, both in paint
    A("armL", T([(262, 322, 0.05), (222, 384, 0.085), (200, 404, 0.10), (172, 372, 0.135), (164, 352, 0.15)], [18, 14, 13, 11, 11], 22), "armL", TEAL); J("handL", ell(at(176, 340, 0.165), (18 * Q, 16 * Q, 17 * Q), sub=4), "armL", PINK, "skin"); [J(f"fingL{i}", T(L, R, 14), "armL", PINK, "skin") for i, (L, R) in enumerate((([(178, 334, 0.17), (184, 312, 0.185), (186, 298, 0.20)], [8, 7, 6.5]), ([(186, 340, 0.17), (198, 336, 0.18), (206, 342, 0.18), (206, 356, 0.18)], [7, 7, 6.5, 5]), ([(170, 330, 0.16), (164, 318, 0.165), (160, 330, 0.165)], [7, 6.5, 5])))]
    J("slime", T([(186, 300, 0.20), (192, 288, 0.225), (216, 286, 0.235), (238, 290, 0.215), (254, 282, 0.20)], [7, 9, 9, 9, 9], 18), "head", SLIME, "skin"); J("drip", T([(250, 282, 0.205), (252, 306, 0.205), (250, 322, 0.20)], [10, 9, 6], 16), "head", SLIME, "skin"); J("tooth", hull([np.array(at(x, y, z)) for x, y, z in ((192, 284, 0.232), (206, 284, 0.238), (198, 270, 0.236), (194, 284, 0.215), (206, 284, 0.215))], merge=1), "head", WHITE, "shell")
    A("armR", T([(310, 330, 0.05), (300, 400, 0.10), (284, 460, 0.13), (268, 508, 0.145)], [19, 15, 14, 14], 22), "armR", TEAL); J("handR", ell(at(284, 512, 0.155), (24 * Q, 19 * Q, 13 * Q), sub=4), "armR", PINK, "skin"); [J(f"fingR{i}", T(L, R, 14), "armR", c, "skin") for i, (L, R, c) in enumerate((([(280, 506, 0.165), (284, 496, 0.175), (294, 494, 0.175)], [9, 9, 7], PINK), ([(292, 506, 0.165), (300, 496, 0.17), (308, 500, 0.17)], [9, 8.5, 7], PINK), ([(304, 512, 0.155), (318, 500, 0.155), (320, 486, 0.155)], [10, 9, 8], PINK), ([(320, 488, 0.155), (320, 464, 0.155), (310, 452, 0.155), (298, 464, 0.155)], [8, 9, 10, 9], SLIME)))]
    # legs, tail
    for t, L, fx, bn, d in (("L", [(256, 416, 0.02), (220, 420, 0.05), (232, 460, 0.045), (234, 482, 0.04)], 212, "legL", 0.05), ("R", [(320, 408, 0.0), (350, 412, 0.02), (346, 456, 0.01), (344, 484, 0.01)], 376, "legR", 0.025)): A("leg" + t, T(L, [32, 31, 18, 16], 28), bn, TEAL); J("foot" + t, ell(at(fx, 488, d), (38 * Q, 34 * Q, 18 * Q), sub=5), bn, WHITE, "fur")
    J("tail", T([(338, 420, -0.05), (368, 394, -0.06), (402, 340, -0.065), (430, 296, -0.07)], [20, 24, 32, 38], 28), "tail", TEAL, "fur"); J("tailband", T([(374, 386, -0.061), (398, 346, -0.0655)], [27, 34], 28), "tail", WHITE, "fur"); [J(f"plume{i}", T([(428, 300, -0.07), ((428 + u) / 2 + 4, (300 + v) / 2 + 4, -0.066 + z), (u, v, -0.066 + z)], [30, 24, 1.2], 22), "tail", TEAL, "fur") for i, (u, v, z) in enumerate(((548, 180, 0.0), (560, 222, 0.012), (552, 314, 0.0), (484, 354, 0.012), (512, 344, -0.012), (528, 262, 0.02), (470, 188, -0.01)))]
    X = lambda P: B.back(P)[0]; dep = lambda P: P @ N; poly = lambda O, front=0.0, soft=1.3: (lambda P: smoothstep(soft, -soft, U.apart(X(P), O)) * (P @ N > front))
    b.paint(lambda P: 1.0 * (P @ N < 0.10), DARK, on=["face"]); b.paint(poly([(196, 154), (230, 148), (222, 200), (206, 206)], 0.0), WHITE, on=["hood"]); b.paint(lambda P: strk(X(P), [(212, 206), (208, 180), (214, 158)], 1.4) * (P @ N > 0.1), INK, on=["face"]); b.paint(lambda P: smoothstep(-1.2, 1.2, X(P)[:, 1] - 404 + 0.35 * np.abs(X(P)[:, 0] - 284)) * (P @ N > 0.0), TEAL, on=["top"]); [b.paint(poly(O, -9), WHITE, on=["leg"]) for O in ([(214, 392), (238, 384), (240, 402), (222, 412), (204, 414)], [(326, 384), (358, 372), (366, 392), (334, 402)])]
    from mathutils import Vector
    tree = b.skin(0.007, 4); on = lambda x, y: (lambda h: 0.0 if h is None else 0.6 - (Vector(at(x, y, 0.6)) - h).length)(tree.ray_cast(Vector(at(x, y, 0.6)), Vector(-N))[0]); Z = sibling("zekrom"); Z.B, Z.Q, Z.at = B, Q, at
    def line(n, pts, r, col, bone, s=1, up=0.0006, rays=None):
        R = [tree.ray_cast(Vector(np.array(at(x, y, 0.0)) + N * 0.5 * s), Vector(-N * s))[0] for x, y in pts]; R = [np.array(p) + N * s * up for p in R if p is not None]; J(n, tube(R, [r] * len(R), seg=8, per=5), bone, col)
    [line(f"crease{i}", L, 0.0022, DARKDK, "head") for i, L in enumerate(([(176, 226), (190, 220), (206, 228)], [(180, 238), (192, 232)]))]
    b.build(voxel=0.0066, smooth=4, band=0.0028, wband=0.032)
    EYE = [(-0.98, -0.18), (-0.55, 0.30), (-0.1, 0.72), (0.35, 0.95), (0.78, 0.78), (0.98, 0.2), (0.90, -0.45), (0.45, -0.82), (-0.15, -0.72), (-0.65, -0.48)]
    def look(u, v):
        c = np.tile(srgb(LENS), (len(u), 1)); t = np.clip((0.2 - v) / 1.1, 0, 1)[:, None]; c = c * (1 - 0.35 * t) + srgb("#D8E8A0") * 0.35 * t; c[np.hypot((u - 0.28) / 0.26, (v - 0.42) / 0.20) < 1] = srgb(LENSLT); return c
    D_ = sibling("latias").D if hasattr(sibling("latias"), "D") else None; V_, F_, _x = k.surfaces[k.name]; from mathutils.bvhtree import BVHTree; tr = BVHTree.FromPolygons(V_.tolist(), F_); E_ = []
    for p, n in ((at(284, 230, 0.15), N * 0.90 + E * 0.42 + UP * 0.05), (at(168, 236, 0.13), N * 0.62 - E * 0.78 + UP * 0.05)): n = unit(*n); E_.append((np.array(tr.ray_cast(Vector(np.array(p) + n * 0.4), Vector(-n))[0]), n))
    D_.eyes5(b, k.name, E_, (0.092, 0.080), EYE, look, "#A8E4C4", INK, rim=VIOLET, rimwide=1.17, cut=(0.35, 0.3), shut=0.80, lw=0.10); k.export(out)


if __name__ == "__main__":
    grafaiai(*args())
