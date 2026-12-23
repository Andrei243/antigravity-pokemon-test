# Crustadel (No. 2558 of our own, grown from Crustle) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/crustadel.py -- <the export's Crustadel.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/unova/2558-Crustadel.jpg): an orange crab the size of a cart under a rock
# that has grown into a citadel: a brim of rough stone over its face, dark boulders behind, two tiers of bedded cliff
# each with towers at the corners, a walled keep on top, slit windows and moss. Beneath, Crustle's face grown heavy: two
# black eyes on bumps under the brim, a puffed mouth, pale plates on its breast, four feelers; two great pitted claws
# whose nippers are bare grey stone, and three stout plated legs a side, redder to their points.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, hull, slab, srgb, inside, smoothstep, unit, spline, facets, outward, sibling, args

gl = sibling("glacirune")
ramp = gl.ramp
rg = sibling("regimonolith")
Golem, block = rg.Golem, rg.block
moss = sibling("crinolith").moss
steady, lay_eyes = sibling("tripluma").steady, sibling("pincerex").lay_eyes
ease = sibling("aurelias").ease

ORANGE, LIT, DEEP, RED, PLATE = "#C2602D", "#D47A3E", "#964522", "#AE3E1B", "#DC8C48"
STONE = ("#9E8B6D", "#827159", "#5A4E3E")                                   # lit, plain, in shade
BED = ("#86785F", "#6C604F", "#4A4236")                                     # a darker bed of the cliff
ROCK = ("#847464", "#65584A", "#463C34")                                    # the raw boulders and the brim
BRIM = ("#8B7D64", "#706452", "#4A4237")
NIP = ("#7C6D5E", "#5C5048", "#3B332E")
SLIT, MOSS, MOSS2, INK, WHITE = "#1E1A18", "#6B7434", "#565E2A", "#16120F", "#FFFFFF"

MID = np.array([0.0, 0.055])                                                 # the citadel's middle


# ==== the citadel ============================================================================================================
def bed(b, name, z0, z1, hx, hy, seed, tones, jag=0.017, cut=0.055):
    """One bed of the cliff: a squared slab of stone with broken edges."""
    rs = np.random.RandomState(seed); P = []
    O = [(-hx, -hy + cut), (-hx + cut, -hy), (-hx * 0.25, -hy), (hx * 0.35, -hy), (hx - cut, -hy), (hx, -hy + cut), (hx, -hy * 0.2), (hx, hy * 0.4), (hx, hy - cut), (hx - cut, hy), (hx * 0.2, hy), (-hx * 0.4, hy), (-hx + cut, hy), (-hx, hy - cut), (-hx, hy * 0.3), (-hx, -hy * 0.3)]
    for x, y in O:
        g = 1 + rs.uniform(-1, 1) * jag / hx; e = rs.uniform(0.0, 0.3) * (z1 - z0)
        P += [(MID[0] + x * g * 0.97, MID[1] + y * g * 0.97, z0), (MID[0] + x * g, MID[1] + y * g, z0 + (z1 - z0) * 0.3), (MID[0] + x * g, MID[1] + y * g, z1 - e * 0.6 - 0.006), (MID[0] + x * g * 0.95, MID[1] + y * g * 0.95, z1)]
    b.stone(name, hull(np.array(P), merge=9), tones, "body", seed=seed)


def slit(b, name, p, n, w, h):
    """An arched window, dark, standing a hair proud of its wall."""
    n = unit(*n); s = unit(*np.cross((0, 0, 1.0), n)); O = [(-w, 0), (w, 0), (w, h * 0.68), (w * 0.62, h * 0.92), (0, h), (-w * 0.62, h * 0.92), (-w, h * 0.68)]
    b.add(name, slab(O, np.array(p, float), s, (0, 0, 1.0), 0.02), SLIT, "body", fuse=False)


