# Glacitadel sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/glacitadel.py -- <the export's Glacitadel.glb> <out.glb>
#
# Avalugg grown (avalugg.py), from our own drawing and its three views: a heavy beast whose hide is a deep navy ice with
# cracks of blue light in it, armoured in blocks of pale ice. The flat iceberg it carried has become a castle: a mantle of
# broken slabs over its back and on it a keep of four round turrets with battlements, walls between them. Its head is a
# skull of ice with a scowling brow, a jaw wider than itself set with great teeth, a light burning in its throat; it walks on
# great paws of cracked ice, teal crystals that end in points at the elbow over a broad pale foot, with plain lapped plates on
# its shoulders and thighs and a short plated tail swung out to +X.
# The skeleton: body (0, 0, 0.308), head (0, -0.22, 0.242), legR/legL (+-0.154, -0.132, 0.242), hindR/hindL (+-0.154, 0.154,
# 0.242); no tail bone, so the tail is the body's. Every block of ice is loose and flat-faced (regimonolith.py's Golem),
# over one dark fused body.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, hull, sheet, srgb, inside, smoothstep, unit, spline, outward, boxy, sibling, args

m = sibling("regimonolith")
block, boulder, turned = m.block, m.boulder, m.turned
ramp = sibling("glacirune").ramp
cutout = sibling("totemsight").cutout
cast_on = sibling("pharaurum").cast_on
states = sibling("raitenko").states
panel, tone = sibling("excavarch").panel, sibling("guillotyne").tone

PALE = ("#C2DCE8", "#98C5DA", "#639ABC")
ICE = ("#BCDDEB", "#8ABDD6", "#5A94B8")
MANTLE = ("#A9CCDD", "#82B1CA", "#5487A8")                    # the slabs of its back, a step darker than its skull, which stands before them
PAW, CLAW = ("#CFE9F2", "#B3D8E7", "#7DB2CB"), ("#A9DDEA", "#84BDD3", "#5B96B5")      # its legs' pale ice, and the claws'
SNOWDK, GAP, CRACK = "#7FAEC8", "#4D86A5", "#397E9E"                                   # under a foot, between its toes, down its shank
TEAL, TEALLT = ("#A5DEDF", "#66BFC8", "#3E90AC"), ("#C6EDED", "#92D5DA", "#5AAAC0")
TOOTH = ("#D3E4EE", "#B0D2E3", "#7BADC9")
NAVY, NAVYLT, NAVYDK, GLOW, GLOWLT, SLIT = "#213C61", "#2F5078", "#172A48", "#25D0F2", "#9DF4FF", "#1F4A78"
VOXEL = 0.0077
HINGE, GAPE = np.array([0.0, -0.25, 0.35]), 13.0          # the jaw hangs open about here, by so many degrees


def spike(p, d, L, w, seed=0, n=5, sunk=0.3):
    """A shard of ice: broad where it is sunk, drawn to one point."""
    rs = np.random.RandomState(seed); p, d = np.array(p, float), unit(*d); a = unit(*np.cross(d, (0.31, -0.9, 0.2))); c = np.cross(d, a); P = [p + d * L]
    for t, r in ((-sunk, 0.92), (0.25, 1.0), (0.62, 0.58)):
        P += [p + d * L * t + (a * math.cos(q) + c * math.sin(q)) * w * r * rs.uniform(0.86, 1.1) for q in np.linspace(0, 2 * math.pi, n + 1)[:-1] + 0.3 * t]
    return hull(P, merge=4)


# ==== the dark body ================================================================================================================
TAIL = [(0.01, 0.13, 0.315), (0.055, 0.23, 0.245), (0.108, 0.315, 0.19), (0.17, 0.372, 0.195), (0.2, 0.398, 0.265)]


HIDE = ["chest", "belly", "rump", "neck", "maw", "arm", "thigh", "shin", "tail"]


def add_body(b):
    b.add("chest", ell((0, -0.115, 0.325), (0.165, 0.165, 0.15), deform=boxy(2.4)), NAVY, "body")
    b.add("belly", ell((0, 0.03, 0.31), (0.155, 0.2, 0.135)), NAVY, "body")
    b.add("rump", ell((0, 0.135, 0.325), (0.145, 0.11, 0.12)), NAVY, "body")
    b.add("neck", tube([(0, -0.18, 0.37), (0, -0.27, 0.36), (0, -0.33, 0.35)], [0.1, 0.082, 0.066]), NAVY, "head")
    b.add("maw", ell((0, -0.345, 0.335), (0.074, 0.075, 0.055)), NAVYDK, "head")
    b.add("arm", tube([(0.135, -0.12, 0.38), (0.178, -0.135, 0.29), (0.19, -0.145, 0.19)], [0.082, 0.068, 0.044]), NAVY, "leg{s}", mirror=True)
    b.add("thigh", ell((0.15, 0.135, 0.265), (0.078, 0.108, 0.112), rot=(-12, 0, 0)), NAVY, "hind{s}", mirror=True)
    b.add("shin", tube([(0.172, 0.12, 0.2), (0.18, 0.155, 0.12), (0.182, 0.155, 0.08)], [0.06, 0.042, 0.032]), NAVY, "hind{s}", mirror=True)
    b.add("tail", tube(TAIL, [0.096, 0.076, 0.062, 0.05, 0.034]), NAVY, "body")
    b.paint(lambda P: inside(0.36 - P[:, 2], 0.06) * 0.7, NAVYLT, on=HIDE); b.paint(lambda P: inside(P[:, 2] - 0.21, 0.035) * 0.8, NAVYDK, on=HIDE)


