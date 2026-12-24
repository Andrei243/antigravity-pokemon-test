# Toxtricity, the Amped Form, sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/toxtricity.py -- <the export's Toxtricity.glb> <out.glb>
# From its 3D picture, laid out in its pixels on the plane the game's front camera sees (tapukoko.py's Easel): a punk of a
# lizard between two songs. It stands with its shoulders up and its head hung to one side, scowling back over a shoulder,
# long arms down to its knees; a mohawk like a burst of yellow glass stands off the back of its skull between two horns.
# The breast is yellow, with six lilac gills across it that it plays like strings; the waist is a wasp's, the hips and
# wrists studded with spikes, the legs banded in yellow.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, unit, spline, loop, hull, outward, args, sibling

tk = sibling("tapukoko"); hy, lx, lock, so, ball, Z, Head, laid, Flank, line, oval, Easel = tk.hy, tk.lx, tk.lock, tk.so, tk.ball, tk.Z, tk.Head, tk.laid, tk.Flank, tk.line, tk.oval, tk.Easel
sharp = sibling("scorbunny").sharp
PURPLE, PURPLEDK, PURPLELT, LILAC, LILACDK, YELLOW, YELLOWDK, GLASS, GOLD, WHITE, INK = "#6D3FA6", "#4B2A78", "#8250BC", "#B07FE0", "#8E5FC0", "#F7E03C", "#D2B422", "#F6F0BE", "#F8DA62", "#F6F5F8", "#1C1226"
q = 0.00206


def stud(b, V, n, bone, c, d, r, h, colour=LILAC):
    c = np.array(c, float); d = unit(*d); b.add(n, outward(tube([c - d * r * 0.5 * q, c + d * h * 0.5 * q, c + d * h * q], np.array([r, r * 0.55, 0.5]) * q, seg=12, per=4)), colour, bone, fuse=False, surface="shell")


def add_body(b, V):
    V.flesh("trunk", "body", [(256, 206, -6, 33), (262, 230, -4, 45), (270, 258, 0, 47), (273, 288, 2, 41), (272, 318, 2, 32), (270, 344, 0, 28), (271, 370, 0, 32), (272, 392, 0, 32)], PURPLE, seg=28); V.flesh("hump", "body", [(238, 188, 0, 25), (262, 200, -12, 33), (286, 224, -12, 30)], PURPLE)
    V.flesh("armR", "armR", [(296, 226, -2, 25), (318, 256, 4, 20), (336, 288, 10, 19.5), (349, 322, 14, 20.5), (355, 352, 16, 16.5), (357, 374, 18, 13.5), (360, 392, 20, 19), (361, 404, 21, 21)], PURPLE); V.flesh("armL", "armL", [(236, 232, 2, 22), (222, 264, 8, 18), (208, 296, 12, 19.5), (194, 326, 16, 19), (185, 352, 18, 14), (181, 372, 20, 11.5), (181, 392, 22, 16), (182, 404, 23, 17)], PURPLE)
    for n, a, L in (("R0", "armR", [(349, 402, 27, 11), (345, 424, 38, 8.5), (346, 443, 44, 8), (343, 458, 46, 7.5)]), ("R1", "armR", [(362, 408, 28, 11), (362, 432, 34, 8.8), (359, 452, 36, 8.6), (354, 467, 36, 7.5)]), ("R2", "armR", [(376, 402, 18, 11), (384, 424, 20, 8.8), (387, 446, 20, 8.8), (381, 464, 20, 7.5)]), ("L0", "armL", [(174, 404, 26, 11), (168, 426, 30, 8), (171, 448, 32, 7.8), (179, 464, 33, 7)]), ("L1", "armL", [(191, 400, 30, 9), (197, 418, 39, 7.5), (201, 433, 45, 7.5), (203, 446, 48, 6.5)]), ("L2", "armL", [(170, 400, 14, 9), (166, 424, 10, 7.5), (166, 440, 8, 7)])):
        V.flesh("claw" + n, a, L, PURPLE, seg=14)
    V.flesh("legL", "legL", [(248, 392, 4, 28), (238, 418, 8, 24), (232, 444, 10, 19.5), (230, 466, 8, 17), (229, 480, 8, 18)], PURPLE); V.flesh("legR", "legR", [(296, 392, -2, 29), (306, 420, 0, 25), (313, 446, 2, 19.5), (318, 468, 2, 17), (320, 482, 4, 18)], PURPLE)
    for t, X, Y, d in (("L", 222, 488, 16), ("R", 322, 494, 12)):
        V.lump("sole" + t, "leg" + t, X, Y - 2, d, (24, 9.5, 26), PURPLE, fuse=True)
        for i, (x, e) in enumerate(((-20, 20), (1, 27), (20, 20))):
            V.lump(f"toe{t}{i}", "leg" + t, X + x, Y - 1, d + e, (10.5, 9.5, 12), PURPLE, fuse=True)
        W, F = ball(V.at(X, Y + 7, d + 10), np.array((28, 34, 4)) * q, V.E, Z, sub=3); b.add("pad" + t, outward((W, F)), YELLOW, "leg" + t, fuse=False, surface="skin")
    V.flesh("tail", "tail", [(282, 380, -28, 19), (296, 392, -52, 14), (312, 398, -74, 9), (330, 394, -90, 1.5)], PURPLE)
    b.paint(lambda P: 0.6 * smoothstep(-2 * q, -36 * q, P @ V.N), PURPLEDK, on=["trunk", "hump", "leg"]); b.paint(lambda P: 0.5 * smoothstep(352, 384, V.pic(P)[1]) * (V.pic(P)[1] < 415), PURPLEDK, on=["trunk", "leg"]); b.paint(lambda P: 0.6 * np.exp(-(((np.stack(V.pic(P), 1) - (334, 280)) / (10, 44)) ** 2).sum(1)) * (P @ V.N > 6 * q), PURPLELT, on=["armR"])


