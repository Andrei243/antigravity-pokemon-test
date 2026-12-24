# Lycanroc-Midnight sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/lycanrocmidnight.py -- <the export's Lycanroc-Midnight.glb> <out.glb>
# From its 3D picture, laid out in its pixels on the plane the game's front camera sees (skeledirge.py's Low): a werewolf spoiling for a fight. It
# hangs forward from its shoulders on long red arms that end in white fists like mallets; the mane is a white breaker going over
# its back, and its crest comes down past the muzzle to a point of rock; under it one round red eye glows, and a grin;
# red hide torn over white at the thighs, stones at the hip, and three stone claws to a hand.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, srgb, smoothstep, unit, args, sibling

import sculptkit; sculptkit.share_siblings()          # the long line it borrows from is read once
nf = sibling("nidoranf"); Low, hy, lx, so, Z, oval, line, eyes_at, across, sharp = nf.Low, nf.hy, nf.lx, nf.so, nf.Z, nf.oval, nf.line, nf.eyes_at, nf.across, nf.sharp
strand = sibling("zoroarkhisui").strand
WHITE, WHITEDK, WHITELT, RED, REDDK, REDLT, STONE, STONEDK, STONELT, PINK, INK = "#ECEAE8", "#B2AFAC", "#FAF9F8", "#B41C38", "#76101F", "#D4364E", "#766C60", "#4C453C", "#968B7C", "#F46478", "#161314"
q = 0.00128


