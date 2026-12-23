# Xurkigrove (No. 2796 of our own, grown from Xurkitree) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/xurkigrove.py -- <the export's Xurkigrove.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/alola/2796-Xurkigrove.jpg) and its three views: Xurkitree's black cables grown
# into a tree: three trunks of wire twisted together on two feet, cables for roots that run out over the ground and end in
# plugs and frayed copper, two arms of plaited wire; what a player must see first, a crown of black branches lit at their
# tips with white sparks; and in its middle the head, Xurkitree's star turned into a ball of tangled wire with stars alight
# in it, the two largest where eyes would be.
# `wires` (many cables in one mesh) and `spark` (a many-pointed star of light) are of use to others.
# Joints: body (0, 0, 0.605), arm (0.02, 0, 0.825), head (0, 0, 0.88), leg (0.05, 0, 0.484).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, torus, srgb, unit, axes, spline, smoothstep, outward, sibling, args

gl = sibling("glacirune")
Bird, ramp = gl.Bird, gl.ramp
tress = sibling("lodestarch").tress
reweigh = sibling("nimbolga").reweigh

BLACK, SOFT, GREY = "#26282D", "#303339", "#444A53"
CABLE = ("#101114", "#26282D", "#40444C")                       # a bundle's furrow, its wire, its light
PALEC = ("#191B1F", "#383D45", "#5A626D")
COPPER, YELLOW, RED, BLUE = "#96583A", "#C9A63A", "#A23C34", "#3F6FA4"
SPARK, SPARKW, GLOW = "#FFE9A0", "#FFFFF4", (0.9, 0.85, 0.6)
Z = 1.244 / 980


def at(px, py, y=0.0):
    """A place of the drawing, in its own pixels, y deep."""
    return np.array([(px - 510) * Z, y, (1000 - py) * Z])


def wires(b, name, lines, bone, seg=7, per=3, surface="scales"):
    """Many cables in one mesh: (points, radii, colour) each, lit a little along the upper side."""
    Vs, Fs, Cs, n = [], [], [], 0
    for P, R, c in lines:
        V, F = outward(tube(P, R, seg=seg, per=per)); L = spline(P, per=per * 2); near = ((V[:, None] - L[None]) ** 2).sum(2).argmin(1)
        V[:, 2] = np.maximum(V[:, 2], 0.002); up = np.clip((V - L[near]) @ unit(0.2, -0.45, 0.85) / (max(R) + 1e-6), -1, 1); Vs.append(V); Fs += [[q + n for q in f] for f in F]; n += len(V); Cs.append(srgb(c) * (0.9 + 0.28 * up)[:, None])
    b.add(name, (np.vstack(Vs), Fs), None, bone, tint=np.clip(np.vstack(Cs), 0, 1), fuse=False, surface=surface)


def spark(b, name, p, d, r, bone, points=7, seed=0, long=1.35):
    """A star of light: a small heart and points all round it, the one along d the longest; white in the middle."""
    rs = np.random.RandomState(seed); d = unit(*d); D = [d]; a, c = axes(d)
    for i in range(points):
        q = 2 * math.pi * i / points + rs.uniform(-0.25, 0.25); e = math.radians(66 + 50 * (i % 2)); D.append(unit(*(d * math.cos(e) + (a * math.cos(q) + c * math.sin(q)) * math.sin(e))))
    V, F, C, n = [], [], [], 0
    for i, g in enumerate(D):
        x, y = axes(g); L = r * (long if i == 0 else rs.uniform(0.8, 1.1)); w = r * 0.36; m = 5; t = np.arange(m) * 2 * math.pi / m
        P = np.vstack([p + np.outer(np.cos(t), x) * w + np.outer(np.sin(t), y) * w + g * r * 0.12, [p + g * L], [p - g * r * 0.1]]); f = [[j, (j + 1) % m, m] for j in range(m)] + [[(j + 1) % m, j, m + 1] for j in range(m)]
        P, f = outward((P, f)); V.append(P); F += [[q + n for q in h] for h in f]; n += len(P); C.append(np.vstack([np.tile(srgb(SPARKW), (m, 1)), srgb(SPARK)[None], srgb(SPARKW)[None]]))
    b.add(name, (np.vstack(V), F), None, bone, tint=np.vstack(C), fuse=False, glow=GLOW)


