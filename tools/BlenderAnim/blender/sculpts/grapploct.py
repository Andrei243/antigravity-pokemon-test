# Grapploct sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/grapploct.py -- <the export's Grapploct.glb> <out.glb>
# From its 3D picture, laid out in its pixels on the plane the game's front camera sees (tapukoko.py's Easel): an octopus that
# wrestles. The blue head swells up and back like a hood over a dark breast as broad as itself; a yellow star of a mask is
# drawn across the glare. Two great arms, each a pair of tentacles that close like finger and thumb: one held out low to take
# hold, the other curled up ready beside the head. A belt of a ring with two suckers on it, and four tentacles to stand on, blue
# along their backs and dark beneath.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, srgb, smoothstep, unit, spline, args, sibling

tk = sibling("tapukoko"); hy, lx, so, Z, line, oval, Easel = tk.hy, tk.lx, tk.so, tk.Z, tk.line, tk.oval, tk.Easel
sb = sibling("scorbunny"); sharp, eyes_at = sb.sharp, sb.eyes_at
BLUE, BLUEDK, BLUELT, DARK, DARKDK, DARKLT, YELLOW, YELLOWDK, LIME, SKY, NAVY, INK = "#0B55D0", "#06388F", "#1F74F2", "#453E63", "#2F2A47", "#5B5380", "#F8E71C", "#C9B70F", "#A6D800", "#7CC6E0", "#0B1B45", "#0C1020"
q = 0.00152


def add_body(b, V):
    V.lump("head", "body", 249, 166, 0, (92, 108, 86), BLUE, 24, sub=5, fuse=True); V.flesh("headb", "body", [(214, 244, 26, 49), (214, 218, 22, 62), (224, 190, 14, 70)], BLUE, seg=30)
    V.flesh("neck", "body", [(230, 262, 14, 44), (262, 270, 2, 56), (300, 262, -8, 58)], BLUE, seg=26)
    V.flesh("chest", "body", [(236, 296, 18, 44), (276, 300, 12, 64), (322, 296, 4, 66), (350, 304, 0, 52)], DARK, seg=28); V.flesh("waist", "body", [(306, 330, 6, 62), (312, 362, 4, 60), (314, 392, 0, 54), (314, 416, 0, 46)], DARK, seg=26)
    V.flesh("ring", "body", [(254, 366, 28, 19), (280, 389, 54, 22), (316, 397, 65, 22), (351, 387, 56, 22), (376, 360, 30, 20), (382, 340, 4, 16)], DARK)
    V.flesh("armL", "armL", [(246, 322, 24, 44), (206, 334, 36, 39), (164, 332, 46, 33.5), (122, 325, 52, 29), (90, 326, 54, 24), (68, 336, 54, 19.5), (62, 346, 54, 14)], DARK, seg=24); V.flesh("armLb", "armL", [(234, 346, 22, 40), (196, 368, 34, 30), (158, 373, 44, 24), (126, 371, 50, 20.5), (102, 376, 52, 17.5), (92, 384, 52, 13)], DARK, seg=22)
    V.flesh("armR", "armR", [(334, 300, 0, 48), (376, 318, 4, 46), (406, 296, 10, 44), (412, 262, 18, 41), (398, 232, 28, 36)], DARK, seg=24); V.flesh("armRa", "armR", [(404, 236, 12, 33), (374, 214, 26, 27), (342, 212, 40, 23.5), (326, 219, 46, 18), (320, 223, 46, 13)], DARK); V.flesh("armRb", "armR", [(404, 262, 28, 34), (378, 246, 58, 30), (350, 249, 74, 23), (340, 254, 78, 16)], DARK); V.flesh("armRc", "armR", [(396, 326, 24, 31), (370, 318, 56, 28), (348, 316, 70, 22), (338, 317, 74, 15)], DARK)
    V.flesh("legL", "legL", [(286, 398, 10, 34), (268, 424, 18, 31), (238, 452, 24, 27), (204, 470, 26, 23.5), (176, 482, 26, 18.5), (160, 495, 24, 9), (156, 501, 23, 4)], DARK, seg=22); V.flesh("legM", "legR", [(312, 402, 26, 34), (311, 440, 46, 31), (306, 470, 62, 28), (303, 488, 70, 18)], DARK, seg=22)
    V.flesh("legR", "hindR", [(344, 398, 0, 34), (362, 426, 2, 31), (388, 458, 4, 28), (424, 476, 4, 23.5), (448, 490, 2, 13), (456, 500, 0, 5)], DARK, seg=22); V.flesh("legB", "hindL", [(306, 398, -30, 34), (296, 432, -62, 30), (272, 462, -92, 25), (246, 476, -112, 19), (228, 482, -124, 7)], DARK, seg=22)


