# Auroramoth (No. 2873 of our own, grown from Frosmoth) sculpted again from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/auroramoth.py -- <the export's Auroramoth.glb> <out.glb>
# From its drawing (references/pokemon/ours_Auroramoth_art.png) and its three views: a fat silk moth of the snows. Its body is one
# great mass of white fur: a hump of a breast, a ruff in broad pointed folds that comes up to the eyes and falls to a point
# before, a heavy ringed belly that hangs back in a shaggy coat; a small face set in it, two dark violet eyes aslant and a
# blunt grey nose; stout furred arms and legs with claws of ice; two fern fronds of frost for antennae; and two pairs of wings
# of pale ice, rimed at the front edge and hung with icicles, each with a winding band of the northern lights in it.
# The fur is smooth masses under a few falls of broad locks (huggrizzle.tier), never a coat of tufts. The wings are outlines in
# the drawing's own pixels, raised a little and swept 24 degrees back, so that both show and the body fills its cell; their
# light is colours of the wing's own points, and the faces it lies on glow.
# Joints: body (0, 0, 0.255), wing (0.042, -0.01, 0.287), head (0, -0.084, 0.297).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, unit, spline, outward, sibling, args

g = sibling("glacirune"); Bird, ramp = g.Bird, g.ramp
tier = sibling("huggrizzle").tier; cushion = sibling("froslass").cushion; ex = sibling("excavabbit"); ease_wings = sibling("ocellwing").ease_wings

FUR, FUR_LT, FUR_DK, FUR_DP = "#BDCEDE", "#D0DDE8", "#94ACC4", "#7893B0"
TONES = (FUR_DK, FUR, FUR_LT)
ICE, ICE_LT, ICE_DK, RIME, VEIN = "#A9D3E6", "#C3E3EF", "#86B8D3", "#E0EDF4", "#7FB0CC"
GREEN, TEAL, VIOLET, HAZE = "#5CF08C", "#55C9A0", "#6E48B8", "#9A8FD6"
BARB, BARB_LT, STEM = "#8DBFD6", "#BFE0EC", "#5E93B3"
CLAW, CLAW_LT, NOSE, EYE, SHEEN, INK = "#86CBE2", "#C8EAF4", "#8FA9BE", "#30245C", "#8E7FD0", "#17112E"
Q = 0.00096


def zz(Y):
    return (665 - np.asarray(Y, float)) * Q + 0.03


# ==== the body: one great soft mass =============================================================================================
BELLY = [(0.018, 0.262, 0.08, 0.07), (0.044, 0.21, 0.092, 0.08), (0.076, 0.158, 0.092, 0.08), (0.106, 0.108, 0.078, 0.068), (0.126, 0.07, 0.053, 0.047), (0.136, 0.044, 0.02, 0.02)]     # y, z, half width, half depth


def belly(a, t, lift=0.0):
    """A place on the belly: a in degrees round it (0 before, 180 behind), t down its length (0..1), lift off it."""
    a, t, lift = np.broadcast_arrays(np.asarray(a, float), np.asarray(t, float), np.asarray(lift, float)); B = np.array(BELLY); k = np.linspace(0, 1, 41); P = spline([(y, z, w) for y, z, w, _ in B], n=41); D = spline([(y, z, d) for y, z, _, d in B], n=41)[:, 2]
    T = np.gradient(P[:, :2], axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); f = lambda A: np.interp(np.clip(t, 0, 1), k, A); y, z, w, d, ty, tz = f(P[:, 0]), f(P[:, 1]), f(P[:, 2]), f(D), f(T[:, 0]), f(T[:, 1]); r = np.radians(a); c = -np.cos(r) * (d + lift); over = np.clip(t - 1, 0, 1) * 0.12
    return np.stack([np.sin(r) * (w + lift), y - c * tz + ty * over, z + c * ty + tz * over], -1)


