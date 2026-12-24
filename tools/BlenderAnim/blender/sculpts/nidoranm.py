# Nidoran, the male, sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/nidoranm.py -- <the export's Nidoran.glb> <out.glb>
# From its 3D picture, laid out in its pixels on the plane the game's front camera sees (skeledirge.py's Low): a rabbit with an armoury,
# flat to the ground and about to go. The head is held low behind its horn, the hindquarters high, one round egg with a row of
# thorns up the back of it; two tall ears with torn edges, green as glass inside, stand over all of it.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, srgb, smoothstep, unit, args, sibling

nf = sibling("nidoranf"); Low, hy, lx, so, oval, line, eyes_at, across, ear, claws, thorn, spots = nf.Low, nf.hy, nf.lx, nf.so, nf.oval, nf.line, nf.eyes_at, nf.across, nf.ear, nf.claws, nf.thorn, nf.spots
MAUVE, MAUVEDK, MAUVELT, TEAL, TEALLT, WINE, WHITE, RED, INK = "#CC9ADB", "#9A6AAE", "#E8C2F2", "#0F7F80", "#1FA39E", "#8A527C", "#F6F6F7", "#C8102E", "#1C0F1E"
q = 0.00144


def add_body(b, V):
    V.lump("rump", "body", 356, 408, 0, (78, 70, 76), MAUVE, 0, sub=5, fuse=True); V.flesh("trunk", "body", [(230, 402, 0, 54), (268, 398, 0, 62), (312, 402, 0, 68), (350, 406, 0, 68)], MAUVE, seg=30); V.lump("haunch", "hindR", 376, 424, 26, (56, 50, 50), MAUVE, 0, sub=4, fuse=True)
    V.flesh("legR", "legR", [(286, 408, 30, 42), (254, 440, 42, 30), (222, 464, 50, 25), (200, 477, 54, 21)], MAUVE, seg=22); V.flesh("legL", "legL", [(196, 424, -26, 36), (160, 448, -36, 26), (132, 468, -40, 21), (114, 478, -40, 18)], MAUVE, seg=20); V.lump("footR", "hindR", 386, 480, 48, (34, 15, 28), MAUVE, 0, sub=4, fuse=True); V.lump("footL", "hindL", 336, 482, -48, (32, 15, 28), MAUVE, 0, sub=3, fuse=True); V.flesh("hockL", "hindL", [(352, 430, -34, 44), (344, 464, -44, 28)], MAUVE); V.flesh("hockR", "hindR", [(380, 450, 38, 36), (386, 470, 44, 28)], MAUVE)
    for n, bone, L in (("th0", "body", [(338, 354, -4, 34), (368, 306, -10, 19), (404, 254, -16, 3)]), ("th1", "body", [(380, 370, -6, 27), (406, 336, -10, 15), (436, 300, -14, 3)]), ("th2", "tail", [(396, 382, -4, 22), (412, 360, -6, 11), (427, 342, -8, 2.5)]), ("nib0", "body", [(340, 352, 24, 20), (356, 342, 22, 11), (371, 331, 20, 2.5)]), ("nib1", "body", [(366, 360, 24, 14), (376, 351, 23, 8), (386, 343, 22, 2)]), ("nib2", "body", [(384, 368, 22, 11), (391, 360, 21, 6), (398, 352, 20, 2)])):
        thorn(V, n, bone, L, MAUVE)
    X, Y, D = lambda P: V.pic(P)[0], lambda P: V.pic(P)[1], V.deep; sun = lambda c, r, k: (lambda P: k * np.exp(-(((np.stack(V.pic(P), 1) - c) / r) ** 2).sum(1)) * (D(P) > 0))
    b.paint(lambda P: 0.55 * smoothstep(4, -62, D(P)), MAUVEDK, on=["rump", "trunk", "leg", "foot", "th"]); b.paint(lambda P: 0.65 * smoothstep(420, 470, Y(P)) * (X(P) > 230) * (D(P) < 60), MAUVEDK, on=["rump", "trunk", "haunch"]); b.paint(sun((352, 398), (34, 26), 0.7), MAUVELT, on=["rump", "haunch"]); b.paint(sun((262, 380), (26, 20), 0.55), MAUVELT, on=["trunk"])
    claws(V, "clR", "legR", (((194, 484, 72), (184, 497, 82)), ((204, 487, 76), (194, 503, 88)), ((214, 486, 74), (209, 500, 84))), w=7); claws(V, "clL", "legL", (((110, 480, -22), (96, 489, -14)), ((116, 484, -18), (104, 497, -8)), ((126, 484, -20), (120, 497, -10))), w=6.5); claws(V, "clH", "hindR", (((362, 484, 68), (351, 494, 76)), ((372, 488, 74), (364, 501, 84)), ((386, 488, 74), (382, 500, 82))), w=7)


