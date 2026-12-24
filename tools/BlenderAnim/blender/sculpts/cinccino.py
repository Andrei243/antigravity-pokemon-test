# Cinccino sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/cinccino.py -- <the export's Cinccino.glb> <out.glb>
# From its 3D picture, laid out in its pixels on the plane the game's front camera sees (hypno.py's View; unfezant.py's pane and
# laid): a small grey chinchilla that wears its own fur as a stole. The head is wider than the body, with great dished ears
# pink inside, fronds before them, tall dark eyes and a smile. The white fur springs in a point from the brow, rolls up
# and over behind each ear like a heart and comes round the neck as thick as an arm; both paws hold it closed, and its
# ends sweep out to either side and curl behind. The fur is one mesh of its own, so that it flows into itself.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, unit, spline, loop, outward, args, sibling

uf = sibling("unfezant"); hy, lx, so, ball, Z, pane, laid = uf.hy, uf.lx, uf.so, uf.ball, uf.Z, uf.pane, uf.laid
GREY, GREYDK, GREYLT, WHITE, WHITEDK, PINK, EYE, EYELT, INK = "#B2B7B6", "#8F9695", "#C6CAC9", "#F8F8FA", "#CFD2DB", "#F3A3B6", "#43322F", "#5E4945", "#2B2322"
q = 0.00108
V = hy.View(q, 242, 498)
DOWN = -unit(*(V.N + 0.17 * Z))


def P(X, Y, d=0.0):
    """A place by its pixels, its depth in pixels too."""
    return V(X, Y, d * q)


def flat(X, Y, d):
    X, Y, d = np.broadcast_arrays(np.asarray(X, float), np.asarray(Y, float), np.asarray(d, float)); return ((X - V.x0) * q)[..., None] * V.E + (d * q)[..., None] * V.N + ((V.g - Y) * q + 0.17 * d * q)[..., None] * Z


def roll(b, name, bone, L, colour, seg=20, **kw):
    """A roll along (X, Y, depth, half its width), all in pixels."""
    b.add(name, outward(tube([P(*p[:3]) for p in L], np.array([p[3] for p in L]) * q, seg=seg, per=7)), colour, bone, **kw)


def lump(b, name, bone, X, Y, d, r, colour, tilt=0.0, **kw):
    a = math.radians(tilt); b.add(name, outward(ball(P(X, Y, d), np.array((r[0], r[2], r[1])) * q, V.E * math.cos(a) - Z * math.sin(a), Z * math.cos(a) + V.E * math.sin(a))), colour, bone, **kw)


def add_body(b):
    b.add("body", hy.turned(V, [(362, 0), (374, 34), (394, 50), (420, 57), (446, 56), (465, 43), (478, 18), (481, 0)], lambda y: 241 + 0 * y, deep=0.9), GREY, "body")
    lump(b, "head", "head", 243, 281, 6, (83, 63, 72), GREY); lump(b, "cheeks", "head", 238, 303, 14, (72, 41, 64), GREY)
    lump(b, "footL", "legL", 218, 481, 26, (15.5, 11.5, 24), GREY); lump(b, "footR", "legR", 256, 487, 30, (17, 13.5, 25), GREY)
    for i, x in enumerate((-9, 1, 10)):
        lump(b, f"toeL{i}", "legL", 218 + x, 486, 46, (6, 6.5, 8), GREY); lump(b, f"toeR{i}", "legR", 256 + x * 1.05, 493, 52, (6.5, 7, 8), GREY)
    b.paint(lambda Q: 0.6 * smoothstep(V(0, 330)[2], V(0, 352)[2], Q[:, 2]), GREYDK, on=["head", "cheeks"]); b.paint(lambda Q: 0.55 * np.maximum(smoothstep(V(0, 440)[2], V(0, 480)[2], Q[:, 2]), smoothstep(V(0, 415)[2], V(0, 385)[2], Q[:, 2])), GREYDK, on=["body"])
    b.paint(lambda Q: 0.7 * np.exp(-(((np.stack(V.pic(Q), 1) - (232, 262)) / (45, 24)) ** 2).sum(1)) * (Q @ V.N > 0), GREYLT, on=["head"])


