# Treadnought (No. 2990 of our own, grown from Iron Treads) sculpted from nothing on the skeleton and clips of the game's
# own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/treadnought.py -- <the export's Treadnought.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/paldea/2990-Treadnought.jpg) and the side view of its three-view sheet, in the
# sheet's own pixels: Donphan's future has become a tank: a barrel of riveted steel with a ring of blue light round it, a
# hood of dark plate edged in bronze over a soldier's mask of a face, two lit eyes under a bent bronze brow, two sockets at
# its cheeks that each carry a great blade of a tusk with two points, and where it had one tread over its back and four
# short legs, a pair of treads: belts of links round two idlers, gears above, a bronze guard over each.
# Shared through sibling("treadnought") by its lot: `Sheet` (a side view's pixels as places), `net` (a plate from a grid of
# points), `hoop` (a closed band round anything), `turned` (hubs, lamps and barrels about any axis), `gear`, `belt` (a tread).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, slab, srgb, unit, spline, smoothstep, outward, boxy, sibling, args

ho = sibling("hoarsteed")
Bird, Limb, ramp, cutout, tone, cut = ho.Bird, ho.Limb, ho.ramp, ho.cutout, ho.tone, ho.cut
co = sibling("cobaltarch")
band, metal = co.band, co.metal
prism_ = sibling("turbovroom").prism
eyes5 = sibling("pharaurum").eyes5

STEEL = ("#666872", "#9B9EAA", "#404149")
SLATE = ("#434A4C", "#656E70", "#2A2F31")
DARK = ("#2B2D31", "#42454A", "#1A1B1E")
BRONZE = ("#6A5B43", "#9B8866", "#43382A")
BELT = ("#37352F", "#57544A", "#211F1B")
BLADE = ("#8B9097", "#C3C8CE", "#585C64")
CYAN, PALE, INK = "#19E4EE", "#A8FBFF", "#121417"
LIT = (0.1, 0.9, 0.94)


# --- shared ---------------------------------------------------------------------------------------------------------------
class Sheet:
    """A side view's pixels as places: (X, Y) in the picture, x how far out to the side in the same pixels."""

    def __init__(self, q, x0, y0):
        self.q, self.x0, self.y0 = q, x0, y0

    def __call__(self, X, Y, x=0.0):
        return np.array([x * self.q, (X - self.x0) * self.q, (self.y0 - Y) * self.q])


def net(G, thick, away=None):
    """A plate from a grid of places (rows by columns by 3), thick on the side toward away (its solid's middle)."""
    G = np.array(G, float); a, b = np.gradient(G, axis=0), np.gradient(G, axis=1); N = np.cross(a, b); N /= np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-12)
    away = G.reshape(-1, 3).mean(0) - (0, 0, 1) if away is None else np.array(away, float); N = N * np.where(((G - away) * N).sum(2, keepdims=True) < 0, -1, 1)
    n, m, _ = G.shape; V = np.vstack([G.reshape(-1, 3), (G - N * thick).reshape(-1, 3)]); o = n * m; i = lambda r, c: r * m + c; F = []
    for r in range(n - 1):
        for c in range(m - 1):
            q = [i(r, c), i(r + 1, c), i(r + 1, c + 1), i(r, c + 1)]; F += [q, [o + k for k in q[::-1]]]
    rim = [i(0, c) for c in range(m)] + [i(r, m - 1) for r in range(1, n)] + [i(n - 1, c) for c in range(m - 2, -1, -1)] + [i(r, 0) for r in range(n - 2, 0, -1)]
    F += [[p, q, o + q, o + p] for p, q in zip(rim, rim[1:] + rim[:1])]
    return outward((V, F))


def hoop(P, O, A, high, wide, bevel=0.3):
    """A closed band: P the places it runs through, O the way out and A the way across at each, high over them and sunk as
    deep, wide half its width."""
    P, O, A = np.array(P, float), np.array(O, float), np.array(A, float); n = len(P); V = []
    for s, h in ((-1, -high), (-1, high * (1 - bevel)), (-1 + bevel, high), (1 - bevel, high), (1, high * (1 - bevel)), (1, -high)):
        V.append(P + A * wide * s + O * h)
    V = np.stack(V, 1); m = V.shape[1]
    return outward((V.reshape(-1, 3), [[i * m + j, i * m + (j + 1) % m, (i + 1) % n * m + (j + 1) % m, (i + 1) % n * m + j] for i in range(n) for j in range(m)]))


