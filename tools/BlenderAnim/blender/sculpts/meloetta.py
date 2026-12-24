# Meloetta sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/meloetta.py -- <the export's Meloetta.glb> <out.glb>
# From its 3D picture, laid out in its pixels on the plane the game's front camera sees (skeledirge.py's Low): a singer in mid-step. A round
# white face, blue-eyed, with a jewel on its brow, too large for so slight a dancer; the hair falls from a cap past the feet in
# one long wave, and it is sheet music, with staves drawn down it, bars across and blue notes on them. The arms are
# stalks that end in paddles, the body a dark drop that runs out to a point, the white legs bent in the dance.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, srgb, smoothstep, unit, args, sibling

nf = sibling("nidoranf"); Low, hy, lx, so, Z, oval, line, eyes_at, across, sharp = nf.Low, nf.hy, nf.lx, nf.so, nf.Z, nf.oval, nf.line, nf.eyes_at, nf.across, nf.sharp
FACE, FACEDK, HAIR, HAIRDK, HAIRLT, DARK, DARKDK, DARKLT, STAVE, BLUE, BLUELT, MOUTH, TONGUE, LEG, INK = "#F8F8F8", "#C6CCD0", "#C2E294", "#94BC64", "#DDF4B8", "#786A66", "#4C4240", "#978884", "#6E8A50", "#5CC0E4", "#A4E4F8", "#7C2430", "#D8605C", "#F2F4F6", "#1C1A1C"
q = 0.00109
LOCK = [(283, 104), (300, 88), (325, 112), (338, 145), (342, 185), (340, 212), (346, 232), (368, 254), (380, 284), (380, 314), (370, 344), (350, 369), (337, 390), (331, 412), (332, 428), (338, 443), (300, 448), (267, 453), (262, 430), (262, 405), (270, 380), (285, 360), (300, 335), (308, 315), (308, 295), (303, 270), (290, 235), (283, 215), (281, 160)]


