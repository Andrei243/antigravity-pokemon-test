# Paladroid (No. 3006 of our own, grown from Iron Valiant) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/paladroid.py -- <the export's Paladroid.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/paldea/3006-Paladroid.jpg) and its three views: Iron Valiant grown into a
# knight of white plate and green over grey joints, its blades become one long lance with a crystal at either end, held low
# in its -X hand and passing up behind its back; a third blade stands on the other forearm; a helm with a lit visor like a
# Y, a shark's fin of a crest and two long ears; a skirt of blade-shaped panels; and two streamers of light for a cape.
# To be imported: ring_shell (a plate right round any limb), lit_sheet (a rippled streamer of light whose colours are a
# function of the place), crystal (a blade of light in layers, seen from both faces), tree_of (a loose shape to lay marks on).
# Joints: body (0, 0, 0.648), arm (0.06, 0, 0.81), head (0, 0, 0.842), leg (0.035, 0, 0.54).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, hull, lathe, slab, srgb, unit, spline, frames, smoothstep, inside, outward, boxy, sibling, args

g = sibling("glacirune"); Bird, ramp = g.Bird, g.ramp
cutout = sibling("totemsight").cutout
lick = sibling("kirinine").lick
pp = sibling("pyropaladin"); metal, hem, shrink, sheen = pp.metal, pp.hem, pp.shrink, pp.sheen
cast_on = sibling("pharaurum").cast_on
limb = sibling("duskenblade").limb
solid = sibling("excavabbit").solid
states = sibling("raitenko").states
so = sibling("somnarna")
ease = sibling("aurelias").ease

WHITE, GREEN, DEEP, STEEL = ("#6E7886", "#B3BAC6", "#DAE0E8"), ("#0F5038", "#1C8250", "#45B47C"), ("#0B3A2C", "#125A40", "#1F7A54"), ("#2C2F35", "#54595F", "#8B9197")
MINT, MINT2, TEAL, PINK, PINKLT, LILAC = "#9CF5BE", "#4FD092", "#1E9A6C", "#EFA2F2", "#FFE6FF", "#B9A6EC"
GLOW, PGLOW = (0.3, 0.62, 0.42), (0.7, 0.35, 0.7)
CAM = unit(0.52, -0.85, 0.12)


# ==== shared ===================================================================================================================
def tree_of(*shapes):
    V, F, o = [], [], 0
    for v, f in shapes:
        V += np.asarray(v).tolist(); F += [[i + o for i in q] for q in f]; o += len(v)
    return BVHTree.FromPolygons(V, F)


def ring_shell(at, rows, n=28):
    """A closed plate round a limb: at(thousandths of a degree, share along, lift), rows of (share, lift)."""
    A = np.linspace(-180, 180, n, endpoint=False) / 1000
    return solid(np.array([at(A, np.full(n, s), np.full(n, l)) for s, l in rows]))


def lit_sheet(b, name, pts, wide, colour, bone, face=CAM, thick=0.011, n=44, na=13, wave=0.016, seed=0.0, glow=GLOW, twist=None):
    """A streamer of light: wide its half width along it; colour(t along it, u across it, -1 to 1) gives each point's own."""
    L = spline(pts, n=n); t = np.linspace(0, 1, n); T, A, B = frames(L, face=face); w = np.maximum(np.interp(t, np.linspace(0, 1, len(wide)), wide), 0.001)
    if twist is not None:
        q = np.radians(np.interp(t, np.linspace(0, 1, len(twist)), twist))[:, None]; A, B = A * np.cos(q) + B * np.sin(q), B * np.cos(q) - A * np.sin(q)
    u = np.linspace(-1, 1, na); h = thick / 2 * (1 - 0.75 * u ** 4); rip = wave * np.sin(u[None] * 3.4 + t[:, None] * 5 + seed) * np.minimum(w / w.max(), 1)[:, None]
    M = L[:, None] + A[:, None] * (u[None] * w[:, None])[..., None] + B[:, None] * rip[..., None]
    R = np.concatenate([M + B[:, None] * h[None, :, None], (M - B[:, None] * h[None, :, None])[:, ::-1]], 1); m = 2 * na
    F = [[i * m + j, i * m + (j + 1) % m, i * m + m + (j + 1) % m, i * m + m + j] for i in range(n - 1) for j in range(m)] + [list(range(m))[::-1], [(n - 1) * m + j for j in range(m)]]
    uu = np.tile(np.concatenate([u, u[::-1]]), n); b.add(name, outward((R.reshape(-1, 3), F)), None, bone, tint=colour(np.repeat(t, m), uu), glow=glow, fuse=False, surface="skin")