def add_body(b):
    A = lambda n, s, bone="body", c=FUR, **kw: b.add(n, s, c, bone, **kw)
    A("breast", ell((0, -0.008, 0.306), (0.098, 0.088, 0.106), sub=5)); A("bib", ell((0, -0.058, 0.28), (0.078, 0.064, 0.078)))
    a = np.linspace(0, 360, 36, endpoint=False); T = np.linspace(0, 1, 26); V = np.vstack([belly(a, t) for t in T] + [np.array([[0, BELLY[0][0], BELLY[0][1] + 0.02], [0, BELLY[-1][0] + 0.004, BELLY[-1][1] - 0.012]])]); n = 36
    F = [[i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j] for i in range(25) for j in range(n)] + [[(j + 1) % n, j, 26 * n] for j in range(n)] + [[25 * n + j, 25 * n + (j + 1) % n, 26 * n + 1] for j in range(n)]
    A("belly", outward((V, F)))
    A("skull", ell((0, -0.086, 0.348), (0.05, 0.046, 0.042)), "head"); A("cheeks", ell((0, -0.082, 0.318), (0.062, 0.05, 0.04)), "head")
    A("puff", ell((0.026, -0.1, 0.3), (0.031, 0.031, 0.027), rot=(0, 20, 0)), "head", FUR_LT, mirror=True)                            # what the ruff bows over under either eye
    A("muzzle", ell((0, -0.126, 0.336), (0.0145, 0.018, 0.02), rot=(-20, 0, 0)), "head", NOSE)
    # the arms folded before the breast, the legs hanging under it, each two fat furred joints
    A("arm", tube(ARM, [0.026, 0.0235, 0.02, 0.0125], seg=20), mirror=True); A("thigh", tube(THIGH, [0.034, 0.03, 0.021], seg=20), mirror=True); A("shin", tube(SHIN, [0.019, 0.0165, 0.013], seg=20), mirror=True)
    spike = lambda n, p, e, r: A(n, tube([p, (np.array(p) + e) / 2 + (0, 0, 0.001), e], [r, r * 0.66, 0.001], seg=12, per=5), mirror=True)          # the fur's points at the elbow, the knee and the ankle
    for i, (p, e, r) in enumerate((((0.1, -0.066, 0.232), (0.124, -0.05, 0.206), 0.018), ((0.094, -0.082, 0.216), (0.108, -0.074, 0.18), 0.017), ((0.08, -0.062, 0.166), (0.094, -0.036, 0.142), 0.017), ((0.09, -0.056, 0.112), (0.102, -0.036, 0.09), 0.012), ((0.074, -0.064, 0.108), (0.074, -0.076, 0.078), 0.011), ((0.072, -0.104, 0.2), (0.074, -0.1, 0.17), 0.014))):
        spike(f"tuft{i}", np.array(p), np.array(e), r)


def paint_body(b):
    b.paint(lambda P: 0.75 * smoothstep(0.24, 0.12, P[:, 2]), FUR_DK, on=["breast", "bib", "belly"])
    def rings(P):                                                                  # the belly's soft folds, under the arms
        T = np.linspace(0, 1, 60); C = belly(0, T, 0.0) + (belly(180, T, 0.0) - belly(0, T, 0.0)) / 2; D = belly(0, T); d = np.linalg.norm(P[:, None, 1:] - D[None, :, 1:], axis=2); t = T[d.argmin(1)]
        return 0.85 * np.max([smoothstep(0.034, 0.012, np.abs(t - q)) for q in (0.38, 0.6, 0.8)], 0) * (P[:, 1] < np.interp(t, T, C[:, 1]) + 0.02)
    b.paint(rings, FUR_DP, on=["belly"])
    b.paint(lambda P: smoothstep(0.336, 0.346, P[:, 2]), FUR_LT, on=["muzzle"])
    b.paint(lambda P: 0.55 * smoothstep(0.336, 0.372, P[:, 2]), FUR_LT, on=["skull"])
    b.paint(lambda P: 0.6 * smoothstep(0.0, 1.0, (0.2 - P[:, 2]) / 0.03) * smoothstep(-0.07, -0.04, P[:, 1]), FUR_DK, on=["thigh"])


# ==== the coat ==================================================================================================================
#            before (y, z) | at the sides (x, y, z) | behind (y, z), for where each fall begins, what it bows over and where it ends
FALLS = {"ruff": ([(-0.116, 0.329), (0.036, -0.074, 0.342), (-0.03, 0.39)], [(-0.172, 0.318), (0.136, -0.062, 0.374), (0.066, 0.468)], [(-0.134, 0.222), (0.122, -0.03, 0.268), (0.134, 0.288)]),
         "mantle": ([(-0.1, 0.26), (0.084, -0.02, 0.3), (0.04, 0.34)], [(-0.142, 0.235), (0.134, -0.004, 0.282), (0.124, 0.36)], [(-0.104, 0.176), (0.114, 0.006, 0.204), (0.142, 0.214)])}


