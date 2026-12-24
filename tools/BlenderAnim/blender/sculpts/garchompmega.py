# Garchomp-Mega sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/garchompmega.py -- <the export's Garchomp-Mega.glb> <out.glb>
# From its 3D picture, laid out in its pixels on the plane the game's front camera sees (skeledirge.py's Low): a land shark whose fins have
# melted into scythes. They hang from its raised wrists, red with an indigo heart, longer than its legs; the head is a hammer, a
# yellow star on its point and an engine to each side, the red throat gaping; white thorns run down both edges of a red breast to
# a yellow shield; bent legs like a jumping toad's, spiked at the knee; a tail with three points.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, srgb, smoothstep, unit, args, sibling

import sculptkit; sculptkit.share_siblings()          # the long line it borrows from is read once
nf = sibling("nidoranf"); Low, hy, lx, so, Z, oval, line, eyes_at, across, sharp = nf.Low, nf.hy, nf.lx, nf.so, nf.Z, nf.oval, nf.line, nf.eyes_at, nf.across, nf.sharp
lm = sibling("lucariomega")
INDIGO, INDIGODK, INDIGOLT, RED, REDDK, YELLOW, YELLOWDK, WHITE, MAW, INK = "#5A5688", "#36335A", "#7C78B0", "#EC4A36", "#A8281C", "#F6B80C", "#C08A04", "#F6F6F8", "#7E1C20", "#14121C"
q = 0.00320


