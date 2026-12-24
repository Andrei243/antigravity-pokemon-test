# Cinderace (No. 815) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/cinderace.py -- <the export's Cinderace.glb> <out.glb>
# From its two pictures: a striker at the top of a kick. One long thin leg under it and the other thrown up sole first,
# red shorts with gold cuffs, navy socks with gold studs; arms crossed for balance, a small fierce head with a gold brow
# under two great white ears and a flame of a forelock. The pictures face right and are mirrored (M). On lugia.py's Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, hull, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, painted = L_.U, L_.C, L_.D, L_.g, L_.painted; squash = sibling("hydreigon").squash
WHITE, SHADE, SHADEDK, RED, REDLT, REDDK, GOLD, GOLDDK, NAVY, NAVYLT, NAVYDK, MOUTH, INK = "#F0F0F2", "#C6C8D2", "#9EA2B0", "#CC4428", "#E66C48", "#8E2A1C", "#F2C840", "#C0922A", "#26406E", "#40609A", "#182A4C", "#D8685C", "#1A1C24"
B = U.Board(280, 552, 0.0014, 0.0); Q = B.q; at = lambda X, Y, d=0.0: B.at(560 - X, Y, d); E, N, UP = B.E, B.N, np.array([0, 0, 1.0])


def lock(k, name, L, R, d, bone, colour=WHITE, shade=SHADE, flat=0.6, surface="fur"):
    sibling("hydreigon").B = B; P = [at(x, y, e) for (x, y), e in zip(L, d if hasattr(d, "__len__") else [d] * len(L))]; V, F = outward(squash(tube(P, [r * Q for r in R], seg=20, per=8), P, flat)); S = np.array(C.spline(P, per=16)); i = np.argmin(((V[:, None] - S[None]) ** 2).sum(2), 1); o = V - S[i]; o = o / np.maximum(1e-9, np.linalg.norm(o, axis=1))[:, None]; c = srgb(colour) + (srgb(shade) - srgb(colour)) * smoothstep(0.2, -0.9, o @ unit(*(N * 0.5 + UP * 0.8)))[:, None]; k.bird.add(name, (V, F), None, bone, tint=c, fuse=False, surface=surface)


