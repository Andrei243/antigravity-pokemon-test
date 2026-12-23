# Fortarach (No. 2918 of our own, grown from Spidops) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/fortarach.py -- <the export's Fortarach.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/paldea/2918-Fortarach.jpg) and its three views: Spidops become a keep. The
# legs it folded over its face are a portcullis of steel bars with two pale eyes behind it; its back is a dome of lapped
# steel under two rows of battlements, silk strung between their points; eight jointed iron legs with green guards at
# the knee stand on grappling hooks. Of the forebear it keeps the green, the eyes under their scowl and the held web.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, hull, lathe, srgb, inside, unit, spline, outward, earclip, axes, sibling, args

g = sibling("glacirune"); Bird, ramp = g.Bird, g.ramp
cutout = sibling("totemsight").cutout
ex = sibling("excavabbit")
so = sibling("somnarna")
cast_on = sibling("pharaurum").cast_on
states = sibling("raitenko").states

STEEL = ("#2F3235", "#606367", "#A0A3A6")
IRON = ("#1E2021", "#35383A", "#585C5E")
LEGST = ("#2A2C2E", "#4E5154", "#7C8082")
BAR = ("#363B42", "#5F656D", "#949AA2")
SPINE = ("#2E3231", "#4C514E", "#767C78")
GREEN = ("#152A1F", "#25482F", "#467254")
BRONZE = ("#4A3A26", "#765C3B", "#A48658")
HOOD = ("#403B2F", "#655F4B", "#918B70")
BODY, RUST, PIT, SILK = "#24382D", "#4E3A28", "#171E1B", "#C6CCD6"
EYE = "#BFE6D6"

AC, AR = np.array([0, 0.245, 0.385]), np.array([0.166, 0.182, 0.150])                       # the abdomen
FC, FR = np.array([0, -0.078, 0.350]), np.array([0.104, 0.098, 0.124])                      # the head
DROP = 0.042                                                                                # the whole beast is let down on its legs by so much
SHARE = 0.32                                                                                # how far the head follows its own bone


# ==== shapes ===================================================================================================================
def flat(b, name, shape, bone, tones, mirror=True, surface="metal"):
    V, F = shape; b.add(name, (V, F), None, bone, tint=ex.lit(V, F, tones), fuse=False, mirror=mirror, surface=surface)


def edge(O, o, x, y, thick):
    """A blade of any flat outline, thin at its rim and thick at its heart, each of its faces flat."""
    x, y = unit(*x), unit(*y); n = np.cross(x, y); O = np.array(O, float)
    if (O[:, 0] * np.roll(O[:, 1], -1) - np.roll(O[:, 0], -1) * O[:, 1]).sum() < 0:
        O = O[::-1]
    N = np.roll(O, -1, 0) - np.roll(O, 1, 0); N = np.stack([-N[:, 1], N[:, 0]], 1); N /= np.linalg.norm(N, axis=1, keepdims=True); I = O + N * 0.0052
    m = len(O); P = lambda Q, h: np.array(o) + x * Q[:, :1] + y * Q[:, 1:] + n * h; V = np.vstack([P(O, thick * 0.55), P(O, -thick * 0.55), P(I, thick), P(I, -thick)]); F = []
    for i in range(m):
        j = (i + 1) % m; F += [[m + i, m + j, j, i], [i, j, 2 * m + j, 2 * m + i], [m + j, m + i, 3 * m + i, 3 * m + j]]
    for t in earclip(I):
        F += [[2 * m + i for i in t], [3 * m + i for i in t[::-1]]]
    W, G = [], []
    for f in F:
        G.append(list(range(len(W), len(W) + len(f)))); W += [V[i] for i in f]
    return outward((np.array(W), G))


