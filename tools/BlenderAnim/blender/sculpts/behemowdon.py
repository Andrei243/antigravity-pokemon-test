# Behemowdon (No. 2450 of our own, grown from Hippowdon) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/behemowdon.py -- <the export's Behemowdon.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/sinnoh/2450-Behemowdon.jpg) and its three views: Hippowdon grown to a
# behemoth, the male. The new thing is its back of sandstone: great split slabs that lie over one another like shingles
# from the nape to the rump, the largest standing up over the shoulders, and splinters of the same stone on brow, cheeks
# and tail. The hide has gone from yellow to a dark earth brown; the vents of the back have moved down on the flanks,
# where sand runs out of them; the jaw hangs open round two great tusks, the eyes are small and tan under a stone brow.
# Joints: body (0, 0.064, 0.333), tail (0, 0.403, 0.312), head (0, -0.233, 0.416), jaw (0, -0.212, 0.374),
# leg (0.18, -0.127, 0.229), hind (0.18, 0.254, 0.229).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, loop, srgb, inside, smoothstep, unit, boxy, spline, outward, sibling, args

g_ = sibling("glacirune")
Bird, ramp = g_.Bird, g_.ramp
surface_of = sibling("kirinine").surface_of
lick = sibling("kirinine").lick
cutout = sibling("totemsight").cutout
steady = sibling("tripluma").steady
lay_eyes = sibling("pincerex").lay_eyes
normals = sibling("atlascross").normals
Hide = sibling("siegephant").Hide
build_worn = sibling("scimitail").build_worn
cast = sibling("volcamel_first").cast

HIDE, SHADE, BELLY, RIM, PORE = "#55483A", "#40342B", "#574032", "#6A5B4A", "#1D1712"
ROCK, ROCK_LT, ROCK_DK, RUST = "#A27B45", "#C39F64", "#684624", "#A5672F"
SAND, SAND2 = "#D6B473", "#BD965A"
LIP, GUM, THROAT, TOOTH, TOOTH2, NAIL = "#93695E", "#8A4C49", "#3A2220", "#D9CBA8", "#AF9E7C", "#B3A384"
TAN, INK = "#F0C05C", "#120E0B"
VOXEL, SMOOTH = 0.0079, 4


def add_body(k):
    k.add("barrel", ell((0, 0.075, 0.345), (0.248, 0.295, 0.178)), HIDE, "body")
    k.add("shoulders", ell((0, -0.12, 0.365), (0.222, 0.17, 0.18)), HIDE, "body")
    k.add("rump", ell((0, 0.235, 0.345), (0.222, 0.142, 0.17)), HIDE, "body")
    k.add("neck", ell((0, -0.235, 0.372), (0.178, 0.13, 0.158)), HIDE, "head")
    k.add("tail", tube([(0, 0.33, 0.4), (0.02, 0.4, 0.365), (0.05, 0.455, 0.305), (0.068, 0.482, 0.255)], [0.06, 0.047, 0.04, 0.018], seg=18), HIDE, "tail")
    for nm, bone, x, y, top, back in (("leg", "leg{s}", 0.17, -0.128, 0.34, 0), ("hind", "hind{s}", 0.168, 0.248, 0.32, 1)):
        k.add(nm + "top", ell((x * 0.94, y, top - 0.03), (0.098, 0.112, 0.128)), HIDE, bone, mirror=True)
        k.add(nm, tube([(x, y - 0.004, 0.25), (x + 0.012, y + 0.02 * back - 0.012 * (1 - back), 0.17), (x + 0.012, y + 0.022 * back - 0.002, 0.095), (x + 0.012, y - 0.004, 0.082)], [0.094, 0.08, 0.072, 0.077], seg=22), HIDE, bone, mirror=True)
        k.add(nm + "foot", ell((x + 0.014, y - 0.018, 0.042), (0.085, 0.09, 0.043)), HIDE, bone, mirror=True)
        # a roll of hide over the foot
        k.add(nm + "roll", loop([(x + 0.012 + 0.071 * math.sin(a), y - 0.002 - 0.072 * math.cos(a), 0.1 - 0.008 * math.cos(a)) for a in np.linspace(0, 2 * math.pi, 14, endpoint=False)], 0.0125, seg=10, per=3), HIDE, bone, mirror=True)
        for i, (a, r) in enumerate(((-42, 0.026), (-4, 0.03), (36, 0.027))):
            q = math.radians(a); d = np.array([math.sin(q), -math.cos(q), 0]); c = np.array([x + 0.014, y - 0.018, 0.0]) + d * (0.074, 0.08, 0)
            V, F = ell((0, 0, 0), (r, r * 0.82, r * 1.12), sub=3)
            s = np.array([-d[1], d[0], 0]); V = V @ np.stack([s, d, (0, 0, 1.0)]) + c + (0, 0, 0.029)
            k.add(f"{nm}nail{i}", outward((np.where((V[:, 2] < 0.002)[:, None], V * (1, 1, 0) + (0, 0, 0.002), V), F)), NAIL, bone, fuse=False, mirror=True, surface="shell")
    k.paint(lambda P: 0.85 * inside(P[:, 2] - 0.245 - 0.03 * np.cos(P[:, 1] * 9), 0.05), BELLY, on=["barrel", "shoulders", "rump"])
    k.paint(lambda P: 0.7 * (1 - smoothstep(0.03, 0.12, P[:, 2])), SHADE, on=["leg", "hind"])


