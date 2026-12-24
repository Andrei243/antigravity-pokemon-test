# Zekrom (No. 644) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/zekrom.py -- <the export's Zekrom.glb> <out.glb>
# From its two pictures: a black dragon of thunder built like an engine. A small helmeted head with a red eye and a crest
# that streams back to a blue spark; a deep chest over a narrow waist, a black plate down the belly; black balls at the
# shoulders, a great fist whose arm carries blades, wings of three broad blades behind; a wide braced stance on a clawed
# foot; and the dynamo of a tail, a ringed drum with a cone behind. Laid out in the picture's pixels on lugia.py's Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, torus, slab, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, painted = L_.U, L_.C, L_.D, L_.g, L_.painted
GREY, LIGHT, DARK, BLACK, SEAM, CLAW, SPARK, INK = "#565C68", "#737A88", "#3B404A", "#1E2127", "#15171C", "#8A909C", "#45C8F0", "#0E0F12"
B = U.Board(240, 552, 0.0014, 0.0); Q = B.q; at = B.at


def plate(k, name, O, d, bone, thick=0.013, colour=GREY, rim=DARK):
    """A hard blade of the wings from its outline in pixels, its edge a darker step."""
    c = np.mean(O, 0); P = [((x - c[0]) * Q, (c[1] - y) * Q) for x, y in O]; k.add(name + "e", slab(P, at(c[0], c[1], d), B.E, (0, 0, 1), thick), rim, bone, fuse=False, surface="metal")
    I = [(x * 0.9, y * 0.9) for x, y in P]; k.add(name, slab(I, at(c[0], c[1], d), B.E, (0, 0, 1), thick * 1.6), colour, bone, fuse=False, surface="metal")


def seams(k, tree, lines, d, bone, r=0.0024):
    """Joints between the plates of the hide, thin black cords cast on it from the front."""
    for i, l in enumerate(lines):
        S = np.array(C.spline([(*p, 0) for p in l], per=8))[:, :2]; L = [tree.ray_cast(Vector(at(x, y, 0.8)), Vector(-B.N))[0] for x, y in S]; L = [np.array(p) for p in L if p is not None]; n = len(L)
        k.add(f"seam{bone}{i}", outward(tube(L, [r * min(1, 0.3 + 4 * min(j, n - 1 - j) / n) for j in range(n)], seg=8, per=1)), SEAM, bone, fuse=False)


