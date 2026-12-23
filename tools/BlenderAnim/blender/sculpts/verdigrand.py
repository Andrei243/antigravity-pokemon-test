# Verdigrand (No. 2879 of our own, grown from Copperajah) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/verdigrand.py -- <the export's Verdigrand.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/galar/2879-Verdigrand.jpg): Copperajah a hundred years on. The dark teal
# hide has weathered to verdigris in riveted plates, the orange of its copper left only where the edges wear; the great
# club of a trunk has become a long ringed one that ends in the bucket of an excavator, broad as its own shoulders and
# worn back to bright copper; the square white tusks are three pairs of long pale ones out of sheaths; and on its back, on
# a saddle of rock, stands a run of old castle wall in three steps.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, hull, slab, lathe, srgb, inside, unit, spline, frames, smoothstep, outward, sibling, args

g = sibling("glacirune"); Bird, ramp = g.Bird, g.ramp
cutout = sibling("totemsight").cutout
ex_ = sibling("excavabbit"); lit, solid = ex_.lit, ex_.solid
share = sibling("carillone").share
cap = sibling("excavarch").cap
steady, lay_eyes = sibling("tripluma").steady, sibling("pincerex").lay_eyes

GREEN = ("#2F5B49", "#467D67", "#6CA68C")                                 # shade, plate, light
DARK, SEAM = "#284F42", "#1D3B32"
COPPER = ("#7F4327", "#B66433", "#DA8D58")
STONE = ("#75664A", "#A08D67", "#C0AE87")
IVORY = ("#8C7E62", "#C4B694", "#DDD2B6")
INK = "#141B19"

HC, HR = np.array([0, -0.335, 0.572]), np.array([0.100, 0.098, 0.108])


# ==== the worn metal ===========================================================================================================
def noise(P, f=1.0, seed=0.0):
    """A slow uneven field over space, 0 to 1."""
    x, y, z = (np.asarray(P, float) * 34 * f).T; s = seed * 1.7
    a = np.sin(x + 1.3 * np.sin(y * 0.8 + s)) + np.sin(y * 1.1 + 1.5 * np.sin(z * 0.9 + s * 2)) + np.sin(z * 1.2 + 1.4 * np.sin(x * 0.7 - s)) + 0.6 * np.sin((x + y - z) * 1.9 + s)
    return 0.5 + a / 7.2


def patina(V, F, edge=0.0, seed=0.0, tones=GREEN, worn=COPPER, base=0.0):
    """Verdigris over copper: edge (0 to 1, each point's) is how far the metal is worn there."""
    C, W = lit(V, F, tones), lit(V, F, worn); m = smoothstep(0.56, 0.68, np.asarray(edge) * 0.62 + noise(V, 1.0, seed) * 0.55 + base)[:, None]
    return C * (1 - m) + W * m


def worn(V, line):
    """1 along a line of places, nought a little way off it."""
    L = np.asarray(line, float); d = np.sqrt(np.min(((V[:, None] - L[None]) ** 2).sum(2), axis=1)); return np.clip(1 - d / 0.030, 0, 1)


def metal(b, name, shape, bone, edge=None, seed=0.0, mirror=False, base=0.0, tones=GREEN, wear=COPPER):
    V, F = shape; b.add(name, (V, F), None, bone, tint=patina(V, F, 0.0 if edge is None else edge(V), seed, tones, wear, base), fuse=False, mirror=mirror, surface="metal")


def plate(b, name, at, O, lift, bone, seed=0.0, rivets=(), fine=0.022, thick=0.016, wear=None, mirror=True):
    """A plate cut to lie on the hide, worn along its edge (or along the part of it given), with rivets."""
    V, F = cutout(at, O, lift, thick, fine); q = np.array(O if wear is None else wear, float); n = np.linspace(0, 1, 7)[:-1]
    E = np.vstack([p + (r - p) * n[:, None] for p, r in zip(q, np.roll(q, -1, axis=0) if wear is None else q[1:])]); L = at(E[:, 0], E[:, 1], np.full(len(E), lift))
    metal(b, name, (V, F), bone, lambda P: worn(P, L), seed, mirror)
    if len(rivets):
        for i, p in enumerate(at(np.array([r[0] for r in rivets]), np.array([r[1] for r in rivets]), np.full(len(rivets), lift + 0.001))):
            b.add(f"{name}rv{i}", ell(p, (0.0072,) * 3, sub=1), DARK, bone, fuse=False, mirror=mirror, surface="metal")


