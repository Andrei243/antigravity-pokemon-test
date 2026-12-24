# Dolliv (No. 929) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/dolliv.py -- <the export's Dolliv.glb> <out.glb>
# From its two pictures: an olive sprig dressed for a party. Two fat yellow olives worn like buns, a cap of leaves parted over a cream face with
# ringed eyes, a gown of long green petals whose hem turns up white, and thin lime sleeves. In the picture's pixels (560)
# on latias.py's shortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
CREAM, CREAMDK, GREEN, GREENLT, GREENDK, LIME, OLIVE, OLIVELT, OLIVEDK, WHITE, WHITEDK, INK = "#F2F6D0", "#CFD6A0", "#58B02A", "#8AD45C", "#377A16", "#A0CC38", "#F4E860", "#FCF6A4", "#C4B432", "#F6F2F6", "#C6C0CC", "#17131A"
B = L_.Short(286, 552, 0.00168, 0.90); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def leaf(J, n, P, w, bone, col, thick=0.012, m="leaf", back=None):
    """A long leaf along points of the world, widest past its middle, pointed at both ends, a keel down it."""
    P = [np.array(p) for p in P]; f = np.linspace(0, len(P) - 1, 15); C = np.stack([np.interp(f, range(len(P)), [p[j] for p in P]) for j in range(3)], 1); C[1:-1] = (C[:-2] + C[1:-1] * 2 + C[2:]) / 4; t = np.gradient(C, axis=0); t = t / np.linalg.norm(t, axis=1)[:, None]; g_ = np.array(back if back is not None else N, float); s = np.cross(t, g_); s = s / np.linalg.norm(s, axis=1)[:, None]; m_ = np.cross(s, t); h = np.interp(np.linspace(0, 1, 15), [0, 0.12, 0.35, 0.62, 0.85, 1], [0.18, 0.45, 0.85, 1.0, 0.62, 0.02]) * w * Q; k_ = np.interp(np.linspace(0, 1, 15), [0, 0.5, 1], [0.7, 1, 0.1]) * thick
    V = np.concatenate([[c - a * r, c + b_ * k * 0.5, c + a * r, c - b_ * k * 0.5] for c, a, b_, r, k in zip(C, s, m_, h, k_)]); F = [[i * 4 + j, i * 4 + (j + 1) % 4, i * 4 + 4 + (j + 1) % 4, i * 4 + 4 + j] for i in range(14) for j in range(4)] + [[3, 2, 1, 0], [56, 57, 58, 59]]; J(n, (V, F), bone, col, m)


