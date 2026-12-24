# Tyrantrum (No. 697) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/tyrantrum.py -- <the export's Tyrantrum.glb> <out.glb>
# From its two pictures: a tyrant king. Half of it is head, the jaws wide open and full of teeth, a crown of orange
# blades over a small hard eye, a white beard on the under jaw; a ruff of great white spikes standing off the neck; a
# deep body on two heavy legs with bands of orange scale, two small arms, a pale belly, a long tail held high. Laid out
# in the picture's pixels on latias.py's foreshortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, hull, smoothstep, unit, outward, srgb, args, sibling

Z = sibling("zekrom"); L_, U, C, D, g, painted = Z.L_, Z.U, Z.C, Z.D, Z.g, Z.painted
RED, REDLT, REDDK, ORANGE, ORANGELT, ORANGEDK, WHITE, WHITEDK, PALE, CLAW, MOUTH, TONGUE, SEAM, INK = "#98434A", "#BC6466", "#6A2B33", "#EBA13C", "#F8C368", "#B46F1E", "#F0EFEE", "#B9B8BF", "#BFBDC0", "#3A3638", "#8E2A34", "#D9727A", "#5A242B", "#141214"
B = L_.Short(290, 540, 0.0014, 0.87); Q = B.q; at = B.at
Z.B, Z.Q, Z.at = B, Q, at


def spike(k, name, p, q, r, d, bone, colour=WHITE, e=None, flat=0.6):
    a, z = np.array(at(*p, d)), np.array(at(*q, d if e is None else e)); V, F = outward(tube([a, a + (z - a) * 0.35, z], [r * Q, r * 0.86 * Q, r * 0.03 * Q], seg=18, per=7)); m = (V - a) @ unit(*(z - a)); c = a + np.outer(m, unit(*(z - a))); o = (V - c) @ B.N; V = V - np.outer(o * (1 - flat), B.N); k.add(name, (V, F), colour, bone, fuse=False, surface="shell")