def fray(p, d, L, r, n=3, wide=0.5, seed=0):
    """The bare copper at a cable's end: n wires that part and curl."""
    rs = np.random.RandomState(seed); d = unit(*d); a, c = axes(d); out_ = []
    for i in range(n):
        q = 2 * math.pi * i / n + 0.6; s = a * math.cos(q) + c * math.sin(q); l = L * rs.uniform(0.8, 1.1)
        out_.append(([p - d * r, p + d * l * 0.35 + s * l * wide * 0.25, p + d * l * 0.72 + s * l * wide * 0.7, p + d * l + s * l * wide * 0.75], [r * 0.7, r * 0.68, r * 0.6, r * 0.42], COPPER))
    return out_


def plug(b, name, p, d, r, bone):
    """A plug: a black block with two copper prongs."""
    d = unit(*d); a = unit(*np.cross((0, 0, 1.0), d)); c = np.cross(d, a); g = lambda t, w, h: [p + d * t + a * w * i + c * h * j for i in (-1, 1) for j in (-1, 1)]
    b.add(name, hull(g(-r * 0.6, r * 0.9, r * 0.8) + g(r * 0.8, r * 1.6, r * 1.15) + g(r * 3.1, r * 1.6, r * 1.15) + g(r * 3.5, r * 1.25, r * 0.85)), SOFT, bone, fuse=False, surface="scales")
    for s in (1, -1):
        q = p + a * r * 0.75 * s; f = lambda t: [q + d * t + a * r * 0.28 * i + c * r * 0.42 * j for i in (-1, 1) for j in (-1, 1)]; b.add(f"{name}p{s}", hull(f(r * 3.2) + f(r * 5.2)), COPPER, bone, fuse=False, surface="metal")


def bands(b, name, p, d, r, bone, colours):
    d = unit(*d)
    for i, c in enumerate(colours):
        b.add(f"{name}{i}", torus(np.array(p) + d * r * 0.36 * (i - (len(colours) - 1) / 2), d, r, r * 0.14, seg=18, rseg=6), c, bone, fuse=False, surface="scales")


# ==== the three trunks ============================================================================================================
FEET = [np.array((0.135, -0.035, 0.03)), np.array((-0.135, -0.03, 0.03)), np.array((-0.03, 0.1, 0.03))]


def trunk_line(i, n=9, z0=0.03, z1=0.86):
    """The middle line of trunk i: from its foot it winds round the other two, close at the waist."""
    t = np.linspace(0, 1, n); f = FEET[i]; P = []
    for q in t:
        a = math.radians(-24 + 120 * i) * 1.0 + math.radians(255) * q; R = np.interp(q, [0, 0.35, 0.6, 1], [0.1, 0.053, 0.046, 0.052]); w = smoothstep(0.02, 0.36, q)
        a0 = math.atan2(f[1], f[0]); da = (math.radians(-24 + 120 * [0, 1.5, 0.75][i]) - a0 + math.pi) % (2 * math.pi) - math.pi; ang = a0 + math.radians(330) * q ** 1.15
        r = np.interp(q, [0, 0.2, 0.42, 0.65, 1], [np.hypot(*f[:2]), 0.102, 0.056, 0.041, 0.054]); P.append((r * math.cos(ang), r * math.sin(ang) * 0.86, z0 + (z1 - z0) * q))
    return P


