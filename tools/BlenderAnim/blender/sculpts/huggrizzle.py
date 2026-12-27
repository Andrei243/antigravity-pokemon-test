# Huggrizzle (No. 2760 of our own, grown from Bewear) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/huggrizzle.py -- <the export's Huggrizzle.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/alola/2760-Huggrizzle.jpg) and its three views: Bewear's two colours
# turned about: a mountain of a pink bear standing on two short legs, a cream oval on its belly, bowed arms whose paws,
# as broad as its head and with grey claws, hang clear of the ground; and its black gone into what a player must see
# first, a hood of black fur with the scowling face deep in it and a cape that falls from it over the shoulders in
# points and down the back to the ground.
# `tier` (a fall of fur or feathers over any surface, its hem drawn into uneven locks, each ridged) is the cape's and the
# hood's one shape, and the other scripts of its lot take it through sibling("huggrizzle").
# Joints: body (0, 0, 0.403), arm (0.154, 0, 0.56), head (0, -0.022, 0.605), ear (0.066, -0.022, 0.728), leg (0.088, 0, 0.224).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, srgb, unit, spline, smoothstep, inside, outward, boxy, sibling, args

gl = sibling("glacirune")
Bird, ramp = gl.Bird, gl.ramp
lick = sibling("kirinine").lick
cutout = sibling("totemsight").cutout
caster = sibling("cerberhound").caster
so, ex = sibling("somnarna"), sibling("excavabbit")
tips = sibling("remedino").tips

PINK, PINKL, PINKD, PINKE = "#EA88A4", "#F09CB4", "#CC6C89", "#C2627F"
FUR, FURL, FURD = "#2B2927", "#403D39", "#191817"
CREAM, CREAMD, NOSE, PAD, CLAW, INK = "#E3DACC", "#CFC5B8", "#5F5049", "#A06670", ("#6E5A58", "#9A8480", "#C4B3AC"), "#2A1518"


