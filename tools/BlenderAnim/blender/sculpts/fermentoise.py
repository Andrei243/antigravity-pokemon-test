# Fermentoise (No. 2213 of our own, grown from Shuckle) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/fermentoise.py -- <the export's Fermentoise.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/johto/2213-Fermentoise.jpg): Shuckle's soft yellow creature grown long: a
# trunk on four thick legs, a neck that rises before the shell to a small mild head with round dark eyes, two feelers and
# two barbels, a tail behind. The round red shell has become a heap of clay pots like a wild hive, and in the mouth of
# each stands its juice, red, magenta or violet, with the berries fermenting in it, giving a faint light in the dark.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, slab, srgb, inside, smoothstep, unit, spline, outward, facets, sibling, args

Bird = sibling("glacirune").Bird
steady, lay_eyes = sibling("tripluma").steady, sibling("pincerex").lay_eyes
lick = sibling("kirinine").lick

YELLOW, PALE, DEEP, LINE, CLAW, INK = "#F0BE3C", "#F8D274", "#C98A2A", "#B98A34", "#F8E6B4", "#1C1412"
CLAY, CLAY_LIGHT, CLAY_DARK, HOLLOW = "#BE6344", "#D88C64", "#84402F", "#34151A"
RED, PURPLE = "#D22638", "#9A4FC0"
JUICE = {"red": ("#E2503A", "#F59A78"), "mag": ("#C42C72", "#F07CB0"), "vio": ("#9468C8", "#C8AEEC"), "plum": ("#B03A7E", "#C79AE6")}

SC, SR = np.array([0.0, 0.05, 0.355]), np.array([0.185, 0.2, 0.22])          # the heap's middle and its core
H = np.array([0.0, -0.328, 0.432])


def spot(az, el, grow=1.0):
    """A place on the heap: az degrees from straight ahead toward +X, el degrees up; and the way out of it there."""
    a, e = math.radians(az), math.radians(el)
    d = np.array([math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)])
    p = SC + d / math.sqrt(((d / SR) ** 2).sum()) * grow
    return p, unit(*((p - SC) / SR ** 2 + d * 2))


# az, el, half width and half height of the mouth, how far it stands out, its juice, its berries (a, b, r, colour)
POTS = [(52, 4, 0.047, 0.058, 0.062, "plum", 1), (92, 31, 0.048, 0.054, 0.058, "mag", 2), (90, -17, 0.039, 0.047, 0.05, "vio", 3), (128, 2, 0.034, 0.045, 0.05, "mag", 4), (20, 33, 0.045, 0.047, 0.056, "red", 5),
        (52, 66, 0.052, 0.044, 0.054, "red", 6),
        (-56, 6, 0.046, 0.055, 0.06, "mag", 7), (-98, 27, 0.046, 0.054, 0.056, "vio", 8), (-94, -18, 0.038, 0.046, 0.05, "red", 9), (-140, 4, 0.044, 0.053, 0.056, "plum", 10), (176, -8, 0.035, 0.044, 0.05, "vio", 11)]
# the heap's other lumps: az, el, size, how far out its middle stands
LUMPS = [(150, 40, 0.108, 0.9), (-160, 42, 0.1, 0.86), (178, 72, 0.105, 0.86), (-60, 62, 0.085, 0.9), (150, 12, 0.062, 0.98), (-24, 34, 0.075, 0.9), (0, 58, 0.07, 0.9), (118, 56, 0.062, 0.95),
         (72, -10, 0.036, 1.08), (72, 32, 0.034, 1.1), (110, 8, 0.036, 1.08), (-76, 0, 0.036, 1.08), (-118, 8, 0.045, 1.02), (-78, 45, 0.036, 1.08), (155, -12, 0.052, 0.98), (-166, 16, 0.058, 0.98), (-118, 48, 0.05, 0.98)]


def frame(n):
    n = unit(*n); up = np.array([0, 0, 1.0]) - n * n[2]
    if np.linalg.norm(up) < 0.25:
        up = up + np.array([0, 0.6, 0])
    up = unit(*(up - n * (up @ n)))
    return np.cross(up, n), up, n