BIB = [(236, 208), (256, 199), (273, 205), (282, 219), (283, 233), (291, 240), (303, 256), (313, 275), (318, 292), (308, 286), (304, 300), (298, 322), (286, 350), (274, 378), (264, 394), (254, 374), (250, 346), (250, 318), (246, 296), (234, 290), (219, 292), (220, 272), (232, 246), (244, 248), (243, 232), (232, 224)]


def add_marks(b, V, tree):
    M = lambda n, L, l=1.2, f=8.0, bone="under", **kw: V.marks(n, bone, tree, L, d=90, lift=l, fine=f, **kw)
    b.paint(lambda P: lx.poly_mask(*V.pic(P), BIB, edge=2.0) * (P @ V.N > 0), YELLOW, on=["trunk", "hump"]); M("bib", [(BIB, YELLOW)], 1.4, 12)
    for i, L in enumerate(([(236, 250, 47, 4), (238, 272, 54, 9.5), (246, 296, 52, 9), (252, 312, 46, 2)], [(248, 272, 54, 4), (253, 292, 58, 8.5), (259, 310, 52, 7), (263, 322, 45, 1)], [(270, 272, 54, 4), (268, 292, 59, 8.5), (268, 310, 53, 6.5), (269, 322, 46, 1)], [(284, 250, 48, 4), (285, 274, 55, 10), (285, 298, 51, 9.5), (284, 313, 45, 2)], [(256, 314, 42, 4), (257, 330, 42, 7.5), (259, 346, 36, 1)], [(281, 310, 42, 4), (277, 330, 41, 8), (271, 347, 35, 1)])):
        V.leaf(f"gill{i}", "body", L, LILAC, 0.75, surface="skin")
    M("bandL", [([(221, 447), (230, 440), (243, 441), (244, 455), (234, 457)], YELLOW), ([(224, 407), (232, 416), (221, 420)], YELLOW), ([(218, 461), (225, 465), (219, 470)], YELLOW)]); M("bandR", [([(299, 442), (306, 444), (320, 455), (307, 461), (299, 456)], YELLOW), ([(308, 420), (322, 414), (324, 432)], YELLOW), ([(316, 470), (326, 461), (328, 473)], YELLOW)])
    back = lambda n, L: V.marks(n, "under", tree, L, d=0, lift=1.2, fine=8.0, out=-V.N); back("bandb", [([(222, 442), (248, 436), (248, 452), (226, 456)], YELLOW), ([(296, 440), (328, 446), (326, 462), (300, 456)], YELLOW), ([(290, 410), (320, 404), (312, 420)], YELLOW)])