def prism(P, R, side, seg=6, face=(0, -1, 0), flat_=0.86):
    """A many-sided bar through points, its faces flat: iron, not flesh."""
    P = np.array(P, float); V, F = [], []; rings = []
    for i, (p, r) in enumerate(zip(P, R)):
        t = unit(*(P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)])); a = unit(*np.cross(face, t)); c = np.cross(t, a)
        rings.append([p + a * r * math.cos(q) + c * r * flat_ * math.sin(q) for q in np.linspace(0, 2 * math.pi, seg, endpoint=False) + math.pi / seg])
    for A, B in zip(rings, rings[1:]):
        for j in range(seg):
            k = (j + 1) % seg; F.append(list(range(len(V), len(V) + 4))); V += [A[j], A[k], B[k], B[j]]
    for A in (rings[0][::-1], rings[-1]):
        F.append(list(range(len(V), len(V) + seg))); V += A
    return outward((np.array(V), F))


# ==== the body beneath =========================================================================================================
def add_body(b):
    b.add("abdomen", ell(AC, AR, sub=5), RUST, "body"); b.add("keel", ell((0, 0.205, 0.282), (0.122, 0.156, 0.094)), RUST, "body")
    b.add("thorax", ell((0, 0.050, 0.360), (0.112, 0.092, 0.108)), BODY, "body"); b.add("breast", ell((0, 0.040, 0.268), (0.088, 0.090, 0.076)), BODY, "body")
    b.add("head", ell(FC, FR), PIT, "body"); b.add("headjaw", ell((0, -0.086, 0.272), (0.090, 0.086, 0.056)), PIT, "body")
    b.paint(lambda P: inside(0.352 - P[:, 2], 0.012) * inside(0.085 - P[:, 1], 0.006), "#1A1A1A", on=["abdomen"])
    b.paint(lambda P: 0.7 * inside(np.abs(((P[:, 1] + 0.02) % 0.052) - 0.026) - 0.0045, 0.003) * inside(0.115 - P[:, 1], 0.004) * inside(P[:, 2] - 0.385, 0.01), "#1F1710", on=["abdomen", "keel"])


# ==== the keep on its back =====================================================================================================
def vault(y, a, l):
    """A place on the abdomen: how far along it lies and the turn (degrees) from its crown to +X."""
    y, a, l = np.broadcast_arrays(*(np.ravel(np.asarray(q, float)) for q in (y, a, l))); f = np.sqrt(np.clip(1 - (y / AR[1]) ** 2, 0.02, 1)); w = np.radians(a); p = AC + np.stack([AR[0] * f * np.sin(w), y, AR[2] * f * np.cos(w)], 1); n = (p - AC) / AR ** 2; n /= np.linalg.norm(n, axis=1, keepdims=True); return p + n * l[:, None]


def lapped(b, name, O, lift, tones, thick=0.012, fine=0.030, rise=0.10):
    """A plate on the abdomen from its outline in (along, degrees / 1000), its hinder and lower edge lifted off the next."""
    O = np.array(O, float); lo, hi = O[:, 0].min(), O[:, 0].max(); at = lambda u, v, l: vault(u, v * 1000, np.asarray(l) + rise * (u - lo)); V, F = cutout(at, O, lift, thick, fine); C = ex.lit(V, F, tones); q = (V - AC) / AR; u = (V[:, 1] - AC[1] - lo) / (hi - lo); a = np.abs(np.degrees(np.arctan2(q[:, 0], q[:, 2])))
    C = C * np.interp(u, [0, 0.16, 0.34, 0.52, 0.84, 1], [0.46, 0.72, 1.12, 1.06, 0.90, 0.66])[:, None] * np.interp(a, [0, 55, 85, 106], [1.0, 1.06, 0.92, 0.62])[:, None]; b.add(name, (V, F), None, "body", tint=np.clip(C, 0, 1), fuse=False, surface="metal")


