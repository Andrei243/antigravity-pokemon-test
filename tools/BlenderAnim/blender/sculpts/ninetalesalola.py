# Ninetales-Alola sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/ninetalesalola.py -- <the export's Ninetales-Alola.glb> <out.glb>
# From its 3D picture, laid out in its pixels, read in a mirror so that it stands as its bones do, on the plane the game's front camera sees
# (skeledirge.py's Low): a fox that the first snow left behind. It stands quite still on thin legs and looks back over its
# shoulder with one blue eye; a deep white breast; from the brow a mane that streams away on a wind nobody feels, and behind it nine
# tails like breath on the air, blue at the root and white where they curl.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, srgb, smoothstep, unit, args, sibling

import sculptkit; sculptkit.share_siblings()          # the long line it borrows from is read once
nf = sibling("nidoranf"); Low, hy, lx, so, Z, oval, line, eyes_at, across, sharp = nf.Low, nf.hy, nf.lx, nf.so, nf.Z, nf.oval, nf.line, nf.eyes_at, nf.across, nf.sharp
strand = sibling("zoroarkhisui").strand
WHITE, SNOW, SNOWDK, ICE, ICEDK, BLUE, BLUEDK, INK = "#F8FCFE", "#DCEEF4", "#A4C4D0", "#8CC4D6", "#5C98AE", "#1C6CB4", "#0E3C6C", "#26384A"
q = 0.00222


