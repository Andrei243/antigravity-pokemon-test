# Thistlewisp (No. 2830 of our own) sculpted from nothing on the skeleton and clips of the game's own export of it
# (sculptkit.py), the second time (2026-12-27):
#   blender --background --factory-startup --python sculpts/thistlewisp.py -- <the export's Thistlewisp.glb> <out.glb>
# From our drawing and its three views, traced in the first view's own pixels: one great soft ball of thistledown (half of
# the height), soft locks combed out of it and lapped in rows, the last along its outline, which is one and the same ring for
# both of the game's cameras (they stand opposite one another); round it feathered spokes, a brown seed at the end of each, none of
# them pointed at a camera; low before it, clear of the down, a small green head under a parted fringe; a ruff of leaves, a
# bud of a body, two wings of long green leaves held out and down, and a few roots trailing where legs would be. It hovers.
# Joints: body (0, 0, 0.533), head (0, -0.15, 0.413), wing (0.06, -0.12, 0.383): the down is on body, the face on head.
# Importable: tufts (the locks of a ball of down), spoke (a plume of thistledown with its seed), frond (a leaf).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import bpy
import numpy as np
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, blade, srgb, unit, axes, spline, spread, frames, smoothstep, outward, sibling, args

gl = sibling("glacirune"); Bird, ramp = gl.Bird, gl.ramp
cutout = sibling("totemsight").cutout; so = sibling("somnarna"); states = sibling("raitenko").states; eased = sibling("mephitarch").eased

FACE, FACEL, FACED = "#6FA045", "#8CB85C", "#4F7C38"
LEAF, LEAFL, LEAFD = "#5E953F", "#86B153", "#416F33"
DEEP, DEEPL, DEEPD = "#4A7A44", "#77A363", "#325832"
DOWN, DOWNL, DOWND = "#E0D9C6", "#ECE6D6", "#BDB49E"
SEED, INK = ("#2E2018", "#5A422D", "#8A6A4A"), "#2A1C12"
E, N, Z = np.array([0.853, 0.522, 0]), np.array([0.522, -0.853, 0]), np.array([0, 0, 1.0])          # the front camera's right, toward it, up
Q = 0.0013
BC, BR = np.array([0, -0.02, 0.638]), np.array([0.218, 0.195, 0.211])
FC, TURN = np.array([0.004, -0.196, 0.488]), math.radians(12)                               # her head looks a little toward the viewer
AX = np.array([[math.cos(TURN), math.sin(TURN), 0], [math.sin(TURN), -math.cos(TURN), 0], [0, 0, 1.0]])   # the head's own ways: aside, forward, up


def h(p):
    return FC + np.asarray(p, float) @ AX


def frond(b, name, pts, wide, bone, tones, face, thick=0.012, mirror=False, point=0.55, n=13, m=10, surface="leaf", tilt=0.0):
    """A leaf along a curve, rounded on both faces, a soft ridge down its middle, dark at its root and light toward its point."""
    L = spline(pts, n=n); T, A, B = frames(L, face=face); t = np.linspace(0, 1, n); w = wide / 2 * np.interp(t, [0, 0.12, point, 0.85, 1], [0.45, 0.76, 1, 0.52, 0.03]); q = 2 * math.pi * np.arange(m) / m
    if tilt:
        c, s = math.cos(math.radians(tilt)), math.sin(math.radians(tilt)); A, B = A * c + B * s, B * c - A * s
    X, Y = np.cos(q), np.sign(np.sin(q)) * np.abs(np.sin(q)) ** 1.5; V = np.concatenate([L[i] + A[i] * (X * w[i])[:, None] + B[i] * (Y * thick / 2 * min(1, w[i] / (0.4 * w.max())))[:, None] for i in range(n)] + [L[:1], L[-1:]])
    F = [[i * m + j, i * m + (j + 1) % m, i * m + m + (j + 1) % m, i * m + m + j] for i in range(n - 1) for j in range(m)] + [[n * m, (j + 1) % m, j] for j in range(m)] + [[n * m + 1, n * m - m + j, n * m - m + (j + 1) % m] for j in range(m)]
    k = np.concatenate([np.repeat(t, m), [0, 1]]); C = ramp(np.clip(0.1 + 0.85 * k, 0, 1), [(0, tones[0]), (0.42, tones[1]), (1, tones[2])]); b.add(name, outward((V, F)), None, bone, tint=C, fuse=False, mirror=mirror, surface=surface)


