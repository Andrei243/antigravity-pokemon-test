# Hydrajet (No. 2993 of our own, grown from Iron Jugulis) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/hydrajet.py -- <the export's Hydrajet.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/paldea/2993-Hydrajet.jpg) and the side view of its three-view sheet, in the side
# view's pixels (it faces the right there): the robot of three heads has become a hydra: a horned dragon of midnight steel
# with a violet throat and belly in lapped plates, a collar of ring lights at the foot of its neck, a smooth visored head at
# the end of each arm, which is a neck of its own, one raised and one reaching forward as the drawing has them, wings swept
# back with a jet under each tip, and, the new thing, a tail that rises in a great hook to a third dragon's head, its jaws
# open. It hovers, its legs hanging bent under it.
# Shared through sibling("hydrajet"): `Turned` (a head's own places, turned and set anywhere), `coil` (a round body along a
# line in two colours with its joints cut in).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, torus, srgb, unit, spline, smoothstep, outward, sibling, args

tr = sibling("treadnought"); cr = sibling("cryoparcel")
Bird, Limb, ramp, cutout, tone, cut, metal, net, turned, prism_, eyes5 = tr.Bird, tr.Limb, tr.ramp, tr.cutout, tr.tone, tr.cut, tr.metal, tr.net, tr.turned, tr.prism_, tr.eyes5
Right, pinion, follow, light_ = cr.Right, cr.pinion, cr.follow, cr.light
Worm = sibling("orthobore").Worm

NAVY = ("#232B47", "#435179", "#121728")
STEEL = ("#2B3554", "#54658F", "#192036")
BLACK = ("#1D2030", "#3A4058", "#0F111B")
VIOLET = ("#40306F", "#7259AE", "#241A44")
CLAW = ("#8E94AC", "#CDD2E2", "#565C74")
TOOTH = ("#C9CBD8", "#F0F1F6", "#8A8DA0")
MAGENTA, PINK, RING, INK = "#A93CFF", "#F2CCFF", "#39C6F7", "#0D0E17"
LITV, LITC, LITB = (0.62, 0.2, 0.95), (0.15, 0.8, 0.97), (0.4, 0.6, 1.0)
S = Right(0.765 / (636 - 78), 724, 636 + 65.6)
Q = S.q
NAPE, BIG = np.array([806.0, 222.0]), 1.34


def H(X, Y, x=0.0):
    X, Y = NAPE + (np.array([X, Y], float) - NAPE) * BIG; return S(X, Y, x * BIG)


H.q = Q * BIG


# --- shared ---------------------------------------------------------------------------------------------------------------
class Turned:
    """The places of a head written straight (X forward, Y down, x to its side, in pixels about its middle), turned by yaw
    toward +X and pitch downward, g as large, and set at c."""

    def __init__(self, c, yaw, pitch, g=1.0):
        self.c = np.array(c, float); self.q = g * Q; a, p = math.radians(yaw), math.radians(pitch)
        self.f, self.s = np.array([math.sin(a) * math.cos(p), -math.cos(a) * math.cos(p), -math.sin(p)]), np.array([math.cos(a), math.sin(a), 0]); self.u = np.cross(self.s, -self.f); self.u = self.u * np.sign(self.u[2])

    def __call__(self, X, Y, x=0.0):
        return self.c + (self.f * X - self.u * Y + self.s * x) * self.q


def coil(b, nm, rows, bone, tones, under, joints=16, wide=62.0, na=26, nt=120, deep=0.10):
    """A round body along rows of (place, radius, the way its back looks): the back in tones, a belt of under along its
    belly wide degrees each way, a groove cut at each joint."""
    w = Worm(rows); saw = lambda q: (q * joints) % 1.0; V, F = w.solid(lambda a, q: 1.0 - deep * math.exp(-((min(saw(q), 1 - saw(q))) / 0.09) ** 2) + 0.03 * (0.5 - saw(q)), nt, na)
    t, a = w.where(V); d = 180 - np.abs(a); m = smoothstep(wide + 3, wide - 3, d)[:, None]; g = np.minimum((t * joints) % 1.0, 1 - (t * joints) % 1.0); k = smoothstep(0.0, 0.1, g)[:, None]
    C = tone(V, F, tones) * (1 - m) + tone(V, F, under) * m; b.add(nm, (V, F), None, bone, tint=C * (0.35 + 0.65 * k), fuse=False, surface="metal"); return w


def solid(b, nm, P, tn, bone="body", seed=0, mirror=True, at=S, vary=0.04):
    cut(b, nm, hull([at(X, Y, x) for X, Y, x in P]), tn, bone, seed=seed, vary=vary, mirror=mirror, surface="metal")