class Hide:
    """Places on the fused body found by rays."""
    def __init__(self, tree):
        self.t = tree

    def of(self, ray, miss=0.35):
        def at(u, v, l):
            R = []
            for a, c, h in zip(np.ravel(u), np.ravel(v), np.ravel(np.broadcast_to(l, np.shape(u)))):
                o, d = ray(a, c); q = self.t.ray_cast(Vector(o), Vector(d)); R.append((np.array(q[0]) if q[0] is not None else o + d * miss) - d * h)
            return np.array(R)
        return at

    def side(self):
        return self.of(lambda y, z: (np.array([0.5, y, z]), np.array([-1.0, 0, 0])))

    def back(self):                                                       # u metres round from the spine, v along it
        def ray(u, v):
            a = u / 0.19; d = np.array([math.sin(a), 0, math.cos(a)]); return np.array([0, v, 0.44]) + d * 0.5, -d
        return self.of(ray, 0.29)

    def head(self):                                                       # u metres round from the front, v height
        def ray(u, v):
            a = u / 0.10; d = np.array([math.sin(a), -math.cos(a), 0]); return np.array([0, -0.33, v]) + d * 0.3, -d
        return self.of(ray, 0.2)


# ==== the body =================================================================================================================
def add_body(b):
    A = lambda n, c, r, bone="body", **kw: b.add(n, ell(c, r, **kw), GREEN[1], bone)
    A("barrel", (0, 0.040, 0.452), (0.183, 0.235, 0.208)); A("hump", (0, -0.090, 0.485), (0.160, 0.160, 0.172)); A("rump", (0, 0.185, 0.425), (0.170, 0.125, 0.180))
    A("chest", (0, -0.165, 0.420), (0.140, 0.100, 0.140)); A("neck", (0, -0.250, 0.560), (0.115, 0.110, 0.120), "head")
    for nm, y, z, bone in (("fore", -0.175, 0.430, "leg{s}"), ("hind", 0.208, 0.355, "hind{s}")):
        b.add(nm + "mass", ell((0.121, y, z), (0.096, 0.109, 0.155) if nm == "fore" else (0.094, 0.113, 0.127)), GREEN[1], "body", mirror=True)
        b.add(nm, tube([(0.132, y, 0.30), (0.138, y - 0.004, 0.20), (0.138, y, 0.06)], [0.072, 0.060, 0.064]), GREEN[1], bone, mirror=True)
        b.add(nm + "foot", ell((0.138, y - 0.012, 0.030), (0.078, 0.086, 0.0295)), GREEN[1], bone, mirror=True)
        b.add(nm + "sole", ell((0.138, y - 0.012, 0.012), (0.076, 0.084, 0.012)), GREEN[1], bone, mirror=True)
        for i, a in enumerate((-58, -20, 18, 56)):
            q = math.radians(a); V, F = ell((0.138 + 0.070 * math.sin(q), y - 0.012 - 0.077 * math.cos(q), 0.024), (0.0205, 0.0175, 0.0245), rot=(0, 0, a), sub=2)
            b.add(f"{nm}nail{i}", (V, F), None, bone, tint=lit(V, F, IVORY), fuse=False, mirror=True, surface="shell")


