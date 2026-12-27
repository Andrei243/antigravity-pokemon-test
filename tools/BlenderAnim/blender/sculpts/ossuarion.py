# Ossuarion (No. 2442 of our own) sculpted again from nothing on the skeleton and clips of the game's own export of it
# (sculptkit.py):
#   blender --background --factory-startup --python sculpts/ossuarion.py -- <the export's Ossuarion.glb> <out.glb>
# From its drawing and its three views: a cairn of two great keystones, cracked, mossed, cut with spirals and hung with old
# chain, and what they held coming out of it: a narrow throat of light over the stones that widens to a whirlwind of spirits
# as broad as half its height again. The whirlwind is one surface (storm): broad torn sheets of smoke wound round and up
# over a dark heart, each with a pale lip that stands over the gap above it; faces look out of the sheets on every side. What
# is torn from its edge streams off in thin licks, laid out in the drawing's own pixels (at) on the plane both of the game's
# cameras look at. One face, the largest, is the one whose eyes open and shut; the others keep theirs.
# Bones: root and body (0, 0, 0.48) alone; all of it hangs on the body.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, hull, loop, srgb, smoothstep, unit, spline, outward, sibling, args

g = sibling("glacirune"); Bird, ramp = g.Bird, g.ramp
Skin = sibling("raitenko").Skin
boar = sibling("boarcane"); scrollwork, curl = boar.scrollwork, boar.curl
cutout = sibling("totemsight").cutout
lick = sibling("kirinine").lick
lay_eyes = sibling("pincerex").lay_eyes

LIP, PALE, MID, LOW, DUSK, HEART, HEART2 = "#9CEBB2", "#7ACB95", "#5C9A78", "#44705A", "#38504A", "#322839", "#261D2E"
LIGHT, LIGHT2, FOOT = "#62EE92", "#86FBAE", "#86EFA5"
ROCK, MOSS, MOSSLT = ("#525D52", "#3C463F", "#262D2A"), "#434D23", "#5C682B"
CARVED, IRON, IRONLT, HOLLOW = "#191E1C", "#3A4038", "#5C6656", "#1B2B26"
QX, QZ = 0.00138, 0.00155
E, N = np.array([0.853, 0.522, 0]), np.array([0.522, -0.853, 0])


def at(X, Y, s=0.0):
    """A place of the drawing, s metres nearer the viewer than the middle of the whirlwind."""
    return (X - 395) * QX * E + s * N + np.array([0, 0, (728 - Y) * QZ])


# ==== the whirlwind =========================================================================================================================
WIDE = 1.2                                                                # a wide funnel: the wisps stand as much further out as it does
OUT = spline([(0.1, 0.44, 0), (0.092, 0.5, 0), (0.122, 0.555, 0), (0.2, 0.61, 0), (0.302, 0.664, 0), (0.39, 0.735, 0), (0.438, 0.815, 0), (0.43, 0.89, 0), (0.372, 0.96, 0), (0.278, 1.01, 0), (0.16, 1.038, 0), (0.055, 1.049, 0), (0.002, 1.05, 0)], n=200)[:, :2]
RUN = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(OUT, axis=0), axis=1))]); LONG = float(RUN[-1])
NOR = np.gradient(OUT, axis=0); NOR = np.stack([NOR[:, 1], -NOR[:, 0]], 1); NOR /= np.linalg.norm(NOR, axis=1, keepdims=True)
DEEP = 0.86
_s = np.linspace(0, LONG, 400); _r = np.interp(_s, RUN, OUT[:, 0]); _z = np.interp(_s, RUN, OUT[:, 1])
_slope = np.radians(np.interp(_z, [0.45, 0.56, 0.66, 0.8, 0.93, 1.02, 1.05], [68, 52, 35, 28, 31, 48, 60]))
WIND = np.concatenate([[0], np.cumsum((np.diff(_s) / np.tan(_slope[1:])) / np.maximum(_r[1:], 0.16))])                       # how far round a sheet has gone at each place along the outline
SHEETS = np.cumsum([0, 1.25, 0.85, 1.15, 0.8, 1.05, 0.9]); SHEETS = SHEETS / SHEETS[-1]; GAP = (0.34, 0.44, 0.42, 0.4, 0.46, 0.38)
TURN = 0.16 - (2 * math.pi * 0.105 + float(np.interp(np.interp(0.735, OUT[:120, 1], RUN[:120]), _s, WIND)))                    # turned until the first sheet passes where the great face looks out


