# Tatsushogun (No. 2978 of our own, grown from Tatsugiri) sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/tatsushogun.py -- <the export's Tatsushogun.glb> <out.glb>
#
# From its drawing: Tatsugiri off its rice and grown into an admiral: a blue sea dragon that floats level, cream down its front, its
# tail curled under it into a fan of scrolled fins; a fin that has become an admiral's cocked hat (the new feature), navy with a gold
# edge and gold scrolls, its corners rolled; a cape of fin in two falls, navy, gold and foam green, streaming behind; a pale baton held
# under its chin by a tuft of beard, two gold whiskers, webbed ears, two pairs of small fins.
# It is written with its height as 1 (Bird's scale); the side view's own pixels are the measure: P(X, Y, x) is a place from them.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, unit, spline, outward, sibling, args
_g = sibling("glacirune"); Bird, ramp = _g.Bird, _g.ramp
Limb = sibling("anomalorex").Limb
cutout = sibling("totemsight").cutout
lick = sibling("kirinine").lick
oval = sibling("somnarna").oval
brush, strip = sibling("pyropaladin").brush, sibling("pyropaladin").hem
eyes_of = sibling("excavabbit").eyes_of
girdle = sibling("sporemonarch").girdle

BLUE, BLUE_LT, BLUE_DK = "#38608C", "#4C7AA6", "#27466B"
NAVY, NAVY_LT, NAVY_DK = "#1D2F57", "#2C4576", "#131F3D"
GOLD, GOLD_LT, ORANGE = "#D79A3C", "#F0C75C", "#C96A35"
FOAM, FOAM_LT, CREAM, CREAM_DK, IVORY, IVORY_DK = "#74BDB2", "#A2DCD0", "#E2DAC0", "#B7A48C", "#D8CDB0", "#A89A7F"
INK = "#10131F"
SCALE, FLOOR = 0.321, 0.039
Q = 1 / 506


def P(X, Y, x=0.0):
    return np.array([x, (X - 628) * Q, (648 - Y) * Q])


BODY = Limb([P(592, 335), P(592, 385), P(604, 430), P(650, 462), P(710, 462), P(765, 474), P(806, 510), P(812, 556), P(780, 588), P(735, 598), P(706, 602)],
            [0.098, 0.104, 0.125, 0.128, 0.105, 0.088, 0.074, 0.062, 0.043, 0.026, 0.014], [0.105, 0.118, 0.145, 0.148, 0.122, 0.098, 0.078, 0.062, 0.043, 0.026, 0.014], (0, 0.6, 1))


def add_body(b):
    b.add("trunk", BODY.solid(0.0, 0.62, nt=34, na=32), BLUE, "body")
    b.add("tail", BODY.solid(0.5, 1.0, nt=30, na=26), BLUE, "tail")
    b.add("breast", ell(P(578, 435), (0.132, 0.09, 0.15), rot=(-8, 0, 0)), BLUE, "body")
    # the head
    b.add("skull", ell(P(572, 288), (0.152, 0.142, 0.105)), BLUE, "head")
    b.add("muzzle", ell(P(515, 300), (0.12, 0.085, 0.052)), BLUE, "head")
    b.add("snub", ell(P(498, 297), (0.092, 0.05, 0.046)), BLUE, "head")
    b.add("jaw", ell(P(528, 327), (0.122, 0.1, 0.05)), CREAM, "head")
    b.add("cheek", ell(P(556, 322, 0.07), (0.066, 0.064, 0.05)), CREAM, "head", mirror=True)
    b.add("throat", tube([P(568, 330), P(570, 372)], [0.1, 0.108], seg=20), CREAM, "head")


