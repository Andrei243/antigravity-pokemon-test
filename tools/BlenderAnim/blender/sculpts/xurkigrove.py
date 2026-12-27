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
    for j, (i, da, r, c) in enumerate(((0, 0.05, 0.0135, GREY), (1, 0.05, 0.009, COPPER), (2, 0.052, 0.0135, SOFT), (1, -0.05, 0.0135, GREY), (0, -0.045, 0.0085, COPPER))):
        P = np.array(trunk_line(i, n=11, z0=0.1, z1=0.84)); o = P.copy(); o[:, 2] = 0; o /= np.linalg.norm(o, axis=1, keepdims=True); s = np.stack([-o[:, 1], o[:, 0], 0 * o[:, 0]], 1); L.append((P + o * 0.034 + s * da * 0.8 + np.array([0, 0, 0.012]) * (j % 2), [r] * 11, c))
    wires(b, "trunkwires", L, "body")
    for n_, i, q, cs in (("ta", 0, 4, (YELLOW, RED)), ("tb", 1, 3, (YELLOW, RED, BLUE)), ("tc", 2, 5, (BLUE, YELLOW)), ("td", 0, 6, (RED, YELLOW))):
        P = np.array(trunk_line(i)); bands(b, "band" + n_, P[q], P[q + 1] - P[q - 1], [0, 0, 0, 0.052, 0.048, 0.046, 0.045][q] + 0.003, "body", cs)


# ==== the roots ======================================================================================================================
def add_roots(b):
    """Many thin cables that come out of the feet at different heights, heave over one another and run out along the ground."""
    L, rs = [], np.random.RandomState(7)
    N = 25
    for i in range(N):
        q = math.radians(-96 + 360 * i / N + rs.uniform(-5, 5)); wide = abs(math.cos(q)); d = np.array([math.cos(q), math.sin(q) * 0.84, 0]); s = np.array([-d[1], d[0], 0]) * (1 if i % 2 else -1)
        Ln = (0.36 + 0.14 * wide) * rs.uniform(0.82, 1.06); sw = rs.uniform(0.035, 0.07); r = (0.0125, 0.0105, 0.0115, 0.0098)[i % 4]; hump = (0.085, 0.03, 0.06, 0.02, 0.045)[i % 5]; z0 = (0.27, 0.16, 0.22, 0.13)[i % 4] if wide > 0.4 else 0.12
        P = [d * 0.055 + (0, 0, z0), d * 0.125 + s * sw * 0.2 + (0, 0, z0 * 0.42 + 0.01), d * Ln * 0.48 + s * sw * 0.9 + (0, 0, hump), d * Ln * 0.66 + s * sw * 0.45 + (0, 0, r + hump * 0.25), d * Ln * 0.84 - s * sw * 0.6 + (0, 0, r + 0.002), d * Ln + s * sw * 0.15 + (0, 0, r)]
        L.append((P, np.array([1.2, 1.15, 1.05, 1, 0.95, 0.9]) * r, (BLACK, SOFT, BLACK, GREY)[i % 4])); e = unit(*(P[-1] - P[-2]))
        if i % 4 == 1:
            plug(b, f"plug{i}", P[-1], (e[0], e[1], 0), 0.0135, "root")
        elif i % 4 == 3:
            L += fray(P[-1], (e[0], e[1], 0.12), 0.05, 0.0088, seed=i, wide=0.6)
        elif i % 4 == 0:                                         # it forks before its end
            g = unit(*(e - s * 0.9)); w = np.array(P[3]) * 0.4 + np.array(P[4]) * 0.6; L.append(([w, w + g * 0.05, w + g * 0.1 + e * 0.03 + (0, 0, 0.004), w + g * 0.13 + e * 0.07], [r * 0.9, r * 0.88, r * 0.82, r * 0.78], SOFT))
    wires(b, "roots", L, "root", per=4)
    # three bundles that lead them, slim, bound with bands and frayed at their ends
    for n_, P, cs in (("a", [trunk_line(0)[2], (0.14, -0.1, 0.1), (0.135, -0.21, 0.04), (0.19, -0.285, 0.032), (0.28, -0.305, 0.028)], (BLUE,)), ("b", [trunk_line(1)[2], (-0.175, -0.07, 0.085), (-0.27, -0.1, 0.034), (-0.36, -0.17, 0.028)], (YELLOW, RED)), ("c", [trunk_line(2)[2], (0.08, 0.165, 0.085), (0.19, 0.21, 0.032), (0.27, 0.27, 0.028)], (YELLOW,))):
        P = np.array(P); tress(b, "bundle" + n_, P, [0.038, 0.034, 0.03, 0.027, 0.024], "root", (0, 0, 1), f=0.92, strands=5, twist=0.8, n=24, na=30, tones=CABLE); e = P[-1] - P[-2]
        wires(b, "ends" + n_, fray(P[-1], e, 0.085, 0.0095, n=5, wide=0.65, seed=4), "root", surface="metal"); bands(b, "rb" + n_, P[-1] * 0.7 + P[-2] * 0.3, e, 0.0285, "root", cs)


