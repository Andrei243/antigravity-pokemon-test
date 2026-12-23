# Trufflord (No. 2916 of our own, grown from Oinkologne) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/trufflord.py -- <the export's Trufflord.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/paldea/2916-Trufflord.jpg) and its three views: a hog grown into a lord. A
# barrel of a body on four short legs, a judge's wig of tight grey curls from the brow over the shoulders, a girdle of dark
# bristle round the middle, two ochre tusks, and the snout spread into a spade to root with. Of the forebear it keeps the
# hog's frame, the disdainful half-shut eye and the curled tail; its violet and magenta are gone, as in the drawing.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, srgb, inside, unit, spline, spread, on_ell, outward, axes, sibling, args

g = sibling("glacirune"); Bird, ramp = g.Bird, g.ramp
cutout = sibling("totemsight").cutout
ex = sibling("excavabbit")
so = sibling("somnarna")
fur = sibling("voltarantula").fur
states = sibling("raitenko").states
pa = sibling("pastorine")
lechonk = sibling("lechonk")

HIDE, HIDED, HIDEL = "#A8A28C", "#857E6F", "#B9B49F"
CURL = ("#443F3C", "#736E68", "#99948B")
BAND = ("#2A231D", "#43392F", "#5C5041")
PINK, PINKD, MUD, NOST = "#B38672", "#8A6050", "#86683F", "#2C1F1A"
TUSK = ("#A97F48", "#DDBE84", "#F0E0B8")
INK, WHITE = "#1A1614", "#EDEAE0"
pa.HOOF, pa.HOOF2 = "#2B2723", "#4F4A41"

WC, WR = np.array([0, -0.122, 0.392]), np.array([0.146, 0.116, 0.130])      # the wig under its curls
EYE = np.array([0.072, -0.275, 0.308]); EYEN = unit(0.60, -0.79, 0.14)


# ==== the hog ==================================================================================================================
def add_trunk(b):
    A = lambda n, c, r, bone="body", **kw: b.add(n, ell(c, r, **kw), HIDE, bone)
    A("barrel", (0, 0.020, 0.244), (0.163, 0.170, 0.158)); A("rump", (0, 0.110, 0.248), (0.154, 0.108, 0.150)); A("chest", (0, -0.100, 0.232), (0.134, 0.104, 0.132))


def add_rest(b):
    A = lambda n, c, r, bone="head", **kw: b.add(n, ell(c, r, **kw), HIDE, bone)
    A("head", (0, -0.205, 0.288), (0.114, 0.100, 0.104)); A("jowl", (0, -0.238, 0.224), (0.092, 0.088, 0.052))
    b.add("bridge", tube([(0, -0.225, 0.272), (0, -0.290, 0.251), (0, -0.312, 0.243)], [0.086, 0.064, 0.050]), HIDE, "head")
    for nm, y, bone, c, r, P, R in (("leg", -0.127, "leg{s}", (0.094, -0.125, 0.185), (0.062, 0.072, 0.095), [(0.099, -0.127, 0.150), (0.103, -0.132, 0.085), (0.104, -0.134, 0.048)], [0.050, 0.037, 0.035]),
                                  ("hind", 0.148, "hind{s}", (0.096, 0.124, 0.205), (0.068, 0.090, 0.112), [(0.103, 0.130, 0.140), (0.107, 0.160, 0.090), (0.107, 0.150, 0.046)], [0.053, 0.037, 0.034])):
        b.add(nm + "top", ell(c, r), HIDE, bone, mirror=True); b.add(nm, tube(P, R), HIDE, bone, mirror=True)
    for s, sd in ((1, "R"), (-1, "L")):
        for nm, y in (("leg", -0.124), ("hind", 0.158)):
            pa.hoof(b, nm + "hoof" + sd, (s * 0.104, y, 0.0), (0.08 * s, -1, 0), 0.041, nm + sd)
            for i in (1, -1):
                b.add(f"{nm}dew{sd}{i}", outward(ell((s * 0.104 + i * 0.016, y + 0.031, 0.030), (0.0095, 0.0095, 0.013), rot=(28, 0, 0), sub=2)), pa.HOOF, nm + sd, fuse=False, surface="shell")
    # the ears, small and pointed, out of the wig's front corners
    for s, sd in ((1, "R"), (-1, "L")):
        o = np.array([s * 0.108, -0.205, 0.372]); d = unit(0.55 * s, -0.16, 0.86); f = unit(0.42 * s, -0.90, -0.05); f = unit(*(f - d * (f @ d))); x = np.cross(d, f)
        t = np.linspace(0, 1, 13); w = 0.031 * np.sin(np.pi * np.clip(t * 0.86 + 0.14, 0, 1)) ** 0.75 * (1 - 0.35 * t); w[-1] = 0.001; a = np.linspace(0, 2 * math.pi, 16, endpoint=False)
        for nm, k, th, off, col in (("ear", 1.0, 0.012, 0.0, None), ("earin", 0.62, 0.006, 0.0090, "#7E6457")):
            L = o + d * (0.106 * (0.5 + (t - 0.5) * (1 if nm == "ear" else 0.70)))[:, None] + f * off
            V, F = ex.solid(L[:, None] + x * (np.cos(a)[None] * w[:, None] * k)[..., None] + f * (np.sin(a)[None] * th * np.sin(np.pi * np.clip(t, 0.06, 0.97))[:, None] ** 0.5 + 0.35 * np.cos(a)[None] ** 2 * w[:, None] * k)[..., None])
            b.add(nm + sd, (V, F), None, "ear" + sd, tint=ex.lit(V, F, (HIDED, HIDE, HIDEL)) if col is None else np.tile(srgb(col), (len(V), 1)), fuse=False, surface="skin")