def turned(b, name, c, way, rings, tones, bone, seg=24, mirror=False, glow=None, surface="metal"):
    """A solid of turning at c along way: rings of (radius, how far along), from its root outward; tones may be one colour."""
    V, F = lathe(c, way, [(0, rings[0][1])] + list(rings) + [(0, rings[-1][1])], seg=seg)
    if isinstance(tones, str):
        b.add(name, (V, F), tones, bone, fuse=False, mirror=mirror, glow=glow, surface=surface)
    else:
        b.add(name, (V, F), None, bone, tint=tone(V, F, tones), fuse=False, mirror=mirror, surface=surface)


def gear(c, way, up, r, wide, teeth=14, deep=0.12, w=0.5):
    """A toothed wheel about way through c, wide from c along it."""
    up = np.array(up, float); O = []
    for i in range(teeth):
        a = 2 * math.pi * i / teeth; d = math.pi / teeth
        O += [(g * math.cos(a + e * d), g * math.sin(a + e * d)) for g, e in ((r * (1 - deep), -1 + 0.12), (r * (1 - deep), -w), (r, -w * 0.8), (r, w * 0.8), (r * (1 - deep), w))]
    way = unit(*way); return slab(O, np.array(c, float) + way * wide / 2, np.cross(up, way), up, wide)


