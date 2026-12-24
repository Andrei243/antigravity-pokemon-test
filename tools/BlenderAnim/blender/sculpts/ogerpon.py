# Ogerpon (No. 1017) in the Teal Mask, sculpted again from nothing on the skeleton and clips of the game's own export of
# it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/ogerpon.py -- <the export's Ogerpon.glb> <out.glb>
# From its two pictures: a small ogre skipping in a child's festival coat. A round head in a dark hood with one horn, an
# orange face with a star in each eye; a body like a strawberry with a frill of leaves; great sleeves of a green coat
# that fly out behind, two long dark socks of legs; and held out before it the mask, a grinning tan face under a teal
# crown and a beard of leaves. In the picture's pixels (512) on latias.py's shortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, slab, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad; squash = sibling("hydreigon").squash; blade = sibling("eternatus").blade; leaf = sibling("rillaboom").leaf
GREEN, GREENLT, GREENDK, COAT, COATDK, PALE, HOOD, HOODLT, HOODDK, FACE, FACEDK, YELLOW, TEAL, TEALLT, TEALDK, TAN, TANDK, ICE, WHITE, INK = "#4FA034", "#7CC44E", "#2F6E28", "#3FA868", "#287848", "#A6E2BC", "#403F42", "#5C5B60", "#2A292C", "#EE8A30", "#B8601E", "#F6D83C", "#2F9CA0", "#58C4C4", "#1C6A74", "#D8A678", "#A67A50", "#E2F2F4", "#F6F6F4", "#1A1718"
B = L_.Short(262, 508, 0.0016, 0.85); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def ogerpon(src, out, mask=None):
    """mask: another mask's coat, (coat, its outer cloth, its pale edge, its shade), and what lays the mask itself, for its forms."""
    COAT_, OUT_, PALE_, CUFF_, COATDK_ = (COAT, GREEN, PALE, GREENLT, COATDK) if mask is None else mask[0]
    k = Kit(src, coat="cloth"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=GREEN: b.add(n, s, c, bone); J = lambda n, s, bone="body", c=GREEN, m="cloth": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    # the strawberry of a body, its frill
    A("berry", tube([at(276, 222, 0.0), at(284, 262, 0.0), at(290, 296, 0.0)], [42 * Q, 59 * Q, 55 * Q], seg=36, per=9))
    for i in range(12):
        a = 2 * math.pi * i / 12; ca, sa = math.cos(a), math.sin(a); o = unit(*(E * ca + N * sa)); leaf(b, f"frill{i}", np.array(at(290, 318, 0.0)) + o * 44 * Q, o * 0.75 - UP * 0.7, o + UP * 0.6, 38 * Q, 19 * Q, "body", (GREEN, GREENLT)[i % 2])
    for i in range(10):
        a = 2 * math.pi * (i + 0.5) / 10; ca, sa = math.cos(a), math.sin(a); o = unit(*(E * ca + N * sa)); leaf(b, f"collar{i}", np.array(at(276, 218, 0.004)) + o * 38 * Q, o * 0.6 - UP * 0.8, o + UP * 0.3, 32 * Q, 17 * Q, "body", (GREENLT, GREEN)[i % 2])
    # the legs, one kicked out
    A("legL", tube([at(258, 316, 0.03), at(212, 336, 0.06), at(164, 354, 0.075), at(128, 364, 0.082)], [20 * Q, 16 * Q, 16.5 * Q, 20 * Q], seg=24, per=9), "legL", HOOD); A("legR", tube([at(300, 330, 0.01), at(302, 372, 0.02), at(290, 420, 0.03), at(274, 466, 0.04)], [20 * Q, 17 * Q, 17 * Q, 21 * Q], seg=24, per=9), "legR", HOOD)
    for t, bn, L, r in (("L", "legL", ((106, 344, 0.088), (102, 364, 0.1), (106, 384, 0.088)), 15), ("R", "legR", ((248, 488, 0.05), (266, 494, 0.064), (284, 490, 0.056)), 15)):
        for i, p in enumerate(L):
            A(f"toe{t}{i}", ell(at(*p), (r * Q, r * 1.1 * Q, r * Q), sub=4), bn, HOOD)
    for i, (p, d, bn) in enumerate((((112, 344, 0.105), E * -0.7 + UP * 0.9, "legL"), ((112, 350, 0.108), E * 0.25 + UP * 1, "legL"), ((258, 480, 0.07), E * -1 + UP * 0.25, "legR"), ((264, 480, 0.072), E * 1 - UP * 0.05, "legR"))):
        leaf(b, f"sprig{i}", at(*p), d, N + UP * 0.5, 27 * Q, 8 * Q, bn, GREENLT)
    # the coat: the back of it and the two sleeves that fly
    A("sleeveR", tube([at(326, 210, -0.02), at(366, 206, -0.03), at(404, 200, -0.034)], [44 * Q, 56 * Q, 62 * Q], seg=30, per=9), "armR", COAT_); A("sleeveR2", tube([at(400, 190, -0.034), at(436, 176, -0.034), at(462, 160, -0.032)], [62 * Q, 62 * Q, 42 * Q], seg=30, per=9), "armR", OUT_); A("sleeveR3", tube([at(396, 252, -0.032), at(426, 262, -0.032), at(446, 266, -0.032)], [38 * Q, 36 * Q, 24 * Q], seg=26, per=8), "armR", PALE_); A("coat", tube([at(300, 176, -0.05), at(292, 228, -0.062), at(296, 272, -0.066)], [58 * Q, 62 * Q, 48 * Q], seg=30, per=9), "body", COAT_)
    A("sleeveL", tube([at(238, 230, 0.0), at(204, 252, 0.012), at(178, 268, 0.02)], [30 * Q, 35 * Q, 36 * Q], seg=26, per=9), "armL", COAT_); A("sleeveL2", tube([at(172, 262, 0.02), at(158, 270, 0.024)], [33 * Q, 26 * Q], seg=24), "armL", CUFF_); A("arm", tube([at(196, 244, 0.05), at(172, 220, 0.07), at(154, 196, 0.08)], [13 * Q, 12 * Q, 12 * Q], seg=18, per=8), "armL", HOOD)
    # the head: the hood round the face, one horn, two little ones, the bud on top
    A("hood", ell(at(286, 150, 0.0), (66 * Q, 64 * Q, 66 * Q), sub=5), "head", HOOD); A("drapeL", tube([at(240, 162, 0.03), at(230, 204, 0.052), at(236, 246, 0.06)], [22 * Q, 17 * Q, 5 * Q], seg=20, per=8), "head", HOOD); A("drapeR", tube([at(328, 162, 0.016), at(338, 210, 0.034), at(342, 256, 0.042)], [24 * Q, 20 * Q, 6 * Q], seg=20, per=8), "head", HOOD); A("cape", tube([at(290, 170, -0.045), at(292, 214, -0.08), at(294, 246, -0.09)], [54 * Q, 44 * Q, 12 * Q], seg=26, per=8), "head", HOOD)
    A("face", ell(at(264, 172, 0.052), (45 * Q, 40 * Q, 40 * Q), sub=5), "head", FACE)
    J("horn", tube([at(286, 104, 0.02), at(285, 78, 0.022), at(284, 48, 0.02)], [21 * Q, 13 * Q, 1 * Q], seg=22, per=8), "head", HOODLT, "shell"); J("hornb", tube([at(332, 184, 0.054), at(344, 186, 0.064), at(354, 184, 0.07)], [10 * Q, 7 * Q, 0.8 * Q], seg=18, per=7), "head", HOODLT, "shell"); J("hornc", tube([at(338, 118, 0.02), at(352, 112, 0.022), at(366, 104, 0.022)], [10 * Q, 7 * Q, 0.8 * Q], seg=18, per=7), "head", HOODLT, "shell")
    J("stem", tube([at(270, 92, 0.03), at(258, 72, 0.034), at(252, 56, 0.034)], [6 * Q, 4.5 * Q, 5 * Q], seg=14, per=8), "head", GREEN, "leaf"); J("bud", tube([at(252, 58, 0.034), at(256, 40, 0.034), at(268, 24, 0.034)], [7 * Q, 17 * Q, 8 * Q], seg=22, per=10), "head", GREENLT, "leaf")
    for i, (p, d) in enumerate((((262, 128, 0.1), E * -1 + UP * 0.1), ((266, 128, 0.102), E * 0.9 + UP * 0.05), ((264, 130, 0.106), E * -0.1 - UP * 0.6))):
        leaf(b, f"brow{i}", at(*p), d, N + UP * 0.6, 34 * Q, 11 * Q, "head", GREEN)
    # the mask, held out: the tan face, the teal crown, the beard of leaves
    mb = "armL"; md = 0.13; A2 = lambda n, O, d, c, th, m="shell": pad(b, B, n, O, d, c, mb, thick=th)
    px = lambda O: [((x - B.X0) * Q * B.k, (B.ground - y) * Q) for x, y in O]
    if mask is not None: mask[1](b, J, A2, px, md)
    else:
        FO = [(76, 112), (100, 106), (124, 112), (152, 100), (158, 120), (150, 150), (134, 178), (112, 190), (92, 182), (78, 152)]; A2("mface", FO, md, TAN, 0.05); A2("mback", [(68, 78), (120, 74), (172, 74), (168, 140), (140, 186), (104, 200), (76, 170), (64, 130)], md - 0.026, TEALDK, 0.022)
        J("mbeard", tube([at(84, 186, md), at(78, 206, md + 0.004), at(90, 230, md + 0.004), at(108, 238, md)], [12 * Q, 13 * Q, 9 * Q, 1 * Q], seg=18, per=8), mb, TAN, "shell"); J("mnose", tube([at(110, 128, md + 0.048), at(104, 142, md + 0.064), at(106, 150, md + 0.05)], [6 * Q, 7.5 * Q, 5 * Q], seg=16, per=7), mb, TANDK, "shell")
        CR = [(60, 40), (92, 50), (116, 46), (134, 6), (158, 30), (188, 46), (228, 28), (214, 68), (240, 98), (206, 98), (170, 90), (126, 98), (74, 96), (70, 78), (84, 72)]; A2("crown", CR, md + 0.004, TEAL, 0.05); A2("brim", [(66, 84), (124, 90), (172, 78), (222, 88), (198, 98), (164, 98), (126, 106), (72, 102)], md + 0.012, TEALLT, 0.05)
        S = [(130 + (22 if i % 2 == 0 else 8.5) * math.sin(math.pi * i / 5), 66 - (22 if i % 2 == 0 else 8.5) * math.cos(math.pi * i / 5)) for i in range(10)]; px = lambda O: [((x - B.X0) * Q * B.k, (B.ground - y) * Q) for x, y in O]; b.add("star", slab(px(S), N * (md + 0.054), unit(*B.E), UP, 0.016), ICE, mb, fuse=False, surface="metal")
        for i, (L, r) in enumerate((([(168, 62), (184, 78), (204, 74)], 3.5), ([(96, 66), (84, 84), (90, 98)], 3), ([(160, 84), (176, 94), (196, 88)], 2.5))):
            J(f"curl{i}", tube([at(x, y, md + 0.056) for x, y in L], [r * Q, r * 1.2 * Q, r * 0.5 * Q], seg=10, per=8), mb, TEALLT, "metal")
        for i, (r, tip, w, c) in enumerate((((80, 156), (26, 108), 17, GREEN), ((78, 172), (2, 184), 18, GREENLT), ((82, 182), (30, 248), 19, GREEN), ((92, 188), (88, 236), 14, GREENDK), ((148, 150), (222, 144), 19, GREENLT), ((146, 164), (214, 200), 20, GREEN), ((140, 176), (212, 252), 21, GREENLT), ((132, 184), (140, 246), 18, GREEN), ((150, 142), (206, 122), 15, GREENDK))):
            p, q = np.array(at(*r, md + 0.012 - 0.002 * i)), np.array(at(*tip, md + 0.004)); leaf(b, f"mleaf{i}", p, q - p, N + UP * 0.2, float(np.linalg.norm(q - p)), w * Q, mb, c)
            if i in (0, 1, 5, 6):
                d_ = unit(*(q - p)); J(f"mvein{i}", tube([p + (q - p) * 0.45 + N * 0.0135, p + (q - p) * 0.62 + N * 0.011, p + (q - p) * 0.8 + N * 0.006], [2 * Q, 4.5 * Q, 0.8 * Q], seg=10, per=7), mb, ICE, "metal")
        for i, L in enumerate(([(84, 134), (92, 124), (102, 128)], [(118, 124), (132, 114), (146, 118)])):
            J(f"meye{i}", tube([at(x, y, md + 0.05) for x, y in L], [2.5 * Q, 5.5 * Q, 2 * Q], seg=12, per=8), mb, INK, "shell"); J(f"meyew{i}", tube([at(x, y + 1, md + 0.057) for x, y in L], [1 * Q, 2.6 * Q, 0.8 * Q], seg=10, per=8), mb, WHITE, "shell")
        M = [(80, 152), (90, 146), (98, 152), (110, 146), (122, 150), (134, 142), (150, 146), (138, 158), (130, 168), (120, 160), (110, 172), (100, 162), (90, 170), (84, 162)]; b.add("mgrin", slab(px(M), N * (md + 0.05), unit(*B.E), UP, 0.007), INK, mb, fuse=False, surface="shell")
    # painted: the seeds and the flower, the bands of the sleeve, the face
    X = lambda P: B.back(P)[0]; dep = lambda P: P @ N
    b.paint(lambda P: 0.5 * smoothstep(0.0, -0.08, dep(P)), GREENDK, on=["berry"]); b.paint(lambda P: 0.5 * smoothstep(-0.02, -0.12, dep(P)), COATDK_, on=["coat"]); b.paint(lambda P: 0.45 * smoothstep(0.0, -0.08, dep(P)), HOODDK, on=["hood", "leg", "cape"]); b.paint(lambda P: smoothstep(396, 402, X(P)[:, 0] - 0.12 * (X(P)[:, 1] - 190)) * (X(P)[:, 1] < 236 + 0.1 * (X(P)[:, 0] - 400)), OUT_, on=["sleeveR"])
    b.paint(lambda P: 0.5 * np.exp(-((X(P)[:, 0] - 330) / 26) ** 2 - ((X(P)[:, 1] - 126) / 10) ** 2) * (dep(P) > 0), HOODLT, on=["hood"])
    from mathutils import Vector
    tree = b.skin(0.0062, 4); hit = lambda x, y: np.array(tree.ray_cast(Vector(np.array(at(x, y, 0.0)) + N * 0.5), Vector(-N))[0])
    for i, (x, y, r) in enumerate(((299, 264, 15), (333, 302, 12), (262, 312, 7))):
        J(f"seed{i}", ell(hit(x, y) - N * 0.001, (r * Q, 5 * Q, r * Q), rot=(0, 0, 31), sub=4), "body", YELLOW, "shell")
    f0 = hit(250, 284)
    for i in range(5):
        a = 2 * math.pi * i / 5 + 0.3; q = E * math.sin(a) + UP * math.cos(a); blade(b, f"flower{i}", f0 + N * 0.003, f0 + q * 19 * Q + N * 0.002, 6.5 * Q, 4 * Q, np.cross(N, q), "body", WHITE, mid=0.55)
    Z = sibling("zekrom"); Z.B, Z.Q, Z.at = B, Q, at; Z.seams(k, tree, [[(250, 196), (262, 201), (276, 197), (286, 188)]], 0.0, "head", 0.0013)
    for i, (x, y) in enumerate(((258, 200), (277, 197))):
        blade(b, f"fang{i}", hit(x, y) + N * 0.001, hit(x, y) + N * 0.003 - UP * 7 * Q, 3 * Q, 2.4 * Q, E, "head", WHITE)
    for i, (x, y) in enumerate(((230, 200), (236, 206), (298, 182), (303, 176))):
        J(f"mark{i}", ell(hit(x, y), (3.4 * Q, 2 * Q, 4.5 * Q), sub=3), "head", FACEDK, "skin")
    ob = b.build(voxel=0.0062, smooth=4, band=0.004, wband=0.034)
    for t in ("armR", "armL", "legR", "legL"):
        C.share(ob, t, "body", 0.85)
    a = np.linspace(0, 2 * math.pi, 17)[:-1]; EYE = [(math.cos(t), math.sin(t)) for t in a]
    def look(u, v):
        c = np.tile(srgb("#7A3A10"), (len(u), 1)); q = np.hypot(u, v); c[q < 0.9] = srgb("#F2B028"); t = np.arctan2(u, v); st = 0.62 * np.cos(math.pi / 5) / np.cos((t % (2 * math.pi / 5)) - math.pi / 5) * 0.62; sp = 0.28 + 0.42 * (np.abs(((t / (2 * math.pi / 5)) % 1) - 0.5) * 2) ** 1.6; c[q < sp] = srgb("#FFF8E0"); return c
    L_.eyes(b, k, B, [(at(240, 178, 0.06), N * 0.97 - E * 0.24), (at(282, 162, 0.06), N * 0.97 + E * 0.24)], (0.0265, 0.0285), EYE, look, FACE, rimwide=1.1, cut=(0.12, 0.5), shut=1.0, lw=0.2); k.export(out)


if __name__ == "__main__":
    ogerpon(*args())