def crystal(b, name, o, d, x, layers, bone):
    """A blade of light from o along d, broad across x, in layers that each stand through both faces: (half outline as
    (along, half width), colour, thickness, glow)."""
    for i, (H, c, th, gl) in enumerate(layers):
        O = [(w, a) for a, w in H] + [(-w, a) for a, w in H[::-1] if w > 1e-6]
        b.add(f"{name}{i}", slab(O, o, x, d, th), c, bone, fuse=False, glow=gl, surface="skin")


# ==== the body =================================================================================================================
SHO = np.array([0.112, 0.004, 0.806])
EL, WR = np.array([0.166, 0.022, 0.67]), np.array([0.19, -0.03, 0.545])
ELL_, WRL = np.array([-0.176, 0.016, 0.672]), np.array([-0.222, -0.03, 0.552])
HIP, KN, AN = np.array([0.056, 0.002, 0.572]), np.array([0.09, -0.018, 0.365]), np.array([0.116, 0.014, 0.112])
HAND = np.array([-0.236, -0.05, 0.512])


def add_frame(b):
    b.add("chest", ell((0, 0.004, 0.775), (0.082, 0.056, 0.074), deform=boxy(2.4)), GREEN[1], "body")
    b.add("yoke", ell((0, 0.008, 0.82), (0.088, 0.046, 0.032)), GREEN[1], "body")
    b.add("waist", tube([(0, 0.004, 0.62), (0, 0.004, 0.67), (0, 0.006, 0.73)], [0.052, 0.045, 0.058], seg=22), STEEL[1], "body")
    b.add("pelvis", ell((0, 0.002, 0.583), (0.074, 0.056, 0.052)), WHITE[1], "body")
    b.add("neck", tube([(0, 0.006, 0.82), (0, -0.002, 0.88)], [0.033, 0.029]), STEEL[1], "head")
    b.add("thigh", tube([HIP, KN], [0.04, 0.03]), STEEL[1], "leg{s}", mirror=True); b.add("shin", tube([KN, AN], [0.028, 0.021]), STEEL[1], "leg{s}", mirror=True)


