# Mega Skarmory sculpted again from nothing, from its two pictures: a gold bird of blades, wings and tail and legs all long
# sickles of gold and navy steel, a visored head on a jointed navy neck.
#   blender --background --factory-startup --python sculpts/skarmorymega.py -- <the export's Skarmory-Mega.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
MAIN, GOLDLT, GOLDDK, NAVY, NAVYLT, NAVYDK, RED, WHITE, INK = "#EAC22C", "#F8E07A", "#A8821A", "#33456E", "#4E639A", "#1F2C4A", "#E23A34", "#FAFAF6", "#17131A"
B = L_.Short(285, 548, 0.0018, 0.84); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def skarmorymega(src, out):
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
    sk = lambda n, L, R, bone, c, f=0.30: flat(n, L, R, bone, c, f, "metal", 14)
    A("bodyc", ell(at(262, 306, 0.0), (80 * Q, 62 * Q, 54 * Q), sub=5)); J("bodyp", ell(at(298, 330, 0.026), (44 * Q, 42 * Q, 28 * Q), sub=4), "body", MAIN, "metal"); LIM("neck", [(206, 310, 0.0), (172, 318, 0.0), (140, 314, 0.0), (112, 306, 0.0)], [46, 30, 23, 23], "head", NAVY)
    for i, (x, y, r) in enumerate(((196, 312, 47), (172, 318, 36), (152, 318, 29))): d_ = unit(*(-E * 0.98 - UP * 0.1)); J(f"ringn{i}", lathe(at(x, y, 0.0), d_, [(0, 0), (r * Q, 0), (r * 0.94 * Q, 16 * Q), (0, 18 * Q)], seg=30), "head", (NAVY, NAVYLT, NAVY)[i], "metal")
    A("head", ell(at(98, 298, 0.0), (32 * Q, 28 * Q, 27 * Q), sub=5), "head"); LIM("beak", [(84, 300, 0.0), (52, 312, 0.0), (18, 330, 0.0)], [22, 13, 1.5], "head"); J("beakb", T([(84, 316, 0.0), (52, 326, 0.0), (30, 332, 0.0)], [13, 7, 1.0], 16), "head", GOLDDK, "metal")
    for s in (1, -1): J(f"cheek{s}", hull([np.array(at(x, y, z * s)) for x, y, z in ((74, 288, 0.036), (132, 300, 0.052), (146, 316, 0.050), (112, 322, 0.048), (84, 314, 0.040), (106, 304, 0.062))], merge=3), "head", MAIN, "metal"); sk(f"crestn{s}", [(118, 284, 0.016 * s), (132, 236, 0.032 * s), (160, 206, 0.040 * s), (202, 192, 0.044 * s)], [8, 11, 9, 0.9], "head", NAVY, 0.4)
    sk("crest", [(94, 286, 0.0), (98, 250, 0.0), (120, 214, 0.0)], [15, 13, 0.9], "head", MAIN, 0.6)
    # wings: a gold sickle before three navy, gold ones beyond; the same on the far side
    for s, bn in ((1, "wingR"), (-1, "wingL")):
        z = lambda e, s=s: e * s; G = 0.050 if s > 0 else 0.046
        sk(f"w{s}n0", [(256, 292, z(0.050)), (320, 180, z(0.110)), (412, 92, z(0.150)), (524, 14, z(0.180))], [12, 27, 21, 0.9], bn, NAVY); sk(f"w{s}n1", [(262, 290, z(0.054)), (318, 206, z(0.120)), (374, 164, z(0.150)), (436, 146, z(0.166))], [12, 22, 15, 0.9], bn, NAVY); sk(f"w{s}n2", [(268, 290, z(0.056)), (318, 234, z(0.126)), (362, 214, z(0.150)), (414, 216, z(0.162))], [12, 20, 13, 0.9], bn, NAVY)
        sk(f"w{s}g0", [(246, 290, z(0.066)), (262, 200, z(0.120)), (316, 104, z(0.146)), (398, 38, z(0.164))], [13, 32, 24, 0.9], bn, MAIN, 0.34); sk(f"w{s}g1", [(236, 280, z(0.040)), (220, 220, z(0.070)), (240, 170, z(0.086)), (276, 150, z(0.090))], [13, 23, 16, 0.9], bn, GOLDLT); sk(f"w{s}g2", [(222, 276, z(0.034)), (186, 214, z(0.064)), (196, 148, z(0.080)), (238, 100, z(0.088))], [12, 21, 16, 0.9], bn, MAIN); sk(f"w{s}g3", [(210, 278, z(0.030)), (156, 232, z(0.056)), (140, 192, z(0.066)), (152, 160, z(0.070))], [11, 18, 13, 0.9], bn, GOLDLT)
    # the tail and the legs, all sickles
    LIM("tailj", [(320, 316, 0.0), (352, 328, 0.0), (376, 336, 0.0)], [26, 15, 12], "tail", MAIN); J("tailk", T([(368, 334, 0.0), (386, 346, 0.0), (392, 320, 0.0)], [13, 13, 9], 18), "tail", NAVY, "metal"); J("backfin", hull([np.array(at(x, y, z)) for x, y, z in ((302, 250, 0.0), (316, 224, 0.0), (344, 230, 0.0), (376, 212, 0.0), (350, 272, 0.0), (326, 292, 0.0), (330, 252, 0.014), (330, 252, -0.014))], merge=2), "tail", NAVY, "metal")
    for i, (L, c_) in enumerate((([(384, 318, 0.0), (400, 272, 0.004), (426, 240, 0.006), (460, 214, 0.008)], MAIN), ([(390, 326, 0.0), (424, 280, -0.010), (452, 258, -0.014), (482, 250, -0.016)], NAVY), ([(328, 314, 0.020), (354, 280, 0.030), (378, 256, 0.034), (406, 242, 0.036)], MAIN))): sk(f"tailu{i}", L, [7, 13, 10, 0.9], "tail", c_)
    for s, bn, x0, y0 in ((1, "legR", 380, 360), (-1, "legL", 312, 362)):
        J(f"legj{s}", T([(x0 - 40 if s > 0 else 300, 330, 0.040 * s), (x0 - 4, y0, 0.050 * s), (x0 - 2, y0 + 26, 0.052 * s)], [18, 12, 10], 18), bn, NAVY, "metal")
        for i, (dx, dy, c_) in enumerate(((68, 176, MAIN), (112, 170, NAVY), (150, 152, MAIN), (170, 130, NAVY)) if s > 0 else ((36, 158, MAIN), (52, 142, NAVY), (76, 132, MAIN), (92, 120, NAVY))): sk(f"leg{s}{i}", [(x0 - 2, y0 + 20, 0.052 * s), (x0 + dx * 0.10 + 2 * i, y0 + 20 + dy * 0.40, (0.054 + 0.010 * i) * s), (x0 + dx * 0.46, y0 + 20 + dy * 0.74, (0.056 + 0.014 * i) * s), (x0 + dx, y0 + 6 + dy, (0.058 + 0.016 * i) * s)], [6, 13, 10, 0.9], bn, c_)
    b.paint(lambda P: 0.45 * smoothstep(310, 352, X(P)[:, 1]), GOLDDK, on=["bodyc"]); b.paint(lambda P: smoothstep(1.4, -1.4, X(P)[:, 0] - 206 - 0.4 * np.abs(X(P)[:, 1] - 306)), NAVY, on=["bodyc"])
    b.build(voxel=0.0066, smooth=4, band=0.003, wband=0.030)
    EYE = [(-1.0, -0.5), (-0.3, 0.1), (0.5, 0.6), (1.0, 0.85), (0.9, 0.0), (0.4, -0.6), (-0.4, -0.75)]
    def look(u, v):
        c = np.tile(srgb(RED), (len(u), 1)); c[np.hypot((u + 0.02) / 0.22, (v + 0.02) / 0.4) < 1] = srgb(INK); return c
    L_.eyes(b, k, B, [(at(92, 294, 0.0), N * s - E * 0.42 + UP * 0.05) for s in (1, -1)], (0.0235, 0.0165), EYE, look, NAVY, rimwide=1.35, cut=(0.12, 0.35), shut=1.0, lw=0.26); k.export(out)


if __name__ == "__main__":
    skarmorymega(*args())
