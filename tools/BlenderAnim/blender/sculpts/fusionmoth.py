# Fusionmoth (No. 2994 of our own, grown from Iron Moth) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/fusionmoth.py -- <the export's Fusionmoth.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/paldea/2994-Fusionmoth.jpg), in its own pixels seen from the front, with the
# depths of its three-view sheet: the machine moth has become a reactor that flies: a ball of dark iron with a small sun
# burning in its breast inside two rings of armour, fire showing through the windows at its sides; a pilot's helmet with a
# violet visor of two eyes, a pair of mandibles and two curved burning prongs; four long wings, each an iron strut with
# yellow and orange plates that ends in a banner of fire running from yellow through red to violet; four little arms, and an
# armoured grub's tail hung under it. Body and head are made a little larger than drawn against the wings: they are what
# must be read at the game's size.
# Shared through sibling("fusionmoth"): `banner` (a flat flame of any outline, its colours running along it in streaks).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, loop, srgb, unit, spline, smoothstep, outward, boxy, sibling, args

import sculptkit; sculptkit.share_siblings()          # the long line it borrows from is read once
tr = sibling("treadnought"); cr = sibling("cryoparcel"); hy = sibling("hydrajet")
Bird, ramp, cutout, tone, cut, metal, net, turned, bolts, prism_, eyes5 = tr.Bird, tr.ramp, tr.cutout, tr.tone, tr.cut, tr.metal, tr.net, tr.turned, tr.bolts, tr.prism_, tr.eyes5
follow, coil = cr.follow, hy.coil

SLATE = ("#4F4F4F", "#83837F", "#2E2E2F")
WARM = ("#5A4D46", "#8C7A6E", "#352C27")
DARK = ("#2A2928", "#454340", "#181716")
ORANGE = ("#BF4E18", "#EC8242", "#7A300F")
YELLOW = ("#D8A512", "#F7DA62", "#8C680A")
INK = "#141012"
FIRE = [(0.0, "#FFF58A"), (0.2, "#FFD63C"), (0.4, "#FF9A22"), (0.55, "#FA5A22"), (0.68, "#E23A8A"), (0.8, "#B02FC4"), (1.0, "#64209A")]
HEAT = [(0.0, "#FFF6A6"), (0.3, "#FFD23A"), (0.55, "#FF8A1E"), (0.8, "#EE3A16"), (1.0, "#A81C10")]
LIT = (0.9, 0.45, 0.2)
Q = 0.00088
BODY = 1.14


def F(X, Y, d=0.0):
    """A place of the drawing seen from the front: X from the middle, Y the picture's, d how far back, in its pixels."""
    return np.array([X * Q, d * Q, 0.091 + (905 - Y) * Q])


def B(X, Y, d=0.0):
    """The same for the body, which is made larger about the ball's middle."""
    return F(X * BODY, 560 + (Y - 560) * BODY, d * BODY)


def H(X, Y, d=0.0):
    """And for the head, larger again about the neck."""
    g = 1.2; return B(X * g, 480 + (Y - 480) * g, -40 + (d + 40) * g)


B.q, H.q = Q * BODY, Q * BODY * 1.2
CORE, R = np.array([0.0, 560.0, 0.0]), np.array([125.0, 96.0, 114.0])


def ball(a, e, lift):
    """A place on the reactor: a degrees round it from the front, e up it."""
    a, e = np.radians(np.ravel(a)), np.radians(np.ravel(e)); l = np.ravel(np.broadcast_to(lift, a.shape))
    return np.array([B(np.cos(q) * np.sin(p) * (R[0] + k), CORE[1] - np.sin(q) * (R[2] + k), -np.cos(q) * np.cos(p) * (R[1] + k)) for p, q, k in zip(a, e, l)])


def light(b, nm, shape, tint, bone, glow=LIT, mirror=True):
    V, G = outward(shape); b.add(nm, (V, G), None, bone, tint=np.tile(srgb(tint), (len(V), 1)) if isinstance(tint, str) else tint(V), fuse=False, mirror=mirror, glow=glow, surface="skin")