def crack(tree, L, d, w, smooth=4, proud=0.0022):
    """One thin crack cast along d on what stands there: its run through the points L, w half as wide at its widest; with
    smooth at 1 it goes from point to point in straight runs and thins out toward its end."""
    L, d = spline(L, per=4) if smooth > 1 else np.array([np.array(p) + (np.array(q) - p) * t for p, q in zip(L, L[1:]) for t in np.linspace(0, 1, 10)[:-1]] + [L[-1]], float), unit(*d)
    n = len(L); T = np.gradient(L, axis=0); S = np.cross(T, d); S /= np.maximum(np.linalg.norm(S, axis=1, keepdims=True), 1e-9)
    half = w * np.sin(np.pi * np.linspace(0.1, 0.95, n)) ** 0.7 * (1 + 0.25 * np.sin(np.arange(n) * 2.1)) if smooth > 1 else w * np.linspace(1, 0.18, n)
    G = np.zeros((n, 3, 3)); ok = np.ones(n, bool)
    for i in range(n):
        for j, g in enumerate((-1, 0, 1)):
            h = tree.ray_cast(Vector(L[i] + S[i] * half[i] * g - d * 0.25), Vector(d))
            if h[0] is None or np.linalg.norm(np.array(h[0]) - L[i]) > 0.16:
                ok[i] = False
            else:
                G[i, j] = np.array(h[0]) - d * proud
    i = np.nonzero(ok)[0]
    return outward(sheet(lambda u, v: G[i], len(i), 3, 0.0055)) if len(i) > 3 else None


def joined(b, name, L, bone, colour, glow):
    V, F, o = [], [], 0
    for g in L:
        if g is not None:
            V.append(g[0]); F += [[x + o for x in f] for f in g[1]]; o += len(g[0])
    b.add(name, (np.vstack(V), F), colour, bone, fuse=False, glow=glow)


def add_cracks(b, tree):
    """The light in the body: thin forked cracks cast on the hide, all in one piece a bone."""
    sets = {"body": [], "legR": [], "legL": [], "hindR": [], "hindL": []}
    # the breast and belly from below in front: a branching net
    for s in (1, -1):
        f = (0.12 * s, 0.94, 0.42)
        for L in ([(0.02 * s, -0.27, 0.285), (0.05 * s, -0.26, 0.262), (0.085 * s, -0.24, 0.25), (0.12 * s, -0.22, 0.27)], [(0.05 * s, -0.26, 0.262), (0.062 * s, -0.24, 0.235), (0.06 * s, -0.2, 0.205)], [(0.0, -0.2, 0.2), (0.022 * s, -0.24, 0.232), (0.02 * s, -0.27, 0.285)],
                  [(0.075 * s, -0.25, 0.318), (0.1 * s, -0.24, 0.302), (0.132 * s, -0.2, 0.306)]):
            sets["body"].append((L, f, 0.006))
        # the flank between the legs, and the neck's side
        for y, z0, z1, k in ((-0.03, 0.395, 0.245, 1), (0.012, 0.37, 0.215, -1), (0.052, 0.4, 0.25, 1)):
            sets["body"].append(([(0.17 * s, y, z0), (0.17 * s, y - 0.014 * k, z0 * 0.66 + z1 * 0.34), (0.17 * s, y + 0.013 * k, z0 * 0.3 + z1 * 0.7), (0.17 * s, y, z1)], (-s, 0, 0.12), 0.0062))
        sets["body"].append(([(0.17 * s, -0.215, 0.44), (0.17 * s, -0.232, 0.4), (0.17 * s, -0.218, 0.35), (0.17 * s, -0.235, 0.31)], (-s, 0.25, 0), 0.0062))
        q = "R" if s > 0 else "L"
        for z in (0.276, 0.254):
            sets["leg" + q].append(([(0.24 * s, -0.09, z + 0.012), (0.24 * s, -0.125, z), (0.24 * s, -0.16, z + 0.004), (0.24 * s, -0.19, z - 0.012)], (-s, 0.2, 0), 0.0055))
        for y, z in ((0.075, 0.33), (0.2, 0.31), (0.19, 0.2)):
            sets["hind" + q].append(([(0.23 * s, y, z), (0.23 * s, y + 0.016, z - 0.03), (0.23 * s, y + 0.006, z - 0.07)], (-s, 0, 0), 0.006))
    for i, t in enumerate((1.0, 1.5, 2.0, 2.55, 3.1)):                                 # up the tail's under side
        P = spline(TAIL, per=20); j = int(t * 20); c = P[j]; d = unit(*(P[j + 1] - P[j - 1])); e = unit(*np.cross(d, (0, 0, 1.0)))
        for s in (1, -1):
            a, z = c + e * 0.09 * s, np.array([0, 0, 1.0]); sets["body"].append(([a + z * 0.012, a - z * 0.018 + d * 0.01, a - z * 0.045 - d * 0.004], -e * s, 0.0062))
    for bone, L in sets.items():
        joined(b, "cracks" + bone, [crack(tree, *q) for q in L], bone, GLOW, GLOW)