def fall_at(name):
    A, B, C = (tuple(np.array((0.0, *q) if len(q) == 2 else q, float) for q in R) for R in FALLS[name])
    def S(u, s):
        r = 2 * math.pi * np.asarray(u, float); s = np.asarray(s, float); c, n = np.cos(r), np.sin(r); w = [np.clip(c, 0, 1) ** 2, n ** 2, np.clip(-c, 0, 1) ** 2]; P = []
        for F_, S_, B_ in (A, B, C):
            P.append(np.stack([n * S_[0], w[0] * F_[1] + w[1] * S_[1] + w[2] * B_[1], w[0] * F_[2] + w[1] * S_[2] + w[2] * B_[2]], -1))
        s = s[..., None]; V = P[0] * (1 - s) ** 2 + 2 * P[1] * s * (1 - s) + P[2] * s ** 2; V[..., 2] -= (0.034 if name == "ruff" else 0.03) * s[..., 0] * np.clip(c, 0, 1) ** 9; return V          # to a point before
    return S


ARM = [(0.078, -0.05, 0.27), (0.105, -0.078, 0.232), (0.086, -0.118, 0.206), (0.062, -0.14, 0.19)]
THIGH = [(0.052, -0.02, 0.236), (0.082, -0.058, 0.196), (0.09, -0.086, 0.16)]
SHIN = [(0.09, -0.084, 0.158), (0.09, -0.068, 0.122), (0.086, -0.058, 0.094)]


def cuff(line, r0, r1, flare=0.006):
    """The surface of a fall of fur down a limb, a little wider at its hem."""
    P = spline([np.array(p, float) for p in line], n=40); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); a = np.cross(T, unit(0.2, -0.9, 0.35)); a /= np.linalg.norm(a, axis=1, keepdims=True); c = np.cross(T, a); k = np.linspace(0, 1, 40)
    def S(u, s):
        u, s = np.broadcast_arrays(np.asarray(u, float), np.asarray(s, float)); q = np.clip(s, 0, 1); f_ = lambda A: np.stack([np.interp(q, k, A[:, i]) for i in range(3)], -1); r = r0 + (r1 - r0) * s + flare * s ** 2; w = 2 * math.pi * u
        return f_(P) + f_(T) * (np.clip(s - 1, 0, 1) * 0.06)[..., None] + f_(a) * (np.cos(w) * r)[..., None] + f_(c) * (np.sin(w) * r)[..., None]
    return S


def add_coat(b):
    one = lambda u: np.ones_like(u); no = lambda u: np.zeros_like(u); kw = dict(thick=0.011, per=8, nv=9, jitter=0.2, sway=0.3, sharp=1.15)
    tier(b, "mantle", fall_at("mantle"), 17, no, one, "body", TONES, deep=0.36, bump=0.008, seed=4, closed=True, tilt=0, mix=0.3, **kw)
    tier(b, "ruff", fall_at("ruff"), 17, no, one, "body", TONES, deep=0.36, bump=0.009, seed=7, closed=True, tilt=0, mix=0.35, **{**kw, "jitter": 0.12, "sway": 0.22})
    lk = dict(thick=0.008, per=8, nv=7, jitter=0.18, sway=0.25, sharp=1.1, closed=True, tilt=0, mix=0.3, mirror=True)                # the limbs' own: sleeves over the claws, breeches over the knee
    tier(b, "sleeve", cuff(ARM[1:], 0.026, 0.0175), 5, no, one, "body", TONES, deep=0.4, bump=0.006, seed=31, **lk); tier(b, "breeches", cuff(THIGH, 0.034, 0.027), 6, no, lambda u: 1.12 * np.ones_like(u), "body", TONES, deep=0.4, bump=0.007, seed=32, **lk)
    tier(b, "spats", cuff(SHIN, 0.018, 0.0155), 5, no, lambda u: 1.1 * np.ones_like(u), "body", TONES, deep=0.4, bump=0.005, seed=33, **lk)
    for i, (t0, t1, w, n) in enumerate(((0.58, 1.12, 128, 8), (0.3, 0.8, 122, 9), (0.04, 0.5, 118, 9))):                # the shaggy back of the belly, from its end up
        S = lambda u, s, w=w, i=i: belly(180 + (np.asarray(u, float) - 0.5) * 2 * w, s, 0.004 + 0.002 * i + 0.012 * np.clip((np.asarray(s, float) - t0) / (t1 - t0), 0, 1))
        tier(b, f"back{i}", S, n, lambda u, t0=t0: t0 * np.ones_like(u), lambda u, t1=t1: t1 - 0.06 * np.abs(u - 0.5) * 2, "body", TONES, deep=0.4, bump=0.008, seed=20 + i, tilt=0, mix=0.3, **kw)


