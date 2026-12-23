# Slowmagus (No. 5199 of our own, grown from Galarian Slowking) sculpted from nothing on the skeleton and clips of the
# game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/slowmagus.py -- <the export's Slowmagus.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/galar/5199-Slowmagus.jpg) and its three views: Slowking of Galar turned
# alchemist: the Shellder a tall crown of spiral shell that leans back, set with spikes and with a violet eye near its
# point; round its brow a wreath of Galarica twigs with thorns and buds; under it a broad pink face half asleep over a
# wavering smile; a hooded robe of dusty mauve edged in near black, open before over the pink legs, tied with a rope, and
# at the rope a round flask of violet poison that gives its own light. The hand on the -X side is held up as if it weighed something.
# Places are read off the sheet's side view: S(X, Y, x), and the robe is a surface of a bearing and a height (robe_at).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, hull, sheet, lathe, loop, cord, srgb, inside, smoothstep, unit, spline, outward, on_ell, args, sibling

g = sibling("glacirune"); ramp = g.ramp
lick = sibling("kirinine").lick
hem = sibling("pyropaladin").hem
steady = sibling("tripluma").steady
lay_eyes = sibling("pincerex").lay_eyes
surface_of = sibling("kirinine").surface_of
ease = sibling("aurelias").ease

PINK, DEEP, PALE = "#D283A2", "#A85A7C", "#E3A0BA"
ROBE, ROBELT, ROBEDK, INNER, TRIM = "#968099", "#AA94B0", "#6A5872", "#3C3244", "#2E2733"
SHELL, SHELLLT, SHELLDK = "#5C4270", "#785A94", "#382648"
TWIG, TWIGDK, BUD = "#7A5240", "#4C3026", "#8E6048"
CLAW, INK, WHITE = "#F0CBDA", "#2A1420", "#F2EEF2"
GLASS, POISON, POISONLT, POISONDK, CORK = "#C3D6EA", "#A544EE", "#D59CFF", "#6A1FB4", "#7A5B6E"

Q = 0.00188
S = lambda X, Y, x=0.0: np.array([x, (X - 690) * Q, (705 - Y) * Q])
HC, HR = np.array([0, -0.05, 0.712]), np.array([0.158, 0.148, 0.125])


# ---- the beast --------------------------------------------------------------------------------------------------------------
def add_body(k):
    k.add("body", ell((0, -0.01, 0.27), (0.195, 0.195, 0.215)), PINK, "body")
    k.add("chest", ell((0, -0.02, 0.47), (0.15, 0.13, 0.13)), PINK, "body")
    k.add("neck", ell((0, -0.03, 0.6), (0.125, 0.115, 0.08)), PINK, "head")
    k.add("thigh", ell((0.11, -0.03, 0.15), (0.098, 0.12, 0.13)), PINK, "leg{s}", mirror=True)
    k.add("leg", tube([(0.122, -0.04, 0.14), (0.132, -0.06, 0.08)], [0.085, 0.074]), PINK, "leg{s}", mirror=True)
    k.add("foot", ell((0.138, -0.11, 0.036), (0.08, 0.105, 0.04)), PINK, "leg{s}", mirror=True)
    T = [(0.0, 0.1, 0.17), (0.05, 0.22, 0.115), (0.13, 0.325, 0.082), (0.215, 0.4, 0.056), (0.28, 0.44, 0.032)]
    k.add("tail", tube(T, [0.11, 0.1, 0.074, 0.046, 0.016]), PINK, "tail")
    for i, (t, r) in enumerate(((1.35, 0.032), (1.95, 0.029), (2.5, 0.025), (3.0, 0.02), (3.4, 0.015))):
        c = np.array(T[int(t)]) * (1 - t % 1) + np.array(T[int(t) + 1]) * (t % 1); q = np.interp(t, range(5), [0.11, 0.1, 0.074, 0.046, 0.016])
        k.add(f"bump{i}", ell(c + (0, 0, q * 0.94), (r, r, r)), "#E8B4C8", "tail")
        if i < 4:
            k.add(f"bumpb{i}", ell(c + np.array([-0.6, 0.6, 0.5]) * q * 1.02, (r * 0.8,) * 3), "#E8B4C8", "tail")
    k.paint(lambda P: 0.55 * inside(P[:, 2] - 0.02, 0.05), DEEP, on=["body"])
    k.paint(lambda P: 0.5 * inside(P[:, 2] - 0.012, 0.03), DEEP, on=["tail"])


