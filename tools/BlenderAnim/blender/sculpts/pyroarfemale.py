# The female Pyroar sculpted again from nothing, from its picture: a lioness with a brown back, tan legs and face and one
# long ribbon of mane, red with a golden stripe, rising off the brow and streaming behind it over the back.
#   blender --background --factory-startup --python sculpts/pyroarfemale.py -- <the export's Pyroar-Female.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
MAIN, BROWNDK, TAN, TANDK, RED, REDDK, GOLD, TEAL, WHITE, INK = "#5E5250", "#443A3A", "#DDB676", "#A98850", "#CE2C2A", "#8E1A1E", "#F8CC58", "#2E9CB2", "#FAFAF8", "#17131A"
B = L_.Short(270, 546, 0.0019, 0.88); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def pyroarfemale(src, out):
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
    LIM("chest", [(112, 322, 0.050), (150, 338, 0.030), (190, 346, 0.010)], [46, 58, 56], "body"); LIM("trunk", [(180, 344, 0.012), (246, 346, 0.0), (306, 346, -0.010), (342, 352, -0.012)], [56, 50, 50, 50], "body"); LIM("neck", [(118, 316, 0.050), (106, 276, 0.066), (102, 246, 0.074)], [42, 36, 36], "head", TAN); A("head", ell(at(103, 238, 0.084), (43 * Q, 42 * Q, 42 * Q), sub=5), "head", TAN); A("muzzle", ell(at(100, 268, 0.135), (22 * Q, 23 * Q, 19 * Q), sub=5), "head", TAN); J("nose", hull([at(100 + x, y, 0.182 + z) for x, y in ((-10, 256), (10, 256), (0, 270), (-5, 266), (5, 266)) for z in (-0.02, 0.008)], merge=2), "head", INK)
    for s, x in ((-1, 54), (1, 148)): J(f"ear{s}", ell(at(x, 198, 0.050), (22 * Q, 11 * Q, 23 * Q), rot=(0, 0, 31), sub=4), "head", TAN, "fur"); J(f"earin{s}", ell(at(x, 200, 0.066), (14 * Q, 7 * Q, 15 * Q), rot=(0, 0, 31), sub=4), "head", MAIN, "fur")
    # legs
    for t, L, R, bn, f in (("L", [(176, 372, 0.050), (178, 424, 0.066), (168, 474, 0.070), (160, 514, 0.070)], [42, 28, 23, 21], "legL", (152, 530)), ("R", [(120, 366, -0.010), (122, 420, -0.030), (138, 462, -0.036), (150, 480, -0.036)], [38, 26, 21, 19], "legR", (168, 492)), ("hL", [(346, 356, 0.040), (366, 412, 0.054), (376, 452, 0.056), (356, 508, 0.056)], [56, 36, 22, 20], "hindL", (346, 530)), ("hR", [(312, 366, -0.050), (288, 420, -0.066), (280, 456, -0.066), (254, 480, -0.066)], [46, 32, 21, 19], "hindR", (238, 494))):
        LIM("limb" + t, L, R, bn, TAN); d = L[-1][2] + 0.010; A("paw" + t, ell(at(f[0], f[1] - 1, d), (27 * Q, 30 * Q, 17 * Q), sub=4), bn, TAN); [A(f"toe{t}{i}", ell(at(f[0] - 4 + i * 14, f[1] + 3, d + 0.044), (9 * Q, 13 * Q, 11 * Q), sub=3), bn, TAN) for i in (-1, 0, 1)]
    for i, (x, y, u, v, d, r) in enumerate(((86, 310, 66, 356, 0.090, 14), (132, 312, 160, 354, 0.084, 16), (356, 326, 372, 296, 0.030, 18), (366, 346, 382, 332, 0.040, 16), (350, 318, 350, 288, 0.0, 14), (336, 306, 346, 286, -0.03, 12))): tuft(f"tuft{i}", x, y, u, v, d, r, "body", TAN if i in (0, 1, 2, 3) else MAIN)
    # the ribbon: up off the brow, over and away behind
    G = [(103, 226, 0.112), (102, 170, 0.112), (122, 116, 0.080), (162, 122, 0.040), (192, 178, 0.014), (224, 246, 0.0), (278, 280, -0.010), (344, 262, -0.020), (406, 224, -0.026), (450, 204, -0.030), (498, 216, -0.032)]; R = [8, 32, 38, 38, 36, 36, 32, 26, 19, 12, 0.9]; P0 = [at(*p) for p in G]; Sp = np.array(C.spline(P0, per=12)); t_ = np.gradient(Sp, axis=0); t_ /= np.linalg.norm(t_, axis=1)[:, None]; F0 = unit(*(N * 0.92 - E * 0.2)); n_ = np.array([unit(*(np.cross(np.cross(t, F0 if j < 30 else F0 + UP * min(1.0, (j - 30) / 30)), t))) for j, t in enumerate(t_)]); s_ = np.cross(t_, n_); r_ = np.maximum(np.interp(np.linspace(0, len(R) - 1, len(Sp)), range(len(R)), R), 0.6) * Q; V, F, K = [], [], []; SG = 24
    for j in range(len(Sp)):
        for a in np.linspace(0, 2 * math.pi, SG + 1)[:-1]: V.append(Sp[j] + s_[j] * math.cos(a) * r_[j] + n_[j] * math.sin(a) * r_[j] * 0.62); K.append(srgb(GOLD) if abs(math.cos(a)) < 0.50 and math.sin(a) > 0 and j > 3 else srgb(RED))
    F = [[i * SG + j, i * SG + (j + 1) % SG, (i + 1) * SG + (j + 1) % SG, (i + 1) * SG + j] for i in range(len(Sp) - 1) for j in range(SG)] + [list(range(SG))[::-1], [(len(Sp) - 1) * SG + j for j in range(SG)]]; b.add("ribbon", outward((np.array(V), F)), None, "head", tint=np.array(K), fuse=False, surface="fur")
    LIM("tail", [(364, 336, -0.02), (396, 366, -0.026), (410, 420, -0.030), (440, 456, -0.032), (478, 452, -0.034)], [18, 11, 10, 9.5, 11], "tail"); J("tailt", T([(468, 456, -0.034), (500, 444, -0.034), (514, 412, -0.034), (500, 384, -0.034), (512, 352, -0.034)], [10, 18, 19, 12, 0.9], 20), "tail", TAN, "fur")
    b.paint(front(P2([(60, 300), (152, 290), (146, 350), (132, 420), (90, 420), (70, 360)], 2.0), 0.0), TAN, on=["chest"]); b.paint(lambda P: smoothstep(1.6, -1.6, X(P)[:, 1] - 386 - saw(P, 30, 26)) * (X(P)[:, 0] > 134), MAIN, on=["limbL"]); b.paint(lambda P: smoothstep(1.5, -1.5, X(P)[:, 0] - 316 - 12 * np.abs(((X(P)[:, 1] / 22) % 1) * 2 - 1)) * (X(P)[:, 1] < 400), MAIN, on=["limbhL"]); b.paint(lambda P: 0.5 * smoothstep(372, 398, X(P)[:, 1]), BROWNDK, on=["trunk"])
    [b.paint(front(P2(O), 0.03), MAIN, on=["head"]) for O in ([(60, 214), (80, 226), (84, 242), (74, 256), (58, 246)], [(124, 226), (146, 214), (148, 246), (132, 256), (122, 242)])]; [J(f"line{i}", T(L, [0.8, 1.8, 0.8], 10), "head", TANDK) for i, L in enumerate(([(100, 270, 0.178), (100, 278, 0.176), (100, 284, 0.168)], [(100, 283, 0.168), (110, 288, 0.158), (118, 286, 0.146)], [(100, 283, 0.168), (90, 288, 0.158), (82, 286, 0.146)]))]
    b.build(voxel=0.0072, smooth=4, band=0.003, wband=0.034)
    EYE = [(-0.95, -0.35), (0.0, 0.2), (0.95, 0.75), (0.95, 0.1), (0.5, -0.65), (-0.2, -0.85), (-0.7, -0.75)]
    def look(u, v):
        c = np.tile(srgb(WHITE), (len(u), 1)); q = np.hypot((u + 0.08) / 0.5, (v + 0.12) / 0.62); c[q < 1] = srgb(TEAL); c[q < 0.5] = srgb(INK); c[np.hypot(u + 0.22, v - 0.12) < 0.13] = srgb(WHITE); return c
    L_.eyes(b, k, B, [(at(124, 240, 0.09), N * 0.92 + E * 0.38), (at(80, 240, 0.09), N * 0.92 - E * 0.38)], (0.031, 0.027), EYE, look, "#80706E", rimwide=1.1, cut=(0.25, 0.3), shut=0.9, lw=0.22); k.export(out)


if __name__ == "__main__":
    pyroarfemale(*args())