def paints(b):
    # Cream down the front and along the underside to the tail, with a few folds across it
    def share(V):
        d2 = ((V[:, None] - BODY.P[None, ::2]) ** 2).sum(2); i = d2.argmin(1) * 2; r = V - BODY.P[i]
        return i / (BODY.n - 1), (r * BODY.N[i]).sum(1) / BODY.rn[i], (r * BODY.S[i]).sum(1) / BODY.rs[i]
    def front(V):
        t, up, _ = share(V); a = np.interp(t, [0, 0.1, 0.25, 0.4, 0.6, 0.7, 0.74, 1], [-1.4, -1.3, -0.5, -0.62, -0.7, -0.86, -1.6, -1.8]); return inside(up - a, 0.03)
    # near the breast the front looks ahead, not down: a panel by breadth
    def panel(V):
        w = np.interp(V[:, 2], [0.2, 0.3, 0.42, 0.52, 0.62], [0.1, 0.112, 0.105, 0.088, 0.09]); return inside(np.abs(V[:, 0]) - w, 0.008) * inside(V[:, 1] - np.interp(V[:, 2], [0.24, 0.32, 0.45, 0.6], [0.08, -0.07, -0.07, -0.07]), 0.01)
    b.paint(front, CREAM, on=["trunk", "tail"]); b.paint(panel, CREAM, on=["trunk", "breast"])
    def folds(V):
        m = np.zeros(len(V))
        for z in (0.33, 0.405, 0.475):
            m = np.maximum(m, inside(np.abs(V[:, 2] - z - 0.9 * V[:, 0] ** 2) - 0.004, 0.005) * panel(V))
        return 0.75 * m
    b.paint(folds, CREAM_DK, on=["trunk", "breast"])
    b.paint(lambda V: 0.5 * inside(V[:, 2] - P(0, 344)[2], 0.02), CREAM_DK, on=["jaw", "throat"])
    b.paint(lambda V: 0.55 * smoothstep(0.0, 1.0, share(V)[1] * 0.6 - 0.1) * (V[:, 2] < 0.5), BLUE_DK, on=["tail"])


# --- the cocked hat ---------------------------------------------------------------------------------------------------
# Its brim is turned up into two tall flaps that meet low over the brow; H is that brim's edge round the head: (degrees from
# straight ahead, height over the band, how far it stands out)
BAND = P(582, 248)
EDGE = [(0, 0.045, 0.165), (13, 0.085, 0.17), (26, 0.18, 0.176), (42, 0.232, 0.178), (58, 0.224, 0.188), (74, 0.15, 0.2), (90, 0.07, 0.222), (104, 0.03, 0.238), (124, 0.05, 0.2), (150, 0.075, 0.168), (180, 0.07, 0.165)]


def brim(a, v):
    """The turned-up brim: a in degrees round from the front, v from the band (0) to its edge (1)."""
    a, v = np.broadcast_arrays(np.asarray(a, float), np.asarray(v, float)); q = np.abs((a + 180) % 360 - 180); E = np.array(EDGE)
    h, r = np.interp(q, E[:, 0], E[:, 1]), np.interp(q, E[:, 0], E[:, 2]); t = np.radians(a)
    r0 = 0.152 + 0.012 * np.cos(2 * t + math.pi) + 0.02 * np.sin(np.clip(v, 0, 1) * math.pi); R = r0 + (r - r0 + 0.01) * v ** 1.2
    z = -0.03 + (h + 0.03) * v - 0.034 * np.sin(np.clip(v * 1.6, 0, 1) * math.pi) * smoothstep(60, 100, q)
    x, y = np.sin(t) * R * 1.03, -np.cos(t) * R * 0.96
    return np.stack([x, y + 0.01, z - 0.13 * y], -1) + BAND



def smooth_brim():
    """The edge drawn smooth between its stations, once."""
    X = np.array([e[0] for e in EDGE], float); q = np.arange(0, 181.0, 3.0); from_ = lambda Y: np.interp(q, *(lambda L: (np.maximum.accumulate(L[:, 0]), L[:, 1] / 1000))(spline([(x, y * 1000, 0) for x, y in zip(X, Y)], per=10)))
    return [(a, h, r) for a, h, r in zip(q, from_([e[1] for e in EDGE]), from_([e[2] for e in EDGE]))]