def add_toes(k):
    for i, x in enumerate((0.09, 0.138, 0.186)):
        d = unit((x - 0.138) * 5, -1, -0.12); p = np.array([x + (x - 0.138) * 0.1, -0.19 + 6 * (x - 0.138) ** 2, 0.03])
        k.add(f"toe{i}", lick([p - d * 0.012, p + d * 0.02, p + d * 0.044 - (0, 0, 0.004), p + d * 0.058 - (0, 0, 0.014)], [0.023, 0.0225, 0.015, 0.002], (1, 0, 0), 1.0), CLAW, "leg{s}", fuse=False, mirror=True, surface="shell")


def add_head(k):
    k.add("head", ell(HC, HR), PINK, "head")
    k.add("snout", ell(HC + (0, -0.112, -0.022), (0.118, 0.074, 0.054)), PINK, "head")
    k.add("chin", ell(HC + (0, -0.085, -0.075), (0.108, 0.08, 0.05)), PINK, "head")
    k.add("cheek", ell(HC + (0.085, -0.055, -0.04), (0.07, 0.078, 0.06)), PINK, "head", mirror=True)
    k.add("lid", ell(HC + (0.074, -0.098, 0.038), (0.056, 0.036, 0.048)), PINK, "head", mirror=True)
    for s in (1, -1):
        k.decal(HC + (0.022 * s, -0.182, 0.004), unit(0.12 * s, -0.8, 0.8), (0.0105, 0.006), "#7C3A56", up=(0.6 * s, 0, 1), eps=0.003, rings=5, segs=24)


def add_mouth(k, tree):
    """A smile that wavers: low in the middle, up either side of it, and curled at its ends."""
    L = []
    for a in np.linspace(-66, 66, 37):
        r = math.radians(a); d = np.array([math.sin(r), -math.cos(r), 0]); z = np.interp(abs(a), [0, 12, 24, 38, 52, 60, 66], [-0.052, -0.044, -0.03, -0.031, -0.036, -0.026, -0.01])
        h = tree.ray_cast(Vector(np.array([0, HC[1] - 0.03, HC[2] + z]) + d * 0.4), Vector(-d)); L.append(np.array(h[0]) + d * 0.0005)
    k.add("mouth", outward(tube(L, [0.002] + [0.0058] * 35 + [0.002], seg=6, per=1)), "#5E2440", "head", fuse=False)


LID = lambda u: 0.21 - 0.1 * u                                       # the level edge of the lid


def look(u, v):
    """Half shut, whatever it sees: the lid a level line across it."""
    c = np.tile(srgb(WHITE), (len(u), 1))
    c[np.hypot((u + 0.02) / 0.33, (v + 0.02) / 0.42) < 1] = srgb("#54303E")
    c[np.hypot((u + 0.02) / 0.2, (v + 0.02) / 0.28) < 1] = srgb(INK)
    c[v > LID(u) - 0.1] = srgb(INK)
    return c


# ---- the robe ---------------------------------------------------------------------------------------------------------------
ZT = [0.0, 0.05, 0.12, 0.2, 0.33, 0.45, 0.57, 0.64]
RXT, RYT, YCT = [0.3, 0.292, 0.274, 0.255, 0.226, 0.218, 0.182, 0.14], [0.272, 0.262, 0.25, 0.236, 0.217, 0.206, 0.172, 0.135], [0.03, 0.022, 0.01, -0.005, -0.028, -0.028, -0.02, -0.015]
FINE = np.linspace(0, 0.64, 129)
_k = np.hanning(17); _k /= _k.sum()
EASED = [np.convolve(np.pad(np.interp(FINE, ZT, r), 8, mode="reflect", reflect_type="odd"), _k, "valid") for r in (RXT, RYT, YCT)]
ROPE = 0.335


def robe_at(a, z, l=0.0):
    """The robe: a in degrees from ahead toward +X, at a height, l off it; it gathers under the rope and falls in folds."""
    a, z, l = np.broadcast_arrays(np.asarray(a, float), np.asarray(z, float), np.asarray(l, float)); t = np.radians(a)
    rx, ry, yc = (np.interp(z, FINE, r) for r in EASED); low = np.clip((ROPE - z) / ROPE, 0, 1)
    f = 1 + 0.03 * low * np.cos(7 * t + 0.5) - 0.022 * np.exp(-((z - ROPE) / 0.016) ** 2)
    return np.stack([(rx * f + l) * np.sin(t), yc - (ry * f + l) * np.cos(t), z], -1)


