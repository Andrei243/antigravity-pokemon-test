# Banshemane (No. 2987 of our own, grown from Flutter Mane) sculpted from nothing on the skeleton and clips of the game's
# own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/banshemane.py -- <the export's Banshemane.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/paldea/2987-Banshemane.jpg) and the side view of its three-view sheet:
# Flutter Mane grown into a mourner. A small white face with great lit eyes under three red gems; its new feature, a veil
# of feathers in grey and rose that rises off the brow, falls behind to the ground and trails out to the +X side; a mantle
# of the same feathers over the shoulders, two thin white hands under it, and a gown that runs from mauve to wine and ends
# in rags. It hovers. The wings' bones have no wing here: they lift the mantle and the veil's flanks by a small share.
# For others: quill (a feather with nicked vanes whose colour runs grey to rose), Fall (the veil as a surface: places by the
# angle round and the way down), rag (a torn streamer of cloth).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, srgb, unit, spline, smoothstep, inside, outward, sibling, args

gl = sibling("glacirune"); Bird, vane, ramp = gl.Bird, gl.vane, gl.ramp
ex = sibling("excavabbit"); eyes_of, so = ex.eyes_of, ex.so
cutout = sibling("totemsight").cutout
tier = sibling("huggrizzle").tier

GREY, GREYL, GREYD, CORE = "#8D8485", "#A39A99", "#6F6668", "#5A5154"
ROSE, ROSEL, ROSED = "#CF9AA4", "#DFB3BA", "#A87582"
SKIN, SKIND = "#C6CDD9", "#A2A8BC"
GOWN = [(0, "#A98796"), (0.28, "#A06882"), (0.55, "#944766"), (0.8, "#73304E"), (1, "#5A2440")]
WINE, INK = "#7E3453", "#4A2036"
FACE = np.array([0.0, -0.085, 0.842])
EYE = ((0.0425, -0.15, 0.842), (0.42, -0.9, 0.04))


class Fall:
    """The veil: p(a, s) a degrees round from the front toward +X, s from the crown (0) to the hem (1); out(a, s) the way
    off it. It is broad at the flanks and deepest behind; before the body it draws in, to leave the gown its room."""
    S = np.array([0.0, 0.07, 0.16, 0.26, 0.4, 0.55, 0.7, 0.85, 1.0])
    RHO = np.array([0.03, 0.095, 0.145, 0.172, 0.188, 0.196, 0.198, 0.196, 0.205])
    Z = np.array([0.965, 0.955, 0.915, 0.85, 0.735, 0.61, 0.485, 0.36, 0.235])
    YC = np.array([0.0, 0.02, 0.04, 0.055, 0.075, 0.085, 0.09, 0.1, 0.125])

    @classmethod
    def p(cls, a, s, off=0.0):
        a, s = np.broadcast_arrays(np.asarray(a, float), np.asarray(s, float)); r = np.radians(a); f = lambda T: np.interp(s, cls.S, T); rho = f(cls.RHO) + off
        front = smoothstep(62, 25, np.abs((a + 180) % 360 - 180)) * smoothstep(0.2, 0.34, s); back = 0.5 - 0.5 * np.cos(r)
        rho = rho * (1 - 0.62 * front); return np.stack([rho * np.sin(r) * 1.1, f(cls.YC) - rho * np.cos(r) * (0.78 + 0.52 * back), f(cls.Z)], -1)

    @classmethod
    def out(cls, a, s):
        n = np.cross(cls.p(a + 2, s) - cls.p(a - 2, s), cls.p(a, min(s + 0.01, 1)) - cls.p(a, max(s - 0.01, 0))); n = unit(*n); q = cls.p(a, s) - np.array([0, np.interp(s, cls.S, cls.YC), np.interp(s, cls.S, cls.Z) - 0.03])
        return n * (1 if n @ q > 0 else -1)


