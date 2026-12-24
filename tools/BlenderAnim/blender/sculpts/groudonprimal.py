# Primal Groudon sculpted again from nothing, from its two pictures: the continent bent forward on its haunches, black below
# and red above with magma alight in every seam, a plated helm, long white claws, black spikes and four red blades on its
# tail.
#   blender --background --factory-startup --python sculpts/groudonprimal.py -- <the export's Groudon-Primal.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
MAIN, REDDK, BLACK, BLACKLT, MAGMA, MAGMADK, WHITE, GREY, ORANGE, INK = "#DC2440", "#981428", "#2C2A30", "#46434C", "#FAE48A", "#F2A848", "#F6F4F6", "#B8B4BC", "#F07030", "#17131A"
B = L_.Short(270, 548, 0.0019, 0.82); Q = B.q; at = lambda x, y, d: B.at(560 - x, y, d); E = -unit(*B.E); N = B.N; UP = np.array([0, 0, 1.0]); MX = lambda P: [(560 - x, y) for x, y in P]


def groudonprimal(src, out):
    k = Kit(src, coat="fur"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=MAIN: b.add(n, s, c, bone); T = lambda L, R, sg=28: tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=9); J = lambda n, s, bone, c, m="skin": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    X = lambda P: B.back(P)[0] * np.array([-1.0, 1.0]) + np.array([560.0, 0.0]); P2 = lambda O, soft=1.2: (lambda P: smoothstep(soft, -soft, U.apart(X(P), O)))
    def plate(n, O, z, bone, col, th=0.012, m="metal", lean=None):
        """A plate in the picture's plane, thick in its middle; z a depth, or a rule of X and Y."""
        O = np.array(O, float); c = O.mean(0); d = z if callable(z) else (lambda x, y: z); R = []
        for f, e in ((1.0, 0.0022), (0.55, th)):
            for x, y in c + (O - c) * f: R += [np.array(at(x, y, d(x, y))) + N * e, np.array(at(x, y, d(x, y))) - N * e]
        J(n, hull(R, merge=4), bone, col, m)
    def tuft(n, x, y, u, v, d, r, bone, col, e=0.0): J(n, T([(x, y, d), ((x + u) / 2 + 2, (y + v) / 2, d + 0.010 + e / 2), (u, v, d + e)], [r, r * 0.72, 0.9], 13), bone, col, "fur")
    def flat(n, L, R, bone, col, f=0.35, m="metal", sg=18):
        P = [at(*p) for p in L]; S = np.array(C.spline(P, per=14)); V, F = tube(P, [r * Q for r in R], seg=sg, per=9); V = np.array(V); i = np.argmin(((V[:, None] - S[None]) ** 2).sum(2), 1); o = (V - S[i]) @ N; J(n, (V - np.outer(o * (1 - f), N), F), bone, col, m)
    LIM = lambda n, L, R, bone, c=None, sg=26: A(n, T(L, R, sg), bone, *(() if c is None else (c,)))
    saw = lambda P, w=12, p=20, i=0: w * np.abs(((X(P)[:, i] / p) % 1) * 2 - 1); front = lambda f, z=0.0: (lambda P: f(P) * (P @ N > z)); above = lambda y, k=0.0, x0=0.0, soft=1.5: (lambda P: smoothstep(soft, -soft, X(P)[:, 1] - y - k * (X(P)[:, 0] - x0) - saw(P)))
    LIM("body", [(300, 440, 0.0), (340, 390, 0.0), (384, 330, 0.0), (436, 300, 0.0)], [80, 80, 70, 52], "body"); LIM("tail", [(300, 446, 0.0), (220, 468, 0.0), (140, 446, 0.0), (80, 412, 0.0), (28, 386, 0.0)], [78, 54, 42, 28, 4], "tail"); LIM("neck", [(430, 300, 0.0), (468, 288, 0.0)], [52, 44], "head"); A("head", ell(at(484, 288, 0.0), (44 * Q, 42 * Q, 38 * Q), sub=5), "head"); LIM("jaw", [(486, 312, 0.0), (520, 326, 0.0)], [28, 16], "head", BLACK); LIM("snout", [(500, 290, 0.0), (538, 306, 0.0)], [34, 20], "head")
    # the helm: plates over the brow, a beak, cheeks that hang
    H_ = lambda n, P, c=MAIN, bone="head", m_=3: J(n, hull([np.array(at(*p)) for p in P], merge=m_), bone, c, "shell")
    H_("brow", [(456, 262, 0.050), (456, 262, -0.050), (520, 262, 0.046), (520, 262, -0.046), (552, 300, 0.012), (552, 300, -0.012), (548, 318, 0.0), (500, 290, 0.058), (500, 290, -0.058), (470, 246, 0.020), (470, 246, -0.020), (530, 250, 0.0)])
    for s in (1, -1): H_(f"cheek{s}", [(448, 268, 0.054 * s), (474, 272, 0.076 * s), (482, 300, 0.076 * s), (478, 356, 0.064 * s), (462, 358, 0.060 * s), (454, 310, 0.064 * s), (466, 300, 0.048 * s)])
    for i, (x, u_, v, d) in enumerate(((470, 472, 226, 0.0), (488, 506, 226, 0.020), (488, 506, 226, -0.020), (506, 536, 240, 0.034), (506, 536, 240, -0.034))): J(f"horn{i}", hull([np.array(at(x - 12, 262, d + 0.010)), np.array(at(x - 12, 262, d - 0.010)), np.array(at(x + 16, 262, d + 0.010)), np.array(at(x + 16, 262, d - 0.010)), np.array(at(u_, v, d * 1.3))], merge=2), "head", MAIN, "shell")
    [J(f"tooth{s}{i}", T([(516 + 9 * i, 316 + 2 * i, 0.024 * s), (517 + 9 * i, 328 + 2 * i, 0.023 * s)], [4, 0.7], 10), "head", WHITE, "shell") for s in (1, -1) for i in range(3)]
    # arms
    LIM("armN", [(376, 330, 0.100), (356, 356, 0.150), (360, 398, 0.170)], [44, 40, 30], "armL"); LIM("armF", [(430, 330, -0.080), (478, 366, -0.110), (494, 394, -0.120)], [40, 31, 25], "armR", BLACK)
    for bn, c, L in (("armL", (362, 404, 0.172), ((340, 462, 0.190), (362, 470, 0.206), (386, 468, 0.196), (404, 432, 0.180))), ("armR", (496, 398, -0.120), ((490, 446, -0.106), (508, 452, -0.110), (522, 440, -0.126)))): [J(f"claw{bn}{i}", T([c, tuple((np.array(c) * 0.55 + np.array(z) * 0.45)), z], [15, 13, 1.0], 16), bn, WHITE, "shell") for i, z in enumerate(L)]
    # legs
    for t, x, y, d, r, bn, f in (("N", 282, 460, 0.110, 52, "legL", (266, 530)), ("F", 436, 460, -0.070, 52, "legR", (456, 516))): LIM("leg" + t, [(x, y - 14, d), (x - 4 if t == "N" else x + 8, y + 36, d + 0.010)], [r, r * 0.80], bn); A("foot" + t, ell(at(f[0], f[1] - 10, d + 0.020), (r * 0.84 * Q, r * 0.84 * Q, 22 * Q), sub=4), bn); [J(f"toe{t}{i}", T([(f[0] + i * 24, f[1] - 6, d + 0.056 - 0.010 * abs(i)), (f[0] + i * 27, f[1] + 2, d + 0.088 - 0.014 * abs(i)), (f[0] + i * 29, f[1] + 14, d + 0.104 - 0.016 * abs(i))], [13, 12, 1.4], 16), bn, WHITE, "shell") for i in (-1, 0, 1)]
    # black spikes along the flanks, red blades on the tail
    for s in (1, -1):
        for i, (x, y, u_, v, z, r) in enumerate(((392, 300, 356, 296, 0.110, 14), (430, 292, 396, 288, 0.092, 14), (470, 296, 432, 290, 0.074, 14), (326, 350, 280, 362, 0.136, 15), (318, 386, 262, 400, 0.142, 15), (236, 440, 186, 420, 0.096, 14), (170, 432, 112, 410, 0.078, 15), (150, 454, 96, 440, 0.070, 13), (90, 416, 12, 382, 0.040, 15))): J(f"spike{s}{i}", T([(x, y, z * s), ((x + u_) / 2, (y + v) / 2, (z + 0.016) * s), (u_, v, (z + 0.026) * s)], [r, r * 0.8, 0.9], 14), "body" if i < 5 else "tail", BLACK, "shell")
    for i, (x, y, u_, v, d) in enumerate(((66, 398, 16, 330, 0.030), (92, 398, 50, 310, 0.012), (116, 398, 92, 306, -0.012), (138, 402, 132, 306, -0.030), (120, 420, 180, 372, 0.040))): J(f"blade{i}", hull([np.array(at(x - 16, y, d + 0.008)), np.array(at(x - 16, y, d - 0.008)), np.array(at(x + 16, y, d + 0.008)), np.array(at(x + 16, y, d - 0.008)), np.array(at((x + u_) / 2 - 11, (y + v) / 2, d + 0.007)), np.array(at((x + u_) / 2 + 13, (y + v) / 2, d - 0.007)), np.array(at(u_, v, d))], merge=2), "tail", MAIN if i < 4 else BLACK, "shell")
    # what is painted: black below a line, magma along it and in rings and cells
    lx_, ly_ = [20, 80, 140, 210, 270, 310, 340, 390, 440, 480], [392, 416, 440, 452, 420, 380, 340, 316, 300, 296]; h = lambda P: X(P)[:, 1] - np.interp(X(P)[:, 0], lx_, ly_); ALL = ["body", "tail", "neck"]; b.paint(lambda P: smoothstep(-1.5, 1.5, h(P)), BLACK, on=ALL); b.paint(lambda P: smoothstep(1.5, -1.5, np.abs(h(P) + 2 + 4 * np.sin(X(P)[:, 0] / 7)) - 5), MAGMA, on=ALL)
    cell = lambda P: np.minimum(np.abs(((X(P)[:, 0] * 0.8 + X(P)[:, 1] * 0.6) / 44 + 0.12 * np.sin(X(P)[:, 1] / 9)) % 1 - 0.5) * 44, np.abs(((X(P)[:, 0] * -0.6 + X(P)[:, 1] * 0.8 + (P @ N) * 300) / 40 + 0.12 * np.sin(X(P)[:, 0] / 8)) % 1 - 0.5) * 40); b.paint(lambda P: smoothstep(1.3, -1.3, cell(P) - 4.5) * (h(P) < -6), MAGMA, on=ALL)
    def ring(c, r, on, o=N): c = np.array(c); b.paint(lambda P: smoothstep(1.4, -1.4, np.abs(np.linalg.norm((P - c) - np.outer((P - c) @ o, o), axis=1) / Q - r) - 5) * ((P - c) @ o > -0.02), MAGMA, on=on)
    ring(at(282, 452, 0.17), 30, ["legN"]); ring(at(362, 352, 0.18), 25, ["armN"]); ring(at(440, 452, -0.14), 28, ["legF"], -N); [b.paint(lambda P, x=x, bn=bn, y=y: smoothstep(1.4, -1.4, np.abs(X(P)[:, 0] - x) - 3.5) * (X(P)[:, 1] > y), MAGMA, on=[bn]) for x, bn, y in ((262, "legN", 486), (284, "legN", 486), (302, "legN", 486), (346, "armN", 380), (362, "armN", 380), (378, "armN", 380), (430, "legF", 484), (456, "legF", 484))]
    b.paint(front(P2([(506, 312), (540, 318), (540, 340), (510, 344)]), -9), ORANGE, on=["jaw"])
    b.build(voxel=0.0080, smooth=4, band=0.003, wband=0.038)
    EYE = [(-1.0, 0.6), (-0.3, 0.6), (0.5, 0.3), (1.0, -0.3), (0.4, -0.75), (-0.4, -0.7), (-0.9, 0.0)]
    def look(u, v):
        c = np.tile(srgb(MAGMA), (len(u), 1)); q = np.hypot(u / 0.42, v / 0.5); c[q < 1] = srgb(ORANGE); c[q < 0.4] = srgb(INK); return c
    A2 = lambda s: ell(at(496, 284, 0.050 * s), (17 * Q, 13 * Q, 13 * Q), sub=4); L_.eyes(b, k, B, [(at(492, 286, 0.0), N * s * 0.95 + E * 0.24 + UP * -0.04) for s in (1, -1)], (0.026, 0.021), EYE, look, REDDK, rimwide=1.2, cut=(0.12, 0.35), shut=1.0, lw=0.26); k.export(out)


if __name__ == "__main__":
    groudonprimal(*args())