def add_head(b):
    k = b.k
    k.add("skull", ell((0, -0.318, 0.425), (0.152, 0.138, 0.128)), HIDE, "head")
    k.add("jowl", ell((0.088, -0.3, 0.335), (0.082, 0.115, 0.105)), HIDE, "head", mirror=True)
    k.add("bridge", tube([(0, -0.35, 0.46), (0, -0.425, 0.415), (0, -0.475, 0.378)], [0.108, 0.1, 0.092], seg=20), HIDE, "head")
    k.add("muzzle", ell((0, -0.462, 0.352), (0.152, 0.092, 0.074), deform=boxy(2.5)), HIDE, "head")
    k.add("chops", ell((0.082, -0.468, 0.33), (0.072, 0.082, 0.062)), HIDE, "head", mirror=True)
    # the mouth: its dark back, and the jaw hung open under it
    k.add("gape", ell((0, -0.4, 0.272), (0.128, 0.115, 0.045)), THROAT, "head")
    k.add("jaw", ell((0, -0.395, 0.215), (0.152, 0.138, 0.043), deform=boxy(2.4)), HIDE, "jaw")
    k.add("jawroot", ell((0, -0.285, 0.265), (0.14, 0.09, 0.075)), HIDE, "jaw")
    k.paint(lambda P: inside(np.abs(P[:, 2] - 0.266) - 0.032, 0.004) * inside(P[:, 1] + 0.345, 0.006) * inside(np.hypot(P[:, 0] / 0.134, (P[:, 1] + 0.385) / 0.128) - 1, 0.03), THROAT, on=["gape", "jaw", "muzzle", "chops", "jawroot"])
    rim = lambda a: np.array([0.143 * np.sign(math.sin(a)) * abs(math.sin(a)) ** 0.8, -0.385 - 0.132 * np.sign(math.cos(a)) * abs(math.cos(a)) ** 0.8, 0.25])
    A = np.radians(np.linspace(-104, 104, 25)); L = np.array([rim(a) for a in A])
    L[:, 2] += 0.05 * np.clip((np.abs(np.degrees(A)) - 62) / 42, 0, 1) ** 1.4                                    # up into the corners of the mouth
    k.add("lip", outward(tube(L, np.interp(np.linspace(0, 1, 25), [0, 0.12, 0.88, 1], [0.012, 0.0205, 0.0205, 0.012]), seg=12, per=2)), LIP, "jaw", fuse=False, surface="skin")
    k.add("tongue", outward(ell((0, -0.425, 0.247), (0.098, 0.075, 0.02), sub=3)), GUM, "jaw", fuse=False, surface="skin")
    # two great tusks out of the corners of the jaw, two lesser ones and a row of blunt teeth between; four above
    def tooth(name, p, d, Ln, r, bone, hook=(0, 0, 0), mirror=True):
        p, d = np.array(p, float), unit(*d); h = np.array(hook, float)
        P = [p, p + d * Ln * 0.35 + h * 0.15, p + d * Ln * 0.72 + h * 0.6, p + d * Ln + h]
        V, F = lick(P, [r, r * 1.02, r * 0.66, r * 0.16], (0, 1, 0), 0.9)
        t = np.clip((V - p) @ d / Ln, 0, 1); b.add(name, (V, F), None, bone, tint=ramp(t, [(0, TOOTH2), (0.35, TOOTH), (1, "#E9DFC4")]), fuse=False, mirror=mirror, surface="shell")
    tooth("tusk", (0.128, -0.452, 0.243), (0.2, -0.28, 1), 0.142, 0.0315, "jaw", hook=(-0.012, 0.012, 0))
    tooth("fang", (0.072, -0.504, 0.25), (0.05, -0.22, 1), 0.058, 0.0185, "jaw")
    tooth("chip", (0.026, -0.51, 0.25), (0, -0.2, 1), 0.04, 0.0185, "jaw")
    tooth("upper", (0.108, -0.432, 0.292), (0.1, -0.1, -1), 0.04, 0.017, "head")
    for p in k.parts:                                                                                           # the jaw hangs a little lower than written
        if p["bone"] == "jaw" and p["name"] != "jawroot":
            p["V"] = p["V"] - np.outer(0.02 * smoothstep(0.24, 0.42, -p["V"][:, 1]), (0, 0, 1.0))
    # nostrils on low mounds, looking up and out
    k.add("nostril", ell((0.07, -0.51, 0.402), (0.036, 0.034, 0.026)), HIDE, "head", mirror=True)
    for s in (1, -1):
        k.decal((0.077 * s, -0.524, 0.418), unit(0.42 * s, -0.62, 0.72), (0.0135, 0.0185), "#211913", up=(0.5 * s, 0.4, 1), eps=0.003, rings=8, segs=40)
    # small round ears, cupped forward
    k.add("ear", ell((0.132, -0.262, 0.54), (0.032, 0.022, 0.04), rot=(0, 24, 0)), HIDE, "head", mirror=True)
    for s in (1, -1):
        k.decal((0.136 * s, -0.283, 0.543), unit(0.25 * s, -1, 0.05), (0.0175, 0.025), SHADE, up=(0.42 * s, 0, 1), eps=0.003, rings=8, segs=36)
    k.paint(lambda P: 0.6 * inside(np.abs(P[:, 1] + 0.223 - 0.25 * (0.4 - P[:, 2]) * (P[:, 2] < 0.4)) - 0.006, 0.008) * (P[:, 2] < 0.47), SHADE, on=["neck", "jowl", "shoulders"])