def place(a, l, lift=0.0):
    """The bare outline turned round: a from the front toward +X, l metres along it from the foot; and its normal."""
    a, l = np.broadcast_arrays(np.asarray(a, float), np.asarray(l, float)); f = lambda M: np.interp(l, RUN, M)
    r, z, nr, nz = f(OUT[:, 0]), f(OUT[:, 1]), f(NOR[:, 0]), f(NOR[:, 1]); n = np.stack([np.sin(a) * nr, -np.cos(a) * nr / DEEP, nz], -1); n = n / np.linalg.norm(n, axis=-1, keepdims=True)
    lean = np.interp(z, [0.5, 0.6, 0.75, 0.95, 1.05], [0.0, 0.015, -0.01, 0.0, 0.03])
    return np.stack([np.sin(a) * r + lean, -np.cos(a) * r * DEEP, z], -1) + n * np.asarray(lift)[..., None], n


def around(u, l):
    return 2 * math.pi * u + np.interp(l, _s, WIND) + TURN


# the faces: which sheet (its middle), height, half width, half height, turn, alight or hollow
FACES = [(0.105, 0.735, 0.083, 0.108, 6, 0), (0.105, 0.94, 0.052, 0.068, -16, 0), (0.88, 0.835, 0.05, 0.074, 10, 1), (0.42, 0.66, 0.044, 0.054, -14, 1), (0.42, 0.87, 0.05, 0.066, -10, 0), (0.62, 0.78, 0.06, 0.08, 6, 1), (0.74, 0.66, 0.045, 0.056, 8, 0), (0.24, 0.8, 0.048, 0.062, -8, 1)]


def along(z):
    k = int(OUT[:, 1].argmax()); return float(np.interp(z, OUT[:k, 1], RUN[:k]))


def face_place(i):
    u, z, w, h, turn, lit = FACES[i]; l = along(z); p, n = place(around(u, l), l, 0.02); n = unit(n[0], n[1], n[2] * 0.45 + 0.04)
    x = unit(*np.cross((0, 0, 1.0), n)); y = np.cross(n, x); c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn)); return p, n, x * c + y * s, y * c - x * s, w, h, lit


def storm():
    """The whole whirlwind as one closed net, whose lines run with the sheets; and a colour for each of its points."""
    m = 98; L = np.linspace(0, LONG * 0.992, m); u, k0, e0 = [], [], []                                                          # the net's lines stand closer at the lips
    for i in range(6):
        e = np.concatenate([np.linspace(-0.98, -0.08, 6), [0.0, 0.03, 0.065, 0.11, 0.17], np.linspace(0.24, 0.98, 17)]); t = np.where(e < 0, GAP[i] * (1 + e), GAP[i] + (1 - GAP[i]) * e); u += (SHEETS[i] + (SHEETS[i + 1] - SHEETS[i]) * t).tolist(); k0 += [i] * len(e); e0 += e.tolist()
    nu = len(u); U, LL = np.meshgrid(np.array(u), L); k = np.tile(np.array(k0), (m, 1)); e = np.tile(np.array(e0), (m, 1)); W = np.diff(SHEETS)[k]
    f = (LL / np.array([0.43, 0.36, 0.47, 0.34, 0.4, 0.38])[k] + 0.37 * k) % 1.0; tear = np.where(f < 0.88, (f / 0.88) ** 1.6, (1 - f) / 0.12) - 0.4            # the lip runs up into a point and is torn back
    near = np.where(e < 0, smoothstep(-1.0, -0.05, e), smoothstep(0.75, 0.1, e)); shut = 1 - smoothstep(0.0, 0.16, LL)                                       # a gap closes toward the foot
    A = around(U - W * near * np.array(GAP)[k] * (0.72 * tear * smoothstep(0.05, 0.2, LL) + 0.7 * shut) + 0.012 * near * np.sin(7 * LL + 1.5 * k) * smoothstep(0.1, 0.3, LL), LL)     # nothing where two sheets meet, or the net folds there
    H = np.interp(LL, [0, 0.1, 0.3, 0.6, LONG * 0.86, LONG], [0.004, 0.012, 0.04, 0.046, 0.03, 0.0])
    lip = np.where(e < 0, -0.75 + 0.35 * np.clip(-e * 3, 0, 1), np.interp(e, [0, 0.05, 0.14, 0.5, 0.85, 1.0], [-0.6, 0.72, 1.0, 0.55, 0.05, -0.55])); rip = np.where(e > 0.1, 0.12 * np.sin(2 * math.pi * (2.6 * e + 0.35 * np.sin(5 * LL + k))), 0)
    P, M = place(A, LL, H * (lip + rip))
    C = ramp(np.clip(e, 0, 1).ravel(), [(0.0, LIP), (0.1, LIP), (0.2, PALE), (0.42, "#69B187"), (0.62, MID), (0.84, LOW), (1.0, DUSK)]).reshape(m, nu, 3)
    for c, w_, dark, s in ((0.29, 0.024, 1, 0.0), (0.47, 0.024, 0, 1.7), (0.61, 0.024, 1, 3.1), (0.79, 0.024, 0, 4.4)):                                       # long strokes along each sheet, that come and go
        on = (np.abs(e - c) < w_) & (np.sin(6.5 * LL + 1.9 * k + s) > -0.25); C = np.where(on[..., None], C * 0.7 if dark else C * 0.5 + srgb(LIP) * 0.5, C)
    D = np.where((e < -0.3)[..., None], srgb(HEART2), srgb(HEART)); D = np.where(((np.abs(e + 0.45) < 0.1) & (np.sin(7 * LL + 2 * k) > 0.2))[..., None], srgb(DUSK), D); C = np.where((e < 0.0)[..., None], D, C)
    # the great smooth heads of the spirits, pushed out of their sheets
    V = P.reshape(-1, 3); C = C.reshape(-1, 3)
    for i in range(len(FACES)):
        p, n, x, y, w, h, lit = face_place(i); d = V - p; a, b = d @ x / w, d @ y / h; c = d @ n; r = np.hypot(a * (1 + 0.16 * np.clip(-b, 0, 1)), b); W = smoothstep(1.76, 1.28, r) * (np.abs(c) < 0.16)
        dome = 0.04 * np.sqrt(np.clip(1 - (r / 1.9) ** 2, 0, 1)) * (w / 0.075) + 0.004; V = V + n * ((dome - c) * W)[:, None]; T = ramp(b, [(-1.1, "#69B187"), (-0.3, PALE if i else "#86DCA0"), (0.7, LIP)]); G = (smoothstep(1.45, 0.95, r) * (np.abs(c) < 0.16))[:, None]; C = C * (1 - G) + T * G
    z = V[:, 2]; f = smoothstep(0.64, 0.5, z + 0.03 * np.sin(5 * A.ravel()))[:, None]; C = C * (1 - f * 0.85) + srgb(FOOT) * f * 0.85; C = C * (0.86 + 0.14 * smoothstep(0.55, 0.95, z))[:, None]
    F = [[j * nu + i, j * nu + (i + 1) % nu, (j + 1) * nu + (i + 1) % nu, (j + 1) * nu + i] for j in range(m - 1) for i in range(nu)] + [[m * nu, (i + 1) % nu, i] for i in range(nu)] + [[m * nu + 1, (m - 1) * nu + i, (m - 1) * nu + (i + 1) % nu] for i in range(nu)]
    V = np.vstack([V, [[0, 0, 0.44]], place(0.0, LONG, 0.0)[0][None]]); C = np.vstack([C, [srgb(FOOT)], [srgb(MID)]]); return V, F, np.clip(C, 0, 1)


