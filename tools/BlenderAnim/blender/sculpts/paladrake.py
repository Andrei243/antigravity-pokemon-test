# Paladrake (No. 2865 of our own, grown from Sirfetch'd) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/paladrake.py -- <the export's Paladrake.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/galar/2865-Paladrake.jpg) and its three views: Sirfetch'd armoured as a
# paladin: a stout white duck in a cuirass, pauldrons and tassets of pale steel, an open helm with a great white plume,
# its black brows kept over a scowl, the shield become a heater of one green leaf bound in riveted steel (on +X), and in its
# other fist the leek grown into a lance, whose long point of steel is what a player must see first.
# The export carries its lance far over its head (1.06 tall); the drawing's lance stands no higher than the plume, and is
# built so, about 0.56 tall.
# `around` (steel over an oval trunk, its edges any line), `heater` (a bowed shield with a rim and a leaf) and `foot` (a
# webbed foot) are of use to others.
# Joints: body (0, 0, 0.275), head (0, -0.01, 0.385), arm (0.073, -0.021, 0.33), leg (0.042, 0, 0.143), tail (0, 0.073, 0.253).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import bpy
import numpy as np
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, lathe, hull, srgb, unit, axes, frames, inside, smoothstep, outward, spline, sibling, args

gl = sibling("glacirune")
Bird, ramp = gl.Bird, gl.ramp
ex = sibling("excavabbit")
cutout = sibling("totemsight").cutout
ph = sibling("pharaurum")
tress = sibling("majesthound").tress
lick = sibling("kirinine").lick
eased = sibling("mephitarch").eased
brush = sibling("lelenui").brush

WHITE, SHADE, LIGHT, DEEP = "#D9DAD8", "#B3B1AF", "#E2E3E1", "#8F8D90"
STEEL, STEEL2 = ("#506370", "#869CA9", "#C2D2D9"), ("#475965", "#768C99", "#B0C2CB")
BRIGHT = ("#6B7E8B", "#A9BBC5", "#E6EFF3")
BILL, BILLD, LEG = ("#A85F26", "#DE8B38", "#F2AE5E"), "#7A3F1A", ("#A05A22", "#D98534", "#EBA453")
LEEK, LEEKL, LEEKD, STALK = "#5E8F3A", "#8DBB56", "#3C6828", "#C6DA98"
LEAF, VEIN, STRAP = "#56893A", "#93B967", "#4A3A30"
INK, IRIS, EYE = "#1C1A1E", "#4A4A54", "#EEF0F0"
H = np.array([0.0, -0.014, 0.396])


def lit(b, name, shape, tones, bone, mirror=False, surface="metal", dim=None):
    V, F = outward(shape); C = ex.lit(V, F, tones)
    b.add(name, (V, F), None, bone, tint=np.clip(C if dim is None else C * dim[:, None], 0, 1), fuse=False, mirror=mirror, surface=surface)


def stud(b, name, p, n, r, bone, mirror=False):
    lit(b, name, lathe(p, n, [(0, -r * 0.5), (r, -r * 0.5), (r * 0.94, r * 0.25), (r * 0.55, r * 0.65), (0, r * 0.8)], seg=9), BRIGHT, bone, mirror)


# ==== the duck ===================================================================================================================
def add_body(b):
    def pear(V):
        V = V.copy(); s = 1 + 0.06 * np.clip(-V[:, 2], 0, 1) - 0.12 * np.clip(V[:, 2], 0, 1); V[:, 0] *= s; V[:, 1] *= s; return V
    b.add("belly", ell((0, 0.006, 0.16), (0.095, 0.1, 0.09), deform=pear), WHITE, "body")
    b.add("trunk", ell((0, 0.0, 0.245), (0.07, 0.066, 0.075)), WHITE, "body")
    b.add("thigh", ell((0.052, -0.004, 0.112), (0.0515, 0.06, 0.05)), WHITE, "leg{s}", mirror=True)
    b.add("neck", tube([(0, 0.002, 0.3), (0, -0.005, 0.34), (0, -0.01, 0.375)], [0.052, 0.044, 0.045]), WHITE, "body")
    b.add("head", ell(H, (0.053, 0.055, 0.055)), WHITE, "head")
    b.add("rump", tube([(0, 0.07, 0.165), (0.004, 0.118, 0.172), (0.012, 0.155, 0.195)], [0.06, 0.042, 0.02]), WHITE, "tail")
    b.paint(lambda P: 0.75 * smoothstep(0.125, 0.075, P[:, 2]), SHADE); b.paint(lambda P: 0.5 * smoothstep(0.02, 0.0, np.abs(P[:, 0])) * smoothstep(0.125, 0.09, P[:, 2]), DEEP, on=["thigh", "belly"])
    # tufts: the three feathers of its tail, and a few that turn up at the breeches' hem
    for i, (p, d, L, w) in enumerate((((0.008, 0.125, 0.18), (0.12, 0.6, 0.62), 0.082, 0.036), ((0.03, 0.12, 0.17), (0.32, 0.6, 0.42), 0.07, 0.032), ((-0.02, 0.12, 0.172), (-0.22, 0.62, 0.45), 0.07, 0.032))):
        p, d = np.array(p), unit(*d); V, F = lick([p - d * 0.03, p + d * L * 0.3, p + d * L * 0.7 + (0, 0, 0.004), p + d * L + (0, -0.003, 0.01)], [w * 0.95, w, w * 0.8, w * 0.3], (0, -0.6, 0.8), 0.5)
        lit(b, f"tailfeather{i}", (V, F), (SHADE, WHITE, LIGHT), "tail", surface="fur")
    for i, (a, z, L) in enumerate(((-12, 0.086, 0.017), (30, 0.082, 0.019), (78, 0.087, 0.018), (150, 0.086, 0.018))):
        q = math.radians(a); o = np.array([math.sin(q), -math.cos(q), 0]); p = np.array([0.053, -0.004, z]) + o * [0.043, 0.05, 0]; d = unit(-o[1] * 0.6 + o[0] * 0.1, o[0] * 0.6 + o[1] * 0.1, -0.75)
        V, F = lick([p - d * 0.016, p + d * L * 0.3 + o * 0.003, p + d * L * 0.75 + o * 0.006, p + d * L + o * 0.008], [0.013, 0.014, 0.0085, 0.001], o, 0.35); lit(b, f"cuff{i}", (V, F), (SHADE, "#C6C6C4", WHITE), "leg{s}", True, "fur")


