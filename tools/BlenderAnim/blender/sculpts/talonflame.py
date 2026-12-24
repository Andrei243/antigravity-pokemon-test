# Talonflame (No. 663) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/talonflame.py -- <the export's Talonflame.glb> <out.glb>
# From its two pictures: a falcon on fire from the shoulder out. A sharp red head with a crest laid back, wings that run from flame
# to soot along a burning edge, a grey belly flecked with red, tail feathers barred in yellow and the talons already
# reaching. In the picture's pixels (560) on latias.py's shortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
RED, REDLT, REDDK, SOOT, SOOTLT, GREY, GREYDK, YEL, YELDK, WHITE, INK = "#E4623E", "#F69A74", "#A63A22", "#45414A", "#6C6874", "#A8A8AE", "#74747C", "#F2C93E", "#B8901E", "#FAFAF6", "#17131A"
B = L_.Short(250, 474, 0.00165, 0.86); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def soft(P, n=2):
    """An outline with its corners rounded off."""
    P = [np.array(p, float) for p in P]
    for _ in range(n): P = [q for a, c in zip(P, P[1:] + P[:1]) for q in (a * 0.75 + c * 0.25, a * 0.25 + c * 0.75)]
    return [tuple(p) for p in P]


def talonflame(src, out):
    k = Kit(src, coat="fur"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=RED: b.add(n, s, c, bone); T = lambda L, R, sg=28: tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=9); J = lambda n, s, bone, c, m="skin": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    A("body", T([(148, 350, 0.0), (184, 346, 0.0), (222, 330, 0.0), (252, 306, 0.0)], [40, 50, 44, 22], 40)); A("head", ell(at(132, 340, 0.0), (40 * Q, 36 * Q, 36 * Q), sub=5), "head"); J("crest", T([(142, 318, 0.0), (168, 292, 0.0), (198, 258, 0.0)], [17, 10, 0.8], 20), "head", RED, "fur"); J("crestb", T([(156, 326, 0.0), (180, 310, 0.0), (204, 294, 0.0)], [13, 8, 0.8], 18), "head", RED, "fur")
    J("bill", T([(112, 344, 0.0), (102, 350, 0.0), (97, 360, 0.0), (97, 374, 0.0)], [17, 13, 9, 0.9], 22), "head", SOOT, "shell"); J("cere", T([(116, 338, 0.0), (106, 344, 0.0)], [18.5, 15], 22), "head", YEL, "shell")
    # the wings: a red shoulder thick in the hand, soot feathers past a burning edge
    A("armR", T([(184, 330, 0.06), (236, 322, 0.085), (290, 330, 0.09)], [24, 18, 10], 24), "wingR"); WR = [(188, 312), (240, 302), (300, 304), (352, 306), (420, 318), (470, 322), (462, 328), (506, 338), (492, 341), (524, 358), (476, 362), (400, 364), (330, 360), (286, 356), (240, 350), (200, 346)]; FR = [(284, 356), (270, 346), (300, 348), (286, 336), (316, 340), (302, 326), (334, 334), (316, 316), (352, 324), (338, 304), (420, 316), (540, 340), (540, 372), (330, 368)]
    pad(b, B, "wingR", WR, lambda u, v: 0.088 + 0.00030 * (u - 188), RED, "wingR", thick=0.026, fields=[(FR, SOOT)])
    for i, (x, y, u, v) in enumerate(((400, 334, 508, 346), (390, 344, 500, 356), (380, 324, 470, 330), (330, 352, 420, 362))): J(f"vane{i}", T([(x, y, 0.088 + 0.0003 * (x - 188) + 0.010), ((x + u) / 2, (y + v) / 2, 0.088 + 0.0003 * ((x + u) / 2 - 188) + 0.013), (u, v, 0.088 + 0.0003 * (u - 188) + 0.008)], [2.5, 5, 1], 12), "wingR", SOOTLT, "fur")
    A("armL", T([(150, 320, -0.05), (134, 290, -0.065), (112, 262, -0.07)], [24, 17, 9], 24), "wingL"); WL = [(164, 308), (152, 288), (142, 264), (130, 240), (134, 222), (124, 194), (114, 200), (112, 170), (102, 150), (98, 132), (90, 122), (84, 140), (76, 112), (62, 100), (56, 118), (50, 96), (40, 84), (40, 130), (42, 180), (52, 232), (84, 270), (118, 306), (140, 326)]
    pad(b, B, "wingL", WL, lambda u, v: -0.07 - 0.00022 * (326 - v), RED, "wingL", thick=0.024, fields=[([(52, 240), (56, 208), (66, 226), (68, 200), (80, 216), (84, 194), (94, 214), (100, 192), (108, 212), (118, 190), (112, 160), (96, 110), (30, 70), (36, 200)], SOOT)])
    # tail feathers, two of them barred
    BAR = lambda p, q, w, k_: [([(p[0] + (q[0] - p[0]) * f - w[0], p[1] + (q[1] - p[1]) * f - w[1]), (p[0] + (q[0] - p[0]) * (f + 0.05), p[1] + (q[1] - p[1]) * (f + 0.05)), (p[0] + (q[0] - p[0]) * f + w[0], p[1] + (q[1] - p[1]) * f + w[1]), (p[0] + (q[0] - p[0]) * (f + 0.08) + w[0], p[1] + (q[1] - p[1]) * (f + 0.08) + w[1]), (p[0] + (q[0] - p[0]) * (f + 0.15), p[1] + (q[1] - p[1]) * (f + 0.15)), (p[0] + (q[0] - p[0]) * (f + 0.08) - w[0], p[1] + (q[1] - p[1]) * (f + 0.08) - w[1])], YEL) for f in k_]
    pad(b, B, "tailA", [(226, 306), (228, 276), (250, 246), (276, 228), (294, 218), (292, 240), (280, 264), (262, 290), (244, 308)], -0.012, SOOT, "tail", thick=0.02, fields=BAR((236, 300), (290, 224), (26, 18), (0.34, 0.54, 0.74))); pad(b, B, "tailB", [(236, 306), (254, 280), (288, 256), (320, 240), (340, 236), (328, 256), (306, 274), (276, 294), (252, 308)], 0.012, SOOT, "tail", thick=0.02, fields=BAR((246, 300), (334, 240), (16, 24), (0.36, 0.56, 0.76)))
    J("tailC", T([(222, 312, -0.03), (212, 276, -0.04), (220, 240, -0.04)], [8, 11, 1], 18), "tail", SOOT, "fur"); J("tailD", T([(244, 302, 0.02), (290, 294, 0.025), (344, 286, 0.025)], [9, 11, 1], 18), "tail", SOOT, "fur")
    # legs in grey breeches, talons out
    for t, L, f, d, FT in (("R", [(200, 356, 0.035), (212, 384, 0.045), (208, 410, 0.055)], (206, 440), 0.06, ((-26, 14, 0.0), (-8, 28, 0.025), (12, 26, 0.02), (14, -6, -0.03))), ("L", [(152, 360, -0.03), (140, 382, -0.03), (134, 392, -0.03)], (124, 410), -0.03, ((-30, 10, 0.0), (-18, 24, 0.02), (0, 28, 0.02), (12, 2, -0.03)))):
        A("thigh" + t, T(L, [30, 25, 14], 28), "leg" + t, GREY); [J(f"rag{t}{i}", T([(L[2][0] + 9 * i, L[2][1] - 10, L[2][2] + 0.012), (L[2][0] + 11 * i, L[2][1] + 12, L[2][2] + 0.014)], [7, 0.8], 12), "leg" + t, GREY, "fur") for i in (-1, 0, 1)]; J("shin" + t, T([(L[2][0], L[2][1] - 6, L[2][2]), (*f, d)], [8, 9], 18), "leg" + t, YEL, "scales")
        for i, (u, v, z) in enumerate(FT): J(f"toe{t}{i}", T([(*f, d), (f[0] + u * 0.6, f[1] + v * 0.4, d + z), (f[0] + u, f[1] + v * 0.85, d + z)], [8.5, 7.5, 6.5], 16), "leg" + t, YEL, "scales"); J(f"talon{t}{i}", T([(f[0] + u * 0.96, f[1] + v * 0.8, d + z), (f[0] + u * 1.1, f[1] + v + 5, d + z + 0.004), (f[0] + u * 1.08, f[1] + v + 15, d + z + 0.004)], [6, 5, 0.7], 14), "leg" + t, SOOT, "shell")
    X = lambda P: B.back(P)[0]; dep = lambda P: P @ N; poly = lambda O, front=0.0, soft=1.3: (lambda P: smoothstep(soft, -soft, U.apart(X(P), O)) * (P @ N > front))
    low = lambda P: X(P)[:, 1] - (372 - 0.33 * (X(P)[:, 0] - 130) + 5 * np.sin(X(P)[:, 0] / 6.0)); b.paint(lambda P: smoothstep(-1.2, 1.2, low(P)), GREY, on=["body"]); b.paint(lambda P: smoothstep(-1.2, 1.2, X(P)[:, 0] - 222 - 0.3 * (330 - X(P)[:, 1]) + 5 * np.sin(X(P)[:, 1] / 5.0)), GREY, on=["body"])
    [b.paint(lambda P, x=x, y=y: smoothstep(1.15, 0.85, np.hypot((X(P)[:, 0] - x) / 11, (X(P)[:, 1] - y + 0.3 * (X(P)[:, 0] - x)) / 3.4)), RED, on=["body", "thigh"]) for x, y in ((186, 372), (206, 366), (222, 352), (198, 384), (216, 384), (206, 398), (150, 374), (168, 380), (238, 340))]; b.paint(lambda P: smoothstep(1.1, -1.1, U.apart(X(P), [(104, 336), (120, 340), (136, 338), (152, 342), (144, 352), (128, 362), (108, 358)])), SOOT, on=["head"])
    b.build(voxel=0.0058, smooth=4, band=0.003, wband=0.032)
    EYE = [(-0.95, -0.45), (0.0, 0.3), (0.95, 0.85), (0.95, 0.0), (0.4, -0.7), (-0.4, -0.9)]
    def look(u, v):
        c = np.tile(srgb(WHITE), (len(u), 1)); q = np.hypot((u - 0.05) / 0.42, (v + 0.2) / 0.55); c[q < 1] = srgb("#E8A83A"); c[q < 0.5] = srgb(INK); return c
    L_.eyes(b, k, B, [(at(124, 349, 0.0), N * 0.93 - E * 0.35), (at(124, 349, 0.0), -N * 0.93 - E * 0.35)], (0.0235, 0.0185), EYE, look, RED, rimwide=1.1, cut=(0.2, 0.3), shut=0.95, lw=0.24); k.export(out)


if __name__ == "__main__":
    talonflame(*args())