def add_trunk(b):
    b.add("heart", tube([(0, 0.02, 0.4), (0, 0, 0.6), (0, 0, 0.84)], [0.02, 0.032, 0.036]), BLACK, "body")
    for i in range(3):
        P = trunk_line(i); tress(b, f"trunk{i}", P, [0.05, 0.057, 0.056, 0.052, 0.047, 0.045, 0.044, 0.044, 0.042], "body", (0.3, -1, 0), f=0.92, strands=9, twist=1.5, n=52, na=54, tones=CABLE if i else PALEC, seed=i * 2.0)
    # loose cables laid over them: grey, black and bare copper
    L = []
    for j, (i, da, r, c) in enumerate(((0, 0.05, 0.0135, GREY), (1, 0.05, 0.0125, COPPER), (2, 0.052, 0.0135, SOFT), (1, -0.05, 0.0135, GREY), (0, -0.045, 0.011, COPPER))):
        P = np.array(trunk_line(i, n=11, z0=0.1, z1=0.84)); o = P.copy(); o[:, 2] = 0; o /= np.linalg.norm(o, axis=1, keepdims=True); s = np.stack([-o[:, 1], o[:, 0], 0 * o[:, 0]], 1); L.append((P + o * 0.034 + s * da * 0.8 + np.array([0, 0, 0.012]) * (j % 2), [r] * 11, c))
    wires(b, "trunkwires", L, "body")
    for n_, i, q, cs in (("ta", 0, 4, (YELLOW, RED)), ("tb", 1, 3, (YELLOW, RED, BLUE)), ("tc", 2, 5, (BLUE, YELLOW)), ("td", 0, 6, (RED, YELLOW))):
        P = np.array(trunk_line(i)); bands(b, "band" + n_, P[q], P[q + 1] - P[q - 1], [0, 0, 0, 0.052, 0.048, 0.046, 0.045][q] + 0.003, "body", cs)


# ==== the roots ======================================================================================================================
def add_roots(b):
    L, k = [], 0
    R = ((0, 0.36, 0.05, "plug"), (22, 0.42, -0.05, "fray"), (58, 0.33, 0.05, "plug"), (84, 0.3, -0.05, "bare"), (112, 0.34, 0.06, "fray"), (142, 0.38, -0.05, "plug"), (172, 0.41, 0.05, "fray"), (206, 0.4, -0.06, "bare"),
         (232, 0.36, 0.05, "plug"), (262, 0.31, -0.05, "fray"), (318, 0.33, 0.06, "plug"), (342, 0.4, -0.05, "bare"))
    for i, (a, Ln, sw, end) in enumerate(R):
        q = math.radians(a); d = np.array([math.cos(q), math.sin(q) * 0.86, 0]); s = np.array([-d[1], d[0], 0]); r = 0.0165 if i % 3 else 0.02
        P = [d * 0.06 + (0, 0, 0.17), d * 0.13 + s * sw * 0.3 + (0, 0, 0.075), d * Ln * 0.55 + s * sw + (0, 0, r), d * Ln * 0.8 - s * sw * 0.5 + (0, 0, r + 0.006), d * Ln + s * sw * 0.1 + (0, 0, r)]
        L.append((P, [r * 1.15, r * 1.1, r, r * 0.95, r * 0.9], (BLACK, SOFT, GREY)[i % 3])); e = unit(*(P[-1] - P[-2]))
        if end == "plug":
            plug(b, f"plug{i}", P[-1], (e[0], e[1], 0), r * 0.95, "root")
        elif end == "fray":
            L += fray(P[-1], (e[0], e[1], 0.12), 0.075, r, seed=i, wide=0.55)
    # finer cables that loop between them
    for i, a in enumerate((12, 47, 98, 128, 158, 190, 246, 290, 330)):
        q = math.radians(a); d = np.array([math.cos(q), math.sin(q) * 0.86, 0]); s = np.array([-d[1], d[0], 0]) * (1 if i % 2 else -1)
        L.append(([d * 0.08 + (0, 0, 0.12), d * 0.16 + s * 0.02 + (0, 0, 0.05), d * 0.24 + s * 0.07 + (0, 0, 0.014), d * 0.2 + s * 0.13 + (0, 0, 0.013), d * 0.12 + s * 0.15 + (0, 0, 0.02)], [0.0135] * 5, (SOFT, BLACK)[i % 2]))
    wires(b, "roots", L, "root")
    # two thick bundles that lead them, toward the front
    for n_, P, cs in (("a", [(0.12, -0.05, 0.15), (0.15, -0.12, 0.06), (0.13, -0.21, 0.036), (0.18, -0.28, 0.034), (0.255, -0.305, 0.033)], (BLUE,)), ("b", [(-0.12, -0.03, 0.14), (-0.18, -0.08, 0.055), (-0.25, -0.1, 0.034), (-0.32, -0.17, 0.032)], (YELLOW, RED))):
        P = np.array(P); tress(b, "bundle" + n_, P, [0.044, 0.04, 0.037, 0.034, 0.031], "root", (0, 0, 1), f=0.92, strands=6, twist=0.8, n=26, na=36, tones=CABLE); e = P[-1] - P[-2]
        wires(b, "ends" + n_, fray(P[-1], e, 0.11, 0.0145, n=5, wide=0.6, seed=4), "root", surface="metal"); bands(b, "rb" + n_, P[-1] * 0.7 + P[-2] * 0.3, e, 0.0345, "root", cs)