def light(b, nm, shape, bone, colour=MAGENTA, glow=LITV, mirror=True):
    b.add(nm, outward(shape), colour, bone, fuse=False, mirror=mirror, glow=glow, surface="skin")


def spike(b, nm, at, P, r, bone, tn=STEEL, mirror=True, flat=0.62):
    """A horn: a five-sided tapering point through places of at."""
    L = np.array(spline([at(*p) for p in P], per=4)); n = len(L); T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); u = unit(0, 0.4, 1.0); V = []
    for i in range(n):
        t = i / (n - 1); a = np.cross(T[i], u); a /= np.linalg.norm(a); c = np.cross(a, T[i]); k = r * at.q * (1 - t) ** 0.8 + 1e-5
        V += [L[i] + (a * math.cos(q) * flat + c * math.sin(q)) * k for q in np.radians([90, 162, 234, 306, 378])]
    F = [[i * 5 + j, i * 5 + (j + 1) % 5, i * 5 + 5 + (j + 1) % 5, i * 5 + 5 + j] for i in range(n - 1) for j in range(5)] + [[4, 3, 2, 1, 0], [(n - 1) * 5 + j for j in range(5)]]
    cut(b, nm, (np.array(V), F), tn, bone, vary=0.02, mirror=mirror, surface="metal")


class Hung(Right):
    """The legs' places: the side view stands on them, but it hovers, so they are drawn up about the hip and their feet
    hang with the toes down."""

    def __call__(self, X, Y, x=0.0):
        a = math.radians(30) * float(smoothstep(610, 634, Y)); u, v = X - 718, Y - 632; X, Y = 718 + u * math.cos(a) - v * math.sin(a), 632 + u * math.sin(a) + v * math.cos(a)
        return S(704 + (X - 704) * 0.80, 446 + (Y - 446) * 0.76, 40 + (x - 40) * 0.92)


HUNG = Hung(Q * 0.86, S.x0, S.y0)


# --- the frame ------------------------------------------------------------------------------------------------------------
TRUNK = Limb(S, [(836, 296, 32, 0, 36), (818, 326, 50, 0, 52), (800, 358, 58, 0, 57), (778, 390, 53, 0, 51), (746, 414, 42, 0, 43), (714, 432, 38, 0, 41), (690, 450, 36, 0, 39)], n=2.2)
NECK = Limb(S, [(836, 304, 33, 0, 34), (820, 274, 30, 0, 31), (808, 246, 28, 0, 29), (806, 218, 28, 0, 28), (812, 200, 26, 0, 26)], n=2.1)
SKULL = Limb(H, [(802, 201, 21, 0, 21), (822, 199, 22, 0, 26), (842, 200, 18.5, 0, 25), (860, 208, 13.5, 0, 19), (877, 217, 10, 0, 12.5), (889, 222, 7.5, 0, 9)], ref=(0, 0, 1), n=2.5)


def add_frame(b):
    b.add("trunk", TRUNK.shape(28), NAVY[0], "body"); b.add("neck", NECK.shape(24), BLACK[0], "head"); b.add("skull", SKULL.shape(26), NAVY[0], "head")
    b.add("hips", ell(S(702, 446), np.array((56, 42, 40)) * Q), BLACK[0], "body")


def weigh(P, W, bi):
    W = W.copy(); t = W[:, bi["body"]] + W[:, bi["head"]]; h = smoothstep(S(0, 300)[2], S(0, 225)[2], P[:, 2]) * (P[:, 1] < S(770, 0)[1]); W[:, bi["head"]], W[:, bi["body"]] = t * h, t * (1 - h); return W


# --- the three kinds of head -------------------------------------------------------------------------------------------------
def jaws(b, nm, at, bone, up, low, upper=(), lower=()):
    """Fangs along two lines: (X, Y, x, length, thickness) each, pointing down from the upper lip and up from the lower."""
    for tag, L, s in (("u", upper, 1), ("l", lower, -1)):
        A, G = [], []
        for X, Y, x, l, r in L:
            for e in (1, -1) if x else (1,):
                V, F = hull([at(X - r, Y - s * 2, e * x), at(X + r, Y - s * 2, e * x), at(X, Y - s * 2, e * (x + r * 0.8)), at(X, Y - s * 2, e * (x - r * 0.8)), at(X + 0.5, Y + s * l, e * x)]); G += [[i + len(A) for i in f] for f in F]; A += V.tolist()
        A = np.array(A); b.add(nm + tag, (A, G), None, bone, tint=tone(A, G, TOOTH), fuse=False, surface="shell")