# ---- the small green figure -----------------------------------------------------------------------------------------
BUD = np.array([0, -0.112, 0.0])


def round_(a, r, z):
    q = math.radians(a); return BUD + np.array([r * math.sin(q), -r * 0.94 * math.cos(q), z])


def add_figure(b):
    V, F = ell((0, 0, 0), (0.061, 0.056, 0.053), deform=lambda V: V * np.stack([1 + 0.08 * np.clip(-V[:, 2], 0, 1), np.ones(len(V)), np.ones(len(V))], 1)); b.add("face", outward((h(V), F)), FACE, "head")
    V, F = ell((0, 0.047, -0.016), (0.023, 0.019, 0.016)); b.add("muzzle", outward((h(V), F)), FACE, "head")
    b.add("neck", tube([h((0, -0.012, -0.03)), (0, -0.142, 0.432), (0, -0.118, 0.4)], [0.034, 0.036, 0.042]), FACED, "body")
    b.add("bud", ell(BUD + (0, 0, 0.366), (0.064, 0.061, 0.082)), DEEP, "body")
    b.add("stump", ell(BUD + (0.021, 0, 0.282), (0.0165, 0.0165, 0.03), sub=3), DEEP, "body", mirror=True)
    b.paint(lambda P: 0.55 * smoothstep(0.33, 0.27, P[:, 2]), DEEPD, on=["bud", "stump"]); b.paint(lambda P: 0.45 * smoothstep(0.462, 0.44, P[:, 2]), FACED, on=["face"])


def add_leaves(b):
    # six broad leaves lapped round the bud, then the ruff at the neck with one long leaf before the breast
    for tag, turn, z0, z1, r0, r1, w, tones in (("low", 30, 0.392, 0.292, 0.056, 0.046, 0.084, (DEEPD, DEEP, DEEPL)), ("high", 0, 0.436, 0.326, 0.044, 0.064, 0.086, (DEEPD, DEEP, DEEPL))):
        for i in range(6):
            a = turn + i * 60; q = math.radians(a); m = (z0 + z1) / 2
            frond(b, f"{tag}{i}", [round_(a, r0, z0), round_(a, max(r0, r1) + 0.013, m + 0.014), round_(a, r1 + 0.017, z1 + 0.024), round_(a, r1 + 0.012, z1)], w, "body", tones, (math.sin(q), -math.cos(q), 0.1), 0.014, point=0.46)
    for i, (a, l, dz, w) in enumerate(((4, 0.05, -0.095, 0.064), (46, 0.07, -0.056, 0.058), (-40, 0.07, -0.056, 0.058), (88, 0.082, -0.03, 0.054), (-84, 0.082, -0.03, 0.054), (132, 0.08, -0.034, 0.056), (-130, 0.08, -0.034, 0.056), (180, 0.074, -0.05, 0.06))):
        q = math.radians(a); frond(b, f"ruff{i}", [round_(a, 0.024, 0.442), round_(a, 0.024 + l * 0.5, 0.438 + dz * 0.12), round_(a, 0.024 + l * 0.85, 0.442 + dz * 0.55), round_(a, 0.024 + l, 0.442 + dz)], w, "body", (LEAFD, LEAF, LEAFL), (math.sin(q) * 0.7, -math.cos(q) * 0.7, 0.75), 0.013, point=0.42)


# ---- the wings, in the first view's pixels --------------------------------------------------------------------------
def wing_at(X, Y, off=0.0):
    x = (X - 255) * Q * 1.13; return np.array([x, -0.112 + 0.16 * (x - 0.05) - off, 0.062 + (627 - Y) * Q])