def tower(b, name, x, y, z0, z1, r, seed, slits):
    """A round tower: a tapering shaft, a corbelled crown of merlons with a dark well, and its windows."""
    c = np.array([MID[0] + x, MID[1] + y, 0]); m = 12; a = np.linspace(0, 2 * math.pi, m, endpoint=False) + 0.13; rs = np.random.RandomState(seed)
    ring = lambda q, z: [c + (math.cos(t) * q, math.sin(t) * q, z) for t in a]
    top = z1 - 0.072
    b.stone(name + "shaft", hull(np.array(ring(r * 1.16, z0) + ring(r * 0.94, z0 + (top - z0) * 0.6) + ring(r * 0.9, top)), merge=2), STONE, "body", seed=seed, wild=0.035)
    b.stone(name + "crown", hull(np.array(ring(r * 0.9, top - 0.016) + ring(r * 1.18, top + 0.008) + ring(r * 1.18, top + 0.04)), merge=2), STONE, "body", seed=seed + 1, wild=0.03)
    b.add(name + "well", hull(np.array(ring(r * 0.86, top + 0.03) + ring(r * 0.86, top + 0.043))), SLIT, "body", fuse=False)
    for i in range(7):
        t = 2 * math.pi * i / 7 + 0.2; o = np.array([math.cos(t), math.sin(t), 0]); s = np.array([-o[1], o[0], 0]); w = r * 0.31; h = 0.034 * rs.uniform(0.85, 1.1)
        P = [c + o * q + s * u * w * q / r + (0, 0, z) for q in (r * 0.84, r * 1.19) for u in (-1, 1) for z in (top + 0.03, top + 0.04 + h)]
        b.stone(f"{name}m{i}", hull(np.array(P), merge=2), STONE, "body", seed=seed + 3 + i, wild=0.03)
    for i, (t, z, k) in enumerate(slits):
        t = math.radians(t); o = np.array([math.sin(t), -math.cos(t), 0]); slit(b, f"{name}s{i}", c + o * (r * 0.93) + (0, 0, z), o, 0.0125 * k, 0.05 * k)


