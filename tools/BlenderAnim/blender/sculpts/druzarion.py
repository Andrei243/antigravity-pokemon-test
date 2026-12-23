# Druzarion (No. 2703 of our own, grown from Carbink) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/druzarion.py -- <the export's Druzarion.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/kalos/2703-Druzarion.jpg): Carbink grown into a whole geode: a great round
# boulder of cracked slabs split open down its front on a cave of lit violet crystals; over the cave two crags of stone
# like a hooked brow, a violet light in the dark under each; its crown of blue crystals grown to a stand of a dozen, two
# arms of crystal at its sides and two stubs of stone for feet. It hovers, as Carbink does, so the feet hang.
# Importable: shell (an egg cut into slabs of stone, those named left out) and gem (a six-sided crystal whose colour runs
# to its point).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, hull, srgb, inside, smoothstep, unit, spread, outward, sibling, args

g_ = sibling("glacirune"); Bird, ramp = g_.Bird, g_.ramp
faced = sibling("regimonolith").faced
so = sibling("somnarna"); states = sibling("raitenko").states

STONE = ("#9A9993", "#7D7B76", "#55524E"); CLEFT, CLEFT2 = "#3B3837", "#4B4846"
CAVE, CAVE2 = "#2A1746", "#5A2FA6"
VIOLET = [(0, "#34137E"), (0.35, "#6A32CC"), (0.75, "#A45CF0"), (1, "#E0A0FF")]
VIOLET2 = [(0, "#411A92"), (0.4, "#8342DE"), (0.75, "#C680FA"), (1, "#F6D0FF")]
BLUE = [(0, "#8A7BE0"), (0.25, "#7389DC"), (0.5, "#55B4E4"), (1, "#86E6F3")]
BLUE2 = [(0, "#7F74DA"), (0.3, "#5A84D8"), (0.6, "#5CC2E8"), (1, "#B2F3F8")]
ARM = [(0, "#5AB6E6"), (0.45, "#4E97DC"), (0.75, "#6D86DE"), (1, "#A78BF0")]
C, R = np.array([0, 0.005, 0.272]), np.array([0.176, 0.152, 0.18])
HOLE = unit(0.05, -1.0, -0.175)


def gem(b, name, p, d, L, w, stops, bone="body", seed=0, glow=None, sink=0.15, neck=0.72, tip=0.3, flat=0.86, face=(0.52, -0.85, 0.17), merge=2.0):
    """A crystal standing out of p along d: six sides, a little wider toward its shoulder, a point cut aslant; stops its
    colours from root to point, each face its own shade."""
    rs = np.random.RandomState(seed + 11); p, d = np.array(p, float), unit(*d); n = np.array(face, float); n = n - d * (n @ d); n = unit(*n) if np.linalg.norm(n) > 1e-3 else unit(*np.cross(d, (1, 0.2, 0))); x = np.cross(d, n); P = []
    a0 = rs.uniform(-0.25, 0.25); q = x * rs.uniform(-0.28, 0.28) + n * rs.uniform(-0.1, 0.28)
    for f, s in ((-sink, neck), (1 - tip, 1.0)):
        for j in range(6):
            a = math.pi / 3 * j + math.pi / 6 + a0; e = x * math.cos(a) + n * math.sin(a) * flat
            P.append(p + d * L * f + e * w * s - d * L * tip * 0.35 * (e @ q) * (f > 0) * 3)
    V, F = hull(P + [p + d * L + q * w], merge=merge); t = np.clip((V - p) @ d / L, 0, 1); T = ramp(t, stops)
    for f in F:
        m = np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]]); m = m / max(np.linalg.norm(m), 1e-12)
        T[f] *= (0.86 + 0.42 * (m @ unit(-0.45, -0.35, 0.8)) if glow else 0.84 + 0.2 * (m @ unit(-0.35, -0.55, 0.75))) + 0.07 * rs.uniform(-1, 1)
    b.add(name, (V, F), None, bone, tint=np.clip(T, 0, 1), fuse=False, surface="shell", **({"glow": glow} if glow else {}))