def add_keep(b, tree):
    S = lambda a: a / 1000.0
    # four lapped plates down each flank, each drawn to a point below
    Y = [-0.156, -0.092, -0.022, 0.050, 0.118]
    for s, sd in ((1, "R"), (-1, "L")):
        for i in range(4):
            y0, y1 = Y[i], Y[i + 1] - 0.012; low = [92, 104, 106, 100][i]
            O = [(y0, S(41)), (y1, S(41)), (y1 + 0.006, S(60)), (y1 + 0.004, S(low - 12)), ((y0 + y1) / 2 + 0.014, S(low + 5)), (y0 + 0.004, S(low - 8)), (y0 - 0.002, S(66))]
            lapped(b, f"flank{i}{sd}", [(u, v * s) for u, v in O], 0.013 + 0.001 * i, STEEL)
        # the parapet the battlements stand on
        O = [(-0.160, S(28)), (-0.10, S(31)), (0.0, S(32)), (0.10, S(31)), (0.150, S(27)), (0.156, S(44)), (0.10, S(46)), (0.0, S(47)), (-0.10, S(46)), (-0.164, S(43))]
        lapped(b, f"parapet{sd}", [(u, v * s) for u, v in O], 0.021, SPINE, 0.018, rise=0.0)
        for i, (y, h, w) in enumerate(((-0.140, 0.074, 0.044), (-0.086, 0.128, 0.050), (-0.018, 0.152, 0.054), (0.054, 0.150, 0.052), (0.116, 0.098, 0.044))):
            p = vault(y, 38.0 * s, 0.014)[0]; n = unit(0.30 * s, 0.02 + 0.9 * y, 1); f = np.array([0, 1.0, 0]); f = unit(*(f - n * (f @ n))); x = np.cross(f, n)
            q = lambda u, v, t: p + f * u + n * v + x * t
            V, F = hull([q(-w * 0.62, -0.012, 0.012), q(-w * 0.62, -0.012, -0.012), q(w * 0.62, -0.012, 0.012), q(w * 0.62, -0.012, -0.012), q(-w * 0.34, h * 0.30, 0.0125), q(-w * 0.34, h * 0.30, -0.0125), q(w * 0.40, h * 0.30, 0.0125), q(w * 0.40, h * 0.30, -0.0125), q(w * 0.02, h * 0.92, 0.0075), q(w * 0.02, h * 0.92, -0.0075), q(w * 0.40, h, 0.0055), q(w * 0.40, h, -0.0055)])
            flat(b, f"merlon{i}{sd}", (V, F), "body", SPINE, mirror=False)
    # the roof between the parapets, in three laps
    for i, (y0, y1) in enumerate(((-0.150, -0.055), (-0.060, 0.040), (0.035, 0.128))):
        lapped(b, f"roof{i}", [(y0, S(-29)), (y0, S(29)), (y1, S(29)), (y1 + 0.004, S(12)), (y1 + 0.018, S(0)), (y1 + 0.004, S(-12)), (y1, S(-29))], 0.011 + 0.002 * i, STEEL, fine=0.024)
    # the gate behind: a steel plate, a bronze one below it, two leaves beside them
    at = cast_on(tree, unit(0, 0.94, 0.34), o=AC + (0, 0.10, 0)); lay = lambda nm, O, l, tones: flat(b, nm, cutout(at, O, l, 0.014, 0.035), "body", tones, mirror=False)
    lay("gatehigh", [(-0.092, 0.105), (0.092, 0.105), (0.104, 0.030), (0.060, 0.006), (0, -0.012), (-0.060, 0.006), (-0.104, 0.030)], 0.020, STEEL)
    lay("gatelow", [(-0.080, 0.012), (0.080, 0.012), (0.084, -0.062), (0.040, -0.100), (0, -0.118), (-0.040, -0.100), (-0.084, -0.062)], 0.011, HOOD)
    for s in (1, -1):
        lay(f"leaf{s}", [(s * 0.082, 0.034), (s * 0.140, 0.052), (s * 0.150, -0.040), (s * 0.122, -0.126), (s * 0.088, -0.060)], 0.026, STEEL)


