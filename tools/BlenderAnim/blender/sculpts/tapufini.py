# Tapu Fini sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/tapufini.py -- "<the export's Tapu Fini.glb>" <out.glb>
# From its 3D picture, laid out in its pixels, read in a mirror so that it faces as the others do, on the plane the game's front
# camera sees (tapukoko.py's Easel and Shell): a lady of the sea standing in her own mask. It has come open behind her as
# the two halves of a swordfish's head: a great purple visor swept back over her, painted in white and brown frets, a long
# bill thrown up from its brow and a fin on its crown, and the lower jaw like a boat under her feet; between them, slim and
# black, she holds out her webbed hands, and pale blue hair falls past her face and spreads in two fins at her sides.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, unit, spline, loop, hull, outward, args, sibling

tk = sibling("tapukoko"); hy, lx, lock, so, ball, Z, Head, laid, Flank, line, oval, Easel, Shell = tk.hy, tk.lx, tk.lock, tk.so, tk.ball, tk.Z, tk.Head, tk.laid, tk.Flank, tk.line, tk.oval, tk.Easel, tk.Shell
lit = sibling("regirock").lit
PURPLE, PURPLELT, PURPLEDK, BLACK, SLATE, BLUE, BLUELT, BLUEDK, WHITE, BROWN, TEAL, VIOLET, INK = "#7F4FD0", "#9566E4", "#4A2E92", "#272C2B", "#3F4644", "#A9CCF2", "#CDE8FB", "#86AEDD", "#F6F4F8", "#5B4350", "#35B7B0", "#8A5CE0", "#151918"
q = 0.00152


def sharp(O_):
    """An outline whose corners stay corners where laid would round them."""
    return [tuple(np.array(p) * (1 - t) + np.array(e) * t) for p, e in zip(O_, O_[1:] + O_[:1]) for t in (0.0, 0.05, 0.95)]


def add_mask(b, V):
    inner = lambda a, h: srgb(PURPLEDK) + (srgb(PURPLE) * 0.86 - srgb(PURPLEDK)) * smoothstep(25, 85, h)[:, None]; outer = lambda a, h: srgb(PURPLE) + (srgb(PURPLELT) - srgb(PURPLE)) * smoothstep(70, 10, h)[:, None]
    A = Shell(V.at(247, 238, -8), V.way(0.73, 0.68, 0.0), V.way(-0.57, 0.6, -0.5), np.array((117, 94, 104)) * q, 6 * q); A.build(b, "visor", "body", outer, inner, INK, 4.4 * q, n=31)
    C = Shell(V.at(252, 404, -4), V.way(0.87, -0.5, 0.0), V.way(-0.4, -0.66, -0.6), np.array((93, 68, 60)) * q, 6 * q); C.build(b, "keel", "body", outer, inner, INK, 4.2 * q, n=25)
    # the frets, by each shell's own angles: a row standing on the rim, a few higher up
    R = lambda c, h0, h1, w, col: [(sharp([(c - w, h0), (c + w, h0), (c + w * 0.92, h1), (c - w * 0.92, h1)]), BROWN), (sharp([(c - w + 5, h0 + 5.5), (c + w - 5, h0 + 5.5), (c + w * 0.92 - 5, h1 - 4), (c - w * 0.92 + 5, h1 - 4)]), col)]
    A.lay(b, "fret", "body", sum([R(c, 50 if i % 2 else 57, 85, 17, WHITE) for i, c in enumerate(range(12, 372, 45))], []) + sum([R(c, 20, 43, 21, BLUE if c == 65 else WHITE) for c in (65, 185, 305)], []), 1.2 * q); C.lay(b, "fretj", "body", sum([R(c, 52, 85, 18, WHITE) for c in range(24, 384, 60)], []), 1.2 * q)
    for i, (L, c) in enumerate((([(311, 134, 6), (302, 158, 12), (322, 156, 20), (328, 146, -8), (417, 41, 0)], (PURPLEDK, PURPLE, PURPLELT)), ([(303, 162, 12), (333, 168, 4), (322, 152, 20), (326, 150, -10), (418, 40, 0)], (INK, BLACK, SLATE)))):
        W, F = hull([V.at(*p) for p in L], merge=3); b.add(f"sword{i}", (W, F), None, "body", tint=lit(W, F, c, i), fuse=False, surface="shell")
    V.roll("crest", "body", [(262, 124, -44, 8), (246, 106, -48, 12), (222, 93, -50, 12), (192, 86, -50, 11.5), (166, 88, -50, 11), (147, 96, -50, 9)], PURPLE, seg=18); V.sail("web", "body", [(252, 118), (240, 104), (212, 94), (186, 93), (164, 99), (172, 106), (171, 117), (181, 113), (187, 121), (187, 134), (207, 130), (232, 124)], BLUE, -50, 2.4)


