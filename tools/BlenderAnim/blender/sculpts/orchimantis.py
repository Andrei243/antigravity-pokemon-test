# Orchimantis (No. 2754 of our own, grown from Lurantis) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/orchimantis.py -- <the export's Orchimantis.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/alola/2754-Orchimantis.jpg) and the side and back views of its three-view
# sheet, whose own pixels the places here are written in: Lurantis's flower grown into a lady of a mantis: a slim green
# body scaled in pink, a green face with great wine-red eyes under an orchid in full bloom, four sickles of petal where
# there were two, one pair raised and one held low, and a train of pink petals, white at their edges, down to the ground
# behind her.
# Shared with its lot through sibling("orchimantis"): `plate` (a flat piece of any outline on any surface, coloured by a
# function of its places, each face its own) and `frond` (a cupped petal along a path, streaked from its heart to its rim).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, srgb, unit, spline, smoothstep, outward, sibling, args

gl = sibling("glacirune")
Bird, ramp = gl.Bird, gl.ramp
ca = sibling("cobaltarch")
Sheet, Limb, sheetblade = ca.Sheet, ca.Limb, ca.sheetblade
cutout = sibling("totemsight").cutout
caster = sibling("cerberhound").caster
lick = sibling("kirinine").lick
states = sibling("raitenko").states
so = sibling("somnarna")

GREEN, GREENL, GREEND = "#77964A", "#A3BC70", "#4F6E35"
PINK, DEEP, WHITE, UNDER = "#D67FA6", "#BC5788", "#DDC3D0", "#A04F78"
PALEG, EYE, EYEL, INK = "#CBD3A6", "#7E1F45", "#B8436F", "#2B0E1B"
Q = 0.70 / 1340
S = Sheet(145, 1370, Q, -1)
F2 = 0.70 / 1910                                                               # a pixel of the drawing's head, twice enlarged
HC, BIG = np.array([105.0, 385.0]), 1.36                                       # head and orchid made larger about the neck
hd = lambda X, Y, x=0.0: S(*(HC + (np.array([X, Y], float) - HC) * BIG), x * BIG)


# --- shared with the lot ---------------------------------------------------------------------------------------------
def plate(b, name, at, O, lift, thick, tint, bone, fine, mirror=False, surface="leaf", under=None):
    """A piece of any outline on at(u, v, lift): tint(u, v) gives its colours (N x 3), under (a function too) those of its back."""
    V, F = cutout(at, O, lift, thick, fine); UV = []
    cutout(lambda u, v, l: UV.append((np.array(u), np.array(v))) or np.stack([np.asarray(u, float), np.asarray(v, float), np.ravel(np.broadcast_to(l, np.shape(u)))], 1), O, lift, thick, fine)
    u, v = UV[0]; n = len(u); m = (len(V) - 2 * n) // 2; C = tint(u, v); D = under(u, v) if under else C
    b.add(name, (V, F), None, bone, tint=np.clip(np.vstack([C, D, C[:m] * 0.92, D[:m] * 0.92]), 0, 1), fuse=False, mirror=mirror, surface=surface)


