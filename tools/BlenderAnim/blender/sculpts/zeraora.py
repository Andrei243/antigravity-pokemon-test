# Zeraora (No. 807) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/zeraora.py -- <the export's Zeraora.glb> <out.glb>
# From its two pictures: a cat of lightning in full charge, one knee driven up and one fist drawn back. Thin black limbs in
# great yellow gauntlets and greaves marked with black bolts, a yellow ruff with a blue one inside it, a snarling dark
# face under a blue blade of a crest, whiskers like sparks; and a long yellow streamer flying from the shoulder that
# tears into points. Laid out in the picture's pixels on latias.py's foreshortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, slab, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, painted = L_.U, L_.C, L_.D, L_.g, L_.painted; squash = sibling("hydreigon").squash; Z = sibling("zekrom")
YELLOW, YELLOWLT, YELLOWDK, BLACK, BLACKLT, BLUE, BLUEDK, WHITE, MOUTH, TONGUE, INK = "#F2CC34", "#FBE580", "#BE941C", "#45444E", "#66656F", "#5BBCE4", "#3488B8", "#F4F4F4", "#B0402E", "#EE9A5A", "#1C1B20"
B = L_.Short(282, 500, 0.0016, 0.86); Q = B.q; at = B.at
Z.B, Z.Q, Z.at = B, Q, at


def lock(k, name, L, R, d, bone, base=YELLOW, end=None, flat=0.6, cut=0.5, surface="fur"):
    """A tuft or a streamer: a tube along places of the picture to a point, shaded under, easing to another colour."""
    sibling("hydreigon").B = B; P = [at(x, y, e) for (x, y), e in zip(L, d if hasattr(d, "__len__") else [d] * len(L))]; V, F = outward(squash(tube(P, [r * Q for r in R], seg=18, per=8), P, flat)); S = np.array(C.spline(P, per=16)); i = np.argmin(((V[:, None] - S[None]) ** 2).sum(2), 1); t = i / (len(S) - 1); o = V - S[i]; o = o / np.maximum(1e-9, np.linalg.norm(o, axis=1))[:, None]; c = np.tile(srgb(base), (len(V), 1))
    if end:
        c = c + (srgb(end) - c) * smoothstep(cut - 0.3, cut + 0.3, t)[:, None]
    k.bird.add(name, (V, F), None, bone, tint=c * (1 - 0.22 * smoothstep(0.1, -0.9, o @ unit(*(B.N * 0.5 + np.array([0, 0, 0.85])))))[:, None], fuse=False, surface=surface)


def bolt(k, name, O, d, bone, colour=BLUE, thick=0.007):
    """A spark: a flat jagged plate from its outline in pixels."""
    c = np.mean(O, 0); k.add(name, slab([((x - c[0]) * Q, (c[1] - y) * Q) for x, y in O], at(c[0], c[1], d), B.E, (0, 0, 1), thick), colour, bone, fuse=False, glow=None, surface="shell")


