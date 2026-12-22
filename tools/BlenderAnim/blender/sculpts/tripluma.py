# Tripluma (No. 2085 of our own, grown from Dodrio) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/tripluma.py -- <the export's Tripluma.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/kanto/2085-Tripluma.jpg): Dodrio grown into a great heavy runner. Its
# three thin black necks are thick and bare and buff, its heads a vulture's, each with a hooked bill, a scowl, and a
# crest of plumes in its own colour (red, gold and white) flung back over the crown and down the nape; the ball of fur
# is a deep feathered body with folded wings at its sides, the three pink feathers a fan it raises like a peacock's,
# banded in the crests' three colours; it stands on thick grey scaled legs with dark claws.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, slab, srgb, inside, unit, polygon, eye_look, on_ell, spread, outward, sibling, args

lick = sibling("kirinine").lick
feather = sibling("porrigard").feather

BROWN, BROWN2, BROWN3, BELLY = "#B27C3E", "#9A6632", "#BE8A48", "#7C5230"
SKIN, BILL, BILL2, LEG, LEG2, CLAW, INK = "#D6BA92", "#BC9460", "#8E6B42", "#6C6152", "#50473C", "#2E2A2A", "#241614"
RED, RED2, GOLD, GOLD2, WHITE, WHITE2, OLIVE = "#C22A46", "#9A2038", "#E0B646", "#BC9232", "#F4F5F8", "#D2D6E0", "#857657"

BC, BR = np.array([0, 0.05, 0.462]), np.array([0.172, 0.225, 0.172])                 # the body
R = 0.073                                                                              # half a head's height


def steady(k, p, n, up=(0, 0, 1.0), reach=0.0065):
    """
    A patch's middle moved by a hair until its first triangle lies on one face of the built body, for any patch laid
    there whose rings are up to reach apart: the kit takes a patch's winding from that one tiny triangle, and one that
    straddles an edge comes out turned over (a black eye). up: the patch's own.
    """
    P, F, _ = k.surfaces[k.name]
    tree = BVHTree.FromPolygons(P.tolist(), F)
    p, n = np.array(p, float), unit(*n)
    x = unit(*np.cross(up, n)); y = np.cross(n, x)
    ring = [(0.0, 0.0)] + [(r * math.cos(t), r * math.sin(t)) for r in np.linspace(reach / 8, reach, 8) for t in (0.0, 0.15)]
    for i in range(1500):
        r = 0.0003 * math.sqrt(i)
        q = p + (x * math.cos(2.4 * i) + y * math.sin(2.4 * i)) * r
        hit = [tree.ray_cast(Vector(q + n * 0.35 + x * u + y * v), Vector(-n))[2] for u, v in ring]
        if hit[0] is not None and len(set(hit)) == 1:
            return q
    return p