# ==== the arms =======================================================================================================================
def add_arms(b):
    for s, side in ((1, "R"), (-1, "L")):
        m = np.array([s, 1, 1.0]); bone = "arm" + side
        P = np.array([(0.05, -0.02, 0.81), (0.125, -0.03, 0.765), (0.165, -0.045, 0.665), (0.19, -0.065, 0.565), (0.215, -0.085, 0.485)]) * m
        tress(b, "arm" + side, P, [0.032, 0.0365, 0.036, 0.033, 0.026], bone, (0, -1, 0.2), f=0.95, strands=5, twist=2.0 * s, n=34, na=40, tones=CABLE)
        L = []; T = np.gradient(P, axis=0)
        for j, (ph, c) in enumerate(((0.6, COPPER), (3.6, GREY))):
            Q = []
            for i in range(9):
                t = i / 8; p = np.array([np.interp(t, np.linspace(0, 1, 5), P[:, q]) for q in range(3)]); d = unit(*[np.interp(t, np.linspace(0, 1, 5), T[:, q]) for q in range(3)]); a, e = axes(d); w = ph + t * 7.5; Q.append(p + (a * math.cos(w) + e * math.sin(w)) * 0.034)
            L.append((Q, [0.0105] * 9, c))
        # the fingers: four wires that hang and part, bare and lit at their ends
        for i, (dx, dy, l) in enumerate(((-0.045, -0.02, 0.1), (-0.012, -0.045, 0.13), (0.024, -0.02, 0.125), (0.05, 0.012, 0.1))):
            w = P[-1]; q = [w + np.array([0, 0, 0.02]), w + np.array([dx * 0.5 * s, dy * 0.5, -l * 0.4]), w + np.array([dx * 1.15 * s, dy, -l * 0.75]), w + np.array([dx * s, dy * 1.2, -l])]
            L.append((q, [0.0135, 0.0135, 0.0125, 0.0115], SOFT if i % 2 else BLACK)); d = unit(*(q[-1] - q[-2])); b.add(f"tip{side}{i}", tube([q[-1], q[-1] + d * 0.02], [0.0115, 0.0065], seg=8, per=2), SPARK, bone, fuse=False, glow=GLOW)
        wires(b, "armwires" + side, L, bone)
        bands(b, "ab" + side, P[2], P[3] - P[1], 0.0385, bone, (YELLOW, RED) if s > 0 else (BLUE,))


