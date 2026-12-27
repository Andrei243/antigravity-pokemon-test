# Mimicedar (No. 2185 of our own) sculpted from nothing on the skeleton and clips of the game's own export of it
# (sculptkit.py):
#   blender --background --factory-startup --python sculpts/mimicedar.py -- <the export's Mimicedar.glb> <out.glb>
# From our drawing (ours_Mimicedar_art; the views _v1 to _v3 for its back): an old tree that has got up and walks. A broad
# trunk of deep-folded bark with a scowl under a heavy brow and a long carved beard of split bark, girt with a belt of bare
# stone, on two legs that spread into roots. Its two boughs are its arms: each heavy and gnarled from a real shoulder, bent
# at an elbow and forking under the crown of leaves it holds, the right one raised high, the left one low and out; a third
# crown sits on its head. An arm and its crown go with the arm's one bone.
# Bark is one fused surface: every limb is a Wood, whose few deep folds are cut in its section and painted by the same rule.
# crown_= makes the head's crown smaller or larger about its foot (the female's is smaller).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, srgb, unit, axes, frames, spline, smoothstep, outward, sibling, args

quill = sibling("tripluma").quill
steady = sibling("tripluma").steady
lay_eyes = sibling("pincerex").lay_eyes

BARK, BARK2, LIGHT, CRACK = "#7B5F44", "#674E37", "#977857", "#3B2B1F"
ROCK, ROCK2, ROCK3 = "#7F7A70", "#69645B", "#928D82"
LEAF, LEAF2, SHADE = "#457F31", "#62A041", "#244B20"
WHITE, INK, LID = "#EFE9DA", "#20150E", "#674E37"
SHARE = 0.36                                                                     # of an arm's swing, what the body takes
BROAD, DEEP = 1.19, 1.15                                                         # the trunk's girth, and with it the face's


class Wood:
    """Limbs of bark: each a tube with a few deep folds, set unevenly round it, that wander along it, part in two and run
    out; the bark between them swells and sinks. The folds are dark, one side of each catches the light."""

    def __init__(self, k):
        self.k = k

    def add(self, name, pts, rx, bone, folds, ry=None, seed=0, depth=0.2, wide=0.017, seg=72, span=(0.0, 1.0), swell=0.05, face=(0, -1, 0.001), ends=True):
        """span: which share of a longer limb this piece is, so that two pieces of one trunk share their folds."""
        n = 56; L = spline(pts, n=n); t = np.linspace(0, 1, n); at = np.linspace(0, 1, len(rx))
        X = np.interp(t, at, rx); Y = X if ry is None else np.interp(t, at, ry); T, A, B = frames(L, face=face); R = (X + Y) / 2
        rs = np.random.RandomState(seed); gaps = rs.uniform(0.6, 1.4, folds); base = np.cumsum(gaps / gaps.sum() * 2 * math.pi) + rs.uniform(0, 6.3); C = []
        for j, a in enumerate(base):
            u0 = rs.uniform(-0.4, -0.05) if j % 3 else rs.uniform(0.1, 0.35); u1 = u0 + rs.uniform(0.95, 1.6); C.append((a, u0, u1, rs.uniform(0.8, 1.0), rs.uniform(0, 6.3), 0.0))
            if j % 2 == 0:                                                        # it parts in two
                C.append((a, (u0 + u1) / 2, u1 + 0.2, 0.7, C[-1][4], rs.choice((-1, 1)) * rs.uniform(1.1, 1.7)))
        h = rs.uniform(0, 6.3, 3)
        def fold(a, u, r, off=0.0):
            """0 on open bark, 1 in the depth of a fold; off: beside it, in fold's widths."""
            out = np.zeros(np.broadcast(a, u).shape)
            for c, u0, u1, d, f, part in C:
                line = c + 0.2 * np.sin(5.5 * u + f) + 0.1 * np.sin(12 * u + 2 * f) + part * np.clip(u - u0, 0, 1)
                gap = ((a - line + math.pi) % (2 * math.pi) - math.pi) * r / wide - off
                out = np.maximum(out, d * np.exp(-gap ** 2) * smoothstep(u0, u0 + 0.12, u) * (1 - smoothstep(u1 - 0.16, u1, u)))
            return out
        a = np.linspace(0, 2 * math.pi, seg, endpoint=False); V = []; U = lambda q: span[0] + (span[1] - span[0]) * q
        for i in range(n):
            u = U(t[i]); g = (1 + swell * (np.sin(2 * a + 5 * u + h[0]) + 0.8 * np.sin(3 * a - 8 * u + h[1]))) * (1 - depth * fold(a, u, R[i]))
            V.append(L[i] + (X[i] * g * np.cos(a))[:, None] * A[i] + (Y[i] * g * np.sin(a))[:, None] * B[i])
        T0, T1 = unit(*(L[1] - L[0])), unit(*(L[-1] - L[-2]))
        if ends:                                                                  # rounded ends
            V = [L[0] + (V[0] - L[0]) * 0.55 - T0 * X[0] * 0.4] + V + [L[-1] + (V[-1] - L[-1]) * 0.55 + T1 * X[-1] * 0.4]
        m = len(V); V = np.vstack(V)
        F = [[i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j] for i in range(m - 1) for j in range(seg)]
        self.k.add(name, outward((V, F + [list(range(seg))[::-1], [(m - 1) * seg + j for j in range(seg)]])), BARK, bone)
        long = np.linalg.norm(L[1:] - L[:-1], axis=1).sum()
        def at_fold(P, off):
            i = ((P[:, None] - L[None]) ** 2).sum(2).argmin(1); d = P - L[i]; u = U(np.clip(t[i] + (d * T[i]).sum(1) / long, 0, 1))
            return fold(np.arctan2((d * B[i]).sum(1) / Y[i], (d * A[i]).sum(1) / X[i]), u, R[i], off)
        self.k.paint(lambda P: 0.5 * smoothstep(0.35, 0.8, at_fold(P, 1.9)), LIGHT, on=[name])
        self.k.paint(lambda P: 0.92 * smoothstep(0.28, 0.72, at_fold(P, 0.0)), CRACK, on=[name])

    def knot(self, p, n, r, on):
        """An eye in the bark: a dark ring and a dark middle, painted where the limb's face is."""
        p, n = np.array(p, float), unit(*n); x, y = axes(n)
        far = lambda P: np.hypot((P - p) @ x, (P - p) @ y / 1.35) / r + 9 * ((P - p) @ n < -2.2 * r)
        self.k.paint(lambda P: 0.85 * np.exp(-((far(P) - 1.0) / 0.2) ** 2) + 0.85 * (far(P) < 0.34), CRACK, on=on)