def tier(b, name, S, teeth, s0, s1, bone, tones, deep=0.3, bump=0.012, thick=0.016, rise=0.0, per=8, nv=9, seed=0, closed=False,
         jitter=0.25, sway=0.35, sharp=1.35, surface="fur", tilt=1, mix=0.35, mirror=False):
    """
    A fall of fur over a surface: S(u, s) gives its places (arrays) for u across in 0..1 and s down it; the fall runs from
    s0(u) to s1(u) and its hem is drawn into teeth locks unlike one another, bitten back by up to deep of the way between
    them; each lock is ridged by bump along its middle and leans by sway of its width; rise lifts the hem off what lies
    under it. tones: the furrow's, the fur's and the lit one, a share mix of the locks in the lit one. closed: u goes right
    round. tilt: -1 turns the outer side over, 0 lets it be the one that looks away from the fall's own middle.
    """
    rs = np.random.RandomState(seed); n = teeth * per + (0 if closed else 1); U = np.arange(n) / (teeth * per); t = np.linspace(0, 1, nv)
    e = np.arange(teeth + 1) / teeth; e[1:-1] += rs.uniform(-jitter, jitter, teeth - 1) / teeth * 0.9
    j = np.minimum((U * teeth).astype(int), teeth - 1); f = U * teeth - j; at = e[j] + (e[j + 1] - e[j]) * f
    peak = 0.5 + rs.uniform(-0.16, 0.16, teeth); q = np.where(f < peak[j], f / peak[j], (1 - f) / (1 - peak[j]))
    long = 1 - deep * 0.45 * rs.rand(teeth); lean = rs.uniform(-1, 1, teeth) * sway / teeth; light = rs.rand(teeth) < mix
    L = (1 - deep) + (long[j] - (1 - deep)) * q ** sharp                                      # how far down each column goes
    ridge = np.sin(np.clip(q, 0, 1) * math.pi / 2) ** 0.8
    uu = at[:, None] + lean[j][:, None] * (t[None] ** 2) * ridge[:, None]; a, z = s0(at), s1(at)
    ss = a[:, None] + (z - a)[:, None] * t[None] * L[:, None]
    f_ = lambda u, s: S(u, s)
    P = f_(uu, ss); h = 1e-3; du = f_(uu + h, ss) - f_(uu - h, ss); ds = f_(uu, ss + h) - f_(uu, ss - h); N = np.cross(du, ds); N /= np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-9); N = N * (tilt or (1 if ((P - P.reshape(-1, 3).mean(0)) * N).sum() > 0 else -1))
    up = bump * (ridge[:, None] * (0.35 + 0.65 * t[None])) + rise * t[None]; T = P + N * up[..., None]; g = thick * (1 - 0.72 * t[None] ** 3); B = T - N * (g * np.ones_like(up))[..., None]
    k = np.clip(0.12 + 0.75 * ridge[:, None] * (0.45 + 0.55 * t[None]) + 0.13 * light[j][:, None], 0, 1); stops = [(0, tones[0]), (0.5, tones[1]), (1, tones[2])]
    C = ramp(k.ravel(), stops); C = C + (srgb(tones[2]) - C) * (0.4 * light[j][:, None] * ridge[:, None] * np.ones_like(up)).ravel()[:, None]
    V = np.vstack([T.reshape(-1, 3), B.reshape(-1, 3)]); m = n * nv; i_ = lambda x, y: (x % n) * nv + y; F = []
    for x in range(n if closed else n - 1):
        for y in range(nv - 1):
            F += [[i_(x, y), i_(x + 1, y), i_(x + 1, y + 1), i_(x, y + 1)], [m + i_(x, y + 1), m + i_(x + 1, y + 1), m + i_(x + 1, y), m + i_(x, y)]]
        F += [[i_(x, nv - 1), i_(x + 1, nv - 1), m + i_(x + 1, nv - 1), m + i_(x, nv - 1)], [i_(x + 1, 0), i_(x, 0), m + i_(x, 0), m + i_(x + 1, 0)]]
    if not closed:
        for y in range(nv - 1):
            F += [[i_(0, y), i_(0, y + 1), m + i_(0, y + 1), m + i_(0, y)], [i_(n - 1, y + 1), i_(n - 1, y), m + i_(n - 1, y), m + i_(n - 1, y + 1)]]
    b.add(name, outward((V, F)), None, bone, tint=np.vstack([C, C * 0.6]), fuse=False, surface=surface, mirror=mirror)


# ==== the body =================================================================================================================
def add_body(b):
    b.add("belly", ell((0, -0.022, 0.335), (0.158, 0.14, 0.15), deform=boxy(2.15)), PINK, "body")
    b.add("chest", ell((0, -0.012, 0.485), (0.152, 0.118, 0.12)), PINK, "body")
    b.add("back", ell((0, 0.05, 0.47), (0.145, 0.11, 0.15)), PINK, "body")
    b.add("rump", ell((0, 0.05, 0.27), (0.14, 0.11, 0.1)), PINK, "body")
    b.add("neck", tube([(0, 0.02, 0.55), (0, -0.02, 0.64)], [0.1, 0.09]), PINK, "head")
    b.add("tail", ell((0.02, 0.176, 0.235), (0.032, 0.03, 0.036)), PINK, "body")
    # short legs set wide, bent, on broad feet
    b.add("thigh", ell((0.104, -0.006, 0.2), (0.082, 0.094, 0.1)), PINK, "leg{s}", mirror=True)
    b.add("shin", tube([(0.112, -0.014, 0.15), (0.12, -0.004, 0.085), (0.12, 0.0, 0.07)], [0.077, 0.07, 0.066]), PINK, "leg{s}", mirror=True)
    b.add("foot", ell((0.124, -0.042, 0.034), (0.068, 0.098, 0.034), deform=boxy(2.4)), PINK, "leg{s}", mirror=True)
    for i, (x, y) in enumerate(((-0.044, -0.118), (0.0, -0.132), (0.044, -0.118))):
        b.add(f"toe{i}", ell((0.126 + x, y, 0.03), (0.0245, 0.03, 0.027), sub=3), PINK, "leg{s}", mirror=True)
        p = np.array([0.126 + x, y - 0.018, 0.036]); d = unit(x * 2, -1, -0.12)
        V, F = lick([p, p + d * 0.02 + (0, 0, 0.002), p + d * 0.036 - (0, 0, 0.006), p + d * 0.05 - (0, 0, 0.018)], [0.0135, 0.0145, 0.01, 0.0015], (1, 0, 0), 0.95)
        b.add(f"toeclaw{i}", (V, F), None, "leg{s}", tint=ex.lit(V, F, CLAW), fuse=False, mirror=True, surface="shell")
    b.paint(lambda P: 0.6 * inside(np.abs(np.abs(P[:, 0]) - 0.072) - 0.024, 0.012) * inside(np.abs(P[:, 2] - 0.18) - 0.05, 0.02) * (P[:, 1] < -0.05) * inside(np.abs(np.abs(P[:, 0]) - 0.05 - 0.35 * (0.23 - P[:, 2])) - 0.006, 0.008), PINKD, on=["belly", "thigh"])