class Head:
    """One head on its neck: laid out looking along -Y about nought in units of R, then turned by yaw toward +X and
    pitch up (degrees) and set at c."""

    def __init__(self, k, tag, bone, neck, c, yaw, pitch, crest, crest2, face, iris, seed):
        self.k, self.c, self.lid = k, np.array(c, float), srgb(face)
        a, b = math.radians(yaw), math.radians(-pitch)
        Rz = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]])
        Rx = np.array([[1, 0, 0], [0, math.cos(b), -math.sin(b)], [0, math.sin(b), math.cos(b)]])
        self.M, self.iris = Rz @ Rx, srgb(iris)
        at = self.at
        k.add(f"neck{tag}", tube([*neck, self.c + (0, 0.012, -0.02)], [0.074, 0.062, 0.05, 0.047], seg=20), SKIN, bone, surface="skin")
        k.add(f"skull{tag}", self.put(ell((0, 0, 0), (0.84, 1.08, 0.94))), SKIN, bone, surface="skin")
        k.add(f"cheek{tag}", self.put(ell((0, -0.45, -0.3), (0.68, 0.75, 0.56))), SKIN, bone, surface="skin")
        for s in (1, -1):
            k.add(f"brow{tag}{s}", self.put(tube([(0.16 * s, -1.1, 0.34), (0.5 * s, -0.9, 0.56), (0.82 * s, -0.4, 0.74)], [0.15, 0.2, 0.13])), face, bone, surface="skin")
        # the bill: deep at its root, hooked over at its end, the lower half short and darker
        up = tube([(0, -0.7, 0.08), (0, -1.25, 0.12), (0, -1.75, 0.0), (0, -2.12, -0.28), (0, -2.2, -0.68)], [0.42, 0.42, 0.33, 0.21, 0.02], seg=16, per=5)
        k.add(f"bill{tag}", outward(self.put((up[0] * (0.86, 1, 1), up[1]))), BILL, bone, fuse=False, surface="shell")
        lo = tube([(0, -0.7, -0.3), (0, -1.25, -0.36), (0, -1.78, -0.42)], [0.34, 0.27, 0.08], seg=14, per=5)
        k.add(f"lowbill{tag}", outward(self.put((lo[0] * (0.95, 1, 1), lo[1]))), BILL2, bone, fuse=False, surface="shell")
        for s in (1, -1):
            k.add(f"nostril{tag}{s}", self.put(ell((0.27 * s, -1.3, 0.3), (0.07, 0.15, 0.07), rot=(12, 0, 0), sub=2)), INK, bone, fuse=False, surface="skin")
        # the crest's colour runs on over the brow and round the eye, and down the nape
        def cap(P):
            q = (P - self.c) @ self.M / R
            line = np.interp(q[:, 1], [-1.2, -0.5, 0.1, 0.5], [0.12, -0.02, 0.1, -2.6])
            return inside(line - q[:, 2], 0.05) * (np.linalg.norm(q * (1, 1, 0.45), axis=1) < 1.9)
        k.paint(cap, face, on=[f"skull{tag}", f"cheek{tag}", f"brow{tag}", f"neck{tag}"])
        # the plumes: from the forehead back over the crown and down the nape, a middle row and two each side
        rs = np.random.RandomState(seed)
        n = 0
        for row, (x, count, a0, a1) in enumerate(((0.0, 8, 44, -84), (0.32, 7, 50, -80), (-0.32, 7, 50, -80), (0.62, 6, 32, -76), (-0.62, 6, 32, -76))):
            for i in range(count):
                f = i / (count - 1)
                e = math.radians(a0 + (a1 - a0) * f + rs.uniform(-4, 4))               # how the plume leaves the head: up, back, then down
                g = math.radians(100 - 118 * f)                                          # where round the head it is rooted
                b = np.array([x * 1.05, -0.12 + 0.9 * math.cos(g), 0.86 * math.sin(g)]) * (1, 1, 1)
                if abs(x) > 0.5:
                    b = b * (1, 0.75, 0.8)
                d = unit(x * 0.85 + rs.uniform(-0.08, 0.08), math.cos(e), math.sin(e))
                L = (2.1 + 1.05 * math.sin(math.pi * min(f * 0.9 + 0.1, 1))) * (1 - 0.14 * row / 2) * rs.uniform(0.92, 1.06)
                bend = np.array([0, 0.1, -0.34]) * L * (0.35 + 0.65 * math.cos(e))        # each falls over at its end
                P = [b - d * 0.2, b + d * L * 0.3, b + d * L * 0.6 + bend * 0.25, b + d * L * 0.84 + bend * 0.62, b + d * L + bend]
                nrm = np.cross(np.cross(d, (0, 0, 1.0)), d) + np.array([x * 1.2, 0, 0]) if abs(d[2]) < 0.9 else np.array([x, 1, 0])
                w = 0.27 if row < 3 else 0.25
                k.add(f"plume{tag}{n}", self.put(lick(P, [w * 0.6, w * 1.0, w * 1.12, w * 0.7, 0.02], nrm, 0.5)), crest if (i + row) % 3 else crest2, bone, fuse=False)
                n += 1

    def at(self, p):
        return self.c + self.M @ (np.array(p, float) * R)

    def put(self, shape):
        V, F = shape
        return np.asarray(V) * R @ self.M.T + self.c, F

    def eyes(self, state):
        CI, CP = srgb(INK), srgb("#120A0A")
        def eye(u, v):
            c = np.tile(self.iris, (len(u), 1))
            c[np.hypot(u + 0.12, v + 0.12) < 0.46] = CP
            c[np.hypot(u + 0.3, v - 0.1) < 0.17] = (1, 1, 1)
            return c
        shown = state in ("Open", "Fierce")
        for s in (1, -1):
            de = unit(0.66 * s, -0.74, 0.1)
            p, n = self.at(on_ell((0, 0, 0), (0.84, 1.08, 0.94), de)[0] + (0.015 * s, 0, 0.135)), self.M @ de
            p = steady(self.k, p, n, self.M[:, 2])
            o = polygon([(s * u, v) for u, v in (LID if s > 0 else LID[::-1])])
            up = self.M[:, 2]
            if shown:
                self.k.decal(p, n, (0.0365, 0.0335), CI, up=up, eps=0.0035, rings=8, segs=56, outline=o)
            look = eye_look(state, eye, self.lid, CI, line=0.18)
            self.k.decal(p, n, (0.0295, 0.0265) if shown else (0.036, 0.033), look if s > 0 else (lambda u, v, f=look: f(-u, v)), up=up, eps=0.0055, rings=20, segs=56, outline=o)


