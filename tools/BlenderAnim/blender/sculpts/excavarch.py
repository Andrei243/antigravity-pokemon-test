# Excavarch (No. 2530 of our own, grown from Excadrill) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/excavarch.py -- <the export's Excavarch.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/unova/2530-Excavarch.jpg) and its three views: Excadrill grown broad and
# armoured, a mole that has become its own mine: a miner's helmet whose crest is a great red drill wound with two steel
# spirals, a steel mask over the jaw and hard yellow eyes under the brim; an arched back of slate plates framed in brown,
# rust scales along their sides, down to a short banded tail; slate and rust on the shoulders, the breast and the knees;
# and ochre gauntlets with three long steel blades each. Everything is measured in the model's own height.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, sheet, srgb, unit, spline, smoothstep, inside, outward, axes, sibling, args

gl = sibling("glacirune")
Bird, ramp = gl.Bird, gl.ramp
cutout = sibling("totemsight").cutout
states = sibling("raitenko").states
lick = sibling("kirinine").lick
gu = sibling("guillotyne")
so = sibling("somnarna")

FUR, FURD, FACE, INK = "#69503F", "#46362E", "#8E6B4E", "#17110F"
SLATE, STEEL, HELM = ("#394346", "#64737A", "#20272A"), ("#74726D", "#ABA8A1", "#403E3C"), ("#575452", "#8D8A85", "#302E2E")      # a quarter darker than the drawing's: the game's light lifts iron
JAW, WORM = ("#645F59", "#928D85", "#393632"), ("#6A7175", "#A0A7AB", "#383D40")
RUST, OCHRE, TRIM, RED = ("#82452F", "#AE6A4A", "#4E261B"), ("#9A5E24", "#C2833C", "#643812"), ("#594638", "#8A715E", "#33271F"), ("#8E1F2E", "#C8424C", "#4C0F1A")


def plate(b, name, shape, metal, bone, mirror=False, surface="metal"):
    V, F = outward(shape); b.add(name, (V, F), None, bone, tint=gu.tone(V, F, metal), fuse=False, mirror=mirror, surface=surface)


def panel(at, u0, u1, lo, hi, lift, sunk, nu=13, nv=5):
    """A plate on at(u, v, lift) between u0 and u1 across and the curves lo(u) and hi(u) along: an even net, its rim hard."""
    U = np.linspace(u0, u1, nu); G = []
    for l in (lift, lift - sunk):
        G.append(np.stack([at(U, lo(U) + (hi(U) - lo(U)) * q, np.full(nu, l)) for q in np.linspace(0, 1, nv)], 1).reshape(-1, 3))
    g = lambda i, j: i * nv + j; m = nu * nv
    F = [[g(i, j), g(i + 1, j), g(i + 1, j + 1), g(i, j + 1)] for i in range(nu - 1) for j in range(nv - 1)]; F += [[m + q for q in f[::-1]] for f in F]
    rim = [g(i, 0) for i in range(nu)] + [g(nu - 1, j) for j in range(1, nv)] + [g(i, nv - 1) for i in range(nu - 2, -1, -1)] + [g(0, j) for j in range(nv - 2, 0, -1)]; k = len(rim)
    F += [[2 * m + (i + 1) % k, 2 * m + i, 2 * m + k + i, 2 * m + k + (i + 1) % k] for i in range(k)]
    return outward((np.vstack([G[0], G[1], G[0][rim], G[1][rim]]), F))


def cap(c, r, n, up=(0, 0, 1.0)):
    """The skin of an ellipsoid seen from outside along -n: at(u, v, lift), u to its right and v up, as tangents."""
    c, r, n = np.array(c, float), np.array(r, float), unit(*n); x = unit(*np.cross(np.array(up, float), n)); y = np.cross(n, x)
    def at(u, v, l):
        u, v = np.asarray(u, float), np.asarray(v, float); d = n + u[:, None] * x + v[:, None] * y; d /= np.linalg.norm(d, axis=1, keepdims=True)
        e = d / np.sqrt(((d / r) ** 2).sum(1, keepdims=True)); m = e / r ** 2; m /= np.linalg.norm(m, axis=1, keepdims=True); return c + e + m * np.asarray(l, float)[:, None]
    return at