def foot(b, name, p, turn, bone, size=1.0):
    """A webbed foot: three ridged toes spread from the heel, the web between them scalloped, on the ground at p."""
    p = np.array(p, float); A = np.radians([-38 + turn, turn - 2, 36 + turn]); L = np.array([0.056, 0.066, 0.056]) * size; D = [np.array([math.sin(a), -math.cos(a), 0]) for a in A]
    O = [p - D[1] * 0.02 * size + np.cross(D[1], (0, 0, 1)) * s * 0.013 * size for s in (-1, 1)]
    G = [O[1], p + D[0] * L[0] * 0.45] ; edge = [p + D[0] * L[0], p + (D[0] * L[0] + D[1] * L[1]) * 0.47, p + D[1] * L[1], p + (D[1] * L[1] + D[2] * L[2]) * 0.47, p + D[2] * L[2]]
    ring = [O[1]] + edge + [O[0]]; ring = [q[:2] for q in ring]; at = lambda u, v, l: np.stack([u, v, 0.0072 + 0.0125 * np.clip(1 - np.hypot(u - p[0], v - p[1]) / (0.062 * size), 0, 1) + l], -1)
    if np.cross(np.append(ring[1] - ring[0], 0), np.append(ring[2] - ring[1], 0))[2] == 0:
        pass
    V, F = cutout(at, [tuple(q) for q in ring], 0.003, 0.0055, 0.02); V[:, 2] = np.maximum(V[:, 2], 0.0); lit(b, name + "web", (V, F), (LEG[0], "#D07E2F", LEG[1]), bone, surface="scales")
    for i, (d, l) in enumerate(zip(D, L)):
        lit(b, f"{name}toe{i}", tube([p + d * 0.004 + (0, 0, 0.017), p + d * l * 0.55 + (0, 0, 0.0115), p + d * l * 1.02 + (0, 0, 0.0065)], [0.0085 * size, 0.0064 * size, 0.0052 * size], seg=10, per=4), LEG, bone, surface="scales")
    lit(b, name + "heel", ell(p + (0, 0.004, 0.013), (0.0155 * size, 0.0165 * size, 0.013), sub=2), LEG, bone, surface="scales")


def add_legs(b):
    for s, nm in ((1, "R"), (-1, "L")):
        lit(b, "shin" + nm, tube([(0.052 * s, 0.002, 0.095), (0.055 * s, 0.006, 0.055), (0.057 * s, -0.001, 0.02)], [0.0155, 0.0135, 0.0142], seg=14, per=4), LEG, "leg" + nm, surface="scales"); foot(b, "foot" + nm, (0.058 * s, -0.006, 0.0), 16 * s, "leg" + nm, 1.28)


# ==== the steel ==================================================================================================================
def around(C, rx, ry, lo, hi, keel=0.0, p=2.1):
    """An oval trunk's surface: C, rx, ry its middle's y and half sizes against height; at(a, t, l): a degrees from the front,
    t from the line lo(a) to the line hi(a), l off it; keel draws a ridge down its front."""
    Z = C[0]
    def at(a, t, l=0.0):
        a, t = np.broadcast_arrays(np.asarray(a, float), np.asarray(t, float)); w = (a + 180) % 360 - 180; z = lo(w) + (hi(w) - lo(w)) * t; q = np.radians(a); X, Y = np.interp(z, Z, rx), np.interp(z, Z, ry)
        r = (np.abs(np.sin(q) / X) ** p + np.abs(np.cos(q) / Y) ** p) ** (-1 / p) + np.asarray(l) + keel * np.exp(-(w / 14) ** 2); return np.stack([r * np.sin(q), np.interp(z, Z, C[1]) - r * np.cos(q), z], -1)
    return at