def add_head(b):
    h = lambda nm, P, tn, seed=0, mirror=True: solid(b, nm, P, tn, "head", seed, mirror, H)
    h("maw", [(824, 210, -18), (824, 210, 18), (884, 226, -7), (884, 226, 7), (872, 238, -10), (872, 238, 10), (834, 230, -18), (834, 230, 18)], BLACK, mirror=False)
    low = Limb(H, [(816, 217, 11, 0, 23), (836, 231, 9.5, 0, 22), (856, 240, 8.5, 0, 17), (872, 242, 8, 0, 12), (881, 239, 6, 0, 8.5)], ref=(0, 0, 1), n=2.6); metal(b, "lowjaw", low.shape(20), STEEL, "head")
    jaws(b, "fang", H, "head", 0, 0, [(884, 227, 6.5, 12, 3.2), (875, 224, 11, 7, 2.6), (866, 220, 14.5, 9, 3.0), (856, 216, 17.5, 7, 2.8), (846, 212, 20.5, 7, 2.8)], [(878, 237, 8, 9, 2.8), (869, 236, 11.5, 7, 2.6), (860, 233, 14.5, 7, 2.6), (850, 229, 17.5, 6, 2.6)])
    # bent brows over the eyes, a ridge down the nose, plates over the crown and at the cheeks
    h("brow", [(875, 204, 5), (867, 194, 9), (846, 176, 14), (832, 173, 22), (829, 181, 31), (846, 183, 29), (862, 193.5, 20), (873, 202, 12), (838, 180, 6), (852, 186, 8)], STEEL, 1)
    h("bridge", [(866, 195, -6), (866, 195, 6), (890, 210, -6), (890, 210, 6), (896, 221, -7), (896, 221, 7), (886, 225, -12), (886, 225, 12), (868, 208, -14), (868, 208, 14), (846, 181, -8), (846, 181, 8)], NAVY, 2, False)
    h("crown", [(850, 183, 0), (846, 177, 6), (820, 170, 9), (806, 176, 10), (806, 188, 22), (830, 182, 19), (822, 170, -1), (806, 176, -1)], VIOLET, 3)
    h("cheek", [(832, 200, 27), (858, 209, 20), (852, 214, 20), (838, 218, 25), (822, 222, 26), (820, 200, 29), (836, 206, 30), (846, 210, 27)], STEEL, 4)
    turned(b, "ear", H(824, 206, 24), (1, 0, 0.05), [(11.5 * H.q, 0), (11.5 * H.q, 7 * H.q), (9 * H.q, 10 * H.q), (6 * H.q, 10 * H.q), (5 * H.q, 7 * H.q)], STEEL, "head", mirror=True, seg=18)
    # the horns, and the mane of blades down the back of the neck
    spike(b, "horn", H, [(832, 180, 16), (812, 156, 22), (795, 138, 29), (780, 118, 33)], 10.5, "head"); spike(b, "hornlow", H, [(822, 188, 24), (802, 174, 35), (784, 163, 43), (772, 152, 48)], 8.5, "head"); spike(b, "hornside", H, [(818, 200, 26), (800, 193, 38), (782, 184, 48)], 7, "head", NAVY)
    for i, (X0, Y0, X1, Y1, r) in enumerate(((818, 172, 790, 140, 9), (806, 180, 772, 166, 10))):
        spike(b, f"crest{i}", H, [(X0, Y0, 0), ((X0 + X1) / 2 + 2, (Y0 + Y1) / 2 - 3, 0), (X1, Y1, 0)], r, "head", VIOLET, False, 0.5)
    for i, (Y0, X1, Y1) in enumerate(((196, 758, 204), (216, 752, 232), (236, 756, 258))):
        spike(b, f"mane{i}", S, [(794 - i, Y0, 13), (774, Y0 + 2, 25), (X1, Y1, 33)], 13, "head", NAVY, True, 0.4)
        spike(b, f"manemid{i}", S, [(788, Y0 - 8, 0), (768, Y0 - 8, 0), (X1 - 8, Y1 - 10, 0)], 12, "head", STEEL, False, 0.5)


