# Soufflair (No. 2685 of our own, grown from Slurpuff) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/soufflair.py -- <the export's Soufflair.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/kalos/2685-Soufflair.jpg): Slurpuff's puff of cream grown into a pear of a
# hound, custard yellow under a coat of whipped cream; a tall souffle risen on its head, golden and browned on top; long
# ears hanging out to ends dipped in cherry; a pink snout over an open smile; pink and white cream piped in a V on its
# breast and in shells and a scroll along its hips; two wings of curled biscuit and a swirled bun of a tail. Measures are
# shares of its height.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, unit, spline, scroll, args, outward, sibling

gl = sibling("glacirune"); Bird, ramp, cast = gl.Bird, gl.ramp, gl.cast
cutout = sibling("totemsight").cutout
ph = sibling("pharaurum"); eyes5, cast_on = ph.eyes5, ph.cast_on
oval = sibling("somnarna").oval

SIZE = 0.571
SKIN, SKINSH, CREAM, CREAMSH = "#F4E1B4", "#D9BE8A", "#F8EFE9", "#E3C9BE"
PINK, PINKDK, RED, REDDK, REDLT = "#EE97AC", "#D8758F", "#CE2C46", "#97182F", "#F28896"
CRUST, GOLD, BATTER, BROWN = "#D58F4A", "#EFC17A", "#F8DDA2", "#B06C34"
BISCUIT, BISCUITDK = "#EBC892", "#C08E55"
SNOUT, NOSTRIL, MAW, TONGUE, IRIS, INK = "#F4A3AE", "#C2566E", "#6E2434", "#F0919B", "#7A4238", "#3A1A1C"


# ==== the body ==================================================================================================================
def add_body(b):
    b.add("trunk", ell((0, -0.012, 0.335), (0.215, 0.196, 0.205)), CREAM, "body")
    b.add("shoulders", ell((0, 0.0, 0.485), (0.176, 0.145, 0.075)), CREAM, "body")
    b.add("cape", ell((0.078, -0.052, 0.5), (0.095, 0.092, 0.064)), CREAM, "body", mirror=True)
    b.add("nape", ell((0, 0.075, 0.51), (0.1, 0.07, 0.058)), CREAM, "body")
    b.add("low", ell((0, 0.0, 0.205), (0.208, 0.188, 0.125)), SKIN, "body")
    b.add("haunch", ell((0.115, -0.03, 0.165), (0.105, 0.115, 0.095)), SKIN, "body", mirror=True)
    b.add("head", ell((0, -0.055, 0.635), (0.142, 0.138, 0.132)), SKIN, "body")
    b.add("jowl", ell((0, -0.085, 0.585), (0.125, 0.11, 0.08)), SKIN, "body")
    b.add("leg", tube([(0.115, -0.005, 0.14), (0.122, -0.012, 0.07), (0.122, -0.015, 0.05)], [0.064, 0.055, 0.052]), SKIN, "leg{s}", mirror=True)
    b.add("foot", ell((0.123, -0.036, 0.036), (0.056, 0.066, 0.036)), SKIN, "leg{s}", mirror=True)
    for i, dx in enumerate((-0.033, 0.0, 0.033)):
        b.add(f"toe{i}", ell((0.123 + dx, -0.085 + 8 * dx * dx, 0.027), (0.02, 0.022, 0.026), sub=3), SKIN, "leg{s}", mirror=True)
    # the arms: a sleeve of cream, a soft hand of three lumps
    b.add("arm", tube([(0.175, -0.03, 0.42), (0.213, -0.085, 0.385), (0.212, -0.14, 0.355)], [0.06, 0.056, 0.05]), CREAM, "arm{s}", mirror=True)
    for i, (d, r) in enumerate((((0, 0, 0), 0.046), ((-0.03, -0.022, 0.012), 0.029), ((0.003, -0.036, 0.004), 0.029), ((0.03, -0.018, 0.0), 0.027), ((-0.008, -0.018, -0.024), 0.028))):
        b.add(f"hand{i}", ell(np.array((0.21, -0.172, 0.343)) + d, (r,) * 3, sub=3), SKIN, "arm{s}", mirror=True)
    # where the cream ends on the custard, in slow drips
    def drip(P):
        a = np.arctan2(P[:, 0], -P[:, 1]); return P[:, 2] - (0.205 + 0.022 * np.sin(5 * a + 0.6) + 0.013 * np.sin(9 * a) - 0.095 * np.cos(a) ** 3 * (np.cos(a) > 0))
    b.paint(lambda P: inside(-drip(P), 0.004) * inside(P[:, 2] - 0.45, 0.01), CREAM, on=["trunk", "low", "haunch"])
    b.paint(lambda P: inside(drip(P), 0.004), SKIN, on=["trunk", "low", "haunch"])
    b.paint(lambda P: 0.75 * inside(np.abs(drip(P) + 0.002) - 0.003, 0.006), SKINSH, on=["trunk", "low", "haunch"])
    b.paint(lambda P: 0.6 * smoothstep(0.14, 0.05, P[:, 2]), SKINSH, on=["low", "haunch"])
    b.paint(lambda P: 0.6 * inside(np.abs(P[:, 2] - 0.545 + 0.12 * np.abs(P[:, 0])) - 0.004, 0.012), SKINSH, on=["jowl", "head", "cape", "shoulders", "nape"])


