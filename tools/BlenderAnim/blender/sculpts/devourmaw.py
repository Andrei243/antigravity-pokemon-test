# Devourmaw (No. 2799 of our own, grown from Guzzlord) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/devourmaw.py -- <the export's Devourmaw.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/alola/2799-Devourmaw.jpg) and its three views: Guzzlord's black glutton risen
# into a hunched dragon, navy above and purple beneath: a long jaw full of teeth under a red glare, a mane of dark spines,
# bone horns on its shoulders and arms, hands that are mouths of their own, great ragged fins down its back to a tail that
# curls up; and what a player must see first, the second mouth that gapes in its chest, ringed in fangs, a tongue in it.
# `fang` (a bent six-sided tooth or horn), `crack` (a line of red laid along any skin) and `ragged` (a torn dorsal fin) are of
# use to others.
# Joints: body (0, 0, 0.33), arm (0.216, 0, 0.44), head (0, -0.043, 0.528), tail (0, 0.162, 0.22), leg (0.13, 0, 0.132).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, slab, loop, srgb, unit, axes, spline, smoothstep, inside, outward, boxy, sibling, args

gl = sibling("glacirune")
Bird, ramp = gl.Bird, gl.ramp
lick = sibling("kirinine").lick
caster = sibling("cerberhound").caster
so, ex = sibling("somnarna"), sibling("excavabbit")

HIDE, HIDEL, HIDED = "#282F45", "#3B4664", "#181C2A"
BELLY, BELLYD = "#493C5F", "#332A45"
FIN = [(0.0, "#262238"), (0.5, "#443B60"), (1.0, "#665A8A")]
BONE = ("#7E755F", "#BDB49A", "#DDD6C0")
GUM, THROAT, TONGUE, TONGUEL, RED = "#82303E", "#1E0A12", "#6E3C66", "#93588A", "#8E2A38"
EYE, EYEL, INK, GLOW = "#FF3A2A", "#FFC0A0", "#0E0A12", (0.9, 0.12, 0.08)


def fang(b, name, p, d, L, r, bone, bend=(0, 0, 0), tones=BONE, mirror=False, m=6, sunk=0.25):
    """A tooth, a claw, a horn: six-sided, from p along d, its point carried off by bend; dark at the root, pale at the tip."""
    p, d, q = np.array(p, float), unit(*d), np.array(bend, float); a, c = axes(d); V, T = [], []
    for t, g in ((-sunk, 0.9), (0.0, 1.0), (0.38, 0.8), (0.72, 0.46)):
        for w in np.arange(m) * 2 * math.pi / m:
            V.append(p + d * L * t + q * L * max(t, 0) ** 2 + (a * math.cos(w) + c * math.sin(w)) * r * g); T.append(max(t, 0) + 0.12 * math.sin(w))
    V.append(p + d * L + q * L); T.append(1.0); n = len(V) - 1
    F = [[i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j] for i in range(3) for j in range(m)] + [[3 * m + j, 3 * m + (j + 1) % m, n] for j in range(m)] + [list(range(m))[::-1]]
    b.add(name, outward((np.array(V), F)), None, bone, tint=ramp(T, [(0.0, tones[0]), (0.3, tones[1]), (1.0, tones[2])]), fuse=False, mirror=mirror, surface="shell")


def crack(b, tree, name, pts, w, bone, mirror=False):
    """A line of red in the hide: through pts, each brought down onto the skin, fine at both ends."""
    L = spline(pts, n=15); P = []
    for q in L:
        h = tree.find_nearest(Vector(q)); P.append(np.array(h[0]) + np.array(h[1]) * 0.0012)
    b.add(name, outward(tube(P, w * 0.8 * np.interp(np.linspace(0, 1, 15), [0, 0.3, 0.7, 1], [0.3, 1, 0.9, 0.25]), seg=6, per=1)), RED, bone, fuse=False, mirror=mirror, surface="scales")


