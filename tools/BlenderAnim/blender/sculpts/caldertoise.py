# Caldertoise (No. 2776 of our own) sculpted from nothing on the skeleton and clips of the game's own export of it
# (sculptkit.py), the second time (2026-12-27):
#   blender --background --factory-startup --python sculpts/caldertoise.py -- <the export's Caldertoise.glb> <out.glb>
# From our drawing and its three views, measured in shares of the height: a heavy tortoise on four pillars under a whole
# volcano. The mountain is ONE solid cone of dark red stone (0.36 wide at its crater, 0.66 at its foot) in broad folds,
# its torn rim part of it and let down toward both of the game's cameras so that the lake of lava shows and runs over;
# its foot turns to black rock split by lit cracks, a dozen great slabs lie round it and nine splinters stand out of it.
# Low before it a clear head turned to one side: a hooked beak in an orange jaw, one great horn forward from the nose,
# one flat horn swept back over each small lit eye. Orange belly plates, black claws, a thick tail of spikes that curls up.
# Joints: body (0, 0, 0.336), arm (0.134, -0.034, 0.426), leg (0.09, 0, 0.202), tail (0, 0.09, 0.202), head (0, -0.045,
# 0.493): an upright skeleton under a beast on four legs, so its forelegs follow arm and its head follows head in part.
# Importable: Mountain (a cone with a torn crater and the places on its flank), strip (a lit crack or a run laid on it).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, hull, srgb, inside, smoothstep, unit, spline, tri, outward, sibling, args

g_ = sibling("glacirune"); Bird, ramp = g_.Bird, g_.ramp
cutout = sibling("totemsight").cutout; so = sibling("somnarna"); states = sibling("raitenko").states; eased = sibling("mephitarch").eased
seen = sibling("dryadeon").seen; tk = sibling("terrakhan"); crag, stony = tk.crag, tk.stony

HIDE, HIDEL, HIDED = "#762F2B", "#8D3F37", "#501F1E"
BELLY, BELLYL, BELLYD = "#BC6632", "#CE7A40", "#7E3D22"
ROCK, STONE, CLAW = ("#443836", "#62534F", "#2B2323"), ("#54433F", "#75625B", "#362A29"), ("#2C2425", "#524647", "#191415")
CONE, CONEL, CONED = "#6C2A24", "#8A3C31", "#421917"
PLATE = ("#A04E2C", "#C8703C", "#6B301F")
LAVA, HOT, INK = "#FA6A10", "#FF9A20", "#1A1011"
VOXEL = 0.0068
FRONT, BACK = 0.55, 0.55 - math.pi                                                         # where the two cameras stand, round from the front


# ---- the mountain ---------------------------------------------------------------------------------------------------
def wrap(d):
    return (np.asarray(d, float) + math.pi) % (2 * math.pi) - math.pi