# ==== the head: the face deep in a hood of fur =======================================================================================
H = np.array([0, -0.058, 0.7]); HR = np.array([0.102, 0.1, 0.1]); MZ = np.array([0, -0.146, 0.668])
HC, HOOD = np.array([0, -0.022, 0.694]), np.array([0.136, 0.134, 0.124])


def add_head(b):
    b.add("skull", ell(H, HR), PINK, "head")
    b.add("jowl", ell(H + (0, -0.026, -0.046), (0.082, 0.07, 0.05)), PINK, "head")
    b.add("muzzle", ell(MZ, (0.056, 0.052, 0.043), deform=lambda V: V * np.stack([1 - 0.18 * np.clip(-V[:, 1], 0, 1), np.ones(len(V)), 1 - 0.12 * np.clip(-V[:, 1], 0, 1)], 1)), CREAM, "head")
    b.add("bridge", tube([H + (0, -0.086, 0.012), MZ + (0, -0.03, 0.03)], [0.018, 0.028]), CREAM, "head")
    b.paint(lambda P: inside(np.abs(P[:, 0]) - np.interp(P[:, 2], [0.69, 0.725, 0.74], [0.06, 0.012, -0.01]), 0.004) * inside(0.692 - P[:, 2], 0.004) * (P[:, 1] < -0.1), CREAM, on=["bridge", "skull", "muzzle"])
    b.paint(lambda P: inside(0.735 - P[:, 2], 0.004) * (P[:, 1] < -0.08), PINK, on=["bridge", "skull", "brow"])
    b.add("brow", tube([H + (0.014, -0.096, 0.03), H + (0.046, -0.088, 0.05), H + (0.066, -0.07, 0.05)], [0.012, 0.0145, 0.009]), PINK, "head", mirror=True)
    # ears: round, cupped, out of the hood's upper corners
    for s in (1, -1):
        n = unit(0.35 * s, -1, 0.12); x = unit(*np.cross((0, 0, 1.0), n)); y = np.cross(n, x); c = np.array([0.1 * s, -0.045, 0.786]); r = 0.043; bone = "earR" if s > 0 else "earL"
        g = [(1.0, 0.0), (1.0, 0.012), (0.84, 0.0165), (0.7, 0.006), (0.45, -0.004), (0.0, -0.007)]; a = np.linspace(0, 2 * math.pi, 26, endpoint=False)
        R = np.array([[c + x * math.cos(q) * r * k + y * math.sin(q) * r * k * 1.02 + n * h for q in a] for k, h in [(0.02, -0.022), (0.75, -0.02)] + g]); V, F = ex.solid(R)
        t = np.array([0, 0, 0, 0, 0.1, 1, 1, 1]).repeat(26); b.add(f"ear{s}", (V, F), None, bone, tint=ramp(np.append(t, [0, 1]), [(0, PINK), (1, PINKD)]), fuse=False)


