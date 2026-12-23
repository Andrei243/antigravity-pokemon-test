# Diveweaver (No. 2752 of our own, grown from Araquanid) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/diveweaver.py -- <the export's Diveweaver.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/alola/2752-Diveweaver.jpg) and the side view of its three-view sheet, whose
# own pixels the places here are written in: Araquanid's bubble grown into a great round bell of water that rides on its
# back in a dark cradle, held down by strands of its own silk. Before it a low dark spider in a shell of teal with deep
# blue cells, lit cyan eyes, two fangs and a pair of small clawed feelers; six long legs in bands of brown and green, each
# with its claw through a bubble of its own.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, loop, srgb, unit, spline, smoothstep, outward, sibling, args

gl = sibling("glacirune")
Bird, ramp = gl.Bird, gl.ramp
ca = sibling("cobaltarch")
Sheet, Limb = ca.Sheet, ca.Limb
cutout = sibling("totemsight").cutout
lick = sibling("kirinine").lick
tone = sibling("guillotyne").tone
states = sibling("raitenko").states
banded = sibling("orbweavix").banded
so = sibling("somnarna")

TEAL, TEALL, TEALD = "#2F786F", "#4FA58C", "#1C5152"
NAVY, NAVYL, NAVYD = "#184656", "#2A7084", "#0E2E3B"
WATER = ("#3E8A98", "#55AAB6", "#84D2D9")
EYE, EYEL = "#1FE6D2", "#B4FFF4"
BROWN, SAND, GREEN = "#6E573A", "#9C8760", "#4B6543"
SILK, CLAWC, INK = "#C6DBE2", "#2E6E62", "#0A232B"
Q = 0.548 / 880
S = Sheet(201.6, 935, Q, -1)
HC, BIG = np.array([205.0, 535.0]), 1.26                                       # the head is made larger about its nape
hd = lambda X, Y, x=0.0: S(*(HC + (np.array([X, Y], float) - HC) * BIG), x * BIG)
DC, DR = S(583, 305), 250 * Q

THORAX = Limb(S, [(405, 500, 56, 0, 62), (375, 482, 84, 0, 96), (325, 486, 92, 0, 114), (270, 505, 80, 0, 104), (225, 522, 62, 0, 80), (195, 532, 40, 0, 50)], ref=(0, 0, 1))


def add_body(b):
    b.add("thorax", THORAX.shape(28), NAVY, "body")
    b.add("cradle", ell(S(578, 522), np.array((172, 186, 112)) * Q), NAVY, "body")
    b.add("waist", ell(S(415, 545), np.array((80, 70, 52)) * Q), NAVY, "body")
    for X, x in ((262, 74), (318, 86), (376, 74)):
        b.add(f"coxa{X}", ell(S(X, 582, x), np.array((34, 30, 30)) * Q, rot=(0, 25, 0)), TEAL, "body", mirror=True)
    b.add("skull", ell(hd(166, 540), np.array((68, 58, 58)) * Q * BIG), NAVY, "head")
    b.add("cheek", ell(hd(142, 572, 40), np.array((32, 28, 26)) * Q * BIG), TEAL, "head", mirror=True)
    b.add("snout", ell(hd(118, 575), np.array((30, 24, 26)) * Q * BIG), NAVY, "head")
    # the cradle's folds, dark clefts from its rim to its middle, and its shadow
    def folds(P):
        q = P - S(578, 522); a = np.arctan2(q[:, 0], q[:, 1]); return 0.7 * np.clip(1 - np.abs(np.sin(5 * a)) / 0.2, 0, 1) * (P[:, 2] < S(0, 535)[2]) * (P[:, 1] > S(430, 0)[1])
    b.paint(folds, NAVYD, on=["cradle"])
    b.paint(lambda P: 0.6 * smoothstep(S(0, 575)[2], S(0, 620)[2], P[:, 2]), NAVYD, on=["cradle", "thorax", "waist"])


