# Heatmor (No. 631) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/heatmor.py -- <the export's Heatmor.glb> <out.glb>
# From its two pictures: an anteater with a furnace for a belly. A long drooping snout over a scowl, a red coat with fire running
# down the seams, sooty balls of fists with three claws, a tube for breath from belly to back and a stovepipe for a tail.
# In the picture's pixels (560) on latias.py's shortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
BROWN, BROWNLT, BROWNDK, RED, REDLT, REDDK, GOLD, GOLDDK, SOOT, WHITE, FIRE, INK = "#92806E", "#B8A590", "#665644", "#AE4440", "#D4706A", "#74262A", "#F2A83A", "#B87420", "#2C2830", "#FAFAF6", "#F47A3A", "#17131A"
B = L_.Short(300, 546, 0.0022, 0.88); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def heatmor(src, out):
    k = Kit(src, coat="fur"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=RED: b.add(n, s, c, bone); T = lambda L, R, sg=28: tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=9); J = lambda n, s, bone, c, m="skin": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    A("body", T([(330, 244, 0.0), (338, 304, 0.0), (342, 372, 0.0), (340, 424, 0.0)], [56, 77, 91, 78], 44)); A("neck", T([(316, 252, 0.0), (276, 224, 0.0), (228, 214, 0.0), (180, 222, 0.0)], [62, 53, 44, 38], 38), "head", BROWN); A("snout", T([(196, 216, 0.0), (152, 236, 0.0), (128, 272, 0.0), (118, 326, 0.0)], [40, 31, 19, 9], 30), "head", BROWN)
    # legs
    for t, L, fx, fy, d in (("R", [(388, 410, 0.05), (432, 442, 0.08), (446, 500, 0.09)], 446, 522, 0.10), ("L", [(276, 410, -0.03), (232, 446, -0.02), (222, 486, 0.0)], 220, 500, 0.0)):
        A("leg" + t, T(L, [66, 47, 34], 34), "leg" + t); A("foot" + t, T([(fx, fy - 8, d - 0.01), (fx - 10, fy, d + 0.035)], [29, 24], 26), "leg" + t, BROWN); [J(f"toe{t}{i}", T([(fx - 12 + 13 * i, fy + 6, d + 0.055), (fx - 16 + 13 * i, fy + 14, d + 0.085), (fx - 18 + 13 * i, fy + 22, d + 0.10)], [9, 8, 0.8], 16), "leg" + t, GOLD, "shell") for i in (-1, 0, 1)]
    # arms: thin, then a cuff, then a great sooted fist with three claws
    for t, L, c, r, v, bn in (("R", [(352, 236, 0.09), (400, 266, 0.13), (408, 312, 0.165)], (398, 360, 0.18), 50, (-0.75, -0.55, 0.32), "armR"), ("L", [(268, 298, -0.06), (246, 334, -0.07), (218, 360, -0.06)], (180, 372, -0.035), 45, (-0.62, -0.75, 0.25), "armL")):
        A("arm" + t, T(L, [24, 22, 24], 24), bn, BROWN); o = np.array(at(*c)); d = unit(*(E * v[0] + UP * v[1] + N * v[2])); a = np.array(at(*L[2])); J("cuff" + t, tube([a - unit(*(o - a)) * 0.012, a + (o - a) * 0.28, a + (o - a) * 0.55], [24 * Q, 42 * Q, r * 0.93 * Q], seg=30, per=7), bn, RED, "fur")
        V, F = outward(ell(o, (r * Q,) * 3, sub=5)); V = np.array(V); K = np.tile(srgb(BROWN), (len(V), 1)); s = unit(*np.cross(d, UP * 0.3 + E * 0.2 + N)); q = np.cross(d, s); w = (V - o) / (r * Q)
        for j in range(8):
            h = j * math.pi / 4 + 0.3; m = unit(*(d * 0.12 + s * math.cos(h) + q * math.sin(h))); g_ = unit(*np.cross(d, m)); K[(np.hypot(w @ g_ / 0.21, (w @ np.cross(m, g_)) / 0.31) < 1) & (w @ m > 0)] = srgb(SOOT)
        K[w @ d > 0.72] = srgb(RED); b.add("fist" + t, (V, F), None, bn, tint=K, fuse=False, surface="fur")
        for i, h in enumerate((0.3, 2.4, 4.5)):
            e = s * math.cos(h) + q * math.sin(h); J(f"claw{t}{i}", tube([o + d * r * 0.7 * Q + e * 14 * Q, o + d * r * 1.35 * Q + e * 21 * Q, o + d * r * 1.95 * Q + e * 12 * Q - UP * 6 * Q], [16 * Q, 15 * Q, 1 * Q], seg=20, per=7), bn, GOLD, "shell")
    # the tube over its belly, the stovepipe
    J("tube", T([(398, 300, 0.12), (356, 340, 0.185), (308, 356, 0.20), (284, 384, 0.195), (290, 426, 0.175), (312, 452, 0.15)], [15, 15, 15, 15, 15, 14], 22), "body", BROWN, "leather"); J("tubeb", T([(378, 428, 0.18), (352, 440, 0.185), (340, 470, 0.15), (326, 486, 0.11)], [14, 15, 15, 14], 22), "body", BROWN, "leather")
    A("tailb", T([(404, 396, -0.05), (450, 420, -0.07), (478, 414, -0.07)], [30, 19, 17], 24), "tail", BROWN); c = np.array(at(500, 424, -0.07)); J("pipea", T([(462, 418, -0.07), (490, 420, -0.07), (500, 404, -0.07), (500, 380, -0.07)], [19, 23, 23, 23], 28), "tail", RED, "leather"); o = np.array(at(500, 392, -0.07)); J("pipe", lathe(o, UP, [(0, 0), (23 * Q, 0), (23 * Q, 28 * Q), (25 * Q, 30 * Q), (25 * Q, 36 * Q), (17 * Q, 36 * Q), (17 * Q, 16 * Q), (0, 16 * Q)], seg=36), "tail", RED, "leather"); J("pipein", lathe(o, UP, [(0, 0), (16.5 * Q, 0), (16.5 * Q, 34 * Q), (0, 34 * Q)], seg=28), "tail", SOOT, "leather")
    X = lambda P: B.back(P)[0]; dep = lambda P: P @ N; poly = lambda O, front=0.0, soft=1.3: (lambda P: smoothstep(soft, -soft, U.apart(X(P), O)) * (dep(P) > front))
    BD = ["body"]; b.paint(lambda P: smoothstep(-1.4, 1.4, X(P)[:, 0] - 300 - 0.12 * (X(P)[:, 1] - 200)) * 1.0, RED, on=["neck"]); b.paint(lambda P: smoothstep(1.4, -1.4, X(P)[:, 0] - 300 - 0.12 * (X(P)[:, 1] - 200)) * smoothstep(1.4, -1.4, X(P)[:, 1] - 262), BROWN, on=BD); b.paint(lambda P: smoothstep(-1.3, 1.3, X(P)[:, 1] - 454), BROWN, on=["legR"]); b.paint(lambda P: smoothstep(-1.3, 1.3, X(P)[:, 1] - 448), BROWN, on=["legL"]); b.paint(lambda P: smoothstep(-1.4, 1.4, X(P)[:, 1] - 474), BROWN, on=BD)
    for O in ([(276, 280), (298, 326), (300, 372), (318, 430), (312, 470), (300, 430), (286, 376), (286, 330)], [(292, 246), (322, 296), (334, 322), (336, 372), (330, 420), (322, 482), (312, 470), (322, 410), (324, 366), (318, 328), (306, 300)], [(304, 210), (340, 240), (356, 268), (376, 300), (380, 360), (372, 420), (360, 480), (350, 478), (362, 414), (366, 360), (358, 308), (336, 276), (328, 250)], [(312, 194), (350, 210), (378, 230), (396, 258), (420, 300), (430, 350), (418, 350), (406, 310), (380, 270), (352, 226)]):
        b.paint(poly(O, -0.03), GOLD, on=["body", "neck"]); b.paint(lambda P, O=O: smoothstep(1.3, -1.3, U.apart(X(P), O)) * (dep(P) < -0.03), GOLD, on=["body", "neck"])
    b.paint(lambda P: 0.4 * smoothstep(0.02, -0.16, dep(P)), REDDK, on=["body", "leg"]); b.paint(lambda P: 0.4 * smoothstep(0.02, -0.12, dep(P)), BROWNDK, on=["snout"])
    J("fire", T([(118, 332, 0.0), (112, 362, 0.004), (84, 404, 0.008), (66, 444, 0.008), (68, 482, 0.006), (86, 488, 0.006), (88, 474, 0.006)], [2, 9, 17, 19, 14, 8, 1], 22), "head", FIRE); J("fireb", T([(76, 412, 0.008), (58, 396, 0.006), (56, 374, 0.004)], [14, 9, 1], 18), "head", GOLD); J("firec", T([(66, 440, 0.02), (62, 470, 0.02), (76, 492, 0.014)], [12, 11, 1], 18), "head", "#FBD58A")
    b.build(voxel=0.0075, smooth=4, band=0.0032, wband=0.036)
    EYE = [(-0.95, -0.55), (0.0, 0.05), (0.95, 0.65), (0.95, 0.0), (0.6, -0.7), (0.0, -0.95), (-0.6, -0.85)]
    def look(u, v):
        c = np.tile(srgb(WHITE), (len(u), 1)); c[np.hypot((u + 0.05) / 0.17, (v + 0.2) / 0.32) < 1] = srgb(INK); return c
    L_.eyes(b, k, B, [(at(170, 234, 0.0), N * 0.95 - E * 0.25 + UP * 0.1), (at(170, 234, 0.0), -N * 0.95 - E * 0.25 + UP * 0.1)], (0.044, 0.044), EYE, look, BROWN, rimwide=1.14, cut=(0.2, 0.3), shut=0.95, lw=0.2); k.export(out)


if __name__ == "__main__":
    heatmor(*args())
