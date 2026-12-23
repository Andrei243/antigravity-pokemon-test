# Reefcrown (No. 2222 of our own, grown from Corsola) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/reefcrown.py -- <the export's Reefcrown.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/johto/2222-Reefcrown.jpg) and its three views: Corsola's pink ball grown
# into a beast of reef stone that leans on two great fists: pale stone above, sea green below as Corsola's blue was, a
# broad turtle's face carried low before the shoulders, and over its brow and all its back Corsola's branches grown into
# a crown of forked coral, pink, white, orange and mauve, with small fish among them, and a pearl set at its front.
# Barnacles, a scallop and weed grow on the stone.
# The skeleton: body (0, 0, 0.178), coral (0, 0, 0.325), leg (0.073, -0.063, 0.105), hind (0.073, 0.063, 0.105): the
# head has no bone and goes with the body.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, hull, lathe, sheet, srgb, inside, smoothstep, unit, spline, on_ell, facets, polygon, outward, axes, sibling, args

Bird = sibling("glacirune").Bird                            # a kit whose loose pieces may carry a colour a point
lick = sibling("kirinine").lick
steady = sibling("tripluma").steady
lay_eyes = sibling("pincerex").lay_eyes

STONE, STONE2, SAND, TEAL, TEAL2 = "#BAB598", "#A29E82", "#C6AE92", "#5F978E", "#4C7F78"
PINK, WHITE, ORANGE, PEACH, MAUVE, PALE = "#EE7A9E", "#F6ECE8", "#F2904E", "#F7A27C", "#C4628F", "#F6BBAE"
INK, LINE, IRIS, IRIS2 = "#26302C", "#6E6650", "#5E9C8A", "#A6D6BE"
BARN, BARN2, SHELLC, WEED, FISH = "#B8ADA6", "#8D8079", "#EDBFC0", "#76843E", "#EE9470"

H, HR = np.array([0.0, -0.185, 0.35]), np.array([0.093, 0.076, 0.066])
PEARL, PR = np.array([0.0, -0.212, 0.456]), 0.05


def noise(P, f, seed):
    x, y, z = P[:, 0] * f, P[:, 1] * f, P[:, 2] * f
    return (np.sin(x + 1.7 * y + seed) + np.sin(1.9 * y - 1.3 * z + 2.3 * seed) + np.sin(1.6 * z + 0.9 * x + 0.7 * seed)) / 3


def rock(c, r, seed, n=18, amount=1.0, rot=(0, 0, 0)):
    return ell(c, np.array(r) * 1.07, rot=rot, deform=facets(n, amount, seed, depth=(0.76, 0.98)))


