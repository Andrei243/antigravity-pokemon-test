# Scorbunny sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/scorbunny.py -- <the export's Scorbunny.glb> <out.glb>
# From its 3D picture, laid out in its pixels on the plane the game's front camera sees (tapukoko.py's Easel): a small white
# rabbit that can't stand still, caught at the top of a kick. It is all head, ears and feet: a round face tipped to one
# side, laughing, with a plaster over the nose; two tall ears like lit matches, orange at the ends; one great foot thrown
# out at you, pads and all, the other just touching the ground, both arms flung wide.
# WRITTEN TO BE GROWN FROM: ear and sole serve raboot.py.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, unit, spline, outward, args, sibling

tk = sibling("tapukoko"); hy, lx, lock, so, ball, Z, Head, laid, Flank, line, oval, Easel = tk.hy, tk.lx, tk.lock, tk.so, tk.ball, tk.Z, tk.Head, tk.laid, tk.Flank, tk.line, tk.oval, tk.Easel
WHITE, SHADE, ORANGE, ORANGEDK, PEACH, YELLOW, MOUTH, TONGUE, INK = "#F7F6F7", "#CDCBD6", "#F25A12", "#C23F0A", "#F8AE72", "#FBD878", "#6E1F2C", "#D9757A", "#171214"
q = 0.00136


def sharp(O_):
    """An outline whose corners stay corners where laid would round them."""
    return [tuple(np.array(p) * (1 - t) + np.array(e) * t) for p, e in zip(O_, O_[1:] + O_[:1]) for t in (0.0, 0.05, 0.95)]


def ear(V, name, bone, A, C, areas, front, d, thick=9.0):
    """An ear between its two edges: areas are painted through it, front lies on its face alone."""
    def look(X, Y):
        W = np.tile(srgb(WHITE), (len(X), 1))
        for O_, c in areas:
            m = lx.poly_mask(X, Y, O_, edge=0.9)[:, None]; W = W * (1 - m) + srgb(c) * m
        return W
    V.fin(name, bone, A, C, look, d, thick, n=84, m=17, surface="fur"); T = V.tree(name)
    if front:
        V.marks(name + "f", bone, T, front, d=60, lift=3.2, fine=4.0)


def add_body(b, V):
    V.lump("head", "head", 249, 243, 6, (62, 53, 55), WHITE, -10, sub=4, fuse=True); V.lump("cheek", "head", 246, 262, 14, (56, 34, 47), WHITE, -10, sub=4, fuse=True); V.lump("lipL", "head", 233, 255, 52, (13, 8, 10), WHITE, -14, fuse=True)
    V.lump("body", "body", 272, 318, 0, (24, 29, 22), WHITE, 6, sub=4, fuse=True); V.flesh("neck", "body", [(262, 296, 0, 12), (268, 308, 0, 17)], WHITE); V.lump("tail", "body", 290, 330, -24, (12, 11, 12), WHITE, fuse=True)
    V.flesh("armL", "armL", [(258, 302, 4, 9), (238, 305, 8, 9.5), (214, 312, 16, 14), (195, 322, 22, 16.5), (187, 328, 24, 13)], WHITE); V.flesh("armR", "armR", [(286, 302, -8, 8.5), (304, 291, -10, 10), (322, 279, -8, 14), (338, 271, -6, 13)], WHITE)
    V.flesh("legR", "legR", [(282, 326, 6, 12), (292, 332, 20, 11), (302, 340, 30, 12)], WHITE); V.lump("footR", "legR", 310, 329, 46, (20.5, 43.5, 15), WHITE, 2, sub=4, fuse=True)
    V.flesh("legL", "legL", [(268, 338, -2, 9), (273, 352, -2, 7), (280, 368, 0, 8.5), (288, 384, 2, 13)], WHITE); V.lump("footL", "legL", 299, 408, 8, (18, 44, 17), WHITE, -9, sub=4, fuse=True)
    b.paint(lambda P: smoothstep(1.5, -1.5, V.pic(P)[1] - 309.5), ORANGE, on=["footR"]); b.paint(lambda P: smoothstep(-1.5, 1.5, V.pic(P)[1] - 427 - 0.08 * (V.pic(P)[0] - 300)), ORANGE, on=["footL"])
    b.paint(lambda P: 0.6 * smoothstep(272, 298, V.pic(P)[1]), SHADE, on=["head", "cheek"]); b.paint(lambda P: 0.55 * smoothstep(335, 350, V.pic(P)[1]) * (V.pic(P)[1] < 356), SHADE, on=["body", "legR"]); b.paint(lambda P: 0.5 * smoothstep(-8 * q, -40 * q, P @ V.N), SHADE, on=["head", "body"])