# ---- the trunk ---------------------------------------------------------------------------------------------------------------------
TZ = [0.40, 0.50, 0.60, 0.70, 0.78, 0.86, 0.93]
TX, TY = np.array([0.142, 0.158, 0.153, 0.142, 0.12, 0.107, 0.118]) * BROAD, np.array([0.122, 0.134, 0.131, 0.12, 0.105, 0.096, 0.106]) * DEEP


def on_trunk(a, z, lift=0.0):
    """The trunk's surface a degrees round from the front toward +X at a height, and its outward direction there."""
    q = math.radians(a); x, y = np.interp(z, TZ, TX) + lift, np.interp(z, TZ, TY) + lift
    return np.array([x * math.sin(q), -y * math.cos(q), z]), unit(math.sin(q) / x, -math.cos(q) / y, 0)


def add_trunk(k, w, g=1.0):
    for name, z0, z1, bone in (("trunk", 0.40, 0.72, "body"), ("neck", 0.70, 0.945, "head")):
        zs = np.linspace(z0, z1, 7)
        w.add(name, [(0, 0, z) for z in zs], np.interp(zs, TZ, TX), bone, 9, ry=np.interp(zs, TZ, TY), seed=3, depth=0.19, wide=0.022, seg=120, span=((z0 - 0.4) / 0.545, (z1 - 0.4) / 0.545), swell=0.022, ends=False)
    # the branches that part at the trunk's head and carry the crown
    for i, (a, out, up, r) in enumerate(((-66, 0.085, 0.14, 0.033), (-30, 0.05, 0.13, 0.028), (12, 0.045, 0.135, 0.029), (52, 0.085, 0.14, 0.033), (105, 0.08, 0.12, 0.032), (165, 0.08, 0.12, 0.034), (-125, 0.08, 0.12, 0.034))):
        p, d = on_trunk(a, 0.9, -0.03)
        k.add(f"branch{i}", tube([p - (0, 0, 0.05), p + d * 0.012 + (0, 0, 0.03), p + d * out * 0.6 * g + (0, 0, up * 0.7 * g), p + d * out * g + (0, 0, up * g)], [r * 1.15, r, r * 0.85, r * 0.7], seg=14), (BARK, BARK2)[i % 2], "head")