def add_paint(b, V):
    X = lambda P: V.pic(P)[0]; Y = lambda P: V.pic(P)[1]; n = lambda P: P @ V.N / q
    over = lambda L, e=1.6: (lambda P: smoothstep(e, -e, Y(P) - np.interp(X(P), [p[0] for p in L], [p[1] for p in L]))); right = lambda L, e=1.6: (lambda P: smoothstep(-e, e, X(P) - np.interp(Y(P), [p[1] for p in L], [p[0] for p in L]))); back = lambda d, e=2.5: (lambda P: smoothstep(d + e, d - e, n(P)))
    BREAST = lambda P: Y(P) - np.interp(X(P), [170, 188, 236, 270, 325, 420], [282, 292, 301, 251, 262, 270]); b.paint(lambda P: smoothstep(-1.4, 1.4, BREAST(P)) * (n(P) > -14), DARK, on=["neck", "head"]); b.paint(lambda P: smoothstep(1.4, -1.4, BREAST(P)) * (X(P) < 330) * (n(P) > -14), BLUE, on=["chest", "armL"])
    b.paint(back(-12), BLUE, on=["chest", "waist", "ring"]); b.paint(over([(112, 296), (125, 302), (150, 313), (166, 316), (184, 306), (196, 292), (250, 300)]), BLUE, on=["armL"]); b.paint(back(14), BLUE, on=["armL"]); b.paint(back(24), BLUE, on=["armLb"])
    b.paint(right([(396, 196), (400, 206), (416, 224), (424, 250), (434, 275), (435, 300), (428, 330), (418, 356)]), BLUE, on=["armR"]); b.paint(back(-6), BLUE, on=["armR", "armRa", "armRb", "armRc"])
    b.paint(over([(150, 480), (162, 478), (176, 464), (200, 455), (232, 446), (250, 424), (257, 402), (262, 380)]), BLUE, on=["legL"]); b.paint(back(10), BLUE, on=["legL"]); b.paint(right([(356, 385), (364, 430), (376, 456), (392, 472), (440, 477), (452, 492), (454, 503)]), BLUE, on=["legR"]); b.paint(lambda P: smoothstep(1.6, -1.6, Y(P) - np.interp(X(P), [380, 396, 430, 446, 460], [462, 474, 474, 480, 503])) * (X(P) > 384), BLUE, on=["legR"]); b.paint(back(-8), BLUE, on=["legR"]); b.paint(back(14), BLUE, on=["legM"]); b.paint(lambda P: smoothstep(-4, 4, (P[:, 2] / q - np.interp(n(P), [-140, -110, -70, -30], [6, 22, 48, 100]))), BLUE, on=["legB"])
    sun = lambda c, r, k=0.6: (lambda P: k * np.exp(-(((np.stack(V.pic(P), 1) - c) / r) ** 2).sum(1)) * (n(P) > 0))
    b.paint(sun((222, 140), (52, 48), 0.75), BLUELT, on=["head", "headb"]); b.paint(lambda P: 0.7 * smoothstep(290, 352, X(P)) * smoothstep(265, 200, Y(P)) + 0.6 * back(-10, 30)(P) * smoothstep(290, 180, Y(P)), BLUEDK, on=["head", "neck"])
    b.paint(sun((64, 326), (26, 26)), DARKLT, on=["armL"]); b.paint(sun((338, 200), (34, 14)), DARKLT, on=["armRa"]); b.paint(sun((360, 230), (30, 14)), DARKLT, on=["armRb"]); b.paint(lambda P: 0.6 * smoothstep(312, 352, Y(P)) * (n(P) > -12), DARKDK, on=["chest", "waist"]); b.paint(lambda P: 0.6 * smoothstep(392, 420, Y(P)) * (Y(P) < 446) * (n(P) > 5), DARKDK, on=["waist", "legM"])


