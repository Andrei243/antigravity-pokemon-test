# Mega Zeraora sculpted again from nothing, from its two pictures: a black cat boxer in a wide stance, legs lit blue to the
# hip with gold lightning round them, great fists, a mane with a gold blaze and two whips of tail tipped in gold.
#   blender --background --factory-startup --python sculpts/zeraoramega.py -- <the export's Zeraora-Mega.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
MAIN, BLACKLT, BLACKDK, GREY, BLUE, BLUELT, YEL, YELDK, WHITE, RED, INK = "#35363A", "#54565C", "#1E1F22", "#77757F", "#5CBCEE", "#A8E2FA", "#E8D44A", "#A8942A", "#FAFAFC", "#C8504A", "#121316"
B = L_.Short(270, 548, 0.0017, 0.84); Q = B.q; at = lambda x, y, d: B.at(560 - x, y, d); E = -unit(*B.E); N = B.N; UP = np.array([0, 0, 1.0]); MX = lambda P: [(560 - x, y) for x, y in P]


def zeraoramega(src, out):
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
    LIM("trunk", [(382, 296, 0.0), (376, 336, 0.0), (368, 376, 0.0)], [36, 28, 36], "body"); LIM("chest", [(400, 288, 0.0), (384, 312, 0.010)], [30, 32], "body", GREY)
    # legs: a long one behind, a bent one before
    LIM("legA", [(354, 382, 0.030), (298, 396, 0.070), (246, 416, 0.080), (212, 456, 0.080), (194, 500, 0.080)], [38, 43, 34, 21, 24], "legL"); A("footA", ell(at(176, 522, 0.092), (34 * Q, 34 * Q, 20 * Q), sub=4), "legL"); LIM("legB", [(386, 382, -0.010), (440, 398, 0.006), (466, 410, 0.010), (424, 430, -0.014), (408, 460, -0.030)], [36, 39, 38, 22, 18], "legR"); A("footB", ell(at(404, 484, -0.022), (27 * Q, 28 * Q, 18 * Q), sub=4), "legR")
    for bn, x, y, d, r in (("legL", 166, 530, 0.092, 28), ("legR", 400, 490, -0.022, 22)): [J(f"toe{bn}{i}", ell(at(x + i * r * 0.62, y, d + r * 0.0013), (r * 0.36 * Q, r * 0.44 * Q, r * 0.36 * Q), sub=3), bn, BLACKLT) for i in (-1, 0, 1)]; [J(f"claw{bn}{i}", T([(x + i * r * 0.62, y + 3, d + r * 0.0018), (x + i * r * 0.66, y + 12, d + r * 0.0026)], [5, 0.8], 10), bn, BLUE, "shell") for i in (-1, 0, 1)]
    # arms: thin at the shoulder, great fists
    LIM("armL", [(352, 286, 0.030), (314, 276, 0.060), (280, 270, 0.080)], [19, 14, 14], "armL", GREY); LIM("foreL", [(284, 270, 0.080), (232, 270, 0.096), (188, 286, 0.104)], [22, 36, 38], "armL"); A("fistL", ell(at(174, 298, 0.108), (38 * Q, 38 * Q, 40 * Q), sub=5), "armL"); [J(f"knL{i}", ell(at(148 + 4 * i, 286 + 18 * i, 0.150 - 0.006 * i), (14 * Q, 14 * Q, 10 * Q), sub=3), "armL", BLACKLT) for i in range(3)]; J("clawL", T([(178, 326, 0.128), (184, 342, 0.130)], [6, 0.8], 10), "armL", BLUE, "shell")
    for i, (x, y, u_, v, d, r) in enumerate(((262, 262, 300, 244, 0.086, 16), (262, 280, 306, 282, 0.090, 16), (254, 292, 288, 304, 0.090, 14), (252, 256, 278, 240, 0.080, 13))): tuft(f"furL{i}", x, y, u_, v, d, r, "armL", MAIN)
    LIM("armR", [(412, 290, -0.010), (446, 300, 0.010), (474, 296, 0.034)], [20, 15, 15], "armR", GREY); A("fistR", ell(at(490, 290, 0.046), (34 * Q, 33 * Q, 32 * Q), sub=5), "armR"); [J(f"knR{i}", ell(at(478 + 14 * i, 308, 0.078), (9 * Q, 10 * Q, 11 * Q), sub=3), "armR", BLACKLT) for i in range(3)]; J("padR", ell(at(484, 288, 0.094), (13 * Q, 9 * Q, 11 * Q), sub=4), "armR", BLUE); flat("spikeL", [(196, 276, 0.150), (214, 244, 0.152), (236, 212, 0.146)], [15, 12, 0.9], "armL", BLUE, 0.4, "shell"); flat("spikeLb", [(186, 270, 0.150), (208, 268, 0.156), (238, 266, 0.150)], [11, 9, 0.9], "armL", BLUE, 0.4, "shell"); flat("spikeR", [(508, 278, 0.060), (520, 262, 0.062), (528, 250, 0.060)], [10, 7, 0.9], "armR", BLUE, 0.4, "shell")
    # the head and its mane
    A("head", ell(at(424, 250, 0.030), (42 * Q, 40 * Q, 38 * Q), sub=5), "head"); LIM("snout", [(440, 266, 0.056), (456, 276, 0.076)], [23, 14], "head", GREY); J("nose", ell(at(464, 269, 0.090), (5 * Q, 5 * Q, 4 * Q), sub=3), "head", INK); J("mouth", ell(at(450, 288, 0.074), (10 * Q, 8 * Q, 7 * Q), sub=3), "head", RED)
    for i, (x, y, u_, v, d, r, c_) in enumerate(((400, 214, 364, 144, 0.010, 32, MAIN), (420, 208, 374, 148, 0.024, 26, YEL), (400, 224, 356, 180, 0.0, 30, MAIN), (444, 216, 486, 162, 0.0, 22, MAIN), (430, 208, 420, 160, -0.016, 30, MAIN), (392, 250, 344, 224, 0.0, 28, MAIN), (390, 262, 326, 266, -0.010, 28, MAIN), (396, 276, 350, 300, 0.010, 25, MAIN), (404, 284, 384, 322, 0.030, 20, MAIN), (430, 210, 444, 176, -0.030, 26, MAIN), (398, 240, 350, 210, -0.040, 30, MAIN), (400, 262, 352, 288, -0.040, 28, MAIN))): tuft(f"mane{i}", x, y, u_, v, d, r, "head", c_)
    for s, L in ((1, [(392, 232, 0.044), (374, 208, 0.056), (356, 184, 0.054)]), (-1, [(446, 224, -0.020), (458, 200, -0.030), (470, 176, -0.030)])): J(f"ear{s}", T(L, [19, 16, 0.9], 20), "head", GREY if s > 0 else MAIN, "fur")
    flat("brow", [(440, 246, 0.076), (456, 214, 0.074), (486, 184, 0.060)], [12, 14, 0.9], "head", BLUE, 0.4, "shell"); [flat(f"flash{i}", L, [2, 4.5, 0.9], "head", c_, 0.6, "shell") for i, (L, c_) in enumerate((([(440, 264, 0.086), (414, 252, 0.092), (378, 246, 0.078)], BLUE), ([(436, 270, 0.086), (408, 266, 0.090), (372, 264, 0.076)], YEL), ([(434, 276, 0.082), (410, 280, 0.084), (384, 280, 0.070)], YEL), ([(434, 284, 0.076), (424, 298, 0.080), (420, 314, 0.074)], YEL), ([(466, 256, 0.076), (482, 240, 0.070), (500, 218, 0.060)], BLUE)))]
    for i, (x, y, u_, v, r) in enumerate(((404, 292, 372, 304, 16), (412, 298, 386, 330, 17), (420, 300, 414, 332, 17), (400, 316, 384, 344, 11), (382, 360, 366, 396, 13))): flat(f"chestb{i}", [(x, y, 0.066), ((x + u_) / 2, (y + v) / 2, 0.076), (u_, v, 0.066)], [r, r * 0.75, 0.9], "body", BLUE, 0.5, "fur")
    # two whips of tail
    for i, (L, r, Y) in enumerate((([(350, 280, -0.050), (318, 230, -0.080), (276, 156, -0.096), (218, 86, -0.100), (160, 60, -0.100), (112, 52, -0.100)], 23, ((200, 84, 88, 106), (206, 96, 42, 178), (214, 106, 134, 158), (226, 120, 186, 176))), ([(420, 206, -0.080), (446, 160, -0.110), (470, 100, -0.120), (464, 46, -0.120), (432, 12, -0.120)], 18, ((452, 42, 380, 14), (454, 54, 328, 40), (458, 70, 398, 60), (464, 90, 432, 96))))):
        J(f"whip{i}", T(L, [r * 0.6] + [r] * (len(L) - 3) + [r * 0.8, 0.9], 20), "tail", MAIN, "fur")
        for j, (x, y, u_, v) in enumerate(Y): d = L[-2][2]; J(f"gold{i}{j}", T([(x, y, d + 0.010), ((x + u_) / 2, (y + v) / 2 - 7, d + 0.012), (u_, v, d + 0.008)], [r * 0.7, r * 0.85, 0.9], 16), "tail", YEL, "fur")
    bolt = lambda P, x0, w=17, p=26: X(P)[:, 0] - x0 - w * np.abs(((X(P)[:, 1] / p) % 1) * 2 - 1); b.paint(lambda P: smoothstep(1.4, -1.4, bolt(P, 304)) * smoothstep(-1.4, 1.4, 470 + 0.35 * (X(P)[:, 0] - 200) - X(P)[:, 1]), BLUE, on=["legA"]); b.paint(lambda P: smoothstep(1.4, -1.4, np.abs(bolt(P, 306)) - 4), YEL, on=["legA"]); b.paint(lambda P: smoothstep(-1.4, 1.4, bolt(P, 416, 18)) * smoothstep(1.4, -1.4, X(P)[:, 1] - 444), BLUE, on=["legB"]); b.paint(lambda P: smoothstep(1.4, -1.4, np.abs(bolt(P, 414, 18)) - 4) * (X(P)[:, 1] < 440), YEL, on=["legB"]); b.paint(front(P2([(360, 326), (400, 322), (392, 372), (372, 396), (356, 372)])), GREY, on=["trunk"]); b.paint(front(P2([(440, 236), (468, 254), (470, 280), (446, 286), (430, 268)]), 0.02), GREY, on=["head", "snout"])
    b.build(voxel=0.0066, smooth=4, band=0.003, wband=0.032)
    EYE = [(-1.0, -0.6), (-0.4, 0.05), (0.3, 0.55), (1.0, 0.9), (0.9, 0.0), (0.4, -0.6), (-0.4, -0.8)]
    def look(u_, v):
        c = np.tile(srgb(WHITE), (len(u_), 1)); q = np.hypot((u_ + 0.05) / 0.44, (v + 0.02) / 0.62); c[q < 1] = srgb(BLUE); c[q < 0.4] = srgb(INK); return c
    L_.eyes(b, k, B, [(at(430, 250, 0.030), N * 0.90 + E * 0.36), (at(436, 250, 0.030), N * 0.30 + E * 0.95)], (0.0255, 0.018), EYE, look, "#8E8C98", rimwide=1.2, cut=(0.12, 0.35), shut=1.0, lw=0.26); k.export(out)


if __name__ == "__main__":
    zeraoramega(*args())