def low_hem(a):
    """How low it hangs: scalloped before, lifted behind over the tail."""
    d = (np.asarray(a, float) + 180) % 360 - 180; back = np.exp(-(((np.asarray(a, float) - 166) % 360 + 180) % 360 - 180) ** 2 / (2 * 30.0 ** 2))
    return 0.05 + 0.024 * np.cos(np.radians(d) * 4 + 0.6) * (1 - back) + 0.16 * back


def gap(z):
    """How far round its edge stands from the front, at a height: shut over the breast, open below the rope."""
    return np.interp(z, [0.0, 0.05, 0.14, 0.24, ROPE - 0.02, 0.6], [30, 26, 19, 9, 1.6, 1.0])


def cloth_tone(a, z):
    t = np.radians(a); low = np.clip((ROPE - z) / 0.12, 0, 1); f = np.cos(7 * t + 0.5) * low + 0.25 * np.sin(5 * t + 14 * z) * (1 - low)
    return ramp(np.ravel(0.5 + 0.42 * f), [(0, ROBEDK), (0.42, ROBE), (1, ROBELT)])


def add_robe(b):
    nu, nv = 91, 23; top = 0.62
    u, v = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv), indexing="ij")
    z = top + (0.05 - top) * v; a = gap(z) + (360 - 2 * gap(z)) * u; z = top + (low_hem(a) - top) * v; a = gap(z) + (360 - 2 * gap(z)) * u
    shp = outward(sheet(lambda *_: robe_at(a, z), nu, nv, 0.014)); C = cloth_tone(a, z)
    V = shp[0]; n = len(C); inside_ = np.linalg.norm(V[:n] * (1, 1, 0), axis=1).mean() < np.linalg.norm(V[n:2 * n] * (1, 1, 0), axis=1).mean()
    D = np.tile(srgb(INNER), (n, 1)); b.add("robe", shp, None, "body", tint=np.vstack([D, C] if inside_ else [C, D]), fuse=False, surface="cloth")
    # its near-black border: down one edge, round the foot, up the other, and the seam that shuts it over the breast
    A = np.linspace(float(gap(0.05)) - 1, 361 - float(gap(0.05)), 121); lo = low_hem(A)
    b.add("foot", hem(robe_at, A, lo - 0.006, lo + 0.022, 0.0105, 0.02), TRIM, "body", fuse=False, surface="cloth")
    Z = np.linspace(0.055, 0.6, 40); side = lambda s: (lambda p, q, l: robe_at(q * s, p, l))
    for s, n_ in ((1, "R"), (-1, "L")):
        b.add("edge" + n_, hem(side(s), Z, gap(Z) - 0.6, gap(Z) + np.interp(Z, [0.05, 0.3, 0.6], [5.2, 5.4, 5.6]), 0.0115 if s > 0 else 0.0095, 0.021), TRIM, "body", fuse=False, surface="cloth")


RIMZ = lambda a: np.interp(np.abs((np.asarray(a, float) + 180) % 360 - 180), [0, 14, 34, 60, 100, 180], [0.572, 0.605, 0.652, 0.672, 0.69, 0.728])


def collar_at(a, v, l=0.0):
    a, v, l = np.broadcast_arrays(np.asarray(a, float), np.asarray(v, float), np.asarray(l, float)); t = np.radians(a); z0 = 0.535; z1 = RIMZ(a); r = 0.152 + 0.03 * v ** 1.5 + l
    return np.stack([r * 1.02 * np.sin(t), -0.012 - r * np.cos(t), z0 + (z1 - z0) * v], -1)


def mantle_at(a, v, l=0.0):
    """The hood thrown back: it lies on the shoulders in rolled folds, low before and lower behind."""
    a, v, l = np.broadcast_arrays(np.asarray(a, float), np.asarray(v, float), np.asarray(l, float)); d = np.abs((a + 180) % 360 - 180); t = np.radians(a)
    zo = np.interp(d, [0, 25, 60, 95, 130, 160, 180], [0.432, 0.448, 0.505, 0.525, 0.475, 0.425, 0.415]); rx, ry = 0.268, np.where(d < 90, 0.232, 0.222)
    w = v ** 0.8; fold = 0.011 * np.sin(v * 3 * 2 * math.pi - 0.8) * np.sin(np.clip(v, 0, 1) * math.pi) ** 0.5 * (0.6 + 0.4 * np.cos(t))
    r_x, r_y = 0.15 + (rx - 0.15) * w + fold + l, 0.15 + (ry - 0.15) * w + fold + l
    z = 0.612 + (zo - 0.612) * (0.35 * v + 0.65 * v ** 2.0) + 0.02 * np.sin(v * math.pi) + l * 0.4
    return np.stack([r_x * np.sin(t), -0.014 - r_y * np.cos(t), z], -1)


