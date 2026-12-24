# Mega Falinks sculpted again from nothing, from its two pictures: six troopers locked into one knight, a captain for a head
# and breast, a lance on one arm, a great round shield on the other and two of the troop for its feet.
#   blender --background --factory-startup --python sculpts/falinksmega.py -- <the export's Falinks-Mega.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
MAIN, GOLDLT, GOLDDK, BLACK, BLACKLT, RED, REDDK, WHITE, BLUE, BLUELT, INK = "#F2C81E", "#FADF6A", "#B8921A", "#26262A", "#44444C", "#E0231E", "#A01414", "#F6F6F4", "#38B0EE", "#B4E8FC", "#17131A"
B = L_.Short(285, 548, 0.0020, 0.66); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def falinksmega(src, out):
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
    def disc(n, c, o, rs, bone):                    # a target: rings one on another
        c = np.array(c); o = unit(*o); [J(f"{n}{i}", lathe(c + o * i * 2.2 * Q, o, [(0, -10 * Q), (r * Q, -10 * Q), (r * 0.98 * Q, 2 * Q), (r * 0.8 * Q, 5 * Q), (0, (6 + (9 if i == len(rs) - 1 else 0)) * Q)], seg=36), bone, col, "shell") for i, (r, col) in enumerate(rs)]
    def face(on, x, y, z, w, h): b.paint(front(P2([(x - w, y - h * 0.50), (x - w * 0.45, y - h * 0.95), (x, y - h * 0.40), (x + w * 0.45, y - h * 0.95), (x + w, y - h * 0.50), (x + w * 0.98, y + h * 0.40), (x + w * 0.5, y + h), (x - w * 0.5, y + h), (x - w * 0.98, y + h * 0.40)], 1.6), z), BLACK, on=[on])
    A("cap", ell(at(294, 366, 0.0), (66 * Q, 64 * Q, 62 * Q), sub=5), "head"); J("horn", T([(294, 326, 0.012), (284, 268, 0.004), (274, 202, 0.0)], [33, 21, 1.0], 26), "head", RED, "shell"); J("hornb", T([(318, 320, -0.050), (330, 296, -0.056), (326, 276, -0.056)], [18, 11, 1], 18), "head", RED, "shell"); J("visor", hull([np.array(at(*p)) for p in ((294, 286, 0.080), (276, 322, 0.102), (314, 322, 0.100), (292, 352, 0.140), (292, 316, 0.120), (286, 324, 0.070), (302, 324, 0.070))], merge=3), "head", MAIN, "shell")
    A("trunk", ell(at(290, 458, 0.0), (36 * Q, 34 * Q, 33 * Q), sub=5), "body"); J("hornt", T([(290, 432, 0.036), (290, 412, 0.050), (291, 396, 0.050)], [12, 9, 1], 16), "body", RED, "shell"); LIM("neckb", [(290, 420, 0.0), (290, 440, 0.0)], [30, 28], "body", BLACK); [J(f"wing{e}", T([(290 + 28 * e, 446, 0.010), (290 + 44 * e, 442, 0.014), (290 + 62 * e, 434, 0.012)], [8, 8, 1], 14), "body", MAIN, "shell") for e in (1, -1)]
    # the lance arm
    LIM("jointL", [(240, 366, 0.010), (214, 366, 0.016)], [19, 21], "armL", BLACK); A("ballL", ell(at(180, 364, 0.024), (49 * Q, 47 * Q, 46 * Q), sub=5), "armL"); disc("tgL", at(186, 354, 0.112), N * 0.96 + E * 0.05, ((31, GOLDLT), (22, WHITE), (11, RED)), "armL"); J("lance", T([(160, 352, 0.006), (112, 376, 0.010), (16, 420, 0.016)], [50, 31, 1.2], 32), "armL", RED, "shell"); J("spikeL", T([(182, 320, 0.0), (184, 300, 0.0), (188, 278, 0.0)], [20, 12, 1], 20), "armL", RED, "shell")
    # the shield arm
    disc("shoulder", at(350, 366, 0.020), E * 0.95 + N * 0.3, ((30, WHITE), (15, RED)), "armR"); LIM("jointR", [(352, 370, 0.0), (384, 372, 0.0)], [18, 20], "armR", BLACK); A("ballR", ell(at(420, 366, 0.0), (52 * Q, 50 * Q, 50 * Q), sub=5), "armR", BLACK); o = unit(*(E * 0.90 + N * 0.52 + UP * 0.10)); c = np.array(at(462, 344, 0.030)); J("shield", lathe(c, o, [(0, -6 * Q), (96 * Q, -20 * Q), (116 * Q, -22 * Q), (120 * Q, -16 * Q), (114 * Q, -8 * Q), (70 * Q, 10 * Q), (30 * Q, 20 * Q), (0, 22 * Q)], seg=56), "armR", MAIN, "metal"); J("shieldg", lathe(c + o * 8 * Q, o, [(68 * Q, -2 * Q), (72 * Q, 2.6 * Q), (66 * Q, 5.4 * Q), (0, 6 * Q), (0, -2 * Q)][::1], seg=48), "armR", GOLDLT, "metal"); J("shieldw", lathe(c + o * 12 * Q, o, [(0, 0), (46 * Q, 0), (42 * Q, 9 * Q), (0, 13 * Q)], seg=44), "armR", WHITE, "metal"); J("boss", tube([c + o * 20 * Q, c + o * 42 * Q, c + o * 78 * Q], [32 * Q, 19 * Q, 1.2 * Q], seg=28, per=5), "armR", RED, "shell"); J("spikeR", T([(430, 322, -0.020), (434, 306, -0.022), (438, 292, -0.024)], [14, 9, 1], 16), "armR", RED, "shell")
    # two of the troop for feet
    for s, bn, x, y, r, d in ((-1, "legL", 240, 506, 37, 0.030), (1, "legR", 340, 508, 38, 0.010)): LIM("leg" + bn, [(290 + 16 * s, 474, 0.0), (x - 6 * s, y - 18, d)], [15, 17], bn, BLACK); A("ball" + bn, ell(at(x, y, d), (r * Q, r * Q, r * 0.95 * Q), sub=5), bn); J("horn" + bn, T([(x - 6, y - 28, d + 0.010), (x - 10, y - 46, d + 0.010), (x - 12, y - 64, d + 0.008)], [16, 10, 1], 18), bn, RED, "shell"); disc("tg" + bn, at(x + r * 0.80, y - 2, d + 0.046), E * 0.84 + N * 0.55, ((17, WHITE), (9, RED)), bn); [A(f"foot{bn}{e}", ell(at(x + 17 * e, y + 32, d + 0.010), (13 * Q, 14 * Q, 10 * Q), sub=4), bn, BLACK) for e in (1, -1)]
    face("cap", 286, 376, 0.03, 48, 38); face("trunk", 288, 464, 0.02, 27, 19); face("balllegL", 234, 512, 0.03, 28, 21); face("balllegR", 334, 514, 0.02, 28, 21); b.paint(lambda P: smoothstep(-1.4, 1.4, X(P)[:, 1] - 372 - 0.2 * (X(P)[:, 0] - 180)), BLACK, on=["ballL"]); b.paint(lambda P: smoothstep(1.4, -1.4, X(P)[:, 1] - 356 - 0.3 * (X(P)[:, 0] - 420)), MAIN, on=["ballR"])
    sl = lambda n, L, r, bone, c_=BLUE: J(n, T(L, r, 10), bone, c_)
    for i, (x, y, z, bn) in enumerate(((226, 506, 0.106, "legL"), (246, 508, 0.108, "legL"), (326, 508, 0.090, "legR"), (346, 510, 0.088, "legR"))): J(f"eyef{i}", ell(at(x, y, z), (4.5 * Q, 4 * Q, 9 * Q), sub=3), bn, BLUELT)
    for i, L in enumerate(([(276, 456, 0.070), (284, 463, 0.074), (276, 470, 0.072)], [(302, 456, 0.070), (294, 463, 0.074), (302, 470, 0.072)])): sl(f"wink{i}", L, [2.4, 2.4, 2.4], "body")
    for i, (x, y, z, bn) in enumerate(((196, 392, 0.106, "armL"), (172, 396, 0.106, "armL"), (424, 388, 0.102, "armR"), (444, 378, 0.090, "armR"))): J(f"eyea{i}", ell(at(x, y, z), (7 * Q, 4 * Q, 4.5 * Q), rot=(0, 24, 0), sub=3), bn, BLUELT)
    for i, (x, y) in enumerate(()): J(f"dot{i}", ell(at(x, y, 0.110 if i < 2 else 0.108), (3.6 * Q,) * 3, sub=2), "head", BLUELT)
    b.build(voxel=0.0076, smooth=4, band=0.003, wband=0.034)
    EYE = [(-0.8, -0.9), (-1.0, 0.0), (-0.2, 0.3), (1.0, 1.0), (0.9, -0.2), (0.4, -0.9)]
    def look(u_, v): return np.tile(srgb(BLUELT), (len(u_), 1))
    L_.eyes(b, k, B, [(at(302, 370, 0.0), N * 0.98 + E * 0.14), (at(272, 371, 0.0), N * 0.98 - E * 0.18)], (0.0205, 0.027), EYE, look, "#58585F", rimwide=1.16, cut=(0.12, 0.35), shut=1.0, lw=0.26); k.export(out)


if __name__ == "__main__":
    falinksmega(*args())