def zekrom(src, out):
    k = Kit(src, coat="metal"); b = g.Bird(k); A = lambda n, s, bone="body", c=GREY: b.add(n, s, c, bone)
    A("hips", tube([at(256, 420, 0.01), at(252, 372, 0.015), at(240, 318, 0.015), at(236, 268, 0.01)], [58 * Q, 66 * Q, 44 * Q, 56 * Q], seg=34, per=8)); A("chest", ell(at(240, 246, 0.0), (72 * Q, 58 * Q, 48 * Q), sub=5)); A("neck", tube([at(232, 224, 0.01), at(208, 190, 0.03), at(192, 160, 0.04)], [38 * Q, 27 * Q, 26 * Q], seg=26, per=8))
    # the head: a blunt helmet, a black jaw, the crest that streams back to a spark
    A("skull", ell(at(184, 142, 0.05), (37 * Q, 33 * Q, 28 * Q), sub=5)); A("snout", tube([at(178, 148, 0.055), at(158, 154, 0.065), at(146, 158, 0.07)], [26 * Q, 20 * Q, 10 * Q], seg=22, per=6)); A("jaw", tube([at(190, 170, 0.05), at(170, 172, 0.06), at(152, 170, 0.07)], [20 * Q, 17 * Q, 9 * Q], seg=20, per=6), c=BLACK)
    A("crest", B.flat(tube([at(164, 124, 0.05), at(196, 116, 0.045), at(232, 124, 0.03), at(262, 138, 0.02), at(286, 132, 0.015)], [11 * Q, 21 * Q, 18 * Q, 11 * Q, 6 * Q], seg=20, per=8), 0.035, 0.8)); k.add("spark", outward(tube([at(280, 134, 0.016), at(294, 134, 0.012), at(309, 139, 0.01)], [6.5 * Q, 5 * Q, 0.6 * Q], seg=14, per=6)), SPARK, "body", fuse=False, glow=SPARK)
    # the legs: the near one planted on its great foot, the far one braced out
    A("thighR", tube([at(288, 372, 0.06), at(308, 410, 0.08), at(326, 446, 0.085)], [52 * Q, 50 * Q, 34 * Q], seg=26, per=8), "legR"); A("shankR", tube([at(324, 442, 0.085), at(342, 484, 0.09), at(350, 516, 0.095)], [32 * Q, 34 * Q, 46 * Q], seg=26, per=8), "legR"); A("kneeR", ell(at(300, 414, 0.118), (30 * Q, 24 * Q, 40 * Q), rot=(0, 18, 0)), "legR", BLACK)
    A("thighL", tube([at(218, 384, -0.02), at(176, 398, -0.02), at(136, 416, -0.01)], [48 * Q, 40 * Q, 25 * Q], seg=24, per=8), "legL"); A("shankL", tube([at(138, 414, -0.01), at(160, 446, -0.015), at(164, 474, -0.015)], [24 * Q, 19 * Q, 21 * Q], seg=22, per=8), "legL"); A("footL", tube([at(178, 470, -0.03), at(146, 480, 0.0), at(122, 486, 0.015)], [16 * Q, 15 * Q, 8 * Q], seg=18), "legL", BLACK); A("kneeL", ell(at(130, 414, 0.005), (17 * Q, 17 * Q, 19 * Q)), "legL", BLACK)
    for i, (x, d) in enumerate(((314, 0.14), (350, 0.158), (388, 0.128))):
        k.add(f"claw{i}", outward(tube([at(x + 6 * (1 - i), 498, d - 0.03), at(x, 516, d), at(x - 3, 538, d + 0.008), at(x - 5, 550, d + 0.004)], [13 * Q, 17 * Q, 13 * Q, 3 * Q], seg=18, per=6)), CLAW, "legR", fuse=False, surface="metal")
    # the arms: balls at the shoulders, the great fist with its blades, the open hand
    k.add("ballR", ell(at(270, 206, 0.075), (27 * Q, 25 * Q, 24 * Q), sub=4), BLACK, "armR", fuse=False, surface="metal"); A("upperR", tube([at(266, 224, 0.05), at(296, 236, 0.075), at(316, 250, 0.085)], [28 * Q, 21 * Q, 20 * Q], seg=20, per=6), "armR"); A("foreR", tube([at(318, 262, 0.085), at(336, 258, 0.1), at(350, 244, 0.11)], [28 * Q, 37 * Q, 33 * Q], seg=26, per=8), "armR"); k.add("fist", ell(at(344, 240, 0.15), (22 * Q, 20 * Q, 30 * Q), sub=4), BLACK, "armR", fuse=False, surface="metal")
    plate(k, "blade0", [(352, 206), (428, 210), (426, 256), (366, 254)], 0.075, "armR"); plate(k, "blade1", [(356, 262), (398, 268), (424, 318), (384, 334)], 0.07, "armR"); plate(k, "blade2", [(328, 274), (362, 278), (366, 332), (340, 330)], 0.082, "armR")
    k.add("ballL", ell(at(196, 224, 0.055), (17 * Q, 17 * Q, 18 * Q), sub=4), BLACK, "armL", fuse=False, surface="metal"); A("upperL", tube([at(204, 240, 0.03), at(182, 270, 0.045), at(160, 302, 0.055)], [24 * Q, 17 * Q, 18 * Q], seg=18, per=6), "armL"); A("foreL", tube([at(164, 298, 0.055), at(136, 324, 0.075), at(112, 342, 0.085)], [19 * Q, 25 * Q, 18 * Q], seg=20, per=8), "armL")
    for i, (x, y, d) in enumerate(((82, 340, 0.09), (84, 362, 0.105), (108, 368, 0.115))):
        k.add(f"finger{i}", outward(tube([at(114, 342, 0.085), at((114 + x) / 2, (342 + y) / 2 - 2, d - 0.004), at(x, y, d)], [11 * Q, 9 * Q, 2 * Q], seg=14, per=6)), BLACK, "armL", fuse=False, surface="metal")
    # the wings: three broad blades each from one root
    A("rootR", tube([at(284, 206, 0.0), at(310, 186, -0.02), at(322, 170, -0.03)], [24 * Q, 20 * Q, 17 * Q], seg=18), "wingR")
    for i, O in enumerate(([(296, 128), (330, 88), (386, 50), (482, 18), (470, 56), (396, 92), (340, 140), (318, 176)], [(334, 122), (398, 88), (472, 78), (458, 114), (396, 132), (342, 164), (320, 178)], [(330, 156), (392, 130), (448, 146), (438, 168), (372, 174), (322, 182)])):
        plate(k, f"wing{i}", O, -0.035 - 0.012 * i, "wingR", 0.013, GREY if i % 2 == 0 else LIGHT)
    for i, O in enumerate(([(126, 214), (170, 196), (196, 212), (196, 238), (160, 226)], [(134, 238), (168, 224), (196, 236), (190, 262), (160, 250)])):
        plate(k, f"far{i}", O, -0.06 - 0.01 * i, "wingL", 0.012)
    # the dynamo: a drum of rings that faces us, a dark well in it and a cone behind
    o, ax = np.array(at(330, 352, -0.075)), unit(*(B.N * 0.62 - B.E * 0.72 + np.array([0, 0, 0.06]))); r0 = 92 * Q; A("tailroot", tube([at(262, 380, -0.02), at(300, 366, -0.05)], [40 * Q, 48 * Q], seg=20), "tail")
    k.add("drum", outward(tube([o - ax * 62 * Q, o - ax * 40 * Q, o + ax * 6 * Q, o + ax * 30 * Q], [56 * Q, 86 * Q, 92 * Q, 72 * Q], seg=44, per=8)), DARK, "tail", fuse=False, surface="metal")
    for i, (t, r, w, c) in enumerate(((-44, 88, 9, GREY), (-12, 95, 10, LIGHT), (18, 87, 9, GREY), (34, 60, 5.5, "#2A241F"), (37, 45, 5, SEAM), (39, 30, 5, "#2A241F"), (40, 15, 5, SEAM))):
        k.add(f"coil{i}", torus(o + ax * t * Q, ax, r * Q, w * Q, seg=60, rseg=12), c, "tail", fuse=False, surface="metal")
    k.add("cone", outward(tube([o - ax * 58 * Q, o - ax * 92 * Q, o - ax * 120 * Q, o - ax * 150 * Q], [48 * Q, 40 * Q, 22 * Q, 1.5 * Q], seg=30, per=6)), BLACK, "tail", fuse=False, surface="metal")
    X = lambda P: B.back(P)[0]; hide = ["hips", "chest", "neck", "skull", "snout", "crest", "thigh", "shank", "upper", "fore", "root", "tailroot"]; b.paint(lambda P: 0.7 * smoothstep(0.02, -0.1, P @ B.N), DARK, on=hide); b.paint(lambda P: 0.55 * np.exp(-((X(P)[:, 0] - 222) / 34) ** 2 - ((X(P)[:, 1] - 236) / 26) ** 2) * (P @ B.N > 0.02), LIGHT, on=["chest", "neck"]); b.paint(lambda P: 0.5 * np.exp(-((X(P)[:, 0] - 262) / 22) ** 2 - ((X(P)[:, 1] - 380) / 40) ** 2) * (P @ B.N > 0.03), LIGHT, on=["hips", "thigh"])
    b.paint(painted(B, [(204, 266), (240, 268), (250, 300), (238, 330), (218, 330), (208, 300)], ease=False), BLACK, on=["hips", "chest"]); b.paint(lambda P: smoothstep(486, 494, X(P)[:, 1]) * (X(P)[:, 0] > 290), BLACK, on=["shank"]); b.paint(painted(B, [(150, 128), (172, 122), (190, 132), (184, 146), (158, 144)]), DARK, on=["skull", "snout"])
    tree = b.skin(0.0068, 4); seams(k, tree, [[(222, 334), (212, 372), (222, 414)], [(236, 334), (238, 372), (240, 420)], [(250, 330), (268, 366), (270, 412)], [(200, 258), (226, 262), (252, 258), (282, 246)], [(214, 204), (226, 222), (232, 244)], [(288, 340), (276, 356), (268, 380)]], 0, "body"); seams(k, tree, [[(330, 442), (346, 462), (376, 474)]], 0, "legR"); seams(k, tree, [[(318, 250), (334, 264), (340, 284)]], 0, "armR")
    ob = b.build(voxel=0.0066, smooth=4, band=0.004, wband=0.035)
    for t in "LR":
        C.share(ob, "wing" + t, "body", 0.4)
    C.share(ob, "armR", "body", 0.75); C.share(ob, "armL", "body", 0.8); C.share(ob, "tail", "body", 0.5); EYE = [(-1.0, -0.5), (-0.3, 0.1), (0.45, 0.55), (1.0, 0.8), (0.9, 0.0), (0.4, -0.55), (-0.4, -0.8)]
    def look(u, v):
        c = np.tile(srgb("#D8303C"), (len(u), 1)); q = np.hypot((u - 0.04) / 0.32, (v + 0.08) / 0.5); c[q < 1] = srgb("#F6EDEE"); c[np.hypot((u - 0.02) / 0.14, (v + 0.08) / 0.26) < 1] = srgb(INK); return c
    L_.eyes(b, k, B, [(at(172, 140, 0.05), B.N * s - B.E * 0.4 + np.array([0, 0, 0.14])) for s in (1, -1)], (0.0245, 0.0155), EYE, look, DARK, rimwide=1.22, cut=(0.12, 0.5), shut=1.0, lw=0.24); k.export(out)


if __name__ == "__main__":
    zekrom(*args())
