# Sneasler sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/sneasler.py -- <the export's Sneasler.glb> <out.glb>
# From its 3D picture, laid out in its pixels on the plane the game's front camera sees (tapukoko.py's Easel): a climber, all
# limbs. A cat's round head on a stalk of a neck and a waist like a wrist; arms that swell past the elbow into great dark
# gauntlets of claws, each edged in rose, one reached out, one hanging ready; long bent legs that end in ragged violet
# spats. A violet mask with a gold stone between sly eyes, and from the crown one enormous plume, dark over, rose beneath.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, srgb, smoothstep, unit, outward, args, sibling

tk = sibling("tapukoko"); hy, lx, so, Z, line, oval, Easel = tk.hy, tk.lx, tk.so, tk.Z, tk.line, tk.oval, tk.Easel
sb = sibling("scorbunny"); sharp, eyes_at = sb.sharp, sb.eyes_at
ICE, ICEDK, ICELT, VIOLET, VIOLETDK, PLUM, PLUMDK, ROSE, ROSEDK, GOLD, GOLDLT, GOLDDK, WHITE, SHADE, RED, INK = "#A9C8EA", "#7F9CC4", "#C8E0F8", "#7569BC", "#5A4E9C", "#46324F", "#33233C", "#E8307E", "#B81E62", "#F5B43C", "#FFD46A", "#D08C22", "#F5F6F8", "#C6CAD6", "#A8281E", "#17131A"
q = 0.00212


def low(Y):
    """The left leg of the picture stands behind; it is let down so that both feet are on one ground."""
    return Y if Y < 355 else 355 + (Y - 355) * 1.36


def add_body(b, V):
    V.lump("skull", "head", 272, 140, 6, (53, 45, 49), ICE, 4, sub=4, fuse=True); V.lump("jowl", "head", 266, 156, 14, (43, 30, 40), ICE, 0, sub=4, fuse=True)
    V.flesh("earL", "head", [(240, 124, 14, 19), (230, 107, 12, 11.5), (221, 91, 8, 1.5)], ICE); V.flesh("earR", "head", [(304, 118, -2, 18), (307, 102, -4, 10.5), (304, 88, -6, 1.5)], ICE); V.flesh("neck", "body", [(277, 172, 2, 9), (283, 188, 2, 9.5), (286, 200, 2, 14)], ICE)
    V.flesh("trunk", "body", [(286, 196, 0, 17), (286, 212, 2, 20), (282, 236, 2, 18), (281, 256, 2, 20), (282, 280, 2, 28), (283, 300, 2, 30), (286, 312, 0, 25)], ICE, seg=24)
    V.flesh("armL", "armL", [(272, 206, -6, 11), (260, 224, -4, 9), (250, 246, 2, 9.5), (244, 262, 8, 14), (226, 272, 16, 18.5), (204, 279, 24, 21), (182, 285, 32, 20)], ICE, seg=20); V.flesh("handL", "armL", [(184, 284, 32, 20), (166, 291, 40, 20.5), (150, 301, 46, 18), (136, 312, 50, 14)], PLUM, seg=20)
    V.flesh("armR", "armR", [(302, 206, -2, 12), (314, 222, 2, 10), (332, 242, 8, 11), (348, 262, 14, 16), (358, 286, 20, 21), (366, 310, 26, 23.5), (374, 332, 32, 22.5)], ICE, seg=20); V.flesh("handR", "armR", [(374, 330, 32, 22.5), (380, 350, 38, 24), (386, 372, 42, 23), (388, 386, 44, 17)], PLUM, seg=20)
    V.flesh("legL", "legL", [(270, 302, 2, 20), (246, 320, 12, 17.5), (216, 344, 22, 14.5), (208, low(358), 22, 14.5), (216, low(376), 14, 17), (226, low(394), 6, 19), (236, low(412), 0, 20)], ICE, seg=20); V.flesh("legR", "legR", [(302, 302, 0, 21), (310, 330, 4, 17), (318, 360, 6, 14), (322, 384, 6, 14), (324, 410, 6, 20), (328, 434, 6, 26)], ICE, seg=20)
    V.flesh("spatL", "legL", [(236, low(410), 0, 20), (244, low(424), -2, 24), (250, low(436), -2, 27)], VIOLET); V.flesh("spatR", "legR", [(328, 430, 6, 26), (332, 452, 6, 32), (334, 470, 6, 33)], VIOLET)
    zig = lambda P, L: smoothstep(-1.4, 1.4, V.pic(P)[1] - np.interp(V.pic(P)[0], [p[0] for p in L], [p[1] for p in L])); A = [(196, 398), (214, 396), (227, 411), (233, 396), (250, 400), (247, 380), (262, 384)]; A = [(x, low(y)) for x, y in A]; B = [(296, 430), (303, 430), (310, 443), (320, 430), (333, 443), (342, 428), (355, 441), (366, 436)]
    b.paint(lambda P: zig(P, A), VIOLET, on=["legL", "spatL"]); b.paint(lambda P: 1 - zig(P, A), ICE, on=["spatL"]); b.paint(lambda P: zig(P, B), VIOLET, on=["legR", "spatR"]); b.paint(lambda P: 1 - zig(P, B), ICE, on=["spatR"])
    dl = lambda P: smoothstep(1.4, -1.4, V.pic(P)[0] - np.interp(V.pic(P)[1], [262, 270, 276, 284, 294, 306, 320], [196, 176, 175, 169, 171, 173, 176])); dr = lambda P: zig(P, [(336, 348), (354, 346), (366, 338), (370, 321), (378, 316), (379, 304), (382, 302), (386, 311), (396, 316), (410, 318)])
    b.paint(dl, PLUM, on=["armL", "handL"]); b.paint(lambda P: 1 - dl(P), ICE, on=["handL"]); b.paint(dr, PLUM, on=["armR", "handR"]); b.paint(lambda P: 1 - dr(P), ICE, on=["handR"])
    back = lambda k, a=0, w=26: (lambda P: k * smoothstep(-a * q, -(a + w) * q, P @ V.N)); b.paint(back(0.5), ICEDK, on=["skull", "jowl", "trunk", "legR"]); b.paint(lambda P: 0.55 * smoothstep(168, 188, V.pic(P)[1]), ICEDK, on=["skull", "jowl", "neck"]); b.paint(lambda P: 0.45 * smoothstep(300, 318, V.pic(P)[1]) * smoothstep(372, 326, V.pic(P)[1]), ICEDK, on=["trunk", "legL", "legR"])
    b.paint(lambda P: 0.5 * np.exp(-(((np.stack(V.pic(P), 1) - (278, 262)) / (13, 40)) ** 2).sum(1)) * (P @ V.N > 0), ICELT, on=["trunk"]); b.paint(lambda P: 0.5 * smoothstep(262, 285, V.pic(P)[1]) * (V.pic(P)[0] > 176), ICEDK, on=["armL"])


