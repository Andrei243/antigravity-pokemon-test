# Ballerilly (No. 2549 of our own, grown from Lilligant) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/ballerilly.py -- <the export's Ballerilly.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/unova/2549-Ballerilly.jpg): the flower lady grown out of her gown into a
# dancer on the points of her toes: a slim pale green body, a crown of three great red flowers over a mane of leaves, a
# ruff of pale leaves on the shoulders, long tendrils trailing from both arms and wound about her legs; and what a player
# must see first, a tutu of two tiers, dark cut leaves over a wide bell of pink petals with a frill beneath.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, lathe, srgb, unit, spline, frames, outward, inside, smoothstep, polygon, sibling, args

gl = sibling("glacirune")
Bird, ramp, steady, lay_eyes = gl.Bird, gl.ramp, gl.steady, gl.lay_eyes
petal = sibling("musadon").petal
blossom = sibling("sakurabloom").blossom
ruffle = sibling("gastromire").ruffle
tw = sibling("tanglewood"); twined, ropes = tw.twined, tw.ropes
share = sibling("carillone").share
cutout, caster = sibling("totemsight").cutout, sibling("cerberhound").caster

SKIN, SKIN_DK, SKIN_LT = "#CFE1AE", "#A6C283", "#E2EECB"
HAIR, HAIR_DK, HAIR_LT = "#6F974A", "#4C7039", "#93B764"
LEAF, LEAF_DK, LEAF_LT = "#6E9C45", "#456E33", "#9BC069"
VINE, VINE_DK = "#7CA352", "#5B8240"
ROSE, ROSE_DK, ROSE_LT, GOLD = "#D94A5E", "#A12E40", "#F08A92", "#F2C765"
PINK, PINK_DK, PINK_LT, FRILL = "#D88483", "#B25D60", "#EDB3AC", "#E2ADA6"
INK, LIP = "#1C1F1D", "#6E8F5C"

H, HR = np.array([0.0, -0.014, 0.634]), np.array([0.058, 0.055, 0.063])
TURN, NAPE, BIG = math.radians(14), np.array([0.0, -0.006, 0.572]), 1.14


def spun(P, a=TURN):
    P = np.array(P, float); return np.stack([P[..., 0] * math.cos(a) - P[..., 1] * math.sin(a), P[..., 0] * math.sin(a) + P[..., 1] * math.cos(a), P[..., 2]], -1)


def turned(P, back=False):
    """Places on the head, built looking straight ahead, as they stand once it is turned a little to the front camera, as
    she is drawn, and grown for the game's size; back gives the first from the second."""
    return NAPE + (spun((np.array(P, float) - NAPE) / BIG, -TURN) if back else spun(np.array(P, float) - NAPE) * BIG)