def shell(b, name, c, r, seeds, skip, tones, bone, thick=0.2, gap=0.05, rough=0.05, seed=0, out_=None):
    """An egg (centre c, half sizes r) cut into slabs of stone, one round each seed direction, dark clefts between them;
    skip(i, direction) leaves one out; out_(direction): how far a slab stands, 1 the egg's own."""
    rs = np.random.RandomState(seed); S = np.array([unit(*s) for s in seeds]); c, r = np.array(c, float), np.array(r, float)
    for i, s in enumerate(S):
        if skip(i, s):
            continue
        x = unit(*np.cross((0.1, 0.2, 1), s)); y = np.cross(s, x); G = [np.array(q, float) for q in ((-3, -3), (3, -3), (3, 3), (-3, 3))]
        for j, t in enumerate(S):                                      # cut by the plane midway to every other seed
            if j != i and s @ t > -0.2:
                m = s - t; h = np.array([m @ x, m @ y]); k = m @ s; Q = []
                for p, q in zip(G, G[1:] + G[:1]):
                    u, v = p @ h + k, q @ h + k
                    if u >= 0:
                        Q.append(p)
                    if u * v < 0:
                        Q.append(p + (q - p) * u / (u - v))
                G = Q
        G = np.array(G); mid = G.mean(0); E = []
        for p, q in zip(G, np.roll(G, -1, 0)):                          # its edges broken once or twice
            l = np.linalg.norm(q - p); E.append(p)
            if l > 0.22:
                for f in ((0.5,) if l < 0.5 else (0.33, 0.68)):
                    E.append(p + (q - p) * (f + rs.uniform(-0.08, 0.08)) + (mid - p) * rs.uniform(0.0, 0.1))
        E = np.array(E); lift = (out_(s) if out_ else 1.0) + rs.uniform(-0.02, 0.03); tilt = rs.uniform(-0.05, 0.05, 2); P = []
        place = lambda g, f: (lambda e: c + e / math.sqrt(((e / 1.0) ** 2).sum()) * r * f)(s + x * g[0] + y * g[1])
        for g in E:
            g = mid + (g - mid) * (1 - gap); h = 1 + (g - mid) @ tilt
            P += [place(g, 1 - thick), place(g, (lift - 0.035) * h), place(mid + (g - mid) * rs.uniform(0.6, 0.8), (lift + rs.uniform(-0.2, 1) * rough) * h)]
        V, F = hull(P, merge=9.0)
        b.add(f"{name}{i}", (V, F), None, bone, tint=faced(V, F, tones, seed + i, wild=0.045), fuse=False, surface="shell")


def around(a, up):
    """The direction a degrees round from the front toward +X, up degrees above level."""
    a, u = math.radians(a), math.radians(up); return np.array([math.sin(a) * math.cos(u), -math.cos(a) * math.cos(u), math.sin(u)])


def add_core(b):
    x = unit(*np.cross((0, 0, 1.0), HOLE)); y = np.cross(HOLE, x)
    def dent(V):
        q = np.arccos(np.clip(V @ unit(*(HOLE / R * 0.16)), -1, 1)); return V * (1 - 0.52 * np.exp(-(q / 0.58) ** 4))[:, None]
    b.add("core", ell(C, R * 0.86, deform=dent, sub=5), CLEFT, "body")
    def cave(P):
        d = (P - C) / R; d /= np.linalg.norm(d, axis=1, keepdims=True); return inside(np.arccos(np.clip(d @ unit(*(HOLE / R * 0.16)), -1, 1)) - 0.8, 0.05)
    b.add("socket", ell(C + around(24, 25) * R * 0.86, (0.034, 0.024, 0.032)), "#2E2833", "body", mirror=True)
    b.paint(cave, CAVE2, on=["core"])
    b.paint(lambda P: inside(np.hypot((P - C) @ x, (P - C) @ y) - 0.052, 0.03) * (P[:, 1] < 0), CAVE)