def ear(b):
    """A long hanging ear dipped in cherry: rings along its length, the red's edge a ring of its own that runs in waves."""
    L = spline([(0.075, -0.005, 0.742), (0.125, -0.008, 0.748), (0.178, -0.016, 0.69), (0.222, -0.024, 0.6), (0.255, -0.03, 0.505), (0.262, -0.03, 0.468)], n=60)
    T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); Y = np.array([0, 1.0, 0]); X = np.cross(Y, T); X /= np.linalg.norm(X, axis=1, keepdims=True)
    e = 0.66; t = np.concatenate([[0.0, 0.03], np.linspace(0.1, e - 0.05, 10), [e - 0.002, e + 0.002], np.linspace(e + 0.05, 0.9, 6), [0.95, 0.98, 0.995, 1.0]]); m = 40; a = np.linspace(0, 2 * math.pi, m, endpoint=False); V, C = [], []
    for q in t:
        g = np.clip(q + (0.05 * np.cos(3 * a + 0.5) + 0.025 * np.cos(5 * a)) * math.exp(-((q - e) / 0.12) ** 2), 0, 1); s = g * 59; i = np.minimum(s.astype(int), 58); f = (s - i)[:, None]
        P = L[i] * (1 - f) + L[i + 1] * f; x = X[i]; wide = np.interp(g, [0, 0.15, 0.45, 0.75, 0.9, 0.97, 1], [0.03, 0.054, 0.072, 0.09, 0.077, 0.046, 0.004]); deep = np.interp(g, [0, 0.15, 0.5, 0.8, 0.93, 1], [0.026, 0.034, 0.032, 0.042, 0.034, 0.003])
        V.append(P + Y * (np.cos(a) * wide)[:, None] + x * (np.sin(a) * deep)[:, None]); up = np.sin(a)
        up = -up; red = ramp(up, [(-1, REDDK), (0.0, RED), (1, RED)]); C.append(red if q > e else ramp(up, [(-1, "#E7A9A0"), (-0.35, SKIN), (1, SKIN)]))
    n = len(t); F = [[i * m + j, i * m + (j + 1) % m, i * m + m + (j + 1) % m, i * m + m + j] for i in range(n - 1) for j in range(m)] + [list(range(m))[::-1], [(n - 1) * m + j for j in range(m)]]
    b.add("ear", outward((np.vstack(V), F)), None, "body", tint=np.vstack(C), fuse=False, mirror=True, surface="fur")
    b.add("shine", outward(ell((0.268, -0.068, 0.545), (0.006, 0.012, 0.022), rot=(0, -18, 0), sub=2)), REDLT, "body", fuse=False, mirror=True)


