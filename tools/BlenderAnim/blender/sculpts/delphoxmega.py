# Mega Delphox sculpted again from nothing, from its two pictures: a witch of fire riding a burning branch, skirts of dark
# plum fur, long sleeves, hair a great orange fan, and two lit wands circling her.
#   blender --background --factory-startup --python sculpts/delphoxmega.py -- <the export's Delphox-Mega.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
MAIN, REDDK, PLUM, PLUMLT, PLUMDK, YEL, ORANGE, WHITE, GREY, WOOD, WOODDK, FIRE, FIRELT, PINKF, INK = "#D8451E", "#9E2C14", "#46344A", "#5E4862", "#2E2232", "#F6D450", "#EE5E1C", "#FAFAF8", "#6A6466", "#76564C", "#54392F", "#FA8A3C", "#FFC64C", "#F8405E", "#17131A"
B = L_.Short(280, 546, 0.0017, 0.86); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def delphoxmega(src, out):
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
    # the branch and its fire
    LIM_ = lambda n, L, R, bone, c, sf="leather", sg=18: J(n, T(L, R, sg), bone, c, sf)
    LIM_("branch", [(170, 304, 0.070), (196, 366, 0.060), (222, 404, 0.050), (280, 420, 0.030), (350, 452, 0.010), (384, 470, 0.0)], [16, 14, 13, 12, 11, 10], "body", WOOD); LIM_("twig", [(262, 416, 0.036), (276, 446, 0.044), (284, 472, 0.046)], [8, 6, 5], "body", WOOD); J("cut", lathe(at(168, 300, 0.071), unit(*(UP * 0.92 - E * 0.36)), [(0, 0), (13 * Q, 0), (12 * Q, 4 * Q), (0, 4 * Q)], seg=24), "body", "#C09A80", "leather")
    def fire(n, x, y, d, r, bone, w=1.0):
        o = np.array(at(x, y, d)); V, F = ell(o, (r * Q,) * 3, sub=4); V = np.array(V); m = smoothstep(-0.6, 0.9, ((V - o) @ unit(*(E * 0.8 - UP * 0.4))) / (r * Q))[:, None]; J(n, (V, F), bone, FIRE, "hair"); J(n + "h", ell(o - E * r * 0.30 * Q + N * r * 0.30 * Q, (r * 0.78 * Q,) * 3, sub=4), bone, FIRELT, "hair")
        for i, (a, h, l, q_) in enumerate(((0.75, 0.40, 1.9, 0.46), (0.90, 0.0, 2.05, 0.46), (0.70, -0.45, 1.85, 0.44), (0.30, -0.80, 1.55, 0.36), (0.45, 0.72, 1.35, 0.34))): p = o + (E * a + UP * h) * r * 0.62 * Q; z = o + (E * a + UP * (h - 0.16)) * r * l * Q; J(f"{n}t{i}", tube([p, (p + z) / 2 + UP * (-1) ** i * r * 0.14 * Q, z], [r * q_ * Q, r * q_ * 0.72 * Q, 0.9 * Q], seg=16, per=7), bone, (PINKF, "#FB6A4C")[i % 2], "hair")
    fire("blaze", 392, 478, -0.010, 50, "body"); fire("orbL", 172, 188, 0.150, 23, "body"); fire("orbR", 466, 112, -0.120, 31, "body"); LIM_("wandL", [(50, 134, 0.190), (92, 150, 0.176), (128, 160, 0.166), (152, 178, 0.156)], [5, 5, 5, 6], "body", WOODDK, sg=12); LIM_("wandR", [(352, 18, -0.090), (386, 46, -0.098), (430, 60, -0.108), (448, 84, -0.116)], [5, 6, 5, 7], "body", WOODDK, sg=12); LIM_("wandRt", [(430, 60, -0.108), (450, 56, -0.110)], [4.5, 3], "body", WOODDK, sg=10)
    # the body: slim, red, into a bell of plum fur
    LIM("torso", [(296, 236, 0.010), (300, 268, 0.006), (306, 304, 0.0), (312, 336, 0.0)], [22, 21, 25, 36], "body"); A("skirt", ell(at(306, 364, 0.0), (84 * Q, 72 * Q, 66 * Q), sub=5), "body", PLUM); LIM("lap", [(280, 370, 0.040), (246, 392, 0.070)], [48, 32], "legL", PLUM); LIM("lapR", [(320, 390, 0.030), (344, 420, 0.040)], [48, 34], "legR", PLUM)
    for i, (x, y, u, v, d, r, e) in enumerate(((260, 380, 172, 300, 0.030, 30, 0.02), (250, 392, 154, 346, 0.040, 28, 0.02), (246, 400, 152, 382, 0.056, 27, 0.02), (250, 408, 176, 412, 0.064, 25, 0.02), (330, 410, 396, 402, 0.056, 26, 0.0), (332, 420, 400, 424, 0.060, 26, 0.0), (330, 426, 384, 444, 0.056, 24, 0.0), (322, 424, 344, 450, 0.074, 24, 0.0), (352, 350, 436, 370, -0.030, 34, -0.03), (344, 330, 420, 340, -0.050, 30, -0.03), (340, 380, 420, 398, -0.050, 32, -0.02), (270, 350, 220, 322, 0.0, 28, 0.0), (280, 400, 262, 442, 0.080, 22, 0.0), (300, 400, 296, 444, -0.070, 30, -0.01), (260, 390, 214, 420, -0.050, 30, -0.01), (330, 400, 352, 440, -0.070, 28, -0.01))): tuft(f"fur{i}", x, y, u, v, d, r, "body", PLUM if i % 3 else PLUMLT, e)
    for i, (x, d) in enumerate(((228, 0.100), (244, 0.106), (258, 0.104))): J(f"claw{i}", T([(x, 392, d - 0.016), (x - 2, 402, d + 0.004), (x - 3, 412, d)], [7, 7, 3], 12), "legL", GREY, "shell")
    # sleeves
    LIM("armL", [(282, 240, 0.020), (250, 246, 0.050), (222, 244, 0.066)], [13, 11, 11], "armL"); LIM("armR", [(314, 244, -0.010), (342, 258, -0.016), (366, 278, -0.020)], [13, 11, 11], "armR")
    for i, (L, R, bn, c_) in enumerate((([(244, 244, 0.052), (208, 248, 0.070), (184, 240, 0.080)], [14, 19, 12], "armL", PLUM), ([(214, 250, 0.068), (228, 276, 0.066), (260, 296, 0.060)], [22, 16, 0.9], "armL", PLUM), ([(196, 248, 0.074), (212, 278, 0.074), (238, 296, 0.070)], [16, 13, 0.9], "armL", PLUMDK), ([(354, 266, -0.018), (388, 292, -0.024), (418, 296, -0.024)], [14, 20, 12], "armR", PLUM), ([(380, 286, -0.022), (402, 328, -0.030), (444, 362, -0.040)], [23, 20, 0.9], "armR", PLUM), ([(404, 296, -0.022), (424, 326, -0.026), (446, 340, -0.030)], [16, 13, 0.9], "armR", PLUMDK), ([(368, 282, -0.024), (376, 322, -0.034), (404, 364, -0.044)], [18, 15, 0.9], "armR", PLUMDK))): J(f"sleeve{i}", T(L, R, 20), bn, c_, "fur")
    for t, bn, w, FG in (("L", "armL", (186, 238, 0.082), ((172, 232, 0.090), (174, 242, 0.096), (184, 228, 0.094))), ("R", "armR", (422, 294, -0.022), ((434, 286, -0.014), (438, 296, -0.010), (430, 304, -0.008)))): [J(f"fing{t}{i}", T([w, tuple((np.array(w) + np.array(e)) / 2), e], [7.5, 6.5, 4], 12), bn, GREY) for i, e in enumerate(FG)]
    # the head, ears, beard, the fan of hair
    A("head", ell(at(292, 182, 0.030), (30 * Q, 30 * Q, 28 * Q), sub=5), "head", YEL); LIM("snout", [(282, 190, 0.054), (268, 196, 0.080), (258, 199, 0.094)], [18, 11, 6], "head", WHITE); J("nose", ell(at(253, 197, 0.102), (5.5 * Q, 5 * Q, 4.5 * Q), sub=3), "head", ORANGE)
    for i, (L, R) in enumerate((([(306, 164, 0.034), (314, 146, 0.036), (320, 122, 0.030)], [11, 11, 0.9]), ([(284, 160, 0.034), (278, 150, 0.030), (274, 132, 0.026)], [9, 9, 0.9]))): J(f"ear{i}", T(L, R, 18), "head", YEL, "fur")
    for i, (L, R, c_) in enumerate((([(306, 178, -0.010), (336, 156, -0.016), (362, 142, -0.020), (376, 122, -0.024)], [26, 34, 24, 0.9], ORANGE), ([(308, 184, -0.012), (346, 176, -0.020), (386, 168, -0.028), (414, 176, -0.034)], [26, 32, 22, 6], ORANGE), ([(308, 192, -0.006), (344, 196, -0.014), (366, 214, -0.020)], [22, 23, 0.9], ORANGE), ([(282, 184, -0.012), (262, 186, -0.020), (252, 212, -0.020), (268, 232, -0.016)], [22, 21, 16, 0.9], ORANGE), ([(282, 176, -0.016), (260, 168, -0.022), (254, 148, -0.024)], [20, 16, 0.9], ORANGE), ([(292, 172, -0.03), (296, 156, -0.05), (312, 140, -0.056)], [26, 24, 0.9], REDDK))): J(f"hair{i}", T(L, R, 24), "head", c_, "fur")
    for i, (L, R) in enumerate((([(392, 160, -0.030), (420, 172, -0.034), (434, 200, -0.036), (472, 216, -0.040)], [16, 16, 14, 0.9]), ([(430, 194, -0.034), (446, 214, -0.036), (458, 232, -0.038)], [12, 10, 0.9]), ([(374, 178, -0.028), (396, 204, -0.030), (398, 226, -0.032), (410, 244, -0.032)], [15, 13, 11, 0.9]), ([(394, 206, -0.028), (380, 226, -0.028), (388, 248, -0.028)], [11, 9, 0.9]))): J(f"lock{i}", T(L, R, 18), "head", PLUM, "fur")
    for i, (x, y, u, v, d, r, c_) in enumerate(((280, 200, 300, 256, 0.066, 15, WHITE), (286, 202, 280, 244, 0.066, 13, WHITE), (292, 200, 316, 240, 0.056, 13, WHITE), (298, 226, 314, 334, 0.044, 14, WHITE), (304, 270, 352, 342, 0.046, 14, WHITE), (290, 224, 268, 236, 0.030, 15, YEL), (300, 226, 324, 246, 0.026, 15, YEL), (288, 228, 280, 262, 0.036, 14, YEL), (300, 228, 306, 264, -0.040, 16, YEL), (290, 226, 276, 254, -0.036, 14, YEL))): tuft(f"ruff{i}", x, y, u, v, d, r, "body" if i in (3, 4) else "head", c_, 0.012 if i == 4 else 0.0)
    b.paint(front(P2([(280, 306), (344, 306), (352, 360), (336, 396), (300, 384), (288, 340)], 7)), MAIN, on=["skirt", "lap"]); b.paint(front(P2([(272, 172), (284, 178), (296, 174), (300, 168), (286, 170)]), 0.02), ORANGE, on=["head"])
    b.build(voxel=0.0062, smooth=4, band=0.0032, wband=0.032)
    EYE = [(-1.0, -0.4), (-0.4, 0.1), (0.4, 0.5), (1.0, 0.75), (0.8, -0.1), (0.2, -0.6), (-0.5, -0.7)]
    def look(u, v):
        c = np.tile(srgb(WHITE), (len(u), 1)); q = np.hypot((u + 0.05) / 0.46, (v + 0.05) / 0.62); c[q < 1] = srgb("#C83030"); c[q < 0.42] = srgb(INK); return c
    L_.eyes(b, k, B, [(at(298, 182, 0.02), N * 0.92 + E * 0.18), (at(276, 182, 0.02), N * 0.52 - E * 0.84)], (0.0195, 0.0145), EYE, look, YEL, rimwide=1.2, cut=(0.12, 0.35), shut=1.0, lw=0.26); k.export(out)


if __name__ == "__main__":
    delphoxmega(*args())
