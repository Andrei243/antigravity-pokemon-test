# Haunter (No. 93) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/haunter.py -- <the export's Haunter.glb> <out.glb>
# From its two pictures: a laugh in a dark house. A purple head blown backward into spikes and a torn tail, a horn on
# its brow, slashed white eyes over a red grin with teeth of its own skin; and two hands that belong to nobody, crooked
# in the air before it. In the picture's pixels (560) on latias.py's shortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g = L_.U, L_.C, L_.D, L_.g; blade = sibling("eternatus").blade
PURPLE, PURPLELT, PURPLEDK, MOUTH, TONGUE, WHITE, INK = "#7862A6", "#9C88C6", "#4E3E76", "#A8303C", "#EA7880", "#F8F6FA", "#191522"
B = L_.Short(300, 528, 0.0019, 0.8); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def haunter(src, out):
    k = Kit(src, coat="skin"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=PURPLE: b.add(n, s, c, bone)
    A("head", ell(at(302, 246, 0.0), (120 * Q, 106 * Q, 114 * Q), sub=5)); A("jaw", ell(at(270, 304, 0.04), (86 * Q, 68 * Q, 58 * Q), sub=5)); A("muzzle", ell(at(250, 284, 0.07), (62 * Q, 52 * Q, 42 * Q), sub=5))
    # the spikes: brow, ears, the ragged back, the tail
    for i, (L, R, d) in enumerate((([(246, 168), (238, 118), (230, 80), (227, 40)], (48, 30, 15, 1), (0.02, 0.014, 0.01, 0.006)), ([(368, 200), (428, 172), (488, 152), (548, 136)], (54, 33, 16, 1), (-0.02, -0.02, -0.018, -0.014)), ([(210, 186), (182, 164), (156, 142)], (34, 18, 1), (-0.02, -0.03, -0.034)), ([(200, 222), (174, 212), (150, 202)], (28, 15, 1), (0.01, 0.006, 0.004)), ([(384, 252), (440, 246), (508, 238)], (46, 26, 1), (-0.02, -0.02, -0.018)), ([(376, 296), (430, 306), (484, 318)], (44, 24, 1), (-0.02, -0.024, -0.026)), ([(372, 220), (430, 206), (470, 204)], (44, 22, 1), (-0.07, -0.1, -0.11)), ([(300, 170), (326, 134), (356, 110)], (46, 22, 1), (-0.07, -0.1, -0.114)))):
        A(f"spike{i}", tube([at(x, y, e) for (x, y), e in zip(L, d)], [r * Q for r in R], seg=28, per=10))
    A("tail", tube([at(346, 304, -0.02), at(392, 352, -0.03), at(436, 400, -0.034), at(470, 434, -0.034)], [78 * Q, 58 * Q, 38 * Q, 18 * Q], seg=32, per=9), "tail")
    for i, (L, R, d) in enumerate((([(452, 420), (484, 446), (512, 468)], (24, 13, 1), -0.034), ([(440, 414), (464, 444), (484, 468)], (22, 12, 1), -0.02), ([(448, 396), (484, 414), (512, 430)], (24, 12, 1), -0.044), ([(410, 352), (446, 356), (476, 366)], (26, 13, 1), -0.03), ([(396, 380), (412, 416), (424, 440)], (24, 13, 1), -0.03))):
        A(f"tatter{i}", tube([at(x, y, d) for x, y in L], [r * Q for r in R], seg=20, per=9), "tail")
    # the hands
    for t, bn, p, r, d, FG in (("L", "armL", (124, 268), 31, 0.05, [([(96, 256), (56, 270), (34, 310), (30, 346)], (19, 17, 12, 1), 0.044), ([(110, 270), (84, 296), (78, 330), (82, 362)], (18, 16, 11, 1), 0.07), ([(130, 280), (122, 306), (104, 332), (92, 344)], (15, 13, 9, 1), 0.078), ([(140, 256), (154, 272), (150, 296)], (15, 12, 1), 0.03)]), ("R", "armR", (336, 384), 38, 0.12, [([(312, 390), (272, 404), (252, 432), (246, 462)], (21, 18, 13, 1), 0.13), ([(326, 400), (304, 430), (292, 462), (298, 492)], (21, 18, 13, 1), 0.15), ([(342, 404), (352, 442), (350, 480), (340, 518)], (22, 19, 14, 1), 0.15), ([(360, 392), (388, 414), (396, 444), (390, 470)], (20, 17, 12, 1), 0.13)])):
        A("palm" + t, ell(at(*p, d), (r * 1.1 * Q, r * 0.8 * Q, r * 0.9 * Q), sub=5), bn)
        for i, (L, R, e) in enumerate(FG):
            A(f"fing{t}{i}", tube([at(x, y, d + (e - d) * (j + 1) / len(L) + 0.012 * math.sin(math.pi * j / (len(L) - 1))) for j, (x, y) in enumerate(L)], [q * Q for q in R], seg=20, per=9), bn)
    # painted: the grin and the light on the brow
    X = lambda P: B.back(P)[0]; dep = lambda P: P @ N; poly = lambda O, front=0.0, soft=1.4: (lambda P: smoothstep(soft, -soft, U.apart(X(P), O)) * (P @ N > front)); HD = ["head", "jaw", "muzzle"]
    b.paint(lambda P: 0.5 * smoothstep(0.02, -0.15, dep(P)), PURPLEDK, on=HD + ["spike"]); b.paint(lambda P: 0.45 * smoothstep(320, 450, X(P)[:, 1]), PURPLEDK, on=["tail", "tatter", "jaw"]); b.paint(lambda P: 0.55 * np.exp(-((X(P)[:, 0] - 276) / 40) ** 2 - ((X(P)[:, 1] - 176) / 14) ** 2) * (dep(P) > 0), PURPLELT, on=["head", "spike0"])
    GR = [(196, 278), (212, 292), (218, 302), (228, 290), (248, 294), (258, 306), (268, 294), (292, 292), (302, 302), (310, 288), (338, 276), (352, 268), (350, 300), (330, 332), (318, 338), (308, 330), (296, 346), (282, 338), (268, 352), (254, 340), (240, 346), (226, 330), (212, 324), (202, 304)]; b.paint(poly(GR, 0.02), MOUTH, on=HD); b.paint(poly([(210, 316), (232, 312), (262, 318), (300, 312), (332, 302), (326, 326), (312, 332), (296, 340), (268, 346), (240, 340), (222, 326)], 0.02), TONGUE, on=HD)
    b.build(voxel=0.0064, smooth=4, band=0.004, wband=0.034)
    EYE = [(-1.0, -0.85), (-0.2, -0.15), (0.7, 0.8), (1.0, 0.9), (0.95, 0.0), (0.6, -0.75), (-0.2, -0.95)]
    def look(u, v):
        c = np.tile(srgb(WHITE), (len(u), 1)); c[np.hypot((u + 0.18) / 0.13, (v + 0.42) / 0.36) < 1] = srgb(INK); return c
    L_.eyes(b, k, B, [(at(302, 244, 0.0), N * 0.98 + E * 0.05), (at(226, 238, 0.0), N * 0.9 - E * 0.42)], (0.063, 0.05), EYE, look, PURPLE, rimwide=1.08, cut=(0.12, 0.5), shut=0.9, lw=0.2); k.export(out)


if __name__ == "__main__":
    haunter(*args())