def add_body(b, V, H):
    f = 26; b.add("skull", H.ball(0, 0, 0, np.array((31, 30, 33)) * q), BLACK, "head"); b.add("chin", H.ball(0, 8 * q, -16 * q, np.array((22, 20, 18)) * q), BLACK, "head")
    V.flesh("neck", "head", [(246, 232, f, 8), (246, 246, f, 6.5), (247, 260, f, 9)], BLACK); V.flesh("trunk", "body", [(248, 260, f, 11), (249, 280, f, 18), (247, 302, f, 17), (246, 322, f, 19), (242, 350, f, 18.5), (240, 380, f, 15.5), (244, 406, f, 12.5), (250, 428, f, 9), (252, 442, f, 5)], BLACK); V.flesh("train", "body", [(238, 372, f - 4, 13), (222, 388, f - 6, 10), (206, 392, f - 8, 6), (188, 390, f - 8, 1.5)], BLACK)
    V.flesh("armL", "armR", [(234, 280, f + 10, 8), (216, 292, f + 24, 6.5), (196, 306, f + 34, 6), (174, 312, f + 40, 6), (152, 317, f + 44, 8)], BLACK); V.flesh("armR", "armL", [(270, 280, f + 6, 7.5), (290, 298, f + 12, 6), (314, 310, f + 16, 5), (344, 316, f + 20, 6), (366, 320, f + 22, 7.5)], BLACK)
    for n, a, root, T, d in (("L", "armR", (150, 318), ((132, 322, 124, 345), (142, 332, 121, 344), (160, 332, 152, 344)), f + 46), ("R", "armL", (368, 320), ((392, 322, 405, 330), (386, 334, 400, 342), (366, 336, 373, 349)), f + 22)):
        for i, (X, Y, x, y) in enumerate(T):
            if n == "L" and i == 0:
                X, Y, x, y = 138, 318, 131, 330
            V.flesh(f"finger{n}{i}", a, [(*root, d, 6.5), ((root[0] + X) / 2, (root[1] + Y) / 2, d + 4, 5), (X, Y, d + 4, 3.6)], BLACK, seg=12); V.roll(f"nail{n}{i}", a, [(X * 1.06 - root[0] * 0.06, Y * 1.06 - root[1] * 0.06, d + 4, 3.4), ((X + x) / 2, (Y + y) / 2, d + 5, 3.4), (x, y, d + 4, 0.6)], VIOLET, seg=10)
        w = [(root[0], root[1] + 4), (T[0][0], T[0][1]), (T[1][0], T[1][1]), (T[2][0], T[2][1])]; V.sail("webbing" + n, a, w, BLACK, d + 2, 1.6)
    b.paint(lambda P: 0.55 * np.exp(-(((np.stack(V.pic(P), 1) - (240, 340)) / (11, 40)) ** 2).sum(1)) * (P @ V.N > 0), SLATE, on=["trunk"])
    # the wreath at her throat: four fat petals in a ring
    for i, (X, Y, d, r, a) in enumerate(((229, 272, f + 14, (15, 27, 13), -32), (270, 272, f + 10, (15, 25, 13), 30), (249, 294, f + 18, (24, 9, 9), 4), (249, 262, f - 16, (26, 14, 11), 0))):
        V.lump(f"petal{i}", "body", X, Y, d, r, PURPLELT if i < 2 else PURPLE, a)
    V.marks("seam", "body", V.tree("petal"), [(line((216, 262), (228, 270), (240, 284), w=1.4), PURPLEDK), (line((262, 262), (272, 262), (284, 260), w=1.4), PURPLEDK)], d=60, lift=1.0, fine=5); V.leaf("pearl", "body", [(246, 272, f + 14, 3), (249, 284, f + 27, 7), (252, 296, f + 26, 1)], WHITE, 0.6)
    V.sail("gown", "body", [(250, 350), (258, 363), (258, 376), (253, 387), (255, 400), (257, 407), (250, 418), (250, 430), (243, 437), (241, 414), (240, 398), (245, 372)], BLUE, f + 20, 2.2)