def garchompmega(src, out):
    k = Kit(src, coat="skin"); b = lx.Beast(k); V = lm.drawn_in(120, 290, 0.74)(b, q, 212, 500, slope=-0.26)
    V.lump("skull", "head", 214, 178, 4, (40, 24, 34), INDIGO, 6, sub=5, fuse=True); V.flesh("prow", "head", [(208, 172, 4, 24), (190, 164, 8, 16), (176, 158, 10, 9), (167, 153, 10, 2)], INDIGO, seg=22); face = b.skin(0.0110, 4); V.flesh("neck", "head", [(232, 196, -6, 22), (226, 222, -2, 25)], INDIGO, seg=22)
    V.flesh("trunk", "body", [(214, 246, 0, 38), (206, 272, 0, 42), (202, 304, 0, 36), (202, 336, 0, 36)], INDIGO, seg=26); V.lump("belly", "body", 218, 384, 0, (62, 48, 54), INDIGO, 0, sub=5, fuse=True); V.lump("thighR", "legR", 256, 392, 30, (33, 48, 34), INDIGO, 0, sub=4, fuse=True); V.lump("thighL", "legL", 142, 392, -12, (40, 42, 36), INDIGO, 0, sub=4, fuse=True)
    V.flesh("legR", "legR", [(278, 422, 28, 26), (292, 446, 30, 21), (296, 470, 32, 22), (297, 484, 38, 22)], INDIGO, seg=20); V.flesh("legL", "legL", [(150, 420, -8, 24), (154, 440, -4, 17), (142, 456, 4, 18), (126, 472, 14, 17), (112, 480, 24, 14)], INDIGO, seg=20)
    V.flesh("armL", "armL", [(182, 258, -8, 15), (152, 276, -4, 11), (124, 290, 2, 11), (114, 300, 6, 9.5), (110, 284, 8, 8), (107, 262, 8, 7.5), (110, 246, 8, 8)], INDIGO, seg=16); V.flesh("armR", "armR", [(236, 262, 10, 16), (268, 282, 22, 11), (296, 294, 32, 11), (314, 300, 38, 9.5), (318, 284, 40, 8), (318, 262, 40, 7.5), (322, 240, 40, 8)], INDIGO, seg=16)
    V.flesh("tail", "tail", [(258, 408, -10, 38), (304, 414, -20, 26), (346, 411, -28, 20), (380, 402, -32, 14), (400, 396, -34, 12)], INDIGO, seg=22); tree = b.skin(0.0130, 4)
    X, Y, D = lambda P: V.pic(P)[0], lambda P: V.pic(P)[1], V.deep; on = ["skull", "prow", "neck", "trunk", "belly", "thigh", "leg", "arm", "tail"]; poly = lambda O_, e=2.6: (lambda P: lx.poly_mask(X(P), Y(P), O_, edge=e) * smoothstep(-6, 2, D(P)))
    b.paint(lambda P: 0.5 * smoothstep(0, -50, D(P)), INDIGODK, on=on); b.paint(lambda P: 0.45 * smoothstep(400, 440, Y(P)), INDIGODK, on=["belly", "thigh", "tail"]); b.paint(lambda P: 0.6 * np.exp(-(((X(P) - 256) / 16) ** 2 + ((Y(P) - 372) / 20) ** 2)) * (D(P) > 0), INDIGOLT, on=["thighR"]); b.paint(lambda P: 0.6 * np.exp(-(((X(P) - 214) / 30) ** 2 + ((Y(P) - 164) / 8) ** 2)), INDIGOLT, on=["skull"])
    b.paint(poly([(196, 214), (232, 214), (230, 240), (240, 268), (234, 298), (221, 318), (216, 346), (196, 330), (176, 344), (182, 306), (172, 276), (180, 250), (200, 236)]), RED, on=["neck", "trunk", "belly"])
    M = lambda n, bone, t, L, l=1.0, f=8.0, d=190: V.marks(n, bone, t, L, d=d, lift=l, fine=f)
    M("shield", "body", tree, [(sharp([(197, 306), (201, 332), (216, 350), (181, 376), (167, 356), (171, 338)]), YELLOW)]); b.paint(lambda P: lx.poly_mask(X(P), Y(P), [(155, 140), (190, 144), (214, 156), (195, 161), (204, 177), (185, 171), (181, 192), (173, 174), (155, 166)], edge=1.6), YELLOW, on=["prow", "skull"]); M("vline", "body", tree, [(line((164, 374), (174, 388), (184, 397), (202, 386), (220, 366), w=1.3), INDIGODK)])
    M("rings", "tail", tree, [(line((362, 402), (365, 409), (364, 417), w=1.5), INDIGODK), (line((378, 400), (381, 405), (380, 411), w=1.5), INDIGODK)]); M("shinR", "legR", tree, [(line((279, 448), (294, 446), (309, 448), w=1.5), INDIGODK), (line((276, 461), (296, 458), (315, 462), w=1.5), INDIGODK)]); M("shinL", "legL", tree, [(line((134, 447), (148, 453), (157, 466), w=1.5), INDIGODK)])
    M("socket", "head", face, [(sharp([(202, 185), (207, 177), (225, 178), (223, 186), (210, 188)]), INK)], 0.8)
    # Jaws
    V.flesh("jaw", "jaw", [(248, 200, 2, 13), (232, 212, 12, 14), (214, 219, 22, 13), (200, 225, 28, 9), (194, 230, 29, 5)], RED, seg=18, fuse=False, surface="skin"); V.lump("maw", "head", 213, 203, 18, (20, 12, 16), MAW, -8, sub=4, surface="skin")
    F = lambda n, bone, L, c, f=0.9, s=9, **kw: V.leaf(n, bone, L, c, f, seg=s, **{"surface": "shell", **kw})
    for i, (x, y, d, u) in enumerate(((204, 196, 32, 7), (212, 197, 32, 7), (221, 199, 30, 6), (195, 198, 30, 6), (202, 214, 33, -6), (210, 212, 34, -6), (218, 210, 32, -6), (194, 216, 32, -5))):
        F(f"tooth{i}", "head" if u > 0 else "jaw", [(x, y - u * 0.3, d, 3.6), (x, y + u * 0.3, d + 1, 3.0), (x, y + u, d, 0.8)], WHITE)
    for n, L in (("R", [(228, 151, 16, 2), (244, 157, 20, 12), (262, 169, 20, 15), (278, 181, 18, 9), (291, 187, 16, 1.5)]), ("L", [(140, 167, -14, 2), (154, 173, -16, 11.5), (172, 183, -16, 14.5), (188, 193, -14, 13)])):
        V.roll("engine" + n, "head", L, INDIGO, seg=18, surface="skin")
    ET = V.tree("engine"); M("enR", "head", ET, [(line((262, 155), (263, 168), (254, 180), w=1.2), INDIGODK), (line((278, 168), (277, 178), (271, 186), w=1.2), INDIGODK)]); M("enL", "head", ET, [(line((172, 176), (174, 186), (168, 194), w=1.2), INDIGODK)])
    # The scythes
    for n, bone, d, O_, I in (("L", "armL", 12, [(127, 224), (112, 219), (95, 218), (72, 230), (50, 253), (32, 285), (20, 325), (13, 374), (40, 325), (62, 295), (82, 280), (100, 278), (110, 268), (112, 250)], [(114, 240), (95, 239), (74, 250), (56, 276), (40, 312), (62, 288), (80, 276), (102, 276), (112, 262)]), ("R", "armR", 44, [(341, 199), (332, 191), (322, 189), (305, 198), (285, 222), (268, 255), (252, 300), (240, 340), (231, 378), (252, 335), (272, 300), (290, 273), (308, 260), (318, 262), (322, 240), (328, 238)], [(329, 217), (318, 216), (302, 228), (288, 250), (275, 280), (265, 301), (285, 272), (305, 258), (324, 256)])):
        V.sail("scythe" + n, bone, O_, RED, d, 4.5, fine=12, smooth=3)
        for f in (1, -1):
            V.sail(f"heart{n}{f}", bone, I, INDIGO, d + f * 4.4, 1.6, fine=12, smooth=3)
    V.sail("finR", "body", [(238, 246), (262, 232), (300, 217), (340, 212), (391, 221), (361, 238), (326, 238), (344, 248), (326, 259), (296, 256), (262, 268)], INDIGO, -38, 5, fine=12); V.sail("finL", "body", [(238, 246), (252, 236), (284, 226), (330, 226), (300, 240), (312, 252), (280, 256), (262, 268)], INDIGODK, -58, 5, fine=12)
    for i, (x0, y0, x, y) in enumerate(((184, 254, 164, 246), (176, 274, 156, 275), (180, 294, 157, 297), (182, 312, 164, 313), (178, 332, 161, 328), (232, 256, 251, 250), (240, 274, 248, 276), (234, 296, 242, 299), (224, 314, 232, 317), (218, 332, 225, 331))):
        F(f"thorn{i}", "body", [(x0, y0, 26 if x < 200 else 24, 9), ((x0 + x) / 2, (y0 + y) / 2, 31, 7.5), (x + (0 if x < 200 else 6), y, 34, 0.9)], WHITE, 0.6)
    for i, (bone, L, c) in enumerate((("legL", [(112, 402, -6, 15), (96, 402, -4, 11), (72, 402, -2, 0.9)], RED), ("legL", [(120, 372, 0, 11), (115, 364, 2, 8), (106, 350, 2, 0.9)], WHITE), ("legL", [(142, 356, -6, 10), (138, 346, -6, 8), (130, 330, -6, 0.9)], WHITE), ("legR", [(272, 408, 54, 11), (276, 412, 66, 8), (280, 420, 82, 0.9)], RED), ("legR", [(252, 376, 58, 9), (256, 380, 68, 6.5), (262, 388, 80, 0.9)], WHITE), ("legR", [(242, 356, 52, 8), (246, 358, 62, 6), (250, 364, 72, 0.9)], WHITE))):
        F(f"spike{i}", bone, L, c)
    for i, L in enumerate(([(394, 402, -34, 12), (400, 372, -38, 14), (424, 348, -42, 9), (467, 329, -46, 1)], [(394, 400, -34, 12), (420, 409, -38, 13), (460, 409, -42, 8), (500, 395, -46, 1)], [(392, 398, -34, 11), (420, 391, -36, 8), (447, 380, -38, 1)])):
        F(f"fluke{i}", "tail", L, INDIGO, 0.8, 12, surface="skin")
    for i, (bone, L) in enumerate((("legR", [(290, 474, 38, 16), (281, 482, 50, 11)]), ("legR", [(296, 474, 40, 16), (296, 484, 56, 11.5)]), ("legR", [(302, 474, 38, 16), (311, 482, 50, 11)]), ("legL", [(128, 470, 16, 14), (110, 475, 27, 10.5)]), ("legL", [(130, 472, 18, 14), (113, 481, 35, 10.5)]), ("legL", [(134, 474, 18, 14), (125, 483, 34, 10.5)]))):
        V.flesh(f"toe{i}", bone, L, INDIGO, seg=14, per=4, fuse=False, surface="skin")
    for i, (bone, L) in enumerate((("legR", [(280, 480, 48, 9), (274, 488, 58, 7.5), (265, 501, 60, 0.9)]), ("legR", [(296, 482, 54, 9), (296, 490, 64, 7.5), (296, 503, 66, 0.9)]), ("legR", [(312, 480, 48, 9), (318, 488, 56, 7.5), (326, 501, 58, 0.9)]), ("legL", [(112, 474, 26, 9), (94, 477, 30, 7.5), (72, 481, 32, 0.9)]), ("legL", [(114, 480, 34, 9), (100, 484, 40, 7.5), (82, 488, 42, 0.9)]), ("legL", [(126, 482, 32, 9), (117, 486, 42, 7.5), (104, 492, 46, 0.9)]))):
        F(f"claw{i}", bone, L, WHITE)
    b.build(voxel=0.0150, smooth=4, band=0.006, wband=0.055)
    hy.gaze(b, face, eyes_at(V, face, ((211, 181, 0.15),)) + [across(V, face, 188, 180, tip=0.9, turn=-0.4)], (12 * q, 6.4 * q), [(-1.0, -0.5), (-0.3, 0.35), (0.4, 0.85), (1.0, 0.95), (0.8, -0.3), (0.2, -0.95), (-0.6, -0.9)], [(None, "#1E3038", None), (so.oval(0.62, 0.98, (-0.24, -0.05)), YELLOW, None), (so.oval(0.10, 0.52, (-0.34, -0.02)), INK, None)], INK, brow=(0.05, 0.3), rim=1.16, line=0.5, fine=0.0100, base=0.0036)
    k.export(out)


if __name__ == "__main__":
    garchompmega(*args())