def add_marks(b, V, tree):
    M = lambda n, L, l=1.4, f=8.0, d=130, **kw: V.marks(n, "under", tree, L, d=d, lift=l, fine=f, **kw); T = lambda L: [(167 + (x - 152) * 0.925, y) for x, y in L]
    STAR = [(153, 176), (160, 190), (167, 206), (164, 186), (166, 167), (174, 182), (184, 197), (197, 180), (213, 158), (210, 174), (206, 191), (222, 172), (238, 161), (249, 159), (259, 165), (266, 178), (269, 198), (268, 214), (260, 230), (244, 240), (225, 244), (231, 253), (237, 261), (222, 257), (208, 252), (195, 245), (191, 258), (185, 273), (181, 260), (177, 248), (168, 250), (161, 238), (154, 218), (152, 198)]
    c = np.array((205.0, 212.0)); IN = [tuple(c + (np.array(p) - c) * (0.93 if np.hypot(*(np.array(p) - c)) > 52 else 0.89)) for p in STAR]; M("rim", [(sharp(T(STAR)), LIME)], 1.0, 9); M("star", [(sharp(T(IN)), YELLOW)], 2.4, 9)
    M("ear", [(oval(300, 188, 10, 17.5, 4), "#2A2408")], 1.0, 5); M("ear1", [(oval(300, 188, 8, 14.5, 4), YELLOW)], 2.2, 5); M("ear2", [(oval(300, 188, 5, 10, 4), INK)], 3.4, 5)
    S = [(121, 344, 17, 14, 0), (167, 360, 20, 11.5, 14), (133, 383, 15, 9, -24), (187, 386, 20, 8.5, 6), (277, 388, 21, 12, -36), (349, 385, 24, 14, 28), (388, 277, 16, 11.5, -10), (391, 321, 16, 15.5, 20), (250, 455, 19, 10.5, 34), (202, 478, 17, 8.5, 2), (304, 470, 15, 17, 0), (383, 474, 13, 8, -36), (421, 484, 13, 5, -14)]
    for i, (x, y, a, h, t) in enumerate(S):
        M(f"cup{i}", [(oval(x, y, a, h, -t), YELLOW)], 2.6, 8)
    for i, (x, y, a, h) in enumerate(((286, 440, 15, 18), (396, 440, 12, 14))):          # and on the tentacle behind
        M(f"cupb{i}", [(oval(x, y, a, h), YELLOW)], 2.2, 7, 0, out=-V.N)


def grapploct(src, out):
    k = Kit(src, coat="skin"); b = lx.Beast(k); V = Easel(b, q, 290, 503); add_body(b, V); add_paint(b, V); tree = b.skin(0.0088); add_marks(b, V, tree); b.build(voxel=0.0088, smooth=5, band=0.0035, wband=0.04)
    E = eyes_at(V, tree, ((238, 214, 0.15), (186, 226, -0.58))); L = [(-1.0, -0.62), (-0.5, -0.3), (0.3, 0.42), (1.0, 1.05), (0.98, 0.3), (0.62, -0.5), (0.05, -0.95), (-0.6, -0.98)]
    hy.gaze(b, tree, E, (23.5 * q, 23 * q), L, [(None, SKY, None), ([(-0.62, -0.3), (-0.2, -0.02), (0.36, 0.5), (0.42, 0.0), (0.2, -0.5), (-0.25, -0.62), (-0.55, -0.5)], NAVY, None), ([(-0.36, -0.2), (-0.02, 0.12), (0.12, 0.16), (0.0, -0.1), (-0.24, -0.32)], "#FFFFFF", None)], INK, brow=(0.1, 0.8), rim=1.08, line=0.2, fine=0.012, base=0.0045, head="body")
    k.export(out)


if __name__ == "__main__":
    grapploct(*args())