def frond(b, name, path, widths, face, bone, colours, cup=0.18, wave=0.0, thick=0.009, under=None, mirror=False, nu=9, nv=15, seed=0, rim=0.62, swing=None):
    """
    A petal along path, its face looking along face (one way, or one a point): widths across it at even steps, its sides
    bent back by cup of its half width, its rim waved. colours: heart, body, rim; the rim's colour runs in between the
    streaks of the body's from rim of its length. swing(P) moves the finished points (a whole train bent aside).
    """
    P = spline(path, n=nv); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); f = np.array(face, float); f = np.broadcast_to(f, P.shape) if f.ndim == 1 else np.stack([np.interp(np.linspace(0, 1, nv), np.linspace(0, 1, len(f)), f[:, i]) for i in range(3)], 1)
    N = f - T * (f * T).sum(1, keepdims=True); N /= np.linalg.norm(N, axis=1, keepdims=True); W = np.cross(T, N); t = np.linspace(0, 1, nv); w = np.interp(t, np.linspace(0, 1, len(widths)), widths) / 2
    if len(widths) > 3:
        w = np.maximum(spline([(i, x, 0) for i, x in enumerate(widths)], n=60)[:, 1], 0.0006) / 2; w = np.interp(t, np.linspace(0, 1, 60), w)
    s = np.sin(np.linspace(-1, 1, nu) * math.pi / 2); rs = np.random.RandomState(seed); ph = rs.uniform(0, 6.28, 3); G = np.zeros((nv, nu, 3)); K = np.zeros((nv, nu, 3))
    for i in range(nv):
        bend = -cup * w[i] * s ** 2 + wave * w[i] * np.sin(t[i] * 11 + ph[0] + (s > 0) * 1.7) * np.abs(s) ** 2; G[i] = P[i] + W[i] * (w[i] * s * (1 + 0.5 * abs(wave) * np.sin(t[i] * 14 + ph[1])))[:, None] + N[i] * bend[:, None]
        e = t[i] + 0.32 * np.abs(s) ** 2.2 + 0.13 * np.sin(s * 9 + ph[2]) * smoothstep(0.2, 0.6, t[i]); K[i] = ramp(e, [(0, colours[0]), (rim * 0.55, colours[1]), (rim, colours[1]), (rim + 0.16, colours[2]), (1.4, colours[2])])
        K[i] *= (1 - 0.1 * np.exp(-(s / 0.12) ** 2))[:, None]
    top, low = G + N[:, None] * thick / 2, G - N[:, None] * thick / 2; g = lambda i, j: i * nu + j; m = nu * nv
    F = [[g(i, j), g(i + 1, j), g(i + 1, j + 1), g(i, j + 1)] for i in range(nv - 1) for j in range(nu - 1)]; F += [[m + q for q in f_[::-1]] for f_ in F]
    ring = [g(i, 0) for i in range(nv)] + [g(nv - 1, j) for j in range(1, nu)] + [g(i, nu - 1) for i in range(nv - 2, -1, -1)] + [g(0, j) for j in range(nu - 2, 0, -1)]; k = len(ring); A, B = top.reshape(-1, 3), low.reshape(-1, 3)
    F += [[2 * m + (i + 1) % k, 2 * m + i, 2 * m + k + i, 2 * m + k + (i + 1) % k] for i in range(k)]
    K = K.reshape(-1, 3); D = K * 0.8 if under is None else K * 0.35 + srgb(under) * 0.65; V = np.vstack([A, B, A[ring], B[ring]])
    if swing is not None:
        V = swing(V)
    b.add(name, outward((V, F)), None, bone, tint=np.clip(np.vstack([K, D, K[ring], K[ring] * 0.85]), 0, 1), fuse=False, mirror=mirror, surface="leaf")


class Ball:
    """An eye's own round, for somnarna's `eye`: at(u, v, lift) wraps the places about its middle round an ellipsoid."""

    def __init__(self, c, r, n, s=1):
        m = np.array([s, 1, 1.0]); self.c, self.r, self.n = np.array(c, float) * m, np.array(r, float), unit(*(np.array(n, float) * m))
        x = unit(*np.cross((0, 0, 1.0), self.n)); self.y = np.cross(self.n, x); self.x = x * (1 if s > 0 else -1); self.R = float(np.mean(np.sort(r)[1:])); self.p = self.at([0], [0], [0])[0]

    def at(self, u, v, l):
        P = []
        for a, b, h in zip(np.ravel(u), np.ravel(v), np.ravel(np.broadcast_to(l, np.shape(u)))):
            q = math.hypot(a, b) / self.R; d = self.n * math.cos(q) + (self.x * a + self.y * b) * (math.sin(q) / max(q, 1e-9) / self.R); g = d / np.linalg.norm(d / self.r); o = g / self.r ** 2; P.append(self.c + g + o / np.linalg.norm(o) * h)
        return np.array(P)


# --- the lady ----------------------------------------------------------------------------------------------------------
TORSO = Limb(S, [(100, 425, 34, 0, 50), (90, 478, 49, 0, 66), (92, 540, 46, 0, 58), (93, 610, 41, 0, 48), (104, 680, 47, 0, 58), (125, 750, 50, 0, 64), (142, 800, 40, 0, 52)])