# ==== the souffle ===============================================================================================================
def add_souffle(b):
    """Risen over its cup: a fluted wall flaring to a great soft cap of lumps, browned on top. A mesh of its own."""
    c = np.array([0, -0.012, 0.0])
    b.add("wall", tube([c + (0, 0, 0.735), c + (0, 0, 0.8), c + (0, 0, 0.875)], [0.105, 0.115, 0.13], seg=30), BATTER, "body")
    for i in range(13):
        a = 2 * math.pi * i / 13; o = np.array([math.sin(a), -math.cos(a), 0]); b.add(f"flute{i}", tube([c + o * 0.098 + (0, 0, 0.738), c + o * 0.112 + (0, 0, 0.8), c + o * 0.135 + (0, 0, 0.87)], [0.02, 0.025, 0.029], seg=10, per=3), BATTER, "body")
    b.add("cap", ell(c + (0.004, 0, 0.905), (0.158, 0.152, 0.082)), BATTER, "body")
    for i, (a, h, r) in enumerate(((10, 0.872, 0.066), (58, 0.862, 0.071), (104, 0.876, 0.063), (150, 0.866, 0.07), (198, 0.874, 0.066), (246, 0.862, 0.069), (292, 0.876, 0.062), (334, 0.864, 0.067))):
        q = math.radians(a); b.add(f"lump{i}", ell(c + (math.sin(q) * 0.126, -math.cos(q) * 0.122, h), (r, r, r * 0.78), sub=3), BATTER, "body")
    for i, (x, y, z, r) in enumerate(((-0.05, -0.05, 0.94, 0.085), (0.062, -0.012, 0.925, 0.082), (-0.03, 0.06, 0.93, 0.08), (0.05, 0.07, 0.918, 0.07))):
        b.add(f"top{i}", ell(c + (x, y, z), (r, r, r * 0.62)), BATTER, "body")
    wob = lambda P: 0.014 * np.sin(24 * P[:, 0] + 1) + 0.012 * np.sin(29 * P[:, 1] + 2)
    b.paint(lambda P: 0.85 * smoothstep(0.885, 0.93, P[:, 2] + wob(P)), GOLD, on=["cap", "lump", "top"])
    b.paint(lambda P: 0.85 * smoothstep(0.948, 0.978, P[:, 2] + wob(P)), CRUST, on=["cap", "lump", "top"])
    b.paint(lambda P: 0.8 * smoothstep(0.86, 0.825, P[:, 2]) * inside(np.hypot(P[:, 0], P[:, 1] + 0.012) * -1 + 0.13, 0.01), GOLD, on=["lump", "cap"])
    def furrow(P):
        a = np.arctan2(P[:, 0], -P[:, 1] - 0.012); return 0.75 * smoothstep(0.55, 1.0, 0.5 - 0.5 * np.cos(13 * a)) * inside(P[:, 2] - 0.838, 0.008)
    b.paint(furrow, CRUST, on=["wall", "flute"]); b.paint(lambda P: 0.6 * inside(np.abs(P[:, 2] - 0.838) - 0.006, 0.012), BROWN, on=["wall", "flute"])


# ==== the piping ================================================================================================================
def piped(b, tree, name, path, wide, n, fan=1.0, r=1.0, lift=0.004, bone="body", y0=0.0, both=True):
    """A run of cream from a star nozzle: n ridges side by side, pink and white by turns, along places on the skin given as
    (degrees round from the front, height); they part and gather as the run widens and narrows."""
    S = spline([(a, z, 0) for a, z in path], n=30)[:, :2]; P, N = [], []
    for a, z in S:
        p, m = cast(tree, a, z, y0); P.append(p); N.append(m)
    P, N = np.array(P), np.array(N)
    for _ in range(3):
        N[1:-1] = (N[:-2] + N[1:-1] + N[2:]) / 3; P[1:-1] = (P[:-2] + 2 * P[1:-1] + P[2:]) / 4
    N /= np.linalg.norm(N, axis=1, keepdims=True); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); A = np.cross(N, T); w = np.interp(np.linspace(0, 1, 30), np.linspace(0, 1, len(wide)), wide)
    for i in range(n):
        q = (i - (n - 1) / 2) * 2 / n; h = w / n * 1.18 * r; line = P + A * (w * q * 0.5 * fan)[:, None] + N * (lift + h * 0.35 - 0.05 * w * q * q)[:, None]
        V, F = tube(line[::2], np.maximum(h[::2], 0.0025), seg=8, per=2); c, d = ((PINK, PINKDK), (CREAM, CREAMSH))[i % 2]
        j = ((V[:, None] - line[None]) ** 2).sum(2).argmin(1); k = ((V - line[j]) * N[j]).sum(1) / np.maximum(h[j], 1e-4)
        b.add(f"{name}{i}", outward((V, F)), None, bone, tint=ramp(k, [(-0.9, d), (0.1, c), (1, c)]), fuse=False, mirror=both, surface="skin")