# ==== the mantle and the castle ====================================================================================================
def add_mantle(b):
    top = [(x * s, y, z) for s in (1, -1) for x, y, z in ((0.085, -0.215, 0.5), (0.135, -0.18, 0.52), (0.155, -0.02, 0.525), (0.13, 0.15, 0.5), (0.165, -0.185, 0.455), (0.195, -0.02, 0.445), (0.17, 0.15, 0.42), (0.09, -0.23, 0.46), (0.09, 0.2, 0.42), (0.12, 0.0, 0.4))]
    b.stone("deck", hull(top, merge=3), MANTLE, "body", 1)
    for s in (1, -1):
        # the eaves: slabs of broken ice hanging over the flanks, each lapping the next
        for i, (y, z, w, h, out_) in enumerate(((-0.17, 0.468, 0.055, 0.05, 0.158), (-0.085, 0.462, 0.052, 0.055, 0.186), (-0.01, 0.428, 0.046, 0.066, 0.202), (0.045, 0.425, 0.045, 0.058, 0.204), (0.12, 0.402, 0.047, 0.064, 0.186), (0.19, 0.385, 0.04, 0.056, 0.145))):
            b.stone(f"eave{s}{i}", block((out_ * s, y, z), (0.026, w, h), rot=(0, -34 * s, (4, -6, 5, -4, 6, 14)[i] * s), seed=10 + i + (s < 0) * 9, cham=0.2, jit=0.09, taper=(-0.1, -0.12)), (MANTLE, ICE)[i % 2], "body", 20 + i)
            if i > 1: b.stone(f"tip{s}{i}", spike((out_ * s * 1.09, y + 0.022, z - 0.035), (0.35 * s, 0.1, -1), 0.05, 0.022, 30 + i), ICE, "body", 40 + i)
    for i, (x, y, z, w, h, tx, tz) in enumerate(((-0.06, -0.222, 0.465, 0.055, 0.04, 34, 8), (0.055, -0.226, 0.468, 0.057, 0.042, 36, -10), (0.0, 0.215, 0.415, 0.09, 0.06, -44, 0))):
        b.stone(f"brow{i}", block((x, y, z), (w, 0.026, h), rot=(tx, 0, tz), seed=60 + i, cham=0.2, jit=0.09), MANTLE, "body", 60 + i)
    for i, (x, y, z, L, w) in enumerate(((0.118, -0.222, 0.448, 0.07, 0.0155), (0.09, -0.235, 0.45, 0.045, 0.0125), (-0.112, -0.224, 0.448, 0.066, 0.0155))):
        b.stone(f"icicle{i}", spike((x, y, z), (0, 0, -1), L, w, 70 + i), TOOTH, "body", 70 + i)
    # small crags where the slabs meet the towers, and behind over the rump
    for i, (x, y, z, d, L, w) in enumerate(((0.19, 0.04, 0.45, (0.6, 0.3, 1), 0.075, 0.024), (0.17, 0.16, 0.43, (0.5, 0.8, 0.8), 0.09, 0.026), (-0.17, 0.16, 0.43, (-0.5, 0.8, 0.8), 0.085, 0.026), (0.09, 0.225, 0.41, (0.3, 1, 0.75), 0.08, 0.025), (-0.09, 0.225, 0.42, (-0.3, 1, 0.75), 0.075, 0.024), (-0.18, -0.01, 0.46, (-0.6, 0, 1), 0.065, 0.024), (0.0, 0.2, 0.46, (0, 0.6, 1), 0.075, 0.024))):
        b.stone(f"crag{i}", spike((x, y, z), d, L, w, 80 + i), MANTLE if i % 2 else ICE, "body", 80 + i)


def prism(c, rows, n=8, turn=0.0):
    """A many-sided solid round an upright axis: (radius, height) of each ring."""
    return hull([np.array([c[0] + r * math.cos(a), c[1] + r * math.sin(a), z]) for r, z in rows for a in np.linspace(0, 2 * math.pi, n + 1)[:-1] + turn], merge=2)


TOWERS = [(0.112, -0.165, 0.742, 1.1, 3), (-0.12, -0.15, 0.712, 1.0, 5), (0.122, 0.108, 0.706, 1.0, 7), (-0.112, 0.112, 0.69, 0.96, 9)]