def add_citadel(b):
    # the lower tier and the second, bed on bed
    for i, (z0, z1, hx, hy, t) in enumerate(((0.42, 0.52, 0.222, 0.232, BED), (0.505, 0.57, 0.214, 0.224, STONE), (0.562, 0.602, 0.206, 0.216, BED), (0.594, 0.69, 0.202, 0.212, STONE),
                                             (0.675, 0.742, 0.168, 0.176, BED), (0.734, 0.79, 0.163, 0.171, STONE), (0.782, 0.862, 0.158, 0.166, STONE))):
        bed(b, f"bed{i}", z0, z1, hx, hy, 11 + 3 * i, t)
    # broken blocks standing out of the beds, so that no ledge runs whole round the cliff
    rs = np.random.RandomState(21)
    for i, (f, u, z, w, h) in enumerate((("f", -0.06, 0.535, 0.066, 0.04), ("f", 0.075, 0.625, 0.055, 0.046), ("f", -0.03, 0.655, 0.05, 0.03), ("f", 0.06, 0.735, 0.056, 0.036), ("f", -0.09, 0.8, 0.048, 0.034), ("r", -0.09, 0.565, 0.05, 0.05), ("r", 0.04, 0.55, 0.07, 0.036), ("r", 0.1, 0.65, 0.06, 0.034), ("r", -0.04, 0.655, 0.045, 0.028), ("r", 0.06, 0.745, 0.055, 0.04), ("r", -0.08, 0.8, 0.05, 0.036),
                                        ("b", 0.08, 0.545, 0.06, 0.05), ("b", -0.07, 0.62, 0.065, 0.04), ("b", 0.05, 0.735, 0.055, 0.036), ("b", -0.07, 0.79, 0.05, 0.034), ("l", 0.05, 0.56, 0.06, 0.045), ("l", -0.06, 0.65, 0.06, 0.036), ("l", 0.06, 0.75, 0.055, 0.04))):
        o = (0.2 if z < 0.69 else 0.158) - 0.004; c = {"f": (u, -o - 0.01, z), "b": (u, o + 0.01, z), "r": (o, u, z), "l": (-o, u, z)}[f]; half = (w, 0.022, h) if f in "fb" else (0.022, w, h)
        b.stone(f"crag{i}", block((MID[0] + c[0], MID[1] + c[1], c[2]), half, rot=tuple(rs.uniform(-7, 7, 3)), seed=300 + i, cham=0.34, jit=0.07, merge=9), (STONE, BED)[i % 3 == 1], "body", seed=300 + i)
    # the keep: four walls round a dark court, merlons along them
    hx, hy, z0, z1, w = 0.128, 0.136, 0.845, 0.955, 0.022
    for i, (x, y, a, q) in enumerate(((0, -hy, hx, w), (0, hy, hx, w), (-hx, 0, w, hy), (hx, 0, w, hy))):
        b.stone(f"wall{i}", block((MID[0] + x, MID[1] + y, (z0 + z1) / 2), (a, q, (z1 - z0) / 2), seed=30 + i, cham=0.1, jit=0.015, merge=4), STONE, "body", seed=30 + i, wild=0.03)
        L = max(a, q); n = 5
        for j in range(n):
            u = L * (2 * (j + 0.5) / n - 1); c = (MID[0] + x + (u if a > q else 0), MID[1] + y + (0 if a > q else u), z1 + 0.008)
            b.stone(f"tooth{i}{j}", block(c, (L / n * 0.56 if a > q else w * 0.95, w * 0.95 if a > q else L / n * 0.56, 0.021 + 0.003 * (j % 2)), seed=50 + 7 * i + j, cham=0.1, jit=0.02, merge=4), STONE, "body", seed=50 + 7 * i + j, wild=0.03)
    b.add("court", hull([(MID[0] + x, MID[1] + y, z) for x in (-hx, hx) for y in (-hy, hy) for z in (0.86, 0.915)]), SLIT, "body", fuse=False)
    # towers: four on the keep, four at the lower tier's corners, the nearest to the camera the tallest
    for i, (x, y, z, r, s) in enumerate(((0.138, -0.146, 1.085, 0.038, ((20, 0.985, 0.85), (75, 0.985, 0.85))), (-0.138, -0.146, 1.055, 0.034, ((-10, 0.955, 0.8),)), (0.138, 0.146, 1.05, 0.034, ((90, 0.95, 0.8), (170, 0.95, 0.8))), (-0.138, 0.146, 1.045, 0.034, ((-90, 0.94, 0.8), (180, 0.94, 0.8))))):
        tower(b, f"high{i}", x, y, 0.845, z, r, 100 + 20 * i, s)
    for i, (x, y, z, r, s) in enumerate(((0.198, -0.208, 0.8, 0.045, ((15, 0.65, 1.1), (72, 0.65, 1.1))), (-0.204, -0.206, 0.775, 0.04, ((-15, 0.64, 1.0),)), (0.2, 0.208, 0.75, 0.04, ((95, 0.62, 1.0), (165, 0.62, 1.0))), (-0.2, 0.208, 0.76, 0.04, ((-95, 0.63, 1.0), (195, 0.63, 1.0))))):
        tower(b, f"low{i}", x, y, 0.47, z, r, 200 + 20 * i, s)
    for i, (p, n, w, h) in enumerate((((-0.035, -hy - w + 0.0, 0.875), (0, -1, 0), 0.017, 0.05), ((0.045, -hy - w, 0.905), (0, -1, 0), 0.01, 0.034), ((-0.075, -hy - w, 0.91), (0, -1, 0), 0.01, 0.034), ((hx + w, -0.03, 0.9), (1, 0, 0), 0.011, 0.04), ((hx + w, 0.05, 0.885), (1, 0, 0), 0.011, 0.04),
                                      ((0.03, -0.166, 0.795), (0, -1, 0), 0.013, 0.046), ((0.05, hy + w, 0.895), (0, 1, 0), 0.011, 0.04), ((-0.045, hy + w, 0.89), (0, 1, 0), 0.011, 0.04), ((0.01, 0.171, 0.79), (0, 1, 0), 0.013, 0.046), ((-hx - w, 0.02, 0.9), (-1, 0, 0), 0.011, 0.04), ((-0.05, 0.215, 0.62), (0, 1, 0), 0.014, 0.05), ((0.205, 0.03, 0.615), (1, 0, 0), 0.014, 0.05))):
        slit(b, f"slit{i}", np.array(p) + (MID[0], MID[1], 0), n, w, h)


def drip(b, name, p, n, w, h, seed):
    """Moss hanging over a ledge: a ragged sheet of tongues on a wall."""
    rs = np.random.RandomState(seed); n = unit(*n); s = unit(*np.cross((0, 0, 1.0), n)); m = 4; O = [(-w, 0.012), (0, 0.02), (w, 0.012)]
    for i in range(m):
        u = w - 2 * w * (i + 0.5) / m; q = h * rs.uniform(0.45, 1.0) * (1 - 0.35 * abs(2 * (i + 0.5) / m - 1)); O += [(u + w * 0.17, -q * 0.75), (u, -q), (u - w * 0.17, -q * 0.75)] + ([(u - w / m, -h * 0.22)] if i < m - 1 else [])
    b.add(name, slab(O, np.array(p, float) + (MID[0], MID[1], 0), s, (0, 0, 1.0), 0.026), (MOSS, MOSS2)[seed % 2], "body", fuse=False, surface="leaf")