def add_body(b):
    b.add("torso", TORSO.shape(24), GREEN, "body")
    b.add("neck", tube([S(105, 445), S(112, 400), hd(108, 350)], [0.0185, 0.0165, 0.0175]), GREEN, "head")
    b.add("abdomen", tube([S(140, 730), S(205, 850), S(268, 960)], [0.027, 0.0235, 0.008]), GREENL, "body")
    b.add("skull", ell(hd(108, 296), np.array((46, 42, 46)) * Q * BIG), GREEN, "head")
    b.add("face", tube([hd(84, 312), hd(68, 345), hd(58, 372)], np.array([33, 23, 11]) * Q * BIG), GREENL, "head")
    b.add("bulge", ell(hd(84, 303, 38), np.array((27, 41, 42)) * Q * BIG), GREEN, "head", mirror=True)
    for tag, P, R in (("thigh", ((132, 790, 36), (158, 900, 50), (196, 1020, 62)), (44, 41, 30)), ("shin", ((196, 1015, 62), (184, 1130, 72), (158, 1290, 84)), (31, 26, 21)), ("foot", ((158, 1296, 84), (134, 1338, 88), (88, 1352, 92)), (22, 20, 12)), ("toe", ((140, 1340, 88), (112, 1352, 108), (92, 1356, 114)), (14, 12, 9))):
        b.add(tag, tube([S(*p) for p in P], np.array(R) * Q), GREEN, "leg{s}", mirror=True)
    b.paint(lambda P: 0.5 * smoothstep(0.028, 0.05, P[:, 1]) * (P[:, 2] > S(0, 700)[2]), GREEND, on=["torso"])
    b.paint(lambda P: 0.55 * smoothstep(0.013, 0.006, np.abs(P[:, 0])) * (P[:, 2] < hd(0, 280)[2]) * (P[:, 1] < -0.02), GREENL, on=["skull"])


def add_scales(b, tree):
    """The breast's two petals and the scales below them, cast from the front in the drawing's pixels (244 its middle)."""
    qx = 1.5 * F2; at = caster(tree, lambda x, y: (np.array([x * qx, -0.3, S(0, 465 + (y - 640) * 0.7)[2]]), np.array([0, 1.0, 0])))
    pinkish = lambda tip: (lambda u, v: ramp((v - v.min()) / np.ptp(v) + 0.1 * np.sin(u * 0.5) + 0.25 * (1 - np.abs(u) / max(np.abs(u).max(), 1)), tip))
    heart = [(0, WHITE), (0.35, WHITE), (0.6, PINK), (1.0, DEEP)]
    for s in (1, -1):
        m = lambda O, s=s: [(x * s, y) for x, y in O]
        plate(b, f"breast{s}", at, m([(0, 758), (18, 740), (42, 712), (53, 672), (50, 640), (57, 596), (36, 620), (14, 652), (0, 690)]), 0.0085, 0.02, pinkish([(0, DEEP), (0.25, PINK), (0.7, "#E9BACD"), (1.1, WHITE)]), "body", 9)
        for i, (y, h, w) in enumerate(((806, 60, 34), (858, 58, 35), (920, 84, 42))):
            plate(b, f"scale{i}{s}", at, m([(0, y + h * 0.62), (w * 0.6, y + h * 0.18), (w, y - h * 0.42), (w * 0.93, y - h * 0.62), (0, y - h * 0.1)]), 0.0062 - 0.001 * i, 0.014, pinkish([(0, PINK), (0.35, "#E3B9C6"), (0.7, PALEG), (1.1, GREENL)]), "body", 10)
        # the ribs of the back
        P = [np.array(tree.ray_cast(Vector((x * s, 0.3, z)), Vector((0, -1, 0)))[0] or (0, 0, 0)) for x, z in ((0.0, S(0, 560)[2]), (0.012, S(0, 545)[2]), (0.024, S(0, 520)[2]))]
        for i in range(3):
            b.add(f"rib{i}{s}", outward(tube([p + (0, 0, -0.02 * i) for p in P], [0.0034, 0.003, 0.0018], seg=5, per=3)), GREEND, "body", fuse=False, surface="leaf")