# what streams off it: the drawing's pixels from root to tip, a depth, and half widths in pixels
WISPS = [([(190, 262), (130, 262), (98, 232), (96, 196), (120, 160), (128, 116)], 0.04, (36, 27, 21, 15, 9, 0.6)), ([(150, 262), (108, 262), (86, 236)], -0.03, (20, 12, 0.6)),
         ([(262, 330), (205, 330), (160, 306), (124, 306), (84, 278)], -0.04, (32, 24, 18, 11, 0.6)), ([(300, 376), (250, 372), (214, 348), (176, 352), (130, 326)], 0.03, (22, 18, 14, 9, 0.6)),
         ([(190, 190), (152, 130), (158, 82), (198, 50), (246, 48), (290, 14)], -0.03, (46, 36, 25, 17, 10, 0.6)), ([(262, 100), (270, 52), (312, 26), (362, 26), (396, 2)], 0.05, (40, 28, 18, 10, 0.6)),
         ([(380, 82), (420, 36), (470, 24), (512, 34), (552, 18)], -0.05, (38, 28, 18, 11, 0.6)), ([(490, 102), (548, 58), (598, 62), (622, 96), (654, 108)], 0.03, (40, 30, 21, 12, 0.6)),
         ([(590, 190), (640, 160), (672, 168), (706, 156)], -0.04, (32, 22, 13, 0.6)), ([(600, 280), (668, 256), (700, 214), (698, 172), (676, 142), (688, 98)], 0.03, (38, 28, 21, 15, 9, 0.6)),
         ([(520, 336), (576, 320), (616, 332), (654, 304), (704, 296)], -0.04, (36, 26, 19, 11, 0.6)), ([(470, 392), (524, 394), (560, 372), (584, 376), (622, 344)], 0.04, (24, 19, 14, 9, 0.6))]
FLECKS = [(230, 8, -28, 14), (108, 92, 72, 14), (66, 240, 72, 17), (668, 108, 28, 16), (716, 254, -58, 16), (470, -8, 4, 12)]