def add_body(b):
    b.add("trunk", tube([(0, 0.0, 0.44), (0, 0.0, 0.468), (0, -0.003, 0.505), (0, 0.0, 0.538), (0, 0.0, 0.552)], [0.033, 0.0305, 0.041, 0.036, 0.022], seg=20), SKIN, "body")
    b.add("bust", ell((0, -0.01, 0.513), (0.042, 0.032, 0.022)), SKIN, "body")
    b.add("neck", tube([(0, 0.0, 0.545), (0, -0.004, 0.59)], [0.02, 0.0185]), SKIN, "head")
    b.add("head", ell(H, HR, deform=lambda V: V * np.stack([1 - 0.2 * smoothstep(0.1, -1.0, V[:, 2])] * 2 + [np.ones(len(V))], 1)), SKIN, "head")
    b.add("cheek", ell(H + (0, -0.018, -0.026), (0.04, 0.034, 0.027)), SKIN, "head")
    b.add("nose", ell(H + (0, -0.0565, -0.016), (0.0065, 0.006, 0.0075), sub=3), SKIN, "head")
    # the legs, on the points of the toes, one a little before the other
    for s, side in ((1, "R"), (-1, "L")):
        y = -0.012 * s
        b.add("leg" + side, tube([(0.03 * s, 0.0, 0.37), (0.033 * s, -0.004 + y * 0.5, 0.27), (0.036 * s, 0.002 + y, 0.17), (0.037 * s, 0.008 + y, 0.085), (0.037 * s, 0.004 + y, 0.06)], [0.036, 0.033, 0.0275, 0.0215, 0.021]), SKIN, "leg" + side)
        b.add("foot" + side, tube([(0.037 * s, 0.006 + y, 0.075), (0.038 * s, -0.004 + y, 0.04), (0.039 * s, -0.012 + y, 0.0165)], [0.022, 0.0215, 0.0155]), VINE, "leg" + side)
        b.paint(lambda P, y=y: inside(P[:, 2] - 0.058 - 0.7 * (P[:, 1] - y), 0.003), VINE, on=["leg" + side, "foot" + side])
    b.add("arm", tube([(0.036, 0.0, 0.531), (0.066, -0.006, 0.518), (0.132, -0.014, 0.47), (0.178, -0.08, 0.43)], [0.0215, 0.02, 0.0185, 0.0155]), SKIN, "arm{s}", mirror=True)
    b.add("palm", ell((0.188, -0.093, 0.42), (0.0175, 0.0175, 0.0135), rot=(0, 34, -50)), SKIN, "arm{s}", mirror=True)
    # the forearm's sleeve of green, winding up it to a point
    A, W = np.array([0.066, -0.006, 0.518]), np.array([0.178, -0.08, 0.43]); ax = unit(*(W - A)); L = np.linalg.norm(W - A)
    def sleeve(P):
        Q = np.abs(P) * (1, 0, 0) + P * (0, 1, 1) - A; t = Q @ ax / L; v = Q - np.outer(Q @ ax, ax); g = np.arctan2(v[:, 2], v[:, 1])
        return inside(0.36 + 0.16 * np.sin(g + 7 * t) - t, 0.02) * inside(t - 0.93 - 0.1 * np.sin(g), 0.03)
    b.paint(sleeve, SKIN_DK, on=["arm", "palm"])


def add_hands(b):
    o = np.array([0.195, -0.102, 0.414]); d = unit(0.55, -0.62, -0.5); up = unit(0.3, 0.1, 0.9); w = unit(*np.cross(d, up))
    for i, (a, L) in enumerate(((-0.62, 0.036), (-0.2, 0.045), (0.2, 0.046), (0.6, 0.04))):
        q = unit(*(d + w * a * 0.5)); p = o + w * a * 0.0165
        b.add(f"finger{i}", outward(tube([p - q * 0.008, p + q * L * 0.55, p + q * L + up * 0.003], [0.0074, 0.0068, 0.0026], seg=8, per=3)), SKIN, "arm{s}", fuse=False, mirror=True)
    p = o - d * 0.012 + w * 0.012; b.add("thumb", outward(tube([p, p + w * 0.013 + d * 0.012, p + w * 0.017 + d * 0.026], [0.0074, 0.0066, 0.0026], seg=8, per=3)), SKIN, "arm{s}", fuse=False, mirror=True)


def add_marks(b, tree):
    """The green of the breast, cut like a leaf, and the strokes of leaf beside the eyes."""
    front = caster(tree, lambda u, v: (np.array([u, -0.4, v]), np.array([0, 1.0, 0])))
    M = [(0.0, 0.462), (0.013, 0.487), (0.033, 0.508), (0.034, 0.522), (0.022, 0.514), (0.021, 0.527), (0.012, 0.512), (0.007, 0.518), (0.0, 0.5)]
    b.add("breast", cutout(front, M + [(-x, z) for x, z in M[::-1] if x > 0], 0.0032, sunk=0.006, fine=0.012), LEAF, "body", fuse=False, surface="leaf")
    b.add("breastin", cutout(front, [(0.0, 0.473), (0.007, 0.492), (0.0, 0.498), (-0.007, 0.492)], 0.005, sunk=0.006, fine=0.012), SKIN_DK, "body", fuse=False, surface="leaf")
    side = lambda s: caster(tree, lambda u, v: (H + np.array([math.sin(u) * s, -math.cos(u), 0]) * 0.25 + (0, 0, v), np.array([-math.sin(u) * s, math.cos(u), 0])))
    for s, n in ((1, "R"), (-1, "L")):
        for i, (u, v, l, t) in enumerate(((1.0, -0.018, 0.2, 0.6), (0.92, -0.034, 0.17, 0.75))):
            Q = [(u - l, v - 0.006), (u - l * 0.2, v - 0.002), (u + l, v + 0.022 * t), (u - l * 0.1, v + 0.008)]
            b.add(f"cheekleaf{i}{n}", cutout(side(s), Q, 0.0028, sunk=0.005, fine=0.05), LEAF, "head", fuse=False, surface="leaf")