def add_ears(b):
    R = [(294, 236, 12, 12), (309, 200, 6, 17), (339, 175, -2, 20), (377, 167, -10, 24), (394, 185, -13, 22), (397, 212, -12, 18.5), (387, 242, -6, 17), (365, 268, 2, 14.5), (340, 284, 8, 12.5), (314, 280, 12, 11)]
    L = [(196, 212, 4, 9), (188, 174, -4, 14), (167, 147, -12, 20), (144, 144, -16, 20), (129, 175, -14, 16.5), (125, 210, -10, 13.5), (134, 245, -4, 12), (151, 273, 0, 11), (172, 270, 4, 10)]
    for t, W, A, B in (("R", R, [(312, 282), (300, 244), (312, 204), (342, 178), (386, 168)], [(312, 282), (350, 276), (382, 246), (394, 210), (386, 168)]), ("L", L, [(166, 274), (138, 252), (127, 210), (133, 172), (154, 146)], [(166, 274), (184, 242), (192, 206), (182, 170), (154, 146)])):
        b.add("rim" + t, outward(loop([P(*p[:3]) for p in W], [p[3] * q for p in W], seg=18, per=7)), GREY, "ear" + t, fuse=False, surface="fur")
        deep = (lambda X, Y: np.interp(X, [294, 397], [2, -20])) if t == "R" else (lambda X, Y: np.interp(X, [125, 196], [-18, -8]))
        pane(b, "dish" + t, "ear" + t, lambda X, Y, l, deep=deep: flat(X, Y, deep(X, Y) + np.asarray(l) / q), A, B, 1.5 * q, 13 * q, lambda X, Y: np.tile(srgb(PINK), (len(X), 1)), n=30, m=15, back=GREY)
    for i, (X, Y, d, r, a, t) in enumerate(((319, 238, 28, (13.5, 22, 9), 32, "R"), (330, 267, 26, (18, 9.5, 8), -8, "R"), (330, 284, 24, (10, 5.5, 6), 8, "R"), (174, 221, 24, (10, 24, 8), -10, "L"), (161, 245, 18, (8, 15, 7), -30, "L"), (161, 263, 16, (9, 5, 6), 20, "L"))):
        lump(b, f"frond{i}", "head", X, Y, d, r, GREY, a, fuse=False, surface="fur")


def add_arms(b):
    roll(b, "armR", "armR", [(284, 384, 56, 13), (262, 397, 66, 16), (243, 413, 70, 16.5), (233, 423, 70, 14)], GREY, fuse=False, surface="fur")
    roll(b, "armL", "armL", [(196, 398, 60, 11), (188, 393, 76, 17), (184, 385, 82, 16)], GREY, fuse=False, surface="fur")


def line(*L, w=1.6):
    C = spline([(*p, 0) for p in L], n=11)[:, :2]; T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); N = np.stack([-T[:, 1], T[:, 0]], 1) * w / 2; return [tuple(p) for p in np.vstack([C + N, (C - N)[::-1]])]


def add_smile(b, tree):
    at = lambda X, Y, l: flat(X, Y, np.full(np.size(X), 60.0)); o = -DOWN; g = lambda O: [(221 + u, 322 + v) for u, v in O]
    laid(b, "smile", "head", tree, at, o, [(g(so.oval(3.2, 2.2, n=14)), INK), (line((207, 328), (212, 332.5), (222, 334.5), (231, 332.5), (237, 329)), INK)], lift=0.9 * q, fine=5)
    laid(b, "toes", "under", tree, at, o, [(line((213.5, 482), (214, 490), w=1.3), GREYDK), (line((223, 481), (223, 489), w=1.3), GREYDK), (line((251, 487), (250, 497), w=1.3), GREYDK), (line((262, 487), (261, 497), w=1.3), GREYDK)], lift=0.9 * q, fine=5)


