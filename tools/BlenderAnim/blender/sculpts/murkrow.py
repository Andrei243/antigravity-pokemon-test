# Murkrow sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/murkrow.py -- <the export's Murkrow.glb> <out.glb>
# From its 3D picture, laid out in its pixels on the plane the game's front camera sees (skeledirge.py's Low): a witch who is all
# hat and broom. The hat has a real brim, tilted over the eyes, and a crown broken into three points; under it a big hooked
# beak and two sulky red-ringed eyes; a neck like a stalk out of a torn collar, a round belly, and behind it, tied on with a red band,
# the broom, a great sheaf of feathers wider than the bird. Yellow slippers for feet.
#
# murkrow(src, out, crown): crown is how high the hat's points stand; murkrowf.py builds the female with a lower one.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, outward, srgb, smoothstep, unit, args, sibling

nf = sibling("nidoranf"); Low, hy, lx, so, Z, oval, line, eyes_at = nf.Low, nf.hy, nf.lx, nf.so, nf.Z, nf.oval, nf.line, nf.eyes_at; ball = sibling("riolu").ball
NAVY, NAVYDK, NAVYLT, GOLD, GOLDDK, GOLDLT, WHITE, RED, INK = "#1F4680", "#122A54", "#3A6AAC", "#EFC650", "#BE8E2C", "#FAE394", "#F6F6F8", "#DB3A2E", "#0C1226"
q = 0.00158
BROOM = [(308, 303, 10), (339, 298, 4), (383, 304, 14), (432, 321, 0), (408, 371, 22), (417, 415, 6), (410, 437, 24), (374, 441, 40), (375, 462, 10), (333, 449, 26), (322, 312, -36), (366, 312, -48), (412, 344, -44), (400, 396, -54), (390, 428, -46), (350, 452, -34), (300, 334, -34), (396, 352, 40), (384, 398, 46), (344, 420, 48), (356, 340, 44), (318, 350, 40), (320, 432, -30)]


def add_body(b, V):
    V.lump("belly", "body", 196, 386, 0, (60, 54, 56), NAVY, 0, sub=5, fuse=True); V.flesh("rump", "body", [(210, 378, 0, 48), (230, 383, -2, 32), (247, 389, -3, 10)], NAVY); V.flesh("bust", "body", [(192, 356, 0, 44), (191, 336, 0, 24), (191, 318, 0, 12), (191, 300, 0, 10.5)], NAVY); V.flesh("stalk", "head", [(191, 308, 0, 10.5), (192, 290, 2, 11), (194, 276, 4, 16)], NAVY)
    X, Y, D = lambda P: V.pic(P)[0], lambda P: V.pic(P)[1], V.deep; b.paint(lambda P: 0.55 * smoothstep(394, 440, Y(P)), NAVYDK, on=["belly", "rump"]); b.paint(lambda P: 0.55 * smoothstep(0, -52, D(P)), NAVYDK, on=["belly", "rump", "bust"]); b.paint(lambda P: 0.6 * np.exp(-(((np.stack(V.pic(P), 1) - (190, 366)) / (28, 22)) ** 2).sum(1)) * (D(P) > 0), NAVYLT, on=["belly", "bust"])
    for i, (x, y, d) in enumerate(((153, 316, 4), (163, 308, 24), (178, 313, 38), (204, 312, 36), (217, 309, 20), (230, 312, 0), (222, 308, -24), (200, 306, -38), (176, 306, -36), (158, 310, -20))):
        V.leaf(f"ruff{i}", "body", [(191 + (x - 191) * 0.25, 338, d * 0.3, 9), (191 + (x - 191) * 0.62, 328, d * 0.75, 9.5), (x, y, d, 0.8)], (NAVY, "#274F8C")[i % 2], 0.5, seg=10)
    for s, bone, L in ((1, "wingR", [(204, 344, 36, 16), (220, 368, 46, 28), (234, 394, 40, 20), (246, 416, 26, 1)]), (-1, "wingL", [(184, 348, -40, 14), (188, 376, -50, 24), (198, 402, -46, 17), (208, 422, -38, 1)])):
        V.leaf("wing" + "LR"[s > 0], bone, L, "#224A86", 0.42, seg=16)
    for t, bone, x, d in (("R", "legR", 198, 24), ("L", "legL", 228, -22)):
        g = 498 + 0.17 * d; V.flesh("shank" + t, bone, [(x, 426, d, 10), (x, 452, d, 8.5), (x + 2, g - 14, d, 10)], GOLD, seg=16)
        for i, (dx, dd) in enumerate(((-56, 6), (-40, 30), (30, 2))):
            p = lambda u, h: (x + 2 + dx * u, g - h + 0.17 * dd * u, d + dd * u); V.flesh(f"toe{t}{i}", bone, [(*p(0.05, 12), 11), (*p(0.55, 9.5), 9.5), (*p(0.95, 8), 7.5)], GOLD, seg=14); V.leaf(f"nail{t}{i}", bone, [(*p(0.95, 9), 6.5), (*p(1.12, 7), 5.8), (*p(1.32, 1), 0.8)], WHITE, 0.85, seg=10)
    b.paint(lambda P: 0.5 * smoothstep(450, 430, Y(P)), GOLDDK, on=["shank"])