class Mountain:
    """A cone of folded stone: at(a, v, off) is the place on its flank at the angle a round from the front, v from the rim (0) to the foot (1)."""

    def __init__(self, c0, c1, top, rt, rx, ry, foot, notches, seed=3, folds=9, teeth=11):
        rs = np.random.RandomState(seed); self.c0, self.c1, self.top, self.rt, self.rx, self.ry, self.foot, self.notches = np.array(c0, float), np.array(c1, float), top, rt, rx, ry, foot, notches
        self.A = 2 * math.pi * (np.arange(folds) + rs.uniform(-0.22, 0.22, folds)) / folds; self.H = rs.uniform(0.7, 1.15, folds); self.turn = rs.uniform(0, 6)
        self.T = rs.uniform(0.55, 1.15, teeth); self.teeth = teeth

    def let(self, a):
        return sum(np.exp(-(np.abs(wrap(a - q)) / w) ** 2.6) for q, _, w in self.notches)

    def rim(self, a):
        a = np.asarray(a, float); t = (a / (2 * math.pi) * self.teeth) % self.teeth; i = np.floor(t).astype(int) % self.teeth; f = t - np.floor(t)
        z = self.top + 0.034 * self.T[i] * np.clip(1 - np.abs(f - 0.5) / 0.42, 0, 1) ** 1.1 * (1 - 0.75 * np.clip(self.let(a), 0, 1))
        for q, d, w in self.notches:
            z = z - d * np.exp(-(np.abs(wrap(a - q)) / w) ** 2.6)
        return z

    def fold(self, a):
        return (self.H * np.exp(-(np.abs(wrap(np.asarray(a, float)[..., None] - self.A)) / 0.25) ** 1.7)).max(-1)

    def at(self, a, v, off=0.0):
        a, v = np.broadcast_arrays(np.asarray(a, float), np.asarray(v, float)); f = self.fold(a + 0.1 * np.sin(4 * v + self.turn)); q = np.clip(v, 0, 1) ** 1.12
        k = 1 + (0.06 + 0.13 * v) * (f - 0.6); c = self.c0 + (self.c1 - self.c0) * v[..., None]; z1 = self.rim(a)
        return np.stack([c[..., 0] + np.sin(a) * ((self.rt + (self.rx - self.rt) * q) * k + off), c[..., 1] - np.cos(a) * ((self.rt + (self.ry - self.rt) * q) * k + off), z1 + (self.foot(a) - z1) * v], -1)

    def normal(self, a, v):
        e = 1e-3; x = self.at(a + e, v) - self.at(a - e, v); y = self.at(a, v - e) - self.at(a, v + e); n = np.cross(x, y); return n / np.linalg.norm(n, axis=-1, keepdims=True)

    def solid(self, n=176, m=36):
        a = 2 * math.pi * np.arange(n) / n; V, C = [], []; self.V = np.linspace(0, 1, m)
        for r, dz, c in ((0.7, -0.075, "#8E3416"), (0.8, -0.03, "#D2571E"), (0.93, 0.0, "#A94424")):
            z = self.rim(a) + dz; V.append(np.stack([self.c0[0] + np.sin(a) * self.rt * r, self.c0[1] - np.cos(a) * self.rt * r, z], -1)); C.append(np.tile(srgb(c), (n, 1)))
        for v in self.V:
            P = self.at(a, np.full(n, v)); f = self.fold(a + 0.1 * np.sin(4 * v + self.turn)); c = ramp(np.clip(f, 0, 1.1), [(0, CONED), (0.35, CONE), (0.75, CONE), (1.05, CONEL)])
            e = 0.6 * np.exp(-(v / 0.1) ** 2); c = c * (1 - e) + srgb("#B24A28") * e
            d = (smoothstep(0, 0.02, v - 0.63 - 0.075 * tri(a / (2 * math.pi) * 9 + 0.3) - 0.03 * tri(a / (2 * math.pi) * 21)))[:, None]; C.append(c * (1 - d) + ramp(np.clip(f, 0, 1.1), [(0, ROCK[2]), (0.5, ROCK[0]), (1.05, ROCK[1])]) * d); V.append(P)
        k = len(V); V = np.concatenate(V + [[[*self.c0[:2], self.top - 0.1]], [[*self.c1[:2], float(self.foot(np.array(0.0))) - 0.05]]])
        F = [[i * n + j, i * n + (j + 1) % n, i * n + n + (j + 1) % n, i * n + n + j] for i in range(k - 1) for j in range(n)] + [[k * n, (j + 1) % n, j] for j in range(n)] + [[k * n + 1, k * n - n + j, k * n - n + (j + 1) % n] for j in range(n)]
        return outward((V, F)), np.concatenate(C + [srgb(LAVA)[None], srgb(CONED)[None]])


def strip(M, A, Q, W, high=0.0045, before=None):
    """A run of lava or a lit crack: a low rounded ribbon laid on the mountain along the angles A and heights Q, W its half
    widths. before: places it comes from (point, normal, half width), out of the lake and over the rim."""
    P, N = M.at(A, Q), M.normal(A, Q); W = np.asarray(W, float) * np.ones(len(P))
    if before:
        P = np.vstack([[q[0] for q in before], P]); N = np.vstack([[unit(*q[1]) for q in before], N]); W = np.concatenate([[q[2] for q in before], W])
    T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); S = np.cross(N, T); S /= np.linalg.norm(S, axis=1, keepdims=True)
    sec = [(-1, 0.0), (-0.6, 0.72), (0, 1.0), (0.6, 0.72), (1, 0.0), (0.8, -1.6), (-0.8, -1.6)]; m, n = len(sec), len(P)
    V = np.array([P[i] + S[i] * u * W[i] + N[i] * h * high for i in range(n) for u, h in sec]); F = [[i * m + j, i * m + (j + 1) % m, i * m + m + (j + 1) % m, i * m + m + j] for i in range(n - 1) for j in range(m)] + [list(range(m))[::-1], [(n - 1) * m + j for j in range(m)]]
    return outward((V, F))


