# Skeledirge sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/skeledirge.py -- <the export's Skeledirge.glb> <out.glb>
# From its 3D picture, laid out in its pixels on the plane the game's front camera sees (tapukoko.py's Easel, sheared: Low): a long
# red crocodile come to sing at a funeral. It wears a white skull as long as its shoulders are from its hips, tiled in
# violet, red and orange, violet teeth between the jaws; behind it stand two banks of flame like a mane, and on the end of the
# nose sits the little bird of fire that sings with it. White belly plates, black at the flank, a tail curled up and white.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, srgb, smoothstep, unit, args, sibling

tk = sibling("tapukoko"); hy, lx, so, Z, flat, oval, line, Easel = tk.hy, tk.lx, tk.so, tk.Z, tk.flat, tk.oval, tk.line, tk.Easel
sb = sibling("scorbunny"); sharp, eyes_at = sb.sharp, sb.eyes_at
hold = sibling("dragapult").hold
RED, REDDK, REDLT, WHITE, SHADE, BLACK, COAL, VIOLET, VIOLETDK, ORANGE, ORANGELT, YELLOW, INK = "#DE4030", "#A82A1E", "#F0604C", "#F2F1F1", "#C2C2C6", "#2A2A2A", "#403E3E", "#9A2FD8", "#6A2098", "#FC8C14", "#FDA63A", "#FCEB14", "#120E0C"
q = 0.00186


class Low(Easel):
    """An Easel for a long body on the ground: it goes away from the viewer to the right, and the picture's ground stays level."""

    def at(V, X, Y, d=0.0):
        return V(X, Y + 0.17 * float(V.K(X)), (float(V.K(X)) + d) * V.q)

    def on(V, d=0.0):
        return lambda X, Y, l: flat(V, X, np.asarray(Y, float) + 0.17 * V.K(X), (V.K(X) + (d(np.asarray(X, float), np.asarray(Y, float)) if callable(d) else d)) * V.q + np.asarray(l))

    def pic(V, P):
        X, Y = hy.View.pic(V, P); return X, Y - 0.17 * V.K(X)

    def deep(V, P):
        """How far a place is before the body's own plane, in pixels."""
        return P @ V.N / V.q - V.K(hy.View.pic(V, P)[0])


def add_body(b, V):
    V.flesh("trunk", "body", [(196, 268, 0, 40), (232, 284, 0, 56), (280, 288, 0, 58), (330, 292, 0, 53), (384, 294, 0, 51), (432, 296, 0, 46)], RED, seg=30); V.flesh("tail", "tail", [(410, 292, 0, 46), (450, 296, 0, 42), (484, 292, -4, 34), (498, 268, -10, 26), (484, 246, -14, 18), (462, 233, -16, 13), (446, 219, -16, 11.5), (441, 205, -16, 10), (449, 196, -16, 8), (461, 193, -16, 4)], RED, seg=22)
    X = lambda P: V.pic(P)[0]; Y = lambda P: V.pic(P)[1]; D = V.deep; fall = lambda L, e=1.6: (lambda P: smoothstep(-e, e, Y(P) - np.interp(X(P), [p[0] for p in L], [p[1] for p in L])))
    b.paint(fall([(180, 230), (270, 262), (284, 288), (330, 318), (384, 330), (440, 344)]), WHITE, on=["trunk"]); b.paint(lambda P: 0.7 * fall([(180, 300), (240, 312), (320, 330), (440, 346)], 9)(P) * smoothstep(420, 380, X(P)), SHADE, on=["trunk"]); b.paint(lambda P: lx.poly_mask(X(P), Y(P), [(420, 150), (495, 150), (480, 228), (456, 246), (420, 242)], edge=1.6), WHITE, on=["tail"])
    # down the spine a white strip
    b.paint(lambda P: smoothstep(1.4, -1.4, np.abs(D(P)) - np.interp(X(P), [290, 330, 400, 424], [20, 17, 11, 0])) * (Y(P) < 285) * (X(P) > 280) * (X(P) < 424), WHITE, on=["trunk", "tail"]); b.paint(lambda P: 0.6 * smoothstep(300, 345, Y(P)) * (X(P) > 380), REDDK, on=["trunk", "tail"]); b.paint(lambda P: 0.45 * smoothstep(-10, -50, D(P)), REDDK, on=["tail"])
    # the legs
    V.flesh("legR", "legR", [(326, 276, 34, 30), (346, 296, 54, 25), (344, 318, 62, 20), (332, 338, 64, 18), (326, 352, 66, 18)], RED, seg=20); V.flesh("legL", "legL", [(182, 296, -14, 24), (160, 316, -22, 20), (146, 336, -24, 17), (138, 354, -20, 17)], WHITE, seg=20); V.flesh("hindR", "hindR", [(402, 294, 28, 38), (424, 314, 46, 34), (442, 336, 52, 22), (436, 352, 56, 18)], RED, seg=22); V.flesh("hindL", "hindL", [(372, 312, -36, 30), (352, 334, -56, 21), (342, 352, -60, 17)], RED, seg=18)
    b.paint(fall([(120, 344), (140, 347), (160, 352)]), RED, on=["legL"]); b.paint(lambda P: lx.poly_mask(X(P), Y(P), [(126, 340), (156, 300), (172, 298), (146, 340)], edge=1.5), RED, on=["legL"])
    for t, X0, Y0, d, S in (("legR", 326, 356, 76, ((-18, 22), (-3, 26), (18, 20))), ("legL", 138, 358, -12, ((-34, 14), (-16, 20), (8, 22))), ("hindR", 434, 356, 66, ((-30, 13), (-16, 17), (4, 18))), ("hindL", 340, 356, -52, ((-28, 13), (-12, 15), (4, 16)))):
        for i, (x, y) in enumerate(S):
            V.leaf(f"claw{t}{i}", t, [(X0 + x * 0.3, Y0 - 3, d, 8), (X0 + x * 0.75, Y0 + y * 0.3, d + 8, 8), (X0 + x * 1.25, Y0 + y * 0.85, d + 12, 0.9)], BLACK, 0.85, seg=12)


