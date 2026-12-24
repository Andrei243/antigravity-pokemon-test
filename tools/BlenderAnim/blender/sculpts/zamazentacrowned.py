# Zamazenta's Crowned Form sculpted again from nothing, from its two pictures: the shield dog in a clean red and blue
# coat, its whole breast one great pointed shield of gold plates inlaid in red, a gold helm with tall ears, gold flares
# at the shoulders like the shield's opened halves, and a tall blue mane.
#   blender --background --factory-startup --python sculpts/zamazentacrowned.py -- <the export's Zamazenta-Crowned.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
MAIN, REDDK, BLUE, BLUELT, BLUEDK, PALE, PALEDK, BLACK, GOLD, GOLDLT, GOLDDK, WHITE, INK = "#DC3C50", "#962434", "#1A46B4", "#5C84DC", "#0F2C78", "#E2DEEA", "#A8A4BA", "#242128", "#ECD874", "#FAF0B4", "#B49A44", "#FAFAF8", "#17131A"
B = L_.Short(262, 520, 0.00182, 0.88); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def zamazentacrowned(src, out):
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
    A("chest", T([(166, 270, 0.06), (230, 246, 0.02), (300, 226, -0.02)], [70, 82, 66], 42)); A("loin", T([(290, 218, -0.02), (360, 206, -0.06), (420, 222, -0.10)], [66, 56, 60], 40)); A("neck", T([(176, 240, 0.07), (144, 216, 0.12), (128, 212, 0.14)], [66, 60, 50], 36), "head"); A("head", ell(at(122, 214, 0.155), (50 * Q, 46 * Q, 46 * Q), sub=5), "head"); A("snout", T([(112, 234, 0.19), (100, 252, 0.225), (94, 260, 0.24)], [30, 22, 14], 28), "head", WHITE); J("nose", ell(at(92, 254, 0.256), (9 * Q, 8 * Q, 8 * Q), sub=3), "head", BLUE)
    # the helm: brow, muzzle guard, cheek flares, ears
    J("helmet", T([(122, 176, 0.150), (112, 198, 0.190), (104, 224, 0.222), (96, 244, 0.246)], [20, 26, 18, 6], 26), "head", GOLD, "metal"); J("crest", T([(128, 186, 0.196), (118, 164, 0.190), (114, 142, 0.170)], [3, 7, 0.9], 14), "head", BLUE); J("crestb", T([(96, 188, 0.206), (118, 194, 0.222), (146, 188, 0.196)], [0.9, 5, 0.9], 12), "head", BLUE)
    for s, L in ((1, [(158, 200, 0.150), (168, 160, 0.140), (174, 114, 0.128)]), (-1, [(88, 196, 0.110), (100, 156, 0.104), (106, 118, 0.10)])): flat(f"ear{s}", L, [24, 17, 0.9], "head", GOLD, 0.7, sg=24); a, m_, z_ = L; J(f"earin{s}", T([(a[0] + 2, a[1] - 10, a[2] + 0.030), (m_[0], m_[1] + 4, m_[2] + 0.024), (z_[0] - 1, z_[1] + 20, z_[2] + 0.008)], [6, 7, 0.9], 16), "head", BLACK)
    for i, (x, y, u, v, z, r) in enumerate(((168, 222, 232, 170, 0.150, 28), (170, 250, 214, 240, 0.170, 24), (84, 214, 74, 196, 0.12, 16), (164, 200, 196, 164, 0.12, 24))): tuft(f"ruff{i}", x, y, u, v, z, r, "head", MAIN)
    for i, (x, y, u, v, z, r) in enumerate(((146, 226, 178, 216, 0.196, 9), (150, 238, 176, 238, 0.196, 9), (142, 248, 160, 262, 0.200, 9))): tuft(f"flame{i}", x, y, u, v, z, r, "head", BLACK)
    # the shield on the breast: three plates down to a point, each with its red inlay
    S = lambda n, O, z, th=0.016: plate(n, O, z, "body", GOLD, th); I = lambda n, L, w, z: flat(n, [(x, y, z(x, y) if callable(z) else z) for x, y in L], [0.9] + [w] * (len(L) - 2) + [0.9], "body", MAIN, 0.45)
    c1 = lambda x, y: 0.205 - 0.0000075 * (x - 158) ** 2 - 0.00035 * max(0, y - 340); c2 = lambda x, y: c1(x, y) - 0.022; c3 = lambda x, y: c1(x, y) - 0.040
    S("shieldC", [(110, 300), (150, 312), (190, 304), (236, 340), (226, 392), (205, 478), (180, 430), (150, 392), (118, 350)], c3); S("shieldB", [(70, 282), (110, 296), (156, 318), (206, 286), (246, 318), (232, 366), (186, 386), (134, 372), (92, 334)], c2); S("shieldA", [(56, 226), (74, 262), (112, 296), (150, 306), (190, 270), (212, 214), (240, 168), (246, 230), (226, 292), (186, 342), (150, 358), (112, 338), (72, 298)], c1)
    f1 = lambda x, y: c1(x, y) + 0.0155; f2 = lambda x, y: c2(x, y) + 0.0145; f3 = lambda x, y: c3(x, y) + 0.0155
    for i, (L, w, f) in enumerate((([(76, 286), (108, 318), (142, 336)], 5, f1), ([(222, 212), (218, 256), (200, 292), (168, 328)], 6, f1), ([(238, 196), (226, 224), (218, 240)], 4, f1), ([(112, 306), (134, 324), (146, 346)], 4.5, f1), ([(196, 296), (174, 320), (156, 346)], 4.5, f1), ([(96, 334), (128, 358), (150, 370)], 4.5, f2), ([(234, 326), (212, 352), (180, 372)], 5.5, f2), ([(196, 386), (200, 416), (204, 444)], 5.5, f3), ([(180, 384), (192, 398), (202, 402), (212, 398), (222, 384)], 3.6, f3))): I(f"inlay{i}", L, w, f)
    # the flares at each shoulder
    zn = lambda x, y: 0.172 - 0.00046 * (x - 250); zf = lambda x, y: -0.02 - 0.0006 * (100 - x)
    for n, O, z, th in (("flare0", [(214, 262), (236, 214), (290, 206), (350, 190), (400, 150), (452, 82), (470, 118), (440, 178), (394, 226), (330, 262), (262, 290)], zn, 0.014), ("flare1", [(222, 276), (280, 250), (360, 226), (430, 178), (478, 100), (474, 150), (430, 226), (392, 262), (350, 300), (290, 306)], lambda x, y: zn(x, y) - 0.014, 0.012), ("flare2", [(250, 300), (300, 280), (360, 262), (404, 244), (420, 268), (386, 318), (350, 350), (300, 372), (254, 334)], lambda x, y: zn(x, y) - 0.004, 0.013),
                       ("far0", [(120, 210), (84, 192), (72, 150), (92, 104), (148, 70), (150, 110), (154, 170)], zf, 0.014), ("far1", [(110, 330), (70, 300), (48, 350), (62, 300), (74, 240), (84, 180), (130, 220)], lambda x, y: zf(x, y) + 0.03, 0.013)): plate(n, O, z, "body", GOLD, th)
    for i in range(3): O, dz = (([(214, 262), (236, 214), (290, 206), (350, 190), (400, 150), (452, 82), (470, 118), (440, 178), (394, 226), (330, 262), (262, 290)], 0.0), ([(222, 276), (280, 250), (360, 226), (430, 178), (478, 100), (474, 150), (430, 226), (392, 262), (350, 300), (290, 306)], 0.014), ([(250, 300), (300, 280), (360, 262), (404, 244), (420, 268), (386, 318), (350, 350), (300, 372), (254, 334)], 0.004))[i]; plate(f"off{i}", O, lambda x, y: 0.03 - zn(x, y) + dz, "body", GOLD, 0.013)
    zi = lambda x, y: zn(x, y) + 0.0125
    for i, (L, w) in enumerate((([(292, 222), (338, 216), (374, 196), (418, 158), (450, 112)], 7), ([(300, 246), (340, 236), (392, 216), (440, 176), (466, 130)], 6), ([(294, 224), (282, 242), (300, 258)], 4), ([(266, 322), (310, 306), (360, 290), (404, 256)], 7), ([(290, 344), (330, 330), (368, 312)], 5), ([(320, 306), (312, 326), (296, 352)], 4.5))): I(f"flarered{i}", L, w, zi); I(f"offred{i}", L, w, lambda x, y: 0.03 - zi(x, y))
    # the mane, the back's hair, the tail
    J("mane", T([(262, 210, 0.03), (226, 178, 0.03), (186, 136, 0.03), (160, 88, 0.03), (160, 20, 0.03)], [30, 44, 44, 26, 0.9], 36), "body", BLUE, "fur"); J("maneb", T([(240, 176, 0.024), (222, 120, 0.03), (236, 62, 0.03), (270, 14, 0.03)], [44, 42, 26, 0.9], 32), "body", BLUE, "fur"); J("manec", T([(250, 170, 0.02), (258, 122, 0.02), (270, 72, 0.02)], [32, 20, 0.9], 26), "body", BLUE, "fur"); J("maned", T([(200, 150, 0.05), (188, 96, 0.05), (196, 44, 0.045)], [30, 24, 0.9], 26), "body", BLUE, "fur")
    J("back", T([(236, 178, -0.02), (300, 142, -0.03), (356, 130, -0.05), (410, 158, -0.07)], [34, 36, 28, 1], 28), "body", BLUE, "fur"); [J(f"strand{i}", T(L, [0.8, 2.6, 0.8], 10), "body", GOLDLT) for i, L in enumerate(([(192, 118, 0.106), (182, 86, 0.092), (184, 60, 0.076)], [(222, 104, 0.106), (232, 76, 0.090), (246, 50, 0.070)], [(264, 134, 0.045), (300, 116, 0.038), (336, 112, 0.018)]))]
    J("tail", T([(436, 196, -0.10), (476, 226, -0.13), (498, 284, -0.15), (486, 350, -0.15), (486, 420, -0.14)], [26, 40, 38, 24, 0.9], 32), "tail", BLUE, "fur"); J("tailb", T([(460, 190, -0.12), (486, 192, -0.13), (508, 206, -0.13)], [22, 16, 0.9], 24), "tail", BLUE, "fur"); J("tailc", T([(480, 300, -0.12), (456, 370, -0.12), (424, 430, -0.11)], [26, 26, 0.9], 24), "tail", BLUE, "fur")
    # legs
    for t, L, R, bn, c in (("L", [(312, 300, 0.062), (326, 360, 0.095), (320, 410, 0.115), (308, 470, 0.12)], [42, 28, 19, 17], "legL", PALE), ("R", [(190, 330, 0.02), (176, 380, 0.05), (164, 430, 0.06), (146, 470, 0.07)], [48, 28, 18, 16], "legR", PALE), ("hL", [(410, 246, -0.03), (420, 316, -0.01), (446, 372, -0.01), (434, 444, -0.005)], [62, 42, 20, 15], "hindL", PALE), ("hR", [(386, 254, -0.16), (372, 324, -0.17), (384, 374, -0.18), (366, 414, -0.18)], [52, 34, 18, 14], "hindR", PALE)):
        A("limb" + t, T(L, R, 28), bn, c); x, y, d = L[-1]; bl = t in "LR"; A("paw" + t, T([(x, y, d), (x - 12, y + (24 if bl else 10), d + 0.004)], [20 if bl else 17, 18], 24), bn, BLUE if bl else PALE); x, y = x - 12, y + (24 if bl else 10)
        for i in (-1, 0, 1): J(f"claw{t}{i}", T([(x - 4, y + 4, d + 0.006 + 0.018 * i), (x - 11, y + 10, d + 0.010 + 0.020 * i), (x - 20 + 3 * abs(i), y + 21, d + 0.010 + 0.020 * i)], [12, 12, 1.4], 16), bn, BLACK, "shell")
    for i, (L, r, bn) in enumerate((([(300, 480, 0.13), (294, 440, 0.135), (292, 384, 0.12)], 22, "legL"), ([(312, 474, 0.13), (334, 450, 0.12), (348, 418, 0.105)], 18, "legL"), ([(140, 470, 0.09), (146, 436, 0.09), (160, 406, 0.08)], 20, "legR"), ([(150, 476, 0.09), (176, 456, 0.08), (188, 428, 0.07)], 16, "legR"))): J(f"fire{i}", T(L, [r * 0.8, r, 0.9], 24), bn, BLUE, "fur")
    for i, (x, y, u, v, z, r) in enumerate(((388, 280, 402, 366, 0.03, 26), (430, 290, 452, 362, 0.02, 22), (364, 268, 366, 344, 0.03, 22), (260, 330, 264, 392, 0.06, 26), (384, 280, 372, 356, -0.20, 24))): tuft(f"skirt{i}", x, y, u, v, z, r, "body", MAIN)
    b.paint(lambda P: (X(P)[:, 1] < 284) * (X(P)[:, 0] > 190) * 1.0, MAIN); b.paint(lambda P: smoothstep(1.3, -1.3, X(P)[:, 1] - 322), MAIN, on=["limbL", "limbR"]); b.paint(lambda P: smoothstep(1.3, -1.3, X(P)[:, 1] - 288 - 16 * np.abs(((X(P)[:, 0] / 30) % 1) * 2 - 1)), MAIN, on=["limbh"]); b.paint(lambda P: 0.45 * smoothstep(300, 350, X(P)[:, 1]), REDDK, on=["chest", "loin"])
    b.paint(P2([(86, 216), (110, 206), (140, 210), (160, 220), (146, 246), (136, 262), (118, 252), (100, 236)]), BLACK, on=["head", "neck"]); b.paint(P2([(78, 246), (110, 236), (132, 248), (134, 276), (80, 282)]), WHITE, on=["snout", "head"])
    b.build(voxel=0.0072, smooth=4, band=0.003, wband=0.034)
    EYE = [(-0.98, -0.45), (-0.2, 0.0), (0.6, 0.45), (0.98, 0.6), (0.8, -0.2), (0.2, -0.75), (-0.6, -0.8)]
    def look(u, v):
        q = np.hypot(u + 0.05, v + 0.1); c = np.tile(srgb(WHITE), (len(u), 1)); c[q < 0.62] = srgb("#D84030"); c[q < 0.46] = srgb("#F0C83A"); c[q < 0.2] = srgb(INK); return c
    L_.eyes(b, k, B, [(at(136, 224, 0.17), N * 0.9 + E * 0.36), (at(90, 220, 0.17), N * 0.72 - E * 0.68)], (0.029, 0.024), EYE, look, "#77727C", rimwide=1.0, cut=(0.15, 0.2), shut=0.9, lw=0.22); k.export(out)


if __name__ == "__main__":
    zamazentacrowned(*args())