def ragged(b, name, p, out_, up, big, bone, seed=0, thick=0.02, points=5, fan=78, flip=1):
    """A torn fin: points of unlike length fanned from its root, bitten back between them; dark at the root, pale at its points."""
    rs = np.random.RandomState(seed); e, z = unit(*out_), np.array(up, float); z = unit(*(z - e * (z @ e))); O = [(-0.02, -0.34), (-0.05, 0.3)]; A = np.radians(np.linspace(fan, -fan * 0.62, points)); T = [0.0, 0.0]
    for i, a in enumerate(A):
        l = (0.72 + 0.36 * math.sin(math.pi * (i + 0.9) / (points + 0.6))) * rs.uniform(0.88, 1.1); O.append((l * math.cos(a), l * math.sin(a))); T.append(1.0)
        if i < points - 1:
            m = (a + A[i + 1]) / 2 + 0.1; g = l * rs.uniform(0.5, 0.62); O.append((g * math.cos(m) + 0.02, g * math.sin(m))); T.append(0.5)
            k = a * 0.45 + A[i + 1] * 0.55; h = l * rs.uniform(0.62, 0.7); O.insert(-1, (h * math.cos(a * 0.75 + A[i + 1] * 0.25), h * math.sin(a * 0.75 + A[i + 1] * 0.25))); T.insert(-1, 0.62)
    V, F = slab([(x * big, y * big) for x, y in O], p, e, z, thick); r = np.linalg.norm(V - np.array(p), axis=1) / big; n = np.cross(e, z); edge = 0.1 * np.sign((V - np.array(p)) @ n)
    b.add(name, (V, F), None, bone, tint=ramp(np.clip((r - 0.1) / 0.95 + edge * 0, 0, 1), FIN), fuse=False, surface="skin")


# ==== the body ======================================================================================================================
MAW, MR = np.array((0.0, -0.205, 0.41)), np.array((0.106, 0.118, 0.116))
TAIL = [(0.0, 0.09, 0.25), (0.02, 0.18, 0.185), (0.066, 0.268, 0.142), (0.128, 0.335, 0.142), (0.188, 0.366, 0.19), (0.212, 0.356, 0.262), (0.196, 0.326, 0.33)]
TR = [0.112, 0.092, 0.072, 0.056, 0.043, 0.029, 0.008]


def add_body(b):
    b.add("trunk", tube([(0, 0.035, 0.235), (0, 0.006, 0.33), (0, -0.008, 0.43), (0, -0.014, 0.53), (0, -0.022, 0.6)], [0.13, 0.155, 0.158, 0.146, 0.108], seg=26), HIDE, "body")
    b.add("gut", ell((0, -0.05, 0.36), (0.148, 0.125, 0.15)), HIDE, "body")
    b.add("hump", ell((0, 0.035, 0.56), (0.13, 0.11, 0.1)), HIDE, "body")
    b.add("pec", ell((0.07, -0.095, 0.55), (0.085, 0.062, 0.055), rot=(0, 14, 0)), HIDE, "body", mirror=True)
    b.add("neck", tube([(0, -0.02, 0.59), (0, -0.075, 0.645), (0, -0.13, 0.675)], [0.108, 0.094, 0.076], seg=22), HIDE, "head")
    b.add("tail", tube(TAIL, TR, seg=18), HIDE, "tail")
    # legs bent and wide under it
    b.add("thigh", ell((0.132, -0.012, 0.2), (0.088, 0.112, 0.108), rot=(18, 0, 0)), HIDE, "leg{s}", mirror=True)
    b.add("shin", tube([(0.152, -0.062, 0.145), (0.158, -0.01, 0.085), (0.16, -0.012, 0.055)], [0.07, 0.058, 0.055], seg=18), HIDE, "leg{s}", mirror=True)
    b.add("foot", ell((0.164, -0.052, 0.031), (0.062, 0.084, 0.031), deform=boxy(2.4)), HIDE, "leg{s}", mirror=True)
    for i, (x, y) in enumerate(((-0.042, -0.108), (0.002, -0.126), (0.046, -0.11))):
        p = np.array((0.164 + x, y, 0.028)); b.add(f"toe{i}", ell(p, (0.0225, 0.036, 0.026), sub=3), HIDE, "leg{s}", mirror=True); fang(b, f"toeclaw{i}", p + (x * 0.1, -0.022, 0.002), (x * 3, -1, -0.12), 0.052, 0.0155, "leg{s}", (0, 0, -0.3), mirror=True)
    fang(b, "heelclaw", (0.222, -0.02, 0.046), (0.7, -0.75, -0.1), 0.036, 0.0125, "leg{s}", (0, 0, -0.3), mirror=True)