def add_piping(b, tree):
    piped(b, tree, "vee", [(5, 0.33), (13, 0.385), (25, 0.43), (42, 0.452)], [0.008, 0.055, 0.09, 0.07], 5)
    piped(b, tree, "yoke", [(38, 0.452), (56, 0.468), (74, 0.47), (92, 0.482)], [0.045, 0.092, 0.085, 0.05], 4)
    piped(b, tree, "collar", [(88, 0.482), (106, 0.5), (128, 0.505), (148, 0.51)], [0.045, 0.085, 0.075, 0.01], 4)
    # along the hips: a shell of ridges before the thigh, over it a run that ends in a scroll behind
    piped(b, tree, "horn", [(18, 0.13), (28, 0.185), (40, 0.23), (52, 0.258)], [0.006, 0.05, 0.075, 0.05], 5)
    hub = (54, 0.262)
    for i in range(7):
        g = i / 6; a1, z1 = 33 + 62 * g, 0.135 + 0.085 * g ** 1.5 + 0.02 * (1 - g)
        piped(b, tree, f"shell{i}", [hub, ((hub[0] * 0.5 + a1 * 0.5), (hub[1] * 0.45 + z1 * 0.55)), (a1, z1)], [0.012, 0.034, 0.05], 1, r=0.5 if i else 0.45)
        for p in b.k.parts[-2:]:
            p["tint"] = ramp(np.clip((p["tint"] - 0.5) @ np.ones(3), 0, 1) * 0 + 1, [(0, CREAM), (1, CREAM if i % 2 else PINK)]) * (0.88 + 0.12 * (p["tint"][:, 1:2] > np.median(p["tint"][:, 1])))
    piped(b, tree, "run", [(56, 0.27), (78, 0.302), (102, 0.33), (122, 0.362), (138, 0.372)], [0.04, 0.075, 0.07, 0.05, 0.03], 4)
    for s in (1, -1):
        p, n = cast(tree, s * 142, 0.34); b.add(f"rollbed{s}", outward(ell(p, (0.038, 0.038, 0.038), sub=3)), CREAM, "body", fuse=False)
        b.add(f"roll{s}", outward(scroll(p + n * 0.034, n, (0, 0, 1), 0.006, 0.037, 1.3, (0.007, 0.011), hand=-s)), PINK, "body", fuse=False)


def add_tail(b):
    """A swirled bun behind, swung to +X: ridges of cream wound over it from its root to its tip."""
    c, R = np.array([0.1, 0.225, 0.265]), np.array([0.078, 0.082, 0.112]); axis = unit(0.35, 0.45, 0.82); x = unit(*np.cross(axis, (1, 0, 0.1))); y = np.cross(axis, x)
    b.add("bun", outward(ell(c, R * 0.86, sub=3)), CREAMSH, "body", fuse=False)
    for i in range(9):
        P, r = [], []
        for t in np.linspace(0.06, 0.97, 15):
            f = math.pi * t; a = 2 * math.pi * i / 9 + 4.2 * t; u = axis * -math.cos(f) + (x * math.cos(a) + y * math.sin(a)) * math.sin(f); P.append(c + u * R * 0.88); r.append(0.004 + 0.0235 * math.sin(f) ** 0.8)
        V, F = tube(P, r, seg=9, per=2); k = np.linalg.norm((V - c) / R, axis=1); q = ((PINK, PINKDK), (CREAM, CREAMSH), (PINK, PINKDK), (CREAM, CREAMSH), (CREAM, CREAMSH), (PINK, PINKDK), (CREAM, CREAMSH), (PINK, PINKDK), (CREAM, CREAMSH))[i]
        b.add(f"swirl{i}", outward((V, F)), None, "body", tint=ramp(k, [(0.85, q[1]), (1.0, q[0]), (1.2, q[0])]), fuse=False, surface="skin")
    e = c + axis * R * 0.86; b.add("flick", outward(tube([e - axis * 0.02, e + axis * 0.02 + (0.012, 0, 0), e + axis * 0.036 + (0.036, 0.004, 0), e + axis * 0.022 + (0.05, 0.004, 0)], [0.03, 0.024, 0.015, 0.005], seg=10, per=4)), PINK, "body", fuse=False)


def add_wings(b):
    """Two wings of biscuit on the upper back, each a great curl over a small one with a thin baked web between."""
    for s in (1, -1):
        n = unit(-0.62 * s, 0.78, 0.0); up = np.array([0, 0, 1.0]); o = unit(0.78 * s, 0.62, 0.0); root = np.array([0.1 * s, 0.135, 0.45])
        at = lambda u, v, d=0.0: root + o * u + up * v + n * d
        for j, (u, v, r0, r1, g) in enumerate(((0.105, 0.1, 0.01, 0.062, 1.55), (0.085, -0.005, 0.008, 0.043, 1.35), (0.05, -0.066, 0.006, 0.028, 1.1))):
            c = at(u, v); b.add(f"web{s}{j}", outward((lambda V, F: (V @ np.stack([o, n, up], 0) + c, F))(*ell((0, 0, 0), (r1, 0.0085, r1), sub=3))), "#F6E2BC", "body", fuse=False, surface="skin")
            b.add(f"biscuit{s}{j}", outward(scroll(c, n, -o * 0.8 - up * 0.3, r0, r1, g, (0.0085, 0.0135), hand=-s)), BISCUIT, "body", fuse=False, surface="skin")
        b.add(f"stem{s}", outward(tube([at(-0.03, -0.02), at(0.02, 0.02), at(0.045, 0.07), at(0.055, 0.12)], [0.016, 0.016, 0.0145, 0.011], seg=10, per=4)), BISCUIT, "body", fuse=False, surface="skin")
        b.add(f"stemlow{s}", outward(tube([at(-0.02, -0.02), at(0.015, -0.03), at(0.04, -0.05)], [0.016, 0.014, 0.011], seg=10, per=4)), BISCUIT, "body", fuse=False, surface="skin")


