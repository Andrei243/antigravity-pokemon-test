# Mega Salamence sculpted again from nothing, from its two pictures: a blue dragon slung under one great red crescent of a
# wing, grey plates bound round its breast, a long horned head stretched out before it.
#   blender --background --factory-startup --python sculpts/salamencemega.py -- <the export's Salamence-Mega.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
MAIN, BLUELT, BLUEDK, RED, REDLT, REDDK, GREY, GREYDK, WHITE, YEL, INK = "#2E8CC8", "#5CB0E4", "#1E5E8E", "#DA3440", "#F0626A", "#9A1C2A", "#C4C2C6", "#8C8A92", "#FAFAF8", "#F4C83C", "#17131A"
B = L_.Short(280, 520, 0.0018, 0.82); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def salamencemega(src, out):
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
    slope = lambda x, y: -0.0014 * (np.asarray(y, float) - 300) * -1.0
    O = [(80, 158), (130, 130), (200, 110), (270, 106), (340, 114), (410, 138), (470, 180), (510, 234), (526, 290), (516, 350), (484, 400), (430, 436), (360, 454), (290, 458), (220, 448), (150, 420), (92, 376), (48, 324), (20, 268), (16, 230), (32, 206), (44, 250), (74, 300), (120, 338), (172, 358), (222, 362), (280, 356), (320, 330), (340, 288), (340, 248), (318, 206), (280, 180), (224, 164), (150, 156)]
    O = [tuple(p[:2]) for p in C.spline([(*p, 0) for p in O[:14]], per=4)] + [tuple(p[:2]) for p in C.spline([(*p, 0) for p in O[14:20]], per=4)] + [tuple(p[:2]) for p in C.spline([(*p, 0) for p in O[20:]], per=4)]; pad(b, B, "wing", O, slope, RED, "body", thick=0.016, step=7.0)
    LIM("body", [(232, 326, 0.050), (280, 338, 0.056), (340, 352, 0.060), (396, 368, 0.060)], [32, 43, 45, 32], "body"); LIM("neck", [(236, 326, 0.050), (206, 304, 0.050), (176, 288, 0.050)], [30, 22, 20], "head"); A("head", ell(at(166, 284, 0.050), (27 * Q, 24 * Q, 22 * Q), sub=5), "head"); LIM("snout", [(156, 286, 0.050), (138, 290, 0.050), (122, 293, 0.050)], [20, 13, 5], "head"); LIM("tail", [(396, 368, 0.060), (436, 386, 0.060), (490, 408, 0.060), (524, 410, 0.060), (550, 398, 0.060)], [31, 16, 11, 7, 1.2], "tail")
    for s in (1, -1):
        z = lambda e: 0.050 + e * s; flat(f"horn{s}", [(182, 276, z(0.018)), (206, 236, z(0.036)), (238, 194, z(0.050))], [15, 13, 0.9], "head", MAIN, 0.5, "shell"); flat(f"hornb{s}", [(162, 266, z(0.012)), (158, 250, z(0.020)), (160, 230, z(0.026))], [8, 7, 0.9], "head", MAIN, 0.6, "shell"); flat(f"fin{s}", [(182, 284, z(0.030)), (210, 280, z(0.048)), (238, 282, z(0.058))], [11, 10, 0.9], "head", MAIN, 0.6, "shell"); flat(f"finb{s}", [(178, 292, z(0.024)), (196, 308, z(0.036)), (212, 328, z(0.042))], [10, 9, 0.9], "head", MAIN, 0.6, "shell"); flat(f"beard{s}", [(158, 302, z(0.012)), (158, 318, z(0.016)), (156, 332, z(0.016))], [8, 7, 0.9], "head", MAIN, 0.6, "shell")
    # grey plates bound about the breast
    for i, (L, r) in enumerate((([(226, 326), (246, 350), (290, 372), (340, 386), (386, 386)], 13), ([(246, 312), (272, 334), (322, 360), (374, 374)], 12), ([(262, 302), (300, 300), (330, 308), (346, 320)], 9))): d0 = (0.100, 0.118, 0.092)[i]; J(f"plate{i}", T([(x, y, d0 + 0.014 * math.sin(math.pi * j / (len(L) - 1))) for j, (x, y) in enumerate(L)], [r * 0.7] + [r] * (len(L) - 2) + [1.2], 14), "body", GREY, "metal"); J(f"platef{i}", T([(x, y, 0.110 - d0 - 0.014 * math.sin(math.pi * j / (len(L) - 1))) for j, (x, y) in enumerate(L)], [r * 0.7] + [r] * (len(L) - 2) + [1.2], 14), "body", GREY, "metal")
    for i, L in enumerate(([(228, 330, 0.096), (222, 344, 0.098), (212, 336, 0.094)], [(262, 300, 0.094), (250, 294, 0.092), (236, 300, 0.088)])): J(f"hook{i}", T(L, [9, 6, 0.9], 12), "body", GREY, "metal")
    # legs folded back
    for s, bn, hb in ((1, "legR", "hindR"), (-1, "legL", "hindL")): z = lambda e: 0.056 + e * s; J(f"thigh{s}", T([(376, 346, z(0.030)), (404, 356, z(0.048)), (430, 368, z(0.050))], [30, 33, 20], 26), hb, MAIN, "scales"); J(f"garter{s}", T([(378, 322, z(0.050)), (366, 346, z(0.070)), (376, 372, z(0.052))], [6, 8, 6], 14), hb, RED, "scales"); [J(f"claw{s}{i}", T([(432, 362 + 6 * i, z(0.050 + 0.006 * i)), (444, 362 + 8 * i, z(0.052 + 0.008 * i)), (452, 366 + 9 * i, z(0.052 + 0.008 * i))], [6, 5, 0.9], 10), hb, WHITE, "shell") for i in range(3)]; J(f"fore{s}", T([(320, 378, z(0.026)), (344, 396, z(0.036)), (368, 402, z(0.036))], [17, 13, 6], 18), bn, MAIN, "scales")
    J("tailfin", T([(440, 394, 0.052), (490, 418, 0.052), (536, 414, 0.054)], [8, 13, 0.9], 14), "tail", RED, "scales")
    b.paint(lambda P: smoothstep(-1.5, 1.5, X(P)[:, 1] - np.interp(X(P)[:, 0], [116, 160, 200, 240, 300, 380, 420], [293, 296, 312, 346, 366, 388, 396])), RED, on=["body", "neck", "head", "snout"]); b.paint(lambda P: smoothstep(1.3, -1.3, U.apart(X(P), [(140, 274), (160, 264), (186, 266), (176, 278), (152, 284)])), RED, on=["head", "snout"])
    b.build(voxel=0.0062, smooth=4, band=0.003, wband=0.03)
    EYE = [(-1.0, -0.4), (-0.4, 0.1), (0.4, 0.5), (1.0, 0.7), (0.8, -0.1), (0.2, -0.6), (-0.5, -0.7)]
    def look(u, v):
        c = np.tile(srgb(YEL), (len(u), 1)); c[np.hypot((u + 0.05) / 0.22, (v + 0.02) / 0.6) < 1] = srgb(INK); return c
    L_.eyes(b, k, B, [(at(158, 281, 0.050), N * s - E * 0.34 + UP * 0.1) for s in (1, -1)], (0.0215, 0.0155), EYE, look, BLUELT, rimwide=1.22, cut=(0.12, 0.35), shut=1.0, lw=0.26); k.export(out)


if __name__ == "__main__":
    salamencemega(*args())
