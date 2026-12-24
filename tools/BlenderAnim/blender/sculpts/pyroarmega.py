# Mega Pyroar sculpted again from nothing, from its two pictures: a roaring lion whose mane is a bonfire of great leaves,
# red edged and gold hearted, a plume of it curling high over its head.
#   blender --background --factory-startup --python sculpts/pyroarmega.py -- <the export's Pyroar-Mega.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
MAIN, BROWNDK, TAN, TANDK, RED, REDDK, GOLD, TEAL, WHITE, MOUTH, INK = "#5E5250", "#443A3A", "#DDB676", "#A98850", "#CC1F22", "#8E1218", "#F8D048", "#2E9CC2", "#FAFAF8", "#D06070", "#17131A"
B = L_.Short(290, 548, 0.0017, 0.88); Q = B.q; at = lambda x, y, d: B.at(560 - x, y, d); E = -unit(*B.E); N = B.N; UP = np.array([0, 0, 1.0]); MX = lambda P: [(560 - x, y) for x, y in P]


def pyroarmega(src, out):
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
    LIM("body", [(260, 420, -0.020), (320, 400, -0.060), (390, 392, -0.090), (430, 396, -0.100)], [70, 62, 56, 54], "body"); A("mass", ell(at(250, 330, -0.040), (108 * Q, 60 * Q, 118 * Q), sub=5), "head", RED); LIM("neck", [(256, 300, 0.0), (270, 290, 0.040)], [56, 50], "head", TAN)
    A("head", ell(at(272, 268, 0.070), (45 * Q, 44 * Q, 47 * Q), sub=5), "head", TAN); LIM("muzzle", [(282, 272, 0.106), (298, 280, 0.140)], [28, 20], "head", TAN); LIM("jaw", [(266, 312, 0.086), (276, 326, 0.120)], [25, 16], "head", TAN); b.add("maw", ell(at(284, 304, 0.146), (24 * Q, 28 * Q, 19 * Q), rot=(0, 0, -10), sub=4), MOUTH, "head", carve=True); J("nose", ell(at(306, 268, 0.166), (9 * Q, 7 * Q, 6 * Q), sub=3), "head", INK); [J(f"fang{i}", T([(x, y, z), (x, y + v, z)], [4.5, 0.8], 10), "head", WHITE, "shell") for i, (x, y, z, v) in enumerate(((276, 292, 0.150, 13), (300, 292, 0.160, 13), (268, 320, 0.130, -11), (290, 322, 0.130, -11)))]
    # the mane: leaf over leaf, each with a heart of gold
    cup = lambda d: (lambda u_, v: d - 0.0000026 * (u_ - 290) ** 2 * 1.0 - 0.0)
    def leaf(n, L, W_, d, k_=0.60, th=0.026, back=True):
        S_ = np.array(C.spline([(*p, 0) for p in L], per=8))[:, :2]; t = np.gradient(S_, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; w = np.interp(np.linspace(0, 1, len(S_)), np.linspace(0, 1, len(W_)), W_); s = np.stack([-t[:, 1], t[:, 0]], 1); g_ = lambda f, a, z: [tuple(p) for p in np.concatenate([S_[a:z] + s[a:z] * w[a:z, None] * f, (S_[a:z] - s[a:z] * w[a:z, None] * f)[::-1]])]; m = len(S_)
        pad(b, B, n, MX(g_(1.0, 0, m))[::-1], cup(d), RED, "head", thick=th); pad(b, B, n + "g", MX(g_(k_, 0, max(4, int(m * 0.86))))[::-1], cup(d + 0.017), GOLD, "head", thick=th * 0.8)
        if back: pad(b, B, n + "b", MX(g_(0.96, 0, m))[::-1], cup(-0.10 - d * 0.3), RED, "head", thick=th)
    leaf("plume", [(276, 236), (274, 170), (252, 104), (206, 54), (146, 36), (96, 58), (36, 42)], [20, 34, 52, 52, 38, 20, 1], 0.080, 0.62); P0 = None
    for i, (L, W_, d) in enumerate((([(250, 244), (214, 208), (174, 166), (150, 92)], [12, 38, 40, 1], 0.060), ([(296, 238), (324, 208), (350, 160), (346, 104)], [12, 28, 30, 1], 0.050), ([(248, 264), (206, 272), (164, 262), (142, 208)], [14, 34, 32, 1], 0.080), ([(300, 256), (324, 266), (346, 266), (360, 238)], [12, 25, 24, 1], 0.060), ([(250, 300), (204, 320), (140, 326), (104, 240)], [18, 42, 42, 1], 0.094), ([(306, 292), (336, 318), (368, 320), (374, 260)], [16, 37, 36, 1], 0.076), ([(258, 318), (232, 366), (184, 416), (126, 418)], [20, 44, 36, 1], 0.116), ([(280, 322), (304, 376), (328, 424), (374, 456)], [20, 40, 32, 1], 0.116))): leaf(f"flame{i}", L, W_, d)
    # legs, the shaggy haunch, the tail
    for t, L, R, bn, f in (("N", [(266, 440, 0.060), (276, 480, 0.080), (274, 506, 0.086)], [44, 34, 32], "legL", (272, 528)), ("F", [(216, 436, -0.030), (188, 474, -0.026), (158, 496, -0.020)], [42, 30, 26], "legR", (142, 508)), ("hN", [(426, 402, -0.050), (430, 440, -0.040), (450, 478, -0.040), (442, 504, -0.036)], [54, 40, 23, 24], "hindL", (436, 516)), ("hF", [(370, 420, -0.150), (346, 460, -0.160), (336, 484, -0.160)], [42, 28, 24], "hindR", (328, 494))):
        LIM("limb" + t, L, R, bn, TAN); d = L[-1][2] + 0.008; A("paw" + t, ell(at(f[0], f[1], d), (33 * Q, 34 * Q, 19 * Q), sub=4), bn, TAN); [A(f"toe{t}{i}", ell(at(f[0] + i * 19, f[1] + 4, d + 0.050), (11 * Q, 14 * Q, 13 * Q), sub=3), bn, TAN) for i in (-1, 0, 1)]
    for i, (x, y, u_, v, d, r) in enumerate(((420, 384, 410, 300, -0.030, 20), (438, 380, 440, 318, -0.034, 18), (404, 392, 392, 326, -0.036, 18), (448, 396, 452, 346, -0.040, 15))): tuft(f"shag{i}", x, y, u_, v, d, r, "hindL", TAN)
    tuft("ruff", 388, 360, 402, 306, -0.080, 16, "body", MAIN); J("tail", T([(446, 380, -0.100), (464, 412, -0.106), (492, 428, -0.108), (512, 418, -0.108)], [11, 8, 7, 8], 14), "tail", MAIN, "fur"); J("tailt", T([(504, 424, -0.108), (518, 402, -0.108), (504, 366, -0.108), (516, 338, -0.108)], [9, 16, 15, 0.9], 18), "tail", TAN, "fur")
    b.paint(lambda P: smoothstep(1.4, -1.4, X(P)[:, 1] - 466 - saw(P, 26, 22)), MAIN, on=["limbF"]); b.paint(front(P2([(222, 420), (300, 420), (304, 470), (226, 470)], 3.0)), TAN, on=["body"]); b.paint(front(P2([(236, 250), (252, 262), (250, 300), (240, 306), (230, 276)]), 0.03), RED, on=["head"]); b.paint(front(P2([(250, 226), (296, 236), (290, 248), (256, 246)]), 0.03), MAIN, on=["head"])
    b.build(voxel=0.0074, smooth=4, band=0.003, wband=0.036)
    EYE = [(-0.95, -0.35), (0.0, 0.2), (0.95, 0.75), (0.95, 0.1), (0.5, -0.65), (-0.2, -0.85), (-0.7, -0.75)]
    def look(u_, v):
        c = np.tile(srgb(WHITE), (len(u_), 1)); q = np.hypot((u_ + 0.05) / 0.5, (v + 0.12) / 0.62); c[q < 1] = srgb(TEAL); c[q < 0.5] = srgb(INK); return c
    L_.eyes(b, k, B, [(at(262, 256, 0.070), N * 0.95 - E * 0.10), (at(292, 256, 0.070), N * 0.72 + E * 0.68)], (0.026, 0.022), EYE, look, "#80706E", rimwide=1.14, cut=(0.2, 0.3), shut=0.95, lw=0.24); k.export(out)


if __name__ == "__main__":
    pyroarmega(*args())