def add_wisps(b):
    at = lambda X, Y, s=0.0: globals()["at"](395 + (X - 395) * WIDE, Y, s)
    for i, (P, s, R) in enumerate(WISPS):
        n = len(P); Q = [at(X, Y, s * (1 - 0.6 * j / n) + 0.012 * math.sin(2.1 * j + i)) for j, (X, Y) in enumerate(P)]; V, F = lick(Q, np.array(R) * QX, N, 0.3); T = np.array(Q); L = spline(T, n=60); j = ((V[:, None] - L[None]) ** 2).sum(2).argmin(1) / 59
        up = (V - L[(j * 59).astype(int)])[:, 2]; C = ramp(j, [(0, MID), (0.3, "#69B187"), (0.7, PALE), (1, LIP)] if i % 3 else [(0, LOW), (0.4, MID), (1, "#69B187")]); C = np.where((up > 0.006)[:, None], C * 0.45 + srgb(LIP) * 0.55, C); C = np.where((up < -0.008)[:, None], C * 0.7, C)
        b.add(f"wisp{i}", (V, F), None, "body", tint=C, fuse=False)
    for i, (X, Y, turn, r) in enumerate(FLECKS):
        t = math.radians(turn); d = np.array([math.cos(t), math.sin(t)]); m = np.array([-d[1], d[0]])
        b.add(f"fleck{i}", lick([at(X - d[0] * r * 1.5, Y + d[1] * r * 1.5), at(X - d[0] * r * 0.5 + m[0] * r * 0.25, Y + d[1] * r * 0.5 - m[1] * r * 0.25), at(X + d[0] * r * 0.5, Y - d[1] * r * 0.5), at(X + d[0] * r * 1.6 - m[0] * r * 0.3, Y - d[1] * r * 1.6 + m[1] * r * 0.3)], np.array([0.06, 0.5, 0.38, 0.03]) * r * QX, N, 0.4), PALE if i % 2 else "#69B187", "body", fuse=False)


def add_faces(b, tree):
    for i in range(len(FACES)):
        p, n, x, y, w, h, lit = face_place(i); S = Skin(tree); on = S.of(lambda u, v, p=p, n=n, x=x, y=y, w=w, h=h: (p + x * u * w + y * v * h + n * 0.25, -n)); kw = dict(fuse=False, glow=LIGHT2) if lit else dict(fuse=False); c = LIGHT2 if lit else HOLLOW
        jaw = [(-0.5, -0.2), (-0.36, -0.13), (-0.24, -0.3), (-0.1, -0.12), (0.06, -0.3), (0.2, -0.12), (0.34, -0.28), (0.5, -0.16), (0.46, -0.48), (0.36, -0.8), (0.24, -0.62), (0.1, -1.0), (-0.04, -0.68), (-0.18, -0.94), (-0.28, -0.6), (-0.42, -0.72)]
        b.add(f"jaw{i}", cutout(on, jaw, 0.0035, 0.01, 0.2), c, "body", **kw)
        if not i:
            for s in (1, -1):
                b.add(f"nostril{s}", cutout(on, [(0.04 * s, 0.1), (0.13 * s, -0.04), (0.04 * s, -0.06)], 0.0035, 0.01, 0.2), c, "body", **kw)
            continue
        for s in (1, -1):
            b.add(f"eye{i}{s}", cutout(on, [(s * q[0], q[1]) for q in ((0.12, 0.08), (0.16, 0.34), (0.42, 0.62), (0.68, 0.6), (0.7, 0.28), (0.5, 0.06), (0.28, 0.0))], 0.0035, 0.01, 0.2), c, "body", **kw)


# ==== the cairn =============================================================================================================================
def quarry(low, high, z0, z1, e=0.02, seed=0, jit=0.005):
    """A block of rock between a foot and a top, each a list of corners (x, y) walked alike, its edges and corners struck off."""
    rs = np.random.RandomState(seed); n = len(low); P = []
    for ring, other, z, up in ((low, high, z0, 1), (high, low, z1, -1)):
        R = np.array([(x, y, z) for x, y in ring]); O = np.array([(x, y, z1 if up > 0 else z0) for x, y in other])
        for i in range(n):
            for q in (R[i - 1], R[(i + 1) % n], O[i]):
                d = q - R[i]; L = np.linalg.norm(d); P.append(R[i] + d / L * min(e * (0.7 + 0.8 * rs.rand()), L * 0.4) + rs.normal(0, jit, 3) * (1, 1, 0.4))
    return hull(P, merge=9)