def add_moss(b):
    for i, (p, n, w, h) in enumerate((((0.06, -0.17, 0.862), (0, -1, 0), 0.05, 0.05), ((-0.11, -0.17, 0.862), (0, -1, 0), 0.036, 0.036), ((0.166, 0.03, 0.862), (1, 0, 0), 0.05, 0.05), ((0.166, 0.12, 0.85), (1, 0, 0), 0.036, 0.06),
                                      ((-0.1, -0.215, 0.69), (0, -1, 0), 0.05, 0.05), ((0.1, -0.215, 0.69), (0, -1, 0), 0.036, 0.075), ((0.207, -0.07, 0.69), (1, 0, 0), 0.05, 0.075), ((0.207, 0.11, 0.69), (1, 0, 0), 0.034, 0.045),
                                      ((-0.02, 0.172, 0.862), (0, 1, 0), 0.055, 0.05), ((0.1, 0.217, 0.69), (0, 1, 0), 0.05, 0.07), ((-0.08, 0.217, 0.69), (0, 1, 0), 0.036, 0.045), ((-0.166, 0.03, 0.862), (-1, 0, 0), 0.05, 0.05), ((-0.207, 0.05, 0.69), (-1, 0, 0), 0.05, 0.07))):
        drip(b, f"drip{i}", p, n, w, h, 3 + i)
    # cushions at the towers' feet
    for i, (x, y, z, r) in enumerate(((0.155, -0.2, 0.862, 0.04), (0.2, -0.13, 0.862, 0.034), (-0.12, -0.2, 0.862, 0.032), (0.19, 0.14, 0.862, 0.034), (0.262, -0.17, 0.515, 0.05), (0.15, -0.262, 0.51, 0.048), (0.265, 0.16, 0.51, 0.046), (-0.16, -0.262, 0.51, 0.044),
                                      (0.2, 0.262, 0.52, 0.05), (-0.2, 0.262, 0.52, 0.05), (0.14, 0.2, 0.862, 0.036), (-0.15, 0.2, 0.862, 0.036), (-0.262, 0.17, 0.51, 0.046))):
        b.add(f"moss{i}", moss((MID[0] + x, MID[1] + y, z), (x * 0.6, y * 0.6, 0.35), r * 0.86, 5 + i, flat=0.42), (MOSS, MOSS2)[i % 2], "body", fuse=False, surface="leaf")


def add_rocks(b):
    """The brim over the face, the boulders round the back, the orange plates of the shell between."""
    rs = np.random.RandomState(8)
    for i, a in enumerate(np.linspace(-78, 78, 9)):
        t = math.radians(a); x, z = 0.232 * math.sin(t), 0.352 + 0.168 * math.cos(t); y = -0.232 + 0.05 * abs(math.sin(t))
        s = 0.052 + 0.01 * rs.rand(); big = 1.25 if abs(a) > 60 else 1.0
        b.stone(f"brim{i}", block((x, y, z), (s * big, 0.062, 0.04 * big), rot=(rs.uniform(-8, 8), a, rs.uniform(-10, 10)), seed=60 + i, cham=0.42, jit=0.07, merge=10), BRIM, "body", seed=60 + i)
    for i, a in enumerate(np.linspace(-62, 62, 7)):
        t = math.radians(a); b.stone(f"brimback{i}", block((0.21 * math.sin(t), -0.165, 0.4 + 0.14 * math.cos(t)), (0.056, 0.06, 0.044), rot=(rs.uniform(-10, 10), a, 0), seed=80 + i, cham=0.42, jit=0.08, merge=10), ROCK, "body", seed=80 + i)
    n = 0
    for z, r, m, s in ((0.345, 0.85, 9, 0.066), (0.41, 0.98, 11, 0.066), (0.468, 0.99, 11, 0.058)):
        for j in range(m):
            a = math.radians(-18 + 216 * (j + 0.5 * (n % 2)) / (m - 0.5)); x, y = 0.232 * r * math.cos(a), MID[1] + 0.04 + 0.215 * r * math.sin(a)
            if z < 0.38 and y < 0.16:
                n += 1; continue
            b.stone(f"rock{n}", block((x, y, z), (s * rs.uniform(0.85, 1.2), s * rs.uniform(0.85, 1.15), s * rs.uniform(0.75, 1.0)), rot=tuple(rs.uniform(-28, 28, 3)), seed=120 + n, cham=0.42, jit=0.08, merge=11), ROCK, "body", seed=120 + n); n += 1
    for s in (1, -1):
        for i, y in enumerate((-0.135, -0.07, 0.0, 0.075)):
            c = np.array([s * (0.222 - 0.004 * i), y, 0.408 - 0.008 * i]); V, F = ell((0, 0, 0), (0.034, 0.044, 0.056), sub=3, deform=facets(9, 0.55, 5 + i)); g = np.clip(0.55 + V[:, 2] / 0.09, 0, 1)
            b.add(f"plate{s}{i}", outward((c + V, F)), None, "body", tint=ramp(g, [(0, DEEP), (0.45, ORANGE), (1, "#A08058")]), fuse=False)
            for j, (dy, dz) in enumerate(((-0.014, 0.006), (0.014, 0.012))):
                b.add(f"pip{s}{i}{j}", ell(c + (s * 0.031, dy, dz), (0.0065, 0.0095, 0.0095), sub=2), LIT, "body", fuse=False)