def add_stone(b):
    rs = np.random.RandomState(27); h = HOLE; x = unit(*np.cross((0, 0, 1.0), h)); y = np.cross(h, x)
    S = [h * math.cos(q) + (x * math.cos(a) + y * math.sin(a)) * math.sin(q) for q, n, o in ((0.0, 1, 0), (0.49, 5, 0.3)) for a in (2 * math.pi * np.arange(n) / n + o)]
    m = len(S); n = 10
    for i in range(n):
        a = math.pi / 2 + 2 * math.pi * (i + 0.5) / n; q = 1.09 + 0.07 * rs.uniform(-1, 1) - 0.06 * math.cos(2 * a); S.append(h * math.cos(q) + (x * math.cos(a) + y * math.sin(a)) * math.sin(q))
    for d in spread(46, 0.4):
        if np.arccos(np.clip(d @ h, -1, 1)) > 1.46:
            S.append(unit(*(d + 0.13 * rs.normal(size=3))))
    brow = lambda s: s[1] < -0.2 and 0.24 < s[2] < 0.86 and abs(s[0] - 0.02) < 0.52
    shell(b, "slab", C, R, S, lambda i, s: i < m or brow(s), STONE, "body", seed=5)
    # the crags of its brow: a hood over each eye that comes down in a hooked point between it and the split
    def crag(name, P, seed, tones=STONE):
        V, F = hull([C + around(a, u) * R * f for a, u, f in P], merge=8.0); b.add(name, (V, F), None, "body", tint=faced(V, F, tones, seed, wild=0.045), fuse=False, surface="shell")
    for s, o in ((1, 0), (-1, 9)):
        m_ = lambda P: [(s * a + 3, u, f) for a, u, f in P]
        crag(f"crown{s}", m_([(1.5, 74, 1.0), (2, 58, 1.1), (2.5, 46, 1.14), (22, 38, 1.17), (40, 42, 1.12), (56, 52, 1.05), (50, 68, 1.0), (4, 48, 0.8), (40, 44, 0.8), (30, 62, 1.07), (10, 52, 1.13)]), 1 + o)
        crag(f"beak{s}", m_([(2.5, 49, 0.86), (2.5, 47, 1.14), (15, 43, 1.15), (13.5, 32, 1.13), (11, 18, 1.15), (7, 6, 1.12), (3, 15, 1.13), (2.5, 30, 1.17), (7, 9, 0.9), (13, 38, 0.86)]), 2 + o)
        crag(f"lid{s}", m_([(12, 47, 0.9), (12, 45, 1.14), (13, 30.5, 1.12), (24, 33, 1.13), (38, 36, 1.1), (48, 30, 1.05), (46, 43, 1.02), (26, 42, 1.13), (30, 49, 1.05), (44, 42, 0.86), (15, 34, 0.98)]), 3 + o)
        crag(f"cheek{s}", m_([(14.5, 5, 1.08), (17, 13.5, 1.05), (32, 15.5, 1.07), (52, 24, 1.06), (54, 8, 1.06), (40, 5, 1.1), (24, 1, 1.12), (15, -3, 1.12), (20, 4, 0.84), (50, 12, 0.84), (34, 8, 1.14)]), 4 + o)
        crag(f"temple{s}", m_([(49, 26, 1.07), (52, 44, 1.02), (68, 40, 1.0), (72, 24, 1.02), (54, 23, 0.84), (68, 34, 0.84), (60, 32, 1.09)]), 5 + o)
    # the feet, and a nub behind
    for s in (1, -1):
        p = np.array([0.086 * s + 0.004, -0.035, 0.09])
        for i, (o, h_) in enumerate((((0, 0.012, 0.012), (0.044, 0.046, 0.03)), ((-0.024, -0.034, -0.008), (0.02, 0.02, 0.0155)), ((0.0, -0.043, -0.0085), (0.019, 0.021, 0.0165)), ((0.025, -0.032, -0.009), (0.019, 0.019, 0.015)))):
            q = p + np.array(o) * (s, 1, 1); rs = np.random.RandomState(40 + i + 5 * s); D = spread(15, i) * (1 + 0.1 * rs.normal(size=(15, 1)))
            V = q + D * np.array(h_); V[:, 2] = np.maximum(V[:, 2], 0.062); V, F = hull(V, merge=10.0); b.add(f"foot{s}{i}", (V, F), None, "body", tint=faced(V, F, STONE, i, wild=0.04), fuse=False, surface="shell")
    V, F = hull(np.array([0.05, 0.165, 0.175]) + spread(14) * (0.024, 0.026, 0.024), merge=10.0); b.add("nub", (V, F), None, "body", tint=faced(V, F, STONE, 3), fuse=False, surface="shell")


