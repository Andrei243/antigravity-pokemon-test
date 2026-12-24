# Latias (No. 380) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/latias.py -- <the export's Latias.glb> <out.glb>
# From its two pictures: a small red jet of a dragon rearing up in the air. A broad white neck runs down into a red body with
# a blue triangle on its breast; the white head has a red mask with a pale lozenge on the brow, large yellow eyes and two
# notched white ears; two long narrow wings, one straight up and one out; small red arms held away on thin joints, and two
# red fins below. Laid out in the picture's pixels on lugia.py's Board; latios.py grows from it.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, smoothstep, inside, unit, outward, srgb, args, sibling

U = sibling("lugia"); D = U.D; C = U.C; g = D.g; fr = sibling("froslass")
RED, REDLT, REDDK, WHITE, SHADE, BLUE, INK = "#E23A3E", "#F0605E", "#B4242C", "#ECEEF4", "#BFC5D4", "#3E9FD6", "#1A171C"


class Short(U.Board):
    """The picture's plane drawn together along its breadth by the share k: for a flyer too long for its cell."""
    def __init__(s, X0, ground, q, k):
        super().__init__(X0, ground, q); s.E = U.Board.E * k; s.k = k

    def back(s, P):
        X, d = super().back(P); X[:, 0] = s.X0 + (X[:, 0] - s.X0) / s.k ** 2; return X, d


def pad(b, B, name, outline, d, colour, bone, thick=0.02, back=None, fields=(), step=6.0, lean=None):
    """A smooth pad on the picture's plane from its outline in pixels, d its depth or a rule of X and Y; fields: (outline, colour)."""
    dep = d if callable(d) else (lambda u, v: np.full(np.shape(u), float(d)))
    def at(u, v, l):
        u, v, l = (np.ravel(a) for a in np.broadcast_arrays(u, v, l)); return B.at(0, 0, 0) + np.outer(u * B.q, B.E) - np.outer(v * B.q, [0, 0, 1.0]) + np.outer(dep(u, v) + l, B.N)
    (V, F), K = fr.cushion(at, [tuple(map(float, p)) for p in outline], colour, fields=fields, thick=thick, step=step); b.add(name, outward((V, F)), None, bone, tint=np.array(K), fuse=False, surface="skin")


def painted(B, poly, soft=1.5, front=True, ease=True):
    """A mask from an outline in the picture's pixels, on the side the viewer sees."""
    O = [tuple(p[:2]) for p in C.spline([(*p, 0) for p in poly], per=5, closed=True)] if ease else poly
    def f(P):
        X, d = B.back(P); return smoothstep(soft, -soft, U.apart(X, O)) * (smoothstep(-0.005, 0.012, d) if front else 1.0)
    return f


def claws(b, B, name, e, d, n, L, r, bone, spread=0.7, white="#F2F3F6"):
    for i in range(n):
        a = (i - (n - 1) / 2) * spread; w = np.cross(B.N, d); q = unit(*(d * math.cos(a) + w * math.sin(a) + B.N * 0.15)); b.add(f"{name}{i}", outward(tube([e, e + q * L * 0.45, e + q * L], [r, r * 0.75, r * 0.08], seg=10, per=5)), white, bone, fuse=False, surface="shell")


def eyes(b, k, B, places, half, outline, look, lid, **kw):
    V, F, _ = k.surfaces[k.name]; tree = BVHTree.FromPolygons(V.tolist(), F); E = []
    for p, n in places:
        n = unit(*n); E.append((np.array(tree.ray_cast(Vector(np.array(p) + n * 0.4), Vector(-n))[0]), n))
    D.eyes5(b, k.name, E, half, outline, look, lid, INK, rim=INK, **kw)