def add_stone(k):
    k.add("trunk", rock((0, 0.0, 0.262), (0.158, 0.172, 0.132), 3, 26), STONE, "body")
    k.add("chest", rock((0, -0.09, 0.27), (0.135, 0.095, 0.1), 5), STONE, "body")
    k.add("hump", rock((0, 0.05, 0.345), (0.135, 0.13, 0.075), 8), STONE, "body")
    k.add("belly", rock((0, 0.03, 0.2), (0.135, 0.14, 0.085), 41), TEAL, "body")
    k.add("tail", tube([(0, 0.13, 0.25), (0.02, 0.2, 0.235), (0.05, 0.262, 0.222), (0.065, 0.29, 0.222)], [0.075, 0.058, 0.042, 0.026], seg=9), STONE, "body")
    # the forelegs: a cap of stone at the shoulder, an arm set wide, a forearm like a boulder, a fist on its knuckles
    k.add("cap", rock((0.158, -0.055, 0.345), (0.083, 0.092, 0.07), 12, rot=(0, 18, 0)), STONE, "body", mirror=True)
    k.add("arm", tube([(0.15, -0.065, 0.3), (0.19, -0.1, 0.235), (0.21, -0.13, 0.18)], [0.066, 0.06, 0.062], seg=9), STONE, "leg{s}", mirror=True)
    k.add("fore", rock((0.218, -0.142, 0.152), (0.075, 0.074, 0.098), 17, rot=(6, -6, 0)), STONE, "leg{s}", mirror=True)
    k.add("fist", rock((0.216, -0.15, 0.062), (0.07, 0.062, 0.058), 21), TEAL, "leg{s}", mirror=True)
    for i, dx in enumerate((-0.049, -0.017, 0.017, 0.047)):
        k.add(f"finger{i}", ell((0.216 + dx, -0.196 + 6 * dx * dx, 0.04), (0.0205, 0.028, 0.037)), TEAL, "leg{s}", mirror=True)
    # the hind legs, short and bent
    k.add("thigh", rock((0.135, 0.09, 0.18), (0.082, 0.092, 0.095), 25), STONE, "hind{s}", mirror=True)
    k.add("shin", tube([(0.14, 0.095, 0.14), (0.146, 0.09, 0.085), (0.146, 0.082, 0.045)], [0.062, 0.054, 0.052], seg=9), STONE, "hind{s}", mirror=True)
    for i, dx in enumerate((-0.034, 0.0, 0.034)):
        k.add(f"toe{i}", ell((0.146 + dx, 0.03 + 8 * dx * dx, 0.024), (0.0205, 0.03, 0.0245)), TEAL, "hind{s}", mirror=True)
    # the face: a broad turtle's head, a blunt snout, a plate of stone hanging at each cheek
    k.add("nape", ell((0, -0.12, 0.33), (0.1, 0.08, 0.075)), STONE2, "body")
    k.add("head", ell(H, HR), SAND, "body")
    k.add("snout", ell(H + (0, -0.056, -0.022), (0.058, 0.04, 0.037)), SAND, "body")
    k.add("jaw", ell(H + (0, -0.034, -0.046), (0.066, 0.046, 0.024)), SAND, "body")
    k.add("cheek", rock(H + (0.077, -0.016, -0.04), (0.03, 0.045, 0.038), 31, 16), STONE, "body", mirror=True)
    # the coral that grips the brow comes down over the eyes to the root of the snout
    k.add("brow", tube([H + (0.012, -0.079, 0.012), H + (0.034, -0.078, 0.036), H + (0.075, -0.048, 0.05), H + (0.108, -0.0, 0.055)], [0.011, 0.0195, 0.021, 0.02]), PEACH, "body", mirror=True)
    k.add("crownfoot", ell(H + (0, -0.018, 0.062), (0.083, 0.06, 0.04)), PEACH, "body")
    k.add("crownmound", ell((0, -0.06, 0.41), (0.125, 0.13, 0.05)), PINK, "body")
    k.add("socket", tube([PEARL + (math.cos(a) * 0.044, 0.028, math.sin(a) * 0.044) for a in np.linspace(0, 2 * math.pi, 11)], [0.02] * 11, seg=10, per=3), PINK, "body")

    rag = lambda P, s: 0.022 * noise(P, 46, s) + 0.012 * noise(P, 105, s + 1)
    k.paint(lambda P: 0.55 * inside(noise(P, 42, 2.0) - (-0.32), 0.12), STONE2, on=["trunk", "hump", "cap", "arm", "fore", "thigh", "shin", "tail", "chest"])
    k.paint(lambda P: 0.7 * inside(0.42 - noise(P, 30, 5.0), 0.05), SAND, on=["trunk", "hump", "thigh", "arm", "tail"])
    k.paint(lambda P: inside(P[:, 2] - 0.212 - rag(P, 0.5), 0.005), TEAL, on=["trunk", "chest"])
    k.paint(lambda P: inside(P[:, 2] - 0.162 - 1.3 * rag(P, 1.5), 0.005), TEAL, on=["fore", "arm"])
    k.paint(lambda P: inside(P[:, 2] - 0.118 - rag(P, 2.5), 0.005), TEAL, on=["shin", "thigh"])
    k.paint(lambda P: inside(P[:, 2] - 0.226 - 0.7 * rag(P, 3.5), 0.005), TEAL, on=["tail"])
    k.paint(lambda P: 0.85 * inside(0.5 - noise(P, 44, 9.0), 0.07) * inside(0.2 - P[:, 2], 0.01), TEAL, on=["chest", "trunk", "fore", "arm", "cap"])
    k.paint(lambda P: 0.75 * inside(P[:, 2] - 0.017 - 0.01 * noise(P, 70, 1.0), 0.008), TEAL2, on=["fist", "finger", "toe", "shin"])
    k.paint(lambda P: 0.7 * inside(P[:, 2] - 0.17 - rag(P, 0.5), 0.01), TEAL2, on=["trunk", "chest"])