def hood_at(u, s, big=1.0):
    """Places on the hood: u once round the face's middle line from its top toward +X, s in degrees from the way it looks."""
    u, s = np.broadcast_arrays(np.asarray(u, float), np.asarray(s, float)); a, e = 2 * math.pi * u, np.radians(s); f = unit(0, -1, -0.06); y = unit(0, -0.06, 1); y = y - f * (y @ f); x = np.array([1.0, 0, 0])
    d = f * np.cos(e)[..., None] + (x * np.sin(a)[..., None] + y * np.cos(a)[..., None]) * np.sin(e)[..., None]
    w = np.radians(48) * smoothstep(75, 170, s); d = np.stack([d[..., 0], d[..., 1] * np.cos(w) + d[..., 2] * np.sin(w), d[..., 2] * np.cos(w) - d[..., 1] * np.sin(w)], -1)      # its whorl lies on the nape, under the collar
    R = HOOD * big; P = d / np.sqrt(((d / R) ** 2).sum(-1, keepdims=True))
    P = P * np.where(P[..., 2:3] > 0, 1 + 0.1 * np.clip(P[..., 2:3] / R[2], 0, 1) ** 2 * np.clip(-P[..., 1:2] / R[1] + 0.6, 0, 1), 1)      # a peak over the brow
    down = np.clip(-P[..., 2] / R[2], 0, 1); P[..., 1] += 0.012 * down; P[..., 2] -= 0.03 * down ** 2
    return P + HC


OPEN = lambda u: np.interp(u, [0, 0.07, 0.15, 0.25, 0.36, 0.45, 0.5, 0.55, 0.64, 0.75, 0.85, 0.93, 1], [36, 41, 47, 48, 47, 48, 53, 48, 47, 48, 47, 41, 36])


def add_hood(b):
    dark = (FURD, FUR, FURL)
    # the lining and the rim round the face, then two falls of locks swept back over the head
    n, rows = 56, [(0, -0.016), (0, 0.002), (3, 0.012), (9, 0.015), (30, 0.004), (80, 0.0), (112, 0.0), (125, 0.0)]; U = np.arange(n) / n
    rows[-1] = (None, 0.0); at_ = lambda a: OPEN(U) + a if a is not None else 178 + 0 * U
    G = np.array([hood_at(U, at_(a)) + (lambda P: (P - HC) / np.linalg.norm(P - HC, axis=1, keepdims=True) * h)(hood_at(U, at_(a))) for a, h in rows]); V, F = ex.solid(np.vstack([G, (G[::-1] - HC) * 0.86 + HC]))
    V = V[:-2]; F = [f for f in F if max(f) < len(V)]; m = len(rows) * 2; F += [[(m - 1) * n + j, (m - 1) * n + (j + 1) % n, (j + 1) % n, j] for j in range(n)]
    b.add("hood", outward((V, F)), FUR, "head", fuse=False)
    tier(b, "hoodback", hood_at, 9, lambda u: 78 + 0 * u, lambda u: 168 + 0 * u, "head", dark, deep=0.3, bump=0.012, rise=0.0, seed=3, closed=True, per=8, nv=7, thick=0.02)
    tier(b, "hoodrim", hood_at, 12, lambda u: OPEN(u) + 6, lambda u: OPEN(u) + 58 + 0 * u, "head", dark, deep=0.36, bump=0.009, rise=0.01, seed=8, closed=True, per=8, nv=7, thick=0.02)
    # its two sides meet under the chin in a point that lies on the breast
    for i, (P, R) in enumerate((([(0.07, -0.13, 0.606), (0.044, -0.156, 0.575), (0.016, -0.166, 0.558), (-0.004, -0.16, 0.536)], [0.036, 0.04, 0.032, 0.002]), ([(-0.07, -0.13, 0.606), (-0.046, -0.152, 0.578), (-0.02, -0.162, 0.562), (0.0, -0.156, 0.542)], [0.036, 0.04, 0.032, 0.002]),
                                ([(0.105, -0.09, 0.62), (0.082, -0.13, 0.58), (0.056, -0.15, 0.556), (0.034, -0.15, 0.534)], [0.034, 0.038, 0.03, 0.002]), ([(-0.105, -0.09, 0.62), (-0.082, -0.13, 0.58), (-0.056, -0.15, 0.556), (-0.038, -0.148, 0.536)], [0.034, 0.038, 0.03, 0.002]))):
        b.add(f"throat{i}", lick(P, R, (0, -1, 0.3), 0.62), FURL if i == 0 else FUR, "head", fuse=False)
    # the lock that stands off the crown's front
    for i, (x, l, c) in enumerate(((0.0, 0.05, FURL), (0.03, 0.042, FUR), (-0.028, 0.04, FUR))):
        p = np.array([x, -0.075, 0.808]); b.add(f"crown{i}", lick([p + (0, -0.02, -0.016), p + (0, 0.004, 0.0), p + (x * 0.2, 0.026, 0.008), p + (x * 0.4, l, 0.004)], [0.018, 0.02, 0.014, 0.0015], (0, 0, 1), 0.7), c, "head", fuse=False)