def mouth(a, b, seed, m=36):
    """The outline of a pot's mouth: a rounded, uneven hexagon a half wide and b half high."""
    rs = np.random.RandomState(seed); q = [math.radians(60 * i + 30 + rs.uniform(-9, 9)) for i in range(6)]
    P = np.array([(a * 1.1 * math.cos(t) * rs.uniform(0.94, 1.08), b * 1.06 * math.sin(t) * rs.uniform(0.95, 1.06)) for t in q])
    P = np.concatenate([P + (np.roll(P, -1, axis=0) - P) * f for f in (0.18, 0.5, 0.82)], 1).reshape(-1, 2)
    return spline([(*p, 0) for p in P], closed=True, n=m)[:, :2]


def add_pot(b, i, pot):
    az, el, a, h, tall, juice, seed = pot
    p, n = spot(az, el); x, u, n = frame(n)
    O = mouth(a, h, seed); m = len(O)
    at = lambda s, d, grow=0.0: p + (O * s + O / np.linalg.norm(O, axis=1, keepdims=True) * grow)[:, :1] * x + (O * s + O / np.linalg.norm(O, axis=1, keepdims=True) * grow)[:, 1:] * u + n * d
    rows = [at(1.0, -0.06, 0.046), at(1.0, tall * 0.35, 0.042), at(1.0, tall * 0.86, 0.031), at(1.0, tall, 0.02), at(1.0, tall, 0.005), at(0.98, tall * 0.8), at(0.93, tall - 0.045)]
    V = np.concatenate(rows + [[p - n * 0.06, p + n * (tall - 0.045)]]); c0, c1 = len(V) - 2, len(V) - 1
    F = [[r * m + j, r * m + (j + 1) % m, (r + 1) * m + (j + 1) % m, (r + 1) * m + j] for r in range(len(rows) - 1) for j in range(m)]
    F += [[c0, (j + 1) % m, j] for j in range(m)] + [[c1, (len(rows) - 1) * m + j, (len(rows) - 1) * m + (j + 1) % m] for j in range(m)]
    b.add(f"pot{i}", outward((V, F)), CLAY, "body")
    def hollow(P):
        D = P - p; r = np.hypot((D @ x) / a, (D @ u) / h); d = D @ n
        return inside(r - 1.04, 0.05) * inside(d - tall + 0.01, 0.003) * (d > -0.02)
    def brim(P):
        D = P - p; r = np.hypot((D @ x) / a, (D @ u) / h); d = D @ n
        return 0.8 * inside(np.abs(d - tall) - 0.008, 0.005) * inside(r - 1.55, 0.06)
    b.paint(brim, CLAY_LIGHT)
    b.paint(hollow, HOLLOW)
    # the juice, standing behind the mouth to a level line, and the berries at its face
    deep = tall - 0.02; lvl = h * (0.02 if seed % 3 else 0.16)
    Q = [q * 0.985 for q in O]; S = []
    for q0, q1 in zip(Q, Q[1:] + Q[:1]):
        if q0[1] <= lvl:
            S.append(q0)
        if (q0[1] - lvl) * (q1[1] - lvl) < 0:
            S.append(q0 + (q1 - q0) * (lvl - q0[1]) / (q1[1] - q0[1]))
    main, light = JUICE[juice]
    b.add(f"juice{i}", slab(S, p + n * (deep - 0.012), x, u, 0.024), main, "body", fuse=False, glow=main)
    wide = [s for s in S if s[1] > lvl - 1e-6]; w0, w1 = min(s[0] for s in wide), max(s[0] for s in wide)
    b.add(f"level{i}", slab([(w0, lvl - 0.0045), (w1, lvl - 0.0045), (w1, lvl + 0.003), (w0, lvl + 0.003)], p + n * (deep - 0.010), x, u, 0.026), light, "body", fuse=False, glow=light)
    rs = np.random.RandomState(seed * 7); r0 = min(a, h) * 0.36
    f = 1 if seed % 2 else -1; l = lvl / h
    for j, (s, t) in enumerate((((0.5 * f, l + 0.06), (-0.32 * f, -0.34), (0.2 * f, -0.6)), ((0.1 * f, l + 0.1), (0.52 * f, l - 0.1), (-0.2 * f, -0.56), (0.24 * f, -0.44)), ((-0.48 * f, l + 0.04), (0.02, l - 0.3), (0.42 * f, -0.32)))[seed % 3]):
        col = RED if (j + seed) % 3 else PURPLE; r = r0 * rs.uniform(0.82, 1.05)
        q = p + x * s * a * 0.95 + u * t * h * 0.95 + n * (deep - 0.001)
        b.add(f"berry{i}_{j}", ell(q, (r, r, r), sub=2), col, "body", fuse=False, glow=col)
        b.add(f"glint{i}_{j}", ell(q + n * r * 0.8 + u * r * 0.42 - x * r * 0.3, (r * 0.24,) * 3, sub=1), "#FBD8E0", "body", fuse=False)