def line_on(k, tree, name, pts, d, half, colour, bone, mirror=False, lift=0.0005):
    """A crack: a line of points cast along d on to the fused stone, laid there as a thin dark strip that tapers."""
    L, d = spline(pts, per=5), unit(*d); m = len(L)
    T = np.gradient(L, axis=0); S = np.cross(T, d); S /= np.linalg.norm(S, axis=1, keepdims=True)
    G = np.zeros((m, 3, 3)); w = half * np.sin(np.pi * np.linspace(0.12, 0.96, m)) ** 0.6
    for i in range(m):
        for j, g in enumerate((-1, 0, 1)):
            q = L[i] + S[i] * w[i] * g
            h = tree.ray_cast(Vector(q - d * 0.3), Vector(d))
            G[i, j] = np.array(h[0]) - d * lift if h[0] is not None else q
    k.add(name, outward(sheet(lambda u, v: G, m, 3, 0.005)), colour, bone, fuse=False, mirror=mirror)


def add_cracks(k):
    tree = BVHTree.FromPolygons(*[x.tolist() if hasattr(x, "tolist") else x for x in k._fuse(0.0068, 3)])
    f = (0, 1, 0)
    for i, (P, h, mir) in enumerate((([(0.0, -0.3, 0.27), (0.004, -0.3, 0.235), (-0.004, -0.3, 0.2)], 0.0036, False), ([(0.004, -0.3, 0.215), (0.045, -0.3, 0.205), (0.095, -0.3, 0.232), (0.12, -0.3, 0.262)], 0.0038, True),
                                     ([(-0.05, -0.3, 0.168), (0.0, -0.3, 0.176), (0.055, -0.3, 0.164)], 0.0034, False))):
        line_on(k, tree, f"crack{i}", P, f, h, LINE if i < 2 else "#3F6B66", "body", mirror=mir)
    for i, (P, d, h, c) in enumerate((([(0.17, -0.3, 0.2), (0.2, -0.3, 0.17), (0.215, -0.3, 0.13), (0.25, -0.3, 0.11)], f, 0.0032, "#4C7570"),)):
        line_on(k, tree, f"armcrack{i}", P, d, h, c, "leg{s}", mirror=True)
    # the mouth, wide and level, turned down at its ends
    P = [H + np.array(p) for p in ((-0.06, -0.1, -0.05), (-0.04, -0.1, -0.036), (-0.013, -0.1, -0.0345), (0, -0.1, -0.039), (0.013, -0.1, -0.0345), (0.04, -0.1, -0.036), (0.06, -0.1, -0.05))]
    line_on(k, tree, "mouth", P, f, 0.0046, "#5A4838", "body")
    for s in (1, -1):
        h = tree.ray_cast(Vector(H + (0.014 * s, -0.3, -0.006)), Vector((0, 1, 0)))[0]
        k.add(f"nostril{s}", ell(np.array(h), (0.0055, 0.003, 0.0036), sub=2), "#6B5644", "body", fuse=False)
    return tree