CHEST, CHESTR = (0, 0.02, 0.6), (0.2, 0.19, 0.17)
BELLY, BELLYR = (0, 0.0, 0.42), (0.178, 0.185, 0.165)


def add_body(b):
    b.add("chest", ell(CHEST, CHESTR), FUR, "body"); b.add("belly", ell(BELLY, BELLYR), FUR, "body")
    b.add("back", tube([(0, 0.02, 0.82), (0, 0.1, 0.74), (0, 0.15, 0.6), (0, 0.15, 0.44), (0, 0.13, 0.3)], [0.13, 0.17, 0.18, 0.17, 0.14]), FURD, "body")
    b.add("neck", tube([(0, -0.02, 0.72), (0, -0.12, 0.76)], [0.13, 0.115]), FURD, "head")
    b.add("skull", ell((0, -0.175, 0.775), (0.122, 0.125, 0.105)), FACE, "head")
    b.add("thigh", ell((0.148, 0.01, 0.265), (0.108, 0.125, 0.135), rot=(0, -10, 0)), FUR, "leg{s}", mirror=True)
    b.add("shin", tube([(0.165, -0.005, 0.2), (0.172, 0.0, 0.1)], [0.092, 0.088]), FURD, "leg{s}", mirror=True)
    b.add("foot", ell((0.18, -0.045, 0.045), (0.094, 0.13, 0.046)), FUR, "leg{s}", mirror=True)
    # the tail: short, thick, curling up at its end and a little to +X
    b.add("tail", tube([(0, 0.17, 0.24), (0.02, 0.27, 0.165), (0.05, 0.365, 0.135), (0.085, 0.44, 0.165), (0.105, 0.49, 0.225)], [0.12, 0.1, 0.078, 0.047, 0.012]), TRIM[0], "body")
    b.paint(lambda P: inside(np.abs(P[:, 0]) - 0.115, 0.012) * inside(P[:, 1] + 0.12, 0.02), FACE, on=["skull"])
    for i, x in enumerate((-0.052, 0.0, 0.052)):
        p = np.array([0.18 + x, -0.135 + 6 * x * x, 0.056]); plate(b, f"toe{i}", lick([p, p + (x * 0.2, -0.045, 0.004), p + (x * 0.4, -0.085, -0.046)], [0.027, 0.027, 0.002], (1, 0, 0), 0.8), STEEL, "leg{s}", mirror=True)