def add_hair(b):
    """A mane of long leaves: a cap over the skull, a fall behind that swings to the +X side, and the leaves of the brow."""
    b.add("cap", ell(H + (0, 0.014, 0.012), (0.066, 0.058, 0.062)), HAIR, "head")
    b.add("fall", tube([(0, 0.03, 0.64), (0.01, 0.062, 0.575), (0.028, 0.076, 0.505), (0.042, 0.08, 0.45)], [0.056, 0.055, 0.044, 0.022]), HAIR, "head")
    def bare(P):                                           # the face, an oval cut in points along the brow
        q = turned(P, back=True) - H; a = q[:, 0] / 0.052
        return inside(np.hypot(a, (q[:, 2] + 0.012) / 0.056) - 1, 0.05) * (q[:, 1] < -0.012)
    b.paint(bare, SKIN, on=["cap", "head", "cheek"])
    rs = np.random.RandomState(2549); tree = b.skin(0.006, 3); n = 0
    tone = ((HAIR_DK, HAIR, HAIR_LT), (HAIR_DK, LEAF_DK, HAIR), (HAIR_DK, HAIR, HAIR), (HAIR_DK, HAIR_DK, HAIR_LT))
    for z, A, L, w in ((0.665, (75, 105, 135, 165, 195, 225, 255, 285), 0.09, 0.044), (0.63, (72, 95, 120, 146, 172, 198, 224, 250, 268, 288), 0.1, 0.042), (0.585, (68, 92, 118, 144, 170, 196, 222, 248, 270, 292), 0.105, 0.038), (0.54, (60, 88, 116, 144, 172, 200, 228, 256, 290), 0.105, 0.036), (0.49, (50, 90, 125, 160, 195, 230, 270, 310), 0.1, 0.034)):
        for a in A:
            q = math.radians(a + rs.uniform(-6, 6)); cx = np.interp(z, [0.45, 0.505, 0.575, 0.64], [0.042, 0.028, 0.01, 0]); cy = np.interp(z, [0.45, 0.505, 0.575, 0.64], [0.08, 0.076, 0.056, 0.016])
            o = np.array([math.sin(q), -math.cos(q), 0]); r = tree.ray_cast(Vector(np.array([cx, cy, z]) + o * 0.085), Vector(-o)); p = np.array(r[0]) - o * 0.004
            d = unit(*(np.array([0.22 + o[0] * 0.24, 0.1 + 0.12 * o[1], -1.0]) if z < 0.6 else np.array([o[0] * 0.2, 0.14 + 0.2 * o[1], -1.0])))
            t = tone[n % 4]; petal(b, f"lock{n}", p, d, o, L * rs.uniform(0.85, 1.15), w, [(0, t[0]), (0.35, t[1]), (1, t[2])], "head", curl=0.1 + 0.12 * (n % 3 == 0), thick=0.012, shape=(0.5, 0.95, 1.0, 0.7, 0.04), sway=0.05 * ((n % 3) - 1)); n += 1
    # the locks that hang before the shoulders, and the leaves laid over the brow like a mask
    for s in (1, -1):
        for i, (y, L, c) in enumerate(((-0.03, 0.1, 0.02), (-0.012, 0.125, 0.03), (0.008, 0.12, 0.03))):
            petal(b, f"side{i}{s}", H + (0.056 * s, y, 0.03 - 0.008 * i), (0.16 * s, -0.02, -1), (0.9 * s, -0.55, 0.1), L, 0.032, [(0, HAIR_DK), (0.4, HAIR), (1, HAIR_LT)], "head", curl=0.14, thick=0.012, shape=(0.6, 0.95, 1, 0.75, 0.04))
        petal(b, f"browa{s}", H + (0.004 * s, -0.054, 0.03), (0.92 * s, 0.22, 0.3), (0.3 * s, -1, 0.35), 0.05, 0.018, [(0, HAIR_DK), (1, HAIR)], "head", curl=-0.16, thick=0.008)
    petal(b, "browmid", H + (0, -0.046, 0.05), (0, -0.28, -1), (0, -1, 0.3), 0.044, 0.026, [(0, HAIR_DK), (1, HAIR)], "head", curl=-0.05, thick=0.008)