def add_orchid(b):
    """The bloom, in the drawing's own pixels, on a cupped plane that leans back from the brow."""
    O_ = hd(93, 268); n = unit(0, -0.9, 0.36); x = np.array([1.0, 0, 0]); y = unit(*np.cross(n, x)); q = F2 * BIG
    if y[2] < 0:
        y = -y
    def bowl(off, cup, wave=0.0):
        def at(u, v, l):
            u, v, l = [np.ravel(np.asarray(w, float)) for w in np.broadcast_arrays(u, v, l)]; r2 = (u * u + v * v) / 200.0 ** 2; ang = np.arctan2(v, u)
            return O_ + np.outer(u * q, x) + np.outer(v * q, y) + np.outer(off + cup * r2 + wave * r2 * np.sin(5 * ang + 1) + l, n)
        return at
    fleck = lambda u, v: np.sin(u * 0.21 + 2.1 * np.sin(v * 0.13)) * np.sin(v * 0.24 + 1.7 * np.sin(u * 0.11 + 1))
    def white(u, v):
        r = np.hypot(u, v); a = np.arctan2(v, u); k = r / (165 + 26 * np.sin(9 * a) + 14 * np.sin(17 * a + 1)); C = ramp(k, [(0.0, DEEP), (0.3, PINK), (0.62, "#E4AAC2"), (0.95, WHITE), (1.3, "#E3CDD8")])
        d = smoothstep(0.32, 0.5, fleck(u, v)) * smoothstep(0.25, 0.4, k) * smoothstep(1.05, 0.8, k); return C + (srgb("#CC6796") - C) * (0.75 * d)[:, None]
    back = lambda u, v: ramp(np.hypot(u, v) / 250 + 0.1 * np.sin(np.arctan2(v, u) * 13), [(0, DEEP), (0.38, PINK), (0.8, "#DFB4C8"), (1.05, WHITE)])
    sm = lambda O: [tuple(p) for p in spline([(*p, 0) for p in O], per=3, closed=True)[:, :2]]
    side = [(6, 6), (28, 80), (44, 150), (58, 215), (92, 246), (140, 250), (184, 226), (200, 186), (232, 158), (236, 116), (212, 88), (218, 46), (188, 4), (138, -26), (84, 0), (36, -12)]
    mid = lambda u, v: ramp(np.abs(u) / 78 + np.clip(v - 215, 0, 200) / 150 + 0.09 * np.sin(v * 0.11 + np.abs(u) * 0.1), [(0, DEEP), (0.35, PINK), (0.8, "#DDB4C7"), (1.2, WHITE)])
    plate(b, "bloomtop", bowl(-0.011, -0.012), sm([(0, 20), (-50, 100), (-82, 180), (-72, 262), (-34, 312), (-8, 326), (6, 312), (24, 328), (64, 300), (90, 240), (80, 172), (46, 96)]), 0, 0.009, mid, "head", 17)
    for s in (1, -1):
        plate(b, f"bloomside{s}", bowl(0.006, 0.012, 0.007), [(u * s, v) for u, v in sm(side)], 0, 0.009, white, "head", 17, under=back)
        plate(b, f"sepal{s}", bowl(0.0, -0.012), [(u * s, v) for u, v in sm([(60, 10), (104, -14), (140, -58), (158, -112), (162, -160), (144, -150), (120, -118), (88, -100), (66, -44)])], 0, 0.008, lambda u, v: ramp(-v / 160 + 0.1 * np.sin(u * 0.12), [(-0.1, DEEP), (0.35, PINK), (0.7, "#E8C2D0"), (1, WHITE)]), "head", 22, under=back)
        ruff = lambda u, v: ramp(np.hypot(u, v - 20) / 95 + 0.1 * np.sin(np.arctan2(v - 20, u) * 14), [(0, "#C9508A"), (0.45, PINK), (0.72, WHITE), (1, WHITE)])
        plate(b, f"lip{s}", bowl(0.02, 0.09), [(u * s, v) for u, v in sm([(0, -58), (20, -20), (44, 6), (74, 14), (92, 40), (80, 62), (86, 86), (66, 104), (46, 98), (34, 70), (14, 48), (0, 40)])], 0, 0.009, ruff, "head", 13)
        # the feelers, a pale bow with a pink club, before the bloom and off the eyes
        L = [hd(70, 285, 13 * s), hd(52, 235, 24 * s), hd(54, 170, 44 * s), hd(80, 112, 66 * s)]; b.add(f"feeler{s}", outward(tube(L, [0.0036, 0.0036, 0.0036, 0.004], seg=6, per=6)), "#D9D9AE", "head", fuse=False, surface="leaf")
        b.add(f"club{s}", lick([L[-1] - (L[-1] - L[-2]) * 0.05, L[-1] + (0.008 * s, 0.01, 0.014), L[-1] + (0.018 * s, 0.022, 0.026), L[-1] + (0.024 * s, 0.03, 0.03)], [0.0035, 0.0075, 0.0075, 0.0015], (0, 1, 0), 0.8), DEEP, "head", fuse=False, surface="leaf")
    b.add("column", ell(O_ + y * 92 * q + n * 0.032, (0.0105, 0.009, 0.0125), sub=3), "#F1E4EA", "head", fuse=False, surface="leaf")
    plate(b, "throat", bowl(0.03, 0.09), [(-9, 50), (0, 58), (9, 50), (7, 14), (0, -14), (-7, 14)], 0, 0.009, lambda u, v: ramp(v / 60, [(-0.2, "#C98F3C"), (0.6, "#E9C964"), (1, "#F4E2A0")]), "head", 9)


