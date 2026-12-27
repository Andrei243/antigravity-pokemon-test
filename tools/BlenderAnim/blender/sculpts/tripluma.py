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
import bpy
from sculptkit import EYE_STATES, Kit, ell, tube, slab, srgb, inside, smoothstep, unit, polygon, eye_look, on_ell, spline, frames, spread, outward, sibling, args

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


# ---- the bird as our drawing and its three views have it ---------------------------------------------------------------------------
# Three long bare necks, set well apart, rise in an S to nearly half its height, each to a head with a hooked bill and a
# great loose crest: red on its right, gold in the middle, white on its left. Under them a round feathered body with the
# wings folded on it, stout grey legs in a stride, and the fan raised behind. Heads look a little to its left, so that
# both of the game's cameras have their profile. The masses are smooth and their markings painted; loose feathers stand
# only where they break an outline: the wings' long ones, the hems and the crests.
SKINDK = "#B8966A"
MB, MR = np.array([0, 0.005, 0.48]), np.array([0.178, 0.23, 0.194])                  # the body's mass


class Bust(Head):
    """A head on a long neck: Head's own placing and eyes, with a slimmer curved neck and a crest of broad plumes."""

    def __init__(self, k, tag, bone, neck, c, yaw, pitch, crest, crest2, face, iris, seed):
        self.k, self.c, self.lid = k, np.array(c, float), srgb(face)
        a, b = math.radians(yaw), math.radians(-pitch)
        Rz = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]])
        Rx = np.array([[1, 0, 0], [0, math.cos(b), -math.sin(b)], [0, math.sin(b), math.cos(b)]])
        self.M, self.iris, at = Rz @ Rx, srgb(iris), self.at
        line = [np.array(p, float) for p in neck] + [at((0, 0.42, -0.62))]
        radii = np.interp(np.linspace(0, 1, len(line)), [0, 0.25, 0.6, 1], [0.064, 0.05, 0.0405, 0.0395])
        k.add(f"neck{tag}", tube(line, radii, seg=22), SKIN, bone, surface="skin")
        k.add(f"skull{tag}", self.put(ell((0, 0.02, 0), (0.8, 1.02, 0.88))), SKIN, bone, surface="skin")
        k.add(f"cheek{tag}", self.put(ell((0, -0.42, -0.26), (0.62, 0.78, 0.54))), SKIN, bone, surface="skin")
        for s in (1, -1):
            k.add(f"brow{tag}{s}", self.put(tube([(0.14 * s, -1.06, 0.36), (0.48 * s, -0.88, 0.58), (0.8 * s, -0.36, 0.72)], [0.16, 0.21, 0.13])), face, bone, surface="skin")
        up = tube([(0, -0.62, 0.06), (0, -1.2, 0.13), (0, -1.72, 0.03), (0, -2.08, -0.26), (0, -2.14, -0.7)], [0.44, 0.43, 0.35, 0.225, 0.02], seg=18, per=6)
        k.add(f"bill{tag}", outward(self.put((up[0] * (0.84, 1, 1), up[1]))), BILL, bone, fuse=False, surface="shell")
        lo = tube([(0, -0.62, -0.3), (0, -1.2, -0.37), (0, -1.72, -0.42)], [0.35, 0.28, 0.09], seg=14, per=5)
        k.add(f"lowbill{tag}", outward(self.put((lo[0] * (0.93, 1, 1), lo[1]))), BILL2, bone, fuse=False, surface="shell")
        for s in (1, -1):
            k.add(f"nostril{tag}{s}", self.put(ell((0.29 * s, -1.26, 0.27), (0.07, 0.15, 0.07), rot=(12, 0, 0), sub=2)), INK, bone, fuse=False, surface="skin")
        # the crest's colour over the brow, round the eye and down the nape; the neck a tone darker behind
        def cap(P):
            q = (P - self.c) @ self.M / R
            low = np.interp(q[:, 1], [-1.2, -0.5, 0.1, 0.5], [0.12, -0.02, 0.08, -1.9])
            return inside(low - q[:, 2], 0.07) * (np.linalg.norm(q * (1, 1, 0.5), axis=1) < 1.8)
        L = spline(line, n=60)
        def behind(P):
            D = ((P[:, None] - L[None]) ** 2).sum(2); near = L[D.argmin(1)]
            return 0.75 * inside(0.012 - (P - near)[:, 1], 0.012) * (P[:, 2] < self.c[2] - 0.03)
        k.paint(behind, SKINDK, on=[f"neck{tag}"])
        k.paint(cap, face, on=[f"skull{tag}", f"cheek{tag}", f"brow{tag}", f"neck{tag}"])
        # the crest: broad plumes in a loose fan, from the brow over the crown and down the nape, falling over at their ends
        rs = np.random.RandomState(seed); n = 0
        for row, (x, angles, reach) in enumerate(((0.0, (50, 31, 11, -10, -32, -55, -76), 1.0), (0.38, (46, 24, 1, -23, -48, -71), 0.97), (-0.38, (46, 24, 1, -23, -48, -71), 0.97), (0.7, (22, -10, -44), 0.8), (-0.7, (22, -10, -44), 0.8))):
            for i, deg in enumerate(angles):
                f = i / (len(angles) - 1); e = math.radians(deg + rs.uniform(-4, 4)); g = math.radians(98 - 108 * f)
                o = np.array([x * 0.92, -0.16 + 0.86 * math.cos(g), 0.8 * math.sin(g)]) * ((1, 0.8, 0.82) if abs(x) > 0.5 else (1, 1, 1))
                d = unit(x * 0.95 + rs.uniform(-0.06, 0.06), math.cos(e) * 0.95, math.sin(e))
                l = (2.35 + 0.75 * math.sin(math.pi * min(f + 0.12, 1))) * reach * rs.uniform(0.94, 1.06)
                fall = np.array([0, 0.12, -0.42]) * l * (0.3 + 0.7 * max(math.cos(e), 0))
                P = [o - d * 0.25, o + d * l * 0.28, o + d * l * 0.58 + fall * 0.2, o + d * l * 0.84 + fall * 0.6, o + d * l + fall]
                nrm = np.cross(np.cross(d, (0, 0, 1.0)), d) + np.array([x * 1.3, 0, 0]) if abs(d[2]) < 0.93 else np.array([x, 1, 0])
                k.add(f"plume{tag}{n}", self.put(plume(P, [0.2, 0.35, 0.39, 0.28, 0.02], nrm, 0.42)), crest if (i + row) % 2 else crest2, bone, fuse=False)
                n += 1