def add_hair(b, V):
    tone = lambda X, Y: srgb(BLUELT) + (srgb(BLUEDK) - srgb(BLUELT)) * np.clip(0.9 * np.exp(-((np.asarray(X) - 262) / 60) ** 2) * smoothstep(330, 230, np.asarray(Y)), 0, 1)[:, None]
    V.sail("hairL", "head", [(236, 196), (216, 222), (192, 248), (174, 264), (184, 284), (194, 304), (197, 322), (186, 330), (150, 336), (124, 334), (100, 326), (118, 336), (133, 345), (128, 357), (98, 362), (130, 367), (146, 374), (148, 386), (122, 398), (152, 397), (190, 382), (216, 362), (224, 342), (220, 322), (211, 298), (207, 270), (212, 246), (224, 224), (234, 212)], tone, 34, 3.0, smooth=2)
    V.sail("hairR", "head", [(286, 172), (297, 190), (303, 216), (305, 244), (298, 276), (284, 304), (270, 326), (290, 334), (326, 337), (317, 350), (358, 357), (337, 368), (372, 378), (330, 380), (288, 371), (264, 356), (262, 334), (273, 306), (286, 276), (291, 240), (288, 208)], tone, 16, 3.0, smooth=2)
    V.leaf("tressL", "head", [(250, 178, 36, 8), (232, 200, 44, 9), (216, 232, 42, 8), (208, 268, 40, 6.5), (214, 306, 40, 5), (222, 338, 40, 0.8)], BLUE, 0.6); V.leaf("tressR", "head", [(270, 176, 30, 8), (290, 194, 32, 8), (298, 228, 30, 7), (294, 268, 28, 6), (276, 306, 26, 5), (264, 338, 24, 0.8)], BLUEDK, 0.6)
    V.leaf("cape", "head", [(256, 182, -8, 20), (252, 216, -14, 30), (250, 262, -14, 26), (250, 300, -10, 0.8)], BLUEDK, 0.5)


def tapu_fini(src, out):
    k = Kit(src, coat="skin"); b = lx.Beast(k); V = Easel(b, q, 250, 526, flip=True); H = Head(V, V.at(259, 208, 32), 10, 0); add_body(b, V, H); tree = b.skin(0.0046); add_mask(b, V); add_hair(b, V)
    V.marks("blaze", "head", tree, [([(249, 193), (266, 195), (286, 192), (276, 200), (269, 204), (266, 227), (260, 204), (254, 199)], WHITE)], d=80, lift=1.0, fine=6)
    b.build(voxel=0.0046, smooth=3, band=0.0024, wband=0.03); O = unit(*(V.N + 0.17 * Z)); E = []
    for X, Y, a in ((242, 219, -0.3), (281, 219, 0.45)):          # her own left eye comes first: the picture is read in a mirror
        h = tree.ray_cast(Vector(V.at(X, Y, 60) + 0.2 * O), Vector(-O)); n = unit(*(np.array(h[1]) + V.N * 0.9)); E.append((np.array(h[0]), n))
    L = [(-0.95, -0.1), (-0.7, 0.5), (0.0, 0.85), (0.7, 0.9), (1.05, 0.75), (0.95, -0.1), (0.5, -0.8), (-0.1, -0.95), (-0.65, -0.7)]
    hy.gaze(b, tree, E, (10.5 * q, 12.5 * q), L, [(None, WHITE, None), (so.oval(0.68, 0.82, (0.02, -0.04)), TEAL, None), (so.oval(0.42, 0.6, (0.02, 0.02)), INK, None), (so.oval(0.17, 0.17, (-0.2, 0.36)), "#FFFFFF", None), ([(-1.1, 0.42), (1.2, 0.62), (1.2, 1.2), (-1.1, 1.2)], BLUE, None)], INK, brow=(0.3, 0.3), rim=1.14, line=0.26, fine=0.006, base=0.0022, shut="#CFE0F5")
    k.export(out)


if __name__ == "__main__":
    tapu_fini(*args())
