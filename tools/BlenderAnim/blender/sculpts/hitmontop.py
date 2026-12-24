# Hitmontop (No. 237) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/hitmontop.py -- <the export's Hitmontop.glb> <out.glb>
# From its two pictures: a man turned into a spinning top. The head at the bottom of everything, in a dish that spins on
# its horn; a blue ball of a body over it and three clubbed feet and a tail flung out by the turn, spiked and bandaged.
# In the picture's pixels (560) on latias.py's shortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
TAN, TANLT, TANDK, BLUE, BLUELT, BLUEDK, WHITE, WRAP, INK = "#BC8662", "#DCAE8A", "#84563C", "#3E7EC6", "#7CB2E8", "#26528A", "#F4F4EE", "#ECEAE4", "#17131A"
B = L_.Short(240, 545, 0.0018, 0.86); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def hitmontop(src, out):
    k = Kit(src, coat="skin"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=TAN: b.add(n, s, c, bone); T = lambda L, R, sg=28: tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=9); J = lambda n, s, bone, c, m="skin": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    ax = unit(*(UP * 0.9 + N * 0.42 - E * 0.06)); c = np.array(at(200, 446, 0.0)); R = 148 * Q
    J("dish", lathe(c, ax, [(0, -0.05), (R * 0.35, -0.05), (R * 0.62, -0.036), (R * 0.84, -0.006), (R * 0.97, 0.034), (R, 0.05), (R * 0.975, 0.056), (R * 0.93, 0.042), (R * 0.8, 0.014), (R * 0.58, -0.014), (0, -0.026)], seg=72), "head", TAN); J("horn", tube([c - ax * 0.03, c - ax * 0.09 - E * 0.006, c - ax * 0.158 - E * 0.014], [46 * Q, 27 * Q, 1.5 * Q], seg=26, per=9), "head", TANDK)
    A("head", ell(at(216, 420, 0.02), (90 * Q, 88 * Q, 78 * Q), sub=5), "head"); A("neck", T([(228, 372, 0.012), (240, 338, 0.0)], [62, 46]), "head"); A("ball", ell(at(246, 304, 0.0), (66 * Q, 64 * Q, 66 * Q), sub=5), c=BLUE)
    # the legs, the tail, their clubs and spikes
    for n, L, r, bn in (("legL", [(214, 262, 0.02), (178, 232, 0.05), (160, 204, 0.06), (160, 158, 0.06)], (15, 13.5, 13.5, 13), "legL"), ("legR", [(292, 282, 0.02), (336, 298, 0.06), (380, 316, 0.09), (416, 334, 0.10)], (15, 14, 13.5, 13), "legR"), ("tail", [(276, 262, -0.04), (308, 228, -0.07), (318, 196, -0.08), (306, 160, -0.08)], (13, 11.5, 11, 10), "tail")):
        A(n, T(L, r), bn)
    tilt = lambda p, rx, ry, rz, a: ell(at(*p), (rx * Q, ry * Q, rz * Q), rot=(0, a, 0), sub=5)
    A("clubL", tilt((140, 142, 0.06), 56, 48, 45, -16), "legL", BLUE); A("clubR", tilt((464, 370, 0.11), 55, 52, 64, 6), "legR", BLUE); A("clubT", ell(at(290, 142, -0.08), (31 * Q,) * 3), "tail", BLUE)
    for i, (p, q, r, d, bn) in enumerate((((176, 112), (202, 82), 17, 0.06, "legL"), ((100, 160), (60, 184), 18, 0.07, "legL"), ((124, 178), (110, 216), 17, 0.08, "legL"), ((462, 316), (460, 268), 18, 0.11, "legR"), ((440, 418), (420, 468), 19, 0.12, "legR"), ((480, 420), (490, 472), 18, 0.10, "legR"), ((276, 122), (258, 108), 12, -0.08, "tail"))):
        J(f"spike{i}", T([(*p, d), ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2, d + 0.002), (*q, d)], [r, r * 0.66, 0.8], 20), bn, WHITE, "shell")
    # the arms, their fists and bandages
    A("armL", T([(192, 318, -0.05), (158, 296, -0.08), (124, 298, -0.09), (106, 316, -0.09)], [14, 11, 11, 11]), "armL"); A("fistL", ell(at(100, 340, -0.09), (32 * Q,) * 3), "armL"); A("armR", T([(284, 350, 0.08), (314, 392, 0.15), (326, 440, 0.18), (322, 482, 0.185)], [14, 11.5, 11, 11]), "armR"); A("fistR", ell(at(320, 512, 0.185), (33 * Q,) * 3), "armR")
    for n, L, r, bn in (("wL", [(161, 192, 0.06), (160, 166, 0.06)], 16, "legL"), ("wR", [(388, 319, 0.093), (408, 330, 0.099)], 16.5, "legR"), ("wa", [(130, 296, -0.088), (112, 308, -0.09)], 14, "armL"), ("wb", [(325, 452, 0.183), (323, 476, 0.185)], 14, "armR")):
        J("wrap" + n, T(L, [r, r], 22), bn, WRAP, "cloth")
    X = lambda P: B.back(P)[0]; dep = lambda P: P @ N; poly = lambda O, front=0.0, soft=1.3: (lambda P: smoothstep(soft, -soft, U.apart(X(P), O)) * (P @ N > front))
    b.paint(lambda P: smoothstep(1.3, -1.3, U.apart(X(P), [(246, 252), (268, 296), (276, 338), (272, 376), (206, 376), (212, 330), (228, 286)])) * (dep(P) > 0), TAN, on=["ball", "neck"]); b.paint(lambda P: smoothstep(1.3, -1.3, U.apart(X(P), [(246, 252), (268, 296), (276, 338), (272, 376), (206, 376), (212, 330), (228, 286)])) * (dep(P) < 0), TAN, on=["ball", "neck"])
    b.paint(poly([(480, 318), (502, 334), (506, 358), (494, 382), (474, 386), (460, 366), (462, 336)], 0.12), TAN, on=["clubR"]); b.paint(lambda P: 0.45 * smoothstep(0.02, -0.14, dep(P)), TANDK, on=["head", "neck"]); b.paint(lambda P: 0.5 * smoothstep(316, 366, X(P)[:, 1]) * (np.abs(X(P)[:, 0] - 246) < 66), BLUEDK, on=["ball"]); b.paint(lambda P: 0.5 * np.exp(-((X(P)[:, 0] - 224) / 20) ** 2 - ((X(P)[:, 1] - 266) / 10) ** 2) * (dep(P) > 0), BLUELT, on=["ball"])
    tree = b.skin(0.0066, 4); Z = sibling("zekrom"); Z.B, Z.Q, Z.at = B, Q, at; Z.seams(k, tree, [[(186, 412), (212, 432), (238, 446), (254, 432), (270, 414)]], 0.0, "head", 0.0034)
    b.build(voxel=0.0062, smooth=4, band=0.003, wband=0.03)
    a = np.linspace(0, 2 * math.pi, 25)[:-1]; EYE = [(math.cos(t), math.sin(t)) for t in a]
    def look(u, v):
        c = np.tile(srgb(INK), (len(u), 1)); c[np.hypot(u + 0.06, v) < 0.42] = srgb("#FFFFFF"); return c
    L_.eyes(b, k, B, [(at(252, 461, 0.05), N * 0.95 + E * 0.28 - UP * 0.1), (at(190, 462, 0.05), N * 0.95 - E * 0.28 - UP * 0.1)], (0.0315, 0.032), EYE, look, TAN, rimwide=1.02, cut=(0.18, 0.5), shut=0.9, lw=0.22); k.export(out)


if __name__ == "__main__":
    hitmontop(*args())
