# Zacian's Crowned Form sculpted again from nothing, from its two pictures: the wolf in a clean blue coat with a sword
# held in its teeth, a gold mask and ears with a pink cross on the brow, wings of gold blades swept back from the
# shoulders with blue vanes under them, a broad pink sash from the collar to the hip on each side and a full pink tail.
#   blender --background --factory-startup --python sculpts/zaciancrowned.py -- <the export's Zacian-Crowned.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
MAIN, BLUELT, BLUEDK, PINK, PINKLT, PINKDK, CREAM, CREAMDK, BLACK, GOLD, GOLDLT, GOLDDK, WHITE, INK = "#3A94E4", "#7CC0F6", "#245E9E", "#E8887A", "#F8B4A6", "#B05A4C", "#F2E8D6", "#C8B8A0", "#26242A", "#E6CE66", "#F6EAA0", "#B0963C", "#FAFAF6", "#17131A"
B = L_.Short(280, 540, 0.0019, 0.82); Q = B.q; at = lambda x, y, d: B.at(560 - x, y, d); E = -unit(*B.E); N = B.N; UP = np.array([0, 0, 1.0])


def zaciancrowned(src, out):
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
    A("chest", T([(300, 300, 0.0), (350, 256, 0.0), (388, 214, 0.0)], [72, 76, 50], 40)); A("body", T([(330, 296, 0.0), (270, 298, 0.0), (210, 300, 0.0), (180, 304, 0.0)], [70, 58, 54, 56], 40)); A("neck", T([(376, 250, 0.0), (412, 226, 0.0), (440, 218, 0.0)], [62, 50, 40], 34), "head"); A("head", ell(at(454, 222, 0.0), (43 * Q, 40 * Q, 39 * Q), sub=5), "head"); A("snout", T([(462, 246, 0.0), (478, 262, 0.0), (490, 270, 0.0)], [31, 22, 13], 28), "head", CREAM); J("nose", ell(at(497, 268, 0.0), (8 * Q, 8 * Q, 8 * Q), sub=3), "head", PINK)
    # the gold mask: a brow plate, cheek guards, two ears lined in black
    for s in (1, -1):
        plate(f"brow{s}", [(424, 196), (446, 176), (474, 178), (494, 204), (492, 232), (478, 250), (468, 226), (440, 216)], lambda x, y: (0.079 - 0.0011 * max(0, x - 452)) * s, "head", GOLD, 0.010); plate(f"guard{s}", [(404, 212), (428, 206), (450, 224), (440, 236), (456, 250), (430, 252), (410, 238)], 0.085 * s, "head", GOLD, 0.010)
        J(f"ear{s}", T([(434, 204, 0.050 * s), (432, 172, 0.066 * s), (440, 136, 0.070 * s)], [17, 15, 0.9], 22), "head", GOLD, "metal"); J(f"earin{s}", T([(440, 196, 0.066 * s), (440, 172, 0.083 * s), (442, 150, 0.078 * s)], [6, 7, 0.9], 16), "head", BLACK); flat(f"horn{s}", [(490, 212, 0.020 * s), (500, 184, 0.040 * s), (494, 150, 0.050 * s)], [9, 9, 0.9], "head", GOLD, 0.6)
        flat(f"cross{s}a", [(492, 236, 0.032 * s), (486, 206, 0.046 * s), (478, 178, 0.046 * s)], [2.5, 4, 2], "head", PINK, 0.7); flat(f"cross{s}b", [(452, 206, 0.088 * s), (474, 210, 0.070 * s), (490, 212, 0.048 * s)], [1, 3.6, 2], "head", PINK, 0.7)
    J("helm", T([(446, 186, 0.0), (470, 194, 0.0), (487, 214, 0.0), (495, 236, 0.0), (496, 250, 0.0)], [22, 27, 22, 12, 3], 26), "head", GOLD, "metal"); flat("crossup", [(476, 170, 0.0), (492, 190, 0.0), (504, 214, 0.0), (504, 236, 0.0)], [2, 5, 5, 2], "head", PINK, 1.0)
    flat("crownhorn", [(478, 188, 0.0), (482, 160, 0.0), (480, 122, 0.0)], [14, 11, 0.9], "head", GOLD, 0.7)
    # blue shag at the throat, the breast and the hip
    for s in (1, -1):
        for i, (x, y, u, v, r) in enumerate(((430, 240, 432, 352, 26), (410, 250, 404, 330, 26), (440, 246, 448, 316, 16))): tuft(f"beard{s}{i}", x, y, u, v, 0.056 * s, r, "head", MAIN, 0.01 * s)
        for i, (x, y, u, v, r) in enumerate(((160, 320, 118, 424, 26), (176, 340, 106, 476, 22), (196, 350, 190, 420, 22), (270, 340, 262, 372, 14), (240, 340, 228, 376, 14), (300, 344, 296, 374, 14))): tuft(f"shag{s}{i}", x, y, u, v, 0.088 * s, r, ("hindL" if s > 0 else "hindR") if i < 3 else "body", MAIN)
    # legs in cream with black claws
    for t, L, R, bn in (("L", [(296, 356, 0.080), (292, 410, 0.090), (294, 470, 0.090), (298, 512, 0.090)], [42, 26, 18, 16], "legL"), ("R", [(384, 330, -0.070), (392, 400, -0.080), (408, 456, -0.080), (432, 494, -0.080)], [42, 25, 17, 14], "legR"), ("hL", [(188, 322, 0.080), (166, 388, 0.092), (130, 444, 0.092), (142, 488, 0.092)], [56, 36, 19, 15], "hindL"), ("hR", [(212, 330, -0.080), (214, 392, -0.090), (206, 440, -0.090), (232, 478, -0.090)], [52, 34, 18, 14], "hindR")):
        A("limb" + t, T(L, R, 28), bn, CREAM); x, y, d = L[-1]; A("paw" + t, T([(x, y, d), (x + 15, y + 9, d)], [17, 17], 22), bn, CREAM)
        for i in (-1, 0, 1): J(f"toe{t}{i}", T([(x + 8, y + 7, d + 0.021 * i), (x + 20, y + 10, d + 0.024 * i), (x + 33 - 3 * abs(i), y + 18, d + 0.024 * i)], [12, 12, 2], 16), bn, BLACK, "shell")
    # the wings: blades of gold one over another, blue vanes between them
    for s in (1, -1):
        z = lambda x, y, s=s: (0.086 + 0.00045 * (330 - x) + 0.0002 * (260 - y)) * s; q3 = lambda L: [(x, y, z(x, y)) for x, y in L]
        flat(f"blade{s}0", q3([(346, 292), (318, 226), (276, 150), (196, 90), (76, 40)]), [6, 24, 32, 23, 1], "body", GOLD, 0.34); flat(f"blade{s}1", [(x, y, d - 0.012 * s) for x, y, d in q3([(330, 262), (292, 206), (216, 148), (128, 108)])], [12, 24, 20, 1], "body", GOLD, 0.34); flat(f"blade{s}2", [(x, y, d + 0.004 * s) for x, y, d in q3([(330, 270), (268, 240), (208, 226), (172, 210), (158, 172)])], [8, 14, 17, 13, 1], "body", GOLD, 0.4)
        flat(f"vane{s}0", [(x, y, d - 0.020 * s) for x, y, d in q3([(336, 250), (276, 186), (210, 164), (160, 136)])], [20, 20, 13, 1], "body", MAIN, 0.4, "fur"); flat(f"vane{s}1", [(x, y, d - 0.008 * s) for x, y, d in q3([(320, 262), (256, 222), (200, 206), (162, 202)])], [16, 15, 9, 1], "body", MAIN, 0.4, "fur"); flat(f"edge{s}", [(x, y, d + 0.0115 * s) for x, y, d in q3([(334, 268), (308, 214), (264, 146), (196, 96), (120, 62)])], [1, 3.5, 4.5, 3, 0.8], "body", GOLDLT, 0.5)
        J(f"shoulder{s}", T([(388, 236, 0.075 * s), (356, 190, 0.094 * s), (316, 140, 0.092 * s)], [30, 34, 1], 26), "body", MAIN, "fur"); flat(f"collar{s}", [(404, 224, 0.080 * s), (386, 190, 0.090 * s), (364, 150, 0.092 * s)], [5, 9, 0.9], "body", GOLD, 0.6)
        # the sash
        G = [(430, 276, 0.085), (414, 330, 0.125), (366, 368, 0.142), (300, 374, 0.140), (240, 346, 0.146), (186, 300, 0.150), (140, 262, 0.146), (104, 236, 0.132), (88, 206, 0.122)]; J(f"sash{s}", T([(x, y, d * s) for x, y, d in G], [8, 21, 26, 28, 25, 19, 14, 9, 1], 24), "body", PINK, "cloth"); J(f"fork{s}", T([(112, 244, 0.134 * s), (92, 226, 0.13 * s), (72, 200, 0.126 * s)], [9, 6, 0.9], 14), "body", PINK, "cloth")
        for i, L in enumerate(([(330, 356, 0.172), (290, 352, 0.172), (250, 332, 0.170)], [(300, 384, 0.166), (268, 372, 0.170), (240, 352, 0.170)])): J(f"seam{s}{i}", T([(x, y, d * s) for x, y, d in L], [0.8, 2.4, 0.8], 10), "body", GOLDLT)
        for i, L in enumerate(([(196, 252), (204, 262), (184, 276)], [(284, 262), (300, 268), (320, 286)], [(272, 290), (284, 296), (296, 312)], [(150, 300), (162, 298), (176, 286)])): J(f"scar{s}{i}", T([(x, y, (0.118 if x < 260 else 0.140) * s) for x, y in L], [1, 4, 1], 12), "body", WHITE)
    # the sword across the jaws, its hilt out on the far side
    H = np.array(at(478, 286, 0.085)); K_ = np.array(at(190, 330, 0.285)); d_ = unit(*(K_ - H)); u = unit(*np.cross(N, d_)); w = np.cross(d_, u); ln = np.linalg.norm(K_ - H); sec = lambda s_, a_, e_: [H + d_ * s_ + u * a_ * Q, H + d_ * s_ - u * a_ * Q, H + d_ * s_ + w * e_ * Q, H + d_ * s_ - w * e_ * Q]
    J("sword", hull(sec(0.03, 11, 6) + sec(ln * 0.86, 9.5, 5) + [K_], merge=3), "head", GOLD, "metal"); J("fuller", hull(sec(0.05, 4.5, 7) + sec(ln * 0.8, 3.4, 6), merge=3), "head", PINK, "metal"); J("guardbar", T([(446, 334, 0.115), (440, 304, 0.12), (432, 282, 0.12), (414, 268, 0.115)], [1, 10, 9, 1], 18), "head", GOLD, "metal"); J("guardgem", ell(at(430, 296, 0.132), (9 * Q, 8 * Q, 8 * Q), sub=3), "head", MAIN, "shell"); J("hilt", T([(470, 287, 0.09), (504, 280, -0.05), (534, 274, -0.10)], [8, 8, 9], 18), "head", GOLD, "metal"); J("pommel", T([(534, 262, -0.10), (538, 276, -0.105), (532, 290, -0.10)], [3, 11, 3], 16), "head", GOLD, "metal"); J("pommelgem", ell(at(545, 272, -0.108), (6 * Q, 8 * Q, 6 * Q), sub=3), "head", MAIN, "shell")
    # the tail
    for i, (L, r) in enumerate((([(156, 268, 0.0), (104, 300, 0.0), (52, 366, 0.0), (22, 448, 0.0)], 42), ([(156, 278, 0.014), (110, 326, 0.018), (72, 396, 0.02), (52, 470, 0.016)], 42), ([(160, 290, -0.012), (124, 346, -0.014), (96, 410, -0.016), (80, 466, -0.014)], 38), ([(166, 304, 0.004), (136, 360, 0.004), (112, 412, 0.004), (98, 450, 0.0)], 30))): J(f"tail{i}", T(L, [20, r, r * 0.9, 1.2], 20), "tail", PINK, "fur")
    for i, (L, r) in enumerate((([(196, 262, 0.0), (148, 254, 0.0), (112, 272, 0.0)], 26), ([(190, 270, 0.03), (150, 276, 0.03), (124, 300, 0.03)], 22), ([(190, 270, -0.03), (150, 276, -0.03), (124, 300, -0.03)], 22))): J(f"root{i}", T(L, [r, r, 1], 24), "tail", MAIN, "fur")
    b.paint(lambda P: (X(P)[:, 1] < 352) * (X(P)[:, 0] < 420) * 1.0, MAIN); b.paint(lambda P: smoothstep(1.3, -1.3, X(P)[:, 1] - 366 - 10 * np.sin(X(P)[:, 0] / 5)), MAIN, on=["limbL", "limbR"]); b.paint(lambda P: smoothstep(1.3, -1.3, X(P)[:, 1] - 400 + 0.7 * (X(P)[:, 0] - 150) - 9 * np.sin(X(P)[:, 1] / 5)), MAIN, on=["limbhL", "limbhR"]); b.paint(lambda P: 0.4 * smoothstep(316, 366, X(P)[:, 1]), BLUEDK, on=["body", "chest"]); b.paint(lambda P: 0.4 * smoothstep(250, 180, X(P)[:, 1]) * (X(P)[:, 0] < 400), BLUELT, on=["chest", "body"])
    b.paint(P2([(444, 222), (470, 218), (488, 232), (484, 246), (470, 256), (452, 244)]), BLACK, on=["head", "snout", "neck"]); b.paint(P2([(470, 248), (486, 246), (510, 250), (510, 292), (458, 292), (454, 268)]), CREAM, on=["snout", "head"])
    b.build(voxel=0.0078, smooth=4, band=0.003, wband=0.034)
    EYE = [(-0.95, 0.15), (-0.4, 0.55), (0.3, 0.6), (0.95, 0.15), (0.6, -0.5), (0.0, -0.7), (-0.6, -0.45)]
    def look(u, v):
        q = np.hypot(u + 0.1, v); c = np.tile(srgb(WHITE), (len(u), 1)); c[q < 0.55] = srgb("#F0D050"); c[q < 0.24] = srgb(INK); return c
    L_.eyes(b, k, B, [(at(466, 234, 0.0), N * 0.9 + E * 0.42), (at(466, 234, 0.0), -N * 0.9 + E * 0.42)], (0.025, 0.018), EYE, look, "#77727C", rimwide=1.0, cut=(0.25, 0.3), shut=0.9, lw=0.24); k.export(out)


if __name__ == "__main__":
    zaciancrowned(*args())
