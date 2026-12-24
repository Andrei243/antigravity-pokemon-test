# Buneary (No. 427) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/buneary.py -- <the export's Buneary.glb> <out.glb>
# From its two pictures: a rabbit in the middle of a skip. A head bigger than all the rest of it, one ear stood up and the
# other rolled, each ending in a cloud of cream wool; small stiff arms held out, wool for a skirt, one foot down and the
# other kicked up behind. In the picture's pixels (560) on lugia.py's Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g = L_.U, L_.C, L_.D, L_.g
BROWN, BROWNLT, BROWNDK, CREAM, CREAMDK, PINK, NOSE, INK = "#AA6248", "#C88466", "#7E4632", "#F6E6A4", "#D2B870", "#E896A4", "#E88A98", "#1C1514"
B = L_.Short(272, 550, 0.0021, 0.95); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def buneary(src, out):
    k = Kit(src, coat="fur"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=BROWN: b.add(n, s, c, bone)
    def cloud(n, c, r, R, m, bone, squash=1.0):
        """A tuft of wool: m balls of the size R set out over a ball of the size r, on every side."""
        c = np.array(c); A(n, ell(c, (r * Q, r * Q, r * squash * Q), sub=4), bone, CREAM)
        for i in range(m):
            z = 1 - 2 * (i + 0.5) / m; a = i * 2.39996; s = math.sqrt(1 - z * z); A(f"{n}{i}", ell(c + np.array((s * math.cos(a), s * math.sin(a), z * squash)) * r * Q, (R * Q, R * Q, R * Q), sub=3), bone, CREAM)
    # the head, the ear that stands, the ear that is rolled
    A("skull", ell(at(256, 342, 0.0), (80 * Q, 72 * Q, 58 * Q), sub=5), "head"); A("cheek", ell(at(228, 362, 0.05), (48 * Q, 40 * Q, 34 * Q), sub=5), "head")
    A("ear", tube([at(244, 300, 0.0), at(241, 258, 0.0), at(246, 206, 0.0)], [25 * Q, 30 * Q, 34 * Q], seg=26, per=8), "earL"); cloud("puff", at(249, 164, 0.0), 30, 21, 13, "earL", 0.92)
    roll = tube([at(270, 318, 0.02), at(290, 292, 0.05), at(324, 288, 0.066), at(346, 312, 0.07), at(342, 346, 0.07), at(312, 366, 0.062), at(290, 352, 0.05)], [16 * Q, 31 * Q, 36 * Q, 37 * Q, 36 * Q, 30 * Q, 14 * Q], seg=32, per=10); R0 = np.array(roll[0]); m = (0.45 * smoothstep(0.02, -0.05, R0 @ N) + 0.35 * smoothstep(330, 390, B.back(R0)[0][:, 1]))[:, None]; b.add("roll", outward(roll), None, "earR", tint=srgb(BROWN) * (1 - m) + srgb(BROWNDK) * m, fuse=False, surface="fur"); cloud("puffb", at(338, 326, 0.12), 25, 17, 13, "earR", 1.05)
    # the slip of a body, the skirt of wool, the feet
    A("chest", tube([at(262, 386, 0.0), at(268, 412, 0.0), at(278, 440, 0.0)], [25 * Q, 24 * Q, 32 * Q], seg=24, per=8)); A("armL", tube([at(262, 410, 0.01), at(226, 416, 0.03), at(192, 416, 0.044)], [15 * Q, 13.5 * Q, 15.5 * Q], seg=20, per=8), "armL"); A("armR", tube([at(276, 408, 0.0), at(308, 406, 0.004), at(338, 398, 0.008)], [15 * Q, 13.5 * Q, 14.5 * Q], seg=20, per=8), "armR")
    cloud("wool", at(286, 460, 0.0), 40, 21, 22, "body", 0.72); A("legL", tube([at(290, 484, 0.02), at(293, 512, 0.026), at(292, 526, 0.034)], [26 * Q, 26 * Q, 25 * Q], seg=22, per=8), "legL", CREAM); A("legR", tube([at(312, 468, -0.03), at(344, 462, -0.05), at(362, 456, -0.056)], [24 * Q, 23 * Q, 26 * Q], seg=22, per=8), "legR", CREAM); A("scut", ell(at(286, 446, -0.1), (22 * Q, 22 * Q, 20 * Q), sub=4), "tail", CREAM)
    X = lambda P: B.back(P)[0]; b.paint(lambda P: 0.5 * smoothstep(0.0, -0.1, P @ N), BROWNDK, on=["skull", "chest"]); b.paint(lambda P: 0.45 * np.exp(-((X(P)[:, 0] - 228) / 34) ** 2 - ((X(P)[:, 1] - 302) / 11) ** 2) * (P @ N > 0), BROWNLT, on=["skull"]); b.paint(lambda P: 0.55 * smoothstep(0.2, -0.9, (P - np.array(at(286, 460, 0.0))) @ UP / (52 * Q)), CREAMDK, on=["wool"])
    from mathutils import Vector
    tree = b.skin(0.0068, 4); hit = lambda x, y: np.array(tree.ray_cast(Vector(np.array(at(x, y, 0.0)) + N * 0.6), Vector(-N))[0])
    J = lambda n, s, bone, c, m="fur": b.add(n, outward(s), c, bone, fuse=False, surface=m); J("lining", tube([hit(238, y) - N * 0.0045 for y in (290, 280, 268, 254, 240, 228, 218)], [6 * Q, 11 * Q, 14 * Q, 15 * Q, 14 * Q, 10 * Q, 4 * Q], seg=20, per=4), "earL", PINK, "skin"); J("nose", ell(hit(207, 359), (6 * Q, 4 * Q, 4.5 * Q), sub=4), "head", NOSE, "skin")
    for i, (x, y) in enumerate(((193, 314), (251, 327))):
        J(f"brow{i}", ell(hit(x, y) - N * 0.001, (6.5 * Q, 3 * Q, 5.5 * Q), sub=4), "head", CREAM)
    Z = sibling("zekrom"); Z.B, Z.Q, Z.at = B, Q, at; Z.seams(k, tree, [[(207, 362), (207, 378), (212, 390), (226, 396)], [(207, 378), (200, 386), (194, 386)]], 0.0, "head", 0.0013); Z.seams(k, tree, [[(284, 516), (283, 536)], [(300, 516), (301, 536)]], 0.0, "legL", 0.0012)
    ob = b.build(voxel=0.0068, smooth=4, band=0.004, wband=0.036)
    for t in ("armL", "armR", "legL", "legR"):
        C.share(ob, t, "body", 0.85)
    a = np.linspace(0, 2 * math.pi, 17)[:-1]; EYE = [(math.cos(t), math.sin(t)) for t in a]
    def look(u, v):
        c = np.tile(srgb(INK), (len(u), 1)); c[np.hypot((u + 0.15) / 0.36, (v - 0.42) / 0.3) < 1] = 1.0; return c
    L_.eyes(b, k, B, [(at(188, 349, 0.0), N * 0.8 - E * 0.6), (at(246, 361, 0.0), N * 0.98 - E * 0.05)], (0.0225, 0.0335), EYE, look, BROWN, rimwide=1.04, cut=(0.12, 0.5), shut=0.8, lw=0.2); k.export(out)


if __name__ == "__main__":
    buneary(*args())
