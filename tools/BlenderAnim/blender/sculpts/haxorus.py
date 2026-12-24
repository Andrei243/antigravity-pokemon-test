# Haxorus (No. 612) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/haxorus.py -- <the export's Haxorus.glb> <out.glb>
# From its two pictures: an ochre dragon in plates. A helmeted head on a long thick neck, a dark face, and out of its jaws
# two great axe blades, red outside and dark within, that stand well over its head; dark breast and belly under a pointed
# collar; a broad bent haunch each side over dark shins and three red claws; banded arms; a tail that sweeps up to a dark
# point. Laid out in the picture's pixels on lugia.py's Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, slab, smoothstep, unit, outward, srgb, args, sibling

Z = sibling("zekrom"); L_, U, C, D, g, painted = Z.L_, Z.U, Z.C, Z.D, Z.g, Z.painted
OCHRE, LIGHT, DEEP, SLATE, SLATEDK, RED, SEAM, INK = "#C9AE2C", "#E0C94C", "#94801F", "#5A5654", "#3C3A3B", "#C02C34", "#6A5A18", "#141214"
B = U.Board(268, 540, 0.0014, 0.0); Q = B.q; at = B.at
Z.B, Z.Q, Z.at = B, Q, at


def axe(k, name, P, d, bone):
    """An axe blade of the jaw: a curved plate, dark along its inner edge and red along its outer, from pairs of places."""
    O = np.array(C.spline([(*p, 0) for p, _ in P], per=8))[:, :2]; I = np.array(C.spline([(*q, 0) for _, q in P], per=8))[:, :2]; n = len(O)
    f = d if callable(d) else (lambda t: d)
    for nm, a, b_, c, th in (("red", 0.0, 0.62, RED, 0.02), ("dark", 0.5, 1.0, SLATE, 0.026)):
        V, F = [], []
        for i in range(n):
            t = i / (n - 1); w = th * (0.35 + 0.65 * math.sin(math.pi * min(1, max(0, 0.04 + 0.92 * t)))); u, v = O[i] + (I[i] - O[i]) * a, O[i] + (I[i] - O[i]) * b_; m = (u + v) / 2; dd = f(t); e = w * (0.16 if nm == "red" else 0.5)
            V += [at(*u, dd + e / 2), at(*m, dd + w / 2), at(*v, dd + w / 2), at(*v, dd - w / 2), at(*m, dd - w / 2), at(*u, dd - e / 2)]
        for i in range(n - 1):
            F += [[i * 6 + j, i * 6 + (j + 1) % 6, i * 6 + 6 + (j + 1) % 6, i * 6 + 6 + j] for j in range(6)]
        F += [list(range(5, -1, -1)), list(range(6 * n - 6, 6 * n))]; k.add(name + nm, outward((np.array(V), F)), c, bone, fuse=False, surface="shell")