# ==== the arms =======================================================================================================================
def add_arms(b):
    """Each arm is four cables plaited round nothing, so that its edge is a plait's, and at the wrist they part into five long
    wires that hang apart, bare and alight at their ends."""
    for s, side in ((1, "R"), (-1, "L")):
        m = np.array([s, 1, 1.0]); bone = "arm" + side
        P = np.array([(0.045, -0.01, 0.815), (0.125, -0.02, 0.775), (0.185, -0.035, 0.69), (0.225, -0.055, 0.59), (0.25, -0.075, 0.5)]) * m; C = spline(P, n=15); T = np.gradient(C, axis=0); L = []; W = np.interp(np.linspace(0, 1, 15), [0, 0.3, 0.8, 1], [0.019, 0.0215, 0.0185, 0.011])
        for j, (r, c) in enumerate(((0.0165, BLACK), (0.0155, GREY), (0.0165, SOFT), (0.0085, COPPER))):
            Q = []
            for i, (p, d) in enumerate(zip(C, T)):
                a, e = axes(unit(*d)); w = j * math.pi / 2 + s * i / 14 * 8.6; Q.append(p + (a * math.cos(w) + e * math.sin(w)) * W[i] * (1.22 if j == 3 else 1.0))
            L.append((Q, [r] * 15, c))
        # the fingers
        for i, (dx, dy, l) in enumerate(((-0.078, -0.03, 0.105), (-0.036, -0.065, 0.15), (0.01, -0.02, 0.172), (0.052, -0.06, 0.15), (0.092, 0.012, 0.108))):
            w = P[-1]; q = [w + np.array([-0.012 * s, 0.004, 0.05]), w + np.array([dx * 0.12 * s, dy * 0.2, -0.004]), w + np.array([dx * 0.8 * s, dy * 0.7, -l * 0.36]), w + np.array([dx * 0.86 * s, dy, -l * 0.7]), w + np.array([dx * 1.05 * s, dy * 1.15, -l])]
            L.append((q, [0.0125, 0.012, 0.0105, 0.0098, 0.0092], (BLACK, SOFT, BLACK, GREY, SOFT)[i])); d = unit(*(q[-1] - q[-2])); b.add(f"tip{side}{i}", tube([q[-1], q[-1] + d * 0.018], [0.0098, 0.0062], seg=8, per=2), SPARK, bone, fuse=False, glow=GLOW)
        wires(b, "armwires" + side, L, bone, per=3)
        bands(b, "ab" + side, C[6], C[7] - C[5], 0.0395, bone, (YELLOW, RED) if s > 0 else (BLUE,))


# ==== the crown ======================================================================================================================
def art(px, py, y=0.0):
    """A place of the crown in the drawing's own pixels (768 of them), a little wider than drawn: neither camera of the game
    stands square before it."""
    return np.array([(px - 392) * 1.25 * 0.001653, y, (768 - py) * 0.001653])