def add_torso(b, tree):
    M = lambda n, s, t, **kw: metal(b, n, s, t, "body", **kw)
    P = [(0.034, -0.05, 0.832), (0.092, -0.03, 0.824), (0.104, -0.036, 0.772), (0.09, -0.04, 0.724), (0.052, -0.062, 0.712), (0.04, -0.088, 0.788)]
    br = hull([p for x, y, z in P for p in ((x, y, z), (-x, y, z))] + [(0, -0.1, 0.79), (0, -0.082, 0.694), (0, -0.056, 0.835), (0.09, 0.0, 0.76), (-0.09, 0.0, 0.76)]); M("breast", br, WHITE)
    # the green of the throat, a point laid over the plate; the belly's plates; the green under each breast
    M("throat", hull([(0.05, -0.052, 0.842), (-0.05, -0.052, 0.842), (0.044, -0.075, 0.822), (-0.044, -0.075, 0.822), (0, -0.112, 0.778), (0, -0.09, 0.82), (0, -0.05, 0.8)]), GREEN)
    at = cast_on(tree, (0, -1, 0)); C = lambda n, O, t, l=0.005, s=0.012: M(n, cutout(at, O, l, s, 0.03), t)
    half = [(0, 0.735), (0.036, 0.728), (0.028, 0.68), (0.033, 0.64), (0.0, 0.594)]; C("belly", half + [(-x, z) for x, z in half[-2:0:-1]], GREEN, 0.008)
    C("bellyline", [(0.0025, 0.7), (0.0025, 0.6), (-0.0025, 0.6), (-0.0025, 0.7)], DEEP, 0.0095)
    M("backplate", hull([(0.09, 0.042, 0.83), (-0.09, 0.042, 0.83), (0.098, 0.05, 0.775), (-0.098, 0.05, 0.775), (0.05, 0.072, 0.8), (-0.05, 0.072, 0.8), (0.036, 0.056, 0.716), (-0.036, 0.056, 0.716), (0.06, 0.02, 0.76), (-0.06, 0.02, 0.76)]), WHITE)
    M("spine", hull([(0.022, 0.07, 0.832), (-0.022, 0.07, 0.832), (0.018, 0.084, 0.79), (-0.018, 0.084, 0.79), (0, 0.062, 0.7), (0, 0.04, 0.78)]), GREEN)
    # the collar, open at the front
    ring = lambda a, z, l: np.stack([(0.043 + 0.38 * (np.asarray(z) - 0.82) + np.asarray(l)) * 1.12 * np.sin(np.radians(np.asarray(a) * 1000)), 0.004 - (0.043 + 0.38 * (np.asarray(z) - 0.82) + np.asarray(l)) * np.cos(np.radians(np.asarray(a) * 1000)), np.asarray(z)], -1)
    A = np.arange(32, 329, 11.0); M("collar", hem(ring, A / 1000, 0.812, np.interp(np.abs(A - 180), [0, 90, 148], [0.892, 0.886, 0.848]), 0.004, 0.011), GREEN)
    # the hips: a white plate with a green stud either side, a band between them
    for s in (1, -1):
        c = np.array([0.075 * s, -0.052, 0.612]); d = unit(0.55 * s, -0.83, 0.1); M(f"hip{s}", lathe(c - d * 0.02, d, [(0, 0), (0.034, 0), (0.036, 0.018), (0.03, 0.026), (0, 0.026)], seg=20), WHITE); M(f"stud{s}", lathe(c, d, [(0, 0), (0.013, 0), (0.013, 0.01), (0, 0.01)], seg=14), GREEN)
        M(f"belt{s}", tube([(0.07 * s, -0.056, 0.63), (0.088 * s, -0.004, 0.652), (0.06 * s, 0.05, 0.655), (0.0, 0.066, 0.65)], [0.016, 0.017, 0.016, 0.016], seg=10, per=4), WHITE)


def cone(a, z, l):
    """The bell the skirt hangs on: thousandths of a degree from the front, a height, a lift."""
    a, z, l = np.radians(np.asarray(a, float) * 1000), np.asarray(z, float), np.asarray(l, float); h = np.clip(0.645 - z, 0, 1); r = 0.076 + 0.5 * h - 0.2 * h * h + l
    return np.stack([r * 1.14 * np.sin(a), 0.006 - r * np.cos(a), z], -1)


def add_skirt(b):
    for s in (1, -1):
        q = lambda P: [(s * a / 1000, z) for a, z in P]; M = lambda n, O, t, l, sk=0.011: metal(b, f"{n}{s}", cutout(cone, q(O), l, sk, 0.022), t, "body")
        M("rear", [(118, 0.65), (124, 0.5), (138, 0.4), (152, 0.342), (168, 0.41), (179, 0.52), (179, 0.65)], GREEN, 0.0)
        M("rearin", [(124, 0.648), (130, 0.5), (140, 0.43), (147, 0.475), (153, 0.42), (160, 0.475), (167, 0.455), (174, 0.54), (174, 0.648)], WHITE, 0.0045)
        M("side", [(47, 0.648), (44, 0.58), (57, 0.47), (75, 0.365), (92, 0.305), (108, 0.385), (120, 0.5), (124, 0.64)], GREEN, 0.012, 0.013)
        M("sidein", [(56, 0.644), (53, 0.58), (67, 0.48), (82, 0.41), (91, 0.4), (101, 0.45), (112, 0.54), (116, 0.636)], WHITE, 0.0165)
        M("sideoval", [(62, 0.634), (58, 0.6), (64, 0.55), (76, 0.505), (84, 0.49), (86, 0.54), (80, 0.6), (73, 0.636)], GREEN, 0.0205)