def diced(V, F, fine):
    """A solid's faces cut into triangles no side of which is longer than fine, corners shared; and the face each came from."""
    V = [np.array(p, float) for p in V]; T = [(f[0], f[i], f[i + 1], j) for j, f in enumerate(F) for i in range(1, len(f) - 1)]
    for _ in range(12):
        mids, new, cut = {}, [], False
        def mid(i, j):
            if np.linalg.norm(V[i] - V[j]) <= fine:
                return None
            key = (min(i, j), max(i, j))
            if key not in mids:
                V.append((V[i] + V[j]) / 2); mids[key] = len(V) - 1
            return mids[key]
        for a, b, c, j in T:
            E_ = sorted(((a, b, c), (b, c, a), (c, a, b)), key=lambda e: -np.linalg.norm(V[e[0]] - V[e[1]])); p, q, r = E_[0]; m = mid(p, q)             # its longest side only
            if m is None:
                new.append((a, b, c, j)); continue
            cut = True; new += [(p, m, r, j), (m, q, r, j)]
        # a side cut by the triangle on one hand is cut on the other too
        while True:
            again = [];  more = False
            for a, b, c, j in new:
                for p, q, r in ((a, b, c), (b, c, a), (c, a, b)):
                    m = mids.get((min(p, q), max(p, q)))
                    if m is not None:
                        again += [(p, m, r, j), (m, q, r, j)]; more = True; break
                else:
                    again.append((a, b, c, j))
            new = again
            if not more:
                break
        T = new
        if not cut:
            break
    return np.array(V), [list(t[:3]) for t in T], [t[3] for t in T]


def noise(P, s, k=0):
    """A soft unevenness, near -1..1, of a place in space."""
    x, y, z = np.asarray(P).T / s; return (np.sin(x * 1.7 + 1.3 * np.sin(y * 1.1 + k) + k) + np.sin(y * 1.9 + 1.2 * np.sin(z * 1.3 + 2 * k)) + np.sin(z * 1.6 + 1.4 * np.sin(x * 1.2 - k) + 2)) / 2.4


def add_stone(b, i, V, F, z0, z1, seed):
    V = np.asarray(V, float); key, V0 = {}, []                                # the hull's faces have corners of their own: joined here, cut up as one, moved, and parted again at its edges
    F0 = [[key.setdefault(tuple(np.round(V[q], 6)), len(key)) for q in f] for f in F]; V0 = np.array(list(key))
    V, T, own = diced(V0, F0, 0.0195); light = unit(0.35, -0.45, 0.82); M = np.zeros((len(V), 3)); n_ = []
    for f in F0:
        n_.append(unit(*sum(np.cross(V0[f[k]] - V0[f[0]], V0[f[k + 1]] - V0[f[0]]) for k in range(1, len(f) - 1))))
    for f, j in zip(T, own):
        for q in f:
            M[q] += n_[j]
    M /= np.maximum(np.linalg.norm(M, axis=1), 1e-9)[:, None]; w = noise(V, 0.055, seed); v = (V[:, 2] - z0) / (z1 - z0); q = noise(V, 0.13, seed * 1.7)
    foot = 0.2 + 0.3 * q + 0.1 * w - v if z0 < 0.1 else -np.ones(len(V)); brow = np.maximum(v - 0.93 + 0.12 * q + 0.07 * w, np.where(M[:, 2] > 0.75, 0.25 * q + 0.12 * w, -1)); m = np.maximum(foot, brow) > 0
    P = V + M * (0.0025 * w + 0.005 * m)[:, None]; P[:, 2] = np.maximum(P[:, 2], 0); key, G = {}, []
    for f, j in zip(T, own):
        G.append([key.setdefault((q, j), len(key)) for q in f])
    I = np.array([q for q, j in key]); J = np.array([j for q, j in key]); n = np.array(n_)[J]; s = n @ light; K = np.array([srgb(c) for c in ROCK])[np.where(s > 0.42, 0, np.where(s > -0.3, 1, 2))] * (1 + 0.1 * noise(V[I], 0.09, seed + 3))[:, None]
    K[m[I]] = np.where((w[I][m[I]] > 0.15)[:, None], srgb(MOSSLT), srgb(MOSS)) * (0.9 + 0.12 * n[m[I]][:, 2])[:, None]
    b.add(f"stone{i}", (P[I], G), None, "body", tint=np.clip(K, 0, 1), fuse=False, surface="shell"); return P[I], G