def add_face(k):
    g = np.array([BROAD * 0.97, DEEP, 1.0]); at = lambda *P: [np.array(p) * g for p in P]
    k.add("mask", ell(at((0, -0.034, 0.835))[0], np.array([0.096, 0.074, 0.062]) * g), BARK, "head")
    k.add("nose", tube(at((0, -0.1, 0.868), (0, -0.122, 0.835), (0, -0.13, 0.806)), [0.02, 0.024, 0.031]), BARK, "head")
    k.add("brow", tube(at((0.004, -0.118, 0.856), (0.044, -0.122, 0.873), (0.086, -0.1, 0.899), (0.112, -0.062, 0.912)), [0.021, 0.026, 0.0245, 0.015]), LIGHT, "head", mirror=True)
    k.add("frown", tube(at((0.012, -0.1, 0.892), (0.05, -0.1, 0.911), (0.084, -0.082, 0.932)), [0.0155, 0.02, 0.013]), BARK, "head", mirror=True)
    k.add("temple", tube(at((0.096, -0.055, 0.9), (0.105, -0.058, 0.84), (0.1, -0.068, 0.77)), [0.024, 0.028, 0.026]), BARK2, "head", mirror=True)
    k.add("cheek", ell(at((0.064, -0.093, 0.797))[0], (0.041, 0.027, 0.018), rot=(0, 12, 0)), BARK, "head", mirror=True)


def board(k, name, a0, z0, a1, z1, width, lift, colour, bone, bow=0.014, thick=0.03):
    """A splinter of split bark that lies on the trunk: broken to a point above, broad under it, long and tapering below."""
    P = []
    for t in (0.0, 0.35, 0.7, 1.0):
        p, d = on_trunk(a0 + (a1 - a0) * t, z0 + (z1 - z0) * t, lift + bow * math.sin(math.pi * t)); P.append(p)
    _, d = on_trunk((a0 + a1) / 2, (z0 + z1) / 2)
    (V, F), C = quill(P, width, d, ((0.16, LIGHT), (0.84, colour), (1.0, CRACK)), thick=thick, vee=0.1, shape=((0, 0.03), (0.08, 0.34), (0.2, 0.82), (0.32, 1.0), (0.6, 0.86), (0.82, 0.5), (0.94, 0.2), (1, 0.03)))
    k.add(name, (V, F), C, bone, fuse=False)


def add_beard(k):
    # the beard: seven splinters, their broken tops standing up round the mouth, the middle ones the longest
    for i, (a0, z0, a1, z1, w, l, c) in enumerate(((-72, 0.86, -50, 0.665, 0.049, 0.008, BARK2), (72, 0.868, 50, 0.65, 0.049, 0.008, BARK2), (-47, 0.836, -30, 0.605, 0.051, 0.022, BARK), (48, 0.826, 31, 0.592, 0.051, 0.022, BARK),
                                                   (-24, 0.803, -13, 0.56, 0.049, 0.034, BARK2), (25, 0.812, 15, 0.572, 0.049, 0.034, BARK2), (1, 0.79, 0, 0.52, 0.051, 0.046, BARK))):
        board(k, f"beard{i}", a0, z0, a1, z1, w, l, c, "head")
    # the split bark of the breast that runs down between the stones
    for i, (a0, z0, a1, z1, w, l, c) in enumerate(((-34, 0.63, -15, 0.44, 0.05, 0.004, BARK2), (33, 0.62, 14, 0.43, 0.05, 0.004, BARK2), (-2, 0.575, 0, 0.395, 0.048, 0.012, BARK))):
        board(k, f"breast{i}", a0, z0, a1, z1, w, l, c, "body", thick=0.032)


def stone(k, name, p, n, r, colour, seed, bone="body"):
    """A block of stone: broad flat faces, its largest outward."""
    rs = np.random.RandomState(seed); n = unit(*n); x, y = axes(n); P = []
    for z, g in ((-0.55, 0.95), (0.22, 1.0), (0.56, 0.68)):
        a0 = rs.uniform(0, 1)
        for j in range(6):
            q = 2 * math.pi * (j + 0.35 * a0) / 6; e = g * rs.uniform(0.9, 1.08)
            P.append(np.array(p) + (x * math.cos(q) * e + y * math.sin(q) * e * 0.88 + n * z * rs.uniform(0.92, 1.08)) * r)
    k.add(name, hull(P, merge=10), colour, bone, fuse=False, surface="shell")