def paints(b):
    """Purple beneath: the breast and belly, the throat, the tail's under side; and a paler light along the ridges of its back."""
    f = lambda P: P[:, 1] + 0.045 + 0.35 * np.abs(P[:, 0]) - 0.1 * smoothstep(0.22, 0.12, P[:, 2])
    b.paint(lambda P: inside(f(P), 0.012) * inside(P[:, 2] - 0.63, 0.02), BELLY, on=["trunk", "gut", "pec"])
    b.paint(lambda P: inside(P[:, 2] - 0.615 + 0.35 * (P[:, 1] + 0.1), 0.01) * (P[:, 1] < 0.0), BELLY, on=["neck"])
    L = spline(TAIL, n=60); R = np.interp(np.linspace(0, 1, 60), np.linspace(0, 1, 7), TR)
    def under(P):
        j = ((P[:, None] - L[None]) ** 2).sum(2).argmin(1); T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); o = np.array([0.35, 0.1, -1.0]); return inside(0.12 - ((P - L[j]) @ unit(*o)) / R[j], 0.12) * (P[:, 1] > 0.13) * smoothstep(54, 44, j)
    b.paint(under, BELLY, on=["tail"])
    b.paint(lambda P: 0.5 * inside(np.abs((P[:, 2] * 34 + np.abs(P[:, 0]) * 5) % 1 - 0.5) - 0.12, 0.1) * inside(f(P) + 0.01, 0.012) * inside(P[:, 2] - 0.29, 0.02), BELLYD, on=["gut", "trunk"])
    b.paint(lambda P: 0.55 * smoothstep(0.0, 0.05, P[:, 1]) * smoothstep(0.5, 0.64, P[:, 2]), HIDEL, on=["hump", "trunk"])


def add_maw(b, tree):
    """The mouth in its chest: a hollow lined in red, a rim of gum, fangs all round, a tongue, and its throat."""
    at = caster(tree, lambda u, v: (np.array([u, -0.6, v]), np.array([0, 1.0, 0]))); t = np.linspace(0, 2 * math.pi, 26, endpoint=False)
    # its outline: wide, its corners drawn out and up
    x, z = MR[0] * 0.95 * np.sign(np.cos(t)) * np.abs(np.cos(t)) ** 0.85, MAW[2] + MR[2] * 0.93 * np.sin(t) + 0.012 * np.cos(t) ** 2
    rim = at(x, z, np.zeros(26)); b.add("gum", loop(rim, 0.0145, seg=10, per=3), GUM, "body", fuse=False, surface="skin")
    k = b.k; b.add("maw", ell(MAW, MR), "#5A1F2B", "body", carve=True, fuse=False)
    b.add("throat", ell((0.0, -0.092, 0.44), (0.07, 0.022, 0.06), sub=3), THROAT, "body", fuse=False, surface="skin")
    P = [(0.0, -0.088, 0.37), (0.0, -0.13, 0.362), (0.003, -0.172, 0.35), (0.006, -0.198, 0.33)]; V, F = lick(P, [0.03, 0.045, 0.043, 0.02], (0, -0.35, 1), 0.5); b.add("tongue", (V, F), None, "body", tint=ex.lit(V, F, (BELLYD, TONGUE, TONGUEL)), fuse=False, surface="skin")
    for i in range(3):                                           # ridges in its roof
        q = np.radians(np.linspace(24, 156, 11)); r = 0.86 - 0.17 * i; y = MAW[1] + MR[1] * math.sqrt(1 - r * r) - 0.004
        b.add(f"roof{i}", outward(tube(np.stack([np.cos(q) * MR[0] * r, 0 * q + y, MAW[2] + np.sin(q) * MR[2] * r], 1), [0.002] + [0.0065] * 9 + [0.002], seg=6, per=1)), GUM, "body", fuse=False, surface="skin")
    # the fangs: unlike one another, the corner ones the least, two great ones above and two below
    for row, angs, longs in (("u", (158, 137, 117, 98, 80, 61, 42, 22), (0.034, 0.05, 0.044, 0.06, 0.046, 0.066, 0.048, 0.034)), ("l", (202, 222, 243, 262, 281, 301, 321, 340), (0.036, 0.066, 0.046, 0.05, 0.048, 0.072, 0.054, 0.036))):
        for i, (a, L) in enumerate(zip(angs, longs)):
            q = math.radians(a); p = at([MR[0] * 0.93 * np.sign(math.cos(q)) * abs(math.cos(q)) ** 0.85], [MAW[2] + MR[2] * 0.92 * math.sin(q) + 0.012 * math.cos(q) ** 2], [0.006])[0]
            d = unit(-0.42 * math.cos(q), -0.34, -math.sin(q)); fang(b, f"fang{row}{i}", p, d, L, 0.0098 + L * 0.095, "body", (0, 0.28, 0))