def add_dome(b):
    """The bell: clear water drawn as three tones that turn in slow whorls, lighter at the top, a few bubbles, a glint."""
    V, F = ell((0, 0, 0), (1, 1, 1), sub=6); f = np.zeros(len(V)); w = np.zeros(len(V))
    for i, d in enumerate(((0.55, -0.62, 0.5), (-0.55, 0.8, 0.1), (0.85, 0.5, 0.1), (-0.85, -0.45, 0.25))):
        d = unit(*d); a = unit(*np.cross((0, 0, 1.0), d)); c = np.cross(d, a); r = np.arccos(np.clip(V @ d, -1, 1)); th = np.arctan2(V @ c * 1.5, V @ a)
        g = np.sin(2 * th - 7.5 * r + 0.9 * np.sin(3 * r + i) + 0.7 * np.sin(th * 3 + 2 * i + 4 * r)); k = np.exp(-(r / 0.75) ** 4) + 1e-6; f += g * k * smoothstep(0.1, 0.3, r); w += k
    f = f / w * np.clip(w * 1.6, 0, 1)
    base = ramp(V[:, 2] + 0.12 * f, [(-0.9, WATER[0]), (-0.1, "#4E9EAC"), (0.55, WATER[1]), (1.0, WATER[2])])
    lit, dark = smoothstep(0.42, 0.62, f)[:, None], smoothstep(-0.45, -0.68, f)[:, None]
    C = base + (srgb(WATER[2]) - base) * 0.5 * lit; C = C + (srgb("#33798A") - C) * 0.5 * dark
    b.add("dome", (DC + V * DR, F), None, "body", tint=np.clip(C, 0, 1), fuse=False, surface="shell")
    ball = lambda d, l=0.0: DC + unit(*d) * (DR + l)
    def patch(nm, d, O, colour, l=0.0016):
        d = unit(*d); x = unit(*np.cross((0, 0, 1.0), d)); y = np.cross(d, x)
        at = lambda u, v, h: np.array([DC + unit(*(d * DR + x * a + y * c)) * (DR + g) for a, c, g in zip(np.ravel(u), np.ravel(v), np.ravel(np.broadcast_to(h, np.shape(u))))])
        b.add(nm, cutout(at, O, l, 0.004, 0.02), colour, "body", fuse=False, surface="shell")
    turn = lambda O, g: [(u * math.cos(g) - v * math.sin(g), u * math.sin(g) + v * math.cos(g)) for u, v in O]
    for i, (d, a, h, g) in enumerate((((0.05, -0.62, 0.85), 0.034, 0.0145, 0.5), ((-0.2, -0.72, 0.66), 0.0105, 0.0075, 0.5), ((0.28, -0.52, 0.95), 0.01, 0.006, 0.3), ((-0.75, 0.3, 0.8), 0.03, 0.013, -0.5), ((-0.92, 0.35, 0.5), 0.009, 0.007, 0))):
        patch(f"glint{i}", d, turn(so.oval(a, h, n=26), g), "#F2FFFF")
    for i, d in enumerate(((0.8, -0.55, 0.45), (0.74, -0.62, 0.68), (0.9, -0.2, 0.1), (0.1, -0.9, 0.12), (0.95, 0.15, 0.55), (-0.6, 0.75, 0.45), (-0.3, 0.95, 0.2), (-0.85, 0.5, 0.0))):
        r = 0.0062 if i % 3 else 0.0088; patch(f"bub{i}", d, so.oval(r, r, n=14), "#C9F2F4", 0.0012); patch(f"bubin{i}", d, so.oval(r * 0.55, r * 0.55, n=12), "#5DB2BD", 0.0022)
    # the cradle's teal rim, a wavy lip the bell sits in
    a = np.linspace(0, 2 * math.pi, 40, endpoint=False)
    b.add("rim", loop([S(578 - 186 * math.cos(q), 520 + 5 * math.sin(5 * q) - 16 * (1 - math.cos(q)) * 0.5, 170 * math.sin(q)) for q in a], 0.0125, seg=9, per=2), TEAL, "body", fuse=False, surface="shell")
    # strands of silk: long ones over the bell, webs of short sagging ones between them at its foot
    def strand(nm, P, r=0.0034, ends=(1.3, 0.55)):
        L = spline(P, n=(len(P) - 1) * 8 + 1)
        L = np.array([ball(p, 0.0016) for p in L]); b.add(nm, outward(tube(L, r * np.interp(np.linspace(0, 1, len(L)), [0, 0.4, 1], [ends[0], 0.8, ends[1]]), seg=5, per=1)), SILK, "body", fuse=False, surface="hair")
    for s in (1, -1):
        A = [[(0.55 * s, -0.62, -0.72), (0.8 * s, -0.42, -0.3), (0.86 * s, -0.12, 0.3), (0.6 * s, 0.1, 0.85), (0.1 * s, 0.15, 1.05)], [(0.4 * s, 0.75, -0.75), (0.72 * s, 0.72, -0.2), (0.8 * s, 0.5, 0.4), (0.55 * s, 0.4, 0.9)], [(0.2 * s, -0.8, -0.68), (0.5 * s, -0.86, -0.25), (0.62 * s, -0.78, 0.12)], [(0.85 * s, 0.2, -0.75), (0.95 * s, 0.25, -0.35), (0.98 * s, 0.3, 0.02)]]
        for i, P in enumerate(A):
            strand(f"silk{i}{s}", P, 0.0046 if i < 2 else 0.0038)
        f = lambda i, t: (lambda P: np.array([np.interp(t * (len(P) - 1), range(len(P)), P[:, c]) for c in range(3)]))(np.array(A[i], float))
        for j, (i, k, t) in enumerate(((0, 2, 0.12), (0, 2, 0.26), (0, 3, 0.1), (0, 3, 0.24), (3, 1, 0.12), (3, 1, 0.3), (0, 2, 0.4))):
            p, q = f(i, t * (0.8 if i == 0 else 1)), f(k, t * 1.6 if k != 1 else t); m = (p + q) / 2 + (0, 0, -0.1 if t < 0.3 else -0.13); strand(f"web{j}{s}", [p, m, q], 0.0027, (1, 1))


