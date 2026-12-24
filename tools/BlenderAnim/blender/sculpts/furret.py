# Furret sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/furret.py -- <the export's Furret.glb> <out.glb>
# From its 3D picture, laid out in its pixels, read in a mirror so that it stands as its bones do, on the plane the game's front
# camera sees (skeledirge.py's Low): one long curve of a ferret, from the ear tips down a neck as wide as the head, round
# the heavy seat and up again through a tail as thick as the rest of it. Cream and chestnut by turns; the bands
# follow the bend. Round black eyes, a happy mouth, mittens and small round feet.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, srgb, smoothstep, unit, args, sibling

nf = sibling("nidoranf"); Low, hy, lx, so, Z, oval, line, eyes_at = nf.Low, nf.hy, nf.lx, nf.so, nf.Z, nf.oval, nf.line, nf.eyes_at
CREAM, CREAMDK, CREAMLT, NUT, NUTDK, MOUTH, TONGUE, INK = "#EBD2B4", "#BE9C7C", "#FBEAD2", "#9A6450", "#6E4334", "#8E2E36", "#E27A72", "#120E0C"
q = 0.00166
CAP = [(200, 118), (246, 97), (262, 91), (272, 94), (280, 110), (300, 100), (320, 97), (338, 102), (350, 115), (352, 128), (344, 142), (365, 149), (384, 171), (394, 200), (400, 240), (403, 300), (520, 300), (520, 20), (200, 20)]
BANDS = [[(236, 500), (216, 452), (210, 425), (210, 400), (222, 375), (245, 358), (268, 350), (258, 356), (242, 372), (243, 392), (255, 418), (275, 444), (300, 460), (320, 520), (240, 520)], [(188, 482), (160, 446), (141, 422), (138, 405), (145, 375), (160, 355), (190, 335), (225, 327), (262, 332), (262, 346), (225, 345), (200, 357), (180, 380), (172, 400), (172, 425), (180, 450), (206, 488)], [(100, 392), (112, 350), (122, 318), (140, 296), (170, 280), (190, 278), (215, 283), (240, 296), (250, 326), (232, 314), (215, 305), (192, 301), (165, 308), (140, 325), (126, 348), (116, 392)]]


def add_body(b, V):
    V.flesh("trunk", "body", [(318, 420, 0, 74), (326, 385, 0, 75), (335, 345, 0, 68), (342, 305, 0, 61), (342, 262, 0, 59), (336, 220, 0, 60), (326, 186, 2, 60)], CREAM, seg=36)
    V.flesh("tail", "tail", [(292, 432, -8, 54), (240, 428, -14, 57), (196, 398, -18, 62), (176, 350, -20, 62), (170, 300, -20, 55), (152, 262, -18, 43), (128, 240, -16, 26), (108, 230, -15, 12)], CREAM, seg=30)
    for i, L in enumerate(([(134, 238, -14, 22), (104, 229, -14, 14), (70, 221, -14, 0.9)], [(144, 232, -22, 18), (120, 222, -24, 11), (98, 212, -26, 0.9)], [(136, 254, -18, 18), (104, 256, -20, 11), (78, 247, -22, 0.9)], [(136, 244, -36, 18), (104, 240, -42, 11), (82, 234, -48, 0.9)])):
        V.leaf(f"tuft{i}", "tail", L, CREAM, 0.8, seg=14)
    V.flesh("armR", "armR", [(312, 282, 36, 26), (292, 302, 54, 21), (274, 320, 64, 18)], CREAM, seg=20); V.lump("handR", "armR", 267, 333, 68, (19.5, 20, 17), NUT, 0, sub=4); V.flesh("armL", "armL", [(380, 282, 22, 27), (396, 310, 34, 21), (408, 334, 40, 17)], CREAM, seg=20); V.lump("handL", "armL", 414, 353, 42, (19.5, 20, 17), NUT, 0, sub=4)
    V.lump("footR", "legR", 262, 492, 52, (30, 16, 30), CREAMLT, 0, sub=4); V.lump("footL", "legL", 368, 490, 42, (28, 15, 28), CREAMLT, 0, sub=4)
    X, Y, D = lambda P: V.pic(P)[0], lambda P: V.pic(P)[1], V.deep; top = lambda x: np.interp(x, [255, 290, 320, 350, 395, 420], [350, 325, 331, 335, 334, 333]); low = lambda x: np.interp(x, [255, 270, 285, 320, 370, 420], [351, 357, 366, 379, 386, 385])
    b.paint(lambda P: 0.45 * smoothstep(0, -60, D(P)), CREAMDK, on=["trunk", "tail"]); b.paint(lambda P: 0.55 * smoothstep(178, 196, Y(P)) * smoothstep(262, 205, Y(P)) * (D(P) > -20), CREAMDK, on=["trunk"]); b.paint(lambda P: 0.5 * np.exp(-(((np.stack(V.pic(P), 1) - (300, 400)) / (36, 26)) ** 2).sum(1)) * (D(P) > 0), CREAMLT, on=["trunk"]); b.paint(lambda P: 0.5 * smoothstep(420, 470, Y(P)), CREAMDK, on=["trunk", "tail"])
    b.paint(lambda P: smoothstep(-2.4, 2.4, Y(P) - top(X(P))) * smoothstep(2.4, -2.4, Y(P) - low(X(P))) * (X(P) > 258), NUT, on=["trunk"]); floor = [(200, 520), (243, 392), (255, 418), (275, 444), (300, 457), (325, 465), (350, 468), (378, 462), (430, 440), (430, 540), (200, 540)]; b.paint(lambda P: lx.poly_mask(X(P), Y(P), floor, edge=2.6), NUT, on=["trunk"]); b.paint(lambda P: lx.poly_mask(X(P), Y(P), CAP, edge=2.6), NUT, on=["trunk"]); b.paint(lambda P: smoothstep(-3, 3, 0.75 * (X(P) - np.interp(Y(P), [175, 215, 280, 340], [322, 336, 343, 338])) - 0.66 * D(P) - np.interp(Y(P), [180, 220, 310], [28, 38, 52])) * (Y(P) < 336) * (D(P) < 6), NUT, on=["trunk"])          # the stripe down its back
    for B in BANDS:
        b.paint(lambda P, B=B: lx.poly_mask(X(P), Y(P), B, edge=2.6), NUT, on=["tail", "trunk"] if B is BANDS[0] else ["tail"])