def coral(b, name, root, d, L, r, colour, side, forks, tip=0.62, bow=0.08, bone="coral"):
    """
    A branch of coral: a stem from root along d, bowed to its side, and stubs forked off it by turns (share of the way
    along, which side, share of the length); paler toward its ends, which are round.
    """
    d = unit(*d); s = np.array(side, float); s = unit(*(s - d * (s @ d))); root = np.array(root, float)
    bend = lambda t: root + d * L * t + s * L * bow * math.sin(math.pi * t * 0.9)
    V, F, T = [], [], []
    def put(P, R, t0, t1):
        v, f = outward(tube(P, R, seg=9, per=3))
        q = np.clip(((v - P[0]) @ unit(*(P[-1] - P[0]))) / max(np.linalg.norm(P[-1] - P[0]), 1e-6), 0, 1)
        F.extend([[i + len(V) for i in g] for g in f]); V.extend(v.tolist()); T.extend((t0 + (t1 - t0) * q).tolist())
    put(np.array([bend(t) for t in (0, 0.3, 0.6, 0.85, 1.0)]), [r * 1.25, r, r * 0.85, r * 0.72, r * tip], 0, 1)
    for t, g, ln in forks:
        a = bend(t); e = unit(*(d * 0.55 + s * g)); m = L * ln
        P = np.array([a, a + e * m * 0.45, a + e * m * 0.75 + d * m * 0.16, a + e * m * 0.9 + d * m * 0.42])
        put(P, [r * 0.82, r * 0.7, r * 0.64, r * tip * 0.92], t, 1)
        if ln > 0.4:                                        # a long fork has a stub of its own
            c = P[1] + (P[2] - P[1]) * 0.3; e2 = unit(*(s * g - d * 0.1))
            put(np.array([c, c + e2 * m * 0.24, c + e2 * m * 0.36 + d * m * 0.06]), [r * 0.62, r * 0.6, r * tip * 0.86], (t + 1) / 2, 1)
    T = np.array(T)[:, None]; C, W = srgb(colour), srgb("#FFF4EE")
    tint = C * (0.72 + 0.28 * smoothstep(0, 0.4, T)) * (1 - 0.3 * T ** 2) + W * 0.3 * T ** 2
    b.add(name, (np.array(V), F), None, bone, tint=tint, fuse=False, surface="shell")