def add_castle(b):
    dark = lambda V: np.tile(srgb(SLIT), (len(V), 1))
    for i, (x, y, top, g, seed) in enumerate(TOWERS):
        c = (x, y); r = 0.041 * g; foot = 0.47; neck = top - 0.077 * g
        # the shaft: a spreading green root that turns pale as it rises
        b.stone(f"root{i}", prism(c, [(r * 1.55, foot), (r * 1.12, foot + 0.06), (r * 0.9, foot + 0.11)], 7, 0.2 * seed), TEAL, "body", seed)
        b.stone(f"shaft{i}", prism(c, [(r * 1.0, foot + 0.07), (r * 0.84, neck)], 8, 0.39), PALE, "body", seed + 1)
        b.stone(f"corbel{i}", prism(c, [(r * 0.86, neck - 0.004), (r * 1.24, neck + 0.022 * g), (r * 1.24, neck + 0.028 * g)], 8, 0.39), ICE, "body", seed + 2)
        b.stone(f"drum{i}", prism(c, [(r * 1.28, neck + 0.026 * g), (r * 1.31, neck + 0.053 * g)], 8, 0.39), PALE, "body", seed + 3)
        V, F = prism(c, [(r * 1.0, neck + 0.05 * g), (r * 1.0, neck + 0.0545 * g)], 8, 0.39); b.add(f"well{i}", (V, F), SLIT, "body", fuse=False)
        for j in range(8):
            a = 0.39 + math.pi / 8 + j * math.pi / 4; d = np.array([math.cos(a), math.sin(a), 0]); e = np.array([-d[1], d[0], 0]); o = np.array([x, y, neck + 0.05 * g])
            P = [o + d * r * u + e * r * v + (0, 0, h) for u in (0.92, 1.24) for v in (-0.3, 0.3) for h in (0, 0.027 * g)]
            b.stone(f"merlon{i}_{j}", hull(P, merge=2), TOOTH, "body", seed + j)
        # narrow windows on the sides the two cameras see, and icicles under the battlements
        for j, a in enumerate((-90 + 31, -90 - 25, 90 - 31 + 180 * 0, 90 + 31)):
            a = math.radians(a + (0 if j < 2 else 0)); d = np.array([math.cos(a), math.sin(a), 0]); e = np.array([-d[1], d[0], 0]); z = neck - 0.036; q = np.array([x, y, 0]) + d * r * 0.84
            O = [(-0.0075, -0.021), (0.0075, -0.021), (0.0075, 0.009), (0, 0.021), (-0.0075, 0.009)]
            b.add(f"window{i}_{j}", hull([q + e * u + (0, 0, z + v) + d * w for u, v in O for w in (-0.012, 0.0042)], merge=2), SLIT, "body", fuse=False)
        for j, a in enumerate((20, 100, 190, 285, 330)):
            a = math.radians(a + 17 * i); b.stone(f"drip{i}_{j}", spike((x + r * 1.16 * math.cos(a), y + r * 1.16 * math.sin(a), neck + 0.024), (0, 0, -1), 0.036 + 0.012 * (j % 2), 0.0095, seed + j, n=4), TOOTH, "body", seed + j)
        for j, a in enumerate((-100, -30, 50, 130, 200)):
            a = math.radians(a + 23 * i); d = np.array([math.cos(a), math.sin(a), 0]); b.stone(f"rubble{i}_{j}", spike((x + d[0] * r * 1.45, y + d[1] * r * 1.45, 0.49), d * 0.32 + (0, 0, 1), 0.05 + 0.02 * (j % 2), 0.021, 3 * seed + j), PALE if j % 2 else TEAL, "body", seed + j)
    # the walls between them, their tops broken, lit from within by one crack each
    rs = np.random.RandomState(4)
    for i, (p, q) in enumerate(((0, 1), (0, 2), (1, 3), (2, 3))):
        A, B = np.array([*TOWERS[p][:2], 0]), np.array([*TOWERS[q][:2], 0]); d = unit(*(B - A)); n = np.array([-d[1], d[0], 0]); L = np.linalg.norm(B - A)
        for j in range(4):
            u0, u1 = L * j / 4 - 0.002, L * (j + 1) / 4 + 0.002; h = [0.62 + rs.uniform(-0.016, 0.02) for _ in range(2)]
            P = [A + d * u + n * w * k + (0, 0, z) for u, hh in ((u0, h[0]), (u1, h[1])) for w in (-1, 1) for k, z in ((0.03, 0.47), (0.02, hh - 0.016), (0.012, hh))]
            b.stone(f"wall{i}_{j}", hull(P, merge=2), (TEAL, ICE)[(i + j) % 2], "body", 30 + 4 * i + j, wild=0.07)
    b.stone("yard", block((0.0, -0.02, 0.52), (0.1, 0.12, 0.05), seed=5), ICE, "body", 5)
    for i, (x, y, L, w) in enumerate(((0.02, -0.03, 0.12, 0.026), (-0.03, 0.045, 0.1, 0.022), (0.05, 0.05, 0.075, 0.02), (0.005, 0.132, 0.1, 0.02), (0.123, -0.03, 0.105, 0.0165), (0.0, -0.165, 0.09, 0.0165))):
        b.stone(f"spire{i}", spike((x, y, 0.58), (0.04, 0.03, 1), L, w, 90 + i), PALE, "body", 90 + i)
    V, F, o = [], [], 0
    for i, (p, q) in enumerate(((0, 1), (0, 2), (1, 3), (2, 3))):
        A, B = np.array([*TOWERS[p][:2], 0]), np.array([*TOWERS[q][:2], 0]); d = unit(*(B - A)); n = np.array([-d[1], d[0], 0]); n = n if n @ (A + B - np.array([0, -0.05, 0]) * 2) > 0 else -n; L = np.linalg.norm(B - A)
        for u, z, k in ((0.36, 0.6, 1), (0.62, 0.585, -1)):
            Q = [A + d * (L * u + dx * k) + n * (0.031 - (zz - 0.47) * 0.06) + (0, 0, zz) for dx, zz in ((0, z), (0.012, z - 0.03), (-0.004, z - 0.055), (0.01, z - 0.085))]
            g = outward(tube(Q, [0.0014, 0.0055, 0.005, 0.0014], seg=6, per=2)); V.append(g[0]); F += [[x + o for x in f] for f in g[1]]; o += len(g[0])
    b.add("wallcracks", (np.vstack(V), F), GLOW, "body", fuse=False, glow=GLOW)