def add_shell(b):
    """The back: six slate plates each lapping the next, brown frames standing over them, rust scales down both sides."""
    line = spline([(0, y, z) for y, z in ((-0.01, 0.955), (0.1, 0.96), (0.21, 0.89), (0.28, 0.78), (0.315, 0.65), (0.32, 0.52), (0.31, 0.39), (0.29, 0.29))], n=90); T = np.gradient(line, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); N = np.stack([np.zeros(90), T[:, 2], -T[:, 1]], 1); N *= np.sign((N @ np.array([0, 1.0, 0.5])).sum())
    W = np.interp(np.linspace(0, 1, 90), [0, 0.3, 0.7, 1], [0.185, 0.2, 0.19, 0.15]); D = 0.15
    def skin(step):
        def at(u, v, l):
            u, v = np.asarray(u, float), np.asarray(v, float); q = np.clip(v, 0, 1) * 89; g = lambda A: np.stack([np.interp(q, np.arange(90), A[:, i]) for i in range(3)], 1)
            a = u * 1.25; L, M = g(line), g(N); w = np.interp(q, np.arange(90), W); h = D + np.asarray(l, float) + step(v); k = (w + np.asarray(l, float) + step(v))
            return L - M * D + M * (h * np.cos(a))[:, None] + np.outer(k * np.sin(a), (1.0, 0, 0))
        return at
    m = 6; e = np.linspace(0.02, 0.98, m + 1)
    for i in range(m):
        a0, a1 = e[i], e[i + 1]; at = skin(lambda v, a0=a0, a1=a1: 0.03 * np.clip((v - a0) / (a1 - a0), 0, 1.3)); d = a1 - a0
        plate(b, f"plate{i}", panel(at, -0.8, 0.8, lambda u, a0=a0: a0 - 0.05 + 0.03 * np.abs(u), lambda u, a1=a1: a1 - 0.035 + 0.035 * np.abs(u), 0.012, 0.05), SLATE, "body")
        plate(b, f"rib{i}", panel(at, -0.92, 0.92, lambda u, a1=a1: a1 - 0.07 + 0.05 * np.abs(u), lambda u, a1=a1: a1 - 0.026 + 0.05 * np.abs(u), 0.032, 0.062, nv=3), TRIM, "body")
        for s in (1, -1):
            plate(b, f"scale{i}{s}", panel(at, 0.8 * s, 1.27 * s, lambda u, a0=a0: a0 - 0.02 + 0.09 * (np.abs(u) - 0.8), lambda u, a1=a1: a1 + 0.02 + 0.07 * np.sin((np.abs(u) - 0.8) / 0.47 * 2.4), 0.018, 0.05, nu=7), RUST, "body")
            plate(b, f"edge{i}{s}", panel(at, 0.74 * s, 0.87 * s, lambda u, a0=a0: 0 * u + a0, lambda u, a1=a1: 0 * u + a1, 0.026, 0.05, nu=3), TRIM, "body")
    # the collar: a heavy brown arch behind the helmet, dark within
    q = np.radians(np.linspace(-88, 88, 25)); n = 25; V = []
    for a in q:
        o = np.array([math.sin(a), 0, math.cos(a)]); c = np.array([0, 0.0, 0.79]) + o * (0.2, 0, 0.185) + np.array([0, 0.05 * (1 - math.cos(a)) - 0.015, 0.02 * math.cos(3 * a) ** 2 * math.cos(a)]); w = 0.03 + 0.05 * max(math.cos(a), 0) ** 0.7
        V += [c + o * h + (0, y, 0) for h, y in ((-0.02, -w * 0.85), (0.008, -w), (0.034, -w * 0.5), (0.03, w), (-0.02, w))]
    F = [[i * 5 + j, i * 5 + (j + 1) % 5, i * 5 + 5 + (j + 1) % 5, i * 5 + 5 + j] for i in range(n - 1) for j in range(5)] + [[4, 3, 2, 1, 0], [n * 5 - 5 + j for j in range(5)]]
    plate(b, "collar", (np.array(V), F), TRIM, "body")
    b.add("hollow", outward(ell((0, 0.055, 0.79), (0.185, 0.06, 0.17), sub=3)), "#1E2225", "body", fuse=False)
    # the tail's bands: rust over its root, slate, then ochre and brown rings
    L = spline([(0, 0.17, 0.24), (0.02, 0.27, 0.165), (0.05, 0.365, 0.135), (0.085, 0.44, 0.165), (0.105, 0.49, 0.225)], n=60); r = np.interp(np.linspace(0, 1, 60), np.linspace(0, 1, 5), [0.12, 0.1, 0.078, 0.047, 0.012]); G = np.gradient(L, axis=0); G /= np.linalg.norm(G, axis=1, keepdims=True)
    for i, (t0, t1, up, metal, arc) in enumerate(((0.12, 0.36, 0.014, RUST, 85), (0.36, 0.52, 0.01, SLATE, 80), (0.52, 0.68, 0.008, RUST, 80), (0.14, 0.32, 0.006, OCHRE, -88), (0.36, 0.5, 0.006, OCHRE, -92), (0.54, 0.67, 0.006, OCHRE, -92), (0.72, 0.83, 0.006, OCHRE, -92))):
        def at(u, v, l, up=up, t0=t0, t1=t1, sg=np.sign(arc)):
            q = np.clip(np.asarray(v, float), 0, 1) * 59; f = lambda A: np.stack([np.interp(q, np.arange(60), A[:, k]) for k in range(3)], 1); C, X = f(L), f(G); h = np.interp(q, np.arange(60), r) + up + np.asarray(l, float)
            top = np.array([0, 0.2, 1.0]) * sg; Y = top - X * (X @ top)[:, None]; Y /= np.linalg.norm(Y, axis=1, keepdims=True); Z = np.cross(X, Y); a = np.radians(np.asarray(u, float) * 100); return C + Y * (h * np.cos(a))[:, None] + Z * (h * np.sin(a))[:, None]
        w = abs(arc) / 100; plate(b, f"band{i}", cutout(at, [(-w, t0), (0, t0 - 0.02), (w, t0), (w, t1), (0, t1 - 0.02), (-w, t1)], 0.004, 0.02, 0.15), metal, "body")