def add_heap(b):
    b.add("core", ell(SC, SR, sub=4), CLAY, "body")
    b.add("base", ell((0, 0.05, 0.225), (0.186, 0.197, 0.085)), CLAY, "body")
    for i, (az, el, s, f) in enumerate(LUMPS):
        p, n = spot(az, el, f)
        b.add(f"lump{i}", ell(p, (s, s * 0.95, s * 0.9), rot=(az * 0.7, el, az), deform=facets(9, 1.0, 40 + i, depth=(0.72, 0.95)), sub=4), CLAY, "body")
    rs = np.random.RandomState(2213)
    for i in range(12):                                                           # the skirt of the heap, its lowest blocks
        a = math.radians(30 * i + 12); d = np.array([math.sin(a), -math.cos(a), 0])
        if d[1] < -0.93:
            continue
        p = np.array([0, 0.05, 0.178 + 0.05 * max(0, -d[1]) ** 3]) + d * (0.186, 0.198, 0)
        b.add(f"skirt{i}", ell(p, (0.066, 0.05, 0.05 * rs.uniform(0.9, 1.15)), rot=(0, 0, math.degrees(math.atan2(d[1], d[0])) + 90), deform=facets(8, 1.0, 90 + i, depth=(0.75, 0.95)), sub=4), CLAY, "body")
    # worn light along the tops, dark in the clefts and below
    b.paint(lambda P: 0.65 * smoothstep(0.86, 1.32, np.sqrt((((P - SC) / (SR + 0.03)) ** 2).sum(1))) * smoothstep(0.2, 0.5, P[:, 2]), CLAY_LIGHT)
    b.paint(lambda P: 0.75 * (1 - smoothstep(0.88, 1.06, np.sqrt((((P - SC) / (SR + 0.012)) ** 2).sum(1)))) + 0.4 * (1 - smoothstep(0.13, 0.22, P[:, 2])), CLAY_DARK)
    for i, pot in enumerate(POTS):
        add_pot(b, i, pot)


NECK = [(0, -0.06, 0.18), (0, -0.165, 0.2), (0, -0.232, 0.262), (0, -0.272, 0.345), (0, -0.308, 0.415)]