def add_shell(b, tree):
    T = THORAX.at(tree, 0.08); cs = sibling("claysteed")
    def on(a, v, h):
        a, v, h = [np.ravel(np.asarray(q, float)) for q in np.broadcast_arrays(a, v, h)]; P = T(a, v, h * Q); N = P - T(a, v, h * Q - 0.01); return P, N / np.linalg.norm(N, axis=1, keepdims=True)
    tones = (TEAL, TEALL, TEALD)
    def back(s, t):
        u = 2 * s - 1; a = u * (88 - 12 * t); v = 5 + 4 * np.cos(u * 4 * math.pi) * (1 - t) + 57 * t + 6 * (1 - np.abs(u)) * t; P, N = on(a, v, 13 - 4 * t)
        out = 62 * np.exp(-((np.abs(u) - 0.8) / 0.12) ** 2) * (1 - t) ** 3 + 46 * np.exp(-(u / 0.13) ** 2) * (1 - t) ** 3                    # corners behind, a peak in the middle
        return P + (N * 0.7 + np.array([0, 0.3, 0.45])) * (out * Q)[:, None], N
    cs.slabbed(b, "shell", back, tones, "body", nu=27, nv=9, thick=0.016, soft=0.09)
    def collar(s, t):
        u = 2 * s - 1; return on(u * (100 - 8 * t), 56 + 36 * t + 5 * np.cos(u * 3 * math.pi) * t, 20 - 6 * t)
    cs.slabbed(b, "collar", collar, tones, "body", nu=23, nv=8, thick=0.016, soft=0.12)
    def cell(nm, place, s0, t0, ds, dt, h=0.011, turn=0.0):
        """A smooth deep-blue cell bulging out of its frame of teal."""
        m, r = 22, 6; g = np.linspace(0, 2 * math.pi, m, endpoint=False); V, C, F = [], [], []
        for i in range(r + 1):
            q = 1 - i / r; e = [(ds * math.cos(x) * q, dt * math.sin(x) * q) for x in g]; e = [(s0 + u * math.cos(turn) - v * math.sin(turn) * ds / dt, t0 + u * math.sin(turn) * dt / ds + v * math.cos(turn)) for u, v in e]
            P, N = place(np.array([u for u, _ in e]), np.array([v for _, v in e])); V.append(P + N * (h * math.sqrt(max(1 - q ** 2.6, 0)) - (0.003 if i == 0 else 0))); C.append(np.tile(srgb(NAVYD if i == 0 else NAVY), (m, 1)))
        V, C = np.vstack(V), np.vstack(C); F = [[i * m + j, i * m + (j + 1) % m, i * m + m + (j + 1) % m, i * m + m + j] for i in range(r) for j in range(m)] + [[j for j in range(m)][::-1]]
        n = V - V[:m].mean(0); k = (n @ unit(0.2, -0.45, 0.87)) / max(np.abs(n).max(), 1e-6); C = C + (srgb(NAVYL) - C) * (0.75 * smoothstep(0.25, 0.8, k))[:, None]
        b.add(nm, outward((V, F)), None, "body", tint=C, fuse=False, surface="shell")
    for s in (1, -1):
        cell(f"cellA{s}", back, 0.5 + 0.122 * s, 0.44, 0.106, 0.39, 0.013, 0.25 * s); cell(f"cellB{s}", back, 0.5 + 0.34 * s, 0.5, 0.098, 0.38, 0.013, 0.3 * s); cell(f"cellC{s}", collar, 0.5 + 0.3 * s, 0.48, 0.11, 0.38, 0.01)
    cell("cellD", collar, 0.5, 0.46, 0.165, 0.38, 0.01)