def add_cave(b):
    """The cave's crystals: a ring that leans in over its rim, those below the tallest, and small ones between."""
    x = unit(*np.cross((0, 0, 1.0), HOLE)); y = np.cross(HOLE, x); o = C + HOLE * R[1] * 0.74; glow = (0.2, 0.05, 0.47); rs = np.random.RandomState(8)
    for i, (a, q, L, w, lean) in enumerate(((-134, 0.1, 0.105, 0.0205, 0.2), (-47, 0.1, 0.09, 0.02, 0.2), (-100, 0.098, 0.074, 0.017, 0.35), (-116, 0.1, 0.052, 0.0135, 0.5), (-74, 0.1, 0.086, 0.0175, 0.25), (-86, 0.102, 0.046, 0.0115, 0.9), (-155, 0.096, 0.058, 0.0145, 0.3), (-25, 0.096, 0.058, 0.0145, 0.3), (0, 0.096, 0.072, 0.0165, 0.2), (25, 0.096, 0.07, 0.0165, 0.2), (55, 0.09, 0.055, 0.015, 0.35), (180, 0.096, 0.07, 0.016, 0.2), (153, 0.096, 0.074, 0.017, 0.2), (122, 0.09, 0.055, 0.015, 0.35), (92, 0.09, 0.068, 0.015, 0.3), (74, 0.095, 0.045, 0.012, 0.4), (108, 0.095, 0.045, 0.0115, 0.4))):
        r = math.radians(a); e = x * math.cos(r) + y * math.sin(r)
        gem(b, f"geode{i}", o + e * q * 1.16 - HOLE * 0.012, HOLE * lean - e * 0.8 + np.array([0.12 * math.sin(3.1 * i), 0, 0.1 * math.cos(2.3 * i) + 0.45 * (i < 2)]), L * (1.05 if i < 2 else 0.95), w * 1.1, VIOLET2 if i % 3 == 0 else VIOLET, seed=i, glow=glow, face=HOLE)
    for i in range(16):
        r = 2 * math.pi * (i + 0.5) / 16; e = x * math.cos(r) + y * math.sin(r)
        gem(b, f"small{i}", o + e * (0.113 + 0.004 * rs.uniform(-1, 1)) - HOLE * 0.022, HOLE * 0.7 - e * rs.uniform(0.3, 0.8), rs.uniform(0.03, 0.066), rs.uniform(0.0095, 0.0145), VIOLET2 if i % 2 else VIOLET, seed=50 + i, glow=glow, face=HOLE)


def add_crown(b):
    top = C + (0.0, 0.01, 0.168)
    for i, (px, py, dx, dy, L, w, c) in enumerate(((0.0, 0.004, 0.03, 0.02, 0.158, 0.0245, 0), (-0.037, 0.0, -0.24, 0.05, 0.122, 0.0195, 1), (0.04, 0.006, 0.3, 0.05, 0.124, 0.0205, 0), (0.022, 0.03, 0.14, 0.2, 0.112, 0.0165, 1), (-0.02, -0.024, -0.08, -0.2, 0.084, 0.0165, 1), (0.018, -0.026, 0.14, -0.22, 0.084, 0.0165, 0), (-0.052, -0.012, -0.55, -0.14, 0.078, 0.0145, 0),
                                                    (0.056, -0.008, 0.62, -0.1, 0.076, 0.014, 1), (0.0, -0.036, 0.03, -0.45, 0.05, 0.0105, 0), (-0.062, 0.004, -0.95, 0.0, 0.05, 0.0115, 1), (0.066, 0.004, 0.95, 0.0, 0.05, 0.0115, 0), (0.038, -0.026, 0.45, -0.5, 0.05, 0.011, 1), (-0.038, -0.028, -0.4, -0.55, 0.046, 0.0105, 0),
                                                    (-0.02, 0.036, -0.12, 0.4, 0.1, 0.017, 0), (0.046, 0.034, 0.5, 0.5, 0.07, 0.014, 0), (-0.05, 0.03, -0.55, 0.5, 0.066, 0.0135, 1), (0.012, 0.048, 0.05, 0.8, 0.056, 0.0125, 1))):
        gem(b, f"crown_{i}", top + (px, py, -0.12 * (abs(px) + abs(py)) - 0.004), (dx, dy, 1), L, w, BLUE2 if c else BLUE, seed=100 + i)


