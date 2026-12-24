# Pheromosa sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/pheromosa.py -- <the export's Pheromosa.glb> <out.glb>
# From its 3D picture, laid out in its pixels on the plane the game's front camera sees (skeledirge.py's Low): a cockroach who is a great
# beauty and knows it. All line: a neck like a stalk, tiers of little capes for a dress, arms and legs as thin as straws with
# gold at the joints, one hand on the hip; two feelers that rise and fall round her to the ground, weighted with gold; and behind it all
# her folded wings, pale as a veil, that end in two trailing points. A gold tiara over heavy violet eyes.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, srgb, smoothstep, unit, args, sibling

nf = sibling("nidoranf"); Low, hy, lx, so, Z, oval, line, eyes_at, across, sharp = nf.Low, nf.hy, nf.lx, nf.so, nf.Z, nf.oval, nf.line, nf.eyes_at, nf.across, nf.sharp
WHITE, WHITEDK, VEIL, VEILDK, GOLD, GOLDDK, GOLDLT, VIOLET, SKYB, INK = "#F6F2EE", "#CFC6C4", "#EFEAEA", "#C2B9BE", "#E6C468", "#B08C34", "#F6E4A4", "#6C4CB4", "#4C9CDC", "#1C1822"
q = 0.00198


def pheromosa(src, out):
    k = Kit(src, coat="shell"); b = lx.Beast(k); V = Low(b, q, 260, 494, slope=0.0); gown = sibling("celesteela").gown; fine_ = sibling("celesteela").fine_
    V.lump("skull", "head", 263, 137, 6, (27, 17, 22), WHITE, 0, sub=4, fuse=True); V.lump("chin", "head", 263, 146, 10, (15, 9, 14), WHITE, 0, sub=4, fuse=True); face = b.skin(0.0056, 4); b.paint(lambda P: 0.4 * smoothstep(4, -18, V.deep(P)), WHITEDK, on=["skull"])
    R_ = lambda n, bone, L, c=WHITE, s=12: V.roll(n, bone, L, c, seg=s, surface="shell")
    R_("neck", "head", [(263, 150, 4, 3), (263, 168, 2, 2.6), (263, 186, 0, 3.4)]); R_("spine", "body", [(263, 184, 0, 8), (263, 204, 0, 8.5), (263, 224, 0, 7), (263, 246, 0, 11), (263, 262, 0, 14)], WHITE, 18)
    sh = lambda y0, y1, c0=WHITE: (lambda a, y, s: (srgb(c0) * (1 - 0.45 * smoothstep(y0 + (y1 - y0) * 0.5, y1, y)) + srgb(WHITEDK) * 0.45 * smoothstep(y0 + (y1 - y0) * 0.5, y1, y)) if s > 0 else srgb(WHITEDK))
    V.lump("clasp", "body", 263, 186, 0, (13, 6, 12), GOLD, 0, sub=3, surface="shell")
    for n, P, c in (("cape", [(183, 6), (187, 19), (194, 30), (204, 37), (215, 40)], 262), ("tier1", [(200, 8), (208, 13), (216, 18)], 263), ("tier2", [(216, 8), (226, 12), (235, 17)], 263), ("tier3", [(232, 9), (244, 15), (256, 25)], 263), ("hem", [(252, 13), (262, 16), (273, 19)], 263)):
        gown(V, n, "body", c, fine_(P, 9), -179.9, 180, WHITE, WHITEDK, 1.8, seg=40, look=sh(P[0][0], P[-1][0]))
    for t, bone, L in (("R", "armR", [((290, 200, 8, 3.8), (318, 208, 22, 3.6), (346, 218, 30, 3.4)), ((346, 218, 30, 3.4), (316, 236, 36, 3.2), (286, 252, 34, 3))]), ("L", "armL", [((240, 202, 6, 3.8), (238, 230, 12, 3.6), (236, 258, 18, 3.4)), ((236, 262, 18, 3.4), (218, 302, 28, 3.2), (201, 342, 36, 3))])):
        R_("upper" + t, bone, L[0]); R_("fore" + t, bone, L[1])
    V.lump("elbowR", "armR", 344, 217, 30, (7, 5.4, 6), GOLD, -28, sub=3, surface="shell"); V.lump("elbowL", "armL", 236, 260, 18, (5, 7, 5.4), GOLD, 10, sub=3, surface="shell")
    F = lambda n, bone, L, c, f=0.85, s=10: V.leaf(n, bone, L, c, f, seg=s, surface="shell")
    for i, L in enumerate(([(285, 252, 35, 2.4), (290, 262, 40, 2.2), (298, 267, 42, 0.8)], [(284, 252, 35, 2.4), (286, 264, 41, 2.2), (291, 270, 43, 0.8)], [(283, 252, 35, 2.4), (282, 264, 40, 2), (284, 270, 42, 0.8)])):
        F(f"handR{i}", "armR", L, GOLD)
    for i, L in enumerate(([(201, 341, 36, 2.6), (199, 352, 38, 2.2), (201, 364, 40, 0.8)], [(202, 341, 37, 2.6), (203, 353, 41, 2.2), (207, 363, 43, 0.8)], [(200, 341, 35, 2.4), (196, 350, 35, 2), (197, 359, 35, 0.8)])):
        F(f"handL{i}", "armL", L, GOLD)
    V.roll("thighL", "legL", [(255, 262, 4, 9), (257, 296, 8, 8), (260, 330, 12, 5.6), (261, 350, 14, 4.6)], WHITE, seg=16, surface="shell"); V.roll("shinL", "legL", [(261, 352, 14, 5), (260, 392, 14, 6), (253, 432, 12, 4.4), (244, 470, 12, 2.8)], WHITE, seg=16, surface="shell"); V.roll("thighR", "legR", [(271, 262, -4, 9), (271, 296, -6, 8), (269, 330, -4, 5.6), (267, 350, -2, 4.6)], WHITE, seg=16, surface="shell"); V.roll("shinR", "legR", [(267, 354, -2, 5), (274, 388, -4, 6), (279, 426, -4, 4.4), (277, 466, -2, 2.8)], WHITE, seg=16, surface="shell")
    V.lump("kneeL", "legL", 260, 353, 18, (5.6, 10, 5.6), GOLD, 0, sub=3, surface="shell"); V.lump("kneeR", "legR", 268, 354, 2, (5, 9, 5.6), GOLD, 0, sub=3, surface="shell")
    for i, (bone, L) in enumerate((("legL", [(244, 468, 12, 3), (236, 486, 22, 2.8), (225, 499, 32, 0.8)]), ("legL", [(244, 468, 12, 3), (246, 484, 18, 2.6), (246, 498, 26, 0.8)]), ("legL", [(244, 468, 12, 2.6), (246, 482, 2, 2.2), (248, 493, -6, 0.8)]), ("legR", [(277, 464, -2, 3), (270, 484, 8, 2.8), (261, 498, 20, 0.8)]), ("legR", [(277, 464, -2, 3), (279, 482, 4, 2.6), (280, 496, 12, 0.8)]), ("legR", [(277, 464, -2, 2.6), (280, 480, -12, 2.2), (284, 491, -20, 0.8)]))):
        F(f"toe{i}", bone, L, GOLD)
    for t, L, tip in (("L", [(247, 126, 8, 1.8), (240, 100, 6, 1.8), (228, 74, 4, 1.9), (211, 65, 2, 2), (190, 78, 2, 2.1), (160, 116, 4, 2.2), (130, 180, 6, 2.2), (109, 256, 8, 2.2), (97, 326, 10, 2.1), (96, 392, 12, 2), (104, 442, 14, 1.9)], (108, 458, 14, 6)), ("R", [(279, 126, 8, 1.8), (287, 100, 6, 1.8), (300, 74, 4, 1.9), (320, 64, 2, 2), (342, 76, 2, 2.1), (370, 122, 4, 2.2), (396, 184, 6, 2.2), (412, 256, 8, 2.2), (417, 326, 10, 2.1), (416, 392, 12, 2), (410, 440, 14, 1.9)], (407, 456, 14, -6))):
        V.roll("feeler" + t, "head", L, WHITE, seg=8, per=7, surface="shell"); V.lump("bob" + t, "head", tip[0], tip[1], tip[2], (6.4, 16.5, 6.4), GOLD, -tip[3], sub=3, surface="shell")
    veil = [(263, 124), (298, 132), (326, 164), (346, 214), (357, 270), (354, 330), (334, 384), (304, 420), (263, 452), (222, 418), (190, 382), (170, 330), (164, 270), (176, 214), (200, 166), (230, 132)]
    V.sail("veil", "body", veil, lambda X, Y: srgb(VEIL) + (srgb(VEILDK) - srgb(VEIL)) * (0.55 * smoothstep(0, 60, 60 - np.abs(np.asarray(X) - 262)))[:, None] * smoothstep(420, 300, np.asarray(Y))[:, None], lambda X, Y: -22 - 26 * np.clip(1 - ((np.asarray(X, float) - 262) / 100) ** 2, 0, 1) * smoothstep(120, 200, np.asarray(Y, float)) * smoothstep(470, 380, np.asarray(Y, float)), 2.6, fine=11, smooth=2, surface="leaf")
    for t, s in (("R", 1), ("L", -1)):
        V.sail("train" + t, "body", [(262 + s * x, y) for x, y in ((-22, 418), (4, 424), (30, 442), (70, 464), (114, 480), (62, 478), (20, 462), (-10, 440))], VEIL, lambda X, Y, s=s: -27 - s * 1.6 + 0 * np.asarray(X, float), 2.4, fine=9, smooth=2, surface="leaf")
    vt = V.tree("veil", "train"); VL = [((236, 136), (206, 188), (193, 250), (196, 312), (222, 372), (262, 412)), ((250, 138), (228, 196), (221, 262), (232, 326), (258, 376), (276, 398)), ((290, 136), (320, 188), (329, 250), (328, 312), (304, 372), (262, 410)), ((276, 138), (296, 196), (300, 262), (292, 326), (268, 376), (250, 398))]
    for e, d, o in ((0, 20, None), (1, 0, -V.N)):
        V.marks(f"nerve{e}", "body", vt, [(line(*P, w=0.9), VEILDK) for P in VL], d=d, lift=0.7, fine=9, out=o)
    M = lambda n, L, l=0.9, f=4.0: V.marks(n, "head", face, L, d=120, lift=l, fine=f); M("tiara", [([(238, 137), (245, 132), (247, 124), (251, 136), (256, 141), (260, 138), (263, 142), (266, 138), (270, 141), (275, 136), (279, 124), (281, 132), (289, 137), (284, 143), (263, 146), (243, 143)], GOLD)], 1.4); F("pointL", "head", [(248, 134, 20, 3), (247, 124, 17, 2.4), (246, 114, 14, 0.7)], GOLDLT); F("pointR", "head", [(278, 134, 20, 3), (279, 124, 17, 2.4), (280, 114, 14, 0.7)], GOLDLT)
    M("lash", [(sharp([(241, 144), (235, 140), (242, 147)]), INK), (sharp([(242, 147), (236, 146), (245, 149)]), INK), (sharp([(285, 144), (291, 140), (284, 147)]), INK), (sharp([(284, 147), (290, 146), (281, 149)]), INK)], 1.0); M("lip", [(oval(263, 152.5, 2.2, 0.9, 0), "#8E7A80")], 0.8, 3)
    b.build(voxel=0.0078, smooth=4, band=0.003, wband=0.02)
    hy.gaze(b, face, eyes_at(V, face, ((275, 146, 0.30), (251, 146, -0.30))), (8.6 * q, 4.4 * q), [(-1.0, 0.0), (-0.6, 0.72), (0.0, 0.86), (0.7, 0.92), (1.0, 0.62), (0.7, -0.45), (0.1, -0.96), (-0.6, -0.72)], [(None, WHITE, None), (so.oval(0.56, 0.95, (0.0, 0.05)), VIOLET, None), (so.oval(0.30, 0.55, (0.0, -0.05)), SKYB, None), (so.oval(0.14, 0.34, (0.0, 0.0)), INK, None), ([(-1.2, 0.10), (0.0, 0.30), (1.2, 0.34), (1.2, 1.3), (-1.2, 1.3)], "#D8CCD0", None), ([(-1.2, -0.06), (0.0, 0.14), (1.2, 0.18), (1.2, 0.46), (0.0, 0.42), (-1.2, 0.22)], INK, None)], INK, brow=(0.05, 0.5), rim=1.16, line=0.6, fine=0.0050, base=0.0016)
    k.export(out)


if __name__ == "__main__":
    pheromosa(*args())
