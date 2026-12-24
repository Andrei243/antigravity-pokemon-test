# Articuno-Galar sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/articunogalar.py -- <the export's Articuno-Galar.glb> <out.glb>
# From its 3D picture, laid out in its pixels on the plane the game's front camera sees (skeledirge.py's Low): a dandy at a masked ball. It
# stands on nothing, wrapped in its own wings as in a cape, lilac with a hem of white feathers; a long neck, black before; a
# black mask swept out to two points, with two cold slits for eyes, under a violet crest combed back; black legs close
# together, and a violet ribbon of a tail that goes round behind it, and round once more.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, srgb, smoothstep, unit, args, sibling

import sculptkit; sculptkit.share_siblings()          # the long line it borrows from is read once
nf = sibling("nidoranf"); Low, hy, lx, so, Z, oval, line, eyes_at, across, sharp = nf.Low, nf.hy, nf.lx, nf.so, nf.Z, nf.oval, nf.line, nf.eyes_at, nf.across, nf.sharp
strand = sibling("zoroarkhisui").strand
LILAC, LILACDK, LILACLT, WHITE, VIOLET, VIOLETDK, VIOLETLT, BLACK, BLACKLT, CYAN, INK = "#BC92CA", "#8A6298", "#DDBCE8", "#F6F2F8", "#7460BC", "#42356E", "#9A88DC", "#2A2E2C", "#4C5450", "#7CE4F4", "#101418"
q = 0.00199


