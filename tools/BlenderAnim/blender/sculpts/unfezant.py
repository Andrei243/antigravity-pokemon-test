# Unfezant sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/unfezant.py -- <the export's Unfezant.glb> <out.glb>
# From its 3D picture, laid out in its pixels on the plane the game's front camera sees (hypno.py's View): a cock pheasant that
# thinks well of himself. A deep dark breast on a long upright neck, a green belly and green breeches over thin grey legs
# with spurs, light wings scalloped in dark, one long barred tail feather thrown up behind; and a rose red mask drawn
# out in a point behind the eye, from which two ribbons of wattles spring over his head and hang to his breast.
# His female (unfezantf.py) has a pale face, a tuft, and brown where he is green: unfezant(src, out, hen).
#
# WRITTEN TO BE GROWN FROM: Flank (a picture's pixels on a body's own side, and on its other side in a mirror) and pane (a smooth
# cushion between two edges drawn in pixels, coloured by fields) serve the lot's other winged ones.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, unit, spline, outward, args, sibling

sc = sibling("sceptile"); hy, lx, lock, so, ball, limb, blob, cutout, Z, plume, Head = sc.hy, sc.lx, sc.lock, sc.so, sc.ball, sc.limb, sc.blob, sc.cutout, sc.Z, sc.plume, sc.Head
um = hy.um; cushion = sibling("prinplup").cushion


class Flank:
    """The side of a body whose own axes are B (a Head): at(X, Y, s) is the place the picture has at (X, Y) that stands s metres off
    the body's middle plane; far(...) the same place on the other side. back(P): the pixels a place, or its double, has on the
    near side, so that what is painted by them is on both."""

    def __init__(f, V, B):
        f.V, f.B = V, B; f.c, f.a = B.S @ V.E, B.S @ V.N; f.o = B.c @ B.S

    def at(f, X, Y, s):
        X, Y, s = np.broadcast_arrays(np.asarray(X, float), np.asarray(Y, float), np.asarray(s, float)); V = f.V; e = V.m * (X - V.x0) * V.q; d = (s + f.o - e * f.c) / f.a
        return e[..., None] * V.E + d[..., None] * V.N + ((V.g - Y) * V.q + 0.17 * d)[..., None] * Z

    def turn(f, P):
        return P - 2 * ((P @ f.B.S) - f.o)[..., None] * f.B.S

    def far(f, X, Y, s):
        return f.turn(f.at(X, Y, s))

    def back(f, P):
        s = P @ f.B.S - f.o; return f.V.pic(np.where((s < 0)[:, None], f.turn(P), P))


def pane(b, name, bone, at, A, B, high, low, look, n=50, m=27, surface="fur", back=None, **kw):
    """A cushion between the edges A and B, in pixels; at(X, Y, off) places them; look(X, Y) colours it (umbreon's fields);
    back: the colour of the side that looks away from off."""
    (P, F), U, K = cushion(at, A, B, high, low, n=n, m=m, **kw); C = look(U[:, 0], U[:, 1])
    if back is not None:
        C[:-2][np.arange(len(U) - 2) % (2 * m - 2) >= m] = srgb(back)
    b.add(name, outward((P, F)), None, bone, tint=C, fuse=False, surface=surface); return BVHTree.FromPolygons(P.tolist(), F)


def laid(b, name, bone, tree, at, out, marks, lift=0.0016, fine=9.0, surface="skin"):
    """Marks with crisp edges on what stands there already: each (outline in pixels, colour), cast on tree from the side out looks
    to; at(X, Y, 0) is the plane the pixels are read on."""
    o = unit(*out)
    def on(X, Y, l):
        P = at(np.ravel(X), np.ravel(Y), np.zeros(np.size(X))); l = np.ravel(np.broadcast_to(l, np.shape(P)[0])); R = []
        for p, e in zip(P, l):
            h = tree.ray_cast(Vector(p + o * 0.3), Vector(-o))[0]; h = tree.find_nearest(Vector(p))[0] if h is None else h; R.append(np.array(h) + o * e)
        return np.array(R)
    for i, (O, c) in enumerate(marks):
        for _ in range(2):
            O = [tuple(np.array(p) * (1 - t) + np.array(e) * t) for p, e in zip(O, O[1:] + O[:1]) for t in (0.17, 0.83)]
        b.add(f"{name}{i}", outward(cutout(on, O, lift, 0.004, fine)), c, bone, fuse=False, surface=surface)


def poly(b, L, O, colour, on, edge=1.6, k=1.0):
    b.paint(lambda P: k * lx.poly_mask(*L.back(P), O, edge=edge), colour, on=on)