def paints(b):
    b.paint(lambda P: 0.85 * inside(P[:, 2] - 0.120 - 0.02 * np.sin(P[:, 1] * 22), 0.030), HIDED)
    b.paint(lambda P: 0.6 * inside(0.352 - P[:, 2], 0.030), HIDEL, on=["barrel", "rump"])
    # the snout's bare skin: pink over the bridge, dried mud down its sides
    sn = lambda P: P[:, 1] + 0.300 + 0.010 * np.sin(P[:, 2] * 95 + 1.2) + 0.007 * np.sin(P[:, 0] * 120)
    b.paint(lambda P: inside(sn(P) - 0.012, 0.004) * inside(P[:, 2] - 0.272 + 0.006 * np.sin(P[:, 0] * 160), 0.004), MUD, on=["bridge", "jowl", "head"])
    b.paint(lambda P: inside(sn(P) - 0.016 + 0.9 * np.maximum(np.abs(P[:, 0] + 0.006) - 0.034, 0), 0.004) * inside(0.262 - P[:, 2], 0.004) * inside(P[:, 2] - 0.298 + 0.5 * np.abs(P[:, 0] - 0.012), 0.004) * inside(P[:, 1] + 0.268 + 0.6 * np.abs(P[:, 0]) + 0.004 * np.sin(P[:, 0] * 210), 0.004), PINK, on=["bridge", "jowl", "head"])


# ==== the spade ================================================================================================================
SO, SD = np.array([0, -0.352, 0.226]), unit(0, -1, 0.06)                                    # the snout's middle and the way it faces
SY = np.cross(SD, (1.0, 0, 0)) * -1; SY = SY * np.sign(SY[2])


def spade(a, k=1.0):
    """The snout's outline at angle a: narrow above, spread below, its lower edge a broad blunt blade."""
    c, s = np.cos(a), np.sin(a); x = np.sign(c) * np.abs(c) ** 0.72; z = np.sign(s) * np.abs(s) ** 0.80
    return x * (0.074 - 0.023 * z) * k, (z * 0.053 - 0.010 * (1 - np.abs(x) ** 2) * (z < 0)) * k


