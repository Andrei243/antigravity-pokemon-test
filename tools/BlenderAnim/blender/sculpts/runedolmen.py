# Runedolmen (No. 2867 of our own, grown from Runerigus) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/runedolmen.py -- <the export's Runedolmen.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/galar/2867-Runedolmen.jpg) and its three views: Runerigus's carved slab become
# a dolmen: two tall slabs that lean together, a great capstone lying on them, which is what a player must see first, red
# runes that burn along every face of all three, and under it the shadow that is its body, risen out of a pool of itself,
# two yellow eyes in a hood that runs up into the dark under the stone, one long arm reaching out past the slab and one
# held low before it.
# `stone` (a slab of rock from sections of eight corners, its flat faces whole and its edges chipped), `runes` (a row of
# carved signs on any flat face) and `wisp` are of use to others.
# Joints: body (0, 0, 0.42), head (0, -0.01, 0.48), arm (0.06, -0.02, 0.42). The stones and the pool ride the body.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, srgb, unit, inside, smoothstep, outward, spline, sibling, args

gl = sibling("glacirune")
Bird, ramp = gl.Bird, gl.ramp
cutout = sibling("totemsight").cutout
ph = sibling("pharaurum")
trace = sibling("colossurk").trace
brush = sibling("lelenui").brush
noise = sibling("borealosaur").noise
lick = sibling("kirinine").lick
eased = sibling("mephitarch").eased

STONE, STONE2, STONE3 = "#7F7B74", "#A19D94", "#464440"            # a face, its lit edges, its underside
CRACK, RUNE, CUT = "#34322F", "#D62B42", "#5B2029"
GLOW = (0.55, 0.03, 0.06)
SHADOW, SHADOW2, WISP = "#121117", "#25242D", "#33313D"
YELLOW, PALE = "#FFE93A", "#FFF9A0"

# Signs as strokes in a box a unit high and 0.6 wide about nought: straight cuts, as a chisel makes them
SIGNS = {
    "R": [[(-0.22, -0.5), (-0.22, 0.5)], [(-0.26, 0.46), (0.24, 0.24), (-0.2, 0.0)], [(-0.12, 0.04), (0.28, -0.5)]],
    "H": [[(-0.26, -0.5), (-0.26, 0.5)], [(0.26, -0.5), (0.26, 0.5)], [(-0.26, 0.2), (0.26, -0.12)]],
    "I": [[(0.0, -0.5), (0.0, 0.5)]],
    "N": [[(-0.26, -0.5), (-0.26, 0.5)], [(0.26, -0.5), (0.26, 0.5)], [(-0.26, 0.3), (0.26, -0.3)]],
    "Y": [[(0.0, -0.5), (0.0, 0.1)], [(-0.3, 0.5), (0.0, 0.05), (0.3, 0.5)]],
    "O": [[(0.0, 0.36), (0.3, 0.0), (0.0, -0.36), (-0.3, 0.0), (0.0, 0.36)]],
    "M": [[(-0.3, -0.5), (-0.3, 0.5), (0.3, 0.0)], [(0.3, -0.5), (0.3, 0.5), (-0.3, 0.0)]],
    "A": [[(-0.2, -0.5), (-0.2, 0.5), (0.28, 0.2)], [(-0.2, 0.16), (0.28, -0.14)]],
    "L": [[(-0.14, -0.5), (-0.14, 0.5), (0.26, 0.14)]],
    "S": [[(0.24, 0.5), (-0.22, 0.12), (0.22, -0.1), (-0.24, -0.5)]],
    "P": [[(-0.2, -0.5), (-0.2, 0.5)], [(-0.2, 0.3), (0.26, 0.04), (-0.2, -0.22)]],
    "V": [[(0.26, 0.5), (-0.24, 0.0), (0.26, -0.5)]],
    "C": [[(0.24, 0.42), (-0.2, 0.42), (-0.2, -0.42), (0.24, -0.42)]],
}


