# Mega Blaziken sculpted again from nothing, from its two pictures: a fighter on one leg, the other knee drawn up, legs in
# black and red with ragged hems, two great cream plumes over a red mask, a cream ruff in points, grey fists and long
# ribbons of flame streaming from both wrists.
#   blender --background --factory-startup --python sculpts/blazikenmega.py -- <the export's Blaziken-Mega.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
MAIN, REDDK, BLACK, CREAM, CREAMDK, GREY, GREYDK, FIRE, FIRELT, FIREDK, WHITE, INK = "#E23A2A", "#A6241C", "#34302C", "#EFE6C0", "#C4B88C", "#9A9494", "#6E6868", "#F58A34", "#FFD23A", "#EE6A26", "#FAFAF6", "#17131A"
B = L_.Short(200, 546, 0.0017, 0.88); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def blazikenmega(src, out):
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
    LIM("trunk", [(196, 222, 0.0), (198, 260, 0.0), (200, 300, 0.0), (196, 338, 0.0)], [26, 34, 26, 30], "body"); LIM("legR", [(200, 336, 0.0), (206, 392, 0.004), (190, 446, 0.004), (172, 488, 0.0), (163, 510, 0.0)], [30, 26, 24, 32, 34], "legR"); LIM("legL", [(188, 326, 0.024), (150, 288, 0.060), (112, 272, 0.084)], [31, 34, 30], "legL"); LIM("shinL", [(110, 276, 0.084), (114, 318, 0.080), (118, 350, 0.074)], [31, 33, 33], "legL")
    for t, bn, c, y0, y1, r, d, n in (("a", "legR", 163, 516, 546, 43, 0.0, 11), ("b", "legL", 119, 352, 402, 38, 0.074, 10)):
        for i in range(n): a = 2 * math.pi * i / n + 0.2; J(f"hem{t}{i}", T([(c + r * 0.72 * math.cos(a), y0 - 14, d + r * 0.72 * math.sin(a) * Q), (c + r * 0.98 * math.cos(a), (y0 + y1) / 2, d + r * 0.98 * math.sin(a) * Q), (c + r * 1.32 * math.cos(a), y1 - (i % 3) * 5, d + r * 1.32 * math.sin(a) * Q)], [13, 13, 0.9], 14), bn, MAIN, "fur")
    for i, (x, y, d) in enumerate(((132, 540, 0.052), (160, 544, 0.070), (188, 542, 0.056))): J(f"claw{i}", T([(x, y - 8, d - 0.02), (x - 2, y - 2, d + 0.004), (x - 5, y + 1, d + 0.022)], [7, 6, 0.8], 12), "legR", GREYDK, "shell")
    # arms, the grey hands
    LIM("armL", [(176, 226, 0.02), (146, 226, 0.060), (118, 226, 0.086)], [22, 16, 16], "armL"); LIM("handL", [(118, 226, 0.086), (104, 216, 0.094)], [18, 22], "armL", GREY); LIM("armR", [(222, 226, 0.0), (260, 226, 0.020), (292, 230, 0.030)], [22, 17, 18], "armR"); LIM("foreR", [(294, 228, 0.030), (286, 200, 0.064), (276, 178, 0.092)], [18, 16, 17], "armR", GREY); LIM("fistR", [(272, 176, 0.094), (258, 162, 0.108)], [21, 20], "armR", GREY)
    for i, (x, y, u, v, d) in enumerate(((92, 206, 78, 226, 0.112), (102, 200, 94, 224, 0.126), (114, 202, 112, 226, 0.130), (84, 212, 66, 220, 0.086))): A(f"fingL{i}", T([(104, 214, 0.094), (x, y - 2, d), ((x + u) / 2 - 2, (y + v) / 2, d + 0.010)], [10, 9.5, 8], 14), "armL", GREY); J(f"nailL{i}", T([((x + u) / 2 - 2, (y + v) / 2, d + 0.012), (u, v, d + 0.016), (u - 1, v + 9, d + 0.010)], [6, 4.5, 0.7], 12), "armL", WHITE, "shell")
    for i, (x, y, u, v, d) in enumerate(((246, 152, 240, 170, 0.120), (252, 146, 244, 168, 0.132), (266, 146, 260, 170, 0.134), (276, 154, 274, 176, 0.126))): A(f"fingR{i}", T([(260, 164, 0.106), (x, y, d - 0.008), ((x + u) / 2, (y + v) / 2, d + 0.006)], [10, 9.5, 8], 14), "armR", GREY); J(f"nailR{i}", T([((x + u) / 2, (y + v) / 2, d + 0.008), (u, v, d + 0.010), (u, v + 9, d + 0.004)], [6, 4.5, 0.7], 12), "armR", WHITE, "shell")
    # head: a red mask, its hooked beak, the crest and the two plumes
    A("head", ell(at(184, 182, 0.056), (35 * Q, 35 * Q, 34 * Q), sub=5), "head"); LIM("beak", [(174, 194, 0.088), (162, 205, 0.118), (155, 215, 0.130)], [22, 13, 4], "head"); flat("crest", [(172, 170, 0.108), (156, 142, 0.100), (150, 100, 0.076)], [8, 14, 0.9], "head", MAIN, 0.7, "fur"); flat("crestb", [(182, 166, 0.108), (196, 148, 0.100), (214, 136, 0.084)], [7, 9, 0.9], "head", MAIN, 0.7, "fur")
    for i, (L, R) in enumerate((([(176, 172, 0.020), (158, 122, 0.016), (150, 84, 0.010), (147, 46, 0.004)], [16, 23, 17, 0.9]), ([(196, 172, 0.010), (226, 122, 0.0), (248, 86, -0.008), (266, 46, -0.014)], [24, 40, 30, 0.9]), ([(204, 180, -0.02), (232, 160, -0.03), (258, 142, -0.036)], [24, 22, 0.9]))): J(f"plume{i}", T(L, R, 28), "head", CREAM, "fur")
    for i, L in enumerate(([(222, 128, 0.066), (238, 100, 0.050), (254, 70, 0.018)], [(212, 128, 0.072), (224, 104, 0.064), (236, 80, 0.042)])): J(f"vein{i}", T(L, [0.8, 2.2, 0.8], 10), "head", CREAMDK, "fur")
    for i, (x, y, u, v, d, r, e) in enumerate(((186, 238, 166, 292, 0.060, 24, 0.010), (208, 236, 258, 306, 0.052, 30, 0.0), (180, 226, 146, 236, 0.050, 15, 0.0), (208, 204, 254, 196, 0.036, 20, -0.01), (212, 208, 262, 216, 0.030, 20, -0.01), (194, 238, 204, 276, 0.066, 20, 0.0), (190, 210, 170, 282, -0.050, 28, -0.012), (208, 212, 234, 290, -0.050, 30, -0.012), (200, 204, 252, 206, -0.034, 22, -0.01))): tuft(f"ruff{i}", x, y, u, v, d, r, "head", CREAM, e)
    LIM("neck", [(194, 220, 0.0), (188, 200, 0.02)], [28, 26], "head", CREAM)
    # ribbons of flame from the wrists
    for i, (L, r) in enumerate((([(112, 236, 0.080), (76, 214, 0.060), (62, 170, 0.040), (84, 112, 0.020), (132, 70, 0.004), (182, 48, -0.010), (228, 18, -0.020)], 17), ([(284, 210, 0.040), (322, 176, 0.020), (366, 164, 0.0), (410, 126, -0.020), (462, 116, -0.034), (500, 110, -0.040)], 15), ([(290, 222, 0.036), (328, 216, 0.010), (372, 226, -0.014), (414, 208, -0.034), (470, 212, -0.050)], 14))):
        n = len(L); R = [r * 0.6] + [r * (1 + 0.24 * (-1) ** j) for j in range(1, n - 1)] + [0.9]; bn = "armL" if i == 0 else "armR"; h = n // 2 + 1; P0 = [at(*p) for p in L]; S = np.array(C.spline(P0, per=9)); V, F = tube(P0, [x * Q for x in R], seg=18, per=9); V = np.array(V); j = np.argmin(((V[:, None] - S[None]) ** 2).sum(2), 1); o = (V - S[j]) @ N; V = V - np.outer(o * 0.55, N); m = smoothstep(0.35, 0.75, j / len(S))[:, None]; b.add(f"ribbon{i}", (V, F), None, bn, tint=srgb(FIRELT) * (1 - m) + srgb(FIRE) * m, fuse=False, surface="cloth")
        x, y, d = L[-2]; J(f"lickt{i}", T([L[-3], (x - 6, y + 14, d), (x + 22, y + 30, d - 0.01)], [r * 0.7, r * 0.5, 0.8], 12), bn, FIREDK, "cloth")
    b.paint(front(P2([(168, 186), (150, 206), (150, 222), (176, 222), (186, 206)]), -9), REDDK, on=["beak"]); band = lambda y0, y1, w=22: (lambda P: smoothstep(-1.5, 1.5, X(P)[:, 1] - y0 - saw(P, w, 26)) * smoothstep(1.5, -1.5, X(P)[:, 1] - y1 - saw(P, w, 26)))
    b.paint(band(314, 442, 26), BLACK, on=["legR"]); b.paint(band(100, 294, 26), BLACK, on=["shinL", "legL"]); b.paint(lambda P: smoothstep(-1.5, 1.5, X(P)[:, 0] - 158 - 14 * np.abs(((X(P)[:, 1] / 22) % 1) * 2 - 1)), MAIN, on=["legL"]); b.paint(lambda P: 0.4 * smoothstep(0.0, -0.06, P @ N), REDDK, on=["trunk"])
    b.build(voxel=0.0062, smooth=4, band=0.003, wband=0.03)
    EYE = [(-1.0, -0.4), (-0.4, 0.1), (0.4, 0.5), (1.0, 0.7), (0.8, -0.1), (0.2, -0.7), (-0.5, -0.8)]
    def look(u, v):
        c = np.tile(srgb("#F6D23C"), (len(u), 1)); q = np.hypot((u + 0.05) / 0.46, (v + 0.08) / 0.62); c[q < 1] = srgb("#2E6EC0"); c[q < 0.42] = srgb(INK); return c
    L_.eyes(b, k, B, [(at(198, 183, 0.050), N * 0.92 + E * 0.36), (at(168, 182, 0.050), N * 0.90 - E * 0.42)], (0.0215, 0.0175), EYE, look, MAIN, rimwide=1.2, cut=(0.12, 0.35), shut=1.0, lw=0.24); k.export(out)


if __name__ == "__main__":
    blazikenmega(*args())