def plume(P, radii, axis, f):
    """A broad soft plume: a tube flattened across axis about its own line, drawn to a point."""
    V, F = tube(P, radii, seg=9, per=3); L = spline(P, per=14); a = unit(*axis)
    near = L[np.argmin(((V[:, None, :] - L[None]) ** 2).sum(2), axis=1)]
    return outward((V - np.outer(((V - near) @ a) * (1 - f), a), F))


def quill(line, width, face, bands, thick=0.012, cols=7, vee=0.0, shape=((0, 0.45), (0.2, 0.75), (0.5, 0.97), (0.72, 1.0), (0.86, 0.82), (0.95, 0.5), (1, 0.03))):
    """A flat feather along a line with crisp bands of colour across it: bands (where each ends, its colour), vee how far
    a band's edge runs on at the middle of the feather. Gives the shape and a colour for each of its points."""
    ends = [0.0] + [e for e, _ in bands]; T, C = [], []
    for i, (_, c) in enumerate(bands):
        m = max(3, int(round((ends[i + 1] - ends[i]) * 12)) + 1); T += list(np.linspace(ends[i], ends[i + 1], m)); C += [srgb(c)] * m
    T = np.array(T); x = np.linspace(-1, 1, cols); L = spline(line, n=80); _, A, B = frames(L, face=face)
    pick = lambda Q, t: np.stack([np.interp(np.clip(t, 0, 1) * 79, np.arange(80), Q[:, i]) for i in range(3)], -1)
    V, K = [], []
    for t, c in zip(T, C):
        bump = 4 * t * (1 - t) if vee else 0.0
        for side in (1, -1):
            u = x if side > 0 else x[1:-1][::-1]
            q = np.clip(t + vee * (1 - np.abs(u)) * bump, 0, 1); w = width * np.interp(q, *zip(*shape))
            V.append(pick(L, q) + pick(A, q) * (u * w)[:, None] + pick(B, q) * (side * thick * 0.5 * (0.35 + 0.65 * (1 - u ** 2)) * np.minimum(1, w / width + 0.15))[:, None]); K.append(np.tile(c, (len(u), 1)))
    ring = 2 * cols - 2; V = np.vstack(V); m = len(T)
    F = [[i * ring + j, i * ring + (j + 1) % ring, (i + 1) * ring + (j + 1) % ring, (i + 1) * ring + j] for i in range(m - 1) for j in range(ring)]
    return outward((V, F + [list(range(ring))[::-1], [(m - 1) * ring + j for j in range(ring)]])), np.vstack(K)


