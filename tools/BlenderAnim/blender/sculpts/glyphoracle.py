# Glyphoracle (No. 2561 of our own, grown from Sigilyph) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/glyphoracle.py -- <the export's Glyphoracle.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/unova/2561-Glyphoracle.jpg): Sigilyph's painted totem grown into one tall
# dark case that narrows to a point, hanging in the air: a turquoise eye framed in gold and, over it, a second one, shut,
# its lashes down; three rows of burning glyphs round it and a column of them down its front; two pairs of wings of
# magenta, teal and violet feathers edged with gold; three dark arms in golden cuffs, as the drawing has them; and long
# ribbons with diamonds at their ends trailing under it.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, hull, lathe, srgb, unit, spline, loop, eye_look, outward, sibling, args

gl = sibling("glacirune")
Bird, ramp = gl.Bird, gl.ramp
cutout = sibling("totemsight").cutout
steady = sibling("tripluma").steady
rai = sibling("raitenko")
ux = sibling("uxinous")
cling = sibling("prismaria").cling
ease = sibling("aurelias").ease

CASE, DOME, SOCKET = "#1D1A31", "#37345A", "#121020"
GOLD, GOLDLT, GOLDDK, BURN = "#D6A23C", "#F2CC66", "#8E6424", "#FFD24F"
MAGENTA, TEAL, VIOLET, NIGHT = "#A8326C", "#2A8C84", "#61398A", "#211E38"
HAND, HANDDK, CYAN = "#4C4668", "#332F4C", "#3FE6D6"
FLAME = (0.9, 0.62, 0.15)

PX = 0.000733                                                              # the drawing's pixels, and its middle and foot
X = lambda x: (x - 555) * PX
H = lambda y: 0.108 + (980 - y) * PX
CZ = [0.262, 0.285, 0.33, 0.4, 0.47, 0.54, 0.6, 0.645, 0.685, 0.71, 0.724]
CR = [0.003, 0.0125, 0.031, 0.055, 0.074, 0.089, 0.097, 0.098, 0.085, 0.06, 0.034]
KY = 0.93


def radius(z):
    R = spline(np.stack([CZ, CR, np.zeros(len(CZ))], 1), per=6); return np.interp(z, R[:, 0], R[:, 1])


def add_case(b):
    for nm, bone, col, lo, hi in (("case", "body", CASE, 0.262, 0.585), ("dome", "head", DOME, 0.565, 0.724)):
        z = np.linspace(lo, hi, 26); m = 64; a = np.linspace(0, 2 * math.pi, m, endpoint=False); r = radius(z)
        V = np.array([(math.sin(t) * q, -math.cos(t) * q * KY, e) for e, q in zip(z, r) for t in a]); n = len(z)
        F = [[i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j] for i in range(n - 1) for j in range(m)] + [list(range(m))[::-1], [(n - 1) * m + j for j in range(m)]]
        b.add(nm, outward((V, F)), col, bone)
    # the dome's paler glaze ends in a dip under the eyes; the arms' shoulders
    b.k.paint(lambda P: 1.0 * (P[:, 2] < 0.5985 + 0.03 * np.minimum(np.abs(np.sin(np.arctan2(P[:, 0], -P[:, 1]))) , 1)), CASE, on=["dome"])


class Case:
    """Places on the case: u metres round it from the front toward +X (as at its widest), z height."""

    def __init__(self, tree):
        self.t = tree

    def __call__(self, u, z, lift):
        P = []
        for a, e, h in zip(np.ravel(u), np.ravel(z), np.ravel(lift)):
            q = a / 0.095; d = np.array([math.sin(q), -math.cos(q), 0.0]); o = np.array([0, 0, e]) + d * 0.4; g = self.t.ray_cast(Vector(o), Vector(-d))
            P.append(np.array(g[0]) + np.array(g[1]) * h if g[0] is not None else np.array([0, 0, e]) + d * h)
        return np.array(P)


def band(pts, w):
    """The outline of an even line through (u, z) points."""
    L = np.array(pts, float); T = np.gradient(L, axis=0); T /= np.maximum(np.linalg.norm(T, axis=1, keepdims=True), 1e-9); N = np.stack([-T[:, 1], T[:, 0]], 1); w = np.broadcast_to(w, (len(L),))[:, None]
    return np.vstack([L + N * w, (L - N * w)[::-1]])


def wire(b, name, at, pts, r, col=GOLD, lift=0.0015, bone="body", closed=False, per=4):
    """A golden wire laid on the case."""
    L = spline([(*p, 0) for p in pts], per=per, closed=closed)[:, :2]; P = at(L[:, 0], L[:, 1], np.full(len(L), lift)); r = np.interp(np.linspace(0, 1, len(P)), np.linspace(0, 1, np.size(r)), np.atleast_1d(r)) if np.size(r) > 1 else r
    b.add(name, loop(P, r, seg=7, per=1) if closed else outward(tube(P, np.broadcast_to(r, (len(P),)), seg=7, per=1)), col, bone, fuse=False, surface="metal")


