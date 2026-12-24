# Sneasel sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/sneasel.py -- <the export's Sneasel.glb> <out.glb>
# From its 3D picture, laid out in its pixels on the plane the game's front camera sees (skeledirge.py's Low): a cat burglar in the middle of a
# leap. A great round head on a pear of a body, one pointed ear and one long red feather; lashes, a sneer and two gold
# drops, on the brow and the breast; long tubes of arms flung wide that end in hooked white claws, big paddles of feet, three red plumes behind.
#
# sneasel(src, out, female): sneaself.py builds her, whose feather is short.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, srgb, smoothstep, unit, args, sibling

import sculptkit; sculptkit.share_siblings()          # the long line it borrows from is read once
nf = sibling("nidoranf"); Low, hy, lx, so, Z, oval, line, eyes_at, sharp = nf.Low, nf.hy, nf.lx, nf.so, nf.Z, nf.oval, nf.line, nf.eyes_at, nf.sharp; depth = sibling("feraligatr").depth
SLATE, SLATEDK, SLATELT, RED, REDDK, GOLD, GOLDLT, WHITE, GREY, MOUTH, TONGUE, IRIS, INK = "#426C8A", "#25435A", "#6E9CBA", "#EE4258", "#B02440", "#F0C030", "#FBE48C", "#F5F6F8", "#C6CCD4", "#7A2028", "#D06468", "#D82440", "#0E0E14"
q = 0.00214
PLUME = [(240, 125), (254, 102), (275, 78), (300, 58), (326, 47), (352, 41), (376, 37), (363, 68), (342, 100), (316, 124), (290, 137), (266, 145), (277, 131), (262, 126), (270, 112)]
SHORT = [(240, 125), (252, 104), (268, 92), (288, 87), (315, 85), (313, 104), (304, 124), (288, 137), (266, 145), (277, 131), (262, 126), (270, 112)]


def add_body(b, V, female):
    V.flesh("trunk", "body", [(210, 236, 0, 20), (213, 258, 0, 25), (214, 288, 0, 37), (212, 324, 0, 47), (214, 348, 0, 40)], SLATE, seg=28)
    V.flesh("armR", "armR", [(232, 252, 6, 19), (268, 238, 16, 18), (320, 212, 26, 17.5), (364, 190, 32, 19), (392, 176, 36, 20)], SLATE, seg=20); V.flesh("armL", "armL", [(200, 246, -8, 18), (172, 200, -20, 16.5), (142, 156, -26, 17), (112, 126, -28, 19), (98, 116, -28, 19)], SLATE, seg=20)
    V.flesh("legL", "legL", [(194, 350, 6, 25), (160, 357, 14, 16), (140, 370, 20, 16)], SLATE); V.flesh("footL", "legL", [(134, 386, 24, 17), (112, 374, 28, 25), (90, 358, 32, 21)], SLATE, seg=20); V.flesh("legR", "legR", [(234, 354, 8, 26), (262, 376, 16, 17), (284, 394, 22, 18)], SLATE); V.flesh("footR", "legR", [(290, 392, 24, 19), (302, 414, 30, 27), (312, 434, 34, 23)], SLATE, seg=20)
    X, Y, D = lambda P: V.pic(P)[0], lambda P: V.pic(P)[1], V.deep; b.paint(lambda P: 0.5 * smoothstep(0, -46, D(P)), SLATEDK, on=["trunk", "arm", "leg", "foot"]); b.paint(lambda P: 0.6 * smoothstep(262, 238, Y(P)), SLATEDK, on=["trunk"]); b.paint(lambda P: 0.65 * np.exp(-(((np.stack(V.pic(P), 1) - (208, 308)) / (18, 34)) ** 2).sum(1)) * (D(P) > 0), SLATELT, on=["trunk"])
    V.lump("fistR", "armR", 412, 170, 38, (25, 20, 21), WHITE, -10, sub=4, surface="shell"); V.lump("fistL", "armL", 82, 108, -26, (23, 19, 20), WHITE, 24, sub=4, surface="shell")
    for i, (bone, L) in enumerate((("armR", [(412, 160, 44, 12), (440, 154, 48, 12), (458, 168, 48, 9), (466, 190, 46, 1)]), ("armR", [(416, 172, 52, 12), (438, 170, 58, 11.5), (452, 184, 58, 8.5), (456, 208, 54, 1)]), ("armR", [(414, 180, 40, 11), (430, 184, 42, 10), (442, 196, 42, 7), (449, 214, 40, 1)]), ("armL", [(86, 98, -22, 11), (64, 92, -18, 11), (52, 102, -18, 8), (47, 122, -20, 1)]), ("armL", [(84, 106, -14, 11), (66, 104, -8, 10.5), (58, 114, -8, 7.5), (56, 132, -10, 1)]), ("armL", [(86, 112, -32, 10), (72, 114, -32, 9), (66, 124, -32, 6.5), (66, 138, -32, 1)]),
                       ("armR", [(406, 160, 46, 12), (392, 164, 48, 8), (381, 170, 48, 0.8)]), ("armR", [(408, 180, 46, 12), (398, 188, 46, 8), (392, 197, 44, 0.8)]), ("armL", [(86, 100, -12, 11), (98, 96, -8, 8), (110, 98, -8, 0.8)]), ("armL", [(82, 116, -12, 11), (84, 126, -10, 7), (88, 136, -12, 0.8)]),
                       ("legL", [(98, 350, 42, 13), (76, 338, 46, 10.5), (51, 331, 48, 1)]), ("legL", [(88, 366, 42, 13), (68, 354, 46, 10.5), (47, 338, 48, 1)]), ("legR", [(308, 438, 46, 13), (320, 458, 52, 10.5), (332, 479, 54, 1)]), ("legR", [(324, 428, 42, 13), (334, 448, 48, 10.5), (339, 472, 50, 1)]))):
        V.leaf(f"claw{i}", bone, L, WHITE, 0.8, seg=14, surface="shell")
    for i, L in enumerate(([(238, 318, -30, 10), (276, 311, -46, 13), (316, 308, -58, 10), (350, 310, -68, 0.9)], [(236, 332, -32, 11), (280, 350, -48, 16), (326, 370, -62, 12), (370, 387, -74, 0.9)], [(224, 352, -28, 10), (238, 392, -40, 14), (256, 432, -50, 11), (272, 470, -58, 0.9)])):
        V.leaf(f"plume{i}", "tail", L, RED, 0.35, seg=16)