# each limb: its name, the limb it forks from ("" for the trunk), its way in the drawing's pixels after the fork, how deep its end
# stands, its thickness at the root and at the end, and what is there: a hand of bare wires with a great spark, a spark, bare wire,
# a plug or a bulb
LIMBS = [
    ("a", "", [(352, 272), (334, 240), (300, 221), (262, 209), (240, 186), (233, 158), (237, 128), (239, 98)], 0.03, 0.021, 0.0135, "hand"),
    ("a1", "a", [(252, 202), (218, 183), (190, 170), (165, 166), (149, 171)], -0.02, 0.0115, 0.009, "bare"),
    ("a2", "a", [(276, 213), (246, 205), (222, 186), (205, 150), (182, 114)], 0.13, 0.0115, 0.0085, "spark"),
    ("a3", "a2", [(222, 186), (196, 166), (182, 150)], 0.2, 0.0095, 0.0085, "plug"),
    ("b", "", [(354, 276), (322, 243), (291, 226), (281, 195), (279, 160), (290, 125), (325, 92), (358, 68), (372, 50)], 0.1, 0.0175, 0.0085, "spark"),
    ("b1", "b", [(318, 97), (331, 76), (336, 52)], 0.18, 0.0095, 0.008, "spark"),
    ("b2", "b", [(283, 145), (293, 114), (286, 88), (272, 72)], 0.03, 0.0095, 0.008, "spark"),
    ("b3", "b", [(300, 113), (315, 92), (309, 62)], 0.13, 0.0085, 0.0075, "bare"),
    ("c", "b", [(281, 195), (264, 152), (250, 124), (226, 112), (208, 98)], 0.17, 0.011, 0.008, "bare"),
    ("c1", "c", [(262, 148), (262, 128), (257, 102)], 0.23, 0.0085, 0.0075, "spark"),
    ("d", "", [(348, 276), (314, 254), (280, 246), (244, 240), (222, 216), (200, 203)], 0.0, 0.0145, 0.0085, "spark"),
    ("d1", "d", [(280, 246), (246, 256), (220, 242), (194, 237)], 0.12, 0.0105, 0.0085, "spark"),
    ("d2", "d", [(306, 252), (280, 268), (254, 266), (228, 276)], -0.05, 0.0105, 0.0085, "spark"),
    ("e", "", [(356, 262), (328, 218), (308, 182), (303, 146), (318, 122), (336, 100)], 0.18, 0.0135, 0.008, "bare"),
    ("e1", "e", [(304, 150), (336, 112), (360, 93), (382, 77)], 0.24, 0.0095, 0.008, "spark"),
    ("h", "", [(404, 268), (420, 218), (446, 186), (470, 160), (478, 130), (487, 94)], 0.05, 0.022, 0.014, "hand"),
    ("h1", "h", [(468, 162), (458, 120), (450, 78), (426, 52)], 0.16, 0.0125, 0.008, "bare"),
    ("h2", "h1", [(456, 112), (466, 88), (465, 62)], 0.21, 0.0085, 0.0075, "bare"),
    ("h3", "h", [(428, 205), (440, 172), (436, 134), (425, 106)], 0.12, 0.0105, 0.008, "spark"),
    ("h4", "h3", [(438, 150), (412, 122), (399, 100)], 0.2, 0.0085, 0.008, "bulb"),
    ("h5", "h", [(478, 132), (502, 108), (528, 90)], -0.01, 0.0105, 0.008, "bare"),
    ("i", "", [(436, 268), (478, 245), (528, 246), (560, 233), (584, 212), (600, 203)], -0.04, 0.0185, 0.013, "hand"),
    ("j", "", [(428, 262), (456, 232), (492, 204), (519, 170), (526, 130), (540, 102), (547, 78)], 0.13, 0.0165, 0.0085, "spark"),
    ("j1", "j", [(524, 152), (550, 130), (574, 112), (592, 96)], 0.05, 0.0105, 0.008, "spark"),
    ("j2", "j1", [(546, 134), (568, 134), (588, 130)], 0.13, 0.009, 0.0085, "bulb"),
    ("j3", "j1", [(546, 134), (556, 118), (555, 106)], -0.02, 0.0085, 0.008, "bare"),
    ("j4", "j", [(494, 202), (500, 150), (517, 120)], 0.22, 0.0095, 0.008, "spark"),
    ("k", "i", [(470, 249), (506, 222), (546, 214), (570, 196), (584, 172)], 0.06, 0.0125, 0.0085, "spark"),
    ("k1", "k", [(512, 220), (526, 188), (550, 168), (566, 154)], 0.16, 0.0095, 0.008, "bare"),
    ("k2", "k", [(484, 238), (497, 196), (502, 170)], 0.0, 0.0095, 0.008, "spark"),
    ("l", "", [(434, 276), (478, 263), (520, 269), (548, 274), (568, 274)], 0.04, 0.014, 0.009, "spark"),
    ("l1", "l", [(500, 266), (532, 254), (562, 258)], 0.13, 0.0095, 0.0085, "bare"),
]