def foot(a):
    c = np.cos(a); return 0.25 + 0.078 * np.clip(c, 0, 1) ** 1.6 - 0.016 * np.clip(-c, 0, 1)


CY, RX, RY = 0.014, 0.19, 0.2


def add_mountain(b):
    M = Mountain((0, 0.0, 0), (0, CY, 0), 0.552, 0.104, RX, RY, foot, ((FRONT, 0.026, 0.62), (BACK, 0.026, 0.62))); shp, C = M.solid(144, 32); b.add("mountain", shp, None, "body", tint=C, fuse=False)
    V, F = outward(ell((0, 0, 0.52), (0.094, 0.094, 0.02), sub=4)); r = np.hypot(V[:, 0], V[:, 1]) / 0.094
    b.add("lake", (V, F), None, "body", tint=ramp(r + 0.12 * np.sin(60 * V[:, 0]) * np.cos(50 * V[:, 1]), [(0, "#FFC23C"), (0.5, HOT), (1, LAVA)]), fuse=False, glow=HOT)
    # the lava that comes over the two low places, a broad run and a lesser one on each side of it
    n = 0
    for q in (FRONT, BACK):
        for da, v0, v1, w, way in ((0.1, 0.0, 0.62, 0.0175, 0.16), (-0.46, 0.0, 0.34, 0.0105, -0.12), (0.72, 0.1, 0.56, 0.0095, 0.1), (-0.95, 0.12, 0.5, 0.009, -0.1)):
            t = np.linspace(0, 1, 15); A = q + da + way * np.sin(4.6 * t) * t ** 0.7; Q = np.clip(v0 + (v1 - v0) * t, 0.0, 1); W = w * np.interp(t, [0, 0.12, 0.3, 0.7, 1], [1.5, 1.0, 0.6, 0.42, 0.1] if v0 < 0.05 else [0.1, 0.7, 1.0, 0.7, 0.1])
            o = np.array([math.sin(q + da), -math.cos(q + da), 0]); z = float(M.rim(np.array(q + da))); up = np.array([0, 0, 1.0])
            shp = strip(M, A[1:], Q[1:], W[1:], before=[(o * 0.056 + up * 0.528, up, w * 1.7), (o * 0.082 + up * max(z + 0.005, 0.531), up + o * 0.25, w * 1.6), (o * 0.1 + up * (z + 0.004), up + o, w * 1.45)] if v0 < 0.05 else None); b.add(f"run{n}", shp, None, "body", tint=ramp((shp[0][:, 2] - 0.3) / 0.22, [(0, "#F0560F"), (0.6, LAVA), (1, HOT)]), fuse=False, glow=LAVA)
            n += 1
    # lit cracks between the plates of black rock round its foot
    for i, (a, v0, v1, w, s) in enumerate(((0.12, 0.62, 0.95, 0.0062, 1), (0.95, 0.6, 0.95, 0.0074, -1), (1.55, 0.56, 0.95, 0.0074, 1), (2.45, 0.62, 0.95, 0.0074, -1), (-0.62, 0.64, 0.95, 0.0068, 1), (-1.35, 0.58, 0.95, 0.0074, -1), (-2.2, 0.6, 0.95, 0.0074, 1), (-2.95, 0.6, 0.95, 0.0074, -1))):
        t = np.array([0, 0.24, 0.27, 0.55, 0.58, 1.0]); A = a + s * np.array([-0.05, 0.05, 0.055, -0.045, -0.05, 0.05]); P = np.stack([np.interp(np.linspace(0, 1, 19), t, A), v0 + (v1 - v0) * np.linspace(0, 1, 19)], 1)
        b.add(f"crack{i}", strip(M, P[:, 0], P[:, 1], w * np.interp(np.linspace(0, 1, 19), [0, 0.3, 1], [0.3, 1, 0.75])), LAVA, "body", fuse=False, glow=LAVA)
        t = np.linspace(0, 1, 8); b.add(f"branch{i}", strip(M, A[2] + s * 0.24 * t, v0 + (v1 - v0) * (0.27 + 0.12 * t), w * 0.8 * (1 - 0.75 * t)), LAVA, "body", fuse=False, glow=LAVA)
    # the slabs round its foot
    m = 13
    for i in range(m):
        a = 2 * math.pi * (i + 0.5) / m + 0.03 * math.sin(5 * i); o = np.array([math.sin(a), -math.cos(a), 0]); c = np.array([0, CY, 0]) + o * (RX + 0.013, RY + 0.013, 0) + (0, 0, float(foot(np.array(a))) - 0.008)
        e = 0.12; x = np.array([math.cos(a) * RX, math.sin(a) * RY, (float(foot(np.array(a + e))) - float(foot(np.array(a - e)))) / (2 * e)]); x = unit(*x); nr = unit(*(o + (0, 0, 0.5))); y = unit(*np.cross(nr, x)); y = y * np.sign(y[2]); nr = unit(*np.cross(x, y)); nr = nr * np.sign(nr @ o)
        w, h = 0.06 * (1 + 0.08 * math.sin(3 * i)), 0.037 * (1 + 0.1 * math.sin(2 * i + 1)); O = [(-1.0, 0.1), (-0.72, 0.85), (0.1, 1.05), (0.8, 0.75), (1.0, -0.05), (0.62, -0.95), (-0.55, -1.0)]
        pts = [c + x * u * w * g + y * v * h * g + nr * z for g, z in ((1.0, -0.02), (1.0, 0.006), (0.74, 0.023)) for u, v in O]; stony(b, f"slab{i}", hull(pts, merge=7.0), ROCK, "body")
    # nine splinters standing out of it, the greatest where both cameras see them against the sky
    for i, (a, v, L, r, lean) in enumerate(((2.05, 0.78, 0.145, 0.037, 0.62), (-1.05, 0.78, 0.135, 0.035, 0.62), (1.18, 0.84, 0.12, 0.031, 0.45), (-2.0, 0.8, 0.15, 0.034, 0.6), (0.5, 0.86, 0.088, 0.027, 0.35), (-0.36, 0.86, 0.075, 0.025, 0.3), (2.85, 0.84, 0.1, 0.029, 0.5), (-2.62, 0.86, 0.09, 0.027, 0.5), (1.62, 0.9, 0.085, 0.026, 0.8))):
        p = M.at(np.array([a]), np.array([v]))[0]; o = np.array([math.sin(a), -math.cos(a), 0]); d = unit(*(o * lean + (0, 0, 1)))
        crag(b, f"splinter{i}", [p - d * 0.03 - o * 0.014, p + d * L * 0.25, p + d * L * 0.65 + (0, 0, 0.004), p + d * L + o * L * 0.03 + (0, 0, 0.012)], [r, r * 1.0, r * 0.52, 0.0018], ROCK, "body", seg=5, seed=i + 60, flat=0.75, rough=0.1)