def add_marks(b, V, tree):
    M = lambda n, L, l=1.4, f=7.0: V.marks(n, "under", tree, L, d=150, lift=l, fine=f)
    M("flank", [(sharp([(267, 291), (281, 275), (308, 294), (316, 300), (330, 318), (316, 322), (300, 320)]), BLACK)], 2.0, 9)
    M("band", [(sharp(BANDS), WHITE), (sharp([(322, 330), (331, 318), (346, 323), (359, 331), (351, 344), (337, 334)]), WHITE), (sharp([(374, 302), (381, 279), (402, 266), (424, 278), (401, 281), (386, 299)]), WHITE)], 2.4, 8)
    for i, L in enumerate(([(204, 316), (209, 334), (214, 344)], [(224, 314), (234, 332), (244, 343)], [(246, 308), (260, 326), (276, 340)])):
        M(f"rib{i}", [(line(*L, w=1.8), "#8E8E92")], 1.4, 5)


BANDS = [(306, 286), (311, 262), (330, 249), (344, 254), (352, 269), (336, 268), (325, 278), (337, 290), (354, 304), (341, 320), (318, 300)]          # on the near shoulder
UPPER = [(20, 330), (40, 327), (58, 320), (72, 325), (83, 330), (87, 315), (90, 304), (102, 307), (114, 310), (116, 296), (118, 284), (132, 288), (145, 292), (147, 278), (148, 265), (162, 269), (175, 272), (178, 258), (180, 246), (200, 243)]
LOWER = [(56, 328), (63, 338), (70, 347), (75, 338), (81, 347), (87, 355), (90, 344), (92, 335), (104, 345), (106, 333), (108, 322), (124, 327), (125, 313), (126, 300), (146, 308), (147, 295), (148, 282), (170, 286), (171, 275), (172, 265), (198, 267)]


