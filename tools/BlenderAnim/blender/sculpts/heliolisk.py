# Heliolisk sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/heliolisk.py -- <the export's Heliolisk.glb> <out.glb>
# From its 3D picture, laid out in its pixels on the plane the game's front camera sees (skeledirge.py's Low): a frilled lizard at a gallop on
# its hind legs, screaming at the sun. The black neck spreads like a bell over the chest and out from under it stand the points of
# the folded frill; the beak gapes on a red throat; the arms are flung out like a tightrope walker's, one thigh is up at
# the hip and the other foot just touches; and the tail, longer than the rest of it, streams away behind.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, srgb, smoothstep, unit, args, sibling

nf = sibling("nidoranf"); Low, hy, lx, so, Z, oval, line, eyes_at, across, sharp = nf.Low, nf.hy, nf.lx, nf.so, nf.Z, nf.oval, nf.line, nf.eyes_at, nf.across, nf.sharp
YELLOW, YELLOWDK, YELLOWLT, BLACK, BLACKDK, BLACKLT, ORANGE, ORANGEDK, MAW, TONGUE, WHITE, BLUE, INK = "#F2D634", "#B8961A", "#FBEE86", "#55585C", "#303236", "#787C82", "#EE7E20", "#B4540E", "#7E222C", "#EC8480", "#F8F8F8", "#1E6CC4", "#101014"
q = 0.00155


