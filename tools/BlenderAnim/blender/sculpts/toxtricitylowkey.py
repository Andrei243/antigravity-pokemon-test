# The Low Key Toxtricity sculpted again from nothing, from its two pictures: the same punk lizard stood up straight
# with its chin raised, one tall horn over the brow, its glass mane and markings in cold blues.
#   blender --background --factory-startup --python sculpts/toxtricitylowkey.py -- <the export's Toxtricity-Low-Key.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, slab, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
MAIN, DARK, LIGHT, LILAC, BLUE, BLUELT, EDGE, GLASS, WHITE, INK = "#6D3FA6", "#4B2A78", "#8250BC", "#A878DC", "#7CC4F0", "#B4E2FA", "#74CCEC", "#E2F4FA", "#F8F8FC", "#1C1226"
B = L_.Short(300, 542, 0.0017, 1.0); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def toxtricitylowkey(src, out):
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
    def stud(n, x, y, d, u, v, e, r=8, c=LILAC): J(n, T([(x, y, d), ((x + u) / 2, (y + v) / 2, (d + e) / 2), (u, v, e)], [r, r * 0.55, 0.6], 14), "body" if n[0] != "c" else ("armL" if n[1] == "L" else "armR"), c, "shell")
    A("trunk", T([(312, 260, 0.0), (316, 300, 0.0), (318, 340, 0.0), (316, 390, 0.0), (314, 440, 0.0)], [34, 48, 45, 32, 36], 36)); A("neck", T([(308, 270, 0.0), (306, 226, 0.004), (304, 190, 0.012)], [36, 32, 32], 32), "head"); A("head", ell(at(302, 172, 0.014), (40 * Q, 30 * Q, 36 * Q), sub=5), "head"); A("brow", T([(258, 194, 0.0), (276, 172, 0.026), (304, 164, 0.05), (330, 168, 0.036), (346, 172, 0.02)], [12, 19, 19, 15, 6], 24), "head")
    A("finL", T([(270, 180, 0.0), (250, 196, -0.01), (238, 202, -0.012)], [22, 13, 2], 20), "head"); A("finR", T([(334, 170, 0.0), (350, 166, 0.0), (356, 162, 0.0)], [16, 8, 2], 18), "head"); A("chin", T([(304, 194, 0.036), (304, 210, 0.034), (304, 236, 0.016)], [27, 26, 22], 26), "head")
    J("horn", T([(302, 168, 0.036), (296, 130, 0.036), (290, 96, 0.03), (286, 66, 0.024)], [19, 16, 10, 0.9], 24), "head", MAIN)
    # arms and hands
    for t, L, R, F in (("L", [(278, 284, 0.0), (258, 330, 0.01), (242, 376, 0.02), (234, 414, 0.026), (232, 436, 0.028)], [24, 18, 18, 14, 17], ([(222, 440, 0.03), (208, 470, 0.036), (212, 504, 0.036)], [(232, 446, 0.036), (228, 480, 0.046), (234, 516, 0.046)], [(242, 442, 0.036), (258, 466, 0.048), (268, 492, 0.05)])), ("R", [(350, 284, 0.0), (364, 330, 0.004), (374, 376, 0.008), (376, 410, 0.012), (380, 434, 0.012)], [24, 17, 17, 14, 17], ([(372, 440, 0.02), (374, 470, 0.03), (368, 498, 0.032)], [(384, 446, 0.012), (386, 478, 0.016), (376, 508, 0.018)], [(392, 440, 0.0), (396, 466, -0.002), (392, 490, 0.0)]))):
        A("arm" + t, T(L, R, 26), "arm" + t)
        for i, L2 in enumerate(F): A(f"fing{t}{i}", T(L2, [11, 8.5, 8], 16), "arm" + t)
        c = np.array(at(*L[3])); J("cuff" + t, tube([c + (E * math.cos(a) + N * math.sin(a)) * 13 * Q for a in np.linspace(0, 2 * math.pi, 25)], [5 * Q] * 25, seg=10, per=1), "arm" + t, LILAC, "shell")
        for i, a in enumerate(np.linspace(0.4, 2 * math.pi + 0.4, 5, endpoint=False)): e = E * math.cos(a) + N * math.sin(a); J(f"cuffs{t}{i}", tube([c + e * 13 * Q, c + e * 21 * Q, c + e * 31 * Q], [7 * Q, 4 * Q, 0.6 * Q], seg=12, per=4), "arm" + t, LILAC, "shell")
    # legs
    for t, L in (("L", [(296, 440, 0.0), (278, 484, 0.008), (268, 516, 0.01)]), ("R", [(336, 440, 0.0), (352, 480, 0.0), (360, 512, 0.004)])):
        A("leg" + t, T(L, [30, 20, 19], 26), "leg" + t); x, y, d = L[-1]; J("sole" + t, ell(at(x, y + 21, d + 0.022), (27 * Q, 33 * Q, 6 * Q), sub=4), "leg" + t, BLUE)
        for i, (u, e) in enumerate(((-18, 0.036), (0, 0.05), (18, 0.036))): A(f"toe{t}{i}", ell(at(x + u, y + 12, d + e), (11 * Q, 11 * Q, 15 * Q), sub=3), "leg" + t)
    A("tail", T([(314, 430, -0.04), (322, 448, -0.09), (332, 452, -0.14)], [24, 15, 2], 20), "tail")
    # the spiked frill on the hips, spines down the back
    for s, x in ((-1, 278), (1, 352)):
        t = "f" + ("L" if s < 0 else "R"); J(t, T([(x + 4 * s, 390, 0.0), (x + 9 * s, 420, 0.02), (x - 8 * s, 440, 0.044), (x - 22 * s, 448, 0.052)], [8, 21, 20, 5], 22), "body", LILAC)
        for i, (u, v, e) in enumerate(((26, 396, 0.0), (40, 424, 0.03), (14, 452, 0.10), (32, 446, 0.075))): stud(f"s{t}{i}", x + s * (6 + 0.35 * u) - (6 * s if i > 1 else 0), 420 + (v - 420) * 0.5, 0.02 + e * 0.5, x + s * u * 0.9, v, e + 0.012)
    for i, (y, d) in enumerate(((290, -0.075), (336, -0.074), (386, -0.052))): stud(f"spine{i}", 314, y, d, 316, y - 12, d - 0.045, 11, MAIN)
    # the glass mane behind the head
    O1 = [(280, 262), (258, 288), (244, 260), (222, 262), (228, 238), (184, 222), (206, 206), (166, 178), (202, 170), (164, 128), (212, 140), (196, 96), (236, 128), (258, 110), (264, 134), (274, 104), (286, 128), (300, 92), (306, 112), (312, 72), (322, 116), (336, 128), (322, 160), (300, 220)]
    m_ = np.mean(O1, axis=0) + np.array([14, 10])
    for nm, f, th, col, sf in (("mane", 1.0, 0.014, EDGE, "shell"), ("glass", 0.80, 0.020, GLASS, "shell")):
        O = [tuple(m_ + (np.array(p) - m_) * f) for p in O1]; J(nm, slab([((x - 280) * Q, (200 - y) * Q) for x, y in O], np.array(at(280, 200, -0.062)), E, UP, th), "head", col, sf)
    for i, (x, y, u, v, e, r) in enumerate(((262, 200, 214, 160, -0.09, 15), (268, 176, 240, 116, -0.09, 14), (320, 170, 340, 112, -0.03, 13), (264, 226, 222, 220, -0.09, 14), (290, 180, 286, 104, -0.10, 16), (268, 210, 206, 190, -0.10, 16), (318, 200, 348, 160, -0.10, 14), (300, 230, 300, 176, -0.13, 18))): flat(f"shard{i}", [(x, y, -0.066), ((x + u) / 2, (y + v) / 2, (-0.066 + e) / 2 - 0.005), (u, v, e)], [r, r * 0.85, 0.8], "head", (EDGE, GLASS)[i % 2], 0.5, "shell")
    # the gills on the breast
    for i, (x, w, y0, y1) in enumerate(((288, 8, 296, 350), (304, 9, 292, 372), (322, 9, 292, 374), (340, 8, 294, 354))): J(f"gill{i}", T([(x, y0, 0.066), (x, (y0 * 2 + y1) / 3, 0.080), ((x * 3 + 314) / 4, y1, 0.062)], [w * 0.5, w, 0.9], 16), "body", LILAC)
    fr_ = lambda f: (lambda P: f(P) * (P @ N > 0)); b.paint(lambda P: 0.6 * smoothstep(0.0, -0.07, P @ N), DARK, on=["trunk", "neck", "leg", "head"]); b.paint(lambda P: 0.45 * smoothstep(410, 445, X(P)[:, 1]) * (X(P)[:, 1] < 462), DARK, on=["trunk", "leg"])
    b.paint(fr_(P2([(280, 182), (300, 178), (328, 180), (334, 204), (326, 226), (326, 258), (344, 280), (352, 306), (342, 350), (330, 384), (316, 420), (304, 384), (292, 344), (282, 326), (276, 306), (284, 280), (294, 262), (292, 236), (282, 212)], 1.6)), BLUE, on=["trunk", "neck", "chin", "head", "brow"]); b.paint(fr_(P2([(296, 196), (318, 196), (312, 240), (302, 240)], 14)), BLUELT, on=["neck", "chin"])
    for t, O in (("L", [(258, 480), (280, 474), (296, 484), (278, 490), (292, 498), (262, 502), (270, 490)]), ("R", [(344, 476), (372, 470), (362, 482), (378, 492), (352, 494), (358, 484)]), ("L", [(272, 460), (290, 456), (284, 466)]), ("R", [(346, 456), (360, 452), (356, 464)])): b.paint(fr_(P2(O)), BLUE, on=["leg" + t])
    b.build(voxel=0.0062, smooth=4, band=0.003, wband=0.03)
    EYE = [(-1.0, -0.7), (-0.4, -0.05), (0.3, 0.55), (1.0, 0.9), (0.9, 0.1), (0.4, -0.5), (-0.3, -0.8)]
    def look(u, v):
        c = np.tile(srgb(WHITE), (len(u), 1)); q = np.hypot((u - 0.05) / 0.26, (v + 0.1) / 0.42); c[q < 1] = srgb(INK); return c
    L_.eyes(b, k, B, [(at(328, 176, 0.02), N * 0.86 + E * 0.46 + UP * 0.12), (at(280, 178, 0.02), N * 0.86 - E * 0.46 + UP * 0.12)], (0.026, 0.0165), EYE, look, "#8E5FC0", rimwide=1.2, cut=(0.1, 0.35), shut=1.0, lw=0.26); k.export(out)


if __name__ == "__main__":
    toxtricitylowkey(*args())