def shell(b, name, at, a0, a1, tones, bone, thick=0.009, nu=41, nv=9, bead=None, mirror=False, closed=False):
    """A plate of steel on at between two angles, with a rolled bead along its lower edge."""
    U = np.linspace(a0, a1, nu); W = np.linspace(0, 1, nv); f = lambda l: np.stack([at(U, np.full(nu, w), l) for w in W], 1)
    A, B = f(0.0), f(-thick); V = np.vstack([A.reshape(-1, 3), B.reshape(-1, 3)]); g = lambda i, j: (i % nu if not closed else i % (nu - 1)) * nv + j; k = nu * nv; F = []
    for i in range(nu - 1):
        for j in range(nv - 1):
            F += [[g(i, j), g(i + 1, j), g(i + 1, j + 1), g(i, j + 1)], [k + g(i, j + 1), k + g(i + 1, j + 1), k + g(i + 1, j), k + g(i, j)]]
        for j in (0, nv - 1):
            q = [g(i, j), k + g(i, j), k + g(i + 1, j), g(i + 1, j)]; F.append(q if j == 0 else q[::-1])
    if not closed:
        for i in (0, nu - 1):
            for j in range(nv - 1):
                q = [g(i, j), g(i, j + 1), k + g(i, j + 1), k + g(i, j)]; F.append(q if i == 0 else q[::-1])
    lit(b, name, (V, F), tones, bone, mirror)
    if bead:
        for e, r in bead:
            P = at(U[:-1] if closed else U, np.full(nu - 1 if closed else nu, e), 0.0005); lit(b, f"{name}bead{e}", loop(P, r) if closed else outward(tube(P, [r] * len(P), seg=7, per=1)), BRIGHT, bone, mirror)


def loop(P, r):
    from sculptkit import loop as L
    return L(P, r, seg=7, per=1)


def add_cuirass(b):
    Z = np.array([0.13, 0.165, 0.19, 0.22, 0.25, 0.28, 0.305, 0.322, 0.335]); C = (Z, [0.004, 0.004, 0.002, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0])
    rx, ry = [0.105, 0.1, 0.092, 0.0875, 0.087, 0.086, 0.077, 0.063, 0.052], [0.108, 0.104, 0.098, 0.095, 0.093, 0.087, 0.075, 0.06, 0.05]
    low = lambda a: 0.187 - 0.03 * np.exp(-(a / 38) ** 2); top = lambda a: 0.329 - 0.018 * np.exp(-(a / 26) ** 2)
    at = around(C, rx, ry, low, top, keel=0.005); shell(b, "cuirass", at, 0, 360, STEEL, "body", nu=61, nv=12, closed=True, bead=((1.0, 0.0052),))
    band = around(C, [r + 0.006 for r in rx], [r + 0.006 for r in ry], lambda a: low(a) - 0.013, lambda a: low(a) + 0.007, keel=0.005); shell(b, "waist", band, 0, 360, BRIGHT, "body", nu=61, nv=4, closed=True)
    gorget = around(C, [r + 0.004 for r in rx], [r + 0.004 for r in ry], lambda a: top(a) - 0.02, lambda a: top(a) - 0.001, keel=0.004); shell(b, "gorget", gorget, 0, 360, BRIGHT, "body", nu=61, nv=4, closed=True)
    # the tassets: three plates lapped over each hip
    for j in range(3):
        z = 0.168 - 0.021 * j; t = around(C, [r + 0.0145 + 0.0035 * j for r in rx], [r + 0.0115 + 0.0035 * j for r in ry], lambda a, z=z: z - 0.018 + 0 * a, lambda a, z=z: z + 0.012 + 0 * a)
        shell(b, f"tasset{j}", t, 38 + 2 * j, 112 - 3 * j, STEEL if j % 2 == 0 else STEEL2, "body", nu=15, nv=4, mirror=True, bead=((0.0, 0.0034),))


def add_pauldrons(b):
    for i, (c, r, tones) in enumerate((((0.096, 0.0, 0.312), (0.043, 0.053, 0.036), STEEL), ((0.112, -0.001, 0.293), (0.042, 0.052, 0.04), STEEL2))):
        V, F = ell(c, r, rot=(0, 24 + 10 * i, 0), sub=3, deform=lambda V: np.stack([V[:, 0], V[:, 1], np.maximum(V[:, 2], -0.42)], 1)); lit(b, f"pauldron{i}", (V, F), tones, "body", True)
        q = np.linspace(0, 2 * math.pi, 26, endpoint=False); k = math.sqrt(1 - 0.36 ** 2); m = math.radians(24 + 10 * i); R = np.array([[math.cos(m), 0, math.sin(m)], [0, 1, 0], [-math.sin(m), 0, math.cos(m)]])
        P = np.stack([r[0] * k * np.cos(q), r[1] * k * np.sin(q), np.full(26, -0.36 * r[2])], 1) @ R.T + c; lit(b, f"pauldronrim{i}", loop(P, 0.0048), BRIGHT, "body", True)
    V, F = ell((0.075, 0.0, 0.333), (0.0145, 0.045, 0.026), rot=(0, 20, 0), sub=3); lit(b, "haute", (V, F), BRIGHT, "body", True)       # the standing edge that guards the neck