# ==== the crab ===============================================================================================================
def add_body(b):
    k = b.k
    b.add("hull", ell((0, 0.0, 0.345), (0.205, 0.235, 0.115)), ORANGE, "body")
    b.add("breast", ell((0, -0.205, 0.305), (0.145, 0.12, 0.075)), ORANGE, "body")
    b.add("face", ell((0, -0.235, 0.405), (0.148, 0.125, 0.098)), ORANGE, "head")
    b.add("cheek", ell((0.06, -0.31, 0.385), (0.052, 0.045, 0.046)), ORANGE, "head", mirror=True)
    b.add("bump", ell((0.068, -0.305, 0.462), (0.044, 0.044, 0.046)), ORANGE, "head", mirror=True)
    # the mouth: puffed lobes about a cleft
    for i, (x, z, r) in enumerate(((0.024, 0.396, 0.029), (0.02, 0.356, 0.026))):
        b.add(f"lip{i}", ell((x, -0.357 + 0.006 * i, z), (r, 0.025, r * 0.86), sub=3), PLATE, "head", fuse=False, mirror=True)
    b.add("cleft", ell((0, -0.355, 0.378), (0.034, 0.018, 0.032), sub=3), DEEP, "head", fuse=False)
    # pale plates on the breast
    for i, (x, z, rx, rz) in enumerate(((0.052, 0.31, 0.056, 0.034), (0.045, 0.262, 0.047, 0.025), (0.108, 0.29, 0.034, 0.028))):
        y = -0.205 - 0.12 * math.sqrt(max(0, 1 - (x / 0.145) ** 2 - ((z - 0.305) / 0.075) ** 2)) + 0.012
        b.add(f"plate{i}", ell((x, y, z), (rx, 0.022, rz), rot=(0, 0, 18), sub=3), (PLATE, LIT, LIT)[i], "body", fuse=False, mirror=True)
    # a darker line under the brow and round the shell
    k.paint(lambda P: 0.6 * inside(P[:, 2] - 0.27, 0.03), DEEP, on=["hull"])
    # feelers: two up from between the eyes, two out over the claws
    f = lambda *q: [np.array(p) for p in q]
    for s, a in ((1, "R"), (-1, "L")):
        m = np.array([s, 1, 1])
        for i, (Q, R) in enumerate(((f((0.026, -0.345, 0.45), (0.034, -0.385, 0.51), (0.05, -0.392, 0.58), (0.072, -0.375, 0.64)), (0.0105, 0.0095, 0.0075, 0.0025)),
                                    (f((0.046, -0.35, 0.425), (0.1, -0.4, 0.45), (0.17, -0.42, 0.472), (0.235, -0.415, 0.45)), (0.01, 0.009, 0.007, 0.0025)))):
            L = spline([p * m for p in Q], n=20); t = np.linspace(0, 1, 20); V, F = tube(L, np.interp(t, np.linspace(0, 1, 4), R) * (1 + 0.12 * np.cos(t * 60)), seg=8, per=1)
            j = ((V[:, None] - L[None]) ** 2).sum(2).argmin(1); b.add(f"feeler{a}{i}", outward((V, F)), None, "head", tint=ramp(t[j], [(0, DEEP), (0.4, ORANGE), (1, RED)]), fuse=False)


