# Mega Golisopod sculpted again from nothing, from its two pictures: a warrior of grey plate under a great banded helm, with
# violet war paint and six limbs, two raised over it, two before it in sleeves of armour, all ending in black hooks.
#   blender --background --factory-startup --python sculpts/golisopodmega.py -- <the export's Golisopod-Mega.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, slab, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
MAIN, GREYLT, GREYDK, BROWN, BROWNDK, PURPLE, PURPLEDK, HOOK, HOOKLT, GREEN, BLACK, YEL, INK = "#7C828A", "#A4AAB2", "#565C64", "#6E4648", "#4A2E32", "#8A2CA0", "#5E1C70", "#2A3432", "#48544E", "#48806E", "#1E1C22", "#F4E63C", "#17131A"
B = L_.Short(280, 552, 0.0017, 0.84); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def golisopodmega(src, out):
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
    H_ = lambda n, P, bone="body", c=MAIN, m=3, s="shell": J(n, hull([np.array(at(*p)) for p in P], merge=m), bone, c, s); kx = float(np.linalg.norm(np.array(at(1, 0, 0)) - np.array(at(0, 0, 0)))); sheet = lambda n, P, th, c, bone="body", z=0.0, s="shell": J(n, slab([(x * kx, (-y) * Q) for x, y in P], np.array(at(0, 0, z)), B.E, UP, th), bone, c, s)
    def edged(n, P, z, bone="body", c=None, r=None, th=0.012, inset=5):          # a plate with a rim of gold
        c = c or MAIN; r = r or GOLD; m_ = np.mean(np.array(P, float), 0); sheet(n + "r", P, th, r, bone, z); sheet(n, [tuple(m_ + (np.array(p) - m_) * max(0.2, 1 - inset / max(1, np.linalg.norm(np.array(p) - m_)))) for p in P], th * 1.7, c, bone, z)
    ring = lambda x0, y, z0, rx, rz, a0=0.0, a1=2 * math.pi, n=12: [(x0 + rx * math.cos(t), y, z0 + rz * math.sin(t)) for t in np.linspace(a0, a1, n)]
    A("trunk", ell(at(270, 330, -0.020), (68 * Q, 76 * Q, 66 * Q), sub=5), "body", BROWN); LIM("waist", [(272, 360, -0.020), (286, 408, -0.030)], [60, 44], "body", GREYDK); H_("girdle", ring(262, 340, -0.010, 82, 0.110) + ring(262, 372, -0.010, 74, 0.112) + ring(266, 396, -0.010, 48, 0.090), "body", MAIN, 4)
    for i, (x, y, w, z) in enumerate(((322, 396, 38, 0.076), (320, 422, 36, 0.082), (320, 444, 33, 0.080))): H_(f"tasset{i}", [(x - w, y - 18, z), (x + w, y - 22, z - 0.020), (x - w - 3, y + 12, z + 0.010), (x + w + 4, y + 8, z - 0.010), (x, y + 14, z + 0.026), (x, y - 18, z + 0.016), (x - w, y, z - 0.060), (x + w, y, z - 0.070)], "body", (MAIN, GREYLT, MAIN)[i])
    # the helm: four bands one over another
    A("skull", ell(at(276, 210, 0.020), (76 * Q, 74 * Q, 66 * Q), sub=5), "head", GREYDK)
    for i, (x, y, r, z) in enumerate(((306, 142, 66, -0.044), (298, 164, 78, -0.030), (288, 192, 85, -0.012), (276, 226, 80, 0.010))): c = np.array(at(x, y, z)); ax_ = unit(*(UP * 0.88 + N * -0.34 + E * 0.16)); J(f"band{i}", lathe(c, ax_, [(0, -16 * Q), (r * 0.96 * Q, -24 * Q), (r * 1.03 * Q, -19 * Q), (r * 1.02 * Q, -8 * Q), (r * 0.97 * Q, 12 * Q), (r * 0.84 * Q, 34 * Q), (r * 0.60 * Q, 50 * Q), (r * 0.28 * Q, 60 * Q), (0, 63 * Q)], seg=52), "head", (GREYLT, MAIN, GREYLT, MAIN)[i], "shell")
    for i, (x, y, z, r) in enumerate(((292, 152, 0.106, 17), (276, 186, 0.142, 19), (262, 226, 0.160, 17))): H_(f"gem{i}", [(x - r, y + r * 0.8, z - 0.004), (x + r, y + r * 0.8, z - 0.004), (x, y - r, z - 0.018), (x, y + r * 0.2, z + 0.012), (x, y, z - 0.050)], "head", GREEN, 1)
    for s in (1, -1): c = 264 + 84 * s; [H_(f"cheek{s}{i}", [(c - 14 * s, y - 30, 0.060), (c - 20 * s, y + 24, 0.090), (c + 26 * s, y - 36 - 8 * i, 0.0), (c + 10 * s, y + 6, 0.030), (c - 4 * s, y, 0.110), (c - 10 * s, y, 0.0)], "head", (MAIN, GREYLT)[i]) for i, y in enumerate((232, 206))]; [J(f"tooth{s}{i}", T([(c - 26 * s - 13 * i * s, 262 + 9 * i, 0.066), (c - 26 * s - 13 * i * s + 6 * s, 284 + 8 * i, 0.070)], [8, 0.9], 10), "head", HOOK, "shell") for i in range(2)]
    # the face: a wedge of violet, its brows run up the helm like lightning
    H_("face", [(222, 292, 0.120), (302, 292, 0.120), (262, 322, 0.150), (262, 286, 0.196), (240, 302, 0.150), (286, 302, 0.150), (262, 282, 0.100)], "head", GREYDK); A("faceb", ell(at(262, 268, 0.104), (66 * Q, 34 * Q, 48 * Q), sub=5), "head", BLACK)
    for s in (1, -1): J(f"brow{s}", T([(262, 298, 0.206), (262 + 36 * s, 290, 0.188), (262 + 74 * s, 268, 0.140)], [10, 7, 0.9], 12), "head", PURPLE); J(f"bolt{s}", T([(262 + 8 * s, 282, 0.206), (262 + 26 * s, 240, 0.186), (262 + 52 * s, 206, 0.158), (262 + 44 * s, 184, 0.150), (262 + 80 * s, 130, 0.090)], [7, 9, 8, 8, 0.9], 12), "head", PURPLE); J(f"fang{s}", T([(262 + 8 * s, 292, 0.200), (262 + 26 * s, 312, 0.196)], [7, 0.9], 10), "head", PURPLE)
    J("tongue", T([(262, 284, 0.206), (264, 316, 0.204), (268, 350, 0.196), (276, 388, 0.180)], [12, 11, 7, 0.9], 16), "head", PURPLE)
    for i, (P, z) in enumerate((([(196, 160), (186, 184), (190, 250), (172, 220), (176, 190), (182, 168), (200, 108), (212, 130), (248, 116), (230, 150)], -0.050), ([(190, 300), (172, 330), (142, 338), (168, 344), (176, 370), (176, 404), (194, 380), (214, 330)], -0.060))): sheet(f"crestb{i}", P, 0.016, PURPLE, "body", z)
    # raised limbs
    LIM("upL", [(258, 150, -0.050), (262, 106, -0.050), (252, 78, -0.044)], [13, 12, 14], "body", GREYDK); LIM("upR", [(360, 190, -0.040), (388, 150, -0.030), (412, 124, -0.020)], [13, 12, 14], "body", GREYDK)
    for n, x, y, z, rx, ry, hooks in (("fistA", 226, 58, -0.030, 52, 40, (((176, 50), (150, 44), (128, 60)), ((196, 34), (176, 24), (162, 36)))), ("fistB", 432, 116, 0.0, 44, 38, (((402, 130), (396, 154), (410, 168)), ((440, 142), (438, 168), (446, 194))))):
        A(n, ell(at(x, y, z), (rx * Q, ry * Q, 44 * Q), sub=5), "body", GREYLT); A(n + "p", ell(at(x - (10 if n == "fistA" else -2), y + 12, z + 0.030), (rx * 0.86 * Q, ry * 0.76 * Q, 38 * Q), sub=5), "body", BROWN); [J(f"{n}h{i}", T([(p[0], p[1], z + 0.050) for p in L], [15, 12, 0.9], 18), "body", HOOK, "shell") for i, L in enumerate(hooks)]
    # the sleeves of armour
    LIM("armL", [(204, 214, 0.010), (166, 208, 0.040), (120, 222, 0.060)], [18, 22, 32], "armL", BROWN); A("handL", ell(at(82, 244, 0.080), (44 * Q, 38 * Q, 38 * Q), sub=5), "armL", BROWN)
    for i in range(4): x = 164 - 30 * i; y = 160 + 14 * i; H_(f"sleeveL{i}", [(x + 14, y - 30, 0.0), (x + 22, y + 34, 0.010), (x - 34, y - 8, -0.004), (x - 26, y + 40, 0.010), (x - 4, y - 18, 0.082), (x + 2, y + 28, 0.114), (x - 24, y + 18, 0.112), (x + 10, y, 0.080)], "armL", (MAIN, GREYLT)[i % 2])
    [J(f"hookL{i}", T([(p[0], p[1], 0.120) for p in L], [16, 13, 0.9], 18), "armL", HOOK, "shell") for i, L in enumerate((((66, 240), (36, 246), (20, 292)), ((82, 270), (52, 280), (30, 326))))]
    LIM("armR", [(338, 268, 0.050), (378, 294, 0.090), (424, 318, 0.110)], [20, 26, 34], "armR", BROWN); A("handR", ell(at(408, 334, 0.140), (40 * Q, 38 * Q, 36 * Q), sub=5), "armR", BROWN)
    for i in range(4): x = 414 + 32 * i; y = 268 + 14 * i; H_(f"sleeveR{i}", [(x - 26, y - 40 + 3 * i, 0.040), (x + 24, y - 34 + 3 * i, 0.030), (x - 26, y + 42 + 3 * i, 0.050), (x + 20, y + 52, 0.040), (x - 12, y - 32, 0.150), (x + 14, y - 26, 0.146), (x - 12, y + 34, 0.186), (x + 14, y + 38, 0.180), (x, y, 0.194)], "armR", (GREYLT, MAIN)[i % 2]); H_(f"gemR{i}", [(x - 6, y - 14, 0.186), (x + 12, y - 8, 0.182), (x - 2, y + 6, 0.194), (x + 2, y - 6, 0.204), (x + 2, y - 4, 0.150)], "armR", GREEN, 1)
    for i, (u_, v) in enumerate(((436, 200), (512, 194), (534, 250), (552, 302), (500, 226))): J(f"spur{i}", T([(462 + 6 * i, 262, 0.060), ((470 + u_) / 2, (262 + v) / 2, 0.064), (u_, v, 0.060)], [22, 15, 0.9], 6), "armR", PURPLE, "shell")
    [J(f"hookR{i}", T([(p[0], p[1], 0.180) for p in L], [19, 16, 0.9], 18), "armR", HOOK, "shell") for i, L in enumerate((((396, 318), (364, 340), (336, 386)), ((422, 350), (394, 370), (362, 414))))]
    # legs
    for n, bn, L, R, box in (("legA", "legL", [(246, 384, 0.030), (208, 394, 0.090), (188, 428, 0.100)], [40, 37, 29], (174, 456, 536, 0.100, 23, 20)), ("legB", "legL", [(200, 346, -0.080), (156, 362, -0.090), (142, 384, -0.090)], [28, 26, 18], (136, 392, 440, -0.090, 18, 16)), ("legC", "legR", [(330, 362, -0.060), (396, 362, -0.060), (436, 380, -0.050)], [34, 30, 21], (452, 392, 460, -0.044, 21, 18))):
        LIM(n, L, R, bn, MAIN); x, y0, y1, z, w, wz = box; J(n + "shin", T([(x + 8, y0 - 4, z), (x + 4, y0 + (y1 - y0) * 0.34, z), (x + 1, y0 + (y1 - y0) * 0.68, z + 0.004), (x - 2, y1 - 4, z + 0.010)], [w * 0.92, w * 0.80, w * 0.86, w * 1.12], 24), bn, GREYLT, "shell"); J(n + "cuff", T([(x + 9, y0 - 10, z), (x + 7, y0 + 8, z)], [w * 1.10, w * 1.02], 24), bn, MAIN, "shell"); LIM(n + "j", [(x + 4, y0 - 8, z), (x + 2, y0 + 6, z)], [15, 14], bn, BROWN); [J(f"{n}toe{i}", T([(x + o, y1 - 14, z + w * Q * 0.5), (x + o * 1.5 - 4, y1 - 4, z + w * Q * 1.35), (x + o * 1.7 - 6, y1 + 8, z + w * Q * 1.95)], [w * 0.52, w * 0.44, 1.0], 14), bn, HOOK, "shell") for i, o in enumerate((-9, 9))]
    b.build(voxel=0.0068, smooth=4, band=0.003, wband=0.034)
    EYE = [(-1.0, -0.35), (-0.4, 0.1), (0.4, 0.5), (1.0, 0.75), (0.85, 0.0), (0.3, -0.6), (-0.5, -0.65)]
    def look(u_, v):
        c = np.tile(srgb(BLACK), (len(u_), 1)); q = np.minimum(np.abs(u_ - 0.05) / 0.18 + np.abs(v - 0.0) / 0.78, np.abs(u_ - 0.05) / 0.66 + np.abs(v - 0.0) / 0.22); c[q < 1] = srgb(YEL); return c
    L_.eyes(b, k, B, [(at(262 + 36 * s, 266, 0.110), N * 0.93 + E * 0.34 * s) for s in (-1, 1)], (0.034, 0.0245), EYE, look, GREYDK, rimwide=1.18, cut=(0.12, 0.35), shut=1.0, lw=0.26); k.export(out)


if __name__ == "__main__":
    golisopodmega(*args())