def add_head(b, V, female):
    V.flesh("ear", "head", [(178, 134, 0, 40), (167, 104, -4, 23), (164, 86, -6, 11), (166, 74, -7, 2)], SLATE, seg=22); V.flesh("tuft", "head", [(246, 140, 12, 30), (260, 122, 14, 14), (276, 106, 14, 1.5)], SLATE); V.flesh("tuftb", "head", [(256, 150, 10, 26), (270, 135, 14, 11), (284, 125, 14, 1.5)], SLATE)
    X, Y, D = lambda P: V.pic(P)[0], lambda P: V.pic(P)[1], V.deep; b.paint(lambda P: 0.5 * smoothstep(0, -66, D(P)), SLATEDK, on=["head_", "ear", "muzz"]); b.paint(lambda P: 0.5 * smoothstep(205, 245, Y(P)), SLATEDK, on=["head_", "muzz"]); b.paint(lambda P: 0.6 * np.exp(-(((np.stack(V.pic(P), 1) - (206, 138)) / (34, 20)) ** 2).sum(1)) * (D(P) > 0), SLATELT, on=["head_"])
    O_ = SHORT if female else PLUME; d = lambda X, Y: 6 - 0.22 * (np.asarray(X, float) - 240); end = (314, 86) if female else (374, 39); look = lambda X, Y: srgb(RED) + (srgb(REDDK) - srgb(RED)) * (0.75 * np.exp(-((np.asarray(Y) - np.interp(X, [258, 280, 310, 350], [118, 98, 74, 50] if not female else [124, 108, 96, 86])) / 2.2) ** 2) * smoothstep(end[0] - 10, end[0] - 40, np.asarray(X)))[:, None]
    V.sail("feather", "head", O_, look, d, 5.5, fine=6, surface="fur")


def sneasel(src, out, female=False):
    k = Kit(src, coat="fur"); b = lx.Beast(k); V = Low(b, q, 215, 470, slope=-0.16); V.lump("head_", "head", 224, 176, 6, (81, 73, 74), SLATE, 0, sub=5, fuse=True); V.flesh("muzz", "head", [(206, 194, 30, 48), (190, 204, 42, 34), (184, 208, 48, 26)], SLATE, seg=24); face = b.skin(0.0104, 4); add_head(b, V, female); add_body(b, V, female); tree = b.skin(0.0110, 4)
    for n, bone, t, x, y, r, a in (("dropb", "head", face, 189, 170, (9.5, 18.5, 7), 9), ("dropc", "body", tree, 203, 260, (8.5, 14.5, 6.5), 22)):
        dd = depth(V, t, x, y) if n == "dropb" else 21.0; V.lump(n, bone, x, y, dd, r, GOLD, a, sub=4); V.lump(n + "s", bone, x - 2, y - r[1] * 0.35, dd + r[2] * 0.75, (r[0] * 0.35, r[1] * 0.35, r[2] * 0.3), GOLDLT, a, sub=2)
    M = lambda n, L, l=0.9, f=6.0: V.marks(n, "head", face, L, d=170, lift=l, fine=f); M("nose", [(oval(184, 217, 4.5, 1.8, 0), INK)], 0.9, 4); M("lipl", [(line((158, 218), (166, 225), (180, 223), (200, 226), (213, 231), (224, 224), w=1.5), INK)]); M("maw", [([(168, 226), (181, 224), (200, 227), (212, 231), (211, 239), (203, 240), (186, 236)], MOUTH)], 1.5); M("tongue", [([(180, 233), (196, 232), (209, 235), (208, 239), (202, 240), (186, 236)], TONGUE)], 2.4)
    M("lash", [(sharp([(248, 184), (262, 167), (256, 190)]), INK), (sharp([(256, 189), (273, 177), (262, 197)]), INK), (sharp([(258, 196), (275, 196), (260, 204)]), INK)], 0.8, 4); M("frown", [(line((208, 197), (212, 186), (223, 176), w=1.3), SLATEDK)])
    b.build(voxel=0.0104, smooth=4, band=0.005, wband=0.05)
    hy.gaze(b, face, eyes_at(V, face, ((236, 194, 0.35), (157, 184, -0.85))), (29 * q, 18.5 * q), [(-1.0, -0.98), (-0.5, 0.0), (0.0, 0.7), (0.42, 1.0), (0.80, 0.5), (0.94, -0.12), (0.2, -0.56)], [(None, WHITE, None), (so.oval(0.24, 0.62, (-0.34, -0.30)), IRIS, None), (so.oval(0.10, 0.34, (-0.34, -0.34)), INK, None)], INK, brow=(0.05, 0.6), rim=1.14, line=0.34, fine=0.0150, base=0.0022)
    k.export(out)


if __name__ == "__main__":
    sneasel(*args())
