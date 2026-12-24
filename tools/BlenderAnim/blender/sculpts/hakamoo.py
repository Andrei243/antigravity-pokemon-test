# Hakamo-o (No. 783) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/hakamoo.py -- <the export's Hakamo-o.glb> <out.glb>
# From its two pictures: a young dragon that has learnt to strike a pose. A heart of a crest, a collar of scales, a grey body wired with muscle
# and one arm flung out in its sleeve of gold, the other a shield as long as its leg, red at the boss. In the picture's
# pixels (560) on latias.py's shortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
GREY, GREYLT, GREYDK, DARK, DARKLT, GOLD, GOLDLT, GOLDDK, RED, WHITE, EYE_, INK = "#A8A6AC", "#D2D0D6", "#74727A", "#5A585E", "#807E86", "#E4C04A", "#F8E690", "#A68624", "#DE6450", "#FAFAFA", "#D8503A", "#17131A"
B = L_.Short(280, 546, 0.00184, 0.86); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def soft(P, n=2):
    """An outline with its corners rounded off."""
    P = [np.array(p, float) for p in P]
    for _ in range(n): P = [q for a, c in zip(P, P[1:] + P[:1]) for q in (a * 0.75 + c * 0.25, a * 0.25 + c * 0.75)]
    return [tuple(p) for p in P]