def add_arms(b):
    """A neck for each arm and a smooth blunt head at its end, a violet slit of an eye behind a lit edge on each side."""
    for side, rows, yaw, pitch, big in (("R", [(806, 346, 50, 25), (782, 316, 84, 23), (744, 286, 112, 21), (726, 246, 130, 19), (736, 212, 137, 18), (762, 198, 138, 17), (784, 204, 138, 16)], 12, 24, 1.28), ("L", [(806, 346, -50, 25), (802, 312, -82, 23), (800, 280, -108, 21), (818, 256, -126, 19), (842, 252, -132, 18), (862, 260, -132, 17)], -6, 26, 1.28)):
        bone = "arm" + side; P = np.array([S(X, Y, x) for X, Y, x, _ in rows]); m = P.mean(0)
        T = np.gradient(P, axis=0); B = [unit(*np.cross(np.cross(t, (0, -1.0, 0.15)), t)) * -1 for t in T]                            # the belly looks forward
        w = coil(b, "neck" + side, [(p, r * Q, d) for p, (_, _, _, r), d in zip(P, rows, B)], bone, NAVY, VIOLET, 13, 58, 22, 90)
        s = 1 if side == "R" else -1; turned(b, "socket" + side, S(806, 348, s * 40), unit(s * 0.9, -0.05, 0.42), [(26 * Q, -8 * Q), (33 * Q, 2 * Q), (33 * Q, 12 * Q), (28 * Q, 18 * Q), (22 * Q, 18 * Q)], STEEL, "body", seg=22)
        at = Turned(P[-1], yaw, pitch, big); G = Limb(at, [(-14, 1, 15, 0, 15), (2, -1, 20, 0, 20), (20, 1, 19, 0, 20), (36, 7, 14, 0, 15), (48, 12, 9, 0, 10)], ref=(0, 0, 1), n=2.9); metal(b, "face" + side, G.shape(24), NAVY, bone)
        solid(b, "plate" + side, [(4, -23, -11), (4, -23, 11), (26, -19, -10), (26, -19, 10), (30, -13, -14), (30, -13, 14), (2, -16, -17), (2, -16, 17)], STEEL, bone, 1, False, at); solid(b, "muzzle" + side, [(38, -7, -10), (38, -7, 10), (52, 5, -8), (52, 5, 8), (54, 14, -8), (54, 14, 8), (40, 20, -11), (40, 20, 11), (36, 4, -16), (36, 4, 16)], STEEL, bone, 2, False, at)
        solid(b, "chin" + side, [(4, 16, -15), (4, 16, 15), (48, 19, -8), (48, 19, 8), (44, 25, -8), (44, 25, 8), (8, 24, -11), (8, 24, 11)], BLACK, bone, 3, False, at)
        for e in (1, -1):
            f = lambda X, Y, x, e=e: at(X, Y, x * e)
            turned(b, f"jawpin{side}{e}", f(-6, 0, 14), at.s * e, [(9 * at.q, 0), (9 * at.q, 5 * at.q), (6.5 * at.q, 7 * at.q), (4 * at.q, 7 * at.q)], STEEL, bone, seg=16)
            cut(b, f"visor{side}{e}", hull([f(*p) for p in ((8, -9, 19), (30, -6, 18.5), (38, 4, 15), (34, 13, 14.5), (14, 9, 19.5), (8, -9, 21.4), (30, -6, 20.6), (38, 4, 17), (34, 13, 16.5), (14, 9, 21.6))]), BLACK, bone, vary=0.02, surface="metal")
            light(b, f"slit{side}{e}", hull([f(*p) for p in ((14, -4.5, 21), (30, -1.5, 19.5), (28, 3, 19.5), (15, 1, 21), (14, -4.5, 23), (30, -1.5, 21.6), (28, 3, 21.6), (15, 1, 23))]), bone, "#C86BFF", mirror=False)
            V, F = tube([f(7, -10, 21), f(13, 5, 21.5), (f(16, 10, 21)), f(33, 14.5, 16.4), f(38, 8, 16)], np.full(5, 0.9 * at.q), seg=6, per=2); light(b, f"edge{side}{e}", (V, F), bone, "#46B8EC", LITC, False)
            spike(b, f"horn{side}{e}", f_q(f, at.q), [(2, -17, 12), (-8, -25, 15), (-17, -31, 17)], 6.5, bone, NAVY, False)
        for i, (X0, Y0, X1, Y1) in enumerate(((-6, -14, -28, -20), (-14, -8, -34, -6))):
            spike(b, f"ruff{side}{i}", at, [(X0, Y0, 0), ((X0 + X1) / 2, (Y0 + Y1) / 2 - 3, 0), (X1, Y1, 0)], 9, bone, STEEL, False, 0.7)


def f_q(f, q):
    f.q = q; return f