def add_head(b, V):
    V.flesh("skull", "head", [(178, 196, 0, 41), (150, 208, 0, 44), (120, 236, 0, 39), (88, 264, 0, 32), (56, 288, 0, 25), (30, 306, 0, 19), (16, 306, 0, 10)], RED, seg=30, per=8); V.lump("crown", "head", 172, 192, 2, (46, 36, 46), WHITE, 6, sub=4, fuse=True); V.lump("browR", "head", 184, 192, 28, (26, 14, 16), WHITE, -10, sub=3, fuse=True); V.lump("browL", "head", 130, 190, -28, (18, 14, 16), WHITE, 0, sub=3, fuse=True)
    V.flesh("jaw", "head", [(204, 272, 0, 42), (168, 292, 0, 36), (132, 314, 0, 31), (104, 332, 0, 27), (82, 341, 0, 22), (70, 340, 0, 14)], WHITE, seg=26, per=8)
    TOP = [(0, 298), (25, 285), (40, 262), (60, 240), (85, 220), (110, 200), (118, 170), (150, 140), (240, 140), (240, 200), (210, 212), (192, 223), (160, 226), (140, 236), (110, 260), (78, 287), (46, 314), (25, 337), (8, 330)]
    X = lambda P: V.pic(P)[0]; Y = lambda P: V.pic(P)[1]; D = V.deep; T = lambda P: lx.poly_mask(X(P), Y(P), TOP, edge=1.6); b.paint(lambda P: np.maximum(T(P) * (D(P) > -4), smoothstep(-8, -2, 0 * X(P) + np.interp(X(P), [0, 60, 120, 200], [298, 262, 214, 200]) - Y(P)) * (D(P) <= -4)), WHITE, on=["skull"]); b.paint(lambda P: (1 - T(P)) * (Y(P) > 206) * (D(P) > -4), RED, on=["crown"]); b.paint(lambda P: 0.6 * smoothstep(330, 368, Y(P)), SHADE, on=["jaw"])
    # what is between the jaws
    for s, d in (("R", 1), ("L", -1)):
        g = lambda k: (lambda X, Y: d * (np.interp(X, [16, 40, 80, 120, 160, 204], [6, 15, 22, 28, 32, 36]) + k)); V.sail("teeth" + s, "head", sharp(UPPER + [(p[0], p[1]) for p in LOWER[::-1]]), lambda X, Y: srgb(VIOLET) + (srgb(VIOLETDK) - srgb(VIOLET)) * smoothstep(90, 180, X)[:, None], g(0.0), 3.0, fine=13)
        V.sail("lip" + s, "head", sharp(UPPER + [(200, 226), (160, 232), (118, 262), (80, 292), (46, 316)]), RED, g(3.0), 3.0, fine=15); V.sail("gum" + s, "head", sharp(LOWER + [(200, 296), (160, 318), (130, 334), (104, 350), (84, 360), (66, 352)]), WHITE, g(1.5), 3.0, fine=15)


def add_tiles(b, V, tree):
    M = lambda n, L, l=1.6, f=6.0: V.marks(n, "head", tree, [(sharp(o), c) for o, c in L], d=150, lift=l, fine=f)
    M("tile", [([(83, 236), (95, 223), (110, 221), (99, 236)], VIOLET), ([(106, 239), (121, 224), (141, 227), (125, 245)], VIOLET), ([(57, 258), (72, 243), (86, 242), (72, 257)], RED), ([(80, 256), (95, 245), (113, 249), (95, 266)], RED), ([(52, 283), (68, 268), (86, 270), (72, 279)], ORANGE), ([(28, 328), (28, 304), (46, 304), (33, 322)], YELLOW), ([(9, 302), (16, 303), (16, 320)], YELLOW), ([(38, 278), (52, 264), (57, 266), (46, 275)], ORANGE)])
    M("tilet", [([(145, 169), (156, 159), (187, 162), (173, 170)], VIOLET), ([(184, 175), (200, 165), (203, 181), (194, 181)], RED), ([(208, 186), (218, 188), (210, 203)], RED), ([(110, 190), (122, 176), (126, 178), (124, 202), (117, 192)], RED)]); M("lid", [([(156, 206), (168, 193), (182, 184), (206, 192), (196, 200), (180, 202)], RED)], 3.0)
    for i, L in enumerate(([(134, 180), (131, 190), (130, 200)], [(158, 184), (153, 194), (152, 206)])):
        V.marks(f"fold{i}", "head", tree, [(line(*L, w=1.3), "#A8A8AC")], d=150, lift=1.4, fine=4)
    hold(b, "cheekR", [V.at(*p) for p in ((166, 227, 36), (206, 214, 42), (234, 214, 34), (236, 196, 30), (248, 188, 26), (234, 178, 24), (206, 166, 20), (214, 192, 46), (200, 210, 46), (212, 190, 4), (200, 222, 8))], (INK, BLACK, COAL), 3); hold(b, "cheekL", [V.at(*p) for p in ((110, 212, -34), (96, 208, -44), (92, 196, -46), (106, 184, -40), (128, 178, -32), (190, 180, -44), (196, 210, -44), (150, 214, -30))], (INK, BLACK, COAL), 4)