def add_silk(b):
    tip = lambda i, s, k=0.86: (lambda y, h: vault(y, 38.0 * s, 0.014)[0] + unit(0.30 * s, 0.02 + 0.9 * y, 1) * h * k + np.array([0, 0.010, 0]))(*((-0.140, 0.074), (-0.086, 0.128), (-0.018, 0.152), (0.054, 0.150), (0.116, 0.098))[i])
    L = [(tip(1, 1), tip(1, -1), 0.030), (tip(2, 1), tip(2, -1), 0.038), (tip(3, 1), tip(3, -1), 0.034), (tip(1, 1, 0.6), tip(2, -1, 0.7), 0.022), (tip(3, 1, 0.65), tip(2, -1, 0.55), 0.020), (tip(1, 1), tip(2, 1, 0.8), 0.018), (tip(2, 1), tip(3, 1, 0.75), 0.022), (tip(3, 1), tip(4, 1), 0.016), (tip(1, -1), tip(2, -1, 0.8), 0.018), (tip(2, -1), tip(3, -1, 0.75), 0.022), (tip(0, 1), tip(1, 1, 0.7), 0.012), (tip(0, -1), tip(1, -1, 0.7), 0.012)]
    for i, (p, q, sag) in enumerate(L):
        b.add(f"silk{i}", outward(tube([p, p + (q - p) * 0.3 - (0, 0, sag * 0.85), p + (q - p) * 0.7 - (0, 0, sag * 0.85), q], [0.0036] * 4, seg=6, per=4)), SILK, "body", fuse=False, surface="cloth")


# ==== the head behind its bars =================================================================================================
def shell(a, y, k=0.0):
    """The hood's section: the turn from its crown (degrees) and the place along the body."""
    t = np.clip((y + 0.17) / 0.21, 0, 1); rx = 0.108 + 0.012 * t + k; rz = 0.122 - 0.004 * t + k; w = np.radians(a); n = 2.5; c, s = np.cos(w), np.sin(w); r = (np.abs(s) ** n + np.abs(c) ** n) ** (-1 / n)
    return np.stack([rx * r * s, y * np.ones_like(rx), FC[2] + 0.012 * t + rz * r * c], -1)


def add_hood(b):
    def lay(name, O, lift, tones, thick=0.014, mirror=False):
        def at(u, v, l):
            P = shell(v * 1000, u); m = P - np.array([0, 0, FC[2]]) * 1.0; m[:, 1] = 0; m /= np.linalg.norm(m, axis=1, keepdims=True); return P + m * np.asarray(l)[:, None]
        flat(b, name, cutout(at, O, lift, thick, 0.030), "body", tones, mirror)
    lay("neck", [(0.022, -0.105), (0.022, 0.105), (0.088, 0.110), (0.094, 0.0), (0.088, -0.110)], 0.000, GREEN)
    lay("neckband", [(0.076, -0.112), (0.076, 0.112), (0.092, 0.112), (0.098, 0.0), (0.092, -0.112)], 0.006, BRONZE)
    lay("hood", [(-0.150, -0.112), (-0.156, -0.050), (-0.158, 0.0), (-0.156, 0.050), (-0.150, 0.112), (-0.092, 0.122), (-0.050, 0.112), (-0.022, 0.120), (0.012, 0.100), (0.036, 0.062), (0.028, 0.030), (0.046, 0.0), (0.028, -0.030), (0.036, -0.062), (0.012, -0.100), (-0.022, -0.120), (-0.050, -0.112), (-0.092, -0.122)], 0.010, HOOD)
    for i, (a, y, h) in enumerate(((0, -0.115, 0.034), (0, -0.045, 0.046), (0, 0.030, 0.056), (52, -0.110, 0.030), (50, -0.030, 0.040), (-52, -0.110, 0.030), (-50, -0.030, 0.040))):
        p = shell(np.array([float(a)]), np.array([y]))[0]; n = unit(math.sin(math.radians(a)), 0.35, math.cos(math.radians(a))); f = unit(*(np.array([0, 1.0, 0]) - n * n[1])); x = np.cross(f, n); q = lambda u, v, t: p + f * u + n * v + x * t
        flat(b, f"stud{i}", hull([q(-0.022, 0.004, 0), q(0.020, 0.004, 0), q(0, 0.004, 0.012), q(0, 0.004, -0.012), q(0.010, h, 0)]), "body", SPINE, mirror=False)