HRX, HRY, HRZ = 0.0605, 0.0635, 0.062


def helm_at(a, t, l=0.0):
    """The helm: a degrees from the front, t from its lower edge (0) to its crown (1); open at the face."""
    a, t = np.broadcast_arrays(np.asarray(a, float), np.asarray(t, float)); w = np.abs((a + 180) % 360 - 180); e = np.interp(w, [0, 12, 30, 50, 56, 64, 95, 112, 180], [77, 70.5, 65, 71, 88, 139, 134, 126, 128]); f = np.radians(e * (1 - t)); q = np.radians(a)
    s = np.where(f < math.pi / 2, np.sin(f), 1 + 0.02 * (f - math.pi / 2)); z = np.where(f < math.pi / 2, np.cos(f), -(f - math.pi / 2) * 1.12); l = np.asarray(l)
    return H + np.array([0, 0.004, 0.004]) + np.stack([(HRX + l) * s * np.sin(q), -(HRY + l) * s * np.cos(q), (HRZ + l) * z], -1)


def add_helm(b):
    A = [0, 5, 10, 15, 20, 26, 32, 38, 44, 50, 53, 56, 60, 64, 72, 80, 88, 96, 104, 112, 122, 134, 146, 158, 169]; U = np.array(A + [180] + [360 - a for a in A[1:]][::-1], float); nu, nv = len(U), 12; W = np.linspace(0, 0.985, nv)
    G = [np.stack([helm_at(U, np.full(nu, w), l) for w in W], 1) for l in (0.0, -0.007)]; V = np.vstack([G[0].reshape(-1, 3), G[1].reshape(-1, 3)]); k = nu * nv; g = lambda i, j: (i % nu) * nv + j; F = []
    for i in range(nu):
        for j in range(nv - 1):
            F += [[g(i, j), g(i + 1, j), g(i + 1, j + 1), g(i, j + 1)], [k + g(i, j + 1), k + g(i + 1, j + 1), k + g(i + 1, j), k + g(i, j)]]
        F += [[g(i, 0), k + g(i, 0), k + g(i + 1, 0), g(i + 1, 0)], [g(i, nv - 1), g(i + 1, nv - 1), k + g(i + 1, nv - 1), k + g(i, nv - 1)]]
    lit(b, "helm", (V, F), STEEL, "head"); lit(b, "helmedge", loop(helm_at(U, np.zeros(nu), 0.0), 0.0042), BRIGHT, "head")
    P = helm_at(np.linspace(-52, 52, 21), np.full(21, 0.13), 0.0035); lit(b, "browplate", outward(tube(P, 0.0065 * np.interp(np.abs(np.linspace(-1, 1, 21)), [0, 1], [1.15, 0.8]), seg=8, per=1)), STEEL2, "head")
    t = np.linspace(0.12, 1, 11); C = np.vstack([helm_at(np.zeros(11), t, 0.0), helm_at(np.full(8, 180.0), np.linspace(1, 0.42, 9)[1:], 0.0)]); n = len(C); T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); O = np.cross(np.array([1.0, 0, 0]), T); O *= np.sign((O * (C - H)).sum(1))[:, None]
    h = 0.013 * np.sin(np.linspace(0.25, math.pi - 0.1, n)) ** 0.6; x = np.array([1.0, 0, 0]); R = np.stack([C - x * 0.0085 - O * 0.003, C - x * 0.0045 + O * h[:, None] * 0.8, C + O * h[:, None], C + x * 0.0045 + O * h[:, None] * 0.8, C + x * 0.0085 - O * 0.003], 1); lit(b, "keel", ex.solid(R), BRIGHT, "head")
    p = helm_at(np.array([78.0]), np.array([0.36]), 0.0)[0]; stud(b, "bolt", p, unit(1, -0.12, 0), 0.0105, "head", True)
    c = H + (0, 0.017, 0.067); d = unit(0.0, 0.25, 1); lit(b, "socket", lathe(c - d * 0.006, d, [(0, 0), (0.0165, 0), (0.0175, 0.006), (0.0145, 0.018), (0, 0.018)], seg=18), BRIGHT, "head")


PLUME = [(0, SHADE), (0.25, "#CFCFCD"), (0.6, WHITE), (1, LIGHT)]