def lycanrocmidnight(src, out):
    k = Kit(src, coat="fur"); b = lx.Beast(k); V = Low(b, q, 236, 500, flip=True, slope=0.32)
    V.lump("skull", "head", 334, 214, 6, (32, 32, 32), WHITE, 0, sub=4, fuse=True); V.flesh("muzzle", "head", [(340, 236, 10, 26), (354, 256, 16, 17), (366, 272, 20, 11), (372, 278, 21, 7)], WHITE, seg=22); face = b.skin(0.0052, 4)
    V.flesh("nape", "head", [(318, 196, 0, 26), (296, 206, 0, 28)], RED, seg=20); V.flesh("trunk", "body", [(290, 214, 4, 33), (256, 232, 2, 42), (228, 262, 0, 40), (208, 296, 0, 34), (196, 326, 0, 33)], RED, seg=26)
    V.flesh("armR", "armR", [(238, 232, 34, 17), (232, 270, 42, 12), (229, 310, 46, 11), (226, 350, 48, 10.5), (225, 392, 50, 12), (226, 424, 54, 18), (230, 448, 60, 23), (236, 462, 66, 18)], RED, seg=18); V.flesh("armL", "armL", [(300, 226, -24, 15), (314, 262, -28, 12), (316, 304, -28, 11), (334, 344, -26, 11), (354, 382, -20, 12), (370, 406, -12, 19), (380, 422, -4, 20)], RED, seg=18)
    V.flesh("legR", "legR", [(196, 314, 14, 34), (170, 344, 20, 36), (146, 374, 24, 28), (132, 394, 24, 20), (112, 392, 22, 12), (102, 412, 22, 10), (102, 440, 24, 11), (106, 464, 32, 17), (116, 474, 40, 15)], RED, seg=22); V.flesh("legL", "legL", [(216, 330, -14, 32), (252, 348, -16, 30), (286, 362, -14, 24), (274, 382, -14, 15), (254, 396, -14, 12), (262, 420, -12, 12), (288, 442, -4, 13), (312, 452, 4, 11)], RED, seg=22); tree = b.skin(0.0062, 4)
    X, Y, D = lambda P: V.pic(P)[0], lambda P: V.pic(P)[1], V.deep; poly = lambda O_, e=1.6: (lambda P: lx.poly_mask(X(P), Y(P), O_, edge=e))
    b.paint(poly([(80, 380), (116, 380), (126, 326), (131, 390), (161, 364), (150, 404), (164, 420), (140, 520), (60, 520)]), WHITE, on=["legR"]); b.paint(poly([(258, 332), (300, 356), (330, 360), (340, 480), (230, 480), (236, 382), (262, 386), (236, 366), (279, 372)]), WHITE, on=["legL"]); b.paint(poly([(225, 350), (236, 400), (290, 400), (290, 500), (190, 500), (190, 420), (214, 410)]), WHITE, on=["armR"]); b.paint(poly([(342, 392), (356, 392), (366, 372), (410, 380), (420, 460), (330, 460)]), WHITE, on=["armL"])
    b.paint(poly([(214, 292), (190, 350), (172, 366), (200, 364), (222, 330), (236, 300), (232, 270), (196, 268)]), WHITE, on=["trunk"]); b.paint(poly([(306, 170), (380, 180), (368, 210), (372, 262), (358, 262), (350, 214), (330, 206), (314, 214), (300, 236)]), RED, on=["skull", "muzzle"])
    al = ["skull", "muzzle", "nape", "trunk", "arm", "leg"]; b.paint(lambda P: 0.42 * smoothstep(0, -34, D(P)), INK, on=al); b.paint(lambda P: 0.5 * np.exp(-(((X(P) - 180) / 16) ** 2 + ((Y(P) - 330) / 14) ** 2)) * (D(P) > 0), REDLT, on=["legR"]); b.paint(lambda P: 0.5 * np.exp(-(((X(P) - 270) / 22) ** 2 + ((Y(P) - 214) / 10) ** 2)) * (D(P) > 0), REDLT, on=["trunk"])
    S_ = lambda n, bone, L, c=WHITELT, f=0.7, s=15: strand(V, n, bone, L, c, f, seg=s, per=6); CR = [(0, WHITELT), (0.44, WHITELT), (0.52, STONE), (1, STONEDK)]
    S_("crest0", "head", [(318, 172, 4, 26), (346, 150, 6, 34), (384, 172, 12, 32), (406, 216, 16, 22), (417, 262, 18, 13), (413, 298, 18, 6), (406, 325, 18, 0.8)], CR, 0.7, 18); S_("crest1", "head", [(306, 164, 0, 20), (330, 146, 0, 26), (368, 140, 4, 21), (402, 156, 6, 12), (429, 191, 6, 0.8)]); S_("crest2", "head", [(330, 190, 22, 14), (356, 184, 30, 20), (382, 206, 32, 15), (400, 244, 30, 1)], [(0, WHITELT), (1, WHITELT)], 0.6)
    for i, L in enumerate(([(280, 200, -4, 30), (266, 158, -6, 40), (276, 112, -8, 31), (306, 82, -8, 15), (345, 66, -8, 0.8)], [(304, 184, -10, 18), (318, 138, -16, 21), (340, 108, -18, 13), (373, 95, -18, 0.8)], [(258, 206, 4, 28), (234, 164, 4, 37), (234, 126, 2, 24), (268, 96, 0, 0.8)], [(236, 226, 6, 26), (208, 188, 8, 34), (204, 154, 6, 20), (220, 131, 4, 0.8)], [(228, 256, 2, 26), (194, 236, 4, 32), (184, 210, 4, 22), (196, 188, 2, 0.8)], [(216, 268, 6, 20), (184, 256, 10, 24), (172, 238, 8, 14), (184, 222, 6, 0.8)], [(260, 208, -20, 28), (236, 170, -26, 32), (246, 134, -26, 18), (276, 112, -24, 0.8)], [(232, 236, -18, 26), (204, 204, -26, 28), (206, 176, -26, 14), (222, 156, -24, 0.8)])):
        S_(f"wave{i}", "body", L, WHITELT if i % 2 == 0 else WHITE, 0.75)
    for i, (x0, y0, d0, x, y, d, w) in enumerate(((262, 262, 26, 304, 280, 30, 15), (256, 270, 28, 286, 296, 34, 15), (268, 254, 22, 300, 262, 26, 13), (258, 268, -14, 292, 288, -22, 15))):
        V.leaf(f"bib{i}", "body", [(x0, y0, d0, w), ((x0 + x) / 2, (y0 + y) / 2 + 3, (d0 + d) / 2 + 4, w * 0.9), (x, y, d, 1)], WHITE, 0.6, seg=9)
    F = lambda n, bone, L, c, f=0.55, s=9, **kw: V.leaf(n, bone, L, c, f, seg=s, **kw); F("mantle0", "body", [(312, 194, 26, 12), (280, 186, 34, 13), (246, 183, 34, 1)], RED); F("mantle1", "body", [(300, 224, 36, 12), (266, 216, 42, 14), (230, 226, 42, 1)], RED); F("mantle2", "body", [(300, 240, 30, 9), (276, 244, 36, 10), (256, 250, 36, 1)], RED)
    V.sail("ear", "head", [(310, 182), (322, 158), (330, 156), (339, 159), (343, 180), (342, 208), (328, 199)], RED, 40, 3.4, fine=6, surface="fur"); V.sail("earin", "head", [(312, 180), (326, 192), (337, 194), (341, 176), (342, 206), (328, 199)], STONE, 43, 1.6, fine=5, surface="fur"); V.sail("earx", "head", [(310, 182), (322, 158), (339, 159), (343, 180), (342, 208), (328, 199)], REDDK, -28, 3.4, fine=6, surface="fur")
    from sculptkit import hull
    for i, (bone, C) in enumerate((("body", ((190, 246, 24), (214, 248, 30), (222, 274, 34), (206, 276, 32))), ("body", ((174, 260, 24), (186, 258, 28), (214, 296, 38), (196, 296, 34), (182, 280, 28))))):
        b.add(f"rock{i}", hull([V.at(x, y, d + 16) for x, y, d in C] + [V.at(x, y, d - 12) for x, y, d in C] + [V.at(sum(c[0] for c in C) / len(C), sum(c[1] for c in C) / len(C), max(c[2] for c in C) + 24)]), STONE, bone, fuse=False, surface="shell")
    for i, L in enumerate(([(140, 328, -8, 12), (122, 314, -10, 9), (116, 289, -10, 0.9)], [(136, 334, -8, 10), (120, 332, -8, 8), (104, 325, -8, 0.9)], [(136, 340, -6, 9), (124, 342, -6, 7), (114, 345, -6, 0.9)])):
        F(f"scut{i}", "tail", L, WHITE, 0.7)
    for i, (bone, L) in enumerate((("armR", [(212, 460, 74, 10), (211, 470, 74, 9.5), (214, 478, 72, 7)]), ("armR", [(228, 464, 80, 10), (229, 474, 80, 9.5), (232, 482, 78, 7)]), ("armR", [(244, 460, 76, 10), (248, 470, 76, 9.5), (250, 477, 74, 7)]), ("armR", [(248, 440, 70, 10), (260, 450, 74, 9.5), (266, 458, 72, 8)]), ("armL", [(360, 424, 10, 10), (356, 434, 14, 9), (354, 438, 14, 8)]), ("armL", [(376, 430, 14, 10), (374, 440, 18, 9), (372, 442, 18, 8)]), ("armL", [(390, 424, 8, 10), (392, 436, 10, 9), (390, 440, 10, 8)]))):
        V.flesh(f"finger{i}", bone, L, WHITE, seg=12, per=4, fuse=False)
    for i, (bone, L) in enumerate((("armL", [(352, 426, 22, 8), (344, 428, 28, 7), (330, 424, 30, 0.9)]), ("armL", [(370, 432, 28, 8), (362, 438, 34, 7), (352, 432, 36, 0.9)]), ("armL", [(388, 430, 20, 8), (382, 438, 26, 7), (370, 434, 28, 0.9)]), ("armR", [(268, 452, 78, 8), (276, 454, 80, 7), (284, 444, 80, 0.9)]),
                              ("legR", [(104, 476, 54, 8.5), (110, 486, 60, 7.5), (120, 503, 62, 0.9)]), ("legR", [(120, 474, 54, 8.5), (126, 484, 58, 7.5), (136, 500, 60, 0.9)]), ("legR", [(134, 470, 46, 8.5), (141, 480, 50, 7.5), (152, 498, 52, 0.9)]), ("legL", [(312, 450, 14, 8), (328, 455, 18, 7), (347, 465, 20, 0.9)]), ("legL", [(312, 456, 10, 8), (324, 462, 14, 7), (338, 469, 14, 0.9)]), ("legL", [(314, 448, 0, 7), (330, 453, 2, 6), (345, 460, 2, 0.9)]))):
        F(f"claw{i}", bone, L, STONE, 0.85, 9, surface="shell")
    V.lump("nose", "head", 370, 281, 25, (9.5, 5.4, 8), INK, 0, sub=3, surface="shell")
    M = lambda n, L, l=0.8, f=3.6: V.marks(n, "head", face, L, d=150, lift=l, fine=f); M("grin", [(line((318, 245), (328, 254), (340, 262), (354, 271), w=1.4), INK), (line((322, 249), (326, 245), (330, 255), (335, 251), (339, 261), (345, 258), (348, 267), w=1.0), "#7A7470")])
    b.build(voxel=0.0061, smooth=4, band=0.003, wband=0.026)
    hy.gaze(b, face, eyes_at(V, face, ((330, 229, 0.10),)) + [across(V, face, 356, 228, tip=0.85, turn=0.5)], (15.5 * q, 17.5 * q), [(-1.0, -0.94), (-0.45, 0.02), (0.05, 0.95), (0.70, 0.62), (1.0, 0.0), (0.75, -0.68), (0.0, -1.0)], [(None, PINK, "#8C2838"), (so.oval(0.42, 0.40, (0.02, -0.30)), "#C82C44", None), (so.oval(0.24, 0.22, (0.02, -0.30)), "#FFB4BC", "#C06068")], INK, brow=(0.05, 0.4), rim=1.10, line=0.34, fine=0.0052, base=0.0016)
    k.export(out)


if __name__ == "__main__":
    lycanrocmidnight(*args())
