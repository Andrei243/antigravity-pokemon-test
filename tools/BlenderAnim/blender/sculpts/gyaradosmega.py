# Gyarados-Mega sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/gyaradosmega.py -- <the export's Gyarados-Mega.glb> <out.glb>
# From its 3D picture, laid out in its pixels on the plane the game's front camera sees (skeledirge.py's Low): a sea serpent that has learned to
# fly and is angrier for it. The body is a cannon that tapers to a string of beads, blue above and slate below with a red seam
# between and red darts down the flank; the back opens in two great ragged sails; the head, half of it mouth, comes first under a
# horn like a mast, with white whiskers that trail the whole length of him.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, srgb, smoothstep, unit, args, sibling

import sculptkit; sculptkit.share_siblings()          # the long line it borrows from is read once
nf = sibling("nidoranf"); Low, hy, lx, so, Z, oval, line, eyes_at, across, sharp = nf.Low, nf.hy, nf.lx, nf.so, nf.Z, nf.oval, nf.line, nf.eyes_at, nf.across, nf.sharp
lm = sibling("lucariomega"); strand = sibling("zoroarkhisui").strand
BLUE, BLUEDK, BLUELT, SLATE, SLATEDK, RED, REDDK, YELLOW, YELLOWDK, HORN, MAW, TONGUE, WHITE, INK = "#1E80D8", "#104E94", "#44ACF4", "#565A60", "#34383E", "#C4123E", "#820828", "#F6EE8C", "#C8B84E", "#5C6068", "#9A2430", "#F0948C", "#F8F8F8", "#12141A"
q = 0.00290


