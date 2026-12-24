# Black Kyurem sculpted again from nothing, from its two pictures: a stooping dragon of black and grey, one arm a black
# gauntlet and the other of ice, a torn black wing and one of ice, and a generator for a tail in a white frame.
#   blender --background --factory-startup --python sculpts/kyuremblack.py -- <the export's Kyurem-Black.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, slab, ring_band, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
MAIN, BLACK, BLACKLT, GREY, GREYLT, ICE, ICELT, ICEDK, GOLD, WHITE, INK = "#46464C", "#26262C", "#5C5C64", "#A6A5A8", "#C2C1C4", "#8CCFE6", "#CDEEF8", "#4F9DBE", "#F2C230", "#F0F0F0", "#17131A"
B = L_.Short(282, 492, 0.0021, 0.76); Q = B.q; at = lambda x, y, d: B.at(560 - x, y, d); E = -unit(*B.E); N = B.N; UP = np.array([0, 0, 1.0])


def kyuremblack(src, out):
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
    H_ = lambda n, P, bone="body", c=MAIN, m=3, s="shell": J(n, hull([np.array(at(*p)) for p in P], merge=m), bone, c, s); kx = float(np.linalg.norm(np.array(at(1, 0, 0)) - np.array(at(0, 0, 0)))); sheet = lambda n, P, th, c, bone="body", z=0.0, s="shell": J(n, slab([(x * kx, (-y) * Q) for x, y in P], np.array(at(0, 0, z)), E, UP, th), bone, c, s)
    def edged(n, P, z, bone="body", c=None, r=None, th=0.012, inset=5):          # a plate with a rim of gold
        c = c or MAIN; r = r or GOLD; m_ = np.mean(np.array(P, float), 0); sheet(n + "r", P, th, r, bone, z); sheet(n, [tuple(m_ + (np.array(p) - m_) * max(0.2, 1 - inset / max(1, np.linalg.norm(np.array(p) - m_)))) for p in P], th * 1.7, c, bone, z)
    ice = lambda n, P, bone="body", m=3: stone(b, n, [np.array(at(*p)) for p in P], bone, ICE, ICELT, ICEDK, m, "metal"); stone = sibling("calyrex").stone
    def icy(n, P, z, th, bone): m_ = np.mean(np.array(P, float), 0); ice(n, [(x, y, z) for x, y in P] + [(m_[0] + (x - m_[0]) * 0.55, m_[1] + (y - m_[1]) * 0.55, z + e * th) for x, y in P for e in (1, -1)], bone)
    ring = lambda x0, y, z0, rx, rz, n=12: [(x0 + rx * math.cos(t), y, z0 + rz * math.sin(t)) for t in np.linspace(0, 2 * math.pi, n + 1)[:-1]]
    BL = lambda n, P, bone="body", c=MAIN, m=3: stone(b, n, [np.array(at(*p)) for p in P], bone, c, BLACKLT, BLACK, m, "shell")
    # a body stooping forward, its neck low and its head lower
    A("belly", ell(at(332, 362, 0.0), (62 * Q, 66 * Q, 60 * Q), rot=(0, 20, 0), sub=5), "body", GREY); LIM("chest", [(340, 340, 0.0), (366, 306, 0.0), (386, 280, 0.0)], [58, 50, 38], "body"); LIM("neck", [(368, 280, 0.0), (404, 246, 0.0), (440, 234, 0.0), (468, 244, 0.0)], [38, 27, 22, 19], "head"); A("head", ell(at(478, 254, 0.0), (26 * Q, 22 * Q, 24 * Q), sub=5), "head"); LIM("beak", [(484, 262, 0.0), (498, 276, 0.0), (508, 290, 0.0)], [16, 9, 1.5], "head", BLACK)
    for s in (1, -1):
        icy(f"cheek{s}", [(430, 238), (446, 226), (468, 240), (476, 254), (466, 270), (442, 272)], 0.044 * s, 0.010, "head"); J(f"gold{s}", T([(480, 236, 0.032 * s), (486, 214, 0.026 * s), (484, 192, 0.018 * s)], [10, 8, 0.9], 6), "head", GOLD, "metal"); [J(f"tooth{s}{i}", T([(478 + 8 * i, 262 + 5 * i, 0.034 * s - 0.006 * i * s), (480 + 8 * i, 272 + 5 * i, 0.034 * s - 0.006 * i * s)], [3.4, 0.7], 8), "head", WHITE, "shell") for i in range(3)]
    icy("crest", [(486, 240), (484, 176), (491, 150), (500, 184), (514, 222), (506, 250)], 0.0, 0.020, "head"); J("horn", T([(466, 238, 0.0), (444, 206, 0.0), (430, 180, 0.0)], [13, 10, 6], 14), "head", MAIN, "shell"); J("hornt", T([(434, 188, 0.0), (426, 170, 0.0), (420, 154, 0.0)], [6.5, 5, 0.9], 12), "head", ICELT, "shell")
    # the armour of ice on the shoulders and down the back
    icy("shoulderN", [(324, 214), (346, 240), (386, 262), (396, 296), (397, 348), (376, 318), (340, 296), (312, 262)], 0.108, 0.020, "body"); icy("shoulderF", [(404, 268), (436, 264), (446, 300), (430, 330), (410, 312)], -0.096, 0.020, "body"); [J(f"spine{i}", T([(x, y, z), ((x + u_) / 2, (y + v) / 2, z), (u_, v, z)], [10, 7, 0.9], 6), "body", ICELT, "shell") for i, (x, y, u_, v, z) in enumerate(((330, 268, 282, 242, 0.040), (322, 292, 270, 280, 0.044), (338, 262, 300, 226, -0.040)))]
    # the near arm: black, sheathed to its claws
    A("armball", ell(at(344, 296, 0.110), (31 * Q, 31 * Q, 29 * Q), sub=5), "armL"); LIM("armN", [(342, 306, 0.112), (318, 344, 0.132), (322, 392, 0.142)], [26, 22, 23], "armL"); BL("gaunt", ring(330, 392, 0.144, 27, 0.046, n=8) + ring(346, 440, 0.146, 29, 0.050, n=8) + ring(362, 470, 0.146, 20, 0.034, n=8), "armL", MAIN, 4); BL("gauntw", [(312, 356, 0.128), (346, 372, 0.176), (336, 420, 0.198), (320, 420, 0.180), (330, 360, 0.170), (322, 400, 0.140)], "armL", BLACKLT)
    [J(f"clawN{i}", T([(360, 448 + 10 * i, 0.146 + 0.026 * (i - 1)), (386, 452 + 9 * i, 0.150 + 0.034 * (i - 1)), (420 - 6 * i, 460 + 9 * i, 0.146 + 0.036 * (i - 1))], [11, 9, 0.9], 6), "armL", BLACKLT, "shell") for i in range(3)]; J("elbow", T([(326, 398, 0.150), (304, 408, 0.158), (292, 398, 0.160)], [13, 8, 0.9], 6), "armL", MAIN, "shell")
    # the far arm: of ice
    LIM("armF", [(420, 300, -0.090), (440, 330, -0.106), (452, 352, -0.108)], [21, 17, 16], "armR"); ice("iceF", ring(452, 352, -0.108, 25, 0.044, n=7) + ring(474, 396, -0.110, 29, 0.050, n=7) + ring(496, 440, -0.108, 26, 0.044, n=7), "armR", 4); [ice(f"iceh{i}", [(x - 9, y - 26, -0.104 + z), (x + 9, y - 26, -0.104 + z), (x, y - 20, -0.080 + z), (x, y - 20, -0.128 + z), (u_, v, -0.104 + z)], "armR") for i, (x, y, u_, v, z) in enumerate(((484, 460, 468, 474, 0.030), (500, 462, 496, 482, 0.0), (514, 456, 532, 470, -0.030)))]; icy("icefin", [(456, 366), (440, 380), (452, 410), (476, 418), (470, 380)], -0.066, 0.012, "armR")
    # the wings: the near one torn and black, the far one of ice
    LIM("wrootN", [(330, 276, 0.046), (322, 246, 0.070), (312, 226, 0.086)], [16, 13, 12], "wingL"); sheet("wingN", [(326, 240), (316, 226), (276, 184), (206, 168), (210, 148), (244, 150), (268, 150), (205, 96), (216, 84), (234, 90), (280, 128), (266, 70), (284, 70), (306, 126), (316, 154), (334, 168), (350, 192), (334, 190), (318, 182), (324, 208)], 0.020, MAIN, "wingL", 0.090); sheet("webN", [(216, 98), (268, 90), (290, 140), (262, 156), (216, 150)], 0.008, BLACK, "wingL", 0.090)
    LIM("wrootF", [(392, 262, -0.050), (404, 236, -0.070), (408, 218, -0.080)], [14, 12, 11], "wingR"); icy("wingF", [(398, 226), (400, 184), (386, 170), (368, 162), (369, 146), (380, 134), (378, 108), (394, 88), (406, 70), (413, 92), (411, 130), (424, 150), (420, 196), (424, 224)], -0.084, 0.016, "wingR")
    # legs of grey, plates of ice at the shins
    A("thighN", ell(at(280, 384, 0.078), (52 * Q, 50 * Q, 40 * Q), sub=5), "legL", GREY); LIM("legN", [(262, 414, 0.084), (244, 438, 0.090), (246, 466, 0.094)], [27, 17, 15], "legL", GREY); A("footN", ell(at(250, 476, 0.108), (30 * Q, 14 * Q, 26 * Q), sub=4), "legL", GREY); icy("shinN", [(236, 440), (256, 446), (268, 470), (256, 484), (240, 480), (232, 462)], 0.128, 0.010, "legL"); [J(f"toeN{i}", T([(x, 474, z), (x + dx * 0.6, 480, z), (x + dx, 490, z)], [8, 7, 0.9], 10), "legL", WHITE, "shell") for i, (x, dx, z) in enumerate(((232, -18, 0.120), (262, 14, 0.140), (270, 20, 0.104)))]
    A("thighF", ell(at(384, 378, -0.060), (44 * Q, 44 * Q, 36 * Q), sub=5), "legR", GREY); LIM("legF", [(396, 404, -0.064), (404, 430, -0.070), (412, 460, -0.070)], [25, 17, 14], "legR", GREY); A("footF", ell(at(420, 470, -0.064), (30 * Q, 14 * Q, 24 * Q), sub=4), "legR", GREY); icy("shinF", [(402, 440), (424, 442), (442, 470), (430, 482), (408, 474)], -0.036, 0.010, "legR"); [J(f"toeF{i}", T([(x, 470, z), (x + dx * 0.6, 476, z), (x + dx, 486, z)], [8, 7, 0.9], 10), "legR", WHITE, "shell") for i, (x, dx, z) in enumerate(((402, -12, -0.050), (434, 16, -0.040), (440, 20, -0.076)))]
    # the generator, its axis along the body, in a white frame
    LIM("tailb", [(300, 366, 0.0), (270, 356, 0.0), (244, 350, 0.0)], [44, 26, 24], "tail", GREY); d_ = unit(*(E * -1.0 + UP * 0.10)); c = np.array(at(248, 350, 0.0)); J("drum", lathe(c, d_, [(0, 0), (40 * Q, 0), (58 * Q, 14 * kx), (62 * Q, 44 * kx), (60 * Q, 74 * kx), (46 * Q, 90 * kx), (0, 92 * kx)], seg=10), "tail", BLACK, "metal"); J("drumb", lathe(c + d_ * 22 * kx, d_, [(0, 0), (63 * Q, 0), (66 * Q, 8 * kx), (66 * Q, 34 * kx), (62 * Q, 42 * kx), (0, 42 * kx)], seg=10), "tail", MAIN, "metal"); J("cone", lathe(c + d_ * 86 * kx, d_, [(0, 0), (40 * Q, 0), (37 * Q, 18 * kx), (28 * Q, 48 * kx), (24 * Q, 66 * kx), (0, 66 * kx)], seg=10), "tail", MAIN, "metal"); J("ringt", lathe(c + d_ * 108 * kx, d_, [(0, 0), (37 * Q, 0), (34 * Q, 22 * kx), (0, 22 * kx)], seg=10), "tail", BLACK, "metal"); J("spike", T([(108, 334, 0.0), (74, 326, 0.0), (26, 322, 0.0)], [24, 17, 0.9], 8), "tail", BLACK, "shell")
    for i, a in enumerate((0.35, 1.92, 3.5, 5.06)): o = UP * math.cos(a) + N * math.sin(a); f = c + d_ * 138 * kx; J(f"fin{i}", hull([f + o * 18 * Q + d_ * 24 * kx * e + np.cross(o, d_) * 0.008 * g_ for e in (0, 1) for g_ in (1, -1)] + [f + o * 48 * Q + d_ * 18 * kx], merge=3), "tail", MAIN, "shell")
    for i, a in enumerate((0.9, 2.2, 4.1, 5.4)): o = UP * math.cos(a) + N * math.sin(a); J(f"cell{i}", lathe(c + d_ * 44 * kx + o * 58 * Q, o, [(0, 0), (17 * Q, 0), (17 * Q, 9 * Q), (12 * Q, 13 * Q), (0, 13 * Q)], seg=14), "tail", BLACKLT, "metal")
    for s in (1, -1):
        P = [(238, 348), (232, 266), (160, 292), (156, 324)], [(240, 352), (242, 404), (208, 420), (138, 380)]
        for j, L in enumerate(P): J(f"frame{s}{j}", tube([at(x, y, (0.060 + 0.075 * (0.4 if i in (0, 3) else 1.0)) * s) for i, (x, y) in enumerate(L) for _ in (0,)], [8 * Q, 7.5 * Q, 7.5 * Q, 3 * Q], seg=4, per=1), "tail", WHITE, "metal")
    b.paint(lambda P: smoothstep(-1.4, 1.4, X(P)[:, 1] - 252 - 1.05 * (430 - X(P)[:, 0]) * (X(P)[:, 0] < 430)) * (X(P)[:, 0] > 372), GREY, on=["neck"]); b.paint(lambda P: smoothstep(-1.6, 1.6, (X(P)[:, 1] - 330) + 0.55 * (X(P)[:, 0] - 372)), GREY, on=["chest"])
    b.build(voxel=0.0066, smooth=4, band=0.003, wband=0.034)
    EYE = [(-1.0, 0.75), (-0.3, 0.6), (0.5, 0.1), (1.0, -0.45), (0.3, -0.75), (-0.4, -0.6), (-0.9, 0.0)]
    def look(u_, v):
        c = np.tile(srgb("#F8D848"), (len(u_), 1)); c[np.hypot((u_ - 0.02) / 0.24, (v + 0.02) / 0.6) < 1] = srgb(INK); return c
    L_.eyes(b, k, B, [(at(488, 254, 0.0), N * s + E * 0.36 + UP * 0.05) for s in (1, -1)], (0.0180, 0.0130), EYE, look, "#6A7086", rimwide=1.24, cut=(0.12, 0.35), shut=1.0, lw=0.26); k.export(out)


if __name__ == "__main__":
    kyuremblack(*args())
