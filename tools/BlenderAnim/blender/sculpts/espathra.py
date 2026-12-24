# Espathra (No. 956) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/espathra.py -- <the export's Espathra.glb> <out.glb>
# From its two pictures: an ostrich that tells fortunes. A white cloth over its head to the eyes, a neck ringed in orange and violet, a great
# round orange back with a scalloped edge, and behind it skirt after skirt of yellow and white. In the picture's pixels
# (560) on latias.py's shortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
ORANGE, ORANGELT, ORANGEDK, WHITE, WHITEDK, YEL, YELLT, YELDK, VIOLET, VIOLETLT, VIOLETDK, CYAN, INK = "#F2A040", "#FAC884", "#C07420", "#F4F0F2", "#C8C2CC", "#EEE448", "#F8F29A", "#C2B828", "#B294CC", "#D8C2EA", "#7E60A0", "#38D0E0", "#17131A"
B = L_.Short(262, 548, 0.00174, 0.82); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def espathra(src, out):
    k = Kit(src, coat="fur"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=ORANGE: b.add(n, s, c, bone); T = lambda L, R, sg=28: tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=9); J = lambda n, s, bone, c, m="skin": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    A("back", ell(at(296, 196, 0.0), (120 * Q, 100 * Q, 94 * Q), sub=6)); A("belly", ell(at(262, 256, 0.0), (106 * Q, 88 * Q, 76 * Q), sub=6), "body", WHITE)
    # the neck in rings, the head, the cloth
    G = np.array([at(*p) for p in ((178, 256, 0.0), (140, 246, 0.0), (106, 214, 0.0), (94, 166, 0.0), (102, 118, 0.0), (112, 72, 0.0))]); f = np.linspace(0, 5, 110); C = np.stack([np.interp(f, range(6), G[:, j]) for j in range(3)], 1)
    for _ in range(40): C[1:-1] = (C[:-2] + 2 * C[1:-1] + C[2:]) / 4
    for i, (a_, z_, c) in enumerate(((0, 12, VIOLET), (12, 40, ORANGE), (40, 58, VIOLET), (58, 86, ORANGE), (86, 97, VIOLET), (97, 110, ORANGE))): J(f"ring{i}", tube([C[j] for j in range(a_, min(z_ + 1, 110), 2)], [(24 - 8 * min(1, j / 60)) * Q for j in range(a_, min(z_ + 1, 110), 2)], seg=26, per=1), "head", c, "fur")
    A("head", ell(at(98, 56, 0.0), (37 * Q, 32 * Q, 33 * Q), sub=5), "head", VIOLET); A("beak", T([(80, 64, 0.0), (58, 78, 0.0), (36, 94, 0.0)], [23, 14, 1.4], 26), "head", VIOLET)
    c = np.array(at(106, 46, 0.0)); n_ = 72; V, F = [], []; edge = lambda a: 62 + 9 * math.cos(a) + 5 * math.sin(7 * a) if math.cos(a) > 0.02 else 62
    for sh in (1.0, 0.90):
        for i in range(15):
            for j in range(n_): a = j * 2 * math.pi / n_; f_ = i / 14; f_ = f_ if math.cos(a) > 0.02 or f_ < 0.44 else 0.44 + (f_ - 0.44) * 0.03; dn = edge(a); r = 48 * math.sin(min(1.0, f_ * 1.7) * math.pi / 2) + 14 * max(0, f_ - 0.5) + 3.2 * math.sin(7 * a) * f_; z = 42 * math.cos(min(1.0, f_ * 1.7) * math.pi / 2) - max(0, f_ - 0.58) / 0.42 * dn; V.append(c + (E * math.cos(a) * r * 1.12 + N * math.sin(a) * r * 0.92) * Q * sh + UP * (z - (1 - sh) * 30 * (1 - f_)) * Q)
    id_ = lambda s, i, j: s * 15 * n_ + i * n_ + j % n_
    for i in range(14):
        for j in range(n_): F += [[id_(0, i, j), id_(0, i + 1, j), id_(0, i + 1, j + 1), id_(0, i, j + 1)], [id_(1, i, j), id_(1, i, j + 1), id_(1, i + 1, j + 1), id_(1, i + 1, j)]]
    F += [[id_(0, 14, j), id_(1, 14, j), id_(1, 14, j + 1), id_(0, 14, j + 1)] for j in range(n_)]; F += [[id_(0, 0, j + 1), id_(1, 0, j + 1), id_(1, 0, j), id_(0, 0, j)][::1] for j in range(n_)]; J("cloth", (np.array(V), F), "head", WHITE, "fur")
    # ruff, scallops, skirts
    for i in range(10): a = i * 2 * math.pi / 10; v = UP * math.cos(a) + N * math.sin(a); o = np.array(at(182, 258, 0.0)); J(f"ruff{i}", tube([o + v * 16 * Q, o + v * 30 * Q - E * 4 * Q, o + v * 48 * Q - E * 14 * Q], [13 * Q, 10 * Q, 0.9 * Q], seg=12, per=5), "body", WHITE, "fur")
    def frill(n, x, y, r0, r1, ln, col, a0, a1, lobes, tilt, bone="body", dz=0.0):
        """A skirt: a fan of cloth from a ring behind the body, its edge in soft lobes."""
        o = np.array(at(x, y, dz)); ax_ = unit(*(E * math.cos(tilt) - UP * math.sin(tilt))); up_ = unit(*(UP * math.cos(tilt) + E * math.sin(tilt))); m_ = lobes * 10 + 1; V, F = [], []
        for sh in (0, 1):
            for i in range(8):
                for j in range(m_): g_ = j / (m_ - 1); a = a0 + (a1 - a0) * g_; q = i / 7; w = math.sin(g_ * lobes * 2 * math.pi - math.pi / 2); r = r0 + (r1 - r0) * q ** 1.15 + 4.5 * w * q; l_ = ln * q * (0.955 + 0.045 * w); V.append(o + ax_ * (l_ - sh * 5) * Q + (up_ * math.cos(a) + N * math.sin(a)) * (r - sh * 3) * Q)
        ix = lambda s, i, j: s * 8 * m_ + i * m_ + j
        for i in range(7):
            for j in range(m_ - 1): F += [[ix(0, i, j), ix(0, i + 1, j), ix(0, i + 1, j + 1), ix(0, i, j + 1)], [ix(1, i, j), ix(1, i, j + 1), ix(1, i + 1, j + 1), ix(1, i + 1, j)]]
            F += [[ix(0, i, 0), ix(1, i, 0), ix(1, i + 1, 0), ix(0, i + 1, 0)], [ix(0, i, m_ - 1), ix(0, i + 1, m_ - 1), ix(1, i + 1, m_ - 1), ix(1, i, m_ - 1)]]
        F += [[ix(0, 7, j), ix(1, 7, j), ix(1, 7, j + 1), ix(0, 7, j + 1)] for j in range(m_ - 1)] + [[ix(0, 0, j), ix(0, 0, j + 1), ix(1, 0, j + 1), ix(1, 0, j)] for j in range(m_ - 1)]; J(n, (np.array(V), F), bone, col, "fur")
    frill("skY1", 320, 214, 74, 100, 118, YEL, -2.5, 2.5, 7, 0.62); frill("skW1", 332, 226, 66, 94, 164, WHITE, -2.3, 2.3, 6, 0.72); frill("skW2", 330, 244, 58, 80, 212, WHITE, -1.9, 1.9, 4, 0.98); frill("skY2", 316, 262, 48, 66, 208, YEL, -1.7, 1.7, 3, 1.12)
    for i in range(11): a = -2.2 + 4.4 * i / 10; tl = 0.50; ax_ = unit(*(E * math.cos(tl) - UP * math.sin(tl))); up_ = unit(*(UP * math.cos(tl) + E * math.sin(tl))); o = np.array(at(296, 196, 0.0)); v = up_ * math.cos(a) * 1.02 + N * math.sin(a) * 1.02; J(f"lobe{i}", ell(o + ax_ * 76 * Q + v * 70 * Q, (27 * Q, 27 * Q, 24 * Q), sub=4), "body", ORANGE, "fur"); d_ = unit(*(ax_ * 0.72 + v * 0.7)); s_ = unit(*np.cross(d_, v)); p = o + ax_ * 72 * Q + v * 78 * Q + unit(*v) * 10 * Q; J(f"mark{i}", hull([p + d_ * 22 * Q + s_ * 13 * Q, p + d_ * 22 * Q - s_ * 13 * Q, p - d_ * 8 * Q] + [q_ + unit(*(v + ax_ * 0.4)) * 13 * Q for q_ in (p + d_ * 18 * Q + s_ * 9 * Q, p + d_ * 18 * Q - s_ * 9 * Q, p - d_ * 2 * Q)], merge=1), "body", ORANGELT, "fur")
    # striped legs
    for t, L, d, bn, K_ in (("L", [(300, 326, 0.050), (322, 372, 0.060), (312, 430, 0.065), (296, 486, 0.070)], 0.07, "legL", ((0, 0.16, VIOLET), (0.16, 0.46, WHITE), (0.46, 0.68, VIOLET), (0.68, 1, WHITE))), ("R", [(294, 330, -0.050), (276, 366, -0.060), (236, 392, -0.065), (208, 412, -0.065)], -0.065, "legR", ((0, 0.40, WHITE), (0.40, 0.62, VIOLET), (0.62, 1, WHITE)))):
        P = np.array([at(*p) for p in L]); g_ = lambda s: np.array([np.interp(s * 3, range(4), P[:, j]) for j in range(3)]); [J(f"leg{t}{i}", tube([g_(s) for s in np.linspace(a_, z_, 7)], [(17 - 3 * a_) * Q] * 7, seg=20, per=2), bn, c, "fur") for i, (a_, z_, c) in enumerate(K_)]
        x, y, _z = L[3]; J("foot" + t, T([(x, y, d), (x - 14, y + 24, d + 0.006), (x - 26, y + 40, d + 0.008)], [17, 19, 13], 24), bn, VIOLET, "fur"); [J(f"toe{t}{i}", T([(x - 20 + 12 * i, y + 32, d + 0.012 * i), (x - 36 + 12 * i, y + 50, d + 0.02 * i), (x - 48 + 14 * i, y + 58, d + 0.024 * i)], [10, 9.5, 3], 16), bn, WHITE, "shell") for i in (-1, 0.6)]
    X = lambda P: B.back(P)[0]; dep = lambda P: P @ N; poly = lambda O, front=0.0, soft=1.3: (lambda P: smoothstep(soft, -soft, U.apart(X(P), O)) * (P @ N > front))
    b.paint(lambda P: smoothstep(-1.4, 1.4, X(P)[:, 1] - 250 - 0.16 * (X(P)[:, 0] - 200) + 0.0022 * (X(P)[:, 0] - 260) ** 2 * (X(P)[:, 0] < 260)), WHITE, on=["back"]); b.paint(lambda P: smoothstep(1.4, -1.4, X(P)[:, 1] - 236 - 0.2 * (X(P)[:, 0] - 200)), ORANGE, on=["belly"]); b.paint(lambda P: 0.4 * smoothstep(280, 330, X(P)[:, 1]), WHITEDK, on=["belly"])
    b.build(voxel=0.0072, smooth=4, band=0.003, wband=0.036)
    EYE = [(math.cos(t), math.sin(t)) for t in np.linspace(0, 2 * math.pi, 25)[:-1]]
    def look(u, v):
        q = np.hypot(u, v); c = np.tile(srgb(WHITE), (len(u), 1)); c[q < 0.70] = srgb(CYAN); c[(q < 0.70) & (q > 0.52)] = srgb("#1C6E94"); c[q < 0.20] = srgb("#FFFFFF"); return c
    L_.eyes(b, k, B, [(at(80, 50, 0.0), N * 0.94 - E * 0.34), (at(80, 50, 0.0), -N * 0.94 - E * 0.34)], (0.023, 0.025), EYE, look, VIOLETLT, rimwide=1.1, cut=(0.25, 0.3), shut=0.95, lw=0.24); k.export(out)


if __name__ == "__main__":
    espathra(*args())