def quill(b, name, P, half, face, stops, thick=0.013, seed=0, nicks=1, bone="body", n=15, tilt=0.0, sharp=False):
    """A feather along P with its flat to face: stops its colours from root to tip, darker along the shaft and at the
    trailing edge, its vanes nicked in nicks places a side."""
    rs = np.random.RandomState(seed); L = spline(P, n=n); t = np.linspace(0, 1, n)
    w = half * np.interp(t, [0, 0.1, 0.3, 0.58, 0.8, 0.93, 1], [0.42, 0.7, 0.94, 1.0, 0.7, 0.3, 0.02] if not sharp else [0.5, 0.8, 1.0, 0.82, 0.5, 0.2, 0.01]); W = [w.copy(), w.copy()]
    for s in (0, 1):
        for j in rs.choice(np.arange(int(n * 0.45), n - 3), nicks, replace=False):    # bitten in at once, grown out again
            W[s][j] *= 0.7; W[s][j + 1] *= 0.86
    (V, F), a, u, k = vane(L, W[0], W[1], face, thick, tilt)
    C = ramp(np.clip(a + 0.07 * np.abs(u) + rs.uniform(-0.05, 0.05), 0, 1), stops) * np.where(np.abs(u) < 0.5, 0.88, np.where(u > 0, 1.04, 0.95))[:, None]
    b.add(name, (V, F), None, bone, tint=np.clip(C * np.where(k < 0, 0.8, 1.0)[:, None], 0, 1), fuse=False, surface="fur")


TIPPED = [(0, GREYD), (0.18, GREY), (0.5, GREY), (0.64, ROSE), (0.88, ROSE), (1, ROSEL)]
GREYS = [(0, GREYD), (0.3, GREY), (0.75, GREYL), (0.9, ROSE), (1, ROSEL)]
ROSY = [(0, GREY), (0.2, ROSED), (0.45, ROSE), (1, ROSEL)]
TRAIN = [(0, GREYD), (0.35, GREY), (0.85, GREYL), (1, GREY)]


def add_body(b):
    A = np.linspace(0, 360, 40, endpoint=False); b.add("veil", ex.solid(np.array([Fall.p(A, s, -0.022) for s in np.linspace(0.0, 0.97, 22)])), CORE, "body")
    egg = lambda V: V * np.stack([1 - 0.36 * np.clip(-V[:, 2], 0, 1) ** 1.5, 1 - 0.12 * np.clip(-V[:, 2], 0, 1), np.ones(len(V))], 1)
    b.add("face", ell(FACE, (0.084, 0.074, 0.094), deform=egg), SKIN, "body"); b.add("nose", ell(FACE + (0, -0.066, -0.028), (0.0075, 0.0115, 0.014)), SKIN, "body"); b.add("chin", ell(FACE + (0, -0.046, -0.07), (0.021, 0.02, 0.016)), SKIN, "body")
    b.add("neck", tube([(0, -0.045, 0.79), (0, -0.05, 0.725), (0, -0.05, 0.68)], [0.031, 0.028, 0.045]), SKIN, "body")
    b.add("bust", tube([(0, -0.05, 0.66), (0, -0.058, 0.6), (0, -0.056, 0.54), (0, -0.05, 0.48)], [0.058, 0.066, 0.056, 0.066]), "#A98796", "body")
    b.add("shoulder", ell((0.062, -0.035, 0.668), (0.046, 0.042, 0.032), rot=(0, 24, 0)), GREYD, "body", mirror=True)
    b.paint(lambda P: 0.55 * smoothstep(0.775, 0.735, P[:, 2]) * inside(np.abs(P[:, 0]) - 0.05, 0.01) * (P[:, 1] < -0.03), SKIND, on=["neck", "chin"])


def add_face(b, tree):
    st = dict(fuse=False, surface="skin"); f = so.Face(tree, FACE + (0, -0.07, -0.05), (0, -1, -0.12))
    b.add("lips", cutout(f.at, [(-0.0145, 0.001), (-0.005, 0.0045), (0, 0.003), (0.005, 0.0045), (0.0145, 0.001), (0.006, -0.0055), (-0.006, -0.0055)], 0.0022, 0.005, 0.02), "#A98B9B", "body", **st)
    b.add("mouth", cutout(f.at, [(-0.0155, 0.0014), (0, -0.0003), (0.0155, 0.0014), (0.0155, -0.0002), (0, -0.0022), (-0.0155, -0.0002)], 0.0034, 0.005, 0.02), INK, "body", **st)
    # the rose shadow about the eyes, then the gems: the middle one the largest, all smaller than an eye
    for s, side in ((1, "R"), (-1, "L")):
        e = so.Face(tree, EYE[0], EYE[1], s); b.add("rose" + side, cutout(e.at, so.oval(0.0365, 0.0285, (0.002, 0.001), n=22), 0.0016, 0.005, 0.014), "#C2A6B8", "body", **st)
    for i, (x, z, w, h) in enumerate(((0.0, 0.058, 0.0092, 0.0148), (0.028, 0.053, 0.0068, 0.0108), (-0.028, 0.053, 0.0068, 0.0108))):
        g = so.Face(tree, FACE + (x, -0.055, z), (x * 11, -1, 0.5)); O = [(0, h), (w * 0.8, h * 0.45), (w, -0.1 * h), (w * 0.62, -h * 0.66), (0, -h), (-w * 0.62, -h * 0.66), (-w, -0.1 * h), (-w * 0.8, h * 0.45)]
        b.add(f"set{i}", cutout(g.at, [(u * 1.3, v * 1.2) for u, v in O], 0.0022, 0.006, 0.02), "#8D8A9E", "body", **st); b.add(f"gem{i}", cutout(g.at, O, 0.0062, 0.008, 0.02), "#B3142F", "body", fuse=False, surface="shell")
        b.add(f"spark{i}", cutout(g.at, [(u * 0.34 - w * 0.25, v * 0.3 + h * 0.34) for u, v in O], 0.0078, 0.004, 0.02), "#F0A9B2", "body", **st)