def zeraora(src, out):
    k = Kit(src, coat="fur"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=BLACK: b.add(n, s, c, bone)
    # the lean trunk and the yellow hips
    A("trunk", tube([at(222, 204, 0.0), at(236, 236, 0.0), at(254, 270, 0.0), at(268, 294, 0.0)], [35 * Q, 31 * Q, 27 * Q, 31 * Q], seg=28, per=8)); A("hips", tube([at(262, 290, 0.0), at(278, 312, 0.0)], [34 * Q, 33 * Q], seg=26), c=YELLOW)
    # the legs: the near one thrust back and down, the far one with its knee up
    A("legR", tube([at(280, 306, 0.02), at(306, 340, 0.045), at(326, 374, 0.055), at(338, 396, 0.055)], [36 * Q, 37 * Q, 30 * Q, 23 * Q], seg=26, per=8), "legR", YELLOW); A("shinR", tube([at(338, 394, 0.055), at(348, 432, 0.055), at(352, 462, 0.06)], [15 * Q, 14 * Q, 19 * Q], seg=20, per=8), "legR")
    A("legL", tube([at(256, 304, 0.0), at(204, 298, 0.035), at(158, 304, 0.055)], [35 * Q, 34 * Q, 32 * Q], seg=26, per=8), "legL", YELLOW); A("legL2", tube([at(156, 306, 0.055), at(180, 328, 0.05), at(210, 338, 0.04)], [31 * Q, 27 * Q, 21 * Q], seg=24, per=8), "legL", YELLOW); A("shinL", tube([at(208, 338, 0.04), at(226, 372, 0.03), at(232, 400, 0.032)], [15 * Q, 14 * Q, 18 * Q], seg=20, per=8), "legL")
    for n, h, d, T in (("legR", (354, 468), 0.062, ((-14, 14), (0, 20), (15, 15))), ("legL", (234, 406), 0.034, ((-15, 9), (-1, 14), (13, 10)))):
        for i, (x, y) in enumerate(T):
            p = np.array(at(h[0] + x * 0.7, h[1] + y * 0.5, d + 0.012)); e = np.array(at(h[0] + x * 1.05, h[1] + y + 6, d + 0.026)); A(f"toe{n}{i}", ell(p, (8.5 * Q, 9.5 * Q, 10 * Q)), n); k.add(f"claw{n}{i}", outward(tube([p, (p + e) / 2 + (0, 0, 0.002), e], [6 * Q, 5 * Q, 0.6 * Q], seg=12, per=5)), WHITE, n, fuse=False, surface="shell")
    for i, (p, q, d, bn) in enumerate((((322, 392), (312, 416), 0.075, "legR"), ((336, 398), (334, 424), 0.08, "legR"), ((350, 394), (358, 418), 0.07, "legR"), ((358, 384), (374, 402), 0.055, "legR"), ((190, 344), (182, 366), 0.062, "legL"), ((204, 350), (202, 370), 0.062, "legL"), ((218, 344), (228, 362), 0.05, "legL"))):
        lock(k, f"cuff{i}", [p, ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2), q], [12, 9, 0.8], d, bn)
    # the arms: thin black, the gauntlets, the fists
    A("armR", tube([at(242, 182, 0.03), at(272, 168, 0.055), at(300, 160, 0.065)], [14 * Q, 11 * Q, 11 * Q], seg=18, per=8), "armR"); A("gauntR", tube([at(284, 158, 0.062), at(326, 158, 0.075), at(372, 168, 0.085), at(400, 178, 0.09)], [17 * Q, 28 * Q, 31 * Q, 27 * Q], seg=26, per=8), "armR", YELLOW); lock(k, "cuffR", [(306, 146), (282, 142), (262, 138)], [18, 13, 0.8], 0.072, "armR"); lock(k, "cuffR2", [(304, 168), (282, 170), (264, 176)], [15, 10, 0.8], 0.075, "armR")
    A("armL", tube([at(196, 206, -0.015), at(156, 230, -0.01), at(122, 252, 0.0)], [13 * Q, 10 * Q, 10 * Q], seg=18, per=8), "armL"); A("gauntL", tube([at(116, 252, 0.0), at(94, 284, 0.01), at(74, 308, 0.015)], [16 * Q, 26 * Q, 27 * Q], seg=26, per=8), "armL", YELLOW); lock(k, "cuffL", [(108, 268), (120, 250), (132, 232)], [15, 11, 0.8], 0.012, "armL"); lock(k, "cuffL2", [(98, 262), (104, 246), (108, 228)], [13, 9, 0.8], -0.004, "armL")
    for n, h, d, T in (("armR", (406, 184), 0.092, ((-6, 18, 0.016), (8, 14, 0.02), (18, 4, 0.016))), ("armL", (64, 318), 0.018, ((-16, 0, 0.012), (-9, 12, 0.022), (5, 15, 0.024)))):
        for i, (x, y, z) in enumerate(T):
            c = np.array(at(h[0] + x, h[1] + y, d + z)); A(f"knuckle{n}{i}", ell(c, (12 * Q, 12 * Q, 12 * Q), sub=4), n, YELLOW); k.add(f"nail{n}{i}", ell(c + B.N * 7 * Q - (0, 0, 9 * Q), (4 * Q, 4 * Q, 6 * Q), sub=3), WHITE, n, fuse=False, surface="shell")
    k.add("padL", ell(at(74, 300, 0.05), (14 * Q, 9 * Q, 12 * Q), sub=4), BLUE, "armL", fuse=False, surface="skin"); k.add("padL2", ell(at(112, 272, 0.018), (8 * Q, 8 * Q, 10 * Q), sub=4), BLUE, "armL", fuse=False, surface="skin")
    # the head: a dark snarling muzzle in a yellow mane, an ear, the blue crest
    A("neck", tube([at(214, 196, 0.0), at(176, 164, 0.015)], [27 * Q, 30 * Q], seg=22)); A("skull", ell(at(154, 144, 0.03), (47 * Q, 43 * Q, 44 * Q), rot=(0, 8, 0), sub=5), "head", YELLOW); A("muzzle", tube([at(146, 164, 0.045), at(120, 172, 0.058), at(104, 170, 0.063)], [29 * Q, 19 * Q, 10 * Q], seg=24, per=8), "head"); A("jaw", tube([at(158, 180, 0.04), at(140, 198, 0.052), at(124, 196, 0.058)], [19 * Q, 14 * Q, 8 * Q], seg=20, per=6), "head")
    b.add("maw", ell(at(134, 184, 0.082), (19 * Q, 15 * Q, 12 * Q), rot=(0, 14, 0)), MOUTH, "head", carve=True); k.add("tongue", ell(at(142, 190, 0.066), (10 * Q, 9 * Q, 7 * Q), rot=(0, 20, 0), sub=3), TONGUE, "head", fuse=False)
    for i, (x, y, s) in enumerate(((120, 178, 1), (136, 174, 1), (128, 194, -1))):
        p = np.array(at(x, y, 0.083)); k.add(f"fang{i}", outward(tube([p + (0, 0, 0.004 * s), p - (0, 0, 5 * Q * s), p - (0, 0, 10 * Q * s)], [3.8 * Q, 2.8 * Q, 0.4 * Q], seg=10)), WHITE, "head", fuse=False, surface="shell")
    for i, (p, q, r, d) in enumerate((((178, 116), (188, 74), 19, 0.05), ((140, 112), (134, 74), 15, -0.012))):
        m = ((p[0] + q[0]) / 2 + 5, (p[1] + q[1]) / 2); A(f"ear{i}", B.flat(tube([at(*p, d), at(*m, d), at(*q, d)], [r * Q, r * 0.92 * Q, 1.2 * Q], seg=18, per=8), d, 0.55), "head", BLACK)
    lock(k, "earin", [(186, 118), (192, 102), (190, 88)], [6, 7, 0.8], 0.063, "head", TONGUE, None, 0.5, surface="skin")
    lock(k, "crest", [(114, 152), (98, 128), (102, 100), (118, 76)], [6, 13, 11, 0.8], [0.062, 0.062, 0.054, 0.046], "head", BLUE, "#8AD4F0", 0.7)
    for i, (L, R, d) in enumerate((([(148, 122), (144, 100), (156, 82)], [20, 13, 0.8], 0.035), ([(134, 128), (124, 108), (126, 90)], [17, 11, 0.8], 0.04), ([(164, 116), (166, 98), (174, 84)], [16, 10, 0.8], 0.028), ([(186, 134), (208, 122), (222, 108)], [18, 12, 0.8], 0.03), ([(192, 148), (216, 146), (238, 138)], [20, 14, 0.8], 0.036), ([(190, 164), (212, 172), (232, 176)], [18, 12, 0.8], 0.04), ([(182, 172), (192, 192), (190, 210)], [17, 12, 0.8], 0.052), ([(116, 138), (98, 144), (84, 158)], [13, 9, 0.8], 0.03), ([(120, 126), (102, 124), (88, 130)], [13, 9, 0.8], 0.02), ([(186, 138), (212, 134), (230, 126)], [17, 11, 0.8], -0.012), ([(184, 160), (208, 164), (226, 162)], [17, 11, 0.8], -0.014))):
        lock(k, f"mane{i}", L, R, d, "head", YELLOW, YELLOWLT if i < 3 else None)
    bolt(k, "sparkR", [(152, 168), (170, 144), (168, 154), (186, 130), (184, 140), (212, 100), (192, 142), (194, 132), (176, 156), (178, 146), (158, 170)], 0.082, "head"); bolt(k, "sparkL", [(104, 176), (90, 184), (92, 176), (74, 164), (86, 180), (84, 186), (98, 190)], 0.04, "head")
    # the ruff: yellow points over a blue one
    for i, (p, q, r, d) in enumerate((((196, 208), (184, 234), 14, 0.05), ((208, 212), (206, 248), 15, 0.056), ((222, 206), (228, 238), 14, 0.056))):
        lock(k, f"blue{i}", [p, ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2), q], [r, r * 0.8, 0.8], d, "body", BLUE, None, 0.4)
    for i, (L, R, d) in enumerate((([(176, 186), (172, 206), (164, 226)], [17, 13, 0.8], 0.045), ([(190, 190), (192, 210), (188, 226)], [19, 14, 0.8], 0.066), ([(206, 190), (212, 208), (212, 226)], [20, 14, 0.8], 0.072), ([(222, 184), (232, 200), (236, 216)], [20, 14, 0.8], 0.068), ([(224, 182), (240, 160), (250, 134)], [23, 17, 0.8], 0.034), ([(230, 186), (256, 178), (276, 186)], [19, 13, 0.8], 0.02), ([(214, 184), (232, 164), (240, 146)], [20, 14, 0.8], -0.03), ([(196, 196), (208, 214), (204, 234)], [18, 13, 0.8], -0.035))):
        lock(k, f"ruff{i}", L, R, d, "body")
    for i in range(8):                                                             # the jagged top of the hips
        a = 2 * math.pi * i / 8; x = 262 + 31 * math.cos(a) * 0.95; d = 31 * Q * math.sin(a); y = 294 - 14 * math.cos(a) * 0; lock(k, f"waist{i}", [(x + 4, y + 8 + 5 * math.cos(a)), (x + 1, y - 8 + 5 * math.cos(a)), (x - 3 + 4 * math.cos(a), y - 27 + 5 * math.cos(a))], [13, 9, 0.8], d, "body", flat=1.0 if abs(math.cos(a)) > 0.8 else 0.6)
    # the streamer from the shoulder, torn at its end
    lock(k, "stream", [(244, 200), (300, 216), (366, 208), (430, 212), (486, 240), (516, 292), (530, 344)], [10, 16, 21, 24, 27, 18, 1], [-0.03, -0.05, -0.065, -0.07, -0.07, -0.066, -0.06], "tail", YELLOW, "#D8A41E", 0.32, 0.65); lock(k, "stream1", [(476, 236), (494, 290), (482, 344), (430, 394)], [24, 26, 19, 1], [-0.068, -0.064, -0.06, -0.055], "tail", "#E6B828", "#D09A18", 0.32); lock(k, "stream2", [(468, 236), (470, 268), (444, 280), (416, 282)], [20, 19, 11, 1], [-0.066, -0.058, -0.052, -0.048], "tail", "#E6B828", "#D09A18", 0.32)
    # colour
    X = lambda P: B.back(P)[0]; b.paint(lambda P: 0.55 * smoothstep(0.0, -0.08, P @ B.N), YELLOWDK, on=["hips", "leg", "gaunt", "skull", "knuckle"]); b.paint(lambda P: 0.55 * np.exp(-((X(P)[:, 1] - 146) / 9) ** 2), YELLOWLT, on=["gauntR"]); b.paint(lambda P: 0.5 * np.exp(-((X(P)[:, 1] - 284) / 9) ** 2), YELLOWLT, on=["legL"]); b.paint(lambda P: 0.5 * np.exp(-((X(P)[:, 1] - 246) / 20) ** 2 - ((X(P)[:, 0] - 236) / 10) ** 2) * (P @ B.N > 0), BLACKLT, on=["trunk"])
    b.paint(painted(B, [(100, 160), (124, 152), (150, 158), (172, 152), (184, 176), (172, 204), (128, 210), (98, 186)]), BLACK, on=["skull", "muzzle", "neck"]); b.paint(lambda P: (P @ B.N < 0.0) * (X(P)[:, 1] > 162) * (X(P)[:, 0] < 170), BLACK, on=["skull"])
    tree = b.skin(0.0062, 4); Z.seams(k, tree, [[(316, 144), (338, 142), (350, 142)], [(350, 142), (358, 166)], [(358, 166), (374, 152)], [(374, 152), (394, 166)]], 0, "armR", 0.0044); Z.seams(k, tree, [[(176, 280), (150, 290)], [(150, 290), (176, 300)], [(176, 300), (160, 316)], [(160, 316), (196, 306)]], 0, "legL", 0.0044); Z.seams(k, tree, [[(292, 344), (314, 352)], [(314, 352), (312, 332)], [(312, 332), (340, 372)], [(292, 344), (322, 388)]], 0, "legR", 0.0044); k.add("nose", ell(at(102, 166, 0.064), (4.5 * Q, 4 * Q, 3.6 * Q), sub=3), INK, "head", fuse=False)
    ob = b.build(voxel=0.0056, smooth=4, band=0.004, wband=0.03)
    for t in ("armR", "armL", "legR", "legL"):
        C.share(ob, t, "body", 0.85)
    EYE = [(-1.0, -0.6), (-0.4, 0.0), (0.3, 0.55), (1.0, 0.95), (0.95, 0.0), (0.5, -0.7), (-0.4, -0.85)]
    def look(u, v):
        c = np.tile(srgb("#F4F6F8"), (len(u), 1)); q = np.hypot((u - 0.02) / 0.44, (v + 0.08) / 0.7); c[q < 1] = srgb("#49A8DC"); c[np.hypot((u - 0.02) / 0.13, (v + 0.08) / 0.46) < 1] = srgb(INK); return c
    L_.eyes(b, k, B, [(at(138, 148, 0.035), B.N - unit(*B.E) * 0.3 + np.array([0, 0, 0.1])), (at(118, 150, 0.03), -B.N * 0.45 - unit(*B.E) * 0.86 + np.array([0, 0, 0.1]))], (0.0245, 0.0195), EYE, look, YELLOW, rimwide=1.18, cut=(0.12, 0.5), shut=1.0, lw=0.24); k.export(out)


if __name__ == "__main__":
    zeraora(*args())