# ---- the beast ------------------------------------------------------------------------------------------------------
#        side: shoulder, elbow, wrist, foot; hip, knee, ankle, foot (x outward)
FORE = {1: [(0.128, -0.118, 0.215), (0.17, -0.125, 0.155), (0.184, -0.146, 0.085), (0.187, -0.162, 0.028)], -1: [(0.128, -0.128, 0.215), (0.168, -0.15, 0.155), (0.18, -0.182, 0.085), (0.183, -0.202, 0.028)]}
HIND = {1: [(0.105, 0.115, 0.175), (0.148, 0.112, 0.138), (0.16, 0.138, 0.075), (0.163, 0.118, 0.026)], -1: [(0.105, 0.125, 0.175), (0.148, 0.132, 0.138), (0.16, 0.162, 0.075), (0.163, 0.144, 0.026)]}
TAIL = [(0.0, 0.1, 0.152), (0.035, 0.172, 0.112), (0.095, 0.222, 0.105), (0.152, 0.236, 0.145), (0.188, 0.236, 0.22), (0.192, 0.222, 0.3), (0.2, 0.214, 0.36), (0.22, 0.22, 0.41)]
TURN, NOD, BIG = math.radians(27), math.radians(5), 1.1
HC = np.array([-0.042, -0.242, 0.236])
_c, _s, _p, _q = math.cos(TURN), math.sin(TURN), math.cos(NOD), math.sin(NOD)
AX = np.array([[_c, -_s, 0], [-_s * _p, -_c * _p, -_q], [-_s * _q, -_c * _q, _p]])          # the head's own ways: to its left (+u), forward, up