# ==== the crown ======================================================================================================================
# each bough: the way it takes in the drawing's own pixels, how deep it stands, its thickness, and what is at its end
BOUGHS = [
    ([(478, 352), (440, 300), (392, 262), (338, 240), (300, 165), (292, 108)], -0.03, 0.026, "hand"),
    ([(470, 356), (420, 320), (360, 300), (300, 300), (252, 318)], -0.07, 0.022, "spark"),
    ([(470, 362), (428, 344), (376, 344), (330, 352), (296, 366)], 0.03, 0.019, "spark"),
    ([(392, 262), (330, 228), (262, 222), (196, 232)], 0.05, 0.018, "fray"),
    ([(338, 240), (296, 200), (262, 160), (228, 132)], 0.0, 0.0165, "spark"),
    ([(440, 300), (398, 236), (372, 170), (362, 100)], 0.05, 0.02, "spark"),
    ([(372, 170), (412, 130), (440, 92), (449, 58)], 0.07, 0.0155, "spark"),
    ([(398, 236), (420, 180), (412, 128), (408, 84)], 0.11, 0.015, "bare"),
    ([(562, 346), (572, 280), (606, 232), (640, 180), (660, 118)], 0.02, 0.028, "hand"),
    ([(572, 280), (556, 210), (560, 160), (566, 128)], 0.1, 0.0165, "spark"),
    ([(560, 160), (530, 110), (512, 78), (506, 60)], 0.12, 0.015, "spark"),
    ([(580, 340), (640, 320), (706, 322), (770, 290), (824, 262)], -0.06, 0.026, "hand"),
    ([(584, 350), (640, 348), (704, 352), (764, 366)], 0.02, 0.019, "spark"),
    ([(606, 232), (668, 190), (716, 140), (738, 90)], 0.05, 0.0205, "spark"),
    ([(668, 190), (730, 176), (776, 150), (798, 126)], 0.0, 0.0175, "spark"),
    ([(640, 320), (690, 268), (744, 240), (790, 214)], -0.03, 0.0195, "spark"),
    ([(690, 268), (694, 236), (680, 222)], -0.09, 0.0155, "spark"),
    ([(744, 240), (740, 196), (764, 184), (790, 178)], 0.06, 0.0145, "bulb"),
    ([(640, 180), (612, 140), (596, 110), (572, 80)], 0.06, 0.0155, "bare"),
    ([(338, 240), (344, 214), (336, 194)], -0.08, 0.0145, "spark"),
]


def add_crown(b):
    L, F = [], []
    for i, (P, y, r, end) in enumerate(BOUGHS):
        n = len(P); first = i in (0, 1, 2, 5, 8, 11, 12); f = lambda j: y * (smoothstep(0, 0.8, j / (n - 1)) if first else 1.0)
        if not first:                                            # a twig begins inside the bough it leaves
            q = min(((np.hypot(P[0][0] - p[0], P[0][1] - p[1]), g, j) for g, (Q, *_r) in enumerate(BOUGHS) if g != i for j, p in enumerate(Q)), key=lambda q: (q[0], q[1])); Q, yq = BOUGHS[q[1]][0], BOUGHS[q[1]][1]; y0 = yq * smoothstep(0, 0.8, q[2] / (len(Q) - 1)) if q[1] in (0, 1, 2, 5, 8, 11, 12) else yq
            f = lambda j, y0=y0: y0 + (y - y0) * j / (n - 1)
        q = [at(*p, 0.02 + f(j)) for j, p in enumerate(P)]; R = np.interp(np.linspace(0, 1, n), [0, 1], [r, max(r * 0.62, 0.0125)]); L.append((q, R, (BLACK, SOFT, BLACK, GREY)[i % 4])); e = q[-1]; d = unit(*(q[-1] - q[-2]))
        if end == "spark":
            F += fray(e, d, 0.03, 0.0125, n=3, wide=0.7, seed=i); spark(b, f"spark{i}", e + d * 0.034, d, 0.043 if r > 0.0155 else 0.035, "body", seed=i)
        elif end == "hand":
            F += fray(e, d, 0.07, 0.0145, n=5, wide=0.75, seed=i); spark(b, f"spark{i}", e + d * 0.082, d, 0.05, "body", seed=i); bands(b, f"cb{i}", e - d * 0.012, d, R[-1] + 0.004, "body", (SOFT, COPPER))
        elif end == "fray":
            F += fray(e, d, 0.07, 0.0135, n=3, wide=0.8, seed=i)
        elif end == "bulb":
            b.add(f"bulb{i}", ell(e + d * 0.03, (0.021, 0.021, 0.026), sub=2), SPARK, "body", fuse=False, glow=GLOW)
        else:
            F += fray(e, d, 0.034, 0.0115, n=2, wide=0.7, seed=i)
    wires(b, "boughs", L, "body", seg=9, per=4); wires(b, "copper", F, "body", seg=6, per=2, surface="metal")
    for i, j, cs in ((0, 1, (YELLOW, RED)), (8, 1, (YELLOW,)), (11, 1, (RED, BLUE)), (5, 1, (BLUE,))):
        P, y, r, _e = BOUGHS[i]; n = len(P); q = [at(*p, 0.02 + y * smoothstep(0, 0.8, k / (n - 1))) for k, p in enumerate(P)]; bands(b, f"bb{i}", q[j] * 0.55 + q[j - 1] * 0.45, q[j] - q[j - 1], r * 0.98 + 0.004, "body", cs)
    # twigs on each shoulder that end in bare wire
    T = []
    for s in (1, -1):
        m = np.array([s, 1, 1.0])
        for P in ([(0.08, 0.02, 0.8), (0.15, 0.01, 0.765), (0.19, 0.0, 0.775), (0.215, -0.01, 0.8)], [(0.09, 0.03, 0.77), (0.17, 0.04, 0.705), (0.23, 0.03, 0.7), (0.265, 0.02, 0.715)]):
            q = [np.array(p) * m for p in P]; T.append((q, [0.0165, 0.0155, 0.0145, 0.0135], BLACK)); T += fray(q[-1], q[-1] - q[-2], 0.06, 0.013, n=3, wide=0.8, seed=2)
    wires(b, "twigs", T, "body")