def add_veil(b):
    i = 0
    # off the brow: a fan of short feathers that sweep up and back from the hairline
    for r, (n, out_, z0, L, half, back) in enumerate(((13, 0.079, 0.0, 0.15, 0.024, 0.8), (12, 0.087, 0.004, 0.2, 0.029, 1.0), (11, 0.082, 0.012, 0.33, 0.037, 1.35))):
        for j in range(n):
            w = math.radians(-128 + 256 * (j + 0.5 * (r % 2)) / (n - 0.5 if r % 2 == 0 else n)); m = np.array([math.sin(w), 0, math.cos(w)]); p = FACE + m * (out_ + 0.014 * max(math.cos(w), 0)) * (1, 1, 1.08) + (0, -0.036 + 0.03 * r + 0.012 * abs(math.sin(w)), z0)
            d = unit(*(m * (0.3 + 0.55 * abs(math.sin(w))) + np.array([0, back, 0.1]))); down = np.array([0, 0.25, -1.0]) * (0.16 + 0.3 * abs(math.sin(w))); q = [p - d * 0.014, p + d * L * 0.34 + m * 0.012, p + d * L * 0.72 + down * L * 0.16 + m * 0.012, p + d * L + down * L * 0.36 + m * (0.028 + 0.02 * math.sin(i * 2.1))]
            quill(b, f"brow{i}", q, half, m + (0, -0.25, 0.12), (TIPPED, GREYS, ROSY, TIPPED)[(i * 3 + r) % 4], seed=i); i += 1
    # the falls: each row over the next, every tip flicked off the mass
    ROWS = ((0.08, 9, 0.36, 0.038), (0.18, 11, 0.4, 0.041), (0.31, 12, 0.42, 0.043), (0.45, 12, 0.42, 0.044), (0.6, 12, 0.4, 0.045), (0.74, 11, 0.36, 0.045))
    for r, (s0, n, ds, half) in enumerate(ROWS[::-1]):
        for j in range(n):
            a = 58 + 244 * (j + (0.25 if r % 2 else 0.75)) / n; s = s0 + 0.03 * math.sin(j * 2.3 + r); e = min(s + ds * (1 + 0.2 * math.sin(j * 1.7 + r * 2)), 1.0); T = np.linspace(s, e, 5); lift = (0.0, 0.012, 0.019, 0.03, 0.062 + 0.018 * math.sin(j * 2.9 + r)); sw = 7 * math.sin(j * 1.3 + r)
            P = [Fall.p(a + sw * k / 4, t) + Fall.out(a, t) * h for k, (t, h) in enumerate(zip(T, lift))]; P[-1] = P[-1] + (0, 0, 0.018)
            quill(b, f"fall{i}", P, half, Fall.out(a, (s + e) / 2), (TIPPED, GREYS, TIPPED, ROSY, GREYS)[(j + r * 2) % 5] if r else (GREYS, TIPPED)[j % 2], seed=i, thick=0.014, n=16); i += 1
    # the locks that frame the face and lie on the breast
    for s in (1, -1):
        for j, (P, h, c) in enumerate((([(0.07, -0.08, 0.885), (0.083, -0.105, 0.82), (0.076, -0.122, 0.74), (0.062, -0.134, 0.665), (0.064, -0.142, 0.6)], 0.0185, ROSY), ([(0.078, -0.055, 0.88), (0.108, -0.085, 0.8), (0.118, -0.1, 0.71), (0.122, -0.11, 0.62), (0.142, -0.12, 0.545)], 0.024, TIPPED))):
            quill(b, f"lock{i}", [np.array(p) * (s, 1, 1) for p in P], h, (0.45 * s, -0.9, 0.05), c, seed=i, thick=0.014); i += 1