# ==== the stone ================================================================================================================
def stone(b, name, secs, bone, seed=0, ends=(0.012, 0.012), axis=2, down=True):
    """
    A block of rock through sections: (middle, half side, half depth, side axis, depth axis) each. Every corner of a section
    is cut off by a chip of its own size, so the faces stay flat and whole while the edges between them are ragged; ends: how
    far each end is bevelled. Gives a tree to cast its carvings on.
    """
    rs = np.random.RandomState(seed); L = []
    n = len(secs); chip = rs.uniform(0.35, 1.5, (n, 8)) * 0.0125; chip[rs.rand(n, 8) < 0.13] *= 1.9
    def ring(s, c, g=1.0, out=0.0):
        m, a, d, x, y = s; m, x, y = np.array(m, float), unit(*x), unit(*y); a, d = a - out, d - out; R = []
        for i, (sx, sy) in enumerate(((1, -1), (1, 1), (-1, 1), (-1, -1))):
            e, f = c[2 * i] * g, c[2 * i + 1] * g; P = [m + x * sx * a + y * sy * (d - f), m + x * sx * (a - e) + y * sy * d]
            R += P if sx * sy > 0 else P[::-1]
        return np.array(R)
    run = [unit(*(np.array(secs[1][0], float) - secs[0][0])), unit(*(np.array(secs[-1][0], float) - secs[-2][0]))]
    L = [ring(secs[0], chip[0], 1.2, ends[0]) - run[0] * ends[0]] + [ring(s, c) for s, c in zip(secs, chip)] + [ring(secs[-1], chip[-1], 1.2, ends[1]) + run[1] * ends[1]]
    V, F = [], []
    def face(P):
        F.append(list(range(len(V), len(V) + len(P)))); V.extend(P)
    for r0, r1 in zip(L, L[1:]):
        for j in range(8):
            face([r0[j], r0[(j + 1) % 8], r1[(j + 1) % 8], r1[j]])
    face(list(L[0][::-1])); face(list(L[-1])); V = np.array(V); V, F = outward((V, F)); C = np.zeros_like(V)
    for i, f in enumerate(F):
        a = np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]]) + np.cross(V[f[2]] - V[f[0]], V[f[3]] - V[f[0]]); a = unit(*a)
        q = float(a @ unit(0.2, -0.45, 0.87)); edge = i < len(F) - 2 and i % 2 == 1                      # the chips between two faces catch the light
        C[f] = ramp(q + (0.22 if edge else 0), [(-0.8, STONE3), (-0.35, "#5A5752"), (0.1, STONE), (0.6, "#8C8880"), (1.0, STONE2)])
    C = C * (1 + 0.11 * noise(V, 0.5, seed) - 0.05 * noise(V, 1.3, seed + 2))[:, None]
    C *= (0.74 + 0.26 * smoothstep(0.0, 0.16, V[:, 2]))[:, None]
    b.add(name, (V, F), None, bone, tint=np.clip(C, 0, 1), fuse=False, surface="shell")
    return BVHTree.FromPolygons(V.tolist(), F)


def runes(b, name, at, text, places, size, bone, w=0.17, lift=0.0022, turn=0.0):
    """A row of signs cut in a face: text names them, places their middles in the face's u and v, turn leans each."""
    c, s = math.cos(turn), math.sin(turn)
    for i, (ch, (u, v)) in enumerate(zip(text, places)):
        for j, S in enumerate(SIGNS[ch]):
            q = [(u + (x * c - y * s) * size, v + (x * s + y * c) * size) for x, y in S]
            b.add(f"{name}{i}_{j}", cutout(at, trace(q, size * w * 0.42), lift + 0.0003 * j, 0.005, 0.08), RUNE, bone, fuse=False, glow=GLOW, surface="shell")
            ends = [np.array(q[0]), np.array(q[-1])]; way = [ends[0] - q[1], ends[1] - q[-2]]; g = size * w * 0.24                 # the dark of the cut round it
            o = [tuple(ends[0] + way[0] / np.linalg.norm(way[0]) * g)] + q[1:-1] + [tuple(ends[1] + way[1] / np.linalg.norm(way[1]) * g)]
            b.add(f"{name}{i}_{j}d", cutout(at, trace(o, size * w * 0.42 + g), 0.0007 + 0.0002 * j, 0.004, 0.1), CUT, bone, fuse=False, surface="shell")


def cracks(b, name, at, lines, bone, w=0.0052):
    for i, L in enumerate(lines):
        b.add(f"{name}{i}", cutout(at, brush(L, w, 12), 0.0012, 0.004, 0.05), CRACK, bone, fuse=False, surface="shell")


LEAN = math.radians(11.5)
FOOT, TOPX = 0.2, 0.128                                      # a slab's middle at its foot and at its top
SIDEN = np.array([math.cos(LEAN), 0, math.sin(LEAN)])