def flower(b, name, c, n, R, turn=0.0):
    """A great red flower: an outer round of broad petals, an inner cupped one, gold stamens."""
    n = unit(*n); x = unit(*np.cross((0, 0, 1.0), n)); y = np.cross(n, x); c = np.array(c, float)
    b.add(name + "hub", outward(ell(c - n * R * 0.16, (R * 0.42,) * 3, sub=2)), ROSE_DK, "head", fuse=False, surface="leaf")
    for ring, (m, L, W, lift, up, tone) in enumerate(((5, 1.02, 1.12, 0.32, -0.05, 0.94), (5, 0.74, 0.86, 0.85, 0.08, 1.06))):
        for i in range(m):
            q = turn + 2 * math.pi * (i + 0.5 * ring) / m; e = x * math.cos(q) + y * math.sin(q); d = unit(*(e + n * lift)); f = unit(*(n - e * lift * 0.9))
            blossom(b, f"{name}p{ring}{i}", c + n * R * up + e * R * 0.08, d, f, L * R, W * R, [(0, ROSE_DK), (0.35, ROSE), (0.8, ROSE), (1, ROSE_LT)], [(0, ROSE_DK), (1, ROSE)], "head", cup=0.2, curl=0.3, thick=0.0125, nu=9, nv=7, tooth=0.35, tone=tone * (1 - 0.06 * (i % 2)))
    for i in range(6):
        q = 2 * math.pi * i / 6 + 0.3; e = x * math.cos(q) + y * math.sin(q); p = c + n * R * 0.06; t = p + n * R * 0.56 + e * R * 0.26
        b.add(f"{name}st{i}", outward(tube([p, p * 0.45 + t * 0.55, t], [0.0036, 0.0033, 0.0033], seg=6, per=2)), GOLD, "head", fuse=False, surface="leaf")
        b.add(f"{name}an{i}", outward(ell(t, (0.0062,) * 3, sub=1)), GOLD, "head", fuse=False, surface="leaf")


def add_crown(b):
    flower(b, "roseM", (-0.004, -0.045, 0.696), (0.1, -0.9, 0.48), 0.056, 0.3)
    flower(b, "roseR", (0.065, -0.012, 0.686), (0.86, -0.42, 0.36), 0.05, 0.9)
    flower(b, "roseL", (-0.067, -0.014, 0.682), (-0.82, -0.48, 0.36), 0.05, 0.0)
    for i, (p, d) in enumerate((((0.036, -0.02, 0.7), (0.3, 0.1, 1)), ((-0.04, -0.018, 0.7), (-0.35, 0.1, 1)), ((0.09, 0.02, 0.69), (0.7, 0.6, 0.6)), ((-0.09, 0.022, 0.69), (-0.7, 0.6, 0.6)))):
        petal(b, f"sprig{i}", p, d, (0.2, -1, 0.2), 0.052, 0.024, [(0, LEAF_DK), (1, LEAF)], "head", curl=0.08, m=5)