def add_tail(b):
    rows = [(706, 440, 0, 37), (672, 470, 0, 35), (640, 512, 4, 32), (612, 556, 12, 29), (572, 588, 24, 26), (522, 598, 40, 23.5), (474, 580, 54, 21), (446, 540, 62, 19), (442, 496, 64, 17.5), (460, 460, 62, 16.5), (486, 444, 58, 16)]
    P = np.array([S(X, Y, x) for X, Y, x, _ in rows])
    # the way its back looks at each: its violet side runs under it, then on the inside of the hook
    D = [unit(0, 0.62, 0.78), unit(0, 0.62, 0.78), unit(0, 0.72, 0.70), unit(0, 0.66, 0.75), unit(0, 0.3, 0.95), unit(0, -0.05, 1), unit(0, -0.6, 0.8), unit(0, -0.95, 0.3), unit(0, -0.95, -0.3), unit(0, -0.6, -0.8), unit(0, -0.3, -0.95)]
    D = [d if i < 7 else -d for i, d in enumerate(D)]; D[7], D[6] = unit(0.75, -0.5, 0.3), unit(0.45, -0.3, 0.8); D[8] = unit(0.6, 0.7, 0.3)
    w = coil(b, "tail", [(p, r * Q, d) for p, (_, _, _, r), d in zip(P, rows, D)], "tail", NAVY, VIOLET, 19, 60, 26, 150)
    V, F = tube([w.at([128], [t], 0.8 * Q)[0] for t in np.linspace(0.10, 0.34, 9)], np.full(9, 2.6 * Q), seg=7, per=2); light(b, "tailline", (V, F), "tail", mirror=False)
    V, F = tube([w.at([-128], [t], 0.8 * Q)[0] for t in np.linspace(0.10, 0.34, 9)], np.full(9, 2.6 * Q), seg=7, per=2); light(b, "taillineb", (V, F), "tail", mirror=False)
    # the third head, its jaws wide
    at = Turned(P[-1] + (P[-1] - P[-2]) * 0.25, 14, 0, 1.42); bone = "tail"; s = lambda nm, L, tn, seed=0, mirror=False: solid(b, nm, L, tn, bone, seed, mirror, at)
    metal(b, "tskull", Limb(at, [(-16, -2, 15, 0, 15), (0, -5, 18, 0, 19), (18, -7, 15, 0, 18), (36, -4, 11, 0, 13), (50, -1, 9, 0, 10), (57, 1, 6, 0, 7)], ref=(0, 0, 1), n=2.6).shape(24), NAVY, bone)
    d = lambda X, Y: (X, Y); metal(b, "tjaw", Limb(at, [(-6, 12, 9, 0, 16), (10, 23, 8, 0, 15), (26, 34, 7, 0, 11), (38, 40, 6, 0, 8)], ref=(0, 0, 1), n=2.6).shape(20), STEEL, bone)
    s("tmaw", [(-4, 0, -14), (-4, 0, 14), (22, 6, -13), (22, 6, 13), (20, 25, -11), (20, 25, 11), (4, 18, -14), (4, 18, 14)], ("#2A1236", "#3E1D4E", "#17091E"))
    jaws(b, "tfang", at, bone, 0, 0, [(54, 5, 5.5, 15, 3.2), (45, 6, 8.5, 9, 2.8), (36, 7, 11, 12, 3.2), (27, 7, 13.5, 8, 2.8)], [(37, 35, 6, 13, 3.0), (29, 31, 9, 9, 2.8), (21, 26, 11.5, 9, 2.8), (13, 20, 13.5, 8, 2.6)])
    for e in (1, -1):
        f = f_q(lambda X, Y, x, e=e: at(X, Y, x * e), at.q)
        cut(b, f"tbrow{e}", hull([f(*p) for p in ((36, -11, 4), (14, -24, 8), (-2, -23, 14), (-2, -15, 21), (16, -14, 20), (34, -6, 14), (10, -24, 3))]), STEEL, bone, vary=0.03, surface="metal")
        light(b, f"teye{e}", hull([f(*p) for p in ((9, -12, 17), (26, -7, 14), (24, -3, 14), (12, -4, 17), (9, -12, 20.5), (26, -7, 17.2), (24, -3, 17), (12, -4, 20))]), bone, "#D88CFF", mirror=False)
        turned(b, f"tpin{e}", f(-6, 2, 14), at.s * e, [(9 * at.q, 0), (9 * at.q, 6 * at.q), (6.5 * at.q, 8 * at.q), (4 * at.q, 8 * at.q)], STEEL, bone, seg=16)
        spike(b, f"thorn{e}", f, [(0, -18, 11), (-20, -24, 17), (-40, -26, 22)], 8, bone, STEEL, False); spike(b, f"tfrill{e}", f, [(-8, -4, 13), (-24, 0, 20), (-36, 8, 23)], 9, bone, NAVY, False, 0.5)
    for i, (X0, Y0, X1, Y1) in enumerate(((0, -21, -22, -34), (-14, -12, -36, -12))):
        spike(b, f"tcrest{i}", at, [(X0, Y0, 0), ((X0 + X1) / 2, (Y0 + Y1) / 2 - 2, 0), (X1, Y1, 0)], 8, bone, VIOLET, False, 0.6)