def slab(b, name, c, d, n, L, w, t, seed, bone="body", mirror=False, layers=2, rust=0.0):
    """A split of sandstone: a broad flake from its root at c along d, its worn face toward n, in beds one on another, each a
    little shorter; every face its own tone by the light from overhead, the broken edges rusty."""
    rs = np.random.RandomState(seed); d = unit(*d); n = np.array(n, float); n = unit(*(n - d * (n @ d))); x = np.cross(d, n)
    O = [(-0.44, 0.0), (0.44, 0.02), (0.55, 0.32), (0.5, 0.64), (0.3, 0.9), (0.02, 1.0), (-0.27, 0.93), (-0.5, 0.68), (-0.55, 0.3)]
    O = [(a * rs.uniform(0.86, 1.12), q * rs.uniform(0.92, 1.06)) for a, q in O]
    for l in range(layers):
        f = 1 - 0.2 * l; ox, oy = (rs.uniform(-0.05, 0.05), rs.uniform(-0.02, 0.05)) if l else (0, 0); h0, h1 = t * (0.62 * l - 0.5), t * (0.62 * l + (0.5 if l == 0 else 0.22))
        P = []
        for a, q in O:
            a, q = a * f + ox, q * (f if l else 1) + oy
            P += [c + x * a * w * 0.86 + d * q * L * 0.95 + n * h0, c + x * a * w + d * q * L + n * (h0 * 0.45 + h1 * 0.55), c + x * a * w * 0.9 + d * (0.03 + q * 0.94) * L + n * h1 * rs.uniform(0.85, 1.12)]
        V, F = hull(np.array(P), merge=9)
        N = normals(V, F); up = N[:, 2] * 0.8 - N[:, 1] * 0.32 + N[:, 0] * 0.1; g = N @ n
        C = ramp(np.clip(0.5 + 0.55 * up, 0, 1), [(0.0, ROCK_DK), (0.5, ROCK), (0.95, ROCK_LT)])
        edge = (np.clip(1 - np.abs(g) * 1.4, 0, 1) * (0.55 + rust))[:, None]; C = C * (1 - edge) + srgb(RUST) * edge * np.clip(0.75 + 0.35 * up, 0.5, 1.1)[:, None]
        b.add(f"{name}bed{l}", (V, F), None, bone, tint=np.clip(C * (1 + 0.05 * rs.uniform(-1, 1)), 0, 1), fuse=False, mirror=mirror, surface="shell")


