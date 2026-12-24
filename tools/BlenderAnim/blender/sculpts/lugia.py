# Lugia (No. 249) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/lugia.py -- <the export's Lugia.glb> <out.glb>
# From its two pictures: in flight. A white body heavy at the hips with a blue shield of a belly, a long neck thrust forward
# to a beaked head with its mouth open and a blue blade over each eye, wings that are two great hands (one swept low before
# it, one raised behind), a row of dark blue plates down the back, short thick legs that trail and a long tail with two spikes.
# It is laid out in the picture's own pixels: Board turns a place on the 3D picture and a depth into the model, on the plane
# the game's front camera sees.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, slab, inside, smoothstep, unit, spline, outward, args, sibling

C = sibling("clefairy"); D = sibling("rhydon"); g = D.g
WHITE, SHADE, BLUE, BLUEDK, NAVY, NAVYLT = "#E6EAF1", "#B9C2D3", "#4796DC", "#3277BE", "#1F2C8C", "#3446AE"
MOUTH, TONGUE, INK = "#B8434F", "#E98A92", "#151A33"


class Board:
    """The picture's plane as the front camera sees it: at(X, Y, d) in pixels and a depth toward the viewer in metres."""
    E, N = np.array([0.853, 0.522, 0]), np.array([0.522, -0.853, 0])

    def __init__(s, X0, ground, q, z0=0.0):
        s.X0, s.ground, s.q, s.z0 = X0, ground, q, z0

    def at(s, X, Y, d=0.0):
        return (X - s.X0) * s.q * s.E + d * s.N + np.array([0, 0, (s.ground - Y) * s.q + s.z0])

    def line(s, L):
        return [s.at(*p) for p in L]

    def back(s, P):
        """The pixels and the depth of points of the model."""
        return np.stack([P @ s.E / s.q + s.X0, s.ground - (P[:, 2] - s.z0) / s.q], 1), P @ s.N

    def flat(s, shape, c, k):
        """A shape pressed to the share k of its depth about the depth c."""
        V, F = shape; d = V @ s.N; return V + np.outer((c + (d - c) * k) - d, s.N), F


def apart(Q, poly):
    """The signed distance of the points Q from a closed outline, below nought inside."""
    O = np.array(poly, float); A, B = O, np.roll(O, -1, 0); e = B - A; w = Q[:, None] - A[None]; t = np.clip((w * e).sum(2) / (e * e).sum(1), 0, 1); d = np.sqrt(((w - t[..., None] * e) ** 2).sum(2).min(1))
    y, x = Q[:, None, 1], Q[:, None, 0]; c = ((A[:, 1] > y) != (B[:, 1] > y)) & (x < e[:, 0] * (y - A[:, 1]) / np.where(e[:, 1] == 0, 1e-9, e[:, 1]) + A[:, 0]); return np.where(c.sum(1) % 2 == 1, -d, d)


B = Board(249, 418, 0.00215, 0.02); Q = B.q


def hd(X, Y, d=0.0):
    """A place on the head, which is drawn 1.4 times its size about the neck's end."""
    return B.at(150 + (X - 150) * 1.4, 178 + (Y - 178) * 1.4, 0.05 + d)


def add_body(k):
    A = lambda n, s, bone="body", c=WHITE, **kw: k.add(n, s, c, bone, **kw)
    A("trunk", tube(B.line([(240, 226), (262, 262), (286, 303), (320, 342)]), [36 * Q, 58 * Q, 66 * Q, 44 * Q], seg=34, per=8)); A("breast", ell(B.at(250, 246, 0.02), (0.1, 0.1, 0.1)))
    A("neck", tube(B.line([(256, 240, 0.0), (216, 206, 0.02), (182, 190, 0.035), (152, 178, 0.05)]), [50 * Q, 30 * Q, 23 * Q, 22 * Q], seg=26, per=8))
    A("tail", tube(B.line([(318, 336, -0.03), (362, 362, -0.06), (412, 377, -0.08), (442, 372, -0.09), (460, 356, -0.09)]), [36 * Q, 23 * Q, 14 * Q, 8 * Q, 1.5 * Q], seg=22, per=8), "tail")
    # legs that trail: a round thigh, a short shank and a foot of three toes; the near one is the figure's left (+X)
    for t, th, L, d in (("R", (330, 306, 0.075), [(338, 335, 0.075), (358, 362, 0.075), (372, 380, 0.08)], (0.62, -0.78)), ("L", (243, 330, 0.03), [(256, 345, 0.04), (276, 370, 0.05), (286, 388, 0.055)], (0.3, -0.95))):
        A("thigh" + t, ell(B.at(*th), (0.083 if t == "R" else 0.07, 0.085 if t == "R" else 0.07, 0.115 if t == "R" else 0.085), rot=(0, 18, 0)), "leg" + t); A("shank" + t, tube(B.line(L), [0.056, 0.036, 0.034], seg=20), "leg" + t)
        e = B.at(*L[-1]); f = unit(*(B.E * d[0] + np.array([0, 0, d[1]])))
        for i, a in enumerate((-1, 0, 1)):
            w = unit(*np.cross(f, B.N)); A(f"toe{t}{i}", tube([e + w * 0.016 * a, e + f * 0.036 + w * 0.032 * a, e + f * 0.074 + w * 0.042 * a], [0.022, 0.0185, 0.0125], seg=14), "leg" + t)