def add_cairn(b):
    """The two keystones, each split; the parts stand a finger's breadth from one another."""
    tilt = lambda V, a, c: np.stack([c[0] + (V[:, 0] - c[0]) * math.cos(a) - (V[:, 2] - c[1]) * math.sin(a), V[:, 1], c[1] + (V[:, 0] - c[0]) * math.sin(a) + (V[:, 2] - c[1]) * math.cos(a)], 1)
    B = [([(-0.26, -0.185), (-0.048, -0.22), (-0.03, 0.18), (-0.245, 0.18)], [(-0.2, -0.14), (-0.066, -0.165), (-0.05, 0.145), (-0.185, 0.145)], 0.0, 0.25, 1), ([(-0.036, -0.222), (0.137, -0.205), (0.15, 0.19), (-0.018, 0.18)], [(-0.052, -0.166), (0.1, -0.155), (0.112, 0.15), (-0.037, 0.145)], 0.0, 0.262, 2),
         ([(0.149, -0.2), (0.272, -0.14), (0.262, 0.165), (0.163, 0.188)], [(0.112, -0.152), (0.207, -0.115), (0.202, 0.135), (0.125, 0.148)], 0.0, 0.255, 3)]
    U = [([(-0.196, -0.13), (-0.064, -0.158), (-0.05, 0.145), (-0.186, 0.14)], [(-0.146, -0.095), (-0.02, -0.12), (-0.008, 0.11), (-0.138, 0.105)], 0.28, 0.478, 4), ([(-0.052, -0.16), (0.2, -0.135), (0.19, 0.14), (-0.036, 0.145)], [(-0.007, -0.122), (0.148, -0.1), (0.14, 0.105), (0.005, 0.11)], 0.28, 0.492, 5)]
    VV, FF = [], []
    for i, (lo, hi, z0, z1, s) in enumerate(B + U):
        V, F = quarry(lo, hi, z0, z1, e=0.024, seed=s); V[:, 2] = np.maximum(V[:, 2], 0.0)
        if i > 2:
            V = tilt(V, 0.03, (0.0, 0.29))
        V, F = add_stone(b, i, V, F, z0, z1, s); FF += [[j + len(VV) for j in f] for f in F]; VV += V.tolist()
    box = lambda c, r, lean=0.0: hull([np.array(c) + np.array(r) * (x, y * (1 - 0.13 * (z + 1)), z) + (z * lean, 0, 0) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)])
    for nm, c, r, lean, col in (("crackA", (-0.05, 0.0, 0.1), (0.013, 0.17, 0.09), -0.006, None), ("crackB", (0.131, 0.0, 0.125), (0.014, 0.15, 0.115), -0.014, None), ("crackC", (-0.036, 0.0, 0.375), (0.016, 0.118, 0.085), 0.016, None)):
        b.add(nm, box(c, r, lean), col or "#101613", "body", fuse=False, **(dict(glow=col) if col else dict(surface="shell")))
    b.add("seam", outward(ell((0, 0, 0.268), (0.188, 0.142, 0.017), sub=3)), LIGHT, "body", fuse=False, glow=LIGHT)
    return BVHTree.FromPolygons(VV, FF)


class Rock(Skin):
    """Places on the stones; a ray that goes by them, or down a split, is given the nearest of the rock instead."""

    def cast(self, o, d, h, far=0.56, miss=0.45):
        o, d = np.array(o, float), np.array(d, float); q = self.tree.ray_cast(o.tolist(), d.tolist(), far); p, n = (np.array(q[0]), -d) if q[0] is not None else [np.array(x) for x in self.tree.find_nearest((o + d * miss).tolist())[:2]]
        p = p + n * h; return np.array([p[0], p[1], max(p[2], 0.004)])


def add_carving(b, tree):
    S = Rock(tree)
    for i, (o, n, r, h) in enumerate((((-0.148, -0.18, 0.15), (-0.05, -1, 0.2), 0.058, 1), ((0.036, -0.19, 0.145), (0.03, -1, 0.2), 0.068, -1), ((0.235, -0.02, 0.14), (1, -0.1, 0.24), 0.064, 1), ((-0.118, -0.14, 0.375), (-0.1, -1, 0.17), 0.043, 1), ((0.08, -0.14, 0.375), (0.05, -1, 0.15), 0.055, -1),
                                      ((-0.13, 0.17, 0.135), (-0.05, 1, 0.18), 0.058, -1), ((0.05, 0.18, 0.135), (0, 1, 0.18), 0.064, 1), ((0.09, 0.13, 0.385), (0.05, 1, 0.14), 0.052, 1), ((-0.23, 0.02, 0.135), (-1, 0, 0.24), 0.058, -1), ((0.18, 0.0, 0.385), (1, 0, 0.2), 0.048, 1), ((-0.17, 0.0, 0.38), (-1, 0, 0.2), 0.044, -1))):
        scrollwork(b, tree, f"spiral{i}", o, n, (0, 0, 1), curl((0, 0), r * 0.1, r, 1.75, 0.6 + i, hand=h, n=17), np.interp(np.linspace(0, 1, 17), [0, 0.2, 0.75, 1], [0.009, 0.0145, 0.0155, 0.005]), CARVED, "body", thick=0.009, lift=0.0024)
    front = S.of(lambda x, z: (np.array([x, -0.6, z]), np.array([0, 1.0, 0]))); back = S.of(lambda x, z: (np.array([x, 0.6, z]), np.array([0, -1.0, 0]))); wide = lambda P, w: [(x - q, z) for (x, z), q in zip(P, w)] + [(x + q, z) for (x, z), q in zip(P, w)][::-1]
    for i, (on, P, w) in enumerate(((front, [(-0.05, 0.2), (-0.078, 0.155), (-0.066, 0.12), (-0.105, 0.075), (-0.094, 0.04)], 0.009), (front, [(-0.038, 0.13), (-0.01, 0.08), (-0.022, 0.055), (0.004, 0.018)], 0.008), (front, [(-0.01, 0.45), (0.028, 0.43), (0.032, 0.395), (0.008, 0.35), (0.03, 0.305)], 0.0085), (back, [(-0.02, 0.2), (0.02, 0.16), (0.01, 0.12), (0.05, 0.06)], 0.0085), (back, [(0.03, 0.455), (0.06, 0.42), (0.04, 0.375), (0.07, 0.33)], 0.008))):
        b.add(f"crack{i}", cutout(on, wide(P, np.interp(np.linspace(0, 1, len(P)), [0, 1], [w, 0.0012])), 0.0022, 0.008, 0.02), CARVED, "body", fuse=False, surface="shell")