# ==== the legs =================================================================================================================
def add_legs(b):
    pair = lambda n, s, t: metal(b, n, s, t, "leg{s}", mirror=True); G = lambda P: [(a / 1000, v) for a, v in P]
    th = limb(HIP, KN + (0, 0, 0.03), 0.051, 0.037, 0.009); pair("cuisse", ring_shell(th, [(-0.06, -0.02), (0.0, -0.002), (0.3, 0), (0.7, 0), (0.94, 0), (1.0, -0.008)]), WHITE)
    pair("cuissein", cutout(th, G([(-75, 0.1), (-6, 0.12), (-2, 0.36), (-16, 0.6), (-34, 0.7), (-58, 0.55), (-80, 0.3)]), 0.0035, 0.01, 0.03), GREEN)
    pair("knee", ell(KN, (0.032, 0.032, 0.032), sub=3), STEEL); pair("kneebolt", lathe(KN + (0.026, 0, 0), unit(1, -0.25, 0), [(0, 0), (0.024, 0), (0.024, 0.012), (0.015, 0.016), (0.013, 0.012), (0, 0.012)], seg=18), STEEL)
    k = KN + (0.002, -0.032, 0); pair("kneecap", hull([k + p for p in ((0, -0.002, 0.072), (0.026, 0.006, 0.03), (-0.026, 0.006, 0.03), (0.029, 0.012, -0.016), (-0.029, 0.012, -0.016), (0, -0.022, 0.012), (0, -0.004, -0.058), (0.02, 0.024, 0.03), (-0.02, 0.024, 0.03), (0.02, 0.024, -0.02), (-0.02, 0.024, -0.02))]), WHITE)
    sh = limb(KN - (0, 0, 0.028), AN, 0.033, 0.026, 0.0145, (0.001, 0.011, 0)); pair("greave", ring_shell(sh, [(-0.02, -0.012), (0.03, 0), (0.3, 0.002), (0.6, 0), (0.92, 0), (0.99, -0.007)]), WHITE)
    pair("greavein", cutout(sh, G([(-64, 0.04), (64, 0.04), (52, 0.2), (22, 0.3), (8, 0.47), (-6, 0.47), (-22, 0.3), (-52, 0.2)]), 0.0045, 0.01, 0.026), GREEN)
    # the foot: a cuff over the instep, a long pointed toe with a green flash, a heel and the spur over it
    a = np.array([AN[0], AN[1], 0]); f = unit(0.16, -1, 0); x = np.array([-f[1], f[0], 0]); at = lambda u, v, z: a + x * u + f * v + np.array([0, 0, z])
    pair("ankle", ell(AN - (0, 0, 0.012), (0.024, 0.026, 0.024), sub=3), STEEL)
    pair("cuff", hull([at(u, v, z) for u, v, z in ((0.03, -0.018, 0.1), (-0.03, -0.018, 0.1), (0.031, 0.026, 0.088), (-0.031, 0.026, 0.088), (0.034, 0.05, 0.05), (-0.034, 0.05, 0.05), (0.03, -0.02, 0.055), (-0.03, -0.02, 0.055), (0, 0.054, 0.082), (0, 0.068, 0.046))]), WHITE)
    toe = hull([at(u, v, z) for u, v, z in ((0.029, 0.012, 0.056), (-0.029, 0.012, 0.056), (0.034, 0.05, 0.038), (-0.034, 0.05, 0.038), (0.033, 0.03, 0.004), (-0.033, 0.03, 0.004), (0.028, 0.085, 0.004), (-0.028, 0.085, 0.004), (0, 0.07, 0.05), (0, 0.152, 0.006), (0.012, 0.13, 0.004), (-0.012, 0.13, 0.004))]); pair("toe", toe, WHITE)
    T = tree_of(toe)
    for n, d, u0 in (("out", unit(0.9, -0.42, 0.15), 1), ("in", unit(-0.6, -0.8, 0.15), -1)):
        pair("flash" + n, cutout(cast_on(T, d, o=at(0.03 * u0, 0.04, 0.03)), [(-0.022 * u0, -0.02), (0.012 * u0, -0.022), (0.02 * u0, -0.008), (0.0, 0.016)], 0.003, 0.008, 0.02), GREEN)
    pair("heel", hull([at(u, v, z) for u, v, z in ((0.012, -0.02, 0.07), (-0.012, -0.02, 0.07), (0.013, 0.008, 0.07), (-0.013, 0.008, 0.07), (0.01, -0.022, 0.0), (-0.01, -0.022, 0.0), (0.01, -0.004, 0.0), (-0.01, -0.004, 0.0))]), STEEL)
    pair("spur", hull([at(u, v, z) for u, v, z in ((0.02, -0.022, 0.09), (-0.02, -0.022, 0.09), (0.018, -0.02, 0.045), (-0.018, -0.02, 0.045), (0, -0.045, 0.06), (0, -0.056, 0.145), (0, -0.005, 0.085))]), WHITE)