GREY, GREYDK, LIGHT, PALE, ROSE, ROSEDK, GREEN, BROWN, YELLOW, YELLOWDK, CLAW, INK = "#5B6065", "#474B50", "#A3A7AB", "#8B8F94", "#EE4566", "#C93350", "#0D9560", "#96592B", "#F6DE3C", "#DDB92A", "#4B5056", "#17181A"
q = 0.0018
V = hy.View(q, 228, 494)
B = Head(V, V(228, 300, 0.0), 62)
H = Head(V, V(172, 131, 0.055), 65)
SIDE, FACE = Flank(V, B), Flank(V, H)
D = lambda X: -0.53 * (X - 228) * q                  # how near the body's middle plane stands


def add_body(b, coat):
    b.add("breast", B.ball(0, 0.108, 0.0, (0.085, 0.092, 0.122), 8), GREY, "body"); b.add("rump", B.ball(0, -0.05, -0.018, (0.088, 0.137, 0.094), -8), GREY, "body")
    b.add("neck", tube([V(180, 262, D(180)), V(178, 225, 0.05), V(177, 188, 0.052), V(176, 158, 0.054), V(174, 136, 0.055)], np.array([43, 32, 26.5, 27.5, 28]) * q, seg=26, per=8), GREY, "head")
    b.add("skull", H.ball(0, 0, 0, (0.053, 0.06, 0.053)), GREY, "head")
    # breeches, cuffs and shanks
    limb(b, V, "legR", "legR", [(254, 338, -0.01, 32), (263, 364, 0.016, 33), (271, 385, 0.034, 23), (273, 402, 0.04, 12)], GREY); limb(b, V, "legL", "legL", [(212, 336, -0.03, 34), (212, 360, -0.046, 30), (216, 382, -0.05, 20), (218, 398, -0.05, 11)], GREY)
    b.paint(lambda P: smoothstep(-2, 2, SIDE.back(P)[1] - np.interp(SIDE.back(P)[0], [120, 150, 175, 205, 230, 330], [336, 351, 356, 352, 338, 330])) * smoothstep(-0.03, 0.0, 0.42 - P[:, 2]), coat, on=["breast", "rump", "leg"])
    b.paint(lambda P: 0.6 * smoothstep(V(0, 388)[2], V(0, 402)[2], P[:, 2]), GREYDK, on=["leg"]); b.paint(lambda P: 0.45 * smoothstep(0.4, 0.3, P[:, 2]) * (P[:, 2] > 0.26), GREYDK, on=["breast"])


def add_spots(b, tree, coat):
    M = [(so.oval(7.5, 14, (191, 308), n=20), coat), (so.oval(5, 9, (136, 328), n=16), coat), (so.oval(5, 4.5, (177, 337), n=14), coat), ([(193, 349), (201, 324), (210, 320), (224, 332), (222, 353), (205, 357)], coat), ([(133, 340), (146, 343), (158, 353), (149, 357)], coat)]
    for t, at in (("R", SIDE.at), ("L", SIDE.far)):
        laid(b, "spot" + t, "under", tree, at, unit(*(B.S * (0.75 if t == "R" else -0.75) + B.F * 0.66)), M, lift=0.0032)


def add_legs(b):
    for t, S, T, sp, h in (("R", [(273, 398, 0.04, 10.5), (269, 424, 0.04, 7), (267, 446, 0.04, 6.5), (263, 470, 0.042, 9)], [(217, 488, 0.075), (230, 496, 0.1), (256, 502, 0.115)], (296, 437, 0.03), (278, 482, 0.02)), ("L", [(218, 396, -0.05, 10.5), (215, 420, -0.05, 7), (212, 444, -0.05, 6.5), (207, 464, -0.048, 9)], [(156, 477, -0.02), (160, 487, 0.0), (184, 492, 0.015)], (240, 426, -0.06), (226, 474, -0.07))):
        a = "leg" + t; limb(b, V, "shank" + t, a, S, LIGHT, seg=18)
        X, Y, d, _ = S[-1]; limb(b, V, "heel" + t, a, [(X, Y + 6, d, 8), ((X + h[0]) / 2, h[1] - 1, d, 8), (*h, 6)], LIGHT, seg=14)
        for i, (x, y, e) in enumerate(T):
            m = lambda k: (X + (x - X) * k, Y + 8 + (y - Y - 8) * k ** 0.9 - 5 * math.sin(math.pi * k), d + (e - d) * k)
            limb(b, V, f"toe{t}{i}", a, [(*m(0.05), 7.5), (*m(0.38), 6.5), (*m(0.66), 6.8), (*m(0.8), 4.5)], LIGHT, seg=14)
            b.add(f"claw{t}{i}", outward(tube([V(*m(0.66)), V(*m(0.84)), V(x, y + 2, e)], np.array([5.0, 4.2, 0.6]) * q, seg=12, per=5)), CLAW, a, fuse=False, surface="shell")
        x, y, e = sp; b.add("spur" + t, outward(tube([V(S[1][0], S[1][1] + 8, S[1][2]), V(x, y, e)], np.array([5.5, 0.5]) * q, seg=12, per=5)), PALE, a, fuse=False, surface="shell")
        b.add("cuff" + t, outward(tube([V(X_, Y_, d_) for X_, Y_, d_ in ((S[0][0], S[0][1] - 5, S[0][2]), (S[0][0], S[0][1] + 5, S[0][2]), (S[0][0] - 1, S[0][1] + 14, S[0][2]))], np.array([10.5, 11.5, 10]) * q, seg=18, per=5)), GREYDK, a, fuse=False)


