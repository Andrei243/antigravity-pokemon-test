# Arcanine-Hisui sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/arcaninehisui.py -- <the export's Arcanine-Hisui.glb> <out.glb>
# From its 3D picture, laid out in its pixels on the plane the game's front camera sees (skeledirge.py's Low): a dog made of a volcano. Its
# coat is smoke: a mane of great grey leaves with embers in their cracks, curls at the cheek and down the neck, a tail like the
# cloud over a crater and another rolled up behind the heel; a horn of rock on the brow, a red mask, a laughing mouth; and
# under all that a banded orange body in full stride.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, srgb, smoothstep, unit, args, sibling

nf = sibling("nidoranf"); Low, hy, lx, so, Z, oval, line, eyes_at, across, sharp = nf.Low, nf.hy, nf.lx, nf.so, nf.Z, nf.oval, nf.line, nf.eyes_at, nf.across, nf.sharp
GREY, GREYDK, GREYLT, ORANGE, ORANGEDK, ORANGELT, BLACK, BLACKLT, MAW, TONGUE, WHITE, INNER, INK = "#7E7E74", "#55564E", "#A2A296", "#E85A30", "#A83418", "#FF8252", "#3A3A3A", "#56565A", "#7C1C22", "#F08C84", "#F8F8F6", "#B4B0B2", "#161412"
q = 0.00258


