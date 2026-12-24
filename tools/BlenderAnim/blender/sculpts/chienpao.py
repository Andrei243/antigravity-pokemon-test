# Chien-Pao sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/chienpao.py -- "<the export's Chien-Pao.glb>" <out.glb>
# From its 3D picture, laid out in its pixels, read in a mirror so that it faces as the others do, on the plane the game's front
# camera sees (skeledirge.py's Low): snow in the shape of a weasel as big as a leopard. A long low back on big soft paws, the
# neck going straight up like a post, the head turned back over the shoulder; a tail as thick as the body curled up behind.
# For tusks it has the two halves of a broken sword, old bronze with green figures, mended with ice. Ice breaks out all over it.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, srgb, smoothstep, unit, args, sibling

sk = sibling("skeledirge"); tk = sk.tk; Low = sk.Low; hy, lx, so, Z, line = tk.hy, tk.lx, tk.so, tk.Z, tk.line
sb = sibling("scorbunny"); sharp, eyes_at = sb.sharp, sb.eyes_at
hold = sibling("dragapult").hold
SNOW, SNOWDK, SNOWLT, ICE, ICEDK, ICELT, STEEL, BRONZE, TEAL, BLUE, INK = "#F1F4F6", "#B9C8D2", "#FFFFFF", "#8CC4E8", "#5F9CC6", "#C2E4F8", "#6C7092", "#15171C", "#4FB3A8", "#2F7BEA", "#0E1218"
q = 0.00186
ICES = (ICEDK, ICE, ICELT)


def add_body(b, V):
    V.flesh("neck", "body", [(404, 108, 0, 37), (408, 146, 0, 40), (409, 196, 0, 41), (403, 244, 0, 49), (390, 276, 0, 51)], SNOW, seg=28); V.flesh("trunk", "body", [(394, 276, 0, 51), (346, 266, 0, 48), (304, 246, 0, 40), (264, 239, 0, 36), (226, 251, 0, 38), (192, 280, 0, 43), (168, 306, 0, 40)], SNOW, seg=28)
    V.flesh("tail", "tail", [(184, 296, 0, 38), (140, 324, 0, 31), (102, 336, 0, 26), (66, 334, -2, 26), (36, 316, -4, 25), (22, 286, -6, 22), (28, 256, -8, 20), (50, 242, -10, 17.5), (74, 246, -12, 16), (88, 260, -12, 14), (86, 270, -12, 11)], SNOW, seg=24)
    V.flesh("hindR", "hindR", [(184, 292, 18, 37), (170, 326, 26, 30), (158, 358, 30, 22), (156, 390, 32, 22)], SNOW); V.lump("pawHR", "hindR", 162, 402, 42, (32, 21, 32), SNOW, 0, sub=4, fuse=True); V.flesh("hindL", "hindL", [(224, 288, -24, 33), (228, 326, -34, 26), (224, 360, -38, 18), (232, 392, -38, 17)], SNOW); V.lump("pawHL", "hindL", 250, 399, -34, (32, 18, 26), SNOW, 0, sub=3, fuse=True)
    V.flesh("legR", "legR", [(350, 296, 20, 42), (328, 334, 32, 28), (318, 372, 36, 23), (316, 404, 38, 23)], SNOW); V.lump("pawR", "legR", 338, 406, 50, (36, 22, 32), SNOW, 0, sub=4, fuse=True); V.flesh("legL", "legL", [(414, 294, -20, 32), (430, 332, -30, 23), (446, 366, -34, 20), (462, 390, -34, 19)], SNOW); V.lump("pawL", "legL", 482, 398, -30, (28, 18, 26), SNOW, 0, sub=3, fuse=True)
    D, Y = V.deep, lambda P: V.pic(P)[1]; X = lambda P: V.pic(P)[0]
    b.paint(lambda P: 0.75 * smoothstep(4, -34, D(P)), SNOWDK, on=["neck", "trunk", "tail", "leg", "hind", "paw"]); b.paint(lambda P: 0.6 * smoothstep(262, 312, Y(P)) * smoothstep(200, 240, X(P)) * (X(P) < 400), SNOWDK, on=["trunk"]); b.paint(lambda P: 0.55 * smoothstep(336, 366, Y(P)), SNOWDK, on=["tail"]); b.paint(lambda P: 0.45 * smoothstep(340, 384, Y(P)), SNOWDK, on=["hind", "leg"])