def articunogalar(src, out):
    k = Kit(src, coat="skin"); b = lx.Beast(k); V = Low(b, q, 262, 557, slope=-0.10)
    V.lump("skull", "head", 268, 47, 2, (19, 19, 20), BLACK, 0, sub=4, fuse=True); V.flesh("maskR", "head", [(280, 50, 12, 10), (304, 49, 8, 12), (328, 44, 0, 10), (340, 34, -6, 5), (344, 26, -8, 1.5)], BLACK, seg=18); V.flesh("maskL", "head", [(256, 50, 12, 9), (245, 53, 8, 9), (241, 44, 2, 6), (242, 30, -4, 1.5)], BLACK, seg=16); face = b.skin(0.0075, 4)
    V.flesh("neck", "head", [(281, 62, -2, 16), (278, 88, -2, 19), (264, 112, 0, 27)], LILAC, seg=22); V.flesh("trunk", "body", [(258, 118, 0, 34), (262, 156, 0, 36), (270, 196, 0, 33), (274, 216, 0, 24)], LILAC, seg=26)
    V.flesh("thighR", "legR", [(284, 196, 8, 24), (284, 226, 12, 18), (282, 254, 14, 11), (281, 270, 14, 6)], LILAC, seg=18); V.flesh("thighL", "legL", [(254, 206, -10, 22), (254, 234, -8, 15), (257, 254, -6, 9), (258, 266, -6, 5.5)], LILAC, seg=18)
    X, Y, D = lambda P: V.pic(P)[0], lambda P: V.pic(P)[1], V.deep; on = ["neck", "trunk", "thigh"]; b.paint(lambda P: 0.55 * smoothstep(0, -34, D(P)), LILACDK, on=on); b.paint(lambda P: smoothstep(1.6, -1.6, X(P) - np.interp(Y(P), [56, 80, 108, 130, 160], [274, 268, 262, 246, 226])) * smoothstep(-22, -14, D(P)), BLACK, on=["neck", "trunk"])
    V.lump("beak", "head", 264, 53, 24, (8.5, 10, 10), VIOLET, 0, sub=3)
    for i, L in enumerate(([(262, 46, 26, 7), (254, 28, 14, 8), (258, 18, -4, 8), (290, 30, -26, 6)], [(264, 45, 27, 7), (266, 24, 18, 9), (276, 14, -4, 11), (306, 26, -28, 10), (336, 40, -40, 6), (356, 50, -46, 1)], [(266, 46, 27, 7), (280, 28, 16, 8), (296, 24, -6, 10), (318, 34, -24, 8), (340, 42, -34, 1)], [(262, 30, 0, 15), (276, 26, -8, 15), (296, 34, -20, 10), (312, 42, -26, 2)])):
        strand(V, f"crest{i}", "head", L, [(0, VIOLETLT), (0.3, VIOLET), (1, VIOLETDK)] if i < 3 else VIOLET, seg=14, surface="skin")
    for n, bone, L in (("R", "legR", [(281, 264, 14, 7), (279, 300, 14, 6), (277, 330, 16, 7.5), (274, 346, 20, 10)]), ("L", "legL", [(258, 258, -6, 6.5), (256, 296, -6, 5.6), (253, 330, -4, 7), (252, 346, 0, 9)])):
        V.roll("shank" + n, bone, L, BLACK, seg=14, surface="skin")
    for i, (bone, L) in enumerate((("legR", [(272, 344, 22, 7), (264, 364, 30, 6), (261, 382, 34, 6.5)]), ("legR", [(274, 346, 24, 7.5), (272, 370, 34, 6), (271, 390, 38, 6.5)]), ("legR", [(276, 344, 22, 7), (286, 364, 28, 6), (291, 380, 32, 6.5)]), ("legR", [(277, 334, 10, 6), (284, 330, -2, 6), (288, 330, -8, 6.5)]), ("legL", [(252, 344, 2, 7), (248, 360, 8, 6), (247, 374, 12, 6.5)]), ("legL", [(252, 344, 2, 7), (258, 362, 12, 6), (259, 380, 16, 6.5)]), ("legL", [(252, 336, -8, 6), (256, 330, -18, 5.6), (258, 332, -24, 6)]))):
        V.roll(f"toe{i}", bone, L, BLACK, seg=12, per=4, surface="skin"); e, p = np.array(L[-1][:3], float), np.array(L[-2][:3], float); u = (e - p) / np.linalg.norm(e - p); V.leaf(f"nail{i}", bone, [(*(e + u * 3), 4.5), (*(e + u * 8 + (0, 2, 2)), 3.4), (*(e + u * 13 + (0, 5, 0)), 0.8)], LILAC, 0.9, seg=8, surface="shell")
    tail = [(280, 214, -26, 10), (310, 224, -44, 11), (360, 212, -58, 11), (416, 216, -58, 16), (446, 246, -48, 25), (424, 290, -38, 25), (374, 306, -36, 16), (326, 288, -38, 11), (290, 264, -40, 7), (246, 252, -40, 6), (204, 272, -34, 9), (164, 304, -26, 15), (148, 346, -20, 18), (170, 384, -14, 18), (222, 404, -8, 17), (264, 424, -4, 17), (286, 458, -2, 11), (278, 499, 0, 1)]
    strand(V, "ribbon", "tail", tail, [(0, VIOLETDK), (0.16, VIOLETDK), (0.27, VIOLET), (0.42, VIOLETLT), (0.52, VIOLET), (0.66, VIOLETDK), (0.76, VIOLET), (0.88, VIOLETLT), (1, VIOLETDK)], 0.16, seg=20, per=8, surface="skin"); T = V.tree("ribbon")
    A = np.array(tail, float); from_ = lambda s, a, z: tuple((float(p[0] + s * w[0]), float(p[1] + s * w[1])) for p, w in ((A[i], (lambda t: np.array((-t[1], t[0])) / np.linalg.norm(t) * A[i, 3] * 0.45)(A[min(i + 1, len(A) - 1), :2] - A[i - 1, :2])) for i in range(a, z)))
    V.marks("seam", "tail", T, [(line(*from_(s, a, z), w=0.8), VIOLETDK) for s in (1, -1) for a, z in ((3, 7), (11, 17))], d=60, lift=0.9, fine=8)
    def lilac(X_, Y_):
        t = smoothstep(150, 60, np.asarray(Y_))[:, None] * 0.5; return srgb(LILAC) * (1 - t) + srgb(LILACLT) * t
    V.sail("wingL", "wingL", [(236, 128), (212, 130), (196, 116), (186, 92), (176, 74), (163, 67), (146, 76), (126, 108), (100, 166), (80, 226), (66, 262), (56, 270), (40, 270), (54, 284), (68, 290), (84, 274), (100, 236), (124, 200), (160, 194), (200, 196), (232, 190), (244, 160)], lilac, lambda X_, Y_: 34 + 0.10 * np.maximum(236 - np.asarray(X_, float), 0) - 0.0016 * (np.asarray(X_, float) - 170) ** 2 * 0.2, 4.5, fine=11, smooth=3)
    V.sail("wingR", "wingR", [(292, 116), (276, 106), (258, 112), (236, 126), (222, 132), (206, 152), (200, 190), (208, 212), (244, 206), (276, 188), (288, 168), (292, 140)], lilac, lambda X_, Y_: 44 - 0.006 * (np.asarray(X_, float) - 238) ** 2, 4.5, fine=11, smooth=3)
    W = [(0, LILAC), (0.34, LILACLT), (0.62, WHITE), (1, WHITE)]
    for i, (bone, x0, y0, x, y, d, r) in enumerate((("wingL", 134, 170, 120, 214, 48, 9), ("wingL", 146, 166, 134, 213, 50, 9), ("wingL", 160, 166, 146, 217, 51, 10), ("wingL", 176, 168, 170, 222, 51, 10), ("wingL", 192, 172, 186, 224, 50, 10), ("wingR", 212, 178, 202, 224, 52, 11), ("wingR", 232, 176, 226, 220, 53, 11), ("wingR", 252, 172, 250, 208, 50, 11), ("wingR", 274, 158, 272, 194, 42, 10))):
        strand(V, f"hem{i}", bone, [(x0, y0, d, 5), (x0 * 0.6 + x * 0.4 + 3, y0 * 0.6 + y * 0.4, d + 3, r), (x0 * 0.22 + x * 0.78 + 3, y0 * 0.22 + y * 0.78, d + 3, r * 0.86), (x, y, d, 1)], W, 0.4, seg=10)
    for i, (bone, L) in enumerate((("wingL", [(122, 196, 40, 6), (122, 222, 42, 8), (108, 250, 42, 7), (76, 298, 40, 1)]), ("wingL", [(128, 196, 38, 6), (134, 220, 40, 8), (124, 244, 40, 6), (107, 268, 38, 1)]), ("wingL", [(158, 204, 42, 8), (158, 230, 44, 9), (162, 252, 44, 8), (177, 290, 42, 1)]), ("wingL", [(184, 206, 42, 9), (188, 238, 45, 10), (196, 274, 45, 8), (214, 316, 42, 1)]), ("wingL", [(150, 200, 38, 6), (150, 222, 39, 6), (154, 238, 39, 4), (158, 252, 38, 1)]))):
        strand(V, f"quill{i}", bone, L, [(0, LILACLT), (0.2, WHITE), (1, WHITE)], 0.4, seg=10)
    strand(V, "quillR", "wingR", [(212, 200, 36, 12), (214, 240, 40, 14), (224, 286, 44, 13), (250, 326, 46, 9), (296, 347, 44, 1)], [(0, LILACDK), (0.4, LILAC), (1, LILACDK)], 0.4, seg=12)
    b.build(voxel=0.0100, smooth=4, band=0.0045, wband=0.035)
    hy.gaze(b, face, eyes_at(V, face, ((284, 48, 0.45), (252, 49, -0.45))), (11 * q, 3.8 * q), [(-1.0, -0.6), (-0.3, 0.3), (0.4, 0.9), (1.0, 1.0), (0.5, 0.0), (-0.2, -0.9)], [(None, CYAN, "#3CA8BC")], INK, brow=(0.05, 0.4), rim=1.05, line=0.6, fine=0.0060, base=0.0020, shut=CYAN)
    k.export(out)


if __name__ == "__main__":
    articunogalar(*args())