def chain(b, name, tree, pts, inner=(0, 0), link=0.044, r=0.0082, free=False):
    """Old chain lying on the stones (or hanging free of them): links turned this way and that along a line drawn round them."""
    L = spline(pts, per=12); P = np.array(L)
    if not free:
        S = Rock(tree); P = np.array([S.cast(q, unit(*(np.array([inner[0], inner[1], q[2]]) - q)), 0.013) for q in L])
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); n = max(int(s[-1] / (link * 0.72)), 2); K = np.stack([np.interp(np.linspace(0, s[-1], n), s, P[:, j]) for j in range(3)], 1); T = np.gradient(K, axis=0)
    for i in range(n):
        t = unit(*T[i]); o = unit(*(K[i] - np.array([inner[0], inner[1], K[i][2]]))); a = unit(*np.cross(t, o)); q = 0.5 if i % 2 else -0.75; w = a * math.cos(q) + np.cross(t, a) * math.sin(q)
        b.add(f"{name}{i}", loop([K[i] + t * link * 0.56 * math.cos(q) + w * link * 0.33 * math.sin(q) for q in np.linspace(0, 2 * math.pi, 8, endpoint=False)], r, seg=6, per=1), (IRONLT, IRON)[i % 2], "body", fuse=False, surface="metal")


def add_chains(b, tree):
    chain(b, "chainA", tree, [(-0.31, 0.1, 0.385), (-0.29, -0.1, 0.4), (-0.18, -0.25, 0.43), (-0.1, -0.27, 0.45)]); chain(b, "chainB", tree, [(0.07, -0.28, 0.462), (0.15, -0.25, 0.425), (0.27, -0.1, 0.395), (0.28, 0.06, 0.41), (0.18, 0.25, 0.39), (0.04, 0.28, 0.345), (-0.1, 0.27, 0.36), (-0.24, 0.2, 0.39), (-0.31, 0.1, 0.385)])
    chain(b, "chainC", tree, [(-0.08, -0.34, 0.25), (-0.13, -0.34, 0.2), (-0.21, -0.31, 0.15), (-0.32, -0.19, 0.125)]); chain(b, "chainD", tree, [(0.1, -0.34, 0.25), (0.14, -0.34, 0.195), (0.22, -0.3, 0.15), (0.34, -0.13, 0.155), (0.36, 0.06, 0.185), (0.24, 0.3, 0.16), (0.08, 0.34, 0.2), (0.0, 0.34, 0.245)])
    chain(b, "chainE", tree, [(-0.25, -0.1, 0.13), (-0.292, -0.12, 0.128), (-0.312, -0.125, 0.165), (-0.3, -0.12, 0.215)], free=True); chain(b, "chainF", tree, [(0.255, 0.05, 0.17), (0.296, 0.075, 0.15), (0.322, 0.09, 0.185), (0.312, 0.085, 0.235)], free=True)


