# Servine sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/servine.py -- <the export's Servine.glb> <out.glb>
# From its 3D picture, laid out in its pixels, read in a mirror so that it stands as its bones do, on the plane the game's front camera sees
# (skeledirge.py's Low): one long S of a snake with airs. The small sharp head looks down its nose from a lean bent neck; the
# body swells low and runs out again into a tail that ends in a leaf; leaves stand along the back, two yellow ones are its
# collar, and hands of three leaf blades and two thin feet are all the limbs it has.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, srgb, smoothstep, unit, args, sibling

nf = sibling("nidoranf"); Low, hy, lx, so, Z, oval, line, eyes_at, across, sharp = nf.Low, nf.hy, nf.lx, nf.so, nf.Z, nf.oval, nf.line, nf.eyes_at, nf.across, nf.sharp
CREAM, CREAMDK, CREAMLT, GREEN, GREENDK, GREENLT, GOLD, GOLDLT, WHITE, RED, INK, LINE = "#F0E8AE", "#C4B87A", "#FBF7D2", "#1FA45C", "#0E7240", "#3CC87C", "#EDB422", "#FBE04A", "#F8F8F4", "#B0302A", "#141008", "#9A8E58"
q = 0.00115
BACK = [(300, 80), (355, 90), (402, 112), (424, 146), (414, 166), (400, 172), (402, 164), (390, 150), (370, 136), (345, 127), (326, 131), (316, 145), (314, 165), (322, 185), (340, 220), (355, 260), (362, 300), (358, 325), (340, 352), (310, 378), (270, 395), (230, 402), (170, 404), (170, 370), (230, 372), (290, 350), (322, 325), (328, 300), (316, 250), (298, 205), (282, 160), (284, 120)]


