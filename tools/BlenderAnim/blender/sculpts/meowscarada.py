# Meowscarada (No. 908) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/meowscarada.py -- <the export's Meowscarada.glb> <out.glb>
# From its two pictures: a magician taking a bow. Long dark legs crossed at the knee, a white body ending in a skirt of
# petals, great soft forearms held wide with a cloak of leaves hung from them, a pink ruff and a mask that is all of its
# head, two tall horns of ears; and its trick, the flower bomb, afloat over one hand. In the picture's pixels (512) on
# lugia.py's Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad; squash = sibling("hydreigon").squash
WHITE, SHADE, DARK, DARKLT, DARKDK, GREEN, GREENLT, GREENDK, PINK, PINKLT, PINKDK, INK = "#E8F2E2", "#B8CCB4", "#2C4A24", "#446A36", "#1C3218", "#3C9A4E", "#5CBA66", "#2A7A3C", "#D64E84", "#EE82A8", "#A6325E", "#16201A"
B = L_.Short(245, 506, 0.00165, 0.95); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def lock(b, name, L, R, d, bone, colour=WHITE, shade=SHADE, flat=0.6, surface="fur"):
    sibling("hydreigon").B = B; P = [at(x, y, e) for (x, y), e in zip(L, d if hasattr(d, "__len__") else [d] * len(L))]; V, F = outward(squash(tube(P, [r * Q for r in R], seg=18, per=8), P, flat)); S = np.array(C.spline(P, per=14)); i = np.argmin(((V[:, None] - S[None]) ** 2).sum(2), 1); o = V - S[i]; o = o / np.maximum(1e-9, np.linalg.norm(o, axis=1))[:, None]; c = srgb(colour) + (srgb(shade) - srgb(colour)) * smoothstep(0.2, -0.9, o @ unit(*(N * 0.5 + UP * 0.8)))[:, None]; b.add(name, (V, F), None, bone, tint=c, fuse=False, surface=surface)