def add_light(b):
    """Light licking up out of the splits of the stones, and round the throat of the whirlwind."""
    for i, (P, r, n) in enumerate((([(-0.05, -0.185, 0.235), (-0.09, -0.205, 0.285), (-0.105, -0.195, 0.325), (-0.135, -0.19, 0.355), (-0.12, -0.185, 0.41)], 0.023, (0, 1, 0)), ([(-0.03, -0.185, 0.262), (0.03, -0.195, 0.272), (0.1, -0.19, 0.285), (0.145, -0.18, 0.325), (0.135, -0.175, 0.365), (0.16, -0.17, 0.415)], 0.024, (0, 1, 0)),
                                   ([(0.17, 0.05, 0.268), (0.255, 0.085, 0.262), (0.3, 0.105, 0.3), (0.268, 0.09, 0.35), (0.305, 0.11, 0.41), (0.29, 0.1, 0.47)], 0.023, N), ([(-0.17, -0.05, 0.268), (-0.25, -0.095, 0.262), (-0.292, -0.12, 0.3), (-0.262, -0.1, 0.355), (-0.298, -0.12, 0.415), (-0.28, -0.11, 0.475)], 0.023, N),
                                   ([(0.05, 0.16, 0.265), (0.085, 0.2, 0.3), (0.06, 0.19, 0.345), (0.09, 0.182, 0.405)], 0.025, (0, 1, 0)), ([(-0.09, 0.16, 0.265), (-0.12, 0.2, 0.3), (-0.1, 0.19, 0.335), (-0.125, 0.182, 0.385)], 0.022, (0, 1, 0)), ([(0.142, -0.2, 0.06), (0.152, -0.225, 0.1), (0.14, -0.215, 0.145), (0.168, -0.205, 0.2)], 0.026, (0, 1, 0)))):
        b.add(f"flame{i}", lick(P, np.interp(np.linspace(0, 1, len(P)), [0, 0.3, 0.7, 1], [0.8, 1, 0.7, 0.05]) * r, n, 0.45), LIGHT, "body", fuse=False, glow=LIGHT)
    for i, (P, r) in enumerate((([(338, 440), (322, 408), (290, 392), (270, 362)], 20), ([(452, 440), (470, 408), (504, 396), (530, 364)], 20), ([(384, 442), (366, 412), (376, 382), (352, 350)], 19), ([(430, 442), (440, 412), (424, 386), (446, 352)], 17))):       # they lean out from the throat
        for s in (1, -1):
            b.add(f"throat{i}{s}", lick([at(X, Y, s * (0.07 + (0.025 if i > 1 else 0.008) * j)) for j, (X, Y) in enumerate(P)], np.array([1.2, 1.0, 0.62, 0.04]) * r * QX, N, 0.4), FOOT, "body", fuse=False, glow=LIGHT)


EYE = [tuple(p[:2]) for p in spline([(u, v, 0) for u, v in [(-0.72, -0.62), (-0.95, -0.1), (-0.72, 0.4), (-0.2, 0.72), (0.42, 0.95), (0.92, 0.72), (1.0, 0.1), (0.8, -0.5), (0.35, -0.9), (-0.25, -0.95)]], per=3, closed=True)]


def look(u, v):
    C = np.tile(srgb(HOLLOW), (len(u), 1)); C[np.hypot((u + 0.06) / 0.42, (v + 0.12) / 0.46) < 1] = srgb("#4FD884"); C[np.hypot((u + 0.06) / 0.25, (v + 0.12) / 0.29) < 1] = srgb(LIGHT2); return C


def ossuarion(src, out):
    k = Kit(src, coat="fur"); b = Bird(k); V, F, C = storm(); tree = BVHTree.FromPolygons(V.tolist(), F)
    b.add("storm", (V, F), None, "body", tint=C, fuse=False); add_faces(b, tree); add_wisps(b); add_light(b); rock = add_cairn(b); add_carving(b, rock); add_chains(b, rock)
    b.build(); W = np.zeros((len(V), len(k.bones))); W[:, k.bones.index("body")] = 1; k.surfaces[k.name] = (V, F, W)                 # nothing here is fused: the eyes are laid on the whirlwind itself
    p, n, x, y, w, h, _ = face_place(0); V = []
    for s in (1, -1):
        m = unit(*(n + x * s * 0.3)); q = p + x * s * w * 0.46 + y * h * 0.34; r = tree.ray_cast((q + m * 0.2).tolist(), (-m).tolist()); V.append((np.array(r[0]), m))
    CUT = [(u, min(v, 0.08 + 0.45 * u)) for u, v in EYE]                      # a glare: the socket itself cut slantwise
    k.eye_states(lambda st: lay_eyes(k, "Open" if st == "Fierce" else st, V, (0.03, 0.036), CUT if st == "Fierce" else EYE, look, "#94E6AC", "#2B4A3E" if st in ("Open", "Fierce") else HOLLOW, up=tuple(y), rimwide=1.14, shut=1.0, line=0.22 if st != "Squeeze" else 0.17))
    k.export(out)


if __name__ == "__main__":
    ossuarion(*args())
