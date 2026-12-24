# Kingambit sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/kingambit.py -- <the export's Kingambit.glb> <out.glb>
# From its 3D picture, laid out in its pixels on the plane the game's front camera sees (tapukoko.py's Easel): a general on his
# stool, and the stool is the end of his own hair. He sits with his knees wide and one gauntlet out giving an order. The helmet's
# crest is a blade as tall as he is, white along the edge; its brim a moustache of black steel, red beneath, that sweeps up to two
# points far past his shoulders; between them only a glare. The hair stands behind him like a boulder.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, tube, srgb, smoothstep, unit, outward, loop, args, sibling

tk = sibling("tapukoko"); hy, lx, so, ball, Z, oval, Easel = tk.hy, tk.lx, tk.so, tk.ball, tk.Z, tk.oval, tk.Easel
sb = sibling("scorbunny"); sharp, eyes_at = sb.sharp, sb.eyes_at
hold = sibling("dragapult").hold
WINE, WINEDK, WINELT, RED, BLACK, SOOT, COAL, GREY, GREYDK, GREYLT, GOLD, GOLDDK, GOLDLT, WHITE, SHADE, INK = "#8C2227", "#5E1418", "#AC343A", "#F01E22", "#262525", "#181818", "#383737", "#69696B", "#48484B", "#858588", "#DDB546", "#B08A28", "#F2D268", "#F4F4F6", "#C9C9D0", "#0F0D0D"
q = 0.00205


def plate(b, V, n, bone, P, tones, seed=1, merge=3):
    hold(b, n, [V.at(*p) for p in P], tones, seed, bone, merge)


WINES, GOLDS = (WINEDK, WINE, WINELT), (GOLDDK, GOLD, GOLDLT)


def add_hair(b, V):
    V.flesh("mane", "body", [(262, 272, -34, 30), (284, 296, -52, 50), (288, 332, -64, 68), (284, 366, -66, 74), (276, 400, -60, 62), (262, 428, -46, 44)], BLACK, seg=30); b.add("stool", sibling("armarouge").stump([(240, 424, -14, 34), (237, 440, -12, 45), (236, 470, -12, 48), (236, 508, -12, 46)], V, 30), SOOT, "root")
    b.paint(lambda P: 0.7 * np.exp(-(((np.stack(V.pic(P), 1) - (330, 330)) / (26, 60)) ** 2).sum(1)), COAL, on=["mane"]); b.paint(lambda P: 0.6 * np.exp(-((V.pic(P)[1] - 446) / 9) ** 2), COAL, on=["stool"])
    for i, L in enumerate(([(282, 470, -30, 20), (318, 464, -52, 13), (346, 452, -62, 8), (361, 449, -66, 0.8)], [(290, 474, -30, 17), (322, 470, -54, 10), (350, 460, -64, 0.8)], [(300, 466, -44, 12), (330, 452, -58, 8), (342, 444, -62, 0.8)])):
        V.leaf(f"wisp{i}", "root", L, SOOT, 0.55)
    for i, a in enumerate(np.linspace(0, 2 * math.pi, 13, endpoint=False)):          # its torn hem
        c = V.at(236, 490, -12); o = V.E * math.cos(a) + V.N * math.sin(a); g = c + o * 38 * q; b.add(f"torn{i}", outward(tube([g, g + o * 5 * q - Z * 9 * q, g + o * (6 + 2 * (i % 3)) * q - Z * (15 + 3 * (i % 2)) * q], np.array([12, 9, 1]) * q, seg=8, per=3)), SOOT, "root", fuse=False, surface="fur")


