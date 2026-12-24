# Psyduck (No. 54) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/psyduck.py -- <the export's Psyduck.glb> <out.glb>
# From its two pictures: a headache with a duck round it. A stout pear of a body on one foot, the other kicked out in
# distress, both hands clapped to its head; a bill as broad as a tray and wide, empty eyes; three hairs. In the
# picture's pixels (560) on lugia.py's Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
YELLOW, YELLOWLT, YELLOWDK, BILL, BILLLT, BILLDK, WHITE, BLACK, INK = "#F0C044", "#FAE08A", "#BE8E28", "#F0E8CE", "#FAF6E8", "#C4B894", "#FAFAF8", "#26242A", "#17151A"
B = L_.Short(275, 546, 0.0018, 0.92); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def psyduck(src, out):
    k = Kit(src, coat="skin"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=YELLOW: b.add(n, s, c, bone); J = lambda n, s, bone, c, m="skin": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    # the pear, the head sunk into it
    A("belly", ell(at(296, 396, 0.0), (140 * Q, 126 * Q, 114 * Q), sub=5)); A("chest", ell(at(289, 318, 0.0), (112 * Q, 104 * Q, 92 * Q), sub=5)); A("head", ell(at(270, 212, 0.012), (101 * Q, 92 * Q, 78 * Q), sub=5), "head"); A("nape", ell(at(280, 268, 0.0), (106 * Q, 98 * Q, 82 * Q), sub=5), "head")
    A("tail", tube([at(200, 446, -0.06), at(158, 446, -0.085), at(122, 420, -0.095), at(98, 398, -0.098)], [46 * Q, 34 * Q, 18 * Q, 1.5 * Q], seg=24, per=9), "tail")
    # the bill: a tray that dips at the end
    A("bill", tube([at(258, 250, 0.1), at(232, 268, 0.155), at(208, 292, 0.196), at(192, 306, 0.212)], [40 * Q, 52 * Q, 54 * Q, 40 * Q], seg=34, per=9), "head", BILL); A("billL", tube([at(206, 262, 0.13), at(178, 288, 0.165), at(170, 308, 0.176)], [30 * Q, 36 * Q, 28 * Q], seg=26, per=8), "head", BILL); A("billR", tube([at(316, 262, 0.1), at(290, 280, 0.14), at(254, 312, 0.178)], [12 * Q, 32 * Q, 32 * Q], seg=26, per=8), "head", BILL)
    # the hands at its head
    A("armR", tube([at(388, 372, 0.02), at(414, 336, 0.044), at(408, 282, 0.064), at(388, 228, 0.072), at(380, 206, 0.07)], [38 * Q, 43 * Q, 39 * Q, 31 * Q, 25 * Q], seg=28, per=9), "armR"); A("armL", tube([at(206, 356, 0.0), at(162, 308, -0.006), at(142, 246, 0.0), at(162, 190, 0.012), at(174, 172, 0.016)], [34 * Q, 38 * Q, 34 * Q, 26 * Q, 20 * Q], seg=26, per=9), "armL")
    for t, bn, p, d, TO in (("R", "armR", (380, 208), 0.074, ((358, 194), (380, 180), (402, 178))), ("L", "armL", (172, 172), 0.018, ((164, 150), (182, 142), (196, 154)))):
        for i, (x, y) in enumerate(TO):
            A(f"tip{t}{i}", tube([at(*p, d), at((p[0] + x) / 2, (p[1] + y) / 2, d + 0.002), at(x, y, d)], [15 * Q, 11 * Q, 5 * Q], seg=16, per=7), bn)
    # the foot it stands on, the foot it kicks
    A("ankleL", tube([at(238, 496, 0.02), at(238, 520, 0.03)], [24 * Q, 19 * Q], seg=20), "legL", BILL); pad(b, B, "webb", [(210, 516), (262, 514), (286, 540), (262, 534), (244, 548), (226, 536), (190, 540)], 0.052, BILL, "legL", thick=0.03)
    for i, (x, y, d) in enumerate(((196, 538, 0.07), (238, 542, 0.092), (280, 538, 0.066))):
        A(f"toeL{i}", tube([at(238, 520, 0.036), at((238 + x) / 2, 530, (0.036 + d) / 2 + 0.006), at(x, y, d)], [18 * Q, 14 * Q, 9 * Q], seg=18, per=7), "legL", BILL)
    A("ankleR", tube([at(382, 472, 0.07), at(402, 480, 0.132)], [34 * Q, 28 * Q], seg=22), "legR"); pad(b, B, "sole", [(356, 498), (360, 462), (380, 434), (398, 428), (414, 444), (440, 446), (468, 446), (450, 474), (424, 502), (394, 520), (366, 520)], 0.164, BILL, "legR", thick=0.022, step=5.0)
    # three hairs
    for i, (e, d) in enumerate((((278, 86), 0.01), ((322, 78), 0.0), ((362, 114), -0.01))):
        m = ((299 + e[0]) / 2, (138 + e[1]) / 2); J(f"hair{i}", tube([at(299, 142, 0.0), at(*m, d), at(*e, d * 1.4)], [5 * Q, 7 * Q, 7.5 * Q], seg=16, per=7), "head", BLACK, "hair")
    X = lambda P: B.back(P)[0]; dep = lambda P: P @ N; b.paint(lambda P: 0.5 * smoothstep(0.02, -0.16, dep(P)), YELLOWDK, on=["belly", "chest", "head", "nape", "arm"]); b.paint(lambda P: 0.45 * smoothstep(440, 520, X(P)[:, 1]), YELLOWDK, on=["belly"]); b.paint(lambda P: 0.5 * np.exp(-((X(P)[:, 0] - 236) / 42) ** 2 - ((X(P)[:, 1] - 386) / 22) ** 2) * (dep(P) > 0), YELLOWLT, on=["belly"]); b.paint(lambda P: 0.55 * np.exp(-((X(P)[:, 0] - 240) / 34) ** 2 - ((X(P)[:, 1] - 156) / 12) ** 2) * (dep(P) > 0), YELLOWLT, on=["head"]); b.paint(lambda P: 0.5 * smoothstep(318, 346, X(P)[:, 1]), BILLDK, on=["bill"])
    tree = b.skin(0.0068, 4); Z = sibling("zekrom"); Z.B, Z.Q, Z.at = B, Q, at; Z.seams(k, tree, [[(222, 240), (226, 246), (224, 252)], [(250, 242), (244, 247), (244, 253)]], 0.0, "head", 0.0014)
    ob = b.build(voxel=0.0068, smooth=4, band=0.004, wband=0.036)
    for t in ("armR", "armL", "legR", "legL"):
        C.share(ob, t, "body", 0.85)
    a = np.linspace(0, 2 * math.pi, 21)[:-1]; EYE = [(math.cos(t), math.sin(t)) for t in a]
    def look(u, v):
        c = np.tile(srgb(WHITE), (len(u), 1)); c[np.hypot(u * 1.25, v) < 0.16] = srgb(INK); return c
    L_.eyes(b, k, B, [(at(302, 212, 0.02), N * 0.96 + E * 0.18), (at(202, 206, 0.02), N * 0.88 - E * 0.46)], (0.053, 0.044), EYE, look, YELLOW, rimwide=1.07, cut=(0.12, 0.5), shut=0.9, lw=0.2); k.export(out)


if __name__ == "__main__":
    psyduck(*args())