# ==== the arms =================================================================================================================
def add_arms(b):
    for s, E, W, bone in ((1, EL, WR, "armR"), (-1, ELL_, WRL, "armL")):
        M = lambda n, sh, t, bn=bone: metal(b, f"{n}{s}", sh, t, bn); S = SHO * (s, 1, 1)
        d = unit(0.42 * s, 0, 1); c = np.array([0.124 * s, 0.002, 0.812]); V, F = lathe(c, d, [(0, -0.026), (0.052, -0.03), (0.0615, -0.03), (0.0625, -0.012), (0.058, -0.0115), (0.057, 0.01), (0.047, 0.036), (0.028, 0.053), (0, 0.06)], seg=26)
        V = c + (V - c) * (1, 1.04, 1); C = sheen(V, F, WHITE); low = (V - c) @ d < -0.0117; C[low] = sheen(V, F, GREEN)[low]; b.add(f"pauldron{s}", (V, F), None, "body", tint=C, fuse=False, surface="metal")
        n = unit(0.1 * s, -1, 0); q = np.array([0.098 * s, -0.034, 0.806]); M("joint", lathe(q, n, [(0, 0), (0.027, 0), (0.027, 0.026), (0.018, 0.031), (0.015, 0.025), (0, 0.025)], seg=20), STEEL, "body")
        M("upper", tube([S - (0, 0, 0.02), S * 0.45 + E * 0.55, E], [0.029, 0.0265, 0.0235], seg=14), STEEL); M("elbow", ell(E, (0.029, 0.029, 0.029), sub=3), STEEL)
        f = limb(E + (W - E) * 0.1, W, 0.031, 0.026, 0.006); M("fore", ring_shell(f, [(-0.03, -0.01), (0.03, 0.001), (0.5, 0), (0.97, 0), (1.0, -0.006)], 22), WHITE)
        for i, (u, v) in enumerate(((0.02, 0.17), (0.86, 1.0))):
            M(f"band{i}", ring_shell(f, [(u, -0.004), (u + 0.01, 0.0045), (v - 0.01, 0.0045), (v, -0.004)], 22), GREEN)
    # the fists: the one closed on the lance, the other hanging
    for s, h, bone, u in ((-1, HAND, "armL", D), (1, WR + unit(0.1, -0.35, -1) * 0.036, "armR", unit(0.1, 0.9, -0.4))):
        metal(b, f"palm{s}", ell(h, (0.03, 0.032, 0.033), deform=boxy(2.6), sub=3), STEEL, bone); n = CAM if s < 0 else unit(0.3, -0.9, -0.3); n = unit(*(n - u * (n @ u))); w = np.cross(u, n)
        for i in range(4):
            p = h + u * (-0.0225 + 0.015 * i) + n * 0.026; metal(b, f"finger{s}{i}", tube([p - w * 0.02 * s - n * 0.006, p, p + w * 0.02 * s - n * 0.006], [0.0085, 0.0095, 0.0085], seg=8, per=2), STEEL, bone)


# ==== the lance and the third blade =============================================================================================
E_ = unit(0.8, 0.6, 0); D = unit(*(E_ * math.cos(math.radians(40)) + np.array([0, 0, 1.0]) * math.sin(math.radians(40)))); N = unit(0.6, -0.8, 0); X = np.cross(D, N)