def add_snout(b):
    a = np.linspace(0, 2 * math.pi, 44, endpoint=False); R, C = [], []
    for along, k, col in ((-0.030, 0.72, MUD), (-0.012, 0.86, PINKD), (-0.003, 1.0, PINKD), (0.006, 1.07, PINK), (0.015, 1.07, PINK), (0.021, 1.0, PINK), (0.0215, 0.90, PINK), (0.0185, 0.80, PINK), (0.0185, 0.35, PINK)):
        x, z = spade(a, k); low = np.clip(-z / 0.055, 0, 1)                                 # the lower edge runs ahead, to dig with
        R.append(SO + np.array([1.0, 0, 0]) * x[:, None] + SY * z[:, None] + SD * (along + 0.016 * low ** 1.5 * (along > -0.02))[:, None])
        dirt = 0.85 * np.clip((low - 0.52) / 0.36 + 0.16 * np.sin(x * 190), 0, 1) * (col == PINK); C.append(np.tile(srgb(col), (44, 1)) * (1 - dirt[:, None]) + srgb(MUD) * dirt[:, None])
    C = np.vstack(C + [srgb(MUD)[None], srgb(PINK)[None]]); V, F = ex.solid(np.array(R)); b.add("spade", (V, F), None, "head", tint=np.clip(C, 0, 1), fuse=False, surface="skin")
    for s in (1, -1):
        O = [(0.023, 0.022), (0.029, 0.012), (0.034, -0.008), (0.034, -0.026), (0.026, -0.034), (0.016, -0.028), (0.012, -0.008), (0.015, 0.016)]
        at = lambda u, v, l: SO + np.array([1.0, 0, 0]) * u[:, None] * s + SY * v[:, None] + SD * (0.0185 + 0.016 * np.clip(-v / 0.055, 0, 1) ** 1.5 + l)[:, None]
        b.add(f"nostril{s}", cutout(at, spline([(*q, 0) for q in O], per=4, closed=True)[:, :2], 0.0022, 0.005, 0.02), NOST, "head", fuse=False, surface="skin")
        P = [(s * 0.070, -0.286, 0.200), (s * 0.106, -0.308, 0.203), (s * 0.126, -0.322, 0.231), (s * 0.118, -0.328, 0.277)]
        V, F = outward(tube(P, [0.0185, 0.0180, 0.0135, 0.0018], seg=14, per=6)); h = np.clip((V[:, 2] - 0.195) / 0.085, 0, 1); C = 0.5 * ex.lit(V, F, TUSK) + 0.5 * ramp(h, [(0, TUSK[0]), (0.35, TUSK[1]), (1, TUSK[2])])
        b.add(f"tusk{s}", (V, F), None, "head", tint=C, fuse=False, surface="shell")


# ==== the bristle round its middle =============================================================================================
def add_band(b, tree):
    y0, y1, n, m = -0.050, 0.068, 97, 13
    def hit(y, a):
        o, d = Vector((0, y, 0.246)), Vector((math.sin(a), 0, math.cos(a))); q = tree.ray_cast(o + d * 0.4, -d); return np.array(q[0]), np.array(q[1])
    lean = lambda a: 0.016 * (1 - math.cos(a)) / 2                                          # further back beneath than above
    A = np.linspace(0, 2 * math.pi, n) + math.pi; W = np.linspace(0, 1, m); G = np.empty((n, m, 3)); H = np.empty_like(G)
    for i, t in enumerate(A):
        for j, w in enumerate(W):
            p, q = hit(y0 + (y1 - y0) * w + lean(t), t); G[i, j] = p + q * 0.011 * math.sin(math.pi * (0.10 + 0.80 * w)); H[i, j] = p - q * 0.006
    R = np.concatenate([G, H[:, ::-1]], 1); k = 2 * m; V = R.reshape(-1, 3); F = [[i * k + j, i * k + (j + 1) % k, i * k + k + (j + 1) % k, i * k + k + j] for i in range(n - 1) for j in range(k)] + [list(range(k))[::-1], [(n - 1) * k + j for j in range(k)]]
    an = np.repeat(A, k); wv = np.tile(np.concatenate([W, W[::-1]]), n); st = 0.5 + 0.5 * np.sin(an * 41 + 2.2 * np.sin(wv * 9 + an * 5)); C = ramp(0.75 * st + 0.15 * np.cos(an), [(0, BAND[0]), (0.5, BAND[1]), (1, BAND[2])])
    b.add("band", outward((V, F)), None, "body", tint=C, fuse=False, surface="fur")
    rs = np.random.RandomState(16); rows = []
    for e, w0, way in ((0, 0.10, -1), (1, 0.90, 1), (2, 0.30, 1), (3, 0.52, 1), (4, 0.74, 1)):
        N = 84 if e < 2 else 46
        for i in range(N):
            a = 2 * math.pi * (i + rs.uniform(-0.4, 0.4)) / N; w = w0 + rs.uniform(-0.05, 0.05); p, q = hit(y0 + (y1 - y0) * w + lean(a), a)
            side = np.array([math.cos(a), 0, -math.sin(a)]); rows.append((p + q * (0.004 if e < 2 else 0.0095), q, np.array([0, way, 0]) + side * rs.uniform(-0.35, 0.35), BAND[1] if e < 2 or rs.rand() < 0.6 else BAND[2], 1.0 if e < 2 else 0.9))
    fur(b, "bristle", rows, "body", 0.026, 0.0062, 5, lift=(0.22, 0.5))


# ==== the wig ==================================================================================================================
def face_clear(p):
    """Where the wig may not come: before the eyes and the cheeks."""
    return p[1] < -0.165 and p[2] < 0.352 + 0.10 * max(-0.20 - p[1], 0) and abs(p[0]) < 0.125