def scallops(marks, r, w):
    """Shallow crescents painted on a mass: the lower edge of a large feather at each of the places given."""
    M = np.array(marks, float)
    def mask(P):
        out = np.zeros(len(P))
        for c in M:
            d = P - c; far = np.linalg.norm(d, axis=1)
            out = np.maximum(out, inside(np.abs(far - r) - w * np.clip(-d[:, 2] / r, 0, 1), 0.004) * (d[:, 2] < -0.3 * r))
        return out
    return mask


def add_trunk(k):
    k.add("body", ell(MB, MR, rot=(9, 0, 0)), BROWN, "body")
    k.add("breast", ell((0, -0.125, 0.5), (0.158, 0.125, 0.148)), BROWN, "body")
    k.add("rump", ell((0, 0.2, 0.53), (0.085, 0.1, 0.085)), BROWN, "body")
    on = ["body", "breast", "rump"]
    k.paint(lambda P: 0.55 * smoothstep(0.52, 0.66, P[:, 2]), BROWN3, on=on)
    k.paint(lambda P: 0.85 * (1 - smoothstep(0.34, 0.45, P[:, 2])), BELLY, on=on)
    marks = [on_ell((0, -0.125, 0.5), (0.158, 0.125, 0.148), d)[0] + (0, 0, 0.035) for d in ((0.0, -1, -0.05), (0.62, -1, 0.0), (-0.62, -1, 0.0), (0.32, -1, -0.42), (-0.32, -1, -0.42), (0.0, -1, -0.85))]
    marks += [on_ell(MB, MR, d)[0] + (0, 0, 0.035) for d in ((0.0, 0.45, 1.0), (0.42, 0.75, 0.75), (-0.42, 0.75, 0.75))]
    k.paint(scallops(marks, 0.042, 0.0075), BROWN2, on=on)


def collars(k, necks):
    """Where the feathers begin: a ragged line round the foot of each bare neck."""
    for tag, line in necks:
        a, b = np.array(line[0], float), np.array(line[1], float); d = unit(*(b - a)); x = unit(*np.cross(d, (0, 1.0, 0))); y = np.cross(d, x)
        def mask(P, a=a, d=d, x=x, y=y):
            q = P - a; w = np.arctan2(q @ y, q @ x)
            return inside(q @ d - 0.034 - 0.011 * np.abs(((w / (2 * math.pi) * 7) % 1) * 2 - 1), 0.004)
        k.paint(mask, BROWN3, on=[f"neck{tag}"])


def add_wings(k):
    # a folded wing: one smooth cushion for its shoulder, three tiers of broad feathers under it that end in a point behind
    k.add("wing", ell((0.158, -0.035, 0.5), (0.062, 0.148, 0.122), rot=(-24, 0, -4)), BROWN, "body", mirror=True)
    nr = unit(1, 0.05, 0.22)
    # each tier: the line its roots stand on, the line its tips reach, how many feathers, their half width, how far out the tips stand
    tiers = [(((0.02, 0.5), (-0.1, 0.4)), ((0.318, 0.352), (0.1, 0.262)), 6, 0.035, 0.196, BELLY), (((0.0, 0.535), (-0.12, 0.43)), ((0.262, 0.418), (0.03, 0.302)), 6, 0.036, 0.209, BROWN2), (((-0.02, 0.56), (-0.135, 0.46)), ((0.192, 0.486), (-0.045, 0.35)), 5, 0.038, 0.219, BROWN)]
    for r, (root, tip, n, w, x, c) in enumerate(tiers):
        for i in range(n):
            t = i / (n - 1); a = np.array(root[0]) * (1 - t) + np.array(root[1]) * t; b = np.array(tip[0]) * (1 - t) + np.array(tip[1]) * t; b[1] -= 0.012 * math.sin(math.pi * t)
            m = (a + b) / 2 + (0, -0.012); X = lambda y, g: x * g - 0.17 * max(0.0, y - 0.1) - 0.002 * i
            P = [np.array([X(a[0], 0.8), *a]), np.array([X(m[0], 0.98), *m]), np.array([X(b[0], 1.0), *b])]
            (V, F), K = quill(P, w, nr, ((0.8, c), (1.0, {BELLY: "#5E3E24", BROWN2: BELLY, BROWN: BROWN2}[c])), thick=0.018, vee=0.12, shape=((0, 0.5), (0.2, 0.85), (0.5, 1.0), (0.78, 0.98), (0.92, 0.66), (1, 0.05)))
            k.add(f"quill{r}_{i}", (V, F), K, "body", fuse=False, mirror=True)
    k.paint(lambda P: 0.55 * smoothstep(0.53, 0.6, P[:, 2]), BROWN3, on=["wing"])