def add_wings(b):
    s = lambda X: np.interp(X, [190, 215, 260, 300, 335, 375], [0.078, 0.083, 0.088, 0.083, 0.066, 0.05])
    M = [([(202, 277), (206, 259), (217, 246), (240, 241), (263, 249), (280, 261), (290, 270), (297, 280), (294, 285), (270, 277), (284, 298), (279, 309), (246, 305), (258, 328), (250, 338), (226, 336), (208, 318)], LIGHT),
        ([(302, 272), (316, 284), (326, 299), (328, 316), (321, 333), (304, 345), (278, 348), (252, 343), (272, 343), (277, 332), (270, 320), (292, 322), (302, 311), (297, 287), (310, 296), (310, 283)], LIGHT)]
    A = [(197, 286), (201, 262), (213, 240), (240, 235), (274, 249), (308, 270), (331, 297), (352, 291), (374, 283)]; C = [(197, 286), (202, 312), (218, 335), (246, 351), (285, 359), (316, 353), (343, 328), (362, 304), (374, 283)]
    for t, at, o in (("R", SIDE.at, B.S), ("L", SIDE.far, -B.S)):
        f = lambda X, Y, l, at=at: at(X, Y, s(X) + l); laid(b, "plume" + t, "wing" + t, pane(b, "wing" + t, "wing" + t, f, A, C, 0.026, 0.018, um.fields(GREYDK), n=46, m=21), f, o, M)


def add_tail(b, coat):
    M = [([(333, 222), (371, 235), (357, 260), (339, 272), (338, 246), (325, 258), (312, 264), (321, 240)], LIGHT), ([(346, 201), (384, 212), (378, 225), (339, 212)], LIGHT), ([(365, 183), (394, 192), (390, 205), (355, 194)], LIGHT),
        ([(374, 172), (382, 165), (392, 164), (400, 171), (400, 179), (392, 173), (384, 171)], LIGHT), ([(391, 157), (404, 149), (408, 163), (400, 157)], LIGHT), ([(311, 280), (328, 261), (330, 274), (322, 291)], coat)]
    at = lambda X, Y, l: V.E * ((np.asarray(X) - V.x0) * q)[:, None] + V.N * (D(np.asarray(X)) + l)[:, None] + Z * ((V.g - np.asarray(Y)) * q + 0.17 * (D(np.asarray(X)) + l))[:, None]
    tree = pane(b, "tail", "tail", at, [(304, 292), (306, 262), (316, 235), (336, 205), (364, 172), (393, 148), (419, 131)], [(304, 292), (326, 296), (350, 281), (372, 255), (387, 230), (401, 200), (412, 168), (419, 131)], 0.012, 0.012, um.fields(GREY), n=44, m=17)
    laid(b, "bar", "tail", tree, at, V.N, M); laid(b, "barb", "tail", tree, at, -V.N, M)


MASK = [(139, 158), (142, 134), (151, 116), (164, 100), (182, 92), (200, 104), (214, 108), (214, 136), (206, 148), (197, 159), (181, 167), (162, 166), (150, 160)]
PALEFACE = [(150, 140), (158, 122), (172, 112), (188, 114), (197, 130), (196, 154), (186, 186), (169, 224), (155, 186)]