def add_plates(b, tree):
    """The back: from the rump forward, each row lying on the one behind it."""
    def on(x, y):                                                                                              # the hide under a place, from above
        p, n = cast(tree, (x, y, 1.0), (0, 0, -1)); return p, n
    # down the middle
    for i, (y, L, w, t, lift, rise) in enumerate(((0.3, 0.13, 0.2, 0.045, -0.35, 0.0), (0.2, 0.17, 0.2, 0.052, 0.12, 0.012), (0.09, 0.21, 0.21, 0.06, 0.3, 0.03), (-0.055, 0.285, 0.235, 0.078, 0.55, 0.05), (-0.17, 0.17, 0.2, 0.066, 0.42, 0.028))):
        p, n = on(0, y); slab(b, f"spine{i}", p + (0.012 * (-1) ** i, 0, rise), (0.05 * (-1) ** i, 1, lift), (0.0, -lift, 1), L, w, t, 20 + i, layers=3 if i == 3 else 2)
    # a row either side of it, and one lower down the flank, no two alike
    for r, (row, tilt) in enumerate((((( 0.105, 0.29, 0.135, 0.135), (0.112, 0.19, 0.16, 0.15), (0.118, 0.085, 0.18, 0.155), (0.118, -0.03, 0.2, 0.165), (0.108, -0.145, 0.18, 0.165)), 0.3),
                                     (((0.165, 0.262, 0.125, 0.105), (0.176, 0.165, 0.14, 0.11), (0.18, 0.06, 0.145, 0.11), (0.174, -0.05, 0.16, 0.12)), 0.26))):
        for i, (x, y, L, w) in enumerate(row):
            for s in (1, -1):
                p, n = on(x * s, y); sd = 40 + 20 * r + 2 * i + (s > 0); rs = np.random.RandomState(sd)
                along = unit(*np.cross(n, (1.0, 0, 0)));  along = along if along[1] > 0 else -along
                d = along + n * (tilt + rs.uniform(-0.05, 0.1)) + np.array([s * 0.16, 0, 0])
                slab(b, f"row{r}{i}{'R' if s > 0 else 'L'}", p + n * 0.012, d, n, L * rs.uniform(0.92, 1.12), w, 0.046 + 0.01 * (i > 1), sd)
    # the collar behind the head: two broad blocks a side, hanging down over the neck
    for s in (1, -1):
        for i, (x, y, d, L, w) in enumerate(((0.085, -0.232, (0.75, 0.34, -0.05), 0.15, 0.14), (0.172, -0.2, (0.32, 0.3, -0.9), 0.15, 0.13))):
            p, n = on(x * s, y); m = np.array([s, 1, 1.0])
            slab(b, f"collar{i}{'R' if s > 0 else 'L'}", p + n * (0.022 - 0.004 * i), np.array(d) * m, n + np.array([0.2 * s, -0.3, 0.1]), L, w, 0.058, 80 + 3 * i + (s > 0), rust=0.1)