def add_legs(b):
    """Each leg in a stack of armour: a sleeve, a block of a knee with its hinge, a greave, all worn at their rims."""
    for nm, y, bone, top in (("fore", -0.175, "leg{s}", 0.338), ("hind", 0.208, "hind{s}", 0.300)):
        def sleeve(tag, z0, z1, r0, rm, r1, seed, x=0.137):
            h = z1 - z0; prof = [(0, 0.0), (r0 - 0.012, 0.0), (r0 + 0.004, 0.0), (r0 + 0.004, 0.010), (r0 - 0.002, 0.016), (rm, h * 0.35), (rm, h * 0.65), (r1 - 0.001, h - 0.013), (r1 + 0.004, h - 0.009), (r1 + 0.003, h), (0, h)]
            s = lathe((x, y - 0.002, z0), (0, 0, 1), prof, seg=26); metal(b, nm + tag, s, bone, lambda V: np.clip(1 - np.minimum(V[:, 2] - z0, z1 - V[:, 2]) / 0.022, 0, 1) * 0.47, seed, True)
        sleeve("greave", 0.052, 0.176, 0.078, 0.069, 0.076, 1.0 + y); sleeve("sleeve", 0.222, top, 0.074, 0.072, 0.080, 2.0 + y, 0.134)
        for tag, a, w in (("knee", 18, 0.050),):                                                   # the knee, turned a little outward
            q = math.radians(a); n = np.array([math.sin(q), -math.cos(q), 0]); s = np.array([math.cos(q), math.sin(q), 0]); c = np.array([0.138, y - 0.002, 0.200]) + n * 0.056; Q = []
            for u, z in ((-1, -0.55), (-1, 0.55), (-0.62, 1), (0.62, 1), (1, 0.55), (1, -0.55), (0.62, -1), (-0.62, -1)):
                Q += [c + s * u * w + (0, 0, z * 0.041) - n * 0.02, c + s * u * w * 0.8 + (0, 0, z * 0.033) + n * 0.021]
            rim = np.array(Q[0::2]); V, F = hull(Q); metal(b, nm + tag, (V, F), bone, lambda P, r=rim: np.clip(1 - np.min(np.linalg.norm(P[:, None] - r[None], axis=2), 1) / 0.02, 0, 1), 3.1, True)
        b.add(nm + "ring", lathe((0.138, y - 0.002, 0.180), (0, 0, 1), [(0, 0), (0.063, 0), (0.063, 0.040), (0, 0.040)], seg=22), DARK, bone, fuse=False, mirror=True, surface="metal")
        o = np.array([0.196, y + 0.012, 0.200]); metal(b, nm + "hinge", lathe(o, (1, 0.05, 0), [(0, -0.02), (0.027, -0.02), (0.027, 0.010), (0.021, 0.015), (0.012, 0.015), (0.011, 0.011), (0, 0.011)], seg=18), bone, None, 4.0, True)


def add_plates(b, hide):
    side = hide.side()
    # the great shells over shoulder and haunch, each on a ball of its own, a dark seam showing round it
    for nm, c, r, n, O, w, rv in (("shoulder", (0.122, -0.172, 0.430), (0.098, 0.112, 0.160), (0.86, -0.50, 0.02), [(-0.95, -0.95), (-1.02, -0.10), (-0.90, 0.75), (-0.50, 1.45), (0.0, 1.70), (0.52, 1.45), (0.92, 0.75), (1.02, -0.10), (0.98, -1.05), (0.50, -1.00), (0.0, -0.52), (-0.48, -0.92)], 8, [(0.80, 0.7), (0.86, 0.2), (0.86, -0.3), (0.82, -0.8), (-0.8, -0.65), (-0.86, -0.1)]),
                                  ("haunch", (0.120, 0.206, 0.355), (0.096, 0.116, 0.130), (0.96, 0.10, 0.02), [(-1.02, -0.70), (-1.00, 0.10), (-0.70, 0.85), (-0.10, 1.20), (0.50, 1.05), (0.95, 0.45), (1.05, -0.30), (1.00, -1.05), (0.30, -0.72), (-0.45, -1.00)], 7, [(0.84, 0.3), (0.88, -0.2), (0.84, -0.7), (-0.82, 0.1)])):
        at = cap(c, r, n); V, F = cutout(at, [(u * 1.06, v * 1.05 - 0.02) for u, v in O], 0.002, 0.030, 0.30); b.add(nm + "seam", (V, F), SEAM, "body", fuse=False, mirror=True, surface="metal")
        plate(b, nm, at, O, 0.011, "body", 0.3 + r[1] * 9, rv, fine=0.17, thick=0.022, wear=O[w:] + [O[0]])
    # the flank's plates, two and two
    for i, O in enumerate(([(-0.060, 0.535), (0.020, 0.545), (0.022, 0.420), (-0.060, 0.425)], [(0.030, 0.545), (0.108, 0.520), (0.110, 0.420), (0.030, 0.420)], [(-0.058, 0.415), (0.022, 0.412), (0.020, 0.300), (-0.050, 0.312)], [(0.030, 0.412), (0.108, 0.412), (0.112, 0.330), (0.108, 0.305), (0.030, 0.300)])):
        c = np.mean(O, 0); plate(b, f"flank{i}", side, O, 0.0075, "body", 2.0 + i * 1.3, [tuple(c + (np.array(p) - c) * 0.82) for p in O], wear=O[-2:] + O[:1] if i > 1 else O[1:3])
    # the breast, under the tusks
    front = hide.of(lambda x, z: (np.array([x, -0.8, z]), np.array([0, 1.0, 0])))


# ==== the head =================================================================================================================
TRUNK = [(0, -0.405, 0.560), (0, -0.432, 0.500), (0, -0.452, 0.420), (0, -0.462, 0.330), (0, -0.474, 0.255), (0, -0.502, 0.200), (0, -0.530, 0.172)]
TRAD = [0.060, 0.0615, 0.059, 0.054, 0.048, 0.044, 0.042]