# ==== the head =====================================================================================================================
def add_head(b):
    P = []
    for s in (1, -1):
        P += [(x * s, y, z) for x, y, z in ((0.062, -0.255, 0.505), (0.088, -0.268, 0.43), (0.06, -0.38, 0.527), (0.094, -0.35, 0.48), (0.088, -0.395, 0.466), (0.098, -0.345, 0.418), (0.08, -0.29, 0.392), (0.05, -0.462, 0.45), (0.053, -0.462, 0.405), (0.028, -0.45, 0.482), (0.016, -0.476, 0.44), (0.02, -0.474, 0.402), (0.078, -0.41, 0.412))]
    skull = b.stone("skull", hull(P, merge=9), PALE, "head", 3, wild=0.03)
    for s in (1, -1):
        # the brow: one heavy bar of ice a side, falling to the nose, and a point behind it
        b.stone(f"browbar{s}", hull([(x * s, y, z) for x, y, z in ((0.012, -0.475, 0.462), (0.012, -0.455, 0.49), (0.03, -0.45, 0.503), (0.092, -0.4, 0.512), (0.112, -0.368, 0.502), (0.108, -0.372, 0.482), (0.1, -0.408, 0.484), (0.034, -0.474, 0.462), (0.05, -0.38, 0.532))], merge=6), PALE, "head", 5, wild=0.03)
        b.stone(f"horn{s}", spike((0.092 * s, -0.33, 0.505), (0.7 * s, 0.75, 0.42), 0.055, 0.022, 6), PALE, "head", 6)
        b.stone(f"cheek{s}", hull([(x * s, y, z) for x, y, z in ((0.104, -0.36, 0.44), (0.112, -0.33, 0.42), (0.102, -0.27, 0.432), (0.098, -0.285, 0.385), (0.104, -0.35, 0.396), (0.078, -0.3, 0.42))], merge=5), ICE, "head", 7)
    # the upper teeth, along the lip
    for i, (x, y, L, w) in enumerate(((0.014, -0.468, 0.034, 0.014), (0.044, -0.458, 0.064, 0.018), (0.069, -0.42, 0.04, 0.0155), (0.086, -0.378, 0.052, 0.017), (0.092, -0.336, 0.034, 0.014))):
        for s in ((1, -1) if x else (1,)):
            b.stone(f"tooth{i}{s}", spike((x * s, y, 0.408), (0.05 * s, 0.05, -1), L, w, 20 + i, n=5), TOOTH, "head", 20 + i)
    # the jaw: a wide scoop of blocks, each drawn up into a tooth
    U = [(-128, 0.375, 1.0), (-78, 0.4, 0.95), (-28, 0.41, 1.1), (28, 0.41, 1.1), (78, 0.4, 0.95), (128, 0.375, 1.0)]
    def q(a, r, z, y0=-0.352):
        A = math.radians(a); c, s = math.cos(A), math.sin(A); f = (abs(c) ** 3 + abs(s) ** 3) ** (-1 / 3)
        p = np.array([0.114 * r * s * f, y0 - 0.112 * r * c * f * (1 if c > 0 else 0.8), z]); w = math.radians(GAPE); h = p - HINGE
        return HINGE + np.array([h[0], h[1] * math.cos(w) - h[2] * math.sin(w), h[1] * math.sin(w) + h[2] * math.cos(w)])
    for i, (a, z, g) in enumerate(U):
        w = 26; P = [q(a - w, 0.8, 0.245), q(a + w, 0.8, 0.245), q(a - w, 1.0, 0.292), q(a + w, 1.0, 0.292), q(a - w * 0.92, 1.05, 0.328), q(a + w * 0.92, 1.05, 0.328), q(a - w * 0.8, 0.82, 0.332), q(a + w * 0.8, 0.82, 0.332), q(a, 0.62, 0.262), q(a, 0.98, z), q(a, 0.94, 0.27)]
        b.stone(f"jaw{i}", hull(P, merge=5), (PALE, ICE)[i % 2], "head", 40 + i, wild=0.04)
    for i, a in enumerate((-53, 0, 53, 103, -103)):
        b.stone(f"fang{i}", spike(q(a, 0.99, 0.325), (0.12 * math.sin(math.radians(a)), -0.12, 1), 0.044, 0.0135, 50 + i), TOOTH, "head", 50 + i)
    b.stone("chin", hull([q(a, r, z) for a in range(-165, 180, 30) for r, z in ((0.82, 0.25), (0.6, 0.238), (0.78, 0.28))], merge=5), ICE, "head", 8)
    # the light in its throat
    c, r = (0, -0.368, 0.348), (0.078, 0.064, 0.052); V, F = ell(c, r, sub=3); n = (V - c) / r
    b.add("throat", outward((V, F)), None, "head", tint=ramp(np.hypot(n[:, 0], n[:, 2] + 0.15) + (n[:, 1] > 0), [(0, "#A8F6FF"), (0.35, "#5FE6FB"), (0.75, GLOW), (1.05, "#1489C4")]), fuse=False, glow=GLOW)
    return skull





EYE = {s: (np.array([0.062 * s, -0.44, 0.452]), unit(0.62 * s, -0.78, 0.08)) for s in (1, -1)}


def add_sockets(b, tree):
    for s in (1, -1):
        p, n = EYE[s]; at = cast_on(tree, n, o=p); O = [(-0.036, -0.004), (-0.026, -0.018), (0.0, -0.024), (0.026, -0.016), (0.034, 0.004), (0.03, 0.03), (-0.03, 0.03)]
        b.add(f"socket{s}", cutout(at, [(u * s, v) for u, v in O], 0.0025, 0.008, 0.012), "#152641", "head", fuse=False)
        b.add(f"nostril{s}", cutout(cast_on(tree, unit(0.3 * s, -0.95, 0.1), o=(0.022 * s, -0.47, 0.452)), [(-0.006, -0.004), (0.006, -0.002), (0.005, 0.005), (-0.004, 0.004)], 0.0022, 0.006, 0.01), "#2B527C", "head", fuse=False)