def tyrantrum(src, out):
    k = Kit(src, coat="scales"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=RED: b.add(n, s, c, bone)
    A("trunk", tube([at(224, 284, 0.0), at(276, 326, 0.0), at(330, 344, -0.01), at(384, 336, -0.03)], [66 * Q, 78 * Q, 84 * Q, 66 * Q], seg=38, per=8)); A("belly", ell(at(284, 382, 0.0), (66 * Q, 62 * Q, 62 * Q), rot=(0, 20, 0), sub=5)); A("neck", tube([at(238, 268, 0.0), at(192, 232, 0.01)], [62 * Q, 62 * Q], seg=32))
    A("tail", tube([at(388, 330, -0.03), at(436, 290, -0.06), at(472, 236, -0.075), at(508, 204, -0.08), at(548, 198, -0.08)], [64 * Q, 47 * Q, 30 * Q, 20 * Q, 4 * Q], seg=28, per=8), "tail")
    # the legs
    A("thighR", tube([at(330, 372, 0.07), at(344, 414, 0.09), at(352, 446, 0.09)], [52 * Q, 58 * Q, 46 * Q], seg=30, per=8), "legR"); A("shinR", tube([at(356, 448, 0.09), at(360, 484, 0.09), at(346, 512, 0.1)], [38 * Q, 27 * Q, 27 * Q], seg=24, per=8), "legR"); A("thighL", tube([at(240, 380, -0.06), at(224, 414, -0.065), at(234, 444, -0.065)], [42 * Q, 42 * Q, 33 * Q], seg=26, per=8), "legL"); A("shinL", tube([at(238, 440, -0.065), at(262, 470, -0.06), at(272, 490, -0.05)], [30 * Q, 23 * Q, 24 * Q], seg=22, per=8), "legL")
    for n, h, d, T in (("legR", (344, 516), 0.1, ((-62, 16, 0.03), (-30, 24, 0.055), (8, 24, 0.055))), ("legL", (268, 492), -0.05, ((-46, 14, 0.02), (-22, 22, 0.035), (8, 22, 0.035)))):
        for i, (x, y, z) in enumerate(T):
            p, e = np.array(at(*h, d)), np.array(at(h[0] + x, h[1] + y, d + z)); m = p + (e - p) * 0.55; A(f"toe{n}{i}", tube([p, m], [21 * Q, 16 * Q], seg=16), n); k.add(f"claw{n}{i}", outward(tube([m - (e - m) * 0.1, m + (e - m) * 0.5 + (0, 0, 0.006), e], [16 * Q, 13 * Q, 1.5 * Q], seg=16, per=6)), CLAW, n, fuse=False, surface="shell"); k.add(f"cuff{n}{i}", ell(m + (0, 0, 8 * Q), (15 * Q, 14 * Q, 10 * Q), sub=3), ORANGE, n, fuse=False, surface="scales")
    # the small arms
    for n, L, d, T in (("armR", [(262, 316), (252, 346), (232, 366), (218, 380)], (0.085, 0.11, 0.12, 0.125), ((-16, 14), (-4, 22), (10, 16))), ("armL", [(212, 352), (190, 372), (166, 378), (154, 386)], (0.0, 0.01, 0.02, 0.025), ((-16, 12), (-6, 20), (8, 16)))):
        A(n, tube([at(x, y, e) for (x, y), e in zip(L, d)], [22 * Q, 14 * Q, 13 * Q, 14 * Q], seg=18, per=8), n); p = np.array(at(*L[-1], d[-1]))
        for i, (x, y) in enumerate(T):
            e = np.array(at(L[-1][0] + x * 1.5, L[-1][1] + y * 1.5, d[-1] + 0.015)); k.add(f"nail{n}{i}", outward(tube([p + (e - p) * 0.2, p + (e - p) * 0.6, e], [8.5 * Q, 7 * Q, 0.8 * Q], seg=14, per=5)), CLAW, n, fuse=False, surface="shell")
    # the head: a high vault, a heavy snout, the under jaw hung open
    A("vault", ell(at(168, 222, 0.03), (74 * Q, 66 * Q, 62 * Q), rot=(0, 14, 0), sub=5), "head"); A("snout", tube([at(142, 240, 0.045), at(96, 260, 0.06), at(56, 270, 0.075), at(36, 278, 0.082)], [48 * Q, 37 * Q, 30 * Q, 25 * Q], seg=30, per=8), "head"); A("jaw", tube([at(186, 278, 0.03), at(176, 330, 0.04), at(140, 360, 0.055), at(106, 352, 0.068)], [44 * Q, 40 * Q, 33 * Q, 24 * Q], seg=28, per=8), "head", WHITE)
    A("gullet", ell(at(138, 306, -0.004), (52 * Q, 25 * Q, 40 * Q), rot=(0, 20, 0), sub=5), "head", MOUTH); b.paint(lambda P: smoothstep(-0.012, -0.02, P @ B.N), RED, on=["gullet"])
    b.add("maw", ell(at(110, 314, 0.075), (54 * Q, 34 * Q, 30 * Q), rot=(0, 24, 0)), MOUTH, "head", carve=True); k.add("tongue", ell(at(126, 330, 0.058), (32 * Q, 22 * Q, 12 * Q), rot=(0, 30, 0), sub=4), TONGUE, "head", fuse=False, surface="skin")
    # the crown, the teeth, the beard
    for i, (p, q, r, d) in enumerate((((96, 222), (72, 158), 17, 0.09), ((110, 214), (88, 134), 19, 0.1), ((122, 212), (118, 146), 18, 0.104), ((136, 214), (152, 152), 17, 0.1), ((100, 210), (98, 152), 15, 0.05), ((118, 204), (136, 158), 15, 0.05))):
        spike(k, f"crown{i}", p, q, r, d, "head", ORANGE if i % 2 == 0 else ORANGELT, d - 0.012)
    V, F = hull([at(*p) for p in ((64, 236, 0.105), (78, 222, 0.112), (150, 206, 0.112), (152, 222, 0.112), (96, 236, 0.118), (80, 226, 0.09), (146, 212, 0.08))], merge=6); k.add("brow", (V, F), ORANGE, "head", fuse=False, surface="shell")
    for i, (x, y, r, L, s, d) in enumerate(((30, 292, 7, 19, 1, 0.1), (48, 297, 7.5, 22, 1, 0.11), (70, 294, 7, 18, 1, 0.114), (90, 288, 7, 20, 1, 0.114), (90, 342, 7, 21, -1, 0.092), (108, 346, 8, 25, -1, 0.104), (128, 342, 8, 25, -1, 0.11), (146, 328, 8, 24, -1, 0.11), (156, 310, 7.5, 21, -1, 0.105))):
        a = np.array(at(x, y, d)); e = np.array(at(x + (0 if s > 0 else -4 - 6 * (i > 6)), y + s * L, d - 0.004)); k.add(f"tooth{i}", outward(tube([a - (e - a) * 0.3, a + (e - a) * 0.4, e], [r * Q, r * 0.75 * Q, 0.5 * Q], seg=12, per=5)), WHITE if s < 0 else ORANGELT, "head", fuse=False, surface="shell")
    for i, (p, q, r) in enumerate((((112, 366), (108, 392), 13), ((134, 374), (138, 408), 15), ((158, 366), (170, 398), 15), ((180, 344), (202, 370), 15), ((194, 318), (222, 336), 14))):
        spike(k, f"beard{i}", p, q, r, 0.075, "head")
    # the ruff: great white spikes off the neck, near and far
    for i, (p, q, r, d, e) in enumerate((((222, 262), (250, 130), 24, 0.02, 0.01), ((238, 268), (316, 104), 32, 0.05, 0.05), ((250, 278), (358, 128), 31, 0.075, 0.085), ((252, 292), (376, 204), 31, 0.09, 0.11), ((244, 304), (338, 286), 28, 0.1, 0.13), ((222, 312), (258, 356), 21, 0.098, 0.115), ((234, 262), (292, 128), 28, -0.05, -0.06), ((246, 280), (346, 180), 28, -0.075, -0.1), ((226, 300), (300, 260), 25, -0.085, -0.115))):
        spike(k, f"ruff{i}", p, q, r, d, "body", WHITE if i < 6 else "#DEDDE1", e, 0.55)
    # colour
    X = lambda P: B.back(P)[0]; b.paint(lambda P: 0.6 * smoothstep(0.0, -0.12, P @ B.N), REDDK, on=["trunk", "neck", "tail", "vault", "thigh", "shin"]); b.paint(lambda P: 0.55 * np.exp(-((X(P)[:, 1] - 178) / 18) ** 2) * (X(P)[:, 0] < 230), REDLT, on=["vault"]); b.paint(lambda P: 0.45 * np.exp(-((X(P)[:, 0] - 340) / 26) ** 2 - ((X(P)[:, 1] - 396) / 24) ** 2) * (P @ B.N > 0.06), REDLT, on=["thigh"])
    b.paint(painted(B, [(214, 336), (250, 366), (282, 420), (330, 462), (270, 462), (222, 426), (206, 376)], ease=False), PALE, on=["trunk", "belly"]); b.paint(lambda P: smoothstep(424, 432, X(P)[:, 1]), PALE, on=["trunk", "belly"]); b.paint(painted(B, [(140, 232), (170, 226), (194, 250), (198, 288), (170, 292), (146, 268)], ease=False), WHITE, on=["vault", "snout", "neck"])
    under = lambda P: np.interp(X(P)[:, 0], [388, 436, 472, 508, 548], [384, 334, 268, 226, 204]) - 6; b.paint(lambda P: smoothstep(-2, 3, X(P)[:, 1] - under(P)), PALE, on=["tail"])
    for O, on in (([(294, 380), (318, 374), (330, 382), (330, 396), (312, 392), (296, 400)], "thigh"), ([(286, 414), (316, 408), (336, 414), (334, 430), (314, 424), (288, 432)], "thigh"), ([(404, 290), (424, 284), (440, 298), (428, 306), (412, 304)], "tail"), ([(436, 262), (456, 254), (468, 264), (456, 274), (442, 274)], "tail"), ([(462, 228), (480, 222), (488, 232), (474, 240)], "tail"), ([(366, 312), (384, 304), (398, 318), (384, 330)], "trunk"), ([(172, 164), (186, 162), (208, 182), (212, 208), (202, 206), (192, 186)], "vault")):
        b.paint(painted(B, O, ease=False), ORANGE, on=[on])
    spike(k, "tailA", (500, 204), (504, 146), 14, -0.075, "tail", ORANGE); spike(k, "tailB", (482, 214), (476, 172), 11, -0.07, "tail", ORANGE)
    tree = b.skin(0.0068, 4); Z.seams(k, tree, [[(206, 172), (222, 190), (226, 216)], [(184, 200), (206, 206), (216, 232)], [(338, 300), (356, 314), (360, 340)]], 0, "body", 0.0018); k.add("nostril", ell(np.array(tree.ray_cast(Vector(at(38, 264, 0.6)), Vector(-B.N))[0]), (5 * Q, 3 * Q, 3.5 * Q), sub=3), INK, "head", fuse=False)
    ob = b.build(voxel=0.0066, smooth=4, band=0.004, wband=0.035); C.share(ob, "tail", "body", 0.6); C.share(ob, "legR", "body", 0.85); C.share(ob, "legL", "body", 0.85); C.share(ob, "head", "body", 0.7)
    EYE = [(-1.0, -0.2), (-0.4, 0.35), (0.3, 0.65), (1.0, 0.8), (0.95, 0.0), (0.5, -0.8), (-0.4, -0.8)]
    def look(u, v):
        c = np.tile(srgb(INK), (len(u), 1)); q = np.hypot((u + 0.05) / 0.42, (v + 0.06) / 0.62); c[q < 1] = srgb("#F4F3F0"); c[q < 0.5] = srgb(INK); return c
    L_.eyes(b, k, B, [(at(114, 251, 0.05), B.N * s - unit(*B.E) * 0.3 + np.array([0, 0, 0.12])) for s in (1, -1)], (0.027, 0.0195), EYE, look, RED, rimwide=1.08, cut=(0.12, 0.5), shut=1.0, lw=0.24); k.export(out)


if __name__ == "__main__":
    tyrantrum(*args())