def add_head(b):
    b.add("skull", ell(HC, HR), GREEN[1], "head"); b.add("dome", ell((0.042, -0.315, 0.632), (0.058, 0.078, 0.058)), GREEN[1], "head", mirror=True)
    b.add("cheek", ell((0.062, -0.360, 0.520), (0.046, 0.058, 0.060)), GREEN[1], "head", mirror=True); b.add("jaw", ell((0, -0.340, 0.465), (0.066, 0.066, 0.048)), GREEN[1], "head")
    b.add("trunkcore", tube(TRUNK, np.array(TRAD) * 0.86, seg=16), DARK, "head")


def add_trunk(b):
    """Eleven rings, each lapped over the one below it and worn at its lower rim."""
    P = spline(TRUNK, n=166); T, X, Y = frames(P, face=(0, -1, 0)); f = np.linspace(0, 1, 166); R = np.interp(f, np.linspace(0, 1, 7), TRAD); n = 11; a = np.linspace(0, 2 * math.pi, 24, endpoint=False)
    for i in range(n):
        lo, hi = int(4 + i * 14.2), int(4 + (i + 1) * 14.2 + 3); q = np.linspace(0, 1, 7); j = np.round(lo + (min(hi, 165) - lo) * q).astype(int); w = np.array([-0.012, 0.000, 0.0035, 0.0065, 0.009, 0.0105, -0.004])
        G = P[j][:, None] + (X[j][:, None] * np.cos(a)[None, :, None] + Y[j][:, None] * np.sin(a)[None, :, None]) * (R[j] + w)[:, None, None]; E = np.concatenate([np.repeat(np.clip((q - 0.45) / 0.5, 0, 1), 24), [0, 0]])
        metal(b, f"ring{i:02d}", solid(G), "head", lambda V, E=E: E * 0.52, 5 + i * 0.7)
        for s in (1, -1):
            u = P[j[4]] + (X[j[4]] * s * math.cos(0.55) + unit(0, -1, -0.3) * math.sin(0.55)) * (R[j[4]] + 0.010); b.add(f"ringrv{i}{s}", ell(u, (0.0062,) * 3, sub=1), DARK, "head", fuse=False, surface="metal")


SC, SW = np.array([0, -0.560, 0.110]), 0.150                              # the bucket's middle and half its width


