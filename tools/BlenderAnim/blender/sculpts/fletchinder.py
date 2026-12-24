# Fletchinder (No. 662) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/fletchinder.py -- <the export's Fletchinder.glb> <out.glb>
# From its two pictures: an ember with a temper. A red cap drawn to a point, a black bill and mask with a gold flash behind the eye,
# a pale breast, black wings feathered in amber and two long tail plumes barred white. In the picture's pixels (560) on
# latias.py's shortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
RED, REDLT, REDDK, BLACK, BLACKLT, PALE, PALEDK, GOLD, GOLDDK, WHITE, INK = "#EA6A44", "#FA9E78", "#AE4022", "#3E3A42", "#645F6C", "#DDE4F4", "#A8B4D0", "#F0AE34", "#B47A18", "#FAFAFC", "#17131A"
B = L_.Short(280, 546, 0.0018, 0.86); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def soft(P, n=2):
    """An outline with its corners rounded off."""
    P = [np.array(p, float) for p in P]
    for _ in range(n): P = [q for a, c in zip(P, P[1:] + P[:1]) for q in (a * 0.75 + c * 0.25, a * 0.25 + c * 0.75)]
    return [tuple(p) for p in P]


def fletchinder(src, out):
    k = Kit(src, coat="fur"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=RED: b.add(n, s, c, bone); T = lambda L, R, sg=28: tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=9); J = lambda n, s, bone, c, m="skin": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    A("head", ell(at(172, 270, 0.0), (82 * Q, 76 * Q, 76 * Q), sub=5), "head"); A("body", T([(196, 350, 0.0), (244, 360, 0.0), (306, 340, 0.0), (352, 304, 0.0)], [90, 92, 66, 26], 44)); A("cap", T([(180, 226, 0.0), (216, 206, 0.0), (250, 178, 0.0)], [44, 24, 1], 28), "head")
    J("bill", T([(122, 316, 0.0), (92, 336, 0.0), (42, 370, 0.0)], [27, 18, 0.9], 28), "head", BLACK, "shell")
    # wings: an oval of black, amber feathers from under it
    for t, s in (("R", 1), ("L", -1)):
        f = lambda u, v, s=s: s * (0.158 - 0.0000060 * ((u - 270) ** 2 + (v - 376) ** 2)); pad(b, B, "wing" + t, soft([(206, 352), (228, 324), (270, 312), (316, 316), (344, 328), (364, 352), (366, 388), (340, 420), (300, 440), (258, 444), (222, 428), (204, 394)]), f, BLACK, "wing" + t, thick=0.042)
        for i, (x, y, u, v, r) in enumerate(((318, 330, 430, 262, 17), (330, 342, 486, 266, 19), (336, 360, 462, 306, 18), (330, 382, 422, 344, 17), (300, 408, 392, 384, 16), (290, 420, 338, 418, 14))): J(f"amber{t}{i}", T([(x, y, s * 0.115), ((x + u) / 2, (y + v) / 2, s * 0.128), (u, v, s * 0.12)], [r, r, 0.9], 20), "wing" + t, GOLD, "fur")
    # the tail: two plumes barred, small ones beside
    for i, (P, d, F_) in enumerate((([(346, 300), (372, 232), (402, 158), (436, 108), (470, 80), (462, 130), (440, 190), (408, 262), (380, 310)], -0.016, [([(388, 196), (404, 156), (424, 176), (448, 152), (438, 194), (420, 214)], WHITE), ([(434, 112), (450, 96), (466, 104), (452, 158), (440, 158)], WHITE)]), ([(372, 306), (404, 250), (444, 176), (486, 116), (522, 80), (514, 124), (488, 184), (446, 256), (408, 306)], 0.018, [([(398, 234), (396, 216), (432, 190), (500, 136), (488, 176), (440, 208)], WHITE), ([(452, 150), (466, 126), (512, 92), (504, 124), (470, 150)], WHITE)]))):
        pad(b, B, f"tail{i}", P, d, BLACK, "tail", thick=0.024, fields=F_)
    for i, (L, R) in enumerate((([(344, 306, -0.04), (338, 246, -0.05), (350, 194, -0.05)], [12, 16, 1]), ([(384, 306, 0.04), (440, 254, 0.05), (484, 206, 0.05)], [14, 18, 1]), ([(356, 306, 0.045), (416, 276, 0.055), (470, 256, 0.05)], [12, 13, 1]))): J(f"small{i}", T(L, R, 20), "tail", BLACK, "fur")
    for i, (u, v, z) in enumerate(((352, 252, 0.03), (372, 262, 0.05), (398, 244, 0.045), (356, 254, -0.04), (380, 256, -0.05))): J(f"flame{i}", T([(326, 318, z * 0.8), ((326 + u) / 2 + 4, (318 + v) / 2, z), (u, v, z)], [22, 14, 0.9], 18), "tail", RED, "fur")
    for t, L, d in (("R", [(330, 420, 0.05), (330, 446, 0.05), (306, 500, 0.06)], 0.06), ("L", [(246, 430, -0.05), (240, 456, -0.05), (226, 482, -0.05)], -0.05)):
        A("thigh" + t, T([(L[0][0] - 8, L[0][1] - 26, d), (L[0][0], L[0][1] + 6, d)], [38, 14], 26), "leg" + t, PALE); J("shin" + t, T([(L[0][0], L[0][1] - 8, d), L[1], L[2]], [8, 8, 9], 18), "leg" + t, BLACK, "scales"); x, y = L[2][:2]
        for i, (u, v, z) in enumerate(((-72, 28, 0.0), (-56, 40, 0.05), (-10, 42, 0.07), (34, 18, -0.02)) if t == "R" else ((-64, 14, 0.0), (-46, 24, 0.045), (10, 26, 0.06), (44, 8, -0.02))): J(f"toe{t}{i}", T([(x, y, d), (x + u * 0.5, y + v * 0.45, d + z * 0.6), (x + u * 0.85, y + v * 0.72, d + z), (x + u, y + v, d + z)], [9, 8, 6.5, 0.8], 16), "leg" + t, BLACK, "scales")
    [J(f"rag{i}", T([(x, 420, z), (x + 6, 452 + 10 * (i % 2), z)], [16, 0.9], 16), "body", PALE, "fur") for i, (x, z) in enumerate(((268, 0.03), (292, 0.05), (314, 0.02), (284, -0.04), (308, -0.03)))]
    X = lambda P: B.back(P)[0]; dep = lambda P: P @ N; poly = lambda O, front=0.0, soft=1.3: (lambda P: smoothstep(soft, -soft, U.apart(X(P), O)) * (P @ N > front))
    ln = lambda P: X(P)[:, 1] - np.interp(X(P)[:, 0], [80, 108, 132, 146, 160, 178, 200, 250, 330, 380], [352, 362, 366, 412, 420, 398, 362, 372, 382, 330]); b.paint(lambda P: smoothstep(-1.3, 1.3, ln(P)), PALE, on=["body", "head"]); b.paint(lambda P: 0.55 * smoothstep(420, 460, X(P)[:, 1]), PALEDK, on=["body", "thigh"])
    b.paint(lambda P: smoothstep(1.2, -1.2, U.apart(X(P), [(118, 292), (150, 288), (172, 294), (182, 318), (172, 336), (146, 342), (120, 336), (104, 324)])), BLACK, on=["head"]); b.paint(lambda P: smoothstep(1.2, -1.2, U.apart(X(P), [(162, 286), (180, 276), (198, 264), (194, 292), (178, 322), (182, 310), (178, 296)])), GOLD, on=["head"])
    b.build(voxel=0.0066, smooth=4, band=0.003, wband=0.034)
    EYE = [(-0.95, -0.5), (0.0, 0.15), (0.95, 0.8), (0.95, 0.0), (0.5, -0.75), (-0.1, -0.95), (-0.7, -0.85)]
    def look(u, v):
        c = np.tile(srgb(INK), (len(u), 1)); c[np.hypot((u + 0.05) / 0.36, (v + 0.16) / 0.42) < 1] = srgb(WHITE); return c
    L_.eyes(b, k, B, [(at(146, 314, 0.0), N * 0.95 - E * 0.3), (at(146, 314, 0.0), -N * 0.95 - E * 0.3)], (0.046, 0.046), EYE, look, RED, rimwide=1.0, cut=(0.2, 0.3), shut=0.95, lw=0.22); k.export(out)


if __name__ == "__main__":
    fletchinder(*args())