# ==== claws, antennae ===========================================================================================================
def horn(b, name, P, r, stops, bone, surface="shell", mirror=False, seg=8):
    V, F = tube([np.array(p, float) for p in P], r, seg=seg, per=4); a, z = np.array(P[0], float), np.array(P[-1], float); t = np.clip((V - a) @ (z - a) / ((z - a) @ (z - a)), 0, 1); b.add(name, outward((V, F)), None, bone, tint=ramp(t, stops), fuse=False, surface=surface, mirror=mirror)


def add_claws(b):
    for n, c, d, long in (("hand", (0.056, -0.146, 0.185), (-0.32, -0.36, -0.87), 0.038), ("foot", (0.086, -0.056, 0.086), (0.0, -0.2, -0.98), 0.042)):
        c, d = np.array(c), unit(*d); a = unit(*np.cross(d, (0.4, -0.9, 0.1)))
        for i, k in enumerate((-1, 0, 1)):
            p = c + a * 0.0085 * k; e = p + d * long * (1.0 if k == 0 else 0.86) + a * 0.009 * k; horn(b, f"{n}{i}", [p - d * 0.012, p + d * long * 0.35 + a * 0.004 * k + (0, -0.003, 0), e], [0.0092, 0.0075, 0.0008], [(0, CLAW), (0.5, CLAW), (1, CLAW_LT)], "body", mirror=True)


def add_antennae(b):
    """Two fern fronds: a bent stem, a narrow vane along it and a comb of broad barbs on either side, all in one plane."""
    line = spline([(0.014, -0.082, 0.382), (0.024, -0.076, 0.425), (0.045, -0.058, 0.482), (0.066, -0.036, 0.532), (0.076, -0.022, 0.572)], n=41); T = np.gradient(line, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); f = unit(0.18, -0.96, -0.1); S = np.cross(T, f); S /= np.linalg.norm(S, axis=1, keepdims=True)
    wide = lambda t: 0.034 * np.interp(t, [0, 0.12, 0.4, 0.75, 1.0], [0.35, 0.75, 1.0, 0.72, 0.12]); n = len(line); t = np.linspace(0, 1, n)
    h = 0.42 * wide(t)[:, None]; L, R_ = line - S * h, line + S * h; w = f * 0.0022; V = np.vstack([L + w, R_ + w, R_ - w, L - w]); F = []
    for i in range(n - 1):
        F += [[i + a * n, i + 1 + a * n, i + 1 + ((a + 1) % 4) * n, i + ((a + 1) % 4) * n] for a in range(4)]
    F += [[0, n, 2 * n, 3 * n], [n - 1, 4 * n - 1, 3 * n - 1, 2 * n - 1]]; b.add("vane", outward((V, F)), BARB, "head", fuse=False, surface="leaf", mirror=True)
    for s in (1, -1):
        for i in range(11):
            j = 3 + int(round(i * 3.4)); q = t[j]; p = line[j]; e = p + S[j] * s * wide(q) + T[j] * wide(q) * 1.1; m = p + (e - p) * 0.5 - T[j] * 0.004; k = 0.0125 * (1 - 0.35 * q); d = unit(*(e - p)); c = np.cross(d, f)
            V = np.array([p - T[j] * 0.003, m + c * k * 0.62, m + f * 0.0042, m - c * k * 0.62, m - f * 0.0042, e]); F = [[0, 1, 2], [0, 2, 3], [0, 3, 4], [0, 4, 1], [5, 2, 1], [5, 3, 2], [5, 4, 3], [5, 1, 4]]
            b.add(f"barb{s}{i}", outward((V, F)), None, "head", tint=np.array([srgb(BARB)] * 5 + [srgb(BARB_LT)]), fuse=False, surface="leaf", mirror=True)
    horn(b, "stem", line[::8], [0.0062, 0.0056, 0.005, 0.0042, 0.003, 0.0012], [(0, STEM), (1, BARB)], "head", "leaf", mirror=True)