def h(p):
    """A place on the head, (u aside, f forward, v up) in the drawing's size, in the model."""
    return HC + (np.asarray(p, float) * BIG) @ AX


def way(d):
    return np.asarray(d, float) @ AX


def own(P):
    return ((np.asarray(P, float) - HC) @ AX.T) / BIG


def hell(c, r, rot=(0, 0, 0), **kw):
    V, F = ell(c, r, rot=rot, **kw); return outward((h(V), F))


def htube(pts, radii, **kw):
    V, F = tube(pts, radii, **kw); return outward((h(V), F))


def add_body(k):
    k.add("trunk", tube([(0, -0.165, 0.225), (0, -0.06, 0.204), (0, 0.05, 0.198), (0, 0.108, 0.188)], [0.105, 0.12, 0.12, 0.096], seg=28), HIDE, "body")
    k.add("chest", ell((0, -0.172, 0.21), (0.125, 0.075, 0.1)), HIDE, "body")
    k.add("dome", ell((0, CY, 0.265), (0.15, 0.165, 0.05)), HIDE, "body")
    k.add("neck", tube([(0, -0.11, 0.24), (-0.014, -0.175, 0.24), h((0, -0.03, -0.002))], [0.09, 0.08, 0.068], seg=24), HIDE, "head")
    for s, side in ((1, "R"), (-1, "L")):
        m = np.array([s, 1, 1.0]); A, B, W, P = (np.array(q) * m for q in FORE[s])
        k.add("shoulder" + side, ell(A + (0, 0, -0.006), (0.066, 0.074, 0.072)), HIDE, "arm" + side)
        k.add("fore" + side, tube([A, B, W, P + (0, 0.012, 0.034)], [0.068, 0.063, 0.057, 0.058], seg=22), HIDE, "arm" + side)
        k.add("paw" + side, ell(P, (0.066, 0.068, 0.029)), HIDE, "arm" + side)
        A, B, W, P = (np.array(q) * m for q in HIND[s])
        k.add("thigh" + side, ell(A + (0.014 * s, 0, -0.01), (0.07, 0.086, 0.076)), HIDE, "leg" + side)
        k.add("hind" + side, tube([A, B, W, P + (0, 0.014, 0.032)], [0.07, 0.066, 0.054, 0.054], seg=22), HIDE, "leg" + side)
        k.add("hpaw" + side, ell(P, (0.06, 0.066, 0.027)), HIDE, "leg" + side)
    k.add("tail", tube(TAIL, [0.078, 0.071, 0.063, 0.053, 0.042, 0.031, 0.02, 0.005], seg=22), HIDE, "tail")
    on = ["trunk", "chest"]
    belly = lambda P: inside(P[:, 2] - 0.168 - 0.05 * np.clip((-0.1 - P[:, 1]) / 0.08, 0, 1.3) + 0.8 * np.clip(np.abs(P[:, 0]) - 0.075, 0, 1), 0.004)
    k.paint(belly, BELLY, on=on)
    k.paint(lambda P: 0.7 * belly(P) * (P[:, 1] > -0.18) * np.maximum(inside(np.abs((P[:, 1] / 0.075 + 0.2) % 1 - 0.5) * 0.075 - 0.0028, 0.003), inside(np.abs(np.abs(P[:, 0]) - 0.043) - 0.0026, 0.003)), BELLYD, on=on)
    # the throat, and the underside of the tail
    k.paint(lambda P: inside(P[:, 2] - 0.198 + 0.25 * (P[:, 1] + 0.16), 0.004) * (P[:, 1] < -0.1), BELLY, on=["neck"])
    L = spline(TAIL, n=80); T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); mid = np.array([0.1, 0.09, 0.32])
    def under(P):
        i = np.argmin(((P[:, None] - L[None]) ** 2).sum(2), axis=1); q = P - L[i]; w = L[i] - mid; w = w - T[i] * (w * T[i]).sum(1, keepdims=True); w /= np.maximum(np.linalg.norm(w, axis=1, keepdims=True), 1e-9); q /= np.maximum(np.linalg.norm(q, axis=1, keepdims=True), 1e-9); return (q * w).sum(1), i / 79
    k.paint(lambda P: smoothstep(0.5, 0.6, under(P)[0]) * smoothstep(0.08, 0.16, under(P)[1]), BELLY, on=["tail"])
    k.paint(lambda P: 0.6 * smoothstep(0.5, 0.6, under(P)[0]) * smoothstep(0.08, 0.16, under(P)[1]) * inside(np.abs((under(P)[1] * 11) % 1 - 0.5) - 0.05, 0.05), BELLYD, on=["tail"])
    k.paint(lambda P: 0.5 * inside(P[:, 2] - 0.04, 0.03), HIDED, on=["fore", "hind", "paw", "hpaw"])