def add_shovel(b):
    """An excavator's bucket, its round copper back to the front, open behind over a row of teeth."""
    A = np.radians(np.array([62, 84, 106, 128, 150, 172, 194, 216, 238, 256])); r = 0.098; prof = [(SC[1] + r * math.cos(t) * 0.92, SC[2] + r * math.sin(t)) for t in A]
    prof = [(-0.478, 0.196)] + prof + [(-0.520, 0.0135), (-0.452, 0.0120)]; L = spline([(0, y, z) for y, z in prof], n=44); T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); N = np.cross((1.0, 0, 0), T)
    if N[20] @ (L[20] - SC) < 0:
        N = -N
    xs = np.linspace(-SW, SW, 25); th = np.interp(np.linspace(0, 1, 44), [0, 0.1, 0.9, 1], [0.010, 0.017, 0.017, 0.007]); G = []
    for x in xs:
        o = np.array([x, 0, 0]); G.append(np.vstack([L + o, (L - N * th[:, None] + o)[::-1]]))
    V, F = solid(np.array(G)); e = np.clip((np.abs(V[:, 0]) - SW * 0.62) / (SW * 0.38), 0, 1)
    metal(b, "bucket", (V, F), "head", lambda P: 0.95 - 0.75 * e, 9.0, base=0.18)
    # raised straps over its back, in pairs
    for i, x in enumerate((-0.098, -0.070, 0.0, 0.070, 0.098)):
        w = 0.0065; s = np.arange(2, 40); O, I = L[s] + N[s] * 0.0075, L[s] - N[s] * 0.004
        V, F = solid(np.array([np.vstack([O + (x + q, 0, 0), (I + (x + q, 0, 0))[::-1]]) for q in (-w, w)])); metal(b, f"strap{i}", (V, F), "head", lambda P: np.full(len(P), 0.75), 9.3, base=0.18)
    # the green cheeks, their edges worn, and the bar across the top with its foot
    C = [(y, z) for y, z in prof[1:]] + [(-0.446, 0.0075), (-0.470, 0.090), (-0.480, 0.190)]
    for s in (1, -1):
        V, F = slab([(y + 0.56, z) for y, z in C], (s * SW, -0.56, 0), (0, 1, 0), (0, 0, 1), 0.017); rim = np.array([(s * SW, y, z) for y, z in C])
        big = []
        O = [(y, z) for y, z in C]; at = lambda u, v, l, s=s: np.stack([np.full(np.size(u), s * SW) + s * np.ravel(np.broadcast_to(l, np.shape(u))), np.ravel(u), np.ravel(v)], 1)
        V, F = cutout(at, O, 0.011, 0.020, 0.018); metal(b, f"cheekplate{s}", (V, F), "head", lambda P, r=rim: worn(P, r) * 1.05, 11.0 + s, base=0.02)
        for i, (y, z) in enumerate(((-0.500, 0.172), (-0.487, 0.110), (-0.478, 0.050))):
            b.add(f"cheekrv{s}{i}", ell((s * (SW + 0.012), y, z), (0.0070,) * 3, sub=1), DARK, "head", fuse=False, surface="metal")
    B = lambda c, h, d=(0, 0, 0): hull([np.array(c) + (sx * h[0], sy * h[1], sz * h[2]) for sx in (1, -1) for sy in (1, -1) for sz in (1, -1)])
    metal(b, "bar", B((0, -0.505, 0.199), (SW + 0.016, 0.026, 0.013)), "head", lambda V: np.clip((np.abs(V[:, 0]) - 0.14) * 30, 0, 1) * 0.8, 12.0, base=0.0)
    metal(b, "mount", hull([(sx * w, y, z) for sx in (1, -1) for w, y, z in ((0.074, -0.546, 0.206), (0.074, -0.478, 0.208), (0.050, -0.536, 0.236), (0.050, -0.484, 0.246))]), "head", None, 13.0)
    b.add("maw", ell((0, -0.545, 0.100), (SW - 0.012, 0.072, 0.082), sub=3), "#3A2A20", "head", fuse=False, surface="metal")
    for i, x in enumerate(np.linspace(-0.122, 0.122, 5)):
        V, F = hull([(x + sx * 0.022, -0.470, z) for sx in (1, -1) for z in (0.003, 0.021)] + [(x + sx * 0.0105, -0.412, z) for sx in (1, -1) for z in (0.003, 0.009)]); b.add(f"tooth{i}", (V, F), None, "head", tint=lit(V, F, COPPER), fuse=False, surface="metal")


def add_tusks(b):
    for nm, P, R in (("tuska", [(0.080, -0.412, 0.440), (0.092, -0.428, 0.372), (0.122, -0.470, 0.325), (0.160, -0.512, 0.330), (0.182, -0.528, 0.392)], [0.0265, 0.026, 0.0235, 0.0170, 0.0012]),
                     ("tuskb", [(0.104, -0.362, 0.440), (0.122, -0.372, 0.375), (0.134, -0.372, 0.315), (0.130, -0.360, 0.262)], [0.0205, 0.0195, 0.0145, 0.0012]),
                     ("tuskc", [(0.068, -0.372, 0.430), (0.076, -0.384, 0.330), (0.096, -0.424, 0.272), (0.126, -0.478, 0.256), (0.148, -0.522, 0.276)], [0.0240, 0.0240, 0.0215, 0.0155, 0.0012])):
        V, F = outward(tube(P, R, seg=12, per=6)); c = lit(V, F, IVORY) * (0.90 + 0.16 * (noise(V, 1.6, 3) > 0.5))[:, None]; b.add(nm, (V, F), None, "head", tint=np.clip(c, 0, 1), fuse=False, mirror=True, surface="shell")
    for nm, p, q, r in (("sheatha", (0.070, -0.392, 0.522), (0.083, -0.416, 0.424), 0.0370), ("sheathb", (0.094, -0.350, 0.515), (0.107, -0.364, 0.428), 0.0290)):
        p, q = np.array(p), np.array(q); d = q - p; h = np.linalg.norm(d); metal(b, nm, lathe(p, d / h, [(0, 0), (r * 0.80, 0), (r * 0.98, h * 0.3), (r * 0.94, h * 0.78), (r * 1.08, h * 0.82), (r * 1.08, h), (r * 0.7, h), (0, h * 0.95)], seg=20), "head",
                                                               lambda V, p=p, d=d, h=h: np.clip((((V - p) @ d) / h ** 2 - 0.74) * 5, 0, 1) * 0.95, 6.0, True)


