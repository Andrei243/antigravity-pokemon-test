# Simisage (No. 512) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/simisage.py -- <the export's Simisage.glb> <out.glb>
# From its two pictures: a street tough under a leaf. A plume of green standing taller than the rest of it, white brows drawn
# down hard, a ruff and trousers torn along every hem, one thumb up and the other hand flung wide. In the picture's pixels
# (560) on latias.py's shortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
GREEN, GREENLT, GREENDK, CREAM, CREAMDK, WHITE, PALE, INK = "#3E9E62", "#78C88C", "#24683E", "#F0CC80", "#C09A50", "#F8F8F6", "#A4E0B8", "#17131A"
B = L_.Short(270, 548, 0.00186, 0.88); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def shag(J, n, c, d, r, count, size, bone, colour, up=None, lift=0.35, flat=1.0, seed=0):
    """A ring of pointed tufts round c, lying along d (a direction) with their tips outward by lift."""
    d = unit(*d); s = unit(*np.cross(d, (0.3, 0.1, 1.0) if abs(d[2]) < 0.9 else (1.0, 0.2, 0.0))); t = np.cross(d, s); c = np.array(c); rs = np.random.RandomState(seed)
    for i in range(count):
        a = i * 2 * math.pi / count + 0.2 * rs.rand(); v = s * math.cos(a) + t * math.sin(a) * flat; w = size * (0.85 + 0.35 * rs.rand()); J(f"{n}{i}", tube([c + v * r * 0.75 - d * w * 0.5, c + v * r * (0.98 + lift * 0.25) + d * w * 0.25, c + v * r * (1 + lift * 0.6) + d * w], [w * 0.42, w * 0.32, 0.0014], seg=12, per=6), bone, colour, "fur")


def soft(P, n=2):
    """An outline with its corners rounded off."""
    P = [np.array(p, float) for p in P]
    for _ in range(n): P = [q for a, c in zip(P, P[1:] + P[:1]) for q in (a * 0.75 + c * 0.25, a * 0.25 + c * 0.75)]
    return [tuple(p) for p in P]