def add_hood(b):
    def cloth(name, at, nu, nv, thick, tone, lining=INNER):
        u, v = np.meshgrid(np.linspace(0, 360, nu), np.linspace(0, 1, nv), indexing="ij"); u = u + 180
        P = at(u, v); shp = outward(sheet(lambda *_: P, nu, nv, thick)); C = tone(u, v); n = len(C); q = lambda V: np.linalg.norm(V[:, :2], axis=1).mean() + V[:, 2].mean()
        D = np.tile(srgb(lining), (n, 1)); b.add(name, shp, None, "body", tint=np.vstack([D, C] if q(shp[0][:n]) < q(shp[0][n:2 * n]) else [C, D]), fuse=False, surface="cloth")
    cloth("collar", collar_at, 61, 8, 0.014, lambda a, v: ramp(np.ravel(0.35 + 0.4 * v + 0.12 * np.cos(np.radians(a) * 5)), [(0, ROBEDK), (0.45, ROBE), (1, ROBELT)]))
    cloth("mantle", mantle_at, 73, 21, 0.02, lambda a, v: ramp(np.ravel(0.52 + 0.45 * np.sin(v * 3 * 2 * math.pi - 0.8) * np.sin(v * math.pi) ** 0.5), [(0, ROBEDK), (0.5, ROBE), (1, ROBELT)]))
    A = np.linspace(0, 360, 64, endpoint=False)
    b.add("collarrim", loop(collar_at(A, np.ones(64)), 0.0125, seg=8, per=1), TRIM, "body", fuse=False, surface="cloth")
    b.add("mantlerim", loop(mantle_at(A, np.full(64, 0.985)), 0.0125, seg=8, per=1), ROBE, "body", fuse=False, surface="cloth")


def sleeve(b, tag, bone, rows, lip=0.9):
    """A bell of a sleeve: rows of (middle, one half axis, the other) from the shoulder to the mouth, dark within."""
    R = np.array(rows, float); t = np.linspace(0, 1, 15); m = np.linspace(0, 1, len(R)); I = np.stack([np.stack([np.interp(t, m, R[:, i, c]) for c in range(3)], 1) for i in range(3)], 1)
    K = np.array([1, 2, 1.0]) / 4
    for i in range(3):
        for c in range(3):
            I[1:-1, i, c] = np.convolve(I[:, i, c], K, "valid")
    nu, nv = 15, 33; f = np.linspace(0, 2 * math.pi, nv)
    G = I[:, None, 0] + I[:, None, 1] * np.cos(f)[None, :, None] + I[:, None, 2] * np.sin(f)[None, :, None]
    shp = outward(sheet(lambda *_: G, nu, nv, 0.013)); n = nu * nv; w = np.repeat(t, nv); C = ramp(0.55 + 0.35 * np.sin(np.tile(f, nu) * 3 + 5 * w) * (0.3 + 0.7 * w), [(0, ROBEDK), (0.5, ROBE), (1, ROBELT)]); D = np.tile(srgb(INNER), (n, 1)); mid = np.repeat(I[:, 0], nv, 0)
    out_ = np.linalg.norm(shp[0][:n] - mid, axis=1).mean() > np.linalg.norm(shp[0][n:2 * n] - mid, axis=1).mean()
    b.add("sleeve" + tag, shp, None, bone, tint=np.vstack([C, D] if out_ else [D, C]), fuse=False, surface="cloth")
    b.add("cuff" + tag, loop(G[-1, :-1], 0.0125, seg=8, per=1), TRIM, bone, fuse=False, surface="cloth")
    c, u, v = I[9]; x = unit(*u); y = unit(*(v - x * (v @ x))); z = np.cross(x, y); V, F = ell((0, 0, 0), (np.linalg.norm(u) * 0.9, np.linalg.norm(v) * 0.9, 0.01), sub=3)
    b.add("dark" + tag, outward((c + V[:, :1] * x + V[:, 1:2] * y + V[:, 2:] * z, F)), "#2A2130", bone, fuse=False, surface="cloth")


