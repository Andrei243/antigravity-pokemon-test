# Mega Baxcalibur sculpted again from nothing, from its two pictures: a blue dinosaur in ice from helm to hip, the blade on
# its back grown into one great frosted broadsword set with black panes and violet thorns.
#   blender --background --factory-startup --python sculpts/baxcaliburmega.py -- <the export's Baxcalibur-Mega.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, slab, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
MAIN, BLUELT, BLUEDK, ICE, ICELT, ICEDK, VIOLET, VIOLETLT, BLACK, RED, GREY, YEL, INK = "#2C5E8E", "#4A82B4", "#1C4066", "#C6E6F0", "#ECF8FC", "#8CBCD0", "#A898DC", "#CCC0F0", "#34343A", "#DC4438", "#C4D4DC", "#F2C22C", "#17131A"
B = L_.Short(275, 550, 0.0018, 0.88); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0]); stone = sibling("calyrex").stone


def baxcaliburmega(src, out):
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
    rk = lambda n, P, bone, c=ICE, m=3: stone(b, n, [np.array(at(*p)) for p in P], bone, c, ICELT if c == ICE else VIOLETLT if c == VIOLET else c, ICEDK if c == ICE else "#7C6CB4" if c == VIOLET else c, m, "metal")
    LIM("body", [(178, 310, 0.0), (224, 340, 0.0), (272, 378, 0.0), (318, 400, 0.0)], [50, 63, 66, 54], "body"); LIM("neck", [(180, 312, 0.0), (148, 292, 0.0), (120, 286, 0.0)], [48, 40, 32], "head"); LIM("tail", [(318, 398, 0.0), (384, 396, 0.0), (440, 418, 0.0), (478, 452, 0.0), (482, 484, 0.0), (456, 500, 0.0)], [54, 40, 30, 22, 13, 2], "tail"); A("head", ell(at(116, 288, 0.0), (36 * Q, 33 * Q, 32 * Q), sub=5), "head"); LIM("jaw", [(114, 306, 0.0), (94, 318, 0.0)], [22, 13], "head")
    # the helm of ice
    rk("helm", [(150, 240, 0.024), (150, 240, -0.024), (110, 244, 0.030), (110, 244, -0.030), (70, 286, 0.020), (70, 286, -0.020), (62, 304, 0.0), (76, 306, 0.022), (76, 306, -0.022), (158, 264, 0.052), (158, 264, -0.052), (150, 296, 0.054), (150, 296, -0.054), (112, 268, 0.056), (112, 268, -0.056)], "head"); rk("horn", [(84, 288, 0.012), (84, 288, -0.012), (68, 300, 0.010), (68, 300, -0.010), (62, 286, 0.0), (60, 284, 0.0)], "head", VIOLET, 2)
    for s in (1, -1): rk(f"cheek{s}", [(138, 292, 0.054 * s), (120, 300, 0.060 * s), (150, 318, 0.048 * s), (128, 342, 0.036 * s), (114, 326, 0.050 * s), (134, 310, 0.066 * s), (132, 312, 0.034 * s)], "head"); rk(f"thornh{s}", [(130, 326, 0.044 * s), (142, 318, 0.046 * s), (136, 350, 0.040 * s), (132, 330, 0.056 * s)], "head", VIOLET, 1); rk(f"plate{s}", [(166, 246, 0.040 * s), (178, 264, 0.050 * s), (178, 286, 0.056 * s), (160, 294, 0.058 * s), (160, 262, 0.060 * s), (168, 270, 0.030 * s)], "head", ICE, 2)
    rk("brow", [(106, 254, 0.014), (106, 254, -0.014), (124, 246, 0.0), (102, 236, 0.0)], "head", VIOLET, 1); J("maw", ell(at(98, 312, 0.0), (15 * Q, 27 * Q, 9 * Q), sub=3), "head", BLACK); rk("chin", [(84, 318, 0.026), (84, 318, -0.026), (78, 326, 0.0), (104, 334, 0.034), (104, 334, -0.034), (116, 322, 0.046), (116, 322, -0.046), (98, 340, 0.0)], "head")
    # ice over the back and the breast
    A("back", ell(at(250, 312, 0.0), (52 * Q, 40 * Q, 56 * Q), rot=(0, 0, 0), sub=5), "body"); rk("root", [(232, 270, 0.040), (232, 270, -0.040), (262, 300, 0.062), (262, 300, -0.062), (330, 318, 0.030), (330, 318, -0.030), (300, 344, 0.070), (300, 344, -0.070), (270, 262, 0.030), (270, 262, -0.030)], "body", ICE, 4)
    for s in (1, -1): [rk(f"fringe{s}{i}", [(x - 14, y, 0.086 * s), (x + 14, y, 0.086 * s), (x, y - 14, 0.070 * s), (x + 4, y, 0.104 * s), (u_, v, 0.080 * s)], "body", ICE, 1) for i, (x, y, u_, v) in enumerate(((296, 330, 340, 304), (308, 348, 352, 340), (268, 290, 306, 262), (226, 276, 214, 240)))]
    # the broadsword: a rim of ice, panes of black, thorns of violet
    O = [(232, 268), (220, 236), (254, 224), (286, 176), (332, 86), (392, 70), (448, 44), (490, 14), (482, 80), (466, 176), (404, 226), (352, 306), (318, 316), (262, 312)]; kx = float(np.linalg.norm(np.array(at(1, 0, 0)) - np.array(at(0, 0, 0))))
    def sheet(n, P, th, c, z=0.0, soft=0.0): a_ = np.array(at(0, 0, z)); J(n, slab([(x * kx, (-y) * Q) for x, y in P], a_, B.E, UP, th), "body", c, "metal")
    sheet("swordrim", O, 0.050, ICE); inn = [(322, 212), (346, 172), (330, 160), (346, 98), (380, 92), (392, 108), (404, 86), (452, 66), (446, 118), (456, 128), (446, 164), (410, 186), (396, 172), (400, 196), (350, 256), (332, 282), (338, 246)]; sheet("panes", inn, 0.060, BLACK); sheet("paneb", [(276, 266), (296, 246), (318, 250), (302, 296), (284, 300)], 0.060, BLACK); sheet("spinev", [(360, 178), (352, 214), (326, 274), (312, 292), (308, 262), (286, 246), (322, 214)], 0.070, VIOLET); [J(f"edge{i}", T([(*a, 0.0), (*z, 0.0)], [15, 15], 8), "body", (ICELT, ICELT, VIOLET, VIOLET, VIOLET, VIOLET, ICELT, ICELT)[i], "metal") for i, (a, z) in enumerate(((O[2], O[3]), (O[3], O[4]), (O[4], O[5]), (O[5], O[6]), (O[6], O[7]), (O[7], O[8]), (O[9], O[10]), (O[10], O[11])))]
    for i, (x, y, u_, v) in enumerate(((372, 78, 360, 36), (376, 84, 396, 108), (446, 52, 436, 14), (478, 60, 498, 48), (468, 128, 498, 126), (456, 134, 424, 126), (468, 146, 456, 172))): rk(f"thorn{i}", [(x - 9, y, 0.018), (x + 9, y, 0.018), (x - 9, y, -0.018), (x + 9, y, -0.018), (x, y - 9, 0.0), (x, y + 9, 0.0), (u_, v, 0.0)], "body", VIOLET, 1)
    # arms with red claws at the back of the hand
    LIM("armN", [(204, 332, 0.080), (206, 372, 0.126), (164, 396, 0.150), (132, 396, 0.160)], [40, 34, 24, 21], "armR"); LIM("armF", [(174, 296, -0.080), (196, 262, -0.110), (188, 250, -0.116)], [34, 23, 19], "armL")
    for t, bn, c, RD, CL in (("N", "armR", (134, 394, 0.164), ((94, 378), (92, 390), (100, 372)), ((104, 404), (112, 412), (124, 416))), ("F", "armL", (186, 250, -0.110), ((172, 232), (176, 238), (194, 226)), ((162, 252), (164, 262), (172, 268)))): [J(f"red{t}{i}", T([c, ((c[0] + u_) / 2, (c[1] + v) / 2 - 3, c[2] + 0.020), (u_, v, c[2] + 0.016 * (i - 1) + 0.010)], [14, 10, 0.9], 14), bn, RED, "shell") for i, (u_, v) in enumerate(RD)]; [J(f"cl{t}{i}", T([c, ((c[0] + u_) / 2, (c[1] + v) / 2, c[2] + 0.012), (u_, v, c[2] + 0.012 * (i - 1) + 0.012)], [13, 9, 1.5], 14), bn, GREY, "shell") for i, (u_, v) in enumerate(CL)]
    # legs, tail ice, the thorn at the hip
    LIM("legN", [(278, 420, 0.060), (290, 470, 0.082), (296, 522, 0.082)], [58, 42, 38], "legR"); LIM("legF", [(222, 410, -0.060), (214, 450, -0.076), (212, 468, -0.076)], [46, 34, 29], "legL")
    for bn, x, y, d, r in (("legR", 290, 532, 0.092, 37), ("legL", 200, 474, -0.066, 28)): A("foot" + bn, ell(at(x, y, d), (r * Q, r * 1.02 * Q, 17 * Q), sub=4), bn); [J(f"toe{bn}{i}", T([(x + i * r * 0.6, y - 4, d + r * 0.0014), (x - 2 + i * r * 0.64, y + 4, d + r * 0.0019), (x - 4 + i * r * 0.68, y + 13, d + r * 0.0021)], [r * 0.27, r * 0.24, 0.9], 12), bn, ICELT, "shell") for i in (-1, 0, 1)]
    rk("knee", [(278, 450, 0.146), (302, 450, 0.146), (268, 466, 0.144), (312, 466, 0.142), (282, 484, 0.146), (300, 484, 0.146), (290, 466, 0.168), (290, 466, 0.120)], "legR", ICE, 2); [rk(f"scale{i}", [(x - 12, y, 0.108), (x + 12, y, 0.108), (x, y - 14, 0.106), (x, y + 14, 0.108), (x, y, 0.124), (x, y, 0.080)], "head" if i == 0 else "armR", ICE, 1) for i, (x, y) in enumerate(((174, 328), (184, 358)))]
    for i in range(9): x = 336 + 16 * i; y = np.interp(x, [336, 384, 440, 478], [448, 434, 446, 474]); rk(f"tailice{i}", [(x - 12, y - 12, 0.030), (x + 12, y - 12, 0.030), (x - 12, y - 12, -0.030), (x + 12, y - 12, -0.030), (x, y - 6, 0.046), (x, y - 6, -0.046), (x + 2, y + 13, 0.0)], "tail", ICE, 1)
    for i, (u_, v) in enumerate(((126, 440), (142, 472), (176, 484), (190, 452))): rk(f"hip{i}", [(196, 418, 0.040), (180, 430, 0.052), (196, 440, 0.040), (186, 430, 0.026), (u_, v, 0.040)], "body", VIOLET, 1)
    ice = P2([(196, 276), (240, 262), (300, 318), (322, 352), (296, 366), (276, 384), (256, 408), (244, 446), (206, 442), (190, 404), (214, 384), (226, 350), (216, 312)]); b.paint(front(ice, -9), ICE, on=["body", "back"]); b.paint(lambda P: 0.45 * smoothstep(400, 440, X(P)[:, 1]) * (X(P)[:, 1] < 446) * (X(P)[:, 0] > 330), BLUEDK, on=["body", "tail"])
    b.build(voxel=0.0072, smooth=4, band=0.003, wband=0.036)
    EYE = [(-1.0, -0.4), (-0.4, 0.1), (0.4, 0.5), (1.0, 0.7), (0.8, -0.1), (0.2, -0.6), (-0.5, -0.7)]
    def look(u_, v):
        c = np.tile(srgb(YEL), (len(u_), 1)); c[np.hypot((u_ + 0.05) / 0.22, (v + 0.02) / 0.62) < 1] = srgb(INK); return c
    L_.eyes(b, k, B, [(at(110, 282, 0.0), N * s - E * 0.36 + UP * 0.05) for s in (1, -1)], (0.0235, 0.0175), EYE, look, BLUELT, rimwide=1.22, cut=(0.12, 0.35), shut=1.0, lw=0.26); k.export(out)


if __name__ == "__main__":
    baxcaliburmega(*args())