def simisage(src, out):
    k = Kit(src, coat="fur"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=GREEN: b.add(n, s, c, bone); T = lambda L, R, sg=28: tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=9); J = lambda n, s, bone, c, m="skin": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    A("chest", T([(230, 354, 0.0), (238, 386, 0.0), (242, 414, 0.0)], [40, 48, 52], 34)); A("hips", ell(at(242, 432, 0.0), (58 * Q, 48 * Q, 34 * Q), sub=5)); A("head", ell(at(238, 288, 0.0), (76 * Q, 62 * Q, 52 * Q), sub=5), "head"); A("muzzle", ell(at(232, 306, 0.034), (56 * Q, 46 * Q, 31 * Q), sub=5), "head", CREAM)
    # the plume: a bud of leaves
    L = [(236, 268, -0.004), (230, 214, -0.004), (216, 156, -0.004), (196, 104, -0.004), (178, 70, -0.004)]; A("plume", T(L, [64, 65, 52, 28, 2], 40), "head")
    for i, (x, y, d, u, v, r) in enumerate(((286, 226, 0.02, 292, 168, 22), (264, 164, 0.0, 256, 118, 18), (232, 114, 0.01, 218, 76, 15), (170, 190, 0.02, 156, 140, 18), (172, 130, 0.0, 166, 92, 15), (206, 100, 0.03, 196, 72, 13), (250, 200, -0.09, 246, 140, 24), (206, 170, -0.09, 190, 116, 22), (236, 250, -0.10, 250, 196, 26), (190, 230, -0.08, 170, 176, 22))):
        J(f"leaf{i}", T([(x, y + 26, d * 0.8), (x, y - 8, d), (u, v, d * 0.8)], [r * 0.7, r, 0.8], 18), "head", GREEN, "leaf")
    # ears
    pad(b, B, "earL", soft([(160, 268), (136, 246), (104, 240), (82, 254), (80, 278), (96, 300), (124, 312), (152, 306), (168, 292)]), -0.012, GREEN, "earL", thick=0.036, fields=[(soft([(148, 272), (128, 256), (104, 252), (92, 264), (94, 280), (110, 296), (134, 298), (152, 288)]), PALE)]); pad(b, B, "earR", soft([(304, 268), (318, 242), (350, 226), (384, 222), (402, 236), (398, 262), (376, 290), (344, 308), (312, 304)]), -0.012, GREEN, "earR", thick=0.036, fields=[(soft([(320, 270), (330, 252), (354, 238), (382, 234), (390, 244), (382, 262), (360, 282), (334, 292), (320, 286)]), PALE)])
    # brows of white, the ruff
    for t, P in (("R", [(214, 256), (232, 262), (254, 262), (272, 244), (292, 232), (284, 250), (292, 262), (276, 274), (258, 282), (240, 284), (226, 274)]), ("L", [(214, 256), (206, 262), (190, 262), (172, 242), (158, 234), (164, 252), (158, 264), (174, 276), (190, 284), (206, 280)])):
        pad(b, B, "brow" + t, P, lambda u, v: 0.112 - 0.0000105 * (u - 226) ** 2 - 0.0004 * (262 - v), WHITE, "head", thick=0.026)
    shag(J, "ruff", at(228, 336, 0.004), -UP * 0.75, 52 * Q, 15, 0.05, "body", WHITE, lift=1.5, flat=0.85, seed=4); shag(J, "ruffb", at(228, 326, 0.004), -UP * 0.6, 44 * Q, 13, 0.044, "body", WHITE, lift=1.7, flat=0.85, seed=7)
    # arms torn at the wrist, a thumb up, a hand open
    A("armR", T([(282, 348, 0.0), (328, 358, 0.005), (374, 370, 0.01)], [22, 19, 24], 26), "armR"); A("armL", T([(184, 356, 0.0), (152, 384, 0.02), (122, 392, 0.045)], [22, 20, 23], 26), "armL"); shag(J, "cuffR", at(362, 368, 0.01), E * 0.9 - UP * 0.4, 25 * Q, 9, 0.05, "armR", GREEN, lift=0.9, seed=1); shag(J, "cuffL", at(130, 392, 0.04), -E * 0.7 - UP * 0.5 + N * 0.3, 24 * Q, 9, 0.05, "armL", GREEN, lift=0.9, seed=2)
    J("palmR", T([(384, 376, 0.012), (412, 382, 0.016), (436, 388, 0.018)], [17, 25, 20], 24), "armR", CREAM)
    for i, (x, y, d) in enumerate(((470, 352, 0.02), (482, 376, 0.03), (478, 398, 0.03), (456, 414, 0.024), (412, 424, 0.02))):
        o = (432, 384) if i < 4 else (412, 390); J(f"fingR{i}", T([(*o, 0.018), ((o[0] + x) / 2, (o[1] + y) / 2, d), (x, y, d)], [11, 9.5, 8], 18), "armR", CREAM)
    J("palmL", ell(at(130, 380, 0.075), (29 * Q, 27 * Q, 31 * Q), sub=4), "armL", CREAM); J("thumbL", T([(130, 372, 0.085), (131, 346, 0.09), (130, 330, 0.09)], [13, 11, 11], 20), "armL", CREAM); [J(f"fingL{i}", T([(142, 366 + 14 * i, 0.09), (156, 366 + 14 * i, 0.10), (142, 368 + 14 * i, 0.125), (128, 368 + 14 * i, 0.125)], [8, 8.5, 8.5, 7], 16), "armL", CREAM) for i in range(3)]
    # trousers and feet
    for t, L, fx, fy, d in (("R", [(270, 440, 0.0), (312, 468, 0.01), (326, 506, 0.02)], 328, 530, 0.03), ("L", [(214, 440, 0.0), (160, 474, 0.01), (128, 508, 0.02)], 124, 530, 0.03)):
        A("leg" + t, T(L, [40, 31, 29], 28), "leg" + t); shag(J, "hem" + t, at(L[2][0], L[2][1] - 2, L[2][2]), -UP * 0.6, 29 * Q, 10, 0.042, "leg" + t, GREEN, lift=1.3, seed=3); J("foot" + t, ell(at(fx, fy, d + 0.01), (38 * Q, 40 * Q, 18 * Q), sub=4), "leg" + t, CREAM); [J(f"toe{t}{i}", ell(at(fx + 21 * i, fy + 2, d + 0.075 - 0.012 * abs(i)), (13.5 * Q, 17 * Q, 14 * Q), sub=4), "leg" + t, CREAM) for i in (-1, 0, 1)]
    shag(J, "waist", at(240, 424, 0.0), UP, 53 * Q, 15, 0.05, "body", GREEN, lift=0.75, seed=6)
    A("tail", T([(250, 450, -0.075), (284, 490, -0.12), (340, 496, -0.13), (372, 456, -0.12), (380, 396, -0.10), (380, 356, -0.09)], [13, 13, 12, 12, 12, 13], 22), "tail"); [J(f"tuft{i}", T([(382, 372, -0.09), ((382 + x) / 2, (372 + y) / 2, -0.09 + z), (x, y, -0.09 + z)], [11, 19, 13], 20), "tail", GREENDK, "leaf") for i, (x, y, z) in enumerate(((350, 338, 0.0), (376, 312, 0.012), (408, 300, 0.0), (416, 340, 0.012), (386, 330, -0.045)))]
    X = lambda P: B.back(P)[0]; dep = lambda P: P @ N; poly = lambda O, front=0.0, soft=1.3: (lambda P: smoothstep(soft, -soft, U.apart(X(P), O)) * (P @ N > front))
    b.paint(lambda P: 0.5 * smoothstep(250, 90, X(P)[:, 1]), GREENLT, on=["plume"]); b.paint(poly([(212, 336), (262, 336), (284, 420), (270, 440), (212, 440), (192, 420)], 0.0), CREAM, on=["chest", "hips"]); b.paint(lambda P: 0.45 * smoothstep(0.02, -0.10, dep(P)), GREENDK, on=["chest", "hips", "head", "leg", "arm"]); [b.paint(lambda P, x=x, y=y, r=r: smoothstep(1.12, 0.9, np.hypot((X(P)[:, 0] - x + 0.2 * (X(P)[:, 1] - y)) / r, (X(P)[:, 1] - y) / (r * 2.6))) * (dep(P) > 0), CREAM, on=["plume"]) for x, y, r in ((201, 233, 6.5), (187, 243, 4), (224, 240, 4))]
    from mathutils import Vector
    tree = b.skin(0.007, 4); on = lambda x, y: (lambda h: 0.0 if h is None else 0.6 - (Vector(at(x, y, 0.6)) - h).length)(tree.ray_cast(Vector(at(x, y, 0.6)), Vector(-N))[0]); Z = sibling("zekrom"); Z.B, Z.Q, Z.at = B, Q, at
    J("nose", ell(at(216, 312, on(216, 312) + 0.001), (8 * Q, 5 * Q, 5.5 * Q), sub=3), "head", INK); Z.seams(k, tree, [[(192, 316), (204, 324), (216, 322), (232, 326), (250, 320)]], 0.0, "head", 0.0028)
    b.build(voxel=0.0068, smooth=4, band=0.0032, wband=0.03)
    EYE = [(-0.85, 0.2), (0.0, 0.62), (0.8, 0.95), (0.95, 0.0), (0.6, -0.75), (0.0, -0.95), (-0.65, -0.65)]
    def look(u, v):
        c = np.tile(srgb(WHITE), (len(u), 1)); c[np.hypot((u + 0.12) / 0.46, (v + 0.12) / 0.62) < 1] = srgb(INK); c[np.hypot(u + 0.2, v - 0.16) < 0.16] = srgb(WHITE); return c
    L_.eyes(b, k, B, [(at(252, 290, 0.0), N * 0.96 + E * 0.2), (at(188, 290, 0.0), N * 0.94 - E * 0.3)], (0.0315, 0.036), EYE, look, CREAM, rimwide=1.1, cut=(0.25, 0.35), shut=0.9, lw=0.22); k.export(out)


if __name__ == "__main__":
    simisage(*args())