def add_arms(b):
    """The +X arm hangs, the hand before the sleeve's mouth; the -X one is raised, palm up, the sleeve falling from it."""
    sleeve(b, "R", "armR", [((0.15, -0.02, 0.5), (0, 0.085, 0), (0.05, 0, 0.055)), ((0.225, -0.02, 0.44), (0, 0.092, -0.01), (0.075, 0, 0.055)), ((0.285, -0.028, 0.35), (0, 0.088, -0.05), (0.08, 0, 0.03)), ((0.312, -0.036, 0.275), (0.006, 0.062, -0.1), (0.074, 0, 0.012))])
    H = np.array([0.314, -0.076, 0.268])
    b.add("handR", tube([(0.285, -0.03, 0.36), (0.305, -0.056, 0.31), H], [0.045, 0.044, 0.047]), PINK, "armR")
    for i, (x, y) in enumerate(((-0.026, -0.026), (0.012, -0.038), (0.04, -0.012))):
        p = H + (x, y, -0.022); d = unit(x * 3, y * 3 - 0.02, -1)
        b.add(f"clawR{i}", lick([p - d * 0.014, p + d * 0.022, p + d * 0.05 + (-x * 0.2, 0.006, 0), p + d * 0.072 + (-x * 0.5, 0.02, 0)], [0.0195, 0.0205, 0.013, 0.0015], (0, 1, 0), 0.9), CLAW, "armR", fuse=False, surface="shell")
    sleeve(b, "L", "armL", [((-0.15, -0.02, 0.5), (0, 0.085, 0), (-0.05, 0, 0.055)), ((-0.225, -0.04, 0.425), (0, 0.09, -0.02), (-0.066, -0.01, 0.06)), ((-0.278, -0.085, 0.372), (-0.02, 0.066, -0.055), (-0.056, -0.02, 0.035)), ((-0.296, -0.125, 0.352), (-0.012, 0.03, -0.108), (-0.052, -0.034, 0.012))])
    H = np.array([-0.302, -0.186, 0.43])
    b.add("handL", tube([(-0.28, -0.09, 0.385), (-0.296, -0.15, 0.395), H], [0.044, 0.044, 0.048]), PINK, "armL")
    for i, (x, y, L) in enumerate(((-0.034, -0.004, 1.0), (0.0, -0.034, 0.85), (0.034, -0.004, 1.0))):
        p = H + (x, y, 0.026); d = unit(x * 5, y * 5, 1)
        b.add(f"clawL{i}", lick([p - d * 0.014, p + d * 0.022 * L, p + d * 0.05 * L - (x * 0.3, y * 0.3, 0), p + d * 0.074 * L - (x * 0.75, y * 0.75, 0)], [0.0195, 0.0205, 0.013, 0.0015], unit(-y + 0.001, x, 0), 0.9), CLAW, "armL", fuse=False, surface="shell")