def add_ice(b, V, tree):
    M = lambda n, L, l, c, d=150, o=None, f=9: V.marks(n, "under", tree, [(sharp(p), c) for p in L], d=d, lift=l, fine=f, out=o)
    GEMS = [[(233, 227), (243, 215), (268, 219), (247, 230)], [(195, 258), (207, 243), (228, 243), (216, 259)], [(93, 338), (107, 324), (125, 321), (110, 339)], [(43, 326), (58, 321), (72, 326), (56, 333)], [(32, 290), (36, 288), (49, 306), (34, 303)], [(12, 326), (26, 334), (14, 312)], [(48, 249), (57, 243), (67, 252), (55, 254)], [(6, 276), (13, 260), (15, 272), (10, 286)]]
    M("gem", GEMS, 1.6, ICEDK); M("gemi", [[tuple(np.mean(g, 0) + (np.array(p) - np.mean(g, 0)) * 0.62 + (1.5, -1)) for p in g] for g in GEMS], 3.0, ICE, f=7)
    M("star", [[(274, 209), (304, 212), (318, 221), (322, 234), (352, 235), (326, 242), (312, 246), (299, 236), (302, 224)]], 1.8, ICE); M("bolt", [[(188, 279), (199, 281), (188, 303), (180, 300), (184, 291), (175, 292), (173, 304), (181, 308), (162, 334), (169, 313), (166, 306), (170, 290), (176, 281)]], 1.8, ICE)
    BACK = [[(190, 252), (206, 244), (224, 250), (208, 262)], [(240, 222), (256, 216), (270, 224), (254, 232)], [(300, 232), (318, 226), (332, 236), (314, 244)], [(400, 170), (410, 158), (420, 172), (410, 188)], [(396, 226), (408, 214), (418, 230), (406, 244)], [(80, 330), (94, 322), (108, 330), (94, 340)]]; M("back", BACK, 1.8, ICE, 0, -V.N)
    S = lambda n, bone, P: hold(b, n, [V.at(*p) for p in P], ICES, len(n), bone)
    for i, (bone, x, y, d, a, L, w) in enumerate((("body", 180, 238, 6, 28, 22, 10), ("body", 240, 205, 4, 12, 22, 9), ("tail", 42, 227, -8, 8, 24, 9), ("tail", 112, 306, 2, 18, 20, 8), ("tail", 50, 353, 6, -14, 18, 7), ("body", 452, 162, 4, 88, 20, 8), ("body", 447, 210, 4, 82, 17, 7), ("body", 367, 168, 14, -72, 16, 7), ("body", 367, 212, 10, 84, 18, 7), ("legR", 294, 318, 34, 70, 26, 9), ("legR", 291, 360, 38, 86, 22, 8))):          # the splinters that stand out along its edges
        r = math.radians(a); u, v = np.array((math.cos(r), -math.sin(r))), np.array((math.sin(r), math.cos(r))); c = np.array((x, y), float); g = lambda s, t, e: (*(c + u * s + v * t), d + e); S(f"splinter{i}", bone, [g(-L, 1, 0), g(L, 0, 0), g(-L * 0.2, -w, 0), g(L * 0.3, -w * 0.8, 3), g(0, 0, w), g(0, 0, -w), g(-L * 0.4, w * 0.7, 0), g(L * 0.3, w * 0.7, 0)])
    for n, bone, L in (("R", "legR", ([(327, 424), (331, 411), (335, 402), (338, 412), (337, 428)], [(348, 402), (358, 407), (364, 418), (361, 427), (354, 416)], [(357, 397), (366, 401), (371, 411), (367, 409)])), ("H", "hindR", ([(142, 412), (143, 398), (151, 386), (150, 400), (149, 418)], [(163, 416), (164, 398), (166, 385), (173, 394), (174, 414)], [(179, 384), (189, 393), (190, 405), (185, 409), (187, 396)])), ("L", "legL", ([(487, 411), (489, 398), (486, 392), (495, 397), (496, 410)], [(492, 384), (503, 391), (507, 400), (500, 392)])), ("K", "hindL", ([(258, 412), (260, 398), (257, 390), (268, 398), (268, 410)],))):
        M("toe" + n, L, 1.6, ICEDK, f=6)


def add_swords(b, V):
    """The tusks: bronze with green figures between steel edges, broken off and gone on with in ice."""
    S = lambda n, o, c, d, t, f=9: V.sail(n, "head", sharp(o), c, d, t, fine=f, surface="metal"); I = lambda n, P: hold(b, n, [V.at(*p) for p in P], ICES, 4, "head")
    D1 = 58; S("blade", [(376, 98), (397, 98), (399.5, 214), (394, 228), (393.5, 240), (397.5, 254), (394, 262), (374, 262), (370.5, 252), (375.5, 240), (375, 228), (370.5, 214), (371, 160)], STEEL, D1, 4.5); S("core", [(378.5, 98), (394.5, 98), (395.5, 212), (390, 228), (390, 240), (393.5, 252), (391, 261), (377.5, 261), (374.5, 252), (379, 240), (378.5, 228), (375, 213)], BRONZE, D1, 6.6)
    ZIG = [(line((382, 108), (391, 108), w=2.6), TEAL), (line((391, 108), (384, 118), w=2.4), TEAL), (line((383, 119), (392, 122), w=2.6), TEAL), (line((391, 124), (384, 136), (389, 146), w=2.6), TEAL), (line((389, 146), (381, 155), w=2.6), TEAL), (line((381, 155), (391, 167), w=2.8), TEAL), (line((390, 168), (380, 172), (381, 184), w=2.4), TEAL), (line((381, 186), (391, 192), w=2.6), TEAL), (line((391, 192), (384, 199), (391, 208), w=2.4), TEAL), ([(384, 233), (389, 246), (384, 259), (379.5, 246)], TEAL)]
    V.marks("zig", "head", V.tree("core"), ZIG, d=140, lift=1.4, fine=6); V.marks("zigb", "head", V.tree("core"), ZIG, d=0, lift=1.4, fine=6, out=-V.N); I("point", [(362, 264, D1), (374, 256, D1 + 4), (395, 256, D1 + 4), (399, 264, D1), (392, 306, D1), (378, 348, D1), (367, 306, D1), (384, 262, D1 + 13), (382, 304, D1 + 11), (384, 262, D1 - 13), (382, 304, D1 - 11)])
    D2 = 22; S("bladeb", [(330, 108), (343, 108), (342, 140), (337, 188), (327, 192), (330, 160)], STEEL, D2, 4); S("coreb", [(327, 108), (337, 108), (334, 150), (330, 188), (337, 183), (343, 186), (342, 193), (331, 203), (327, 218), (326, 246), (312, 246), (315, 220), (308, 216), (308, 208), (315, 206), (321, 192), (324, 150)], BRONZE, D2, 5.6); I("pointb", [(301, 246, D2), (314, 239, D2 + 4), (328, 242, D2), (325, 272, D2), (316, 304, D2), (303, 333, D2), (302, 284, D2), (314, 252, D2 + 12), (312, 294, D2 + 9), (314, 252, D2 - 12), (312, 294, D2 - 9)])