# --- the four sickles, in the pixels of the sheet's back view: (X from the middle, Y) -----------------------------------------
SAW1 = [(-5, 588), (-24, 556), (-12, 480), (-10, 400), (0, 312), (15, 292), (32, 314), (47, 345), (40, 362), (60, 372), (50, 393), (69, 407), (58, 428), (76, 447), (63, 464), (76, 488), (60, 494), (66, 522), (47, 524), (40, 550), (16, 578)]
SICK1 = [(12, 300), (48, 296), (102, 318), (154, 372), (192, 440), (212, 516), (206, 596), (188, 548), (152, 512), (166, 492), (138, 462), (122, 460), (132, 434), (104, 410), (88, 414), (92, 388), (68, 372), (54, 374), (50, 342), (20, 326)]
SAW2 = [(-2, 646), (0, 612), (62, 610), (126, 590), (184, 584), (228, 596), (222, 620), (196, 634), (192, 660), (174, 650), (166, 678), (146, 665), (134, 692), (114, 676), (96, 700), (80, 682), (58, 694), (48, 674), (22, 668)]
SICK2 = [(206, 612), (230, 600), (244, 660), (244, 726), (228, 800), (192, 874), (148, 922), (104, 944), (146, 896), (170, 852), (146, 846), (182, 818), (164, 798), (196, 780), (176, 756), (204, 742), (188, 718), (208, 704), (206, 660)]


def add_arms(b):
    for tag, sh, el, saw, sick, wrist, dy in (("up", (62, 474, 88), (198, 580, 128), SAW1, SICK1, (640 - 450, 588), (0, -0.0001, 0)), ("low", (52, 512, 80), (126, 640, 62), SAW2, SICK2, (570 - 450, 640), (0, 0, 0))):
        A, E = S(sh[2], sh[1], sh[0]), S(el[2], el[1], el[0]); bn = "arm{s}"
        b.add(tag + "arm", outward(tube([A, A * 0.5 + E * 0.5 + (0.002, 0.003, 0.0), E], np.array([24, 21, 18]) * Q, seg=12, per=5)), GREEN, bn, fuse=False, mirror=True, surface="leaf"); b.add(tag + "elbow", ell(E, np.array((23, 21, 23)) * Q, sub=3), GREENL, bn, fuse=False, mirror=True, surface="leaf")
        # the blade's plane is turned a little out and forward, so that the game sees its face
        g = math.radians(14); ex, N = np.array([math.cos(g), -math.sin(g) if tag == "low" else math.sin(g) * 0.3, 0]), np.array([math.sin(g) * (1 if tag == "low" else -0.3), math.cos(g), 0]); N = unit(*(-N)); X0, Y0 = (195, 580) if tag == "up" else (126, 640)
        def place(X, Y, ex=ex, E=E, Y0=Y0):
            return E + ex * X * Q + np.array([0, 0, (Y0 - Y) * Q])
        for nm, O, th, col in (("saw", saw, 0.0125, (lambda X, Y: ramp(((588 - Y) / 290 if tag == "up" else X / 225) + 0.1 * np.sin(X * 0.16) + 0.08 * np.sin(Y * 0.1), [(0, GREEN), (0.3, GREENL), (0.42, "#DDA0B9"), (0.75, PINK), (1, DEEP)]))),
                               ("sick", sick, 0.0105, (lambda X, Y: ramp((np.hypot(X - 12, Y - 300) / 330 if tag == "up" else (Y - 600) / 340) + 0.05 * np.sin(X * 0.2 + Y * 0.1), [(0, "#D79AB4"), (0.14, PALEG), (0.36, "#E3C2C9"), (0.62, PINK), (1, DEEP)])))):
            O = [(x * 1.06, y if tag == "up" else 600 + (y - 600) * 1.0) for x, y in O]; at = sheetblade(place, N, O, th, 0.0028, 26); plate(b, tag + nm, at, O, 1.0, 2.0, col, bn, 27.0, mirror=True)
        # a pale rib down each sickle
        L = [(26, 312), (84, 336), (140, 392), (180, 462), (200, 530)] if tag == "up" else [(222, 622), (229, 690), (216, 780), (184, 856), (150, 902)]
        b.add(tag + "rib", outward(tube([place(X * 1.06, Y) + N * 0.0095 for X, Y in L], [0.002, 0.0034, 0.0034, 0.0028, 0.0012], seg=5, per=3)), WHITE, bn, fuse=False, mirror=True, surface="leaf")