def bars_at(x, z):
    """The portcullis's own curve: x and z in shares of its half breadth and height."""
    x, z = np.asarray(x, float), np.asarray(z, float); return np.stack([0.112 * x * (1 - 0.10 * np.abs(z) ** 2), -0.198 + 0.050 * np.abs(x) ** 2.4 + 0.034 * np.abs(z) ** 2.4, FC[2] - 0.004 + 0.132 * z], -1)


def add_portcullis(b):
    rod = lambda nm, P, r, tones=BAR: flat(b, nm, outward(tube(P, [r] * len(P), seg=9, per=2)), "body", tones, mirror=False)
    t = np.linspace(-1, 1, 11)
    for i, x in enumerate((-0.98, -0.20, 0.20, 0.98)):
        rod(f"upright{i}", bars_at(np.full(11, x), t * 1.05), 0.0108)
    for i, z in enumerate((-1.0, -0.58, -0.14, 0.52, 1.0)):
        rod(f"crossbar{i}", bars_at(t * 1.04, np.full(11, z)) + (0, -0.006, 0), 0.0118)
    # the points it bites the ground with, and the frame that holds it to the hood
    for i, x in enumerate((-0.98, -0.20, 0.20, 0.98)):
        p = bars_at(x, -1.02); flat(b, f"point{i}", hull([p + (0.013, 0, 0.004), p + (-0.013, 0, 0.004), p + (0, 0.012, 0.004), p + (0, -0.012, 0.004), p + (0, 0.004, -0.038)]), "body", BAR, mirror=False)
    for s in (1, -1):
        for i, z in enumerate((0.92, 0.1, -0.85)):
            p = bars_at(s * 1.0, z); rod(f"stay{i}{s}", [p, p + (s * 0.004, 0.030, 0), p + (-s * 0.004, 0.085, 0.004)], 0.0100, IRON)


OUT = [(-1.0, -0.72), (-0.55, -0.20), (0.05, 0.30), (0.95, 0.92), (1.02, 0.30), (0.70, -0.45), (0.10, -0.86), (-0.55, -0.98)]


def add_face(b, tree):
    f = so.Face(tree, (0, FC[1] - FR[1], FC[2] - 0.070), unit(0, -1, -0.30)); m = [(-0.048, 0.012), (-0.030, 0.000), (-0.016, 0.012), (0.0, 0.000), (0.016, 0.012), (0.030, 0.000), (0.048, 0.012), (0.034, -0.018), (0.020, -0.008), (0.008, -0.024), (-0.008, -0.010), (-0.022, -0.022), (-0.036, -0.010)]
    b.add("teeth", cutout(f.at, m, 0.0050, 0.007, 0.014), "#7F8C80", "body", fuse=False, surface="shell")


def add_eyes(b, tree):
    a, h = 0.0290, 0.0225; E = [so.Face(tree, (0.061, -0.150, FC[2] + 0.018), unit(0.30, -0.95, 0.05), s) for s in (1, -1)]; big = lambda O, m: [(u * a * m, v * h * m) for u, v in O]
    def lay(state):
        for f, s in zip(E, (1, -1)):
            L = [(big(OUT, 1.24), "#0A0F0D", None, 0.0040), (big(OUT, 1.0), EYE, (0.50, 0.80, 0.68), 0.0062), ([(0.02 * a, -0.52 * h), (0.20 * a, -0.04 * h), (0.40 * a, 0.10 * h), (0.40 * a, -0.38 * h), (0.18 * a, -0.66 * h)], "#1C4034", None, 0.0080)]
            so.eye(b, f, "eye" + "LR"[s > 0], state, L, (a, h), "#0A0F0D" if state == "Fierce" else "#A7D2C2", brow=(-0.12, 0.62), bone="body", line=0.36, fine=0.010)
    states(b, lay)