def belt(b, name, at, path, x0, x1, bone, links=30, thick=7.0, lug=5.0, tones=BELT, step=0.42):
    """A tread: a closed belt along path (pixels of at's picture, corners rounded by spline) from x0 to x1 out, and on it so
    many links, each a bar with a raised middle, mirrored."""
    P = spline([(*p, 0) for p in path], closed=True, n=links * 3)[:, :2]; T = np.roll(P, -1, 0) - np.roll(P, 1, 0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    N = np.stack([T[:, 1], -T[:, 0]], 1); N *= np.sign(((P - P.mean(0)) * N).sum(1).mean()); q = at.q; O = np.array([at(at.x0 + n[0], at.y0 + n[1]) / q for n in N])
    M = (x0 + x1) / 2; h = hoop([at(*p, M) for p in P], O, np.tile((1.0, 0, 0), (len(P), 1)), thick / 2 * q, (x1 - x0) / 2 * q, 0.0)
    b.add(name, h, None, bone, tint=tone(*h, tones), fuse=False, mirror=True, surface="leather"); A, G, C = [], [], []
    for i in range(links):
        p, t, n = P[i * 3], T[i * 3], N[i * 3]; g = np.linalg.norm(P[1] - P[0]) * 3
        for (a, c), (l0, l1), up in (((x0 - 1, x1 + 1), (-0.40, 0.30), 1.0), ((M - (x1 - x0) * step / 2, M + (x1 - x0) * step / 2), (-0.40, 0.48), 1.45)):
            V, F = hull([at(*(p + t * g * l * s + n * (thick / 2 - 2 + (lug * up + 2) * k)), x) for l in (l0, l1) for k, s in ((0, 1.08), (1, 0.86)) for x in (a, c)])
            G += [[j + len(A) for j in f] for f in F]; C.append(tone(V, F, tones)); A += V.tolist()
    b.add(name + "links", (np.array(A), G), None, bone, tint=np.vstack(C), fuse=False, mirror=True, surface="leather")


def bolts(b, name, P, bone, r=0.0034, colour="#A9ACB6", mirror=False, surface="metal"):
    """Round rivets' heads at the places P, in one piece."""
    V, F = [], []
    for p in P:
        v, f = ell(p, (r,) * 3, sub=1); F += [[i + len(V) for i in q] for q in f]; V += v.tolist()
    b.add(name, outward((np.array(V), F)), colour, bone, fuse=False, mirror=mirror, surface=surface)


# --- the tank -------------------------------------------------------------------------------------------------------------
S = Sheet(0.457 / 356, 734, 579)
Q = S.q
TRUNK = Limb(S, [(638, 372, 46, 0, 46), (651, 363, 108, 0, 100), (690, 358, 134, 0, 122), (730, 362, 138, 0, 124), (770, 372, 128, 0, 116), (810, 384, 112, 0, 102), (845, 393, 94, 0, 88), (866, 397, 76, 0, 72), (875, 398, 26, 0, 26)], ref=(0, 0, 1), n=2.15)
NAPE, BIG = np.array([630.0, 372.0]), 1.08


def H(X, Y, x=0.0):
    """The head's own places: it is made a little larger about the nape."""
    X, Y = NAPE + (np.array([X, Y], float) - NAPE) * BIG; return S(X, Y, x * BIG)


def add_frame(b):
    b.add("trunk", TRUNK.shape(32), DARK[0], "body")
    b.paint(lambda P: 1 - smoothstep(S(662, 0)[1], S(668, 0)[1], P[:, 1]), "#555A61", on=["trunk"])
    b.add("neck", tube([S(660, 366), S(625, 364), S(600, 360)], np.array([62, 54, 46]) * Q), DARK[0], "head")
    b.add("skull", ell(H(596, 342), np.array((50, 42, 60)) * Q * BIG), "#24262A", "head")
    b.add("visor", ell(H(571, 346), np.array((46, 27, 24)) * Q * BIG, deform=boxy(3.0)), "#1B1D20", "head")
    b.add("jaw", ell(H(588, 384), np.array((40, 32, 32)) * Q * BIG, deform=boxy(2.6)), "#24262A", "head")


def add_body(b, tree):
    at = TRUNK.at(tree); lean = lambda u: 6 * np.cos(np.radians(u))
    # the ring of light, tipped forward at its foot, between two dark lips
    A = np.arange(0, 360, 5.0); on = lambda v, l: at(A, v + lean(A), np.full(len(A), l * Q)); P = on(23, 1); O = on(23, 3) - P; O /= np.linalg.norm(O, axis=1, keepdims=True); W = on(25, 1) - on(21, 1); W /= np.linalg.norm(W, axis=1, keepdims=True)
    V, F = hoop(P, O, W, 9 * Q, 9.5 * Q); mid = np.tile([0, 0, 1, 1, 0, 0], len(A)); b.add("light", (V, F), None, "body", tint=np.where(mid[:, None] > 0, srgb(PALE), srgb(CYAN)), fuse=False, glow=LIT, surface="skin")
    for nm, w in (("lipa", -11.5), ("lipb", 11.5)):
        b.add(nm, hoop(P + W * w * Q, O, W, 7 * Q, 3 * Q), DARK[0], "body", fuse=False, surface="metal")
    # the riveted shell behind it, a seam at each hip
    g = lambda nm, U, lo, hi, lift, tones, mirror=False, nu=17, nv=4: band(b, nm, at, U, lo, hi, lift * Q, 0.014, tones, "body", mirror=mirror, nu=nu, nv=nv)
    L = lambda U, v: [v + 5.5 * math.cos(math.radians(u)) for u in U]
    U = [-58, -30, 0, 30, 58]; g("shell", U, L(U, 25.6), [44] * 5, 7, STEEL, nu=25); U = [60, 80, 104]; g("shellside", U, L(U, 25.6), [43.5, 43, 42], 7, STEEL, True); U = [106, 130, 178]; g("shelllow", U, L(U, 25.6), [44, 46, 47], 5, SLATE, True)
    bolts(b, "shellrv", [at([u], [v], [8 * Q])[0] for u, v in ((52, 31), (52, 36), (52, 41), (66, 31), (66, 36), (66, 41))], "body", mirror=True)
    # the waist, and the pack over it with its stripe
    g("waist", (56, 80, 110), (47, 47, 47), (62, 60, 56), 5, SLATE, True); g("pack", (-56, 0, 56), (47.5,) * 3, (65, 64, 65), 17, STEEL, nu=21)
    g("packlid", (-26, 0, 26), (47,) * 3, (65.5, 65, 65.5), 21, SLATE, nu=11); g("stripe", (-57, 0, 57), (55,) * 3, (59, 59, 59), 22.5, BRONZE, nu=21)
    g("slita", (32, 40, 48), (49.5,) * 3, (53.5,) * 3, 18.4, DARK, True, 5); g("slitb", (32, 40, 48), (60.5,) * 3, (63.5,) * 3, 18.4, DARK, True, 5)
    # a lit window under the pack
    g("frame", (62, 78, 94), (48.5, 48.5, 50), (57, 57, 54), 8, DARK, True, 7); V, F = cutout(at, [(68, 50.5), (68, 55), (84, 53.5), (88, 51.5)], 10 * Q, 0.006, 6); b.add("window", (V, F), CYAN, "body", fuse=False, mirror=True, glow=LIT, surface="skin")
    # the bronze hoop, stepped forward over each flank; the ribs behind it; the stern
    g("hoop", (-112, -88, -72, 0, 72, 88, 112), (56, 58, 66, 67.5, 66, 58, 56), (65, 67, 75, 76, 75, 67, 65), 13, BRONZE, nu=57)
    for i in range(3):
        g(f"rib{i}", (-118, 0, 118), (77.5 + i * 3,) * 3, (79.6 + i * 3,) * 3, 5.5 - i, SLATE, nu=27, nv=3)
    bolts(b, "hooprv", [at([u], [v], [14 * Q])[0] for u, v in ((40, 71), (60, 71), (96, 61))], "body", colour="#C2AB80", mirror=True)
    C = S(872, 398); V, F = ell(C, np.array((74, 46, 74)) * Q, sub=4, deform=boxy(2.3)); b.add("stern", outward((V, F)), None, "body", tint=tone(V, F, STEEL), fuse=False, surface="metal")
    back = lambda x, Y, d=0.0: S(872 + 46 * math.sqrt(max(1 - (abs(x) / 74) ** 2.3 - (abs(Y - 398) / 74) ** 2.3, 0.02)) + d, Y, x)
    arch = lambda w, top, low: [(-w, low), (-w, top + w * 0.7), (-w * 0.62, top + w * 0.15), (0, top), (w * 0.62, top + w * 0.15), (w, top + w * 0.7), (w, low)]
    for nm, O_, d0, d1, tn in (("gate", arch(38, 360, 434), -8, 12, STEEL), ("vent", arch(24, 374, 428), -8, 14, DARK)):
        cut(b, nm, hull([back(x, Y, d) for x, Y in O_ for d in (d0, d1)]), tn, "body", vary=0.04, surface="metal")
    for i in range(5):
        Y = 388 + i * 9; cut(b, f"bar{i}", hull([back(x, Y + e, 14 + (3 if e < 1 else 0)) for x in (-20, 20) for e in (0, 4)] + [back(x, Y + 2, 8) for x in (-20, 20)]), STEEL, "body", seed=i, vary=0.03, surface="metal")
    U = np.linspace(100, 260, 15); g("sternlip", U, 79 + 0 * U, 93 + 0 * U, 10, BRONZE, nu=25)
    for i, u in enumerate((148, 164, 180, 196, 212)):
        g(f"keel{i}", (u - 5, u, u + 5), (64,) * 3, (80,) * 3, 9, BRONZE, nu=4)
    # the breast: slotted cheeks before the ring, lit corners, a bronze keel under the chin
    g("cheek", (40, 75, 112), (13, 12, 9), (20.5, 18.6, 15), 5, STEEL, True); g("cheeklow", (114, 135, 162), (8, 6, 6), (14.6, 12.8, 11.5), 4, ("#565962", "#82858F", "#393B42"), True)
    for i in range(3):
        V, F = cutout(at, [(46, 11.5 + i * 2.6), (62, 10.0 + i * 2.6), (62, 11.2 + i * 2.6), (46, 12.7 + i * 2.6)], 6.2 * Q, 0.005, 5); b.add(f"slot{i}", (V, F), INK, "body", fuse=False, mirror=True, surface="metal")
    V, F = cutout(at, [(98, 10.6), (95, 14.6), (99, 15), (102.5, 12.2), (118, 13.6), (118, 12.3), (103, 10.4)], 7.4 * Q, 0.005, 5); b.add("corner", (V, F), CYAN, "body", fuse=False, mirror=True, glow=LIT, surface="skin")
    for i, u in enumerate((160, 180, 200)):
        g(f"chinkeel{i}", (u - 8, u, u + 8), (20,) * 3, (34, 35, 34), 9, BRONZE, nu=5)


def add_hood(b):
    """The dark hood over the head: three broad facets a side between a bent front rim and a stepped back one."""
    front = [(637, 338, 112), (618, 318, 104), (604, 280, 82), (598, 258, 48), (598, 258, 0)]
    back = [(668, 330, 124), (672, 300, 125), (678, 264, 108), (672, 227, 58), (668, 224, 0)]
    G = [np.vstack([[S(X, Y, -x) for X, Y, x in R], [S(X, Y, x) for X, Y, x in R[-2::-1]]]) for R in (front, back)]; G = np.stack([G[0] + (G[1] - G[0]) * t for t in (0, 0.5, 1)]); core = S(660, 380)
    G[1] += (G[1] - core) * 0.05; cut(b, "hood", net(G, 0.012, core), SLATE, "body", seed=3, vary=0.05, surface="metal")
    for nm, R, wide in (("hoodrim", G[0], 9), ("hoodback", G[2], 8)):
        P = [p for p in R]; out = np.array([(p - core) * (1, 0.2, 1) for p in P]); out /= np.linalg.norm(out, axis=1, keepdims=True); f = np.array([0, -1.0, 0]) if nm == "hoodrim" else np.array([0, 1.0, 0]); E = []
        for (p, o), (q, u) in zip(zip(P, out), zip(P[1:], out[1:])):
            E.append(hull([r + w * (5 if k else -8) * Q + f * d * Q for r, w in ((p, o), (q, u)) for k in (0, 1) for d in ((-wide, 3 if k else 6))]))
        V, F = [], []
        for v, g in E:
            F += [[i + len(V) for i in q] for q in g]; V += v.tolist()
        cut(b, nm, (np.array(V), F), BRONZE, "body", seed=4, vary=0.04, surface="metal")
    # the grating let into its crown
    top = lambda X, x, d: S(X, 258 - (X - 598) * 0.486, x) + unit(0, -0.45, 0.9) * d * Q
    cut(b, "grate", hull([top(X, x, d) for X, w in ((622, 26), (668, 34)) for x in (-w, w) for d in (0, 9)]), DARK, "body", vary=0.03, surface="metal")
    for i in range(4):
        X = 629 + i * 10; cut(b, f"louvre{i}", hull([top(X + e, x, d) for x in (-23 - i * 2, 23 + i * 2) for e, d in ((0, 8), (6, 8), (4, 13))]), SLATE, "body", seed=i, vary=0.03, surface="metal")


def add_head(b):
    c, r = np.array([598.0, 332.0]), np.array([57.0, 50.0, 62.0])                         # the helmet: x, along, up
    def dome(a, e, k=1.0):
        a, e = math.radians(a), math.radians(e); return H(c[0] - r[1] * k * math.cos(e) * math.cos(a), c[1] - r[2] * k * math.sin(e), r[0] * k * math.cos(e) * math.sin(a))
    brow = lambda a: -7 + 25 * smoothstep(12, 100, abs(a))
    A = np.linspace(-118, 118, 27); G = [[dome(a, brow(a) + (84 - brow(a)) * t) for a in A] for t in np.linspace(0, 1, 9)]; mid = H(600, 340)
    metal(b, "helmet", net(G, 0.010, mid), STEEL, "head"); cap = [[dome(a, e) for a in np.linspace(0, 360, 17)] for e in (76, 83, 89.9)]; metal(b, "helmtop", net(cap, 0.008, mid), STEEL, "head")
    metal(b, "brow", net([[dome(a, brow(a) - 5, 1.03 + 0.11 * math.exp(-(a / 45) ** 2)) for a in A], [dome(a, brow(a) - 2, 1.11 + 0.06 * math.exp(-(a / 45) ** 2)) for a in A], [dome(a, brow(a) + 7, 1.09 + 0.04 * math.exp(-(a / 45) ** 2)) for a in A], [dome(a, brow(a) + 10, 1.02) for a in A]], 0.010, mid), BRONZE, "head")
    for nm, w, k0, tn in (("crestrim", 15, 1.045, BRONZE), ("crest", 10, 1.062, ("#5A492F", "#7C6646", "#3A2F20"))):
        cut(b, nm, net([[dome(math.degrees(math.asin(np.clip(x / (r[0] * math.cos(math.radians(e))), -1, 1))), e, k0) for x in (-w, w)] for e in np.linspace(22 if w > 12 else 26, 68, 6)], 0.008, mid), tn, "head", vary=0.02, surface="metal")
    bolts(b, "helmrv", [dome(a, brow(a) + e, 1.0) for a, e in ((30, 14), (58, 14), (84, 14))], "head", mirror=True)
    h = lambda nm, P, tn, mirror=True, seed=0: cut(b, nm, hull([H(X, Y, x) for X, Y, x in P]), tn, "head", seed=seed, vary=0.04, mirror=mirror, surface="metal")
    # the mask: a riveted plate down the middle, its bevels, a cheek at each side, a bronze jaw in three blocks
    h("mask", [(545, 356, -19), (545, 356, 19), (550, 349, -17), (550, 349, 17), (549, 402, -15), (549, 402, 15), (575, 352, -24), (575, 352, 24), (575, 402, -20), (575, 402, 20)], STEEL, False)
    h("bevel", [(546, 357, 20), (550, 350, 18), (561, 351, 37), (560, 360, 39), (550, 401, 16), (560, 398, 33), (580, 352, 30), (580, 400, 24)], ("#54565F", "#82858F", "#36373E"), seed=1)
    h("cheekbone", [(560, 354, 39), (566, 345, 50), (590, 336, 60), (590, 346, 62), (562, 366, 43), (592, 392, 56), (566, 392, 44), (584, 350, 44), (590, 390, 40)], STEEL, seed=2)
    h("hollow", [(560, 370, 43), (578, 358, 57), (584, 388, 56), (563, 392, 41), (572, 370, 40)], DARK, seed=3)
    h("chin", [(547, 396, -13), (547, 396, 13), (551, 422, -12), (551, 422, 12), (572, 398, -14), (572, 398, 14), (572, 420, -13), (572, 420, 13)], BRONZE, False, 4)
    h("jawplate", [(551, 402, 15), (551, 418, 15), (560, 394, 34), (562, 416, 32), (590, 378, 58), (596, 392, 58), (580, 418, 40), (576, 400, 16), (578, 416, 15)], BRONZE, seed=5)
    bolts(b, "maskrv", [H(545 + (Y - 356) * 0.09, Y, 12.5 - (Y - 356) * 0.05) for Y in (363, 376, 389)], "head", r=0.0030, mirror=True)
    turned(b, "ear", H(606, 330, 46), (1, -0.1, 0.05), [(22 * Q, 0), (22 * Q, 15 * Q), (18 * Q, 20 * Q), (13 * Q, 20 * Q), (12 * Q, 17 * Q)], STEEL, "head", mirror=True)


def add_tusks(b):
    # a dark socket at each cheek with a lit hub on its side, a bronze cuff, and the blade
    a, z = S(630, 336, 76), S(599, 396, 80); d = unit(*(z - a)); L = np.linalg.norm(z - a)
    turned(b, "socket", a, d, [(12 * Q, -20 * Q), (24 * Q, -10 * Q), (29 * Q, 2 * Q), (30 * Q, L * 0.5), (29 * Q, L * 0.86), (24 * Q, L * 0.9)], SLATE, "head", mirror=True)
    turned(b, "cuff", z, d, [(24 * Q, -11 * Q), (28.5 * Q, -9 * Q), (28.5 * Q, 5 * Q), (24 * Q, 8 * Q), (17 * Q, 8 * Q)], BRONZE, "head", mirror=True)
    hub = (a + z) / 2 + np.array([22, 2, 4]) * Q; turned(b, "hub", hub, (1, -0.28, 0.1), [(15 * Q, -4 * Q), (15 * Q, 10 * Q), (12 * Q, 13 * Q), (8.5 * Q, 13 * Q)], STEEL, "head", mirror=True)
    turned(b, "hublight", hub, (1, -0.28, 0.1), [(8.6 * Q, 8 * Q), (8.6 * Q, 13.5 * Q), (5 * Q, 15.5 * Q)], CYAN, "head", mirror=True, glow=LIT, surface="skin")
    c = (a + z) / 2; f = unit(0.1, -0.9, 0.35); cut(b, "dash", hull([c + np.array([x, 0, 0]) * Q + f * 27 * Q + np.array([0, 0, 1]) * (e + x * 0.25) * Q + f * k * Q for x in (-12, 13) for e in (3, 9) for k in (0, 5)]), (CYAN, CYAN, CYAN), "head", vary=0, mirror=True, glow=LIT, surface="skin")
    # the blade, two points: up before the face and down before the tread
    O = [(604, 402), (597, 424), (578, 446), (556, 464), (545, 480), (543, 500), (549, 522), (522, 510), (496, 484), (477, 450), (470, 415), (472, 392), (480, 370), (482, 394), (490, 414), (506, 430), (526, 437), (548, 431), (566, 414), (578, 396)]
    mid = np.array([(590, 408), (566, 436), (538, 454), (508, 452), (488, 430), (479, 400)], float)
    place = lambda X, Y, k: S(X, Y, 80 - (604 - X) * 0.07 + k)
    P = np.array(spline([(*p, 0) for p in O], per=3, closed=True))[:, :2]
    for i, p in enumerate(O):                                                            # the points stay sharp
        if p in ((549, 522), (480, 370)):
            P[i * 3] = p
    M = spline([(*p, 0) for p in mid], n=60)[:, :2]; n = len(P); near = [M[((M - p) ** 2).sum(1).argmin()] for p in P]; rows = []; V = []
    T = [np.linalg.norm(M[-1] - m) for m in near]; w = [8.0 * min(1.0, 0.35 + t / 70) + 5.0 * smoothstep(560, 590, m[0]) for t, m in zip(T, near)]
    for s in (1, -1):
        V += [place(*p, s * 0.7) for p in P]; V += [place(*(m + (p - m) * 0.42), s * k) for p, m, k in zip(P, near, w)]; V += [place(*m, s * (k + 1.5)) for m, k in zip(near, w)]
    F = []
    for h in (0, 1):
        o = h * 3 * n
        for r in (0, 1):
            F += [[o + r * n + i, o + r * n + (i + 1) % n, o + (r + 1) * n + (i + 1) % n, o + (r + 1) * n + i][::1 if h else -1] for i in range(n)]
    F += [[i, 3 * n + i, 3 * n + (i + 1) % n, (i + 1) % n][::-1] for i in range(n)]
    V = np.array(V); C = tone(V, F, BLADE); e = np.tile(np.concatenate([np.ones(n), np.zeros(2 * n)]), 2)[:, None]; C = C * (1 - e * 0.55) + srgb("#DDE2E6") * e * 0.55
    b.add("tusk", outward((V, F)), None, "head", tint=C, fuse=False, mirror=True, surface="metal")


def add_treads(b):
    x0, x1 = 90, 151; p = lambda nm, O, a, c, tn, seed=0, bevel=0.0, at=S: cut(b, nm, prism_(O, a, c, at, bevel), tn, "body", seed=seed, vary=0.05, mirror=True, surface="metal")
    path = [(645, 569), (740, 569), (836, 569), (868, 558), (885, 530), (881, 500), (866, 465), (846, 420), (826, 403), (770, 398), (715, 401), (692, 415), (655, 450), (614, 488), (600, 516), (608, 548)]
    belt(b, "belt", S, path, x0, x1, "body", links=30)
    p("inside", [(640, 562), (840, 562), (874, 545), (872, 500), (838, 415), (815, 407), (722, 407), (700, 418), (622, 492), (610, 540)], x0 + 8, x1 - 14, DARK)
    at = lambda X, Y, x: S(X, Y, x)
    for i, (X, Y, r) in enumerate(((648, 520, 43), (838, 520, 41), (715, 549, 17), (775, 549, 17))):
        rings = [(r * Q, 0), (r * Q, 9 * Q), (r * 0.9 * Q, 12 * Q), (r * 0.74 * Q, 12 * Q), (r * 0.70 * Q, 7 * Q), (r * 0.36 * Q, 7 * Q), (r * 0.33 * Q, 11 * Q)]
        turned(b, f"wheel{i}", at(X, Y, x1 - 15), (1, 0, 0), rings, BRONZE, "body", mirror=True); turned(b, f"wheelin{i}", at(X, Y, x0 + 9), (-1, 0, 0), rings[:5] + rings[5:6], BRONZE, "body", mirror=True, seg=18)
    for i, X in enumerate((727, 799)):
        cut(b, f"gear{i}", gear(at(X, 441, x1 - 15), (1, 0, 0), (0, 0, 1), 36 * Q, 9 * Q), BRONZE, "body", seed=i, vary=0.03, mirror=True, surface="metal")
        turned(b, f"gearhub{i}", at(X, 441, x1 - 8), (1, 0, 0), [(24 * Q, 0), (24 * Q, 3 * Q), (22 * Q, 4 * Q), (13 * Q, 4 * Q), (13 * Q, 8 * Q), (9 * Q, 10 * Q)], ("#66543A", "#917B58", "#443725"), "body", mirror=True)
    # the bogie's two plates and their bronze feet
    for nm, O, s in (("bogie", [(633, 520), (640, 510), (662, 504), (696, 478), (751, 478), (751, 522), (706, 522), (698, 541), (640, 541), (632, 532)], 1), ("bogieback", [(757, 478), (806, 478), (838, 504), (852, 510), (858, 520), (854, 534), (844, 540), (804, 540), (796, 522), (757, 522)], 2)):
        p(nm, O, x1 - 6, x1 + 4, STEEL, s, 2.0)
    p("foota", [(706, 520), (748, 520), (748, 543), (697, 543)], x1 - 8, x1 + 2, BRONZE, 3, 1.5); p("footb", [(758, 520), (796, 520), (804, 543), (758, 543)], x1 - 8, x1 + 2, BRONZE, 4, 1.5)
    for i, (X, Y) in enumerate(((646, 525), (842, 522))):
        turned(b, f"axle{i}", at(X, Y, x1 + 2), (1, 0, 0), [(9.5 * Q, 0), (9.5 * Q, 5 * Q), (7.5 * Q, 6.5 * Q)], BRONZE, "body", seg=14, mirror=True)
    bolts(b, "bogierv", [at(X, Y, x1 + 4.5) for X, Y in ((701, 486), (744, 486), (744, 514), (764, 486), (806, 486), (764, 514))], "body", r=0.0030, mirror=True)
    # the bronze guard over the belt, its hinder corner cut away, a plate on its shoulder; the flap before the front idler
    slope = lambda X, Y, x: S(X, Y, x - max(X - 846, 0) * 0.45 * (x > 120))
    p("guard", [(686, 402), (704, 387), (736, 381), (806, 381), (838, 389), (856, 408), (896, 494), (886, 502), (842, 418), (826, 402), (802, 394), (738, 394), (712, 400), (694, 414)], x0 - 3, x1 + 9, BRONZE, 5, 0, slope)
    p("guardlip", [(836, 388), (856, 408), (897, 494), (887, 503), (838, 412)], x1 + 1, x1 + 11, BRONZE, 6, 0, slope)
    M = (x0 + x1) / 2; cut(b, "guardpad", hull([S(X, Y - d, M + x) for X, Y in ((710, 385), (744, 380), (790, 380)) for x in (-21, 21) for d in (0, 4)]), ("#665338", "#8E7853", "#443623"), "body", vary=0.03, mirror=True, surface="metal")
    p("flap", [(590, 514), (596, 494), (616, 470), (629, 466), (632, 478), (612, 496), (606, 522)], x0 - 3, x1 + 5, BRONZE, 7, 0)
    e = unit(0, -0.78, 0.62); m0, m1 = S(594, 508, M), S(614, 476, M); cut(b, "flappad", hull([q + np.array([x * Q, 0, 0]) + e * k * Q for q in (m0, m1) for x in (-17, 17) for k in (0, 6)]), ("#86714D", "#B09870", "#57482F"), "body", vary=0.03, mirror=True, surface="metal")
    cut(b, "guardvent", hull([slope(X, Y, M - 2 + x) + unit(0, 0.86, 0.5) * k * Q for X, Y in ((866, 430), (884, 468)) for x in (-15, 15) for k in (0, 5)]), DARK, "body", vary=0.03, mirror=True, surface="metal")


def add_eyes(b):
    O = [(-1.0, 0.05), (-0.95, 0.35), (0.9, 1.0), (1.0, 0.45), (0.78, -0.35), (0.3, -0.85), (-0.25, -0.85), (-0.7, -0.5)]
    p = H(552, 341.5, 27); n = np.array([0.34, -1, 0.02]); m = np.array([-1, 1, 1.0])
    look = lambda u, v: ramp(np.hypot(u * 0.75 - 0.02, v * 0.9 + 0.05), [(0, "#F2FFFF"), (0.32, PALE), (0.62, CYAN), (1.0, "#12BFD2")])
    eyes5(b, b.k.name, [(p, n), (p * m, n * m)], (14.5 * Q, 10.5 * Q), O, look, "#1B1D20", CYAN, rim="#0C3A44", rimwide=1.2, glass=look, glow=LIT, cut=(0.12, 0.62), shut=1.0, lw=0.22)


def treadnought(src, dst):
    k = Kit(src, coat="metal"); b = Bird(k); V = 0.0062
    b.add("trunk", TRUNK.shape(32), DARK[0], "body"); tree = b.skin(V, 3); k.parts.clear()
    add_frame(b); add_body(b, tree); add_hood(b); add_head(b); add_tusks(b); add_treads(b)
    b.build(voxel=V, smooth=3, band=0.006, wband=0.02); add_eyes(b); k.export(dst)


if __name__ == "__main__":
    treadnought(*args())
