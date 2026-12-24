# Zarude (No. 893) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/zarude.py -- <the export's Zarude.glb> <out.glb>
# From its two pictures: a black ape crouched to spring. One long arm thrown up with its claws hooked, the other planted
# flat, both wound in green vine; lean and hollow under the ribs, a mask of white round red eyes, a bared white muzzle, a
# crest like two torn ears and a tail with a tuft. The pictures face right and are mirrored. On lugia.py's Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, torus, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g = L_.U, L_.C, L_.D, L_.g; squash = sibling("hydreigon").squash; blade = sibling("eternatus").blade
BLACK, BLACKLT, BLACKDK, BLUE, GREY, VINE, VINEDK, VINELT, WHITE, WHITEDK, INK = "#34373C", "#50545A", "#202226", "#243244", "#74777C", "#74BE34", "#48842A", "#98DC50", "#ECECEC", "#B4B6BA", "#121316"
B = L_.Short(290, 532, 0.0015, 0.96); Q = B.q; MX = lambda X: 580 - X; at = lambda X, Y, d=0.0: B.at(MX(X), Y, d); E, N, UP = -unit(*B.E), B.N, np.array([0, 0, 1.0])


def lock(b, name, L, R, d, bone, colour=BLACK, shade=BLACKDK, flat=0.6, surface="fur"):
    P = [at(x, y, e) for (x, y), e in zip(L, d if hasattr(d, "__len__") else [d] * len(L))]; sibling("hydreigon").B = B; V, F = outward(squash(tube(P, [r * Q for r in R], seg=16, per=7), P, flat)); S = np.array(C.spline(P, per=14)); i = np.argmin(((V[:, None] - S[None]) ** 2).sum(2), 1); o = V - S[i]; o = o / np.maximum(1e-9, np.linalg.norm(o, axis=1))[:, None]; c = srgb(colour) + (srgb(shade) - srgb(colour)) * smoothstep(0.2, -0.9, o @ unit(*(N * 0.5 + UP * 0.8)))[:, None]; b.add(name, (V, F), None, bone, tint=c, fuse=False, surface=surface)