def add_plume(b):
    """The plume: locks out of the socket that rise, roll over and fall behind the helm toward +X, their ends curling up."""
    o = H + (0, 0.02, 0.076); f = lambda *p: [o + np.array(q) for q in p]; face = (0.62, -0.7, 0.35)
    L = [(f((0, 0, 0), (0.004, 0.012, 0.045), (0.028, 0.058, 0.066), (0.064, 0.104, 0.03), (0.082, 0.122, -0.035), (0.1, 0.142, -0.07), (0.13, 0.158, -0.064), (0.142, 0.16, -0.045)), [0.016, 0.034, 0.041, 0.038, 0.029, 0.022, 0.0135, 0]),
         (f((0, 0.004, 0), (-0.008, 0.02, 0.05), (0.004, 0.062, 0.076), (0.034, 0.11, 0.054), (0.056, 0.135, 0.0), (0.07, 0.146, -0.045), (0.09, 0.156, -0.068)), [0.015, 0.032, 0.037, 0.034, 0.028, 0.018, 0]),
         (f((0, -0.002, 0), (0.0, -0.006, 0.034), (0.014, 0.016, 0.062), (0.044, 0.056, 0.058), (0.07, 0.084, 0.026), (0.088, 0.098, -0.006)), [0.014, 0.027, 0.03, 0.026, 0.018, 0]),
         (f((-0.002, 0, 0), (-0.018, 0.0, 0.034), (-0.022, 0.022, 0.066), (0.0, 0.052, 0.082), (0.026, 0.08, 0.08)), [0.014, 0.025, 0.027, 0.02, 0]),
         (f((0, 0.006, 0), (-0.02, 0.03, 0.03), (-0.024, 0.066, 0.042), (-0.004, 0.1, 0.024), (0.018, 0.12, -0.012)), [0.014, 0.026, 0.028, 0.02, 0])]
    for i, (P, w) in enumerate(L):
        tress(b, f"plume{i}", P, w, [0.013] + [q * 0.62 for q in w[1:]], "head", stops=PLUME if i % 2 == 0 else [(0, DEEP), (0.3, SHADE), (0.7, "#CDCDCB"), (1, WHITE)], ridges=6, face=face, n=34, m=26, seed=1.7 * i, deep=0.17)


def add_bill(b):
    def bill(V):
        V = V.copy(); t = np.clip(-V[:, 1], -1, 1); V[:, 0] *= 0.6 + 0.42 * smoothstep(-0.8, 0.5, t); V[:, 2] = np.where(V[:, 2] > 0, V[:, 2] * (1.45 - 0.75 * smoothstep(-0.7, 0.6, t)), V[:, 2] * 0.45) - 0.75 * np.abs(V[:, 0]) ** 2.4 + 0.22 * smoothstep(0.45, 1.0, t); return V
    c = H + (0, -0.075, -0.0225)
    V, F = ell(c, (0.053, 0.05, 0.0155), rot=(9, 0, 0), deform=bill); lit(b, "bill", (V, F), BILL, "head", surface="shell")
    V, F = ell(c + (0, 0.007, -0.0115), (0.041, 0.043, 0.011), rot=(12, 0, 0), deform=bill); lit(b, "lowbill", (V, F), ("#8A4A1C", "#B86A28", "#CF8038"), "head", surface="shell")
    for s in (1, -1):
        b.add(f"nostril{s}", outward(ell(c + (0.0095 * s, -0.004, 0.0175), (0.0024, 0.0052, 0.0016), rot=(28, 0, -14 * s), sub=2)), BILLD, "head", fuse=False)


# ==== the arms, the lance and the shield ===========================================================================================
GRIP = np.array([-0.15, -0.098, 0.222]); AX = unit(-0.085, 0.018, 0.5)