def add_helmet(b):
    c, r = np.array([0, -0.165, 0.835]), np.array([0.142, 0.15, 0.135]); tilt = math.radians(-7)
    M = np.array([[1, 0, 0], [0, math.cos(tilt), -math.sin(tilt)], [0, math.sin(tilt), math.cos(tilt)]]); T = lambda V: (np.asarray(V) - c) @ M.T + c
    def turned(shape):
        return T(shape[0]), shape[1]
    V, F = ell(c, r, sub=4); V = V.copy(); V[:, 2] = np.maximum(V[:, 2], c[2] - 0.02); plate(b, "dome", turned((V, F)), HELM, "head")
    th = np.linspace(0, 2 * math.pi, 49)[:-1]; prof = ((0.93, 0.012), (1.02, 0.022), (1.2, 0.006), (1.27, -0.014), (1.26, -0.03), (1.0, -0.022), (0.93, -0.02)); V = []                                       # the brim, longer before the eyes and lifted there
    for t in th:
        x, y = math.sin(t), -math.cos(t); lng = 1 + 0.07 * max(0, -y) ** 2
        V += [c + (x * r[0] * p * (1.0 if p < 1.05 else 1.0), y * r[1] * (1 + (p - 1) * (lng if p > 1.05 else 1)), h) for p, h in prof]
    k = len(prof); n = len(th); F = [[i * k + j, i * k + (j + 1) % k, ((i + 1) % n) * k + (j + 1) % k, ((i + 1) % n) * k + j] for i in range(n) for j in range(k)]; plate(b, "brim", turned((np.array(V), F)), HELM, "head")
    at0 = cap(c, r, (0, 0, 1), up=(0, 1, 0)); at = lambda u, v, l: T(at0(u, v, l))
    for i, x in enumerate((-0.62, 0.0, 0.62)):                                                                                # ribs from front to back
        w = 0.1 if i != 1 else 0.13; plate(b, f"rib_{i}", cutout(at, [(x - w, -2.2), (x - w * 0.9, 0), (x - w, 2.2), (x + w, 2.2), (x + w * 0.9, 0), (x + w, -2.2)], 0.012, 0.02, 0.35), HELM, "head")
    for i, a in enumerate((42, -42, 100, -100)):                                                                              # clamps on the brim
        o = np.array([math.sin(math.radians(a)), -math.cos(math.radians(a)), 0]); s = np.array([-o[1], o[0], 0]); p = c + o * r * 1.02 + (0, 0, 0.012)
        plate(b, f"clamp{i}", turned(hull([p + s * u * 0.028 * w + o * d + (0, 0, h) for u in (-1, 1) for w, d, h in ((1, 0.028, 0), (1, -0.02, 0), (0.8, 0.012, 0.045), (0.8, -0.03, 0.045))])), HELM, "head")
    # the drill: a red cone, a steel point and two spirals wound round it half a turn apart
    d = unit(-0.26, -1, 0.16); p = c + np.array([-0.018, -0.085, 0.045]); L = 0.43; x, y = axes(d); R = lambda s: 0.094 * (1 - s) ** 0.86 + 0.007
    V, F = lathe(p, d, [(0, -0.02), (0.1, -0.02)] + [(R(s), L * s) for s in np.linspace(0.0, 0.93, 12)] + [(0, L)], seg=28); C = gu.tone(V, F, RED); far = ((V - p) @ d / L)[:, None] > 0.84; b.add("drill", (V, F), None, "head", tint=np.where(far, gu.tone(V, F, STEEL), C), fuse=False, surface="metal")
    for j in range(2):
        s = np.linspace(0.0, 0.86, 74); a = 2 * math.pi * (2.55 * s ** 0.92 + 0.5 * j) + 0.6; w = np.interp(s, [0, 0.1, 0.8, 0.86], [0.021, 0.024, 0.011, 0.002]); rr = np.array([R(q) for q in s]); V = []
        for q, t, k_, g in zip(s, a, rr, w):
            o = x * math.cos(t) + y * math.sin(t); m = p + d * L * q; V += [m + o * (k_ - 0.012) - d * g, m + o * (k_ + g * 0.75) - d * g * 0.55, m + o * (k_ + g * 1.0) + d * g * 0.15, m + o * (k_ + g * 0.6) + d * g * 0.75, m + o * (k_ - 0.012) + d * g]
        F = [[i * 5 + e, i * 5 + (e + 1) % 5, i * 5 + 5 + (e + 1) % 5, i * 5 + 5 + e] for i in range(73) for e in range(5)] + [[4, 3, 2, 1, 0], [365 + e for e in range(5)]]; plate(b, f"spiral{j}", (np.array(V), F), WORM, "head")
    o = lathe(p - d * 0.012, d, [(0, -0.03), (0.118, -0.03), (0.121, 0.0), (0.112, 0.02), (0, 0.02)], seg=28); plate(b, "seat", o, HELM, "head")


