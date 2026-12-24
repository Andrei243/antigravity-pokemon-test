# Meloetta's Pirouette Forme sculpted again from nothing, from its two pictures: a dancer on one point under a great orange
# turban wound in staves, a dark ball with two leaves on it, a skirt of four curled petals and red eyes.
#   blender --background --factory-startup --python sculpts/meloettapirouette.py -- <the export's Meloetta-Pirouette.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
MAIN, DARKLT, DARKDK, ORANGE, ORANGELT, ORANGEDK, WHITE, SHADE, RED, INK = "#6E6260", "#8E8280", "#4C4240", "#F28A58", "#FBAE84", "#A85634", "#F6F6FA", "#C8CAD6", "#D8283C", "#201A1C"
B = L_.Short(286, 550, 0.0018, 0.95); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def meloettapirouette(src, out):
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
    A("face", ell(at(284, 314, 0.0), (57 * Q, 55 * Q, 56 * Q), sub=5), "head", WHITE); LIM("neck", [(286, 366, 0.0), (286, 392, 0.0)], [10, 13], "body"); LIM("torso", [(286, 386, 0.0), (288, 412, 0.0), (292, 436, 0.0)], [13, 17, 24], "body")
    # the turban: a cap, then broad bands wound one over another, each ruled with staves
    A("cap", ell(at(290, 282, -0.022), (64 * Q, 62 * Q, 52 * Q), sub=5), "head", MAIN); from sculptkit import loop
    for i, (x, y, r, h, tl) in enumerate(((290, 262, 66, 20, 0.10), (294, 236, 74, 21, 0.16), (298, 206, 82, 22, 0.24))):
        c = np.array(at(x, y, -0.012)); u, v = E, N; ax = unit(*(UP - E * -tl)); u = unit(*(E - ax * (E @ ax))); v = np.cross(ax, u); n = 44; V, F = lathe(c - ax * h * Q, ax, [(0, 0), (r * 0.80 * Q, 0), (r * 0.98 * Q, h * 0.30 * Q), (r * 1.04 * Q, h * Q), (r * 1.02 * Q, h * 1.6 * Q), (r * 0.9 * Q, h * 2 * Q), (0, h * (2 if i < 2 else 1.7) * Q)], seg=n); J(f"wrap{i}", (V, F), "head", (ORANGE, "#EE8250", ORANGE)[i], "cloth")
        for j in range(3): J(f"stave{i}{j}", loop([c - ax * h * Q + ax * h * (0.55 + 0.45 * j) * Q + (u * math.cos(a) + v * math.sin(a)) * r * (1.012, 1.045, 1.035)[j] * Q for a in np.linspace(0, 2 * math.pi, 41)[:-1]], 1.5 * Q, seg=6, per=1), "head", ORANGEDK, "cloth")
        for j, a in enumerate((0.5, 1.9, 3.4, 4.9)): p = [c - ax * h * Q + ax * h * t * Q + (u * math.cos(a + i) + v * math.sin(a + i)) * r * k_ * Q for t, k_ in ((0.35, 1.0), (1.0, 1.045), (1.65, 1.02))]; J(f"bar{i}{j}", tube(p, [1.3 * Q] * 3, seg=6, per=5), "head", ORANGEDK, "cloth")
    pad(b, B, "banner", [(158, 158), (200, 168), (250, 164), (300, 160), (356, 172), (376, 206), (372, 240), (330, 226), (270, 218), (212, 220), (156, 206)], lambda u, v: 0.128 - 0.0000085 * (u - 268) ** 2, ORANGE, "head", thick=0.016); [J(f"bstave{j}", T([(162, 170 + j * 12, 0.050), (210, 180 + j * 12, 0.122), (268, 177 + j * 13, 0.147), (322, 178 + j * 14, 0.126), (366, 192 + j * 14, 0.066)], [1.6] * 5, 8), "head", ORANGEDK, "cloth") for j in range(3)]
    J("ball", ell(at(226, 204, 0.142), (27 * Q, 27 * Q, 28 * Q), sub=5), "head", MAIN, "shell")
    for i, L in enumerate(([(218, 184, 0.142), (200, 160, 0.140), (184, 128, 0.134)], [(236, 182, 0.142), (244, 156, 0.140), (254, 126, 0.134)])): flat(f"leaf{i}", L, [6, 13, 0.9], "head", MAIN, 0.5, "leaf"); (x, y, d), z = L[1], L[2]; flat(f"leaft{i}", [(x, y - 4, d + 0.001), ((x + z[0]) / 2, (y + z[1]) / 2, d), z], [9, 9.5, 0.95], "head", DARKLT, 0.56, "leaf")
    J("mic", T([(228, 228, 0.150), (238, 250, 0.146), (256, 262, 0.134)], [4, 4, 5], 14), "head", MAIN); J("micb", ell(at(262, 263, 0.130), (10 * Q, 10 * Q, 10 * Q), sub=4), "head", MAIN)
    J("gem", ell(at(304, 290, 0.093), (8 * Q, 5 * Q, 14 * Q), sub=4), "head", ORANGE, "shell"); J("circlet", T([(234, 292, 0.052), (262, 290, 0.088), (304, 291, 0.095), (332, 290, 0.066)], [1.6] * 4, 8), "head", DARKLT); J("smile", T([(286, 348, 0.090), (294, 351, 0.090), (302, 348, 0.086)], [0.7, 1.5, 0.7], 8), "head", INK)
    # the skirt: four petals curled up at their points
    for i, (L, r) in enumerate((([(280, 430, 0.02), (226, 446, 0.060), (176, 442, 0.076), (152, 424, 0.074)], 25), ([(300, 432, 0.02), (352, 456, 0.066), (396, 458, 0.070), (412, 436, 0.064)], 26), ([(278, 428, -0.02), (240, 418, -0.070), (208, 414, -0.100), (190, 392, -0.106)], 24), ([(300, 428, -0.02), (332, 418, -0.072), (354, 412, -0.104), (366, 390, -0.110)], 24))):
        P = [at(*p) for p in L]; S_ = np.array(C.spline(P, per=14)); V, F = tube(P, [r * 0.7 * Q, r * Q, r * 0.62 * Q, 0.9 * Q], seg=22, per=9); V = np.array(V); j = np.argmin(((V[:, None] - S_[None]) ** 2).sum(2), 1); o = (V - S_[j]) @ UP; V = V - np.outer(o * 0.52, UP); J(f"petal{i}", (V, F), "body", MAIN if i < 2 else "#665A58", "cloth")
    A("hip", ell(at(290, 436, 0.0), (30 * Q, 30 * Q, 17 * Q), sub=4))
    # arms, hands, legs
    LIM("armL", [(276, 384, 0.010), (256, 366, 0.030), (236, 360, 0.044), (238, 378, 0.050)], [7, 6, 6, 6.5], "armL", MAIN, 16); J("handL", ell(at(240, 390, 0.052), (13 * Q, 10 * Q, 20 * Q), sub=4), "armL", MAIN); LIM("armR", [(296, 382, 0.0), (326, 370, 0.010), (358, 384, 0.020)], [7, 6, 6.5], "armR", MAIN, 16); J("handR", ell(at(384, 378, 0.024), (25 * Q, 11 * Q, 12.5 * Q), rot=(0, -12, 0), sub=4), "armR", MAIN)
    J("legR", T([(296, 440, 0.0), (292, 490, 0.004), (286, 548, 0.006)], [17, 13, 1.2], 22), "legR", WHITE); J("legL", T([(280, 440, 0.010), (256, 466, 0.036), (246, 480, 0.044), (264, 502, 0.030), (284, 518, 0.016)], [16, 14, 13, 9, 1.2], 22), "legL", WHITE)
    b.paint(front(P2([(200, 200), (232, 260), (232, 316), (244, 352), (200, 380)], 1.6), -9), MAIN, on=["face"]); b.paint(lambda P: smoothstep(0.004, -0.004, P @ N + 0.026), MAIN, on=["face"]); b.paint(lambda P: smoothstep(9.5, 8, np.abs(X(P)[:, 1] - 402)), ORANGE, on=["torso", "neck"])
    b.build(voxel=0.0060, smooth=4, band=0.003, wband=0.03)
    EYE = [(math.cos(t), math.sin(t)) for t in np.linspace(0, 2 * math.pi, 25)[:-1]]
    def look(u, v):
        c = np.tile(srgb(RED), (len(u), 1)); m = smoothstep(-0.2, -0.9, v)[:, None]; c = c + (srgb("#F48C9A") - c) * m * 0.8; c[np.hypot((u - 0.0) / 0.42, (v + 0.02) / 0.42) < 1] = srgb("#5E0E1C"); c[np.hypot(u + 0.22, v - 0.42) < 0.24] = srgb(WHITE); return c
    L_.eyes(b, k, B, [(at(272, 322, 0.0), N * 0.95 - E * 0.14 + UP * -0.02), (at(320, 322, 0.0), N * 0.80 + E * 0.52)], (0.022, 0.034), EYE, look, WHITE, rimwide=1.16, cut=(0.1, 0.6), shut=1.0, lw=0.24); k.export(out)


if __name__ == "__main__":
    meloettapirouette(*args())