def add_head(b, hen):
    poly(b, FACE, [(146, 165), (192, 160), (172, 197), (151, 230)] if not hen else PALEFACE, LIGHT, ["neck", "skull"], edge=1.8)
    b.add("bill", outward(H.tube([(0, 0.036, -0.036, 0.0215), (0, 0.07, -0.037, 0.0185), (0, 0.095, -0.05, 0.012), (0, 0.105, -0.075, 0.0022)], seg=20)), YELLOW, "head", fuse=False, surface="shell")
    b.add("jaw", outward(H.tube([(0, 0.04, -0.05, 0.014), (0, 0.068, -0.053, 0.011), (0, 0.086, -0.062, 0.003)], seg=16)), YELLOWDK, "head", fuse=False, surface="shell")
    if hen:
        b.add("tuft", outward(H.tube([(0, -0.03, 0.036, 0.02), (0, -0.045, 0.062, 0.013), (0, -0.04, 0.084, 0.0018)], seg=16)), GREY, "head", fuse=False); return
    poly(b, FACE, MASK, ROSE, ["neck", "skull"], edge=1.6)
    for t, at in (("R", FACE.at), ("L", FACE.far)):        # the mask's point behind the eye
        pane(b, "point" + t, "head", lambda X, Y, l, at=at: at(X, Y, np.interp(X, [185, 205, 228], [0.047, 0.042, 0.047]) + l), [(184, 128), (193, 118), (209, 112), (228, 113)], [(184, 126), (192, 148), (207, 146), (217, 132), (228, 113)], 0.007, 0.012, um.fields(ROSE), n=22, m=13)
    # the wattles: two flat ribbons
    R = [(168, 110, 0.09, 8), (178, 95, 0.095, 11), (199, 83, 0.11, 9.5), (228, 78, 0.12, 6.5), (257, 89, 0.125, 5), (276, 116, 0.13, 6), (281, 150, 0.135, 6), (270, 184, 0.14, 6.5), (242, 218, 0.146, 7), (210, 247, 0.15, 7), (191, 274, 0.15, 6.5), (183, 307, 0.148, 0.8)]
    L = [(178, 104, 0.0, 7), (186, 84, -0.012, 7), (175, 70, -0.02, 6), (158, 75, -0.02, 6), (147, 98, -0.012, 6), (139, 128, 0.0, 6), (139, 158, 0.02, 6), (132, 186, 0.035, 6.5), (112, 214, 0.045, 6.5), (101, 246, 0.05, 6.5), (99, 274, 0.05, 5.5), (106, 309, 0.05, 0.8)]
    for t, W in (("R", R), ("L", L)):
        A = np.array(W); S = spline(A[:, :3], per=5); r = spline([(i, w, 0) for i, w in enumerate(A[:, 3])], per=5)[:, 1]
        lock(b, "wattle" + t, V.line(S), np.maximum(r, 0.6) * q, V.N * 0.93 + V.E * 0.25 + Z * 0.25, ROSE, "head", f=0.24, fuse=False, seg=12, surface="shell")


EYE = [(-1.05, -0.2), (-0.7, 0.4), (-0.1, 0.86), (0.55, 0.92), (1.0, 0.5), (0.92, -0.2), (0.45, -0.75), (-0.2, -0.85), (-0.75, -0.6)]


def unfezant(src, out, hen=False):
    k = Kit(src, coat="fur"); b = lx.Beast(k); coat = BROWN if hen else GREEN
    add_body(b, coat); add_head(b, hen); add_legs(b); tree = b.skin(0.0064); add_spots(b, tree, coat); add_wings(b); add_tail(b, coat); b.build(voxel=0.0064, smooth=4, band=0.004, wband=0.05)
    o = V(180, 143, 0.4); h = tree.ray_cast(Vector(o), Vector(-unit(*(V.N + 0.17 * Z)))); p = np.array(h[0]); n = unit(*(np.array(h[1]) + V.N * 0.5 + H.S * 0.3)); m = FACE.turn(p[None])[0]; nm = n - 2 * (n @ H.S) * H.S
    lid = [(-1.2, -0.28), (1.2, 0.62), (1.2, 1.3), (-1.2, 1.3)]; line = [(-1.2, -0.42), (1.2, 0.48), (1.2, 0.66), (-1.2, -0.24)]; lids = PALE
    flat = lambda O: [(O[i][0] + (O[(i + 1) % len(O)][0] - O[i][0]) * t, O[i][1] + (O[(i + 1) % len(O)][1] - O[i][1]) * t) for i in range(len(O)) for t in (0, 0.02, 0.5, 0.98)]
    hy.gaze(b, tree, [(p, n), (m, nm)], (0.0285, 0.0235), EYE, [(None, "#F4F4F2", None), (so.oval(0.4, 0.56, (-0.02, -0.18)), "#F3CF2F", None), (so.oval(0.12, 0.34, (0.0, -0.1)), INK, None), (flat(lid), lids, None), (flat(line), INK, None)], INK, brow=(0.1, 0.4), rim=1.1, line=0.3, fine=0.01, base=0.003)
    k.export(out)


if __name__ == "__main__":
    unfezant(*args())