def add_train(b):
    """What reaches the ground: long grey feathers that trail out behind toward +X."""
    for i, (a, z0, E, h) in enumerate(((150, 0.4, (0.235, 0.39, 0.125), 0.05), (172, 0.39, (0.31, 0.43, 0.105), 0.054), (192, 0.38, (0.145, 0.42, 0.115), 0.052), (128, 0.4, (0.36, 0.33, 0.1), 0.05), (106, 0.41, (0.375, 0.235, 0.115), 0.048), (212, 0.39, (0.04, 0.385, 0.125), 0.05), (235, 0.4, (-0.085, 0.31, 0.135), 0.046), (258, 0.41, (-0.17, 0.2, 0.15), 0.042), (86, 0.42, (0.325, 0.12, 0.15), 0.04), (160, 0.33, (0.415, 0.42, 0.09), 0.044))):
        s = np.interp(-z0, -Fall.Z, Fall.S); p, n = Fall.p(a, s), Fall.out(a, s); E = np.array(E) * (1.17, 1.17, 1) - (0, 0.03, 0); q = Fall.p(a, min(s + 0.18, 1)) + n * 0.022
        quill(b, f"train{i}", [p, q, q * 0.45 + E * 0.55 + (0, 0, 0.028 - 0.02 * abs(math.sin(i))), E * 0.86 + q * 0.14 + (0, 0, -0.012), E], h, n * 0.35 + np.array([0.5, -0.5, 0.62]), TRAIN if i % 3 else GREYS, seed=40 + i, thick=0.016, n=20, nicks=3)


def add_mantle(b):
    """The feathers over the shoulders, open in front: three rows a side, and a white ruffle at the throat."""
    i = 0
    for s, side in ((1, "R"), (-1, "L")):
        for r, (n, R, z, L, h) in enumerate(((9, 0.066, 0.66, 0.225, 0.034), (8, 0.052, 0.688, 0.16, 0.03), (7, 0.038, 0.706, 0.1, 0.024))):
            for j in range(n):
                a = math.radians(34 + 118 * (j + 0.3 * (r % 2)) / (n - 1)); m = np.array([math.sin(a), -math.cos(a) * 0.85, 0]); p = np.array([0, -0.035, z]) + m * R; g = L * (1.14 - 0.34 * abs(j / (n - 1) - 0.42) * 2 + 0.07 * math.sin(i * 2.2)); k = 0.2 + 0.36 * math.sin(a)
                P = [p, p + m * g * 0.3 * k * 2 + (0, 0, -g * 0.2), p + m * g * 0.6 * k * 1.6 + (0, 0, -g * 0.56), p + m * g * k * 1.42 + (0, 0, -g * 0.96)]; P = [np.array(q) * (s, 1, 1) for q in P]
                quill(b, f"mantle{side}{i}", P, h, m * (s, 1, 1) + np.array([0, -0.1, 0.4]), (GREYS, TIPPED, ROSY)[(i + r) % 3] if r < 2 else (TIPPED, GREYS)[i % 2], seed=60 + i, thick=0.0125, n=13); i += 1
    for j in range(7):
        a = math.radians(-66 + 22 * j); m = np.array([math.sin(a), -math.cos(a), 0]); p = np.array([0, -0.05, 0.712]) + m * 0.03; quill(b, f"ruffle{j}", [p, p + m * 0.026 + (0, 0, -0.018), p + m * 0.034 + (0, 0, -0.056 - 0.012 * (j % 2))], 0.0125, m + (0, 0, 0.3), [(0, SKIN), (0.6, "#C6C6D2"), (1, "#B7A9B4")], seed=90 + j, nicks=1, n=9, thick=0.011)