# --- the body's plates --------------------------------------------------------------------------------------------------------
def add_plates(b, tree):
    at = TRUNK.at(None); nat = NECK.at(None); band = tr.band
    g = lambda nm, U, lo, hi, lift, tones, mirror=False, nu=13, nv=4, f=at, bone="body": band(b, nm, f, U, lo, hi, lift * Q, 0.010, tones, bone, mirror=mirror, nu=nu, nv=nv)
    # the violet belly in lapped plates, each bent down at its middle
    for i in range(6):
        v0 = 40 + i * 9.6; k = 58 - i * 2; g(f"belly{i}", (-k, 0, k), (v0 - 3, v0, v0 - 3), (v0 + 9, v0 + 13, v0 + 9), 5.4 - i * 0.55, VIOLET)
    g("breast", (3, 30, 74), (20, 17, 12), (47, 42, 36), 9, STEEL, True); g("bib", (-24, -10, 0, 10, 24), (4,) * 5, (17, 22, 27, 22, 17), 13, STEEL)
    g("flank", (78, 100, 126), (14, 16, 18), (40, 44, 48), 5, BLACK, True); g("saddle", (128, 155, 180), (10, 8, 8), (52, 58, 60), 6, NAVY, True)
    g("waist", (66, 90, 124), (50, 53, 56), (66, 68, 70), 4, BLACK, True)
    for nm, L in (("ventA", [(40, 42.5), (62, 36.5), (66, 38), (44, 45)]), ("ventB", [(60, 50), (68, 44), (72, 45.5), (64, 52)])):
        V, F = cutout(at, L, (10.5 if nm == "ventA" else 7) * Q, 0.006, 6); light(b, nm, (V, F), "body")
    V, F = tube([at([84], [v], 5.5 * Q)[0] for v in (56, 60, 64)], np.full(3, 2.6 * Q), seg=7, per=3); light(b, "ventC", (V, F), "body")
    # the throat
    for i in range(5):
        v0 = 14 + i * 14.5; g(f"throat{i}", (-56, 0, 56), (v0 - 4, v0 - 4, v0 - 4), (v0 + 12, v0 + 8, v0 + 12), 3.0 + i * 0.5, VIOLET, f=nat, bone="head")
    for i in range(4):
        v0 = 18 + i * 17; g(f"nape{i}", (62, 110, 178), (v0,) * 3, (v0 + 15.5,) * 3, 2.6, NAVY, True, f=nat, bone="head")
    V, F = tube([nat([72], [v], 4.5 * Q)[0] for v in (62, 70, 78)], np.full(3, 2.6 * Q), seg=7, per=3); light(b, "neckvent", (V, F), "head")
    # the collar and its ring lights
    c, d = S(836, 302), unit(*(S(818, 268) - S(840, 312))); a = unit(1, 0, 0); e = np.cross(d, a); e = e if e[1] < 0 else -e; r = 46
    turned(b, "collar", c, d, [(40 * Q, -13 * Q), ((r + 3) * Q, -11 * Q), ((r + 1) * Q, 11 * Q), ((r - 4) * Q, 14 * Q), (34 * Q, 14 * Q)], STEEL, "body", seg=36)
    for i, k in enumerate((0, 44, -44, 88, -88, 132, -132, 180)):
        o = e * math.cos(math.radians(k)) + a * math.sin(math.radians(k)); p = c + o * (r + 2.6) * Q; V, F = torus(p, o, 8.6 * Q, 2.5 * Q, seg=20, rseg=7); light(b, f"ring{i}", (V, F), "body", RING, LITC, False)
        k2 = k + (22 if k >= 0 else -22)
        if abs(k) < 180:
            o2 = e * math.cos(math.radians(k2)) + a * math.sin(math.radians(k2)); q = c + o2 * (r + 2.4) * Q; h = np.cross(d, o2); light(b, f"dash{i}", hull([q + h * x * Q + d * z * Q + o2 * y * Q for x in (-5, 5) for z in (-1.3, 1.3) for y in (-2, 1.5)]), "body", RING, LITC, False)


# --- the wings ------------------------------------------------------------------------------------------------------------------
def W(X, Y, k=0.0):
    """A place on the wing: the side view's pixels laid on a plane swept back and out, k its height over it toward the front."""
    t = 750 - X; n = unit(0.56, -0.82, 0.0); return np.array([(36 + t * 0.88) * Q, S(748, 0)[1] + t * 0.60 * Q, S(0, Y)[2]]) + n * k * Q