def add_wig(b):
    rs = np.random.RandomState(2916); C, R = [], []
    b.add("core", ell(WC, WR), CURL[1], "head")
    b.add("fall", ell((0.108, -0.118, 0.318), (0.040, 0.062, 0.070)), CURL[1], "head", mirror=True)
    for i, d in enumerate(spread(150, 0.4)):
        d = unit(*(d + rs.normal(0, 0.07, 3))); p, n = on_ell(WC, WR, d); r = rs.choice([0.017, 0.022, 0.026, 0.031], p=[0.25, 0.35, 0.25, 0.15])
        if d[2] < -0.25 or face_clear(p):
            continue
        C.append(p - n * r * 0.25); R.append(r)
    for s in (1, -1):                                                                          # the falls over the shoulders
        for i in range(17):
            a, z = rs.uniform(-0.95, 0.95), 0.255 + 0.105 * (i + 0.5) / 17; w = 0.060 * math.sin(math.pi * (0.24 + 0.5 * (z - 0.255) / 0.105)); r = rs.uniform(0.016, 0.025)
            C.append(np.array([s * (0.142 - 0.004 * abs(a)), -0.118 + a * w, z])); R.append(r)
    C, R = np.array(C), np.array(R)
    for i, (c, r) in enumerate(zip(C, R)):
        b.add(f"puff{i}", ell(c, (r, r, r), sub=2), CURL[1], "head")
    near = lambda P: np.linalg.norm(P[:, None] - C[None], axis=2) - R[None]
    b.paint(lambda P: 0.7 * np.clip((P[:, 2] - C[near(P).argmin(1), 2]) / R[near(P).argmin(1)], 0, 1), CURL[2])
    def folds(P):
        D = np.partition(near(P), 1, axis=1); return 0.92 * inside(D[:, 1] - D[:, 0] - 0.0035, 0.0045)
    b.paint(folds, CURL[0])
    b.paint(lambda P: 0.5 * inside(P[:, 2] - 0.300, 0.03), CURL[0])


def curl(b, name, p, n, up, r, th, turns=0.95, tones=CURL, hand=1):
    """One curl: a thick lock that rises from the wool and hooks over on itself to a point."""
    n = unit(*n); y = np.array(up, float); y = unit(*(y - n * (y @ n))); x = np.cross(y, n) * hand; t = np.linspace(0, 1, 9); a = 2 * math.pi * turns * t + 1.9
    q = r * (1.20 - 0.66 * t); P = np.array(p) + (np.cos(a) * q)[:, None] * x + (np.sin(a) * q)[:, None] * y + n * (th * (0.05 + 1.5 * np.sin(np.pi * np.minimum(t * 1.15, 1)) ** 0.8))[:, None]
    V, F = outward(tube(P, th * np.interp(t, [0, 0.3, 0.7, 1], [0.8, 1.0, 0.85, 0.12]), seg=8, per=2)); b.add(name, (V, F), None, "head", tint=ex.lit(V, F, tones), fuse=False, surface="hair")


def add_curls(b, tree, head):
    rs = np.random.RandomState(7); n_ = 0
    for i, d in enumerate(spread(74, 1.9)):
        p, n = on_ell(WC, WR, d)
        if d[2] < -0.12 or face_clear(p + (0, 0, -0.02)):
            continue
        q = tree.ray_cast(Vector(p + n * 0.2), Vector(-n)); p = np.array(q[0]); up = (rs.uniform(-0.4, 0.4) - 0.6 * n[0], -n[1] * 0.6 - 0.3, 1.0)
        curl(b, f"curl{n_}", p, n, up, rs.uniform(0.0165, 0.0260), rs.uniform(0.0100, 0.0135), turns=rs.uniform(0.62, 0.86), hand=rs.choice([-1, 1])); n_ += 1
    # the fringe, a row of ringlets over the brow, parted from the eyes
    for i, (x, z0, l, h) in enumerate(((-0.106, 0.352, 0.042, 1), (-0.080, 0.366, 0.034, -1), (-0.052, 0.374, 0.046, 1), (-0.024, 0.377, 0.036, 1), (0.004, 0.378, 0.050, -1), (0.030, 0.376, 0.036, 1), (0.056, 0.372, 0.046, -1), (0.083, 0.364, 0.034, 1), (0.108, 0.350, 0.042, -1))):
        P = []
        for t in np.linspace(0, 1, 7):
            u = x + h * 0.0085 * math.sin(t * 7.0) * (0.4 + t); z = z0 - l * t + 0.010 * max(t - 0.8, 0) * 5
            w = u / 0.118; o = np.array([math.sin(w), -math.cos(w), 0.12]); c = np.array([0, -0.165, z]); h_ = [q for q in (e.ray_cast(Vector(c + o * 0.4), Vector(-o))[0] for e in (tree, head)) if q is not None]
            q = max((np.array(q) for q in h_), key=lambda q: (q - c) @ o); P.append(q + o * (0.0085 + 0.004 * math.sin(3 * t)))
        V, F = outward(tube(P, [0.0125, 0.0150, 0.0148, 0.0135, 0.0115, 0.0085, 0.0018], seg=9, per=3)); b.add(f"ringlet{i}", (V, F), None, "head", tint=ex.lit(V, F, CURL), fuse=False, surface="hair")