def meloetta(src, out):
    k = Kit(src, coat="skin"); b = lx.Beast(k); V = Low(b, q, 250, 446, slope=-0.18)
    V.lump("face", "head", 235, 151, 10, (50, 60, 52), FACE, 0, sub=5, fuse=True); face = b.skin(0.0046, 4)
    V.flesh("trunk", "body", [(253, 214, 0, 7), (250, 228, 0, 9), (246, 242, 0, 14), (241, 262, 0, 20), (232, 290, 0, 28), (230, 318, 0, 29), (233, 348, 0, 21), (239, 372, 0, 11), (251, 393, 0, 2)], DARK, seg=24)
    X, Y, D = lambda P: V.pic(P)[0], lambda P: V.pic(P)[1], V.deep; b.paint(lambda P: 0.5 * smoothstep(0, -26, D(P)), DARKDK, on=["trunk"]); b.paint(lambda P: 0.6 * np.exp(-(((np.stack(V.pic(P), 1) - (222, 296)) / (9, 30)) ** 2).sum(1)) * (D(P) > 0), DARKLT, on=["trunk"]); up, lo = (lambda P: Y(P) - np.interp(X(P), [225, 242, 258], [234, 237, 243])), (lambda P: Y(P) - np.interp(X(P), [220, 236, 256], [256, 258, 268])); b.paint(lambda P: smoothstep(-1.4, 1.4, up(P)) * smoothstep(1.4, -1.4, lo(P)), HAIR, on=["trunk"]); b.paint(lambda P: 0.55 * smoothstep(180, 214, Y(P)), FACEDK, on=["face"]); b.paint(lambda P: 0.4 * smoothstep(20, -30, D(P)), FACEDK, on=["face"])
    V.flesh("legL", "legL", [(216, 298, 8, 15), (184, 298, 14, 11), (148, 294, 18, 7.5), (143, 299, 18, 6.5), (152, 320, 16, 6), (166, 346, 14, 1.6)], LEG, seg=16); V.flesh("legR", "legR", [(222, 322, 10, 17), (194, 326, 18, 13), (172, 352, 22, 9), (152, 379, 24, 5.5), (133, 404, 24, 1.4)], LEG, seg=16)
    V.lump("bun", "head", 192, 160, -22, (16, 30, 24), DARK, 0, sub=3, surface="skin"); V.lump("collar", "head", 250, 190, -10, (38, 26, 38), DARK, 0, sub=4, surface="skin"); V.roll("curl", "head", [(196, 180, -6, 5), (194, 194, 2, 4), (186, 204, 6, 4)], DARK, seg=10, surface="skin"); V.lump("curlb", "head", 178, 207, 8, (11, 10.5, 10.5), DARK, 0, sub=3, surface="skin")
    V.roll("armR", "armR", [(253, 224, 6, 4), (270, 223, 12, 3.6), (287, 220, 18, 3.6), (304, 208, 24, 3.6), (320, 196, 28, 4.4)], DARK, seg=10, surface="skin"); V.lump("handR", "armR", 346, 184, 32, (31, 16.5, 15), DARK, -12, sub=4, surface="skin"); V.roll("armL", "armL", [(248, 230, -4, 4), (228, 262, 18, 3.6), (213, 273, 28, 3.8), (200, 260, 34, 4.2)], DARK, seg=10, surface="skin"); V.lump("handL", "armL", 209, 239, 38, (17, 23, 14), DARK, 28, sub=4, surface="skin")
    V.lump("cap", "head", 265, 142, -20, (69, 64, 54), HAIR, 0, sub=5, surface="fur"); L = lambda n, P, c, f=0.45: V.leaf(n, "head", P, c, f, seg=14)
    L("earL", [(210, 124, 4, 8), (197, 100, 4, 15), (184, 76, 2, 10), (179, 58, 0, 0.9)], DARK); L("earR", [(222, 100, -12, 9), (230, 82, -14, 14), (238, 68, -14, 9), (241, 59, -14, 0.9)], DARK); V.lump("gem", "head", 219, 113, 50, (9, 13, 5), BLUE, 20, sub=3, surface="shell")
    sway = lambda X, Y: -10 - 0.30 * (np.asarray(X, float) - 283) - 0.05 * (np.asarray(Y, float) - 100) + 9 * np.sin((np.asarray(Y, float) - 100) / 58.0)
    look = lambda X, Y: srgb(HAIR) + (srgb(HAIRLT) - srgb(HAIR)) * (0.8 * np.exp(-((np.asarray(X) - np.interp(Y, [100, 215, 300, 380, 450], [292, 292, 316, 280, 276])) / 14) ** 2))[:, None]
    V.sail("lock", "head", LOCK, look, sway, 6, fine=9, smooth=2, surface="fur"); hair, cap = V.tree("lock"), V.tree("cap")
    SC = [((272, 84), (296, 98), (309, 120), (311, 145), (309, 172)), ((300, 94), (318, 116), (324, 140), (324, 165), (318, 190)), ((276, 100), (300, 100), (320, 112))]
    ST = [((307, 214), (316, 240), (332, 280), (334, 300), (330, 320), (312, 350), (289, 380), (282, 410), (283, 432), (289, 447)), ((326, 212), (333, 225), (350, 255), (357, 290), (355, 320), (340, 350), (314, 385), (304, 410), (304, 428), (311, 443)), ((352, 246), (360, 254), (372, 278), (373, 310), (366, 337), (345, 365), (326, 393), (321, 420), (328, 440)), ((286, 213), (312, 212), (330, 216)), ((308, 316), (340, 321), (376, 327)), ((264, 400), (300, 393), (332, 399))]; NC = [oval(310, 138, 7.5, 12, -12)]; NT = [oval(326, 260, 8, 12, -28), oval(372, 296, 4.5, 13, 0), oval(330, 361, 15, 6, -45), oval(291, 420, 6.5, 11, 8)]
    for e, d, o in ((0, 90, None), (1, 0, -V.N)):
        V.marks(f"stave{e}", "head", hair, [(line(*P, w=1.1), STAVE) for P in ST], d=d, lift=0.8, fine=9, out=o); V.marks(f"stavec{e}", "head", cap, [(line(*P, w=1.1), STAVE) for P in SC], d=d, lift=0.8, fine=9, out=o); V.marks(f"notec{e}", "head", cap, [(O_, BLUE) for O_ in NC], d=d, lift=1.8, fine=6, out=o); V.marks(f"note{e}", "head", hair, [(O_, BLUE) for O_ in NT], d=d, lift=1.8, fine=6, out=o)
    M = lambda n, P, l=0.9: V.marks(n, "head", face, P, d=150, lift=l, fine=5); M("band", [(line((194, 126), (207, 117), (222, 112), (252, 107), (274, 110), w=1.0), "#7A7C80")], 0.7); M("maw", [([(223, 172), (230, 171), (234, 178), (235, 186), (231, 189), (226, 184)], MOUTH)]); M("tongue", [([(227, 183), (231, 180), (234, 184), (232, 188), (229, 187)], TONGUE)], 1.8); M("lash", [(line((237, 128), (247, 121), (262, 119), (272, 121), (274, 130), w=1.5), INK), (line((189, 146), (194, 139), (200, 138), (205, 142), w=1.3), INK)])
    b.build(voxel=0.0058, smooth=4, band=0.003, wband=0.025)
    hy.gaze(b, face, eyes_at(V, face, ((250, 141, 0.30), (199, 157, -0.72))), (14.5 * q, 19.5 * q), so.oval(1.0, 1.0), [(None, BLUE, None), (so.oval(0.36, 0.34, (-0.20, 0.44)), "#FFFFFF", None), (so.oval(0.60, 0.26, (0.0, -0.60)), BLUELT, None)], "#2C4650", brow=(0.05, 0.6), rim=1.07, line=0.26, fine=0.0072, base=0.0012, shut=INK)
    k.export(out)


if __name__ == "__main__":
    meloetta(*args())