def add_wings(k):
    """Two hands: a thick arm, a broad palm pressed flat and blunt fingers."""
    A = lambda n, s, bone, c: k.add(n, B.flat(s, c, 0.62), WHITE, bone); near = lambda X: 150 - (150 - X) * 0.84
    # the one swept low before it
    c = 0.1; A("armL", tube(B.line([(238, 246, 0.02), (196, 256, 0.06), (150, 272, 0.09), (108, 286, c)]), [38 * Q, 22 * Q, 21 * Q, 30 * Q], seg=24, per=8), "wingL", c * 0.6)
    A("palmL", ell(B.at(near(76), 292, c), (43 * Q, 43 * Q, 40 * Q), sub=5), "wingL", c)
    for i, (b, e, r) in enumerate((((96, 262), (80, 236), 16), ((62, 270), (22, 255), 16), ((54, 293), (16, 293), 16.5), ((60, 314), (28, 332), 16), ((92, 322), (86, 344), 15.5))):
        b, e = (near(b[0]), b[1]), (near(e[0]), e[1])
        A(f"fingerL{i}", tube(B.line([(*b, c), ((b[0] + e[0]) / 2, (b[1] + e[1]) / 2, c), (*e, c)]), [r * 1.1 * Q, r * Q, r * 0.92 * Q], seg=18, per=6), "wingL", c)
    # the one raised behind it
    c = -0.09; A("armR", tube(B.line([(262, 232, -0.02), (300, 194, -0.05), (342, 172, -0.08), (384, 168, c)]), [40 * Q, 27 * Q, 25 * Q, 36 * Q], seg=24, per=8), "wingR", c * 0.6)
    A("palmR", ell(B.at(402, 158, c), (39 * Q, 39 * Q, 68 * Q), sub=5), "wingR", c)
    for i, (L, r) in enumerate((([(420, 112), (412, 82), (386, 66)], 17), ([(396, 112), (376, 98), (350, 94)], 16.5), ([(386, 140), (364, 136), (340, 136)], 16.5), ([(388, 192), (372, 194), (358, 190)], 16))):
        A(f"fingerR{i}", tube(B.line([(*p, c + 0.02 * (i > 0)) for p in L]), [r * 1.15 * Q, r * Q, r * 0.9 * Q], seg=18, per=6), "wingR", c)


def add_plates(k):
    """The dark plates down the back and the two spikes of the tail, blunt blades that both cameras see broad."""
    for i, (a, e, w) in enumerate((((282, 214), (293, 172), 11), ((306, 240), (352, 230), 10), ((316, 266), (366, 268), 10.5), ((322, 292), (372, 302), 10.5), ((330, 318), (372, 334), 9.5))):
        V, F = tube(B.line([(*a, -0.07), ((a[0] + e[0]) / 2, (a[1] + e[1]) / 2, -0.085), (*e, -0.1)]), [w * 0.8 * Q, w * 1.05 * Q, w * 0.95 * Q], seg=18, per=6); k.add(f"plate{i}", outward(B.flat((V, F), -0.085, 0.55)), NAVY, "body", fuse=False, surface="shell")
    for i, (a, m, e) in enumerate((((410, 370), (402, 358), (384, 354)), ((444, 368), (446, 348), (456, 330)))):
        k.add(f"spike{i}", outward(B.flat(tube(B.line([(*p, -0.09) for p in (a, m, e)]), [9 * Q, 6 * Q, 0.6 * Q], seg=14, per=6), -0.09, 0.7)), NAVY, "tail", fuse=False, surface="shell")


