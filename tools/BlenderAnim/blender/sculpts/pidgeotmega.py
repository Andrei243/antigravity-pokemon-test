# Mega Pidgeot sculpted again from nothing, from its two pictures: a great bird stooping with its wings flung up, cream
# feathers tipped in blue, a yellow crest swept back over red plumes and long red streamers at brow and wing.
#   blender --background --factory-startup --python sculpts/pidgeotmega.py -- <the export's Pidgeot-Mega.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
MAIN, CREAMDK, ORANGE, ORANGEDK, YEL, RED, REDDK, BLUE, BLUELT, BLACK, BEAK, GREY, WHITE, INK = "#F3EAC6", "#CFC49A", "#F0902E", "#BC6418", "#F8DC3C", "#DE3A58", "#A62240", "#2A98DC", "#6CC0F0", "#2C2A2E", "#F0B8A4", "#8C8488", "#FAFAF6", "#17131A"
B = L_.Short(280, 500, 0.0018, 0.84); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def pidgeotmega(src, out):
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
    LIM("body", [(110, 402, 0.0), (160, 402, 0.0), (222, 386, 0.0), (282, 352, 0.0)], [38, 56, 50, 24], "body"); A("head", ell(at(82, 398, 0.0), (34 * Q, 34 * Q, 33 * Q), sub=5), "head"); LIM("throat", [(86, 402, 0.0), (120, 402, 0.0)], [32, 42], "head"); J("beak", T([(66, 414, 0.0), (52, 424, 0.0), (52, 438, 0.0)], [15, 11, 1.2], 20), "head", BEAK, "shell"); J("beakb", T([(74, 428, 0.0), (66, 440, 0.0), (60, 444, 0.0)], [10, 6, 1.0], 16), "head", BEAK, "shell")
    fl = lambda n, L, R, bone, c, f=0.26, z=None: flat(n, L, R, bone, c, f, "fur", 14)
    # crest and streamers
    for i, (L, r, c_) in enumerate((([(76, 380, 0.0), (72, 330, 0.0), (50, 286, 0.0)], 24, YEL), ([(82, 378, 0.0), (92, 334, 0.0), (128, 318, 0.0)], 24, YEL), ([(72, 382, 0.014), (58, 344, 0.014), (62, 306, 0.010)], 16, YEL), ([(72, 382, -0.014), (62, 340, -0.016), (80, 300, -0.012)], 18, YEL))): J(f"crest{i}", T(L, [r * 0.8, r, 0.9], 20), "head", c_, "fur")
    for s in (1, -1): J(f"plume{s}", T([(72, 398, 0.034 * s), (96, 372, 0.052 * s), (118, 340, 0.054 * s), (146, 308, 0.050 * s)], [9, 15, 13, 0.9], 18), "head", RED, "fur"); J(f"whisk{s}", T([(62, 402, 0.026 * s), (30, 418, 0.040 * s), (18, 446, 0.044 * s), (18, 494, 0.044 * s)], [4, 6, 6, 0.9], 12), "head", RED, "fur"); J(f"mask{s}", hull([np.array(at(x, y, z * s)) for x, y, z in ((84, 404, 0.056), (104, 400, 0.062), (122, 410, 0.070), (108, 428, 0.066), (92, 424, 0.062), (100, 414, 0.076), (98, 412, 0.040))], merge=2), "head", BLACK, "fur")
    J("tailhair", T([(98, 330, 0.0), (126, 262, -0.010), (168, 206, -0.014), (200, 178, -0.016), (258, 160, -0.020)], [8, 17, 24, 18, 0.9], 20), "head", RED, "fur"); J("tailhairb", T([(150, 226, -0.012), (186, 178, -0.016), (194, 124, -0.020)], [18, 16, 0.9], 18), "head", RED, "fur"); J("tailhairc", T([(170, 206, -0.012), (216, 170, -0.014), (248, 130, -0.016)], [18, 13, 0.9], 16), "head", RED, "fur")
    # the wings: an orange arm, long feathers with blue ends, two shorter rows over their roots
    def feather(n, a, z, w, bone, tip=0.0, c=MAIN):
        a, z = np.array(a), np.array(z); L = [tuple(a), tuple(a * 0.55 + z * 0.45), tuple(a * 0.14 + z * 0.86), tuple(z)]; fl(n, L, [w * 0.7, w, w * 0.8, 1.5], bone, c)
        if tip: p = a * tip + z * (1 - tip); fl(n + "t", [tuple(p), tuple(p * 0.45 + z * 0.55), tuple(z + (z - a) * 0.012)], [w * 1.05, w * 0.96, 1.6], bone, BLUE, 0.34)
    for i, (z, t) in enumerate((((398, 70), 0.24), ((468, 62), 0.26), ((500, 98), 0.26), ((488, 148), 0.22))): feather(f"primN{i}", (236 + 8 * i, 214 + 16 * i, 0.100 + 0.006 * i), (*z, 0.150 + 0.008 * i), 24, "wingR", t)
    for i, z in enumerate(((420, 204), (378, 240), (352, 274), (324, 310), (290, 338), (252, 362))): feather(f"secN{i}", (230 - 4 * i, 214 + 24 * i, 0.108), (*z, 0.140 - 0.008 * i), 25, "wingR")
    for i, z in enumerate(((318, 176), (322, 206), (312, 236), (296, 262), (272, 292), (246, 320))): feather(f"covN{i}", (226 - 5 * i, 206 + 22 * i, 0.124), (*z, 0.140 - 0.004 * i), 18, "wingR", c="#FBF5DC")
    LIM("armN", [(160, 382, 0.060), (184, 330, 0.086), (192, 262, 0.106), (228, 206, 0.116)], [30, 21, 17, 9], "wingR", ORANGE); J("armNe", T([(152, 376, 0.080), (178, 322, 0.104), (188, 256, 0.120), (240, 190, 0.124)], [12, 13, 11, 0.9], 18), "wingR", ORANGE, "fur")
    for i, z in enumerate(((22, 104), (54, 92), (90, 96), (120, 134))): feather(f"primF{i}", (62 + 8 * i, 262, -0.090), (*z, -0.130), 23, "wingL", 0.30)
    for i, z in enumerate(((104, 190), (120, 230), (126, 270), (124, 306))): feather(f"secF{i}", (74 + 8 * i, 268 + 10 * i, -0.080), (*z, -0.110), 21, "wingL")
    LIM("armF", [(130, 372, -0.050), (100, 324, -0.070), (60, 270, -0.084), (26, 214, -0.094)], [28, 21, 22, 10], "wingL", ORANGE); [fl(f"armFe{i}", [(30 + 18 * i, 252, -0.076), (34 + 20 * i, 226, -0.080), (24 + 24 * i, 200 + 6 * i, -0.082)], [12, 13, 0.9], "wingL", ORANGE, 0.5) for i in range(4)]
    J("streamN", T([(372, 206, 0.146), (430, 218, 0.150), (492, 204, 0.152), (530, 160, 0.154), (528, 114, 0.154), (520, 78, 0.154)], [3, 4, 6, 9, 8, 0.9], 14), "wingR", RED, "fur")
    # tail and tucked feet
    for i, (z, d) in enumerate((((430, 298), 0.030), ((438, 316), 0.0), ((420, 334), -0.030), ((400, 296), 0.050), ((400, 338), -0.050))): p0 = np.array((280, 350, d * 0.4)); z = np.array((*z, d)); fl(f"tail{i}", [tuple(p0), tuple(p0 * 0.5 + z * 0.5), tuple(z)], [14, 19, 4], "tail", RED, 0.3); q0 = p0 * 0.34 + z * 0.66; fl(f"tailt{i}", [tuple(q0), tuple(q0 * 0.5 + z * 0.5), tuple(z + (z - p0) * 0.03)], [19, 17.5, 3], "tail", (BLUE, BLUELT)[i % 2], 0.36)
    J("rump", T([(262, 360, 0.0), (300, 346, 0.0), (336, 336, 0.0)], [28, 20, 1], 20), "tail", ORANGE, "fur")
    for s, bn in ((1, "legR"), (-1, "legL")): J(f"foot{s}", T([(262, 384, 0.030 * s), (284, 388, 0.034 * s), (300, 382, 0.036 * s)], [13, 10, 6], 16), bn, GREY, "shell"); [J(f"toe{s}{i}", T([(290, 386, 0.034 * s), (300 + 4 * i, 392 - 9 * i, (0.040 + 0.008 * i) * s)], [5, 2], 10), bn, GREY, "shell") for i in range(3)]
    b.paint(lambda P: smoothstep(1.6, -1.6, X(P)[:, 1] - np.interp(X(P)[:, 0], [96, 130, 180, 240, 300], [398, 400, 392, 366, 344])) * (X(P)[:, 0] > 96), ORANGE, on=["body", "throat"]); b.paint(front(P2([(60, 376), (104, 372), (110, 396), (92, 402), (76, 400), (62, 404), (50, 396)], 2.0), -9), YEL, on=["head"]); b.paint(lambda P: 0.4 * smoothstep(420, 452, X(P)[:, 1]), CREAMDK, on=["body"])
    b.build(voxel=0.0068, smooth=4, band=0.003, wband=0.032)
    EYE = [(-1.0, -0.4), (-0.4, 0.1), (0.4, 0.5), (1.0, 0.7), (0.8, -0.1), (0.2, -0.6), (-0.5, -0.7)]
    def look(u, v):
        c = np.tile(srgb(WHITE), (len(u), 1)); q = np.hypot((u + 0.05) / 0.44, (v + 0.02) / 0.6); c[q < 1] = srgb("#D84060"); c[q < 0.42] = srgb(INK); return c
    L_.eyes(b, k, B, [(at(78, 404, 0.0), N * s - E * 0.40) for s in (1, -1)], (0.024, 0.018), EYE, look, YEL, rimwide=1.22, cut=(0.12, 0.35), shut=1.0, lw=0.26); k.export(out)


if __name__ == "__main__":
    pidgeotmega(*args())