def add_belt(k):
    """The belt of bare stone: low between the legs, high at the flanks and behind."""
    k.add("pelvis", ell((0, 0.0, 0.425), (0.176, 0.142, 0.08)), ROCK2, "body")
    S = [(0, 0.362, 0.078, -0.008), (-32, 0.402, 0.084, 0.004), (33, 0.408, 0.086, 0.004), (-62, 0.462, 0.09, 0.006), (63, 0.474, 0.094, 0.006), (-92, 0.4, 0.084, 0.014), (92, 0.405, 0.086, 0.014), (-97, 0.545, 0.08, -0.004), (97, 0.565, 0.084, -0.004),
         (-130, 0.47, 0.094, 0.004), (130, 0.485, 0.096, 0.004), (-127, 0.375, 0.07, 0.008), (128, 0.38, 0.072, 0.008), (172, 0.505, 0.1, 0.002), (-170, 0.395, 0.084, 0.006), (160, 0.38, 0.07, 0.006)]
    for i, (a, z, r, l) in enumerate(S):
        z += 0.042 if abs(a) < 40 else 0.026
        p, d = on_trunk(a, z, l - 0.02)
        stone(k, f"stone{i}", p, (d[0], d[1], -0.28 if z < 0.4 else 0.1), r * 1.16, (ROCK, ROCK3, ROCK2)[(i * 2 + i // 3) % 3], 60 + i)


# ---- the limbs ---------------------------------------------------------------------------------------------------------------------
LEGS = {"R": ([(0.1, 0.004, 0.42), (0.142, -0.012, 0.315), (0.166, -0.02, 0.2), (0.18, -0.014, 0.085)], 0.0), "L": ([(-0.1, 0.0, 0.42), (-0.148, -0.034, 0.315), (-0.178, -0.052, 0.2), (-0.19, -0.05, 0.085)], 0.4)}


def add_legs(k, w):
    for side, (P, turn) in LEGS.items():
        s = 1 if side == "R" else -1; b = "leg" + side
        w.add("leg" + side, P, [0.104, 0.108, 0.094, 0.114], b, 6, seed=11 if s > 0 else 15, depth=0.19, wide=0.018, seg=88, swell=0.05)
        w.knot(np.array(P[1]) + (0.03 * s, -0.1, -0.02), (0.25 * s, -1, 0), 0.03, ["leg" + side])
        o = np.array([P[-1][0], P[-1][1], 0.0])
        for i, (a, l, r) in enumerate(((-58, 0.2, 0.04), (-14, 0.225, 0.046), (30, 0.215, 0.044), (80, 0.215, 0.041), (132, 0.19, 0.04), (195, 0.165, 0.038), (250, 0.15, 0.036))):
            q = math.radians(a) * s + 0.12 * turn; d = np.array([math.sin(q), -math.cos(q), 0]); c = np.array([d[1], -d[0], 0]) * (0.018 if i % 2 else -0.018)
            k.add(f"root{side}{i}", tube([o + d * 0.045 + (0, 0, 0.14), o + d * 0.082 + (0, 0, 0.072), o + d * (0.05 + l * 0.48) + c + (0, 0, 0.038), o + d * (0.04 + l * 0.78) - c * 0.5 + (0, 0, 0.023), o + d * (0.04 + l) + c * 0.5 + (0, 0, 0.011)],
                                        [r * 0.8, r, r * 0.84, r * 0.56, 0.01], seg=14), (BARK, BARK2, BARK)[i % 3], b)


# each arm: its line from inside the trunk by the shoulder and the elbow to the wrist, and the ends of its branches, out from
# the wrist toward the crown's middle: (share of the way, across, up)
ARMS = {"R": [(0.06, 0.006, 0.7), (0.165, 0.0, 0.7), (0.268, -0.032, 0.714), (0.327, -0.024, 0.778), (0.363, -0.008, 0.846)], "L": [(-0.06, 0.006, 0.71), (-0.16, -0.004, 0.69), (-0.244, -0.03, 0.626), (-0.302, -0.022, 0.622), (-0.352, 0.0, 0.654)]}
CROWNS = {"R": ((0.52, 0.062, 1.03), (0.197, 0.187, 0.203)), "L": ((-0.55, 0.042, 0.695), (0.178, 0.17, 0.187))}
FORK = ((0.8, -0.085, 0.075, 0.034), (0.86, 0.02, 0.105, 0.036), (0.86, 0.09, -0.01, 0.034), (0.72, -0.045, -0.085, 0.03))


def add_arms(k, w):
    for side, P in ARMS.items():
        s = 1 if side == "R" else -1; b = "arm" + side; P = [np.array(p) for p in P]
        w.add("arm" + side, P, [0.082, 0.077, 0.068, 0.061, 0.056], b, 5, seed=24 if s > 0 else 27, depth=0.2, wide=0.0155, seg=64, swell=0.06)
        k.add("shoulder" + side, ell(P[1] + (-0.012 * s, -0.012, 0.012), (0.074, 0.084, 0.078)), BARK, b)
        k.add("elbow" + side, ell(P[2] + (0.012 * s, -0.004, -0.02), (0.052, 0.06, 0.05)), BARK2, b)
        e = P[2] + (0.004 * s, 0.0, 0.03); k.add("snag" + side, tube([e, e + (-0.012 * s, 0.012, 0.055), e + (-0.004 * s, 0.018, 0.088)], [0.031, 0.023, 0.012], seg=12), BARK2, b)      # the stub of an old branch
        w.knot(P[1] + (0.012 * s, -0.09, 0.0), (0.12 * s, -1, 0.05), 0.026, ["arm" + side, "shoulder" + side])
        o, c = P[-1], np.array(CROWNS[side][0]); d = c - o; x = unit(*np.cross(d, (0, 0, 1.0))); y = unit(*np.cross(x, d))
        for i, (far, u, v, r) in enumerate(FORK):
            q = o + d * far + x * u * s + y * v
            k.add(f"branch{side}{i}", tube([o - unit(*d) * 0.045, o + d * 0.12 + (x * u * s + y * v) * 0.3, o + d * 0.42 + (x * u * s + y * v) * 0.86, q], [r * 1.25, r, r * 0.76, r * 0.5], seg=14), (BARK, BARK2)[i % 2], b)


# ---- the crowns ----------------------------------------------------------------------------------------------------------------------
def goes_with(bone):
    """A loose leaf's own weights: an arm's leaves share its swing with the body as the mass under them does (heavy)."""
    if not bone.startswith("arm"):
        return bone
    def f(P, nb, bi):
        W = np.zeros((len(P), nb)); W[:, bi[bone]], W[:, bi["body"]] = 1 - SHARE, SHARE
        return W
    return f


def crown(k, name, c, r, bone, size, seed, open_, low=1.0, cut=0.78, hollow=0.2):
    """A round crown of leaves: a dark mass, and on it small even clumps in two greens, each a sprig of five leaves that lies
    on the round with its lower edge a little out, so that the clumps shingle and scallop the outline. size: a clump's half
    width. open_: the side its branches come in by, hollow, bare and dark. low: how deep its underside hangs, of its height."""
    c, r, o = np.array(c, float), np.array(r, float), unit(*open_); rs = np.random.RandomState(seed); h = rs.uniform(0, 6.3, 3)
    def at(d):
        e = r * np.where(np.arange(3) == 2, np.where(d[..., 2:] < 0, low, 1.0), 1.0)
        return c + d * e * (1 + 0.045 * np.sin(4 * d[..., :1] + h[0]) + 0.045 * np.sin(5 * d[..., 1:2] + h[1]) + 0.035 * np.sin(6 * d[..., 2:] + h[2])) * (1 - hollow * smoothstep(cut - 0.12, 0.97, (d @ o)[..., None])), d / e
    V, F = ell((0, 0, 0), (1, 1, 1), sub=4); V = np.array(V, float); k.add(name, (c + (at(V)[0] - c) * 0.955, F), SHADE, bone, surface="leaf")
    n = int(4 * math.pi * ((r[0] * r[1] * r[2] * (1 + low) / 2) ** (2 / 3)) / (size * 1.42) ** 2)
    i = np.arange(n) + 0.5; z = 1 - 2 * i / n; th = math.pi * (3 - math.sqrt(5)) * i + seed; q = np.sqrt(1 - z * z); D = np.stack([q * np.cos(th), q * np.sin(th), z], 1)
    D += rs.normal(size=D.shape) * 0.22 * size / r.mean(); D /= np.linalg.norm(D, axis=1, keepdims=True); P, N = at(D); m = 0
    goes = goes_with(bone); M = 20; a = np.linspace(0, 2 * math.pi, M, endpoint=False); rim = np.tile([0.56, 0.94, 1.14, 0.94], 5)                        # five round leaves
    for d, p, nrm in zip(D, P, N):
        if d @ o > cut:
            continue
        nrm = unit(*nrm); up = np.array([0, 0, 1.0]) - nrm * nrm[2]; w = np.linalg.norm(up); nrm = unit(*(nrm + up / max(w, 0.2) * rs.uniform(0.4, 0.6))); x, y = axes(nrm); R = size * rs.uniform(0.9, 1.1); t = rs.uniform(0, 6.3)
        ring = lambda g, l: p + (x * np.cos(a + t)[:, None] + y * np.sin(a + t)[:, None]) * (rim * R * g)[:, None] + nrm * l
        V = np.vstack([[p + nrm * R * 0.34], ring(0.58, R * 0.27), ring(1.0, 0.0), [p - nrm * R * 0.3]])
        F = [[0, 1 + j, 1 + (j + 1) % M] for j in range(M)] + [[1 + j, 1 + M + j, 1 + M + (j + 1) % M, 1 + (j + 1) % M] for j in range(M)] + [[1 + 2 * M, 1 + M + (j + 1) % M, 1 + M + j] for j in range(M)]
        g = srgb(LEAF2 if rs.rand() < 0.42 else LEAF); g = g + (srgb(SHADE) - g) * 0.5 * (1 - smoothstep(-0.9, 0.15, d[2])); dark = g + (srgb(SHADE) - g) * 0.5
        k.add(f"{name}leaf{m}", outward((V, F)), np.vstack([np.tile(g, (1 + M, 1)), np.tile(dark, (1 + M, 1))]), goes, fuse=False, surface="leaf"); m += 1


ALMOND = [(-1.0, -0.42), (-0.5, 0.0), (0.1, 0.36), (0.65, 0.62), (1.02, 0.5), (0.95, -0.1), (0.5, -0.68), (-0.1, -0.88), (-0.66, -0.78)]


def eye(u, v):
    """A dark stare turned a little inward, in a yellowed white."""
    c = np.tile(srgb(WHITE), (len(u), 1))
    c[np.hypot((u + 0.08) / 0.46, (v + 0.06) / 0.62) < 1] = srgb("#7A5128")
    c[np.hypot((u + 0.08) / 0.27, (v + 0.06) / 0.37) < 1] = srgb(INK)
    c[np.hypot((u - 0.08) / 0.14, (v - 0.16) / 0.18) < 1] = (1, 1, 1)
    return c


def heavy(P, W, bi):
    """The body takes a share of the arms' swing: thrown up by the arm's bone alone, the crowns ran into the head's. (A
    build's weigh reaches its fused pieces alone: the loose leaves are given the same by goes_with.)"""
    for a in ("armR", "armL"):
        W[:, bi["body"]] += SHARE * W[:, bi[a]]; W[:, bi[a]] *= 1 - SHARE
    return W


def mimicedar(src, out, crown_=1.0):
    k = Kit(src, coat="leaf"); w = Wood(k)
    add_trunk(k, w, crown_ if crown_ > 0.8 else crown_ * 0.6); add_face(k); add_beard(k); add_belt(k)
    add_legs(k, w); add_arms(k, w)
    k.weigh = heavy
    k.build(voxel=0.0112, smooth=3, band=0.006, wband=0.032)
    n = unit(0.34, -1, 0.02); E = []
    for s in (1, -1):
        E.append((steady(k, np.array([0.051 * BROAD * 0.97 * s, -0.108 * DEEP, 0.8375]), n * (s, 1, 1), reach=0.0024), n * (s, 1, 1)))
    k.eye_states(lambda state: lay_eyes(k, state, E, (0.0395, 0.0285), ALMOND, eye, LID, INK, rimwide=1.17, shut=1.0, line=0.2, rings=24, segs=72, lift=0.001))
    g = crown_; foot = np.array([0, 0.008, 0.925])
    full = dict(low=0.92, cut=0.66, hollow=0.36) if g > 0.8 else dict(low=1.0, cut=0.8, hollow=0.2)      # (a small one sits down over the trunk's edge)
    crown(k, "crown", foot + (0, 0, 0.142 * g - (0 if g > 0.8 else 0.022)), np.array([0.238, 0.216, 0.19]) * g, "head", 0.036 if g > 0.8 else 0.032, 4, (0, -0.72, -0.86) if g > 0.8 else (0, -0.1, -1), **full)
    for side, (c, r) in CROWNS.items():
        crown(k, "crown" + side, c, r, "arm" + side, 0.035, 9 if side == "R" else 13, np.array(ARMS[side][-1]) - c)
    k.weigh = heavy
    k.build(voxel=0.021, smooth=2, band=0.007, wband=0.03, name="crowns")
    k.export(out)


if __name__ == "__main__":
    mimicedar(*args())