def add_slabs(b):
    for s, nm in ((1, "R"), (-1, "L")):
        T = np.linspace(0, 1, 9); T[1:-1] += np.random.RandomState(4 + s).uniform(-0.03, 0.03, 7)
        secs = [((s * (FOOT + (TOPX - FOOT) * t), 0.012, 0.012 + 0.556 * t), 0.042 - 0.006 * t, 0.112 - 0.02 * t + 0.004 * math.sin(9 * t + s), (1, 0, 0), (0, 1, 0)) for t in T]
        tree = stone(b, "slab" + nm, secs, "body", seed=11 + s)
        c = np.array([s * (0.5 * (FOOT + TOPX) + 0.04), 0.0, 0.29]); n = SIDEN * (s, 1, 1)
        out = ph.cast_on(tree, n, (0, 0, 1), c)                                            # u to the viewer's right as he looks at it
        f = 1 if s > 0 else -1
        runes(b, "big" + nm, out, "RH", [(-0.008 * f, 0.172), (0.002 * f, 0.082)], 0.082, "body", w=0.15)
        runes(b, "low" + nm, out, "IN", [(0.0, -0.085), (0.008 * f, -0.168)], 0.07, "body", w=0.17)
        for i, (r, w, a0, a1) in enumerate(((0.024, 0.009, 200, 340), (0.043, 0.0085, 205, 335), (0.061, 0.0065, 212, 262), (0.061, 0.0065, 278, 328))):      # the sun going down
            q = np.radians(np.linspace(a0, a1, 7)); b.add(f"sun{nm}{i}", cutout(out, brush([(r * math.cos(a), 0.016 + r * math.sin(a)) for a in q], [w * 0.4, w, w, w, w * 0.4], 12), 0.0022, 0.005, 0.05), RUNE, "body", fuse=False, glow=GLOW, surface="shell")
        b.add("sunheart" + nm, cutout(out, [(0.0085 * math.cos(a), 0.018 + 0.0085 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 8, endpoint=False)], 0.0022, 0.005, 0.05), RUNE, "body", fuse=False, glow=GLOW, surface="shell")
        cracks(b, "crackR" if s > 0 else "crackL", out, [[(-0.055 * f, 0.26), (-0.05 * f, 0.215), (-0.075 * f, 0.18), (-0.07 * f, 0.13)], [(0.078 * f, 0.1), (0.06 * f, 0.065), (0.072 * f, 0.03), (0.05 * f, -0.01)],
                                                               [(-0.082 * f, -0.055), (-0.066 * f, -0.09), (-0.075 * f, -0.14), (-0.05 * f, -0.2)], [(0.084 * f, -0.13), (0.07 * f, -0.15), (0.06 * f, -0.2)]], "body")
        fc = np.array([s * 0.5 * (FOOT + TOPX), -0.1, 0.29]); front = ph.cast_on(tree, (0, -1, 0.03), (0, 0, 1), fc); k = -s * (FOOT - TOPX) / 0.556
        V = [0.2, 0.135, 0.07, 0.005, -0.06, -0.125, -0.19]
        runes(b, "edge" + nm, front, "SLPAVHA" if s > 0 else "ALVPRSO", [(k * v, v) for v in V], 0.045, "body", w=0.2)
        back = ph.cast_on(tree, (0, 1, 0.03), (0, 0, 1), (s * 0.5 * (FOOT + TOPX), 0.1, 0.29))
        runes(b, "back" + nm, back, "YAVIL", [(-k * v, v) for v in (0.19, 0.1, 0.01, -0.08, -0.17)], 0.05, "body", w=0.19)