def add_claws(b, V):
    """Three long claws to a hand, each with a rose vein down its back."""
    L = ([(160, 284, 40, 11), (128, 300, 52, 10.5), (108, 318, 58, 9.5), (102, 336, 58, 7), (113, 360, 54, 0.9)], [(160, 296, 50, 12), (134, 308, 62, 11), (120, 324, 66, 9.5), (118, 340, 66, 7), (128, 360, 62, 0.9)], [(162, 304, 54, 12), (146, 312, 66, 11), (134, 324, 72, 9.5), (133, 337, 72, 6.5), (144, 352, 68, 0.9)])
    R = ([(364, 342, 46, 12), (370, 366, 56, 11.5), (370, 388, 60, 9), (364, 402, 58, 5.5), (352, 411, 54, 0.9)], [(380, 340, 52, 12), (389, 366, 62, 11.5), (390, 388, 66, 9), (384, 402, 64, 5.5), (372, 412, 60, 0.9)], [(394, 336, 42, 12), (404, 364, 50, 11.5), (406, 386, 54, 9), (400, 399, 54, 5.5), (388, 409, 52, 0.9)])
    G = ([(166, 270), (134, 288), (110, 306), (97, 324), (101, 343), (112, 359)], [(172, 277), (140, 297), (118, 312), (110, 326), (115, 344), (127, 359)], [(176, 285), (150, 300), (132, 312), (125, 324), (131, 340), (143, 351)]), ([(372, 320), (380, 345), (384, 368), (381, 388), (370, 401), (353, 411)], [(385, 319), (394, 344), (401, 368), (401, 389), (390, 402), (373, 412)], [(396, 317), (408, 346), (415, 370), (415, 388), (404, 400), (389, 409)])
    for t, a, C, g in (("L", "armL", L, G[0]), ("R", "armR", R, G[1])):
        for i, c in enumerate(C):
            V.roll(f"claw{t}{i}", a, c, PLUM if i != 1 else PLUMDK, seg=12, per=5, surface="skin")
        for i, l in enumerate(g):
            D = [50, 60, 64, 64, 62, 58] if t == "L" else [38, 50, 58, 62, 62, 57]; k = (0, 6, 9)[i] if t == "L" else (4, 6, -6)[i]
            V.roll(f"vein{t}{i}", a, [(x, y, d + k, w) for (x, y), d, w in zip(l, D, (0.7, 2.3, 2.6, 2.5, 2.0, 0.5))], ROSE, seg=8, per=6, surface="skin")


