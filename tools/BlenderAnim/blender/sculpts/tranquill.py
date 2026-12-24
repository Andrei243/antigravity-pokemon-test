# Tranquill (No. 520) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/tranquill.py -- <the export's Tranquill.glb> <out.glb>
# From its two pictures: a dove that has grown a glare. A black crest of two points over a red mask, a hooked yellow bill, a boa
# of dark down behind its neck; grey below and white above, the wings barred black, one of them thrown up behind it. In the
# picture's pixels (560) on latias.py's shortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
GREY, GREYLT, GREYDK, WHITE, BLACK, BLACKLT, RED, REDDK, YEL, YELDK, PINK, PINKDK, GOLD, INK = "#B6B8C0", "#D6D8DE", "#84868F", "#F0F1F5", "#4A4C56", "#72747F", "#D8405A", "#962640", "#F2B83A", "#B8821E", "#EC9AA6", "#B8646E", "#F0AE34", "#17131A"
B = L_.Short(300, 546, 0.00186, 0.86); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def tranquill(src, out):
    k = Kit(src, coat="fur"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=GREY: b.add(n, s, c, bone); T = lambda L, R, sg=28: tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=9); J = lambda n, s, bone, c, m="skin": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    A("breast", ell(at(282, 338, 0.0), (90 * Q, 84 * Q, 84 * Q), sub=5)); A("body", T([(290, 342, 0.0), (342, 346, 0.0), (396, 334, 0.0), (436, 316, 0.0)], [80, 82, 56, 28], 40)); A("neck", T([(262, 312, 0.0), (244, 262, 0.0), (234, 206, 0.0)], [62, 45, 42], 36), "head", WHITE); A("head", ell(at(226, 172, 0.0), (47 * Q, 45 * Q, 42 * Q), sub=5), "head", BLACK)
    # its bill, hooked, a little open
    J("bill", T([(212, 188, 0.0), (192, 206, 0.0), (178, 222, 0.0), (172, 250, 0.0)], [21, 17, 11, 1], 24), "head", YEL, "shell"); J("billb", T([(218, 212, 0.0), (208, 226, 0.0), (199, 238, 0.0)], [13, 9, 1], 18), "head", YELDK, "shell")
    # crest and the boa of down
    for i, (p, q, r) in enumerate((((236, 146), (252, 76), 17), ((252, 150), (279, 122), 12), ((224, 142), (232, 116), 10))):
        J(f"crest{i}", T([(*p, 0.0), ((p[0] * 0.55 + q[0] * 0.45), (p[1] * 0.55 + q[1] * 0.45), 0.0), (*q, 0.0)], [r, r * 0.62, 0.8], 18), "head", BLACK, "fur")
    for i, (x, y, z, r) in enumerate(((272, 254, 0.0, 26), (296, 236, 0.0, 26), (322, 226, 0.0, 22), (294, 270, 0.052, 28), (318, 252, 0.03, 23), (294, 270, -0.052, 28), (318, 252, -0.03, 23), (274, 246, 0.05, 20), (274, 246, -0.05, 20))):
        A(f"down{i}", ell(at(x, y, z), (r * Q,) * 3, sub=4), "head", BLACK)
    # the near wing folded, white in front and barred
    WG = [(338, 262), (372, 250), (408, 256), (442, 286), (470, 296), (512, 270), (504, 304), (468, 344), (430, 368), (386, 382), (356, 382), (372, 356), (346, 340), (330, 304)]
    for t, s in (("R", 1), ("L", -1)):
        if s > 0: pad(b, B, "wing" + t, WG, lambda u, v: 0.137 - 0.00001 * (u - 372) ** 2 - 0.0000085 * (v - 326) ** 2, WHITE, "wing" + t, thick=0.034, fields=[([(384, 252), (396, 270), (386, 288), (398, 306), (386, 322), (396, 340), (372, 356), (356, 384), (430, 370), (452, 352), (440, 330), (444, 306), (440, 284), (412, 256)], BLACK), ([(470, 300), (516, 266), (506, 306), (476, 340), (464, 330), (474, 316)], BLACK)])
    # the far wing thrown up
    pad(b, B, "wingL", [(204, 268), (186, 262), (168, 262), (164, 248), (138, 246), (134, 232), (106, 226), (102, 210), (78, 204), (76, 188), (56, 176), (58, 160), (44, 142), (50, 128), (40, 104), (50, 96), (40, 68), (70, 80), (112, 112), (150, 142), (188, 176), (226, 226)], lambda u, v: -0.065 - 0.00012 * (226 - u), GREYLT, "wingL", thick=0.024, fields=[([(40, 68), (70, 80), (112, 112), (150, 142), (188, 176), (204, 200), (180, 188), (140, 154), (100, 122), (66, 96)], BLACKLT)] + [([(x, y), (x + 62, y + 14), (x + 60, y + 19)], GREYDK) for x, y in ((62, 120), (72, 150), (88, 178), (112, 202), (140, 224))])
    # the tail's feathers
    for i, (P, d) in enumerate((([(420, 286), (440, 238), (476, 196), (515, 170), (512, 204), (484, 250), (446, 296)], -0.03), ([(430, 322), (468, 290), (520, 266), (510, 300), (480, 336), (448, 352)], 0.028), ([(424, 304), (470, 254), (512, 226), (500, 262), (462, 312), (440, 326)], 0.0))):
        pad(b, B, f"tail{i}", P, d, GREYLT, "tail", thick=0.024, fields=[([(P[2][0] + 6, P[2][1] - 4), P[3], P[4], ((P[4][0] + P[5][0]) / 2 + 12, (P[4][1] + P[5][1]) / 2 - 4)], BLACK)])
    # legs and claws
    for t, L, d, FT in (("L", [(312, 392), (314, 440), (302, 490)], -0.035, ((-52, 24, 0.0), (-28, 30, 0.035), (2, 30, 0.05))), ("R", [(362, 396), (358, 444), (350, 492)], 0.045, ((-58, 24, 0.0), (-26, 42, 0.035), (14, 44, 0.04)))):
        A("thigh" + t, T([(L[0][0], L[0][1] - 12, d), (L[0][0], L[0][1] + 28, d)], [42, 24], 28), "leg" + t); J("shin" + t, T([(L[0][0], L[0][1] + 20, d), (*L[1], d), (*L[2], d)], [10, 9, 13], 20), "leg" + t, PINK, "scales"); x, y = L[2]
        for i, (u, v, z) in enumerate(FT + ((26, 6, -0.03),)):
            J(f"toe{t}{i}", T([(x, y, d), (x + u * 0.5, y + v * 0.4, d + z * 0.6), (x + u * 0.86, y + v * 0.78, d + z)], [12, 10, 9], 18), "leg" + t, PINK, "scales"); J(f"claw{t}{i}", T([(x + u * 0.74, y + v * 0.66, d + z * 0.86), (x + u * 1.0, y + v * 0.86, d + z * 1.05), (x + u * 1.16, y + v * 1.26, d + z * 1.15)], [8.5, 7, 0.8], 16), "leg" + t, BLACK, "shell")
    X = lambda P: B.back(P)[0]; dep = lambda P: P @ N; poly = lambda O, front=0.0, soft=1.3: (lambda P: smoothstep(soft, -soft, U.apart(X(P), O)) * (P @ N > front))
    HN = ["neck", "head"]; b.paint(lambda P: 0.5 * smoothstep(380, 424, X(P)[:, 1]), GREYDK, on=["breast", "body", "thigh"]); b.paint(poly([(196, 168), (212, 214), (206, 260), (212, 300), (238, 330), (264, 300), (268, 250), (258, 206), (250, 178), (226, 160)], -9), WHITE, on=HN + ["breast"]); b.paint(poly([(180, 190), (180, 156), (198, 140), (222, 136), (243, 146), (240, 156), (222, 154), (212, 170), (208, 200), (194, 212)], -9), RED, on=HN); b.paint(lambda P: smoothstep(1.2, -1.2, X(P)[:, 0] - 0.10 * (X(P)[:, 1] - 170) * -1 - 206) * smoothstep(-1.2, 1.2, X(P)[:, 1] - 150) * smoothstep(1.2, -1.2, X(P)[:, 1] - 212), RED, on=["head"])
    b.paint(lambda P: smoothstep(-1.5, 1.5, X(P)[:, 0] - 262 + 0.05 * (X(P)[:, 1] - 200)) * smoothstep(1.5, -1.5, X(P)[:, 1] - 262), BLACK, on=HN)
    b.build(voxel=0.0068, smooth=4, band=0.0032, wband=0.034)
    EYE = [(-0.9, -0.1), (-0.35, 0.25), (0.35, 0.75), (0.8, 0.9), (0.95, 0.1), (0.55, -0.75), (-0.05, -0.95), (-0.65, -0.65)]
    def look(u, v):
        c = np.tile(srgb(WHITE), (len(u), 1)); q = np.hypot((u + 0.02) / 0.62, (v + 0.1) / 0.72); c[q < 1] = srgb(GOLD); c[np.hypot((u + 0.05) / 0.2, (v + 0.08) / 0.42) < 1] = srgb(INK); c[np.hypot(u + 0.2, v - 0.18) < 0.13] = srgb(WHITE); return c
    L_.eyes(b, k, B, [(at(231, 183, 0.0), N * 0.96 - E * 0.2), (at(231, 183, 0.0), -N * 0.96 - E * 0.2)], (0.034, 0.038), EYE, look, WHITE, rimwide=1.1, cut=(0.25, 0.4), shut=0.9, lw=0.2); k.export(out)


if __name__ == "__main__":
    tranquill(*args())