# the open eye's outline: round below, its top cut by the brow on a slope down to the bill
LID = [(1.0, 0.72), (0.45, 0.52), (-0.1, 0.24), (-0.6, -0.06), (-0.98, -0.3), (-0.82, -0.66), (-0.4, -0.93), (0.1, -1.0), (0.6, -0.8), (0.94, -0.3)]


def add_body(k):
    k.add("body", ell(BC, BR, rot=(-6, 0, 0)), BROWN, "body")
    k.add("breast", ell((0, -0.075, 0.47), (0.152, 0.13, 0.15)), BROWN, "body")
    k.add("rump", ell((0.02, 0.21, 0.5), (0.08, 0.1, 0.075)), BROWN, "body")
    k.paint(lambda P: inside(P[:, 2] - 0.352, 0.02), BELLY, on=["body", "breast"])
    # a coat of feathers over the back and breast, each lying back over the next
    n = 0
    for c, r, count, keep in ((BC, BR, 74, lambda d: d[1] > -0.25 and d[2] > -0.72 and not (abs(d[0]) > 0.72 and d[2] < 0.62)), ((0, -0.075, 0.47), (0.152, 0.13, 0.15), 64, lambda d: d[1] < 0.1 and -0.8 < d[2] < 0.42 and abs(d[0]) < 0.93)):
        for d in spread(count, turn=0.7):
            if not keep(d):
                continue
            p, nr = on_ell(c, r, d)
            t = np.array([0, 0.75, -0.8]); t = t - nr * (t @ nr); t = t / np.linalg.norm(t)
            feather(k, f"coat{n}", p - t * 0.03 - nr * 0.006, t + nr * 0.1, 0.088, 0.031, nr, (BROWN, BROWN2, BROWN3)[n % 3], "body", f=0.4, flick=0.08)
            n += 1


def add_wings(k):
    # folded along the flank: a rounded shoulder, scallops over it, and long feathers down to a point behind
    k.add("wing", ell((0.158, 0.055, 0.485), (0.05, 0.15, 0.112), rot=(-24, 0, -4)), BROWN, "body", mirror=True)
    at = lambda y, z, o=0.0: np.array([0.17 + 0.26 * max(0, 0.13 - abs(y - 0.06)) + o, y, z])
    back = unit(0.06, 0.86, -0.6)
    nr = unit(1, -0.05, 0.12)
    LONG = [((0.0, 0.40), 0.2, BROWN2), ((0.03, 0.425), 0.23, BELLY), ((0.06, 0.45), 0.245, BROWN2), ((0.085, 0.48), 0.24, BELLY), ((0.105, 0.515), 0.21, BROWN2)]
    MID = [((-0.045, 0.415), 0.15, BROWN), ((-0.015, 0.45), 0.165, BROWN3), ((0.015, 0.485), 0.17, BROWN), ((0.045, 0.52), 0.165, BROWN3), ((0.07, 0.553), 0.145, BROWN)]
    SMALL = [((-0.075, 0.44), 0.1, BROWN2), ((-0.055, 0.475), 0.11, BROWN), ((-0.03, 0.512), 0.115, BROWN2), ((-0.002, 0.547), 0.115, BROWN), ((0.03, 0.578), 0.1, BROWN2)]
    TOP = [((-0.09, 0.485), 0.085, BROWN3), ((-0.072, 0.525), 0.09, BROWN), ((-0.042, 0.56), 0.09, BROWN3), ((-0.005, 0.585), 0.085, BROWN)]
    for r, (row, w, o) in enumerate(((LONG, 0.034, -0.004), (MID, 0.032, 0.01), (SMALL, 0.031, 0.02), (TOP, 0.031, 0.026))):
        for i, ((y, z), L, c) in enumerate(row):
            for s, side in ((1, "R"), (-1, "L")):
                m = np.array([s, 1, 1.0])
                feather(k, f"wing{side}{r}_{i}", at(y, z, o) * m, back * m, L, w, nr * m, c, "body", f=0.45, flick=0.02, shape=(0.55, 0.95, 1.0, 0.66, 0.05))