def lumped(c, r, rot, seed, line, dirn, amount=0.75, sub=4):
    """A pitted boulder of shell going to bare stone past a ragged line."""
    V, F = ell(c, r, rot=rot, deform=facets(16, amount, seed, depth=(0.8, 1.0)), sub=sub); d = unit(*dirn); q = (V - np.array(c)) @ d; o = V - np.array(c)
    w = q - line + 0.011 * np.sin(38 * o[:, 0] + seed) + 0.009 * np.sin(61 * o[:, 1] + 2 * seed)
    up = np.clip(o[:, 2] / r[2] * 0.5 + 0.5, 0, 1)
    C = ramp(up, [(0, DEEP), (0.45, ORANGE), (1, LIT)]); t = smoothstep(-0.006, 0.006, w)[:, None]
    return (V, F), C * (1 - t) + ramp(up, [(0, NIP[2]), (0.5, NIP[1]), (1, NIP[0])]) * t


def nipper(b, name, pts, radii, axis, bone, f=0.72, teeth=()):
    """A curved nipper of stone, thick at its root, with broken teeth along its inner edge."""
    L = spline(pts, n=16); t = np.linspace(0, 1, 16); V, F = tube(L, np.interp(t, np.linspace(0, 1, len(radii)), radii), seg=10, per=1); c = unit(*axis)
    j = ((V[:, None] - L[None]) ** 2).sum(2).argmin(1); V = V - np.outer(((V - L[j]) @ c) * (1 - f), c); up = np.clip((V - L[j]) @ unit(0.3, -0.5, 0.8) / 0.045 * 0.5 + 0.5, 0, 1)
    b.add(name, outward((V, F)), None, bone, tint=ramp(up * 0.8 + 0.2 * (1 - t[j]), [(0, NIP[2]), (0.5, NIP[1]), (1, NIP[0])]), fuse=False)
    for i, (q, d, r) in enumerate(teeth):
        p = L[int(q * 15)]; d = unit(*d); x = unit(*np.cross(d, c)); R = np.interp(q, np.linspace(0, 1, len(radii)), radii) * 0.75
        b.add(f"{name}t{i}", hull([p + d * R * 0.6 + (x * u + c * v) * r for u in (-1, 1) for v in (-0.8, 0.8)] + [p + d * (R + r * 1.1)]), NIP[0], bone, fuse=False)


def add_claws(b):
    for s, a in ((1, "R"), (-1, "L")):
        m = np.array([s, 1, 1]); q = lambda *p: np.array(p) * m; bone = "arm" + a
        for i, (p0, p1, r0, r1) in enumerate((((0.13, -0.205, 0.352), (0.192, -0.262, 0.378), 0.052, 0.058), ((0.195, -0.268, 0.375), (0.232, -0.315, 0.345), 0.06, 0.056))):
            P0, P1 = q(*p0), q(*p1); V, F = tube([P0, (P0 + P1) / 2 + (0, 0, 0.008), P1], [r0, (r0 + r1) / 2 * 1.06, r1], seg=16, per=4); g = np.clip((V[:, 2] - min(P0[2], P1[2]) + 0.05) / 0.12, 0, 1)
            b.add(f"arm{a}{i}", outward((V, F)), None, bone, tint=ramp(g, [(0, DEEP), (0.5, ORANGE), (1, LIT)]), fuse=False)
        big = 1.06 if s > 0 else 1.0
        c = q(0.236, -0.365, 0.262); S, C = lumped(c, (0.092 * big, 0.082 * big, 0.115), (0, -s * 14, 0), 6 + (s > 0), 0.045, (0, -0.1, -1))
        b.add("hand" + a, outward(S), None, bone, tint=C, fuse=False)
        for i, (x, z, r) in enumerate(((0.225, 0.315, 0.013), (0.27, 0.285, 0.01), (0.2, 0.275, 0.009), (0.25, 0.24, 0.011))):
            t = BVHTree.FromPolygons(S[0].tolist(), S[1]).ray_cast(Vector(q(x, -0.7, z)), Vector((0, 1, 0)))
            if t[0] is not None:
                V, F = ell((0, 0, 0), (r, r * 0.45, r), sub=2); b.add(f"pit{a}{i}", outward((V + np.array(t[0]) + (0, 0.002, 0), F)), DEEP, bone, fuse=False)
        nipper(b, "long" + a, [q(0.262, -0.372, 0.2), q(0.282, -0.392, 0.13), q(0.258, -0.41, 0.06), q(0.2, -0.42, 0.012)], [0.057, 0.05, 0.036, 0.006], (0.1, -1, 0.1), bone, teeth=((0.35, (-s, 0, -0.1), 0.014), (0.55, (-s, 0, 0.2), 0.013), (0.72, (-s * 0.8, 0, 0.6), 0.01)))
        nipper(b, "short" + a, [q(0.19, -0.38, 0.196), q(0.158, -0.402, 0.15), q(0.15, -0.412, 0.105), q(0.168, -0.414, 0.066)], [0.044, 0.036, 0.026, 0.005], (0.1, -1, 0.1), bone, teeth=((0.5, (s, 0, 0), 0.011),))