# ==== the head =======================================================================================================================
def add_head(b):
    b.add("skull", ell((0, -0.162, 0.69), (0.068, 0.082, 0.056)), HIDE, "head")
    b.add("cheekbone", ell((0.048, -0.168, 0.672), (0.03, 0.05, 0.034)), HIDE, "head", mirror=True)
    b.add("snout", tube([(0, -0.19, 0.682), (0, -0.232, 0.676), (0, -0.268, 0.665)], [0.052, 0.046, 0.036], seg=20), HIDE, "head")
    b.add("nostril", ell((0.02, -0.284, 0.68), (0.0145, 0.018, 0.0125)), HIDE, "head", mirror=True)
    b.add("brow", tube([(0.014, -0.226, 0.708), (0.038, -0.212, 0.724), (0.066, -0.176, 0.738)], [0.0135, 0.017, 0.0135]), HIDE, "head", mirror=True)
    b.add("jaw", tube([(0, -0.128, 0.622), (0, -0.19, 0.604), (0, -0.246, 0.6)], [0.05, 0.046, 0.034], seg=20), BELLY, "head")
    b.add("jawside", tube([(0.052, -0.13, 0.642), (0.05, -0.18, 0.614), (0.026, -0.242, 0.604)], [0.028, 0.0215, 0.0175]), BELLY, "head", mirror=True)
    b.add("palate", ell((0, -0.182, 0.642), (0.05, 0.064, 0.026)), "#4A1822", "head")
    b.add("hinge", ell((0.054, -0.142, 0.65), (0.02, 0.026, 0.026)), GUM, "head", mirror=True)
    b.paint(lambda P: inside(np.abs(P[:, 2] - 0.643 - 0.05 * (P[:, 1] + 0.24)) - 0.0085, 0.004) * inside(P[:, 1] + 0.15, 0.006), GUM, on=["snout", "cheekbone"])
    # teeth: a row above and a row below, the canines long
    for i, (y, L) in enumerate(((-0.29, 0.021), (-0.272, 0.034), (-0.25, 0.022), (-0.23, 0.027), (-0.21, 0.021), (-0.19, 0.023), (-0.171, 0.017))):
        x = [0.012, 0.028, 0.036, 0.041, 0.0455, 0.049, 0.052][i]; fang(b, f"tu{i}", (x, y, 0.645 + 0.002 * i), (0.12, -0.12, -1), L, 0.0078, "head", mirror=True, m=5)
    for i, (y, L) in enumerate(((-0.268, 0.02), (-0.25, 0.026), (-0.228, 0.02), (-0.207, 0.023), (-0.186, 0.018), (-0.166, 0.017))):
        x = [0.01, 0.025, 0.036, 0.044, 0.051, 0.056][i]; fang(b, f"tl{i}", (x, y, 0.613 + 0.004 * i), (0.16, -0.12, 1), L, 0.0075, "head", mirror=True, m=5)
    # bone spurs on the jaw, the chin and the cheek
    for i, (p, d, L, r) in enumerate((((0.07, -0.125, 0.645), (0.8, 0.45, 0.25), 0.05, 0.0135), ((0.07, -0.14, 0.615), (0.8, 0.25, -0.25), 0.038, 0.0115), ((0.055, -0.165, 0.594), (0.6, 0.1, -0.7), 0.03, 0.0105), ((0.018, -0.236, 0.58), (0.15, -0.25, -1), 0.032, 0.0105))):
        fang(b, f"spur{i}", p, d, L, r, "head", (0, 0.1, 0.1), mirror=True)
    # the mane: dark spines laid back over skull and neck in rows, two of them horns
    dark = (HIDED, HIDE, HIDEL); fang(b, "horn", (0.05, -0.135, 0.735), (0.32, 0.42, 1), 0.1, 0.0195, "head", (0.05, 0.35, 0), tones=dark, mirror=True)
    rows = [(-0.19, 0.735, 0.0, 0.034, 1), (-0.17, 0.738, 0.026, 0.045, 2), (-0.14, 0.746, 0.0, 0.052, 1), (-0.118, 0.74, 0.028, 0.056, 2), (-0.09, 0.744, 0.0, 0.06, 1), (-0.085, 0.722, 0.056, 0.062, 2), (-0.062, 0.73, 0.03, 0.062, 2), (-0.03, 0.728, 0.0, 0.062, 1), (-0.05, 0.69, 0.084, 0.062, 2), (-0.09, 0.68, 0.08, 0.056, 2), (-0.022, 0.704, 0.052, 0.064, 2)]
    for i, (y, z, x, L, n) in enumerate(rows):
        fang(b, f"mane{i}", (x, y, z - 0.012), (x * 5.5, 0.85, 0.75 if x < 0.05 else 0.35), L, 0.0165, "head", (0, 0.25, -0.1), tones=dark, mirror=n == 2, m=5, sunk=0.35)