def add_lance(b):
    p = lambda z: GRIP + AX * (z - GRIP[2]) / AX[2]; x, y = axes(AX); bone = "armL"
    # the leek: its leaves rolled into a shaft that swells down to the guard, ribs running along it, one leaf's edge crossing it
    n, m = 14, 40; t = np.linspace(0, 1, n); a = np.linspace(0, 2 * math.pi, m, endpoint=False); C = np.array([p(0.425 - 0.158 * q) for q in t]); r = np.interp(t, [0, 0.5, 1], [0.0165, 0.0225, 0.031]); g = np.abs(np.cos(5 * a)) ** 0.6
    V, F = ex.solid(C[:, None] + (x * np.cos(a)[:, None] + y * np.sin(a)[:, None])[None] * (r[:, None] * (0.93 + 0.09 * g))[..., None]); q = np.append(np.repeat(t, m), [0, 1]); h = np.append(np.tile(g, n), [1, 1]); s = np.append(np.tile(np.sin(2 * a + 0.5), n), [0, 0])
    b.add("leek", (V, F), None, bone, tint=np.clip(ramp(q, [(0, LEEKD), (0.25, LEEK), (0.8, "#6C9C42"), (1, "#7DAA4C")]) * (0.72 + 0.34 * h + 0.08 * s)[:, None], 0, 1), fuse=False, surface="leaf")
    lit(b, "stalk", tube([p(0.275), p(0.22), p(0.15)], [0.0145, 0.0138, 0.0155], seg=14), ("#9DB56E", STALK, "#E3EFC2"), bone, surface="leaf")
    for i, (u, v, L) in enumerate(((-0.034, -0.012, 0.0), (0.0, -0.022, -0.006), (0.034, -0.004, 0.006), (0.004, 0.026, 0.004))):                                   # the leaves that part below the fist
        e = p(0.052 + L) + x * u + y * v; o = unit(*(x * u + y * v + AX * 0.001)); P = [p(0.185), p(0.15) + (x * u + y * v) * 0.22, p(0.105) + (x * u + y * v) * 0.62, e]; Q = spline(P, n=14); w = np.interp(np.linspace(0, 1, 14), [0, 0.3, 1], [0.0095, 0.0135, 0.0165]); T = np.gradient(Q, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); S_ = np.cross(T, o); S_ /= np.linalg.norm(S_, axis=1, keepdims=True); N = np.cross(S_, T)
        R = np.stack([Q - S_ * w[:, None], Q + N * 0.0042, Q + S_ * w[:, None], Q + S_ * w[:, None] * 0.96 - N * 0.004, Q - N * 0.0012, Q - S_ * w[:, None] * 0.96 - N * 0.004], 1); V, F = ex.solid(R); k = np.append(np.repeat(np.linspace(0, 1, 14), 6), [0, 1]); e_ = np.append(np.tile([0.86, 1.12, 0.86, 0.7, 0.8, 0.7], 14), [1, 1])
        b.add(f"frond{i}", (V, F), None, bone, tint=np.clip(ramp(k, [(0, STALK), (0.35, "#A9C876"), (0.7, LEEK), (1, LEEKD)]) * e_[:, None], 0, 1), fuse=False, surface="leaf")
    for nm, z, r, w in (("collar", 0.427, 0.0205, 0.013), ("guard", 0.262, 0.0365, 0.016)):
        c = p(z); lit(b, nm, lathe(c, AX, [(0, 0), (r * 0.94, 0), (r * 1.06, w * 0.12), (r * 1.06, w * 0.3), (r, w * 0.38), (r * 0.97, w * 0.72), (r * 1.03, w * 0.8), (r * 0.98, w), (0, w)], seg=26), BRIGHT if nm == "guard" else STEEL, bone)
        for j in range(8):
            a_ = 2 * math.pi * j / 8; d = x * math.cos(a_) + y * math.sin(a_); stud(b, f"{nm}stud{j}", c + AX * w * 0.55 + d * r * 0.98, d, 0.0036 if nm == "guard" else 0.0028, bone)
    # the point: a neck of steel and a long blade of four edges, each face its own tone
    f = unit(0.45, -0.85, 0.05); f = unit(*(f - AX * (f @ AX))); s = np.cross(AX, f); K = [(0.438, 0.0135, 0.0135), (0.461, 0.0125, 0.0125), (0.473, 0.0265, 0.0175), (0.49, 0.026, 0.0165), (0.592, 0.0005, 0.0005)]; V, F, D = [], [], []
    ring = [[p(z) + s * w * q0 + f * d * q1 for q0, q1 in ((-1, 0), (0, 1), (1, 0), (0, -1))] for z, w, d in K]; tone = [BRIGHT[1], BRIGHT[2], STEEL[1], STEEL[0]]
    for r0, r1 in zip(ring, ring[1:]):
        for j in range(4):
            F.append(list(range(len(V), len(V) + 4))); V += [r0[j], r0[(j + 1) % 4], r1[(j + 1) % 4], r1[j]]; D += [srgb(("#8CA2AF", "#B9CBD4", "#586A75", "#687C88")[j])] * 4
    F.append(list(range(len(V), len(V) + 4))); V += ring[0][::-1]; D += [srgb(STEEL[0])] * 4; F.append(list(range(len(V), len(V) + 4))); V += ring[-1]; D += [srgb(BRIGHT[2])] * 4
    b.add("point", outward((np.array(V), F)), None, bone, tint=np.array(D), fuse=False, surface="metal")


HEATER = [(-0.086, 0.088), (-0.045, 0.096), (0.0, 0.103), (0.045, 0.096), (0.086, 0.088), (0.092, 0.04), (0.086, -0.012), (0.066, -0.063), (0.036, -0.1), (0.0, -0.124), (-0.036, -0.1), (-0.066, -0.063), (-0.086, -0.012), (-0.092, 0.04)]