def add_head(b, V):
    V.lump("skull", "head", 404, 100, 6, (44, 35, 42), SNOW, -6, sub=4, fuse=True); V.lump("muzzle", "head", 366, 102, 26, (36, 22, 34), SNOW, -4, sub=4, fuse=True); V.lump("nose", "head", 345, 98, 32, (16, 14, 18), SNOW, 0, sub=3, fuse=True); V.flesh("earR", "head", [(432, 92, -2, 20), (454, 89, -8, 20), (468, 90, -10, 14)], SNOW); V.lump("earL", "head", 384, 76, -34, (20, 15, 14), SNOW, 0, sub=3, fuse=True)
    b.paint(lambda P: 0.6 * smoothstep(112, 134, V.pic(P)[1]), SNOWDK, on=["skull", "muzzle"]); b.paint(lambda P: 0.55 * np.exp(-(((np.stack(V.pic(P), 1) - (459, 97)) / (12, 7)) ** 2).sum(1)) * (V.deep(P) > -6), SNOWDK, on=["earR"])
    for i, (x, y, d, X, Y, w) in enumerate(((342, 108, 44, 341, 138, 9), (357, 110, 56, 358, 136, 10), (370, 112, 58, 368, 128, 8), (405, 116, 46, 404, 140, 9), (416, 114, 40, 411, 146, 8), (330, 104, 30, 331, 124, 7), (428, 116, 30, 432, 140, 9))):
        V.leaf(f"fringe{i}", "head", [(x, y - 6, d - 4, w), (x, y + 6, d, w * 0.8), (X, Y, d - 2, 0.8)], SNOWLT if i % 2 else SNOW, 0.6)
    S = lambda n, P: hold(b, n, [V.at(*p) for p in P], ICES, len(n), "head"); S("whiskR", [(424, 100, 22), (448, 100, 18), (462, 104, 12), (504, 121, -6), (450, 118, 12), (444, 110, 26), (440, 112, 4)]); S("whiskL", [(342, 116, 30), (322, 120, 26), (289, 139, 16), (320, 132, 26), (338, 126, 30), (326, 126, 36), (326, 126, 14)]); S("brow", [(338, 86, 44), (344, 74, 36), (355, 73, 34), (366, 80, 34), (350, 84, 46), (350, 82, 22)])


def chienpao(src, out):
    k = Kit(src, coat="fur"); b = lx.Beast(k); V = Low(b, q, 262, 416, flip=True, slope=0.66); add_head(b, V); face = b.skin(0.0084, 3); add_body(b, V); tree = b.skin(0.0100, 3); add_ice(b, V, tree); add_swords(b, V); V.marks("strap", "head", face, [(sharp([(372, 80), (380, 79), (400, 88), (396, 90), (374, 84)]), INK)], d=120, lift=1.4, fine=5); b.build(voxel=0.0100, smooth=4, band=0.005, wband=0.05)
    hy.gaze(b, face, eyes_at(V, face, ((358, 87, 0.55), (406, 84, -0.35))), (16 * q, 9.4 * q), [(-1.0, -0.2), (-0.3, 0.35), (0.4, 0.85), (0.9, 0.85), (1.0, 0.1), (0.8, -0.7), (0.1, -0.85), (-0.5, -0.6)], [(None, "#F4F8FF", None), (so.oval(0.56, 1.1, (0.42, 0.05)), BLUE, BLUE), (so.oval(0.12, 0.44, (0.1, 0.1)), "#FFFFFF", None)], INK, brow=(0.05, 0.6), rim=1.12, line=0.45, fine=0.0100, base=0.0034)
    k.export(out)


if __name__ == "__main__":
    chienpao(*args())