def add_head(k):
    k.add("skull", hell((0, -0.008, 0.006), (0.063, 0.072, 0.05)), HIDE, "head")
    k.add("snout", htube([(0, 0.02, 0.008), (0, 0.068, 0.002), (0, 0.1, -0.012)], [0.049, 0.043, 0.031], seg=22), HIDE, "head")
    k.add("beak", hell((0, 0.119, -0.032), (0.02, 0.016, 0.029), rot=(24, 0, 0)), HIDE, "head")
    k.add("jaw", htube([(0, -0.02, -0.034), (0, 0.04, -0.044), (0, 0.092, -0.05)], [0.046, 0.036, 0.023], seg=20), BELLY, "head")
    for s, n in ((1, "R"), (-1, "L")):
        k.add("cheek" + n, hell((0.043 * s, -0.012, -0.016), (0.025, 0.036, 0.032)), HIDE, "head")
        k.add("browmass" + n, htube([(0.022 * s, 0.076, 0.03), (0.038 * s, 0.046, 0.038), (0.046 * s, 0.01, 0.04)], [0.011, 0.0165, 0.019], seg=14), HIDE, "head")
    def lip(P):
        q = own(P); f, v = q[:, 1], q[:, 2]; return inside(v + np.interp(f, [-0.05, -0.02, 0.02, 0.06, 0.1, 0.135], [0.036, 0.018, 0.013, 0.012, 0.018, 0.024]) - 0.003 * tri(f / 0.03), 0.003) * smoothstep(-0.05, -0.035, f)
    k.paint(lip, BELLY, on=["snout", "cheek", "skull", "beak", "jaw"])
    k.paint(lambda P: 0.55 * inside(own(P)[:, 2] + 0.062, 0.014), BELLYD, on=["jaw"])


def add_face(b, tree):
    # the one great horn of its nose, forward and up, lit toward its point
    L = spline([(0, 0.068, 0.022), (0, 0.104, 0.054), (0, 0.136, 0.094), (0, 0.158, 0.138), (0, 0.17, 0.184)], n=18); V, F = tube(L, 0.036 * np.interp(np.linspace(0, 1, 18), [0, 0.2, 0.5, 0.8, 1], [1.0, 0.9, 0.62, 0.3, 0.03]), seg=18, per=1); t = np.argmin(((V[:, None] - L[None]) ** 2).sum(2), 1) / 17
    b.add("horn", outward((h(V), F)), None, "head", tint=ramp(t, [(0, "#8A3F24"), (0.22, "#BE6330"), (0.7, "#DE8342"), (1, "#EDA863")]), fuse=False, surface="scales")
    for s in (1, -1):
        m = np.array([s, 1, 1.0]); H = lambda *P: [h(np.array(p) * m) for p in P]
        # one flat horn over each eye, swept back
        crag(b, f"browhorn{s}", H((0.03, 0.062, 0.041), (0.045, 0.03, 0.05), (0.058, -0.008, 0.064), (0.07, -0.044, 0.084), (0.076, -0.07, 0.106)), np.array([0.009, 0.0185, 0.0215, 0.0145, 0.0012]) * BIG, PLATE, "head", seg=6, seed=4, flat=0.62, rough=0.05)
        crag(b, f"cheekhorn{s}", H((0.052, -0.004, -0.018), (0.079, -0.036, -0.02), (0.1, -0.078, -0.004)), np.array([0.019, 0.0155, 0.0012]) * BIG, STONE, "head", seg=5, seed=14, flat=0.7, rough=0.06)
        crag(b, f"jowl{s}", H((0.044, 0.0, -0.044), (0.066, -0.028, -0.053), (0.082, -0.06, -0.05)), np.array([0.0155, 0.0125, 0.001]) * BIG, STONE, "head", seg=5, seed=20, flat=0.8, rough=0.06)
        at = seen(tree, h(np.array((0.03, 0.09, 0.008)) * m), way(np.array((0.8, 0.6, 0.12)) * m), up=way((0, 0, 1)))
        b.add(f"nostril{s}", cutout(at, [(0.0085 * math.cos(t) * BIG, 0.0055 * math.sin(t) * BIG - 0.003 * math.cos(t) * s) for t in np.linspace(0, 2 * math.pi, 14, endpoint=False)], 0.0022, 0.006, 0.006), INK, "head", fuse=False)
        at = seen(tree, h(np.array((0.04, 0.05, -0.03)) * m), way(np.array((1.0, 0.3, 0.0)) * m), up=way((0, 0, 1)))
        # u runs to the right of whoever looks: backward along the head on its left side, forward on its right
        O = [(-0.062, 0.017), (-0.044, 0.004), (-0.026, 0.0105), (-0.008, 0.002), (0.01, 0.0075), (0.03, -0.004), (0.052, -0.001), (0.07, -0.012)]
        b.add(f"mouth{s}", cutout(at, so.stroke([(u * BIG * -s, v * BIG) for u, v in O], 0.0052), 0.002, 0.006, 0.01), INK, "head", fuse=False)
    # a low crest of scales down its brow and neck
    for i, (p, r, l) in enumerate((((0, -0.03, 0.048), 0.017, 0.034), ((0, -0.075, 0.05), 0.02, 0.042))):
        crag(b, f"crest{i}", [h(p) - way((0, 0, 0.01)), h(p) + way((0, -0.4, 1)) * l * 0.5, h(p) + way((0, -0.9, 1)) * l], np.array([r, r * 0.7, 0.001]) * BIG, STONE, "head", seg=5, seed=i + 3, flat=0.7, rough=0.06)


