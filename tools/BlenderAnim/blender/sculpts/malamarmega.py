# Mega Malamar sculpted again from nothing, from its two pictures: a squid turned upside down with a turban of dark coils
# veined in cyan light, a tapering body that shines through every colour and two long arms ending in hooks of green and of
# magenta light.
#   blender --background --factory-startup --python sculpts/malamarmega.py -- <the export's Malamar-Mega.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
MAIN, GREYLT, GREYDK, CYAN, MAGENTA, PINKLT, GREEN, GREENLT, WHITE, YEL, RED, ORANGE, BEAK, INK = "#5E5C80", "#A4A0C0", "#3E3C58", "#5CE8F4", "#D850E0", "#F4C4F6", "#34DC58", "#C0F8CC", "#ECEAF0", "#F8E44A", "#F06080", "#FA9C4A", "#C83060", "#17131A"
B = L_.Short(275, 552, 0.0017, 0.88); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def malamarmega(src, out):
    k = Kit(src, coat="fur"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=MAIN: b.add(n, s, c, bone); T = lambda L, R, sg=28: tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=9); J = lambda n, s, bone, c, m="skin": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    X = lambda P: B.back(P)[0]; P2 = lambda O, soft=1.2: (lambda P: smoothstep(soft, -soft, U.apart(X(P), O)))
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
    # the glowing body
    P0 = [at(*p) for p in ((258, 160, 0.0), (250, 200, 0.0), (244, 260, 0.0), (240, 330, 0.0), (244, 400, 0.0), (262, 462, 0.0))]; V, F = tube(P0, [r * Q for r in (46, 44, 36, 28, 19, 4)], seg=30, per=9); V = np.array(V); y = X(V)[:, 1]; st = [(150, MAIN), (178, MAIN), (196, "#B060C0"), (214, YEL), (246, RED), (276, ORANGE), (312, YEL), (352, "#58E070"), (396, CYAN), (440, "#7080F0"), (470, MAIN)]; K = np.stack([np.interp(y, [a for a, _ in st], [srgb(c)[i] for _, c in st]) for i in range(3)], 1); b.add("bodyg", outward((V, F)), None, "body", tint=K, fuse=False, surface="skin")
    LIM("core", [(258, 150, 0.0), (250, 210, 0.0), (244, 280, 0.0)], [42, 40, 30], "body"); [J(f"spot{i}", ell(at(x, y_, z), (6.5 * Q, 4 * Q, 11 * Q), sub=3), "body", "#FFFBE0") for i, (x, y_, z) in enumerate(((240, 212, 0.078), (240, 246, 0.070), (240, 276, 0.062)))]
    J("tailtip", hull([np.array(at(*p)) for p in ((262, 410, 0.0), (226, 434, 0.0), (300, 424, 0.0), (266, 550, 0.0), (258, 440, 0.020), (258, 440, -0.020), (264, 500, 0.010), (264, 500, -0.010))], merge=2), "body", WHITE, "shell")
    # the head and its turban of coils
    A("head", ell(at(234, 126, 0.030), (52 * Q, 48 * Q, 46 * Q), sub=5), "head"); A("dome", ell(at(238, 80, 0.0), (78 * Q, 70 * Q, 68 * Q), sub=5), "head"); c0 = np.array(at(240, 92, 0.0))
    for i in range(12):
        a = 2 * math.pi * i / 12 + 0.12; r_ = lambda k_, h: c0 + (E * math.cos(a) + N * math.sin(a)) * k_ * Q + UP * h * Q; J(f"coil{i}", tube([r_(16, 82), r_(56, 66), r_(80, 28), r_(74, -14), r_(48, -44), r_(34, -58)], [12 * Q, 20 * Q, 23 * Q, 20 * Q, 12 * Q, 1.2 * Q], seg=18, per=7), "head", (MAIN, GREYDK)[i % 2], "skin"); J(f"vein{i}", tube([r_(20, 90), r_(62, 78), r_(92, 34), r_(88, -8), r_(64, -36)], [2 * Q, 8 * Q, 11 * Q, 8 * Q, 0.9 * Q], seg=12, per=7), "head", CYAN)
    for i, L in enumerate(([(176, 90, 0.020), (148, 82, 0.020), (142, 56, 0.020), (158, 30, 0.020)], [(178, 116, 0.030), (154, 112, 0.034), (144, 90, 0.034)])): J(f"lock{i}", T(L, [16, 14] + ([11, 0.9] if len(L) == 4 else [0.9]), 16), "head", MAIN); J(f"lockv{i}", T([(x - 2, y_ - 1, z + 0.016) for x, y_, z in L[:-1]] + [(L[-1][0], L[-1][1] + 6, L[-1][2] + 0.006)], [6, 6] + ([5, 0.9] if len(L) == 4 else [0.9]), 12), "head", CYAN)
    J("beak", T([(232, 156, 0.090), (230, 172, 0.108), (236, 188, 0.106)], [15, 11, 1.0], 18), "head", BEAK, "shell")
    # the two fins
    for i, (L, R, d) in enumerate((([(272, 176), (312, 124), (362, 86), (436, 44)], [26, 38, 28, 1], 0.040), ([(214, 182), (174, 160), (132, 134), (92, 118)], [16, 24, 18, 1], -0.050))): flat(f"fin{i}", [(x, y_, d) for x, y_ in L], R, "body", GREYLT, 0.30, "skin", 18); flat(f"finr{i}", [(x + (-6 if i == 0 else 4), y_ - (13 if i == 0 else 9), d + 0.004) for x, y_ in L], [r * 0.62 for r in R[:-1]] + [1], "body", MAGENTA if i else "#C04080", 0.40, "skin", 16)
    # the arms: long cables to a white blade and a hook of light
    J("armL", T([(214, 194, 0.050), (230, 250, 0.076), (240, 316, 0.084), (214, 366, 0.086), (170, 354, 0.086), (154, 296, 0.086), (156, 236, 0.086), (134, 194, 0.086), (100, 200, 0.086)], [12, 10, 10, 10, 10, 9.5, 9, 8.5, 8], 16), "armL", MAIN); J("armR", T([(296, 180, -0.010), (292, 240, 0.010), (302, 306, 0.020), (344, 354, 0.024), (396, 350, 0.024), (420, 306, 0.024), (394, 236, 0.024), (380, 160, 0.024), (402, 106, 0.024), (450, 102, 0.024)], [14, 12, 11, 10.5, 10, 10, 9.5, 9, 8.5, 8], 16), "armR", MAIN)
    J("plateL", hull([np.array(at(*p)) for p in ((112, 194, 0.086), (100, 204, 0.098), (80, 206, 0.086), (72, 234, 0.090), (128, 232, 0.086), (152, 192, 0.086), (108, 212, 0.074))], merge=2), "armL", WHITE, "shell"); J("plateR", hull([np.array(at(*p)) for p in ((410, 110, 0.024), (436, 100, 0.036), (486, 112, 0.024), (498, 166, 0.024), (462, 136, 0.030), (420, 176, 0.024), (436, 120, 0.012))], merge=2), "armR", WHITE, "shell")
    def hook(n, L, R, bone, c0_, c1_):
        P = [at(*p) for p in L]; S_ = np.array(C.spline(P, per=9)); V, F = tube(P, [r * Q for r in R], seg=18, per=9); V = np.array(V); j = np.argmin(((V[:, None] - S_[None]) ** 2).sum(2), 1) / len(S_); m = smoothstep(0.55, 1.0, j)[:, None]; b.add(n, outward((V, F)), None, bone, tint=srgb(c0_) * (1 - m) + srgb(c1_) * m, fuse=False, surface="skin")
    hook("hookL", [(60, 296, 0.086), (84, 336, 0.090), (98, 326, 0.092), (90, 276, 0.092), (66, 226, 0.092), (42, 184, 0.092), (24, 178, 0.092), (22, 206, 0.092), (36, 240, 0.092)], [1.5, 11, 15, 17, 17, 16, 14, 11, 8], "armL", GREEN, GREENLT); hook("hookR", [(520, 262, 0.024), (498, 316, 0.030), (438, 328, 0.034), (376, 296, 0.036), (352, 222, 0.036), (376, 146, 0.036), (440, 108, 0.036), (506, 116, 0.036), (532, 156, 0.036), (514, 184, 0.036)], [1.5, 13, 20, 24, 25, 24, 21, 19, 17, 11], "armR", MAGENTA, PINKLT)
    b.build(voxel=0.0070, smooth=4, band=0.003, wband=0.032)
    EYE = [(-1.0, 0.7), (-0.2, 0.55), (0.6, 0.2), (1.0, -0.4), (0.3, -0.75), (-0.5, -0.6), (-0.9, 0.0)]
    def look(u_, v):
        c = np.tile(srgb(YEL), (len(u_), 1)); c[np.hypot((u_ + 0.05) / 0.24, (v + 0.0) / 0.5) < 1] = srgb(INK); return c
    L_.eyes(b, k, B, [(at(254, 150, 0.030), N * 0.94 + E * 0.30), (at(208, 150, 0.030), N * 0.90 - E * 0.40)], (0.0225, 0.0165), EYE, look, GREYLT, rimwide=1.22, cut=(0.12, 0.35), shut=1.0, lw=0.26); k.export(out)


if __name__ == "__main__":
    malamarmega(*args())
