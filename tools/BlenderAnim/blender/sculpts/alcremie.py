# Alcremie (No. 869) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/alcremie.py -- <the export's Alcremie.glb> <out.glb>
# From its two pictures: a lady whipped out of cream. A peak piped to a curl over a small worried face, a puff and a hanging lock each side with
# a strawberry stuck in it, a gown of one more dollop melting at its hem, and a thin line of pink wound through all of it.
# In the picture's pixels (560) on latias.py's shortened Board; the cream and the sweet are the caller's.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
INK = "#17131A"
#         cream      its shade  its swirl  the peak's tip, the locks' ends, the hem
VANILLA = ("#FBF4D8", "#E6D8AC", "#F2A8C0", None, None, None)
#         the eye's colour, its pupil, its rim, the marks on the brow
STRAWBERRY = ("#E8505C", "#8E1C2A", "#5E1420", "#C03040")
B = L_.Short(278, 548, 0.0020, 0.92); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])
SPOTS = (((171, 262, 0.095), -0.25), ((364, 236, 0.075), 0.30))


def soft(P, n=2):
    """An outline with its corners rounded off."""
    P = [np.array(p, float) for p in P]
    for _ in range(n): P = [q for a, c in zip(P, P[1:] + P[:1]) for q in (a * 0.75 + c * 0.25, a * 0.25 + c * 0.75)]
    return [tuple(p) for p in P]


def strk(P, pts, w, soft=1.1):
    """How much of a drawn line lies on each point of the picture."""
    m = np.full(len(P), 1e9)
    for a, c in zip(pts, pts[1:]): a, c = np.array(a, float), np.array(c, float); f = np.clip(((P - a) @ (c - a)) / ((c - a) @ (c - a)), 0, 1); m = np.minimum(m, np.linalg.norm(P - a - f[:, None] * (c - a), axis=1))
    return smoothstep(soft, -soft, m - w)


def strawberries(J):
    for i, ((x, y, d), r) in enumerate(SPOTS):
        t = unit(*(UP * 0.55 + E * r * 1.8 + N * 0.35)); c = np.array(at(x, y, d)) + t * 12 * Q; s = unit(*np.cross(t, N)); f = np.cross(s, t); J(f"berry{i}", tube([c - t * 30 * Q, c - t * 14 * Q, c + t * 8 * Q, c + t * 25 * Q, c + t * 33 * Q], [14 * Q, 30 * Q, 29 * Q, 17 * Q, 6 * Q], seg=30, per=8), "head", "#EC4A5E", "skin")
        for j in range(9): a = j * 2.4; h = -16 + 4.6 * j; w = np.interp(h, [-30, -14, 8, 25], [15, 30.2, 29.2, 17.4]); p = c + t * h * Q + (s * math.cos(a) + f * math.sin(a)) * w * Q; J(f"seed{i}{j}", ell(p, (2.6 * Q, 2.6 * Q, 4 * Q), sub=2), "head", "#7E2A1E", "skin")