def solid(b, nm, P, tn, bone="body", seed=0, mirror=True, at=B, vary=0.04):
    cut(b, nm, hull([at(*p) for p in P]), tn, bone, seed=seed, vary=vary, mirror=mirror, surface="metal")


# --- shared ---------------------------------------------------------------------------------------------------------------
def banner(b, nm, at, O, root, tip, bone, stops=FIRE, thick=8.0, fine=21.0, waves=(0.055, 0.045), mirror=True, seed=0.0, lead=0.0):
    """A flat flame: O its outline in at's pixels, its colours running from root to tip in long licking streaks, on both
    its faces; a glowing piece."""
    root, tip = np.array(root, float), np.array(tip, float); d = tip - root; L = np.linalg.norm(d); d /= L; s = np.array([-d[1], d[0]])
    P = []
    def place(u, v, l):
        P.append(np.stack([np.ravel(u), np.ravel(v)], 1)); return np.array([at(x, y, k) for x, y, k in zip(np.ravel(u), np.ravel(v), np.ravel(np.broadcast_to(l, np.shape(u))))])
    V, G = cutout(place, O, thick / 2, thick, fine); U = np.vstack([P[0], P[1], P[0][:len(V) // 2 - len(P[0])], P[1][:len(V) // 2 - len(P[0])]]) if len(V) != 2 * len(P[0]) else np.vstack(P)
    t = ((U - root) @ d) / L; w = (U - root) @ s
    k = t + waves[0] * np.sin(w * 0.155 + 2.2 * np.sin(t * 9 + seed) + seed) + waves[1] * np.sin(w * 0.34 + 3.1 * np.sin(t * 6 + 1.3 * seed)) + lead
    b.add(nm, (V, G), None, bone, tint=ramp(np.clip(k, 0, 1), stops), fuse=False, mirror=mirror, glow=LIT, surface="skin")


# --- the fused frame ------------------------------------------------------------------------------------------------------
def add_frame(b):
    b.add("ball", ell(B(*CORE), R[[0, 1, 2]] * B.q), WARM[0], "body")
    b.add("hump", ell(B(0, 505, 62), np.array((78, 62, 98)) * B.q), SLATE[0], "body")
    b.add("nape", ell(B(0, 478, -30), np.array((50, 50, 34)) * B.q), DARK[0], "head")
    b.add("skull", ell(H(0, 424, -48), np.array((53, 53, 57)) * H.q, deform=boxy(2.15)), DARK[0], "head")
    b.add("visor", ell(H(0, 431, -72), np.array((50, 36, 27)) * H.q, deform=boxy(2.5)), INK, "head")


# --- the reactor ------------------------------------------------------------------------------------------------------------
def add_body(b):
    # the sun in its breast
    c = B(0, 560, -100); n = unit(0, -1, 0.02); q = B.q; x = np.array([1.0, 0, 0]); z = np.cross(x, n) * -1; z = z if z[2] > 0 else -z
    V, G = [c + n * 5 * q], []
    N, M = 48, 7
    for j in range(1, M + 1):
        for i in range(N):
            t = 2 * math.pi * i / N; r = 45 * j / M; V.append(c + (x * math.cos(t) + z * math.sin(t)) * r * q + n * 5 * (1 - (j / M) ** 2) * q)
    V.append(c - n * 6 * q); G = [[0, 1 + i, 1 + (i + 1) % N] for i in range(N)] + [[1 + (j - 1) * N + i, 1 + j * N + i, 1 + j * N + (i + 1) % N, 1 + (j - 1) * N + (i + 1) % N] for j in range(1, M) for i in range(N)] + [[len(V) - 1, 1 + (M - 1) * N + (i + 1) % N, 1 + (M - 1) * N + i] for i in range(N)]
    def sun(P):
        d = P - c; a, h = d @ x, d @ z; r = np.hypot(a, h) / (45 * q); t = np.arctan2(h, a); return ramp(np.clip(r * (1 + 0.20 * np.sin(9 * t + 3 * r) * smoothstep(0.25, 0.6, r)), 0, 1), [(0, "#FFFDE0"), (0.3, "#FFF07A"), (0.5, "#FFB82A"), (0.72, "#F8621A"), (1.0, "#D22A12")])
    light(b, "sun", (np.array(V), G), sun, "body", mirror=False)
    rings = lambda L: [(r * q, h * q) for r, h in L]
    turned(b, "bezel", c, n, rings([(46, -30), (68, -30), (68, 4), (64, 13), (55, 15), (48, 9), (46, 0)]), SLATE, "body", seg=44)
    V, G = tr.lathe(c, n, rings([(56, 10), (62, 10), (62, 15.6), (56, 17), (56, 10)]), seg=44); b.add("bezelband", (V, G), None, "body", tint=tone(V, G, WARM), fuse=False, surface="metal")
    turned(b, "gap", c, n, rings([(60, -34), (84, -34), (84, -9), (66, -9)]), "#FF8A24", "body", glow=LIT, seg=44, surface="skin")
    # the second ring of armour round it: eight heavy lapped plates, fire in the joints between them
    for i in range(8):
        a0, a1 = math.radians(i * 45 - 17.5 + 22.5 * 0), math.radians(i * 45 + 17.5); G_ = []
        for r, h in ((76, -22), (78, 2), (84, 11), (97, 9), (106, -4), (107, -34)):
            G_.append([c + (x * math.sin(t) + z * math.cos(t)) * r * q + n * h * q for t in np.linspace(a0, a1, 6)])
        cut(b, f"armour{i}", net(np.array(G_), 12 * q, c - n * 60 * q), SLATE if i % 2 == 0 else WARM, "body", seed=i, vary=0.03, surface="metal")
    turned(b, "gaplow", c, n, rings([(74, -44), (103, -44), (103, -16), (76, -10)]), "#FF7A1E", "body", glow=LIT, seg=44, surface="skin")
    # the windows of fire at its sides, their frames, the hoses across them, the belt between
    for nm, e0, e1 in (("high", 12, 50), ("low", -44, -13)):
        O = [(66, e0), (62, (e0 + e1) / 2), (68, e1), (92, e1 - 4), (106, e1 - 8), (106, e0 + 3), (90, e0)]; g = lambda k: [(84 + (a - 84) * k, (e0 + e1) / 2 + (e - (e0 + e1) / 2) * k) for a, e in O]
        V, G = cutout(ball, g(1.28), 5, 8, 9); b.add("frame" + nm, (V, G), None, "body", tint=tone(V, G, DARK), fuse=False, mirror=True, surface="metal")
        heat = lambda P, e0=e0: ramp(np.clip((np.degrees(np.arctan2(P[:, 0], -P[:, 1])) - 60) / 48 + 0.10 * np.sin(P[:, 2] / q * 0.21 + e0) + 0.05 * np.sin(P[:, 2] / q * 0.47), 0, 1), HEAT); V, G = cutout(ball, g(0.98), 8, 6, 5); light(b, "fire" + nm, (V, G), heat, "body")
        for i, e in enumerate((e0 + 8, e1 - 11)):
            V, G = tube(ball([84, 92, 101, 112, 120], [e, e + 1, e + 1, e, e - 1], np.array([11, 20, 22, 17, 6])), np.full(5, 7.5 * q), seg=10, per=4); b.add(f"hose{nm}{i}", outward((V, G)), None, "body", tint=tone(V, G, WARM), fuse=False, mirror=True, surface="metal")
    A = np.linspace(46, 180, 22); metal(b, "belt", net(np.array([ball(A, np.full(22, e), l) for e, l in ((-12, 3), (-10, 12), (0, 14), (10, 12), (12, 3))]), 8 * q, B(*CORE)), WARM, "body", mirror=True)
    solid(b, "buckle", [(84, 540, -78), (84, 580, -78), (104, 536, -58), (104, 584, -58), (94, 546, -86), (94, 574, -86), (116, 548, -46), (116, 572, -46), (96, 552, -50)], SLATE)
    # two broad yokes over its shoulders, a keel under the ring
    A = np.linspace(26, 82, 12); metal(b, "yoke", net(np.array([ball(np.full(12, a) + (A - 40) * 0.35 * (1 if a > 40 else 0.7), A, l) for a, l in ((24, 8), (27, 19), (40, 23), (53, 19), (57, 8))]), 10 * q, B(*CORE)), SLATE, "body", mirror=True)
    solid(b, "yokefoot", [(40, 482, -96), (72, 484, -86), (38, 500, -100), (70, 502, -90), (44, 480, -82), (74, 482, -72), (42, 504, -88), (70, 504, -78)], WARM); solid(b, "keel", [(-30, 640, -84), (30, 640, -84), (-40, 660, -72), (40, 660, -72), (-24, 684, -44), (24, 684, -44), (-46, 650, -40), (46, 650, -40), (-20, 634, -70), (20, 634, -70)], WARM, mirror=False)
    light(b, "keellight", hull([B(X, Y, d) for X, Y, d in ((-15, 662, -75), (15, 662, -75), (-8, 673, -64), (8, 673, -64), (-15, 662, -68), (15, 662, -68), (-8, 673, -58), (8, 673, -58))]), "#FF8426", "body", mirror=False)
    # the hump behind it in three lapped shells, and the great hose looped round them
    for i, (e0, e1) in enumerate(((44, 96), (4, 50), (-40, 10))):
        A = np.linspace(-82, 82, 17); at = lambda a, e, l: [B(math.sin(math.radians(p)) * math.cos(math.radians(e)) * (80 + l), 505 - math.sin(math.radians(e)) * (99 + l), 62 + math.cos(math.radians(p)) * math.cos(math.radians(e)) * (64 + l)) for p in a]
        metal(b, f"shell{i}", net(np.array([at(A, min(e1, 89), 3 + i), at(A, (e0 + min(e1, 89)) / 2, 6), at(A, e0 + 3 - 0, 9), at(A, e0, 4)]), 6 * q, B(0, 505, 50)), SLATE if i != 1 else ("#454546", "#777774", "#28282A"), "body")
    P = [B(x_, Y, d) for x_, Y, d in ((78, 470, 82), (92, 520, 96), (82, 580, 104), (48, 622, 104), (0, 634, 102), (-48, 622, 104), (-82, 580, 104), (-92, 520, 96), (-78, 470, 82))]
    V, G = tube(P, np.full(9, 10 * q), seg=12, per=6); j = np.repeat(np.arange(len(V) // 12), 12)[:len(V)]; C = tone(V, G, ("#7A7672", "#A9A5A0", "#4A4744")); C[:len(j)] *= np.where(j % 4 == 0, 0.6, 1.0)[:, None]; b.add("loop", outward((V, G)), None, "body", tint=C, fuse=False, surface="metal")


def add_tail(b):
    q = B.q; rows = [(0, 632, 26, 58), (0, 672, 38, 60), (0, 716, 34, 57), (0, 758, 14, 51), (0, 796, -12, 42), (0, 822, -32, 33)]
    P = np.array([B(X, Y, d) for X, Y, d, _ in rows]); T = np.gradient(P, axis=0); D = [unit(*np.cross((1.0, 0, 0), t)) for t in T]; D = [d if d[1] > 0 else -d for d in D]
    w = coil(b, "grub", [(p, r * q, d) for p, (_, _, _, r), d in zip(P, rows, D)], "body", SLATE, ("#474645", "#7B7975", "#292827"), 5, 60, 30, 110, 0.13)
    e = unit(*(P[-1] - P[-2])); turned(b, "vent", P[-1] + e * 12 * q, e, [(31 * q, -6 * q), (30 * q, 8 * q), (24 * q, 15 * q), (17 * q, 15 * q), (15 * q, 4 * q)], SLATE, "body", seg=24)
    turned(b, "venthole", P[-1] + e * 12 * q, e, [(16 * q, 2 * q), (16 * q, 6 * q)], INK, "body", seg=20)
    for i, (a, t) in enumerate(((66, 0.46), (62, 0.68))):
        p = w.at([a], [t], -6 * q)[0]; o = unit(*(w.at([a], [t], 10 * q)[0] - p)); o = unit(*(o + e * 0.75)); g = lambda L: [(r * q, h * q) for r, h in L]
        turned(b, f"jet{i}", p, o, g([(15, 0), (16, 10), (12, 16), (12, 26), (9, 26), (8.5, 20)]), WARM, "body", mirror=True, seg=16); light(b, f"jetlight{i}", tr.lathe(p, o, [(0, 18 * q), (8.6 * q, 18 * q), (8.6 * q, 25 * q), (0, 27 * q)], seg=14), "#FFE36A", "body")
    light(b, "stripe", cutout(lambda u, v, l: w.at(u, v, l), [(-16, 0.52), (-11, 0.72), (11, 0.72), (16, 0.52), (10, 0.48), (-10, 0.48)], 2.5 * q, 5 * q, 9), "#FFC93A", "body", mirror=False)


# --- the head ---------------------------------------------------------------------------------------------------------------
def add_head(b):
    q = H.q; c, r = (424.0, -48.0), (57.0, 57.0, 61.0)
    def dome(a, e, k=1.0):
        a, e = math.radians(a), math.radians(e); return H(r[0] * k * math.cos(e) * math.sin(a), c[0] - r[2] * k * math.sin(e), c[1] - r[1] * k * math.cos(e) * math.cos(a))
    rim = lambda a: 4 + 12 * smoothstep(0, 40, abs(a)) - 42 * smoothstep(50, 74, abs(a)); A = np.concatenate([np.linspace(-180, -84, 11), np.linspace(-76, 76, 23), np.linspace(84, 180, 11)]); mid = H(0, 428, -48)
    metal(b, "helmet", net(np.array([[dome(a, rim(a) + (88 - rim(a)) * t) for a in A] for t in np.linspace(0, 1, 10)]), 5 * q, mid), SLATE, "head")
    metal(b, "brow", net(np.array([[dome(a, rim(a) + e, k) for a in np.linspace(-62, 62, 21)] for e, k in ((-3, 1.02), (1, 1.09), (8, 1.08), (12, 1.01))]), 4 * q, mid), DARK, "head")
    solid(b, "crown", [(-20, 388, -101), (20, 388, -101), (-24, 372, -84), (24, 372, -84), (-14, 396, -106), (14, 396, -106), (-20, 366, -60), (20, 366, -60)], ("#5C5C5B", "#92928E", "#363637"), "head", 1, False, H)
    # the muzzle, a dark snout and two steel mandibles hooked in under it
    solid(b, "chin", [(-40, 446, -92), (40, 446, -92), (-46, 440, -70), (46, 440, -70), (-20, 480, -88), (20, 480, -88), (-34, 474, -56), (34, 474, -56), (-20, 452, -108), (20, 452, -108), (-13, 472, -104), (13, 472, -104)], SLATE, "head", 2, False, H)
    solid(b, "snout", [(-13, 443, -108), (13, 443, -108), (-17, 456, -112), (17, 456, -112), (-11, 474, -108), (11, 474, -108), (-15, 450, -98), (15, 450, -98), (-11, 476, -96), (11, 476, -96)], DARK, "head", 3, False, H)
    V, G = tube([H(27, 455, -98), H(31, 466, -106), H(28, 478, -112), H(19, 488, -114)], np.array([9, 9.5, 7, 0.8]) * q, seg=10, per=4); b.add("mandible", outward((V, G)), None, "head", tint=tone(V, G, ("#85888C", "#C2C5C8", "#54565A")), fuse=False, mirror=True, surface="metal")
    turned(b, "ear", H(50, 424, -42), (1, 0, 0.02), [(20 * q, -4 * q), (20 * q, 7 * q), (16 * q, 11 * q), (10 * q, 11 * q), (9 * q, 8 * q)], SLATE, "head", mirror=True, seg=22); turned(b, "earin", H(50, 424, -42), (1, 0, 0.02), [(9 * q, 6 * q), (9 * q, 10 * q), (6 * q, 11.5 * q)], ORANGE, "head", mirror=True, seg=14)
    # the two prongs: iron at their feet, burning above
    L = [(27, 380, -62), (38, 352, -52), (54, 318, -32), (70, 282, -10), (78, 244, 12)]; P = np.array(spline([H(*p) for p in L], n=26)); f = unit(0.35, -0.9, 0.2)
    def blade(i0, i1, W, thick, tint, nm, glow, off=0.0):
        V = []; n = i1 - i0
        for i in range(i0, i1):
            t = (i - i0) / (n - 1); d = unit(*(P[min(i + 1, 25)] - P[max(i - 1, 0)])); s = unit(*np.cross(d, f)); g = np.cross(s, d); w = float(np.interp(t, [0, 0.25, 0.6, 1], W)) * q
            V += [P[i] + s * w + f * off * q, P[i] + g * thick * q * (1 - 0.7 * t) + f * off * q, P[i] - s * w + f * off * q, P[i] - g * thick * q * (1 - 0.7 * t) + f * off * q]
        G = [[i * 4 + j, i * 4 + (j + 1) % 4, i * 4 + 4 + (j + 1) % 4, i * 4 + 4 + j] for i in range(n - 1) for j in range(4)] + [[3, 2, 1, 0], [(n - 1) * 4 + j for j in range(4)]]; V, G = outward((np.array(V), G))
        if glow:
            b.add(nm, (V, G), None, "head", tint=tint, fuse=False, mirror=True, glow=(0.7, 0.3, 0.8), surface="skin")
        else:
            b.add(nm, (V, G), None, "head", tint=tone(V, G, SLATE), fuse=False, mirror=True, surface="metal")
    t = np.repeat(np.linspace(0, 1, 21), 4); side = np.tile([1.0, 0.0, 1.0, 0.0], 21); C = ramp(np.clip(t * 1.15 + side * 0.30, 0, 1), [(0, "#FFE566"), (0.25, "#FFC030"), (0.45, "#E84CB0"), (0.65, "#A836DA"), (1, "#5A22A8")])
    blade(5, 26, (13, 15, 11, 0.3), 7, C, "prong", True); blade(0, 13, (9, 14, 13.5, 0.5), 9, None, "sheath", False, -1.5)
    for i, (k, x, h) in enumerate(((11, 17, 20), (15, -15, 17))):
        p = P[k]; d = unit(*(P[k + 1] - P[k - 1])); s = unit(*np.cross(d, f)) * (1 if x > 0 else -1); (V, G) = hull([p + s * 7 * q, p + s * 8 * q + d * 12 * q, p + s * 9 * q + f * 3 * q + d * 5 * q, p + s * 9 * q - f * 3 * q + d * 5 * q, p + s * abs(x) * q + d * h * q]); light(b, f"wisp{i}", (V, G), "#C443DC", "head", (0.7, 0.3, 0.8))


# --- the wings ----------------------------------------------------------------------------------------------------------------
def W(X, Y, k=0.0):
    """A place on the wings, in the drawing's own pixels for the right-hand pair; k its height over them toward the front."""
    x = X - 505; return F(x, Y, 62 + x * 0.20 - k)


UPPER = [(676, 424), (686, 385), (703, 345), (713, 300), (736, 268), (748, 230), (798, 180), (806, 158), (832, 132), (852, 118), (868, 111), (875, 94), (897, 80), (885, 100), (878, 114), (870, 124), (878, 130), (892, 125), (902, 106), (925, 84), (917, 100), (921, 105), (944, 82), (953, 60), (1005, 27), (968, 66), (962, 82), (970, 86), (960, 108), (938, 128), (916, 146), (913, 158), (921, 168), (940, 152), (954, 142), (960, 124), (964, 142), (953, 157), (937, 166), (934, 182), (915, 196), (900, 216), (893, 236), (893, 250), (912, 246), (930, 225), (920, 250), (899, 263), (880, 286), (852, 300), (838, 318), (822, 326), (806, 344), (815, 352), (845, 335), (824, 361), (804, 376), (770, 381), (700, 425)]
LOWER = [(634, 634), (700, 626), (722, 640), (762, 643), (812, 678), (838, 698), (852, 714), (868, 737), (895, 754), (872, 750), (866, 758), (890, 773), (914, 799), (940, 822), (910, 806), (896, 798), (910, 814), (931, 840), (946, 863), (962, 882), (998, 912), (958, 896), (944, 880), (929, 863), (912, 852), (898, 846), (884, 830), (875, 828), (890, 850), (870, 838), (860, 824), (840, 815), (828, 800), (835, 814), (850, 838), (827, 822), (814, 800), (805, 781), (794, 771), (776, 762), (785, 782), (767, 767), (752, 750), (760, 768), (742, 748), (724, 728), (706, 724), (688, 700)]


def add_wings(b):
    bone = "wing{s}"
    def p(nm, O, k0, k1, tn, seed=0, bevel=2.0, both=True):
        cut(b, nm, prism_(O, k0, k1, W, bevel), tn, bone, seed=seed, vary=0.03, mirror=True, surface="metal")
        if both:
            cut(b, nm + "b", prism_(O, -k0, -k1, W, bevel), tn, bone, seed=seed, vary=0.03, mirror=True, surface="metal")
    banner(b, "flame", W, UPPER, (672, 400), (985, 60), bone, seed=0.4); banner(b, "flamelow", W, LOWER, (640, 610), (985, 890), bone, seed=2.0, lead=0.02)
    # the upper pair: an iron strut, plates of yellow and orange along it, a hinge plate, a short lower lip
    p("strut", [(530, 408), (560, 372), (582, 345), (700, 245), (810, 150), (802, 178), (752, 232), (740, 270), (728, 294), (700, 318), (690, 372), (672, 400), (560, 430)], -9, 9, SLATE, 1, 3, False)
    p("root", [(520, 420), (600, 384), (692, 376), (690, 404), (680, 432), (655, 482), (636, 494), (596, 512), (550, 500)], -8, 8, DARK, 2, 2, False); p("lip", [(632, 494), (676, 436), (770, 376), (762, 402), (738, 428), (700, 456), (655, 492)], -7, 7, WARM, 3, 2, False)
    p("yellowa", [(552, 396), (580, 350), (605, 332), (611, 340), (607, 380), (586, 399)], 9, 14, YELLOW); p("orangea", [(612, 336), (630, 316), (637, 320), (637, 352), (613, 376)], 9, 14, ORANGE); p("orangeb", [(640, 310), (651, 301), (656, 306), (654, 332), (641, 347)], 9, 14, ORANGE); p("yellowb", [(658, 298), (700, 254), (709, 258), (702, 287), (672, 318), (660, 326)], 9, 14, YELLOW)
    p("hinge", [(572, 420), (612, 390), (646, 388), (652, 396), (640, 456), (606, 482), (590, 456)], 8, 15, ORANGE, 4, 3); p("barrel", [(662, 388), (706, 334), (717, 330), (718, 346), (708, 362), (672, 398)], 7, 15, ORANGE, 5, 3); p("liptop", [(688, 432), (766, 382), (758, 402), (734, 424), (704, 440)], 7, 11, ORANGE, 6)
    # the lower pair, the same in small
    p("strutlow", [(560, 520), (606, 516), (652, 534), (692, 564), (742, 600), (824, 686), (808, 680), (762, 643), (722, 642), (700, 630), (634, 636), (596, 600), (566, 570)], -9, 9, SLATE, 7, 3, False)
    p("liplow", [(586, 590), (636, 632), (650, 652), (708, 730), (694, 722), (598, 632)], -7, 7, WARM, 8, 2, False)
    p("yellowc", [(616, 526), (650, 540), (674, 558), (648, 562), (622, 546)], 9, 14, YELLOW); p("orangec", [(652, 566), (678, 562), (692, 572), (676, 580), (660, 576)], 9, 14, ORANGE); p("yellowd", [(698, 576), (738, 604), (736, 613), (706, 612), (686, 588)], 9, 14, YELLOW)
    p("hingelow", [(584, 552), (632, 572), (648, 598), (614, 606), (590, 588)], 9, 15, ORANGE, 9, 3); p("barrellow", [(648, 610), (662, 602), (698, 630), (694, 642), (672, 640)], 8, 15, ORANGE, 10, 3); p("liplowtop", [(646, 650), (658, 660), (704, 722), (694, 718), (650, 672)], 7, 11, ORANGE, 11, 1)
    for i, (X, Y, X1, Y1) in enumerate(((566, 452, 618, 430), (562, 480, 612, 454), (560, 566, 610, 578))):       # the hoses from the ball into each hinge
        V, G = tube([W(X - 24, Y + 6, -6), W(X, Y - 4, 22), W((X + X1) / 2, (Y + Y1) / 2 - 6, 30), W(X1, Y1, 14)], np.array([9, 9, 9, 8.5]) * Q, seg=10, per=4); b.add(f"wire{i}", outward((V, G)), None, bone, tint=tone(V, G, ("#77726D", "#A8A29B", "#474440")), fuse=False, mirror=True, surface="metal")


# --- the little arms ------------------------------------------------------------------------------------------------------------
def add_arms(b):
    q = B.q
    for nm, bone, L in (("arm", "leg{s}", [(98, 566, -62), (124, 592, -72), (108, 626, -96), (92, 642, -108)]), ("armlow", "hind{s}", [(54, 652, -44), (84, 674, -52), (66, 706, -66), (54, 722, -76)])):
        P = [B(*p) for p in L]
        for i, (a, z, r0, r1) in enumerate(((P[0], P[1], 9, 7.5), (P[1], P[2], 8, 6.5))):
            V, G = tube([a, (a + z) / 2, z], np.array([r0, (r0 + r1) / 2, r1]) * q, seg=10, per=3); b.add(f"{nm}{i}", outward((V, G)), None, bone, tint=tone(V, G, SLATE), fuse=False, mirror=True, surface="metal")
        for i, r in ((0, 14), (1, 10.5), (2, 9)):
            V, G = ell(P[i], (r * q,) * 3, sub=2); b.add(f"{nm}joint{i}", outward((V, G)), None, bone, tint=tone(V, G, WARM), fuse=False, mirror=True, surface="metal")
        d = unit(*(P[3] - P[2])); s = unit(*np.cross(d, (0.3, -1, 0.2)))
        for i, k in enumerate((-1, 0, 1)):
            V, G = tube([P[2] + d * 4 * q + s * k * 4 * q, P[2] + d * 14 * q + s * k * 9 * q, P[2] + d * 24 * q + s * k * 9 * q, P[2] + d * 32 * q + s * k * 5 * q], np.array([5, 4.6, 3.6, 0.6]) * q, seg=8, per=3); b.add(f"{nm}claw{i}", outward((V, G)), None, bone, tint=tone(V, G, ("#6C6C6C", "#A6A6A4", "#40403F")), fuse=False, mirror=True, surface="metal")


def add_eyes(b):
    """The visor's two halves, violet at the rim and fire within, that meet over the snout."""
    O = [(-1.02, 0.20), (0.0, 0.52), (0.98, 0.95), (1.0, 0.1), (0.72, -0.55), (0.1, -0.92), (-0.45, -0.70), (-0.7, -0.35), (-1.02, -0.28)]
    q = H.q; p = H(24, 430, -103); n = np.array([0.36, -1, 0.0]); m = np.array([-1, 1, 1.0])
    def look(u, v):
        c = 0.10 + 0.42 * (u + 1) / 2; k = np.abs(v - c + 0.18) * 1.35 + 0.42 * np.clip(u - 0.35, 0, 1) + 0.12 * np.clip(-u - 0.6, 0, 1); return ramp(np.clip(k, 0, 1), [(0, "#FFF3A0"), (0.22, "#FFC73E"), (0.42, "#FF7A5A"), (0.62, "#D83CD8"), (1.0, "#7A24C8")])
    eyes5(b, b.k.name, [(p, n), (p * m, n * m)], (25.5 * q, 17.5 * q), O, look, INK, "#E052F0", rim="#3A1450", rimwide=1.1, glass=look, glow=(0.8, 0.35, 0.8), cut=(0.02, 0.55), shut=0.92, lw=0.2, lift=-0.002)


def fusionmoth(src, dst):
    k = Kit(src, coat="metal"); b = Bird(k); V = 0.0085
    add_frame(b); add_body(b); add_tail(b); add_head(b); add_wings(b); add_arms(b)
    b.build(voxel=V, smooth=3, band=0.004, wband=0.02); add_eyes(b)
    follow(k, {"wing": lambda P: 0.23 * smoothstep(60 * Q, 150 * Q, np.abs(P[:, 0])), "head": lambda P: np.full(len(P), 0.7), "leg": lambda P: np.full(len(P), 0.5), "hind": lambda P: np.full(len(P), 0.5)}); k.export(dst)


if __name__ == "__main__":
    fusionmoth(*args())
