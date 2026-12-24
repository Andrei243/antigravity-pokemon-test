# Glimmora (No. 970) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/glimmora.py -- <the export's Glimmora.glb> <out.glb>
# From its two pictures: a flower of ore that never quite opens. A fat bud of deep blue crystal petals shut at one end on a sliver of violet and
# greening toward it, silver-blue veins along each petal, and out of the other end a pointed grey face with two yellow
# lights in it. In the picture's pixels (560) on latias.py's shortened Board, the picture turned about.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
BLUE, BLUELT, BLUEDK, TEAL, VIOLET, VEIN, GREY, GREYLT, GREYDK, YEL, INK = "#2452D8", "#5C88F4", "#16308E", "#46BEB4", "#8478D0", "#6CC0F0", "#9CB2C4", "#D0DEE8", "#647C92", "#F8EC2C", "#17131A"
B = L_.Short(318, 478, 0.00206, 0.66); Q = B.q; at = lambda x, y, d: B.at(560 - x, y, d); E = -unit(*B.E); N = B.N; UP = np.array([0, 0, 1.0]); MX = lambda P: [(560 - x, y) for x, y in P][::-1]


def glimmora(src, out):
    k = Kit(src, coat="shell"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=GREY: b.add(n, s, c, bone); T = lambda L, R, sg=28: tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=9); J = lambda n, s, bone, c, m="skin": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    X = lambda P: B.back(P)[0] * np.array([-1.0, 1.0]) + np.array([560.0, 0.0])
    # petals round an axis from the shut tip to the face, each a swelling of its own
    a0, a1 = np.array(at(6, 292, 0.0)), np.array(at(398, 264, 0.0)); ax_ = unit(*(a1 - a0)); e1 = unit(*np.cross(ax_, UP)); e2 = np.cross(ax_, e1); g_ = np.linspace(0, 1, 201); h_ = 172 * np.clip(np.sin(math.pi * g_ ** 0.86), 0, 1) ** 0.62; h_[-1] = 30; h_ = np.maximum(h_, 30 * (g_ > 0.9)); PR = lambda s: np.interp(s, g_, h_); L_n = np.linalg.norm(a1 - a0)
    n_, m_, K_ = 144, 52, 6; V, C_ = [], []; surf = lambda s, a: a0 + ax_ * L_n * s + (e1 * math.cos(a) * 1.0 + e2 * math.sin(a)) * PR(s) * (0.80 + 0.20 * abs(math.cos(K_ / 2 * (a + 0.55 * s + 0.26))) ** 0.55) * Q
    for i in range(m_ + 1):
        s = i / m_; t = smoothstep(0.24, 0.05, np.array([s]))[0]
        for j in range(n_): a = j * 2 * math.pi / n_; V.append(surf(s, a)); d_ = abs(math.cos(K_ / 2 * (a + 0.55 * s + 0.26))); c = srgb(BLUE) * (1 - t) + srgb(TEAL) * t; C_.append(c * (0.62 + 0.38 * min(1.0, d_ * 2.4)))
    F = [[i * n_ + j, i * n_ + (j + 1) % n_, (i + 1) * n_ + (j + 1) % n_, (i + 1) * n_ + j] for i in range(m_) for j in range(n_)] + [list(range(n_))[::-1], [m_ * n_ + j for j in range(n_)]]; V, F = outward((np.array(V), F)); b.add("bud", (np.array(V), F), None, "body", tint=np.array(C_), fuse=False, surface="shell")
    for k_ in range(K_):
        base = (k_ + 0.5) * 2 * math.pi / K_ - 0.26 + math.pi / K_
        for i, (o, s0, s1) in enumerate(((0.26, 0.30, 0.62), (0.02, 0.26, 0.56), (-0.24, 0.34, 0.60))): J(f"vein{k_}{i}", tube([surf(s, base + o - 0.55 * s) + (surf(s, base + o - 0.55 * s) - (a0 + ax_ * L_n * s)) * 0.004 for s in np.linspace(s0, s1, 14)], [0.0012 + 0.0022 * math.sin(math.pi * j / 13) for j in range(14)], seg=6, per=1), "body", VEIN, "shell")
    J("lip", hull([surf(s, a) + (surf(s, a) - (a0 + ax_ * L_n * s)) * 0.03 for s, a in ((0.012, 1.20), (0.012, 2.1), (0.10, 1.46), (0.10, 1.94), (0.22, 1.62), (0.29, 1.52), (0.16, 1.80))] + [a0 + ax_ * L_n * 0.08], merge=3), "body", VIOLET, "shell") if (e2 @ UP) > 5 else None; J("sliver", T([(6, 294, 0.0), (40, 284, 0.106), (82, 266, 0.162), (124, 256, 0.196)], [14, 15, 10, 0.9], 22), "body", VIOLET, "shell")
    A("face", T([(376, 262, 0.0), (416, 260, 0.0), (456, 256, 0.0), (496, 252, 0.0), (528, 250, 0.0)], [46, 50, 37, 19, 1.4], 40), "head"); J("collar", T([(374, 262, 0.0), (398, 261, 0.0)], [40, 51], 40), "head", GREY, "metal"); J("ridge", tube([np.array(at(x, y - r_ * 0.98, 0.0)) for x, y, r_ in ((398, 261, 50), (426, 259, 48), (456, 256, 37), (496, 252, 19), (526, 250, 2))], [0.0045, 0.006, 0.006, 0.004, 0.001], seg=10, per=5), "head", GREYLT, "metal")
    dep = lambda P: P @ N; poly = lambda O, front=0.0, soft=1.3: (lambda P: smoothstep(soft, -soft, U.apart(X(P), O)) * (P @ N > front))
    b.paint(lambda P: 0.45 * smoothstep(262, 300, X(P)[:, 1]), GREYDK, on=["face"]); b.build(voxel=0.0062, smooth=4, band=0.0026, wband=0.030)
    EYE = [(math.cos(t), math.sin(t)) for t in np.linspace(0, 2 * math.pi, 25)[:-1]]
    def look(u, v):
        c = np.tile(srgb(YEL), (len(u), 1)); c[np.hypot(u, v) > 0.80] = srgb("#F8F6A0"); return c
    L_.eyes(b, k, B, [(at(437, 262, 0.0), N), (at(407, 258, 0.0), N)], (0.0165, 0.037), EYE, look, GREY, rimwide=1.0, cut=(0.25, 0.0), shut=0.85, lw=0.22); k.export(out)


if __name__ == "__main__":
    glimmora(*args())
