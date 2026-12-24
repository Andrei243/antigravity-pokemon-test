# Mega Golurk sculpted again from nothing, from its two pictures: a giant of blue clay with its seal broken, gold light in
# bands across its breast and round wrist and ankle, two lamps of it behind the shoulders and plumes of violet smoke.
#   blender --background --factory-startup --python sculpts/golurkmega.py -- <the export's Golurk-Mega.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
MAIN, CLAYLT, CLAYDK, NAVY, GOLD, GOLDLT, BROWN, SMOKE, SMOKELT, BLACK, INK = "#5E9CA8", "#8AC0CA", "#3E7480", "#22668E", "#F8DE8C", "#FDF2C6", "#A8683C", "#A24EBE", "#C480DC", "#2A2E34", "#17131A"
B = L_.Short(285, 550, 0.0017, 0.88); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def golurkmega(src, out):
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
    H_ = lambda n, P, c=MAIN, bone="body", m_=4: J(n, hull([np.array(at(*p)) for p in P], merge=m_), bone, c, "shell"); O2 = N; u = E; ring = lambda y, rx, rz, n=12, x0=285: [(x0 + rx * math.cos(t), y, rz * math.sin(t)) for t in np.linspace(0, 2 * math.pi, n + 1)[:-1]]
    A("core", tube([at(285, 230, 0.0), at(285, 280, 0.0), at(285, 330, 0.0)], [84 * Q, 80 * Q, 62 * Q], seg=30, per=6)); H_("chest", ring(196, 78, 0.110) + ring(216, 104, 0.140) + ring(256, 100, 0.140) + ring(316, 68, 0.105)); H_("waist", ring(306, 66, 0.108) + ring(330, 66, 0.108), MAIN); H_("skirt", ring(328, 64, 0.108) + ring(382, 82, 0.130), CLAYLT); H_("under", ring(382, 74, 0.118) + ring(390, 70, 0.112), BLACK)
    for i in range(12): t = 2 * math.pi * i / 12 + 0.26; J(f"pleat{i}", tube([at(285 + 65 * math.cos(t), 332, 0.110 * math.sin(t)), at(285 + 82 * math.cos(t), 380, 0.132 * math.sin(t))], [1.8 * Q] * 2, seg=6, per=3), "body", CLAYDK)
    # the small helm sunk between the shoulders
    H_("helm", [(x, y, z) for y, r in ((168, 31), (158, 27), (150, 17)) for x, z in ((285 + r * math.cos(t), r * Q * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 7)[:-1])], NAVY, "head", 3); A("face", ell(at(285, 184, 0.012), (31 * Q, 31 * Q, 26 * Q), sub=4), "head", NAVY); H_("crest", [(270, 160, 0.006), (270, 160, -0.006), (292, 156, 0.006), (292, 156, -0.006), (274, 134, 0.0)], NAVY, "head", 2); H_("crack", [(300, 160, 0.036), (312, 164, 0.030), (302, 172, 0.044), (322, 134, 0.010), (308, 156, 0.046)], GOLD, "head", 2)
    # bands of light crossed over the breast, front and back
    for s in (1, -1):
        for i, (a, z) in enumerate((((226, 220), (352, 336)), ((346, 220), (214, 342)))): L = [(a[0] + (z[0] - a[0]) * f, a[1] + (z[1] - a[1]) * f, s * (0.128 + 0.034 * math.sin(math.pi * f) - 0.020 * f)) for f in (0, 0.25, 0.5, 0.75, 1)]; J(f"band{s}{i}", T(L, [17, 17, 18, 16, 14], 14), "body", GOLD)
        J(f"yoke{s}", T([(212, 214, 0.090 * s), (250, 216, 0.138 * s), (300, 216, 0.142 * s), (358, 214, 0.086 * s)], [12, 12, 12, 12], 14), "body", GOLD)
    for e in (1, -1): J(f"side{e}", T([(285 + 74 * e, 200, 0.0), (285 + 104 * e, 250, 0.0), (285 + 82 * e, 330, 0.0)], [13, 13, 12], 14), "body", GOLD)
    H_("latch", [(300, 266, 0.166), (322, 266, 0.160), (324, 306, 0.148), (311, 318, 0.146), (299, 306, 0.150), (311, 290, 0.176)], BROWN, m_=3)
    # lamps and smoke behind
    J("lampL", ell(at(92, 182, -0.080), (56 * Q, 52 * Q, 56 * Q), sub=5), "body", GOLD); J("lampR", ell(at(420, 194, -0.080), (52 * Q, 50 * Q, 52 * Q), sub=5), "body", GOLD)
    for i, (L, R) in enumerate((([(190, 200, -0.070), (164, 140, -0.080), (120, 110, -0.084), (76, 86, -0.084), (58, 48, -0.084), (82, 24, -0.084), (112, 38, -0.084), (104, 58, -0.084)], [30, 36, 30, 25, 20, 16, 12, 0.9]), ([(368, 200, -0.070), (360, 150, -0.080), (384, 114, -0.084), (424, 112, -0.084), (448, 86, -0.084), (432, 62, -0.084), (410, 72, -0.084)], [28, 34, 28, 22, 17, 12, 0.9]), ([(240, 200, -0.030), (238, 180, -0.034), (246, 158, -0.034)], [12, 10, 0.9]), ([(330, 200, -0.030), (322, 184, -0.034), (326, 166, -0.034)], [12, 10, 0.9]), ([(110, 100, -0.080), (90, 62, -0.080), (52, 38, -0.080)], [20, 14, 0.9]), ([(420, 100, -0.080), (446, 74, -0.080), (456, 48, -0.080)], [16, 11, 0.9]))): J(f"smoke{i}", T(L, R, 20), "body", SMOKE)
    # shoulders of six sides with a coiled mark, forearms, hands
    def spiral(n, c, o, r, bone):
        o = unit(*o); a_ = unit(*np.cross(UP, o)); w = np.cross(o, a_); P = [(-1, -1), (-1, 1), (1, 1), (1, -0.5), (-0.4, -0.5), (-0.4, 0.4), (0.4, 0.4)]; [J(f"{n}{i}", hull([np.array(c) + (a_ * (p[0] + e * 0.17) + w * (p[1] + g_ * 0.17)) * r * Q + o * h * Q for p in (P[i], P[i + 1]) for e in (1, -1) for g_ in (1, -1) for h in (0, 5)], merge=1), bone, BLACK) for i in range(6)]
    for s, bn, c, o in ((-1, "armL", (190, 206, 0.040), N * 0.92 - E * 0.2), (1, "armR", (388, 226, 0.0), N * 0.86 + E * 0.4)):
        c = np.array(at(*c)); o = unit(*o); a_ = unit(*np.cross(UP, o)); w = np.cross(o, a_); J("sh" + bn, hull([c + (a_ * math.cos(t) * 48 + w * math.sin(t) * 50) * k_ * Q + o * h * Q for t in np.linspace(0, 2 * math.pi, 7)[:-1] for k_, h in ((0.78, 42), (1.0, 20), (1.0, -26), (0.8, -44))], merge=4), bn, MAIN, "shell"); spiral("mark" + bn, c + o * 40 * Q, o, 18, bn); J("horn" + bn, T([(190 + 0, 0, 0)] * 0 or ([(168, 172, 0.030), (146, 152, 0.030), (126, 136, 0.030)] if s < 0 else [(404, 196, 0.0), (424, 186, 0.0), (436, 172, 0.0)]), [24, 16, 1.0], 6), bn, NAVY if s < 0 else MAIN, "shell"); J("plate" + bn, hull([c + (a_ * x + w * y) * Q + o * h * Q for x, y in ((-52, -10), (-30, 48), (10, 52), (-20, -10)) for h in (22, -26)], merge=3), bn, NAVY, "shell") if s < 0 else None
    LIM("armL", [(196, 240, 0.050), (190, 290, 0.100), (168, 316, 0.130)], [34, 30, 34], "armL"); LIM("armR", [(394, 260, 0.0), (404, 310, 0.010), (424, 344, 0.020)], [36, 32, 40], "armR")
    def cuff(n, c, d, r, w_, bone, sp):
        c = np.array(at(*c)); d = unit(*d); J(n, lathe(c, d, [(0, -w_ * Q), (r * Q, -w_ * Q), (r * 1.06 * Q, -w_ * 0.6 * Q), (r * 1.06 * Q, w_ * 0.6 * Q), (r * Q, w_ * Q), (0, w_ * Q)], seg=36), bone, GOLD); [J(f"{n}r{e}", lathe(c + d * e * w_ * 0.84 * Q, d, [(0, -7 * Q), (r * 1.06 * Q, -7 * Q), (r * 1.13 * Q, 0), (r * 1.06 * Q, 7 * Q), (0, 7 * Q)], seg=36), bone, BROWN) for e in (1, -1)]; x = unit(*np.cross(d, N)); y = np.cross(d, x)
        for i, (t, l) in enumerate(sp): e = x * math.cos(t) + y * math.sin(t); J(f"{n}s{i}", tube([c + e * r * 0.9 * Q, c + e * (r + l * 0.4) * Q, c + e * (r + l) * Q + d * 5 * Q], [13 * Q, 10 * Q, 0.9 * Q], seg=12, per=4), bone, GOLD)
    cuff("cuffL", (150, 326, 0.144), N * 0.60 - UP * -0.70 - E * 0.3, 60, 24, "armL", ((0.2, 36), (1.0, 30), (2.6, 34), (3.6, 40), (4.6, 34))); cuff("cuffR", (432, 354, 0.024), E * 0.62 - UP * 0.76 + N * 0.1, 56, 34, "armR", ((0.3, 34), (1.2, 26), (3.4, 26)))
    A("palmL", ell(at(148, 280, 0.176), (50 * Q, 42 * Q, 42 * Q), sub=5), "armL"); [A(f"fingL{i}", T([(x, 268 - 3 * abs(i - 2), 0.190), (x - 4, 240 + 3 * i, 0.222), (x + 4, 262, 0.246), (x + 6, 286, 0.236)], [13, 14, 13.5, 12], 14), "armL") for i, x in enumerate((116, 140, 164, 186))]; A("thumbL", T([(112, 284, 0.190), (100, 246, 0.200), (106, 222, 0.200)], [15, 13, 10], 14), "armL")
    A("palmR", ell(at(480, 384, 0.036), (42 * Q, 38 * Q, 40 * Q), sub=5), "armR"); spiral("markh", np.array(at(498, 358, 0.080)), N * 0.7 + E * 0.5 + UP * 0.4, 15, "armR"); [A(f"fingR{i}", T([(478 + 14 * i, 398, 0.044 - 0.018 * i), (482 + 16 * i, 428, 0.050 - 0.020 * i), (478 + 14 * i, 454, 0.052 - 0.020 * i)], [14, 13, 11], 14), "armR") for i in range(3)]; A("thumbR", T([(456, 396, 0.060), (440, 420, 0.076), (444, 440, 0.080)], [13, 12, 9], 14), "armR")
    # legs
    for s, bn, x, d in ((-1, "legL", 222, 0.040), (1, "legR", 346, 0.0)): LIM("thigh" + bn, [(x + 14 * -s * 0.6, 380, d), (x, 420, d), (x - 6 * -s, 450, d)], [34, 30, 34], bn); cuff("cuff" + bn, (x + 8 * s, 474, d), UP + E * 0.04 * s, 56, 34, bn, ((0.1, 30), (0.7, 22), (3.2, 30), (2.5, 22))); H_("foot" + bn, [(x + 8 * s + a, y, d + z) for a, y, z in ((-46, 510, -0.076), (46, 510, -0.076), (-46, 510, 0.076), (46, 510, 0.076), (-54, 548, -0.086), (54, 548, -0.086), (-58, 548, 0.150), (58, 548, 0.150), (-54, 526, 0.140), (54, 526, 0.140))], MAIN, bn, 3)
    b.build(voxel=0.0080, smooth=4, band=0.003, wband=0.038)
    EYE = [(-1.0, -0.5), (-1.0, 0.5), (1.0, 0.5), (1.0, -0.5)]
    def look(u_, v): return np.tile(srgb(GOLDLT), (len(u_), 1))
    L_.eyes(b, k, B, [(at(294, 184, 0.012), N * 0.96 + E * 0.24), (at(276, 184, 0.012), N * 0.88 - E * 0.46)], (0.0165, 0.012), EYE, look, CLAYLT, rimwide=1.2, cut=(0.12, 0.35), shut=1.0, lw=0.30); k.export(out)


if __name__ == "__main__":
    golurkmega(*args())