def add_hat(b):
    global EDGE
    EDGE = smooth_brim(); on = lambda a, v, l: brim(a, v) + unit3(brim(a, v) - BAND - np.array([0, 0.01, 0])) * np.asarray(l, float)[..., None]
    A = np.linspace(-180, 180, 97)[:-1]; V_ = np.linspace(0, 1, 12); a, v = np.meshgrid(A, V_, indexing="ij"); G = brim(a, v)
    C = ramp(v.ravel(), [(0, NAVY_DK), (0.3, NAVY), (0.75, NAVY_LT), (1, NAVY)]); b.add("brim", girdle(G, 0.017), None, "head", tint=np.vstack([C, np.tile(srgb(NAVY_DK), (len(C), 1))]), fuse=False, surface="cloth")
    b.add("crown", outward(ell(BAND + (0, 0.03, 0.03), (0.148, 0.146, 0.165), sub=3)), NAVY, "head", fuse=False, surface="cloth")
    from sculptkit import loop
    L = brim(np.linspace(-180, 180, 73)[:-1], 1.0); V, F = loop(L, 0.0165, seg=8, per=2); q = np.abs(np.degrees(np.arctan2(V[:, 0] - BAND[0], -(V[:, 1] - BAND[1]))))
    b.add("gold", (V, F), None, "head", tint=ramp(q, [(0, GOLD_LT), (30, GOLD_LT), (52, GOLD), (80, ORANGE), (180, ORANGE)]), fuse=False, surface="metal")
    # the corners rolled over: a scroll of the gold at each side
    for s in (1, -1):
        o = brim(np.array(103.0 * s), np.array(1.0)); t = np.linspace(0, 1, 16); an = math.pi * 1.55 * t - 0.2; r = 0.034 * (1 - 0.55 * t); c = o + np.array([0.0, -0.004, 0.034])
        L = c + np.stack([s * np.sin(an) * r * 1.15, 0.3 * np.sin(an) * r, -np.cos(an) * r], 1); b.add(f"roll{s}", outward(tube(L, np.interp(t, [0, 0.6, 1], [0.0175, 0.018, 0.012]), seg=9, per=2)), ORANGE, "head", fuse=False, surface="metal")
    # the gold scrolls on each flap
    for s in (1, -1):
        at = lambda u, v, l, s=s: on(s * np.asarray(u) * 100, np.asarray(v), np.asarray(l) + 0.0085)
        sp = lambda cx, cy, r0, r1, a0, a1, n=17: [(cx + (r0 + (r1 - r0) * t) * math.cos(math.radians(a0 + (a1 - a0) * t)), cy + 1.35 * (r0 + (r1 - r0) * t) * math.sin(math.radians(a0 + (a1 - a0) * t))) for t in np.linspace(0, 1, n)]
        big = sp(0.44, 0.63, 0.03, 0.135, 200, -230, 23) ; stem = [(0.565, 0.56), (0.55, 0.42), (0.49, 0.28), (0.39, 0.13)]; small = sp(0.72, 0.3, 0.03, 0.03, 0, 1, 2)
        hook = [(0.53, 0.35), (0.6, 0.45), (0.72, 0.5), (0.83, 0.42), (0.86, 0.28), (0.8, 0.14), (0.68, 0.08)]
        for nm, L, w, col in (("curl", big, 0.026, GOLD), ("stem", stem, 0.03, GOLD), ("hook", hook, 0.026, ORANGE)):
            b.add(f"{nm}{s}", cutout(at, brush(L, w, (0.35, 0.9, 1.0, 0.7, 0.3), 30), 0.007, 0.012, 0.06), col, "head", fuse=False, surface="metal")
        b.add(f"dot{s}", cutout(at, oval(0.045, 0.075, (0.71, 0.29), n=16), 0.007, 0.012, 0.06), ORANGE, "head", fuse=False, surface="metal")


def unit3(D):
    return D / np.maximum(np.linalg.norm(D, axis=-1, keepdims=True), 1e-9)