# ==== fins, horns, scars ================================================================================================================
def add_spines(b, tree):
    e1, e2, up = unit(0.55, 0.84, 0.25), unit(0.12, 0.98, 0.25), (0, -0.12, 1)
    for i, (p, big, d, seed, fan) in enumerate((((0.045, 0.05, 0.63), 0.17, e1, 1, 84), ((0.05, 0.09, 0.545), 0.25, e1, 2, 72), ((0.045, 0.118, 0.44), 0.205, e1, 3, 54), ((0.04, 0.128, 0.345), 0.15, e1, 4, 50), ((-0.045, 0.08, 0.59), 0.19, e2, 5, 80), ((-0.05, 0.112, 0.48), 0.185, e2, 6, 62), ((-0.045, 0.124, 0.385), 0.14, e2, 7, 52))):
        ragged(b, f"fin{i}", p, d + np.array([0, 0, 0.12]), up, big, "body", seed=seed, fan=fan, thick=0.022, points=5 if big > 0.15 else 4)
    # smaller ones ride the tail
    L = spline(TAIL, n=61); R = np.interp(np.linspace(0, 1, 61), np.linspace(0, 1, 7), TR); T = np.gradient(L, axis=0)
    for i, (j, g) in enumerate(((7, 0.095), (14, 0.08), (21, 0.068), (28, 0.056), (35, 0.046), (42, 0.038), (49, 0.03))):
        t = unit(*T[j]); w = np.array([-0.25, -0.1, 1.0]) if j < 40 else np.array([-0.5, -0.6, 0.45]); w = unit(*(w - t * (w @ t))); p = L[j] + w * R[j] * 0.75; fang(b, f"ridge{i}", p, w * 0.9 + t * 0.5, g, g * 0.32, "tail", t * 0.2, tones=(FIN[0][1], FIN[1][1], FIN[2][1]), m=5)
    for i, (P, w, bone) in enumerate((([(0.095, -0.09, 0.7), (0.1, -0.06, 0.665), (0.092, -0.085, 0.63)], 0.0062, "head"), ([(0.105, -0.055, 0.7), (0.112, -0.028, 0.66), (0.104, -0.05, 0.62)], 0.0062, "head"), ([(0.13, -0.15, 0.585), (0.09, -0.16, 0.565), (0.075, -0.17, 0.545)], 0.0058, "body"),
                                  ([(0.215, -0.08, 0.6), (0.18, -0.1, 0.61), (0.15, -0.1, 0.6)], 0.006, "body"), ([(0.215, -0.06, 0.24), (0.18, -0.12, 0.235), (0.14, -0.13, 0.245)], 0.0062, "leg{s}"), ([(0.22, -0.06, 0.205), (0.19, -0.12, 0.2), (0.155, -0.13, 0.212)], 0.0062, "leg{s}"),
                                  ([(0.12, 0.12, 0.52), (0.13, 0.12, 0.45), (0.1, 0.14, 0.4), (0.12, 0.13, 0.33)], 0.0068, "body"), ([(0.13, 0.12, 0.45), (0.15, 0.1, 0.42), (0.155, 0.08, 0.38)], 0.0055, "body"))):
        crack(b, tree, f"scar{i}", P, w, bone, mirror=True)
    for i, j in enumerate((10, 19, 28, 37)):
        t = unit(*T[j]); s = unit(*np.cross(t, (0, 0, 1.0))); u = np.cross(s, t); u = u * np.sign(u[2])
        for g in (1, -1):
            crack(b, tree, f"tailscar{i}{g}", [L[j] + (u * 0.75 + s * g * 0.75) * R[j], L[j] + s * g * R[j] + t * 0.012, L[j] + (s * g - u * 0.3) * R[j] + t * 0.004], 0.0058, "tail")