def add_head(b, V):
    V.lump("skull", "head", 306, 134, 10, (73, 54, 62), CREAM, 0, sub=5, fuse=True); V.flesh("nape", "head", [(350, 124, 0, 42), (350, 165, 0, 44), (334, 190, 2, 56)], CREAM, seg=26); V.flesh("earL", "head", [(362, 112, 2, 32), (394, 102, -4, 21), (422, 98, -8, 11), (442, 98, -11, 2)], CREAM, seg=22); V.flesh("earR", "head", [(284, 104, -26, 32), (300, 84, -34, 19), (314, 70, -40, 9), (326, 59, -44, 2)], CREAM, seg=22)
    X, Y, D = lambda P: V.pic(P)[0], lambda P: V.pic(P)[1], V.deep; b.paint(lambda P: 0.45 * smoothstep(160, 190, Y(P)), CREAMDK, on=["skull", "nape"]); b.paint(lambda P: np.maximum(lx.poly_mask(X(P), Y(P), CAP, edge=2.6), smoothstep(0, -8, D(P)) * smoothstep(11, 17, 0.75 * (X(P) - 306) - 0.66 * D(P))), NUT, on=["skull", "nape", "ear"]); b.paint(lambda P: 0.45 * smoothstep(-10, -60, D(P)), NUTDK, on=["skull", "nape", "ear"]); b.paint(lambda P: smoothstep(-1.4, 1.4, X(P) - 0.45 * (Y(P) - 98) - 423), CREAM, on=["earL"]); b.paint(lambda P: smoothstep(1.4, -1.4, Y(P) - 0.35 * (X(P) - 316) - 65), CREAM, on=["earR"])


def furret(src, out):
    k = Kit(src, coat="fur"); b = lx.Beast(k); V = Low(b, q, 330, 500, flip=True, slope=0.24); add_head(b, V); face = b.skin(0.0066, 4); add_body(b, V)
    M = lambda n, L, l=0.9, f=5.0: V.marks(n, "head", face, L, d=170, lift=l, fine=f); M("rim", [([(271, 129), (281, 140), (278, 147), (275, 159), (269, 163), (263, 158), (260, 146), (258, 139)], "#3A2420")], 0.8); M("maw", [([(271, 132), (278, 141), (276, 147), (273, 157), (269, 160), (265, 156), (262, 146), (261, 140)], MOUTH)], 1.6); M("tongue", [([(262, 146), (267, 142), (273, 143), (276, 147), (273, 157), (269, 160), (265, 156)], TONGUE)], 2.4); M("dash", [([(326, 147), (346, 151), (342, 160), (322, 154)], NUT), ([(319, 160), (337, 169), (330, 174), (313, 165)], NUT)])
    for n, bone, L in (("fR", "armR", [line((265, 334), (264, 342), (268, 352), w=1.3)]), ("fL", "armL", [line((416, 350), (416, 360), (410, 369), w=1.3)]), ("tR", "legR", [line((242, 482), (238, 490), (239, 499), w=1.3), line((258, 481), (254, 490), (254, 503), w=1.3)]), ("tL", "legL", [line((350, 480), (346, 488), (347, 498), w=1.3), line((366, 479), (363, 488), (364, 500), w=1.3)])):
        V.marks(n, bone, V.tree({"fR": "handR", "fL": "handL", "tR": "footR", "tL": "footL"}[n]), [(O_, NUTDK) for O_ in L], d=150, lift=0.8, fine=5)
    b.build(voxel=0.0066, smooth=4, band=0.0045, wband=0.05)
    hy.gaze(b, face, eyes_at(V, face, ((251, 117, 0.85), (315, 123, -0.10))), (13.6 * q, 13 * q), so.oval(1.0, 1.0), [(None, INK, None), (so.oval(0.42, 0.36, (0.05, 0.44)), "#FFFFFF", None)], INK, brow=(0.1, 0.5), rim=1.05, line=0.28, fine=0.0085, base=0.0016)
    k.export(out)


if __name__ == "__main__":
    furret(*args())