def alcremie(src, out, cream=VANILLA, sweet=STRAWBERRY, sweets=strawberries):
    CREAM, SHADE, SWIRL, TIP, ENDS, HEM = cream; IRIS, DEEP, RIM, DOTS = sweet
    k = Kit(src, coat="skin"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=CREAM: b.add(n, s, c, bone); T = lambda L, R, sg=28: tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=9); J = lambda n, s, bone, c, m="skin": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    A("peak", T([(274, 262, -0.02), (270, 214, -0.01), (268, 176, 0.0), (244, 148, 0.0), (212, 136, 0.0), (178, 142, 0.0)], [82, 78, 54, 30, 15, 1.4], 44), "head"); A("face", ell(at(282, 328, 0.035), (50 * Q, 46 * Q, 48 * Q), sub=5), "head")
    A("puffL", T([(222, 266, 0.03), (184, 278, 0.045)], [52, 53], 38), "head"); A("puffR", T([(326, 244, 0.02), (358, 252, 0.03)], [52, 50], 38), "head"); A("lockL", T([(196, 324, 0.0), (168, 376, 0.02), (166, 404, 0.025)], [40, 53, 42], 40), "head"); A("lockR", T([(356, 304, 0.0), (384, 352, 0.01), (394, 378, 0.015)], [40, 50, 41], 40), "head")
    A("shoulder", T([(282, 368, 0.0), (280, 398, 0.0)], [44, 53], 38)); A("gown", ell(at(279, 470, 0.0), (87 * Q, 84 * Q, 66 * Q), sub=6)); c = np.array(at(264, 540, 0.0))
    V = [c + UP * 13 * Q]; n_ = 60; rad = lambda a: (112 + 9 * math.sin(3 * a + 0.6) + 7 * math.sin(7 * a + 1.1)) * Q; [V.extend([c + (E * math.cos(a) + N * math.sin(a) * 0.92) * rad(a) * f + UP * z * Q for a in np.linspace(0, 2 * math.pi, n_ + 1)[:-1]]) for f, z in ((0.60, 12), (0.90, 7), (1.0, 0), (0.95, -6))]; V.append(c - UP * 7 * Q); m_ = len(V) - 1; F = [[0, 1 + j, 1 + (j + 1) % n_] for j in range(n_)] + [[1 + i * n_ + j, 1 + (i + 1) * n_ + j, 1 + (i + 1) * n_ + (j + 1) % n_, 1 + i * n_ + (j + 1) % n_] for i in range(3) for j in range(n_)] + [[m_, 1 + 3 * n_ + (j + 1) % n_, 1 + 3 * n_ + j] for j in range(n_)]; A("puddle", outward((np.array(V), F)))
    # the fringe, the arms
    for i, (x, y, u, v) in enumerate(((248, 298, 244, 318), (266, 296, 264, 322), (286, 294, 290, 324), (308, 292, 312, 312))): J(f"fringe{i}", T([(x, y - 12, 0.105), (x, y + 2, 0.132), (u, v, 0.134)], [12, 13, 1.4], 20), "head", CREAM, "skin")
    J("armL", T([(232, 402, 0.045), (238, 424, 0.095), (262, 412, 0.125), (280, 402, 0.130)], [20, 18, 13, 15], 26), "body", CREAM, "skin"); [J(f"fingL{i}", T([(280, 402 + 7 * i, 0.130), (296, 396 + 10 * i, 0.128)], [8, 6], 16), "body", CREAM, "skin") for i in (-1, 0, 1)]; J("armR", T([(326, 408, 0.030), (346, 430, 0.055), (360, 450, 0.080), (364, 462, 0.085)], [18, 17, 13, 14], 26), "body", CREAM, "skin"); [J(f"fingR{i}", T([(364 + 7 * i, 462, 0.087), (366 + 9 * i, 480, 0.084)], [7.5, 5], 16), "body", CREAM, "skin") for i in (-1, 0, 1)]
    sweets(J)
    X = lambda P: B.back(P)[0]; dep = lambda P: P @ N; poly = lambda O, front=0.0, soft=1.3: (lambda P: smoothstep(soft, -soft, U.apart(X(P), O)) * (P @ N > front))
    ez = lambda a, c, P: smoothstep(a, c, X(P)[:, 1])
    if TIP: b.paint(lambda P: smoothstep(210, 160, X(P)[:, 1]), TIP, on=["peak"])
    if ENDS: b.paint(lambda P: ez(346, 392, P), ENDS, on=["lock"])
    if HEM: b.paint(lambda P: ez(470, 520, P), HEM, on=["gown", "puddle"])
    if not HEM: b.paint(lambda P: 0.5 * ez(500, 548, P), SHADE, on=["puddle", "gown"])
    bend = lambda pts: [tuple(np.interp(t, range(len(pts)), [p[j] for p in pts]) for j in (0, 1)) for t in np.linspace(0, len(pts) - 1, 24)]
    def ease(pts):
        Z_ = np.array(bend(pts))
        for _ in range(14): Z_[1:-1] = (Z_[:-2] + 2 * Z_[1:-1] + Z_[2:]) / 4
        return [tuple(p) for p in Z_]
    W_ = lambda pts, w, on: b.paint(lambda P: strk(X(P), ease(pts), w), SWIRL, on=on)
    for L, w in (([(214, 142), (238, 162), (244, 186), (238, 204)], 3.6), ([(284, 164), (306, 192), (304, 226), (286, 250)], 5.5), ([(334, 206), (330, 232), (318, 252)], 3.6), ([(204, 178), (206, 208), (196, 234)], 3.2)): W_(L, w, ["peak"])
    for L, w in (([(140, 300), (170, 312), (202, 306), (226, 286)], 4), ([(228, 238), (240, 256), (238, 278)], 3.6), ([(310, 262), (344, 282), (384, 280), (400, 262)], 4), ([(312, 216), (302, 236), (308, 258)], 3.4)): W_(L, w, ["puff"])
    for L, w in (([(214, 340), (212, 378), (190, 410), (172, 430)], 4.4), ([(130, 364), (150, 348), (184, 340)], 3.4), ([(344, 330), (348, 370), (368, 398), (392, 412)], 4.4), ([(366, 316), (402, 338), (426, 372)], 3.4)): W_(L, w, ["lock"])
    for L, w in (([(326, 384), (312, 402), (278, 420), (248, 428)], 4), ([(304, 412), (270, 444), (252, 484), (252, 526)], 5), ([(222, 444), (204, 470), (200, 500)], 3.6), ([(354, 470), (350, 500), (330, 524)], 4)): W_(L, w, ["shoulder", "gown"])
    from mathutils import Vector
    tree = b.skin(0.007, 4); on = lambda x, y: (lambda h: 0.0 if h is None else 0.6 - (Vector(at(x, y, 0.6)) - h).length)(tree.ray_cast(Vector(at(x, y, 0.6)), Vector(-N))[0]); Z = sibling("zekrom"); Z.B, Z.Q, Z.at = B, Q, at
    for i, (x, y) in enumerate(((258, 318), (300, 312), (284, 364))): h = tree.ray_cast(Vector(np.array(at(x, y, 0.5))), Vector(-N))[0]; J(f"dot{i}", ell(np.array(h), (3.4 * Q, 3.4 * Q, 3.4 * Q), sub=3), "head", DOTS, "skin")
    b.build(voxel=0.0072, smooth=5, band=0.003, wband=0.040)
    EYE = [(math.cos(t), math.sin(t)) for t in np.linspace(0, 2 * math.pi, 25)[:-1]]
    def look(u, v):
        c = np.tile(srgb(IRIS), (len(u), 1)); c[np.hypot((u + 0.05) / 0.30, (v + 0.02) / 0.52) < 1] = srgb(DEEP); c[np.hypot((u + 0.05) / 0.36, (v - 0.56) / 0.26) < 1] = srgb("#FFFFFF"); return c
    L_.eyes(b, k, B, [(at(306, 335, 0.1), N * 0.96 + E * 0.22), (at(252, 343, 0.1), N * 0.88 - E * 0.42)], (0.0235, 0.036), EYE, look, CREAM, rimwide=1.0, cut=(0.25, 0.4), shut=1.1, lw=0.22); k.export(out)


if __name__ == "__main__":
    alcremie(*args())