def lay(b, tree, state):
    for s in (1, -1):
        p, n = EYE[s]; at = cast_on(tree, n, o=p); put = lambda name, O, c, lift, g=None: b.add(f"{name}{s}", cutout(at, [(u * s, v) for u, v in O], lift, 0.004, 0.006), c, "head", fuse=False, glow=g)
        if state in ("Open", "Fierce"):
            top = (lambda u: 0.011 + 0.34 * u) if state == "Open" else (lambda u: 0.002 + 0.5 * u)
            ring = [(0.024 * math.cos(a), -0.002 + 0.0165 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 22, endpoint=False)]
            put("eye", [(u, min(v, top(u))) for u, v in ring], GLOW, 0.0055, GLOW)
            put("spark", [(0.011 * math.cos(a) - 0.002, min(-0.003 + 0.0105 * math.sin(a), top(0.011 * math.cos(a)) - 0.001)) for a in np.linspace(0, 2 * math.pi, 16, endpoint=False)], "#E4FCFF", 0.0075, "#E4FCFF")
        else:
            L = {"Shut": [[(-0.025, 0.0), (0.0, -0.011), (0.025, 0.002)]], "Smile": [[(-0.025, -0.009), (0.0, 0.007), (0.025, -0.006)]], "Squeeze": [[(0.024, 0.01), (0.002, 0.0), (-0.022, -0.003)], [(0.024, -0.015), (0.002, -0.008), (-0.022, -0.005)]]}[state]
            for j, q in enumerate(L):
                P = spline([(*c, 0.0) for c in q], n=11)[:, :2]; T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); N = np.stack([-T[:, 1], T[:, 0]], 1); w = 0.0042 * np.sin(np.linspace(0.3, math.pi - 0.3, 11))[:, None] ** 0.6
                put(f"line{j}", np.vstack([P + N * w, (P - N * w)[::-1]]), GLOW, 0.0055, GLOW)


# ==== the legs and the tail ========================================================================================================
def column(rings, rim, angles, zig, tones, foot, shade, seed):
    """
    A leg of cracked ice, closed, every face flat with points of its own: tall crystals side by side round an upright axis,
    each with its own tone and ending above in a point, over a foot of pale planes that spread to the ground.
    rings: (middle, half width, half depth) of the crystals' mouth, their waist, the foot's shoulder and the ground;
    rim: how far each crystal's point stands over the mouth; angles: where the crystals meet, degrees round the axis;
    zig: how far up or down each meeting point of the waist is moved; shade: the angles where the foot is dark, between toes.
    """
    n = len(angles); A = np.radians(angles); rs = np.random.RandomState(seed); V, F, C = [], [], []
    def ring(k, lift=None, square=0.0):
        c, rx, ry = rings[k]; co, si = np.cos(A), np.sin(A); f = 1 if not square else (np.abs(co) ** square + np.abs(si) ** square) ** (-1 / square)
        P = np.stack([c[0] + rx * co * f, c[1] + ry * si * f, np.full(n, float(c[2]))], 1); P[:, 2] += 0 if lift is None else lift; return P
    mouth, waist, shoulder, ground = ring(0, rs.uniform(-0.008, 0.008, n)), ring(1, np.array(zig)), ring(2, rs.uniform(-0.005, 0.005, n), 2.4), ring(3, None, 2.4)
    axis = np.array(rings[0][0], float); inner = axis + (mouth - axis) * 0.55 - (0, 0, 0.045)
    def face(P, tone_, wild=0.04):
        P = np.array(P); q = np.cross(P[1] - P[0], P[2] - P[0]); l = unit(*q) @ m.LIGHT; o = len(V); V.extend(P); F.append(list(range(o, o + len(P))))
        C.extend([srgb(tone_[0] if l > 0.45 else tone_[1] if l > -0.3 else tone_[2]) * (1 + wild * rs.randn())] * len(P))
    for i in range(n):
        k = (i + 1) % n; q = 0.5 + rs.uniform(-0.14, 0.14); mid = mouth[i] * q + mouth[k] * (1 - q); d = unit(*((mid - axis) * (1, 1, 0)))
        top = mid + (0, 0, rim[i]); w = np.cross(waist[k] - waist[i], (mouth[k] if i % 2 else mouth[i]) - waist[i]); top = top + d * ((waist[i] - top) @ w / (d @ w))      # in the plane of the facet it ends: flat, so what is cast on it lies on it
        T, U = tones[i]; f0, f1, f2 = (foot if rs.uniform() < 0.62 else ICE for _ in range(3))
        if i % 2:                                                          # a crease from the crystal's point to one foot of it or the other
            face([waist[i], waist[k], mouth[k], top], T); face([waist[i], top, mouth[i]], U)
        else:
            face([waist[i], waist[k], top, mouth[i]], T); face([waist[k], mouth[k], top], U)
        face([inner[k], inner[i], mouth[i], top], (TEAL[2],) * 3); face([inner[k], top, mouth[k]], (TEAL[2],) * 3)
        if i % 2:
            face([shoulder[i], shoulder[k], waist[k]], f0); face([shoulder[i], waist[k], waist[i]], f1)
        else:
            face([shoulder[i], shoulder[k], waist[i]], f0); face([shoulder[k], waist[k], waist[i]], f1)
        x, y, _ = shoulder[i] + shoulder[k] - 2 * np.array(rings[2][0]); a = math.degrees(math.atan2(y, x)); dark = any(lo < a < hi for lo, hi in shade)
        face([ground[i], ground[k], shoulder[k], shoulder[i]], (GAP,) * 3 if dark else f2)
    face(inner, (TEAL[2],) * 3); face(ground[::-1], (SNOWDK,) * 3)
    return (np.array(V), F), np.clip(np.array(C), 0, 1)