def add_wings(b):
    face = unit(0.16, -1, 0.05); k = 0
    def leaf(root, mid, tip, w, tones, off, thick=0.012, point=0.6):
        nonlocal k; frond(b, f"quill{k}", [wing_at(*root, off), wing_at(*mid, off), wing_at(*tip, off)], w * Q, "wing{s}", tones, face, thick, mirror=True, point=point, tilt=6); k += 1
    back, middle, lit = (DEEPD, DEEP, DEEPL), (LEAFD, LEAF, LEAF), (LEAF, LEAFL, LEAFL)
    b.add("arm", tube([wing_at(280, 346), wing_at(335, 356), wing_at(395, 376), wing_at(432, 404)], [0.024, 0.024, 0.018, 0.009], seg=14), LEAF, "wing{s}", fuse=False, mirror=True, surface="leaf")
    # six long leaves of the hand and the arm, spread like fingers
    for i, (r, m, t, w) in enumerate((((385, 380), (458, 446), (516, 532), 42), ((372, 378), (430, 452), (474, 530), 42), ((352, 372), (400, 444), (434, 508), 40), ((330, 366), (368, 428), (394, 480), 38), ((308, 360), (338, 412), (358, 452), 36), ((290, 354), (310, 396), (324, 428), 34))):
        leaf(r, m, t, w, back, -0.003 + 0.0035 * (i % 2), 0.013)
    for sg in (1, -1):                                                             # and on either face the lighter ones that cover their roots
        leaf((392, 376), (464, 414), (522, 474), 36, lit, sg * 0.012, 0.014)
        for i, (r, m, t, w) in enumerate((((376, 372), (420, 412), (452, 462), 38), ((346, 364), (384, 404), (408, 446), 36), ((318, 356), (350, 394), (370, 428), 34), ((292, 350), (316, 382), (332, 410), 32))):
            leaf(r, m, t, w, middle, sg * (0.011 + 0.002 * (i % 2)), 0.011)
        for i, (r, m, t, w) in enumerate((((372, 362), (408, 384), (438, 416), 34), ((336, 352), (370, 376), (394, 404), 34), ((302, 345), (334, 366), (354, 390), 33))):
            leaf(r, m, t, w, lit, sg * (0.02 + 0.002 * (i % 2)), 0.011)


def add_roots(b):
    for i, (P, y, side) in enumerate((([(248, 432), (246, 478), (232, 516), (238, 558)], -0.118, -1), ([(258, 432), (268, 486), (262, 540), (282, 590)], -0.128, 1), ([(268, 432), (292, 486), (300, 545), (318, 608)], -0.108, 1), ([(274, 430), (306, 472), (328, 506), (350, 546)], -0.12, 1), ([(250, 432), (232, 470), (208, 500), (198, 536)], -0.108, 1), ([(262, 432), (278, 476), (284, 520), (262, 566)], -0.1, -1))):
        L = spline([((X - 262) * Q, y - 0.02 * j / 3, 0.062 + (627 - Y) * Q) for j, (X, Y) in enumerate(P)], n=30); V, F = tube(L[:28], np.linspace(0.0105, 0.0072, 28), seg=9, per=1)
        b.add(f"root{i}", outward((V, F)), None, "body", tint=ramp((0.31 - V[:, 2]) / 0.2, [(0, DEEP), (1, DEEPL)]), fuse=False, surface="leaf")
        for j, (at, l) in enumerate(((10, 0.044), (18, 0.05), (26, 0.064))):
            d = unit(*(L[at + 2] - L[at - 2])); s = side * (1 if j % 2 else -1); o = np.array([s, 0, 0]) if j < 2 else np.zeros(3); e = unit(*(d + o * 0.75)); p = L[at]
            frond(b, f"rootleaf{i}{j}", [p, p + e * l * 0.5 + o * 0.004, p + e * l + (0, 0, -0.004)], 0.028, "body", (DEEP, DEEPL, "#8DB585"), (0.3, -1, 0.1), 0.011, n=9, m=8)


# ---- the thistledown --------------------------------------------------------------------------------------------------
def tufts(c, r, seed=4):
    """
    The locks of a ball of down: (three places, the way its flat looks, breadth) of each. They lie in rows lapped over one
    another, combed from the middle of either face outward, and along the outline the last row stands up and leans one way.
    """
    rs = np.random.RandomState(seed); out = []
    def on(e, q, off):
        d = (E * math.cos(q) + Z * math.sin(q)) * math.cos(e) + N * math.sin(e); n = unit(*(d / r)); d = d / np.linalg.norm(d); return c + d * r + n * off, n
    for e, m, l, up, w in ((0.0, 28, 0.0, 0.066, 0.034), (0.34, 19, 0.3, 0.026, 0.045), (0.72, 13, 0.36, 0.017, 0.054), (1.1, 9, 0.4, 0.013, 0.056), (1.45, 5, 0.42, 0.012, 0.058)):
        for sg in (1, -1) if e else (1,):
            for i in range(m):
                q = 2 * math.pi * (i + 0.5 * (sg > 0) + rs.uniform(-0.14, 0.14)) / m; g = rs.uniform(0.86, 1.14); t = 0.1 / max(math.cos(e), 0.4)
                p, n = on(sg * e, q, -0.014); a, _ = on(sg * (e - l * 0.45 * g), q + t * 0.4, 0.003 if e else 0.022); z, _ = on(sg * (e - l * g), q + t, up * g)
                if p[1] < -0.09 and p[2] < 0.6 and abs(p[0]) < 0.15:                          # none before her brow: the fringe is there
                    continue
                out.append(([p, a, z], n if e else N, w * g, 0.3 if e else 0.6))
    return out