def add_lance(b):
    M = lambda n, s, t: metal(b, n, s, t, "body"); LO, HI = -0.15, 0.37
    M("shaft", tube([HAND + D * LO, HAND + D * HI], [0.0125, 0.0125], seg=12, per=3), WHITE)
    for i, (t, sg) in enumerate(((LO, -1), (HI, 1))):
        o, d = HAND + D * t, D * sg; x = X
        for j in range(3):
            M(f"ferrule{i}{j}", lathe(o - d * (0.03 - 0.014 * j), d, [(0, 0), (0.019 + 0.002 * j, 0), (0.021 + 0.002 * j, 0.006), (0.018, 0.012), (0, 0.012)], seg=16), GREEN)
        P = lambda u, a, h: o + d * a + x * u + N * h
        M(f"guard{i}", hull([P(u, a, h) for h in (0.024, -0.024) for u, a in ((0.026, 0.012), (-0.026, 0.012), (0.04, 0.04), (-0.04, 0.04), (0.034, 0.075), (-0.034, 0.075), (0.012, 0.094), (-0.012, 0.094))]), WHITE)
        for h in (1, -1):
            M(f"eyegreen{i}{h}", slab([(0.018 * math.cos(q), 0.05 + 0.04 * math.sin(q)) for q in np.linspace(0, 6.283, 16, endpoint=False)], o + N * 0.026 * h, x, d, 0.008), GREEN)
            b.add(f"eyelit{i}{h}", slab([(0.009 * math.cos(q), 0.05 + 0.026 * math.sin(q)) for q in np.linspace(0, 6.283, 14, endpoint=False)], o + N * 0.03 * h, x, d, 0.006), MINT, "body", fuse=False, glow=GLOW, surface="skin")
        if sg < 0:                                                                                 # the two green barbs of the low guard
            for u in (1, -1):
                M(f"barb{u}", hull([P(u * p, a, h) for p, a, h in ((0.03, 0.07, 0.01), (0.03, 0.07, -0.01), (0.034, 0.03, 0.01), (0.034, 0.03, -0.01), (0.058, 0.028, 0.005), (0.058, 0.028, -0.005), (0.088, -0.045, 0))]), GREEN)
        r = o + d * 0.07; k = 1.0
        crystal(b, f"blade{i}", r, d, x, [([(0, 0.03), (0.035, 0.062), (0.12, 0.064), (0.165, 0.05), (0.3, 0.036), (0.4, 0.019), (0.462, 0.0)], MINT, 0.013, GLOW), ([(0.004, 0.022), (0.04, 0.05), (0.115, 0.052), (0.155, 0.039), (0.29, 0.026), (0.39, 0.011), (0.42, 0.0)], MINT2, 0.017, GLOW),
                                           ([(0.03, 0.022), (0.07, 0.036), (0.12, 0.035), (0.16, 0.024), (0.27, 0.014), (0.33, 0.0)], PINK, 0.021, PGLOW), ([(0.15, 0.0), (0.19, 0.0105), (0.27, 0.006), (0.31, 0.0)], PINKLT, 0.0245, PGLOW), ([(0.0, 0.022), (0.055, 0.0235), (0.135, 0.0)], TEAL, 0.025, GLOW)], "body")
    # the blade on the other forearm: its plate, and a crescent that runs from rose to green
    c = np.array([0.226, -0.01, 0.62]); x = unit(0.853, 0.522, 0); z = unit(0.1, 0.02, 1); m = lambda n, s, t: metal(b, n, s, t, "armR")
    m("wardplate", slab([(-0.03, 0.08), (0.012, 0.1), (0.03, 0.04), (0.032, -0.04), (0.012, -0.1), (-0.022, -0.075), (-0.034, 0.0)], c, x, z, 0.03), WHITE); m("wardgreen", slab([(-0.004, 0.09), (0.018, 0.1), (0.036, 0.03), (0.034, -0.05), (0.022, -0.08), (0.016, 0.0)], c, x, z, 0.036), GREEN)
    O = [(0.052, 0.24), (0.075, 0.15), (0.081, 0.05), (0.069, -0.05), (0.042, -0.13), (0.014, -0.18), (0.02, -0.1), (0.022, -0.01), (0.026, 0.09)]; V, F = slab(O, c + x * 0.004, x, z, 0.016); h = (V - c) @ z
    b.add("wardblade", (V, F), None, "armR", tint=ramp((h + 0.18) / 0.42, [(0, MINT), (0.4, MINT), (0.62, "#D8C4F0"), (0.8, PINK), (1, PINK)]), fuse=False, glow=GLOW, surface="skin")