SIGNS = [[[(-0.4, 0.9), (0.4, 0.9)], [(-0.4, 0.0), (0.4, 0.0)], [(-0.4, -0.9), (0.4, -0.9)]], [[(-0.4, -1), (-0.4, 1), (0.4, 1), (0.4, -1)]], [[(0, -1), (0, 0.1)], [(-0.4, 0.55), (0, 1), (0.4, 0.55), (0, 0.1), (-0.4, 0.55)]],
         [[(-0.4, 1), (0.4, 0.4), (-0.4, -0.2), (0.4, -1)]], [[(0, -1), (0, 1)], [(-0.45, 0.3), (0.45, 0.3)], [(-0.45, -0.45), (0.45, -0.45)]], [[(-0.45, 1), (0.05, -1), (0.45, 1)]], [[(0.4, 1), (-0.4, 1), (-0.4, 0), (0.4, 0), (0.4, -1), (-0.4, -1)]],
         [[(-0.4, -1), (-0.4, 1)], [(-0.4, 1), (0.4, 0.55), (-0.4, 0.0)], [(-0.1, 0.0), (0.4, -1)]]]


def sign(b, name, at, c, size, i, bone, slope=0.0):
    for j, S in enumerate(SIGNS[i % len(SIGNS)]):
        L = np.array([(c[0] + u * size, c[1] + v * size + u * size * slope) for u, v in S])
        L = np.concatenate([p + (q - p) * np.linspace(0, 1, 2, endpoint=False)[:, None] for p, q in zip(L, L[1:])] + [L[-1:]])
        P = at(L[:, 0], L[:, 1], np.full(len(L), 0.0012)); b.add(f"{name}_{j}", outward(tube(P, [size * 0.2] * len(P), seg=5, per=1)), BURN, bone, fuse=False, glow=FLAME)


rise = lambda u: 0.036 * np.sin(np.minimum(np.abs(np.asarray(u, float)) / 0.095, math.pi / 2)) ** 1.5             # the rows climb toward the sides


def add_glyphs(b, at):
    full = 0.095 * math.pi; U = np.linspace(-full, full, 49)[:-1]
    for i, z in enumerate((0.5505, 0.5185, 0.4865)):
        g = 0.012 if i == 2 else 0
        if g:
            for s in (1, -1):
                wire(b, f"line{i}{s}", at, [(s * u, z + rise(u)) for u in np.linspace(0.017, full, 26)], 0.0021, GOLDDK, bone="body", per=1)
        else:
            wire(b, f"line{i}", at, [(u, z + rise(u)) for u in U], 0.0021, GOLDDK, closed=True, per=1)
        z += 0.0158; n = 11
        for j in range(n):
            u = -full + 2 * full * (j + 0.5 * (i % 2 == 0)) / n
            e = 0.002; slope = float((rise(abs(u) + e) - rise(abs(u) - e)) / (2 * e)) * np.sign(u) if abs(u) > 0.004 else 0.0
            sign(b, f"glyph{i}{j}", at, (u, z + float(rise(u))), 0.0092, j * 3 + i * 5, "body", slope)
    # the column down the front between two golden lines that close in a point
    for s in (1, -1):
        wire(b, f"pillar{s}", at, [(s * 0.017, 0.487), (s * 0.018, 0.45), (s * 0.02, 0.4), (s * 0.024, 0.365), (s * 0.045, 0.352)], 0.0028, per=3)
        for i, (u, L) in enumerate(((0.05, 0.064),)):
            z = 0.478 + float(rise(u)); P = [(s * (u + 0.0032 * (-1) ** j), z - L * j / 6) for j in range(7)]; Q = at([p[0] for p in P], [p[1] for p in P], [0.0012] * 7)
            b.add(f"hang{s}{i}", outward(tube(Q, [0.0017] * 7, seg=5, per=1)), BURN, "body", fuse=False, glow=FLAME)
            r = 0.0068; c = (s * u, z - L - r); b.add(f"drop{s}{i}", cutout(at, [(c[0] - r * 0.75, c[1]), (c[0], c[1] - r * 1.3), (c[0] + r * 0.75, c[1]), (c[0], c[1] + r * 1.1)], 0.0028, 0.006, 0.02), BURN, "body", fuse=False, glow=FLAME)
    for i in range(4):
        sign(b, f"column{i}", at, (0.0, 0.466 - 0.033 * i), 0.0095, 2 + i * 3, "body")
    # the hem behind, above the ribbons
    wire(b, "hem", at, [(u, 0.352 + 0.05 * math.cos((u / 0.095 - math.pi) / 1.0) * (1 if abs(u / 0.095) > 1.5 else 0) ) for u in np.linspace(0.16, 2 * full - 0.16, 15)], 0.0028, per=2)