def frond(b, name, p, d, n, L, w, tones, bone, curl=0.12, mirror=False):
    """A leaf cut deep into lobes: a long middle one and two pairs beside it that lean to the tip."""
    d, n = unit(*d), np.array(n, float); n = unit(*(n - d * (n @ d))); s = np.cross(n, d); p = np.array(p, float)
    petal(b, name + "m", p, d, n, L, w * 0.62, tones, bone, curl=curl, thick=0.012, mirror=mirror, shape=(0.6, 0.95, 1.0, 0.72, 0.04))
    for i, (t, a, l) in enumerate(((0.12, 0.62, 0.66), (0.4, 0.5, 0.52))):
        for q in (1, -1):
            petal(b, f"{name}{i}{'ab'[q > 0]}", p + d * L * t + n * (0.0015 + 0.0015 * i), unit(*(d + s * a * q)), n, L * l, w * 0.42, tones, bone, curl=curl * 1.3, thick=0.0105, mirror=mirror, shape=(0.6, 1.0, 0.95, 0.66, 0.04), m=5)


def add_tutu(b):
    """Two tiers: cut leaves short and dark over a bell of nine pink petals, a frill under them, closed beneath."""
    b.add("under", lathe((0, 0, 0), (0, 0, 1), [(0, 0.318), (0.09, 0.312), (0.158, 0.302), (0.166, 0.309), (0.125, 0.35), (0.075, 0.398), (0.034, 0.435), (0, 0.44)], seg=40), PINK_DK, "body", fuse=False, surface="leaf")
    m = 25; A = np.linspace(0, 2 * math.pi, m) + math.pi
    ruffle(b, "frill", [(0.135 * math.sin(a), -0.135 * math.cos(a), 0.341) for a in A], [(math.sin(a), -math.cos(a), -0.95) for a in A], [0.072] * 3, 22, 0.0085, "body", [(0, PINK_DK), (0.45, FRILL), (1, PINK_LT)], PINK_LT, droop=0.1, thick=0.0085, roll=0.0052, mirror=False, nv=5, per=8, scallop=0.12)
    for i in range(9):
        a = 2 * math.pi * (i + 0.12) / 9; e = np.array([math.sin(a), -math.cos(a), 0]); odd = i % 2
        blossom(b, f"pink{i}", e * 0.04 + (0, 0, 0.432 + 0.004 * odd), unit(*(e - np.array([0, 0, 0.74 + 0.05 * odd]))), unit(*(e * 0.74 + np.array([0, 0, 1.0]))), 0.206, 0.148, [(0, PINK_DK), (0.35, PINK), (0.8, PINK), (1, PINK_LT)], [(0, PINK_DK), (1, PINK)], "body", cup=0.12, curl=-0.12, thick=0.013, nu=11, nv=8, tooth=-0.55, tone=1.0 - 0.15 * odd)
    tones = [(0, LEAF_DK), (0.45, LEAF), (1, LEAF_LT)]
    for i in range(9):
        a = 2 * math.pi * (i + 0.62) / 9; e = np.array([math.sin(a), -math.cos(a), 0])
        frond(b, f"leaf{i}", e * 0.03 + (0, 0, 0.452), e * 1.0 - np.array([0, 0, 0.62]), e * 0.62 + np.array([0, 0, 1.0]), 0.128, 0.082, tones, "body", curl=0.02)
    for i in range(8):
        a = 2 * math.pi * (i + 0.1) / 8; e = np.array([math.sin(a), -math.cos(a), 0])
        frond(b, f"over{i}", e * 0.024 + (0, 0, 0.464), e * 1.0 - np.array([0, 0, 0.42]), e * 0.42 + np.array([0, 0, 1.0]), 0.09, 0.062, [(0, LEAF), (0.4, LEAF), (1, "#ABCB78")], "body", curl=0.06)


