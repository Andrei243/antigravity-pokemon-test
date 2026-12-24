# Electrike (No. 309) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/electrike.py -- <the export's Electrike.glb> <out.glb>
# From its two pictures: a green pup shaped by its own speed. The skull runs back in a long blade, a yellow flash runs
# from its snout past the eye along a second; low on bent legs and barking, tail up in two points. In the picture's
# pixels (560) on latias.py's shortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
GREEN, GREENLT, GREENDK, YELLOW, MOUTH, TONGUE, WHITE, INK = "#6CBC7E", "#A2DCA8", "#3C8452", "#F2CE4C", "#A83040", "#EC8088", "#FAFAF8", "#17131A"
B = L_.Short(283, 546, 0.0019, 0.72); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def electrike(src, out):
    k = Kit(src, coat="fur"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=GREEN: b.add(n, s, c, bone); T = lambda L, R, sg=28: tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=9); J = lambda n, s, bone, c, m="skin": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    A("chest", ell(at(292, 404, 0.0), (84 * Q, 70 * Q, 76 * Q), sub=5)); A("trunk", T([(292, 396, 0.0), (360, 384, 0.0), (420, 388, 0.0)], [70, 66, 70], 36)); A("rump", ell(at(430, 396, 0.0), (68 * Q, 64 * Q, 74 * Q), sub=5)); A("neck", T([(196, 372, 0.0), (250, 386, 0.0)], [62, 68], 34), "head")
    A("skull", ell(at(178, 348, 0.0), (80 * Q, 66 * Q, 56 * Q), sub=5), "head"); A("snout", T([(150, 368, 0.0), (100, 382, 0.0), (62, 388, 0.0)], [44, 29, 16]), "head"); A("jaw", T([(190, 410, 0.0), (150, 440, 0.0), (112, 462, 0.0)], [44, 30, 15]), "head")
    # the long blade of its skull, the yellow one each side
    pad(b, B, "blade", [(90, 322), (110, 296), (170, 266), (240, 244), (318, 236), (382, 246), (358, 272), (300, 294), (230, 312), (170, 324), (120, 336)], 0.0, GREEN, "head", thick=0.10)
    for s, bn in ((1, "earR"), (-1, "earL")):
        pad(b, B, "flash" + bn, [(168, 330), (230, 300), (300, 284), (360, 282), (408, 290), (380, 320), (322, 358), (260, 384), (204, 388), (190, 360)], lambda u, v, s=s: s * (0.105 + 0.00016 * (u - 200)), YELLOW, bn, thick=0.04, fields=[([(276, 312), (258, 336), (300, 330), (292, 346), (352, 326), (396, 296), (420, 280), (300, 270), (230, 296), (196, 316), (276, 306)], GREEN)])
    for n, L, R, bn in (("foreR", [(300, 416, 0.035), (316, 480, 0.085), (306, 520, 0.095)], (58, 32, 27), "legR"), ("foreL", [(238, 440, -0.05), (184, 484, -0.05), (148, 512, -0.045)], (44, 31, 24), "legL"), ("hindR", [(430, 404, 0.035), (448, 482, 0.078), (448, 518, 0.085)], (64, 33, 28), "hindR"), ("hindL", [(384, 430, -0.07), (384, 480, -0.09), (374, 510, -0.09)], (46, 30, 25), "hindL")):
        A(n, T(L, R), bn); x, y, d = L[-1]; z = 1 if bn == "legL" else 0
        for i in (-1, 0, 1):
            A(f"toe{n}{i}", T([(x - 8, y + 8 + 3 * z, d + i * 0.02), (x - 26, y + 13 + 2 * z, d + 0.006 + i * 0.026)], [15, 11.5], 18), bn)
    J("spur", T([(326, 470, 0.10), (350, 456, 0.10), (366, 448, 0.10)], [14, 8, 0.8], 14), "legR", GREEN, "fur")
    # tail: a yellow point and a green
    for n, L, R, a in (("tail", [(426, 350, 0.0), (456, 300, 0.0), (490, 228, 0.0)], (38, 25, 1), 0.52), ("tailb", [(452, 420, 0.0), (492, 370, 0.0), (516, 298, 0.0)], (40, 24, 1), 2.0), ("tailc", [(400, 340, -0.02), (408, 310, -0.02), (418, 284, -0.02)], (28, 15, 1), 2.0)):
        P = [at(*p) for p in L]; V, F = outward(tube(P, [r * Q for r in R], seg=24, per=9)); S = np.array(C.spline(P, per=14)); i = np.argmin(((V[:, None] - S[None]) ** 2).sum(2), 1); o = V - S[i]; an = np.arctan2(o @ N, o @ E); w = smoothstep(-0.02, 0.02, i / (len(S) - 1) - a - 0.16 * np.abs(((an * 4 / (2 * math.pi)) % 1) * 2 - 1))[:, None]; b.add(n, (V, F), None, "tail", tint=srgb(GREEN) * (1 - w) + srgb(YELLOW) * w, fuse=False, surface="fur")
    X = lambda P: B.back(P)[0]; dep = lambda P: P @ N; poly = lambda O, front=0.0, soft=1.3: (lambda P: smoothstep(soft, -soft, U.apart(X(P), O)) * (P @ N > front))
    HD = ["skull", "snout", "jaw", "neck"]; fl = [(44, 396), (46, 378), (90, 352), (112, 338), (126, 352), (150, 362), (190, 366), (206, 330), (240, 320), (232, 384), (190, 388), (120, 376), (84, 384), (60, 398)]
    b.paint(lambda P: 0.42 * smoothstep(0.0, -0.14, dep(P)), GREENDK); b.paint(lambda P: 0.45 * smoothstep(440, 490, X(P)[:, 1]), GREENDK, on=["chest", "trunk", "rump"]); b.paint(lambda P: smoothstep(1.4, -1.4, U.apart(X(P), fl)), YELLOW, on=HD); b.paint(lambda P: smoothstep(1.4, -1.4, U.apart(X(P), [(126, 408), (166, 408), (160, 432), (140, 462), (108, 466), (118, 438)])), MOUTH, on=HD); b.paint(lambda P: smoothstep(1.4, -1.4, U.apart(X(P), [(152, 426), (156, 436), (140, 456), (116, 462), (130, 440)])), TONGUE, on=HD)
    for s in (1, -1):
        for i, (x, y, z, L) in enumerate(((84, 398, 0.026, 16), (100, 396, 0.034, 13), (106, 458, 0.012, -17), (126, 456, 0.030, -14))):
            J(f"fang{s}{i}", T([(x, y, s * z), (x - 1, y + L * 0.6, s * z), (x - 3, y + L * 1.3, s * z)], [6.5, 5, 0.8], 12), "head", WHITE, "shell")
    b.build(voxel=0.0062, smooth=4, band=0.0035, wband=0.034)
    EYE = [(-1.0, 0.0), (-0.3, 0.35), (0.9, 0.9), (1.0, 0.1), (0.7, -0.8), (-0.3, -0.85), (-0.9, -0.6)]
    def look(u, v):
        c = np.tile(srgb(WHITE), (len(u), 1)); q = np.hypot((u + 0.1) / 0.36, (v + 0.05) / 0.56); c[q < 1] = srgb(INK); c[np.hypot((u + 0.1) / 0.1, (v + 0.05) / 0.3) < 1] = srgb(WHITE); return c
    L_.eyes(b, k, B, [(at(156, 350, 0.0), N * 0.98 - E * 0.1 + UP * 0.1), (at(156, 350, 0.0), -N * 0.98 - E * 0.1 + UP * 0.1)], (0.044, 0.033), EYE, look, YELLOW, rimwide=1.1, cut=(0.2, 0.5), shut=0.9, lw=0.2); k.export(out)


if __name__ == "__main__":
    electrike(*args())