def add_face(b, tree):
    at = caster(tree, lambda u, v: (np.array([u, -0.5, v]), np.array([0, 1.0, 0])))
    b.add("nose", ell((0, -0.2, 0.688), (0.027, 0.018, 0.0185), deform=lambda V: V * np.stack([1 + 0.32 * V[:, 2], np.ones(len(V)), np.ones(len(V))], 1), sub=3), NOSE, "head", fuse=False, surface="skin")
    b.add("noselight", ell((0.004, -0.212, 0.7), (0.011, 0.006, 0.004), sub=2), "#9A8A82", "head", fuse=False, surface="skin")
    b.add("mouth", cutout(at, so.stroke([(-0.036, 0.638), (-0.018, 0.649), (0, 0.652), (0.018, 0.649), (0.036, 0.638)], 0.0068), 0.003, 0.008, 0.008), INK, "head", fuse=False)
    b.add("mouthline", cutout(at, so.stroke([(0, 0.676), (0.0005, 0.664), (0, 0.651)], 0.005), 0.003, 0.008, 0.008), INK, "head", fuse=False)


# ==== the cape =====================================================================================================================
CZ = [0.0, 0.06, 0.18, 0.3, 0.42, 0.5, 0.56, 0.61, 0.65, 0.69]
CX = [0.365, 0.342, 0.318, 0.298, 0.288, 0.274, 0.236, 0.176, 0.118, 0.05]
CF = [0.2, 0.2, 0.2, 0.19, 0.176, 0.168, 0.158, 0.138, 0.1, 0.04]
CB = [0.262, 0.236, 0.232, 0.24, 0.244, 0.236, 0.214, 0.182, 0.14, 0.07]


def cape_at(u, z, lift=0.0):
    """Places on the cape: u from 0 (straight ahead) by +X and the back round to 1, z its height."""
    a, z = np.broadcast_arrays(np.asarray(u, float), np.asarray(z, float)); q = 2 * math.pi * a; ry = np.where(np.cos(q) > 0, np.interp(z, CZ, CF), np.interp(z, CZ, CB))
    r = ((np.abs(np.sin(q)) / np.interp(z, CZ, CX)) ** 2.25 + (np.abs(np.cos(q)) / ry) ** 2.25) ** (-1 / 2.25) + lift
    return np.stack([r * np.sin(q), 0.0 - r * np.cos(q), z], -1)


def hem(u, table):
    a = np.abs(np.where(u > 0.5, 1 - u, u)) * 360; return np.interp(a, *table)