def dolliv(src, out):
    k = Kit(src, coat="skin"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=CREAM: b.add(n, s, c, bone); T = lambda L, R, sg=28: tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=9); J = lambda n, s, bone, c, m="skin": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    A("head", ell(at(294, 206, 0.0), (94 * Q, 84 * Q, 88 * Q), sub=6), "head"); A("neck", T([(302, 280, 0.0), (304, 330, 0.0)], [22, 16], 26), "head"); A("trunk", T([(304, 320, 0.0), (304, 380, 0.0), (304, 440, 0.0)], [21, 34, 46], 34), "body", GREEN)
    # the olives, bored through at their ends
    for s, x, y, d, e in ((-1, 182, 100, -0.045, 1.12), (1, 382, 94, -0.06, 1.08)):
        c = np.array(at(x, y, d)); d_ = unit(*(E * s + N * 0.06)); s_ = unit(*np.cross(d_, UP)); V, F = ell((0, 0, 0), (1, 1, 1), sub=6); V = np.array(V); V = np.sign(V) * np.abs(V) ** np.array([0.80, 1.0, 1.0]); J(f"olive{s}", (c + d_ * V[:, :1] * 68 * e * Q + s_ * V[:, 1:2] * 58 * Q + UP * V[:, 2:] * 60 * Q, F), "head", OLIVE, "skin"); J(f"bore{s}", tube([c + d_ * 50 * e * Q, c + d_ * 58.5 * e * Q], [18 * Q, 18 * Q], seg=26, per=3), "head", OLIVEDK, "skin")
    # the cap: two leaves over the brow, one down the back, two up like ears
    def shellleaf(n, a0, a1, z0, z1, col=GREEN):
        """A leaf that lies on the head: from its crown down, between two headings, its lower edge a curve."""
        c = np.array(at(294, 206, 0.0)); V, F = [], []; m_, n_ = 14, 22
        for sh in (1.0, 0.94):
            for i in range(m_ + 1):
                for j in range(n_ + 1):
                    f = i / m_; g_ = j / n_; w = math.sin(math.pi * g_) ** 0.6; lo = z0 + (z1 - z0) * w; th = f * lo; ph = a0 + (a1 - a0) * (0.5 + (g_ - 0.5) * min(1.0, 0.25 + 1.1 * f)); r = 1.075 * sh; V.append(c + (E * math.cos(ph) * math.sin(th) * 95 + N * math.sin(ph) * math.sin(th) * 85 + UP * math.cos(th) * 89) * r * Q)
        k_ = (m_ + 1) * (n_ + 1); id_ = lambda s, i, j: s * k_ + i * (n_ + 1) + j
        for i in range(m_):
            for j in range(n_): F += [[id_(0, i, j), id_(0, i + 1, j), id_(0, i + 1, j + 1), id_(0, i, j + 1)], [id_(1, i, j), id_(1, i, j + 1), id_(1, i + 1, j + 1), id_(1, i + 1, j)]]
        for i in range(m_): F += [[id_(0, i, 0), id_(1, i, 0), id_(1, i + 1, 0), id_(0, i + 1, 0)], [id_(0, i, n_), id_(0, i + 1, n_), id_(1, i + 1, n_), id_(1, i, n_)]]
        for j in range(n_): F += [[id_(0, m_, j), id_(1, m_, j), id_(1, m_, j + 1), id_(0, m_, j + 1)], [id_(0, 0, j), id_(0, 0, j + 1), id_(1, 0, j + 1), id_(1, 0, j)]]
        J(n, (np.array(V), F), "head", col, "leaf")
    shellleaf("leafL", 1.72, 3.75, 0.62, 1.62); shellleaf("leafR", 1.42, -0.62, 0.62, 1.60); shellleaf("leafB", 3.45, 6.0, 0.9, 1.72)
    leaf(J, "earL", [at(286, 122, 0.05), at(260, 74, 0.05), at(236, 38, 0.03), at(220, 2, 0.02)], 33, "head", GREEN, 0.040); leaf(J, "earR", [at(294, 122, 0.05), at(314, 74, 0.05), at(334, 38, 0.03), at(347, 0, 0.02)], 33, "head", GREEN, 0.040)
    # the collar, sleeves
    for i, (u, v, z) in enumerate(((236, 304, 0.05), (356, 292, 0.05), (286, 334, 0.085), (328, 330, 0.08), (270, 300, -0.07), (340, 296, -0.07))): leaf(J, f"collar{i}", [at(304, 316, 0.02 if z > 0 else -0.02), at((304 + u) / 2, (316 + v) / 2 + 5, z * 0.9), at(u, v, z)], 16, "body", GREEN, 0.018)
    A("armL", T([(290, 334, 0.01), (264, 368, 0.02), (236, 402, 0.035), (214, 416, 0.045)], [10, 12, 15, 13], 22), "armL", LIME); [A(f"fingL{i}", T(L, [8, 7, 1.6], 14), "armL", LIME) for i, L in enumerate(([(218, 412, 0.045), (194, 420, 0.055), (176, 432, 0.055)], [(220, 416, 0.05), (208, 432, 0.06), (200, 436, 0.06)], [(228, 414, 0.045), (230, 432, 0.05), (226, 444, 0.05)]))]
    A("armR", T([(318, 336, 0.01), (346, 362, 0.02), (378, 380, 0.035), (400, 380, 0.045)], [10, 12, 15, 13], 22), "armR", LIME); [A(f"fingR{i}", T(L, [8, 7, 1.6], 14), "armR", LIME) for i, L in enumerate(([(396, 376, 0.045), (424, 372, 0.055), (446, 364, 0.055)], [(396, 380, 0.05), (420, 384, 0.06), (430, 380, 0.06)], [(394, 384, 0.045), (404, 396, 0.05), (414, 396, 0.05)]))]
    # the gown's petals; the outer ones curl up to show white
    for i, (a, r, w, dz) in enumerate(((3.05, 156, 46, 0), (0.10, 136, 46, 0), (2.15, 66, 30, 4), (0.95, 66, 30, 4), (1.55, 40, 26, 8), (3.95, 112, 34, 2), (5.45, 112, 34, 2), (4.7, 84, 36, 4))):
        v = E * math.cos(a) + N * math.sin(a); c = np.array(at(304, 340, 0.0)); G = [c + v * 8 * Q, c + v * (20 + r * 0.16) * Q - UP * 78 * Q, c + v * (30 + r * 0.42) * Q - UP * 150 * Q, c + v * (20 + r * 0.98) * Q - UP * (204 + dz) * Q]; leaf(J, f"petal{i}", G, w, "body", GREEN, 0.030, "leaf", back=v)
        if r > 100: H = [g_ + d_ * Q for g_, d_ in zip(G[1:], (-v * 9 - UP * 14, -v * 6 - UP * 20, -v * 5 - UP * 5))]; leaf(J, f"petalw{i}", [H[0] * 0.3 + H[1] * 0.7, H[1] * 0.45 + H[2] * 0.55 - UP * 6 * Q, H[2]], w * 0.80, "body", WHITE, 0.018, "leaf", back=v)
    for t, x, u in (("L", 292, 296), ("R", 312, 308)): A("leg" + t, T([(x, 430, 0.0), (x, 490, 0.01), (u, 548, 0.02)], [15, 12, 7], 22), "leg" + t, CREAM)
    from mathutils import Vector
    tree = b.skin(0.007, 4); on = lambda x, y: (lambda h: 0.0 if h is None else 0.6 - (Vector(at(x, y, 0.6)) - h).length)(tree.ray_cast(Vector(at(x, y, 0.6)), Vector(-N))[0]); Z = sibling("zekrom"); Z.B, Z.Q, Z.at = B, Q, at
    def line(n, pts, r, col, bone, s=1, up=0.0006, rays=None):
        R = [tree.ray_cast(Vector(np.array(at(x, y, 0.0)) + N * 0.5 * s), Vector(-N * s))[0] for x, y in pts]; R = [np.array(p) + N * s * up for p in R if p is not None]; J(n, tube(R, [r] * len(R), seg=8, per=5), bone, col)
    line("mouth", [(296, 275), (304, 274), (314, 273)], 0.0020, INK, "head"); [J(f"lash{i}", T([(x, y, z), (u, v, z + 0.001)], [2.2, 1.0], 8), "head", INK, "skin") for i, (x, y, u, v, z) in enumerate(((246, 243, 238, 239, on(243, 243) + 0.003), (358, 235, 366, 229, on(361, 234) + 0.003)))]
    b.build(voxel=0.0062, smooth=4, band=0.0026, wband=0.030)
    EYE = [(math.cos(t), math.sin(t)) for t in np.linspace(0, 2 * math.pi, 25)[:-1]]
    def look(u, v):
        c = np.tile(srgb(INK), (len(u), 1)); c[np.hypot(u / 0.42, v / 0.48) < 1] = srgb(WHITE); return c
    L_.eyes(b, k, B, [(at(348, 243, 0.1), N * 0.93 + E * 0.36), (at(258, 249, 0.1), N * 0.96 - E * 0.25)], (0.0235, 0.0245), EYE, look, CREAM, rimwide=1.0, cut=(0.25, 0.35), shut=1.1, lw=0.24); k.export(out)


if __name__ == "__main__":
    dolliv(*args())
