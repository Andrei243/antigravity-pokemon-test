# Raboot sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/raboot.py -- <the export's Raboot.glb> <out.glb>
# From its 3D picture, laid out in its pixels, read in a mirror so that it faces as the others do, on the plane the game's front
# camera sees (tapukoko.py's Easel): a rabbit grown sulky and fast, at a dead run. A heavy round head with a yellow band
# round the brow over red eyes with flat lids, the mouth sunk in a red collar turned up to the cheeks; a shock of hair
# blown back, long ears streaming; red sleeves, grey trousers, and a great red shoe thrown out in front.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, unit, spline, loop, outward, args, sibling

sb = sibling("scorbunny"); tk = sb.tk; hy, lx, lock, so, ball, Z, Head, laid, line, oval, Easel, sharp = tk.hy, tk.lx, tk.lock, tk.so, tk.ball, tk.Z, tk.Head, tk.laid, tk.line, tk.oval, tk.Easel, sb.sharp
WHITE, SHADE, RED, REDDK, GREY, GREYDK, YELLOW, GOLD, INK = "#F1F0F1", "#C6C4CC", "#EE4A12", "#BC3208", "#565B61", "#3C4046", "#FBDC50", "#F4C24A", "#1E1A1C"
q = 0.00134


def add_head(b, V, H):
    r = lambda *p: np.array(p) * q; b.add("skull", H.ball(0, 0, 4 * q, r(79, 74, 63)), WHITE, "head"); b.add("jowl", H.ball(0, 8 * q, -14 * q, r(77, 72, 49)), WHITE, "head"); b.add("collar", H.ball(0, 0, -50 * q, r(68, 63, 36)), RED, "body"); b.paint(lambda P: 0.45 * smoothstep(-30 * q, -62 * q, H.back(P)[2]), REDDK, on=["collar"])
    b.paint(lambda P: smoothstep(0, -4 * q, H.back(P)[2] + (37 - 14 * smoothstep(0, -30 * q, H.back(P)[1])) * q), RED, on=["skull", "jowl"])
    top = lambda t: -34 + 9 * math.sin(t) ** 2 * (1 if math.cos(t) < 2 else 0) + (14 if math.cos(t) < -0.2 else 0) * -math.cos(t)          # how high the collar stands round the head
    def rim(t, g, dz):
        z = top(t) + dz; k = math.sqrt(max(0.05, 1 - ((z + 14) / 49) ** 2)); return H(math.sin(t) * 77 * k * g * q, (8 + math.cos(t) * 72 * k * g) * q, z * q)
    T = np.linspace(0, 2 * math.pi, 40, endpoint=False); b.add("hem", outward(loop([rim(t, 1.02, 0) for t in T], 6.5 * q, seg=12, per=2)), RED, "body", fuse=False, surface="fur")
    W, F = [], []; n = len(T); rows = [(1.1, 3), (1.09, -8), (1.07, -17), (1.03, -26), (0.96, -35)]                              # the cloth of it, down to the breast
    for g, dz in rows:
        W += [rim(t, g, dz) for t in T]
    for g, dz in rows[::-1]:
        W += [rim(t, g * 0.9, dz) for t in T]
    m = 2 * len(rows)
    F = [[i * n + j, i * n + (j + 1) % n, ((i + 1) % m) * n + (j + 1) % n, ((i + 1) % m) * n + j] for i in range(m) for j in range(n)]; b.add("cowl", outward((np.array(W), F)), RED, "body", fuse=False, surface="fur")
    for i, L in enumerate(([(276, 252, 36, 11), (256, 254, 34, 8), (235, 248, 28, 0.8)], [(270, 244, 34, 9), (256, 244, 32, 6), (246, 236, 28, 0.8)], [(306, 292, 46, 15), (276, 286, 44, 12), (248, 268, 36, 0.8)], [(326, 292, 46, 24), (320, 312, 44, 17), (314, 332, 38, 0.8)], [(350, 292, 40, 14), (366, 300, 38, 9), (368, 292, 36, 0.8)], [(300, 292, 40, 20), (290, 304, 36, 12), (282, 312, 32, 0.8)])):
        V.leaf(f"point{i}", "body", L, RED, 0.5)
    for i, (L, c) in enumerate((([(338, 156, 8, 18), (306, 128, 18, 30), (262, 124, 20, 24), (232, 129, 18, 13), (212, 131, 16, 0.8)], WHITE), ([(356, 152, -2, 18), (346, 114, -2, 29), (306, 94, -2, 22), (272, 88, -2, 13), (242, 79, -2, 0.8)], "#E9E8EA"), ([(372, 154, -18, 18), (380, 118, -20, 27), (366, 90, -20, 21), (344, 76, -20, 13), (317, 63, -20, 0.8)], "#E1E0E4"), ([(340, 154, -30, 16), (306, 132, -40, 22), (268, 134, -44, 15), (234, 146, -46, 0.8)], "#E1E0E4"))):
        V.leaf(f"hair{i}", "head", L, c, 0.8, seg=16)
    V.leaf("earR", "head", [(298, 162, 30, 9), (268, 178, 36, 19), (212, 206, 40, 27), (150, 240, 40, 29), (98, 264, 38, 21), (66, 274, 36, 7)], WHITE, 0.6, seg=18); V.leaf("earL", "head", [(388, 164, -34, 9), (410, 190, -40, 17), (420, 236, -44, 22), (406, 286, -46, 24), (376, 338, -46, 22), (350, 370, -44, 7)], "#DDDCE1", 0.55, seg=18)