def add_cape(b):
    dark = (FURD, FUR, FURL); g = lambda lo, hi: (lambda u, s: cape_at(lo + (hi - lo) * u, s))
    # the long fall down the back, behind the arms, to the ground
    lo, hi = 98 / 360, 262 / 360; w = lambda u: lo + (hi - lo) * u
    tier(b, "fall", g(lo, hi), 9, lambda u: 0.56 + 0 * u, lambda u: hem(w(u), ([90, 110, 180], [0.0, 0.012, 0.012])), "body", dark, deep=0.11, bump=0.012, thick=0.03, seed=5, per=10, nv=13, sway=0.3, mix=0.2, sharp=1.0)
    # two falls over it, and the mantle over the shoulders, open before the breast
    tier(b, "row2", g(lo + 0.005, hi - 0.005), 7, lambda u: 0.6 + 0 * u, lambda u: hem(w(u), ([98, 120, 150, 180], [0.335, 0.3, 0.245, 0.2])), "body", dark, deep=0.27, bump=0.014, rise=0.012, thick=0.028, seed=11, per=11, nv=9, sway=0.7, jitter=0.4)
    lo2, hi2 = 14 / 360, 346 / 360; w2 = lambda u: lo2 + (hi2 - lo2) * u
    tier(b, "mantle", g(lo2, hi2), 15, lambda u: hem(w2(u), ([14, 60, 100], [0.606, 0.63, 0.655])), lambda u: hem(w2(u), ([14, 30, 50, 75, 100, 130, 160, 180], [0.56, 0.522, 0.468, 0.415, 0.385, 0.39, 0.36, 0.335])), "body", dark, deep=0.25, bump=0.013, rise=0.018, thick=0.026, seed=2, per=11, nv=10, sway=0.8, jitter=0.4)
    tier(b, "collar", g(lo2, hi2), 11, lambda u: hem(w2(u), ([14, 50, 100], [0.605, 0.645, 0.688])), lambda u: hem(w2(u), ([14, 30, 60, 90, 130, 180], [0.58, 0.566, 0.53, 0.51, 0.505, 0.5])), "body", dark, deep=0.36, bump=0.013, rise=0.03, thick=0.024, seed=9, per=11, nv=8, mix=0.45, sway=0.8, jitter=0.4)


def add_breast(b, tree):
    """The fur of its breast in points, the crease of each side of it, and the cream oval on its belly."""
    at = caster(tree, lambda u, v: (np.array([u * 1.6, -0.55, v]), unit(-u * 1.45, 1, 0)))
    # broad flat locks, their roots under the mantle, that come to a point over the middle of the breast
    for i, (u0, u1, tip, r, h) in enumerate(((0.09, 0.1, 0.476, 0.031, 0.0), (-0.09, -0.1, 0.476, 0.031, 0.0), (0.05, 0.058, 0.436, 0.035, 0.004), (-0.05, -0.058, 0.436, 0.035, 0.004), (0.0, 0.0, 0.392, 0.041, 0.008))):
        z = np.array([0.585, 0.585 + (tip - 0.585) * 0.45, 0.585 + (tip - 0.585) * 0.78, tip]); x = np.array([u0, u0 * 0.7 + u1 * 0.3, u1, u1 * 0.86])
        b.add(f"breast{i}", lick(at(x, z, np.array([0.0, 0.004, 0.008, 0.011]) + h), [r, r * 1.05, r * 0.74, 0.0015], unit(x[1] * 3, -1, 0.1), 0.4), PINK, "body", fuse=False, surface="fur")
    b.add("oval", cutout(at, so.oval(0.07, 0.076, (0.0, 0.285), n=34, p=2.1), 0.004, 0.01, 0.018), CREAM, "body", fuse=False)


# ==== the arms ======================================================================================================================
# they bow out from under the mantle and the paws hang beside the knees, well off the ground and clear of the legs
AS, AE, AF, AW = (0.17, -0.004, 0.522), (0.252, 0.004, 0.415), (0.291, -0.014, 0.33), (0.286, -0.036, 0.252)
PAW = np.array([0.055, 0.022, 0.07])


def add_arms(b):
    b.add("delt", ell((0.17, 0.0, 0.52), (0.078, 0.084, 0.08)), PINK, "arm{s}", mirror=True)
    b.add("arm", tube([AS, AE, AF, AW], [0.074, 0.079, 0.084, 0.069], seg=22), PINK, "arm{s}", mirror=True)
    b.add("palm", ell(np.array([0.226, -0.076, 0.13]) + PAW, (0.052, 0.066, 0.064)), PINK, "arm{s}", mirror=True)
    for i, (x, y, z, d, r) in enumerate(((0.204, -0.138, 0.108, (-0.12, -0.35, -1), 0.0265), (0.226, -0.104, 0.082, (-0.06, -0.24, -1), 0.028), (0.24, -0.056, 0.08, (-0.03, -0.1, -1), 0.028), (0.24, -0.012, 0.094, (0.0, 0.05, -1), 0.0255), (0.176, -0.104, 0.146, (-0.55, -0.5, -0.9), 0.025))):
        p = np.array([x, y, z]) + PAW; d = unit(*d); e = p + d * 0.03
        b.add(f"finger{i}", tube([p - d * 0.03, p, e], [r, r * 1.04, r * 0.92], seg=14), PINK, "arm{s}", mirror=True)
        way = np.array([-0.35, -0.2, 0]); V, F = lick([e - d * 0.004, e + d * 0.024, e + d * 0.042 + way * 0.018, e + d * 0.052 + way * 0.05], [0.0145, 0.0155, 0.0105, 0.0015], (0, 1, 0), 0.95)
        b.add(f"claw{i}", (V, F), None, "arm{s}", tint=ex.lit(V, F, CLAW), fuse=False, mirror=True, surface="shell")
    b.paint(lambda P: 0.45 * smoothstep(0.125, 0.105, P[:, 2] - PAW[2]) * sum(inside(np.abs(P[:, 1] - PAW[1] - y) - 0.004, 0.006) for y in (-0.122, -0.08, -0.034)), PINKE, on=["finger", "palm"])


