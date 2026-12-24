# Lucario-Mega sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/lucariomega.py -- <the export's Lucario-Mega.glb> <out.glb>
# From its 3D picture, laid out in its pixels on the plane the game's front camera sees (skeledirge.py's Low): a fighter who has stopped
# holding back. He stands square with his fists down and his head turned to whoever is next; the sensors behind his ears stream like
# scarves, two of them red to the ends; a cream vest with a torn hem and a cream brush of a tail; black running down arms and thighs
# like ink, hands and feet red to the wrist and shin, and steel spikes on all of them.
#
# drawn_in(lo, hi, f, up) serves the other forms too: an easel for a picture too wide for the board, its marks and flat pieces with it.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, srgb, smoothstep, unit, args, sibling

import sculptkit; sculptkit.share_siblings()          # the long line it borrows from is read once
nf = sibling("nidoranf"); Low, hy, lx, so, Z, oval, line, eyes_at, across, sharp = nf.Low, nf.hy, nf.lx, nf.so, nf.Z, nf.oval, nf.line, nf.eyes_at, nf.across, nf.sharp
strand = sibling("zoroarkhisui").strand
BLUE, BLUEDK, BLUELT, SLATE, SLATEDK, SLATELT, RED, REDDK, CREAM, CREAMDK, CREAMLT, STEEL, ORANGE, INK = "#1E80B4", "#125478", "#3CA6DC", "#4E5054", "#303236", "#6E7278", "#CC2A30", "#8E161E", "#F0DE92", "#C8AE5C", "#FCF2BC", "#E8EAEC", "#F0541C", "#141418"
q = 0.00257


def drawn_in(lo, hi, f, up=1.0, base=Low):
    class Drawn(base):
        GX = np.array([lo - 900.0, lo, hi, hi + 900.0]); GO = np.array([lo - 900.0 * f, lo, hi, hi + 900.0 * f])

        def at(V, X, Y, d=0.0):
            return base.at(V, float(np.interp(X, V.GX, V.GO)), V.g - (V.g - Y) * up, d)

        def on(V, d=0.0):
            own = base.on(V, d); return lambda X, Y, l: own(np.interp(np.asarray(X, float), V.GX, V.GO), V.g - (V.g - np.asarray(Y, float)) * up, l)

        def pic(V, P):
            X, Y = base.pic(V, P); return np.interp(X, V.GO, V.GX), V.g - (V.g - Y) / up
    return Drawn