# ==== the legs =================================================================================================================
HOOK = [(-0.0095, 0.060), (0.0095, 0.060), (0.0100, 0.004), (0.022, 0.004), (0.036, 0.018), (0.034, 0.034), (0.048, 0.030), (0.060, 0.056), (0.062, 0.022), (0.070, 0.016), (0.056, -0.004), (0.058, -0.014), (0.040, -0.016), (0.038, -0.027), (0.020, -0.024), (0.004, -0.034), (-0.022, -0.026), (-0.044, -0.008), (-0.056, 0.018), (-0.058, 0.054), (-0.045, 0.030), (-0.032, 0.032), (-0.034, 0.016), (-0.020, 0.004), (-0.0100, 0.004)]


def leg(b, i, bone, hip, knee, foot, cap=1.0, turn=(1.0, 0.0)):
    """One leg on +X and its twin: a short iron thigh, a green guard with a bronze hem over the knee, a long plated shin,
    a cuff with its guard, and the grappling hook."""
    hip, knee, foot = (np.array(p, float) for p in (hip, knee, foot)); A = lambda nm, shape, tones, surface="metal": flat(b, f"{nm}{i}", shape, bone, tones, surface=surface)
    ank = foot + np.array([0, 0, 0.082]); cap *= 0.84; d = unit(*(ank - knee)); f = unit(knee[0] * 0.8, (-1 if i == 0 else -0.35), 0.1); f = unit(*(f - d * (f @ d))); x = np.cross(d, f)
    A("thigh", prism([hip, hip + (knee - hip) * 0.5 + (0, 0, 0.012), knee], [0.026, 0.023, 0.026], None), IRON); A("hub", lathe(knee - np.array([0.0, 0.0, 0.004]) - x * 0.023, x, [(0, 0), (0.016, 0), (0.016, 0.046), (0, 0.046)], seg=14), STEEL)
    ln = np.linalg.norm(ank - knee); w = 0.0285
    A("shin", prism([knee + d * 0.012, knee + d * ln * 0.36, knee + d * ln * 0.62, ank + d * -0.012], [w * 0.80, w, w * 0.92, w * 0.74], None, face=f), IRON)
    q = lambda u, v, t: knee + d * u + x * v + f * t
    A("greave", hull([q(ln * 0.18, 0.026, 0.014), q(ln * 0.18, -0.026, 0.014), q(ln * 0.18, 0, 0.034), q(ln * 0.60, 0.024, 0.012), q(ln * 0.60, -0.024, 0.012), q(ln * 0.60, 0, 0.033), q(ln * 0.74, 0, 0.022), q(ln * 0.18, 0, -0.010), q(ln * 0.60, 0, -0.010)]), LEGST)
    A("scute", hull([q(0.052, 0.022, 0.018), q(0.052, -0.022, 0.018), q(0.052, 0, 0.040), q(0.082, 0.018, 0.020), q(0.082, -0.018, 0.020), q(0.098, 0, 0.034), q(0.052, 0, 0.0), q(0.082, 0, 0.002)]), BRONZE)
    # the guard: a pointed half shell over the knee, its hem in bronze
    def hood(rows, off):
        G = []
        for u, r in rows:
            G.append([knee + d * u + x * (math.sin(a) * (r + off)) + f * (math.cos(a) * (r + off) * 1.02 + 0.002) for a in np.radians(np.linspace(-128, 128, 17))] + [knee + d * u + x * (math.sin(a) * (r + off) * 0.72) + f * (math.cos(a) * (r + off) * 0.72 + 0.002) for a in np.radians(np.linspace(128, -128, 17))])
        return ex.solid(np.array(G))
    A("guard", hood([(u * cap, r * cap) for u, r in ((-0.066, 0.004), (-0.052, 0.015), (-0.028, 0.029), (0.0, 0.0385), (0.030, 0.0425), (0.054, 0.0425))], 0), GREEN, "shell"); A("hem", hood([(0.046 * cap, 0.0435 * cap), (0.060 * cap, 0.0445 * cap)], 0.0022), BRONZE)
    A("cuff", prism([ank - d * 0.040, ank + d * 0.004], [w * 0.98, w * 0.92], None, face=f), IRON); p = lambda u, v, t: ank + d * u + x * v + f * t
    A("spur", hull([p(-0.036, 0.024, 0.014), p(-0.036, -0.024, 0.014), p(-0.026, 0, 0.036), p(0.002, 0.018, 0.016), p(0.002, -0.018, 0.016), p(-0.092, 0, 0.034), p(-0.030, 0, 0.0)]), LEGST)
    A("hook", edge(HOOK, foot + np.array([0, 0, 0.034]), (turn[0], turn[1], 0), (0, 0, 1), 0.0115), STEEL)