def add_body(b, V):
    V.flesh("trunk", "body", [(312, 292, 0, 26), (302, 316, 0, 34), (290, 340, 0, 39), (272, 362, 0, 36)], GREY, seg=26); V.lump("fluff0", "body", 302, 346, 20, (21, 19, 17), GREY, fuse=True); V.lump("fluff1", "body", 318, 330, 14, (16, 14, 16), GREY, fuse=True); V.lump("fluff2", "body", 316, 356, 12, (15, 13, 16), GREY, fuse=True); V.lump("tail", "body", 236, 326, -10, (17, 16, 16), WHITE)
    V.flesh("legL", "legL", [(276, 362, 8, 27), (308, 386, 16, 24), (330, 418, 24, 24), (344, 454, 32, 27), (354, 478, 38, 26)], GREY); V.flesh("shoeL", "legL", [(354, 474, 40, 27), (366, 446, 48, 32), (380, 416, 54, 35), (391, 392, 56, 32), (396, 380, 55, 26)], GREY, seg=24)
    V.flesh("legR", "legR", [(262, 366, -8, 25), (242, 380, -14, 20), (226, 362, -18, 18), (212, 340, -22, 18.5), (200, 340, -24, 18)], GREY); V.flesh("shoeR", "legR", [(206, 342, -24, 19), (192, 358, -26, 21), (180, 374, -28, 18)], RED)
    b.paint(lambda P: smoothstep(1.6, -1.6, V.pic(P)[1] - np.interp(V.pic(P)[0], [336, 402], [447, 462])), RED, on=["shoeL"]); b.paint(lambda P: smoothstep(-1.6, 1.6, (lambda p: (p[1] - 336) - 0.95 * (p[0] - 197))(V.pic(P))) * (V.pic(P)[0] < 216), RED, on=["legR", "shoeR"])
    b.paint(lambda P: 0.5 * smoothstep(-4 * q, -30 * q, P @ V.N), GREYDK, on=["trunk", "leg"]); b.paint(lambda P: 0.4 * smoothstep(372, 392, V.pic(P)[1]) * (V.pic(P)[0] < 280), GREYDK, on=["trunk", "leg"])
    V.flesh("armR", "armR", [(290, 292, 20, 14), (258, 278, 28, 14.5), (226, 274, 34, 17.5), (196, 292, 38, 20), (172, 310, 40, 20)], RED); V.flesh("handR", "armR", [(172, 310, 40, 19.5), (162, 318, 42, 16.5), (157, 322, 42, 11)], WHITE)
    b.paint(lambda P: (lambda p: smoothstep(-1.5, 1.5, 0.77 * (p[1] - 297) - 0.63 * (p[0] - 155)))(V.pic(P)) * (V.pic(P)[0] < 190), WHITE, on=["armR", "handR"]); b.paint(lambda P: (lambda p: smoothstep(1.5, -1.5, 0.77 * (p[1] - 297) - 0.63 * (p[0] - 155)))(V.pic(P)), RED, on=["handR"])
    V.flesh("armL", "armL", [(330, 306, 6, 12), (354, 322, 2, 13), (380, 336, 2, 17), (398, 326, 8, 20), (412, 302, 16, 22), (420, 288, 20, 22.5)], RED); V.flesh("handL", "armL", [(420, 290, 20, 22), (428, 275, 22, 22.5), (430, 268, 22, 18)], WHITE)
    up = lambda P: (lambda p: 0.857 * (p[1] - 276) - 0.514 * (p[0] - 404))(V.pic(P)); b.paint(lambda P: smoothstep(1.5, -1.5, up(P)) * (V.pic(P)[0] > 398), WHITE, on=["armL"]); b.paint(lambda P: smoothstep(-1.5, 1.5, up(P)), RED, on=["handL"])