# ==== the head: a ball of tangled wire with stars in it ===============================================================================
H, HR = np.array([0.0, -0.085, 0.985]), 0.099


def star4(f, r, u0, v0, turn=0.0, slim=0.34):
    return [(u0 + r * (1.0 if i % 2 == 0 else slim) * math.cos(turn + math.pi / 4 * i), v0 + r * (1.0 if i % 2 == 0 else slim) * math.sin(turn + math.pi / 4 * i)) for i in range(8)]


def add_head(b):
    b.add("ball", ell(H, (HR * 0.9,) * 3), "#17181C", "head"); b.add("neck", tube([(0, 0.0, 0.83), (0, -0.03, 0.89), (0, -0.065, 0.945)], [0.036, 0.033, 0.034]), BLACK, "head")
    L = []; rs = np.random.RandomState(11)
    for i in range(11):
        n = unit(*rs.normal(size=3)); a, c = axes(n); h = rs.uniform(-0.35, 0.35); t = np.linspace(0, 2 * math.pi * 0.86, 12) + rs.uniform(0, 6); R = HR * math.sqrt(1 - h * h)
        L.append(([H + n * h * HR + (a * math.cos(q) + c * math.sin(q)) * R * (0.96 + 0.05 * math.sin(3 * q + i)) for q in t], [0.0095] * 12, (BLACK, SOFT, GREY)[i % 3]))
    # wires that spring out of it and curl
    for i, (x, y, z) in enumerate(((1, -0.2, 0.3), (0.75, 0.1, 0.85), (0.15, -0.1, 1), (-0.5, 0, 0.95), (-1, -0.2, 0.45), (-0.95, -0.2, -0.25), (0.95, -0.2, -0.4), (0.4, 0.8, 0.6), (-0.5, 0.8, 0.3), (0.6, 0.8, -0.2))):
        d = unit(x, y, z); a, c = axes(d); s = a if i % 2 else -a; p = H + d * HR * 0.9; L.append(([p, p + d * 0.032, p + d * 0.05 + s * 0.018, p + d * 0.042 + s * 0.038], [0.01, 0.0095, 0.009, 0.0065], SOFT if i % 2 else BLACK))
    wires(b, "tangle", L, "head", seg=7, per=3)