def lucariomega(src, out):
    k = Kit(src, coat="fur"); b = lx.Beast(k); V = Low(b, q, 208, 500, slope=-0.12)
    V.lump("skull", "head", 214, 104, 4, (37, 35, 36), SLATE, 0, sub=5, fuse=True); V.flesh("muzzle", "head", [(222, 118, 16, 26), (238, 124, 32, 17), (250, 127, 42, 10), (257, 126, 46, 5)], SLATE, seg=22); face = b.skin(0.0100, 4)
    V.flesh("earL", "earL", [(199, 92, 2, 16), (199, 62, -2, 15), (205, 34, -6, 9.5), (211, 8, -8, 1.6)], BLUE, seg=18); V.flesh("earR", "earR", [(236, 86, -8, 13), (240, 62, -12, 13.5), (249, 40, -16, 9), (258, 19, -18, 1.6)], BLUE, seg=18); V.flesh("neck", "head", [(212, 132, 0, 22), (210, 156, 0, 19)], CREAM, seg=20)
    V.flesh("vest", "body", [(210, 166, 0, 23), (208, 192, 0, 25), (208, 222, 0, 21), (207, 246, 0, 27)], CREAM, seg=24); V.flesh("hips", "body", [(207, 262, 0, 34), (207, 288, 0, 36)], BLUE, seg=26)
    V.flesh("legL", "legL", [(184, 296, 2, 33), (166, 326, 6, 32), (160, 358, 6, 22), (156, 386, 4, 15.5), (156, 418, 2, 13), (148, 446, 6, 14), (140, 466, 14, 15)], BLUE, seg=22); V.flesh("legR", "legR", [(232, 296, 2, 33), (256, 326, 4, 32), (270, 360, 2, 21), (284, 390, 0, 15.5), (298, 420, -2, 14), (308, 446, 2, 15.5), (311, 466, 12, 17)], BLUE, seg=22)
    V.flesh("armL", "armL", [(180, 184, 2, 12), (160, 210, 6, 12.5), (142, 238, 10, 16), (122, 268, 14, 19), (112, 294, 16, 19)], SLATE, seg=20); V.flesh("armR", "armR", [(242, 184, 2, 12), (266, 212, 4, 12.5), (288, 242, 6, 16), (310, 272, 8, 19), (322, 298, 10, 19)], SLATE, seg=20); body = b.skin(0.0120, 4)
    X, Y, D = lambda P: V.pic(P)[0], lambda P: V.pic(P)[1], V.deep; poly = lambda O_, e=2.0: (lambda P: lx.poly_mask(X(P), Y(P), O_, edge=e)); p_ = lambda on, O_, c, e=2.0: b.paint(poly(O_, e), c, on=on)
    p_(["skull", "muzzle"], [(170, 104), (190, 106), (207, 119), (199, 127), (230, 122), (262, 131), (256, 150), (212, 170), (170, 150)], BLUE); p_(["skull"], [(208, 68), (226, 74), (237, 90), (242, 108), (228, 100), (215, 87)], BLUE); p_(["skull"], [(233, 68), (248, 80), (256, 96), (253, 106), (246, 90)], BLUE)
    b.paint(lambda P: smoothstep(-2, 2, Y(P) - np.interp(X(P), [120, 145, 165, 178, 192, 250, 262, 280, 300], [330, 372, 386, 380, 340, 340, 372, 384, 388])), SLATE, on=["leg"]); b.paint(lambda P: smoothstep(2, -2, X(P) - np.interp(Y(P), [270, 300, 326, 350, 380], [176, 146, 135, 142, 156])), SLATE, on=["legL", "hips"]); b.paint(lambda P: smoothstep(-2, 2, X(P) - np.interp(Y(P), [262, 285, 300, 325, 350, 380], [226, 228, 246, 266, 258, 256])) * smoothstep(-2, 2, np.interp(Y(P), [262, 300, 330, 380], [256, 276, 284, 300]) - X(P)), SLATE, on=["legR", "hips"])
    p_(["legL"], [(147, 410), (156, 446), (160, 470), (160, 500), (100, 500), (120, 440)], RED); p_(["legR"], [(286, 404), (302, 424), (330, 446), (344, 500), (270, 500), (284, 446)], RED)
    p_(["armL"], [(180, 176), (174, 200), (154, 212), (164, 218), (150, 232), (152, 210), (164, 184)], BLUE); p_(["armR"], [(246, 176), (264, 192), (270, 212), (262, 210), (276, 236), (258, 214), (244, 200)], BLUE); p_(["armL"], [(136, 226), (126, 262), (121, 286), (140, 290), (134, 320), (88, 320), (90, 262), (116, 236)], RED); p_(["armR"], [(292, 232), (306, 262), (308, 288), (296, 290), (300, 324), (350, 324), (344, 272), (318, 246)], RED)
    for on, c in ((["skull", "muzzle", "leg", "arm", "hips"], INK), (["vest", "neck"], CREAMDK)):
        b.paint(lambda P: 0.42 * smoothstep(2, -34, D(P)), c, on=on)
    b.paint(lambda P: 0.6 * np.exp(-(((X(P) - 166) / 10) ** 2 + ((Y(P) - 326) / 16) ** 2)) * (D(P) > 0), BLUELT, on=["legL"]); b.paint(lambda P: 0.6 * np.exp(-(((X(P) - 242) / 9) ** 2 + ((Y(P) - 318) / 16) ** 2)) * (D(P) > 0), BLUELT, on=["legR"])
    F = lambda n, bone, L, c, f=0.6, s=10, **kw: V.leaf(n, bone, L, c, f, seg=s, **kw)
    F("earLi", "earL", [(209, 74, 19, 3), (209, 58, 15, 7), (210, 42, 8, 0.9)], SLATE, 0.4); F("earRi", "earR", [(243, 74, 5, 3), (246, 62, 1, 7), (253, 48, -6, 0.9)], SLATE, 0.4)
    SR = [(0, SLATE), (0.60, SLATE), (0.64, RED), (1, RED)]
    for i, (L, c) in enumerate((([(238, 108, -16, 8), (276, 110, -22, 7.5), (306, 116, -26, 10), (322, 104, -28, 11), (320, 84, -30, 11), (338, 78, -30, 13), (366, 82, -30, 17), (388, 82, -30, 15), (394, 82, -30, 13.5)], SR), ([(240, 128, -14, 8), (276, 140, -20, 8), (310, 148, -24, 10.5), (340, 142, -26, 11.5), (354, 126, -26, 11.5), (384, 124, -26, 15), (414, 128, -26, 17), (432, 128, -26, 14), (437, 128, -26, 13)], SR), ([(232, 88, -22, 7), (264, 84, -30, 8), (286, 66, -34, 11), (306, 56, -36, 12.5), (317, 54, -36, 12)], SLATE), ([(200, 92, -20, 7), (172, 92, -26, 9), (154, 92, -30, 13), (143, 95, -30, 12.5)], SLATE), ([(196, 106, -18, 6), (166, 110, -24, 7), (142, 118, -26, 9), (146, 138, -26, 13), (162, 146, -24, 14), (184, 142, -20, 9)], SLATE))):
        strand(V, f"scarf{i}", "head", L, c, seg=16)
    for i, (x0, y0, d0, x, y, d, w) in enumerate(((198, 158, 18, 167, 135, 22, 13), (196, 162, 22, 176, 150, 30, 12), (200, 160, 24, 186, 132, 20, 11), (222, 158, 20, 276, 116, 18, 14), (222, 162, 22, 292, 128, 14, 16), (222, 166, 20, 280, 154, 16, 15), (208, 164, 26, 206, 176, 34, 12), (214, 162, 26, 232, 148, 36, 10), (206, 160, -20, 180, 150, -36, 14), (216, 160, -20, 244, 148, -36, 14), (210, 164, -22, 212, 184, -34, 14))):
        F(f"collar{i}", "body", [(x0, y0, d0, w * 0.8), ((x0 + x) / 2, (y0 + y) / 2, (d0 + d) / 2 + 5, w), (x, y, d, 1)], CREAM if i % 3 else CREAMLT)
    for i, (x0, y0, d0, x, y, d, w) in enumerate(((186, 240, 12, 153, 278, 14, 16), (194, 244, 22, 182, 273, 38, 14), (208, 244, 24, 207, 262, 38, 14), (222, 244, 22, 218, 274, 40, 14), (228, 240, 12, 253, 273, 16, 17), (190, 244, -16, 172, 276, -34, 17), (208, 246, -22, 207, 280, -42, 17), (226, 244, -16, 244, 276, -34, 17))):
        F(f"hem{i}", "body", [(x0, y0, d0, w), ((x0 + x) / 2, (y0 + y) / 2, (d0 + d) / 2 + (4 if d > 0 else -4), w * 0.95), (x, y, d, 1)], CREAM if i % 2 else CREAMLT, 0.5)
    for n, x, w in (("L", 182, 12), ("R", 236, 15)):
        V.lump("plate" + n, "body", x, 187, 4, (w, 27, 21), SLATE, 0, sub=4, surface="fur")
    T = [(0, CREAMDK), (0.4, CREAM), (1, CREAMLT)]
    for i, L in enumerate(([(216, 276, -26, 22), (246, 288, -38, 44), (290, 278, -48, 44), (340, 256, -56, 27), (380, 238, -60, 13), (411, 227, -62, 1)], [(230, 300, -36, 20), (262, 316, -46, 32), (310, 296, -54, 26), (354, 270, -58, 14), (391, 257, -60, 1)], [(260, 262, -40, 18), (300, 236, -50, 17), (338, 220, -54, 11), (367, 211, -56, 1)], [(244, 256, -36, 14), (272, 234, -42, 12), (296, 214, -46, 1)], [(222, 300, -30, 18), (230, 326, -34, 22), (262, 338, -40, 18), (290, 334, -44, 1)])):
        strand(V, f"brush{i}", "tail", L, T, 0.62, seg=14)
    S_ = lambda n, bone, L: V.leaf(n, bone, L, STEEL, 0.95, seg=12, surface="metal")
    S_("sp0", "body", [(204, 191, 20, 9), (197, 191, 34, 6.5), (185, 190, 48, 0.9)]); S_("sp1", "body", [(180, 180, 22, 5), (178, 180, 28, 3.6), (171, 180, 34, 0.8)]); S_("sp2", "body", [(234, 180, 24, 5), (234, 180, 30, 3.8), (236, 180, 37, 0.8)])
    for i, (bone, L) in enumerate((("armL", [(102, 288, 18, 12), (90, 297, 18, 8), (71, 309, 16, 0.9)]), ("armL", [(114, 256, 14, 8), (106, 256, 14, 6), (94, 254, 12, 0.9)]), ("armR", [(332, 290, 12, 12), (344, 297, 12, 8), (361, 307, 10, 0.9)]), ("armR", [(314, 258, 12, 8), (324, 258, 12, 6), (337, 258, 10, 0.9)]), ("legL", [(122, 466, 28, 13), (112, 450, 32, 9), (101, 429, 32, 0.9)]), ("legL", [(138, 442, 18, 7), (133, 434, 20, 5), (125, 424, 20, 0.9)]), ("legR", [(309, 466, 30, 12), (309, 450, 35, 8.5), (309, 431, 35, 0.9)]), ("legR", [(301, 440, 16, 6), (301, 431, 19, 4.6), (300, 419, 19, 0.9)]))):
        S_(f"stud{i}", bone, L)
    for bone, C in (("legL", ((94, 480, 28, 12), (110, 483, 40, 13), (128, 484, 46, 14))), ("legR", ((289, 483, 36, 14), (312, 485, 44, 14), (335, 483, 34, 13)))):
        a = (142, 474, 14, 17) if bone == "legL" else (311, 474, 12, 20)
        for i, (x, y, d, r) in enumerate(C):
            V.flesh(f"toe{bone}{i}", bone, [a, ((a[0] + x) / 2, (a[1] + y) / 2 + 1, (a[2] + d) / 2, r + 1), (x, y, d, r)], RED if i % 2 == 0 else "#D43238", seg=16, per=4, fuse=False, surface="fur")
    for bone, C in (("armL", ((106, 304, 28), (118, 306, 30), (129, 302, 26))), ("armR", ((310, 306, 24), (322, 309, 26), (335, 306, 18)))):
        for i, (x, y, d) in enumerate(C):
            V.lump(f"knuckle{bone}{i}", bone, x, y, d, (8, 11, 9), RED, 0, sub=3, surface="fur")
    V.lump("nose", "head", 259, 124, 47, (5, 4, 4), INK, 0, sub=2, surface="shell"); V.marks("mouth", "head", face, [(line((222, 142), (236, 141), (250, 136), w=1.0), SLATEDK)], d=140, lift=0.8, fine=5)
    b.build(voxel=0.0125, smooth=4, band=0.0055, wband=0.045)
    hy.gaze(b, face, eyes_at(V, face, ((247, 109, 0.85), (222, 111, -0.10))), (14 * q, 9.5 * q), [(-1.0, -0.72), (-0.3, 0.16), (0.4, 0.80), (1.0, 1.05), (0.92, 0.0), (0.4, -0.85), (-0.4, -1.0)], [(None, "#FFFFFF", None), (so.oval(0.48, 0.95, (-0.12, -0.12)), ORANGE, None), (so.oval(0.17, 0.42, (-0.14, -0.10)), INK, None)], INK, brow=(0.05, 0.4), rim=1.14, line=0.45, fine=0.0090, base=0.0028)
    k.export(out)


if __name__ == "__main__":
    lucariomega(*args())
