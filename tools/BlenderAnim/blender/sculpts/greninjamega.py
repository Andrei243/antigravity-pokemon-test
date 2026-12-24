# Mega Greninja sculpted again from nothing, from its two pictures: the ninja hung head down by its toes from a great star of
# water, legs folded black under it, arms crossed in the scarf of its tongue, a blue star for a mask and its tongue hanging
# in a long curl below.
#   blender --background --factory-startup --python sculpts/greninjamega.py -- <the export's Greninja-Mega.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
MAIN, NAVY, NAVYLT, CREAM, ROSE, ROSEDK, CYAN, CYANLT, CYANDK, WHITE, INK = "#34343C", "#262E86", "#4650B4", "#F0E6AA", "#F08098", "#BE5068", "#54BEEC", "#B0E6FA", "#2E8CC4", "#EEF0F4", "#141722"
B = L_.Short(280, 548, 0.0017, 0.86); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def greninjamega(src, out):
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
    # the star of water it hangs from, lying level, its near side a little down
    c = np.array(at(288, 96, 0.0)); F_ = unit(*(UP * 0.94 + N * 0.34)); u = unit(*(E - F_ * (E @ F_))); v = np.cross(F_, u); v = v if v @ N < 0 else -v
    for i, (a, r) in enumerate(((3, 208), (52, 176), (128, 172), (177, 214), (228, 150), (300, 152))):
        t = math.radians(a); d = u * math.cos(t) + v * math.sin(t); s = np.cross(F_, d); J(f"ray{i}", hull([c + s * 30 * Q * e + F_ * 5 * f * Q for e in (1, -1) for f in (1, -1)] + [c + d * r * 0.42 * Q + s * 27 * e * Q + F_ * 4 * f * Q for e in (1, -1) for f in (1, -1)] + [c + d * r * 0.36 * Q + F_ * 9 * Q, c + d * r * 0.36 * Q - F_ * 9 * Q, c + d * r * Q], merge=3), "body", CYAN, "metal")
        J(f"wave{i}", hull([c + d * r * k_ * Q + s * w * e * Q + F_ * h * f * Q for k_, w, h in ((0.60, 15, 6.5), (0.74, 10, 4.8)) for e in (1, -1) for f in (1, -1)], merge=2), "body", CYANLT, "metal")
    for i, (r, col, h) in enumerate(((58, CYANLT, 9.5), (50, CYAN, 10.5), (34, CYANDK, 11.5))): J(f"pool{i}", lathe(c - F_ * h * Q, F_, [(0, 0), (r * Q, 0), (r * Q, 2 * h * Q), (0, 2 * h * Q)], seg=40), "body", col, "metal")
    # legs folded under it, the feet on the star
    LIM("shinR", [(286, 176, 0.020), (276, 146, 0.030), (268, 122, 0.030)], [15, 9, 8], "legR", NAVY, 18); LIM("shinL", [(322, 186, -0.010), (306, 160, -0.016), (302, 126, -0.014)], [14, 9, 8], "legL", NAVY, 18)
    for t, w, bn, T_ in (("R", (268, 122, 0.030), "legR", ((246, 110, 0.040), (272, 106, 0.070), (292, 108, 0.030))), ("L", (302, 126, -0.014), "legL", ((288, 108, 0.000), (316, 108, 0.022), (336, 112, -0.030)))): [A(f"toe{t}{i}", T([w, tuple((np.array(w) + np.array(e)) / 2), e], [7, 6, 9.5], 14), bn, NAVY) for i, e in enumerate(T_)]
    A("thighR", ell(at(292, 218, 0.036), (39 * Q, 38 * Q, 53 * Q), sub=5), "legR"); A("thighL", ell(at(334, 222, -0.024), (36 * Q, 36 * Q, 44 * Q), sub=5), "legL"); LIM("hip", [(288, 258, 0.0), (284, 280, 0.0)], [28, 21], "body"); LIM("trunk", [(284, 278, 0.0), (276, 304, 0.0), (278, 336, 0.0)], [20, 25, 24], "body")
    for i, (x, y, d, rx, rz, bn) in enumerate(((292, 198, 0.094, 17, 22, "legR"), (352, 208, 0.016, 13, 20, "legL"), (292, 312, 0.084, 17, 9, "armR"))): J(f"pad{i}", ell(at(x, y, d), (rx * Q, 9 * Q, rz * Q), rot=(0, 0, 31 if i != 1 else 60), sub=4), bn, WHITE)
    for i, (x, y, d, bn, k_) in enumerate(((258, 238, 0.080, "legR", 1.0), (366, 240, -0.030, "legL", 0.8))):
        o = np.array(at(x, y, d)); J(f"cross{i}", hull([o + (E * a + UP * h) * k_ * Q for a, h in ((-30, 14), (0, 5), (22, -14), (0, -5), (-5, 0), (5, 0))] + [o + N * 4 * Q, o - N * 4 * Q], merge=2), bn, CYANLT, "metal"); J(f"crossb{i}", hull([o + (E * a + UP * h) * k_ * Q for a, h in ((-4, 34), (5, 4), (8, -30), (-5, -4))] + [o + N * 5 * Q, o - N * 5 * Q], merge=2), bn, CYAN, "metal")
    # crossed arms, webbed hands
    LIM("armR", [(302, 296, 0.040), (296, 308, 0.066), (264, 312, 0.076), (252, 320, 0.080)], [15, 13, 10, 9], "armR"); LIM("armL", [(262, 294, 0.030), (290, 300, 0.054), (326, 300, 0.056), (334, 316, 0.056)], [14, 12, 10, 9], "armL")
    for t, w, bn, T_ in (("R", (250, 320, 0.080), "armR", ((232, 326, 0.092), (228, 340, 0.094), (244, 346, 0.100), (246, 310, 0.090))), ("L", (336, 318, 0.056), "armL", ((342, 324, 0.080), (348, 346, 0.074), (338, 372, 0.080), (320, 338, 0.090)))): [A(f"fing{t}{i}", T([w, tuple((np.array(w) + np.array(e)) / 2), e], [7, 5.5, 8], 14), bn, NAVY) for i, e in enumerate(T_)]
    # the scarf of tongue, the head hanging in its mask
    n = 26; J("scarf", tube([at(278 + 42 * math.cos(a), 344 + 9 * math.sin(a), 0.012 + 0.078 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, n)], [16 * Q] * n, seg=18, per=2), "head", ROSE); A("head", ell(at(286, 376, 0.020), (46 * Q, 44 * Q, 33 * Q), sub=5), "head"); LIM("jaw", [(286, 358, 0.066), (280, 366, 0.090)], [24, 13], "head", CREAM)
    J("tongue", T([(240, 362, 0.024), (208, 388, 0.020), (184, 420, 0.016), (190, 462, 0.012), (230, 490, 0.010), (264, 512, 0.010), (276, 530, 0.010)], [12, 12, 11, 12, 15, 19, 17], 24), "head", ROSE)
    sk = lambda n_, O, d, c, th=0.012: plate(n_, O, d, "head", c, th, "metal"); sk("mask", [(322, 384), (286, 392), (244, 402), (198, 444), (240, 432), (262, 418), (284, 444), (292, 408)], lambda x, y: 0.104 - 0.0010 * abs(x - 262), CYAN); sk("maskb", [(300, 388), (326, 394), (344, 436), (318, 416), (296, 428), (288, 404)], lambda x, y: 0.092 - 0.0014 * abs(x - 290), CYANDK, 0.010)
    for i, (x, y, u, v, d, r) in enumerate(((304, 392, 316, 424, 0.030, 16), (292, 398, 276, 420, 0.010, 16), (318, 386, 340, 404, 0.0, 14), (290, 400, 306, 428, -0.030, 16), (262, 394, 254, 416, -0.024, 14), (318, 380, 344, 390, -0.02, 13))): tuft(f"side{i}", x, y, u, v, d, r, "head", MAIN)
    b.paint(front(P2([(272, 258), (300, 258), (298, 300), (270, 296)], 2.0), 0.0), CREAM, on=["trunk", "hip"])
    b.build(voxel=0.0058, smooth=4, band=0.003, wband=0.03)
    EYE = [(math.cos(t), math.sin(t)) for t in np.linspace(0, 2 * math.pi, 21)[:-1]]
    def look(u, v):
        c = np.tile(srgb(WHITE), (len(u), 1)); q = np.hypot((u - 0.0) / 0.55, v / 0.55); c[q < 1] = srgb("#E45C74"); c[q < 0.42] = srgb(INK); return c
    L_.eyes(b, k, B, [(at(306, 375, 0.02), N * 0.94 + E * 0.34), (at(262, 375, 0.02), N * 0.94 - E * 0.34)], (0.0205, 0.0185), EYE, look, MAIN, rimwide=1.2, cut=(0.1, 0.5), shut="#9AA0B0" and 1.0, lw=0.26); k.export(out)


if __name__ == "__main__":
    greninjamega(*args())