def servine(src, out):
    k = Kit(src, coat="skin"); b = lx.Beast(k); V = Low(b, q, 340, 498, flip=True, slope=0.34)
    V.lump("skull", "head", 360, 148, 0, (56, 43, 38), CREAM, 14, sub=5, fuse=True); V.flesh("snout", "head", [(382, 160, 4, 34), (410, 176, 6, 23), (434, 188, 7, 11), (449, 192, 8, 3.5)], CREAM, seg=24); face = b.skin(0.0052, 4)
    V.flesh("neck", "head", [(330, 160, 0, 26), (330, 184, 0, 17), (341, 206, 0, 15.5)], CREAM); V.flesh("trunk", "body", [(338, 200, 0, 15.5), (352, 222, 0, 16.5), (363, 248, 0, 21), (373, 280, 0, 27), (380, 320, 0, 32), (377, 360, 0, 37), (357, 398, 0, 45)], CREAM, seg=30); V.flesh("tail", "tail", [(350, 402, 0, 44), (306, 412, -2, 33), (262, 417, -4, 20), (222, 410, -6, 10), (190, 402, -8, 4)], CREAM, seg=24); tree = b.skin(0.0062, 4)
    X, Y, D = lambda P: V.pic(P)[0], lambda P: V.pic(P)[1], V.deep; on = ["skull", "snout", "neck", "trunk", "tail"]
    b.paint(lambda P: 0.5 * smoothstep(0, -36, D(P)), CREAMDK, on=on); b.paint(lambda P: 0.6 * smoothstep(408, 446, Y(P)), CREAMDK, on=["trunk", "tail"]); b.paint(lambda P: 0.5 * smoothstep(176, 200, Y(P)) * (X(P) > 340), CREAMDK, on=["skull", "snout"]); b.paint(lambda P: 0.7 * np.exp(-(((np.stack(V.pic(P), 1) - (384, 352)) / (16, 32)) ** 2).sum(1)) * (D(P) > 0), CREAMLT, on=["trunk"]); b.paint(lambda P: lx.poly_mask(X(P), Y(P), BACK, edge=1.6), GREEN, on=on); b.paint(lambda P: 0.7 * lx.poly_mask(X(P), Y(P), BACK, edge=1.6) * np.exp(-(((np.stack(V.pic(P), 1) - (356, 112)) / (30, 9)) ** 2).sum(1)), GREENLT, on=["skull"])
    L = lambda n, bone, P, c, f=0.5: V.leaf(n, bone, P, c, f, seg=14, surface="leaf")
    L("crest", "head", [(318, 126, 0, 10), (314, 104, 0, 9), (305, 88, 0, 6), (287, 74, 0, 0.8)], GREEN, 0.8); L("crestin", "head", [(324, 116, 3, 7), (322, 101, 3, 7), (313, 86, 3, 4), (300, 78, 3, 0.7)], GOLD, 0.8)
    L("collarR", "body", [(408, 320, 14, 4), (390, 288, 32, 14), (357, 251, 34, 17), (322, 222, 30, 11), (292, 204, 26, 5), (272, 199, 24, 0.8)], GOLDLT, 0.35); L("collarL", "body", [(409, 318, 4, 4), (402, 286, -24, 14), (378, 250, -40, 16), (350, 220, -52, 11), (322, 200, -62, 0.8)], GOLD, 0.35)
    for i, P in enumerate(([(352, 312, 26, 5), (372, 315, 36, 9), (390, 325, 42, 7), (403, 337, 44, 0.8)], [(356, 314, 28, 6), (379, 336, 40, 10), (392, 354, 44, 6.5), (402, 368, 46, 0.8)], [(354, 316, 28, 5), (368, 338, 38, 9), (377, 364, 42, 0.8)])):
        L(f"handR{i}", "body", P, GREEN)
    for i, P in enumerate(([(396, 314, -20, 6), (418, 317, -30, 8), (437, 327, -36, 0.8)], [(398, 318, -20, 6), (428, 336, -32, 8.5), (448, 354, -36, 0.8)], [(398, 320, -20, 6), (418, 340, -28, 7.5), (430, 356, -30, 0.8)])):
        L(f"handL{i}", "body", P, "#17894C")
    C1 = [(268, 293), (300, 312), (311, 323), (314, 303), (326, 325), (328, 346), (320, 366), (303, 374), (285, 362), (268, 345), (286, 344), (276, 325)]; C2 = [(216, 328), (240, 350), (248, 364), (255, 345), (261, 370), (260, 398), (224, 403), (206, 377), (222, 382), (217, 355)]
    for n, O_, y0 in (("fin1", C1, 372), ("fin2", C2, 400)):
        for i, s in enumerate((0.42, -0.42)):
            V.sail(f"{n}{i}", "body" if n == "fin1" else "tail", O_, lambda X, Y: srgb(GREENDK) + (srgb(GREENLT) - srgb(GREENDK)) * smoothstep(y0, y0 - 60, np.asarray(Y))[:, None], lambda X, Y, s=s: s * (y0 - np.asarray(Y, float)), 4, fine=8, surface="leaf")
    V.sail("tailleaf", "tail", [(63, 361), (125, 363), (156, 366), (155, 353), (180, 356), (197, 366), (204, 382), (200, 398), (192, 408), (170, 419), (130, 426), (88, 417), (124, 401), (100, 389)], lambda X, Y: srgb(GREEN) + (srgb(GREENLT) - srgb(GREEN)) * smoothstep(180, 90, np.asarray(X))[:, None], lambda X, Y: -8 + 0.12 * (200 - np.asarray(X, float)), 5, fine=9, surface="leaf")
    V.flesh("legR", "legR", [(322, 432, 18, 12), (306, 456, 20, 7.5), (295, 477, 22, 6), (300, 503, 24, 1.5)], CREAM, seg=16); V.flesh("legL", "legL", [(342, 432, -14, 12), (338, 462, -16, 7.5), (343, 484, -14, 6), (362, 496, -8, 1.5)], CREAM, seg=16)
    V.marks("belly", "body", tree, [(line((327, 376), (319, 394), (322, 411), (335, 422), (352, 426), (372, 420), (390, 405), w=1.5), LINE)], d=150, lift=0.9, fine=5); V.marks("nostril", "head", face, [(line((440, 187), (443, 189), w=1.3), INK), (line((392, 199), (396, 195), w=1.3), LINE)], d=150, lift=0.8, fine=4)
    b.build(voxel=0.0062, smooth=4, band=0.0035, wband=0.03)
    hy.gaze(b, face, eyes_at(V, face, ((379, 150, 0.10),)) + [across(V, face, 380, 150, tip=0.8, turn=0.5)], (25 * q, 21 * q), [(1.0, 1.06), (0.2, 0.74), (-0.4, 0.28), (-0.9, -0.42), (-1.0, -0.86), (-0.45, -0.78), (0.15, -0.44), (0.62, 0.1)], [(None, WHITE, None), (so.oval(0.60, 1.1, (0.36, 0.14)), RED, None), (so.oval(0.13, 0.42, (0.16, 0.08)), INK, None), (so.oval(0.17, 0.20, (0.50, 0.46)), "#FFFFFF", None)], INK, brow=(0.05, 0.5), rim=1.12, line=0.34, fine=0.0072, base=0.0014)
    k.export(out)


if __name__ == "__main__":
    servine(*args())