def eyelet(at, c, w, h, n=28, up=1.0, dn=1.0):
    """An almond on the case, corner to corner."""
    x = np.linspace(-1, 1, n // 2); y = (1 - np.abs(x) ** 1.7) ** 1.0
    return [(c[0] + u * w, c[1] + v * h * up) for u, v in zip(x, y)], [(c[0] + u * w, c[1] - v * h * dn) for u, v in zip(x, y)]


EYEC, EW, EHH = np.array([0.0, 0.6185]), 0.054, 0.0275


def spikes(b, name, at, P, r, bone="head", col=GOLD):
    """Short golden points standing off a wire: (foot, tip) on the case."""
    for i, (p, q, w) in enumerate(P):
        d = np.array(q) - p; L = np.array([p, p + d * 0.5, q]); K = at(L[:, 0], L[:, 1], np.array([0.001, 0.0022, 0.0018])); b.add(f"{name}{i}", outward(tube(K, [w, w * 0.62, 0.0006], seg=6, per=2)), col, bone, fuse=False, surface="metal")


def add_eyes(b, at):
    # the open eye's frame: thick gold, a curl at each corner, lashes above and one long point beneath
    up, dn = eyelet(at, EYEC, EW * 1.04, EHH * 1.07)
    wire(b, "frame", at, up + dn[::-1][1:-1], 0.0046, GOLDLT, closed=True, bone="head", per=1)
    c = EYEC
    for s in (1, -1):
        wire(b, f"corner{s}", at, [(c[0] + s * 0.052, c[1]), (c[0] + s * 0.066, c[1] - 0.003), (c[0] + s * 0.076, c[1] + 0.004), (c[0] + s * 0.074, c[1] + 0.013), (c[0] + s * 0.067, c[1] + 0.012)], [0.0045, 0.0044, 0.0038, 0.003, 0.002], GOLD, bone="head", per=3)
    spikes(b, "lash", at, [((s * 0.021, c[1] + 0.0245), (s * 0.029, c[1] + 0.0405), 0.0042) for s in (1, -1)] + [((s * 0.037, c[1] + 0.017), (s * 0.05, c[1] + 0.03), 0.0038) for s in (1, -1)] + [((s * 0.04, c[1] - 0.014), (s * 0.05, c[1] - 0.0225), 0.0034) for s in (1, -1)]
           + [((0.0, c[1] + 0.027), (0.0, c[1] + 0.045), 0.0056), ((0.0, c[1] - 0.027), (0.0, c[1] - 0.05), 0.0062)], 0.004, col=GOLDLT)
    # the second eye, shut: a brow line, a heavy lower lid from which the lashes hang
    q = np.array([0.0, 0.6845])
    lid = [(u * 0.05, q[1] - 0.0125 * (1 - abs(u) ** 1.8)) for u in np.linspace(-1, 1, 13)]
    b.add("lid", cutout(at, [(u * 0.046, q[1] + 0.0105 * (1 - abs(u) ** 1.8)) for u in np.linspace(-1, 1, 11)] + lid[1:-1][::-1], 0.0026, 0.008, 0.014), "#4D4977", "head", fuse=False)
    wire(b, "lidlow", at, lid, [0.003, 0.0044, 0.005, 0.0044, 0.003], GOLDLT, bone="head", per=2)
    wire(b, "lidtop", at, [(u * 0.044, q[1] + 0.0125 * (1 - abs(u) ** 1.8)) for u in np.linspace(-1, 1, 11)], [0.0015, 0.0032, 0.0015], GOLD, bone="head", per=2)
    for s in (1, -1):
        wire(b, f"lidend{s}", at, [(s * 0.049, q[1]), (s * 0.06, q[1] - 0.003), (s * 0.068, q[1] + 0.003), (s * 0.066, q[1] + 0.01)], [0.0042, 0.004, 0.0034, 0.002], GOLD, bone="head", per=3)
    spikes(b, "tear", at, [((u, q[1] - 0.0125 * (1 - abs(u / 0.05) ** 1.8)), (u * 1.28, q[1] - 0.0275 + 0.17 * abs(u)), 0.0034) for u in (-0.036, -0.0215, 0.0215, 0.036)] + [((u, q[1] - 0.012), (u * 1.2, q[1] - 0.027), 0.0034) for u in (-0.0085, 0.0085)], 0.003)
    # the great arch over both, and the panels at the sides of the dome with their signs
    wire(b, "arch", at, [(-0.083, 0.63), (-0.087, 0.65), (-0.085, 0.674), (-0.075, 0.694), (-0.05, 0.7075), (0.0, 0.7115), (0.05, 0.7075), (0.075, 0.694), (0.085, 0.674), (0.087, 0.65), (0.083, 0.63)], [0.005] + [0.0036] * 9 + [0.005], GOLD, bone="head", per=3)
    for s in (1, -1):
        wire(b, f"panel{s}", at, [(s * 0.1, 0.645), (s * 0.13, 0.637), (s * 0.17, 0.637), (s * 0.2, 0.65), (s * 0.206, 0.675), (s * 0.19, 0.697)], 0.0034, GOLD, bone="head", per=4)
        wire(b, f"rung{s}", at, [(s * 0.092, 0.678), (s * 0.13, 0.673), (s * 0.17, 0.674), (s * 0.204, 0.68)], 0.0028, GOLD, bone="head", per=4)
        for i, u in enumerate((0.115, 0.147, 0.179)):
            sign(b, f"side{s}{i}", at, (s * u, 0.656), 0.0092, 1 + 2 * i, "head")


# ==== the wings ==============================================================================================================
def feather(b, name, plane, p, q, half, bow, fill, bone, t, tip=True, s=1):
    """
    A flat feather in the wing's own plane from p to q (the drawing's pixels), bowed aside by bow of its length: golden
    edges on both its faces, its fill in bands ((place, colour)...), its end gold with a violet eye.
    """
    p, q = np.array(p, float), np.array(q, float); d = q - p; L = np.linalg.norm(d); d /= L; n = np.array([-d[1], d[0]])
    cuts = [0.0] + [c for c, _ in fill[1:]] + ([0.74, 0.8, 0.9] if tip else [0.86]); S = sorted(set(np.round(np.concatenate([np.linspace(0, 1, 11)] + [[c - 0.004, c + 0.004] for c in cuts if 0 < c < 1]), 4)))
    U = (-1.0, -0.76, -0.75, -0.45, 0.0, 0.45, 0.75, 0.76, 1.0) if tip else (-1.0, -0.66, -0.65, 0.0, 0.65, 0.66, 1.0); K = len(U); V, C = [], []
    gold, golddk = srgb(GOLD), srgb(GOLDLT)
    for side in (1, -1):
        for a in S:
            w = half * np.interp(a, [0, 0.12, 0.45, 0.75, 0.9, 1.0], [0.45, 0.72, 0.95, 1.0, 0.7, 0.03]) if tip else half * np.interp(a, [0, 0.25, 0.6, 0.85, 1.0], [0.7, 0.95, 1.0, 0.72, 0.05])
            c = p + d * L * a + n * L * bow * math.sin(math.pi * a * 0.5) ** 2
            col = srgb([k for z, k in fill if a >= z - 1e-6][-1])
            for u in U:
                e = c + n * w * u; ridge = t * (1.0 if abs(u) < 0.9 else 0.55)
                V.append(plane(e[0], e[1], side * ridge)); inner = abs(u) < 0.755 if tip else abs(u) < 0.655
                if tip and a > 0.744:
                    k = srgb(VIOLET) * 0.85 if (abs(u) < 0.5 and a > 0.79 and a < 0.905) else gold if a < 0.88 else golddk
                elif not tip and a > 0.856:
                    k = gold
                else:
                    k = col * (1.12 if u < 0 else 0.9) if inner else gold
                C.append(np.clip(k, 0, 1))
    m = len(S); o = m * K; F = []
    for i in range(m - 1):
        for j in range(K - 1):
            r = i * K + j; F += [[r, r + 1, r + K + 1, r + K], [o + r, o + r + K, o + r + K + 1, o + r + 1]]
        r = i * K; F += [[r, r + K, o + r + K, o + r], [r + K - 1, o + r + K - 1, o + r + 2 * K - 1, r + 2 * K - 1]]
    e = (m - 1) * K; F += [[j, o + j, o + j + 1, j + 1] for j in range(K - 1)] + [[e + j, e + j + 1, o + e + j + 1, o + e + j] for j in range(K - 1)]
    b.add(name, outward((np.array(V), F)), None, bone, tint=np.array(C), fuse=False, surface="leaf")


def add_wings(b):
    M, T, W = MAGENTA, TEAL, VIOLET
    for s, a in ((1, "R"), (-1, "L")):
        ex = unit(0.945, 0.327, 0); nrm = np.array([ex[1], -ex[0], 0]); bone = "wing" + a; f = np.array([s, 1, 1])
        def plane(x, y, l, o=np.array([0.0, 0.052, 0.0])):
            u = (x - 555) * PX; return (o + ex * u + nrm * l + np.array([0, 0, H(y)])) * f
        F = lambda n, *r, **kw: feather(b, n + a, plane, *r[:4], r[4], bone, r[5], **kw)
        # the upper wing: four long feathers, the shorter ones under them, two rows of coverts, the dark arm
        for i, (p, q, h, w, c) in enumerate((((735, 296), (962, 34), 23, -0.1, (T, M)), ((735, 312), (970, 126), 23, -0.09, (M, T)), ((730, 328), (936, 232), 21, -0.075, (T, W)), ((722, 344), (892, 302), 19, -0.06, (W, M)),
                                             ((712, 356), (852, 350), 17, -0.05, (M, T)), ((700, 366), (812, 390), 15.5, -0.04, (T, W)), ((688, 374), (772, 416), 14.5, 0.0, (W, M)), ((674, 378), (733, 432), 13.5, 0.0, (M, T)), ((658, 380), (696, 436), 13, 0.0, (T, W)), ((642, 380), (662, 428), 12, 0.0, (W, M)))):
            F(f"high{i}", p, q, h, w, ((0, c[0]), (0.42, c[1])), 0.0044 + 0.0016 * (i % 3))
        for i, (p, q, h, c) in enumerate((((742, 262), (850, 160), 17, T), ((738, 285), (842, 205), 17, M), ((730, 304), (822, 252), 16, T), ((720, 320), (795, 296), 15, M), ((708, 334), (768, 334), 14, W), ((694, 344), (740, 364), 13, T), ((678, 352), (712, 384), 12, M), ((662, 356), (684, 396), 11.5, W), ((646, 358), (656, 398), 11, T))):
            F(f"mid{i}", p, q, h, -0.03, ((0, c),), 0.0092 + 0.0013 * (i % 2), tip=False)
        for i, (p, q, h, c) in enumerate((((752, 238), (806, 184), 14, M), ((746, 262), (800, 220), 14, W), ((738, 284), (786, 256), 13.5, M), ((726, 304), (764, 292), 12.5, T), ((710, 318), (740, 322), 11.5, M), ((692, 328), (714, 346), 11, W), ((672, 334), (686, 358), 10.5, M))):
            F(f"low{i}", p, q, h, 0.0, ((0, c),), 0.0122 + 0.0012 * (i % 2), tip=False)
        # the lower wing
        for i, (p, q, h, w, c) in enumerate((((738, 505), (992, 636), 20, 0.07, (T, M)), ((730, 512), (932, 652), 20, 0.06, (M, T)), ((718, 516), (864, 658), 18, 0.05, (W, M)), ((704, 516), (810, 636), 16, 0.04, (T, W)), ((690, 512), (762, 612), 14.5, 0.03, (M, T)), ((674, 508), (724, 594), 13.5, 0.0, (W, M)), ((658, 504), (690, 576), 12.5, 0.0, (T, W)), ((642, 498), (660, 560), 11.5, 0.0, (M, T)))):
            F(f"under{i}", p, q, h, w, ((0, c[0]), (0.42, c[1])), 0.0044 + 0.0016 * (i % 3))
        for i, (p, q, h, c) in enumerate((((752, 500), (846, 556), 15, M), ((742, 504), (812, 570), 15, T), ((726, 506), (776, 570), 14, W), ((708, 504), (742, 560), 13, M), ((690, 500), (714, 548), 12, T), ((672, 494), (688, 538), 11, M), ((654, 488), (664, 528), 10.5, W))):
            F(f"undermid{i}", p, q, h, 0.0, ((0, c),), 0.0092 + 0.0013 * (i % 2), tip=False)
        # the dark arms with their hooks and golden seams
        def arm(n, O, seam, w):
            P = spline([(*q, 0) for q in O], per=3, closed=True)[:, :2]
            V, G = cutout(lambda u, v, l: np.array([plane(x * 100, y * 100, h) for x, y, h in zip(np.ravel(u), np.ravel(v), np.ravel(l))]), P / 100, 0.0148, sunk=0.0296, fine=0.5)
            b.add(n + a, (V, G), NIGHT, bone, fuse=False, surface="leaf")
            for g in (1, -1):
                L = np.array([plane(x, y, g * 0.0138) for x, y in spline([(*q, 0) for q in seam], per=4)[:, :2]]); b.add(f"{n}seam{a}{g}", outward(tube(L, np.interp(np.linspace(0, 1, len(L)), [0, 0.5, 1], w), seg=7, per=1)), GOLD, bone, fuse=False, surface="metal")
        arm("arm", [(628, 372), (612, 345), (690, 318), (742, 292), (757, 262), (744, 236), (716, 226), (752, 214), (790, 190), (826, 152), (806, 196), (780, 240), (766, 284), (738, 318), (694, 344)], [(632, 366), (690, 342), (736, 316), (764, 282), (780, 238), (806, 196), (834, 146)], [0.0036, 0.0042, 0.0012])
        arm("lowarm", [(620, 492), (612, 462), (664, 468), (718, 480), (748, 472), (756, 448), (776, 478), (815, 497), (858, 530), (818, 518), (776, 506), (720, 508), (664, 500)], [(624, 488), (668, 499), (720, 507), (776, 505), (818, 517), (862, 533)], [0.0032, 0.0038, 0.0012])


# ==== the arms ===============================================================================================================
def add_arm(b, tag, pts, d, palm, spread=1.0):
    """A thin dark arm, a cuff worked in gold, and a jointed hand half closed."""
    P = [np.array(p, float) for p in pts]; S, E, C, W = P; d = unit(*d); palm = np.array(palm, float); palm = unit(*(palm - d * (palm @ d))); x = np.cross(d, palm)
    b.add("limb" + tag, outward(tube([S, (S + E) / 2, E, C], [0.021, 0.0165, 0.0165, 0.0135], seg=12, per=4)), NIGHT, "body", fuse=False, surface="skin")
    ax = unit(*(W - C)); L = float(np.linalg.norm(W - C)); prof = [(0, 0), (0.0205, 0.0), (0.0222, 0.004), (0.0205, 0.008), (0.0185, 0.0085), (0.0175, L * 0.5), (0.0182, L - 0.009), (0.0212, L - 0.008), (0.0225, L - 0.004), (0.02, L), (0, L)]; seg = 20
    V, F = lathe(C, ax, prof, seg=seg); cs = [GOLD, GOLD, GOLDLT, GOLD, HAND, HAND, HAND, GOLD, GOLDLT, GOLD, HANDDK]
    b.add("cuff" + tag, (V, F), None, "body", tint=np.vstack([srgb(cs[0])[None]] + [np.tile(srgb(c), (seg, 1)) for c in cs[1:-1]] + [srgb(cs[-1])[None]]), fuse=False, surface="metal")
    s, u = np.cross(ax, (0, 0, 1.0)), None; s /= np.linalg.norm(s); u = np.cross(s, ax)
    for i in range(3):                                                            # a golden diamond on each side of the cuff that is seen
        q = 2 * math.pi * i / 3 + math.pi; o = s * math.cos(q) + u * math.sin(q); t = np.cross(ax, o); c = C + ax * L * 0.52 + o * 0.0182
        b.add(f"cuffgem{tag}{i}", loop([c + ax * 0.0095, c + t * 0.0068, c - ax * 0.0095, c - t * 0.0068], 0.0018, seg=5, per=1), GOLD, "body", fuse=False, surface="metal")
    c = W + d * 0.014
    b.add("palm" + tag, hull([c + d * a * 0.0165 + x * q * 0.0165 * (1.05 if a > 0 else 0.75) + palm * h * 0.0085 for a in (-1, 1) for q in (-1, 1) for h in (-1, 1)] + [c + d * 0.021]), HAND, "body", fuse=False, surface="shell")
    for i, g in enumerate((-1, 0, 1)):
        p = c + d * 0.0155 + x * g * 0.0128; e = unit(*(d + x * g * 0.3 * spread)); K = [p]
        for j, (q, m) in enumerate(((0.25, 0.021), (1.15, 0.0175), (2.05, 0.0165))):
            K.append(K[-1] + (e * math.cos(q) + palm * math.sin(q)) * m)
        for j in range(3):
            t = unit(*(K[j + 1] - K[j])); y = unit(*np.cross(t, x + 1e-3)); z = np.cross(t, y); r0, r1 = (0.0076, 0.0074, 0.0064)[j], (0.0068, 0.006, 0.0014)[j]
            b.add(f"finger{tag}{i}{j}", hull([K[j] - t * 0.002 + (y * math.cos(w) + z * math.sin(w)) * r0 for w in np.arange(6) * math.pi / 3] + [K[j + 1] + (y * math.cos(w) + z * math.sin(w)) * r1 for w in np.arange(6) * math.pi / 3], merge=1), (HAND, HAND, HANDDK)[j], "body", fuse=False, surface="shell")
    p = c - d * 0.004 + x * 0.015; q = p + x * 0.0145 + d * 0.0105 + palm * 0.0065; e = q + d * 0.0125 + palm * 0.0115 - x * 0.002
    b.add("thumb" + tag, outward(tube([p, q, e], [0.0072, 0.0068, 0.0018], seg=6, per=1)), HAND, "body", fuse=False, surface="shell")


# ==== the ribbons ============================================================================================================
def diamond(b, name, c, d, L, w, col=VIOLET, face=(0.35, -0.93, 0.1)):
    ux.stone(b, name, c, d, face, L, w, "tail", tones=("#8258B0", col, "#472A68", "#321D4C"), depth=0.28)
    for p in b.k.parts:
        if p["name"] == name:
            p["glow"] = None


def add_ribbons(b):
    R = lambda n, P, w, st, tw=None, th=0.0085: ux.streamer(b, n, P, w, [th] * len(w), st, "tail", twist=tw, n=40, rim=None, dark=0.6)
    teal, dusk = [(0, "#2C3A5E"), (0.35, "#2B6470"), (1, TEAL)], [(0, "#3C2D66"), (0.5, VIOLET), (1, "#6F45A0")]
    for n, P, w, st, tw, col in (("long", [(-0.02, 0.012, 0.39), (-0.066, 0.02, 0.32), (-0.095, 0.02, 0.255), (-0.088, 0.012, 0.19), (-0.062, 0.002, 0.15)], (0.02, 0.029, 0.033, 0.033, 0.026), teal, (0, 10, 5, -10, 0), GOLD),
                                 ("trail", [(-0.025, 0.02, 0.39), (-0.085, 0.045, 0.345), (-0.15, 0.06, 0.305), (-0.195, 0.062, 0.265), (-0.212, 0.058, 0.232)], (0.018, 0.024, 0.025, 0.027, 0.02), dusk, (0, 15, 25, 10, 0), GOLD),
                                 ("mid", [(0.0, 0.035, 0.38), (-0.035, 0.06, 0.31), (-0.08, 0.075, 0.262), (-0.13, 0.08, 0.244)], (0.018, 0.023, 0.024, 0.018), [(0, "#2C2850"), (1, "#3A4A78")], (0, 10, 10, 0), GOLD),
                                 ("right", [(0.018, 0.015, 0.385), (0.04, 0.022, 0.315), (0.045, 0.024, 0.25), (0.022, 0.014, 0.2), (-0.01, 0.0, 0.178)], (0.018, 0.026, 0.027, 0.025, 0.018), teal, (0, 0, 15, 20, 10), GOLD),
                                 ("back", [(0.025, 0.03, 0.39), (0.07, 0.06, 0.33), (0.115, 0.085, 0.28), (0.15, 0.1, 0.225)], (0.018, 0.024, 0.026, 0.02), dusk, (0, 10, 10, 0), GOLD)):
        L, T, A, B = R(n, P, w, st, tw); e = L[-1]; d = T[-1]
        for g in (1, -1):                                                         # a golden thread that waves along the ribbon
            i = np.arange(14, 39, 2); wd = np.interp(i / 39, np.linspace(0, 1, len(w)), w); K = L[i] + A[i] * (np.sin(i * 0.55) * wd * 0.26)[:, None] + B[i] * g * 0.0046; b.add(f"{n}thread{g}", outward(tube(K, [0.0019] * len(K), seg=5, per=1)), GOLD, "tail", fuse=False, surface="metal")
        b.add(n + "clasp", hull([e + A[-1] * x * w[-1] * 0.5 + d * y + B[-1] * z * 0.0068 for x in (-1, 1) for y in (-0.004, 0.005) for z in (-1, 1)]), GOLD, "tail", fuse=False, surface="metal")
        diamond(b, n + "gem", e + d * 0.0255, d, 0.05, 0.032)
    # two plain ribbons hanging straight, each with a bead and a drop
    for i, (x, z) in enumerate(((-0.04, 0.262), (0.034, 0.268))):
        P = [(x * 0.75, -0.022, 0.395), (x, -0.036, 0.34), (x * 1.02, -0.036, z)]; R(f"plain{i}", P, (0.014, 0.024, 0.021), dusk); c = np.array([x * 1.02, -0.036, z])
        ux.stone(b, f"bead{i}", c - (0, 0, 0.007), (0, 0, -1), (0.35, -0.93, 0.1), 0.021, 0.019, "tail", tones=(GOLDLT, GOLD, GOLD, GOLDDK), depth=0.3)
        for p in b.k.parts[-1:]:
            p["glow"] = None
        diamond(b, f"dropgem{i}", c - (0, 0, 0.037), (0, 0, -1), 0.042, 0.021)
    b.add("under", ell((0, 0, 0.246), (0.0075,) * 3, sub=2), GOLD, "body", fuse=False, surface="metal"); diamond(b, "undergem", np.array([0, 0, 0.212]), (0, 0, -1), 0.058, 0.023)


# ==== the open eye ===========================================================================================================
def eye_colour(u, v):
    x, y = u * EW, v * EHH; r = np.hypot(x, y); C = np.tile(srgb(SOCKET), (len(u), 1)); C[r < 0.0262] = srgb(GOLDLT); C[r < 0.0208] = srgb(CYAN); C[(x / 0.0062) ** 2 + (y / 0.0145) ** 2 < 1] = srgb("#0E3A48")
    return C


def scowl(u):
    return 0.16 + 0.62 * np.abs(u)


def iris(b, state):
    """The iris gives its own light: a loose glass over the patch, cut by the lids where the eye is fierce."""
    if state not in ("Open", "Fierce"):
        return
    P, F, _ = b.k.surfaces[b.k.name]; at = Case(BVHTree.FromPolygons(P.tolist(), F)); n = 36; th = np.linspace(0, 2 * math.pi, n, endpoint=False); G = [(0.0, 0.0)]
    for r in (0.007, 0.0135, 0.0206, 0.021, 0.0258):
        x, y = r * np.cos(th), r * np.sin(th)
        y = np.minimum(np.maximum(y, -EHH * 0.9), EHH * (scowl(x / EW) if state == "Fierce" else 0.9)); G += list(zip(x, y))
    G = np.array(G); m = len(G); V = np.vstack([at(G[:, 0] + EYEC[0], G[:, 1] + EYEC[1], np.full(m, l)) for l in (0.0062, 0.0032)]); q = lambda i, j: 1 + i * n + j % n; F = []
    for j in range(n):
        F += [[0, q(0, j), q(0, j + 1)], [m, m + q(0, j + 1), m + q(0, j)], [q(4, j), m + q(4, j), m + q(4, j + 1), q(4, j + 1)]]
        for i in range(4):
            F += [[q(i, j), q(i + 1, j), q(i + 1, j + 1), q(i, j + 1)], [m + q(i, j), m + q(i, j + 1), m + q(i + 1, j + 1), m + q(i + 1, j)]]
    x, y = G[:, 0], G[:, 1]; r = np.concatenate([[0], np.repeat([0.007, 0.0135, 0.0206, 0.021, 0.0258], n)]); C = np.where((r > 0.0207)[:, None], srgb(GOLDLT), srgb(CYAN) * 1.0); C[(r < 0.0207) & (y > 0.0095)] = srgb("#A6FFF0")
    b.add("iris", outward((V, F)), None, "head", tint=np.vstack([C, C]), fuse=False, glow=(0.2, 0.9, 0.8))
    O = [(0.0048 * math.cos(t), min(0.0145 * math.sin(t), EHH * scowl(0) - 0.001 if state == "Fierce" else 1)) for t in np.linspace(0, 2 * math.pi, 16, endpoint=False)]
    b.add("slit", cutout(lambda u, v, l: at(u + EYEC[0], v + EYEC[1], l), O, 0.0078, 0.003, 0.03), "#0B2B38", "head", fuse=False)


def glyphoracle(src, out):
    k = Kit(src, coat="skin"); b = Bird(k)
    add_case(b); at = Case(b.skin(0.0062, 3))
    add_glyphs(b, at); add_eyes(b, at); worn = [p["name"] for p in k.parts if not p["fuse"]]
    add_wings(b)
    add_arm(b, "A", [(-0.066, -0.01, 0.475), (-0.092, -0.035, 0.425), (-0.072, -0.082, 0.4), (-0.044, -0.108, 0.386)], (0.85, -0.35, -0.12), (0.2, 0.6, -0.75))
    add_arm(b, "B", [(0.062, -0.01, 0.465), (0.076, -0.04, 0.422), (0.098, -0.08, 0.4), (0.12, -0.104, 0.378)], (0.8, -0.5, -0.35), (-0.2, 0.2, -0.95))
    add_arm(b, "C", [(0.078, -0.01, 0.515), (0.102, -0.03, 0.487), (0.128, -0.062, 0.481), (0.158, -0.082, 0.488)], (0.86, -0.42, 0.28), (0.25, -0.1, -0.95))
    add_ribbons(b)
    parts = [p for p in k.parts if not p["fuse"]]
    b.build(voxel=0.0062, smooth=3, band=0.004, wband=0.12)
    cling(b, k.ob, parts, tuple(sorted(set(worn))))
    ease(k.ob, {"wing": 0.5, "tail": 0.5})
    p = Case(BVHTree.FromPolygons(k.surfaces[k.name][0].tolist(), k.surfaces[k.name][1]))([0.0], [EYEC[1]], [0.0])[0]; n = unit(0, -1, 0); p = steady(k, p, n, reach=0.0022)
    x = np.linspace(-1, 1, 41); O = lambda th: 1.0 / max(1e-6, (abs(math.cos(th)) ** 1.15 + abs(math.sin(th)) ** 1.15) ** (1 / 1.15))
    lid, ink = srgb("#4D4977"), srgb(GOLDLT)
    def lay(state):
        def look(u, v):
            if state in ("Open", "Fierce"):
                C = eye_colour(u, v)
                if state == "Fierce":
                    C[v > scowl(u)] = lid; C[np.abs(v - scowl(u)) < 0.07] = ink
                return C
            return eye_look(state, eye_colour, lid, ink, line=0.15)(u, v)
        k.decal(p, n, (EW, EHH), look, eps=0.0026, outline=O, rings=26, segs=88); iris(b, state)
    rai.states(b, lay)
    k.export(out)


if __name__ == "__main__":
    glyphoracle(*args())