def swing(P):
    """The whole train is carried out to the side the game's camera sees."""
    P = P.copy(); y = np.clip(P[:, 1] - 0.035, 0, None); P[:, 0] += 0.5 * y * y / (y + 0.05); return P


def add_petals(b):
    pk, skirt, leafy = (DEEP, PINK, WHITE), (GREEN, "#DCA9BD", WHITE), (GREEND, GREEN, GREENL); n = 0
    def two(path, w, face, col, **kw):
        nonlocal n
        for s in (1, -1):
            f = np.array(face, float) * ((s, 1, 1) if np.ndim(face) == 1 else np.array([s, 1, 1])); frond(b, f"petal{n}", [S(X, Y, x * s) for X, Y, x in path], np.array(w) * Q, f, "body", col, seed=n, under=UNDER if col is not leafy else GREEND, swing=swing, **kw); n += 1
    one = lambda path, w, face, col, **kw: frond(b, f"mid{len(b.k.parts)}", [S(*p) for p in path], np.array(w) * Q, face, "body", col, seed=len(path) + int(w[1]), under=UNDER if col is not leafy else GREEND, swing=swing, **kw)
    # the petals about her shoulders
    two([(104, 446, 8), (96, 428, 62), (104, 384, 128)], [44, 78, 84, 58, 4], (0.1, -0.6, 0.75), (DEEP, PINK, WHITE), cup=0.25)
    # from below: the long petals of the train on the ground, the outer ones turned up at their ends
    two([(400, 1010, 40), (500, 1190, 100), (600, 1310, 168), (690, 1338, 212), (728, 1322, 232)], [90, 160, 190, 176, 124, 34], (0.35, 0.5, 0.8), pk, cup=0.3, rim=0.7, nv=18)
    two([(380, 980, 24), (440, 1160, 58), (520, 1300, 92), (590, 1346, 108), (622, 1340, 112)], [90, 150, 180, 160, 110, 30], (0.25, 0.6, 0.75), pk, cup=0.3, rim=0.7, nv=18)
    one([(400, 960, 0), (510, 1130, 0), (620, 1280, 0), (690, 1322, 0), (724, 1310, 0)], [100, 160, 180, 160, 110, 30], (0, 0.6, 0.8), pk, cup=0.3, rim=0.72, nv=18)
    two([(330, 990, 88), (362, 1100, 104), (366, 1225, 112)], [60, 104, 108, 84, 6], (0.85, 0.35, 0.3), pk, cup=0.25)
    two([(372, 950, 62), (470, 1040, 104), (540, 1140, 134), (585, 1160, 144)], [70, 120, 130, 100, 8], (0.6, 0.45, 0.65), pk, cup=0.25, wave=0.06)
    one([(240, 760, 0), (370, 930, 0), (470, 1130, 0), (500, 1235, 0)], [120, 190, 210, 190, 120, 8], (0, 0.8, 0.6), pk, cup=0.32, rim=0.68, nv=18)
    two([(240, 820, 84), (282, 960, 112), (322, 1115, 118)], [70, 122, 126, 96, 6], (0.92, 0.2, 0.3), pk, cup=0.25)
    two([(300, 850, 66), (400, 930, 106), (480, 985, 132), (516, 975, 142)], [70, 122, 128, 96, 8], (0.6, 0.35, 0.7), pk, cup=0.25, wave=0.06)
    two([(176, 690, 40), (290, 790, 86), (425, 935, 104)], [90, 176, 190, 150, 8], (0.62, 0.35, 0.7), pk, cup=0.3, wave=0.05)
    # the skirt over the hips, green at its root
    two([(82, 700, 50), (122, 790, 84), (196, 868, 100)], [64, 116, 128, 96, 6], (0.85, -0.35, 0.3), pk, cup=0.3)
    two([(98, 588, 50), (152, 700, 106), (300, 822, 132)], [60, 170, 200, 160, 8], (0.8, -0.05, 0.55), skirt, cup=0.35, rim=0.6, nv=17)
    one([(146, 584, 0), (276, 664, 0), (396, 772, 0)], [60, 160, 170, 110, 5], (0, 0.75, 0.66), (GREEN, GREENL, "#BFCF93"), cup=0.3, rim=0.75)
    two([(92, 735, 30), (100, 850, 62), (130, 985, 76)], [50, 92, 96, 66, 4], (0.45, -0.88, 0.1), leafy, cup=0.35, rim=0.8)
    # thorns at the knees and a ruff at the neck's top
    for s in (1, -1):
        for i, (X, Y, x) in enumerate(((214, 1022, 64), (196, 1100, 70))):
            p = S(X, Y, x * s); b.add(f"thorn{i}{s}", lick([p - (0, 0.012, 0.004), p + (0, 0.004, 0.006), p + (0, 0.012, 0.018)], [0.0075, 0.0062, 0.0008], (1, 0, 0), 0.8), GREEN, "leg" + "RL"[s < 0], fuse=False, surface="leaf")