def add_fire(b, V):
    S = lambda n, L, c, d, th, f=17, bone="head": V.sail(n, bone, L, c, d, th, fine=f, smooth=2, glow=ORANGE if callable(c) else c)
    NEAR = [(204, 186), (212, 166), (222, 151), (238, 152), (252, 158), (274, 138), (292, 144), (303, 136), (313, 145), (304, 152), (288, 157), (304, 171), (318, 166), (330, 152), (350, 152), (350, 167), (333, 168), (326, 180), (311, 186), (310, 202), (328, 190), (346, 198), (343, 212), (327, 212), (312, 222), (303, 235), (301, 250), (284, 255), (262, 268), (232, 268), (206, 258), (204, 232), (208, 206)]
    d = lambda X, Y: 34 + 12 * smoothstep(200, 260, X); hot = lambda X, Y: (lambda t: srgb("#F0700E") * (1 - t) + srgb(ORANGELT) * t)(np.clip((205 - Y) / 50, 0, 1)[:, None]); S("mane", NEAR, hot, d, 13); S("mane1", [(188, 256), (206, 246), (208, 230), (224, 223), (240, 226), (247, 210), (264, 211), (268, 228), (258, 240), (270, 242), (272, 258), (256, 267), (240, 276), (226, 264), (212, 266)], YELLOW, lambda X, Y: d(X, Y) + 13, 6)
    FAR = [(94, 238), (72, 230), (66, 212), (50, 202), (50, 184), (58, 184), (67, 200), (68, 166), (78, 158), (95, 163), (97, 140), (112, 128), (125, 134), (108, 146), (110, 153), (128, 145), (152, 148), (158, 133), (170, 137), (160, 154), (180, 166), (200, 180), (190, 214), (140, 226)]; S("maneb", FAR, hot, -44, 11); S("maneb1", [(80, 232), (72, 226), (78, 212), (77, 196), (82, 186), (94, 188), (96, 200), (90, 214), (94, 230)], YELLOW, -36, 7)
    for i, (x, y, w, a, dd) in enumerate(((282, 181, 11, 20, 47), (286, 230, 11, -30, 47), (302, 144, 8, 10, 47), (340, 160, 9, 0, 47), (120, 158, 10, -16, -32), (163, 142, 8, 30, -32), (78, 180, 6, -40, -32))):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); S(f"ember{i}", [(x + u * w * c - v * w * s, y + u * w * s + v * w * c) for u, v in ((-1, -0.7), (1, -0.6), (0.9, 0.7), (-0.8, 0.6))], YELLOW, dd, 7, 9)
    # the bird on its nose
    V.lump("bird", "head", 26, 262, 0, (18, 20, 18), YELLOW, 0, sub=3, glow=YELLOW); V.lump("birdb", "head", 34, 262, -6, (17, 21, 18), ORANGE, 0, sub=3, glow=ORANGE); V.leaf("birdc", "head", [(29, 248, -2, 9), (25, 232, -2, 8), (30, 215, -2, 0.8)], ORANGE, 0.7, glow=ORANGE); V.leaf("birdt", "head", [(40, 270, -8, 7), (50, 268, -10, 6), (60, 262, -12, 0.8)], ORANGE, 0.5, glow=ORANGE); V.leaf("beak", "head", [(24, 276, 12, 5), (25, 284, 14, 3), (25, 290, 14, 0.7)], ORANGE, 0.8); V.lump("eyeb", "head", 28, 262, 16.5, (4.0, 5.6, 2.4), "#FFFFFF", 0, sub=2)


def skeledirge(src, out):
    k = Kit(src, coat="scales"); b = lx.Beast(k); V = Low(b, q, 250, 378, slope=-0.68); add_head(b, V); face = b.skin(0.0090, 3); add_body(b, V); tree = b.skin(0.0104, 3); add_marks(b, V, tree); add_tiles(b, V, face); add_fire(b, V); b.build(voxel=0.0104, smooth=3, band=0.004, wband=0.05)
    p = eyes_at(V, face, ((181, 207, 0.55),))[0]; o = V.at(118, 200, 0); w = -V.N; h = face.ray_cast(tuple(o + w * 0.3), tuple(-w)); m = (np.array(h[0]), unit(*(-V.N * 0.55 - V.E * 0.8)))
    hy.gaze(b, face, [p, m], (20 * q, 11.5 * q), [(-1.0, -0.1), (-0.4, 0.45), (0.4, 0.75), (1.0, 0.7), (0.9, -0.2), (0.4, -0.85), (-0.3, -0.95), (-0.8, -0.6)], [(None, BLACK, None), (so.oval(0.46, 0.92, (0.05, -0.05)), YELLOW, None), (so.oval(0.10, 0.6, (0.02, 0.0)), INK, None), (so.oval(0.1, 0.16, (-0.2, 0.36)), "#FFFFFF", None)], INK, brow=(0.1, 0.7), rim=1.1, line=0.35, fine=0.0125, base=0.0042)
    k.export(out)


if __name__ == "__main__":
    skeledirge(*args())