def add_body(b, V):
    V.flesh("trunk", "body", [(236, 286, 4, 26), (238, 308, 4, 31), (241, 334, 2, 33), (243, 360, 0, 31), (243, 384, 0, 33), (242, 410, 0, 32)], GREY, seg=26)
    P = lambda n, L, bone="body", t=WINES, s=1: plate(b, V, n, bone, L, t, s)
    P("vestL", [(188, 292, 8), (206, 290, 28), (222, 320, 42), (229, 354, 40), (211, 356, 28), (200, 330, 18), (186, 294, -16), (206, 350, -20), (196, 320, -20), (212, 300, 38), (226, 340, 42)], s=2); P("vestR", [(286, 290, 26), (314, 292, 4), (281, 330, 24), (272, 356, 22), (243, 354, 40), (258, 322, 44), (276, 296, 36), (312, 296, -18), (278, 346, -22), (292, 320, -24)], s=3)
    P("flapL", [(175, 292, 10), (188, 290, 18), (204, 326, 24), (180, 316, 14), (176, 300, -8), (196, 322, 0), (190, 292, -8)], "body", (WINEDK, WINEDK, WINE), 4); P("flapR", [(325, 298, 0), (308, 326, 14), (281, 344, 24), (279, 318, 28), (302, 300, 16), (318, 304, -18), (292, 334, -4), (304, 300, -14)], "body", (WINEDK, WINEDK, WINE), 5)
    P("lapelL", [(202, 288, 38), (220, 292, 44), (226, 302, 46), (224, 326, 48), (229, 356, 46), (214, 326, 44), (210, 300, 34), (222, 330, 38)], t=GOLDS, s=6); P("lapelR", [(286, 288, 36), (268, 291, 44), (252, 320, 49), (242, 356, 47), (264, 326, 45), (276, 300, 34), (254, 330, 38)], t=GOLDS, s=7)
    for i, (x, y, d) in enumerate(((209, 329, 38), (265, 330, 43))):
        V.lump(f"stud{i}", "body", x, y, d, (4.6, 4.6, 3.4), RED, sub=2)
    P("stern", [(224, 296, 34), (254, 294, 34), (252, 306, 40), (238, 352, 40), (230, 306, 42), (240, 296, 42), (238, 330, 45)], t=(GREYDK, GREY, GREYLT), s=8)
    # the sash, and the ribbons that fly from it
    V.flesh("sash", "body", [(243, 360, 0, 35), (243, 382, 0, 36)], SOOT); r = lambda y, k, w: b.add(f"ring{y}", outward(loop([V.at(243, y, 0) + (V.E * math.cos(a) * k + V.N * math.sin(a) * k) * q for a in np.linspace(0, 2 * math.pi, 30, endpoint=False)], w * q, seg=8, per=2)), WHITE, "body", fuse=False, surface="skin"); r(359, 36.5, 2.4); r(382, 37.5, 2.4)
    for i, L in enumerate(([(212, 353, 14, 1.4), (172, 351, 20, 1.8), (142, 353, 22, 2.8), (118, 363, 22, 0.6)], [(212, 372, 14, 1.4), (165, 369, 20, 1.8), (132, 372, 22, 2.8), (106, 383, 22, 0.6)], [(142, 353, 22, 2.4), (127, 358, 22, 2.2), (138, 361, 22, 0.6)], [(132, 372, 22, 2.4), (113, 379, 22, 2.2), (127, 381, 22, 0.6)], [(276, 358, 10, 1.4), (320, 360, 2, 2.0), (360, 361, -6, 3.2), (378, 367, -8, 2.4), (362, 373, -8, 1.8), (340, 375, -6, 0.6)], [(276, 379, 10, 1.4), (330, 379, 0, 2.2), (374, 382, -8, 3.8), (392, 390, -10, 2.8), (372, 397, -10, 2.4), (344, 397, -8, 0.6)])):
        V.roll(f"ribbon{i}", "body", L, WHITE, seg=8, per=7, surface="skin")


def gauntlet(b, V, t, bone, L, S):
    """A gauntlet like a fish of gold: the fingers its nose, the cuff its fins."""
    V.roll("glove" + t, bone, L, GOLD, seg=20, per=7, surface="metal")
    for i, (p, w) in enumerate(S):
        V.leaf(f"fin{t}{i}", bone, [(*p[0], w), (*p[1], w * 0.75), (*p[2], 0.8)], GOLDLT if i % 2 == 0 else GOLD, 0.42, surface="metal")
    C = [V.at(*p[:3]) for p in L]
    for j, i in enumerate((2, 3)):
        a = unit(*(C[i + 1] - C[i - 1])); x = unit(*np.cross(a, V.N)); y = np.cross(a, x); b.add(f"seam{t}{j}", outward(loop([C[i] + (x * math.cos(k) + y * math.sin(k)) * L[i][3] * 1.0 * q for k in np.linspace(0, 2 * math.pi, 18, endpoint=False)], 1.2 * q, seg=6, per=2)), GOLDDK, bone, fuse=False, surface="metal")