def add_wings(b):
    bone = "wing{s}"; p = lambda nm, O, k0, k1, tn, seed=0, bevel=2.0: cut(b, nm, prism_(O, k0, k1, W, bevel), tn, bone, seed=seed, vary=0.03, mirror=True, surface="metal")
    p("membrane", [(572, 246), (606, 232), (690, 268), (740, 318), (752, 352), (700, 318), (622, 305), (604, 284)], -3, 3, BLACK)
    p("spar", [(776, 312), (742, 296), (716, 272), (698, 246), (672, 228), (640, 217), (508, 167), (516, 184), (544, 200), (600, 224), (660, 252), (692, 280), (712, 318), (752, 350)], -8, 8, NAVY, 1, 3)
    p("sparlight", [(744, 302), (716, 280), (696, 254), (670, 236), (636, 224), (520, 178), (545, 194), (602, 218), (664, 246), (698, 278), (716, 306), (752, 330)], 8, 10.5, STEEL, 2, 1); p("sparlightb", [(744, 302), (716, 280), (696, 254), (670, 236), (636, 224), (520, 178), (545, 194), (602, 218), (664, 246), (698, 278), (716, 306), (752, 330)], -10.5, -8, STEEL, 2, 0)
    f = W(0, 0, 1) - W(0, 0, 0)
    for i, (a, z, w) in enumerate((((702, 276), (580, 236), 11), ((706, 290), (594, 268), 12), ((708, 304), (606, 300), 13), ((748, 336), (616, 326), 15))):
        for s in (1, -1):
            (V, F), _ = pinion(W(*a, s * (4 + i % 2)), W(*z, s * (4 + i % 2)), w * Q, f, 7 * Q, ("#303A5C", "#4A5884"), peak=0.35); C = tone(V, F, NAVY if i % 2 else STEEL); b.add(f"feather{i}{'a' if s > 0 else 'b'}", (V, F), None, bone, tint=C, fuse=False, mirror=True, surface="metal")
    # the jet under the tip, its mouth lit
    a, z = W(594, 232), W(532, 208); d = unit(*(z - a)); L = np.linalg.norm(z - a)
    turned(b, "pod", a, d, [(5 * Q, -26 * Q), (12 * Q, 0), (16 * Q, 10 * Q), (17.5 * Q, 14 * Q), (17.5 * Q, 20 * Q), (15.5 * Q, 23 * Q), (17.5 * Q, 26 * Q), (17.5 * Q, 34 * Q), (15.5 * Q, 37 * Q)], STEEL, bone, mirror=True, seg=20)
    turned(b, "nozzle", a, d, [(15 * Q, 36 * Q), (16.5 * Q, 42 * Q), (14.5 * Q, L), (11 * Q, L), (10.5 * Q, L - 4 * Q)], ("#4A5C92", "#8EA6DC", "#2B365E"), bone, mirror=True, seg=20); V, F = tr.lathe(a, d, [(0, L - 6 * Q), (11 * Q, L - 6 * Q), (11 * Q, L + 1 * Q), (6 * Q, L + 5 * Q), (0, L + 6 * Q)], seg=16); light(b, "flare", (V, F), bone, "#8FC4FF", LITB)