def add_down(b):
    """The down, its points and the parted fringe that falls out of it to either side of her brow, all one mass."""
    f = dict(surface="fur"); b.add("down", ell(BC, BR, sub=5), DOWN, "body", **f); b.add("brow", ell((0.004, -0.128, 0.592), (0.155, 0.118, 0.092), sub=4), DOWN, "body", **f)
    for i, (L, n, w, thin) in enumerate(tufts(BC, BR)):
        b.add(f"tuft{i}", blade(L, [w * 0.8, w, 0.0016], n, thin), DOWN, "body", **f)
    for i, (u0, f0, v0, u1, f1, v1, r) in enumerate(((0.01, 0.0, 0.096, 0.034, 0.057, 0.032, 0.027), (0.034, -0.012, 0.096, 0.072, 0.026, -0.004, 0.033), (0.072, -0.038, 0.082, 0.106, -0.016, -0.046, 0.038), (0.118, -0.074, 0.06, 0.15, -0.062, -0.054, 0.04))):
        for s in (1, -1):
            p, q = np.array((u0 * s, f0, v0)), np.array((u1 * s, f1, v1)); m = (p + q) / 2 + (0.004 * s, 0.018, 0.014); V, F = blade([h(p), h(m), h(q)], [r, r * 0.88, 0.0015], way((s * u0 * 4, 1, 0.3)), 0.6); b.add(f"lock{s}{i}", outward((V, F)), DOWN, "body", **f)
    # the ball itself a tone deeper than the locks that lie on it, each lock pale toward its tip; a little shade under the whole
    deep = lambda P: np.linalg.norm((P - BC) / BR, axis=1); front = lambda P: smoothstep(-0.12, -0.2, P[:, 1]) * smoothstep(0.7, 0.6, P[:, 2])
    pole = lambda P: np.abs(((P - BC) / BR) @ N) / deep(P)
    b.paint(lambda P: 0.95 * smoothstep(1.075, 1.01, deep(P)) * (1 - front(P)) * smoothstep(0.985, 0.93, pole(P)), "#CDC5B0"); b.paint(lambda P: 0.9 * smoothstep(1.065, 1.13, deep(P)), DOWNL)
    b.paint(lambda P: 0.35 * smoothstep(0.55, 0.42, P[:, 2]) * (1 - front(P)), DOWND)


def spoke(b, name, c, r, d, l, bone="body", w=0.0225, teeth=6):
    """A plume of thistledown: a stalk with barbs to either side swept toward the brown seed at its end, its flat to the cameras."""
    d = unit(*d); p = c + d / math.sqrt(((d / r) ** 2).sum()) * 0.96; t = np.linspace(0, 1, 56); g = w * np.interp(t, [0, 0.35, 0.65, 0.9, 1], [0.5, 1, 0.8, 0.42, 0.2])
    saw = lambda o: 0.7 + 0.3 * ((t * teeth + o) % 1) ** 1.3; shp, _, x, _ = gl.vane(p + d * (t * l)[:, None], g * saw(0.0), g * saw(0.5), N, 0.0115)
    b.add(name, shp, None, bone, tint=ramp(np.abs(x), [(0, "#C9C4AB"), (1, "#E6E3D6")]), fuse=False, surface="fur"); b.add(name + "stalk", outward(tube([p - d * 0.01, p + d * l], [0.0068, 0.0052], seg=8)), "#BDB79A", bone, fuse=False, surface="fur"); e = p + d * l
    V, F = tube([e - d * 0.006, e + d * 0.006, e + d * 0.018, e + d * 0.028], [0.006, 0.0122, 0.0115, 0.0055], seg=12, per=4); b.add(name + "seed", outward((V, F)), None, bone, tint=ramp((V - e) @ unit(-0.2, -0.4, 0.9) / 0.012, [(-1, SEED[0]), (0.2, SEED[1]), (1, SEED[2])]), fuse=False, surface="body")