def add_cap(b):
    X = np.array([-0.275, -0.262, -0.19, -0.11, -0.03, 0.05, 0.13, 0.2, 0.265, 0.278]); half = np.array([0.118, 0.142, 0.156, 0.15, 0.166, 0.168, 0.156, 0.162, 0.14, 0.116])
    top = np.array([0.655, 0.668, 0.682, 0.676, 0.703, 0.705, 0.69, 0.696, 0.674, 0.664]); low = np.array([0.572, 0.564, 0.552, 0.558, 0.55, 0.553, 0.549, 0.558, 0.562, 0.57])
    secs = [((x, 0.0 + 0.006 * math.sin(20 * x), (t + l) / 2), (t - l) / 2, h, (0, 0, 1), (0, 1, 0)) for x, h, t, l in zip(X, half, top, low)]
    tree = stone(b, "capstone", secs, "body", seed=33, ends=(0.012, 0.012))
    front = ph.cast_on(tree, (0, -1, 0), (0, 0, 1), (0, -0.15, 0.628)); xs = np.linspace(-0.225, 0.168, 8)
    runes(b, "capf", front, "YOSMALAC", [(x, -0.004 - 0.2 * x * x) for x in xs], 0.062, "body", w=0.17)
    back = ph.cast_on(tree, (0, 1, 0), (0, 0, 1), (0, 0.15, 0.628))
    runes(b, "capb", back, "LAINRO", [(x, -0.005 - 0.2 * x * x) for x in np.linspace(-0.17, 0.17, 6)], 0.062, "body", w=0.18)
    for s in (1, -1):
        side = ph.cast_on(tree, (s, 0, 0), (0, 0, 1), (s * 0.28, 0, 0.616)); runes(b, f"caps{s}", side, "ILO" if s > 0 else "SPA", [(-0.06, 0), (0.0, 0), (0.06, 0)], 0.048, "body", w=0.19)
    up = ph.cast_on(tree, (0, 0, 1), (0, 1, 0), (0, 0, 0.7))
    cracks(b, "capcrack", up, [[(-0.16, -0.11), (-0.13, -0.05), (-0.15, 0.02), (-0.11, 0.09)], [(0.12, -0.11), (0.1, -0.05), (0.14, 0.03)], [(0.1, -0.05), (0.03, -0.02), (0.0, 0.05)]], "body", 0.006)
    cracks(b, "capcrackf", front, [[(-0.253, 0.03), (-0.248, 0.005), (-0.254, -0.03)], [(0.203, 0.05), (0.2, 0.02), (0.206, -0.02), (0.2, -0.042)]], "body")


# ==== the shadow ===============================================================================================================
HEAD = np.array([0.0, -0.072, 0.488])


def wisp(b, name, pts, r, bone, col=WISP, axis=(0.5, -0.85, 0.1), f=0.55, tip=0.0015):
    V, F = lick(pts, [r * 0.8, r, r * 0.7, tip][:len(pts)] if len(pts) == 4 else list(np.linspace(r, tip, len(pts))), axis, f)
    t = np.clip((V[:, 2] - V[:, 2].min()) / max(np.ptp(V[:, 2]), 1e-6), 0, 1)
    b.add(name, (V, F), None, bone, tint=ramp(t, [(0, SHADOW), (1, col)]), fuse=False, surface="skin")