def add_crown(b):
    y, n = -0.0, 0
    ROWS = [  # root, way, length, radius, colour, forks
        ((0.066, -0.205, 0.395), (1, 0.12, 0.42), 0.175, 0.0175, PEACH, ((0.35, 1, 0.42), (0.6, -0.8, 0.26), (0.72, 1, 0.3))),
        ((-0.066, -0.205, 0.395), (-1, 0.12, 0.42), 0.165, 0.0175, PEACH, ((0.35, -1, 0.42), (0.6, 0.8, 0.26), (0.72, -1, 0.3))),
        ((0.052, -0.17, 0.44), (0.62, 0.02, 1), 0.175, 0.0175, WHITE, ((0.3, 1, 0.45), (0.5, -1, 0.4), (0.74, 1, 0.24))),
        ((-0.052, -0.17, 0.44), (-0.68, 0.02, 1), 0.165, 0.0175, WHITE, ((0.3, -1, 0.42), (0.5, 1, 0.42), (0.72, -1, 0.26))),
        ((-0.004, -0.13, 0.455), (-0.05, 0.06, 1), 0.27, 0.0225, PINK, ((0.36, -1, 0.3), (0.52, 1, 0.42), (0.74, -1, 0.2))),
        ((0.055, -0.09, 0.44), (0.32, 0.05, 1), 0.23, 0.021, PALE, ((0.4, 1, 0.42), (0.55, -1, 0.34), (0.78, 1, 0.2))),
        ((-0.06, -0.09, 0.44), (-0.36, 0.05, 1), 0.215, 0.02, ORANGE, ((0.42, -1, 0.36), (0.56, 1, 0.4), (0.78, -1, 0.2))),
        ((0.105, -0.06, 0.415), (0.8, 0.02, 1), 0.23, 0.021, PINK, ((0.4, 1, 0.36), (0.58, -1, 0.36), (0.76, 1, 0.24))),
        ((-0.105, -0.06, 0.41), (-0.85, 0.02, 0.9), 0.215, 0.021, MAUVE, ((0.4, 1, 0.38), (0.55, -1, 0.32), (0.78, 1, 0.22))),
        ((0.12, 0.0, 0.395), (1, 0.14, 0.62), 0.2, 0.0215, ORANGE, ((0.34, 1, 0.42), (0.55, -1, 0.3), (0.74, 1, 0.26))),
        ((-0.12, 0.0, 0.395), (-1, 0.14, 0.55), 0.18, 0.021, ORANGE, ((0.34, -1, 0.4), (0.55, 1, 0.34), (0.74, -1, 0.26))),
        ((0.01, -0.015, 0.42), (0.08, 0.2, 1), 0.245, 0.0215, MAUVE, ((0.36, 1, 0.38), (0.52, -1, 0.36), (0.78, 1, 0.2))),
        ((0.075, 0.04, 0.405), (0.42, 0.34, 1), 0.215, 0.0205, MAUVE, ((0.38, -1, 0.4), (0.56, 1, 0.34), (0.78, -1, 0.2))),
        ((-0.065, 0.04, 0.405), (-0.4, 0.34, 1), 0.215, 0.0205, PINK, ((0.38, 1, 0.4), (0.56, -1, 0.36), (0.78, 1, 0.2))),
        ((0.03, 0.095, 0.385), (0.14, 0.62, 1), 0.185, 0.0185, WHITE, ((0.36, -1, 0.42), (0.52, 1, 0.42), (0.78, -1, 0.22))),
        ((0.105, 0.085, 0.37), (0.95, 0.6, 0.55), 0.15, 0.0185, MAUVE, ((0.36, 1, 0.42), (0.6, -1, 0.32))),
        ((-0.1, 0.09, 0.37), (-0.9, 0.6, 0.6), 0.15, 0.0185, MAUVE, ((0.36, -1, 0.42), (0.6, 1, 0.32))),
        ((-0.035, 0.1, 0.38), (-0.2, 0.75, 0.8), 0.15, 0.0185, ORANGE, ((0.36, 1, 0.42), (0.6, -1, 0.34)))]
    for i, (o, d, L, r, c, forks) in enumerate(ROWS):
        coral(b, f"coral{i}", o, d, L, r, c, (1, -0.15, 0.0) if abs(d[2]) > abs(d[0]) * 0.8 else (0, 0, 1.0), forks if abs(d[2]) > abs(d[0]) * 0.8 else tuple((t, abs(g) * (1 if j != 1 else -1), q) for j, (t, g, q) in enumerate(forks)), bow=0.07 * (1 if i % 2 else -1))
    # knobs on the mound
    for i, (a, yy) in enumerate(((0.5, -0.1), (-0.55, -0.12), (1.0, 0.02), (-1.0, 0.03), (0.2, 0.06), (-0.4, 0.08))):
        p = np.array([0.1 * math.sin(a) * 1.15, yy, 0.41 + 0.045 * math.cos(a)])
        b.add(f"knob{i}", ell(p, (0.024, 0.024, 0.022), sub=2), (PINK, PALE, MAUVE)[i % 3], "coral", fuse=False, surface="shell")


def fish(b, i, at, ahead):
    """A small fish: a round body, a fan of a tail, one fin, an eye a side."""
    a = unit(*ahead); u = np.array([0, 0, 1.0]); s = np.cross(u, a); M = np.stack([a, s, u], 1)
    V, F = ell((0, 0, 0), (0.0225, 0.0105, 0.0165), sub=3)
    P = [hull(np.array([(-0.015, 0.004, 0), (-0.015, -0.004, 0), (-0.036, 0.0025, 0.014), (-0.036, -0.0025, 0.014), (-0.031, 0.002, 0), (-0.036, 0.0025, -0.013), (-0.036, -0.0025, -0.013)])),
         hull(np.array([(0.004, 0.003, 0.013), (0.004, -0.003, 0.013), (-0.012, 0.002, 0.011), (-0.012, -0.002, 0.011), (-0.008, 0.0, 0.025)]))]
    for q, (v, f) in enumerate([(V, F)] + P):
        b.add(f"fish{i}{q}", outward((v @ M.T + np.array(at), f)), FISH if q == 0 else "#F7B28E", "coral", fuse=False)
    for g in (1, -1):
        b.add(f"fisheye{i}{g}", ell(np.array([0.013, 0.0085 * g, 0.004]) @ M.T + np.array(at), (0.0036,) * 3, sub=2), INK, "coral", fuse=False)