def add_fur(b, V):
    F = lambda n, bone, L, c=ICE, f=0.45: [V.leaf(f"{n}{i}", bone, l, c, f) for i, l in enumerate(L)]
    F("ruff", "body", ([(290, 196, 16, 10), (304, 188, 18, 9), (312, 175, 16, 0.8)], [(292, 200, 18, 10), (310, 192, 18, 9), (328, 186, 14, 0.8)], [(294, 204, 14, 9), (310, 200, 14, 8), (324, 204, 10, 0.8)], [(280, 200, 18, 10), (264, 199, 18, 9), (250, 203, 14, 0.8)], [(280, 204, 20, 10), (266, 206, 20, 9), (254, 215, 16, 0.8)], [(284, 194, 20, 11), (276, 200, 24, 9), (270, 208, 22, 0.8)], [(290, 198, 20, 11), (296, 204, 22, 8), (302, 212, 20, 0.8)], [(286, 198, -14, 12), (270, 200, -20, 9), (256, 208, -22, 0.8)], [(292, 200, -14, 12), (304, 206, -20, 9), (309, 228, -20, 0.8)]))
    F("cheek", "head", ([(312, 116, 4, 11), (314, 106, 4, 8), (308, 90, 2, 0.8)], [(306, 118, 10, 10), (310, 110, 10, 7), (309, 98, 8, 0.8)])); F("tuftR", "armR", ([(352, 262, 6, 9), (358, 250, 4, 7), (361, 235, 2, 0.8)], [(364, 270, -6, 8), (369, 258, -4, 6.5), (371, 244, -2, 0.8)])); F("tuftL", "armL", ([(240, 268, -2, 9), (248, 272, -4, 7), (254, 268, -6, 0.8)], [(236, 276, -2, 9), (246, 280, -4, 7), (253, 278, -6, 0.8)]))
    F("spurL", "legL", [[(x, low(y), d, w) for x, y, d, w in L] for L in ([(250, 420, -8, 22), (274, 434, -16, 14), (300, 443, -22, 0.8)], [(252, 432, -6, 20), (270, 442, -10, 13), (285, 456, -14, 0.8)], [(248, 434, 2, 20), (256, 446, 2, 13), (262, 459, 0, 0.8)])], VIOLET, 0.6); F("spurR", "legR", ([(338, 444, 0, 22), (362, 456, -6, 13), (381, 463, -10, 0.8)], [(340, 456, 0, 22), (366, 467, -6, 14), (388, 475, -10, 0.8)], [(340, 466, 4, 20), (360, 477, 2, 13), (374, 487, 0, 0.8)]), VIOLET, 0.6)
    for t, bone, c, S in (("L", "legL", (238, 492, 8), ((-30, 0, 22), (-14, 5, 30), (6, 6, 32))), ("R", "legR", (326, 493, 20), ((-32, -3, 18), (-11, 3, 26), (11, 5, 28)))):
        for i, (x, y, e) in enumerate(S):
            X, Y, d = c[0] + x, c[1] + y * 0.4, c[2] + e * 0.45; V.leaf(f"toe{t}{i}", bone, [(X + 10, Y - 12, d - 14, 8), (X + 2, Y - 9, d, 13), (X - 7, Y - 1, d + 10, 11), (X - 17, Y + 11.5, d + 18, 0.9)], WHITE, 0.85, seg=14)
    # the plume, the wisp under it, and the scut
    O_ = [(286, 112), (296, 92), (318, 72), (345, 64), (371, 70), (390, 94), (399, 130), (397, 166), (384, 200), (348, 239)]; I = [(286, 112), (308, 109), (330, 100), (350, 98), (369, 106), (382, 126), (388, 150), (366, 178), (338, 212), (347, 239)]; UNDER = [(390, 146), (360, 176), (330, 214), (330, 250), (352, 240), (374, 212), (389, 186), (392, 164)]
    look = lambda X, Y: (lambda m: srgb(PLUM) * (1 - m) + srgb(ROSE) * m)(lx.poly_mask(X, Y, UNDER, edge=0.9)[:, None]); V.fin("plume", "head", O_, I, look, lambda X, Y: -14 - 0.10 * (np.asarray(X, float) - 290), 7, n=56, m=13, surface="fur"); V.leaf("wisp", "head", [(352, 216, -26, 12), (338, 236, -26, 9), (329, 267, -26, 0.8)], ROSEDK, 0.3); V.leaf("scut", "body", [(300, 290, -22, 13), (320, 306, -30, 12), (344, 328, -36, 0.8)], ROSEDK, 0.35); V.leaf("scut1", "body", [(302, 286, -25, 12), (324, 304, -33, 9), (344, 327, -38, 0.8)], PLUM, 0.35)