def add_shadow(b):
    k = b.k
    def lobes(V):
        a = np.arctan2(V[:, 1], V[:, 0]); V = V.copy(); r = 1 + 0.1 * np.sin(5 * a + 0.6) + 0.07 * np.sin(8 * a + 2)
        V[:, 0] *= r; V[:, 1] *= r; return V
    b.add("pool", ell((0, -0.01, 0.014), (0.29, 0.185, 0.022), deform=lobes), SHADOW, "body")
    b.add("skirt", tube([(0, 0.0, 0.02), (0, 0.0, 0.08), (0.004, 0.004, 0.17), (0.0, 0.006, 0.26), (0, -0.004, 0.34)], [0.15, 0.108, 0.082, 0.074, 0.086], seg=24), SHADOW, "body"); V = k.parts[-1]["V"]; V[:, 2] = np.maximum(V[:, 2], 0.004)
    for i, (x, y, rx, ry, h) in enumerate(((0.21, 0.0, 0.085, 0.15, 0.05), (-0.21, 0.0, 0.085, 0.15, 0.05), (0.06, 0.11, 0.1, 0.07, 0.04), (-0.07, -0.13, 0.11, 0.05, 0.03))):      # it wells up round the stones
        V, F = ell((x, y, 0.004), (rx, ry, h)); V[:, 2] = np.maximum(V[:, 2], 0.004); b.add(f"well{i}", (V, F), SHADOW, "body")
    b.add("chest", ell((0, -0.016, 0.385), (0.105, 0.082, 0.085)), SHADOW, "body")
    b.add("hood", ell(HEAD, (0.072, 0.074, 0.084), deform=lambda V: V * np.stack([1 - 0.22 * np.clip(-V[:, 2], 0, 1), np.ones(len(V)), np.ones(len(V))], 1)), SHADOW, "head")
    b.add("neck", tube([(0, -0.055, 0.47), (0, -0.03, 0.43), (0, -0.015, 0.39)], [0.056, 0.07, 0.085]), SHADOW, "body")
    b.add("cowl", tube([(0.045, -0.04, 0.53), (0.072, -0.04, 0.47), (0.095, -0.03, 0.42), (0.1, -0.02, 0.36)], [0.03, 0.028, 0.034, 0.03]), SHADOW, "body", mirror=True)
    b.add("smoke", tube([(0, -0.035, 0.5), (0.0, -0.01, 0.545), (0.0, 0.01, 0.575)], [0.07, 0.085, 0.1], seg=20), SHADOW, "body")
    for i, (x, y) in enumerate(((0.085, -0.075), (-0.09, -0.07), (0.0, -0.1))):                   # smoke that runs along the underside of the stone
        b.add(f"curl{i}", tube([(x * 0.4, y * 0.5, 0.548), (x, y, 0.556), (x * 1.5, y * 1.05, 0.562)], [0.034, 0.024, 0.01]), SHADOW, "body")
    # one arm far out past the slab, one low before it
    b.add("armfar", tube([(-0.075, -0.03, 0.415), (-0.13, -0.105, 0.4), (-0.185, -0.17, 0.365), (-0.225, -0.205, 0.35)], [0.044, 0.036, 0.026, 0.021]), SHADOW, "armL")
    b.add("palmfar", ell((-0.243, -0.217, 0.338), (0.03, 0.022, 0.026)), SHADOW, "armL")
    b.add("armnear", tube([(0.07, -0.035, 0.395), (0.088, -0.1, 0.325), (0.06, -0.155, 0.285), (0.048, -0.175, 0.275)], [0.042, 0.034, 0.025, 0.021]), SHADOW, "armR")
    b.add("palmnear", ell((0.043, -0.19, 0.264), (0.03, 0.022, 0.026)), SHADOW, "armR")
    # folds of a paler dark, so that it is a body and no hole
    def folds(P):
        a = np.arctan2(P[:, 0], -P[:, 1]); q = np.sin(5 * a + 9 * P[:, 2] + 1.4 * np.sin(17 * P[:, 2])); return 0.75 * smoothstep(0.35, 0.95, q) * smoothstep(0.03, 0.1, P[:, 2]) * smoothstep(0.44, 0.3, P[:, 2])
    b.paint(folds, WISP, on=["skirt", "chest"])
    b.paint(lambda P: 0.8 * smoothstep(0.02, 0.034, P[:, 2]) * smoothstep(0.16, 0.24, np.hypot(P[:, 0], P[:, 1] * 1.6)), SHADOW2, on=["pool"])
    b.paint(lambda P: 0.55 * smoothstep(0.02, 0.07, P[:, 0] * 0.8 + (P[:, 2] - 0.5)) * inside(P[:, 2] - 0.56, 0.01), SHADOW2, on=["hood"])


def hand(b, name, wrist, d, side, up, bone, L=0.085, spread_=0.55):
    """Four long hooked claws and a thumb out of a palm of shadow."""
    d, side, up = unit(*d), unit(*side), unit(*up); w = np.array(wrist, float)
    for i, q in enumerate((-1.0, -0.35, 0.3, 0.95)):
        e = unit(*(d + side * q * spread_)); l = L * (1.0 - 0.12 * abs(q)); p = w + side * q * 0.018
        P = [p, p + e * l * 0.42 + up * l * 0.12, p + e * l * 0.78 - up * l * 0.02, p + e * l * 0.92 - up * l * 0.36]
        b.add(f"{name}{i}", outward(tube(P, [0.0125, 0.0112, 0.0085, 0.0012], seg=8, per=4)), SHADOW2 if i % 2 else "#1B1A21", bone, fuse=False, surface="skin")
    P = [w - side * 0.016, w - side * 0.042 + d * 0.012, w - side * 0.05 + d * 0.036 - up * 0.02]
    b.add(name + "t", outward(tube(P, [0.012, 0.01, 0.0012], seg=8, per=4)), SHADOW2, bone, fuse=False, surface="skin")