def eyes(b):
    """The stars in the ball: the two largest shut and glare as eyes do, the lesser ones only burn."""
    def place(u, v):
        d = unit(u, -1, v); x = unit(*np.cross((0, 0, 1.0), d)); y = np.cross(d, x); return H + d * (HR + 0.016), d, x, y
    def lit(name, O, c, h=0.011, colour=SPARKW, back=0.0):
        p, d, x, y = c; n = len(O); f = lambda t, g=1.0: np.array([p + (x * u + y * v) * g + d * t for u, v in O]); m = np.mean(O, 0); mid = p + x * m[0] + y * m[1]
        V = np.vstack([f(-0.012), f(0.0), [mid + d * h], [mid - d * 0.012]]); F = [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)] + [[n + i, n + (i + 1) % n, 2 * n] for i in range(n)] + [[(i + 1) % n, i, 2 * n + 1] for i in range(n)]
        b.add(name, outward((V, F)), None, "head", tint=np.vstack([np.tile(srgb(SPARK), (2 * n, 1)), srgb(colour)[None], srgb(SPARK)[None]]), fuse=False, glow=GLOW)
    so = sibling("somnarna")
    def lay(state):
        for s in (1, -1):
            c = place(0.46 * s + 0.04, 0.1); r = 0.041
            if state == "Open":
                lit(f"star{s}", star4(None, r, 0, 0, 0.12 * s), c)
            elif state == "Fierce":
                O = [(u, min(v, 0.006 + 0.5 * u * s)) for u, v in star4(None, r * 1.05, 0, 0, 0.12 * s)]; lit(f"star{s}", O, c)
            elif state == "Squeeze":
                for q in (1, -1):
                    lit(f"line{s}{q}", so.stroke([(0.03 * s, 0.02 * q), (0.0, 0.011 * q), (-0.026 * s, 0.001 * q)], 0.0125), c, 0.004)
            else:
                g = 1 if state == "Smile" else -1; lit(f"line{s}", so.stroke([(-0.032, -0.008 * g), (0, 0.011 * g), (0.032, -0.008 * g)], 0.0135), c, 0.004)
        for i, (u, v, r) in enumerate(((0.12, 0.72, 0.021), (0.06, -0.5, 0.024), (-0.62, -0.55, 0.016), (0.8, -0.62, 0.017))):
            lit(f"small{i}", star4(None, r, 0, 0, 0.3 * i), place(u, v), 0.008)
    sibling("raitenko").states(b, lay)


def xurkigrove(src, out):
    k = Kit(src, coat="scales"); b = Bird(k)
    add_trunk(b); add_roots(b); add_arms(b); add_crown(b); add_head(b)
    for p in k.parts:
        if p["bone"] == "root":                                  # nothing goes under the ground
            p["V"][:, 2] = np.maximum(p["V"][:, 2], 0.001)
    parts = list(k.parts)
    # the trunk stands in its roots: under the waist it is the ground's more than the body's, and feet and roots shuffle a little
    def stand(Q):
        z = Q[:, 2]; up = smoothstep(0.12, 0.56, z); step = 0.3 * (1 - up) * smoothstep(0.0, 0.09, np.abs(Q[:, 0])); return {"body": up, "leg{s}": step, "root": 1 - up - step}
    def weigh(P, W, bi):
        up = smoothstep(0.12, 0.56, P[:, 2])[:, None]; R = np.zeros_like(W); R[:, bi["root"]] = 1; return W * up + R * (1 - up)
    k.weigh = weigh
    ob = b.build(voxel=0.008, smooth=3, band=0.005, wband=0.04)
    reweigh(b, ob, parts, ("trunk", "bandt", "roots", "plug", "bundle", "ends", "rb"), stand)
    eyes(b)
    k.export(out)


if __name__ == "__main__":
    xurkigrove(*args())