def add_limbs(b, V):
    V.flesh("armL", "armL", [(200, 308, 0, 10), (178, 315, 14, 7.5), (158, 317, 24, 7.5)], GREY); V.flesh("armR", "armR", [(296, 312, -2, 11), (310, 328, 16, 8.5), (326, 350, 34, 8.5)], GREY)
    gauntlet(b, V, "L", "armL", [(160, 317, 26, 14), (144, 316, 30, 19), (124, 313, 34, 18), (107, 308, 37, 13.5), (90, 302, 39, 8), (76, 299, 40, 2)], ((((140, 306, 34), (146, 296, 32), (147, 285, 28)), 9), (((150, 312, 34), (156, 306, 32), (163, 299, 28)), 9), (((148, 324, 32), (157, 325, 30), (166, 327, 26)), 8), (((124, 322, 40), (122, 331, 42), (118, 340, 42)), 6), (((132, 304, 34), (130, 296, 34), (136, 289, 30)), 8)))
    gauntlet(b, V, "R", "armR", [(326, 354, 38, 14), (316, 366, 46, 20), (300, 379, 56, 19), (286, 388, 62, 14.5), (273, 397, 66, 10), (262, 411, 68, 2.5)], ((((304, 364, 54), (302, 352, 52), (303, 341, 48)), 10), (((318, 358, 48), (319, 348, 46), (320, 341, 42)), 9), (((326, 366, 44), (334, 362, 40), (341, 358, 36)), 9), (((310, 384, 54), (322, 382, 50), (330, 376, 44)), 8), (((292, 372, 62), (288, 364, 60), (287, 356, 56)), 7)))
    V.flesh("legL", "legL", [(230, 404, 4, 30), (200, 402, 26, 31), (172, 412, 46, 31), (161, 430, 52, 27), (172, 450, 46, 18), (182, 466, 40, 13)], WINE, seg=24); V.flesh("legR", "legR", [(256, 406, 4, 31), (286, 410, 32, 36), (306, 424, 50, 33), (306, 446, 48, 24), (298, 464, 42, 16), (294, 474, 38, 13)], WINE, seg=24); V.flesh("ankleL", "legL", [(182, 462, 40, 11), (186, 484, 38, 9.5)], GREY); V.flesh("ankleR", "legR", [(294, 470, 38, 12), (293, 490, 38, 10)], GREY)
    for t, bone, L in (("L", "legL", ([(188, 480, 38, 11), (176, 492, 48, 12.5), (162, 504, 58, 8), (148, 511, 64, 1)], [(188, 482, 40, 9), (182, 496, 54, 11), (172, 508, 64, 7), (163, 514, 70, 1)])), ("R", "legR", ([(292, 482, 38, 11), (292, 498, 50, 12), (296, 510, 62, 8), (300, 517, 70, 1)], [(293, 482, 38, 11), (302, 497, 46, 11), (310, 508, 56, 7), (316, 514, 62, 1)]))):
        for i, l in enumerate(L):
            V.leaf(f"foot{t}{i}", bone, l, WHITE, 0.8, seg=14)
    b.paint(lambda P: 0.55 * smoothstep(425, 460, V.pic(P)[1]), WINEDK, on=["legL", "legR"]); b.paint(lambda P: 0.55 * smoothstep(0, -30 * q, P @ V.N), WINEDK, on=["legL", "legR"]); b.paint(lambda P: 0.6 * np.exp(-(((np.stack(V.pic(P), 1) - (166, 404)) / (24, 14)) ** 2).sum(1)) + 0.6 * np.exp(-(((np.stack(V.pic(P), 1) - (300, 410)) / (26, 14)) ** 2).sum(1)), WINELT, on=["legL", "legR"])


def add_marks(b, V, tree):
    M = lambda n, L, l=1.4, f=7.0: V.marks(n, "under", tree, L, d=130, lift=l, fine=f)
    M("loin", [(sharp([(222, 386), (256, 386), (252, 400), (245, 424), (238, 428), (230, 416), (223, 400)]), GREY)], 2.2); M("knee", [(sharp([(136, 426), (146, 424), (157, 418), (147, 428), (139, 433)]), GREY), (sharp([(284, 430), (300, 437), (316, 440), (332, 431), (324, 442), (314, 447), (300, 443)]), GREY)], 1.8)


UP, DOWN = [(87, 208), (100, 220), (122, 236), (150, 252), (178, 266), (204, 275), (228, 279), (254, 277), (284, 271), (318, 262), (352, 250), (384, 236), (412, 220), (433, 205)], [(87, 208), (91, 226), (100, 246), (114, 262), (134, 273), (168, 283), (200, 289), (226, 293), (262, 291), (300, 287), (344, 279), (378, 266), (404, 246), (433, 205)]