def add_head(b, tree):
    near = lambda p, r=0.0: (lambda q: np.array(q[0]) + np.array(q[1]) * r)(tree.find_nearest(Vector(p)))
    # the mask: a line of teal that runs like a heart over the brow, and a ridge down to the nose
    for s in (1, -1):
        P = [near(hd(X, Y, x) * (s, 1, 1), 0.001) for X, Y, x in ((106, 541, 0), (112, 508, 12), (126, 488, 32), (152, 478, 46), (184, 484, 42))]
        b.add(f"mask{s}", outward(tube(spline(P, n=16), np.interp(np.linspace(0, 1, 16), [0, 0.5, 1], [0.003, 0.0058, 0.004]), seg=7, per=1)), TEALL, "head", fuse=False, surface="shell")
        # the fangs: broad at the root, bent in to a point
        P = [hd(X, Y, x * s) for X, Y, x in ((112, 582, 20), (92, 606, 33), (86, 634, 32), (90, 658, 20), (94, 672, 9))]
        V, F = lick(P, np.array([19, 21, 17, 9.5, 1.0]) * Q * BIG, (0, 1, 0.2), 0.85); b.add(f"fang{s}", (V, F), None, "head", tint=tone(V, F, (TEAL, TEALL, TEALD)), fuse=False, surface="shell")
        # the feelers: a short limb out, down, and a hooked claw
        P = [S(X, Y, x * s) for X, Y, x in ((205, 588, 58), (172, 606, 88), (140, 612, 100), (124, 640, 104), (120, 668, 103))]
        banded(b, f"feeler{s}", "body", P, [(0, 13 * Q), (0.45, 14 * Q), (0.8, 13 * Q), (1, 11 * Q)], [(0.18, GREEN), (0.42, SAND), (0.58, GREEN), (0.8, SAND), (1, GREEN)], seg=10, per=5, mirror=False)
        P = [S(X, Y, x * s) for X, Y, x in ((121, 662, 103), (106, 690, 102), (98, 716, 94), (98, 744, 80))]; V, F = lick(P, np.array([13, 17, 11, 1.0]) * Q, (0, 0, 1), 0.8); b.add(f"feelclaw{s}", (V, F), None, "body", tint=tone(V, F, (CLAWC, TEALL, TEALD)), fuse=False, surface="shell")


LEGS = [("leg{s}", (255, 590, 92), (150, 462, 205), (72, 672, 290), (46, 838, 322)), ("leg{s}.001", (318, 592, 104), (332, 440, 262), (346, 668, 356), (352, 838, 386)), ("hind{s}", (384, 585, 92), (512, 402, 240), (610, 642, 328), (640, 838, 356))]