def add_fur(b):
    # two locks from one point on the brow, over and down behind the ears
    roll(b, "lobeR", "head", [(226, 256, 71, 1.5), (240, 224, 58, 11), (262, 186, 25, 25), (300, 158, -22, 33), (345, 158, -52, 34), (384, 200, -62, 32), (386, 258, -58, 28), (352, 312, -48, 22), (310, 345, -40, 20)], WHITE); roll(b, "lobeL", "head", [(224, 256, 71, 1.5), (219, 224, 57, 9), (216, 186, 22, 22), (196, 157, -24, 31), (164, 160, -50, 30), (136, 204, -58, 27), (136, 262, -54, 24), (164, 314, -46, 21), (200, 345, -40, 20)], WHITE)
    # the stole: round the neck, crossed in front, its end hanging
    roll(b, "wrap", "body", [(170, 366, 34, 23), (176, 354, -22, 25), (242, 348, -52, 26), (308, 354, -24, 27), (322, 366, 22, 25)], WHITE); roll(b, "front", "body", [(170, 366, 34, 22), (190, 370, 58, 27), (222, 367, 72, 30), (258, 362, 74, 30), (293, 367, 58, 30), (314, 384, 42, 20), (312, 408, 42, 10), (303, 435, 44, 1)], WHITE)
    roll(b, "sweepR", "body", [(300, 360, -20, 28), (342, 362, -26, 33), (384, 376, -28, 31), (418, 400, -26, 23), (438, 430, -22, 14.5), (433, 457, -16, 8.5), (407, 478, -10, 1)], WHITE); roll(b, "sweepL", "body", [(186, 356, -18, 25), (146, 354, -26, 25), (108, 371, -28, 23), (83, 398, -25, 17.5), (71, 424, -20, 10.5), (86, 448, -14, 1)], WHITE)
    roll(b, "tailL0", "tail", [(215, 410, -46, 20), (172, 409, -52, 19), (134, 418, -48, 15), (104, 448, -40, 1)], WHITE); roll(b, "tailL1", "tail", [(212, 428, -50, 28), (172, 428, -56, 30), (146, 445, -52, 22), (152, 471, -44, 11), (180, 485, -36, 1)], WHITE)
    roll(b, "tailR", "tail", [(262, 420, -48, 30), (302, 420, -56, 37), (322, 442, -54, 28), (312, 468, -46, 16), (284, 482, -38, 1)], WHITE)
    b.paint(lambda Q: 0.75 * smoothstep(-10 * q, -70 * q, Q @ V.N), WHITEDK); b.paint(lambda Q: 0.6 * smoothstep(V(0, 372)[2], V(0, 400)[2], Q[:, 2]) * (Q @ V.N > 20 * q), WHITEDK, on=["front"]); b.paint(lambda Q: 0.5 * smoothstep(V(0, 400)[2], V(0, 470)[2], Q[:, 2]), WHITEDK, on=["sweep", "tail"])
    b.build(voxel=0.0047, smooth=4, name="stole", surface="fur", band=0.004, wband=0.03)


def cinccino(src, out):
    k = Kit(src, coat="fur"); b = lx.Beast(k); add_body(b); tree = b.skin(0.0044); add_ears(b); add_arms(b); add_smile(b, tree); b.build(voxel=0.0044, smooth=4, band=0.0026, wband=0.02)
    E = []
    for X, Y, a in ((267, 298, 0.22), (183, 296, -0.62)):
        h = tree.ray_cast(Vector(P(X, Y, 90) - 0.2 * DOWN), Vector(DOWN)); E.append((np.array(h[0]), unit(*(V.N * math.cos(a) + V.E * math.sin(a) + Z * 0.02))))
    O = [(0, 1.0), (0.42, 0.86), (0.78, 0.4), (0.96, -0.2), (0.96, -0.66), (0.72, -0.94), (0.2, -1.0), (-0.3, -1.0), (-0.78, -0.92), (-0.98, -0.62), (-0.96, -0.1), (-0.74, 0.46), (-0.4, 0.86)]
    low = [(-0.8, -0.86), (-0.84, -0.4), (-0.5, -0.12), (0.0, -0.05), (0.5, -0.12), (0.84, -0.4), (0.8, -0.86), (0.0, -0.95)]
    hy.gaze(b, tree, E, (16 * q, 24 * q), O, [(None, EYE, None), (low, EYELT, None), (so.oval(0.43, 0.38, (0.02, 0.42)), "#FFFFFF", None)], INK, brow=(0.35, 0.3), rim=1.07, line=0.2, fine=0.008, base=0.0006)
    add_fur(b); k.export(out)


if __name__ == "__main__":
    cinccino(*args())