def add_legs(b):
    # the foremost pair hangs folded beside the bars, open enough to show them; three pairs carry it
    leg(b, 0, "leg{s}", (0.100, -0.010, 0.390), (0.174, -0.085, 0.425), (0.170, -0.172, DROP), 1.06, (0.96, 0.28))
    leg(b, 1, "hind{s}", (0.100, 0.060, 0.320), (0.218, 0.034, 0.352), (0.276, -0.010, DROP), 1.06, (0.96, 0.28))
    leg(b, 2, "hind{s}.001", (0.110, 0.140, 0.300), (0.228, 0.146, 0.348), (0.274, 0.152, DROP), 1.06)
    leg(b, 3, "hind{s}.002", (0.105, 0.215, 0.300), (0.202, 0.246, 0.350), (0.228, 0.296, DROP), 1.06, (0.96, -0.28))


HEADED = ("head", "hood", "stud", "upright", "crossbar", "point", "stay", "teeth")


def follow(b, ob, parts):
    """What belongs to the head follows the head's bone by a share: its joint lies over it, and a whole nod would swing the
    bars into the breast."""
    k = b.k; at = len(k.surfaces[k.name][0]); H, B = ob.vertex_groups["head"], ob.vertex_groups["body"]
    P, _, W = k.surfaces[k.name]
    for i, p in enumerate(P.tolist()):
        t = SHARE * float(np.clip((-0.010 - p[1]) / 0.05, 0, 1))
        if t > 0.01:
            H.add([i], t, "REPLACE"); B.add([i], 1 - t, "REPLACE")
    for name, n in parts:
        if name.startswith(HEADED):
            r = list(range(at, at + n)); H.add(r, SHARE, "REPLACE"); B.add(r, 1 - SHARE, "REPLACE")
        at += n


def fortarach(src, out):
    k = Kit(src, coat="metal"); b = Bird(k, 1.0, (0, 0, -DROP))
    add_body(b); tree = b.skin(0.0090)
    add_keep(b, tree); add_silk(b); add_hood(b); add_portcullis(b); add_face(b, tree); add_legs(b)
    parts = [(p["name"], len(p["V"])) for p in k.parts if not p["fuse"]]
    ob = b.build(voxel=0.0090, smooth=4, band=0.006, wband=0.03); follow(b, ob, parts)
    add_eyes(b, tree)
    import bpy
    for o in bpy.data.objects:
        if o.type == "MESH" and o.name.startswith("eyes."):
            r = list(range(len(o.data.vertices))); o.vertex_groups["head"].add(r, SHARE, "REPLACE"); o.vertex_groups["body"].add(r, 1 - SHARE, "REPLACE")
    k.export(out)


if __name__ == "__main__":
    fortarach(*args())