def add_cape(b):
    def colour(t, u):
        q = np.clip(t + 0.13 * u + 0.03 * np.sin(9 * t + 3 * u), 0, 1); C = ramp(q, [(0, "#E58CE6"), (0.16, "#F0A8F0"), (0.28, "#A9EFC8"), (0.37, "#BDB2F0"), (0.5, "#F0B2F0"), (0.62, "#B4B4EE"), (0.74, "#96EDBA"), (1, "#8AF0B0")])
        e = smoothstep(0.86, 0.97, np.abs(u))[:, None]; return C * (1 - e) + srgb("#9A86CC") * e
    lit_sheet(b, "capeR", [(0.045, 0.07, 0.8), (0.1, 0.13, 0.735), (0.18, 0.19, 0.655), (0.27, 0.235, 0.57), (0.335, 0.265, 0.46), (0.35, 0.275, 0.35), (0.33, 0.27, 0.27)], [0.024, 0.065, 0.09, 0.09, 0.07, 0.038, 0.001], colour, "body", face=(0.42, -0.72, 0.55))
    lit_sheet(b, "capeL", [(-0.045, 0.07, 0.8), (-0.11, 0.105, 0.735), (-0.19, 0.12, 0.67), (-0.28, 0.115, 0.625), (-0.345, 0.1, 0.57), (-0.37, 0.09, 0.49), (-0.37, 0.085, 0.43)], [0.024, 0.055, 0.075, 0.075, 0.055, 0.03, 0.001], colour, "body", face=(0.42, -0.72, 0.55), seed=2.0)


# ==== the helm =================================================================================================================
K2 = 0.00196
hp = lambda Xp, Yp, x=0.0: np.array([x, (Xp - 700) * K2 - 0.004, 0.846 + (180 - Yp) * K2])
hz = lambda Yp: 0.846 + (180 - Yp) * K2


def add_helm(b):
    b.add("dome", ell(hp(697, 128), (0.07, 0.084, 0.076)), WHITE[1], "head"); b.add("face", tube([hp(690, 128), hp(677, 148), hp(673, 167)], [0.066, 0.058, 0.037], seg=22), WHITE[1], "head")
    b.paint(lambda P: 0.5 * smoothstep(0.02, 0.09, P[:, 1]), WHITE[0], on=["dome"])


def add_helmet(b, tree):
    M = lambda n, s, t: metal(b, n, s, t, "head"); at = cast_on(tree, (0, -1, 0)); w = lambda P: [(x * K2, hz(y)) for x, y in P] + [(-x * K2, hz(y)) for x, y in P[::-1] if x > 0]
    b.add("socket", cutout(at, w([(0, 140), (29, 127), (31, 139), (19, 152), (13.5, 174), (0, 177)]), 0.0036, 0.009, 0.012), "#3A0E34", "head", fuse=False, surface="metal")
    M("brow", cutout(cast_on(tree_of(ell(hp(692, 126), (0.0735, 0.0885, 0.083))), (0, -1, 0)), w([(0, 141), (14, 135.5), (31, 126.5), (34, 112), (18, 112), (0, 116)]), 0.007, 0.018, 0.018), WHITE)
    for s in (1, -1):                                                                              # the cheeks, a crisp edge to the dark
        M(f"cheek{s}", cutout(at, [(s * x * K2, hz(y)) for x, y in ((32.5, 137), (20.5, 152), (15, 176), (11, 183), (17, 181), (26, 164), (33, 150))], 0.0085, 0.014, 0.018), WHITE)
        sd = cast_on(tree, (s, 0, 0)); q = lambda P: [(s * (Xp - 700) * K2 - 0.004 * s, hz(Yp + 5)) for Xp, Yp in P]
        M(f"patch{s}", cutout(sd, q([(673, 112), (686, 99), (704, 93), (724, 97), (736, 108), (720, 113), (700, 110), (686, 115)]), 0.004, 0.012, 0.018), GREEN); M(f"nape{s}", cutout(sd, q([(714, 156), (736, 143), (739, 155), (728, 165), (716, 164)]), 0.004, 0.012, 0.018), GREEN)
        c = hp(701, 137, 0.062 * s); d = unit(s, 0.05, 0); M(f"earcup{s}", lathe(c, d, [(0, -0.02), (0.037, -0.02), (0.038, 0.012), (0.03, 0.02), (0, 0.02)], seg=24), WHITE); M(f"earin{s}", lathe(c, d, [(0, 0), (0.0235, 0), (0.0235, 0.024), (0, 0.026)], seg=20), GREEN)
        a, e = hp(709, 124, 0.078 * s), hp(757, 60, 0.118 * s); v = e - a; M(f"earfin{s}", lick([a - v * 0.12, a + v * 0.2, a + v * 0.6, e], [0.016, 0.021, 0.016, 0.0015], CAM, 0.55), WHITE)
    fr = cast_on(tree, unit(0, -0.86, 0.5), o=hp(660, 108)); M("jewel", cutout(fr, [(0, 0.052), (0.021, 0.012), (0.012, -0.014), (0, -0.036), (-0.012, -0.014), (-0.021, 0.012)], 0.0155, 0.026, 0.02), GREEN)
    # the crest: a fin that rises off the brow and leans back, a little to the front camera's side
    P = [hp(668, 104, 0.0), hp(690, 88, 0.004), hp(716, 72, 0.012), hp(742, 56, 0.026), hp(762, 44, 0.04)]; M("crest", lick(P, [0.026, 0.04, 0.034, 0.018, 0.0015], unit(0.86, -0.5, 0.0), 0.42), WHITE)