def add_hands(b):
    for s in (1, -1):
        g = lambda *P: [np.array(p) * (s, 1, 1) for p in P]; side = "R" if s > 0 else "L"
        b.add("arm" + side, outward(tube(g((0.098, -0.075, 0.565), (0.122, -0.115, 0.51), (0.126, -0.15, 0.462)), [0.017, 0.0145, 0.0105], seg=12)), SKIN, "body", fuse=False, surface="skin")
        b.add("palm" + side, outward(tube(g((0.126, -0.15, 0.466), (0.126, -0.157, 0.446), (0.125, -0.161, 0.43)), [0.0105, 0.0165, 0.014], seg=12)), SKIN, "body", fuse=False, surface="skin")
        for j, (x, y, L) in enumerate(((-0.0145, -0.002, 0.042), (-0.005, -0.006, 0.055), (0.0055, -0.004, 0.055), (0.015, 0.001, 0.046))):
            p = np.array([0.125 + x * 0.85, -0.161 + y, 0.43]); b.add(f"finger{side}{j}", outward(tube(g(p + (0, 0, 0.008), p + (x * 0.45, -0.009, -L * 0.5), p + (x * 0.55, 0.0, -L)), [0.0068, 0.006, 0.002], seg=8, per=4)), SKIN, "body", fuse=False, surface="skin")
        b.add("thumb" + side, outward(tube(g((0.117, -0.16, 0.444), (0.103, -0.171, 0.424), (0.1, -0.17, 0.402)), [0.0068, 0.006, 0.002], seg=8, per=4)), SKIN, "body", fuse=False, surface="skin")


def cone(R0, R1, z0, z1, sway=0.0, y0=-0.05, y1=0.0, fold=0.06):
    """A skirt's surface: u once round from behind, s from its waist to its hem, fluted more and more on its way down."""
    def S(u, s):
        a = 2 * math.pi * u; r = R0 + (R1 - R0) * np.clip(s, 0, 1.2) ** 0.85; r = r * (1 + fold * np.clip(s, 0, 1) * np.sin(9 * a + 1.0)); return np.stack([r * np.sin(a) * 1.05 + sway * np.clip(s, 0, 1.2) ** 2, y0 + (y1 - y0) * np.clip(s, 0, 2) ** 1.5 + r * np.cos(a) * 0.95, z0 + (z1 - z0) * s], -1)
    return S


def add_gown(b):
    def layer(name, S, teeth, s1, deep, seed, stops, z0, z1, dim=1.0):
        tier(b, name, S, teeth, lambda u: np.zeros_like(u), lambda u: np.full_like(u, 1.0) * s1, "body", (GREYD, ROSE, ROSEL), deep=deep, bump=0.009, thick=0.011, per=10, nv=13, seed=seed, closed=True, jitter=0.5, sway=0.9, sharp=1.1, surface="cloth", mix=0.0)
        p = b.k.parts[-1]; V = b.back(p["V"]); t = p["tint"]; lum = t.mean(1, keepdims=True); lum = lum / lum.max(); p["tint"] = np.clip(ramp(np.clip((z0 - V[:, 2]) / (z0 - z1), 0, 1), stops) * (0.62 + 0.5 * lum) * dim, 0, 1)
    layer("under", cone(0.05, 0.135, 0.5, 0.165, y1=0.015, sway=0.02), 11, 1.0, 0.3, 5, [(0, GREYD), (0.7, "#5B4752"), (1, "#43303D")], 0.5, 0.17)
    layer("skirt", cone(0.054, 0.165, 0.545, 0.135, y1=0.01, sway=0.025), 13, 1.0, 0.44, 7, GOWN, 0.55, 0.14)
    layer("peplum", cone(0.06, 0.098, 0.575, 0.445, y1=-0.05), 11, 1.0, 0.5, 9, [(0, "#B493A1"), (1, "#B9909F")], 0.58, 0.44)
    # rags that hang from the hem and follow the train, torn and holed
    for i, (P, w) in enumerate((([(-0.095, -0.045, 0.33), (-0.155, -0.075, 0.19), (-0.135, -0.09, 0.13), (-0.165, -0.085, 0.082)], 0.018), ([(-0.04, -0.11, 0.33), (-0.055, -0.175, 0.19), (-0.03, -0.17, 0.14), (-0.05, -0.18, 0.09)], 0.017), ([(0.045, -0.11, 0.34), (0.075, -0.175, 0.2), (0.055, -0.175, 0.145), (0.085, -0.17, 0.086)], 0.019), ([(0.1, -0.065, 0.34), (0.18, -0.105, 0.19), (0.175, -0.1, 0.135), (0.215, -0.09, 0.083)], 0.02),
                               ([(0.115, -0.01, 0.34), (0.215, 0.02, 0.2), (0.27, 0.05, 0.13), (0.35, 0.055, 0.1), (0.43, 0.09, 0.082)], 0.026), ([(0.1, 0.04, 0.33), (0.21, 0.14, 0.18), (0.3, 0.2, 0.115), (0.4, 0.215, 0.1), (0.49, 0.27, 0.083)], 0.028), ([(0.05, 0.08, 0.33), (0.12, 0.22, 0.17), (0.2, 0.32, 0.1), (0.265, 0.38, 0.09), (0.33, 0.46, 0.081)], 0.025), ([(-0.1, 0.03, 0.33), (-0.175, 0.1, 0.18), (-0.165, 0.15, 0.12), (-0.2, 0.19, 0.084)], 0.02))):
        rag(b, f"rag{i}", P, w, i)
    # the grey folds that part the front
    for i, (P, w) in enumerate((([(0.012, -0.08, 0.53), (0.02, -0.14, 0.38), (0.026, -0.17, 0.28), (0.03, -0.185, 0.185)], 0.026), ([(-0.004, -0.08, 0.52), (-0.008, -0.142, 0.36), (-0.004, -0.17, 0.27), (0.004, -0.182, 0.2)], 0.018))):
        quill(b, f"fold{i}", P, w, (0.25, -0.95, 0.15), [(0, "#93808B"), (0.6, "#81757E"), (1, "#625660")], seed=70 + i, nicks=1)