def add_mask(b):
    """The steel jaw: a square muzzle, a bar up the nose, a guard back along each cheek to an ochre ear cup."""
    box = lambda pts: hull(pts)
    plate(b, "muzzle", box([(x * s, y, z) for s in (1, -1) for x, y, z in ((0.07, -0.318, 0.728), (0.052, -0.352, 0.7), (0.05, -0.345, 0.648), (0.066, -0.31, 0.625), (0.1, -0.24, 0.725), (0.095, -0.23, 0.635), (0.05, -0.23, 0.62))]), JAW, "head")
    plate(b, "grille", box([(x, y, z) for x in (-0.026, 0.026) for y, z in ((-0.36, 0.672), (-0.352, 0.632), (-0.31, 0.632), (-0.31, 0.672))]), HELM, "head")
    plate(b, "bridge", box([(x * s, y, z) for s in (1, -1) for x, y, z in ((0.034, -0.322, 0.725), (0.026, -0.316, 0.775), (0.036, -0.262, 0.795), (0.044, -0.27, 0.725))]), HELM, "head")
    plate(b, "guard", box([(0.082, -0.285, 0.745), (0.098, -0.27, 0.69), (0.085, -0.25, 0.63), (0.128, -0.17, 0.775), (0.136, -0.17, 0.7), (0.115, -0.13, 0.65), (0.128, -0.12, 0.775), (0.1, -0.12, 0.66)]), JAW, "head", mirror=True)
    plate(b, "strap", box([(0.12, -0.16, 0.83), (0.135, -0.13, 0.83), (0.137, -0.14, 0.7), (0.137, -0.09, 0.72), (0.13, -0.08, 0.83), (0.11, -0.1, 0.7)]), HELM, "head", mirror=True)
    plate(b, "cup", lathe((0.128, -0.12, 0.785), (1, -0.15, 0.1), [(0, 0), (0.036, 0), (0.034, 0.017), (0, 0.02)], seg=16), OCHRE, "head", mirror=True)


