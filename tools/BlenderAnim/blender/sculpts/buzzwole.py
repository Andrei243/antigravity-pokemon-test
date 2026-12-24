# Buzzwole sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/buzzwole.py -- <the export's Buzzwole.glb> <out.glb>
# From its 3D picture, laid out in its pixels on the plane the game's front camera sees (skeledirge.py's Low): a mosquito that will not stop
# posing. Muscle in balloons, glowing orange like lamps with a grey seam under each, let into plates of dark red and black; one
# arm curled before the belly, the other hung out from the shoulder, both ending in black fists; a little hooded head
# with a proboscis like a sword and two banded feelers; a waist of rings; four legs that are spikes, and small amber wings.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, srgb, smoothstep, unit, args, sibling

nf = sibling("nidoranf"); Low, hy, lx, so, Z, oval, line, eyes_at, across, sharp = nf.Low, nf.hy, nf.lx, nf.so, nf.Z, nf.oval, nf.line, nf.eyes_at, nf.across, nf.sharp
from sculptkit import outward, spline
ball = sibling("riolu").ball
CRIMSON, CRIMSONDK, CRIMSONLT, BLACK, BLACKDK, BLACKLT, ORANGE, GLOW, REDC, STEEL, STEELDK, AMBER, AMBERDK, NAIL, INK = "#8E262A", "#54141A", "#B8433C", "#38302E", "#1C1716", "#5C5250", "#F2702A", "#FBC04A", "#D8322C", "#A4AAB0", "#70767C", "#EEBE78", "#C88C44", "#F0682C", "#0E0A0A"
q = 0.00199