def add_marks(b, V, tree):
    M = lambda n, L, l=1.0, f=6.0, bone="head", d=100: V.marks(n, bone, tree, L, d=d, lift=l, fine=f)
    MASK = [(228, 140), (240, 140), (240, 130), (249, 134), (257, 133), (265, 130), (275, 121), (278, 133), (295, 128), (293, 141), (298, 152), (296, 165), (282, 163), (286, 178), (270, 177), (263, 174), (252, 183), (247, 175), (236, 172), (232, 160)]
    M("mask", [(sharp(MASK), VIOLET)], 1.0, 8); M("nose", [(oval(256, 167, 3.2, 1.6), INK), (line((248, 172), (258, 173), (268, 170), (275, 165), w=1.5), "#2E2550")], 2.0, 4); M("fang", [(sharp([(270, 168), (277, 166), (274, 174)]), WHITE)], 3.0, 4); M("frown", [(line((236, 144), (241, 146), (247, 150), w=1.3), VIOLETDK), (line((269, 147), (274, 140), (282, 137), w=1.3), VIOLETDK)], 2.0, 4)
    for n, bone, (x, y), (w, h) in (("gem", "head", (256, 133), (9.5, 14.5)), ("gemb", "body", (279, 214), (8.5, 12))):
        M(n, [(sharp([(x, y - h), (x + w, y - 1), (x + 1, y + h), (x - w, y)]), GOLDDK)], 3.4, 5, bone); M(n + "l", [(sharp([(x, y - h + 1.5), (x + 1, y + h - 1.5), (x - w + 1.2, y)]), GOLD)], 4.6, 5, bone); M(n + "r", [(sharp([(x + 0.4, y - h + 1.5), (x + w - 1.2, y - 1), (x + 1.4, y + h - 1.5)]), GOLDLT)], 4.6, 5, bone)
    M("spotR", [(oval(362, 287, 7.5, 10, -14), PLUM)], 2.8, 7, "armR"); M("spotL", [(oval(192, 273, 8, 4.5, 16), PLUM)], 2.4, 6, "armL")
    M("lash", [([(299, 139), (306, 131), (302, 143)], INK), ([(301, 146), (305.5, 144), (301, 149)], INK), ([(228, 151), (223, 147), (227, 156)], INK)], 2.4, 4)


def sneasler(src, out):
    k = Kit(src, coat="fur"); b = lx.Beast(k); V = Easel(b, q, 280, 500); add_body(b, V); tree = b.skin(0.0092, 3); add_marks(b, V, tree); add_claws(b, V); add_fur(b, V); b.build(voxel=0.0092, smooth=3, band=0.0035, wband=0.035)
    hy.gaze(b, tree, eyes_at(V, tree, ((285, 147, 0.42), (236.5, 155, -0.62))), (15.5 * q, 9.5 * q), [(-1.0, -0.5), (-0.3, 0.12), (0.4, 0.55), (1.0, 0.95), (0.98, 0.1), (0.7, -0.6), (0.1, -0.85), (-0.5, -0.8)], [(None, WHITE, None), (so.oval(0.23, 0.62, (0.18, 0.0)), RED, None), (so.oval(0.09, 0.4, (0.18, 0.0)), INK, None)], INK, brow=(0.05, 0.6), rim=1.16, line=0.42, fine=0.0105, base=0.0034)
    k.export(out)


if __name__ == "__main__":
    sneasler(*args())