def add_face(b, hide):
    H = hide.head(); st = dict(thick=0.016, fine=0.016)
    F_ = [(-0.044, 0.625), (0.044, 0.625), (0.056, 0.578), (0.040, 0.556), (-0.040, 0.556), (-0.056, 0.578)]
    plate(b, "forehead", H, F_, 0.012, "head", 0.8, [(-0.036, 0.614), (0.036, 0.614), (0.044, 0.584), (-0.044, 0.584)], mirror=False, **st)
    K = [(0.084, 0.512), (0.120, 0.532), (0.150, 0.560), (0.160, 0.525), (0.140, 0.485), (0.100, 0.476)]
    plate(b, "cheekbone", H, K, 0.012, "head", 1.7, [(0.142, 0.538), (0.128, 0.495)], wear=K[2:5], **st)
    # the brows: two heavy bars down toward the trunk, over the eyes
    for s in (1, -1):
        i, o = H([s * 0.034], [0.578], 0.006)[0], H([s * 0.128], [0.626], 0.010)[0]; d = unit(*(o - i)); n = unit(0.55 * s, -0.83, 0.10); n = unit(*(n - d * (n @ d))); y = np.cross(n, d) * s; y = y * np.sign(y[2]); Q = []
        for t, w in ((-0.004, 0.0180), (np.linalg.norm(o - i), 0.0235)):
            for u, v in ((-1, -0.7), (-1, 0.55), (-0.45, 1), (0.45, 1), (1, 0.55), (1, -0.7)):
                Q.append(i + d * t + y * u * w + n * v * 0.019)
        V, F = hull(Q); metal(b, f"brow{s}", (V, F), "head", lambda P, i=i, o=o: np.clip(1 - np.minimum(np.linalg.norm(P - i, axis=1), np.linalg.norm(P - o, axis=1)) / 0.03, 0, 1) * 0.45, 7.0)
        for t in (0.16, 0.86):
            b.add(f"browrv{s}{t}", ell(i + (o - i) * t + n * 0.0195, (0.0065,) * 3, sub=1), DARK, "head", fuse=False, surface="metal")


def add_ears(b):
    O = np.array([0.088, -0.292, 0.632]); ex, ez = unit(0.88, 0.46, -0.02), unit(0.02, 0.03, 1.0)
    out = [(-0.012, 0.028), (0.060, 0.034), (0.092, 0.014), (0.112, -0.040), (0.100, -0.062), (0.104, -0.082), (0.084, -0.090), (0.082, -0.112), (0.062, -0.118), (0.046, -0.156), (0.026, -0.128), (0.010, -0.080), (-0.008, -0.050)]
    n = np.cross(ex, ez); at = lambda u, v, l: O + np.ravel(u)[:, None] * ex + np.ravel(v)[:, None] * ez + n * np.ravel(np.broadcast_to(l, np.shape(u)))[:, None]
    L = at(np.array([p[0] for p in out[3:10]]), np.array([p[1] for p in out[3:10]]), 0.0); E = spline(L, n=40)
    V, F = cutout(at, out, 0.011, 0.022, 0.014); d = np.min(np.linalg.norm(V[:, None] - E[None], axis=2), 1); C = patina(V, F, np.clip(1 - d / 0.042, 0, 1) * 1.05, 2.2, tones=("#274F41", "#3A6D59", "#558F78"))
    b.add("ear", (V, F), None, "ear{s}", tint=C, fuse=False, mirror=True, surface="metal")
    P = at(np.array([-0.014, 0.030, 0.066, 0.094, 0.110]), np.array([0.024, 0.036, 0.034, 0.014, -0.034]), 0.0); metal(b, "earrim", outward(tube(P, [0.014, 0.0165, 0.0165, 0.015, 0.009], seg=10, per=4)), "ear{s}", None, 1.0, True)
    b.add("earroot", ell((0.092, -0.286, 0.612), (0.026, 0.034, 0.058)), GREEN[1], "head", mirror=True)


# ==== the old wall on its back ==================================================================================================
def stone(b, name, shape, seed=0.0, tones=STONE, bone="body"):
    V, F = shape; b.add(name, (V, F), None, bone, tint=np.clip(lit(V, F, tones, (0.25, -0.35, 0.9)) * (0.88 + 0.22 * noise(V, 0.9, seed))[:, None], 0, 1), fuse=False, surface="shell")