# --- the legs -------------------------------------------------------------------------------------------------------------------
def add_legs(b):
    S = HUNG; put = lambda *a: solid(*a, at=HUNG); leg = "leg{s}"; T = Limb(S, [(700, 424, 38, 42, 24), (706, 456, 46, 56, 29), (724, 494, 36, 64, 25), (746, 530, 21, 68, 18)], n=2.7)
    metal(b, "thigh", T.shape(22), NAVY, leg, mirror=True); put(b, "thighfront", [(742, 440, 48), (742, 440, 74), (764, 482, 54), (764, 482, 80), (770, 516, 58), (770, 516, 78), (744, 512, 50), (744, 512, 88), (724, 448, 82), (728, 440, 40)], STEEL, leg, 1)
    turned(b, "hipdisc", S(702, 450, 76), unit(1, 0.05, 0.1), [(27 * Q, -4 * Q), (27 * Q, 6 * Q), (24 * Q, 9 * Q)], NAVY, leg, mirror=True); V, F = torus(S(702, 450, 76) + unit(1, 0.05, 0.1) * 9 * Q, unit(1, 0.05, 0.1), 18 * Q, 3 * Q, seg=26, rseg=8); light(b, "hipring", (V, F), leg, "#9A4BEF")
    put(b, "kneecap", [(764, 516, 56), (764, 516, 82), (776, 526, 58), (776, 526, 80), (770, 556, 60), (770, 556, 78), (746, 512, 52), (746, 512, 86), (750, 556, 56), (750, 556, 82)], STEEL, leg, 2); turned(b, "kneebolt", S(746, 534, 86), (1, 0, 0), [(14 * Q, 0), (14 * Q, 8 * Q), (10 * Q, 10 * Q), (6 * Q, 10 * Q)], STEEL, leg, mirror=True, seg=16)
    metal(b, "calf", Limb(S, [(750, 534, 20, 69, 17), (724, 556, 19, 71, 17), (698, 576, 17, 73, 15)]).shape(16), BLACK, leg, mirror=True)
    metal(b, "shank", Limb(S, [(694, 570, 19, 73, 16), (706, 600, 17, 75, 15), (718, 632, 15, 76, 15)]).shape(16), NAVY, leg, mirror=True)
    put(b, "spur", [(672, 540, 70), (672, 540, 78), (692, 552, 60), (692, 552, 88), (708, 584, 60), (708, 584, 90), (692, 606, 64), (692, 606, 86), (680, 580, 62), (680, 580, 86)], STEEL, leg, 3); turned(b, "hockbolt", S(696, 577, 86), (1, 0, 0), [(12 * Q, 0), (12 * Q, 9 * Q), (9 * Q, 11 * Q)], NAVY, leg, mirror=True, seg=14)
    put(b, "foot", [(708, 616, 62), (708, 616, 92), (732, 612, 64), (732, 612, 90), (752, 632, 56), (752, 632, 98), (748, 646, 56), (748, 646, 98), (716, 648, 60), (716, 648, 94)], NAVY, leg, 4)
    for i, (dx, X1) in enumerate(((-19, 768), (0, 776), (19, 768))):
        V, F = tube([S(744, 636, 77 + dx * 0.8), S(758, 634, 77 + dx * 1.1), S(X1, 642, 77 + dx * 1.3), S(X1 + 6, 664, 77 + dx * 1.4)], np.array([8.5, 8, 6.5, 0.8]) * Q, seg=8, per=3); b.add(f"claw{i}", outward((V, F)), None, leg, tint=tone(V, F, CLAW), fuse=False, mirror=True, surface="shell")
    V, F = tube([S(714, 624, 77), S(698, 626, 77), S(692, 638, 77), S(694, 656, 77)], np.array([7.5, 7, 5.5, 0.8]) * Q, seg=8, per=3); b.add("heelclaw", outward((V, F)), None, leg, tint=tone(V, F, CLAW), fuse=False, mirror=True, surface="shell")


def add_eyes(b):
    O = [(-1.0, -0.55), (-0.45, 0.02), (0.35, 0.62), (0.95, 0.95), (1.0, 0.3), (0.62, -0.45), (0.0, -0.85), (-0.6, -0.9)]
    p = SKULL.at(None)([65], [47], 0)[0]; n = np.array([0.76, -0.62, 0.18]); m = np.array([-1, 1, 1.0]); g = H.q
    look = lambda u, v: ramp(np.hypot(u * 0.75, v * 0.8 + 0.1), [(0, "#FFF2FF"), (0.35, PINK), (0.65, "#C765FF"), (1.0, "#8A2BE8")])
    eyes5(b, b.k.name, [(p, n), (p * m, n * m)], (15.5 * g, 9.6 * g), O, look, NAVY[2], "#C765FF", rim=INK, rimwide=1.24, glass=look, glow=LITV, cut=(0.10, 0.55), shut=1.0, lw=0.26, lift=-0.002)


def hydrajet(src, dst):
    k = Kit(src, coat="metal"); b = Bird(k); V = 0.0068
    add_frame(b); add_head(b); add_plates(b, None); add_arms(b); add_tail(b); add_wings(b); add_legs(b)
    k.weigh = weigh; b.build(voxel=V, smooth=3, band=0.004, wband=0.02); add_eyes(b)
    root = np.array([0, *S(806, 346)[1:]]); far = lambda P: np.linalg.norm(np.stack([np.abs(P[:, 0]) - 50 * Q, P[:, 1] - root[1], P[:, 2] - root[2]], 1), axis=1) / Q
    follow(k, {"arm": lambda P: 0.45 * smoothstep(15, 95, far(P)), "wing": lambda P: 0.45 * smoothstep(40 * Q, 110 * Q, np.abs(P[:, 0])), "head": lambda P: np.full(len(P), 0.65), "tail": lambda P: 0.6 * smoothstep(S(700, 0)[1], S(640, 0)[1], P[:, 1])}); k.export(dst)


if __name__ == "__main__":
    hydrajet(*args())