STRIDE = {"R": 0.034, "L": -0.04}                                                          # how far back each foot stands


def add_legs(k):
    for s, side in ((1, "R"), (-1, "L")):
        o = np.array([0, STRIDE[side], 0]); b = "leg" + side; q = lambda x, y, z, t=1.0: np.array([x * s, y, z]) + o * t
        k.add("thigh" + side, ell(q(0.092, 0.02, 0.35, 0.4), (0.076, 0.094, 0.098), rot=(-14, 0, 0)), BROWN2, b)
        for i in range(7):                                                                  # the ragged hem of the thigh
            a = 2 * math.pi * i / 7; h = np.array([math.sin(a), -math.cos(a), 0]); c = q(0.099, 0.052, 0.3, 0.6) + h * (0.05, 0.056, 0)
            k.add(f"hem{side}{i}", plume([c + (0, 0, 0.02), c + h * 0.01 - (0, 0, 0.022), c + h * 0.008 - (0, 0, 0.06)], [0.03, 0.036, 0.003], h, 0.5), BROWN2 if i % 2 else BELLY, b, fuse=False)
        shank = [q(0.1, 0.05, 0.31, 0.6), q(0.104, 0.082, 0.232), q(0.108, 0.055, 0.14), q(0.111, 0.03, 0.05)]
        k.add("shank" + side, outward(tube(shank, [0.042, 0.049, 0.0385, 0.044], seg=18, per=6)), LEG, b, fuse=False, surface="scales")
        L = spline(shank, n=41)
        for i, t in enumerate((0.55, 0.68, 0.81)):                                           # three folds across the front of the shank
            m = L[int(t * 40)]; r = np.interp(t, [0.33, 0.66, 1], [0.0485, 0.0385, 0.044])
            k.add(f"fold{side}{i}", outward(tube([m + np.array([r * math.sin(w), -r * math.cos(w), 0.006 * math.cos(w * 2)]) for w in np.radians((-62, -30, 0, 30, 62))], [0.002, 0.0055, 0.0065, 0.0055, 0.002], seg=8, per=3)), LEG2, b, fuse=False, surface="scales")
        f = q(0.112, 0.018, 0.034); k.add("foot" + side, outward(ell(f, (0.047, 0.056, 0.034), sub=3)), LEG, b, fuse=False, surface="scales")
        for i, (a, l) in enumerate(((-32, 0.125), (3, 0.155), (38, 0.125), (180, 0.082))):
            w = math.radians(a) * s; d = np.array([math.sin(w), -math.cos(w), 0]); t = f + d * l; t[2] = 0.022
            k.add(f"toe{side}{i}", outward(tube([f - (0, 0, 0.004), f + d * l * 0.55 + (0, 0, 0.004), t], [0.03, 0.0265, 0.0215], seg=12, per=4)), LEG, b, fuse=False, surface="scales")
            k.add(f"claw{side}{i}", outward(tube([t + d * 0.006, t + d * 0.03 + (0, 0, 0.001), t + d * 0.055 - (0, 0, 0.018)], [0.0185, 0.0145, 0.002], seg=10, per=4)), CLAW, b, fuse=False, surface="shell")