def gyaradosmega(src, out):
    k = Kit(src, coat="scales"); b = lx.Beast(k); V = lm.drawn_in(150, 300, 0.76)(b, q, 170, 475, slope=-0.46)
    V.lump("skull", "head", 82, 272, 0, (44, 54, 44), BLUE, 0, sub=5, fuse=True); V.flesh("snout", "head", [(68, 306, 0, 30), (44, 318, 0, 21), (28, 324, 0, 13), (20, 326, 0, 7)], BLUE, seg=22); face = b.skin(0.0110, 4); V.flesh("hinge", "head", [(92, 318, 0, 34), (90, 344, 0, 26), (84, 366, 0, 15)], BLUE, seg=22)
    A = [(112, 268, 0, 54), (142, 260, 0, 66), (178, 264, 0, 68), (212, 280, 0, 60), (246, 306, 0, 50), (274, 340, 0, 42), (298, 370, 0, 35), (322, 390, 0, 29)]; V.flesh("trunk", "seg6", A[:4], BLUE, seg=30); V.flesh("waist", "seg5", A[3:], BLUE, seg=28)
    for i, (x, y, r) in enumerate(((330, 394, 28), (356, 400, 26), (382, 392, 22), (402, 374, 19), (416, 352, 16), (423, 336, 11))):
        V.lump(f"bead{i}", "seg4", x, y, 0, (r, r, r * 0.95), BLUE, 0, sub=4, fuse=True)
    tree = b.skin(0.0130, 4); X, Y, D = lambda P: V.pic(P)[0], lambda P: V.pic(P)[1], V.deep; on = ["trunk", "waist", "bead"]
    bx, by = [60, 130, 184, 212, 236, 254, 268, 284, 300, 318], [282, 280, 286, 294, 308, 324, 344, 368, 390, 404]; line_ = lambda P: np.where(X(P) < 318, Y(P) - np.interp(X(P), bx, by), Y(P) - np.interp(X(P), [318, 340, 362, 384, 404, 420, 432], [404, 412, 413, 406, 388, 362, 330]))
    b.paint(lambda P: 0.45 * smoothstep(0, -60, D(P)), BLUEDK, on=on + ["skull", "hinge"]); b.paint(lambda P: 0.55 * np.exp(-(((X(P) - 150) / 34) ** 2 + ((Y(P) - 222) / 18) ** 2)), BLUELT, on=["trunk"]); b.paint(lambda P: smoothstep(-13, -9, line_(P)) * smoothstep(150, 180, X(P)), RED, on=on); b.paint(lambda P: smoothstep(-1.5, 2, line_(P)) * smoothstep(120, 150, X(P)), SLATE, on=on); b.paint(lambda P: 0.5 * smoothstep(12, 46, line_(P)), SLATEDK, on=on)
    for i, (x, y, u, v, r) in enumerate(((206, 282, 0.80, 0.60, 66), (238, 306, 0.72, 0.70, 56), (262, 332, 0.66, 0.75, 48), (284, 362, 0.66, 0.75, 41), (308, 384, 0.8, 0.6, 34))):
        b.paint(lambda P, x=x, y=y, u=u, v=v: 0.5 * smoothstep(3.6, 0.8, np.abs((X(P) - x) * u + (Y(P) - y) * v)), INK, on=["trunk", "waist"])
    F = lambda n, bone, L, c, f=0.5, s=11, **kw: V.leaf(n, bone, L, c, f, seg=s, **{"surface": "scales", **kw})
    # The red darts, on both flanks, standing a little off the skin
    for i, (bone, x0, y0, x1, y1, w) in enumerate((("seg6", 194, 218, 144, 241, 16), ("seg6", 256, 240, 213, 228, 17), ("seg5", 282, 278, 256, 250, 15), ("seg5", 296, 326, 280, 293, 13), ("seg5", 308, 356, 297, 338, 10), ("seg4", 326, 394, 321, 374, 8), ("seg4", 350, 404, 341, 390, 7), ("seg4", 378, 402, 367, 392, 7), ("seg4", 400, 388, 390, 384, 6), ("seg4", 414, 364, 405, 367, 5.5), ("seg4", 424, 344, 419, 338, 5))):
        for s in (1, -1):
            P = []
            for t, r in ((0.0, w * 0.75), (0.25, w), (0.6, w * 0.62), (1.0, 1.0)):
                x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t; h = tree.ray_cast(tuple(V.at(x, y, 260 * s)), tuple(-V.N * s))[0]; P.append((x, y, (float(V.deep(np.array([h]))[0]) if h is not None else 12 * s) + s * 1.5, r))
            F(f"dart{i}{s}", bone, P, RED, 0.34, 12, surface="shell")
    # The sails
    OUT = [(128, 196), (150, 164), (210, 130), (290, 80), (383, 37), (355, 65), (341, 95), (350, 120), (373, 132), (350, 155), (342, 180), (350, 205), (367, 216), (350, 235), (345, 262), (360, 288), (337, 292), (322, 312), (306, 300), (262, 262), (200, 224)]
    WEB = [(120, 206), (150, 165), (206, 131), (198, 155), (175, 186), (225, 160), (267, 146), (256, 174), (238, 200), (276, 199), (313, 203), (298, 226), (284, 253), (314, 262), (338, 273), (322, 296), (300, 296), (262, 262), (196, 226)]
    for n, s in (("R", 1), ("L", -1)):
        dd = lambda X_, Y_, s=s: s * (6 + 0.46 * np.maximum(((np.asarray(X_, float) - 120) * 94 - (np.asarray(Y_, float) - 206) * 186) / 208, 0)); V.sail("sail" + n, "seg6", OUT, lambda X_, Y_: srgb(YELLOW) + (srgb(YELLOWDK) - srgb(YELLOW)) * (0.5 * smoothstep(330, 230, np.asarray(X_)))[:, None], dd, 2.4, fine=17, surface="skin"); V.sail("web" + n, "seg6", WEB, BLUE, dd, 6.4, fine=17, surface="skin")
        for i, L in enumerate(([(126, 202), (168, 154), (246, 102), (320, 64), (383, 37)], [(206, 170), (266, 148), (320, 136), (373, 132)], [(238, 200), (300, 203), (340, 208), (367, 217)], [(284, 253), (330, 270), (360, 288)])):
            V.roll(f"spar{n}{i}", "seg6", [(x, y, float(dd(x, y)), (7, 6, 5, 4, 1.4)[j + 5 - len(L)]) for j, (x, y) in enumerate(L)], BLUE, seg=8, per=4, surface="skin")
        V.sail("cheekfin" + n, "head", [(98, 312), (124, 284), (160, 256), (206, 224), (248, 198), (222, 230), (195, 255), (214, 256), (182, 274), (167, 283), (180, 288), (148, 291), (120, 306)], YELLOW, lambda X_, Y_, s=s: s * (50 + 0.30 * np.maximum(np.asarray(X_, float) - 100, 0)), 3, fine=17, surface="skin"); F("lowfin" + n, "head", [(98, 334, s * 26, 14), (122, 352, s * 40, 17), (142, 376, s * 48, 11), (159, 392, s * 52, 1.4)], BLUE, 0.4, 12)
        for i, L in enumerate(([(92, 268, 40, 8), (102, 250, 50, 7), (110, 232, 54, 2)], [(90, 290, 42, 8), (104, 280, 54, 6.5), (118, 270, 58, 2)], [(88, 312, 40, 7), (100, 308, 50, 6), (112, 302, 54, 2)])):
            F(f"gill{n}{i}", "head", [(x, y, s * d, r) for x, y, d, r in L], BLUE, 0.8, 9)
        strand(V, "whisker" + n, "head", [(94, 316, s * 34, 4), (130, 309, s * 52, 3.6), (166, 318, s * 62, 3.6), (196, 350, s * 66, 3.6), (230, 384, s * 68, 3.4), (268, 392, s * 70, 3.4), (316, 378, s * 72, 3.2), (366, 342, s * 72, 3), (416, 298, s * 72, 2.8), (462, 276, s * 72, 2.4), (498, 273, s * 72, 1.2)] if s > 0 else [(88, 352, s * 24, 3.8), (112, 388, s * 34, 3.6), (144, 404, s * 42, 3.4), (174, 386, s * 48, 3.2), (198, 350, s * 52, 2.8), (216, 336, s * 54, 1.2)], WHITE, seg=7, per=4, surface="skin")
    # The head's front
    V.roll("mast", "head", [(27, 306, 0, 11), (32, 280, 0, 14), (44, 230, 0, 13), (62, 178, 0, 8.5), (81, 126, 0, 1)], HORN, seg=14, surface="shell")
    for s in (1, -1):
        V.roll(f"horn{s}", "head", [(30, 306, s * 12, 9), (40, 288, s * 26, 8), (56, 266, s * 34, 5.5), (72, 248, s * 38, 1)], HORN, seg=12, surface="shell"); V.lump(f"nostril{s}", "head", 24, 322, s * 10, (7, 6, 6), BLUEDK, 0, sub=3, surface="scales")
    V.flesh("maw", "head", [(70, 340, 0, 27), (58, 354, 0, 25), (62, 372, 0, 17)], MAW, seg=18, fuse=False, surface="skin"); V.flesh("maw2", "head", [(56, 338, 0, 19), (38, 336, 0, 14), (26, 336, 0, 7)], MAW, seg=16, fuse=False, surface="skin"); V.flesh("tongue", "head", [(68, 338, 16, 13), (60, 356, 18, 14), (62, 372, 14, 9)], TONGUE, seg=16, fuse=False, surface="skin")
    V.roll("lip", "head", [(16, 334, 0, 4.5), (28, 328, 12, 4.5), (48, 325, 22, 4.8), (68, 333, 29, 5), (78, 352, 29, 5), (78, 372, 22, 5), (66, 385, 12, 5.4), (56, 386, 0, 5.4), (66, 385, -12, 5.4), (78, 372, -22, 5), (78, 352, -29, 5), (68, 333, -29, 5), (48, 325, -22, 4.8), (28, 328, -12, 4.5), (16, 334, 0, 4.5)], YELLOW, seg=10, per=4, surface="skin")
    for i, L in enumerate(([(26, 332, 12, 4), (25, 338, 13, 3), (25, 345, 13, 0.8)], [(45, 328, 23, 4.4), (45, 334, 24, 3.4), (46, 342, 24, 0.8)], [(56, 384, 10, 4.4), (54, 379, 12, 3.4), (50, 375, 12, 0.8)], [(76, 378, 22, 4), (74, 374, 24, 3), (69, 370, 24, 0.8)])):
        for s in (1, -1):
            F(f"fang{i}{s}", "head", [(x, y, d * s, r) for x, y, d, r in L], WHITE, 0.9, 8, surface="shell")
    # Fins along the string of beads
    for i, (bone, L) in enumerate((("seg4", [(330, 372, 0, 8), (344, 350, 0, 9), (363, 319, 0, 1)]), ("seg4", [(334, 376, 6, 8), (350, 362, 8, 8), (366, 343, 8, 1)]), ("seg4", [(376, 376, 0, 7), (376, 352, 0, 9), (384, 329, 0, 1)]), ("seg4", [(382, 374, 6, 7), (386, 362, 8, 7), (393, 346, 8, 1)]), ("seg4", [(318, 416, 0, 9), (314, 440, 0, 10), (322, 476, 0, 1)]), ("seg4", [(324, 418, 6, 7), (328, 436, 8, 7), (328, 465, 8, 1)]), ("seg4", [(392, 408, 0, 7), (402, 422, 0, 9), (419, 434, 0, 1)]), ("seg4", [(400, 400, 6, 6), (408, 408, 8, 6), (419, 417, 8, 1)]))):
        F(f"frond{i}", bone, L, YELLOW, 0.35, 10, surface="skin")
    for i, L in enumerate(([(422, 344, 0, 8), (419, 322, 0, 7), (426, 292, 0, 1)], [(424, 342, 0, 8), (440, 316, 0, 8), (465, 290, 0, 1)], [(426, 344, 0, 7), (452, 324, 0, 6), (488, 300, 0, 1)])):
        F(f"fluke{i}", "seg4", L, BLUE, 0.6, 10)
    V.sail("flukeweb", "seg4", [(424, 330), (426, 300), (448, 293), (440, 312), (476, 296), (446, 326)], YELLOW, 0, 2, fine=9, surface="skin")
    b.build(voxel=0.0164, smooth=4, band=0.006, wband=0.055)
    hy.gaze(b, face, eyes_at(V, face, ((56, 296, 0.0),)) + [across(V, face, 56, 296, tip=0.95, turn=0.0)], (13 * q, 14 * q), [(-1.0, -0.75), (-0.8, 0.0), (0.0, 0.55), (0.7, 1.0), (1.0, 0.6), (1.0, -0.2), (0.6, -0.85), (-0.2, -1.0)], [(None, WHITE, None), (so.oval(0.50, 0.66, (-0.48, -0.42)), RED, None), (so.oval(0.20, 0.30, (-0.56, -0.44)), INK, None)], INK, brow=(0.05, 0.5), rim=1.10, line=0.34, fine=0.0105, base=0.0036)
    k.export(out)


if __name__ == "__main__":
    gyaradosmega(*args())
