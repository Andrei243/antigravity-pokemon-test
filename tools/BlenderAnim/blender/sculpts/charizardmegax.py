# Charizard-Mega-X sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/charizardmegax.py -- <the export's Charizard-Mega-X.glb> <out.glb>
# From its 3D picture, laid out in its pixels, read in a mirror so that its tail lies as its bones do, on the plane the game's front camera sees
# (skeledirge.py's Low): the dragon it always wanted to be. Black, with a sky-blue belly, leaning into a roar with its fists up; so hot that
# the fire has turned blue and runs out of the corners of its mouth on both sides; cyan horns on its shoulders; wings cut
# into long leaves under a hooked wrist, and a tail that carries a pale torch.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, srgb, smoothstep, unit, args, sibling

import sculptkit; sculptkit.share_siblings()          # the long line it borrows from is read once
nf = sibling("nidoranf"); Low, hy, lx, so, Z, oval, line, eyes_at, across, sharp = nf.Low, nf.hy, nf.lx, nf.so, nf.Z, nf.oval, nf.line, nf.eyes_at, nf.across, nf.sharp
lm = sibling("lucariomega"); strand = sibling("zoroarkhisui").strand
SLATE, SLATEDK, SLATELT, SKY, SKYDK, SKYLT, WING, WINGDK, CYAN, PALE, MAW, TONGUE, WHITE, RED, INK = "#4C4F56", "#2C2E34", "#6E727A", "#82BEEA", "#5088B4", "#A6EEF0", "#1468B0", "#0C4478", "#18CCF8", "#D2ECF8", "#9A2830", "#E88478", "#F6F6F8", "#C81848", "#121318"
q = 0.00255