def add_paws(b):
    """Its four paws: a leg of cracked ice, teal crystals among pale ones, on a broad foot of pale planes with a thick
    faceted knuckle and a claw of its own to each toe, dark between them, and a few thin cracks down the shank."""
    def paw(tag, bone, s, rings, rim, angles, zig, green, toes, k, claw, cracks, seed):
        rings = [((x * s, y, z), rx, ry) for (x, y, z), rx, ry in rings]
        if s < 0:                                                          # the other side's is its mirror, with a chance of its own
            n = len(angles); angles = [180 - a for a in angles[::-1]]; zig = zig[::-1]; rim = [rim[(n - 2 - i) % n] for i in range(n)]; green = [(n - 2 - g) % n for g in green]
        n = len(angles); T = [((TEAL, TEALLT) if i in green else (PAW, ICE)) for i in range(n)]
        (V, F), C = column(rings, rim, angles, zig, T, PAW, [(-90 - 68, -90 + 68)] + ([] if tag == "fore" else [(8, 84) if s > 0 else (96, 172)]), seed + (s < 0) * 50)
        b.add(f"{tag}leg{s}", (V, F), None, bone, tint=C, fuse=False); tree = BVHTree.FromPolygons(V.tolist(), F)
        (cx, cy, _), rx, ry = rings[3]
        for i, (a, g) in enumerate(toes):                                  # a knuckle, and a stout claw that bends to the ground
            A = math.radians(a * s); d = np.array([math.sin(A), -math.cos(A), 0]); e = np.array([math.cos(A), math.sin(A), 0]); z = np.array([0, 0, 1.0]); rs = np.random.RandomState(seed + 7 * i + (s < 0) * 50); h = k * g
            c = np.array([cx, cy, h]) + d * np.array([rx, ry, 0]) * 0.8; put = lambda P: hull([c + (d * u + e * v + z * w) * h * rs.uniform(0.97, 1.03) for u, v, w in P], merge=8)
            both = lambda P: [(u, v * t, w) for u, v, w in P for t in (1, -1)]
            b.stone(f"{tag}toe{s}{i}", put(both([(-1.3, 0.55, 0.85), (-0.1, 0.4, 1.14), (0.78, 0.36, 0.72), (1.0, 0.42, -0.1), (0.05, 0.76, 0.3), (0.0, 0.72, -0.93), (0.85, 0.45, -0.9), (-1.3, 0.55, -0.9)])), PAW, bone, seed + i, wild=0.02)
            if claw:
                l = claw / k; b.stone(f"{tag}claw{s}{i}", put(both([(0.6, 0.28, 0.6), (0.6, 0.56, 0.05), (0.6, 0.4, -0.66), (0.98 + l * 0.45, 0.2, 0.32), (0.98 + l * 0.45, 0.42, -0.18), (0.98 + l * 0.45, 0.28, -0.74)]) + [(0.98 + l, 0, -0.8)]), CLAW, bone, seed + i, wild=0.02)
        L = []
        for a, z0, z1, w in cracks:                                        # seen by the one camera or the other, so by the world's angles and not the mirror's
            A = math.radians(a); d = np.array([math.cos(A), math.sin(A), 0]); e = np.array([-d[1], d[0], 0]); o = np.array(rings[1][0]) * (1, 1, 0); r0 = max(rings[1][1], rings[1][2])
            for run, g in ((((0, 0.0), (0.3, 0.9), (0.42, -0.1), (0.75, 0.5), (1, -0.5)), 1.0), (((0.42, -0.1), (0.58, -1.3), (0.8, -1.5)), 0.7)):
                L.append(crack(tree, [o + d * r0 + e * x * 0.011 + (0, 0, z0 + (z1 - z0) * t) for t, x in run], -d, w * g, smooth=1, proud=-0.0008))
        joined(b, f"{tag}cracks{s}", L, bone, CRACK, None)
    for s, q in ((1, "R"), (-1, "L")):
        paw("fore", "leg" + q, s, [((0.194, -0.15, 0.222), 0.077, 0.077), ((0.201, -0.162, 0.118), 0.082, 0.084), ((0.208, -0.176, 0.056), 0.1, 0.104), ((0.21, -0.18, 0.0), 0.108, 0.112)], (0.05, 0.034, 0.062, 0.038, 0.066, 0.03, 0.06, 0.038, 0.058),
            (-172, -128, -92, -47, -8, 28, 72, 108, 150), (0.012, -0.018, 0.014, -0.014, 0.016, -0.01, 0.012, -0.016, 0.01), (0, 2, 3, 5, 7), ((-56, 1), (-19, 1.04), (19, 1.04), (56, 1)), 0.045, 0.06, ((-70, 0.2, 0.09, 0.0042), (-24, 0.21, 0.11, 0.0038), (130, 0.21, 0.09, 0.0042)), 11)
        paw("back", "hind" + q, s, [((0.18, 0.152, 0.152), 0.066, 0.068), ((0.183, 0.148, 0.09), 0.07, 0.073), ((0.186, 0.14, 0.046), 0.085, 0.092), ((0.187, 0.136, 0.0), 0.092, 0.099)], (0.044, 0.03, 0.046, 0.03, 0.054, 0.036, 0.058, 0.034),
            (-170, -122, -75, -33, 12, 58, 100, 145), (0.01, -0.012, 0.01, -0.01, 0.012, -0.012, 0.012, -0.01), (1, 2, 4, 6), ((-62, 1), (-21, 1.04), (21, 1.04), (62, 1), (110, 0.95), (156, 1)), 0.038, 0.052, ((-60, 0.142, 0.065, 0.0038), (118, 0.142, 0.055, 0.0042)), 31)