def add_legs(k):
    k.add("thigh", ell((0.092, 0.03, 0.345), (0.076, 0.092, 0.105), rot=(-10, 0, 0)), BROWN2, "leg{s}", mirror=True)
    for i in range(8):                                                                   # the ragged hem of the thigh
        a = 2 * math.pi * i / 8
        o = np.array([math.sin(a), -math.cos(a), 0])
        for s, side in ((1, "R"), (-1, "L")):
            m = np.array([s, 1, 1.0])
            feather(k, f"hem{side}{i}", (np.array([0.094, 0.035, 0.31]) + o * (0.052, 0.058, 0)) * m, (o * 0.1 + (0, 0, -1)) * m, 0.085, 0.031, o * m, BROWN2 if i % 2 else BELLY, f"leg{side}", f=0.5)
    P = [(0.094, 0.028, 0.31), (0.112, 0.058, 0.222), (0.13, 0.022, 0.12), (0.142, -0.022, 0.046)]
    k.add("shank", outward(tube(P, [0.043, 0.046, 0.037, 0.041], seg=16, per=5)), LEG, "leg{s}", fuse=False, mirror=True, surface="scales")
    # the folds of the scales, across the front of the shank alone, each at a slant of its own
    for i, (x, y, z, r, tilt) in enumerate(((0.1175, 0.0465, 0.183, 0.0425, 0.006), (0.126, 0.03, 0.143, 0.039, -0.005), (0.1335, 0.0095, 0.1, 0.0385, 0.007))):
        A = np.radians(np.linspace(-150, -30, 7) if i % 2 else np.linspace(-135, -45, 7))
        k.add(f"scute{i}", outward(tube([(x + r * math.cos(t), y + r * math.sin(t), z + tilt * math.cos(t) * 2 + 0.008 * math.sin(t)) for t in A], [0.0015, 0.0045, 0.0055, 0.0055, 0.0055, 0.0045, 0.0015], seg=7, per=2)), LEG2, "leg{s}", fuse=False, mirror=True,
              surface="scales")
    F = np.array([0.143, -0.032, 0.034])
    k.add("foot", outward(ell(F, (0.046, 0.054, 0.034), sub=3)), LEG, "leg{s}", fuse=False, mirror=True, surface="scales")
    for i, (a, L) in enumerate(((-34, 0.125), (4, 0.15), (42, 0.125), (178, 0.075))):
        q = math.radians(a)
        d = np.array([math.sin(q), -math.cos(q), 0])
        t = F + d * L; t[2] = 0.0225
        k.add(f"toe{i}", outward(tube([F + (0, 0, -0.004), F + d * L * 0.55 + (0, 0, 0.001), t], [0.03, 0.0255, 0.0215], seg=12, per=4)), LEG, "leg{s}", fuse=False, mirror=True, surface="scales")
        k.add(f"claw{i}", outward(tube([t + d * 0.008, t + d * 0.03 + (0, 0, 0.0), t + d * 0.052 + (0, 0, -0.018)], [0.0175, 0.0135, 0.002], seg=10, per=4)), CLAW, "leg{s}", fuse=False, mirror=True, surface="shell")


