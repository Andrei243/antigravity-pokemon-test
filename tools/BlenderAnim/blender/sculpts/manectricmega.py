# Mega Manectric sculpted again from nothing, from its two pictures: a hound nearly hidden in a mane that has become one
# jagged bolt of lightning, its blades swept over the back, two tall horns of it over the brow and cuffs of it at the paws.
#   blender --background --factory-startup --python sculpts/manectricmega.py -- <the export's Manectric-Mega.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
MAIN, BLUEDK, YEL, YELLT, YELDK, RED, WHITE, INK = "#3E92B4", "#275E78", "#F6EA62", "#FDF7B4", "#C9B934", "#E0403A", "#FAFAF6", "#17131A"
B = L_.Short(275, 548, 0.0018, 0.82); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def manectricmega(src, out):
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
    LIM("body", [(214, 372, 0.0), (270, 386, 0.0), (330, 392, 0.0), (392, 392, 0.0)], [52, 54, 42, 48], "body"); LIM("neck", [(220, 366, 0.0), (176, 370, 0.0), (148, 372, 0.0)], [50, 44, 36], "head"); LIM("head", [(150, 370, 0.0), (120, 384, 0.0), (94, 394, 0.0)], [34, 23, 14], "head")
    J("mouth", T([(88, 396, 0.018), (112, 400, 0.036), (134, 396, 0.046)], [0.8, 1.8, 0.8], 8), "head", INK)
    # the bolt: great kites from the spine, a pair to a side, ridge to ridge
    def bolt(n, a, m_, z, w, s, bone="body", c=YEL, th=20):
        a, m_, z = (np.array(at(*p)) for p in (a, m_, z)); d = unit(*(z - a)); x = unit(*np.cross(N, d)); J(n, hull([a + x * w * 0.7 * Q, a - x * w * 0.7 * Q, a + N * th * Q * s, a - N * 5 * Q * s, m_ + x * w * Q, m_ - x * w * Q, m_ + N * th * 0.9 * Q * s, m_ - N * 5 * Q * s, z], merge=5), bone, c, "shell")
    for s in (1, -1):
        bolt(f"visor{s}", (212, 318, 0.034 * s), (130, 336, 0.044 * s), (18, 386, 0.004 * s), 42, s, "head"); bolt(f"cheek{s}", (206, 318, 0.060 * s), (196, 400, 0.080 * s), (180, 486, 0.070 * s), 46, s, "head"); bolt(f"cheekb{s}", (190, 330, 0.060 * s), (170, 356, 0.070 * s), (112, 402, 0.050 * s), 30, s, "head")
        bolt(f"bladeA{s}", (166, 316, 0.030 * s), (196, 236, 0.034 * s), (246, 128, 0.024 * s), 40, s, "head"); bolt(f"bladeB{s}", (220, 326, 0.052 * s), (312, 224, 0.050 * s), (438, 86, 0.030 * s), 56, s); bolt(f"bladeC{s}", (262, 368, 0.066 * s), (392, 254, 0.066 * s), (544, 116, 0.040 * s), 50, s); bolt(f"bladeD{s}", (270, 350, 0.074 * s), (276, 400, 0.084 * s), (296, 452, 0.074 * s), 34, s)
        J(f"horn{s}", T([(212, 322, 0.076 * s), (170, 272, 0.106 * s), (134, 196, 0.104 * s)], [36, 23, 1.0], 26), "head", YEL, "shell"); bolt(f"hornb{s}", (196, 326, 0.080 * s), (214, 318, 0.116 * s), (244, 312, 0.104 * s), 20, s, "head", th=10)
    # legs
    for t, L, R, bn, f in (("N", [(290, 410, 0.050), (318, 456, 0.070), (282, 496, 0.076), (256, 520, 0.076)], [36, 23, 16, 15], "legR", (236, 534)), ("F", [(214, 408, -0.040), (170, 452, -0.060), (118, 484, -0.060), (92, 498, -0.060)], [34, 23, 15, 14], "legL", (76, 508)), ("hN", [(404, 398, 0.046), (424, 434, 0.064), (448, 470, 0.064), (438, 512, 0.064)], [58, 32, 17, 15], "hindR", (424, 526)), ("hF", [(370, 404, -0.050), (344, 444, -0.066), (300, 466, -0.066), (262, 484, -0.066)], [48, 28, 16, 14], "hindL", (246, 490))):
        LIM("limb" + t, L, R, bn); x, y, d = L[-1]; A("paw" + t, T([(x, y, d), (f[0] + 6, f[1] - 2, d)], [R[-1], 15], 20), bn); [J(f"claw{t}{i}", T([(f[0] + 6, f[1] - 2, d + 0.016 * i), (f[0] - 8, f[1] + 1, d + 0.020 * i), (f[0] - 22, f[1] + 8, d + 0.022 * i)], [9, 8, 0.9], 14), bn, RED, "shell") for i in (-1, 0, 1)]
    for i, (x, y, d, bn, tips) in enumerate(((270, 506, 0.076, "legR", ((344, 494), (322, 520), (330, 476))), (112, 486, -0.060, "legL", ((186, 478), (166, 500), (170, 462))))): J(f"cuff{i}", ell(at(x, y, d), (19 * Q, 20 * Q, 18 * Q), sub=4), bn, YEL, "fur"); [J(f"cuffp{i}{j}", T([(x + 6, y, d), (x + (u - x) * 0.45, y + (v - y) * 0.4, d + 0.016 * (j - 1)), (u, v, d + 0.018 * (j - 1))], [14, 11, 0.9], 14), bn, YEL, "fur") for j, (u, v) in enumerate(tips)]
    for i, (x, y, u, v, d, r) in enumerate(((388, 372, 386, 284, 0.060, 26), (406, 372, 432, 278, 0.056, 28), (420, 384, 448, 326, 0.050, 24), (436, 416, 448, 372, 0.050, 20), (440, 440, 446, 400, 0.054, 14), (322, 440, 338, 432, 0.070, 13), (388, 372, 392, 290, -0.056, 26), (408, 378, 438, 300, -0.050, 26))): tuft(f"shag{i}", x, y, u, v, d, r, "hindR" if d > 0 else "hindL", MAIN)
    bolt("tail", (404, 372, 0.0), (460, 326, 0.0), (518, 268, 0.0), 20, 1, "tail"); b.paint(lambda P: 0.5 * smoothstep(400, 440, X(P)[:, 1]), BLUEDK, on=["body"])
    b.build(voxel=0.0070, smooth=4, band=0.003, wband=0.034)
    EYE = [(-1.0, -0.5), (-0.3, 0.05), (0.5, 0.5), (1.0, 0.8), (0.9, 0.0), (0.4, -0.6), (-0.4, -0.75)]
    def look(u, v):
        c = np.tile(srgb(WHITE), (len(u), 1)); q = np.hypot((u + 0.05) / 0.46, (v + 0.02) / 0.6); c[q < 1] = srgb(RED); c[q < 0.4] = srgb(INK); return c
    L_.eyes(b, k, B, [(at(136, 368, 0.0), N * s - E * 0.34) for s in (1, -1)], (0.027, 0.019), EYE, look, MAIN, rimwide=1.2, cut=(0.12, 0.35), shut=1.0, lw=0.26); k.export(out)


if __name__ == "__main__":
    manectricmega(*args())