def add_body(b):
    b.add("trunk", ell((0, 0.03, 0.172), (0.158, 0.215, 0.082)), YELLOW, "body")
    b.add("chest", ell((0, -0.115, 0.19), (0.108, 0.09, 0.085)), YELLOW, "body")
    b.add("neck", tube(NECK, [0.09, 0.084, 0.064, 0.05, 0.044], seg=24), YELLOW, "head")
    b.add("tail", tube([(0.0, 0.19, 0.155), (0.04, 0.255, 0.138), (0.095, 0.31, 0.142), (0.15, 0.35, 0.185)], [0.062, 0.048, 0.035, 0.01]), YELLOW, "body")
    for nm, bone, y0, y1 in (("fore", "leg{s}", -0.072, -0.118), ("hind", "hind{s}", 0.118, 0.15)):
        b.add(nm + "top", ell((0.128, y0, 0.158), (0.07, 0.074, 0.07)), YELLOW, bone, mirror=True)
        b.add(nm, tube([(0.138, y0, 0.15), (0.166, (y0 + y1) / 2, 0.095), (0.17, y1, 0.05)], [0.064, 0.057, 0.056]), YELLOW, bone, mirror=True)
        b.add(nm + "foot", ell((0.171, y1 - 0.01, 0.031), (0.06, 0.064, 0.033)), YELLOW, bone, mirror=True)
        for i, t in enumerate((-32, 2, 36)):
            a = math.radians(t + 6); q = np.array([0.171 + math.sin(a) * 0.056, y1 - 0.01 - math.cos(a) * 0.061, 0.02])
            b.add(f"{nm}claw{i}", ell(q, (0.0145, 0.0165, 0.0185), sub=2), CLAW, bone, fuse=False, mirror=True, surface="shell")
    # the pale plates down the throat and under the belly, their edges drawn across
    N = spline(NECK, n=60); T = np.gradient(N, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    def under(P):
        d = np.linalg.norm(P[:, None] - N[None], axis=2); i = d.argmin(1); D = P - N[i]
        f = -(D[:, 1] * T[i, 2] - D[:, 2] * T[i, 1])                                  # how far before the neck's own line
        return f / np.maximum(np.linalg.norm(D, axis=1), 1e-4), i / 59.0
    def plates(P):
        f, s = under(P)
        return smoothstep(0.42, 0.52, f) * (P[:, 1] < -0.05) * (s < 0.97) + inside(P[:, 2] - 0.128, 0.006) * (P[:, 1] >= -0.05)
    def lines(P):
        f, s = under(P)
        return plates(P) * inside(np.abs((s * 7 + 0.5) % 1.0 - 0.5) - 0.05, 0.04) * (P[:, 1] < -0.05) * (s > 0.1) * 0.7
    b.paint(plates, PALE, on=["neck", "chest", "trunk"])
    b.paint(lines, LINE, on=["neck", "chest"])


def add_head(b):
    b.add("head", ell(H, (0.062, 0.07, 0.057)), YELLOW, "head")
    b.add("snout", ell(H + (0, -0.05, -0.016), (0.047, 0.036, 0.036)), YELLOW, "head")
    b.add("cheek", ell(H + (0.036, -0.018, -0.022), (0.03, 0.038, 0.03)), YELLOW, "head", mirror=True)
    b.add("feeler", tube([H + (0.024, -0.005, 0.05), H + (0.034, -0.016, 0.076), H + (0.048, -0.03, 0.09)], [0.0085, 0.009, 0.0125], seg=10), YELLOW, "head", fuse=False, mirror=True)
    b.add("barbel", tube([H + (0.046, -0.044, -0.03), H + (0.055, -0.05, -0.044), H + (0.056, -0.052, -0.062)], [0.0085, 0.0095, 0.009], seg=10), YELLOW, "head", fuse=False, mirror=True)
    b.k.paint(lambda P: 0.55 * inside(P[:, 2] - H[2] + 0.034, 0.012) * (P[:, 1] < -0.25), PALE, on=["head", "snout", "cheek"])


def fermentoise(src, out):
    k = Kit(src, coat="skin")
    b = Bird(k)
    add_body(b)
    add_head(b)
    # a mild mouth, wide and nearly level, and two nostrils
    def lips(u, v):
        w = inside(np.abs(v - (-0.1 + 0.35 * np.cos(u * 4.2) * (1 - 0.2 * u * u))) - 0.17, 0.05) * (np.abs(u) < 0.94)
        return srgb(YELLOW) * (1 - w[:, None]) + srgb("#6E4420") * w[:, None]
    k.decal(H + (0, -0.09, -0.03), (0, -1, -0.05), (0.046, 0.0125), lips, eps=0.003, rings=24, segs=72)
    k.decal(H + (0.0115, -0.084, -0.002), unit(0.2, -1, 0.3), (0.0032, 0.0045), "#6E4420", eps=0.003, rings=3, segs=16, mirror=True)
    b.build(voxel=0.0068, smooth=4, band=0.008, wband=0.045)
    add_heap(b)
    b.build(voxel=0.008, smooth=1, band=0.008, name="heap")

    CK, CB = srgb(INK), srgb("#4A3024")
    def look(u, v):
        c = np.tile(CK, (len(u), 1))
        c[(np.hypot(u, v + 0.1) < 0.8) & (v < -0.32)] = CB
        c[np.hypot(u + 0.2, v - 0.34) < 0.27] = (1, 1, 1)
        c[np.hypot(u - 0.3, v + 0.3) < 0.12] = (1, 1, 1)
        return c
    n0 = unit(0.86, -0.75, 0.16); E = []
    for s in (1, -1):
        n = n0 * (s, 1, 1); E.append((steady(k, H + (0.048 * s, -0.04, 0.012), n, reach=0.0018), n))
    ROUND = [(math.cos(t), math.sin(t)) for t in np.linspace(0, 2 * math.pi, 28, endpoint=False)]
    k.eye_states(lambda state: lay_eyes(k, state, E, (0.0195, 0.021), ROUND, look, YELLOW, INK, rimwide=1.08, shut=1.1, line=0.17, rings=24, segs=72))
    k.export(out)


if __name__ == "__main__":
    fermentoise(*args())