def add_ruff(b):
    """Pale leaves off the shoulders and a high split collar."""
    T = [(0, SKIN_DK), (0.35, SKIN), (1, SKIN_LT)]
    for i, (a, L, z, up) in enumerate(((88, 0.075, 0.543, 0.12), (62, 0.062, 0.541, -0.1), (112, 0.066, 0.545, 0.05), (36, 0.044, 0.539, -0.35), (142, 0.05, 0.545, -0.15))):
        q = math.radians(a); e = np.array([math.sin(q), -math.cos(q), 0]); petal(b, f"ruff{i}", e * (0.018, 0.016, 0) + (0, 0, z), e + np.array([0, 0, up]), (0.15 * e[0], -0.35, 1), L, 0.03, T, "body", curl=0.1, mirror=True, m=6)
    petal(b, "collar", (0.014, -0.012, 0.546), (0.32, -0.12, 1), (0.6, -0.8, 0.1), 0.04, 0.03, T, "body", curl=0.12, mirror=True, m=5)


def add_vines(b):
    """The tendrils: from each arm one long ribbon that falls past the skirt and one flung out behind it, leaves along
    both; and one wound about each leg."""
    def tendril(name, pts, bone, leaves, end, r=0.0088):
        P = spline(pts, n=30); ropes(b, name, [(P, np.interp(np.linspace(0, 1, 30), [0, 0.1, 0.8, 1], [r * 0.8, r, r * 0.85, r * 0.55]))], bone, (VINE,), seg=8, per=1)
        T = np.gradient(P, axis=0); f = np.array([0.35, -0.9, 0.25])
        for i, (t, q, L) in enumerate(leaves):
            j = int(t * 29); d = unit(*T[j]); s = unit(*np.cross(f, d)) * q
            petal(b, f"{name}leaf{i}", P[j], d * 0.55 + s, f, L, L * 0.46, [(0, VINE_DK), (0.4, VINE), (1, LEAF_LT)], bone, curl=0.08, m=5)
        petal(b, f"{name}end", P[-1] - unit(*T[-1]) * 0.012, unit(*T[-1]), f, end[0], end[1], [(0, VINE_DK), (0.35, VINE), (1, LEAF_LT)], bone, curl=0.1, thick=0.012, m=8, sway=0.05)
    L4 = ((0.2, 1, 0.032), (0.36, -1, 0.036), (0.52, 1, 0.036), (0.68, -1, 0.034), (0.84, 1, 0.032))
    tendril("vineR0", [(0.163, -0.058, 0.443), (0.206, -0.05, 0.405), (0.238, -0.05, 0.34), (0.222, -0.045, 0.27), (0.232, -0.04, 0.2)], "armR", L4, (0.095, 0.036))
    tendril("vineR1", [(0.126, -0.014, 0.473), (0.16, 0.014, 0.468), (0.205, 0.035, 0.492), (0.252, 0.035, 0.482), (0.282, 0.02, 0.44)], "armR", L4[:4], (0.062, 0.032), r=0.0078)
    tendril("vineL0", [(-0.163, -0.058, 0.443), (-0.21, -0.04, 0.395), (-0.256, -0.03, 0.33), (-0.24, -0.03, 0.265), (-0.262, -0.03, 0.205)], "armL", L4, (0.07, 0.034))
    tendril("vineL1", [(-0.14, -0.028, 0.463), (-0.152, -0.014, 0.434), (-0.182, 0.02, 0.4), (-0.222, 0.026, 0.365), (-0.228, 0.022, 0.32)], "armL", ((0.4, 1, 0.034), (0.7, -1, 0.034)), (0.075, 0.03), r=0.0078)
    for s, side in ((1, "R"), (-1, "L")):
        y = -0.012 * s; L = [(0.034 * s, -0.004 + y * 0.6, 0.262), (0.036 * s, 0.002 + y, 0.17), (0.037 * s, 0.008 + y, 0.09), (0.037 * s, 0.004 + y, 0.062)]
        ropes(b, "twine" + side, twined(L, [0.036, 0.0305, 0.0245, 0.024], 0.0062, 1, 13.0 * s, seed=3 + (s > 0), n=40), "leg" + side, (VINE_DK,), seg=7, per=1)
        for i, (dx, dz) in enumerate(((0.5, 0.9), (0.9, 0.35), (0.0, 1.0))):
            petal(b, f"heel{i}{side}", (0.037 * s + 0.012 * s, 0.026 + y, 0.07), (dx * s, 0.7, dz), (0.3 * s, 0.4, 0.9), 0.034, 0.017, [(0, VINE_DK), (1, VINE)], "leg" + side, m=5)
        petal(b, "kneeleaf" + side, (0.05 * s, -0.026 + y, 0.215), (0.8 * s, -0.4, 0.9), (0.2, -1, 0.2), 0.034, 0.017, [(0, VINE_DK), (1, VINE)], "leg" + side, m=5)