def visor(b, tree):
    at = cast_on(tree, (0, -1, 0)); w = lambda P: [(x * K2, hz(y)) for x, y in P] + [(-x * K2, hz(y)) for x, y in P[::-1] if x > 0]; both = lambda P: [[(s * x * K2, hz(y)) for x, y in P] for s in (1, -1)]
    def put(n, O, c, l, gl="#F060F0"):
        V, F = cutout(at, O, l, 0.005, 0.014); b.add(n, (V, F), None if callable(c) else c, "head", tint=c(V) if callable(c) else None, fuse=False, glow=gl, surface="skin")
    lit = lambda V: ramp(np.abs(V[:, 0]) / (26 * K2) * 0.6 + np.clip((hz(150) - V[:, 2]) / (26 * K2), 0, 1) * 0.75, [(0, "#FFD2FF"), (0.3, "#FF9CFA"), (0.7, "#F25CE8"), (1, "#C832B4")])
    def lay(state):
        if state == "Open":
            put("visor", w([(0, 142), (25, 130.5), (26.5, 137), (10, 149), (6.5, 160), (4, 171), (0, 173)]), lit, 0.0082)
        elif state == "Fierce":
            put("visor", w([(0, 148), (14, 141), (26.5, 132), (25, 138), (10, 149), (6.5, 160), (4, 171), (0, 173)]), lit, 0.0082)
        else:
            C = "#B0389E"
            for i, O in enumerate(both({"Shut": [(3, 148), (13, 147), (25, 138), (24, 143), (13, 151), (3, 152)], "Smile": [(4, 150), (12, 141), (18, 139), (26, 145), (24, 148), (17, 143.5), (12, 145.5), (6, 153)], "Squeeze": [(3, 146), (24, 134), (25, 138), (12, 145.5), (22, 149), (19, 153)]}[state])):
                put(f"slit{i}", O, C, 0.0082)
            put("stem", w([(0, 157), (3.4, 158), (2.2, 172), (0, 174)]), "#8A2A7C", 0.0082)
    states(b, lay)


def paladroid(src, out):
    k = Kit(src, coat="metal"); b = Bird(k)
    add_frame(b); add_helm(b); tree = b.skin(0.0068)
    add_torso(b, tree); add_skirt(b); add_legs(b); add_arms(b); add_lance(b); add_cape(b); add_helmet(b, tree)
    ob = b.build(voxel=0.0068, smooth=4, band=0.006, wband=0.03)
    ease(ob, {"armL": 0.1})                                               # the hand that holds the lance stays on it
    visor(b, tree); k.export(out)


if __name__ == "__main__":
    paladroid(*args())