# ---- the rope and the flask ---------------------------------------------------------------------------------------------------
def add_flask(b):
    A = np.linspace(0, 360, 40); sag = lambda a: ROPE - 0.012 * np.cos(np.radians(np.asarray(a) - 10))
    for i, sh in enumerate(cord(robe_at(A + 180, sag(A + 180), 0.006), 0.0145, strands=2, turns=24, seg=6, per=2)):
        b.add(f"rope{i}", outward(sh), ("#4A3F4E", "#2C2430")[i], "body", fuse=False, surface="cloth")
    ka = 17; p = robe_at(ka, sag(ka), 0.016); b.add("knot", ell(p, (0.024, 0.018, 0.022), sub=2), "#3E3442", "body", fuse=False, surface="cloth")
    for j, (a, L) in enumerate(((13, 0.085), (18.5, 0.105))):
        E = [p, robe_at(a, sag(a) - L * 0.5, 0.012), robe_at(a - 0.6, sag(a) - L, 0.012)]
        b.add(f"ropeend{j}", outward(tube(E, [0.0095, 0.009, 0.0105], seg=8, per=4)), "#3A303E", "body", fuse=False, surface="cloth")
    # the flask: a ball of glass the poison half fills, its own light in it
    a = 36.0; n = unit(math.sin(math.radians(a)), -math.cos(math.radians(a)), 0); R = 0.063; c = robe_at(a, ROPE - 0.118, 0) + n * (R * 0.82); up = unit(-0.16 * n[1] * -1, 0, 1); x = unit(*np.cross((0, 0, 1.0), n))
    V, F = ell((0, 0, 0), (R, R, R), sub=4); h = V[:, 2] / R; q = V @ x / R; f = V @ n / R; wave = 0.16 + 0.1 * np.sin(q * 3.2 + 0.4)
    C = ramp(np.clip(0.55 + 0.5 * h * 0.8 - 0.3 * q, 0, 1), [(0, POISONDK), (0.4, POISON), (0.85, "#BC6CFA"), (1, POISONLT)]); up_ = h > wave
    C[up_] = ramp(np.clip(0.5 + 0.5 * (f[up_] * 0.6 - q[up_] * 0.5), 0, 1), [(0, "#8E8FBC"), (0.6, "#B7BFE0"), (1, "#DCE8F6")]); C[np.abs(h - wave) < 0.055] = srgb("#EBC8FF")
    b.add("flask", (c + V, F), None, "body", tint=C, fuse=False, surface="shell", glow=(0.2, 0.08, 0.46))
    for i, (u, v, r) in enumerate(((-0.42, 0.52, 0.0125), (-0.5, -0.2, 0.0085), (0.1, -0.42, 0.01), (0.42, -0.12, 0.0075))):
        d = unit(*(n * math.sqrt(max(1 - u * u - v * v, 0.05)) + x * u + np.array([0, 0, 1.0]) * v)); b.add(f"bubble{i}", ell(c + d * R * 0.985, (r, r, r), sub=2), "#F4E4FF" if i < 1 else "#9CF0F4", "body", fuse=False, glow="#9CF0F4")
    neck = [(0, 0.05), (0.024, 0.052), (0.021, 0.064), (0.0195, 0.082), (0.0265, 0.09), (0.0265, 0.099), (0.0, 0.1)]
    b.add("neckglass", lathe(c, up, neck, seg=16), "#B9C8E2", "body", fuse=False, surface="shell")
    b.add("cork", lathe(c, up, [(0, 0.096), (0.018, 0.097), (0.0215, 0.128), (0, 0.13)], seg=12), CORK, "body", fuse=False, surface="skin")
    b.add("tie", loop([c + up * 0.071 + (x * math.cos(t) + np.cross(up, x) * math.sin(t)) * 0.0255 for t in np.linspace(0, 2 * math.pi, 12, endpoint=False)], 0.008, seg=7, per=1), "#2C2430", "body", fuse=False, surface="cloth")


# ---- the shell and the wreath ----------------------------------------------------------------------------------------------------
UP = unit(0.07, 0.6, 1); SIDE = unit(1, -0.05, -0.04); SIDE = unit(*(SIDE - UP * (SIDE @ UP))); FORE = np.cross(SIDE, UP)       # the shell's own frame: it leans back
BASE = np.array([0.0, 0.0, 0.79])
TT = [0, 1, 2, 3, 4, 4.7, 5.2]                                                          # by turns: how high, how wide the coil, how thick
HT, RT, WT = [-0.03, 0.075, 0.2, 0.305, 0.38, 0.425, 0.462], [0.094, 0.09, 0.066, 0.041, 0.021, 0.008, 0.0], [0.088, 0.085, 0.07, 0.053, 0.0385, 0.027, 0.012]


def coil(t):
    t = np.asarray(t, float); a = 2 * math.pi * t - 0.6
    return BASE + UP * np.interp(t, TT, HT)[..., None] + (SIDE * np.cos(a)[..., None] - FORE * np.sin(a)[..., None]) * np.interp(t, TT, RT)[..., None]