def add_head(k):
    A = lambda n, s, c=WHITE, **kw: k.add(n, s, c, "head", **kw)
    A("skull", tube([hd(158, 176), hd(136, 164), hd(114, 166), hd(99, 178)], [0.05, 0.049, 0.031, 0.004], seg=26, per=8)); A("jaw", tube([hd(152, 182), hd(147, 194), hd(140, 203), hd(131, 208)], [0.038, 0.028, 0.02, 0.004], seg=20, per=6))
    A("nape", tube([hd(140, 158), hd(160, 144), hd(184, 137)], [0.036, 0.022, 0.0015], seg=18, per=6))
    O = [(-0.066, 0.026), (0.03, 0.024), (0.036, -0.018), (-0.002, -0.068), (-0.026, -0.036), (-0.044, -0.002)]; k.add("maw", slab(O, hd(137, 181), B.E, (0, 0, 1), 0.042), MOUTH, "head", fuse=False)
    k.add("tongue", outward(B.flat(tube([hd(147, 187), hd(140, 189), hd(133, 186), hd(128, 182)], [0.009, 0.0125, 0.011, 0.004], seg=16, per=6), 0.05, 2.3)), TONGUE, "head", fuse=False)
    for s in (1, -1):                                                                  # a blue blade over each eye, swept up and back
        V, F = tube([hd(110, 168, 0.026 * s), hd(124, 154, 0.041 * s), hd(142, 138, 0.04 * s), hd(163, 119, 0.034 * s)], [0.004, 0.0205, 0.0175, 0.001], seg=16, per=8); k.add(f"blade{s}", outward(B.flat((V, F), 0.05 + 0.036 * s, 0.6)), NAVY, "head", fuse=False, surface="shell")


BELLY = [(216, 248), (240, 243), (264, 250), (288, 264), (297, 294), (306, 324), (326, 348), (302, 362), (264, 353), (232, 332), (214, 294)]
BELLY = [tuple(p[:2]) for p in spline([(*p, 0) for p in BELLY[1:]], per=5, closed=True)]


def lugia(src, out):
    k = Kit(src, coat="skin"); add_body(k); add_wings(k); add_plates(k); add_head(k)
    k.paint(lambda P: 0.5 * smoothstep(0.02, -0.12, P @ B.N), SHADE); k.paint(lambda P: 0.45 * smoothstep(0.3, 0.12, P[:, 2]), SHADE, on=["trunk", "thigh", "shank", "toe", "tail"])
    def belly(P):
        X, d = B.back(P); return inside(apart(X, BELLY) * Q, 0.003) * (d > 0)
    k.paint(belly, BLUE, on=["trunk", "breast"]); k.paint(lambda P: 0.55 * belly(P) * smoothstep(0.26, 0.14, P[:, 2]), BLUEDK, on=["trunk", "breast"])
    ob = k.build(voxel=0.0075, smooth=7, band=0.004, wband=0.035)
    for t in "LR":
        C.share(ob, "wing" + t, "body", 0.4)
    E = [(hd(125, 158, 0.12 * s), B.N * s + B.E * -0.35 + np.array([0, 0, 0.1])) for s in (1, -1)]
    from mathutils.bvhtree import BVHTree
    from mathutils import Vector
    V, F, _ = k.surfaces[k.name]; tree = BVHTree.FromPolygons(V.tolist(), F); P = [(np.array(tree.ray_cast(Vector(p), Vector(unit(*-n)))[0]), n) for p, n in E]
    def look(u, v):
        c = np.tile(D.srgb("#F3F4F8"), (len(u), 1)); c[np.hypot((u + 0.25) / 0.36, (v + 0.1) / 0.55) < 1] = D.srgb(INK); return c
    D.eyes5(g.Bird(k), k.name, P, (0.028, 0.0205), D.EYE, look, WHITE, INK, rim=INK, rimwide=1.14, cut=(0.12, 0.5), shut=1.0, lw=0.24)
    k.export(out)


if __name__ == "__main__":
    lugia(*args())