# --- the cape: a sheet over the back, u from edge to edge (-1 to 1), w from the neck to the end -------------------------
def cape(u, w, l=0.0):
    """Its places, l out along its own normal there."""
    u, w, l = np.broadcast_arrays(np.asarray(u, float), np.asarray(w, float), np.asarray(l, float)); e = 1e-3; N = np.cross(cape0(u, w + e) - cape0(u, w - e), cape0(u + e, w) - cape0(u - e, w)); N = N * np.where(N[..., 2:] < 0, -1, 1)
    return cape0(u, w) + unit3(N) * l[..., None]


def cape0(u, w):
    u, w = np.broadcast_arrays(np.asarray(u, float), np.asarray(w, float)); g = np.clip(w, 0, 1.1)
    y = np.interp(g, [0, 0.25, 0.5, 0.75, 1, 1.1], [-0.045, 0.1, 0.24, 0.375, 0.5, 0.545]); z = np.interp(g, [0, 0.25, 0.5, 0.75, 1, 1.1], [0.665, 0.605, 0.57, 0.575, 0.62, 0.64])
    x0 = 0.1 * smoothstep(0.35, 1.05, g) ; wide = np.interp(g, [0, 0.12, 0.3, 0.6, 1, 1.1], [0.128, 0.165, 0.2, 0.205, 0.215, 0.215])
    drop = np.interp(g, [0, 0.12, 0.3, 0.6, 0.85, 1.1], [0.2, 0.245, 0.26, 0.235, 0.17, 0.12]); a = u * 1.0
    x = x0 + wide * np.sin(np.clip(np.abs(a), 0, 1.35) * 1.32) / math.sin(1.32) * np.sign(a) * (1 - 0.12 * np.abs(a) ** 6)
    ripple = 0.022 * np.sin(a * 7 + 1.0) * smoothstep(0.45, 1.0, g)
    zz = z - drop * np.abs(a) ** 2.1 + ripple + 0.05 * smoothstep(0.75, 1.1, g) * np.cos(a * 4.2)
    return np.stack([x, y + 0.03 * np.abs(a) ** 2 * (1 - g), zz], -1)


def hem(w):
    """The cape's waved lower edge: how far from the spine it reaches at w."""
    return 0.97 + 0.075 * np.abs(np.sin((np.asarray(w) + 0.05) * math.pi * 2.9)) ** 0.75


def add_cape(b):
    W = np.linspace(0, 1.0, 45); U = np.linspace(-1, 1, 41); w, u = np.meshgrid(W, U, indexing="ij"); end = 1 + 0.05 * np.cos(U * 9)
    G = cape(u * hem(w), w * end[None]); from sculptkit import sheet
    V, F = sheet(lambda a, c: G, len(W), len(U), 0.012); t = np.concatenate([np.maximum(np.abs(u), 0.0).ravel()] * 2); q = np.concatenate([w.ravel()] * 2); m = len(V) // 2
    edge = np.minimum((1 - t) * 0.24, (1.02 - q) * 0.5)
    C = ramp(edge, [(0, FOAM_LT), (0.012, FOAM), (0.042, FOAM), (0.0425, NAVY), (0.12, NAVY_LT), (0.3, NAVY)])
    b.add("cape", outward((V, F)), None, "body", tint=C, fuse=False, surface="cloth")
    # its gold line with the curls of a breaking wave
    for s in (1, -1):
        at = lambda p, r, l, s=s: cape(s * np.asarray(r) * hem(p), np.asarray(p), np.asarray(l))
        b.add(f"trim{s}", strip(at, np.linspace(0.0, 0.955, 61), 0.77, 0.822, 0.0115, 0.023, 5), GOLD, "body", fuse=False, surface="metal")
        for i, c in enumerate((0.2, 0.47, 0.74)):
            L = [(c - 0.09, 0.8), (c - 0.03, 0.74), (c + 0.035, 0.6), (c + 0.02, 0.49), (c - 0.03, 0.5), (c - 0.035, 0.57)]
            b.add(f"wave{i}{s}", cutout(at, brush(L, 0.024, (0.9, 1.0, 0.8, 0.5, 0.15), 22), 0.0105, 0.021, 0.07), GOLD, "body", fuse=False, surface="metal")
    at = lambda r, p, l: cape(np.asarray(r) * hem(p), np.asarray(p), np.asarray(l))
    b.add("trimend", strip(at, np.linspace(-0.82, 0.82, 61), 0.93, 0.965, 0.0115, 0.023, 4), GOLD, "body", fuse=False, surface="metal")
    # The upper fall: a short collar over the shoulders
    W = np.linspace(0, 1, 14); U = np.linspace(-1, 1, 49); w, u = np.meshgrid(W, U, indexing="ij"); L_ = 0.3 + 0.035 * np.cos(u * 11) - 0.13 * np.abs(u) ** 2; N = np.stack([np.sin(u * 1.2), 0 * u, np.cos(u * 1.2)], -1)
    G = cape(u * 0.93, w * L_ - 0.0) * (1.05, 1, 1) + N * (0.018 + 0.022 * w)[..., None] + np.array([0, -0.005, 0.0]) + np.array([0, -0.02, 0.05]) * (1 - w)[..., None]
    V, F = sheet(lambda a, c: G, len(W), len(U), 0.012); q = np.concatenate([w.ravel()] * 2)
    b.add("collar", outward((V, F)), None, "body", tint=ramp(q, [(0, NAVY_DK), (0.4, NAVY), (0.7, NAVY_LT), (0.71, GOLD), (0.82, GOLD), (0.83, FOAM), (1, FOAM_LT)]), fuse=False, surface="cloth")