def add_fan(k):
    # raised behind, its face toward whoever looks at it from before or behind, a little out to the right
    O = np.array([0.065, 0.29, 0.54])
    side = unit(0.86, 0.5, 0.0)
    up = unit(0.12, 0.3, 1.0); up = unit(*(up - side * (up @ side)))
    N = np.cross(side, up)
    half = lambda t, w: w * (0.2 + 0.8 * math.sin(math.pi * min(t, 0.72) / 1.44) ** 1.1) * (math.sqrt(max(1 - ((t - 0.72) / 0.28) ** 2, 0)) if t > 0.72 else 1.0)
    def piece(name, a, L, w, t0, t1, colour, thick, off=0.0, notch=0.045):
        """The part of a feather from t0 to t1 of its length, cut across by a V that points to the root."""
        q = math.radians(a)
        ez, ex = up * math.cos(q) + side * math.sin(q), side * math.cos(q) - up * math.sin(q)
        T = [t for t in np.linspace(t0, t1, 9)]
        rim = [(half(t, w), L * t) for t in T] + ([] if t1 > 0.99 else [(0.0, L * (t1 - notch))]) + [(-half(t, w), L * t) for t in T[::-1]] + ([] if t0 < 0.01 else [(0.0, L * (t0 - notch))])
        rim = [p for i, p in enumerate(rim) if i == 0 or math.hypot(p[0] - rim[i - 1][0], p[1] - rim[i - 1][1]) > 1e-4]
        k.add(name, slab(rim, O + N * off, ex, ez, thick), colour, "tail", fuse=False)
    def spot(name, a, L, t, w, h, colour, thick, off):
        q = math.radians(a)
        ez, ex = up * math.cos(q) + side * math.sin(q), side * math.cos(q) - up * math.sin(q)
        k.add(name, slab([(w * math.sin(g), L * t + h * (math.cos(g) if math.cos(g) < 0 else math.cos(g) ** 0.8 * 1.25)) for g in np.linspace(0, 2 * math.pi, 14, endpoint=False)], O + N * off, ex, ez, thick), colour, "tail", fuse=False)
    n = 13
    for i in range(n):
        a = -108 + 216 * i / (n - 1)
        L = 0.325 - 0.045 * abs(a / 108) ** 1.5
        off = 0.0035 if i % 2 else -0.0035
        w = 0.039
        tip, eye = (RED, GOLD) if i % 2 == 0 else (GOLD, RED)
        piece(f"vane{i}", a, L, w, 0.0, 0.54, OLIVE, 0.014, off)
        piece(f"band{i}", a, L, w, 0.54, 0.64, WHITE, 0.015, off)
        piece(f"tip{i}", a, L, w, 0.64, 1.0, tip, 0.016, off)
        spot(f"eye{i}", a, L, 0.81, 0.0185, 0.026, eye, 0.022, off)
        spot(f"heart{i}", a, L, 0.8, 0.0085, 0.0125, tip, 0.027, off)
    for i in range(9):                                                                   # the short feathers over their roots, on both faces
        a = -100 + 200 * i / 8
        piece(f"short{i}", a, 0.13, 0.021, 0.0, 0.62, RED, 0.03, 0.002 * (-1) ** i)
        piece(f"shorttip{i}", a, 0.13, 0.021, 0.62, 1.0, WHITE, 0.03, 0.002 * (-1) ** i)
    k.add("fanroot", ell(O + (-0.01, -0.03, -0.02), (0.045, 0.045, 0.04)), BROWN, "tail")


def tripluma(src, out):
    k = Kit(src, coat="fur")
    add_body(k)
    add_wings(k)
    add_legs(k)
    add_fan(k)
    heads = [Head(k, "L", "headL", [(-0.07, -0.075, 0.545), (-0.125, -0.11, 0.665), (-0.215, -0.045, 0.79)], (-0.225, -0.055, 0.9), -8, 0, RED, RED2, "#C4604E", "#F0B88A", 5),
             Head(k, "M", "headM", [(0.0, -0.09, 0.56), (0.0, -0.125, 0.69), (0.0, -0.05, 0.83)], (0.0, -0.06, 0.965), 6, 0, GOLD, GOLD2, "#D8AE58", "#FFE79A", 6),
             Head(k, "R", "headR", [(0.07, -0.085, 0.54), (0.125, -0.14, 0.635), (0.21, -0.1, 0.735)], (0.225, -0.115, 0.835), 20, 0, WHITE, WHITE2, "#ECEEF2", "#B9C4D6", 7)]
    k.build(voxel=0.0094, smooth=4, band=0.006, wband=0.05)
    k.eye_states(lambda state: [h.eyes(state) for h in heads])
    k.export(out)


if __name__ == "__main__":
    tripluma(*args())