def add_smoke(b):
    hand(b, "clawfar", (-0.252, -0.226, 0.333), (-0.5, -0.5, -0.55), (0.6, -0.75, 0.1), (-0.5, -0.45, 0.75), "armL")
    hand(b, "clawnear", (0.04, -0.2, 0.256), (-0.12, -0.5, -0.85), (0.95, -0.2, 0.0), (-0.1, -0.85, 0.5), "armR", spread_=0.42)
    for i, (P, r_, bone) in enumerate(((((-0.1, -0.06, 0.435), (-0.15, -0.11, 0.432), (-0.2, -0.15, 0.412), (-0.255, -0.17, 0.428)), 0.014, "armL"), (((-0.16, -0.14, 0.4), (-0.21, -0.185, 0.385), (-0.25, -0.2, 0.372), (-0.29, -0.2, 0.39)), 0.012, "armL"),
                                      (((0.085, -0.05, 0.43), (0.12, -0.085, 0.4), (0.13, -0.12, 0.36), (0.15, -0.15, 0.362)), 0.014, "armR"))):
        wisp(b, f"trail{i}", P, r_, bone, axis=(0.3, -0.5, 0.8), f=0.6)
    # tongues of the pool that lick up the stones, lying on them
    for i, (x, y, dy, h, n) in enumerate(((0.247, -0.05, 0.03, 0.12, (1, 0, 0.2)), (0.25, 0.06, -0.025, 0.09, (1, 0, 0.2)), (0.2, -0.106, 0.0, 0.085, (0, -1, 0)), (0.2, 0.128, 0.0, 0.1, (0, 1, 0)),
                                          (-0.247, -0.04, 0.03, 0.095, (-1, 0, 0.2)), (-0.25, 0.06, -0.03, 0.12, (-1, 0, 0.2)), (-0.2, -0.106, 0.0, 0.07, (0, -1, 0)), (-0.2, 0.128, 0.0, 0.085, (0, 1, 0)))):
        n = unit(*n); lean = -0.2 * abs(n[0]) * np.sign(x); u = np.array([0.0 if abs(n[0]) > 0.5 else 1.0, 1.0 if abs(n[0]) > 0.5 else 0.0, 0]); q = lambda t, a: np.array([x + lean * h * t * 1.0, y + dy * t, h * t + 0.006]) + u * a
        V, F = lick([q(0, 0), q(0.35, 0.014), q(0.7, -0.006), q(1.05, 0.013)], [0.046, 0.032, 0.016, 0.0015], n, 0.26); V[:, 2] = np.maximum(V[:, 2], 0.004); t = np.clip(V[:, 2] / h, 0, 1)
        b.add(f"tongue{i}", (V, F), None, "body", tint=ramp(t, [(0, SHADOW), (1, SHADOW2)]), fuse=False, surface="skin")
    for i, (a, l) in enumerate(((-62, 0.08), (-108, 0.07), (200, 0.05), (-20, 0.05), (95, 0.08), (62, 0.08), (130, 0.07))):
        q = math.radians(a); d = np.array([math.cos(q), math.sin(q), 0]); p = d * (0.26, 0.165, 0) + (0, -0.01, 0.012); n = np.array([-d[1], d[0], 0])
        V, F = lick([p, p + d * l * 0.45 + n * 0.016, p + d * l * 0.8 - n * 0.006, p + d * l * 1.1 + n * 0.014], [0.026, 0.02, 0.011, 0.0015], (0, 0, 1), 0.42); V[:, 2] = np.maximum(V[:, 2], 0.0)
        b.add(f"run{i}", (V, F), SHADOW, "body", fuse=False, surface="skin")


def eyes(b):
    P, F, _ = b.k.surfaces[b.k.name]; tree = BVHTree.FromPolygons(P.tolist(), F); p, n = [], []
    for s in (1, -1):
        d = unit(0.3 * s, -1, 0.04); q = tree.ray_cast(tuple(HEAD + np.array([0.0315 * s, 0, 0.01]) + d * 0.3), tuple(-d)); p.append(np.array(q[0])); n.append(d)
    O = [(-1.1, -0.5), (-0.55, -0.62), (0.0, -0.5), (0.45, -0.12), (1.2, 0.95), (0.35, 0.78), (-0.25, 0.52), (-0.7, 0.05)]
    look = lambda u, v: ramp(np.hypot(u * 0.8 + 0.05, v * 1.1), [(0, PALE), (0.45, YELLOW), (1.0, "#F2C81E")])
    ph.eyes5(b, b.k.name, list(zip(p, n)), (0.029, 0.021), O, look, SHADOW, "#D8BE2C", glass=look, glow=(0.9, 0.75, 0.1), lw=0.2, cut=(0.12, 0.62), gin=0.98)


def runedolmen(src, dst):
    k = Kit(src, coat="shell"); b = Bird(k)
    add_shadow(b); add_slabs(b); add_cap(b); add_smoke(b)
    for p in k.parts:
        if p["fuse"]:
            p["surface"] = "skin"
    ob = b.build(voxel=0.0062, smooth=4, band=0.006, wband=0.035)
    eyes(b)
    for bone in ("armL", "armR"):                                  # raised by half, or the claws go through the stone
        eased(ob, bone, "body", 0.4)
    k.export(dst)


if __name__ == "__main__":
    runedolmen(*args())