def add_crown(b):
    L, F, line = [], [], {}
    for i, (name, parent, P, y, r0, r1, end) in enumerate(LIMBS):
        n = len(P)
        if parent:                                               # a twig begins inside the limb it leaves
            Q = line[parent]; p0 = Q[((Q - art(*P[0]))[:, [0, 2]] ** 2).sum(1).argmin()]
        else:
            p0 = art(*P[0], 0.02)
        q = [p0] + [art(*p, p0[1] + (y - p0[1]) * smoothstep(0, 0.9, (j + 1) / (n - 1))) for j, p in enumerate(P[1:])]; q[1:] = [np.array(p) for p in q[1:]]
        line[name] = spline(q, per=10); L.append((q, np.linspace(r0, r1, n), (BLACK, SOFT, BLACK, GREY)[i % 4])); e = q[-1]; d = unit(*(line[name][-1] - line[name][-5]))
        if end == "hand":
            F += fray(e, d, 0.058, 0.0098, n=5, wide=0.8, seed=i); spark(b, f"spark{i}", e + d * 0.07, d, 0.05, "body", points=8, seed=i); bands(b, f"cb{i}", e - d * 0.012, d, r1 + 0.003, "body", (SOFT, COPPER))
        elif end == "spark":
            F += fray(e, d, 0.024, 0.0078, n=2, wide=0.6, seed=i); spark(b, f"spark{i}", e + d * 0.028, d, 0.037, "body", seed=i)
        elif end == "bulb":
            b.add(f"bulb{i}", ell(e + d * 0.018, (0.0165, 0.0165, 0.021), sub=2), SPARK, "body", fuse=False, glow=GLOW)
        elif end == "plug":
            plug(b, f"cplug{i}", e, d, 0.0105, "body")
        else:
            F += fray(e, d, 0.036, 0.0078, n=3, wide=0.8, seed=i)
    wires(b, "boughs", L, "body", seg=8, per=4); wires(b, "copper", F, "body", seg=6, per=2, surface="metal")
    for name, t, cs in (("a", 0.4, (YELLOW, RED)), ("h", 0.36, (YELLOW,)), ("i", 0.22, (RED, BLUE)), ("b", 0.16, (BLUE,))):
        Q = line[name]; j = int(t * len(Q)); r0, r1 = next((q[4], q[5]) for q in LIMBS if q[0] == name); bands(b, "bb" + name, Q[j], Q[j + 1] - Q[j - 1], r0 + (r1 - r0) * t + 0.0045, "body", cs)
    # twigs under each shoulder that fork into three
    T = []
    for s in (1, -1):
        m = np.array([s, 1, 1.0])
        for g, P in enumerate(([(0.06, 0.03, 0.815), (0.14, 0.03, 0.765), (0.19, 0.02, 0.765), (0.222, 0.01, 0.8)], [(0.07, 0.04, 0.77), (0.16, 0.05, 0.705), (0.225, 0.04, 0.69), (0.275, 0.03, 0.715)])):
            q = [np.array(p) * m for p in P]; T.append((q, [0.0125, 0.0115, 0.0105, 0.01], (BLACK, SOFT)[g])); e, d = q[-1], unit(*(q[-1] - q[-2])); a, c = axes(d); up = unit(*np.cross(d, (0, 1.0, 0)))
            for h, (w, l) in enumerate(((0.75, 0.05), (0.05, 0.062), (-0.7, 0.05))):
                T.append(([e - d * 0.008, e + d * l * 0.4 + up * l * w * 0.55, e + d * l + up * l * w], [0.0088, 0.0082, 0.0076], BLACK)); f = T[-1][0]; b.add(f"tt{s}{g}{h}", ell(f[-1] + d * 0.004, (0.0092,) * 3, sub=1), SPARK, "body", fuse=False, glow=GLOW)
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