def hakamoo(src, out):
    k = Kit(src, coat="scales"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=GREY: b.add(n, s, c, bone); T = lambda L, R, sg=28: tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=9); J = lambda n, s, bone, c, m="skin": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    A("chest", T([(276, 296, 0.0), (276, 340, 0.0), (266, 390, 0.0)], [50, 46, 44], 36)); A("hips", ell(at(262, 408, 0.0), (58 * Q, 50 * Q, 46 * Q), sub=5)); A("neck", T([(270, 296, 0.0), (268, 252, 0.0)], [24, 25], 28), "head"); A("head", ell(at(268, 192, 0.0), (48 * Q, 44 * Q, 46 * Q), sub=5), "head"); A("beak", T([(248, 192, 0.0), (226, 204, 0.0), (218, 222, 0.0)], [40, 28, 16], 28), "head"); A("chin", T([(262, 224, 0.0), (240, 234, 0.0)], [24, 14], 24), "head")
    # the crest: scale on scale, and a small one at its ear
    for i, (x, y, rx, ry, z, col) in enumerate(((270, 110, 44, 46, 0.0, GOLD), (266, 124, 34, 34, 0.030, GOLDLT), (260, 146, 24, 22, 0.052, GOLD))): c = np.array(at(x, y, z)); J(f"crest{i}", hull([c + (E * math.cos(a) * rx * (1 if math.sin(a) > -0.2 else 0.82) + UP * math.sin(a) * ry) * f * Q + N * w * Q for a in np.linspace(0, 2 * math.pi, 25)[:-1] for f, w in ((1.0, 0), (0.72, 13), (0.72, -13))], merge=8), "head", col, "shell")
    [J(f"ear{s}{i}", T([(300, 184, 0.05 * s), ((300 + u) / 2, (184 + v) / 2, 0.075 * s), (u, v, 0.08 * s)], [13, 10, 1.5], 18), "head", GREY, "scales") for s in (1, -1) for i, (u, v) in enumerate(((326, 152), (336, 174)))]
    # the collar of scales
    for i, (x, y, z, r, col) in enumerate(((272, 246, 0.058, 20, GOLDLT), (270, 274, 0.066, 21, GOLDLT), (300, 262, 0.02, 19, GOLD), (244, 262, 0.03, 19, GOLD), (292, 280, 0.045, 18, GOLD), (250, 280, 0.052, 18, GOLD), (304, 268, -0.03, 19, GOLD), (240, 268, -0.03, 19, GOLD), (272, 266, -0.06, 22, GOLD))): c = np.array(at(x, y, z)); d = unit(*(c - np.array(at(270, y - 6, 0.0)))) * 0.9 + UP * 0.2; d = unit(*d); s = unit(*np.cross(d, UP)); u = np.cross(s, d); J(f"scale{i}", hull([c + (s * math.cos(a) + u * math.sin(a)) * r * f * Q + d * w * Q for a in np.linspace(0, 2 * math.pi, 19)[:-1] for f, w in ((1.0, 0), (0.7, 6), (0.8, -10))], merge=6), "head", col, "shell")
    # muscle on the front, shoulders
    for i, (x, y, z, r) in enumerate(((256, 318, 0.068, 21), (294, 318, 0.068, 21), (266, 350, 0.066, 16), (290, 350, 0.060, 15), (262, 378, 0.062, 16), (284, 378, 0.058, 15))): A(f"brawn{i}", ell(at(x, y, z), (r * Q, 13 * Q, r * 0.92 * Q), sub=4))
    A("shR", ell(at(326, 296, 0.0), (32 * Q, 34 * Q, 27 * Q), sub=4), "armR"); A("shL", ell(at(222, 296, 0.045), (34 * Q, 34 * Q, 29 * Q), sub=4), "armL")
    # the arm flung out: dark, gold scales down its upper side, claws
    A("armR", T([(330, 298, 0.0), (376, 324, 0.02), (416, 352, 0.035), (440, 370, 0.04)], [22, 24, 29, 28], 30), "armR", DARK)
    for i, f in enumerate(np.linspace(0.1, 1.0, 6)): x, y, z = [np.interp(f, [0, 0.4, 0.8, 1], q) for q in ((336, 376, 420, 446), (300, 324, 356, 372), (0.0, 0.02, 0.036, 0.04))]; c = np.array(at(x + 14, y - 20, z)); d = unit(*(np.array(at(440, 370, 0.0)) - np.array(at(330, 298, 0.0)))); up = unit(*np.cross(np.cross(d, UP), d)); J(f"sleeve{i}", hull([c + d * a * Q + N * b_ * Q + up * h * Q for a, b_, h in ((-20, -20, -10), (-20, 20, -10), (16, -30, -4), (16, 30, -4), (28, -12, 2), (28, 12, 2), (-16, 0, 12), (14, 0, 18), (34, 0, 6), (-14, -26, -26), (-14, 26, -26), (18, -33, -24), (18, 33, -24))], merge=4), "armR", GOLD, "shell")
    [J(f"clawR{i}", T([(446, 376, 0.04 + z), ((446 + u) / 2 + 6, (376 + v) / 2, 0.045 + z), (u, v, 0.05 + z)], [14, 11, 1], 18), "armR", GOLD, "shell") for i, (u, v, z) in enumerate(((474, 374, -0.012), (464, 400, 0.0), (440, 424, 0.014), (414, 426, 0.024)))]
    # the shield arm
    A("armL", T([(214, 304, 0.075), (190, 342, 0.10), (182, 380, 0.11)], [23, 22, 24], 26), "armL"); [J(f"hoop{i}", lathe(np.array(at(*p)) - v_ * 8 * Q, v_, [(0, 0), (27 * Q, 0), (31 * Q, 5 * Q), (29 * Q, 16 * Q), (0, 18 * Q)], seg=32), "armL", GOLD, "shell") for i, p in enumerate(((198, 326, 0.09), (188, 352, 0.104))) for v_ in [unit(*(np.array(at(182, 380, 0.11)) - np.array(at(214, 304, 0.075))))]]
    c = np.array(at(206, 446, 0.135)); ax = unit(*(np.array(at(232, 512, 0.135)) - np.array(at(178, 380, 0.135)))); s = unit(*np.cross(ax, N)); el = lambda rx, ry, w, o=(0, 0): [c + (s * (math.cos(a) * rx + o[0]) + ax * (math.sin(a) * ry + o[1])) * Q + N * w * Q for a in np.linspace(0, 2 * math.pi, 33)[:-1]]; J("shield", hull(el(42, 84, 0) + el(30, 68, 20) + el(38, 78, -14), merge=10), "armL", GOLD, "shell"); J("boss", hull(el(20, 34, 19, (0, -22)) + el(17, 30, 25, (0, -22)), merge=8), "armL", RED, "shell"); [J(f"clawL{i}", T([(x, y, 0.14), (u * 0.5 + x * 0.5 + 3, (y + v) / 2, 0.15), (u, v, 0.145)], [12, 10, 1], 16), "armL", GOLD, "shell") for i, (x, y, u, v) in enumerate(((240, 478, 272, 482), (244, 500, 264, 526), (232, 512, 238, 540), (214, 514, 208, 538)))]
    # legs: wide stance, dark below the knee
    A("legL", T([(240, 414, 0.02), (176, 432, 0.03), (138, 450, 0.03), (128, 498, 0.035)], [52, 44, 27, 22], 32), "legL"); A("legR", T([(286, 414, -0.01), (336, 420, 0.0), (318, 460, -0.01), (296, 500, -0.01)], [52, 40, 27, 23], 32), "legR")
    for t, x, y, d in (("L", 122, 516, 0.04), ("R", 290, 512, 0.0)): A("foot" + t, T([(x + 4, y - 8, d), (x - 8, y, d + 0.02)], [25, 21], 24), "leg" + t, DARK); [J(f"toe{t}{i}", T([(x - 14 + 17 * i, y + 2, d + 0.03 + 0.012 * i), (x - 22 + 19 * i, y + 12, d + 0.05 + 0.012 * i), (x - 28 + 21 * i, y + 27, d + 0.056 + 0.012 * i)], [12, 10, 1], 16), "leg" + t, GOLD, "shell") for i in range(3)]
    A("tail", T([(236, 410, -0.06), (170, 396, -0.10), (128, 344, -0.11), (118, 276, -0.11), (130, 220, -0.11), (148, 190, -0.11)], [38, 33, 27, 20, 12, 8], 30), "tail"); [J(f"leafT{i}", hull([np.array(at(152, y, -0.11 + z)) + (unit(*(E * 0.55 + UP * 0.83)) * math.sin(a) * ry + unit(*(E * 0.83 - UP * 0.55)) * math.cos(a) * rx) * f * Q + N * w * Q for a in np.linspace(0, 2 * math.pi, 23)[:-1] for f, w in ((1.0, 0), (0.7, 11), (0.7, -11))], merge=8), "tail", col, "shell") for i, (y, rx, ry, z, col) in enumerate(((176, 23, 34, 0.0, GOLD), (184, 15, 22, 0.018, GOLDLT)))]
    X = lambda P: B.back(P)[0]; dep = lambda P: P @ N; poly = lambda O, front=0.0, soft=1.3: (lambda P: smoothstep(soft, -soft, U.apart(X(P), O)) * (P @ N > front))
    b.paint(lambda P: smoothstep(-1.3, 1.3, X(P)[:, 1] - 440 + 0.5 * (X(P)[:, 0] - 140)) * (X(P)[:, 0] < 170), DARK, on=["legL"]); b.paint(lambda P: smoothstep(-1.3, 1.3, X(P)[:, 1] - 452), DARK, on=["legR"]); b.paint(lambda P: 0.45 * smoothstep(0.02, -0.12, dep(P)), GREYDK, on=["chest", "hips", "tail", "head"]); b.paint(lambda P: 0.4 * np.exp(-((X(P)[:, 0] - 262) / 26) ** 2 - ((X(P)[:, 1] - 162) / 12) ** 2), GREYLT, on=["head"])
    from mathutils import Vector
    tree = b.skin(0.007, 4); on = lambda x, y: (lambda h: 0.0 if h is None else 0.6 - (Vector(at(x, y, 0.6)) - h).length)(tree.ray_cast(Vector(at(x, y, 0.6)), Vector(-N))[0]); Z = sibling("zekrom"); Z.B, Z.Q, Z.at = B, Q, at
    Z.seams(k, tree, [[(214, 206), (218, 214), (226, 216)], [(218, 228), (240, 226), (258, 216), (276, 222), (296, 212)]], 0.0, "head", 0.0026)
    b.build(voxel=0.0068, smooth=4, band=0.0032, wband=0.034)
    EYE = [(-0.85, -0.5), (-0.3, 0.2), (0.5, 0.95), (0.85, 0.75), (0.75, -0.3), (0.3, -0.95), (-0.45, -0.95)]
    def look(u, v):
        c = np.tile(srgb(WHITE), (len(u), 1)); c[np.hypot((u + 0.18) / 0.3, (v + 0.15) / 0.62) < 1] = srgb(EYE_); c[np.hypot((u + 0.18) / 0.13, (v + 0.15) / 0.4) < 1] = srgb(INK); return c
    L_.eyes(b, k, B, [(at(286, 196, 0.0), N * 0.96 + E * 0.05), (at(286, 196, 0.0), -N * 0.96 + E * 0.05)], (0.033, 0.045), EYE, look, GREY, rimwide=1.14, cut=(0.25, 0.4), shut=0.8, lw=0.2); k.export(out)


if __name__ == "__main__":
    hakamoo(*args())