def zarude(src, out, own=None):
    """own(A, b): a form's pieces, laid just before the body is built (Dada's cloak)."""
    k = Kit(src, coat="fur"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=BLACK: b.add(n, s, c, bone)
    # the lean trunk
    A("trunk", tube([at(318, 262, 0.0), at(294, 300, 0.0), at(276, 348, -0.01), at(268, 392, -0.02), at(270, 420, -0.02)], [54 * Q, 62 * Q, 48 * Q, 43 * Q, 46 * Q], seg=30, per=9)); A("nape", tube([at(312, 262, 0.0), at(344, 256, 0.04)], [46 * Q, 40 * Q], seg=24))
    # the legs, folded
    A("legL", tube([at(256, 412, -0.01), at(206, 418, 0.03), at(188, 440, 0.035), at(174, 480, 0.02), at(172, 508, 0.02)], [42 * Q, 39 * Q, 30 * Q, 19 * Q, 17 * Q], seg=24, per=9), "legL"); A("legR", tube([at(288, 412, 0.0), at(336, 420, 0.04), at(344, 440, 0.045), at(316, 470, 0.02), at(300, 494, 0.01)], [40 * Q, 33 * Q, 26 * Q, 18 * Q, 16 * Q], seg=24, per=9), "legR")
    FEET = (("L", "legL", (172, 512), 0.022, [((140, 518), (106, 521), 0.02), ((156, 522), (136, 530), 0.045), ((178, 522), (168, 531), 0.055), ((202, 514), (228, 511), 0.04)]), ("R", "legR", (304, 500), 0.012, [((284, 506), (266, 512), 0.02), ((316, 508), (322, 520), 0.035), ((332, 506), (350, 514), 0.03), ((336, 500), (362, 505), 0.012)]))
    for t, bn, p, d, TO in FEET:
        A("foot" + t, ell(at(*p, d), (22 * Q, 20 * Q, 13 * Q), sub=4), bn, BLUE)
        for i, (m, e, dd) in enumerate(TO):
            A(f"toe{t}{i}", tube([at(*p, d), at(*m, dd), at(*e, dd + 0.006)], [12 * Q, 10 * Q, 6 * Q], seg=14, per=6), bn, BLUE)
    # the arm thrown up
    A("armL", tube([at(286, 262, -0.02), at(236, 246, -0.03), at(176, 238, -0.03), at(146, 226, -0.02), at(120, 180, 0.0), at(106, 134, 0.01)], [40 * Q, 27 * Q, 22 * Q, 24 * Q, 26 * Q, 25 * Q], seg=22, per=9), "armL"); A("palmL", tube([at(104, 128, 0.012), at(106, 96, 0.016), at(108, 68, 0.016)], [29 * Q, 37 * Q, 33 * Q], seg=24, per=8), "armL", BLUE)
    for i, L in enumerate(([(84, 74, 0.02), (74, 48, 0.036), (82, 26, 0.056), (96, 22, 0.076)], [(100, 62, 0.02), (98, 36, 0.038), (110, 14, 0.056), (128, 18, 0.076)], [(120, 62, 0.02), (130, 34, 0.036), (150, 20, 0.052), (166, 32, 0.07)], [(134, 72, 0.02), (156, 50, 0.032), (178, 46, 0.048), (184, 64, 0.066)], [(132, 112, 0.024), (160, 120, 0.034), (182, 106, 0.05), (182, 84, 0.064)])):
        A(f"fingL{i}", tube([at(*p) for p in L], [15 * Q, 12.5 * Q, 10 * Q, 3 * Q], seg=14, per=7), "armL", BLUE)
    # the arm planted
    A("armR", tube([at(344, 290, 0.01), at(384, 306, 0.02), at(404, 344, 0.03), at(408, 400, 0.04), at(412, 480, 0.05)], [38 * Q, 32 * Q, 24 * Q, 24 * Q, 21 * Q], seg=22, per=9), "armR"); A("palmR", ell(at(414, 506, 0.054), (32 * Q, 30 * Q, 16 * Q), sub=4), "armR", BLUE)
    for i, L in enumerate(([(398, 508, 0.056), (364, 508, 0.06), (330, 514, 0.064)], [(404, 514, 0.07), (384, 520, 0.094), (366, 530, 0.11)], [(416, 514, 0.075), (420, 520, 0.106), (420, 531, 0.126)], [(430, 512, 0.066), (460, 516, 0.088), (482, 528, 0.1)], [(434, 506, 0.054), (470, 510, 0.054), (500, 523, 0.056)])):
        A(f"fingR{i}", tube([at(*p) for p in L], [14 * Q, 11.5 * Q, 4 * Q], seg=14, per=6), "armR", BLUE)
    # the vine wound round both forearms
    for t, bn, P, R, n in (("L", "armL", [at(140, 232, -0.014), at(124, 194, -0.004), at(106, 146, 0.01)], (33, 35, 40), 5), ("R", "armR", [at(404, 384, 0.038), at(410, 432, 0.044), at(414, 484, 0.05)], (33, 33, 32), 5)):
        P = [np.array(p) for p in P]
        for i in range(n):
            f = i / (n - 1) * 2; j = min(int(f), 1); u = f - j; c = P[j] + (P[j + 1] - P[j]) * u; r = (R[j] + (R[j + 1] - R[j]) * u) * Q; ax = unit(*(P[j + 1] - P[j])); th = 13 * Q; tilt = unit(*(ax + E * (0.22 if i % 2 else -0.16) + N * 0.12)); V, F = outward(torus(c, tilt, r - th * 0.72, th, seg=36, rseg=14)); o = V - c; m = smoothstep(-0.2, 0.9, (o / np.linalg.norm(o, axis=1)[:, None]) @ unit(*(N * 0.6 + UP * 0.6 - E * 0.3)))[:, None]; b.add(f"vine{t}{i}", (V, F), None, bn, tint=srgb(VINEDK) * (1 - m) + srgb((VINE, "#69B02E")[i % 2]) * m, fuse=False, surface="leaf")
    for i, (r, tip, d, bn) in enumerate((((112, 140), (106, 104), 0.056, "armL"), ((86, 142), (70, 112), 0.03, "armL"), ((276, 268), (280, 218), 0.036, "body"), ((290, 250), (286, 222), -0.05, "body"))):
        blade(b, f"thorn{i}", at(*r, d), at(*tip, d), 9 * Q, 7 * Q, E, bn, VINELT if i % 2 == 0 else VINE)
    # the head
    A("skull", ell(at(356, 254, 0.066), (46 * Q, 44 * Q, 42 * Q), sub=5), "head"); A("snout", tube([at(368, 268, 0.09), at(378, 278, 0.116), at(382, 284, 0.128)], [27 * Q, 20 * Q, 14 * Q], seg=22, per=8), "head", WHITE); A("jaw", tube([at(358, 288, 0.08), at(374, 298, 0.108)], [23 * Q, 13 * Q], seg=20), "head")
    for i, (L, R, d) in enumerate((([(338, 232), (312, 200), (294, 166), (277, 132)], [30, 26, 16, 1], (0.05, 0.034, 0.024, 0.018)), ([(328, 236), (300, 220), (276, 208)], [20, 13, 1], (0.04, 0.02, 0.012)), ([(330, 246), (302, 244), (278, 240)], [18, 12, 1], (0.04, 0.018, 0.01)), ([(334, 214), (300, 190), (280, 172)], [17, 12, 1], 0.022), ([(376, 234), (408, 226), (434, 214), (457, 203)], [27, 21, 13, 1], (0.05, 0.034, 0.022, 0.014)), ([(388, 244), (420, 240), (446, 226)], [19, 12, 1], 0.03), ([(390, 254), (416, 256), (438, 248)], [16, 11, 1], 0.034), ([(356, 222), (352, 204), (362, 186)], [20, 13, 1], 0.05))):
        lock(b, f"crest{i}", L, R, d, "head")
    for i, (L, R, d) in enumerate((([(338, 282), (330, 306), (322, 330)], [22, 15, 1], (0.07, 0.076, 0.07)), ([(352, 292), (350, 318), (352, 344)], [20, 14, 1], (0.084, 0.09, 0.082)), ([(368, 298), (374, 320), (384, 340)], [18, 12, 1], (0.09, 0.094, 0.086)), ([(384, 290), (396, 308), (410, 322)], [15, 10, 1], (0.076, 0.076, 0.066)), ([(324, 268), (308, 290), (296, 306)], [18, 12, 1], (0.056, 0.062, 0.062)), ([(390, 276), (412, 288), (430, 294)], [14, 9, 1], 0.05))):
        lock(b, f"beard{i}", L, R, d, "head")
    for i, (L, R, d, bn) in enumerate((([(252, 238), (238, 214), (228, 190)], [16, 11, 1], -0.024, "body"), ([(270, 230), (260, 208), (252, 188)], [16, 11, 1], -0.03, "body"), ([(402, 320), (424, 320), (438, 308)], [13, 9, 1], 0.026, "armR"), ([(412, 336), (430, 342), (444, 336)], [12, 8, 1], 0.026, "armR"), ([(286, 280), (262, 300), (250, 320)], [18, 12, 1], -0.06, "body"))):
        lock(b, f"tuft{i}", L, R, d, bn)
    # the tail
    A("tail", tube([at(*p) for p in ((246, 416, -0.05), (206, 450, -0.066), (160, 466, -0.066), (118, 464, -0.064), (94, 436, -0.06), (96, 400, -0.058), (116, 374, -0.056))], [r * Q for r in (18, 13, 11, 10.5, 10.5, 10, 10)], seg=18, per=9), "tail")
    for i, (L, R) in enumerate((([(108, 386), (116, 364), (112, 340)], [13, 12, 1]), ([(112, 382), (130, 362), (142, 350)], [12, 11, 1]), ([(110, 388), (134, 378), (150, 372)], [11, 9, 1]))):
        lock(b, f"tailtuft{i}", L, R, -0.056, "tail")
    back = lambda P: B.back(P); X = lambda P: np.stack([MX(back(P)[0][:, 0]), back(P)[0][:, 1]], 1); poly = lambda O, front=0.0, soft=1.4: (lambda P: smoothstep(soft, -soft, U.apart(X(P), O)) * (P @ N > front))
    # the hollow breast in grey, with the ribs across it
    b.paint(poly([(236, 276), (262, 268), (292, 282), (308, 300), (330, 318), (318, 352), (304, 384), (290, 420), (276, 404), (262, 420), (248, 418), (238, 386), (240, 356), (228, 316)]), GREY, on=["trunk"])
    for R in ([(232, 290), (252, 296), (276, 316), (278, 324), (250, 308), (232, 302)], [(232, 314), (252, 318), (276, 332), (276, 339), (250, 331), (234, 327)], [(238, 340), (256, 340), (276, 346), (274, 353), (256, 351), (240, 353)], [(332, 316), (312, 316), (290, 324), (290, 331), (312, 327), (330, 330)], [(326, 338), (308, 336), (290, 340), (290, 347), (308, 347), (322, 350)], [(280, 300), (286, 300), (287, 372), (281, 372)]):
        b.paint(poly(R, soft=1.1), BLACK, on=["trunk"])
    b.paint(poly([(82, 74), (106, 66), (132, 74), (136, 104), (126, 146), (98, 148), (84, 128)], 0.02), WHITE, on=["palmL"]); b.paint(lambda P: 0.5 * smoothstep(0.02, -0.07, P @ N), BLACKDK, on=["trunk", "leg", "arm", "nape"]); b.paint(lambda P: 0.45 * np.exp(-((X(P)[:, 0] - 204) / 14) ** 2 - ((X(P)[:, 1] - 408) / 12) ** 2) * (P @ N > 0), BLACKLT, on=["legL"])
    # the white mask round the eyes, down into the muzzle
    b.paint(poly([(318, 222), (346, 226), (368, 246), (378, 252), (384, 244), (402, 240), (412, 246), (402, 266), (392, 282), (376, 274), (362, 274), (338, 264), (324, 246)], 0.03), WHITE, on=["skull", "snout"]); b.paint(lambda P: smoothstep(1.1, 0.9, np.hypot((X(P)[:, 0] - 384) / 7, (X(P)[:, 1] - 270) / 4)) * (P @ N > 0.09), "#54565A", on=["snout"])
    b.paint(poly([(350, 284), (366, 283), (384, 288), (400, 290), (394, 300), (374, 300), (356, 294)], 0.06, 1.2), "#7A2430", on=["snout", "jaw", "skull"])
    for i, (x, y, L, d) in enumerate(((358, 284, 10, 0.118), (371, 286, 7, 0.132), (381, 288, 7, 0.137), (391, 289, 10, 0.13), (364, 298, -8, 0.122), (386, 301, -8, 0.128))):
        blade(b, f"fang{i}", at(x, y, d), at(x, y + L, d + 0.004), 3.6 * Q, 3.2 * Q, E, "head", WHITE)
    if own: own(A, b)
    ob = b.build(voxel=0.0054, smooth=4, band=0.004, wband=0.03); C.share(ob, "tail", "body", 0.6)
    for t in ("armR", "armL", "legR", "legL"):
        C.share(ob, t, "body", 0.85)
    EYE = [(1.0, 0.8), (0.0, 0.62), (-1.0, -0.2), (-0.8, -0.65), (0.1, -0.7), (0.8, -0.1)]
    def look(u, v):
        c = np.tile(srgb("#E03A2A"), (len(u), 1)); q = np.hypot((u + 0.2) / 0.34, (v + 0.08) / 0.46); c[q < 1] = srgb("#9CC43C"); c[q < 0.55] = srgb(INK); return c
    L_.eyes(b, k, B, [(at(343, 245, 0.07), N * 0.94 - E * 0.3), (at(394, 254, 0.07), N * 0.86 + E * 0.5)], (0.0245, 0.0185), EYE, look, WHITE, rimwide=1.18, cut=(0.12, 0.5), shut=1.0, lw=0.24); k.export(out)


if __name__ == "__main__":
    zarude(*args())