def add_marks(b, V, tree):
    M = lambda n, L, l=1.0, f=6.0, bone="head", **kw: V.marks(n, bone, tree, L, d=100, lift=l, fine=f, **kw)
    BAND = [(260, 207), (268, 193), (284, 177), (308, 164), (346, 157), (378, 161), (396, 173), (406, 199), (390, 192), (350, 189), (306, 194)]; M("band", [(BAND, YELLOW)], 2.0, 6)
    M("nose", [([(360, 233), (369, 232), (378, 234), (373, 239), (368, 242), (364, 239)], GOLD), (line((368, 242), (366, 250), (363, 262), w=1.5), "#5A5458")], 1.0, 5)
    M("pad", [([(360, 453), (363, 440), (372, 430), (385, 426), (397, 432), (399, 446), (392, 459), (376, 457)], GOLD)], 1.0, 6, "legL"); M("toe", [(line((386, 366), (393, 376), (389, 392), w=1.9), REDDK), (line((416, 375), (417, 386), (414, 395), w=1.9), REDDK)], 1.0, 5, "legL")
    M("finger", [(line((421, 269), (427, 262), (433, 257), w=1.7), "#77727C"), (line((433, 279), (440, 271), (446, 265), w=1.7), "#77727C")], 1.0, 5, "armL"); M("fingerb", [(line((153, 320), (152, 325), (152, 330), w=1.5), "#77727C")], 1.0, 5, "armR")


def raboot(src, out):
    k = Kit(src, coat="fur"); b = lx.Beast(k); V = Easel(b, q, 292, 506, flip=True); H = Head(V, V.at(328, 206, 14), 32, 3); add_head(b, V, H); add_body(b, V); tree = b.skin(0.0058); add_marks(b, V, tree); b.build(voxel=0.0058, smooth=4, band=0.003, wband=0.03)
    E = sb.eyes_at(V, tree, ((316, 228, 0.1), (388, 229, -0.72)))          # its own left eye comes first: the picture is read in a mirror
    O = [(-1.0, 1.0), (-0.98, 0.2), (-0.8, -0.5), (-0.4, -0.95), (0.1, -1.0), (0.6, -0.8), (0.95, -0.2), (1.0, 0.5), (0.95, 0.82), (0.0, 0.94)]; O = [(-u, v) for u, v in O]
    hy.gaze(b, tree, E, (22.5 * q, 24 * q), O, [(None, WHITE, None), ([(u * 0.6, v * 0.8 + 0.12) for u, v in O], REDDK, None), ([(u * 0.52, v * 0.72 + 0.14) for u, v in O], RED, None), (so.oval(0.24, 0.3, (0.0, 0.62)), "#FFFFFF", None)], INK, brow=(0.42, 0.28), rim=1.06, line=0.2, fine=0.011, base=0.0014)
    k.export(out)


if __name__ == "__main__":
    raboot(*args())