def meowscarada(src, out):
    k = Kit(src, coat="fur"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=WHITE: b.add(n, s, c, bone)
    # the body and its skirt of petals
    A("body", tube([at(240, 150, 0.0), at(234, 178, 0.004), at(226, 210, 0.004), at(224, 244, 0.0), at(226, 280, 0.0)], [19 * Q, 28 * Q, 24 * Q, 35 * Q, 42 * Q], seg=30, per=9))
    for i in range(11):
        a = 2 * math.pi * (i + 0.5) / 11; ca, sa = math.cos(a), math.sin(a); r = lambda R, y: (225 + R * ca * 1.12, y); dd = lambda R: R * sa * Q * 0.92; lock(b, f"petal{i}", [r(30, 262), r(47, 290), r(60 + 4 * (i % 2), 316 + 8 * (i % 3))], [20, 19, 1], [dd(30), dd(47), dd(60)], "body", flat=0.5)
    lock(b, "scut", [(250, 254), (272, 236), (268, 214)], [15, 17, 1], (-0.05, -0.06, -0.06), "body")
    # the legs, crossed
    A("legL", tube([at(206, 282, 0.012), at(204, 328, 0.03), at(222, 380, 0.045), at(232, 428, 0.05), at(230, 474, 0.05)], [27 * Q, 24 * Q, 17.5 * Q, 14.5 * Q, 14.5 * Q], seg=24, per=9), "legL", DARK); A("legR", tube([at(248, 282, -0.006), at(250, 332, -0.004), at(248, 384, 0.0), at(258, 430, -0.01), at(258, 474, -0.016)], [27 * Q, 24 * Q, 16.5 * Q, 13 * Q, 13.5 * Q], seg=24, per=9), "legR", DARK)
    A("footL", tube([at(228, 484, 0.054), at(214, 492, 0.074)], [19 * Q, 17 * Q], seg=22), "legL", DARK); A("footR", tube([at(260, 482, -0.014), at(264, 490, 0.006)], [17 * Q, 15.5 * Q], seg=20), "legR", DARK)
    for t, L in (("L", ((202, 498, 0.084), (212, 500, 0.094), (224, 499, 0.092))), ("R", ((256, 498, 0.014), (266, 498, 0.016), (275, 495, 0.008)))):
        for i, p in enumerate(L):
            A(f"toe{t}{i}", ell(at(*p), (7.5 * Q, 8 * Q, 7 * Q)), "leg" + t, DARK)
    # the arms: thin at the shoulder, great soft cuffs of forearms
    A("armL", tube([at(214, 172, 0.02), at(184, 190, 0.034), at(154, 204, 0.046), at(124, 212, 0.056), at(104, 214, 0.06)], [14 * Q, 14 * Q, 20 * Q, 21 * Q, 14 * Q], seg=22, per=9), "armL"); A("armR", tube([at(262, 170, 0.0), at(292, 186, 0.014), at(322, 198, 0.03), at(352, 200, 0.04), at(376, 192, 0.046)], [15 * Q, 16 * Q, 23 * Q, 27 * Q, 19 * Q], seg=24, per=9), "armR")
    HN = (("L", "armL", (100, 212, 0.064), [((94, 200), (92, 188), 0.07), ((84, 204), (76, 197), 0.08), ((82, 214), (74, 214), 0.088), ((88, 222), (84, 228), 0.086)], (102, 211, 0.086), 8), ("R", "armR", (382, 188, 0.05), [((392, 174), (396, 158), 0.052), ((398, 182), (406, 168), 0.066), ((398, 192), (404, 186), 0.08), ((388, 200), (384, 206), 0.09)], (370, 188, 0.092), 9.5))
    for t, bn, p, FG, pd, r in HN:
        A("palm" + t, ell(at(*p), (r * 1.7 * Q, r * 1.5 * Q, r * 1.6 * Q), sub=4), bn)
        for i, (m, e, dd) in enumerate(FG):
            A(f"fing{t}{i}", tube([at(*p), at(*m, dd - 0.003), at(*e, dd)], [r * 0.9 * Q, r * Q, r * 0.85 * Q], seg=14, per=7), bn); v = np.array(e) - np.array(m); v = v / np.linalg.norm(v); k.add(f"claw{t}{i}", outward(tube([at(*(np.array(e) - v * 1), dd + 0.002), at(*(np.array(e) + v * r * 0.9), dd + 0.004), at(*(np.array(e) + v * r * 1.7), dd + 0.002)], [r * 0.8 * Q, r * 0.6 * Q, 0.6 * Q], seg=14, per=5)), INK, bn, fuse=False, surface="shell")
        k.add("pad" + t, outward(ell(at(*pd), (r * 1.2 * Q, 5 * Q, r * 1.05 * Q), rot=(0, 0, 31))), PINK, bn, fuse=False, surface="skin")
    # the cloak of leaves, dark at the hem
    CL = [(196, 196), (186, 222), (164, 246), (150, 280), (116, 308), (112, 330), (128, 360), (98, 370), (74, 354), (68, 334), (88, 318), (64, 304), (56, 272), (84, 280), (98, 262), (92, 240), (118, 244), (142, 226), (166, 202)]; CR = [(262, 172), (284, 182), (320, 214), (352, 230), (380, 226), (408, 200), (420, 236), (456, 256), (438, 280), (398, 286), (408, 326), (374, 352), (344, 358), (354, 336), (340, 300), (308, 262), (278, 226), (262, 196)]; BK = [(216, 164), (272, 164), (296, 214), (322, 280), (330, 340), (300, 322), (280, 352), (254, 326), (228, 356), (208, 324), (178, 342), (182, 288), (196, 220)]
    for n_, O, bn, d, sh in (("cloakL", CL, "armL", -0.005, (-3, 7)), ("cloakR", CR, "armR", -0.03, (4, 8)), ("cloakB", BK, "body", -0.092, (0, 8))):
        O = [tuple(p[:2]) for p in C.spline([(*p, 0) for p in O], per=4, closed=True)] if bn != "body" else O; pad(b, B, n_, O, d, GREEN, bn, thick=0.016); pad(b, B, n_ + "hem", [(x + sh[0], y + sh[1] * smoothstep(min(p[1] for p in O) + 30, max(p[1] for p in O) - 20, float(y))) for x, y in O], d - 0.011 if bn != "body" else d + 0.004, DARKDK, bn, thick=0.013)
    # the vest and the ruff
    for i, (L, R, d) in enumerate((([(212, 158), (196, 184), (206, 222)], [13, 13, 1], (0.03, 0.044, 0.046)), ([(236, 158), (224, 184), (232, 220)], [12, 11, 1], (0.046, 0.054, 0.05)), ([(256, 158), (246, 180), (236, 212)], [13, 11, 1], (0.034, 0.046, 0.05)), ([(262, 160), (276, 184), (278, 214)], [13, 12, 1], (-0.014, -0.02, -0.02)))):
        lock(b, f"vest{i}", L, R, d, "body", DARK, DARKDK, 0.45)
    for i in range(9):
        a = 2 * math.pi * i / 9 + 0.2; k.add(f"ruff{i}", outward(ell(at(235 + 36 * math.cos(a), 148 - 5 * math.cos(a), 0.012 + 36 * Q * math.sin(a)), (20 * Q, 19 * Q, (12 + 2 * (i % 2)) * Q), sub=4)), (PINK, "#CC4478")[i % 2], "body", fuse=False, surface="leaf")
    A("ruffin", ell(at(235, 148, 0.012), (30 * Q, 28 * Q, 12 * Q)), c=PINKDK)
    # the head, the mask and the ears that grow out of it
    A("skull", ell(at(240, 98, 0.016), (45 * Q, 41 * Q, 39 * Q), sub=5), "head"); A("snout", tube([at(224, 114, 0.036), at(210, 116, 0.05)], [21 * Q, 11 * Q], seg=22), "head"); A("earL", tube([at(214, 84, 0.034), at(204, 58, 0.028), at(203, 28, 0.02)], [22 * Q, 13 * Q, 1.5 * Q], seg=22, per=9), "head", DARK); A("earR", tube([at(254, 84, 0.01), at(274, 54, 0.0), at(306, 4, -0.012)], [33 * Q, 22 * Q, 1.5 * Q], seg=24, per=9), "head", DARK)
    for i, (L, R, d) in enumerate((([(262, 78), (288, 66), (314, 78)], [20, 14, 1], (-0.03, -0.035, -0.036)), ([(268, 88), (290, 100), (286, 142)], [22, 18, 3], (-0.02, -0.016, 0.0)), ([(260, 92), (276, 116), (264, 150)], [22, 18, 4], (-0.045, -0.05, -0.05)), ([(228, 94), (232, 122), (226, 150)], [22, 18, 4], (-0.045, -0.055, -0.056)), ([(202, 98), (190, 118), (196, 142)], [14, 12, 2], (-0.01, -0.012, -0.004)), ([(240, 76), (252, 62), (270, 56)], [18, 12, 1], -0.05))):
        lock(b, f"hair{i}", L, R, d, "head", flat=0.7)
    # its flower, afloat
    fl = (366, 66, 0.03); b.add("bud", outward(ell(at(364, 76, 0.03), (23 * Q, 22 * Q, 20 * Q), sub=5)), GREEN, "armR", fuse=False, surface="leaf")
    for i in range(5):
        a = 2 * math.pi * i / 5; lock(b, f"sepal{i}", [(364 + 9 * math.cos(a), 95), (364 + 22 * math.cos(a), 84), (364 + 19 * math.cos(a), 62)], [9, 9, 1], [0.03 + v * Q * math.sin(a) for v in (9, 21, 19)], "armR", DARK, DARKDK, 0.35, "leaf")
    for i in range(6):
        a = 2 * math.pi * i / 6 + 0.3; k.add(f"bloom{i}", outward(tube([at(368 + 5 * math.cos(a), 58, 0.03 + 5 * Q * math.sin(a)), at(368 + 17 * math.cos(a), 48 - 4 * math.sin(a), 0.03 + 17 * Q * math.sin(a)), at(370 + 27 * math.cos(a), 44 - 4 * math.sin(a), 0.03 + 26 * Q * math.sin(a))], [7 * Q, 9.5 * Q, 9 * Q], seg=16, per=7)), PINKLT if i % 2 else PINK, "armR", fuse=False, surface="leaf")
    # what is painted
    X = lambda P: B.back(P)[0]; dep = lambda P: P @ N; poly = lambda O, front=0.0, soft=1.2: (lambda P: smoothstep(soft, -soft, U.apart(X(P), O)) * (P @ N > front))
    b.paint(poly([(180, 40), (186, 104), (197, 110), (211, 106), (224, 104), (244, 114), (268, 126), (280, 104), (296, 60), (320, -10), (180, -10)], 0.012), DARK, on=["skull", "snout"]); b.paint(lambda P: smoothstep(93, 87, X(P)[:, 1]) * (X(P)[:, 0] > 176) * (X(P)[:, 0] < 322), DARK)
    for O in ([(236, 68), (245, 88), (235, 110), (225, 90)], [(202, 70), (209, 88), (200, 108), (194, 88)]):
        b.paint(poly(O, 0.02, 1.0), GREEN, on=["skull", "snout", "earL", "earR"])
    b.paint(lambda P: 0.5 * smoothstep(0.0, -0.06, dep(P)), SHADE, on=["body", "arm"]); b.paint(lambda P: 0.55 * np.exp(-((X(P)[:, 0] - 200) / 5) ** 2 - ((X(P)[:, 1] - 336) / 34) ** 2), DARKLT, on=["legL"]); b.paint(lambda P: 0.55 * smoothstep(0.03, -0.03, dep(P)), DARKDK, on=["leg", "earR"])
    k.add("nose", outward(ell(at(204, 109, 0.058), (5.5 * Q, 5 * Q, 4 * Q))), PINK, "head", fuse=False, surface="skin")
    tree = b.skin(0.0056, 4); Z = sibling("zekrom"); Z.B, Z.Q, Z.at = B, Q, at; Z.seams(k, tree, [[(206, 121), (212, 124), (217, 120), (223, 125), (232, 122)]], 0.0, "head", 0.0013)
    ob = b.build(voxel=0.0056, smooth=4, band=0.004, wband=0.03)
    for t in ("armR", "armL", "legR", "legL"):
        C.share(ob, t, "body", 0.85)
    EYE = [(-1.0, -0.35), (-0.4, 0.2), (0.4, 0.55), (1.0, 0.7), (0.7, 0.0), (0.0, -0.6), (-0.7, -0.7)]
    def look(u, v):
        c = np.tile(srgb("#F6EEF0"), (len(u), 1)); q = np.hypot((u + 0.12) / 0.42, (v + 0.04) / 0.66); c[q < 1] = srgb("#DC4A80"); c[q < 0.45] = srgb(INK); return c
    L_.eyes(b, k, B, [(at(234, 96, 0.03), N * 0.98 + E * 0.05), (at(201, 98, 0.03), N * 0.86 - E * 0.5)], (0.021, 0.0125), EYE, look, GREENLT, rimwide=1.2, cut=(0.12, 0.5), shut=1.0, lw=0.24); k.export(out)


if __name__ == "__main__":
    meowscarada(*args())