def add_arms(b):
    """Its arms of crystal: at its right one splinter thrown up and out and one hanging, at its left a fist raised."""
    p = np.array([0.162, -0.034, 0.3])
    for i, (o, d, L, w) in enumerate((((0.0, 0, 0.004), (1, -0.12, 0.78), 0.108, 0.0235), ((-0.008, -0.012, 0.012), (0.42, -0.35, 1), 0.058, 0.015), ((0.012, -0.012, -0.004), (1, -0.4, 0.12), 0.056, 0.014), ((0.0, -0.018, 0.0), (0.7, -1, 0.35), 0.042, 0.013),
                                       ((-0.004, 0.002, -0.008), (0.85, -0.05, -0.7), 0.07, 0.022), ((0.036, -0.004, -0.036), (0.3, -0.1, -1), 0.108, 0.025), ((0.05, 0.004, -0.04), (0.75, 0.0, -0.75), 0.066, 0.0145), ((0.03, -0.018, -0.05), (0.02, -0.35, -1), 0.056, 0.0135))):
        gem(b, f"arm_{i}", p + o, d, L, w, ARM, seed=140 + i, tip=0.36)
    p = np.array([-0.165, -0.04, 0.318])
    for i, (o, d, L, w) in enumerate((((0.004, 0, -0.012), (-1, -0.15, 0.1), 0.07, 0.0225), ((-0.004, -0.012, -0.018), (-0.7, -0.6, -0.5), 0.044, 0.0145), ((-0.044, -0.004, -0.008), (-0.55, -0.1, 1), 0.086, 0.0215), ((-0.066, -0.004, 0.044), (-0.35, -0.1, 1), 0.044, 0.0135), ((-0.052, -0.014, 0.05), (0.12, -0.3, 1), 0.044, 0.0135), ((-0.04, 0.0, 0.03), (0.55, -0.1, 1), 0.046, 0.0125), ((-0.05, -0.012, -0.004), (-1, -0.3, 0.35), 0.036, 0.012))):
        gem(b, f"fist_{i}", p + o, d, L, w, ARM, seed=160 + i, tip=0.34)


def druzarion(src, out):
    k = Kit(src, coat="shell"); b = Bird(k)
    add_core(b); add_stone(b); add_cave(b); add_crown(b); add_arms(b)
    b.build(voxel=0.0075, smooth=3, band=0.004, wband=0.03)
    P, F, _ = k.surfaces[k.name]; tree = BVHTree.FromPolygons(P.tolist(), F)
    glow = (0.47, 0.3, 0.6); lit = lambda u, v: ramp(np.hypot(u, v), [(0, "#FFFFFF"), (0.4, "#FBEFFF"), (0.55, "#C79BFF"), (1, "#8A4BEA")])
    p = C + around(25, 25.5) * R * 0.98
    h = (0.017, 0.018)
    def lay(state):
        for s in (1, -1):                                                   # lit glasses in dark sockets; a closed eye is a line of the same light
            f = so.Face(tree, p, unit(0.36, -0.92, 0.12), s); at = f.at; f.at = lambda u, v, l, at=at: at(u, v, np.asarray(l) + 0.004)
            so.eye(b, f, "eye" + "LR"[s > 0], state, [(so.oval(h[0] * 1.45, h[1] * 1.45), "#2B1A3C", None, 0.003), (so.oval(*h), lambda u, v: lit(u / h[0], v / h[1]), glow, 0.0046)], h, "#2B1A3C" if state == "Fierce" else "#A66BF0", brow=(0.3, 0.55), bone="body", line=0.32, fine=0.008)
    states(b, lay)
    k.export(out)


if __name__ == "__main__":
    druzarion(*args())