def latias(src, out):
    B = U.Board(210, 440, 0.00155, 0.0); Q = B.q; at = B.at; k = Kit(src, coat="skin"); b = g.Bird(k); A = lambda n, s, c=WHITE, bone="body": b.add(n, s, c, bone)
    # one long body from the brow to the hips
    A("neck", tube([at(76, 122, 0.05), at(108, 172, 0.045), at(140, 214, 0.03), at(176, 262, 0.0)], [38 * Q, 34 * Q, 44 * Q, 62 * Q], seg=34, per=8)); A("trunk", tube([at(168, 250, 0.0), at(196, 288, -0.005), at(222, 322, -0.02), at(238, 352, -0.03)], [58 * Q, 63 * Q, 48 * Q, 26 * Q], seg=34, per=8), RED)
    A("head", ell(at(76, 106, 0.06), (49 * Q, 48 * Q, 43 * Q), sub=5)); A("snout", tube([at(66, 112, 0.075), at(42, 112, 0.095), at(23, 110, 0.105)], [32 * Q, 21 * Q, 9 * Q], seg=24, per=8))
    for i, (L, d) in enumerate((([(88, 84), (112, 62), (142, 46)], 0.02), ([(104, 100), (146, 92), (188, 86)], 0.09))):
        A(f"ear{i}", B.flat(tube([at(x, y, d) for x, y in L], [25 * Q, 16 * Q, 1.5 * Q], seg=18, per=8), d, 0.6)); A(f"notch{i}", B.flat(tube([at(L[1][0], L[1][1] + 2, d), at(L[2][0] - 14, L[2][1] + (22 if i == 0 else 17), d)], [11 * Q, 1.5 * Q], seg=14), d, 0.6))
    A("shoulder", ell(at(204, 262, 0.07), (0.043, 0.043, 0.055)))
    # paint: the red of the flanks round the white throat, the mask, the lozenge, the mark
    X = lambda P: B.back(P)[0]; b.paint(lambda P: 0.5 * smoothstep(0.02, -0.08, P @ B.N), SHADE, on=["neck", "head", "ear"]); white = painted(B, [(110, 176), (150, 196), (196, 226), (228, 262), (240, 292), (228, 300), (214, 312), (190, 302), (166, 282), (142, 264), (122, 246), (106, 214)])
    b.paint(lambda P: smoothstep(232, 246, X(P)[:, 1] + 0.3 * (X(P)[:, 0] - 150)) * (1 - white(P)), RED, on=["neck", "trunk"]); b.paint(white, WHITE, on=["neck", "trunk", "shoulder"]); b.paint(lambda P: 0.5 * smoothstep(300, 350, X(P)[:, 1]) + 0.35 * smoothstep(0.0, -0.08, P @ B.N), REDDK, on=["trunk"])
    b.paint(painted(B, [(16, 104), (30, 92), (54, 78), (76, 68), (92, 78), (95, 112), (86, 128), (66, 133), (50, 124), (40, 110), (24, 112)], ease=False), RED, on=["head", "snout", "neck"]); b.paint(painted(B, [(30, 96), (46, 84), (64, 80), (68, 92), (50, 98), (36, 102)]), WHITE, on=["head", "snout"])
    b.paint(painted(B, [(116, 268), (136, 272), (158, 310), (142, 318), (120, 296)], ease=False), BLUE, on=["trunk", "neck"]); b.paint(painted(B, [(127, 284), (134, 286), (143, 304), (132, 302)], ease=False), RED, on=["trunk", "neck"])
    # the wings, the arms and the fins below
    pad(b, B, "wingL", [(198, 244), (182, 200), (184, 110), (188, 58), (198, 78), (196, 88), (204, 92), (198, 102), (202, 132), (210, 188), (232, 236)], lambda u, v: -0.045 - 0.03 * (240 - v) / 180, RED, "wingL", thick=0.03); pad(b, B, "wingR", [(222, 248), (262, 246), (322, 254), (378, 259), (438, 267), (422, 274), (411, 272), (407, 286), (392, 275), (330, 288), (272, 300), (240, 318)], lambda u, v: 0.01 + 0.06 * (u - 222) / 250, RED, "wingR", thick=0.03)
    for t, j, L, d in (("L", [(116, 258, -0.01), (88, 258, 0.02)], [(80, 258), (54, 259), (24, 262)], 0.03), ("R", [(196, 300, 0.09), (184, 322, 0.115)], [(204, 330), (178, 338), (152, 346)], 0.13)):
        b.add("joint" + t, outward(tube([at(*p) for p in j], [0.0125, 0.0125], seg=12)), "#C9CCD6", "arm" + t, fuse=False, surface="skin"); P = [at(x, y, d) for x, y in L]; b.add("arm" + t, outward(tube(P, [0.0165, 0.0235, 0.0155], seg=18, per=8)), RED, "arm" + t, fuse=False, surface="skin"); claws(b, B, "claw" + t, P[-1], unit(*(P[-1] - P[-2])), 3, 0.024, 0.009, "arm" + t)
    pad(b, B, "finR", [(222, 336), (252, 332), (262, 366), (282, 420), (262, 410), (256, 428), (246, 410), (232, 432), (226, 400)], -0.01, RED, "tail", thick=0.026); pad(b, B, "finL", [(160, 322), (178, 336), (168, 350), (156, 344), (146, 352), (138, 342), (114, 340)], -0.05, REDDK, "tail", thick=0.02); pad(b, B, "hip", [(236, 300), (258, 316), (258, 362), (240, 350)], -0.035, REDDK, "tail", thick=0.024)
    tree = b.skin(0.0062, 4); L = [np.array(tree.ray_cast(Vector(at(x, y, 0.5)), Vector(-B.N))[0]) for x, y in ((33, 125), (39, 131), (46, 133), (53, 131))]; b.add("smile", outward(tube(L, [0.0015, 0.0045, 0.0055, 0.0015], seg=10, per=6)), "#A83244", "body", fuse=False)
    ob = b.build(voxel=0.0062, smooth=5, band=0.004, wband=0.035)
    for t in "LR":
        C.share(ob, "wing" + t, "body", 0.3); C.share(ob, "arm" + t, "body", 0.35)
    C.share(ob, "tail", "body", 0.4)
    EYE = [(-1.0, -0.2), (-0.6, 0.45), (0.1, 0.8), (0.8, 0.7), (1.0, 0.0), (0.6, -0.7), (-0.1, -0.85), (-0.7, -0.65)]
    def look(u, v):
        c = np.tile(srgb("#F4F2EC"), (len(u), 1)); q = np.hypot((u + 0.22) / 0.58, (v - 0.02) / 0.74); c[q < 1] = srgb("#F2C32E"); c[np.hypot((u + 0.26) / 0.2, (v - 0.04) / 0.46) < 1] = srgb(INK); c[np.hypot((u + 0.12) / 0.1, (v - 0.34) / 0.13) < 1] = 1.0; return c
    eyes(b, k, B, [(at(64, 112, 0.06), B.N * s - B.E * 0.35 + np.array([0, 0, 0.1])) for s in (1, -1)], (0.0265, 0.0245), EYE, look, RED, rimwide=1.14, cut=(0.14, 0.45), shut=0.95, lw=0.2); k.export(out)


if __name__ == "__main__":
    latias(*args())