def add_stones(b, tree):
    for s, side in ((1, "R"), (-1, "L")):
        A, B, W, P = (np.array(q) * (s, 1, 1) for q in FORE[s])
        # plates on the shoulder, laid close like cobbles
        c = A + (0, -0.02, -0.02); at = seen(tree, c, (0.9 * s, -0.42, 0.12))
        for i, (u, v, w) in enumerate(((-0.004, 0.03, 0.0215), (0.034, 0.02, 0.017), (-0.036, 0.014, 0.0165), (0.012, -0.013, 0.0185), (-0.022, -0.022, 0.0145), (0.041, -0.018, 0.0125))):
            O = [(u * s + w * g * math.cos(q + 0.3 * i), v + w * 1.05 * g * math.sin(q + 0.3 * i)) for q, g in zip(np.linspace(0, 2 * math.pi, 7)[:-1], (1, 0.9, 1.06, 0.95, 1.04, 0.92))]
            V, F = cutout(at, O, 0.0075, 0.014, 0.02); b.add(f"cobble{side}{i}", (V, F), STONE[0], "arm" + side, fuse=False)
        # three crystals up the front of the shin
        for i, (deg, z, L, r) in enumerate(((20, 0.072, 0.115, 0.03), (62, 0.066, 0.082, 0.025), (-22, 0.066, 0.078, 0.024))):
            a = math.radians(deg); d = np.array([math.sin(a) * s, -math.cos(a), 0]); c = np.array([W[0], np.interp(z, [0.028, 0.085, 0.165], [P[1] + 0.012, W[1], B[1]]), z]); q = tree.ray_cast(Vector(c + d * 0.3), Vector(-d)); p = np.array(q[0])
            crag(b, f"shin{side}{i}", [p - d * 0.016 - (0, 0, 0.014), p + d * 0.004 + (0, 0, L * 0.22), p + d * 0.013 + (0, 0, L * 0.6), p + d * 0.022 + (0, 0, L)], [r * 0.7, r, r * 0.62, 0.0012], STONE, "arm" + side, seg=5, seed=i + 11, flat=0.72, rough=0.07)
        for nm, bone, c, g in (("claw", "arm", P, 1.0), ("hclaw", "leg", np.array(HIND[s][3]) * (s, 1, 1), 0.88)):
            for j, dx in enumerate((-0.042, 0.0, 0.042)):
                p = c + np.array([dx * g, -0.046 * g + 9 * dx * dx, 0.004]); w = unit(dx * 7, -1, 0)
                crag(b, f"{nm}{side}{j}", [p - w * 0.012, p + w * 0.018 * g + (0, 0, 0.004), p + w * 0.044 * g - (0, 0, 0.006), p + w * 0.066 * g - (0, 0, 0.029)], np.array([0.017, 0.0195, 0.014, 0.0014]) * g, CLAW, bone + side, seg=7, seed=j, flat=0.9, rough=0.03)
    # one row of great spikes along the back of the tail, a lesser one down each flank
    L = spline(TAIL, n=80); T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); mid = np.array([0.1, 0.09, 0.32]); n = 0
    for t, g in ((0.16, 0.95), (0.28, 1.05), (0.4, 1.05), (0.52, 1.0), (0.64, 0.9), (0.75, 0.75), (0.85, 0.55)):
        i = int(t * 79); w = mid - L[i]; w = unit(*(w - T[i] * (w @ T[i]))); x = np.cross(T[i], w)
        for a in (-60, 0, 60):
            q = math.radians(a); d = w * math.cos(q) + x * math.sin(q); f = tree.ray_cast(Vector(L[i] + d * 0.13), Vector(-d)); p = np.array(f[0]) if f[0] is not None else L[i]; l = (0.058 if a == 0 else 0.05) * g; r = (0.022 if a == 0 else 0.02) * g
            crag(b, f"spike{n}", [p - d * 0.012, p + d * l * 0.4 + T[i] * l * 0.14, p + d * l * (1 if a == 0 else 0.8) + T[i] * l * (0.4 if a == 0 else 1.0)], [r, r * 0.74, 0.001], ROCK, "tail", seg=5, seed=n + 7, flat=0.8, rough=0.07); n += 1