# ==== the arms: each hand a mouth =======================================================================================================
S_, E_, W_ = np.array((0.188, -0.002, 0.572)), np.array((0.262, 0.018, 0.425)), np.array((0.268, -0.062, 0.315))


def add_arms(b):
    A = "arm{s}"
    b.add("delt", ell(S_ + (0.012, 0, 0.012), (0.082, 0.088, 0.084)), HIDE, A, mirror=True)
    b.add("arm", tube([S_, S_ * 0.45 + E_ * 0.55, E_, E_ * 0.45 + W_ * 0.55, W_], [0.07, 0.066, 0.058, 0.066, 0.06], seg=20), HIDE, A, mirror=True)
    f = unit(-0.12, -0.92, -0.36); u = np.array([0.0, -0.3, 1.0]); u = unit(*(u - f * (u @ f))); x = np.cross(f, u); c = W_ + f * 0.035 - u * 0.02; q = lambda a, g, h: c + x * a + f * g + u * h
    from mathutils import Matrix
    M = np.stack([x, -f, u], 1)
    turn = lambda V: V @ M.T
    def lobe(name, at, r, colour):
        V, F = ell((0, 0, 0), r, deform=boxy(2.3)); b.add(name, outward((turn(V) + at, F)), colour, A, mirror=True)
    lobe("back", q(0, 0.02, 0.052), (0.072, 0.066, 0.036), HIDE); lobe("palm", q(0, 0.026, -0.088), (0.064, 0.07, 0.029), BELLY); lobe("heel", q(0, -0.034, -0.018), (0.064, 0.034, 0.074), HIDE); lobe("gullet", q(0, -0.006, -0.016), (0.055, 0.036, 0.06), "#6A2432")
    for i, (a, L) in enumerate(((-0.047, 0.064), (0.0, 0.074), (0.047, 0.066))):      # three fingers that hook down over the mouth
        P = [q(a, 0.045, 0.058), q(a * 1.12, 0.09, 0.056), q(a * 1.2, 0.118, 0.034)]; b.add(f"finger{i}", tube(P, [0.0285, 0.0255, 0.0205]), HIDE, A, mirror=True)
        fang(b, f"claw{i}", P[-1] - u * 0.006, -u * 0.95 + f * 0.25, L, 0.0165, A, -f * 0.35, mirror=True)
    for i, a in enumerate((-0.05, -0.027, 0.0, 0.027, 0.05)):
        fang(b, f"low{i}", q(a, 0.08 - abs(a) * 0.35, -0.07), u + f * 0.3, 0.05 if i % 2 else 0.038, 0.0112, A, -f * 0.2, mirror=True)
        if i in (1, 3):
            fang(b, f"up{i}", q(a * 0.86, 0.066, 0.026), -u + f * 0.1, 0.03, 0.0088, A, mirror=True)
    for s in (1, -1):
        fang(b, f"side{s}", q(0.056 * s, 0.03, -0.07), u + x * 0.25 * s, 0.036, 0.0102, A, mirror=True)
    # the horns of its shoulders
    for i, (p, d, L_, r) in enumerate((((0.2, -0.02, 0.645), (0.3, 0.12, 1), 0.105, 0.03), ((0.152, -0.05, 0.648), (0.0, -0.25, 1), 0.058, 0.0185), ((0.248, 0.02, 0.615), (0.85, 0.3, 0.7), 0.072, 0.022), ((0.25, -0.05, 0.585), (1, -0.4, 0.3), 0.045, 0.0165))):
        fang(b, f"shoulder{i}", p, d, L_, r, A, (0, 0.12, 0), mirror=True, sunk=0.4)
    # bone spines down the outer edge of the forearm, the first the greatest
    d = unit(*(W_ - E_))
    for i, (t, L, r) in enumerate(((-0.12, 0.1, 0.024), (0.22, 0.072, 0.0185), (0.55, 0.055, 0.0155), (0.85, 0.042, 0.0135))):
        p = E_ + (W_ - E_) * t; o = unit(0.62, 0.78, 0.3); fang(b, f"spine{i}", p + o * 0.05, o + (0, 0, 0.75), L, r, A, (0, 0, 0.2), mirror=True, sunk=0.4)
    for i, (t, L) in enumerate(((0.05, 0.036), (0.45, 0.034))):
        p = E_ + (W_ - E_) * t; o = unit(1, -0.25, 0.2); fang(b, f"stud{i}", p + o * 0.052, o + (0, 0, 0.6), L, 0.0125, A, (0, 0, 0.2), mirror=True, sunk=0.4)


