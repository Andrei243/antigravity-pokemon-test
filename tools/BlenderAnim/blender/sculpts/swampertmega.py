# Mega Swampert sculpted again from nothing, from its two pictures: a mountain of muscle on its knuckles, great dark fins
# from the brow over the back, red spines at the cheeks and domes of red on its arms and shoulders.
#   blender --background --factory-startup --python sculpts/swampertmega.py -- <the export's Swampert-Mega.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
MAIN, BLUELT, BLUEDK, FIN, FINLT, FINDK, RED, REDDK, GREY, WHITE, ORANGE, INK = "#4AA2DC", "#7CC2EC", "#2E74A6", "#465666", "#5E7082", "#2E3A46", "#EE4234", "#B4281E", "#D8D8DC", "#F4F4F6", "#F49A2A", "#17131A"
B = L_.Short(290, 552, 0.0017, 0.84); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def swampertmega(src, out):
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
    A("bodyc", ell(at(300, 300, -0.030), (150 * Q, 100 * Q, 138 * Q), sub=5)); A("hips", ell(at(380, 420, -0.040), (118 * Q, 90 * Q, 90 * Q), sub=5)); LIM("neck", [(270, 330, 0.020), (210, 370, 0.090)], [96, 72], "head"); A("head", ell(at(182, 376, 0.110), (74 * Q, 70 * Q, 54 * Q), sub=5), "head"); LIM("jaw", [(200, 410, 0.100), (166, 422, 0.150)], [50, 32], "head", WHITE); LIM("snout", [(174, 398, 0.140), (156, 410, 0.180)], [44, 28], "head")
    def fin(n, P, d, bone, c, th=9, nx=0.0): P = [(x, y) for x, y in P]; pad(b, B, n, P, d if callable(d) else (lambda u, v: d), c, bone, thick=th * Q * 2)
    fin("finN", [(196, 372), (172, 330), (166, 280), (180, 216), (220, 150), (270, 100), (306, 86), (322, 104), (346, 176), (330, 196), (286, 214), (246, 250), (226, 300), (222, 350), (214, 376)], lambda u, v: 0.150 + 0.0002 * (330 - v) - 0.00115 * np.maximum(0, u - 200), "head", FIN, 11); fin("finF", [(138, 372), (110, 330), (94, 270), (96, 206), (114, 172), (136, 164), (176, 172), (210, 150), (214, 190), (180, 236), (164, 290), (166, 350), (158, 374)], lambda u, v: 0.120 - 0.0011 * np.maximum(0, u - 130) + 0.0001 * (330 - v), "head", FIN, 11)
    for i, L in enumerate(([(200, 340, 0.176), (194, 270, 0.186), (226, 196, 0.170), (282, 132, 0.120)], [(214, 330, 0.170), (214, 270, 0.176), (252, 206, 0.140), (316, 160, 0.086)], [(136, 330, 0.140), (120, 262, 0.150), (134, 200, 0.140)])): J(f"finline{i}", T(L, [0.8] + [2.2] * (len(L) - 2) + [0.8], 8), "head", FINDK, "skin")
    # spines at the cheeks
    for i, (a, z, r) in enumerate((((250, 396, 0.180), (386, 138, 0.250), 32), ((260, 394, 0.190), (378, 254, 0.286), 25), ((260, 400, 0.180), (316, 326, 0.270), 18), ((252, 390, 0.180), (244, 440, 0.206), 26), ((116, 372, 0.090), (24, 262, 0.090), 24), ((112, 388, 0.100), (26, 350, 0.110), 18), ((118, 398, 0.120), (90, 430, 0.140), 14), ((134, 408, 0.140), (158, 438, 0.170), 14))): a, z = np.array(a), np.array(z); J(f"spine{i}", T([tuple(a), tuple(a * 0.7 + z * 0.3), tuple(z)], [r * 0.8, r, 1.0], 22), "head", RED, "shell")
    # the arms: great balls of forearm, stacked dark fingers
    LIM("armN", [(390, 268, 0.050), (446, 320, 0.110), (450, 386, 0.150)], [78, 70, 74], "legR"); A("foreN", ell(at(424, 410, 0.180), (90 * Q, 74 * Q, 84 * Q), sub=5), "legR"); LIM("armF", [(150, 360, -0.040), (96, 410, 0.010), (74, 450, 0.040)], [60, 50, 54], "legL"); A("foreF", ell(at(70, 474, 0.060), (64 * Q, 62 * Q, 66 * Q), sub=5), "legL")
    for t, x, y0, d, bn, w, h in (("N", 326, 366, 0.262, "legR", 39, 31), ("F", 122, 468, 0.120, "legL", 34, 26)): [J(f"fing{t}{i}", ell(at(x, y0 + h * i, d - 0.004 * abs(i - 1.5)), (w * Q, 30 * Q, h * 0.60 * Q), sub=4), bn, FIN, "skin") for i in range(4 if t == "N" else 3)]
    for i, (x, y, d, r, o, bn) in enumerate(((446, 412, 0.296, 45, N * 0.95 + E * 0.3, "legR"), (412, 344, 0.268, 30, N * 0.8 + UP * 0.6, "legR"), (430, 476, 0.268, 28, N * 0.8 - UP * 0.5, "legR"), (352, 200, 0.118, 48, N * 0.75 + UP * 0.6, "body"), (40, 472, 0.130, 36, N * 0.7 - E * 0.7, "legL"), (62, 414, 0.110, 20, N * 0.7 + UP * 0.6, "legL"), (60, 536, 0.110, 18, N * 0.8 - UP * 0.4, "legL"), (330, 214, -0.168, 46, -N * 0.8 + UP * 0.5, "body"), (516, 380, 0.140, 34, E * 0.96 + N * 0.1, "legR"))): o = unit(*o); J(f"dome{i}", lathe(np.array(at(x, y, d)) - o * 20 * Q, o, [(0, 0), (r * Q, 0), (r * 0.99 * Q, 12 * Q), (r * 0.82 * Q, 24 * Q), (r * 0.46 * Q, 33 * Q), (0, 36 * Q)], seg=34), bn, RED, "shell")
    # hind legs, the band under the belly, the tail fin
    for t, x, y, d, r, bn in (("N", 480, 480, 0.030, 50, "hindR"), ("F", 262, 484, -0.060, 44, "hindL")): LIM("leg" + t, [(x, y, d), (x - 2, 522, d + 0.010)], [r, r * 0.86], bn); A("foot" + t, ell(at(x - 6, 538, d + 0.020), (r * Q, r * 1.04 * Q, 16 * Q), sub=4), bn); [J(f"toe{t}{i}", ell(at(x - 8 + i * r * 0.55, 543, d + r * 0.00175 - 0.006 * abs(i)), (8 * Q, 9 * Q, 7 * Q), sub=3), bn, FINDK, "shell") for i in (-1, 0, 1)]
    fin("tail", [(420, 420), (436, 340), (470, 250), (504, 176), (522, 196), (538, 270), (540, 350), (524, 420), (492, 476), (450, 480)], lambda u, v: -0.120, "tail", FIN, 13); [J(f"tline{i}", T(L, [0.8, 2.2, 0.8], 8), "tail", FINDK) for i, L in enumerate(([(452, 420, -0.090), (490, 320, -0.090), (512, 214, -0.090)], [(480, 430, -0.090), (514, 350, -0.090), (526, 270, -0.090)]))]
    J("belt", T([(280, 484, 0.050), (330, 520, 0.060), (400, 524, 0.050), (450, 500, 0.040)], [6, 17, 17, 6], 18), "body", FIN, "skin"); b.paint(front(P2([(210, 430), (260, 420), (330, 440), (400, 470), (440, 500), (380, 530), (290, 510), (240, 470)], 2.0), 0.0), GREY, on=["bodyc", "hips"]); b.paint(lambda P: 0.4 * smoothstep(0.02, -0.16, P @ N), BLUEDK, on=["bodyc", "hips"])
    J("smile", T([(118, 412, 0.186), (150, 424, 0.222), (190, 420, 0.206), (222, 404, 0.160)], [0.9, 2.2, 2.2, 0.9], 10), "head", INK)
    b.build(voxel=0.0086, smooth=4, band=0.003, wband=0.040)
    EYE = [(-1.0, -0.55), (-0.3, 0.1), (0.5, 0.6), (1.0, 0.75), (0.8, -0.2), (0.2, -0.75), (-0.5, -0.8)]
    def look(u, v):
        c = np.tile(srgb(ORANGE), (len(u), 1)); c[np.hypot((u + 0.05) / 0.2, (v + 0.02) / 0.36) < 1] = srgb(INK); return c
    L_.eyes(b, k, B, [(at(202, 374, 0.110), N * 0.94 + E * 0.30), (at(150, 380, 0.110), N * 0.80 - E * 0.58)], (0.024, 0.024), EYE, look, MAIN, rimwide=1.2, cut=(0.12, 0.35), shut=1.0, lw=0.24); k.export(out)


if __name__ == "__main__":
    swampertmega(*args())