# ==== the face =================================================================================================================
OUT = [(-1.02, -0.36), (-0.70, 0.12), (-0.20, 0.44), (0.40, 0.58), (0.92, 0.44), (1.04, 0.18), (0.80, -0.38), (0.25, -0.72), (-0.35, -0.72), (-0.80, -0.56)]


def add_face(b, tree):
    for s, sd in ((1, "R"), (-1, "L")):
        f = so.Face(tree, (0.094, -0.238, 0.222), unit(0.93, -0.36, -0.06), s)
        b.add("mouth" + sd, cutout(f.at, so.stroke([(-0.030, -0.006), (-0.010, -0.007), (0.012, 0.000), (0.024, 0.012), (0.029, 0.021)], 0.0068), 0.0018, 0.005, 0.01), "#5A5247", "head", fuse=False, surface="skin")
        e = so.Face(tree, EYE, EYEN, s)
        b.add("bag" + sd, cutout(e.at, so.stroke([(-0.022, -0.023), (0.002, -0.031), (0.027, -0.018)], 0.0055), 0.0015, 0.005, 0.01), HIDED, "head", fuse=False, surface="skin")


def add_eyes(b, tree):
    a, h = 0.0250, 0.0225; E = [so.Face(tree, EYE, EYEN, s) for s in (1, -1)]
    big = lambda O, m: [(u * a * m, v * h * m) for u, v in spline([(*q, 0) for q in O], per=4, closed=True)[:, :2]]
    ring = lambda x, y, r, q: [(x * a + r * a * math.cos(t), y * h + q * h * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 20, endpoint=False)]
    def lay(state):
        for f, s in zip(E, (1, -1)):
            own = big(OUT, 0.99)
            L = [(big(OUT, 1.20), INK, None, 0.0024), (big(OUT, 1.0), WHITE, None, 0.0038), (ex.within(ring(-0.04, -0.02, 0.46, 0.60), own), "#211B19", None, 0.0050), (ex.within(ring(-0.04 + 0.15 * s, 0.14, 0.15, 0.17), own), "#FFFFFF", None, 0.0062)]
            sd = "LR"[s > 0]; so.eye(b, f, "eye" + sd, state, L, (a, h), INK, brow=(0.12, 0.55), line=0.36, fine=0.009)
            if state == "Open":                                                                 # the heavy lid that slopes to the snout, flicked at its corner
                b.add("lid" + sd, cutout(f.at, so.stroke([(-1.25 * a, -0.42 * h), (-0.55 * a, 0.36 * h), (0.40 * a, 0.72 * h), (1.10 * a, 0.62 * h), (1.62 * a, 0.98 * h)], 0.0098), 0.0072, 0.006, 0.009), INK, "head", fuse=False, surface="skin")
    states(b, lay)


def trufflord(src, out):
    k = Kit(src, coat="skin"); b = Bird(k)
    add_trunk(b); trunk = b.skin(0.0066)
    add_rest(b); tree = b.skin(0.0062)
    add_band(b, trunk); add_snout(b); add_face(b, tree); paints(b)
    lechonk.curl_tail(k, (0.0, 0.205, 0.318), 0.029, (0.62, 0.78, 0.0), 0.0135, HIDE, turns=1.1)
    b.build(voxel=0.0062, smooth=4, band=0.006, wband=0.045)
    add_wig(b); wig = b.skin(0.0066, 3)
    add_curls(b, wig, tree)
    b.build(voxel=0.0066, smooth=3, band=0.006, wband=0.03, name="wig")
    add_eyes(b, tree)
    k.export(out)


if __name__ == "__main__":
    trufflord(*args())