def heater(b, c, n, bone, roll=0.0, bow=0.018):
    """A heater shield about c, its face to n: a rim of steel with rivets, one great leaf bowed inside it, straps behind."""
    n = unit(*n); x = unit(*np.cross((0, 0, 1.0), n)); y = np.cross(n, x); x, y = x * math.cos(roll) + y * math.sin(roll), y * math.cos(roll) - x * math.sin(roll); c = np.array(c, float)
    at = lambda u, v, l: c + np.multiply.outer(np.asarray(u, float), x) + np.multiply.outer(np.asarray(v, float), y) + np.multiply.outer(bow * (1 - (np.asarray(u, float) / 0.092) ** 2 * 0.9 - (np.asarray(v, float) / 0.115) ** 2 * 0.35) + np.asarray(l, float), n)
    O = np.array(HEATER); m = O.mean(0); D = np.vstack([a + (e - a) * t for a, e in zip(O, np.roll(O, -1, 0)) for t in (0, 0.34, 0.67)]).reshape(-1, 2); k = len(D); T = np.roll(D, -1, 0) - np.roll(D, 1, 0); T /= np.linalg.norm(T, axis=1, keepdims=True); I = np.stack([-T[:, 1], T[:, 0]], 1); I *= np.sign(((m - D) * I).sum(1))[:, None]
    X = [(0.0, -0.006), (0.0, 0.004), (0.003, 0.0075), (0.0125, 0.0075), (0.0165, 0.004), (0.0165, -0.006)]; V = np.stack([at(*(D + I * i).T, np.full(k, l)) for i, l in X], 1).reshape(-1, 3); q = len(X)
    F = [[i * q + j, i * q + (j + 1) % q, (i + 1) % k * q + (j + 1) % q, (i + 1) % k * q + j] for i in range(k) for j in range(q)]; lit(b, "rim", (V, F), STEEL, bone)
    for i, j in enumerate((0, 4, 8, 12, 18, 24, 28, 31, 36)):
        s = D[j] + I[j] * 0.0078; stud(b, f"rivet{i}", at(*s, 0.007), n, 0.0056, bone)
    mid = [(0.012, -0.112), (0.014, -0.06), (0.008, -0.005), (-0.004, 0.045), (-0.022, 0.086)]; L = spline([(*w, 0) for w in mid], n=30)[:, :2]; ribs = []
    for t, s, e in ((0.12, 1, (0.05, -0.052)), (0.14, -1, (-0.046, -0.058)), (0.3, 1, (0.068, -0.012)), (0.32, -1, (-0.068, -0.014)), (0.5, 1, (0.074, 0.032)), (0.5, -1, (-0.074, 0.03)), (0.68, 1, (0.066, 0.07)), (0.68, -1, (-0.07, 0.066))):
        a = L[int(t * 29)]; e = np.array(e); ribs.append(np.array([a, a * 0.55 + e * 0.45 + np.array([0, -0.006]), e]))
    lines = [spline([(*w, 0) for w in R], n=14)[:, :2] for R in ribs]; allp = np.vstack([L] + lines)
    V, F = cutout(at, [tuple(w) for w in D + I * 0.013], 0.001, 0.007, 0.011); u, v = (V - c) @ x, (V - c) @ y; d = np.sqrt(((np.stack([u, v], 1)[:, None] - allp[None]) ** 2).sum(2)).min(1); half = len(V)
    b.add("leaf", (V, F), None, bone, tint=ramp(d + 0.0016 * np.sin(u * 420 + v * 260), [(0, "#79A551"), (0.006, "#679647"), (0.014, LEAF), (0.026, "#477731")]) * np.where((V - c) @ n > bow * (1 - (u / 0.092) ** 2 * 0.9 - (v / 0.115) ** 2 * 0.35) - 0.003, 1.0, 0.7)[:, None], fuse=False, surface="leaf")
    for i, R in enumerate([L] + lines):
        w = np.linspace(0.0052, 0.0028, len(R)) if i == 0 else np.linspace(0.0032, 0.0013, len(R)); lit(b, f"vein{i}", tube(at(*R.T, np.full(len(R), 0.0012)), w, seg=7, per=1), ("#668F45", VEIN, "#B4D287"), bone, surface="leaf")
    for i, v in enumerate((0.045, -0.03)):
        P = [at(u, v + 0.12 * u, l) for u, l in ((-0.074, -0.008), (-0.04, -0.03), (0.0, -0.037), (0.04, -0.03), (0.074, -0.008))]; b.add(f"strap{i}", outward(tube(P, [0.007] * 5, seg=8)), STRAP, bone, fuse=False, surface="leather")