EYE = [(-1.12, -0.55), (-0.5, -0.05), (0.15, 0.34), (0.8, 0.7), (1.1, 0.55), (0.88, -0.32), (0.3, -0.85), (-0.45, -0.98)]


class Spot(so.Face):
    """A place on the turned head: u outward and v up of it on either side."""

    def __init__(self, tree, p, n, s):
        m = np.array([s, 1, 1.0]); self.n = way(unit(*(np.array(n, float) * m))); self.p = h(np.array(p, float) * m); up = way((0, 0, 1.0)); x = unit(*np.cross(up, self.n)); self.y = np.cross(self.n, x); self.x = x * (np.sign(x @ way((s, 0, 0))) or 1)
        self.at = so.caster(tree, lambda u, v: (self.p + self.x * u + self.y * v + self.n * 0.25, -self.n))


def caldertoise(src, out):
    k = Kit(src, coat="skin"); b = Bird(k)
    add_body(k); add_head(k)
    tree = b.skin(VOXEL, 4)
    add_mountain(b); add_face(b, tree); add_stones(b, tree)
    ob = b.build(voxel=VOXEL, smooth=4, band=0.006, wband=0.04)
    P, F, _ = k.surfaces[k.name]; tree = BVHTree.FromPolygons(P.tolist(), F); half = (0.0205, 0.0145)
    O = [(u * half[0], v * half[1]) for u, v in spline([(*q, 0) for q in EYE], per=4, closed=True)[:, :2]]; big = lambda g: [(u * g, v * g) for u, v in O]
    slit = [(0.16 * half[0] * math.cos(t) - 0.001, 0.62 * half[1] * math.sin(t) - 0.001) for t in np.linspace(0, 2 * math.pi, 14, endpoint=False)]
    iris = lambda u, v: ramp(np.hypot(u / half[0], v / half[1]), [(0, "#FFE37A"), (0.45, "#FFC02E"), (1, "#F2700F")])
    was = {o.name for o in bpy.data.objects}
    def lay(state):
        for s in (1, -1):
            f = Spot(tree, (0.041, 0.05, 0.0145), (0.8, 0.56, 0.08), s)
            so.eye(b, f, f"eye{s}", state, [(big(1.34), INK, None, 0.0025), (big(1.0), iris, "#FFB020", 0.0045), (slit, "#5A1608", None, 0.006)], half, "#F0A050" if state in ("Shut", "Squeeze", "Smile") else INK, brow=(0.3, 0.55), line=0.42, fine=0.009, width=1.08)
    states(b, lay)
    for o in [ob] + [o for o in bpy.data.objects if o.name not in was and o.type == "MESH"]:
        for bone, share in (("armR", 0.28), ("armL", 0.28), ("head", 0.42), ("tail", 0.7), ("legR", 0.55), ("legL", 0.55)):
            eased(o, bone, "body", share)
    k.export(out)


if __name__ == "__main__":
    caldertoise(*args())