# ==== the wings, in the drawing's own pixels (its large one, to the left of it) =================================================
FORE = [(428, 318), (420, 305), (398, 291), (350, 245), (300, 200), (250, 165), (200, 138), (150, 118), (100, 103), (60, 99), (30, 101), (22, 105), (35, 133), (48, 149), (51, 165), (55, 186), (60, 206), (67, 196), (75, 206), (79, 235), (86, 221), (98, 228), (101, 242), (104, 268), (111, 287), (118, 304), (121, 326), (124, 348), (132, 336), (140, 345), (152, 362), (166, 378), (182, 390), (202, 396), (232, 388), (282, 376), (342, 366), (400, 360), (426, 352)]
HIND = [(424, 380), (404, 361), (342, 365), (290, 371), (248, 380), (202, 395), (162, 418), (132, 447), (117, 468), (130, 472), (143, 481), (149, 496), (160, 497), (164, 509), (181, 514), (205, 527), (215, 547), (223, 533), (240, 540), (257, 546), (262, 562), (270, 546), (290, 540), (306, 520), (331, 490), (356, 452), (378, 428), (408, 410)]
AUR_F = [(66, 184), (100, 198), (150, 208), (192, 230), (214, 262), (240, 293), (290, 303), (330, 316), (372, 342), (408, 352)]
AUR_H = [(166, 502), (184, 478), (222, 457), (268, 450), (294, 430), (318, 410), (360, 398), (404, 394)]
EDGE_F = [(420, 305), (398, 291), (350, 245), (300, 200), (250, 165), (200, 138), (150, 118), (100, 103), (60, 99), (22, 105)]
EDGE_H = [(404, 361), (342, 365), (290, 371), (248, 380), (202, 395), (162, 418), (132, 447), (117, 468)]
VEINS_F = [[(396, 306), (300, 246), (220, 176)], [(404, 330), (330, 336), (230, 338), (160, 348)]]
VEINS_H = [[(396, 374), (300, 396), (210, 440)], [(398, 400), (330, 452), (262, 530)]]
SWEEP, S_ = math.radians(24), Q * 0.84
EX, UP = np.array([math.cos(SWEEP), math.sin(SWEEP), 0]), np.array([0, 0, 1.0]); NN = np.cross(EX, UP)


def dist(P, L):
    """How far each place is from a line, and how far along it (0..1) the nearest place is."""
    L = spline([(*p, 0) for p in L], n=50)[:, :2]; A, e = L[:-1], np.diff(L, axis=0); w = P[:, None] - A[None]; t = np.clip((w * e).sum(2) / (e * e).sum(1), 0, 1); d = np.linalg.norm(w - t[..., None] * e, axis=2); i = d.argmin(1); q = np.arange(len(P)); s = np.sign(e[i, 0] * w[q, i, 1] - e[i, 1] * w[q, i, 0]); return d[q, i], (i + t[q, i]) / len(e), s


WIDE = lambda t: np.interp(t, [0, 0.2, 0.5, 1], [13, 11.5, 11, 7])


def strip(L, half):
    """The outline of a band along a line, half wide (a number, or a function of how far along)."""
    P = spline([(*p, 0) for p in L], n=34)[:, :2]; T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); h = half(np.linspace(0, 1, 34)) if callable(half) else np.full(34, float(half)); n = np.stack([T[:, 1], -T[:, 0]], 1) * h[:, None]
    return [tuple(p) for p in np.vstack([P + n, (P - n)[::-1]])]