def buzzwole(src, out):
    k = Kit(src, coat="shell"); b = lx.Beast(k); V = Low(b, q, 258, 492, slope=-0.12)
    V.flesh("torso", "body", [(250, 176, 0, 44), (258, 222, 0, 56), (264, 272, 0, 46), (268, 308, 0, 38), (268, 326, 0, 32)], BLACK, seg=28); V.lump("hood", "head", 228, 156, 30, (42, 30, 32), BLACK, 0, sub=4, fuse=True); V.flesh("neck", "head", [(232, 172, 20, 34), (238, 190, 14, 34)], BLACK, seg=20)
    V.lump("shL", "armL", 124, 236, 8, (46, 42, 40), CRIMSON, 0, sub=4, fuse=True); V.lump("elL", "armL", 108, 306, 14, (40, 42, 36), CRIMSON, 0, sub=4, fuse=True); V.flesh("trapL", "armL", [(206, 204, -4, 34), (164, 216, 0, 36)], CRIMSON); V.flesh("foreL", "armL", [(100, 334, 26, 33), (140, 338, 54, 29), (178, 332, 72, 25)], CRIMSON, seg=22)
    V.flesh("shR", "armR", [(292, 176, -4, 36), (326, 152, 0, 40), (368, 140, 0, 36), (404, 142, 2, 32), (424, 154, 6, 26)], CRIMSON, seg=26); V.flesh("foreR", "armR", [(422, 158, 6, 28), (424, 190, 14, 25), (420, 222, 20, 22)], CRIMSON, seg=22)
    LEG = lambda n, bone, T, S_: (V.flesh("thigh" + n, bone, T, CRIMSON, seg=20), V.flesh("shin" + n, bone, S_, CRIMSON, seg=18))
    LEG("a", "legL", [(244, 318, 10, 27), (232, 354, 20, 25), (228, 384, 26, 20)], [(228, 382, 26, 19), (252, 408, 32, 14), (274, 430, 36, 7), (290, 446, 38, 1.5)]); LEG("b", "legR", [(294, 322, 12, 29), (302, 360, 22, 25), (311, 388, 28, 20)], [(311, 386, 28, 20), (318, 420, 30, 17), (324, 462, 32, 10), (329, 504, 34, 1.5)]); LEG("c", "legR", [(318, 300, -12, 26), (342, 334, -22, 20), (354, 356, -26, 16)], [(352, 354, -26, 16), (370, 388, -32, 9), (388, 420, -38, 1.5)]); LEG("d", "legL", [(262, 316, -18, 24), (268, 352, -30, 18)], [(268, 350, -30, 16), (272, 384, -38, 9), (277, 416, -44, 1.5)])
    X, Y, D = lambda P: V.pic(P)[0], lambda P: V.pic(P)[1], V.deep; red = ["sh", "el", "trap", "fore", "thigh", "shin"]
    b.paint(lambda P: 0.55 * smoothstep(0, -50, D(P)), CRIMSONDK, on=red); b.paint(lambda P: 0.6 * smoothstep(0, -54, D(P)), BLACKDK, on=["torso", "hood", "neck"]); b.paint(lambda P: smoothstep(-4, 6, Y(P) - 250 + 10 * np.abs((X(P) / 9.0) % 2 - 1)) * smoothstep(296, 284, Y(P)), BLACKDK, on=["shL", "elL"]); b.paint(lambda P: 0.5 * np.exp(-((Y(P) - 132) / 9) ** 2) * (D(P) > 0), CRIMSONLT, on=["shR"]); b.paint(lambda P: 0.5 * np.exp(-(((np.stack(V.pic(P), 1) - (102, 218)) / (20, 12)) ** 2).sum(1)), CRIMSONLT, on=["shL"]); b.paint(lambda P: smoothstep(-2, 2, Y(P) - 398) * 0.35, CRIMSONDK, on=["shin"])
    def lamp(n, bone, x, y, d, r, t=0.0, seam=True):
        """A muscle: a balloon that glows from its middle, darker red toward the rim, with a grey seam under it."""
        a = math.radians(t); e = V.m * V.E; S_ = ball(V.at(x, y, d), np.array((r[0], r[2], r[1])) * V.q, e * math.cos(a) - Z * math.sin(a), Z * math.cos(a) + e * math.sin(a), sub=4); W = np.array(S_[0], float); XX, YY = V.pic(W); h = V.deep(W) - d; u = np.hypot((XX - x + 0.18 * r[0]) / r[0], (YY - y + 0.22 * r[1]) / r[1]); g = np.exp(-(u / 0.62) ** 2)[:, None] * (h > 0)[:, None]; o = smoothstep(1.02, 0.55, u)[:, None]
        c = srgb(REDC) * (1 - o) + srgb(ORANGE) * o; c = c * (1 - 0.8 * g) + srgb(GLOW) * 0.8 * g; ca, sa = math.cos(a), math.sin(a); vv = ((YY - y) * ca - (XX - x) * sa * -1.0 * 0.0) / r[1]; s_ = (smoothstep(0.09, 0.05, np.abs(vv - 0.56 - 0.18 * ((XX - x) / r[0]) ** 2 * -1.0)) * (h > -r[2] * 0.2))[:, None] if seam else 0.0; c = c * (1 - s_) + srgb(STEEL) * s_; b.add(n, outward(S_), None, bone, tint=c, fuse=False, surface="shell")
    lamp("pecR", "body", 302, 222, 32, (40, 50, 40), 26); lamp("pecL", "body", 216, 248, 34, (46, 38, 38), -14)
    for i, (y, r, h) in enumerate(((276, 51, 8), (294, 50, 9.5), (311, 46, 9))):
        lamp(f"ring{i}", "body", 266, y, 0, (r, h, r * 0.92), 6, False)
    for i, (n, x, y, d, r, t, s) in enumerate((("body", 290, 158, 2, (28, 17, 24), 0, False), ("body", 282, 142, -10, (17, 10, 16), 0, False), ("body", 182, 196, 2, (30, 26, 28), -20, False), ("body", 172, 184, -14, (20, 16, 20), 0, False), ("armL", 148, 244, 34, (32, 34, 27), 0, True), ("armL", 122, 304, 38, (25, 25, 21), 0, False), ("armL", 92, 322, 48, (9, 7.5, 6), 0, False), ("armL", 136, 368, 38, (36, 23, 26), 0, True), ("armL", 78, 318, -2, (17, 30, 26), 0, False),
                                                       ("armR", 344, 122, -8, (35, 19, 30), 0, False), ("armR", 398, 122, -8, (28, 16, 26), 0, False), ("armR", 360, 186, 4, (34, 20, 28), 0, True), ("armR", 406, 192, 8, (24, 28, 22), -20, True), ("armR", 444, 186, -4, (13, 27, 20), 0, False), ("legL", 252, 346, 26, (11, 26, 15), 0, False), ("legL", 249, 388, 34, (8, 13, 10), 24, False), ("legR", 326, 344, 26, (9, 28, 15), 0, False), ("legR", 281, 348, 26, (8, 26, 14), 0, False), ("legR", 303, 412, 34, (7, 17, 11), 0, False), ("legR", 331, 408, 32, (6.5, 17, 11), 0, False), ("legR", 338, 314, -4, (14, 21, 14), 20, False), ("legR", 361, 344, -14, (8, 15, 11), 20, False))):
        lamp(f"lamp{i}", n, x, y, d, r, t, s)
    V.lump("plate", "armR", 346, 142, 34, (34, 20, 9), BLACK, 0, sub=4, surface="shell"); V.lump("rivet0", "armR", 322, 140, 42, (9, 9, 4), BLACKLT, 0, sub=3, surface="shell"); V.lump("rivet1", "armR", 370, 136, 42, (7, 7, 4), BLACKLT, 0, sub=3, surface="shell")
    V.lump("fistL", "armL", 200, 330, 80, (32, 31, 27), BLACK, 0, sub=4, surface="skin"); V.lump("fistR", "armR", 414, 250, 26, (27, 28, 25), BLACK, 0, sub=4, surface="skin")
    for i, (x, y, d) in enumerate(((222, 311, 92), (225, 325, 96), (225, 340, 96), (223, 354, 92))):
        V.lump(f"knL{i}", "armL", x, y, d, (10, 7.5, 9), BLACK, 0, sub=3, surface="skin"); V.lump(f"naL{i}", "armL", x + 5, y + 1, d + 5, (6.5, 5.2, 5.5), NAIL, 0, sub=2, surface="shell")
    for i, (x, y, d) in enumerate(((392, 266, 42), (405, 271, 46), (418, 274, 46), (431, 272, 42))):
        V.lump(f"knR{i}", "armR", x, y, d, (7.5, 9, 9), BLACK, 0, sub=3, surface="skin"); V.lump(f"naR{i}", "armR", x, y + 5, d + 5, (5.6, 5, 5.5), NAIL, 0, sub=2, surface="shell")
    V.lump("thumbR", "armR", 389, 246, 44, (9, 14, 9), BLACK, 14, sub=3, surface="skin"); V.lump("thumbn", "armR", 387, 240, 50, (6.5, 8, 5), REDC, 14, sub=2, surface="shell")
    F = lambda n, bone, L, c, f=0.9: V.leaf(n, bone, L, c, f, seg=12, surface="shell")
    for i, (bone, L) in enumerate((("armL", [(122, 212, 6, 19), (120, 192, 4, 11), (118, 168, 2, 1)]), ("armL", [(98, 224, 2, 13), (90, 215, 0, 7), (82, 206, -2, 1)]), ("armL", [(96, 352, 12, 17), (86, 374, 10, 10), (77, 398, 8, 1)]), ("armR", [(430, 150, 0, 9), (438, 146, -2, 5), (447, 142, -4, 1)]), ("legL", [(222, 384, 38, 10), (218, 400, 44, 7), (217, 421, 48, 1)]), ("legR", [(316, 384, 42, 10), (317, 396, 50, 7), (318, 412, 54, 1)]), ("legR", [(346, 316, -16, 8), (349, 305, -18, 5), (351, 293, -20, 1)]), ("head", [(238, 136, 34, 9), (239, 124, 34, 6), (239, 112, 32, 1)]), ("head", [(218, 138, 30, 7), (215, 132, 30, 4), (211, 126, 30, 1)]), ("head", [(262, 140, 22, 7), (264, 133, 20, 4), (266, 126, 18, 1)]))):
        F(f"spike{i}", bone, L, BLACK)
    lamp("mask", "head", 230, 152, 46, (30, 20, 20), 0, False); V.lump("gem0", "head", 212, 163, 66, (7, 7, 7), BLACK, 0, sub=3, surface="shell"); V.lump("gem1", "head", 226, 163, 67, (7, 7, 7), BLACK, 0, sub=3, surface="shell")
    F("sting", "head", [(220, 166, 66, 9), (196, 194, 80, 8), (164, 236, 94, 6), (127, 288, 106, 0.9)], STEEL, 0.5)
    for i, s in enumerate((0.16, 0.36, 0.56, 0.76)):
        c = np.array((220, 166, 66.0)) * (1 - s) + np.array((127, 288, 106.0)) * s; u = np.array((-93, 122, 40.0)) / 160; V.roll(f"joint{i}", "head", [(*(c - u * 1.2), (9 - 8 * s) * 0.9), (*(c + u * 1.2), (9 - 8 * s) * 0.9)], STEELDK, seg=10, surface="shell")
    for t, L in (("R", [(228, 156, 62, 2.6), (240, 134, 62, 2.6), (258, 114, 56, 2.4), (282, 90, 48, 2.0), (302, 74, 42, 1.5), (319, 61, 38, 0.7)]), ("L", [(212, 156, 62, 2.6), (196, 136, 62, 2.4), (176, 110, 58, 2.2), (156, 88, 52, 1.8), (144, 76, 48, 1.4), (133, 67, 44, 0.7)])):
        A = np.array(L, float); W = np.concatenate([spline(A[:, :3], n=31), spline([(r, 0, 0) for r in A[:, 3]], n=31)[:, :1]], 1)
        for i in range(10):
            V.roll(f"feel{t}{i}", "head", [tuple(w) for w in W[i * 3:i * 3 + 4]], REDC if i % 2 else BLACK, seg=8, per=2, surface="shell")
    for t, s in (("R", 1), ("L", -1)):
        c = 264; F("wing" + t, "body", [(c + s * 20, 210, -46, 10), (c + s * 58, 236, -62, 26), (c + s * 86, 262, -76, 27), (c + s * 104, 286, -86, 6)], AMBER, 0.16); F("vein" + t, "body", [(c + s * 24, 212, -45, 3), (c + s * 64, 242, -60, 3.4), (c + s * 100, 278, -80, 1)], AMBERDK, 0.9)
    tree = V.tree("mask")
    b.build(voxel=0.0124, smooth=3, band=0.005, wband=0.05)
    hy.gaze(b, tree, eyes_at(V, tree, ((245, 151, 0.25), (214, 151, -0.25))), (12 * q, 10 * q), [(-0.95, -0.55), (-0.2, 0.35), (0.6, 0.98), (1.0, 0.8), (0.9, -0.2), (0.3, -0.95), (-0.5, -0.95)], [(None, "#FBE27A", None), (so.oval(0.34, 0.60, (-0.10, -0.12)), INK, None)], INK, brow=(0.05, 0.6), rim=1.14, line=0.5, fine=0.0100, base=0.0022)
    k.export(out)


if __name__ == "__main__":
    buzzwole(*args())
