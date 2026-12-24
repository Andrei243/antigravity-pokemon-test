# Mega Rayquaza sculpted again from nothing, from its two pictures: a sky serpent coiled on the air, its jaw grown into
# four long blades edged in gold, two whiskers of light that trail from the horns and a ribbon of rings along its body.
#   blender --background --factory-startup --python sculpts/rayquazamega.py -- <the export's Rayquaza-Mega.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, slab, ring_band, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
MAIN, GREENLT, GREENDK, BLACK, GOLD, ORANGE, RED, MOUTH, WHITE, INK = "#1F9A4C", "#46C46E", "#126A36", "#2A2D30", "#F0DC4C", "#FAB06C", "#F26A50", "#D85A6A", "#FAFAF6", "#17131A"
B = L_.Short(275, 530, 0.0017, 0.84); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def rayquazamega(src, out):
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
    P1 = [(76, 262, 0.030), (96, 214, 0.030), (140, 182, 0.020), (196, 174, 0.0), (240, 194, -0.010), (262, 236, 0.0)]; P2_ = [(258, 228, 0.0), (260, 280, 0.010), (236, 326, 0.020), (212, 372, 0.030)]; P3 = [(214, 362, 0.030), (196, 404, 0.034), (192, 446, 0.034), (200, 474, 0.030)]; P4 = [(196, 462, 0.030), (222, 498, 0.020), (262, 506, 0.0), (292, 494, -0.020)]; P5 = [(284, 498, -0.016), (330, 470, -0.040), (360, 424, -0.060), (376, 372, -0.074), (368, 330, -0.080)]; P6 = [(370, 336, -0.080), (344, 304, -0.090), (312, 296, -0.096), (290, 316, -0.100), (284, 344, -0.100), (292, 372, -0.100)]
    LIM("neck", P1, [35, 37, 36, 35, 34, 32], "head"); LIM("blackA", P2_, [31, 32, 32, 31], "body", BLACK); LIM("mid", P3, [34, 36, 36, 33], "body"); LIM("blackB", P4, [32, 32, 31, 29], "body", BLACK); LIM("rear", P5, [31, 29, 27, 24, 21], "body"); LIM("tailc", P6, [21, 19, 16, 13, 9, 1.5], "tail")
    for i, (x, y, z, dx, dy, r) in enumerate(((204, 172, 0.0, 1, 0.2, 38), (262, 232, 0.0, 0.1, 1, 35), (214, 366, 0.030, -0.4, 1, 37), (198, 468, 0.030, 0.3, 1, 36), (288, 496, -0.018, 1, -0.3, 32), (376, 372, -0.074, 0, 1, 26))): J(f"seam{i}", ring_band(at(x, y, z), unit(*(E * dx - UP * dy)), r * Q, 0.010, thick=0.005), "body" if i else "head", BLACK, "scales")
    [J(f"spot{i}", ell(at(x, y, z), (10 * Q, 10 * Q, 11 * Q), sub=3), "body", ORANGE) for i, (x, y, z) in enumerate(((270, 298, 0.062), (246, 340, 0.074), (230, 500, 0.074), (262, 508, 0.052), (372, 390, -0.030), (362, 420, -0.014)))]
    # the head: a wedge between four blades
    A("skull", ell(at(66, 262, 0.036), (42 * Q, 40 * Q, 40 * Q), sub=5), "head"); LIM("snout", [(62, 272, 0.046), (46, 300, 0.060), (38, 316, 0.064)], [35, 20, 8], "head"); LIM("jaw", [(92, 286, 0.036), (82, 316, 0.050), (66, 334, 0.056)], [20, 15, 7], "head"); b.add("maw", ell(at(66, 310, 0.074), (22 * Q, 26 * Q, 15 * Q), rot=(0, 28, 0), sub=4), MOUTH, "head", carve=True); [J(f"fang{i}", T([(x, y, z), (x - 1, y + v, z)], [4, 0.8], 10), "head", WHITE, "shell") for i, (x, y, z, v) in enumerate(((56, 304, 0.082, 13), (70, 296, 0.086, 10), (74, 326, 0.080, -11)))]
    edged("hornL", [(52, 268), (30, 236), (26, 180), (22, 96), (40, 150), (42, 180), (62, 232)], 0.078, "head"); edged("hornR", [(66, 252), (92, 200), (124, 156), (182, 106), (158, 160), (120, 208), (92, 256)], -0.004, "head"); edged("chinL", [(48, 296), (30, 318), (28, 356), (40, 402), (54, 352), (62, 328)], 0.072, "head"); edged("chinR", [(98, 252), (166, 256), (150, 300), (104, 346), (62, 400), (72, 348), (96, 320), (106, 296)], 0.010, "head")
    J("browg", T([(44, 272, 0.082), (52, 288, 0.088), (66, 262, 0.080)], [2.6, 3, 2.6], 8), "head", GOLD); J("crown", T([(58, 226, 0.060), (80, 236, 0.070), (92, 218, 0.054), (84, 200, 0.040)], [3, 3.4, 3.4, 3], 10), "head", GOLD); [J(f"flame{i}", T(L, [2, 5, 1], 10), "head", BLACK) for i, L in enumerate(([(84, 268, 0.074), (102, 244, 0.082), (118, 214, 0.074)], [(92, 272, 0.070), (116, 250, 0.076), (136, 216, 0.064)], [(110, 226, 0.076), (134, 206, 0.066), (166, 194, 0.052)]))]
    # two whiskers of light
    def light(n, L, r, c0_, c1_, bone="head"): V, F = tube([at(*p) for p in L], [r * Q] * len(L), seg=10, per=9); V = np.array(V); t = np.clip((X(V)[:, 0] - L[0][0]) / (L[-1][0] - L[0][0]), 0, 1)[:, None]; b.add(n, outward((V, F)), None, bone, tint=srgb(c0_) * (1 - t) + srgb(c1_) * t, fuse=False, surface="skin")
    light("whiskL", [(30, 84, 0.078), (56, 50, 0.060), (104, 44, 0.030), (150, 72, 0.0), (190, 94, -0.030), (238, 82, -0.050), (282, 50, -0.060)], 4.2, ORANGE, GOLD); light("whiskR", [(184, 98, -0.004), (240, 74, 0.0), (310, 66, 0.0), (352, 92, 0.0), (376, 150, 0.0), (404, 196, 0.0), (440, 212, 0.0), (474, 188, 0.0), (494, 150, 0.0)], 5, ORANGE, GOLD)
    for i, (x, y, w, h, z) in enumerate(((30, 78, 11, 17, 0.078), (190, 94, 17, 13, -0.004))): H_(f"dia{i}", [(x - w, y, z), (x + w, y, z), (x, y - h, z), (x, y + h, z), (x, y, z + 0.012), (x, y, z - 0.012)], "head", ORANGE)
    J("dropL", T([(278, 52, -0.060), (288, 48, -0.060), (300, 44, -0.060)], [4, 7, 1], 12), "head", GOLD); J("dropR", T([(490, 156, 0.0), (498, 144, 0.0), (518, 122, 0.0)], [6, 13, 1], 14), "head", GOLD)
    # the fins of the back, the plates of the coils
    edged("finA", [(176, 150), (214, 118), (262, 92), (246, 134), (228, 172), (190, 168)], -0.052); edged("finB", [(206, 170), (290, 160), (374, 172), (330, 190), (286, 208), (240, 200)], 0.036); edged("plateA", [(170, 392), (146, 404), (134, 446), (152, 432), (162, 448), (176, 424)], 0.050); edged("plateB", [(216, 388), (240, 402), (252, 474), (232, 448), (216, 452), (208, 420)], 0.066); edged("plateC", [(340, 424), (388, 440), (366, 458), (330, 466)], -0.020); edged("plateD", [(312, 474), (346, 482), (356, 512), (326, 506)], -0.030); edged("plateE", [(290, 454), (268, 448), (280, 474), (300, 480)], -0.052); edged("plateF", [(352, 316), (386, 330), (390, 356), (362, 350)], -0.050)
    [J(f"branch{i}", T(L, R, 10), "tail", GOLD) for i, (L, R) in enumerate((([(366, 330, -0.080), (392, 344, -0.080), (420, 322, -0.080), (456, 296, -0.080)], [6, 6, 4.5, 0.9]), ([(372, 352, -0.080), (410, 354, -0.076), (450, 318, -0.074), (478, 288, -0.074)], [6, 6, 4.5, 0.9]), ([(330, 296, -0.090), (324, 284, -0.090), (316, 274, -0.090)], [6, 4, 0.9])))]
    # a mane of flame and the ribbon of rings
    for i, (x, y, u_, v, r) in enumerate(((168, 212, 150, 250, 13), (170, 236, 154, 282, 14), (164, 262, 146, 312, 13), (182, 224, 196, 268, 12), (176, 252, 184, 292, 11))): tuft(f"mane{i}", x, y, u_, v, 0.066 + 0.004 * i, r, "head", ORANGE)
    light("ribA", [(162, 216, 0.066), (196, 200, 0.066), (236, 206, 0.062), (272, 236, 0.056), (284, 250, 0.056)], 5, ORANGE, ORANGE, "body"); light("ribB", [(286, 300, 0.056), (272, 340, 0.056), (276, 384, 0.056), (298, 412, 0.050)], 4.4, GOLD, GOLD, "body"); light("ribC", [(350, 414, 0.030), (380, 398, 0.020), (398, 372, 0.010)], 4, GOLD, GOLD, "body"); light("ribD", [(412, 344, 0.0), (424, 316, -0.010), (440, 302, -0.016)], 3.6, GOLD, GOLD, "tail"); light("ribE", [(456, 298, -0.020), (490, 292, -0.024), (526, 300, -0.024)], 3.4, ORANGE, GOLD, "tail"); light("ribF", [(166, 300, 0.060), (156, 340, 0.060), (166, 366, 0.060)], 3.4, ORANGE, GOLD, "head")
    for i, (x, y, z, r, bone) in enumerate(((288, 250, 0.056, 15, "body"), (294, 288, 0.056, 14, "body"), (308, 416, 0.048, 13, "body"), (338, 416, 0.036, 13, "body"), (402, 366, 0.010, 8, "tail"), (408, 350, 0.004, 8, "tail"), (444, 303, -0.016, 7, "tail"), (453, 300, -0.018, 7, "tail"), (168, 372, 0.060, 7, "head"))): J(f"hoop{i}", tube([np.array(at(x + r * math.cos(t), y + r * math.sin(t), z)) for t in np.linspace(0, 2 * math.pi, 25)], [r * 0.30 * Q] * 25, seg=10, per=1), bone, GOLD if i % 2 else ORANGE)
    for n, x, y, z, r, bone in (("starT", 532, 300, -0.024, 22, "tail"), ("starB", 316, 222, 0.010, 15, "body")): J(n, hull([np.array(at(x + r * w * math.cos(t), y + r * w * math.sin(t), z)) for i, t in enumerate(np.linspace(0, 2 * math.pi, 9)[:-1]) for w in ((1.0 if i % 2 == 0 else 0.42),)] + [np.array(at(x, y, z + e)) for e in (0.010, -0.010)], merge=1), bone, MAIN, "shell")
    LIM("armR", [(244, 208, 0.040), (238, 250, 0.066), (206, 280, 0.084), (192, 306, 0.090)], [17, 13, 11, 13], "armR"); LIM("armL", [(206, 194, -0.046), (180, 230, -0.060), (170, 256, -0.060)], [15, 11, 10], "armL"); [J(f"claw{i}", T([(192, 306, 0.092), (184 + 10 * i, 322, 0.102), (180 + 10 * i, 336, 0.102)], [9, 7, 0.9], 12), "armR", BLACK, "shell") for i in range(3)]
    b.paint(lambda P: 0.45 * smoothstep(0.2, 0.9, np.clip((X(P)[:, 1] - 180) / 40, 0, 1)) * (X(P)[:, 0] < 240), GREENDK, on=["neck"]); b.build(voxel=0.0066, smooth=4, band=0.003, wband=0.034)
    EYE = [(-1.0, -0.4), (-0.4, 0.1), (0.4, 0.5), (1.0, 0.7), (0.8, -0.1), (0.2, -0.6), (-0.5, -0.7)]
    def look(u_, v):
        c = np.tile(srgb(GOLD), (len(u_), 1)); c[np.hypot((u_ + 0.05) / 0.26, (v + 0.02) / 0.6) < 1] = srgb(INK); return c
    L_.eyes(b, k, B, [(at(72, 272, 0.036), N * 0.95 - E * 0.1 + UP * 0.05), (at(60, 272, 0.036), -N * 0.90 - E * 0.42)], (0.020, 0.0145), EYE, look, GREENLT, rimwide=1.22, cut=(0.12, 0.35), shut=1.0, lw=0.26); k.export(out)


if __name__ == "__main__":
    rayquazamega(*args())