def heliolisk(src, out):
    k = Kit(src, coat="scales"); b = lx.Beast(k); V = sibling("frogadier").pressed(100, 220, 0.74)(b, q, 165, 500, slope=-0.30)
    V.lump("skull", "head", 153, 218, 4, (37, 39, 33), BLACK, 0, sub=5, fuse=True); V.flesh("beak", "head", [(142, 202, 8, 23), (120, 200, 12, 16), (100, 203, 16, 8), (91, 204, 17, 3)], BLACK, seg=22); face = b.skin(0.0068, 4); V.flesh("neckh", "head", [(152, 246, 0, 21), (148, 268, 0, 17), (147, 284, 0, 22)], BLACK, seg=22)
    V.lump("bell", "body", 147, 312, 0, (45, 28, 38), BLACK, 0, sub=5, fuse=True); V.flesh("neck", "body", [(147, 276, 0, 18), (147, 294, 0, 30)], BLACK, seg=22); V.flesh("trunk", "body", [(154, 330, 0, 34), (156, 362, 0, 36), (160, 392, 0, 40), (166, 412, 0, 36)], YELLOW, seg=28)
    V.flesh("tail", "tail", [(180, 412, -14, 32), (222, 424, -34, 20), (272, 424, -50, 18), (314, 409, -62, 16), (354, 388, -72, 13), (394, 361, -80, 11.5), (426, 346, -86, 10.5), (464, 341, -92, 9), (476, 342, -94, 5)], YELLOW, seg=22)
    V.flesh("armR", "armR", [(178, 322, 10, 14), (206, 326, 20, 10), (238, 330, 28, 8)], YELLOW, seg=16); V.flesh("armL", "armL", [(118, 322, -4, 14), (94, 342, 4, 10), (72, 359, 10, 8)], YELLOW, seg=16)
    V.flesh("thighR", "legR", [(188, 388, 12, 38), (222, 374, 28, 29), (250, 374, 38, 23)], YELLOW, seg=24); V.flesh("shinR", "legR", [(254, 380, 40, 18), (244, 408, 44, 13), (242, 420, 46, 12.5)], YELLOW, seg=18); V.flesh("thighL", "legL", [(148, 416, -4, 36), (138, 440, 4, 27), (142, 452, 6, 18)], YELLOW, seg=22); V.flesh("shinL", "legL", [(150, 454, 6, 14), (176, 452, -4, 11), (180, 470, -4, 9.5)], YELLOW, seg=18)
    X, Y, D = lambda P: V.pic(P)[0], lambda P: V.pic(P)[1], V.deep; sun = lambda c, r, k_: (lambda P: k_ * np.exp(-(((np.stack(V.pic(P), 1) - c) / r) ** 2).sum(1)) * (D(P) > 0)); poly = lambda O_, e=2.2: (lambda P: lx.poly_mask(X(P), Y(P), O_, edge=e))
    b.paint(lambda P: 0.5 * smoothstep(0, -38, D(P)), YELLOWDK, on=["trunk", "thigh", "tail"]); b.paint(lambda P: 0.5 * smoothstep(396, 432, Y(P)), YELLOWDK, on=["trunk", "tail"]); b.paint(sun((150, 368), (18, 26), 0.6), YELLOWLT, on=["trunk"]); b.paint(sun((252, 366), (10, 10), 0.7), YELLOWLT, on=["thighR"]); b.paint(lambda P: 0.5 * smoothstep(0, -34, D(P)), BLACKDK, on=["skull", "bell", "neck", "beak"]); b.paint(sun((132, 190), (24, 7), 0.6), BLACKLT, on=["beak", "skull"]); b.paint(sun((148, 304), (22, 9), 0.5), BLACKLT, on=["bell"])
    b.paint(lambda P: smoothstep(-2, 2, X(P) + 0.6 * (Y(P) - 380) - 362), ORANGE, on=["tail"]); b.paint(lambda P: smoothstep(-2, 2, X(P) + 0.3 * (Y(P) - 350) - 418), BLACK, on=["tail"]); b.paint(poly([(214, 340), (250, 340), (243, 366), (238, 384), (236, 406), (208, 412), (206, 386)]), ORANGE, on=["thighR"]); b.paint(poly([(106, 426), (140, 433), (166, 432), (150, 450), (126, 453), (108, 448)]), ORANGE, on=["thighL"])
    tree = b.skin(0.0074, 4); V.marks("zigR", "legR", tree, [(line((248, 353), (219, 361), (236, 380), (212, 402), w=1.3), "#7A3A0C")], d=150, lift=0.8, fine=6); V.marks("zigL", "legL", tree, [(line((116, 438), (121, 431), (138, 450), (158, 434), w=1.3), "#7A3A0C")], d=150, lift=0.8, fine=6)
    F = lambda n, bone, L, c, f=0.4: V.leaf(n, bone, L, c, f, seg=12, surface="scales")
    for i, (x, y, d) in enumerate(((82, 312, 8), (94, 350, 44), (134, 370, 66), (190, 360, 56), (218, 320, 16), (206, 292, -22), (104, 288, -26), (212, 346, -44), (158, 366, -70), (100, 346, -58))):
        c = np.array((147, 310, 0.0)); t = np.array((x, y, d), float); u = t - c; F(f"frill{i}", "body", [(*(c + u * 0.42), 20), (*(c + u * 0.68), 17), (*t, 0.9)], ORANGE if i % 2 == 0 else "#F29038", 0.34)
    V.lump("gape", "head", 126, 230, 12, (25, 25, 17), MAW, 0, sub=4, surface="skin"); V.lump("tongue", "head", 126, 245, 20, (20, 11, 15), TONGUE, -16, sub=3, surface="skin"); V.roll("jaw", "head", [(152, 240, 6, 12), (138, 252, 12, 11), (120, 259, 16, 8), (103, 261, 20, 4)], YELLOW, seg=16, surface="scales")
    F("hornR", "head", [(163, 204, 18, 15), (174, 188, 16, 10), (179, 176, 14, 1)], BLACK, 0.7); F("hornL", "head", [(132, 192, -14, 13), (134, 180, -18, 8), (138, 169, -20, 1)], BLACK, 0.7)
    for n, bone, root, T in (("R", "armR", (244, 331, 30), ((266, 317, 34), (270, 331, 40), (268, 344, 34))), ("L", "armL", (68, 361, 12), ((36, 354, 10), (38, 367, 20), (46, 377, 18))), ("FR", "legR", (258, 414, 48), ((291, 399, 46), (300, 410, 54), (301, 422, 50))), ("FL", "legL", (174, 480, 4), ((146, 497, 10), (152, 503, 20), (161, 503, 26)))):
        r = np.array(root, float); big = n[0] == "F"; V.lump("palm" + n, bone, *root, (13, 11, 9) if big else (9, 9, 7), BLACK, 0, sub=3, surface="scales")
        for i, t in enumerate(T):
            t = np.array(t, float); F(f"digit{n}{i}", bone, [(*r, 6 if big else 5), (*(r * 0.45 + t * 0.55), 5 if big else 4), (*t, 0.8)], BLACK, 0.9)
    V.marks("nostril", "head", face, [(oval(103, 201, 1.8, 1.2, 0), INK)], d=130, lift=0.8, fine=4)
    b.build(voxel=0.0080, smooth=4, band=0.004, wband=0.035)
    hy.gaze(b, face, eyes_at(V, face, ((157, 213, 0.0),)) + [across(V, face, 146, 210, tip=0.9, turn=-0.4)], (17 * q, 16 * q), [(-0.92, 0.92), (0.0, 0.96), (0.95, 0.66), (1.0, 0.26), (0.55, -0.60), (0.0, -1.0), (-0.62, -0.78), (-1.0, 0.0)], [(None, WHITE, None), (so.oval(0.54, 0.80, (-0.34, 0.34)), BLUE, None), (so.oval(0.26, 0.42, (-0.30, 0.42)), INK, None), (so.oval(0.14, 0.24, (-0.24, 0.54)), "#FFFFFF", None)], INK, brow=(0.05, 0.4), rim=1.10, line=0.34, fine=0.0082, base=0.0016)
    k.export(out)


if __name__ == "__main__":
    heliolisk(*args())