def add_ears(b, V):
    L = [(228, 202), (212, 172), (205, 142), (211, 112), (228, 80), (247, 60)], [(228, 202), (244, 172), (252, 140), (256, 108), (254, 80), (247, 60)]; R = [(248, 200), (254, 158), (266, 126), (292, 100), (314, 87), (335, 80)], [(248, 200), (277, 182), (296, 160), (314, 136), (329, 108), (335, 80)]
    ear(V, "earL", "head", *L, [([(190, 128), (262, 131), (262, 50), (190, 50)], ORANGE), ([(190, 128), (262, 131), (262, 141), (190, 141)], PEACH)], [([(225, 129), (229, 145), (229, 172), (226, 197), (221, 180), (218, 155)], YELLOW)], -4)
    ear(V, "earR", "head", *R, [([(256, 122), (309, 164), (360, 100), (300, 60)], ORANGE), ([(256, 122), (309, 164), (301, 172), (248, 130)], PEACH)], [([(277, 140), (271, 156), (255, 182), (242, 193), (250, 170), (262, 150)], YELLOW)], -12)
    for i, L in enumerate(([(296, 238, 4, 9), (302, 218, 6, 10), (309, 192, 4, 0.8)], [(298, 238, 10, 10), (316, 224, 12, 11), (336, 203, 8, 0.8)], [(196, 264, 6, 8), (182, 250, 8, 8.5), (174, 232, 6, 0.8)], [(200, 274, 12, 9), (178, 266, 14, 10), (161, 251, 10, 0.8)], [(262, 200, -14, 9), (286, 187, -16, 9.5), (308, 170, -18, 0.8)], [(236, 200, -26, 10), (252, 186, -38, 10), (262, 170, -46, 0.8)])):
        V.leaf(f"tuft{i}", "head", L, WHITE, 0.55)
    for i, (X, Y, a, r) in enumerate(((250, 300, 20, (6.5, 5)), (272, 292, -40, (10, 5.5)))):
        V.lump(f"knot{i}", "body", X, Y, 26, (*r, 5), ORANGEDK, a)


def add_face(b, V, tree):
    M = lambda n, L, l=1.0, f=5.0, bone="head": V.marks(n, bone, tree, L, d=80, lift=l, fine=f)
    M("mouth", [([(217, 269), (224, 262), (234, 263), (242, 259), (250, 253), (264, 252), (263, 263), (255, 272), (244, 278), (230, 278)], MOUTH)]); M("tongue", [([(230, 276), (240, 268), (254, 262), (261, 262), (254, 271), (243, 276.5)], TONGUE)], 1.9)
    M("nose", [(oval(233, 249, 5.5, 4), PEACH), (line((235, 250), (236, 254), (239, 258), w=1.3), "#8C6A6A")], 1.0); M("plaster", [([(211, 236), (217, 231), (243, 222), (248, 224), (251, 241), (247, 244), (221, 252), (216, 250)], "#D99A56")], 1.8); M("plaster1", [([(213, 236.5), (218, 233), (243, 224), (246, 226), (249, 240), (246, 242), (221, 250), (217, 248)], YELLOW)], 2.7)
    M("pad", [([(296, 328), (321, 326), (322, 343), (297, 347)], "#F2BC62")], 1.0, 6, "legR"); M("toeR", [(line((305, 292), (306, 299), (304, 308), w=1.7), ORANGEDK), (line((316, 293), (318, 300), (317, 307), w=1.7), ORANGEDK)], 1.0, 5, "legR"); M("toeL", [(line((291, 429), (292, 440), (295, 448), w=1.7), ORANGEDK), (line((302, 428), (304, 440), (308, 447), w=1.7), ORANGEDK)], 1.0, 5, "legL")
    M("fingerL", [(line((186, 316), (181, 320), (179, 324), w=1.3), "#A9A6B4"), (line((190, 326), (185, 330), (183, 334), w=1.3), "#A9A6B4")], 1.0, 5, "armL"); M("fingerR", [(line((334, 262), (341, 264), (346, 268), w=1.3), "#A9A6B4"), (line((337, 270), (344, 271), (348, 275), w=1.3), "#A9A6B4")], 1.0, 5, "armR")


def eyes_at(V, tree, L):
    """Places for the two eyes from their pixels, each looking a little its own way: the one toward +X first."""
    O = unit(*(V.N + 0.17 * Z)); E = []
    for X, Y, a in L:
        h = tree.ray_cast(Vector(V.at(X, Y, 80) + 0.15 * O), Vector(-O)); E.append((np.array(h[0]), unit(*(V.N * math.cos(a) + V.E * math.sin(a) + Z * 0.02))))
    return E


def scorbunny(src, out):
    k = Kit(src, coat="fur"); b = lx.Beast(k); V = Easel(b, q, 258, 456); add_body(b, V); tree = b.skin(0.0054); add_ears(b, V); add_face(b, V, tree); b.build(voxel=0.0054, smooth=4, band=0.0028, wband=0.025)
    hy.gaze(b, tree, eyes_at(V, tree, ((266, 230, 0.18), (203, 253, -0.75))), (10 * q, 11.5 * q), so.oval(1, 1, n=16), [(None, INK, None), (so.oval(0.62, 0.42, (0.2, -0.5)), ORANGE, None), (so.oval(0.48, 0.46, (-0.18, 0.42)), "#FFFFFF", None)], INK, brow=(0.35, 0.3), rim=1.06, line=0.3, fine=0.006, base=0.0008)
    k.export(out)


if __name__ == "__main__":
    scorbunny(*args())
