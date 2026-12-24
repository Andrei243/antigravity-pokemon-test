# White Kyurem sculpted again from nothing, from its two pictures: a slender dragon of white fur and grey hide, one arm cased
# in ice and the other a wing, plates of ice at shoulder, hip and shin, and a turbine for a tail that bursts into plumes.
#   blender --background --factory-startup --python sculpts/kyuremwhite.py -- <the export's Kyurem-White.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, slab, ring_band, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
MAIN, WHITE, GREYDK, ICE, ICELT, ICEDK, GOLD, STEEL, STEELDK, HIDE, INK = "#F2F1EE", "#FDFDFB", "#9C9CA2", "#7CCDE8", "#C6ECF6", "#4A9FC4", "#F2C230", "#B4B4BA", "#6E6E78", "#C6C5C6", "#17131A"
B = L_.Short(275, 552, 0.0017, 0.76); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def kyuremwhite(src, out):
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
    H_ = lambda n, P, bone="body", c=MAIN, m=3, s="shell": J(n, hull([np.array(at(*p)) for p in P], merge=m), bone, c, s); kx = float(np.linalg.norm(np.array(at(1, 0, 0)) - np.array(at(0, 0, 0)))); sheet = lambda n, P, th, c, bone="body", z=0.0, s="shell": J(n, slab([(x * kx, (-y) * Q) for x, y in P], np.array(at(0, 0, z)), B.E, UP, th), bone, c, s)
    def edged(n, P, z, bone="body", c=None, r=None, th=0.012, inset=5):          # a plate with a rim of gold
        c = c or MAIN; r = r or GOLD; m_ = np.mean(np.array(P, float), 0); sheet(n + "r", P, th, r, bone, z); sheet(n, [tuple(m_ + (np.array(p) - m_) * max(0.2, 1 - inset / max(1, np.linalg.norm(np.array(p) - m_)))) for p in P], th * 1.7, c, bone, z)
    ice = lambda n, P, bone="body", m=3: stone(b, n, [np.array(at(*p)) for p in P], bone, ICE, ICELT, ICEDK, m, "metal"); stone = sibling("calyrex").stone
    def icy(n, P, z, th, bone): m_ = np.mean(np.array(P, float), 0); ice(n, [(x, y, z) for x, y in P] + [(m_[0] + (x - m_[0]) * 0.55, m_[1] + (y - m_[1]) * 0.55, z + e * th) for x, y in P for e in (1, -1)], bone)
    LIM("neck", [(82, 226, 0.020), (118, 214, 0.016), (142, 246, 0.010), (148, 300, 0.0), (148, 350, 0.0)], [22, 20, 22, 30, 40], "head"); A("belly", ell(at(156, 420, 0.0), (54 * Q, 64 * Q, 52 * Q), sub=5), "body", HIDE); LIM("breast", [(144, 330, 0.0), (148, 380, 0.0)], [42, 46], "body", HIDE); A("head", ell(at(78, 222, 0.022), (28 * Q, 23 * Q, 22 * Q), sub=5), "head"); LIM("beak", [(68, 230, 0.030), (52, 240, 0.036)], [15, 6], "head", ICE)
    icy("crest", [(56, 216), (56, 176), (74, 162), (76, 146), (96, 128), (90, 176), (76, 208)], 0.024, 0.012, "head"); J("gold", T([(58, 224, 0.046), (62, 202, 0.048), (74, 186, 0.044)], [5, 8, 1], 12), "head", GOLD, "metal"); icy("jawi", [(56, 238), (92, 226), (116, 226), (100, 246), (76, 252)], 0.030, 0.016, "head"); [J(f"beard{i}", T([(84 + 7 * i, 244, 0.030), (86 + 8 * i, 264 + 4 * i, 0.034)], [7, 0.9], 10), "head", WHITE, "fur") for i in range(2)]
    for i, (L, R, d) in enumerate((([(76, 198), (112, 180), (156, 178), (206, 154), (284, 134)], [11, 18, 9, 17, 0.9], 0.026), ([(80, 206), (120, 194), (164, 184), (206, 170), (262, 158)], [10, 15, 8, 12, 0.9], 0.012), ([(92, 206), (132, 200), (168, 190)], [12, 13, 0.9], 0.040), ([(80, 196), (110, 176), (140, 168)], [10, 11, 0.9], 0.0), ([(98, 214), (124, 214), (150, 206)], [12, 12, 0.9], 0.004))): J(f"mane{i}", T([(x, y, d) for x, y in L], R, 18), "head", WHITE, "fur")
    for i, (x, y, u_, v) in enumerate(((116, 320, 100, 360), (128, 330, 118, 380), (142, 334, 140, 390), (158, 332, 162, 384), (170, 322, 184, 366))): tuft(f"ruff{i}", x, y, u_, v, 0.074 - 0.004 * abs(i - 1.5), 15, "body", WHITE)
    # ice: shoulder, breast, hips, shins
    icy("shoulder", [(146, 296), (200, 264), (232, 272), (240, 330), (206, 348), (160, 344)], 0.080, 0.022, "body"); icy("shoulderF", [(72, 300), (112, 276), (130, 290), (118, 330), (92, 344)], -0.060, 0.018, "body"); [J(f"icicle{i}", T([(x, y, z), (u_, v, z - 0.006)], [10, 0.9], 6), "body", ICELT, "shell") for i, (x, y, z, u_, v) in enumerate(((224, 282, 0.060, 258, 276), (228, 306, 0.060, 262, 318), (212, 270, 0.030, 244, 254)))]
    icy("hipN", [(176, 338), (200, 356), (214, 410), (216, 492), (196, 460), (184, 410)], 0.090, 0.012, "legR"); icy("hipF", [(96, 376), (72, 402), (60, 446), (70, 476), (92, 440), (104, 402)], -0.050, 0.012, "legL")
    LIM("legN", [(204, 420, 0.050), (232, 454, 0.074), (222, 484, 0.074), (238, 510, 0.076), (240, 530, 0.080)], [44, 34, 21, 16, 17], "legR", HIDE); LIM("legF", [(122, 440, -0.050), (90, 466, -0.070), (104, 492, -0.070), (92, 516, -0.066), (76, 526, -0.060)], [40, 30, 20, 15, 16], "legL", HIDE); icy("shinN", [(214, 490), (232, 512), (248, 526), (226, 552), (208, 540), (222, 520)], 0.106, 0.010, "legR"); icy("shinF", [(104, 498), (78, 506), (50, 502), (38, 530), (66, 530), (92, 520)], -0.030, 0.010, "legL")
    for bn, x, y, d in (("legR", 246, 540, 0.088), ("legL", 70, 526, -0.050)): [J(f"toe{bn}{i}", T([(x + 12 * i, y - 6, d + 0.020), (x + 13 * i - 3, y + 2, d + 0.036), (x + 14 * i - 5, y + 10, d + 0.040)], [8, 7, 0.9], 12), bn, WHITE, "shell") for i in (-1, 0, 1)]
    # the arm of ice
    LIM("armL", [(108, 318, -0.050), (72, 336, -0.070), (54, 350, -0.074)], [20, 15, 13], "armL"); icy("gaunt", [(6, 268), (70, 262), (78, 276), (60, 330), (40, 372), (20, 386), (18, 330)], -0.070, 0.024, "armL"); [ice(f"icl{i}", [(x - 7, y, -0.060), (x + 7, y, -0.060), (x, y, -0.046), (x, y, -0.074), (u_, v, -0.056)], "armL", 1) for i, (x, y, u_, v) in enumerate(((22, 380, 10, 414), (32, 380, 26, 420), (44, 368, 44, 402), (52, 346, 72, 356)))]
    # the arm that is a wing
    LIM("armR", [(184, 326, 0.080), (212, 350, 0.110), (190, 384, 0.126), (166, 404, 0.134)], [20, 17, 16, 15], "armR"); J("cuff", ring_band(at(206, 340, 0.106), unit(*(E * 0.7 - UP * 0.7)), 19 * Q, 0.022, thick=0.008), "armR", STEEL, "metal"); [J(f"fing{i}", T([(162, 404, 0.138), (152 + 7 * i, 420, 0.146), (150 + 11 * i, 434, 0.142)], [9, 7, 0.9], 10), "armR", WHITE, "fur") for i in range(3)]
    for i, (L, R, d) in enumerate((([(196, 386), (268, 338), (360, 288), (458, 250)], [17, 28, 21, 0.9], 0.130), ([(196, 390), (270, 352), (350, 312), (440, 274)], [16, 27, 20, 0.9], 0.122), ([(196, 394), (262, 366), (336, 334), (408, 304)], [15, 24, 18, 0.9], 0.114), ([(194, 396), (250, 382), (312, 356), (372, 338)], [14, 20, 15, 0.9], 0.106), ([(192, 398), (236, 394), (286, 376)], [12, 15, 0.9], 0.100))): flat(f"quill{i}", [(x, y, d) for x, y in L], R, "armR", WHITE if i % 2 == 0 else "#E4E3E2", 0.30, "fur", 18)
    # the turbine
    LIM("tailb", [(206, 432, 0.0), (244, 436, 0.0), (290, 434, 0.0)], [34, 14, 22], "tail", STEEL); d_ = unit(*(E + UP * 0.04)); c = np.array(at(282, 432, 0.0)); w_ = 1.0 * Q; J("drum", lathe(c, d_, [(0, 0), (22 * w_, 0), (34 * w_, 20 * kx), (36 * w_, 34 * kx), (36 * w_, 78 * kx), (30 * w_, 92 * kx), (0, 92 * kx)], seg=44), "tail", STEEL, "metal"); [J(f"hoop{i}", ring_band(c + d_ * x * kx, d_, 37 * w_, 0.010, thick=0.006), "tail", STEELDK if i % 2 else WHITE, "metal") for i, x in enumerate((36, 52, 78))]
    for i, t in enumerate(np.linspace(0, 2 * math.pi, 9)[:-1]): o = UP * math.sin(t + 0.3) + N * math.cos(t + 0.3); J(f"rivet{i}", ell(c + d_ * 66 * kx + o * 36 * w_, (6 * Q, 6 * Q, 6 * Q), sub=2), "tail", STEELDK, "metal")
    for i, (P, z) in enumerate((([(262, 420), (276, 380), (350, 346), (362, 366), (330, 396), (290, 408)], 0.010), ([(266, 446), (292, 470), (372, 482), (352, 470), (300, 456)], 0.014), ([(262, 430), (300, 404), (356, 400), (340, 420), (290, 436)], -0.060))): edged(f"vane{i}", P, z, "tail", WHITE, STEEL, 0.010, 7)
    for i, (L, R, d) in enumerate((([(362, 432), (418, 416), (480, 372), (548, 344)], [28, 34, 22, 0.9], 0.0), ([(362, 426), (400, 388), (420, 354), (440, 324)], [24, 26, 18, 0.9], 0.020), ([(364, 444), (410, 452), (456, 420), (510, 392)], [24, 26, 19, 0.9], 0.030), ([(364, 450), (396, 478), (414, 500), (424, 512)], [22, 22, 14, 0.9], 0.010), ([(364, 452), (388, 482), (394, 506)], [18, 15, 0.9], 0.034), ([(366, 446), (410, 472), (440, 484)], [20, 17, 0.9], -0.010), ([(364, 424), (384, 384), (392, 350)], [18, 17, 0.9], -0.020), ([(366, 436), (420, 430), (470, 402)], [26, 26, 0.9], -0.036))): J(f"plume{i}", T([(x, y, d) for x, y in L], R, 20), "tail", WHITE if i % 2 == 0 else "#E8E7E4", "fur")
    b.build(voxel=0.0064, smooth=4, band=0.003, wband=0.034)
    EYE = [(-1.0, -0.4), (-0.4, 0.1), (0.4, 0.5), (1.0, 0.7), (0.8, -0.1), (0.2, -0.6), (-0.5, -0.7)]
    def look(u_, v):
        c = np.tile(srgb("#F8D848"), (len(u_), 1)); c[np.hypot((u_ + 0.05) / 0.24, (v + 0.02) / 0.6) < 1] = srgb(INK); return c
    L_.eyes(b, k, B, [(at(76, 222, 0.022), N * s - E * 0.32 + UP * 0.06) for s in (1, -1)], (0.0185, 0.0135), EYE, look, "#D8D6D4", rimwide=1.24, cut=(0.12, 0.35), shut=1.0, lw=0.26); k.export(out)


if __name__ == "__main__":
    kyuremwhite(*args())
