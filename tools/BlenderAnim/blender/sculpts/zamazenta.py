# Zamazenta (No. 889) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/zamazenta.py -- <the export's Zamazenta.glb> <out.glb>
# From its two pictures: the wolf with a shield for a coat. A great curled plume of blue rising off its neck, a red ruff and cape in hard points,
# a white muzzle under a black bandit's stripe, blue flames at its wrists and white scars across the flank. In the picture's
# pixels (560) on latias.py's shortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
RED, REDLT, REDDK, BLUE, BLUELT, BLUEDK, PALE, PALEDK, BLACK, YEL, WHITE, INK = "#DC4050", "#F4808A", "#982434", "#1C48AE", "#5C82D8", "#102C74", "#DAD6E2", "#A09CB2", "#26222A", "#F0C83A", "#FAFAF8", "#17131A"
B = L_.Short(290, 548, 0.00176, 0.88); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])

def zamazenta(src, out):
    k = Kit(src, coat="fur"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=RED: b.add(n, s, c, bone); T = lambda L, R, sg=28: tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=9); J = lambda n, s, bone, c, m="skin": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    def limb(t, L, R, bone, col): A("limb" + t, T(L, R, 28), bone, col)
    def tuft(n, x, y, u, v, d, r, bone, col, e=0.0): J(n, T([(x, y, d), ((x + u) / 2 + 2, (y + v) / 2, d + 0.010 + e / 2), (u, v, d + e)], [r, r * 0.72, 0.9], 13), bone, col, "fur")
    A("chest", T([(180, 250, 0.09), (240, 236, 0.04), (300, 226, 0.0)], [66, 80, 64], 42)); A("loin", T([(290, 218, 0.0), (360, 206, -0.05), (420, 226, -0.09)], [62, 54, 62], 40)); A("neck", T([(190, 230, 0.09), (140, 206, 0.14), (112, 200, 0.16)], [64, 62, 52], 38), "head"); A("head", ell(at(104, 200, 0.175), (54 * Q, 46 * Q, 48 * Q), sub=5), "head"); A("snout", T([(86, 216, 0.205), (64, 234, 0.235), (50, 240, 0.25)], [30, 21, 14], 28), "head", WHITE); J("nose", ell(at(44, 234, 0.265), (10 * Q, 9 * Q, 9 * Q), sub=3), "head", BLUE, "skin")
    for s, L in ((1, [(126, 172, 0.185), (122, 132, 0.17), (121, 92, 0.155)]), (-1, [(70, 176, 0.13), (54, 154, 0.12), (46, 134, 0.11)])): J(f"ear{s}", T(L, [30 if s > 0 else 22, 21 if s > 0 else 15, 0.9], 26), "head", RED, "fur"); a, m_, z = L; J(f"earin{s}", T([(a[0] + 8 * s, a[1] - 8, a[2] + 0.036), (m_[0] + 7 * s, m_[1] + 2, m_[2] + 0.028), (z[0] + 2 * s, z[1] + 16, z[2] + 0.008)], [6, 6, 0.9], 16), "head", BLACK, "fur")
    J("blaze", T([(84, 178, 0.215), (90, 150, 0.205), (97, 122, 0.17)], [6, 10, 0.9], 18), "head", BLUE, "fur"); [J(f"scar{i}", T(L, [0.9, 2.6, 0.9], 12), "head", WHITE, "fur") for i, L in enumerate(([(58, 178, 0.21), (72, 186, 0.226), (90, 192, 0.236)], [(74, 178, 0.216), (78, 192, 0.236), (76, 204, 0.246)]))]
    # ruff, cheek flames, bib, cape
    for i, (x, y, u, v, z, r) in enumerate(((150, 184, 198, 142, 0.16, 34), (160, 206, 206, 184, 0.17, 30), (84, 236, 90, 300, 0.20, 24), (110, 246, 116, 306, 0.21, 26), (136, 240, 146, 296, 0.20, 24), (70, 190, 34, 172, 0.10, 20), (136, 160, 160, 132, 0.12, 22))): tuft(f"ruff{i}", x, y, u, v, z, r, "head", RED)
    for i, (x, y, u, v, z, r) in enumerate(((138, 232, 176, 208, 0.225, 15), (140, 244, 212, 232, 0.225, 18), (138, 254, 182, 286, 0.22, 16), (50, 208, 32, 188, 0.15, 10), (54, 216, 36, 206, 0.16, 10))): tuft(f"flame{i}", x, y, u, v, z, r, "head", BLUE)
    for i, (x, y, u, v, z, r) in enumerate(((88, 268, 104, 316, 0.17, 26), (108, 272, 124, 326, 0.18, 30), (132, 270, 152, 340, 0.18, 32), (152, 262, 170, 322, 0.165, 28))): tuft(f"bib{i}", x, y, u, v, z, r, "head", BLUE)
    for i, (x, y, u, v, z, r) in enumerate(((186, 286, 176, 336, 0.13, 30), (212, 300, 206, 380, 0.125, 34), (236, 300, 238, 362, 0.12, 30), (280, 284, 288, 392, 0.125, 38), (200, 300, 190, 350, -0.03, 30), (250, 290, 250, 350, -0.09, 30), (352, 256, 364, 338, 0.045, 18), (334, 262, 326, 310, 0.03, 20))): tuft(f"cape{i}", x, y, u, v, z, r, "body", RED)
    for i, (x, y, u, v, z, r) in enumerate(((236, 166, 272, 110, 0.02, 20), (270, 170, 300, 134, 0.01, 14), (324, 162, 344, 124, -0.02, 18), (344, 162, 382, 146, -0.03, 15), (400, 172, 432, 150, -0.07, 18), (434, 200, 470, 204, -0.09, 15))): tuft(f"spike{i}", x, y, u, v, z, r, "body", RED)
    # the plume and the tail
    J("plume", T([(268, 190, 0.05), (232, 160, 0.06), (212, 108, 0.06), (170, 68, 0.06), (128, 74, 0.06), (112, 112, 0.06), (118, 140, 0.06)], [6, 34, 43, 50, 42, 24, 4], 40), "body", BLUE, "fur"); J("flick", T([(120, 60, 0.06), (150, 34, 0.06), (184, 26, 0.06), (216, 28, 0.06)], [28, 28, 17, 0.9], 28), "body", BLUE, "fur"); J("skirt", T([(214, 150, 0.075), (246, 184, 0.085), (282, 186, 0.075)], [24, 21, 0.9], 24), "body", BLUE, "fur"); J("glint", T([(132, 58, 0.142), (156, 46, 0.140), (186, 42, 0.108)], [0.8, 2.4, 0.8], 12), "body", BLUELT, "fur")
    J("tail", T([(436, 206, -0.10), (480, 240, -0.13), (500, 300, -0.15), (488, 360, -0.15), (482, 428, -0.14)], [22, 37, 40, 24, 0.9], 32), "tail", BLUE, "fur"); J("tailb", T([(478, 220, -0.13), (508, 252, -0.14), (528, 288, -0.14)], [26, 20, 0.9], 24), "tail", BLUE, "fur")
    # legs
    limb("L", [(284, 276, 0.10), (276, 340, 0.115), (276, 396, 0.12), (262, 452, 0.125)], [52, 30, 18, 17], "legL", PALE); limb("R", [(186, 290, 0.03), (156, 336, 0.05), (110, 380, 0.07), (92, 420, 0.08)], [50, 28, 17, 16], "legR", PALE); limb("hL", [(410, 246, -0.02), (424, 320, 0.0), (458, 380, 0.0), (446, 460, 0.005)], [64, 42, 21, 16], "hindL", PALE); limb("hR", [(390, 254, -0.15), (346, 326, -0.16), (350, 372, -0.17), (328, 420, -0.17)], [54, 34, 19, 15], "hindR", PALE)
    for t, x, y, u, v, d, bn, c in (("L", 258, 460, 246, 520, 0.128, "legL", BLUE), ("R", 88, 424, 88, 474, 0.085, "legR", BLUE), ("hL", 444, 460, 434, 472, 0.008, "hindL", PALE), ("hR", 324, 424, 302, 440, -0.17, "hindR", PALE)):
        A("paw" + t, T([(x, y, d), (u, v, d + 0.004)], [22 if c == BLUE else 18, 19], 26), bn, c); [J(f"claw{t}{i}", T([(u - 4 + 3 * i, v + 4, d + 0.006 + 0.017 * i), (u - 9 + 3 * i, v + 14, d + 0.010 + 0.019 * i), (u - 14 + 3 * i, v + 26, d + 0.010 + 0.019 * i)], [11, 10, 1.4], 16), bn, BLACK, "shell") for i in (-1, 0, 1)]
    for i, (L, r, bn) in enumerate((([(258, 500, 0.150), (238, 462, 0.155), (236, 420, 0.145)], 24, "legL"), ([(262, 486, 0.14), (280, 468, 0.13), (296, 454, 0.12)], 14, "legL"), ([(92, 450, 0.105), (66, 412, 0.11), (58, 352, 0.10)], 23, "legR"), ([(94, 430, 0.10), (108, 414, 0.09), (120, 400, 0.085)], 13, "legR"))): J(f"fire{i}", T(L, [r * 0.8, r, 0.9], 24), bn, BLUE, "fur")
    for i, (L, bn) in enumerate((([(438, 392, -0.012), (440, 420, -0.02), (434, 440, -0.02)], "hindL"), ([(354, 380, -0.17), (346, 408, -0.17), (336, 430, -0.17)], "hindR"))): J(f"thorn{i}", T(L, [6, 8, 1], 14), bn, BLACK, "shell")
    X = lambda P: B.back(P)[0]; dep = lambda P: P @ N; poly = lambda O, front=0.0, soft=1.3: (lambda P: smoothstep(soft, -soft, U.apart(X(P), O)) * (P @ N > front))
    P2 = lambda O: (lambda P: smoothstep(1.2, -1.2, U.apart(X(P), O))); b.paint(lambda P: smoothstep(1.3, -1.3, X(P)[:, 1] - 320 - 26 * np.abs(((X(P)[:, 0] / 36) % 1) * 2 - 1)), RED, on=["limbL"]); b.paint(lambda P: smoothstep(1.3, -1.3, X(P)[:, 1] - 296), RED, on=["limbR"]); b.paint(P2([(360, 120), (480, 120), (480, 380), (464, 346), (452, 360), (436, 310), (420, 300), (400, 250), (380, 236)]), RED, on=["limbhL"]); b.paint(lambda P: smoothstep(1.3, -1.3, X(P)[:, 1] - 266), RED, on=["limbhR"]); b.paint(poly([(312, 292), (340, 262), (380, 236), (400, 262), (400, 300), (330, 300)], -9), PALE, on=["chest", "loin"])
    [b.paint(poly(O), WHITE, on=["chest", "loin", "limbL", "limbh"]) for O in ([(304, 202), (310, 218), (312, 250), (306, 262), (304, 286), (292, 296), (290, 272), (280, 264), (278, 240), (290, 226)], [(330, 192), (346, 210), (374, 194), (358, 222), (366, 252), (348, 232), (324, 244), (338, 216)], [(406, 220), (412, 236), (404, 266), (398, 250)], [(430, 236), (436, 252), (424, 276), (420, 260)])]; [b.paint(poly(O), BLACK, on=["chest", "neck"]) for O in ([(180, 268), (186, 274), (170, 312), (160, 318)], [(208, 276), (216, 282), (200, 324), (190, 330)])]
    b.paint(P2([(60, 200), (84, 192), (120, 196), (146, 202), (150, 212), (128, 214), (118, 236), (110, 254), (104, 236), (92, 224), (70, 218)]), BLACK, on=["head", "neck"]); b.paint(P2([(46, 226), (76, 220), (96, 230), (100, 252), (70, 258), (44, 252)]), WHITE, on=["snout", "head"]); b.paint(P2([(48, 226), (66, 204), (80, 200), (84, 214), (66, 228), (56, 232)]), RED, on=["snout", "head"]); b.paint(poly([(262, 330), (274, 330), (276, 380), (280, 420), (270, 440), (264, 380)]), BLUE, on=["limbL"])
    b.build(voxel=0.0066, smooth=4, band=0.003, wband=0.034)
    EYE = [(-0.98, -0.45), (-0.2, 0.0), (0.6, 0.45), (0.98, 0.6), (0.8, -0.2), (0.2, -0.75), (-0.6, -0.8)]
    def look(u, v):
        q = np.hypot(u + 0.05, v + 0.1); c = np.tile(srgb(WHITE), (len(u), 1)); c[q < 0.62] = srgb("#D84030"); c[q < 0.46] = srgb(YEL); c[q < 0.2] = srgb(INK); return c
    L_.eyes(b, k, B, [(at(106, 204, 0.2), N * 0.88 + E * 0.36), (at(66, 206, 0.2), N * 0.72 - E * 0.68)], (0.031, 0.026), EYE, look, "#77727C", rimwide=1.0, cut=(0.15, 0.2), shut=0.9, lw=0.22); k.export(out)


if __name__ == "__main__":
    zamazenta(*args())