def add_head(b, V):
    V.lump("skull", "head", 186, 374, 8, (76, 68, 64), MAUVE, 0, sub=5, fuse=True); V.flesh("snout", "head", [(180, 404, 12, 52), (152, 426, 20, 36), (130, 434, 26, 24), (122, 435, 28, 19)], MAUVE, seg=24); V.lump("cheek", "head", 214, 398, 8, (43, 46, 56), MAUVE, 0, sub=4, fuse=True); V.flesh("horn", "head", [(158, 344, 24, 27), (126, 346, 34, 19), (98, 347, 40, 10), (76, 347, 44, 3)], MAUVE)
    D = V.deep; Y = lambda P: V.pic(P)[1]; b.paint(lambda P: 0.5 * smoothstep(0, -56, D(P)), MAUVEDK, on=["skull", "snout", "cheek"]); b.paint(lambda P: 0.55 * smoothstep(428, 462, Y(P)), MAUVEDK, on=["snout", "cheek"]); b.paint(lambda P: 0.6 * np.exp(-(((np.stack(V.pic(P), 1) - (194, 338)) / (30, 20)) ** 2).sum(1)) * (D(P) > 0), MAUVELT, on=["skull"]); b.paint(lambda P: 0.6 * smoothstep(346, 364, Y(P)), MAUVEDK, on=["horn"])
    glass = lambda X, Y: srgb(TEAL) + (srgb(TEALLT) - srgb(TEAL)) * smoothstep(-30, 60, (X - 290) * 0.6 + (Y - 260) * 0.6)[:, None]
    ear(V, "earR", "head", [(214, 338), (212, 300), (214, 262), (212, 243), (217, 237), (226, 246), (224, 226), (229, 219), (239, 226), (262, 200), (290, 174), (309, 161), (320, 150), (321, 159), (346, 150), (374, 135), (367, 148), (361, 158), (375, 161), (367, 180), (359, 206), (361, 228), (352, 250), (335, 288), (315, 318), (290, 340), (258, 362), (238, 360)], MAUVE, [([(225, 338), (226, 300), (232, 270), (250, 236), (275, 211), (305, 190), (330, 174), (345, 169), (352, 180), (350, 210), (340, 245), (322, 280), (300, 310), (272, 338), (247, 352), (252, 332), (252, 313), (242, 315)], glass)], lambda X, Y: 44 - 0.06 * (X - 214))
    ear(V, "earL", "head", [(136, 330), (127, 296), (115, 275), (118, 268), (130, 272), (118, 252), (124, 248), (134, 250), (150, 200), (165, 161), (171, 153), (176, 166), (195, 140), (213, 118), (217, 126), (217, 146), (228, 142), (232, 170), (240, 204), (248, 212), (238, 262), (218, 312), (180, 334)], MAUVE, [([(150, 318), (144, 280), (156, 226), (174, 184), (204, 146), (218, 176), (228, 212), (222, 262), (204, 306), (176, 324)], glass)], lambda X, Y: -40 + 0.06 * (X - 136), back=True)
    V.leaf("tooth", "head", [(128, 448, 42, 7), (131, 457, 46, 6), (137, 468, 46, 0.8)], "#EFE8F4", 0.7, seg=10); V.leaf("toothL", "head", [(116, 444, 20, 6), (114, 452, 22, 5), (113, 461, 20, 0.8)], "#EFE8F4", 0.7, seg=10)


def nidoranm(src, out):
    k = Kit(src, coat="fur"); b = lx.Beast(k); V = Low(b, q, 256, 505, slope=-0.36); add_head(b, V); face = b.skin(0.0066, 4); add_body(b, V); tree = b.skin(0.0076, 4)
    M = lambda n, L, l=0.9, f=5.0: V.marks(n, "head", face, L, d=150, lift=l, fine=f); M("patch", [(oval(130, 386, 8, 9, 0), WINE)]); M("nostril", [(line((131, 442), (134, 439), (137, 439), w=1.6), INK)]); M("mouth", [(line((124, 447), (138, 452), (152, 454), w=1.4), "#7A4E90")])
    spots(b, V, "spot", "under", tree, [(323, 385, 11, 12.5, 0), (310, 404, 8, 3.8, 80), (389, 407, 20, 13, 48)], WINE); spots(b, V, "spotb", "under", tree, [(318, 382, 12, 12, 0), (296, 402, 8, 6, 20), (376, 404, 19, 13, -40), (346, 372, 9, 7, 0)], WINE, 0, -V.N)
    b.build(voxel=0.0076, smooth=5, band=0.005, wband=0.045)
    hy.gaze(b, face, eyes_at(V, face, ((190, 398, 0.10),)) + [across(V, face, 184, 398, tip=0.75, turn=-0.6)], (22 * q, 24 * q), [(-1.02, -0.95), (-0.45, -0.10), (0.1, 0.55), (0.62, 1.04), (0.90, 0.45), (1.0, -0.22), (0.55, -0.64), (-0.3, -0.84)], [(None, "#F6F2F7", None), (so.oval(0.58, 0.70, (-0.22, -0.34)), RED, None), (so.oval(0.32, 0.42, (-0.26, -0.38)), INK, None), (so.oval(0.15, 0.17, (-0.16, -0.06)), "#FFFFFF", None)], INK, brow=(0.05, 0.7), rim=1.08, line=0.3, fine=0.0115, base=0.0016)
    k.export(out)


if __name__ == "__main__":
    nidoranm(*args())