def add_spikes(b, V):
    for t, L, S in (("L", [(222, 350, 18, 8), (234, 366, 26, 15), (238, 388, 28, 16), (248, 404, 24, 7)], [((226, 366, 34), (-0.85, 0.05, 0.4)), ((230, 388, 40), (-0.6, 0, 0.75)), ((228, 354, 14), (-0.6, 0.55, 0)), ((244, 394, 42), (0.1, -0.2, 1))]), ("R", [(318, 344, 6, 9), (314, 364, 16, 19), (304, 386, 24, 20), (284, 402, 26, 7)], [((320, 350, 10), (0.75, 0.55, 0.1)), ((326, 362, 16), (0.9, 0.25, 0.1)), ((324, 374, 26), (0.95, 0.05, 0.35)), ((302, 390, 44), (0.1, 0, 1)), ((318, 392, 34), (0.6, -0.2, 0.7))])):
        V.roll("frill" + t, "body", L, LILAC, seg=18)
        for i, (p, d) in enumerate(S):
            stud(b, V, f"stud{t}{i}", "body", V.at(*p), V.way(*d), 9, 20)
    for i, (X, Y, a) in enumerate(((258, 378, 0), (288, 374, 0), (272, 366, 0))):
        stud(b, V, f"studb{i}", "body", V.at(X, Y, -30), -V.N * 0.9 + Z * 0.35 + V.E * (X - 272) / 40, 9, 20)
    for t, a, X, Y, d, r in (("R", "armR", 357, 377, 19, 13.5), ("L", "armL", 181, 375, 21, 11.5)):       # the studded cuffs
        c = V.at(X, Y, d); T = np.linspace(0, 2 * math.pi, 18, endpoint=False); b.add("cuff" + t, outward(loop([c + (V.E * math.cos(k) + V.N * math.sin(k)) * r * q for k in T], 5.0 * q, seg=10, per=2)), LILAC, a, fuse=False, surface="shell")
        for i, k in enumerate(np.linspace(0.5, 2 * math.pi + 0.5, 5, endpoint=False)):
            e = V.E * math.cos(k) + V.N * math.sin(k); stud(b, V, f"cuffstud{t}{i}", a, c + e * (r + 2) * q, e + Z * 0.05, 7, 17)
    for i, (p, d) in enumerate((((312, 232, -14), (0.7, 0.5, -0.2)), ((300, 296, -24), (0.5, 0.1, -0.6)), ((292, 262, -40), (0.2, 0.2, -1)), ((284, 322, -30), (0.2, 0.1, -1)))):
        stud(b, V, f"spine{i}", "body", V.at(*p), V.way(*d), 9, 22, PURPLE)