def ninetalesalola(src, out):
    k = Kit(src, coat="fur"); b = lx.Beast(k); V = sibling("frogadier").pressed(130, 330, 0.70)(b, q, 238, 500, flip=True, slope=0.44)
    V.lump("skull", "head", 290, 246, 0, (27, 25, 24), SNOW, 0, sub=5, fuse=True); V.flesh("muzzle", "head", [(278, 256, 0, 18), (260, 266, 0, 11), (246, 271, 0, 6), (236, 274, 0, 2.4)], SNOW, seg=20); face = b.skin(0.0070, 4); V.flesh("neck", "head", [(300, 262, 0, 20), (300, 292, 0, 22), (298, 316, 0, 30)], SNOW, seg=22)
    V.flesh("trunk", "body", [(300, 346, 0, 42), (268, 348, 0, 36), (232, 346, 0, 31), (196, 350, 0, 36), (186, 358, 0, 33)], SNOW, seg=26); V.lump("breast", "body", 306, 344, 6, (36, 40, 36), SNOW, 0, sub=4, fuse=True)
    LEGS = {"hindR": [(184, 362, 16, 28), (170, 388, 20, 17), (152, 408, 20, 10), (149, 438, 20, 8.4), (154, 470, 22, 8.6), (158, 477, 30, 9)], "hindL": [(212, 370, -18, 24), (206, 398, -22, 12), (204, 420, -22, 8.4), (212, 444, -22, 8), (220, 459, -14, 8.6)], "legR": [(268, 376, 16, 18), (264, 414, 18, 12), (263, 452, 18, 9.6), (264, 484, 20, 10), (268, 494, 28, 9.4)], "legL": [(308, 376, -10, 18), (302, 412, -12, 12), (290, 452, -12, 9.4), (285, 480, -10, 9.6), (286, 490, -2, 9)]}
    for n, L in LEGS.items():
        V.flesh(n, n, L, SNOW, seg=18)
    X, Y, D = lambda P: V.pic(P)[0], lambda P: V.pic(P)[1], V.deep; on = ["skull", "muzzle", "neck", "trunk", "breast", "leg", "hind"]; b.paint(lambda P: 0.5 * smoothstep(0, -34, D(P)), SNOWDK, on=on); b.paint(lambda P: 0.45 * smoothstep(356, 386, Y(P)) * smoothstep(300, 250, X(P)), SNOWDK, on=["trunk"]); b.paint(lambda P: smoothstep(420, 460, Y(P)), WHITE, on=["leg", "hind"]); b.paint(lambda P: 0.7 * np.exp(-(((X(P) - 310) / 24) ** 2 + ((Y(P) - 330) / 20) ** 2)) * (D(P) > 0), WHITE, on=["breast", "trunk"])
    F = lambda n, bone, L, c, f=0.6, s=10, **kw: V.leaf(n, bone, L, c, f, seg=s, **kw)
    F("bib0", "body", [(262, 336, 34, 14), (258, 354, 40, 12), (276, 362, 42, 7), (298, 368, 42, 1)], WHITE); F("bib1", "body", [(320, 362, 26, 18), (308, 382, 32, 16), (290, 388, 34, 9), (281, 398, 34, 5), (296, 406, 34, 1)], WHITE); F("bib2", "body", [(270, 366, 34, 12), (278, 384, 38, 12), (300, 388, 36, 8), (312, 378, 34, 1)], SNOW); F("bib3", "body", [(332, 352, 10, 16), (336, 370, 12, 13), (322, 386, 14, 1)], SNOW)
    F("earR", "head", [(286, 238, 22, 11), (278, 218, 36, 9.6), (268, 192, 42, 1)], WHITE, 0.6); F("earRi", "head", [(282, 230, 33, 3), (277, 216, 42, 4.4), (271, 202, 46, 2.0)], BLUE, 0.5, 9); F("earL", "head", [(276, 236, -16, 10), (266, 220, -18, 8.4), (256, 205, -17, 1)], SNOW, 0.6); V.lump("nose", "head", 236, 274, 0, (3.6, 3.2, 3.6), BLUEDK, 0, sub=2, surface="shell")
    C1, C2 = [(0, WHITE), (0.35, SNOW), (0.7, SNOW), (1, WHITE)], [(0, ICEDK), (0.16, ICE), (0.42, SNOW), (0.75, SNOW), (0.88, WHITE), (1, WHITE)]
    for i, L in enumerate(([(252, 214, 10, 15), (280, 204, 10, 24), (312, 202, 2, 25), (336, 226, -6, 23), (368, 226, -10, 20), (406, 208, -14, 17), (424, 228, -14, 15), (432, 250, -12, 14), (454, 250, -10, 12), (474, 248, -8, 9), (466, 280, -6, 7), (482, 288, -6, 5), (488, 304, -6, 3.4), (498, 298, -6, 2.0)], [(420, 222, -10, 14), (416, 254, -4, 13), (430, 272, -2, 11), (438, 290, 0, 8), (434, 308, 0, 6.4), (452, 306, 0, 4), (454, 324, 0, 2.0)], [(262, 204, 6, 12), (240, 198, 2, 9), (220, 186, -2, 7), (222, 166, -4, 6.4), (208, 150, -4, 4), (212, 136, -4, 2.0)], [(300, 222, 20, 8), (314, 246, 24, 9), (332, 264, 24, 9), (362, 270, 22, 8.4), (376, 292, 20, 8), (378, 318, 20, 7.4), (400, 332, 18, 6), (404, 348, 18, 4), (394, 353, 18, 2.0)], [(284, 194, 2, 16), (290, 186, -2, 14), (300, 196, -8, 14)], [(296, 224, -18, 10), (320, 250, -30, 13), (350, 262, -36, 10), (372, 290, -38, 7), (366, 312, -38, 4), (378, 322, -38, 2.0)], [(250, 212, 8, 13), (238, 214, 6, 9), (240, 220, 2, 8)])):
        strand(V, f"mane{i}", "head", L, C1, seg=14)
    for i, L in enumerate(([(214, 322, -14, 13), (222, 270, -24, 26), (208, 212, -34, 27), (172, 198, -40, 24), (138, 214, -42, 17), (120, 206, -42, 11), (126, 186, -42, 11), (106, 178, -40, 9), (88, 192, -38, 7), (74, 204, -38, 4), (68, 192, -38, 2.0)], [(206, 324, -4, 13), (194, 268, -10, 32), (160, 236, -16, 32), (120, 250, -20, 26), (80, 256, -22, 19), (62, 274, -22, 11), (68, 296, -20, 6.4), (46, 306, -18, 4), (37, 298, -18, 2.0)], [(200, 328, 6, 13), (172, 288, 6, 33), (130, 298, 4, 32), (108, 336, 2, 22), (78, 362, 0, 26), (44, 368, 0, 21), (28, 392, 2, 9), (38, 412, 4, 6.4), (30, 430, 6, 4.4), (20, 421, 6, 2.0)], [(192, 336, 14, 11), (160, 326, 16, 25), (128, 352, 16, 28), (114, 392, 16, 33), (84, 416, 16, 25), (82, 440, 18, 14), (106, 460, 20, 6), (126, 450, 20, 4), (142, 440, 20, 2.0)], [(222, 324, -26, 12), (240, 280, -38, 24), (244, 240, -48, 22), (228, 206, -56, 15), (204, 186, -60, 12), (182, 176, -60, 5), (170, 186, -60, 2.0)], [(204, 334, -26, 11), (176, 362, -34, 24), (164, 392, -38, 20), (176, 420, -38, 14), (174, 440, -36, 10), (190, 448, -34, 6), (200, 432, -34, 2.0)], [(224, 336, -30, 12), (238, 378, -40, 25), (240, 402, -44, 18), (268, 412, -44, 9), (300, 402, -42, 7), (318, 418, -40, 4.6), (328, 416, -40, 2.0)], [(212, 326, -36, 12), (176, 304, -48, 28), (130, 326, -54, 26), (96, 316, -54, 18), (72, 330, -52, 9), (62, 322, -50, 2.0)], [(218, 328, -40, 12), (204, 372, -52, 24), (170, 410, -56, 20), (150, 438, -54, 11), (130, 430, -52, 2.0)])):
        strand(V, f"tail{i}", "tail", L, C2, seg=15)
    b.build(voxel=0.0105, smooth=4, band=0.0048, wband=0.035)
    hy.gaze(b, face, eyes_at(V, face, ((271, 255, 0.05),)) + [across(V, face, 280, 255, tip=0.9, turn=0.3)], (10.5 * q, 10 * q), [(-0.92, 0.9), (-0.2, 0.95), (0.4, 0.62), (0.85, -0.1), (1.0, -0.8), (0.2, -0.9), (-0.5, -0.45)], [(None, BLUE, None), (so.oval(0.7, 0.35, (0.2, -0.6)), "#3C9CD8", None), (so.oval(0.22, 0.30, (0.20, 0.10)), "#FFFFFF", None)], INK, brow=(0.05, 0.45), rim=1.10, line=0.36, fine=0.0076, base=0.0022)
    k.export(out)


if __name__ == "__main__":
    ninetalesalola(*args())