def arm_paints(b):
    b.paint(lambda P: inside(np.abs(P[:, 0]) - np.interp(P[:, 2], [0.3, 0.42, 0.5], [0.238, 0.232, 0.19]) + 0.4 * (P[:, 1] + 0.03), 0.01) * inside(P[:, 2] - 0.51, 0.01) * inside(0.33 - P[:, 2], 0.01), BELLY, on=["arm"])


def arm_marks(b, tree):
    for i, P in enumerate(([(0.29, -0.06, 0.46), (0.31, -0.03, 0.42), (0.3, -0.06, 0.385)], [(0.25, -0.09, 0.61), (0.22, -0.1, 0.59), (0.235, -0.1, 0.555)], [(0.32, 0.0, 0.52), (0.31, 0.05, 0.49), (0.31, 0.04, 0.44)])):
        crack(b, tree, f"armscar{i}", P, 0.0062, "arm{s}", mirror=True)


def eyes(b, tree, g):
    """Red coals under a heavy brow, in dark sockets."""
    E = [so.Face(tree, g((0.0435, -0.214, 0.7)), (0.62, -0.78, 0.06), s) for s in (1, -1)]; half = (0.0255, 0.0165); a, h = half
    pts = lambda k: [(u * a * k, v * h * k) for u, v in ((-1.0, -0.55), (-0.3, 0.05), (0.4, 0.6), (1.02, 0.95), (0.95, -0.1), (0.35, -0.8), (-0.45, -0.95))]
    look = lambda u, v: ramp(np.hypot(u / a, v / h * 0.8), [(0, EYEL), (0.35, "#FF6A4A"), (0.8, EYE)])
    def lay(state):
        for f, sd in zip(E, "RL"):
            so.eye(b, f, "eye" + sd, state, [(pts(1.26), INK, None, 0.003), (pts(0.95), look, GLOW, 0.0052)], half, INK if state in ("Open", "Fierce") else EYE, brow=(0.2, 0.55), line=0.34, fine=0.006, surface="shell")
    sibling("raitenko").states(b, lay)


VOXEL = 0.0072


def devourmaw(src, out):
    k = Kit(src, coat="scales"); b = Bird(k)
    add_body(b); trunk = b.skin(VOXEL); add_head(b); g = b.grow((0, -0.09, 0.655), 1.13, keep=("neck",)); tree = b.skin(VOXEL)
    paints(b); add_maw(b, trunk); add_spines(b, tree)
    b.build(voxel=VOXEL, smooth=4, band=0.006, wband=0.04)
    eyes(b, tree, g)
    add_arms(b); arm = b.skin(VOXEL); arm_paints(b); arm_marks(b, arm)
    b.build(voxel=0.0077, smooth=4, band=0.006, wband=0.04, name="arms")
    sibling("aurelias").ease(k.ob, {"arm": 0.6})                    # the shoulders stand over their joints: they go a share of the way
    k.export(out)


if __name__ == "__main__":
    devourmaw(*args())