def add_shell(b):
    n = 210; t = np.linspace(0, 5.2, n); L = coil(t); W = np.interp(t, TT, WT); V, F = tube(L, W, seg=20, per=1)
    j = ((V[:, None] - L[None]) ** 2).sum(2).argmin(1); c = BASE + UP * ((L[j] - BASE) @ UP)[:, None]; o = V - c; o = o - np.outer(o @ UP, UP); rad = np.linalg.norm(o, axis=1) / np.maximum(np.interp(t[j], TT, RT) + W[j], 1e-3); h = ((V - L[j]) @ UP) / W[j]
    rib = 0.5 + 0.5 * np.cos(t[j] * 2 * math.pi * 7); q = np.clip(rad - 0.16 * np.abs(h) ** 3 + 0.1 * h, 0, 1)
    C = ramp(np.clip(q * 1.05 - 0.05, 0, 1), [(0, SHELLDK), (0.62, SHELLDK), (0.8, SHELL), (1, SHELLLT)]) * (0.93 + 0.1 * rib)[:, None]
    b.add("shell", outward((V, F)), None, "head", tint=C, fuse=False, surface="shell")
    b.add("shellcap", outward(ell(HC + (0, 0.03, 0.07), (0.158, 0.15, 0.11), sub=3)), SHELLDK, "head", fuse=False, surface="shell")
    b.add("shelltip", outward(tube([coil(5.0) - UP * 0.01, coil(5.2) + UP * 0.012, coil(5.2) + UP * 0.04 + FORE * -0.004], [0.022, 0.015, 0.002], seg=10, per=3)), SHELLLT, "head", fuse=False, surface="shell")
    # spikes, the three over the brow the greatest; (turn, a: degrees from ahead toward +X) finds the coil's outer side
    for i, (h, a, L_, r) in enumerate(((0.05, -36, 0.115, 0.034), (0.06, 14, 0.135, 0.038), (0.04, 62, 0.115, 0.034), (0.0, 104, 0.1, 0.032), (0.17, -58, 0.07, 0.024), (0.19, 72, 0.075, 0.024), (0.15, 120, 0.075, 0.025), (0.28, -40, 0.055, 0.019), (0.3, 60, 0.06, 0.019), (0.27, 128, 0.06, 0.02),
                                       (0.03, 160, 0.08, 0.027), (0.17, 178, 0.065, 0.023), (0.04, -100, 0.095, 0.03), (0.16, -122, 0.07, 0.024), (0.02, -152, 0.08, 0.027), (0.29, -140, 0.055, 0.019))):
        q = math.radians(a); d = FORE * math.cos(q) + SIDE * math.sin(q); ref = d; k_ = np.argmin(np.abs(((L - BASE) @ UP) - h) * 3 - (unit_rows(L - BASE - np.outer((L - BASE) @ UP, UP)) @ d) * 0.12)
        p = L[k_] + d * W[k_] * 0.93; e = unit(*(d * 0.75 + UP * 0.8))
        P = [p - e * L_ * 0.12, p + e * L_ * 0.3 + d * L_ * 0.08, p + e * L_ * 0.68 + d * L_ * 0.06, p + e * L_ + UP * L_ * 0.12 - d * L_ * 0.05]
        V, F = outward(tube(P, [r, r * 0.8, r * 0.42, 0.002], seg=10, per=3)); s = np.clip(np.linalg.norm(V - P[0], axis=1) / L_, 0, 1)
        b.add(f"spike{i}", (V, F), None, "head", tint=ramp(s, [(0, SHELLDK), (0.25, SHELL), (1, "#9676B2")]), fuse=False, surface="shell")
    # the eye near its point
    n_ = unit(*(FORE * 0.88 + SIDE * 0.42 - UP * 0.1)); m = BASE + UP * 0.345; p = m + n_ * 0.071; x = unit(*np.cross((0, 0, 1.0), n_)); y = np.cross(n_, x)
    def disc(name, c, rx, ry, rz, col, **kw):
        V, F = ell((0, 0, 0), (rx, ry, rz), sub=3); b.add(name, outward((c + V[:, :1] * x + V[:, 1:2] * y + V[:, 2:] * n_, F)), col, "head", fuse=False, **kw)
    disc("socket", p - n_ * 0.012, 0.047, 0.037, 0.022, SHELLDK, surface="shell"); disc("shelleye", p - n_ * 0.004, 0.037, 0.0265, 0.019, "#A64EF0", glow="#A64EF0"); disc("shellglow", p + n_ * 0.002, 0.021, 0.019, 0.0155, "#D79CFF", glow="#D79CFF")
    b.add("shellslit", hull([p + n_ * 0.0165 + y * 0.02, p + n_ * 0.0165 - y * 0.02, p + n_ * 0.017 + x * 0.0062, p + n_ * 0.017 - x * 0.0062, p + n_ * 0.021], merge=0), "#240A3A", "head", fuse=False)


def unit_rows(V):
    return V / np.maximum(np.linalg.norm(V, axis=1, keepdims=True), 1e-9)