def add_fan(k):
    # raised behind it, its face to both cameras, each feather banded in the colours of the crests
    O = np.array([0.0, 0.252, 0.56]); side = unit(0.86, 0.5, 0.0); up = unit(0.05, 0.42, 1.0); up = unit(*(up - side * (up @ side))); N = np.cross(side, up)
    way = lambda a: up * math.cos(math.radians(a)) + side * math.sin(math.radians(a))
    n = 13
    for i in range(n):
        a = -100 + 192 * i / (n - 1); d = way(a); l = 0.33 - 0.05 * abs(a / 100) ** 1.6; off = N * (0.009 if i % 2 else -0.009)
        tip, eye = (RED, GOLD) if i % 2 == 0 else (GOLD, RED)
        (V, F), K = quill([O + off, O + off + d * l * 0.5, O + off + d * l], 0.044, N, ((0.5, OLIVE), (0.61, WHITE), (1.0, tip)), thick=0.013, vee=0.09, shape=((0, 0.2), (0.3, 0.5), (0.6, 0.88), (0.76, 1.0), (0.88, 0.84), (0.96, 0.46), (1, 0.03)))
        k.add(f"fan{i}", (V, F), K, "tail", fuse=False)
        x = np.cross(N, d)
        for name, w, h, c, t in (("spot", 0.0215, 0.032, eye, 0.021), ("heart", 0.0105, 0.0165, tip, 0.026)):
            k.add(f"{name}{i}", slab([(w * math.sin(g), l * 0.79 + h * math.cos(g) * (1.25 if math.cos(g) > 0 else 1.0)) for g in np.linspace(0, 2 * math.pi, 16, endpoint=False)], O + off, x, d, t), c, "tail", fuse=False)
    for i in range(9):                                                                       # short ones over their roots
        d = way(-92 + 184 * i / 8); off = N * 0.003 * (-1) ** i
        (V, F), K = quill([O + off, O + off + d * 0.07, O + off + d * 0.15], 0.024, N, ((0.6, RED), (1.0, WHITE)), thick=0.03, vee=0.12)
        k.add(f"short{i}", (V, F), K, "tail", fuse=False)
    k.add("fanroot", ell(O + (0, -0.02, -0.02), (0.05, 0.05, 0.045)), BROWN, "tail")


# each neck from its foot in the breast up its S: (x, y, z); then its head's middle, the way it looks, its colours
NECKS = {"R": [(0.075, -0.13, 0.575), (0.108, -0.168, 0.675), (0.158, -0.13, 0.77), (0.19, -0.075, 0.85)],
         "M": [(0.0, -0.17, 0.585), (0.006, -0.222, 0.695), (0.014, -0.198, 0.81), (0.016, -0.156, 0.91)],
         "L": [(-0.075, -0.13, 0.57), (-0.115, -0.16, 0.668), (-0.172, -0.122, 0.764), (-0.21, -0.07, 0.842)]}


def eyes_apart(k, heads):
    """The five eye states, each head's pair laid on that head alone: a patch is cast from well outside its head, where
    another of the three may stand in its way. The three pairs of a state are then joined into its one piece."""
    whole = k.surfaces[k.name]; P, F, W = whole
    for state in EYE_STATES:
        pairs = []
        for h in heads:
            near = np.linalg.norm(P - h.c, axis=1) < 0.118
            k.surfaces[k.name] = (P, [f for f in F if near[f].all()], W)
            h.eyes(state); pairs.append(k.build(name=f"eyes.{state}", surface=k.name))
        k.surfaces[k.name] = whole
        with bpy.context.temp_override(active_object=pairs[0], object=pairs[0], selected_objects=pairs, selected_editable_objects=pairs):
            bpy.ops.object.join()


def tripluma(src, out):
    k = Kit(src, coat="fur")
    add_trunk(k)
    add_wings(k)
    add_legs(k)
    add_fan(k)
    heads = [Bust(k, "R", "headR", NECKS["R"], (0.198, -0.118, 0.945), -8, 0, RED, RED2, "#C4604E", "#F0B88A", 5),
             Bust(k, "M", "headM", NECKS["M"], (0.012, -0.202, 1.012), -18, 0, GOLD, GOLD2, "#D8AE58", "#FFE79A", 6),
             Bust(k, "L", "headL", NECKS["L"], (-0.222, -0.104, 0.932), -30, 0, WHITE, WHITE2, "#ECEEF2", "#B9C4D6", 7)]
    collars(k, NECKS.items())
    k.build(voxel=0.0098, smooth=4, band=0.006, wband=0.05)
    eyes_apart(k, heads)
    k.export(out)


if __name__ == "__main__":
    tripluma(*args())
