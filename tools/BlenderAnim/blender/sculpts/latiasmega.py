# Mega Latias sculpted again from nothing, from its two pictures: the eon dragon in violet and white, great rounded arms
# with wings grown from them, white claws, a long white neck and forked ears.
#   blender --background --factory-startup --python sculpts/latiasmega.py -- <the export's Latias-Mega.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
MAIN, VIOLETLT, VIOLETDK, WHITE, SHADE, YEL, INK = "#9080D8", "#B4A8EE", "#6456A4", "#F4F4F8", "#C6C8D6", "#F2C42E", "#17131A"
B = L_.Short(290, 548, 0.0017, 0.84); Q = B.q; at = lambda x, y, d: B.at(560 - x, y, d); E = -unit(*B.E); N = B.N; UP = np.array([0, 0, 1.0])


def latiasmega(src, out):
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
    LIM("body", [(250, 282, 0.0), (240, 340, 0.0), (222, 396, 0.0), (200, 458, 0.0), (184, 538, 0.0)], [56, 82, 70, 40, 5], "body"); LIM("neck", [(254, 270, 0.0), (296, 214, 0.006), (330, 178, 0.010), (356, 154, 0.012)], [50, 32, 27, 27], "head", WHITE)
    A("head", ell(at(364, 148, 0.014), (38 * Q, 35 * Q, 33 * Q), sub=5), "head", WHITE); LIM("snout", [(374, 158, 0.016), (394, 172, 0.018), (406, 179, 0.018)], [24, 13, 4], "head", WHITE)
    for s, L, T_ in ((1, [(344, 142, 0.030), (326, 112, 0.044), (316, 92, 0.050)], ((304, 76), (316, 66), (330, 78))), (-1, [(384, 128, -0.030), (398, 106, -0.044), (402, 92, -0.050)], ((388, 74), (402, 64), (416, 76)))):
        J(f"ear{s}", T(L, [18, 15, 15], 20), "head", WHITE); [J(f"earp{s}{i}", T([L[-1], ((L[-1][0] + x) / 2, (L[-1][1] + y) / 2, L[-1][2] + 0.002), (x, y, L[-1][2] + 0.004)], [9, 6, 0.9], 12), "head", WHITE) for i, (x, y) in enumerate(T_)]
    # the great arms and their wings
    J("shoulderL", T([(240, 268, 0.040), (212, 246, 0.080), (190, 240, 0.104)], [30, 25, 20], 22), "armL", WHITE); J("armL", T([(150, 284, 0.110), (176, 214, 0.128), (212, 134, 0.130), (246, 66, 0.120), (258, 44, 0.114)], [14, 46, 49, 33, 12], 30), "armL", MAIN); pad(b, B, "wingL", [(560 - x, y) for x, y in ((18, 16), (34, 62), (42, 46), (54, 70), (64, 58), (78, 80), (150, 92), (206, 100), (196, 160), (152, 204), (106, 160), (42, 104), (22, 60))], 0.112, MAIN, "armL", thick=0.014)
    [J(f"clawL{i}", T([(254, 48, 0.118 + 0.010 * (i - 1)), (268 + 3 * i, 42 - 2 * i, 0.124 + 0.018 * (i - 1)), (278 + 5 * i, 32 + 14 * i, 0.126 + 0.022 * (i - 1))], [10, 9, 0.9], 14), "armL", WHITE, "shell") for i in range(3)]; tri = lambda n, P, d, bone: J(n, tube([at(x, y, d) for x, y in P + P[:1]], [3.4 * Q] * 4, seg=8, per=6), bone, WHITE); tri("markL", [(140, 236), (164, 234), (150, 268)], 0.186, "armL")
    J("shoulderR", T([(294, 276, -0.020), (322, 284, -0.050), (356, 296, -0.060)], [24, 17, 16], 20), "armR", WHITE); J("armR", T([(326, 312, -0.060), (376, 294, -0.064), (436, 266, -0.066), (494, 236, -0.066)], [18, 41, 42, 25], 28), "armR", MAIN); J("palmR", ell(at(488, 246, -0.052), (27 * Q, 25 * Q, 26 * Q), sub=4), "armR", WHITE); [J(f"clawR{i}", T([(486 + 10 * i, 230, -0.050 + 0.006 * i), (488 + 14 * i, 214 + 4 * i, -0.046 + 0.010 * i), (488 + 18 * i, 192 + 12 * i, -0.044 + 0.010 * i)], [11, 9, 0.9], 14), "armR", WHITE, "shell") for i in range(3)]
    pad(b, B, "wingR", [(560 - x, y) for x, y in ((440, 292), (486, 268), (516, 262), (548, 264), (538, 278), (546, 290), (530, 290), (532, 300), (500, 298), (460, 302))], -0.080, MAIN, "armR", thick=0.012)
    # the slim legs
    J("hipN", ell(at(224, 346, 0.090), (32 * Q, 26 * Q, 62 * Q), rot=(0, 8, 0), sub=5), "tail", MAIN); J("legN", T([(222, 372, 0.108), (232, 430, 0.122), (244, 476, 0.126), (246, 494, 0.128)], [21, 15, 12, 9], 20), "tail", MAIN); [J(f"footN{i}", T([(244, 484, 0.127), (240 + 10 * i, 498, 0.132), (236 + 14 * i, 510 - 5 * i, 0.134)], [8, 6, 0.9], 12), "tail", MAIN) for i in range(3)]
    J("legF", T([(290, 380, -0.030), (328, 400, -0.056), (366, 422, -0.066), (386, 430, -0.068)], [25, 15, 11, 8], 20), "tail", MAIN); [J(f"footF{i}", T([(380, 428, -0.067), (392, 422 + 8 * i, -0.066), (406 - 3 * i, 418 + 12 * i, -0.064)], [7, 5.5, 0.9], 12), "tail", MAIN) for i in range(3)]
    b.paint(lambda P: smoothstep(1.6, -1.6, X(P)[:, 1] - 292 - 40 * np.abs(((X(P)[:, 0] - 196) / 54 % 1) * 2 - 1)), WHITE, on=["body"]); b.paint(lambda P: smoothstep(1.4, -1.4, X(P)[:, 1] - 146 - 0.62 * (X(P)[:, 0] - 372)) * (X(P)[:, 0] > 346), MAIN, on=["head", "snout"]); b.paint(lambda P: smoothstep(1.3, -1.3, U.apart(X(P), [(384, 128), (400, 150), (392, 156), (380, 142)])), WHITE, on=["head"]); b.paint(lambda P: 0.4 * smoothstep(0.02, -0.10, P @ N), VIOLETDK, on=["body"])
    b.build(voxel=0.0072, smooth=4, band=0.003, wband=0.034)
    EYE = [(-1.0, 0.75), (-0.3, 0.6), (0.5, 0.1), (1.0, -0.45), (0.4, -0.75), (-0.4, -0.6), (-0.9, 0.0)]
    def look(u, v):
        c = np.tile(srgb("#FAFAF6"), (len(u), 1)); q = np.hypot((u + 0.02) / 0.46, (v + 0.02) / 0.66); c[q < 1] = srgb(YEL); c[np.hypot((u + 0.02) / 0.18, (v + 0.02) / 0.46) < 1] = srgb(INK); return c
    L_.eyes(b, k, B, [(at(374, 154, 0.014), N * 0.94 + E * 0.30), (at(374, 154, 0.014), -N * 0.94 + E * 0.30)], (0.0255, 0.0215), EYE, look, MAIN, rimwide=1.18, cut=(0.12, 0.35), shut=1.0, lw=0.24); k.export(out)


if __name__ == "__main__":
    latiasmega(*args())
