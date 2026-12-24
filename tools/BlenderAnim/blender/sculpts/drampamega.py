# Mega Drampa sculpted again from nothing, from its two pictures: an old cloud dragon, its long neck green and cream
# rising out of a storm, paws and coils of dark cloud that curl pale at their ends, a crest of plumes, beard and whiskers.
#   blender --background --factory-startup --python sculpts/drampamega.py -- <the export's Drampa-Mega.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
MAIN, GREENDK, CREAM, CLOUD, CLOUDLT, CLOUDDK, PALE, PALELT, YEL, PINK, MOUTH, WHITE, GREY, INK = "#2E9672", "#1C6A50", "#F2F0E2", "#3E4658", "#56607A", "#2C3242", "#7884A6", "#9CA8C6", "#F2CC34", "#E89CC0", "#D86460", "#FAFAF6", "#B8BCC8", "#17131A"
B = L_.Short(290, 536, 0.0017, 0.82); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def drampamega(src, out):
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
    LIM("neck", [(146, 392, 0.040), (170, 330, 0.040), (206, 262, 0.030), (208, 200, 0.024), (184, 158, 0.026), (148, 146, 0.036)], [32, 27, 23, 21, 21, 23], "head"); A("head", ell(at(128, 146, 0.044), (33 * Q, 29 * Q, 25 * Q), sub=5), "head"); LIM("snout", [(112, 150, 0.056), (76, 162, 0.074), (54, 168, 0.082)], [23, 18, 14], "head"); LIM("jaw", [(120, 166, 0.050), (104, 188, 0.060), (98, 204, 0.064)], [14, 10, 7], "head", MOUTH)
    J("beard", T([(130, 172, 0.046), (112, 202, 0.060), (98, 222, 0.064), (104, 248, 0.062)], [12, 15, 15, 0.9], 18), "head", CLOUD, "fur"); J("beardb", T([(108, 206, 0.060), (92, 218, 0.062), (88, 238, 0.062)], [12, 9, 0.9], 16), "head", CLOUD, "fur"); J("beardn", T([(108, 206, 0.056), (124, 220, 0.054), (122, 236, 0.054)], [11, 8, 0.9], 16), "head", CLOUD, "fur")
    # the crest of plumes, golden horns, whiskers, ears
    for i, (L, R, c_) in enumerate((([(136, 134, 0.030), (130, 96, 0.024), (120, 56, 0.018), (98, 10, 0.012)], [20, 25, 20, 0.9], PALE), ([(128, 132, 0.036), (104, 92, 0.036), (86, 58, 0.034), (54, 28, 0.030)], [16, 20, 15, 0.9], PALE), ([(144, 138, 0.026), (164, 112, 0.018), (180, 88, 0.012), (170, 52, 0.010)], [20, 23, 17, 0.9], PALE), ([(120, 134, 0.044), (98, 116, 0.048), (82, 90, 0.048)], [13, 13, 0.9], CLOUDLT), ([(140, 138, 0.012), (146, 100, 0.0), (150, 60, -0.004)], [23, 22, 0.9], CLOUD), ([(138, 140, 0.040), (146, 118, 0.046), (166, 104, 0.044)], [20, 17, 0.9], CLOUD), ([(150, 150, 0.0), (176, 128, -0.010), (196, 104, -0.012)], [22, 18, 0.9], CLOUD))): J(f"plume{i}", T(L, R, 22), "head", c_, "fur")
    for s in (1, -1): z = lambda e: 0.050 + e * s; J(f"horn{s}", T([(116, 140, z(0.034)), (124, 122, z(0.044)), (116, 104, z(0.048)), (104, 116, z(0.050))], [6, 6, 5, 0.9], 12), "head", YEL, "shell"); J(f"whisk{s}", T([(56, 166, 0.080 + 0.022 * s), (34, 154, 0.080 + 0.036 * s), (32, 134, 0.080 + 0.040 * s), (44, 120, 0.080 + 0.040 * s)], [4, 4, 3.6, 0.9], 10), "head", CREAM); J(f"ear{s}", T([(140, 146, z(0.030)), (158, 150, z(0.052)), (172, 134, z(0.062))], [11, 11, 0.9], 14), "head", CREAM, "fur"); J(f"lash{s}", T([(110, 150, z(0.042)), (104, 128, z(0.054)), (90, 108, z(0.060))], [4, 5, 0.9], 10), "head", CREAM, "fur"); J(f"cheek{s}", ell(at(112, 158, z(0.038)), (6 * Q, 4 * Q, 5 * Q), sub=3), "head", PINK); J(f"nostril{s}", ell(at(52, 160, 0.092 + 0.012 * s), (3 * Q, 3 * Q, 3 * Q), sub=2), "head", GREENDK)
    for i, (x, y, u_, v) in enumerate(((166, 148, 196, 136), (180, 160, 208, 164))): tuft(f"nape{i}", x, y, u_, v, 0.010, 14, "head", MAIN)
    # the cloud it lies on: breast, coils, paws
    A("cloud", ell(at(190, 446, 0.0), (106 * Q, 92 * Q, 62 * Q), sub=5), "body", CLOUD); A("coil", ell(at(326, 426, -0.030), (120 * Q, 96 * Q, 96 * Q), sub=5), "body", CLOUD); A("coilb", ell(at(400, 460, -0.020), (96 * Q, 84 * Q, 66 * Q), sub=5), "body", CLOUD); LIM("tailc", [(420, 420, -0.050), (470, 390, -0.060), (490, 420, -0.060)], [70, 62, 58], "tail", PALE)
    for i in range(12): a = 2 * math.pi * i / 12; J(f"ruff{i}", tube([np.array(at(150 + 26 * math.cos(a), 388, 0.036)) + N * 26 * math.sin(a) * Q, np.array(at(150 + 46 * math.cos(a), 384, 0.036)) + N * 46 * math.sin(a) * Q, np.array(at(150 + 64 * math.cos(a), 362 - 6 * (i % 2), 0.036)) + N * 62 * math.sin(a) * Q], [17 * Q, 17 * Q, 1 * Q], seg=14, per=6), "body", CLOUD, "fur")
    for t, L, R, c in (("F", [(150, 440, -0.010), (96, 430, 0.030), (54, 424, 0.060), (44, 456, 0.070)], [44, 40, 34, 27], (46, 430, 0.094)), ("N", [(214, 440, 0.080), (222, 446, 0.130), (200, 452, 0.170), (186, 486, 0.170)], [46, 45, 38, 30], (186, 440, 0.206))):
        LIM("paw" + t, L, R, "body", CLOUD); [J(f"claw{t}{i}", T([(c[0] + 12 * i, c[1] - 14, c[2] + 0.010), (c[0] - 6 + 12 * i, c[1] - 6, c[2] + 0.024), (c[0] - 16 + 12 * i, c[1] + 6, c[2] + 0.026)], [8, 7, 0.9], 12), "body", GREY, "shell") for i in (-1, 0, 1)]; [J(f"pad{t}{i}", T([(L[2][0] - 14 + 14 * i, 456, L[2][2] + 0.020), (L[3][0] - 14 + 15 * i, 486, L[3][2] + 0.024), (L[3][0] - 8 + 13 * i, 508, L[3][2] + 0.010)], [14, 14, 8], 14), "body", CLOUDDK, "fur") for i in range(3)]
    def curl(n, x, y, r, d, s=1, c=PALE, turns=1.35, a0=0.0, bone="body"): L = [(x + s * r * (1 - 0.70 * t) * math.cos(a0 + t * turns * 2 * math.pi), y + r * (1 - 0.70 * t) * math.sin(a0 + t * turns * 2 * math.pi), d + 0.020 * t) for t in np.linspace(0, 1, 17)]; J(n, tube([at(*p) for p in L], [r * (0.42 - 0.20 * t) * Q for t in np.linspace(0, 1, 17)], seg=16, per=3), bone, c, "fur")
    for i, (x, y, r, d, s, c, a0) in enumerate(((452, 360, 70, 0.066, 1, PALE, 3.4), (372, 470, 56, 0.130, 1, PALE, 3.6), (270, 482, 42, 0.166, 1, PALE, 3.2), (484, 432, 48, 0.040, -1, PALELT, 2.6), (440, 372, 66, -0.150, 1, PALE, 3.4), (330, 470, 60, -0.160, -1, CLOUDLT, 3.2))): curl(f"curl{i}", x, y, r, d, s, c, a0=a0, bone="tail" if i in (0, 3, 4) else "body")
    for i, (x, y, u_, v, d, r, c_) in enumerate(((456, 330, 476, 278, 0.010, 26, PALE), (490, 360, 522, 334, 0.0, 22, PALE), (500, 440, 540, 474, 0.020, 26, PALE), (440, 480, 470, 520, 0.060, 26, PALE), (370, 500, 378, 544, 0.080, 24, CLOUDLT), (290, 496, 288, 538, 0.110, 22, CLOUDLT), (400, 390, 430, 350, 0.040, 24, CLOUDLT), (340, 500, 330, 536, -0.080, 24, CLOUD), (430, 490, 446, 530, -0.060, 24, PALE), (230, 500, 220, 532, 0.120, 18, CLOUD))): tuft(f"wisp{i}", x, y, u_, v, d, r, "tail" if x > 430 else "body", c_)
    # a fan of green fin with its mark
    for s in (1, -1):
        for i, (u_, v) in enumerate(((236, 336), (268, 350), (292, 374), (300, 404), (276, 424))): J(f"fin{s}{i}", T([(224, 420, 0.110 * s), ((224 + u_) / 2 + 6, (420 + v) / 2, 0.136 * s), (u_, v, 0.140 * s)], [20, 22, 0.9], 18), "body", MAIN, "fur")
        o = np.array(at(240, 412, 0.182 * s)); [J(f"mark{s}{i}", hull([o + (E * (dx + a) + UP * (dy + h)) * Q + N * z * Q for a, h in ((-7, 0), (7, 0), (0, 8), (0, -8)) for z in (-5, 5)], merge=1), "body", WHITE) for i, (dx, dy) in enumerate(((-8, 0), (8, 0), (0, 10), (0, -10)))]
    fl_ = lambda P: X(P)[:, 0] - np.interp(X(P)[:, 1], [140, 160, 200, 260, 330, 400], [170, 184, 206, 202, 164, 140]); b.paint(lambda P: smoothstep(1.5, -1.5, fl_(P)) * smoothstep(-1.5, 1.5, X(P)[:, 1] - 152), CREAM, on=["neck"]); b.paint(lambda P: smoothstep(-1.4, 1.4, X(P)[:, 1] - np.interp(X(P)[:, 0], [40, 80, 120, 150], [168, 164, 158, 152])), CREAM, on=["snout", "head"])
    b.build(voxel=0.0076, smooth=4, band=0.003, wband=0.036)
    EYE = [(-1.0, -0.4), (-0.4, 0.1), (0.4, 0.5), (1.0, 0.7), (0.8, -0.1), (0.2, -0.6), (-0.5, -0.7)]
    def look(u_, v):
        c = np.tile(srgb(YEL), (len(u_), 1)); c[np.hypot((u_ + 0.05) / 0.26, (v + 0.02) / 0.6) < 1] = srgb(INK); return c
    L_.eyes(b, k, B, [(at(120, 144, 0.044), N * s - E * 0.36 + UP * 0.10) for s in (1, -1)], (0.022, 0.0165), EYE, look, "#6CBEA0", rimwide=1.22, cut=(0.12, 0.35), shut=1.0, lw=0.26); k.export(out)


if __name__ == "__main__":
    drampamega(*args())
