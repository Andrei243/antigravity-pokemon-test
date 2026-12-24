# Zoroark (No. 571) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/zoroark.py -- <the export's Zoroark.glb> <out.glb>
# From its two pictures: a lean grey fox in a deep crouch, leading with one clawed hand. Over it rolls a crimson mane as
# big as the rest of it, breaking into locks with black points, gathered by a teal bead and let out again as a brush of
# black and red; a black ruff rises to a point behind a narrow face with one long ear. Laid out in the picture's pixels
# on lugia.py's Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, painted = L_.U, L_.C, L_.D, L_.g, L_.painted
GREY, LIGHT, DARK, BLACK, BLACKLT, RED, REDLT, REDDK, TEAL, INK = "#5E6068", "#7C7E88", "#404249", "#2A2834", "#454255", "#B8263A", "#D8485A", "#7E1828", "#48BFC4", "#15141A"
B = U.Board(290, 545, 0.00135, 0.0); Q = B.q; at = B.at


def lock(k, name, L, R, d, bone, tip=0.55, base=RED, end=BLACK, flat=0.7):
    """A lock of the mane: a tube along places of the picture to a point, red to a ragged edge and black from there."""
    P = [at(x, y, e) for (x, y), e in zip(L, d if hasattr(d, "__len__") else [d] * len(L))]; seg = 20; V, F = tube(P, [r * Q for r in R], seg=seg, per=9); V = np.array(V); S = np.array(C.spline(P, per=30)); i = np.argmin(((V[:, None] - S[None]) ** 2).sum(2), 1); t = i / (len(S) - 1); o = V - S[i]; V = V - np.outer((o @ B.N) * (1 - flat), B.N); a = np.arctan2(o @ B.N, o @ np.array([0, 0, 1.0]))
    m = smoothstep(tip - 0.03, tip + 0.03, t + 0.07 * np.sin(5 * a)); c = srgb(base) + (srgb(end) - srgb(base)) * m[:, None]; V, F = outward((V, F)); k.bird.add(name, (V, F), None, bone, tint=c, fuse=False, surface="fur")