def add_legs(b):
    # the shoulder: three plain plates lapping one another over a round joint, the topmost the largest
    c, R = np.array([0.152, -0.13, 0.328]), np.array([0.096, 0.11, 0.106])
    for i, (e0, e1, l0, l1, t) in enumerate(((8, -17, -0.004, 0.006, PALE), (38, 4, 0.002, 0.014, PALE), (88, 31, 0.012, 0.023, PALE))):
        def at(u, v, l, l0=l0, l1=l1, e0=e0, e1=e1):
            u, v, l = (np.ravel(np.asarray(q, float)) for q in np.broadcast_arrays(u, v, l)); az, q = np.radians(u), np.radians(e0 + (e1 - e0) * v); d = np.stack([np.cos(q) * np.cos(az), np.cos(q) * np.sin(az), np.sin(q)], 1)
            return c + d * R + d * (l0 + (l1 - l0) * v + l)[:, None]
        V, F = panel(at, -112, 112, lambda u: np.zeros_like(u), lambda u: 1 - 0.16 * (np.abs(u) / 112) ** 2, 0.0, 0.018, 19, 7); b.add(f"shoulder{i}", (V, F), None, "leg{s}", tint=tone(V, F, (t[1], t[0], t[2])), fuse=False, mirror=True, surface="skin")
    for s, q in ((1, "R"), (-1, "L")):
        S = lambda P: [(x * s, y, z) for x, y, z in P]
        # the hind leg: chevrons of plate down the thigh, a stone on the knee
        for i, (yy, z, h) in enumerate(((0.12, 0.325, 0.034), (0.118, 0.28, 0.03), (0.112, 0.24, 0.026))):
            x1 = (0.222, 0.231, 0.232)[i]; w = (0.062, 0.058, 0.05)[i]
            b.stone(f"chevron{q}{i}", hull(S([(x1 - 0.028, yy - w, z + h * 0.1), (x1 - 0.022, yy - w * 0.95, z - h * 0.9), (x1 + 0.004, yy, z + h * 1.15), (x1 + 0.016, yy, z - h * 0.3), (x1 - 0.028, yy + w, z + h * 0.1), (x1 - 0.022, yy + w * 0.95, z - h * 0.9), (x1 - 0.05, yy, z)]), merge=3), (PALE, ICE, PALE)[i], f"hind{q}", 30 + i)
        b.stone(f"knee{q}", boulder((0.218 * s, 0.085, 0.19), (0.03, 0.036, 0.036), seed=33, jit=0.06), PALE, f"hind{q}", 33)


def add_tail(b):
    P = spline(TAIL, per=20); n = len(P)
    for i, (t, r, h) in enumerate(((0.16, 0.088, 0.052), (0.33, 0.076, 0.048), (0.49, 0.064, 0.044), (0.64, 0.055, 0.04), (0.78, 0.047, 0.036))):
        j = int(t * (n - 1)); d = unit(*(P[min(j + 1, n - 1)] - P[j - 1])); e = unit(*np.cross(d, (0, 0, 1.0))); u = np.cross(e, d); c = P[j]; Q = []
        for a, g in ((-78, 0.98), (-40, 1.1), (0, 1.16), (40, 1.1), (78, 0.98)):
            A = math.radians(a); o = u * math.cos(A) + e * math.sin(A); R = (0.093, 0.079, 0.066, 0.057, 0.048)[i]
            Q += [c - d * h * 0.55 + o * R * g * 0.95, c + d * h * 0.5 + o * R * g * 1.08, c + o * R * 0.7]
        b.stone(f"tailplate{i}", hull(Q, merge=5), (PALE, ICE)[i % 2], "body", 60 + i)
    e = P[-1]
    for i, (d, L, w, o) in enumerate((((0.12, 0.1, 1), 0.125, 0.034, (0, 0, -0.012)), ((0.5, 0.5, 0.95), 0.09, 0.027, (0.012, 0.01, -0.02)), ((-0.35, -0.25, 1), 0.085, 0.026, (-0.014, -0.012, -0.02)), ((0.55, -0.35, 0.8), 0.075, 0.024, (0.012, -0.012, -0.03)))):
        b.stone(f"tailspike{i}", spike(e + o, d, L, w, 70 + i), PALE if i % 2 == 0 else TEAL, "body", 70 + i)


def steady_head(ob, share=0.75):
    """The head's joint lies low behind the jaw, and its full nod drew the skull off the neck: it goes three parts with its bone."""
    body, head = ob.vertex_groups["body"], ob.vertex_groups["head"]
    for v in ob.data.vertices:
        w = next((q.weight for q in v.groups if q.group == head.index), 0.0)
        if w > 0:
            head.add([v.index], w * share, "REPLACE"); body.add([v.index], w * (1 - share), "ADD")


def glacitadel(src, out):
    k = Kit(src, coat="shell"); b = m.Golem(k); big, nape = 1.1, np.array([0, -0.25, 0.37]); face = m.Golem(k, big, nape * (1 - big))      # the head is made a tenth larger about its nape
    add_body(b); tree = b.skin(VOXEL, 4); add_paws(b)
    add_cracks(b, tree); add_mantle(b); add_castle(b); skull = add_head(face); add_sockets(face, skull); add_legs(b); add_tail(b)
    b.build(voxel=VOXEL, smooth=4, band=0.006, wband=0.05)
    states(face, lambda s: lay(face, skull, s))
    import bpy
    for o in bpy.data.objects:
        if o.type == "MESH":
            steady_head(o)
    k.export(out)


if __name__ == "__main__":
    glacitadel(*args())