def add_armour(b):
    at = cap(CHEST, CHESTR, (0, -1, 0.05)); pec = [(0.03, 0.62), (0.32, 0.7), (0.72, 0.5), (0.95, 0.05), (0.75, -0.42), (0.36, -0.5), (0.05, -0.3)]
    plate(b, "pec", cutout(at, pec, 0.03, 0.05, 0.2), SLATE, "body", mirror=True)
    at = cap(BELLY, BELLYR, (0, -1, 0.05)); plate(b, "girdle", cutout(at, [(-0.92, 0.62), (0, 0.84), (0.92, 0.62), (1.05, 0.1), (0.72, 0.02), (0.55, 0.32), (0, 0.42), (-0.55, 0.32), (-0.72, 0.02), (-1.05, 0.1)], 0.026, 0.045, 0.2), RUST, "body")
    plate(b, "paunch", cutout(at, [(-0.6, 0.34), (0, 0.46), (0.6, 0.34), (0.78, 0.0), (0.66, -0.36), (0.3, -0.62), (-0.3, -0.62), (-0.66, -0.36), (-0.78, 0.0)], 0.017, 0.04, 0.2), OCHRE, "body")
    plate(b, "seam", cutout(at, [(-0.022, 0.36), (0.022, 0.36), (0.022, -0.55), (-0.022, -0.55)], 0.019, 0.012, 0.2), ("#7A4418", "#8E5424", "#5C3210"), "body")
    # knees and shins
    k = cap((0.158, -0.035, 0.215), (0.09, 0.1, 0.085), (0.25, -1, 0.1)); plate(b, "knee", cutout(k, [(-0.7, 0.55), (0, 0.85), (0.75, 0.5), (0.9, -0.2), (0.45, -0.75), (-0.35, -0.75), (-0.8, -0.2)], 0.012, 0.04, 0.25), SLATE, "leg{s}", mirror=True)
    V, F = lathe((0.172, 0.0, 0.0), (0, 0, 1), [(0.08, 0.07), (0.106, 0.07), (0.11, 0.085), (0.103, 0.1), (0.1, 0.145), (0.107, 0.16), (0.08, 0.165), (0.08, 0.07)], seg=26); plate(b, "greave", (V, F), SLATE, "leg{s}", mirror=True)
    # shoulders: a slate cap rimmed, a rust plate on it
    c, r = (0.272, 0.012, 0.66), (0.128, 0.145, 0.142); at = cap(c, r, (0.78, -0.36, 0.58))
    plate(b, "pauldron", cutout(at, so.oval(1.32, 1.12, (0, 0.06), n=20, p=2.6), 0.0, 0.04, 0.24), SLATE, "body", mirror=True)
    plate(b, "inset", cutout(at, [(-0.82, 0.62), (0, 0.78), (0.82, 0.62), (0.95, 0.0), (0.6, -0.12), (0.52, -0.42), (0, -0.34), (-0.52, -0.42), (-0.6, -0.12), (-0.95, 0.0)], 0.015, 0.03, 0.24), RUST, "body", mirror=True)
    plate(b, "hem", cutout(at, [(-1.25, -0.6), (0, -0.78), (1.25, -0.6), (1.32, -0.86), (0, -1.12), (-1.32, -0.86)], 0.017, 0.045, 0.24), SLATE, "body", mirror=True)


ELBOW, WRIST, HAND = np.array([0.315, 0.045, 0.505]), np.array([0.335, -0.13, 0.385]), np.array([0.333, -0.195, 0.345])