def cinderace(src, out):
    k = Kit(src, coat="fur"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=WHITE: b.add(n, s, c, bone)
    # the trunk: white above, a navy belt, the red shorts
    A("chest", tube([at(286, 262, 0.0), at(280, 292, 0.0), at(278, 322, 0.0)], [18 * Q, 30 * Q, 26 * Q], seg=28, per=8)); A("belt", tube([at(278, 322, 0.0), at(279, 338, 0.0)], [26 * Q, 30 * Q], seg=26), c=NAVY); A("shorts", tube([at(279, 342, 0.0), at(282, 366, 0.0)], [33 * Q, 38 * Q], seg=30), c=RED)
    # the leg that bears it
    A("thighL", tube([at(287, 376, -0.012), at(290, 404, -0.014), at(288, 430, -0.014)], [30 * Q, 23 * Q, 19 * Q], seg=24, per=8), "legL", RED); A("sockL", tube([at(287, 436, -0.014), at(278, 472, -0.013), at(268, 500, -0.01), at(266, 524, -0.008)], [15 * Q, 12.5 * Q, 14 * Q, 13.5 * Q], seg=20, per=8), "legL", NAVY); A("footL", tube([at(266, 528, -0.006), at(276, 538, 0.012)], [16 * Q, 14.5 * Q], seg=20), "legL", RED)
    for i, (x, y, d) in enumerate(((274, 543, 0.026), (286, 543, 0.02), (294, 540, 0.006))):
        A(f"toeL{i}", ell(at(x, y, d), (9 * Q, 9 * Q, 8.5 * Q)), "legL", RED)
    for i in range(9):
        a = 2 * math.pi * i / 9; ca, sa = math.cos(a), math.sin(a); lock(k, f"cuffL{i}", [(287 + 15 * ca, 428, ), (286 + 22 * ca, 438), (286 + 25 * ca, 452 + 4 * (i % 2))], [11, 10, 1], [-0.014 + 15 * Q * sa, -0.014 + 21 * Q * sa, -0.014 + 24 * Q * sa], "legL", GOLD, GOLDDK, 1.0)
    # the leg that kicks: out from the hip, back on itself, the sole to the sky
    A("thighR", tube([at(294, 362, 0.035), at(312, 370, 0.058), at(328, 374, 0.066)], [34 * Q, 28 * Q, 23 * Q], seg=26, per=8), "legR", RED); A("sockR", tube([at(330, 376, 0.068), at(360, 382, 0.076), at(388, 388, 0.082), at(396, 366, 0.092), at(384, 334, 0.104)], [15 * Q, 15 * Q, 18 * Q, 25 * Q, 28 * Q], seg=26, per=8), "legR", NAVY); A("footR", tube([at(374, 306, 0.112), at(367, 288, 0.115), at(362, 276, 0.116)], [31 * Q, 34 * Q, 27 * Q], seg=28, per=8), "legR", RED)
    for i, (x, y) in enumerate(((346, 276), (360, 268), (376, 272))):
        A(f"toeR{i}", ell(at(x, y, 0.122), (14 * Q, 15 * Q, 14 * Q)), "legR", RED)
    ax = unit(*(np.array(at(340, 377, 0.07)) - np.array(at(316, 371, 0.06)))); u = unit(*np.cross(ax, UP)); w = np.cross(ax, u)
    for i in range(10):
        a = 2 * math.pi * i / 10; v = u * math.cos(a) + w * math.sin(a); p = np.array(at(324, 373, 0.065)); L = [p + v * 17 * Q - ax * 5 * Q, p + v * 25 * Q + ax * 5 * Q, p + v * (29 + 3 * (i % 2)) * Q + ax * 21 * Q]; V, F = outward(tube(L, [12 * Q, 12 * Q, 1 * Q], seg=16, per=6)); b.add(f"cuffR{i}", (V, F), GOLD if i % 2 else "#E4B638", "legR", fuse=False, surface="fur")
    for i, (x, y, rx, rz) in enumerate(((372, 344, 7, 8), (392, 338, 7, 8), (391, 374, 9, 13))):
        k.add(f"stud{i}", ell(at(x, y, (0.142, 0.138, 0.112)[i]), (rx * Q, 5 * Q, rz * Q), rot=(0, 0, 31), sub=4), GOLD, "legR", fuse=False, surface="plastic")
    # the arms: the near one across the breast, the far one thrown back
    A("armR", tube([at(302, 284, 0.03), at(306, 310, 0.055), at(286, 318, 0.072), at(256, 296, 0.08), at(240, 284, 0.08)], [16 * Q, 15.5 * Q, 14 * Q, 12.5 * Q, 15 * Q], seg=20, per=8), "armR"); A("armL", tube([at(264, 282, -0.025), at(236, 262, -0.035), at(200, 244, -0.04), at(166, 236, -0.042)], [15 * Q, 13 * Q, 11.5 * Q, 14 * Q], seg=20, per=8), "armL")
    for i, (x, y, d, bn) in enumerate(((232, 278, 0.086, "armR"), (230, 288, 0.09, "armR"), (236, 294, 0.092, "armR"), (156, 232, -0.036, "armL"), (156, 240, -0.032, "armL"))):
        A(f"finger{i}", ell(at(x, y, d), (7 * Q, 7 * Q, 6 * Q)), bn)
    # the head: small, wide at the cheeks, the brow and the forelock
    A("skull", ell(at(284, 220, 0.012), (44 * Q, 38 * Q, 38 * Q), sub=5), "head"); A("muzzle", ell(at(300, 238, 0.036), (21 * Q, 19 * Q, 15 * Q), sub=4), "head")
    ER = (("earA", [(246, 206), (212, 172), (192, 122), (187, 74)], [18, 30, 24, 1], 0.004), ("earB", [(302, 194), (322, 150), (308, 104), (256, 64)], [17, 27, 24, 1], -0.018))
    for i, (n, L, R, d) in enumerate(ER):
        lock(k, n, L, R, d, "head", WHITE, SHADE, 0.45); I = L[:3]; lock(k, n + "in", [(L[0][0] + (6 if i == 0 else 8), L[0][1] - 8), ((L[0][0] + L[1][0] * 2) / 3 + (6 if i == 0 else 0), (L[0][1] + L[1][1] * 2) / 3), (L[1][0] + (0 if i == 0 else 2), L[1][1] - 14)], [4, 9, 1], d + 0.0145 * 1.0, "head", GOLD, GOLDDK, 0.6, "skin")
    lock(k, "flame", [(288, 214), (288, 184), (262, 154), (242, 118)], [13, 23, 17, 1], [0.05, 0.05, 0.036, 0.03], "head", RED, REDDK, 0.75)
    for i, (L, R, d) in enumerate((([(252, 216), (228, 210), (204, 208)], [15, 12, 1], 0.03), ([(254, 230), (232, 230), (212, 236)], [15, 12, 1], 0.036), ([(258, 242), (240, 250), (224, 262)], [13, 10, 1], 0.036), ([(314, 212), (330, 206), (342, 196)], [13, 10, 1], -0.004), ([(316, 226), (334, 224), (348, 222)], [13, 10, 1], -0.002), ([(314, 238), (330, 242), (342, 246)], [12, 9, 1], 0.0), ([(250, 206), (232, 196), (216, 188)], [13, 10, 1], 0.014))):
        lock(k, f"cheek{i}", L, R, d, "head")
    f = unit(*(N * 0.9 - E * 0.42)); V = lambda P: hull([np.array(at(*p)) for p in P], merge=5); k.add("brow", V([(294, 226, 0.078), (292, 214, 0.076), (264, 205, 0.056), (256, 196, 0.05), (290, 208, 0.072), (319, 197, 0.04), (322, 204, 0.04), (294, 223, 0.082)]), GOLD, "head", fuse=False, surface="shell"); k.add("gem", hull([np.array(at(*p)) for p in ((291, 214, 0.076), (285, 198, 0.073), (290, 180, 0.072), (296, 198, 0.071), (291, 198, 0.081))], merge=4), GOLD, "head", fuse=False, surface="shell")
    # the collar, the tail
    for i, (L, R, d) in enumerate((([(290, 262), (276, 270), (262, 276)], [12, 11, 1], 0.03), ([(296, 262), (300, 276), (300, 290)], [12, 11, 1], 0.036), ([(300, 260), (316, 268), (328, 280)], [11, 10, 1], 0.016), ([(282, 262), (262, 262), (246, 268)], [11, 9, 1], -0.01), ([(298, 260), (316, 260), (330, 264)], [10, 8, 1], -0.018))):
        lock(k, f"collar{i}", L, R, d, "body", NAVY, NAVYDK, 0.6, "cloth")
    for i, (L, R) in enumerate((([(256, 330), (240, 316), (228, 300)], [13, 12, 1]), ([(256, 336), (236, 330), (220, 322)], [13, 12, 1]), ([(258, 342), (240, 344), (226, 346)], [11, 9, 1]))):
        lock(k, f"tail{i}", L, R, -0.022 + 0.004 * i, "tail")
    X = lambda P: np.stack([560 - B.back(P)[0][:, 0], B.back(P)[0][:, 1]], 1); b.paint(lambda P: 0.65 * smoothstep(0.0, -0.06, P @ N), SHADEDK, on=["chest", "arm", "skull"]); b.paint(lambda P: 0.55 * smoothstep(0.0, -0.06, P @ N), REDDK, on=["shorts", "thigh"]); b.paint(lambda P: 0.55 * np.exp(-((X(P)[:, 0] - 278) / 16) ** 2 - ((X(P)[:, 1] - 354) / 9) ** 2) * (P @ N > 0), REDLT, on=["shorts", "thighR"]); b.paint(lambda P: 0.5 * np.exp(-((X(P)[:, 0] - 372) / 10) ** 2) * (X(P)[:, 1] < 366), NAVYLT, on=["sockR"])
    b.paint(lambda P: smoothstep(8.5, 7, np.abs(X(P)[:, 1] - 331)), NAVY, on=["chest", "belt", "shorts"])
    b.paint(lambda P: smoothstep(1.1, 0.9, np.hypot((X(P)[:, 0] - 268) / 16, (X(P)[:, 1] - 358 + 0.1 * (X(P)[:, 0] - 268)) / 5.5)) * (P @ N > 0), GOLD, on=["shorts", "thighR"])
    b.paint(lambda P: smoothstep(1.1, 0.9, np.hypot((X(P)[:, 0] - 303) / 9, (X(P)[:, 1] - 249) / 6)) * (P @ N > 0.02), MOUTH, on=["muzzle", "skull"]); k.add("nose", ell(at(306, 236, 0.056), (4 * Q, 4 * Q, 3 * Q), sub=3), "#8A6A70", "head", fuse=False)
    ob = b.build(voxel=0.0054, smooth=4, band=0.004, wband=0.03)
    for t in ("armR", "armL", "legR", "legL"):
        C.share(ob, t, "body", 0.85)
    VV, FF, _ = k.surfaces[k.name]; tree = BVHTree.FromPolygons(VV.tolist(), FF); where = []
    for p, d in ((at(271, 230, 0.012), N * 0.98 + E * 0.05 + UP * 0.02), (at(307, 227, 0.02), N * 0.55 - E * 0.8 + UP * 0.05)):
        d = unit(*d); where.append((np.array(tree.ray_cast(Vector(np.array(p) + d * 0.3), Vector(-d))[0]), d))
    EYE = [(-1.0, -0.35), (-0.6, 0.15), (0.2, 0.6), (1.0, 0.95), (0.95, 0.0), (0.5, -0.75), (-0.4, -0.85)]
    def look(u, v):
        c = np.tile(srgb("#F6F4F2"), (len(u), 1)); q = np.hypot((u - 0.0) / 0.5, (v + 0.06) / 0.78); c[q < 1] = srgb("#D8482C"); c[q < 0.44] = srgb(INK); c[np.hypot((u + 0.14) / 0.1, (v - 0.26) / 0.14) < 1] = 1.0; return c
    D.eyes5(b, k.name, where, (0.0255, 0.0245), EYE, look, WHITE, NAVYDK, rim=NAVYDK, rimwide=1.14, cut=(0.12, 0.5), shut=1.0, lw=0.24); k.export(out)


if __name__ == "__main__":
    cinderace(*args())