def tower(b, tag, y0, y1, w, z0, z1, seed):
    """One step of the wall: a box that leans in as it rises, open at the top inside broken battlements, green plates on its sides."""
    c, h, t = (y0 + y1) / 2, (y1 - y0) / 2, 0.017; g_ = 0.90
    q = lambda x, y, z: np.array([x * (1 - (1 - g_) * (z - z0) / (z1 - z0)), c + (y - c) * (1 - 0.06 * (z - z0) / (z1 - z0)), z])
    box = lambda x0, x1, a0, a1, b0, b1: hull([q(x, y, z) for x in (x0, x1) for y in (a0, a1) for z in (b0, b1)], merge=1)
    stone(b, tag + "core", box(-w, w, y0, y1, z0, z1 - 0.030), seed)
    b.add(tag + "floor", box(-w + t, w - t, y0 + t, y1 - t, z1 - 0.034, z1 - 0.026), "#544A36", "body", fuse=False, surface="shell")
    for i, (x0, x1, a0, a1) in enumerate(((-w, w, y0, y0 + t), (-w, w, y1 - t, y1), (-w, -w + t, y0, y1), (w - t, w, y0, y1))):
        stone(b, f"{tag}wall{i}", box(x0 * 1.03, x1 * 1.03, a0 - 0.002, a1 + 0.002, z1 - 0.036, z1 - 0.004), seed + i)
    rs = np.random.RandomState(int(seed * 10)); m = 0.021                                          # merlons, none quite like its neighbour
    for i, (x, y) in enumerate([(-w + m, y0), (0, y0), (w - m, y0), (-w + m, y1 - t), (0, y1 - t), (w - m, y1 - t)]):
        k = 0.030 * rs.uniform(0.75, 1.2); stone(b, f"{tag}merlon{i}", box((x - m) * 1.02, (x + m) * 1.02, y - 0.002, y + t + 0.002, z1 - 0.010, z1 + k), seed + 3 + i)
    if h > 0.045:
        for s in (1, -1):
            stone(b, f"{tag}side{s}", box(s * w * 1.02 - (t if s > 0 else 0), s * w * 1.02 + (0 if s > 0 else t), c - m * 0.8, c + m * 0.8, z1 - 0.010, z1 + 0.022), seed + 9 + s)
    for s in (1, -1):                                                                               # the green plates
        V, F = hull([q(s * (w + d), y, z) for d in (-0.004, 0.0085) for y in (y0 + 0.008, y1 - 0.004) for z in (z0 + 0.01, z1 - 0.042)], merge=1); metal(b, f"{tag}green{s}", (V, F), "body", None, seed + 1)
        for y in (y0 + 0.018, y1 - 0.014):
            for z in (z1 - 0.052, z0 + 0.055):
                b.add(f"{tag}rv{s}{y:.3f}{z:.3f}", ell(q(s * (w + 0.0095), y, z), (0.0062,) * 3, sub=1), DARK, "body", fuse=False, surface="metal")


def add_ridge(b, hide):
    back = hide.back()
    half = [(0.0, -0.228), (0.055, -0.222), (0.105, -0.180), (0.128, -0.128), (0.158, -0.095), (0.178, -0.040), (0.166, 0.010), (0.190, 0.060), (0.186, 0.110), (0.206, 0.160), (0.190, 0.215), (0.140, 0.245), (0.080, 0.262), (0.0, 0.262)]
    R = lambda k, dv=0.0: [(u * k, v * k ** 0.3 + dv) for u, v in half] + [(-u * k, v * k ** 0.3 + dv) for u, v in half[-2:0:-1]]
    V, F = cutout(back, R(1.0), 0.013, 0.026, 0.034); stone(b, "saddle", (V, F), 1.0)
    V, F = cutout(back, R(0.84), 0.025, 0.020, 0.036); stone(b, "ledge", (V, F), 2.0, ("#7F6F51", "#AC9A74", "#CBBA94"))
    # a roll of rock along the saddle's edge
    L = np.array(half[0:-1] + [half[-1]]); L = np.vstack([L, (L * (-1, 1))[-2:0:-1]]); P = back(L[:, 0], L[:, 1], np.full(len(L), 0.008)); from sculptkit import loop
    stone(b, "roll", loop(P, [0.0165 + 0.004 * math.sin(i * 2.1) for i in range(len(P))], seg=9, per=4), 3.0, ("#6E5F43", "#94815B", "#B5A27A"))
    V, F = hull([(sx * w, y, z) for sx in (1, -1) for w, y, z in ((0.093, -0.168, 0.610), (0.082, -0.140, 0.742), (0.093, -0.040, 0.610), (0.082, -0.030, 0.742))]); metal(b, "prow", (V, F), "body", None, 4.4)
    tower(b, "keep", -0.142, -0.036, 0.084, 0.60, 0.778, 1.1); tower(b, "ward", -0.040, 0.072, 0.100, 0.56, 0.722, 2.3); tower(b, "gate", 0.068, 0.186, 0.110, 0.50, 0.664, 3.4)