# --- fins --------------------------------------------------------------------------------------------------------------
def fin(b, name, root, tips, face, bone, thick=0.016, tones=(BLUE, BLUE_LT, BLUE_DK), base=0.3, dip=0.8, mirror=True):
    """A webbed fin: rays from a root out to tips, the web between them drawn in; a ridge along each ray."""
    root = np.array(root, float); T = [np.array(t, float) - root for t in tips]; ex = unit(*T[len(T) // 2]); f = np.array(face, float); f = unit(*(f - ex * (f @ ex))); ey = np.cross(f, ex)
    uv = [np.array([t @ ex, t @ ey]) for t in T]; at = lambda u, v, l: root + np.multiply.outer(np.asarray(u, float), ex) + np.multiply.outer(np.asarray(v, float), ey) + np.multiply.outer(np.asarray(l, float) - 0.5 * (np.asarray(v, float) ** 2), f)
    O = [tuple(uv[0] * 0.02 - np.array([0.02, 0]))]
    for i, t in enumerate(uv):
        O.append(tuple(t))
        if i < len(uv) - 1:
            O.append(tuple((t + uv[i + 1]) / 2 * dip))
    V, F = cutout(at, O, thick / 2, thick, 0.05); s = np.clip(np.linalg.norm(V - root, axis=1) / max(np.linalg.norm(t) for t in T), 0, 1)
    b.add(name, (V, F), None, bone, tint=ramp(s, [(0, tones[0]), (0.5, tones[1]), (1, tones[0])]), fuse=False, mirror=mirror, surface="skin")
    for i, t in enumerate(uv):
        L = [at(q[0], q[1], thick * 0.12) for q in (t * 0.02, t * 0.5, t * 0.97)]; b.add(f"{name}r{i}", outward(tube(L, [thick * 0.8, thick * 0.72, 0.003], seg=7, per=3)), tones[2] if False else tones[0], bone, fuse=False, mirror=mirror, surface="skin")


def add_fins(b):
    fin(b, "ear", P(588, 296, 0.142), [P(642, 254, 0.27), P(646, 296, 0.262), P(620, 332, 0.232)], (0.45, -0.88, 0.1), "head", thick=0.017)
    def paddle(name, pts, w, face, bone):
        V, F = tube(pts, w, seg=14, per=5); f = unit(*face); L = spline(pts, n=60); near = L[((V[:, None] - L[None]) ** 2).sum(2).argmin(1)]; V = V - np.outer(((V - near) @ f) * 0.68, f); t = np.clip((pts[0][2] - V[:, 2]) / (pts[0][2] - pts[-1][2]), 0, 1); d = unit(*(np.array(pts[-1]) - pts[0])); sd = np.cross(f, d); c = (V - near) @ sd / max(w)
        b.add(name, outward((V, F)), None, bone, tint=ramp(t, [(0, BLUE), (0.5, BLUE_LT), (1, BLUE)]) * (1 - 0.3 * (np.abs(np.sin(c * 5.5)) < 0.25) * smoothstep(0.3, 0.5, t))[:, None], fuse=False, mirror=True, surface="skin")
    paddle("arm", [P(585, 398, 0.118), P(588, 425, 0.165), P(590, 458, 0.182), P(585, 490, 0.168)], [0.028, 0.05, 0.062, 0.016], (0.93, -0.36, 0.1), "fin{s}")
    paddle("leg", [P(655, 488, 0.1), P(676, 502, 0.142), P(698, 516, 0.158), P(716, 532, 0.15)], [0.026, 0.044, 0.05, 0.014], (0.8, -0.2, 0.6), "body")


def add_tail(b):
    """The fan at the tail's end: scrolled fins that spread and roll over at their tips, seen broad from the front camera."""
    o = P(722, 600); e = unit(-0.16, -0.98, 0.0); up = np.array([0, 0, 1.0]); f = unit(0.98, -0.16, 0.05); e = unit(-0.8, -0.6, 0); f = np.cross(e, up); f = f if f[1] < 0 else -f
    for i, (g, L, w, h) in enumerate(((50, 0.12, 0.036, 1), (30, 0.165, 0.043, 1), (8, 0.195, 0.046, 1), (-14, 0.185, 0.045, -1), (-36, 0.15, 0.04, -1))):
        a = math.radians(g); d = e * math.cos(a) + up * math.sin(a); n = (up * math.cos(a) - e * math.sin(a)) * h; t = np.linspace(0, 1, 7)
        pts = [o + d * L * q + n * L * 0.12 * q ** 2 for q in t]; r = 0.024 - 0.0012 * i; c = pts[-1] + n * r
        curl = [c + (-n * math.cos(q) + d * math.sin(q)) * r * (1 - 0.13 * q) for q in np.linspace(0.5, 4.2, 9)]
        W = list(np.interp(t, [0, 0.35, 0.8, 1], [0.018, w * 0.8, w, w * 0.6])) + list(np.linspace(w * 0.48, 0.009, 9)); V, F = tube(pts + curl, W, seg=9, per=2)
        k = (V - o) @ f; V = V - np.outer(k * 0.55, f) + f * 0.006 * ((i % 2) * 2 - 1); s = np.clip(np.linalg.norm(V - o, axis=1) / L, 0, 1.1)
        b.add(f"fan{i}", outward((V, F)), None, "tail", tint=ramp(s, [(0, BLUE), (0.5, "#44729B"), (1.1, "#5C93AE")]), fuse=False, surface="skin")


def add_face(b, tree):
    # the baton under the chin, thicker toward +X, and the beard that holds it
    A, B = P(515, 361, -0.215), P(527, 357, 0.175)
    from sculptkit import lathe
    d = B - A; Ln = np.linalg.norm(d); V, F = lathe(A, d, [(0, 0), (0.013, 0.001), (0.0165, 0.006), (0.031, Ln - 0.006), (0.0285, Ln), (0, Ln)], seg=22); s = (V - A) @ d / Ln ** 2
    b.add("baton", (V, F), None, "head", tint=ramp(np.where(s > 0.985, 1.0, 0.0) * 0.6 + 0.4 * np.clip(0.5 - (V[:, 2] - (A + np.outer(s, d))[:, 2]) / 0.06, 0, 1), [(0, "#EDE4CB"), (0.4, IVORY), (0.6, "#C4B798"), (1, IVORY_DK)]), fuse=False, surface="shell")
    V, F = lick([P(520, 338, -0.045), P(508, 352, -0.048), P(503, 372, -0.05), P(496, 392, -0.062), P(484, 408, -0.086)], [0.03, 0.043, 0.04, 0.026, 0.003], (0.1, 1, 0.2), 0.7); b.add("beard", (V, F), None, "head", tint=ramp((P(0, 338)[2] - V[:, 2]) / 0.14, [(0, IVORY), (0.6, "#E4DAC0"), (1, IVORY_DK)]), fuse=False, surface="hair")
    # whiskers, thick enough for the game's size
    for s in (1, -1):
        L = [P(506, 304, 0.082 * s), P(503, 306, 0.112 * s), P(508, 318, 0.136 * s), P(516, 333, 0.158 * s), P(518, 337, 0.184 * s), P(512, 326, 0.203 * s)]
        b.add(f"whisker{s}", outward(tube(L, [0.009, 0.0125, 0.0125, 0.012, 0.009, 0.002], seg=8, per=4)), GOLD, "head", fuse=False, surface="skin")
        q = tree.ray_cast((0.036 * s, -0.8, P(0, 292)[2]), (0, 1.0, 0)); b.add(f"nostril{s}", ell(np.array(q[0]), (0.012, 0.005, 0.0065), rot=(0, 28 * s, 0), sub=2), INK, "head", fuse=False, surface="skin")



EYE = oval(0.86, 1.0, n=24, p=2.2)


def tatsushogun(src, out):
    k = Kit(src, coat="scales"); b = Bird(k, SCALE, (0, 0, FLOOR))
    add_body(b); paints(b); tree = b.skin(0.0125, 4)
    add_hat(b); add_cape(b); add_fins(b); add_tail(b); add_face(b, tree)
    t0 = 0.42
    def weigh(V, W, bi):                                                           # the tail goes over from the body along its length
        q = b.back(V); d2 = ((q[:, None] - BODY.P[None, ::2]) ** 2).sum(2); t = d2.argmin(1) * 2 / (BODY.n - 1); s = 0.55 * smoothstep(t0, 0.9, t); tl = W[:, bi["tail"]] + W[:, bi["body"]]; W[:, bi["tail"]], W[:, bi["body"]] = tl * s, tl * (1 - s); return W
    k.weigh = weigh
    ob = b.build(voxel=0.0125, smooth=4, band=0.0028, wband=0.018); g = {x.name: x for x in ob.vertex_groups}
    n0 = len(k.surfaces[k.name][0]); ease_loose(ob, n0, "tail", 0.55); ease_loose(ob, n0, "finR", 0.6); ease_loose(ob, n0, "finL", 0.6)
    n = unit(0.62, -0.76, 0.12); o = P(535, 284, 0.096); q = tree.ray_cast(tuple(o + n * 0.4), tuple(-n))[0]
    EY = [(-0.88, 0.1), (-0.5, 0.42), (0.0, 0.72), (0.5, 0.98), (0.86, 0.86), (0.95, 0.2), (0.84, -0.45), (0.45, -0.92), (0.0, -1.02), (-0.48, -0.9), (-0.84, -0.42)]
    eyes_of(b, tree, np.array(q), n, (0.032, 0.042), EY, [(None, "#1A2036", None), (oval(0.55, 0.36, (0.0, -0.55), n=16), "#4D5B86", None), (oval(0.3, 0.27, (-0.2, 0.28), n=14), "#FFFFFF", None)], INK, brow=(0.12, 0.6), line=0.24, fine=0.016, rim=1.12,
            lashes=([(-1.25, 0.28), (-0.3, 0.78), (0.6, 1.24), (1.3, 1.36)], 0.013))
    k.export(out)


def ease_loose(ob, first, bone, share):
    """The loose pieces of a bone follow it in part and the body for the rest."""
    g, body = ob.vertex_groups[bone], ob.vertex_groups["body"]
    for v in ob.data.vertices:
        if v.index >= first:
            for q in v.groups:
                if q.group == g.index and q.weight > 0:
                    w = q.weight; g.add([v.index], w * share, "REPLACE"); body.add([v.index], w * (1 - share), "REPLACE"); break


if __name__ == "__main__":
    tatsushogun(*args())
