# Dodrio (No. 85) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/dodrio.py -- <the export's Dodrio.glb> <out.glb>
# From its two pictures: three heads in one quarrel. Two scream with their long beaks thrown open and the third looks
# away, sour; black plumes blown back from each brow; a ball of quills in black shorts, long legs braced apart and a fan
# of rose feathers behind. In the picture's pixels (560) on doduo.py's way of making the line.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, smoothstep, unit, outward, srgb, args, sibling

O_ = sibling("doduo"); L_, U, C, D, g = O_.L_, O_.U, O_.C, O_.D, O_.g
FUR, FURLT, FURDK, BEAK, BEAKDK, NECK, INK = (getattr(O_, n) for n in ("FUR", "FURLT", "FURDK", "BEAK", "BEAKDK", "NECK", "INK")); NECK = "#2A272C"; BLACK, MOUTH, TONGUE, ROSE, ROSELT = "#26242C", "#8E2E36", "#E88E92", "#D8707C", "#F4C0C4"
B = O_.B = L_.Short(300, 548, 0.0017, 0.8); Q = O_.Q = B.q; at = O_.at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0]); O_.E, O_.N = E, N


def dodrio(src, out):
    k = Kit(src, coat="fur"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=FUR: b.add(n, s, c, bone); J = lambda n, s, bone, c, m="skin": b.add(n, outward(s), c, bone, fuse=False, surface=m); T = lambda L, R: tube([at(*p) for p in L], [r * Q for r in R], seg=20, per=9)
    c0 = at(308, 306, 0.0); A("ball", ell(c0, (67 * Q,) * 3, sub=5)); O_.quills(b, "coat", c0, (67 * Q,) * 3, 520, "body", keep=lambda d: d[2] > -0.55); A("shorts", ell(at(316, 356, -0.004), (50 * Q, 48 * Q, 38 * Q), sub=5), c=BLACK)
    for i, x in enumerate((262, 290, 318, 344)):
        b.add(f"skirt{i}", outward(tube([at(x, 334, 0.075 - 0.0016 * abs(x - 306)), at(x + (x - 306) * 0.08, 352, 0.082 - 0.0018 * abs(x - 306)), at(x + (x - 306) * 0.1, 374, 0.068 - 0.0018 * abs(x - 306))], [19 * Q, 15 * Q, 1 * Q], seg=12, per=7)), FUR, "body", fuse=False, surface="fur")
    for t, h, d, r, L in (("L", (189, 174), 0.05, 39, [(262, 266), (232, 236), (212, 206)]), ("M", (272, 112), -0.01, 41, [(286, 256), (268, 205), (266, 148)]), ("R", (352, 157), 0.03, 42, [(326, 264), (326, 230), (342, 194)])):
        c = at(*h, d); bn = "head" + t; A(bn, ell(c, (r * Q,) * 3, sub=5), bn); O_.quills(b, "crown" + t, c, (r * Q,) * 3, 230, bn, L=0.0115, w=0.0095); e0 = {"L": 0.05, "M": 0.0, "R": 0.05}[t]; J("neck" + t, tube([at(x, y, e0 + (d - e0) * i / 2) for i, (x, y) in enumerate(L)], [10 * Q, 8.5 * Q, 9 * Q], seg=20, per=9), bn, NECK); J("collar" + t, tube([at(L[0][0], L[0][1] - 1, e0), at(L[0][0] + (L[1][0] - L[0][0]) * 0.28, L[0][1] + (L[1][1] - L[0][1]) * 0.28, e0)], [18 * Q, 13 * Q], seg=10), "body", FURDK, "fur")
    # the open beaks: two blades each, wine red within, and a tongue
    for t, r0, up, dn, d in (("L", (166, 178), (58, 140), (114, 266), 0.055), ("M", (252, 114), (180, 26), (201, 197), 0.0)):
        for s, (x, y) in (("u", up), ("d", dn)):
            m = ((r0[0] * 0.5 + x * 0.5), (r0[1] * 0.5 + y * 0.5) + (4 if s == "u" else 0)); inn = np.array([(up[0] + dn[0]) / 2 - r0[0], (up[1] + dn[1]) / 2 - r0[1]]); inn = inn / np.hypot(*inn); f = 5.5
            J(f"beak{t}{s}", T([(*r0, d), (*m, d + 0.004), (x, y, d + 0.004)], [15, 9.5, 2.5]), "head" + t, BEAK, "shell"); J(f"gape{t}{s}", T([(r0[0] + inn[0] * f, r0[1] + inn[1] * f, d), (m[0] + (inn[0] * 0.4 + (0 if s == "u" else 0)) * f, m[1] + (0.9 if s == "u" else -0.9) * f, d + 0.004), (x * 0.86 + m[0] * 0.14 + inn[0] * 1.5, y * 0.86 + m[1] * 0.14 + (1.5 if s == "u" else -1.5), d + 0.004)], [13, 7.6, 1.5]), "head" + t, MOUTH)
        J("tongue" + t, T([(r0[0] - 6, r0[1] + 6, d), (r0[0] - 20, r0[1] + 14, d + 0.006), (r0[0] - 30, r0[1] + 26, d + 0.006)], [9, 7, 1.5]), "head" + t, TONGUE)
    J("beakR", T([(374, 170, 0.075), (408, 174, 0.085), (446, 174, 0.085), (482, 182, 0.08)], [15, 11, 9, 2.5]), "headR", BEAK, "shell")
    # plumes, tail
    pl = lambda n, L, d, bn: J(n, sibling("hydreigon").squash(tube([at(x, y, d) for x, y in L], [r * Q for r in (4, 9, 8, 0.8)], seg=16, per=9), [at(x, y, d) for x, y in L], 0.45), bn, BLACK, "hair"); sibling("hydreigon").B = B
    for n, L, d, bn in (("p0", [(284, 74), (318, 52), (362, 44), (412, 50)], -0.02, "headM"), ("p1", [(290, 78), (330, 72), (368, 88), (402, 118)], 0.0, "headM"), ("p2", [(366, 122), (340, 98), (316, 66), (298, 28)], 0.03, "headR"), ("p3", [(372, 122), (366, 90), (356, 58), (344, 26)], 0.02, "headR"), ("p4", [(206, 140), (214, 116), (226, 96), (246, 80)], 0.04, "headL"), ("p5", [(212, 144), (232, 134), (244, 134), (262, 138)], 0.03, "headL")):
        pl(n, L, d, bn)
    for i, (x, y, d) in enumerate(((494, 380, -0.10), (466, 400, -0.085), (426, 402, -0.07), (478, 352, -0.12), (450, 330, -0.13))):
        L = [(350, 340), ((350 + x) / 2, (340 + y) / 2 - 4), (x - (x - 350) * 0.12, y - (y - 340) * 0.12), (x, y)]; V, F = outward(sibling("hydreigon").squash(tube([at(a, c, d * (0.4 + 0.2 * j)) for j, (a, c) in enumerate(L)], [r * Q for r in (9, 17, 19, 9)], seg=18, per=9), [at(a, c, d * (0.4 + 0.2 * j)) for j, (a, c) in enumerate(L)], 0.4)); w = smoothstep(390, 480, B.back(V)[0][:, 0])[:, None]; b.add(f"feather{i}", (V, F), None, "tail", tint=srgb(ROSE) * (1 - w) + srgb(ROSELT) * w, fuse=False, surface="fur")
    A("legL", T([(300, 384, 0.02), (294, 408, 0.03), (262, 440, 0.045), (268, 470, 0.04), (262, 492, 0.05)], [17, 12, 10, 10, 11]), "legL", BEAK); O_.foot(b, A, "L", "legL", (262, 492), (((206, 496), 0.08), ((228, 512), 0.12), ((286, 502), 0.07), ((292, 490), -0.0)), 0.05)
    A("legR", T([(342, 384, -0.01), (360, 410, 0.0), (356, 452, 0.0), (346, 488, 0.004), (344, 512, 0.01)], [17, 12, 10, 10, 11]), "legR", BEAK); O_.foot(b, A, "R", "legR", (344, 512), (((298, 524), 0.05), ((336, 538), 0.085), ((378, 528), 0.05), ((366, 512), -0.05)), 0.01)
    X = lambda P: B.back(P)[0]; b.paint(lambda P: 0.45 * smoothstep(0.0, -0.05, P @ N), BEAKDK, on=["leg", "toe"]); b.paint(lambda P: 0.4 * smoothstep(330, 370, X(P)[:, 1]), FURDK, on=["ball"])
    b.build(voxel=0.0058, smooth=4, band=0.003, wband=0.03)
    EYE = [(-1.0, -0.05), (-0.2, 0.35), (1.0, 0.85), (0.9, -0.2), (0.4, -0.75), (-0.4, -0.8)]
    def look(u, v):
        c = np.tile(srgb("#FAFAF6"), (len(u), 1)); c[np.hypot((u + 0.15) / 0.24, (v - 0.05) / 0.5) < 1] = srgb(INK); return c
    pair = lambda P: (lambda: L_.eyes(b, k, B, P, (0.0235, 0.0175), EYE, look, FUR, rimwide=1.16, cut=(0.2, 0.5), shut=1.0, lw=0.26, lift=0.009))
    many = [pair([(at(187, 162, 0.05), N * 0.95 - E * 0.25 + UP * 0.1), (at(187, 162, 0.05), -N * 0.95 - E * 0.25 + UP * 0.1)]), pair([(at(268, 100, 0.0), N * 0.95 - E * 0.25 + UP * 0.15), (at(268, 100, 0.0), -N * 0.95 - E * 0.25 + UP * 0.15)]), pair([(at(388, 152, 0.03), N * 0.5 + E * 0.86 + UP * 0.1), (at(348, 150, 0.03), N * 0.95 - E * 0.1 + UP * 0.15)])]
    O_.many(k, many); k.export(out)


if __name__ == "__main__":
    dodrio(*args())