def add_arms(b):
    b.add("wingL", tube([(-0.098, 0.0, 0.3), (-0.132, -0.012, 0.262), (-0.14, -0.045, 0.236), (-0.138, -0.066, 0.228)], [0.038, 0.037, 0.033, 0.03], seg=18), WHITE, "armL")
    g = GRIP; b.add("palmL", ell(g + (0.012, 0.022, 0.0), (0.03, 0.03, 0.033)), WHITE, "armL"); x = unit(1, 0.1, 0.1)
    for j, z in enumerate((0.0195, 0.0, -0.0195)):                                     # three fingers round the stalk and a thumb over them
        c = g + AX * z; b.add(f"finger{j}", tube([c + (-0.026, 0.012, 0), c + (-0.027, -0.012, 0), c + (-0.008, -0.026, 0), c + (0.014, -0.021, 0)], [0.0122, 0.0128, 0.0125, 0.0112], seg=12), WHITE, "armL")
    b.add("thumb", tube([g + (0.03, 0.004, 0.012), g + (0.029, -0.016, 0.02), g + (0.014, -0.03, 0.0165)], [0.0145, 0.0128, 0.0108], seg=12), WHITE, "armL")
    b.add("wingR", tube([(0.105, 0.0, 0.295), (0.14, -0.004, 0.26), (0.165, -0.03, 0.228), (0.185, -0.052, 0.212)], [0.038, 0.037, 0.032, 0.029], seg=18), WHITE, "armR"); b.add("palmR", ell((0.19, -0.057, 0.206), (0.027, 0.02, 0.03)), WHITE, "armR")
    for i, (p, d) in enumerate((((-0.142, 0.012, 0.248), (-0.35, 0.5, -0.75)), ((-0.128, 0.0, 0.226), (0.1, 0.35, -0.9)), ((-0.142, -0.035, 0.212), (0.1, 0.2, -0.95)))):                            # feathers under the forearm
        p, d = np.array(p), unit(*d); V, F = lick([p - d * 0.018, p + d * 0.01, p + d * 0.02, p + d * 0.029], [0.016, 0.017, 0.0105, 0.001], (0.8, -0.3, 0.2), 0.5); lit(b, f"under{i}", (V, F), (SHADE, "#C9C9C7", WHITE), "armL", surface="fur")
    dark = lambda P: 0.6 * inside(np.abs(np.abs((P - g) @ AX) - 0.0098) - 0.0022, 0.0016) * (P[:, 1] < g[1] - 0.004) * (np.abs(P[:, 0] - g[0]) < 0.042)
    b.paint(dark, DEEP, on=["finger"]); add_lance(b); heater(b, (0.2, -0.082, 0.205), (0.6, -0.8, 0.06), "armR", roll=0.1)


def add_brows(b, tree):
    """Sirfetch'd's black brows, thick and drawn down to the bill, over the eyes in every state."""
    for s, nm in ((1, "R"), (-1, "L")):
        at = ph.cast_on(tree, unit(0.4 * s, -1, 0.05), (0, 0, 1), H + np.array([0.0245 * s, -0.045, 0.0105])); O = brush([(-0.019, -0.0065), (-0.006, 0.0025), (0.008, 0.0085), (0.0215, 0.0105)], [0.0062, 0.0082, 0.0074, 0.003], 12)
        b.add("brow" + nm, cutout(at, [(u * s, v) for u, v in O], 0.0092, 0.008, 0.008), INK, "head", fuse=False, surface="fur")


def paladrake(src, dst):
    k = Kit(src, coat="fur"); b = Bird(k)
    add_body(b); tree = b.skin(0.0058, 4)
    add_legs(b); add_cuirass(b); add_pauldrons(b); add_brows(b, tree); add_helm(b); add_plume(b); add_bill(b)
    ob = b.build(voxel=0.0062, smooth=4, band=0.005, wband=0.03)
    P, F, _ = k.surfaces[k.name]; tree = BVHTree.FromPolygons(P.tolist(), F); n = unit(0.4, -1, 0.05); q = tree.ray_cast(tuple(H + np.array([0.0245, 0, 0.0]) + n * 0.3), tuple(-n))
    E = [(-1.0, -0.15), (-0.7, -0.62), (-0.1, -0.88), (0.6, -0.66), (1.0, 0.05), (0.8, 0.75), (0.1, 0.8), (-0.6, 0.35)]; dot = lambda x, y, r, h: [(x + r * math.cos(t), y + h * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 9, endpoint=False)]
    drawn = ex.so.stroke; ex.so.stroke = lambda P, w, **kw: drawn([(min(x, 0.0152), y) for x, y in P], w, **kw)                 # no line of a lid runs out under the helm
    ex.eyes_of(b, tree, tuple(q[0]), tuple(n), (0.0178, 0.0132), E, [(None, EYE, None), (dot(-0.12, 0.02, 0.42, 0.6), IRIS, None), (dot(-0.14, 0.02, 0.2, 0.3), INK, None), (dot(0.05, 0.3, 0.13, 0.17), "#FFFFFF", None)], INK, brow=(0.34, 0.3), line=0.26, fine=0.006, rim=1.16)
    add_arms(b); arms = b.build(name="arms", voxel=0.0062, smooth=3, band=0.004, wband=0.025)
    for bone in ("armL", "armR"):
        eased(arms, bone, "body", 0.5)
    k.export(dst)


if __name__ == "__main__":
    paladrake(*args())