def add_legs(b):
    for i, (bone, r, n, j, f) in enumerate(LEGS):
        r, n, j, f = [S(*p) for p in (r, n, j, f)]; q = 1.16 * Q
        banded(b, f"femur{i}", bone, [r, r * 0.52 + n * 0.48 + (0, 0, 0.004), n], [(0, 18 * q), (0.12, 17 * q), (0.5, 15.5 * q), (0.86, 19 * q), (1, 18 * q)], [(0.16, SAND), (0.34, GREEN), (0.54, SAND), (0.72, GREEN), (1, BROWN)], per=7)
        d = unit(*(j - n)); banded(b, f"tibia{i}", bone, [n + d * 0.004 + (0, 0, 0.004), (n + j) / 2 + (0.006, 0, 0.004), j], [(0, 19 * q), (0.2, 18 * q), (0.6, 14.5 * q), (0.9, 18 * q), (1, 16 * q)], [(0.2, BROWN), (0.38, SAND), (0.52, GREEN), (0.68, SAND), (1, GREEN)], per=7)
        d = unit(*(f - j)); banded(b, f"tarsus{i}", bone, [j, (j + f) / 2, f], [(0, 13 * q), (0.12, 14.5 * q), (0.6, 11.5 * q), (0.9, 14 * q), (1, 11 * q)], [(0.24, BROWN), (0.4, SAND), (0.58, GREEN), (0.74, SAND), (1, BROWN)], per=6)
        c = f + np.array([0.002, -0.001, -36 * Q]); R = 40 * Q; V, F = ell((0, 0, 0), (1, 1, 1), sub=4)
        k = V @ unit(0.2, -0.5, 0.84); C = ramp(k, [(-1, "#2F7688"), (-0.55, "#458F9F"), (0.1, "#5FA9B6"), (1, "#7AB9C4")]); rimmed = smoothstep(-0.62, -0.5, k) * smoothstep(-0.2, -0.32, k); C = C + (srgb("#8CCBD6") - C) * (0.6 * rimmed)[:, None]
        b.add(f"bubble{i}", (c + V * R, F), None, bone, tint=C, fuse=False, mirror=True, surface="shell")
        for h, (g, a) in enumerate((((0.35, -0.75, 0.62), 0.34), ((-0.5, 0.75, 0.55), 0.3))):
            g = unit(*g); x = unit(*np.cross((0, 0, 1.0), g)); y = np.cross(g, x); at = lambda u, v, l, g=g, x=x, y=y: np.array([c + unit(*(g + x * p + y * o)) * (R + m) for p, o, m in zip(np.ravel(u), np.ravel(v), np.ravel(np.broadcast_to(l, np.shape(u))))])
            b.add(f"bubglint{i}{h}", cutout(at, so.oval(a, a * 0.55, n=16), 0.0012, 0.003, 0.3), "#F4FFFF", bone, fuse=False, mirror=True, surface="shell")
        b.add(f"claw{i}", lick([c - (0, 0, R * 0.8), c - (0, 0.0, R * 1.12), c - (0, -0.002, R * 1.5), c - (0, -0.004, R * 1.86)], np.array([9, 8.5, 5.5, 0.8]) * Q, (0, 1, 0), 0.9), BROWN, bone, fuse=False, mirror=True, surface="shell")


def diveweaver(src, out):
    k = Kit(src, coat="shell"); b = Bird(k)
    add_body(b); tree = b.skin(0.0065)
    add_dome(b); add_shell(b, tree); add_head(b, tree); add_legs(b)
    b.build(voxel=0.0065, smooth=4, band=0.005, wband=0.03)
    g = (0.02, 0.6, 0.5); PL = [((114, 560, 49), (0.74, -0.68, 0.0), 0.021, 0.0175, 0.35), ((112, 531, 19), (0.32, -0.9, 0.32), 0.0118, 0.0142, 0.1), ((126, 526, 46), (0.62, -0.62, 0.45), 0.0074, 0.0074, 0), ((144, 528, 60), (0.85, -0.35, 0.4), 0.0055, 0.0055, 0)]
    E = [(i, s, so.Face(tree, hd(*p), n, s), a, h, r) for i, (p, n, a, h, r) in enumerate(PL) for s in (1, -1)]
    def lay(state):
        for i, s, f, a, h, r in E:
            nm = f"eye{i}{'R' if s > 0 else 'L'}"; O = [(u * math.cos(r) - v * math.sin(r), u * math.sin(r) + v * math.cos(r)) for u, v in so.oval(a, h, n=26)]
            if i > 1:
                if state in ("Open", "Fierce"):
                    b.add(nm, cutout(f.at, O, 0.003, 0.005, 0.01), EYE, "head", fuse=False, glow=g)
                continue
            look = lambda u, v, a=a, h=h: ramp(v / h * 0.7 + np.hypot(u / a, v / h) * 0.35, [(-0.5, "#12B8B0"), (0.1, EYE), (0.75, "#6BFFEE")])
            so.eye(b, f, nm, state, [([(u * 1.22, v * 1.22) for u, v in O], INK, None, 0.0024), (O, look, g, 0.0044), (so.oval(a * 0.26, h * 0.24, (a * 0.12 * s, h * 0.42), n=14), "#F6FFFF", g, 0.0064)], (a, h), INK if state == "Fierce" else "#5FE0D2", brow=(0.28, 0.55), line=0.3, fine=0.009)
    states(b, lay)
    k.export(out)


if __name__ == "__main__":
    diveweaver(*args())