def arcaninehisui(src, out):
    k = Kit(src, coat="fur"); b = lx.Beast(k); V = sibling("frogadier").pressed(150, 320, 0.84)(b, q, 220, 502, slope=-0.42)
    own = V.on; V.on = lambda d=0.0: (lambda X_, Y_, l: own(d)(np.interp(np.asarray(X_, float), [-350, 150, 320, 820], [-270, 150, 320, 740]), Y_, l))      # the flat pieces and the marks drawn in like the rest
    V.lump("skull", "head", 104, 218, 0, (50, 38, 44), GREY, 0, sub=5, fuse=True); V.flesh("muzzle", "head", [(98, 244, 0, 34), (74, 247, 0, 25), (56, 249, 0, 17), (48, 251, 0, 10)], GREY, seg=24); V.flesh("jaw", "head", [(130, 282, 0, 30), (104, 297, 0, 20), (82, 303, 0, 12), (73, 299, 0, 7)], GREY, seg=20); face = b.skin(0.0100, 4)
    V.flesh("ruff", "head", [(136, 250, 0, 46), (150, 282, 0, 56)], GREY, seg=26); V.flesh("trunk", "body", [(160, 312, 0, 58), (208, 334, 0, 52), (256, 342, 0, 50), (276, 348, 0, 44)], ORANGE, seg=28)
    V.flesh("legR", "legR", [(196, 356, 24, 34), (188, 392, 28, 28), (180, 428, 28, 24), (178, 462, 32, 25), (174, 476, 40, 22)], ORANGE, seg=20); V.flesh("legL", "legL", [(160, 352, -26, 32), (142, 392, -32, 25), (122, 408, -36, 23), (114, 424, -36, 23)], ORANGE, seg=20); V.flesh("hindR", "hindR", [(276, 356, 20, 42), (284, 396, 26, 37), (286, 430, 28, 28), (284, 462, 30, 22)], ORANGE, seg=22); V.flesh("hindL", "hindL", [(246, 368, -24, 32), (234, 398, -30, 22), (244, 420, -30, 17), (244, 434, -24, 16)], ORANGE, seg=18)
    V.flesh("tail", "tail", [(280, 326, 0, 28), (322, 326, -8, 44), (368, 316, -12, 50)], GREY, seg=24); V.lump("cloud0", "tail", 378, 262, -10, (52, 58, 44), GREY, 0, sub=5, fuse=True); V.lump("cloud1", "tail", 378, 330, -10, (54, 30, 38), GREY, 0, sub=4, fuse=True); V.flesh("cloud2", "tail", [(410, 268, -16, 36), (438, 236, -22, 32), (448, 208, -26, 21), (462, 190, -28, 12), (476, 184, -30, 1.5)], GREY, seg=20)
    V.flesh("spat", "hindR", [(268, 464, 36, 20), (300, 466, 28, 25), (330, 458, 18, 27), (350, 438, 12, 28)], GREY, seg=20, fuse=False, surface="fur"); V.lump("spatc", "hindR", 368, 430, 10, (33, 35, 28), GREY, 0, sub=4, surface="fur"); V.lump("curl", "hindR", 370, 438, 28, (14, 14, 12), GREYLT, 0, sub=3, surface="fur")
    tree = b.skin(0.0120, 4); X, Y, D = lambda P: V.pic(P)[0], lambda P: V.pic(P)[1], V.deep; poly = lambda O_, e=2.4: (lambda P: lx.poly_mask(X(P), Y(P), O_, edge=e)); legs = ["trunk", "leg", "hind"]; g = ["skull", "muzzle", "jaw", "ruff", "tail", "cloud"]
    b.paint(lambda P: 0.5 * smoothstep(0, -46, D(P)), ORANGEDK, on=legs); b.paint(lambda P: 0.5 * smoothstep(350, 390, Y(P)), ORANGEDK, on=["trunk"]); b.paint(lambda P: 0.5 * smoothstep(4, -44, D(P)), GREYDK, on=g); b.paint(lambda P: 0.45 * smoothstep(300, 350, Y(P)), GREYDK, on=["tail", "cloud"]); b.paint(lambda P: 0.55 * np.exp(-(((X(P) - 360) / 28) ** 2 + ((Y(P) - 226) / 16) ** 2)) * (D(P) > -10), GREYLT, on=["cloud0"]); b.paint(lambda P: 0.5 * np.exp(-(((X(P) - 104) / 26) ** 2 + ((Y(P) - 190) / 10) ** 2)), GREYLT, on=["skull"]); b.paint(lambda P: 0.6 * np.exp(-(((X(P) - 272) / 14) ** 2 + ((Y(P) - 380) / 26) ** 2)) * (D(P) > 0), ORANGELT, on=["hindR"]); b.paint(lambda P: 0.6 * np.exp(-(((X(P) - 174) / 12) ** 2 + ((Y(P) - 440) / 22) ** 2)) * (D(P) > 0), ORANGELT, on=["legR"])
    for n, O_ in (("legR", [(174, 357), (200, 361), (232, 372), (232, 394), (200, 378), (183, 373), (170, 386), (164, 372)]), ("legR", [(166, 402), (190, 402), (222, 390), (222, 414), (195, 418), (177, 426), (152, 412)]), ("hindR", [(292, 322), (312, 338), (290, 358), (278, 350)]), ("hindR", [(266, 384), (330, 358), (330, 376), (270, 397), (276, 390)]), ("hindR", [(280, 418), (328, 390), (326, 408), (286, 428)]), ("legL", [(150, 384), (176, 384), (172, 408), (150, 414), (140, 404)]), ("hindL", [(216, 380), (262, 374), (262, 392), (216, 392)])):
        b.paint(poly(O_), BLACK, on=[n])
    M = lambda n, L, l=0.9, f=8.0, bone="head", t=face, d=190: V.marks(n, bone, t, L, d=d, lift=l, fine=f)
    M("mask", [([(66, 236), (80, 230), (100, 220), (117, 222), (114, 202), (122, 212), (128, 220), (136, 210), (146, 222), (132, 236), (112, 243), (92, 241), (76, 238)], ORANGE), (sharp([(76, 196), (74, 210), (68, 218), (68, 232), (62, 232), (62, 218), (58, 214), (66, 208)]), ORANGE)])
    V.lump("browR", "head", 86, 222, 36, (22, 9, 10), GREY, -22, sub=3, surface="fur"); V.lump("nose", "head", 47, 247, 6, (8, 7, 9), BLACK, 0, sub=3, surface="shell")
    V.flesh("maw", "head", [(118, 264, 8, 16), (98, 276, 12, 17), (80, 285, 10, 13)], MAW, seg=16, fuse=False, surface="skin"); V.flesh("tongue", "head", [(112, 270, 24, 8), (96, 280, 27, 11), (79, 290, 23, 7)], TONGUE, seg=14, fuse=False, surface="skin"); M("lip", [(line((68, 265), (82, 264), (96, 262), (112, 258), (128, 252), w=2.2), INK)])
    F = lambda n, bone, L, c, f=0.45, s=12, **kw: V.leaf(n, bone, L, c, f, seg=s, **kw)
    F("fang0", "head", [(68, 262, 22, 4), (69, 267, 23, 3), (69, 273, 23, 0.8)], WHITE, 0.9, 8, surface="shell"); F("fang1", "head", [(52, 264, 14, 3), (52, 269, 14, 2.4), (52, 274, 14, 0.8)], WHITE, 0.9, 8, surface="shell")
    F("horn", "head", [(94, 194, 0, 15), (88, 168, 0, 10), (82, 138, 0, 1)], GREY, 0.9, surface="shell"); F("tuftR", "head", [(128, 206, 26, 11), (127, 190, 26, 7), (124, 174, 25, 0.9)], GREY, 0.8); F("tuftL", "head", [(66, 214, -16, 9), (62, 204, -18, 6), (58, 192, -19, 0.9)], GREY, 0.8)
    for t, s, O_, I in (("R", 1, [(122, 216), (136, 197), (150, 188), (184, 185), (174, 208), (158, 223), (128, 224)], [(134, 212), (144, 198), (154, 193), (175, 191), (166, 206), (154, 217), (134, 217)]), ("L", -1, [(72, 236), (60, 220), (50, 215), (39, 225), (48, 242), (62, 246)], [(64, 234), (56, 223), (50, 221), (45, 226), (51, 238)])):
        V.sail("ear" + t, "head", O_, ORANGE, lambda X_, Y_, s=s: s * (34 if s > 0 else 26) + 0 * np.asarray(X_, float), 4, fine=9, surface="fur"); V.sail("earin" + t, "head", I, INNER, lambda X_, Y_, s=s: (38.6 if s > 0 else -21.4) + 0 * np.asarray(X_, float), 1.4, fine=9, surface="skin")
    V.lump("cheek", "head", 156, 250, 44, (20, 21, 14), GREY, 0, sub=4, surface="fur"); V.lump("cheekL", "head", 150, 252, -44, (20, 21, 14), GREY, 0, sub=3, surface="fur")
    for i, (x, y, r) in enumerate(((170, 236, 22), (198, 248, 17), (222, 260, 13))):
        V.lump(f"curlb{i}", "body" if i else "head", x, y, 0, (r, r, r), GREY, 0, sub=4, surface="fur")
    LV = (("a", "head", [(112, 318, 10, 12), (82, 344, 24, 23), (60, 374, 28, 20), (36, 403, 28, 1.4)]), ("b", "head", [(134, 318, 34, 15), (126, 346, 46, 27), (124, 376, 52, 26), (143, 417, 46, 1.4)]), ("c", "body", [(156, 292, 48, 18), (182, 318, 58, 27), (206, 340, 58, 20), (229, 366, 54, 1.4)]), ("d", "body", [(196, 298, 40, 18), (228, 322, 50, 24), (254, 340, 50, 17), (275, 357, 46, 1.4)]), ("e", "body", [(166, 268, 48, 16), (206, 288, 56, 23), (252, 294, 54, 17), (292, 287, 48, 1.4)]), ("f", "body", [(174, 254, 36, 12), (214, 262, 42, 17), (256, 268, 40, 12), (294, 259, 36, 1.4)]), ("g", "body", [(222, 296, 30, 12), (262, 308, 38, 16), (296, 308, 36, 9), (321, 301, 34, 1.2)]))
    for n, bone, L in LV:
        F("leaf" + n, bone, L, GREY if n in "aceg" else "#74746A", 0.42, 14); F("leafx" + n, bone, [(x, y, -d, r) for x, y, d, r in L], GREYDK if n in "bdf" else "#6A6A60", 0.42, 9)
    F("spur", "legR", [(214, 414, 30, 9), (208, 432, 36, 9), (190, 454, 38, 1)], GREY, 0.5, 9); F("spur1", "legR", [(206, 432, 34, 7), (222, 418, 32, 8), (242, 412, 30, 1)], GREY, 0.5, 9)
    lt = V.tree("leafa", "leafb", "leafc", "leafd", "leafe", "leaff"); E_ = lambda P: sharp(P)
    M("ember", [(E_([(88, 317), (80, 334), (63, 358), (64, 344), (74, 326)]), ORANGE), (E_([(124, 318), (127, 332), (122, 348), (117, 360), (114, 344), (118, 330)]), ORANGE)], 1.2, 9, "head", lt); M("emberb", [(E_([(163, 300), (180, 306), (190, 316), (196, 324), (180, 319), (170, 311)]), ORANGE), (E_([(199, 273), (222, 274), (245, 284), (222, 285), (206, 280)]), ORANGE), (E_([(202, 254), (226, 254), (251, 258), (226, 259)]), ORANGE)], 1.2, 9, "body", lt)
    M("vein", [(line((52, 354), (50, 374), (42, 394), w=1.2), GREYDK), (line((76, 364), (66, 380), (54, 392), w=1.2), GREYDK), (line((104, 366), (112, 388), (134, 410), w=1.2), GREYDK), (line((134, 358), (128, 380), (140, 404), w=1.2), GREYDK)], 1.0, 9, "head", lt); M("veinb", [(line((208, 320), (218, 340), (226, 358), w=1.2), GREYDK), (line((244, 320), (262, 338), (272, 352), w=1.2), GREYDK), (line((244, 284), (268, 288), (286, 287), w=1.2), GREYDK)], 1.0, 9, "body", lt)
    ct = V.tree("cheek", "spatc", "curl"); M("swirl", [(line((154, 230), (168, 236), (168, 252), (160, 256), w=1.6), GREYDK)], 1.0, 8, "head", ct); M("swirl2", [(line((384, 408), (396, 424), (392, 442), w=1.6), GREYDK)], 1.0, 8, "hindR", ct); M("swirl3", [(line((384, 208), (408, 222), (416, 240), (410, 258), w=1.8), GREYDK), (line((394, 220), (406, 232), (407, 250), w=1.6), GREYDK), (line((388, 238), (396, 252), (386, 266), (374, 262), w=1.6), GREYDK)], 1.0, 9, "tail", tree)
    for bone, C in (("legR", ((160, 478, 52), (177, 482, 56), (195, 479, 50))), ("legL", ((100, 432, -22), (114, 437, -18), (128, 434, -24))), ("hindL", ((232, 436, -14), (244, 440, -10), (256, 438, -16)))):
        for i, (x, y, d) in enumerate(C):
            V.lump(f"toe{bone}{i}", bone, x, y, d, (10, 9, 10), ORANGE, 0, sub=3, surface="fur")
    V.lump("foot", "hindR", 284, 488, 42, (32, 13, 22), ORANGE, 0, sub=4, surface="fur")
    for i, (x, d) in enumerate(((262, 58), (277, 62), (293, 58))):
        V.lump(f"toeh{i}", "hindR", x, 489, d, (10, 11, 10), ORANGE, 0, sub=3, surface="fur")
    b.build(voxel=0.0136, smooth=4, band=0.006, wband=0.055)
    hy.gaze(b, face, eyes_at(V, face, ((92, 228, 0.30),)) + [across(V, face, 64, 230, tip=0.9, turn=-0.4)], (13 * q, 9 * q), [(-1.0, -0.5), (-0.3, 0.2), (0.4, 0.8), (1.0, 1.0), (0.95, -0.7), (0.0, -0.95), (-0.8, -0.9)], [(None, WHITE, None), (so.oval(0.46, 0.90, (-0.25, -0.15)), "#5C6064", None), (so.oval(0.20, 0.42, (-0.25, -0.12)), INK, None), (so.oval(0.13, 0.22, (-0.36, 0.20)), "#FFFFFF", None)], INK, brow=(0.05, 0.4), rim=1.12, line=0.45, fine=0.0110, base=0.0040)
    k.export(out)


if __name__ == "__main__":
    arcaninehisui(*args())