def add_chips(b, tree):
    """Splinters of the same stone in the hide of the head, the flanks and the tail."""
    def chip(name, o, d, w, h, t, seed, bone, up=(0, 0, 1), mirror=True):
        p, n = cast(tree, o, d); rs = np.random.RandomState(seed); u = np.array(up, float); u = unit(*(u - n * (u @ n))); x = np.cross(u, n); P = []
        for a in np.linspace(0, 2 * math.pi, 7, endpoint=False):
            r = rs.uniform(0.86, 1.12)
            for g, z in ((1.0, -0.8), (1.0, 0.35), (0.66, 1.0)):
                P.append(p + x * math.cos(a) * w * r * g + u * math.sin(a) * h * r * g + n * t * z)
        V, F = hull(np.array(P), merge=8); N = normals(V, F); C = ramp(np.clip(0.55 + 0.5 * (N[:, 2] * 0.75 - N[:, 1] * 0.35), 0, 1), [(0, ROCK_DK), (0.5, ROCK), (1, ROCK_LT)])
        b.add(name, (V, F), None, bone, tint=C, fuse=False, mirror=mirror, surface="shell")
    side = lambda y, z: ((0.6, y, z), (-1, 0, 0)); front = lambda x, z: ((x, -1.0, z), (0, 1, 0)); above = lambda x, y: ((x, y, 1.0), (0, 0, -1))
    # the brow, two stones on a slope down to the nose, and over it on the skull
    face = lambda x, y, z: (np.array([0, -0.29, 0.42]) + unit(x, y, z) * 0.5, -unit(x, y, z))
    chip("brow0", *face(0.4, -0.72, 0.5), 0.036, 0.017, 0.02, 1, "head", up=(0.62, 0.0, 1)); chip("brow1", *face(0.76, -0.5, 0.56), 0.036, 0.0195, 0.021, 2, "head", up=(0.45, 0, 1))
    chip("crown0", *above(0.045, -0.31), 0.034, 0.019, 0.014, 3, "head", up=(0.3, 1, 0)); chip("crown1", *above(-0.03, -0.365), 0.03, 0.017, 0.013, 4, "head", up=(-0.2, 1, 0), mirror=False)
    chip("cheek0", *side(-0.292, 0.452), 0.017, 0.034, 0.013, 5, "head", up=(0, -0.55, 1)); chip("cheek1", *side(-0.322, 0.405), 0.0175, 0.022, 0.012, 6, "head", up=(0, -0.7, 1))
    chip("cheek2", *side(-0.268, 0.318), 0.017, 0.039, 0.013, 7, "head", up=(0, -0.25, 1)); chip("cheek3", *side(-0.385, 0.41), 0.0105, 0.015, 0.01, 8, "head", up=(0, -0.5, 1)); chip("cheek4", *side(-0.312, 0.345), 0.0075, 0.011, 0.008, 9, "head")
    chip("flank0", *side(0.262, 0.452), 0.019, 0.028, 0.012, 10, "body", up=(0, -0.4, 1)); chip("flank1", *side(-0.172, 0.425), 0.009, 0.015, 0.009, 11, "body")
    for i, (y, w, h, o) in enumerate(((0.395, 0.022, 0.025, (0, 0, 1)), (0.43, 0.024, 0.025, (0.5, 0.2, 1)), (0.462, 0.017, 0.022, (0.3, 0.6, 0.8)))):
        c = np.array([0.02 + 0.8 * (y - 0.4), y, 0.365 - 1.15 * (y - 0.4)])
        for j, q in enumerate(((o[0] + 0.7, o[1], o[2]), (o[0] - 0.8, o[1] + 0.2, o[2]))):
            chip(f"tail{i}{j}", c + unit(*q) * 0.2, -unit(*q), w, h, 0.012, 30 + 3 * i + j, "tail", up=(0.3, 1, -0.9), mirror=False)


# the vents of the flank: place (y, z), half sizes, how long the sand runs, its bone
PORES = [(0.088, 0.358, 0.04, 0.043, 0.12), (-0.008, 0.378, 0.024, 0.027, 0.09), (-0.094, 0.36, 0.023, 0.029, 0.1), (-0.168, 0.3, 0.018, 0.028, 0.09), (0.288, 0.315, 0.021, 0.031, 0.11), (0.166, 0.29, 0.013, 0.019, 0.05), (0.03, 0.296, 0.0115, 0.015, 0.045)]