#         degrees round from the camera's right, how far toward the front camera (sine), length
SPOKES = ((87, 0.12, 0.112), (60, -0.2, 0.12), (36, 0.22, 0.116), (14, -0.24, 0.108), (-8, 0.18, 0.112), (-33, -0.12, 0.108), (113, -0.2, 0.116), (138, 0.2, 0.12), (161, -0.18, 0.11), (183, 0.2, 0.112), (208, -0.16, 0.108),
          (74, 0.46, 0.118), (126, 0.46, 0.118), (47, -0.46, 0.118), (100, -0.46, 0.118))


def add_spokes(b):
    for i, (a, s, l) in enumerate(SPOKES):
        q = math.radians(a); g = math.sqrt(1 - s * s); spoke(b, f"spoke{i}", BC, BR, (E * math.cos(q) + Z * math.sin(q)) * g + N * s, l + 0.024)


def way(d):
    d = np.asarray(d, float) @ AX; return d / np.linalg.norm(d)


class Spot:
    """A place on her turned face: u outward, v up."""

    def __init__(self, tree, p, n, s=1):
        m = np.array([s, 1, 1.0]); self.p, self.n = h(np.array(p) * m), way(np.array(n) * m); self.x = unit(*np.cross(Z, self.n)) * s; self.y = np.cross(self.n, self.x * s); self.at = so.caster(tree, lambda u, v: (self.p + self.x * u + self.y * v + self.n * 0.2, -self.n))


def add_face(b, tree):
    V, F = ell((0, 0.065, -0.0085), (0.0056, 0.0045, 0.0042), sub=3); b.add("nose", outward((h(V), F)), INK, "head", fuse=False)
    at = Spot(tree, (0, 0.05, -0.022), (0, 1, 0)).at; b.add("smile", cutout(at, so.stroke([(-0.0205, 0.0045), (-0.01, -0.0035), (0, -0.0052), (0.01, -0.0035), (0.0205, 0.0045)], 0.0046), 0.002, 0.006, 0.006), INK, "head", fuse=False)
    for s in (1, -1):
        b.add(f"cheek{s}", cutout(Spot(tree, (0.041, 0.03, -0.018), (0.72, 0.7, -0.1), s).at, so.oval(0.0125, 0.0078, n=20), 0.002, 0.005, 0.008), FACEL, "head", fuse=False)


def thistlewisp(src, out):
    k = Kit(src, coat="leaf"); b = Bird(k)
    add_figure(b); tree = b.skin(0.006)
    add_leaves(b); add_face(b, tree); add_wings(b); add_roots(b); add_spokes(b)
    ob = b.build(voxel=0.006, smooth=4, band=0.005, wband=0.025)
    P, F, _ = k.surfaces[k.name]; tree = BVHTree.FromPolygons(P.tolist(), F); half = (0.0142, 0.0142); ALM = [(-1.0, -0.12), (-0.62, 0.5), (-0.05, 0.86), (0.55, 0.78), (1.08, 0.3), (0.72, -0.42), (0.1, -0.84), (-0.58, -0.68)]
    almond = [(u * half[0], v * half[1]) for u, v in spline([(*q, 0) for q in ALM], per=4, closed=True)[:, :2]]
    disc = lambda x, y, r, g, n=26: [((x + r * math.cos(q)) * half[0], (y + g * math.sin(q)) * half[1]) for q in np.linspace(0, 2 * math.pi, n, endpoint=False)]
    dark = lambda u, v: ramp(-v / half[1], [(-1, INK), (0.1, INK), (0.85, "#7A5230"), (1.0, "#7A5230")])
    def lay(state):
        for s in (1, -1):
            f = Spot(tree, (0.0325, 0.045, 0.0055), (0.5, 0.86, 0.06), s)
            so.eye(b, f, f"eye{s}", state, [(almond, dark, None, 0.003), (disc(-0.2 * s, 0.34, 0.25, 0.24, 12), "#FFFFFF", None, 0.005)], half, INK, brow=(0.45, 0.35), bone="head", line=0.24, fine=0.007, width=1.08)
    states(b, lay)
    add_down(b); b.build(name="down", voxel=0.0066, smooth=5, band=0.006, wband=0.03)
    for o in [ob] + [q for q in bpy.data.objects if q.name.startswith("eyes.")]:
        eased(o, "head", "body", 0.55)
    k.export(out)


if __name__ == "__main__":
    thistlewisp(*args())