def add_arms(b):
    b.add("upper", tube([(0.255, 0.01, 0.66), (0.292, 0.035, 0.57), ELBOW], [0.088, 0.086, 0.08]), FUR, "arm{s}", mirror=True)
    b.add("fore", tube([ELBOW, (ELBOW + WRIST) / 2 + (0.006, 0.004, -0.006), WRIST], [0.084, 0.096, 0.084]), FUR, "arm{s}", mirror=True)
    d = unit(*(WRIST - ELBOW)); x, y = axes(d)
    plate(b, "cuff", lathe(WRIST - d * 0.012, d, [(0.075, -0.038), (0.106, -0.038), (0.113, -0.02), (0.113, 0.02), (0.104, 0.036), (0.075, 0.036), (0.075, -0.038)], seg=24), TRIM, "arm{s}", mirror=True)
    # a slate guard over the forearm, its point standing up behind the elbow
    o = unit(0.75, 0.1, 0.65); o = unit(*(o - d * (o @ d))); s = np.cross(d, o); Ln = np.linalg.norm(WRIST - ELBOW)
    def at(u, v, l):
        a = np.asarray(u, float) * 1.2; v = np.asarray(v, float); h = 0.104 + np.asarray(l, float) + 0.03 * np.clip(0.25 - v, 0, 1); return ELBOW + d * (v * Ln)[:, None] + (o * np.cos(a)[:, None] + s * np.sin(a)[:, None]) * h[:, None]
    plate(b, "vambrace", cutout(at, [(-0.95, 0.78), (0.95, 0.78), (1.0, 0.25), (0.6, -0.12), (0.18, -0.52), (-0.1, -0.2), (-0.6, -0.12), (-1.0, 0.25)], 0.004, 0.04, 0.2), SLATE, "arm{s}", mirror=True)
    # the ochre hand, a knuckle at each blade's root, and the blades: two long ones before, a third inside like a thumb
    plate(b, "palm", ell(HAND + (0, -0.012, -0.002), (0.088, 0.085, 0.072), rot=(-28, 0, 0), sub=3), OCHRE, "arm{s}", mirror=True, surface="shell")
    for i, (off, e, L, w) in enumerate((((0.045, -0.06, -0.02), (0.1, -0.52, -0.85), 0.3, 0.056), ((-0.024, -0.07, -0.022), (-0.1, -0.6, -0.8), 0.325, 0.062), ((-0.09, -0.02, 0.004), (-0.34, -0.55, -0.74), 0.215, 0.044))):
        p, e = HAND + np.array(off), unit(*e); q = unit(*np.cross(e, (0.0, -0.8, 0.6))); f = np.cross(q, e); f = f if f[1] < 0 else -f; cur = -f
        plate(b, f"knuckle{i}", tube([HAND + (np.array(off) * 0.35), p - e * 0.01, p + e * 0.035, p + e * 0.052], [w * 1.1, w * 1.12, w * 0.98, w * 0.8], seg=12, per=3), OCHRE, "arm{s}", mirror=True, surface="shell")
        mid, tip = p + e * L * 0.5 + f * L * 0.09, p + e * L - f * L * 0.13
        plate(b, f"blade{i}", hull([p + e * 0.01 + q * w * 0.72, p + e * 0.01 - q * w * 0.72, p + e * 0.01 + f * w * 0.75, p + e * 0.01 - f * w * 0.6, mid + q * w * 0.72, mid - q * w * 0.72, mid + f * w * 0.62, mid - f * w * 0.5, p + e * L * 0.78 + f * L * 0.03 + q * w * 0.42, p + e * L * 0.78 + f * L * 0.03 - q * w * 0.42, p + e * L * 0.78 + f * L * 0.03 + f * w * 0.34, tip], merge=1.0), STEEL, "arm{s}", mirror=True)


def excavarch(src, out):
    k = Kit(src, coat="fur"); b = Bird(k, 0.54)
    add_body(b); skull = b.skin(0.0135)
    add_shell(b); add_helmet(b); add_mask(b); add_armour(b)
    b.build(voxel=0.0135, smooth=5, band=0.008, wband=0.03)
    add_arms(b); b.build(voxel=0.0135, smooth=5, band=0.008, wband=0.03, name="arms")
    E = [so.Face(skull, (0.069, -0.27, 0.768), (0.42, -0.9, 0.06), s) for s in (1, -1)]
    a, h = 0.043, 0.036
    cut = lambda O, g: so.clip(O, 0.32 * h * g, 0.42)
    amber = lambda u, v: ramp((v + h) / (1.6 * h), [(0, "#FFE27A"), (0.6, "#F2B92E"), (1, "#C88416")])
    def lay(state):
        for f, sd in zip(E, "RL"):
            so.eye(b, f, "eye" + sd, state, [(cut(so.oval(a * 1.26, h * 1.26), 1.25), INK, None, 0.004), (cut(so.oval(a, h), 1.0), amber, None, 0.007), (so.oval(a * 0.36, h * 0.44, (-0.14 * a, -0.2 * h), n=16), INK, None, 0.0095), (so.oval(a * 0.09, h * 0.11, (-0.24 * a, -0.08 * h), n=8), "#FFF6D0", None, 0.012)],
                   (a, h), INK, brow=(0.02, 0.62), line=0.34, fine=0.025)
            if state == "Open":
                b.add("brow" + sd, cutout(f.at, so.stroke([(-a * 1.35, 0.32 * h - 0.42 * a * 1.35), (0, 0.34 * h), (a * 1.3, 0.32 * h + 0.42 * a * 1.3)], 0.022), 0.0105, 0.008, 0.03), INK, "head", fuse=False, surface="skin")
    states(b, lay)
    k.export(out)


if __name__ == "__main__":
    excavarch(*args())