def add_head(b, V):
    V.lump("skull", "head", 238, 270, 6, (33, 25, 33), SOOT, 0, sub=4, fuse=True); V.lump("hood", "head", 262, 268, -14, (38, 25, 38), BLACK, 14, sub=4, fuse=True); V.lump("dome", "head", 242, 246, 2, (30, 33, 32), WINE, 6, sub=4, fuse=True); V.lump("face", "head", 228, 277, 20, (25, 12, 22), GOLD, 0, sub=4, fuse=True)
    COWL = [(200, 262), (212, 262), (226, 268), (246, 262), (262, 248), (276, 232), (300, 260), (300, 300), (190, 300)]; b.paint(lambda P: lx.poly_mask(*V.pic(P), COWL, edge=1.6), SOOT, on=["dome"]); b.paint(lambda P: smoothstep(272, 268, V.pic(P)[1]), SOOT, on=["face"]); b.paint(lambda P: 0.5 * smoothstep(4 * q, -26 * q, P @ V.N), WINEDK, on=["dome"])
    # the brim: a sweep of black steel, red where it is ground, its ends going back
    X_, L_ = np.array(DOWN)[:, 0], np.array(DOWN)[:, 1]
    def brim(X, Y):
        h = np.interp(X, X_, L_) - Y; m = smoothstep(9.6, 7.6, h + 3.5 * smoothstep(60, 0, np.abs(X - 226))); m = np.maximum(m, lx.poly_mask(X, Y, [(94, 226), (106, 243), (120, 253), (108, 253), (112, 262), (96, 250)], edge=0.8)); m = np.maximum(m, lx.poly_mask(X, Y, [(433, 205), (410, 222), (408, 238), (386, 246), (372, 254), (391, 253), (378, 268), (400, 256), (420, 232)], edge=0.8)); m = np.maximum(m, lx.poly_mask(X, Y, [(87, 208), (99, 220), (98, 232), (90, 226)], edge=0.8)); m = m[:, None]
        return srgb(BLACK) * (1 - m) + srgb(RED) * m
    V.fin("brim", "head", UP, DOWN, brim, lambda X, Y: 48 - ((np.asarray(X, float) - 228) / 200) ** 2 * 62, 4.5, n=110, m=15, surface="metal")
    # the crest
    EDGE = [(203, 1), (194, 30), (188, 70), (186.5, 110), (189, 150), (201, 206), (214, 258), (226, 292), (230, 262), (232, 236), (240, 215), (238, 195), (228, 140), (219, 82), (211, 26)]; BODY = [(210.5, 20), (202, 44), (197, 80), (196, 130), (201, 170), (211, 216), (224, 268), (230, 258), (233, 235), (246, 219), (244, 203), (238, 194), (228, 140), (219, 82)]
    d = lambda X, Y: 6 + 42 * smoothstep(190, 288, np.asarray(Y, float)); V.sail("edge", "head", EDGE, WHITE, d, 2.6, fine=11, surface="metal"); V.sail("blade", "head", BODY, GOLD, lambda X, Y: d(X, Y) + 2.5, 3.6, fine=11, surface="metal"); V.sail("bladeb", "head", BODY, GOLD, lambda X, Y: d(X, Y) - 2.5, 3.6, fine=11, surface="metal"); T = V.tree("blade"); ridge = [([(207, 78), (210, 112), (215, 146), (222, 184), (228, 188), (233, 186), (230, 196), (224, 206), (214, 206), (219, 196), (212, 160), (207, 118)], GOLDDK)]
    V.marks("ridge", "head", T, ridge, d=120, lift=1.6, fine=6); V.marks("ridgeb", "head", T, ridge, d=0, lift=1.6, fine=6, out=-V.N); V.leaf("root", "head", [(226, 280, 46, 4), (232, 250, 40, 9), (243, 216, 26, 8), (240, 199, 14, 0.8)], GOLDLT, 0.7, surface="metal")
    V.leaf("chin", "head", [(222, 292, 40, 5), (237, 298, 42, 6), (250, 290, 38, 2)], GREYDK, 0.7)


def kingambit(src, out):
    k = Kit(src, coat="metal"); b = lx.Beast(k); V = Easel(b, q, 240, 508); add_head(b, V); face = b.skin(0.0076, 3); add_hair(b, V); add_body(b, V); add_limbs(b, V); tree = b.skin(0.0098, 3); add_marks(b, V, tree); b.build(voxel=0.0098, smooth=3, band=0.003, wband=0.035)
    hy.gaze(b, face, eyes_at(V, face, ((246, 274, 0.35), (212, 275, -0.45))), (10.5 * q, 5.6 * q), [(-1.0, -0.75), (-0.2, 0.1), (0.5, 0.75), (1.0, 1.0), (0.95, 0.1), (0.4, -0.7), (-0.4, -0.95)], [(None, "#FBF4C8", None), (so.oval(0.2, 0.6, (0.0, -0.05)), INK, None)], INK, brow=(0.05, 0.6), rim=1.2, line=0.5, fine=0.0084, base=0.004, shut="#FFFBE6")
    k.export(out)


if __name__ == "__main__":
    kingambit(*args())