def add_wreath(b):
    """Two Galarica twigs wound round the brow, with thorns, and sprigs that end in buds."""
    def at(a, dz=0.0, dr=0.0):
        t = np.radians(a); r = 0.176 + dr; return np.stack([r * np.sin(t), -0.014 - r * 0.99 * np.cos(t), 0.79 + 0.03 * np.cos(t) + dz], -1)
    A = np.linspace(0, 360, 72, endpoint=False)
    for j in range(2):
        w = np.sin(np.radians(A) * 5 + math.pi * j); q = np.cos(np.radians(A) * 5 + math.pi * j); P = at(A, 0.017 * w + 0.004 * np.sin(np.radians(A) * 13 + j), 0.009 * q)
        V, F = loop(P, 0.0118, seg=8, per=1); b.add(f"twig{j}", (V, F), (TWIG, "#69442F")[j], "head", fuse=False, surface="skin")
        for i in range(13):
            k_ = int((i + 0.4 * j) * 72 / 13) % 72; o = unit(*(at(A[k_]) * (1, 1, 0))); d = unit(*(o * 0.7 + np.array([0, 0, (-1) ** i]) * 0.8 + np.cross(o, (0, 0, 1)) * 0.5)); p = P[k_]
            b.add(f"thorn{j}{i}", outward(lick([p, p + d * 0.02, p + d * 0.034], [0.0085, 0.005, 0.001], (0, 0, 1), 1.0)), TWIGDK, "head", fuse=False, surface="skin")
    for i, (a, up, L) in enumerate(((-48, 0.9, 0.09), (22, 1.3, 0.085), (58, 0.8, 0.095), (96, 0.25, 0.11), (150, 0.7, 0.075), (-100, 0.4, 0.09), (-150, 0.7, 0.075))):
        o = unit(*(at(a) * (1, 1, 0))); s = np.cross((0, 0, 1.0), o); p = at(a); d = unit(*(o * 0.75 + np.array([0, 0, up]) + s * 0.25)); e = p + d * L
        b.add(f"sprig{i}", outward(tube([p, p + d * L * 0.5 + s * 0.006, e], [0.0092, 0.0078, 0.0058], seg=7, per=3)), TWIG, "head", fuse=False, surface="skin")
        m = p + d * L * 0.5; f = unit(*(d + s * (0.9 if i % 2 else -0.9))); b.add(f"fork{i}", outward(tube([m, m + f * L * 0.36], [0.0072, 0.0052], seg=7, per=3)), TWIG, "head", fuse=False, surface="skin")
        for n_, (q, dd) in enumerate(((e, d), (m + f * L * 0.36, f))):
            b.add(f"bud{i}{n_}", outward(lick([q - dd * 0.004, q + dd * 0.012, q + dd * 0.03], [0.006, 0.0125, 0.001], (0, 0, 1), 1.0)), BUD, "head", fuse=False, surface="skin")


def slowmagus(src, out):
    k = Kit(src, coat="scales"); b = g.Bird(k); voxel, smooth = 0.0106, 3
    add_body(k); add_head(k)
    parts = k.parts; k.parts = [p for p in parts if p["name"].startswith(("head", "snout", "chin", "cheek", "neck"))]; tree = surface_of(k, voxel, smooth); k.parts = parts
    add_mouth(k, tree); add_toes(k)
    add_robe(b); add_hood(b); add_flask(b); add_shell(b); add_wreath(b)
    b.build(voxel=voxel, smooth=smooth, band=0.006, wband=0.04)
    d = unit(0.56, -0.8, 0.16); E = []
    for s in (1, -1):
        p = np.array([0.081 * s, -0.16, HC[2] + 0.03]); E.append((steady(k, p, d * (s, 1, 1), reach=0.0025), d * (s, 1, 1)))
    ring = [(math.cos(t), min(math.sin(t), LID(math.cos(t)))) for t in np.linspace(0, 2 * math.pi, 33)[:-1]]
    k.eye_states(lambda st: lay_eyes(k, st, E, (0.045, 0.045), ring, look, "#C87898", INK, rimwide=1.1, shut=0.98, line=0.15, rings=24, segs=72))
    add_arms(b); ob = b.build(voxel=0.0095, smooth=3, name="arms"); ease(ob, {"arm": 0.75})
    k.export(out)


if __name__ == "__main__":
    slowmagus(*args())