def ballerilly(src, out):
    k = Kit(src, coat="leaf")
    b = Bird(k)
    add_body(b)
    tree = b.skin(0.006, 3)
    add_marks(b, tree); add_hair(b); add_crown(b); add_ruff(b); add_hands(b); add_tutu(b); add_vines(b)
    top = [(x, 0.5 * x * x - 0.1 + 0.3 * (1 - 0.6 * x * x)) for x in np.linspace(-1, 1, 15)]; low = [(x, 0.5 * x * x - 0.1 - 0.3 * (1 - 0.6 * x * x)) for x in np.linspace(1, -1, 15)]
    k.decal(H + (0, -0.052, -0.0375), unit(0, -1, -0.1), (0.0135, 0.0062), LIP, eps=0.0034, outline=polygon(top + low), rings=8, segs=80)
    for p in k.parts:
        if p["bone"] == "head":
            p["V"] = turned(p["V"])
    for d in k.decals:
        d["c"], d["n"] = turned(d["c"]), spun(d["n"]); d["half"] = (d["half"][0] * BIG, d["half"][1] * BIG)
    loose = [p for p in k.parts if not p["fuse"] and not p["carve"]]
    ob = b.build(voxel=0.006, smooth=4, band=0.0055, wband=0.03)
    # the tendrils lag behind the arm the further they hang from it, or they swing up like poles
    for s, side in ((1, "R"), (-1, "L")):
        own = lambda V, s=s: 1 - 0.55 * smoothstep(0.03, 0.26, np.linalg.norm(V - (0.155 * s, -0.05, 0.45), axis=1))
        share(b, ob, loose, ("vine" + side,), {"arm" + side: own, "body": lambda V, f=own: 1 - f(V)})

    CW, CK = srgb("#FBFBF4"), srgb(INK)
    def look(u, v):
        c = np.tile(CW, (len(u), 1)); c[np.hypot((u + 0.02) / 0.82, (v + 0.02) / 1.02) < 1] = CK
        c[np.hypot((u + 0.22) / 0.24, (v - 0.4) / 0.26) < 1] = (1, 1, 1)
        c[np.hypot((u - 0.2) / 0.13, (v + 0.45) / 0.14) < 1] = srgb("#A9B8A4")
        return c
    EYE = []                                                          # an oval drawn out to a lash at its outer top corner
    for t in np.linspace(0, 2 * math.pi, 48, endpoint=False):
        r = 1 + 0.32 * math.exp(-((t - 0.62) / 0.2) ** 2); EYE.append((0.97 * math.cos(t) * r, math.sin(t) * r))
    E = []
    for s in (1, -1):
        n = spun(unit(0.34 * s, -0.94, 0.0)); E.append((steady(k, turned(H + (0.0255 * s, -0.05, -0.006)), n, reach=0.0022), n))
    GLARE = [(u, min(v, 0.16 + 0.55 * u)) for u, v in EYE]           # fierce: the open eye, ring and all, cut by the brow
    k.eye_states(lambda state: lay_eyes(k, "Open" if state == "Fierce" else state, E, (0.0186, 0.0243), GLARE if state == "Fierce" else EYE, look, SKIN, INK, rimwide=1.16, shut=1.05, line=0.2, rings=24, segs=80, lift=-0.0008))
    k.export(out)


if __name__ == "__main__":
    ballerilly(*args())