# ==== the face ==================================================================================================================
def add_face(b, tree):
    V, F = ell((0, -0.2, 0.627), (0.055, 0.036, 0.036)); b.add("snout", (V, F), None, "body", tint=ramp((V[:, 2] - 0.627) / 0.036, [(-1, "#DE7F92"), (-0.2, SNOUT), (1, "#FBBCC2")]), fuse=False, surface="skin")
    b.add("nostril", outward(ell((0.02, -0.232, 0.632), (0.0075, 0.006, 0.0125), rot=(0, 14, 0), sub=2)), NOSTRIL, "body", fuse=False, mirror=True)
    F = cast_on(tree, (0, -1, -0.12), o=(0, 0, 0))
    b.add("maw", cutout(F, [(0.054 * q, 0.582 + 0.007 * q * q) for q in np.linspace(-1, 1, 9)] + [(0.0535 * math.cos(a), 0.587 - 0.055 * math.sin(a)) for a in np.linspace(0.12, math.pi - 0.12, 15)], 0.004, 0.006, 0.014), MAW, "body", fuse=False)
    b.add("tongue", cutout(F, oval(0.026, 0.0145, (0, 0.5495), 18), 0.0065, 0.006, 0.014), TONGUE, "body", fuse=False)
    # the curl of batter on the brow
    c = np.array([-0.018, -0.17, 0.752]); V, F = ell(c, (0.048, 0.04, 0.046), sub=3); b.add("quiff", (V, F), None, "body", tint=ramp((V[:, 2] - c[2]) / 0.046, [(-1, SKINSH), (-0.2, SKIN), (1, SKIN)]), fuse=False, surface="fur")
    n = unit(0.3, -0.95, 0.05); b.add("quiffline", outward(scroll(c + n * 0.037, n, (0.6, 0, -1), 0.005, 0.032, 1.25, (0.004, 0.0062))), "#C39A5C", "body", fuse=False)


OVAL = [(math.cos(t), math.sin(t)) for t in np.linspace(0.05, 2 * math.pi + 0.05, 26, endpoint=False)]


def look(u, v):
    C = np.tile(srgb(INK), (len(u), 1)); C[np.hypot(u / 0.8, (v + 0.34) / 0.6) < 1] = srgb(IRIS); C[np.hypot(u / 0.46, (v + 0.02) / 0.56) < 1] = srgb(INK)
    C[np.hypot((u + 0.18) / 0.36, (v - 0.46) / 0.3) < 1] = 1.0; C[np.hypot((u - 0.3) / 0.16, (v + 0.52) / 0.13) < 1] = srgb("#F3D9CC")
    return C


def soufflair(src, out):
    k = Kit(src, coat="fur"); b = Bird(k, SIZE)
    add_body(b)
    whole = k.parts; k.parts = [p for p in whole if not p["name"].startswith(("arm", "hand"))]; hide = b.skin(0.0095); k.parts = whole
    add_face(b, hide); add_piping(b, hide); ear(b); add_tail(b); add_wings(b)
    b.build(voxel=0.0105, smooth=4, band=0.004, wband=0.035)
    P, F, _ = k.surfaces[k.name]; t = BVHTree.FromPolygons(P.tolist(), F); places = []
    for s in (1, -1):
        n = unit(s * 0.36, -0.93, 0.03); o = b.out((s * 0.074, -0.17, 0.668)); h = t.ray_cast(Vector(o + n * 0.2), Vector(-n)); places.append((np.array(h[0]), n))
    eyes5(Bird(k), k.name, places, (0.0235 * SIZE, 0.034 * SIZE), OVAL, look, SKIN, INK, rim=None, lift=-0.001, lw=0.17, cut=(0.3, 0.45), bone="body")
    add_souffle(b); b.build(voxel=0.012, smooth=4, band=0.006, wband=0.03, name="souffle")
    k.export(out)


if __name__ == "__main__":
    soufflair(*args())