def add_legs(b):
    for s, a in ((1, "R"), (-1, "L")):
        m = np.array([s, 1, 1])
        for i, (bone, y, fy, fx) in enumerate(((f"leg{a}", -0.075, -0.15, 0.318), (f"hind{a}", 0.035, 0.035, 0.342), (f"hind{a}.001", 0.135, 0.215, 0.315))):
            H, K = np.array([0.135, y, 0.3]) * m, np.array([0.292, y + (fy - y) * 0.45, 0.385]) * m
            A, T = np.array([fx + 0.004, y + (fy - y) * 0.8, 0.19]) * m, np.array([fx - 0.05, fy, 0.0]) * m
            for j, (p, q, r, col) in enumerate(((H, K, (0.05, 0.057, 0.05), (DEEP, ORANGE, LIT)), (K, A, (0.056, 0.056, 0.047), (ORANGE, ORANGE, LIT)), (A, T, (0.047, 0.038, 0.005), (RED, "#C4532A", "#D2622F")))):
                d = unit(*(q - p)); Q = [p - d * 0.012, (p + q) / 2 + np.array([s * 0.008, 0, 0.004]), q]
                V, F = tube(Q, r, seg=14, per=4); n = np.clip(0.5 + ((V - (p + q) / 2) @ unit(s * 0.35, -0.45, 0.8)) / 0.16, 0, 1)
                b.add(f"leg{a}{i}{j}", outward((V, F)), None, bone, tint=ramp(n, [(0, col[0]), (0.5, col[1]), (1, col[2])]), fuse=False)
            # a plate over each knee and the ring where the point begins
            b.add(f"knee{a}{i}", ell(K + (s * 0.012, 0, 0.004), (0.06, 0.056, 0.05), rot=(0, s * 35, 0), sub=3, deform=facets(10, 0.4, i)), LIT, bone, fuse=False)
            b.add(f"cap{a}{i}", ell(A + (0, 0, 0.012), (0.054, 0.053, 0.032), sub=3), ORANGE, bone, fuse=False)


def look(u, v):
    C = np.tile(srgb(INK), (len(u), 1)); C[np.hypot((u + 0.2) / 0.3, (v - 0.42) / 0.24) < 1] = srgb(WHITE)
    return C


def crustadel(src, out):
    k = Kit(src, coat="shell"); b = Golem(k)
    add_body(b); add_claws(b); add_legs(b); add_rocks(b); add_citadel(b); add_moss(b)
    for p in k.parts:                                                         # the citadel broader than it was first laid out
        if p["name"].startswith(("bed", "crag", "wall", "tooth", "court", "slit", "high", "low", "drip", "moss", "rock")):
            V = np.array(p["V"], float); V[:, :2] = MID + (V[:, :2] - MID) * 1.12; p["V"] = V
    b.build(voxel=0.0105, smooth=4, band=0.008, wband=0.06)
    ease(k.ob, {"arm": 0.45})
    n = unit(0.4, -0.9, 0.08); p = np.array([0.084, -0.345, 0.468])
    E = [(steady(k, p * (s, 1, 1), n * (s, 1, 1), reach=0.003), n * (s, 1, 1)) for s in (1, -1)]
    O = [(math.cos(q), math.sin(q)) for q in np.linspace(0, 2 * math.pi, 24, endpoint=False)]
    k.eye_states(lambda state: lay_eyes(k, state, E, (0.0225, 0.0315), O, look, ORANGE, INK, rimwide=0.96, shut=1.05, line=0.22, rings=20, segs=60))
    k.export(out)


if __name__ == "__main__":
    crustadel(*args())