def add_pores(k):
    """Ringed mouths standing a little out of the hide, dark within."""
    tree = surface_of(k, VOXEL, SMOOTH); at = Hide(tree).side()
    for i, (y, z, w, h, run) in enumerate(PORES):
        q = np.linspace(0, 2 * math.pi, 16, endpoint=False); r = 1.12 + 0.08 * np.sin(3 * q + i)
        L = at(y + np.cos(q) * w * r, z + np.sin(q) * h * r, np.full(16, 0.0015))
        k.add(f"ring{i}", loop(L, 0.0065 + 0.13 * w, seg=10, per=3), RIM, "body", mirror=True)
    def holes(P):
        m = np.zeros(len(P))
        for y, z, w, h, _ in PORES:
            m = np.maximum(m, inside(np.hypot((P[:, 1] - y) / w, (P[:, 2] - z) / h) - 0.93, 0.13) * (np.abs(P[:, 0]) > 0.1))
        return m
    k.paint(holes, PORE, on=["barrel", "shoulders", "rump", "legtop", "hindtop", "ring"])


def add_sand(b):
    """Sand running down from each vent, broad where it leaves it, broken at its foot."""
    at = Hide(surface_of(b.k, VOXEL, SMOOTH)).side(); names = []
    for i, (y, z, w, h, run) in enumerate(PORES):
        rs = np.random.RandomState(i + 5); W = w * 0.74; t, e = z - h * 0.1, z - h - run
        O = [(y - W, t), (y - W * 0.3, t + h * 0.2), (y + W * 0.4, t + h * 0.12), (y + W, t - h * 0.06), (y + W * 0.86, z - h * 1.05), (y + W * 0.74, z - h - run * 0.5)]
        k = 4 if w > 0.03 else 3
        for j in range(k):                                                                                    # its foot in long points
            c = y + W * (0.74 - 1.48 * (j + 0.5) / k); O += [(c + W * 0.1, e + run * rs.uniform(0.0, 0.3)), (c - W * 0.74 / k, z - h - run * rs.uniform(0.4, 0.62))]
        O += [(y - W * 0.86, z - h * 1.05)]
        b.add(f"sand{i}", cutout(at, O, 0.0062, 0.011, 0.02), SAND, "body", fuse=False, mirror=True, surface="cloth"); names.append(f"sand{i}")
        if w > 0.018:
            b.add(f"grain{i}", cutout(at, [(y - W * 0.1, t - h * 0.3), (y + W * 0.42, t - h * 0.3), (y + W * 0.3, z - h - run * 0.35), (y + W * 0.02, z - h - run * 0.45)], 0.0078, 0.006, 0.02), SAND2, "body", fuse=False, mirror=True, surface="cloth"); names.append(f"grain{i}")
    return names


EYE = [(-1.0, -0.5), (-0.4, 0.06), (0.2, 0.46), (0.8, 0.72), (1.0, 0.3), (0.78, -0.4), (0.3, -0.82), (-0.3, -0.9), (-0.75, -0.76)]


def look(u, v):
    c = np.tile(srgb(TAN), (len(u), 1))
    c[np.hypot((u + 0.02) / 0.3, (v + 0.12) / 0.62) < 1] = srgb(INK)
    c[np.hypot((u + 0.3) / 0.13, (v - 0.02) / 0.15) < 1] = srgb("#FFF0C8")
    return c


def behemowdon(src, out):
    k = Kit(src, coat="skin"); b = Bird(k)
    add_body(k)
    add_head(b)
    bare = surface_of(k, VOXEL, SMOOTH)
    add_pores(k)
    names = add_sand(b)
    add_plates(b, bare)
    add_chips(b, bare)
    build_worn(b, names, voxel=VOXEL, smooth=SMOOTH, band=0.007, wband=0.045)
    E = []
    for s in (1, -1):
        p, n = np.array([0.112 * s, -0.4, 0.456]), unit(0.62 * s, -0.78, 0.08)
        E.append((steady(k, p, n, reach=0.0024), n))
    k.eye_states(lambda state: lay_eyes(k, state, E, (0.034, 0.025), EYE, look, HIDE, INK, rimwide=1.3, shut=1.0, line=0.24, rings=30, segs=96))
    k.export(out)


if __name__ == "__main__":
    behemowdon(*args())