def ease_cape(b, ob, parts):
    """The mantle over the shoulders goes a little with the arms, so that a raised arm lifts it and does not cut it."""
    def fn(Q):
        x, y, z = np.abs(Q[:, 0]), Q[:, 1], Q[:, 2]; w = 0.5 * smoothstep(0.1, 0.24, x) * smoothstep(0.17, 0.02, y) * smoothstep(0.66, 0.5, z)
        return {"arm{s}": w, "body": 1 - w}
    sibling("nimbolga").reweigh(b, ob, parts, ("mantle", "collar"), fn)


SCOWL = [(-0.98, -0.3), (-0.55, 0.05), (0.05, 0.38), (0.6, 0.6), (0.96, 0.5), (1.0, -0.05), (0.68, -0.7), (0.05, -0.95), (-0.62, -0.84)]


def huggrizzle(src, out):
    k = Kit(src, coat="fur"); b = Bird(k)
    add_body(b); trunk = b.skin(0.0078)
    add_head(b); tree = b.skin(0.0078)
    add_face(b, tree); add_hood(b); add_cape(b); add_breast(b, trunk)
    parts = list(k.parts)
    ob = b.build(voxel=0.0078, smooth=4, band=0.006, wband=0.04)
    ease_cape(b, ob, parts)
    ex.eyes_of(b, tree, H + (0.0475, -0.089, 0.013), (0.42, -0.9, 0.06), (0.0268, 0.0225), SCOWL,
               [(None, "#F7EFEA", None), (so.oval(0.46, 0.66, (-0.1, -0.1), n=16), "#4A2F2A", None), (so.oval(0.24, 0.36, (-0.1, -0.1), n=12), "#170C0C", None), (so.oval(0.14, 0.17, (0.06, 0.08), n=10), "#FFFFFF", None)], INK,
               brow=(0.02, 0.6), line=0.3, fine=0.008, rim=1.2, lashes=([(-1.25, -0.36), (-0.55, 0.12), (0.05, 0.47), (0.62, 0.74), (1.15, 0.8)], 0.0085))
    add_arms(b); arm = b.skin(0.0078)
    P = []
    for p, n, d, l in (((0.36, 0.03, 0.43), (1, 0.5, 0), (0.3, 0.3, -1), 0.07), ((0.4, 0.04, 0.35), (1, 0.6, 0), (0.12, 0.3, -1), 0.075), ((0.4, 0.05, 0.29), (0.7, 0.9, 0), (-0.05, 0.3, -1), 0.065)):
        q = arm.find_nearest(Vector(p)); P.append((np.array(q[0]), np.array(q[1]), d, l))
    n0 = len(k.parts); tips(b, "armfur", P, PINK, "armR", w=0.032, off=0.24)
    tips(b, "armfurL", [(p * (-1, 1, 1), n * (-1, 1, 1), np.array(d) * (-1, 1, 1), l) for p, n, d, l in P], PINK, "armL", w=0.032, off=0.24)
    b.build(voxel=0.0078, smooth=4, band=0.006, wband=0.03, name="arms")
    k.export(out)


if __name__ == "__main__":
    huggrizzle(*args())