def orchimantis(src, out):
    k = Kit(src, coat="leaf"); b = Bird(k)
    add_body(b); tree = b.skin(0.0062)
    add_scales(b, tree); add_orchid(b); add_arms(b); add_petals(b)
    for s in (1, -1):
        b.add(f"palp{s}", lick([hd(62, 356, 8 * s), hd(50, 368, 11 * s), hd(48, 388, 8 * s)], [0.0045, 0.0052, 0.0008], (1, 0, 0), 0.8), PINK, "head", fuse=False, surface="leaf")
    ob = b.build(voxel=0.0054, smooth=4, band=0.005, wband=0.03)
    sibling("aurelias").ease(ob, {"arm": 0.45})
    a, h = 0.0245, 0.0285; E = [Ball(hd(84, 303, 38), np.array((27, 41, 42)) * Q * BIG * 1.03, (0.68, -0.72, 0.1), s) for s in (1, -1)]; r = -0.32
    O = [(u * math.cos(r) - v * math.sin(r), u * math.sin(r) + v * math.cos(r)) for u, v in so.oval(a, h, n=30)]; g = lambda q: [(u * q, v * q) for u, v in O]
    look = lambda u, v: ramp(-v / h * 0.75 + 0.25 * np.hypot(u / a, v / h), [(-0.6, "#5E1433"), (0.1, EYE), (0.75, EYEL), (1.0, "#D0628C")])
    def lay(state):
        for f, s in zip(E, (1, -1)):
            so.eye(b, f, "eye" + "RL"[s < 0], state, [(g(1.16), INK, None, 0.0026), (g(1.0), look, None, 0.0046), (so.oval(a * 0.24, h * 0.24, (-0.25 * a * s, 0.42 * h), n=14), "#FFF4F8", None, 0.0066)], (a, h), INK, brow=(0.35, 0.6), line=0.26, fine=0.009)
    states(b, lay)
    k.export(out)


if __name__ == "__main__":
    orchimantis(*args())