def add_wing(b, name, outline, root, high, turn, aurora, edge, veins, off):
    """One wing: its root's place in the picture set at high over the ground, the whole turned up by turn degrees about it."""
    c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn)); r = np.array(root, float); base = np.array([0.056, 0.012, high]) + NN * off
    def at(u, v, l):
        x, y = (r[0] - np.asarray(u, float)) * S_, (r[1] - np.asarray(v, float)) * S_; X, Y = x * c - y * s, x * s + y * c; bow = 0.016 * np.sin(np.clip(X / 0.3, 0, 1) * math.pi)
        return base + np.outer(X, EX) + np.outer(Y, UP) + np.outer(np.asarray(l, float) * np.ones_like(X) + bow, NN)
    def flat(V):
        X, Y = (V - base) @ EX, (V - base) @ UP; return np.stack([r[0] - (X * c + Y * s) / S_, r[1] - (Y * c - X * s) / S_], 1)
    def light(P):                                                                  # how far into the band of light: green heart, violet hem, and rays off its upper side
        d, t, side = dist(P, aurora); w = WIDE(t); fan = np.interp(t, [0, 0.25, 0.6, 1], [1.3, 1.15, 1.05, 1.0]); return d / (w * np.where(side > 0, 1.0, fan)), t, side
    def colour(P):
        d, _, _ = dist(P, edge); a = np.clip((r[0] - P[:, 0]) / 390.0, 0, 1); C = ramp(a, [(0, ICE_DK), (0.25, ICE), (1, ICE_LT)])
        m, t, side = light(P); end = (smoothstep(1.0, 0.86, t) * 0.75 + 0.25) * (smoothstep(0.0, 0.12, t) * 0.65 + 0.35)
        for lo, hi, col, far in ((3.6, 2.0, HAZE, 0.8), (2.5, 1.7, VIOLET, 0.95), (1.3, 0.9, TEAL, 1.0), (0.9, 0.35, GREEN, 1.0)):
            k = smoothstep(lo, hi, m) * far * end; C = C * (1 - k[:, None]) + srgb(col) * k[:, None]
        o, _, _ = dist(P, list(outline) + [outline[0]]); k = np.maximum(smoothstep(13, 9, d), smoothstep(6.0, 3.5, o) * (P[:, 0] < r[0] - 60)); return C * (1 - k[:, None]) + srgb(RIME) * k[:, None]
    (V, F), C = cushion(at, outline, colour, [(strip(aurora, (lambda t, q=q: WIDE(t) * q)), colour) for q in (2.5, 1.7, 1.28, 0.85)] + [(strip(edge, 11.0), colour)], [(L, 3.0, VEIN) for L in veins], thick=0.0042, round_=9.0, step=8.0, edge=0.0016); M = light(flat(V))[0] < 2.5; rim = dist(flat(V), edge)[0] > 14
    lit = [bool(np.mean((M & rim)[f]) > 0.5) for f in F]
    for tag, want, surf in (("", False, "leaf"), ("lit", True, "glow")):
        G = [f for f, q in zip(F, lit) if q == want]; use = np.unique(np.concatenate([np.array(f) for f in G])); inv = np.full(len(V), -1); inv[use] = np.arange(len(use)); b.add(name + tag, (V[use], [[int(inv[i]) for i in f] for f in G]), None, "wing{s}", tint=C[use], fuse=False, surface=surf, mirror=True)


def add_wings(b):
    add_wing(b, "hind", HIND, (404, 384), 0.298, 5.0, AUR_H, EDGE_H, VEINS_H, 0.012); add_wing(b, "fore", FORE, (404, 325), 0.356, 10.0, AUR_F, EDGE_F, VEINS_F, -0.004)


def auroramoth(src, out):
    k = Kit(src, coat="fur"); b = Bird(k)
    add_body(b); paint_body(b); add_coat(b); add_claws(b); add_antennae(b); add_wings(b)
    b.build(voxel=0.0047, smooth=5, band=0.006, wband=0.03); ease_wings(k, 0.37)
    V, F, _ = k.surfaces[k.name]; tree = BVHTree.FromPolygons(V.tolist(), F)
    almond = [(0.62, 0.98), (0.98, 0.42), (0.88, -0.3), (0.3, -0.86), (-0.42, -1.0), (-0.92, -0.6), (-0.86, 0.1), (-0.3, 0.74)]; sheen = [(-0.1, 0.5), (0.3, 0.62), (0.44, 0.3), (0.2, 0.02), (-0.14, 0.14)]
    ex.eyes_of(b, tree, (0.0265, -0.121, 0.3525), unit(0.58, -0.8, 0.14), (0.0142, 0.0186), almond, [(None, lambda u, v: ramp(0.5 + 0.5 * v, [(0, "#4A3690"), (0.55, EYE), (1, "#241A4A")]), None), (sheen, SHEEN, None)], INK, brow=(0.34, 0.5), line=0.26, fine=0.006, rim=1.13)
    k.export(out)


if __name__ == "__main__":
    auroramoth(*args())