def add_head(b, V, H):
    V.flesh("neck", "head", [(256, 204, 4, 28), (244, 194, 14, 28), (236, 188, 20, 27)], PURPLE); V.flesh("skull", "head", [(256, 182, 14, 25), (240, 186, 20, 28), (226, 200, 26, 23), (215, 218, 30, 15), (208, 236, 32, 5.5)], PURPLE, seg=26)
    V.flesh("hornF", "head", [(217, 186, 44, 9.5), (219, 168, 46, 9), (225, 150, 44, 6), (231, 134, 40, 0.8)], PURPLE); V.flesh("hornR", "head", [(252, 188, 26, 20), (272, 172, 28, 17), (296, 156, 28, 11.5), (316, 144, 26, 7), (328, 136, 24, 3.5)], PURPLE); V.flesh("hornL", "head", [(206, 212, 2, 15), (184, 217, -8, 12), (164, 222, -14, 8), (146, 226, -18, 2.5)], PURPLE)
    OUT = [(209, 242), (193, 231), (170, 203), (148, 176), (125, 146), (146, 157), (164, 167), (155, 143), (146, 119), (160, 126), (150, 98), (141, 71), (160, 94), (176, 116), (175, 99), (171, 82), (186, 101), (199, 121), (206, 94), (215, 63), (224, 90), (229, 114), (238, 97), (249, 128), (262, 108), (274, 92), (275, 124), (274, 152), (256, 166), (236, 172), (220, 184), (212, 204), (210, 224)]
    IN = [(209, 236), (190, 214), (168, 188), (150, 165), (168, 175), (172, 171), (161, 137), (171, 146), (166, 122), (158, 98), (176, 122), (187, 134), (182, 106), (194, 122), (205, 138), (211, 112), (219, 87), (226, 118), (230, 134), (240, 116), (248, 146), (260, 130), (270, 118), (269, 150), (250, 164), (230, 172), (214, 186), (209, 206)]
    V.sail("mane", "head", sharp(OUT), GOLD, 4, 6.0, fine=26); T = V.tree("mane"); V.marks("glass", "head", T, [(sharp(IN), GLASS)], d=60, lift=1.6, fine=22); V.marks("glassb", "head", T, [(sharp(IN), GLASS)], d=0, lift=1.6, fine=22, out=-V.N)
    for i, (L, c) in enumerate((([(200, 196, 14, 13), (180, 160, 22, 13), (160, 112, 26, 0.8)], GOLD), ([(212, 184, 16, 13), (204, 142, 26, 12), (202, 96, 30, 0.8)], GLASS), ([(232, 176, 8, 13), (240, 140, 14, 11), (252, 104, 16, 0.8)], GOLD), ([(200, 206, -10, 13), (172, 172, -18, 12), (150, 134, -22, 0.8)], GOLD), ([(216, 184, -10, 13), (206, 138, -20, 12), (198, 92, -26, 0.8)], GLASS), ([(238, 176, -10, 13), (246, 138, -20, 11), (258, 104, -26, 0.8)], GOLD), ([(264, 178, -20, 13), (288, 170, -26, 11), (312, 158, -30, 0.8)], GOLD), ([(276, 196, -26, 11), (294, 196, -30, 8), (308, 191, -32, 0.8)], GOLD), ([(282, 212, -28, 10), (298, 210, -32, 7), (310, 206, -34, 0.8)], GOLD))):
        V.leaf(f"shard{i}", "head", L, c, 0.35, surface="shell")


def toxtricity(src, out):
    k = Kit(src, coat="skin"); b = lx.Beast(k); V = Easel(b, q, 270, 500); H = Head(V, V.at(230, 200, 22), 50, 0); add_body(b, V); add_head(b, V, H); tree = b.skin(0.0098, 3); add_marks(b, V, tree); add_spikes(b, V); b.build(voxel=0.0098, smooth=3, band=0.004, wband=0.03)
    O = unit(*(V.N + 0.17 * Z)); h = tree.ray_cast(Vector(V.at(226, 207, 90) + 0.2 * O), Vector(-O)); p = np.array(h[0]); n = unit(*(np.array(h[1]) + V.N * 0.5)); F = Flank(V, H); m = F.turn(p[None])[0]; nm = n - 2 * (n @ H.S) * H.S; c = tree.find_nearest(Vector(m)); m = np.array(c[0])
    hy.gaze(b, tree, [(p, n), (m, nm)], (12 * q, 12 * q), [(-1.0, -1.0), (-0.45, -0.1), (0.25, 0.7), (1.0, 1.15), (0.95, 0.2), (0.5, -0.5), (-0.2, -0.85)], [(None, WHITE, None), (so.oval(0.32, 0.36, (0.25, 0.12)), INK, None), (so.oval(0.12, 0.12, (0.16, 0.24)), "#FFFFFF", None)], INK, brow=(0.1, 0.8), rim=1.24, line=0.34, fine=0.012, base=0.003, shut="#D9C6EE")
    k.export(out)


if __name__ == "__main__":
    toxtricity(*args())
