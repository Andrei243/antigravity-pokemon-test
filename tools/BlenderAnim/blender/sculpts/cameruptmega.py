# Mega Camerupt sculpted again from nothing, from its two pictures: a camel whose hump is one tall volcano running over with
# lava, set in a ring of black rocks, its coat a shaggy orange skirt to the hooves and a flame of hair on its head.
#   blender --background --factory-startup --python sculpts/cameruptmega.py -- <the export's Camerupt-Mega.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
MAIN, ORANGELT, ORANGEDK, GREY, GREYDK, ASH, ASHDK, LAVA, LAVALT, LAVADK, ROCK, ROCKLT, ROCKDK, WHITE, INK = "#F28A24", "#FBAE4C", "#BE6214", "#D2CBC8", "#A39C9A", "#E8E2DE", "#B6AEAA", "#FA7A2E", "#FFC22C", "#E2482A", "#4E5250", "#6E7472", "#2E3230", "#FAFAF6", "#17131A"
B = L_.Short(282, 552, 0.00175, 0.80); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0]); lit = sibling("regirock").lit


def cameruptmega(src, out):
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
    A("body", ell(at(282, 446, 0.0), (204 * Q, 118 * Q, 70 * Q), sub=5)); A("rump", ell(at(376, 446, 0.0), (112 * Q, 106 * Q, 66 * Q), sub=5)); A("neck", T([(170, 420, 0.030), (124, 392, 0.050), (100, 360, 0.060)], [76, 58, 48], 36), "head")
    rr = lambda a, rx, ry, y, cx=282: np.array(at(cx + rx * math.cos(a), y, ry * math.sin(a) * Q))
    for i in range(40): a = 2 * math.pi * (i + 0.5 * (i % 2)) / 40; kk = (i * 7) % 5; J(f"hem{i}", tube([rr(a, 170, 96, 430), rr(a, 206, 120, 462), rr(a, 226 + 3 * kk, 134, 496 + 3 * kk)], [26 * Q, 24 * Q, 1.0 * Q], seg=14, per=6), "body", (MAIN, MAIN, ORANGELT)[i % 3] if i % 7 else ORANGEDK, "fur")
    for i in range(20): a = 2 * math.pi * i / 20 + 0.1; J(f"hemb{i}", tube([rr(a, 180, 100, 400), rr(a, 206, 116, 430), rr(a, 214, 126, 470 + 4 * (i % 3))], [22 * Q, 20 * Q, 1.0 * Q], seg=14, per=6), "body", MAIN, "fur")
    tuft("tailt", 480, 420, 512, 372, -0.02, 20, "body", MAIN)
    # the volcano, its lava, the ring of rocks
    A("magma", ell(at(310, 394, 0.0), (160 * Q, 112 * Q, 62 * Q), sub=5), "body", LAVA); J("cone", lathe(at(282, 372, 0.0), unit(*(UP - E * 0.03)), [(0, -40 * Q), (112 * Q, -40 * Q), (94 * Q, 20 * Q), (76 * Q, 80 * Q), (62 * Q, 140 * Q), (54 * Q, 196 * Q), (50 * Q, 212 * Q), (0, 212 * Q)], seg=48), "body", ASH, "shell")
    for i in range(9): a = 2 * math.pi * i / 9; J(f"lip{i}", ell(rr(a, 40, 40, 160 + 5 * (i % 3), 274), (25 * Q, 25 * Q, (20 + 6 * (i % 2)) * Q), sub=3), "body", LAVALT)
    J("pool", ell(at(274, 154, 0.0), (44 * Q, 44 * Q, 16 * Q), sub=4), "body", LAVA)
    for i, (a, L, r) in enumerate(((1.05, (176, 224, 280, 344), 15), (2.5, (176, 210, 236), 13), (4.0, (176, 230, 300), 14), (5.3, (176, 214, 250), 13), (0.2, (176, 220, 268), 12))): rad = lambda y: np.interp(y, [160, 176, 232, 288, 342, 382], [50, 55, 62, 77, 95, 110]); J(f"run{i}", tube([rr(a + 0.12 * math.sin(j * 2), rad(y) - 2, rad(y) - 2, y, 280) for j, y in enumerate(L)], [r * Q * (1.0 - 0.12 * j) for j in range(len(L))], seg=16, per=7), "body", (LAVALT, LAVA)[i % 2])
    def rock(n, c, s, seed):
        rng = np.random.default_rng(seed); D = rng.normal(size=(15, 3)); D /= np.linalg.norm(D, axis=1)[:, None]; V, F = hull([np.array(c) + (E * d[0] * s[0] + N * d[1] * s[1] + UP * d[2] * s[2]) * Q for d in D], merge=8); b.add(n, outward((V, F)), None, "body", tint=lit(np.array(V), F, (ROCKDK, ROCK, ROCKLT), seed), fuse=False, surface="shell")
    for i in range(17): a = 2 * math.pi * i / 17; rock(f"ring{i}", rr(a, 172, 122, 394 + 7 * (i % 2), 308), (36, 30, 27), i)
    for i, (x, y, z, s) in enumerate(((262, 336, 0.180, (46, 30, 62)), (350, 350, 0.186, (37, 28, 46)), (420, 358, 0.140, (34, 28, 42)), (176, 360, 0.110, (32, 28, 42)), (260, 340, -0.180, (44, 30, 56)), (356, 352, -0.180, (38, 28, 46)), (440, 358, -0.070, (32, 28, 42)))): rock(f"boulder{i}", at(x, y, z), s, 40 + i)
    # the head: a grey muzzle, a flame of hair, a black M on the brow
    A("head", ell(at(100, 344, 0.070), (56 * Q, 54 * Q, 50 * Q), sub=5), "head"); A("muzzle", ell(at(74, 384, 0.106), (50 * Q, 46 * Q, 34 * Q), sub=5), "head", GREY); A("jaw", ell(at(88, 398, 0.092), (42 * Q, 42 * Q, 24 * Q), sub=4), "head", GREY); [J(f"nostril{i}", ell(at(x, 374, z), (4.5 * Q, 4 * Q, 5 * Q), sub=3), "head", GREYDK) for i, (x, z) in enumerate(((42, 0.176), (68, 0.186)))]
    for i, (x, y, u, v, d, r) in enumerate(((98, 312, 126, 196, 0.060, 34), (78, 320, 62, 238, 0.070, 27), (66, 332, 14, 278, 0.076, 24), (122, 318, 164, 232, 0.044, 28), (136, 336, 190, 282, 0.036, 26), (116, 312, 146, 214, 0.010, 30), (90, 316, 84, 226, 0.020, 28), (138, 350, 182, 326, 0.030, 24), (130, 340, 178, 280, -0.030, 26), (100, 320, 116, 222, -0.020, 28))): tuft(f"hair{i}", x, y, u, v, d, r, "head", MAIN if i % 3 else ORANGELT)
    J("smile", T([(52, 404, 0.180), (86, 408, 0.196), (116, 402, 0.172), (136, 388, 0.142)], [1, 2.4, 2.4, 1], 10), "head", INK); J("teeth", T([(92, 402, 0.189), (112, 398, 0.172), (128, 388, 0.150)], [3, 6, 3], 12), "head", WHITE)
    for i, (x, y, z, bn) in enumerate(((132, 520, 0.050, "legL"), (238, 528, 0.110, "legR"), (344, 516, -0.070, "hindL"), (426, 520, 0.070, "hindR"))): A(f"leg{i}", T([(x, 460, z), (x, 512, z)], [44, 38], 26), bn); J(f"hoof{i}", lathe(at(x, 546, z), UP, [(0, 0), (44 * Q, 0), (44 * Q, 14 * Q), (38 * Q, 34 * Q), (0, 34 * Q)], seg=30), bn, ROCKDK, "shell")
    b.paint(front(lambda P: np.max([sibling("basculegion").strk(X(P), L, 5) for L in ([(56, 322), (62, 304), (72, 316), (82, 302), (90, 320)],)], axis=0), 0.05), INK, on=["head"]); b.paint(lambda P: 0.45 * smoothstep(400, 470, X(P)[:, 1]), ORANGEDK, on=["body", "rump"])
    b.build(voxel=0.0082, smooth=4, band=0.003, wband=0.036)
    EYE = [(-1.0, 0.0), (-0.6, 0.45), (0.2, 0.65), (1.0, 0.7), (0.95, -0.1), (0.4, -0.8), (-0.5, -0.75)]
    def look(u, v):
        c = np.tile(srgb(WHITE), (len(u), 1)); c[np.hypot((u + 0.15) / 0.24, (v - 0.1) / 0.28) < 1] = srgb(INK); return c
    L_.eyes(b, k, B, [(at(118, 346, 0.07), N * 0.94 + E * 0.30), (at(64, 344, 0.07), N * 0.72 - E * 0.68)], (0.038, 0.034), EYE, look, GREY, rimwide=1.12, cut=(0.1, 0.25), shut=1.0, lw=0.22); k.export(out)


if __name__ == "__main__":
    cameruptmega(*args())