def zoroark(src, out):
    k = Kit(src, coat="fur"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=GREY: b.add(n, s, c, bone)
    # the lean trunk, the legs crouched wide
    A("trunk", tube([at(214, 306, 0.02), at(238, 340, 0.02), at(254, 374, 0.02), at(262, 398, 0.02)], [44 * Q, 27 * Q, 30 * Q, 38 * Q], seg=28, per=8))
    LEGS = (("legR", [(276, 388), (326, 424), (374, 462)], [40, 36, 24], [(372, 456), (420, 468), (424, 500), (414, 520)], [23, 17, 17, 21], 0.05, 0.105), ("legL", [(246, 390), (202, 398), (164, 420)], [36, 27, 20], [(166, 416), (200, 434), (216, 452), (200, 472)], [19, 15, 15, 17], -0.015, -0.02))
    for n, L, R, S, W, d0, d1 in LEGS:
        A("thigh" + n, tube([at(x, y, d0 + (d1 - d0) * i / 2) for i, (x, y) in enumerate(L)], [r * Q for r in R], seg=26, per=8), n); A("shin" + n, tube([at(x, y, d1) for x, y in S], [r * Q for r in W], seg=20, per=8), n)
        e = S[-1]; T = ((-34, 22, 0.02), (-8, 28, 0.035), (20, 26, 0.02)) if n == "legR" else ((-44, 14, 0.01), (-30, 22, 0.025), (-4, 22, 0.03))
        for i, (x, y, z) in enumerate(T):
            p, q = np.array(at(e[0] + x * 0.42, e[1] + y * 0.3, d1 + z * 0.6)), np.array(at(e[0] + x, e[1] + y, d1 + z)); A(f"toe{n}{i}", tube([at(*e, d1), p], [15 * Q, 11.5 * Q], seg=14), n); k.add(f"claw{n}{i}", outward(tube([p, (p + q) / 2 + (0, 0, 0.006), q], [9 * Q, 7.5 * Q, 0.8 * Q], seg=14, per=5)), RED, n, fuse=False, surface="shell")
    # the arms: the near one drawn back with a tufted elbow, the far one reaching low before it
    A("armR", tube([at(248, 262, 0.09), at(290, 262, 0.12), at(322, 262, 0.13)], [25 * Q, 18 * Q, 18 * Q], seg=20, per=8), "armR"); A("foreR", tube([at(324, 260, 0.13), at(284, 272, 0.15), at(248, 292, 0.16)], [18 * Q, 20 * Q, 21 * Q], seg=22, per=8), "armR")
    A("armL", tube([at(196, 306, -0.005), at(168, 324, 0.0), at(146, 340, 0.005)], [22 * Q, 13 * Q, 14 * Q], seg=18, per=8), "armL"); A("foreL", tube([at(148, 338, 0.005), at(108, 354, 0.02), at(72, 370, 0.03)], [15 * Q, 20 * Q, 18 * Q], seg=20, per=8), "armL")
    for i, (p, q, r, d, n) in enumerate((((324, 254), (356, 236), 10, 0.13, "armR"), ((326, 262), (362, 254), 9, 0.128, "armR"), ((320, 272), (346, 272), 8, 0.13, "armR"), ((146, 332), (170, 312), 8, 0.0, "armL"), ((152, 344), (176, 338), 7, 0.0, "armL"))):
        A(f"tuft{i}", tube([at(*p, d), at((p[0] + q[0]) / 2, (p[1] + q[1]) / 2, d), at(*q, d)], [r * Q, r * 0.7 * Q, 0.8 * Q], seg=12, per=5), n)
    for n, h, d, T in (("armR", (248, 294), 0.16, ((226, 322), (242, 336), (262, 326))), ("armL", (72, 370), 0.03, ((40, 374), (46, 396), (72, 402)))):
        p = np.array(at(*h, d))
        for i, q in enumerate(T):
            e = np.array(at(*q, d + 0.012)); k.add(f"nail{n}{i}", outward(tube([p + (e - p) * 0.3, p + (e - p) * 0.65 + (0, 0, 0.004), e], [8.5 * Q, 7.5 * Q, 0.8 * Q], seg=14, per=5)), RED, n, fuse=False, surface="shell")
    # the head: a long narrow muzzle, the ear with its red hollow
    A("skull", ell(at(168, 254, 0.06), (42 * Q, 36 * Q, 30 * Q), rot=(0, -18, 0), sub=5), "head"); A("muzzle", tube([at(162, 260, 0.065), at(126, 276, 0.075), at(96, 286, 0.08)], [27 * Q, 16 * Q, 6 * Q], seg=24, per=8), "head")
    A("ear", B.flat(tube([at(176, 242, 0.095), at(196, 212, 0.108), at(214, 170, 0.112)], [18 * Q, 17 * Q, 1.2 * Q], seg=18, per=8), 0.103, 0.6), "earR"); A("earF", B.flat(tube([at(150, 226, 0.0), at(154, 200, -0.005), at(160, 176, -0.005)], [14 * Q, 13 * Q, 1.2 * Q], seg=16, per=8), 0.0, 0.6), "earL")
    k.add("hollow", outward(B.flat(tube([at(184, 236, 0.112), at(198, 212, 0.122), at(209, 188, 0.123)], [6 * Q, 7.5 * Q, 0.6 * Q], seg=14, per=8), 0.119, 0.5)), REDDK, "earR", fuse=False)
    # the black ruff, rising to a point
    lock(k, "ruffA", [(150, 296), (184, 322), (230, 306), (258, 246), (276, 180)], [14, 30, 34, 26, 1], [0.05, 0.078, 0.1, 0.118, 0.112], "body", 9, BLACK, BLACK, 0.6); lock(k, "ruffB", [(148, 288), (172, 316), (214, 330), (246, 322)], [12, 24, 24, 3], [-0.005, -0.015, -0.01, 0.0], "body", 9, BLACK, BLACK, 0.7); lock(k, "ruffC", [(158, 292), (196, 300), (236, 288)], [16, 24, 10], [0.075, 0.1, 0.1], "body", 9, BLACKLT, BLACKLT, 0.5)
    # the mane: one great wave over the back, its locks standing out of it, the bead and the brush
    V, F = tube([at(*p) for p in ((120, 246, 0.05), (142, 196, 0.045), (208, 172, 0.02), (288, 188, 0.0), (344, 242, -0.015), (376, 306, -0.02), (378, 342, -0.02))], [11 * Q, 46 * Q, 66 * Q, 79 * Q, 70 * Q, 43 * Q, 19 * Q], seg=44, per=12); V = np.array(V); X0 = B.back(V)[0]; dd = V @ B.N
    c = np.tile(srgb(RED), (len(V), 1)); c += (srgb(REDLT) - c) * (0.75 * np.exp(-((X0[:, 1] - 140) / 34) ** 2))[:, None]; c += (srgb(REDDK) - c) * (0.7 * smoothstep(-0.02, -0.1, dd))[:, None]; m = smoothstep(312, 322, X0[:, 1] + 9 * np.sin(X0[:, 0] / 5.0)); c += (srgb(BLACK) - c) * m[:, None]
    for s in (0, 1, 2, 3):                                                         # shadows between its strands
        y0 = 176 + 34 * s; c += (srgb(REDDK) - c) * (0.5 * np.exp(-((X0[:, 1] - y0 - 26 * np.sin((X0[:, 0] - 190) / 70)) / 4) ** 2) * (X0[:, 0] > 200) * (X0[:, 0] < 372))[:, None]
    V, F = outward((V, F)); b.add("mane", (V, F), None, "tail", tint=c, fuse=False, surface="fur")
    LK = (([(138, 196), (128, 160), (126, 122)], [22, 15, 1], 0.05, 0.5), ([(176, 150), (190, 112), (202, 82)], [26, 16, 1], 0.03, 0.55), ([(214, 132), (238, 98), (252, 72)], [26, 16, 1], -0.01, 0.55), ([(250, 142), (296, 118), (338, 94)], [30, 20, 1], 0.03, 0.55), ([(304, 158), (356, 134), (404, 104)], [36, 23, 1], 0.0, 0.6),
          ([(342, 204), (410, 196), (482, 218)], [36, 24, 1], 0.02, 0.5), ([(330, 180), (386, 172), (436, 168)], [30, 18, 1], -0.06, 0.55), ([(360, 250), (414, 258), (452, 280)], [30, 17, 1], -0.05, 0.55), ([(278, 150), (300, 112), (300, 82)], [26, 15, 1], -0.06, 0.55))
    for i, (L, R, d, t) in enumerate(LK):
        lock(k, f"lock{i}", L, R, d, "tail", t, flat=0.75)
    k.add("bead", ell(at(378, 354, -0.02), (21 * Q, 21 * Q, 19 * Q), sub=4), TEAL, "tail", fuse=False, surface="shell"); lock(k, "brush", [(378, 366), (396, 402), (448, 420), (494, 398), (518, 362)], [15, 42, 37, 18, 1], -0.02, "tail", 0.62, BLACK, RED, 0.85)
    X = lambda P: B.back(P)[0]; b.paint(lambda P: 0.55 * smoothstep(0.02, -0.12, P @ B.N) + 0.0, DARK); b.paint(lambda P: 0.55 * np.exp(-((X(P)[:, 0] - 330) / 30) ** 2 - ((X(P)[:, 1] - 414) / 18) ** 2), LIGHT, on=["thigh"]); b.paint(lambda P: 0.5 * np.exp(-((X(P)[:, 1] - 252) / 10) ** 2) * (X(P)[:, 0] < 150), LIGHT, on=["muzzle", "skull"])
    ob = b.build(voxel=0.006, smooth=4, band=0.004, wband=0.035); C.share(ob, "armR", "body", 0.8); C.share(ob, "armL", "body", 0.8); C.share(ob, "legR", "body", 0.85); C.share(ob, "legL", "body", 0.85)
    EYE = [(-1.0, -0.7), (-0.4, -0.1), (0.3, 0.45), (1.0, 0.95), (0.85, 0.1), (0.4, -0.55), (-0.3, -0.85)]
    def look(u, v):
        c = np.tile(srgb("#F2F4F6"), (len(u), 1)); q = np.hypot((u + 0.02) / 0.5, (v + 0.16) / 0.7); c[q < 1] = srgb("#37B6D0"); c[q < 0.45] = srgb(INK); return c
    V, F, _ = k.surfaces[k.name]; tree = BVHTree.FromPolygons(V.tolist(), F); where = []
    for q in (1, -1):
        d = unit(*(B.N * q - B.E * 0.34 + np.array([0, 0, 0.1]))); p = tree.ray_cast(Vector(np.array(at(150, 256, 0.06)) + d * 0.3), Vector(-d))[0]; where.append((np.array(p), d))
    D.eyes5(b, k.name, where, (0.0245, 0.0175), EYE, look, GREY, INK, rim=RED, rimwide=1.32, cut=(0.12, 0.5), shut=1.0, lw=0.24); k.export(out)


if __name__ == "__main__":
    zoroark(*args())
