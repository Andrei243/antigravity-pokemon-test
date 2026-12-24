# Mega Meganium sculpted again from nothing, from its two pictures: a gentle green giant in a gown of four flowers, white,
# pale, pink and red, laid tier over tier up its neck, its face in the heart of the topmost and two golden feelers curled
# above.
#   blender --background --factory-startup --python sculpts/meganiummega.py -- <the export's Meganium-Mega.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
MAIN, GREENLT, GREENDK, CUFF, RED, PINK, PALE, WHITE, YEL, YELDK, MOUTH, GREY, INK = "#A9D86C", "#CBEE9A", "#7CAC44", "#2E9A44", "#EA4A48", "#F07CAE", "#FAC4DA", "#FBF9F8", "#F6C62E", "#C49418", "#B0606A", "#C8C4CC", "#17131A"
B = L_.Short(275, 548, 0.0018, 0.86); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def meganiummega(src, out):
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
    LIM("body", [(180, 396, 0.0), (240, 402, 0.0), (320, 398, 0.0), (376, 408, 0.0)], [72, 82, 84, 68], "body"); LIM("neck", [(200, 380, 0.0), (176, 300, 0.020), (150, 210, 0.050), (132, 176, 0.070)], [66, 56, 46, 44], "head"); LIM("tail", [(390, 400, -0.010), (440, 432, -0.020), (482, 438, -0.024), (508, 428, -0.026)], [52, 26, 13, 1.5], "tail")
    A("head", ell(at(130, 166, 0.112), (51 * Q, 50 * Q, 48 * Q), sub=5), "head"); LIM("snout", [(114, 184, 0.140), (96, 194, 0.158)], [34, 21], "head"); b.add("maw", ell(at(118, 206, 0.200), (26 * Q, 20 * Q, 13 * Q), rot=(0, 14, 20), sub=4), MOUTH, "head", carve=True)
    # the flowers, tier on tier
    TI = ((WHITE, (192, 328, 0.0), 124, (0.16, 0.10, 0.98), 8, RED), (PALE, (188, 300, 0.010), 108, (0.26, 0.20, 0.94), 8, WHITE), (PINK, (174, 246, 0.030), 100, (0.42, 0.36, 0.83), 7, WHITE), (RED, (146, 182, 0.052), 88, (0.62, 0.66, 0.44), 7, WHITE))
    for i, (col, c, r, ax, n, ink) in enumerate(TI):
        c = np.array(at(*c)); O = unit(*(-E * ax[0] + N * ax[1] + UP * ax[2])); u = unit(*np.cross(O, N * 0.3 + E)); w = np.cross(O, u)
        for j in range(n):
            t = 2 * math.pi * (j + 0.5 * (i % 2)) / n; d = u * math.cos(t) + w * math.sin(t); s = np.cross(O, d); droop = -O * (0.20 if i < 3 else 0.02); W0 = r * math.pi / n * 1.16; V, F = ell((0, 0, 0), (1, 1, 1), sub=4); V = np.array(V); x, y, z = V.T; taper = 1 - 0.18 * np.clip(-x, 0, 1); X_ = np.where(x > 0.55, x + 0.55 * np.clip((x - 0.55) / 0.45, 0, 1) ** 2 * (np.abs(y) < 0.9), x); V = c + (d + droop)[None] * (r * (0.62 + 0.46 * X_))[:, None] * Q + s[None] * (y * W0 * taper * (1 - 0.10 * np.clip(x, 0, 1)))[:, None] * Q + O[None] * (z * 33)[:, None] * Q; J(f"petal{i}{j}", (V, F), "head" if i > 1 else "body", col, "leaf")
            p = c + (d + droop) * r * 0.86 * Q + O * 31 * Q; J(f"nick{i}{j}", hull([p - d * 16 * Q + O * 0.5 * Q, p + d * 22 * Q - O * 5 * Q] + [p + s * 5 * e * Q + O * 3 * Q for e in (1, -1)] + [p - O * 6 * Q], merge=1), "head" if i > 1 else "body", ink, "leaf")
    # feelers
    for i, L in enumerate(([(96, 176, 0.170), (72, 130, 0.150), (62, 80, 0.130), (82, 56, 0.124), (90, 80, 0.128), (70, 86, 0.128), (66, 52, 0.120), (82, 24, 0.112)], [(104, 172, 0.172), (106, 122, 0.150), (134, 78, 0.130), (158, 62, 0.120), (156, 92, 0.124), (132, 92, 0.128), (136, 62, 0.122), (172, 42, 0.110)])): J(f"feeler{i}", T(L, [4.5] * 8, 12), "head", YEL, "shell"); x, y, d = L[-1]; J(f"anther{i}", T([(x, y, d), (x + (6 if i == 0 else 16), y - 12, d), (x + (12 if i == 0 else 32), y - 22, d)], [5, 13 if i else 13, 1], 18), "head", YEL, "shell")
    # legs with leafy cuffs
    for t, L, R, bn, f, r in (("N", [(268, 446, 0.062), (276, 490, 0.070), (278, 516, 0.070)], [50, 41, 38], "legR", (276, 530), 1), ("hN", [(382, 446, 0.050), (398, 486, 0.058), (404, 510, 0.058)], [54, 38, 35], "hindR", (404, 526), 1), ("F", [(196, 424, -0.030), (150, 446, -0.010), (112, 472, 0.004)], [48, 40, 34], "legL", (92, 484), 0), ("hF", [(330, 446, -0.070), (336, 480, -0.076), (336, 500, -0.076)], [46, 36, 33], "hindL", (334, 512), 1)):
        LIM("limb" + t, L, R, bn); x, y, d = L[-1]; A("foot" + t, ell(at(*f, d + 0.006), (R[-1] * 1.02 * Q, R[-1] * 1.06 * Q, 17 * Q), sub=4), bn); ax_ = unit(*(np.array(at(*L[-1])) - np.array(at(*L[-2])))); u = unit(*np.cross(ax_, N + E * 0.01)); w = np.cross(ax_, u); c = np.array(at(*L[-1])) - ax_ * 14 * Q
        for i in range(11): a = 2 * math.pi * i / 11; e = u * math.cos(a) + w * math.sin(a); J(f"leafc{t}{i}", tube([c + e * R[-1] * 0.92 * Q - ax_ * 6 * Q, c + e * R[-1] * 1.12 * Q + ax_ * 9 * Q, c + e * R[-1] * 1.36 * Q + ax_ * 24 * Q], [12 * Q, 12 * Q, 1 * Q], seg=12, per=6), bn, CUFF, "leaf")
        for i in (-1, 0, 1): g0 = np.array(at(*f, d + 0.006)); o = unit(*(N * 0.78 - E * 0.5)); q_ = unit(*np.cross(UP, o)); p = g0 + (q_ * i * 17 + o * (30 - 5 * abs(i))) * Q; J(f"claw{t}{i}", tube([p, p + o * 11 * Q - UP * 3 * Q, p + o * 22 * Q - UP * 10 * Q], [10 * Q, 8 * Q, 1 * Q], seg=14, per=5), bn, GREY, "shell")
    b.paint(lambda P: 0.45 * smoothstep(420, 470, X(P)[:, 1]) * (X(P)[:, 1] < 474), GREENDK, on=["body"])
    b.build(voxel=0.0078, smooth=4, band=0.003, wband=0.036)
    EYE = [(math.cos(t), math.sin(t)) for t in np.linspace(0, 2 * math.pi, 25)[:-1]]
    def look(u, v):
        c = np.tile(srgb("#FAFAF6"), (len(u), 1)); q = np.hypot((u + 0.1) / 0.66, v / 0.84); c[q < 1] = srgb(YEL); c[np.hypot((u + 0.1) / 0.36, v / 0.56) < 1] = srgb(INK); c[np.hypot(u + 0.02, v - 0.32) < 0.18] = srgb(WHITE); return c
    L_.eyes(b, k, B, [(at(142, 160, 0.112), N * 0.90 + E * 0.36), (at(112, 160, 0.112), N * 0.66 - E * 0.75)], (0.026, 0.037), EYE, look, MAIN, rimwide=1.14, cut=(0.1, 0.5), shut=1.0, lw=0.24); k.export(out)


if __name__ == "__main__":
    meganiummega(*args())