def haxorus(src, out):
    k = Kit(src, coat="scales"); b = g.Bird(k); A = lambda n, s, bone="body", c=OCHRE: b.add(n, s, c, bone)
    A("belly", tube([at(318, 400, 0.02), at(296, 362, 0.03), at(272, 310, 0.03), at(258, 262, 0.02)], [62 * Q, 70 * Q, 52 * Q, 50 * Q], seg=34, per=8)); A("neck", tube([at(262, 258, 0.0), at(250, 212, 0.0), at(228, 166, 0.01), at(196, 138, 0.03)], [55 * Q, 48 * Q, 41 * Q, 33 * Q], seg=30, per=8)); A("rump", ell(at(352, 392, -0.03), (72 * Q, 74 * Q, 60 * Q), sub=5))
    # the head: a helmet with a brow, the dark beaked face below it
    A("skull", ell(at(158, 134, 0.04), (44 * Q, 36 * Q, 29 * Q), rot=(0, -8, 0), sub=5)); A("face", tube([at(154, 152, 0.048), at(140, 172, 0.06), at(130, 192, 0.07)], [27 * Q, 21 * Q, 9 * Q], seg=24, per=8), c=SLATE); A("jaw", tube([at(168, 164, 0.04), at(156, 186, 0.052), at(146, 206, 0.06)], [20 * Q, 14 * Q, 7 * Q], seg=20, per=6), c=SLATE)
    A("brow", tube([at(196, 128, 0.075), at(168, 130, 0.082), at(142, 146, 0.075), at(128, 152, 0.062)], [9 * Q, 11 * Q, 9.5 * Q, 4 * Q], seg=16, per=8)); A("point", tube([at(142, 122, 0.045), at(126, 142, 0.052), at(118, 166, 0.056)], [19 * Q, 13 * Q, 3 * Q], seg=18, per=6))
    # the haunches, the shins, the feet and their claws
    for t, L, R, S, W, T in (("R", [(334, 344), (374, 388), (400, 428)], [44, 62, 36], [(402, 420), (396, 458), (412, 484)], 0.075, (((398, 492), (372, 522)), ((414, 494), (416, 538)), ((428, 488), (450, 528)))),
                             ("L", [(232, 346), (190, 378), (176, 412)], [40, 44, 27], [(172, 408), (198, 440), (196, 462)], -0.02, (((184, 466), (134, 498)), ((190, 470), (150, 514)), ((214, 462), (240, 496))))):
        A("haunch" + t, tube([at(x, y, W * (0.6 + 0.2 * i)) for i, (x, y) in enumerate(L)], [r * Q for r in R], seg=28, per=8), "leg" + t); A("shin" + t, tube([at(x, y, W) for x, y in S], [27 * Q, 16 * Q, 21 * Q], seg=20, per=8), "leg" + t, SLATE)
        for i, (p, q) in enumerate(T):
            d = W + (0.03, 0.045, 0.012)[i]; a, e = np.array(at(*p, W + 0.01)), np.array(at(*q, d)); m = a + (e - a) * 0.5; A(f"toe{t}{i}", tube([a, a + (e - a) * 0.3 + (0, 0, 0.006), m], [15 * Q, 12.5 * Q, 9 * Q], seg=14, per=5), "leg" + t, SLATE)
            k.add(f"claw{t}{i}", outward(tube([m - (e - m) * 0.2, m + (e - m) * 0.45 + (0, 0, 0.003), e], [9.5 * Q, 7.5 * Q, 0.8 * Q], seg=14, per=5)), RED, "leg" + t, fuse=False, surface="shell")
    # the arms, banded, with red claws
    for t, L, d, T in (("R", [(302, 238), (344, 268), (346, 296), (312, 322)], (0.075, 0.1, 0.115, 0.125), ((284, 322), (282, 340), (300, 350))), ("L", [(212, 232), (196, 262), (166, 300), (140, 322)], (0.03, 0.04, 0.06, 0.075), ((130, 354), (146, 366), (156, 352)))):
        P = [at(x, y, e) for (x, y), e in zip(L, d)]; A("arm" + t, tube(P, [31 * Q, 20 * Q, 20 * Q, 20 * Q], seg=22, per=8), "arm" + t); h = np.array(P[-1])
        for i, (x, y) in enumerate(T):
            e = np.array(at(x, y, d[-1] + 0.02)); k.add(f"nail{t}{i}", outward(tube([h + (e - h) * 0.3, h + (e - h) * 0.66, e], [8.5 * Q, 7 * Q, 0.8 * Q], seg=12, per=5)), RED, "arm" + t, fuse=False, surface="shell")
    # the tail, sweeping up to its dark point
    T_ = [(372, 384, -0.05), (424, 348, -0.08), (452, 292, -0.09), (460, 236, -0.09), (468, 176, -0.085)]; A("tail", tube([at(*p) for p in T_], [58 * Q, 44 * Q, 30 * Q, 17 * Q, 1.5 * Q], seg=26, per=8), "tail")
    # plates on the back
    for i, (p, q, r, d) in enumerate((((222, 142), (240, 78), 24, -0.012), ((250, 180), (280, 108), 25, -0.03), ((296, 234), (356, 258), 26, 0.0), ((282, 212), (334, 176), 22, -0.05))):
        a, e = np.array(at(*p, d)), np.array(at(*q, d - 0.01)); A(f"plate{i}", tube([a, a + (e - a) * 0.5, e], [r * Q, r * 0.62 * Q, 1.2 * Q], seg=16, per=6))
    X = lambda P: B.back(P)[0]
    b.paint(lambda P: 0.6 * smoothstep(0.02, -0.12, P @ B.N) + 0.35 * smoothstep(370, 470, X(P)[:, 1]), DEEP, on=["belly", "neck", "rump", "skull", "haunch", "tail", "plate", "arm"]); b.paint(lambda P: 0.6 * np.exp(-((X(P)[:, 0] - 170) / 40) ** 2 - ((X(P)[:, 1] - 116) / 22) ** 2), LIGHT, on=["skull", "neck"])
    b.paint(painted(B, [(208, 238), (238, 262), (270, 246), (286, 280), (270, 312), (290, 382), (250, 334), (216, 344), (224, 306), (208, 280)], ease=False), SLATE, on=["belly", "neck"])
    b.paint(lambda P: smoothstep(236, 222, X(P)[:, 1]), SLATE, on=["tail"]); b.paint(painted(B, [(296, 344), (322, 344), (380, 390), (440, 430), (430, 470), (384, 470), (346, 408)], ease=False), SLATE, on=["haunchR"])
    b.paint(painted(B, [(128, 152), (156, 146), (180, 148), (182, 178), (134, 200), (122, 170)]), SLATE, on=["skull"])
    tree = b.skin(0.0068, 4); Z.seams(k, tree, [[(196, 116), (212, 140), (208, 170), (196, 186)], [(222, 134), (236, 164), (226, 204), (208, 226)], [(208, 236), (238, 262), (270, 244), (276, 206)], [(236, 336), (262, 348), (284, 380)], [(270, 432), (300, 420), (320, 400)], [(218, 288), (244, 298), (270, 290)]], 0, "body", 0.0021)
    Z.seams(k, tree, [[(332, 252), (346, 262), (360, 262)], [(326, 300), (338, 288), (360, 296)]], 0, "armR", 0.0019); Z.seams(k, tree, [[(184, 250), (196, 256), (210, 268)], [(152, 296), (164, 304), (176, 318)]], 0, "armL", 0.0019); Z.seams(k, tree, [[(398, 326), (420, 350), (446, 374)], [(424, 286), (446, 300), (478, 300)], [(440, 244), (456, 252), (474, 250)]], 0, "tail", 0.0021)
    # the axes, the near one before the cheek and the far one beyond the beak
    axe(k, "axeR", [((214, 60), (212, 64)), ((226, 116), (196, 118)), ((220, 176), (176, 164)), ((192, 222), (160, 200)), ((148, 254), (150, 246))], lambda t: 0.105 - 0.01 * t, "head")
    axe(k, "axeL", [((146, 58), (144, 64)), ((104, 112), (122, 124)), ((86, 168), (120, 160)), ((90, 214), (124, 184)), ((112, 246), (114, 236))], lambda t: 0.03 + 0.01 * t, "head"); k.add("hinge", outward(tube([at(162, 158, 0.055), at(180, 150, 0.105)], [13 * Q, 15 * Q], seg=18)), SLATE, "head", fuse=False, surface="shell")
    ob = b.build(voxel=0.0066, smooth=4, band=0.004, wband=0.035); C.share(ob, "tail", "body", 0.6); C.share(ob, "armR", "body", 0.8); C.share(ob, "armL", "body", 0.8)
    EYE = [(-1.0, -0.45), (-0.4, 0.05), (0.3, 0.45), (1.0, 0.85), (0.95, 0.0), (0.5, -0.65), (-0.4, -0.8)]
    def look(u, v):
        c = np.tile(srgb("#F4F1EE"), (len(u), 1)); q = np.hypot((u - 0.02) / 0.62, (v + 0.12) / 0.8); c[q < 1] = srgb("#C22A30"); c[q < 0.42] = srgb(INK); return c
    L_.eyes(b, k, B, [(at(149, 157, 0.05), B.N * s - B.E * 0.42 + np.array([0, 0, 0.02])) for s in (1, -1)], (0.021, 0.0155), EYE, look, SLATE, rimwide=1.24, cut=(0.12, 0.5), shut=1.0, lw=0.24); k.export(out)


if __name__ == "__main__":
    haxorus(*args())