def rag(b, name, P, w, seed, stops=((0, "#8E4462"), (0.5, WINE), (1, "#5E2743"))):
    """A streamer of torn cloth: broad and thin in turn, its two edges bitten unevenly, running out to a point."""
    n = 26; L = spline(P, n=n); t = np.linspace(0, 1, n); h = np.array([0.6 + 0.4 * np.sin(q * 15 + seed * 1.7) * np.sin(q * 8 + seed) for q in t]); g = np.interp(t, [0, 0.12, 0.6, 1], [0.15, 1.2, 0.85, 0.03]) * w * 1.3; l = g * (h + 0.16 * np.where(np.arange(n) % 4 == 0, -1, 0.3)); r = g * (1.3 - h * 0.62 + 0.16 * np.where(np.arange(n) % 5 == 2, -1, 0.3))
    c = L.mean(0) * (1, 1, 0); (V, F), a, u, k = vane(L, np.maximum(l, 0.002), np.maximum(r, 0.002), unit(*(c * 0.7 + np.array([0.12, -0.2, 0.05]) + (0, 0, 0.0 if len(P) < 5 else 0.16))), 0.0135); b.add(name, (V, F), None, "body", tint=np.clip(ramp(a, list(stops)) * (1 + 0.12 * u)[:, None], 0, 1), fuse=False, surface="cloth")


def banshemane(src, out):
    k = Kit(src, coat="fur"); b = Bird(k)
    add_body(b); tree = b.skin(0.0078); add_face(b, tree); add_veil(b); add_train(b); add_mantle(b); add_hands(b); add_gown(b)
    ob = b.build(voxel=0.0078, smooth=4, band=0.004, wband=0.05)
    # the wings' bones lift the flanks of the veil and the mantle, a little and evenly from the middle out
    B, W = ob.vertex_groups["body"], {1: ob.vertex_groups["wingR"], -1: ob.vertex_groups["wingL"]}
    for v in ob.data.vertices:
        x, y, z = v.co; h = 0.2 * float(smoothstep(0.09, 0.24, abs(x))) * float(smoothstep(0.3, 0.45, z)) * float(smoothstep(0.86, 0.7, z)) * float(smoothstep(-0.12, 0.0, y))
        if h > 0.01:
            B.add([v.index], 1 - h, "REPLACE"); W[1 if x > 0 else -1].add([v.index], h, "REPLACE")
    P, F, _ = k.surfaces[k.name]; skin = BVHTree.FromPolygons(P.tolist(), F)
    almond = [(-1.0, -0.42), (-0.6, 0.3), (0.0, 0.82), (0.55, 0.88), (1.08, 0.62), (0.85, -0.1), (0.4, -0.72), (-0.2, -0.86), (-0.7, -0.72)]
    lit = lambda u, v: ramp(np.clip(np.hypot(u + 0.02, v) * 1.05, 0, 1), [(0, "#FFF3F3"), (0.42, "#FBD9DE"), (0.62, "#E59DAE"), (1, "#C76A84")])
    eyes_of(b, skin, EYE[0], EYE[1], (0.0325, 0.0225), almond, [(None, lit, "#F6C4CE")], INK, brow=(0.22, 0.5), line=0.3, head="body", rim=1.17, base=0.002, fine=0.01, lashes=([(-0.9, 0.36), (-0.4, 0.88), (0.4, 1.1), (1.5, 0.95)], 0.0078))
    k.export(out)


if __name__ == "__main__":
    banshemane(*args())