def add_tail(b):
    P = [(0, 0.285, 0.500), (0.020, 0.322, 0.455), (0.042, 0.338, 0.385), (0.056, 0.338, 0.325)]; V, F = outward(tube(P, [0.030, 0.022, 0.0175, 0.0165], seg=12, per=5)); b.add("tail", (V, F), None, "tail", tint=lit(V, F, GREEN), fuse=False, surface="metal")
    o = np.array(P[-1]); V, F = hull([o + v for v in ((0.018, 0, 0.004), (-0.018, 0, 0.004), (0, 0.016, 0.004), (0, -0.016, 0.004), (0.034, 0, -0.030), (-0.026, 0, -0.030), (0.004, 0.022, -0.030), (0.004, -0.022, -0.030), (0.012, 0.0, -0.088))]); metal(b, "tuft", (V, F), "tail", lambda V: np.clip((0.27 - V[:, 2]) * 30, 0, 1) * 0.8, 1.0)


EYE = [(-1.0, -0.50), (-0.4, -0.12), (0.25, 0.26), (0.85, 0.58), (1.0, 0.25), (0.85, -0.45), (0.3, -0.86), (-0.35, -0.95), (-0.85, -0.82)]


def look(u, v):
    C = np.tile(srgb("#ECE6D4"), (len(u), 1)); r = np.hypot((u + 0.02) / 0.46, (v + 0.20) / 0.62); C[r < 1] = srgb("#6B5A34"); C[r < 0.62] = srgb(INK); C[np.hypot((u + 0.18) / 0.13, (v - 0.02) / 0.16) < 1] = (1, 1, 1)
    return C


def verdigrand(src, out):
    k = Kit(src, coat="metal"); b = Bird(k)
    add_body(b); hide = Hide(b.skin(0.0105))
    add_plates(b, hide); add_ridge(b, hide); add_legs(b); add_tail(b)
    add_head(b); hd = Hide(b.skin(0.0100)); add_face(b, hd); add_trunk(b); add_shovel(b); add_tusks(b); add_ears(b)
    b.paint(lambda P: inside(P[:, 2] - 0.318, 0.02) * inside(np.abs(P[:, 0]) - 0.11, 0.01), DARK, on=["barrel", "chest"])
    parts = [p for p in k.parts if not p["fuse"]]
    low = lambda V: 1 - 0.80 * smoothstep(0.52, 0.20, V[:, 2])                                      # the trunk's end hangs from the head and hardly follows its nod
    def weigh(P, W, bi):
        m = (P[:, 1] < -0.415) & (P[:, 2] < 0.52); h = W[:, bi["head"]].copy(); s = np.where(m, low(P), 1.0); W[:, bi["head"]] = h * s; W[:, bi["body"]] += h * (1 - s); return W
    k.weigh = weigh
    ob = b.build(voxel=0.0125, smooth=4, band=0.006, wband=0.045)
    share(b, ob, parts, ("ring0", "ring1", "ringrv"), {"head": low, "body": lambda V: 1 - low(V)})
    share(b, ob, parts, ("bucket", "strap", "cheekplate", "cheekrv", "bar", "mount", "maw", "tooth"), {"head": lambda V: np.full(len(V), 0.2), "body": lambda V: np.full(len(V), 0.8)})
    share(b, ob, parts, ("earR", "earrimR"), {"earR": lambda V: np.full(len(V), 0.4), "head": lambda V: np.full(len(V), 0.6)})
    share(b, ob, parts, ("earL", "earrimL"), {"earL": lambda V: np.full(len(V), 0.4), "head": lambda V: np.full(len(V), 0.6)})
    n = unit(0.62, -0.78, 0.02); p = Hide(hd.t).of(lambda x, z: (np.array([x, -0.8, z]), np.array([0, 1.0, 0])))([0.0690], [0.5555], 0.0)[0]
    E = [(steady(k, p * (s, 1, 1), n * (s, 1, 1), reach=0.0028), n * (s, 1, 1)) for s in (1, -1)]
    k.eye_states(lambda state: lay_eyes(k, state, E, (0.0350, 0.0255), EYE, look, GREEN[1], INK, rimwide=1.22, shut=1.0, line=0.22, rings=20, segs=60))
    k.export(out)


if __name__ == "__main__":
    verdigrand(*args())