def add_growths(b, tree):
    def seat(p, d):
        h = tree.ray_cast(Vector(np.array(p, float)), Vector(unit(*d)))
        return np.array(h[0]), np.array(h[1])
    # barnacles: pale cups on the forearms, a few on a hind leg and the back
    for i, (p, d, r, bone, mir) in enumerate((((0.4, -0.17, 0.165), (-1, 0.1, 0), 0.024, "leg{s}", True), ((0.4, -0.125, 0.135), (-1, 0, 0), 0.02, "leg{s}", True), ((0.4, -0.175, 0.112), (-1, 0.15, 0), 0.018, "leg{s}", True), ((0.232, -0.4, 0.15), (0, 1, 0), 0.017, "leg{s}", True),
                                              ((0.4, 0.1, 0.12), (-1, 0, 0), 0.018, "hind{s}", True), ((0.4, 0.07, 0.085), (-1, 0, 0), 0.015, "hind{s}", True))):
        q, n = seat(p, d); h = r * 0.95; o = q - n * r * 0.45
        b.add(f"barn{i}", lathe(o, n, [(0, 0), (r * 1.18, 0), (r * 0.98, h), (r * 0.74, h * 1.28), (r * 0.5, h * 1.22), (r * 0.42, h * 0.95), (0, h * 0.9)], seg=11), BARN, bone, fuse=False, mirror=mir, surface="shell")
        b.add(f"barnin{i}", ell(o + n * h * 0.9, np.array([1, 1, 1]) * r * 0.36, sub=2), BARN2, bone, fuse=False, mirror=mir)
    # scallops on the shoulder and the back
    for i, (p, d, r, turn, bone) in enumerate((((0.215, -0.3, 0.36), (-0.25, 1, 0), 0.034, 0.2, "body"), ((0.15, -0.3, 0.352), (0, 1, 0), 0.023, -0.5, "body"), ((-0.4, 0.04, 0.35), (1, 0, 0), 0.03, 0.4, "body"), ((0.06, 0.5, 0.33), (0, -1, 0), 0.03, 0.3, "body"), ((-0.07, 0.5, 0.3), (0, -1, 0), 0.025, -0.4, "body"))):
        q, n = seat(p, d); x = unit(*np.cross((0, 0, 1.0), n)); u = np.cross(n, x)
        x, u = x * math.cos(turn) + u * math.sin(turn), u * math.cos(turn) - x * math.sin(turn)
        def at(U, W, q=q, n=n, x=x, u=u, r=r):
            a = (U - 0.5) * 2.5; R = W * r * (1 + 0.05 * np.cos(14 * np.pi * U)); rise = 0.42 * r * np.sin(np.pi * np.clip(W * 0.86 + 0.08, 0, 1)) * (1 + 0.13 * np.cos(14 * np.pi * U))
            return q + (np.sin(a) * R)[..., None] * x + (np.cos(a) * R - r * 0.45)[..., None] * u + (rise + 0.002)[..., None] * n
        v, f = outward(sheet(lambda U, W: at(U, 0.03 + 0.97 * W), 29, 7, 0.005))
        t = np.tile(np.tile(np.linspace(0, 1, 7), 29), 2)[:, None]; g = np.tile(np.repeat(np.cos(14 * np.pi * np.linspace(0, 1, 29)), 7), 2)[:, None]
        b.add(f"scallop{i}", (v, f), None, bone, tint=srgb("#D88FA6") * (1 - t) + srgb(SHELLC) * t - 0.1 * (g < -0.3), fuse=False, surface="shell")
    # weed
    for i, (p, d, bone, size) in enumerate((((0.245, -0.12, 0.6), (0, 0, -1), "leg{s}", 1.0), ((0.17, 0.005, 0.7), (0, 0, -1), "body", 0.9), ((0.4, 0.1, 0.3), (-1, 0, 0), "body", 0.9))):
        q, n = seat(p, d)
        for j, (a, L) in enumerate(((-0.55, 0.06), (0.05, 0.08), (0.6, 0.055))):
            e = unit(math.sin(a) + 0.35, -0.1 * j, math.cos(a)); L *= size
            b.add(f"weed{i}{j}", lick([q - n * 0.006, q + e * L * 0.4 + (0.006, 0, 0), q + e * L * 0.75 - (0.004, 0, 0), q + e * L + (0.01, 0, 0.004)], [0.0075, 0.0095, 0.0075, 0.002], (0.4, -0.9, 0), 0.5), (WEED, "#8C9A4C")[j % 2], bone, fuse=False, mirror=True, surface="leaf")