def charizardmegax(src, out):
    k = Kit(src, coat="skin"); b = lx.Beast(k); V = lm.drawn_in(230, 420, 0.70)(b, q, 318, 500, flip=True, slope=0.30)
    V.lump("skull", "head", 448, 184, 0, (33, 27, 30), SLATE, 14, sub=5, fuse=True); V.flesh("snout", "head", [(462, 194, 0, 25), (482, 208, 0, 18), (496, 214, 0, 14), (502, 217, 0, 9)], SLATE, seg=22); face = b.skin(0.0100, 4); V.flesh("neck", "head", [(424, 184, 0, 23), (392, 200, 0, 23), (362, 222, 0, 27)], SLATE, seg=22)
    V.flesh("trunk", "body", [(342, 250, 0, 34), (326, 288, 0, 44), (324, 334, 0, 56), (322, 382, 0, 62), (314, 408, 0, 48)], SLATE, seg=28); V.lump("thighR", "legR", 246, 388, 34, (41, 60, 38), SLATE, 0, sub=4, fuse=True); V.lump("thighL", "legL", 392, 388, -28, (30, 50, 34), SLATE, 0, sub=4, fuse=True)
    V.flesh("legR", "legR", [(238, 428, 36, 32), (228, 456, 40, 25), (228, 472, 48, 24)], SLATE, seg=20); V.flesh("legL", "legL", [(388, 426, -24, 24), (374, 446, -18, 20), (374, 456, -8, 17), (396, 461, -2, 13)], SLATE, seg=20)
    V.flesh("armR", "armR", [(308, 252, 34, 22), (286, 272, 46, 15), (264, 299, 52, 12.5), (284, 324, 62, 13), (304, 334, 68, 15)], SLATE, seg=18); V.flesh("armL", "armL", [(362, 258, -28, 20), (380, 284, -34, 13), (394, 318, -34, 11), (420, 327, -30, 11), (444, 318, -26, 15)], SLATE, seg=18)
    V.flesh("tail", "tail", [(270, 402, -8, 46), (216, 408, -16, 30), (160, 412, -26, 21), (110, 396, -34, 13), (76, 366, -40, 7), (58, 344, -42, 4)], SLATE, seg=22); tree = b.skin(0.0125, 4)
    X, Y, D = lambda P: V.pic(P)[0], lambda P: V.pic(P)[1], V.deep; on = ["skull", "snout", "neck", "trunk", "thigh", "leg", "arm", "tail"]; b.paint(lambda P: 0.5 * smoothstep(0, -48, D(P)), SLATEDK, on=on)
    b.paint(lambda P: lx.poly_mask(X(P), Y(P), [(436, 206), (410, 200), (384, 208), (352, 232), (334, 262), (314, 284), (300, 306), (288, 346), (284, 366), (291, 396), (262, 446), (344, 436), (368, 410), (390, 370), (384, 330), (370, 290), (373, 260), (404, 226), (446, 214)], edge=2.4) * smoothstep(-34, -24, D(P)), SKY, on=["neck", "trunk"])
    b.paint(lambda P: smoothstep(-2, 2, Y(P) - np.interp(X(P), [60, 90, 130, 200, 280], [364, 400, 424, 427, 424])), SKY, on=["tail"]); b.paint(lambda P: 0.7 * np.exp(-(((X(P) - 326) / 26) ** 2 + ((Y(P) - 312) / 26) ** 2)) * (D(P) > 0), SKYLT, on=["trunk"]); b.paint(lambda P: 0.5 * smoothstep(380, 430, Y(P)) * (X(P) > 262), SKYDK, on=["trunk"]); b.paint(lambda P: 0.6 * np.exp(-(((X(P) - 246) / 20) ** 2 + ((Y(P) - 376) / 26) ** 2)) * (D(P) > 0), SLATELT, on=["thighR"])
    F = lambda n, bone, L, c, f=0.85, s=10, **kw: V.leaf(n, bone, L, c, f, seg=s, **{"surface": "shell", **kw})
    # The mouth
    V.flesh("jaw", "head", [(414, 206, 0, 20), (430, 224, 0, 16), (444, 240, 0, 11), (452, 246, 0, 7)], SKY, seg=18, fuse=False, surface="skin"); V.flesh("maw", "head", [(438, 210, 0, 17), (452, 224, 0, 13), (458, 236, 0, 8)], MAW, seg=16, fuse=False, surface="skin"); V.flesh("tongue", "head", [(446, 218, 0, 10), (456, 230, 0, 9), (458, 240, 0, 5)], TONGUE, seg=14, fuse=False, surface="skin")
    for s in (1, -1):
        for i, L in enumerate(([(480, 226, 12, 4.4), (479, 232, 12, 3.4), (477, 238, 12, 0.8)], [(448, 246, 7, 4), (448, 242, 8, 3), (446, 238, 8, 0.8)], [(464, 243, 5, 3.6), (466, 239, 5, 2.8), (468, 234, 5, 0.8)])):
            F(f"fang{i}{s}", "head", [(x, y, d * s, r) for x, y, d, r in L], WHITE, 0.9, 8)
        V.lump(f"nostril{s}", "head", 489, 206, s * 12, (6, 4, 4), SLATEDK, 20, sub=2, surface="skin")
    HN = [(0, SLATE), (0.52, SLATE), (0.56, CYAN), (1, CYAN)]; strand(V, "hornR", "head", [(436, 168, 14, 14), (420, 146, 18, 10), (409, 126, 20, 6.5), (400, 106, 22, 0.8)], HN, 1.0, seg=14, surface="shell"); strand(V, "hornL", "head", [(462, 168, -14, 12), (458, 144, -18, 8.5), (456, 122, -20, 5.4), (455, 96, -22, 0.8)], HN, 1.0, seg=14, surface="shell")
    for i, (x0, y0, x, y, d) in enumerate(((424, 176, 409, 158, 18), (344, 220, 318, 204, 0), (362, 206, 344, 194, 0), (326, 240, 322, 226, 0))):
        F(f"barb{i}", "head" if i != 3 else "body", [(x0, y0, d, 9), ((x0 + x) / 2, (y0 + y) / 2, d, 6.5), (x, y, d, 0.9)], SLATE)
    BLZ = [(0, PALE), (0.38, PALE), (0.6, "#6ADCFA"), (1, CYAN)]
    for t, s in (("R", 1), ("L", -1)):
        for i, L in enumerate(([(446, 210, 16, 6), (420, 200, 30, 19), (390, 184, 38, 25), (360, 166, 42, 20), (336, 142, 44, 14), (322, 116, 44, 8), (311, 92, 44, 1)], [(404, 190, 38, 14), (384, 164, 44, 14), (396, 148, 44, 1)] if s > 0 else [(404, 180, 38, 14), (392, 150, 44, 13), (404, 126, 44, 1)], [(362, 178, 42, 14), (346, 170, 46, 9), (334, 156, 46, 1)])):
            strand(V, f"blaze{t}{i}", "head", [(x, y, d * s, r) for x, y, d, r in L], BLZ, 0.5, seg=12, surface="glow")
    # Wings: a hooked wrist, an arm and five leaves
    MEM = [(214, 112), (168, 100), (106, 97), (55, 104), (96, 128), (144, 150), (106, 160), (62, 182), (25, 213), (62, 218), (128, 218), (84, 252), (50, 290), (28, 314), (82, 306), (142, 284), (203, 253), (168, 292), (136, 350), (182, 334), (216, 310), (250, 286), (292, 262), (276, 240), (232, 210), (214, 184)]
    for t, s in (("R", 1), ("L", -1)):
        dd = lambda X_, Y_, s=s: s * (24 + 0.30 * np.maximum(292 - np.asarray(X_, float), 0)); V.sail("leafs" + t, "wing" + t, MEM, lambda X_, Y_: srgb(WING) + (srgb(WINGDK) - srgb(WING)) * (0.6 * smoothstep(200, 290, np.asarray(X_)))[:, None], dd, 3, fine=14, smooth=2, surface="skin"); z = lambda x, y: float(dd(x, y))
        for i, (L, sg) in enumerate((([(318, 246, 0, 12), (292, 226, 0, 10), (262, 230, 0, 9), (214, 196, 0, 8.4), (206, 146, 0, 8), (200, 102, 0, 9)], 14), ([(196, 108, 0, 9), (206, 98, 0, 11), (232, 108, 0, 13), (252, 112, 0, 11), (260, 124, 0, 7), (258, 141, 0, 1)], 14), ([(206, 98, 0, 8), (170, 90, 0, 7), (120, 85, 0, 5), (74, 85, 0, 1.6)], 12))):
            V.roll(f"spar{t}{i}", "wing" + t, [(x, y, z(x, y) + s * 2, r) for x, y, _, r in L], SLATE, seg=sg, per=5, surface="skin")
    for i, (bone, L) in enumerate((("armR", [(286, 252, 54, 12), (288, 240, 58, 9), (293, 223, 60, 0.9)]), ("armR", [(318, 274, 56, 13), (325, 262, 62, 9.5), (327, 246, 64, 0.9)]), ("armL", [(388, 278, -20, 11), (396, 268, -16, 8), (399, 250, -14, 0.9)]))):
        F(f"stud{i}", bone, L, CYAN, 0.95, 12)
    for bone, C in (("armR", ((322, 322, 78, 10), (324, 338, 80, 10), (312, 352, 74, 9))), ("armL", ((442, 298, -14, 9), (456, 306, -10, 9), (454, 322, -10, 9)))):
        for i, (x, y, d, r) in enumerate(C):
            V.lump(f"finger{bone}{i}", bone, x, y, d, (r + 2, r, r), SLATE, 0, sub=3, surface="skin"); dx = 9 if bone == "armR" else -7; F(f"nail{bone}{i}", bone, [(x + dx * 0.4, y - 2, d + 7, 4), (x + dx * 0.9, y - 3, d + 9, 3.4), (x + dx * 1.5, y - 4, d + 8, 0.8)], WHITE, 0.9, 8)
    for i, (bone, L) in enumerate((("legR", [(222, 474, 58, 15), (209, 481, 68, 11)]), ("legR", [(230, 474, 60, 15), (228, 482, 74, 11)]), ("legR", [(238, 474, 58, 15), (248, 480, 66, 11)]), ("legL", [(396, 460, 4, 12), (404, 463, 14, 9.5)]), ("legL", [(400, 458, 0, 12), (416, 460, 8, 9.5)]), ("legL", [(402, 456, -4, 12), (420, 455, 0, 9.5)]))):
        V.flesh(f"toe{i}", bone, L, SLATE, seg=14, per=4, fuse=False, surface="skin")
    for i, (bone, L) in enumerate((("legR", [(208, 477, 74, 8.5), (206, 487, 80, 7), (205, 503, 80, 0.9)]), ("legR", [(228, 477, 80, 8.5), (232, 487, 86, 7), (241, 503, 86, 0.9)]), ("legR", [(249, 475, 72, 8.5), (256, 484, 76, 7), (267, 498, 76, 0.9)]), ("legL", [(405, 461, 20, 8), (412, 468, 24, 6.5), (421, 480, 24, 0.9)]), ("legL", [(418, 458, 12, 8), (426, 464, 16, 6.5), (437, 474, 16, 0.9)]), ("legL", [(422, 453, 4, 8), (432, 460, 6, 6.5), (444, 469, 6, 0.9)]))):
        F(f"claw{i}", bone, L, WHITE)
    for i, L in enumerate(([(58, 344, -42, 7), (46, 326, -42, 23), (42, 296, -42, 22), (46, 272, -42, 12), (34, 252, -42, 9), (27, 219, -42, 1)], [(40, 296, -40, 15), (26, 276, -40, 9), (8, 268, -40, 1)], [(38, 262, -44, 9), (24, 252, -44, 6), (10, 244, -44, 1)], [(56, 326, -44, 14), (64, 312, -44, 9), (68, 298, -44, 1)])):
        strand(V, f"torch{i}", "flame", L, [(0, PALE), (0.45, PALE), (0.75, "#5ADAFA"), (1, CYAN)], 0.75, seg=13, surface="glow")
    b.build(voxel=0.0128, smooth=4, band=0.0055, wband=0.055)
    hy.gaze(b, face, eyes_at(V, face, ((464, 196, 0.05),)) + [across(V, face, 466, 196, tip=0.85, turn=0.4)], (12.5 * q, 9 * q), [(-1.0, -0.95), (-0.35, -0.10), (0.35, 0.62), (1.0, 1.0), (0.95, -0.2), (0.45, -0.9), (-0.4, -1.05)], [(None, WHITE, None), (so.oval(0.46, 0.80, (-0.18, -0.30)), RED, None), (so.oval(0.18, 0.38, (-0.22, -0.28)), INK, None), (so.oval(0.10, 0.16, (-0.02, -0.05)), "#FFFFFF", None)], INK, brow=(0.05, 0.4), rim=1.14, line=0.45, fine=0.0090, base=0.0030)
    k.export(out)


if __name__ == "__main__":
    charizardmegax(*args())