def add_broom(b, V):
    V.roll("band", "body", [(243, 388, -2, 8), (250, 389, -3, 10.5), (257, 390, -4, 10.5), (264, 390, -5, 8)], RED, seg=16); r0 = np.array((262.0, 390.0))
    V.lump("sheaf", "body", 312, 378, -8, (42, 40, 28), NAVY, 0, sub=4, surface="fur")
    for i, (x, y, d) in enumerate(BROOM):
        t = np.array((x, y), float); w = 21 if abs(d) < 30 else 18; m1, m2 = r0 + (t - r0) * 0.38, r0 + (t - r0) * 0.72; bow = (0, 10 if y > 390 else -10)
        V.leaf(f"straw{i}", "body", [(*r0, -4 + d * 0.1, 7), (*(m1 + bow), d * 0.7 - 4, w), (*(m2 + np.array(bow) * 0.5), d * 0.95 - 6, w * 0.85), (*t, d - 8, 0.9)], (NAVY, "#28528F", "#1A3C70")[i % 3], 0.6, seg=12)


def add_hat(b, V, crown):
    up = lambda L: [(x, 204 - (204 - y) * crown if y < 204 else y, d, r) for x, y, d, r in L]
    a, t = math.radians(19), 0.24; e = V.m * V.E; up_ = Z * math.cos(a) + e * math.sin(a); V.b.add("brim", outward(ball(V.at(188, 231, 2), np.array((114, 80, 9)) * V.q, e * math.cos(a) - Z * math.sin(a), up_ * math.cos(t) - V.N * math.sin(t), sub=5)), "#1C4078", "head", fuse=False, surface="fur")          # its near edge lifted off the eyes; V.lump("band_", "head", 206, 218, 4, (56, 30, 48), NAVY, 19, sub=4, fuse=True)
    for n, L in (("point0", [(208, 206, 6, 50), (222, 174, 2, 36), (240, 138, -2, 17), (250, 119, -4, 7), (253, 110, -5, 2)]), ("point1", [(226, 214, 0, 42), (256, 198, -6, 26), (281, 185, -10, 11), (299, 177, -13, 2)]), ("point2", [(172, 204, 14, 34), (161, 178, 18, 20), (157, 156, 18, 9), (155, 142, 18, 2.5)])):
        V.flesh(n, "head", up(L), NAVY, seg=24)
    X, Y, D = lambda P: V.pic(P)[0], lambda P: V.pic(P)[1], V.deep; rim = lambda P: Y(P) - (235 + (X(P) - 188) * 0.344); b.paint(lambda P: 0.55 * smoothstep(0, -44, D(P)), NAVYDK, on=["point", "band_", "skull"]); b.paint(lambda P: 0.5 * np.exp(-(((np.stack(V.pic(P), 1) - (186, 184)) / (30, 26)) ** 2).sum(1)) * (D(P) > 0), NAVYLT, on=["point", "band_"]); b.paint(lambda P: 0.5 * smoothstep(-24, -10, rim(P)), NAVYDK, on=["band_", "point"])
    V.roll("beak", "head", [(184, 281, 44, 7), (164, 273, 56, 15), (140, 270, 66, 18.5), (123, 276, 71, 17.5), (113, 290, 74, 11), (111, 304, 75, 3)], GOLD, seg=20); V.roll("ridge", "head", [(165, 240, 50, 5), (161, 252, 56, 10), (150, 262, 62, 14)], GOLD, seg=16); V.roll("lip", "head", [(158, 280, 56, 11), (184, 285, 50, 8), (202, 288, 42, 5.5), (211, 288, 36, 3)], GOLD, seg=14); V.leaf("jaw", "head", [(190, 284, 40, 7), (166, 292, 50, 9), (148, 296, 58, 7), (134, 296, 62, 1.5)], "#D6A63C", 0.7, seg=14, surface="shell")


def murkrow(src, out, crown=1.0):
    k = Kit(src, coat="fur"); b = lx.Beast(k); V = Low(b, q, 204, 498, slope=-0.30); V.lump("skull", "head", 194, 256, 6, (50, 45, 44), NAVY, 0, sub=5, fuse=True); face = b.skin(0.0068, 4); add_hat(b, V, crown); add_body(b, V); add_broom(b, V)
    b.build(voxel=0.0082, smooth=4, band=0.0045, wband=0.035)
    hy.gaze(b, face, eyes_at(V, face, ((199, 259, 0.10), (153, 252, -0.80))), (19.5 * q, 16.5 * q), [(-1.0, 0.86), (-0.3, 0.92), (0.4, 0.74), (1.0, 0.54), (0.95, -0.05), (0.52, -0.76), (-0.1, -1.0), (-0.66, -0.7), (-0.98, 0.0)], [(None, WHITE, None), (so.oval(0.58, 0.92, (0.22, 0.06)), RED, None), (so.oval(0.30, 0.56, (0.24, 0.10)), "#FFFFFF", None)], INK, brow=(0.1, 0.45), rim=1.1, line=0.3, fine=0.0085, base=0.0018)
    k.export(out)


if __name__ == "__main__":
    murkrow(*args())