def add_pearl(b):
    V, F = ell(PEARL, (PR, PR, PR))
    n = (V - PEARL) / PR
    base, violet, teal, white = srgb("#C9CDEC"), srgb("#B684DE"), srgb("#7FD0CC"), srgb("#FFFFFF")
    w1 = np.clip(0.5 * n[:, 0] - 0.95 * n[:, 2] + 0.25, 0, 1)[:, None] ** 1.2
    w2 = np.clip(-0.9 * n[:, 0] + 0.25 * n[:, 2] - 0.15, 0, 1)[:, None]
    C = base * (1 - w1) + violet * w1; C = C * (1 - w2) + teal * w2
    for d, r in ((unit(0.12, -0.8, 0.62), 0.32), (unit(0.52, -0.8, 0.3), 0.15)):
        h = inside(np.linalg.norm(n - d, axis=1) - r, 0.05)[:, None]; C = C * (1 - h) + white * h
    b.add("pearl", (V, F), None, "body", tint=C, fuse=False, surface="plastic")


EYE = [(-1.0, -0.5), (-0.62, 0.22), (0.0, 0.72), (0.6, 0.95), (1.0, 0.72), (1.05, 0.0), (0.7, -0.75), (0.1, -1.0), (-0.55, -0.92)]


def eye(u, v):
    r = np.hypot(u + 0.02, v + 0.08)
    c = np.tile(srgb(IRIS), (len(u), 1)); c[v < -0.3] = srgb(IRIS2)
    c[r > 0.86] = srgb("#EDEBDD")
    c[np.hypot((u + 0.02) / 0.42, (v + 0.02) / 0.56) < 1] = srgb(INK)
    c[np.hypot(u + 0.26, v - 0.28) < 0.2] = 1.0
    return c


def add_eyes(k):
    n = unit(0.5, -0.86, 0.0)
    p = H + np.array([0.055, -0.064, -0.0])
    E = [(steady(k, p * (s, 1, 1), n * (s, 1, 1), reach=0.0026), n * (s, 1, 1)) for s in (1, -1)]
    k.eye_states(lambda st: lay_eyes(k, st, E, (0.0275, 0.0285), EYE, eye, SAND, INK, rimwide=1.24, rings=26, segs=80))


def reefcrown(src, out):
    k = Kit(src, coat="shell"); b = Bird(k)
    add_stone(k)
    tree = add_cracks(k)
    add_crown(b)
    add_growths(b, tree)
    add_pearl(b)
    for i, (at, ahead) in enumerate((((0.045, -0.155, 0.665), (-1, -0.25, 0.1)), ((-0.02, -0.17, 0.585), (1, -0.35, 0.1)), ((0.2, -0.085, 0.585), (-1, -0.3, 0)), ((-0.215, -0.08, 0.53), (1, -0.4, 0)), ((0.12, 0.06, 0.6), (-1, 0.5, 0)), ((-0.12, 0.1, 0.56), (1, 0.6, 0)))):
        fish(b, i, at, ahead)
    b.build(voxel=0.0068, smooth=3, band=0.007, wband=0.04)
    add_eyes(k)
    k.export(out)


if __name__ == "__main__":
    reefcrown(*args())
