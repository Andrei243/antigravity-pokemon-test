# Simisear (No. 514) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/simisear.py -- <the export's Simisear.glb> <out.glb>
# From its two pictures: a monkey with its hair on fire and no hurry about it. Flames curling off a round red head, a roll of
# hair over the brow, ears lined with gold, two cushions of white wool at its throat, and a tail like the smoke of the
# whole business. In the picture's pixels (560) on latias.py's shortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
RED, REDLT, REDDK, CREAM, CREAMDK, GOLD, WHITE, WHITEDK, INK = "#D8525C", "#F08A8C", "#963040", "#F6D080", "#C49C4E", "#F0A030", "#F8F8F8", "#CDCFDA", "#17131A"
B = L_.Short(265, 548, 0.00186, 0.88); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def soft(P, n=2):
    """An outline with its corners rounded off."""
    P = [np.array(p, float) for p in P]
    for _ in range(n): P = [q for a, c in zip(P, P[1:] + P[:1]) for q in (a * 0.75 + c * 0.25, a * 0.25 + c * 0.75)]
    return [tuple(p) for p in P]


def simisear(src, out):
    k = Kit(src, coat="fur"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=RED: b.add(n, s, c, bone); T = lambda L, R, sg=28: tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=9); J = lambda n, s, bone, c, m="skin": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    A("belly", ell(at(268, 390, 0.0), (86 * Q, 76 * Q, 76 * Q), sub=5)); A("chest", T([(268, 296, 0.0), (270, 350, 0.0)], [46, 62], 34)); A("head", ell(at(260, 206, 0.0), (102 * Q, 84 * Q, 82 * Q), sub=5), "head"); A("muzzle", ell(at(256, 244, 0.026), (87 * Q, 69 * Q, 47 * Q), sub=5), "head", CREAM)
    # the fire on its head, a roll of hair over the brow
    for i, (L, R) in enumerate((([(262, 156, -0.02), (276, 122, -0.02), (268, 98, -0.02), (274, 84, -0.02), (298, 76, -0.02)], [50, 38, 23, 14, 1]), ([(206, 172, 0.0), (196, 144, 0.0), (210, 122, 0.0), (214, 110, 0.0), (204, 98, 0.0)], [40, 29, 16, 10, 1]), ([(326, 176, 0.0), (350, 158, 0.0), (368, 142, 0.0), (370, 122, 0.0)], [44, 28, 13, 1]), ([(300, 144, -0.04), (324, 124, -0.05), (330, 104, -0.05)], [40, 22, 1]), ([(232, 146, -0.05), (232, 120, -0.06), (246, 100, -0.06)], [38, 22, 1]), ([(280, 190, -0.10), (290, 156, -0.15), (300, 122, -0.15)], [50, 30, 1]), ([(228, 210, -0.10), (220, 170, -0.14), (222, 138, -0.14)], [44, 26, 1]))):
        J(f"flame{i}", T(L, R, 28), "head", RED, "fur")
    a = np.linspace(-0.6, 2 * math.pi * 1.45, 34); r = np.linspace(34, 5, 34); J("roll", tube([np.array(at(254 + q * math.cos(t), 164 - q * math.sin(t), 0.142 + 0.010 * i / 33)) for i, (q, t) in enumerate(zip(r, a))], np.linspace(17, 6, 34) * Q, seg=22, per=2), "head", RED, "fur"); A("rollb", ell(at(254, 166, 0.080), (46 * Q, 40 * Q, 42 * Q), sub=4), "head")
    pad(b, B, "earL", soft([(184, 220), (176, 196), (150, 174), (112, 162), (82, 166), (72, 188), (84, 216), (116, 242), (152, 252), (182, 246)]), -0.012, RED, "earL", thick=0.038, fields=[(soft([(180, 224), (166, 200), (148, 186), (120, 176), (100, 176), (112, 192), (108, 206), (128, 228), (156, 238), (178, 238)]), GOLD)]); pad(b, B, "earR", soft([(344, 216), (366, 186), (402, 164), (444, 158), (472, 164), (480, 184), (468, 212), (436, 240), (396, 252), (354, 248)]), -0.012, RED, "earR", thick=0.038, fields=[(soft([(358, 222), (374, 200), (396, 184), (424, 176), (446, 178), (434, 192), (438, 208), (420, 226), (392, 236), (360, 238)]), GOLD)])
    # wool
    for i, (x, y, z, r) in enumerate(((206, 294, 0.05, 28), (190, 302, 0.035, 24), (222, 306, 0.06, 25), (200, 316, 0.05, 23), (330, 292, 0.05, 30), (354, 294, 0.035, 25), (310, 302, 0.06, 27), (338, 314, 0.05, 25), (358, 306, 0.02, 20), (182, 296, 0.0, 22), (360, 290, -0.01, 24), (300, 288, -0.05, 30), (240, 288, -0.055, 30), (208, 290, -0.035, 28), (332, 288, -0.04, 28), (270, 288, -0.065, 28))):
        J(f"wool{i}", ell(at(x, y, z), (r * Q,) * 3, sub=4), "body", WHITE if i < 9 else WHITEDK, "fur")
    # arms, limp hands
    for t, L, FG in (("L", [(196, 326, 0.0), (172, 344, 0.02), (146, 330, 0.05), (112, 332, 0.075), (76, 334, 0.085)], ((52, 352), (68, 370), (90, 378), (112, 382), (140, 370))), ("R", [(342, 326, 0.0), (368, 346, 0.02), (396, 326, 0.05), (430, 320, 0.075), (466, 316, 0.085)], ((492, 330), (478, 350), (452, 360), (426, 366), (398, 352)))):
        A("arm" + t, T(L, [21, 19, 25, 27, 19], 26), "arm" + t); X0 = [L[4], L[4], L[3], L[3], L[2]]
        for i, (x, y) in enumerate(FG):
            q = X0[i]; w = (q[0] * 0.55 + x * 0.45, q[1] * 0.7 + y * 0.3 + 2, 0.115); J(f"finger{t}{i}", T([w, ((w[0] + x) / 2, (w[1] + y) / 2, 0.12), (x, y - 5, 0.112)], [9, 10.5, 9.5], 18), "arm" + t, CREAM)
    for t, L, fx, d in (("L", [(224, 440, 0.0), (194, 474, 0.01), (214, 510, 0.0)], 200, 0.02), ("R", [(312, 440, 0.0), (342, 470, 0.01), (336, 510, 0.0)], 346, 0.02)):
        A("leg" + t, T(L, [40, 30, 26], 28), "leg" + t); J("foot" + t, ell(at(fx, 528, d + 0.02), (45 * Q, 44 * Q, 21 * Q), sub=4), "leg" + t, CREAM); [J(f"toe{t}{i}", ell(at(fx + 26 * i, 532, d + 0.092 - 0.012 * abs(i)), (16 * Q, 18 * Q, 15 * Q), sub=4), "leg" + t, CREAM) for i in (-1, 0, 1)]
    A("tail", T([(290, 450, -0.075), (346, 472, -0.12), (408, 454, -0.14), (458, 402, -0.14), (482, 350, -0.13), (470, 306, -0.12), (472, 276, -0.115), (490, 246, -0.11)], [30, 50, 56, 48, 38, 23, 13, 1], 34), "tail"); a = np.linspace(0, 2 * math.pi * 1.3, 26); J("smoke", tube([np.array(at(428 + q * math.cos(t), 432 + q * math.sin(t), -0.045 + 0.0004 * i)) for i, (q, t) in enumerate(zip(np.linspace(34, 6, 26), a))], np.linspace(15, 6, 26) * Q, seg=20, per=2), "tail", REDDK, "fur")
    X = lambda P: B.back(P)[0]; dep = lambda P: P @ N; poly = lambda O, front=0.0, soft=1.3: (lambda P: smoothstep(soft, -soft, U.apart(X(P), O)) * (P @ N > front))
    zz = lambda P: 392 + 13 * np.abs(((X(P)[:, 0] - 268) / 34 + 0.5) % 1 * 2 - 1); b.paint(lambda P: smoothstep(1.4, -1.4, X(P)[:, 1] - zz(P)), CREAM, on=["belly", "chest"]); b.paint(lambda P: 0.45 * smoothstep(0.02, -0.12, dep(P)), REDDK, on=["head", "flame", "leg", "arm"]); b.paint(lambda P: 0.35 * smoothstep(0.02, -0.12, dep(P)), CREAMDK, on=["chest"]); b.paint(lambda P: 0.55, REDDK, on=["tail"]); b.paint(lambda P: 0.5 * smoothstep(150, 90, X(P)[:, 1]), REDLT, on=["flame"])
    b.paint(lambda P: smoothstep(1.4, -1.4, X(P)[:, 1] - 214 - 0.0006 * (X(P)[:, 0] - 256) ** 2) * 1.0, RED, on=["muzzle", "head"])
    from mathutils import Vector
    tree = b.skin(0.007, 4); on = lambda x, y: (lambda h: 0.0 if h is None else 0.6 - (Vector(at(x, y, 0.6)) - h).length)(tree.ray_cast(Vector(at(x, y, 0.6)), Vector(-N))[0]); Z = sibling("zekrom"); Z.B, Z.Q, Z.at = B, Q, at
    J("nose", ell(at(254, 244, on(254, 244) + 0.001), (11 * Q, 6 * Q, 6.5 * Q), sub=3), "head", INK); Z.seams(k, tree, [[(196, 262), (220, 272), (240, 270), (254, 264), (272, 272), (296, 274), (322, 262)]], 0.0, "head", 0.003)
    b.build(voxel=0.0072, smooth=4, band=0.0035, wband=0.034)
    EYE = [(-0.55, 0.85), (0.1, 0.75), (0.75, 0.3), (0.85, -0.3), (0.45, -0.9), (-0.2, -1.0), (-0.7, -0.6), (-0.8, 0.2)]
    def look(u, v):
        c = np.tile(srgb(WHITE), (len(u), 1)); c[np.hypot((u + 0.08) / 0.4, (v - 0.02) / 0.55) < 1] = srgb(INK); c[np.hypot(u + 0.18, v - 0.24) < 0.14] = srgb(WHITE); return c
    L_.eyes(b, k, B, [(at(296, 222, 0.0), N * 0.96 + E * 0.22), (at(222, 222, 0.0), N * 0.96 - E * 0.24)], (0.034, 0.044), EYE, look, CREAM, rimwide=1.08, cut=(0.25, 0.3), shut=0.9, lw=0.2); k.export(out)


if __name__ == "__main__":
    simisear(*args())
