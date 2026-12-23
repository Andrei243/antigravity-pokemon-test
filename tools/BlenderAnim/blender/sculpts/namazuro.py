# Namazuro (No. 2340 of our own, grown from Whiscash) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/namazuro.py -- <the export's Namazuro.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/hoenn/2340-Namazuro.jpg): Whiscash grown into the catfish that shakes the
# ground: the same fat blue body and wide mouth, now a sullen one of mud, the yellow bolt of its brow gone down its
# flanks as cracks of pale light, its whiskers grown into long barbels with bright ends, and over its whole brow a heap of
# split rock that comes down on its eyes. Its belly, its fins' ragged ends and the pebbles on its back are the river's bed.
# Bones: body (0, 0.045, 0.375), head (0, -0.157, 0.375), dorsal (0, 0.112, 0.518), tail (0, 0.314, 0.375),
# tailFin (0, 0.426, 0.396), fin{s} (+-0.157, -0.067, 0.273). It hovers: its lowest point is the export's, 0.074.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
from sculptkit import Kit, ell, tube, hull, srgb, inside, smoothstep, unit, spline, outward, sibling, args

Bird = sibling("glacirune").Bird

BLUE, BLUE_DARK, BLUE_LIGHT = "#394A76", "#273154", "#4F618C"
MUD, MUD_DARK, MUD_LIGHT = "#74654F", "#52463A", "#8C7C62"
ROCKS = ("#6D6960", "#5A564D", "#7C776C")
GLOW, GLOW_LIGHT = "#FFF7A0", (0.95, 0.85, 0.35)
INK = "#171A26"

HC, HR = np.array([0.0, -0.225, 0.398]), np.array([0.192, 0.182, 0.158])


def add_body(b):
    b.add("head", ell(HC, HR), BLUE, "head")
    b.add("snout", ell((0, -0.325, 0.392), (0.158, 0.1, 0.075)), BLUE, "head")
    b.add("chin", ell((0, -0.29, 0.318), (0.158, 0.13, 0.078)), MUD, "head")
    b.add("body", ell((0, -0.02, 0.405), (0.178, 0.24, 0.182)), BLUE, "body")
    b.add("belly", ell((0, -0.05, 0.325), (0.168, 0.2, 0.112)), BLUE, "body")
    b.add("aft", ell((0.008, 0.13, 0.415), (0.135, 0.19, 0.142)), BLUE, "body")
    b.add("stalk", tube([(0.01, 0.17, 0.415), (0.035, 0.27, 0.42), (0.08, 0.345, 0.428), (0.125, 0.395, 0.434)], [0.112, 0.086, 0.066, 0.05], seg=20), BLUE, "tail")
    for s, sn in ((1, "R"), (-1, "L")):                                             # the fins' fleshy roots
        b.add(f"shoulder{sn}", tube([(s * 0.12, -0.12, 0.335), (s * 0.175, -0.11, 0.3), (s * 0.2, -0.1, 0.262)], [0.062, 0.05, 0.036]), BLUE, "fin" + sn)
    # the mud's line: high behind the shoulder, broken like a dried pool's
    def edge(P):
        y = P[:, 1]
        return 0.338 + 0.1 * smoothstep(0.1, 0.42, y) + 0.012 * np.sin(y * 47 + 1) + 0.008 * np.sin(y * 111) + 0.006 * np.sign(np.sin(y * 71))
    b.paint(lambda P: inside(P[:, 2] - edge(P), 0.0035) * (P[:, 1] > -0.16), MUD, on=["body", "belly", "aft", "stalk"])
    b.paint(lambda P: inside(P[:, 2] - (0.352 - 0.045 * smoothstep(0.05, 0.19, np.abs(P[:, 0])) + 0.006 * np.sin(P[:, 0] * 60)), 0.0035) * (P[:, 1] < -0.1), MUD, on=["head", "chin", "snout"])
    b.paint(lambda P: 0.55 * (1 - smoothstep(0.2, 0.29, P[:, 2])), MUD_DARK, on=["body", "belly", "aft", "chin", "head"])
    b.paint(lambda P: 0.5 * smoothstep(0.5, 0.58, P[:, 2]), BLUE_DARK, on=["body", "aft", "head"])


class Hide:
    """Places on the fused fish, cast from its sides, from ahead or from above."""

    def __init__(self, tree):
        self.t = tree

    def hit(self, o, d):
        h = self.t.ray_cast(Vector(o), Vector(d))
        if h[0] is None:
            return None, None
        n = np.array(h[1]); return np.array(h[0]), n if n @ np.array(d) < 0 else -n

    def side(self, s, y, z):
        return self.hit((0.9 * s, y, z), (-s, 0, 0))

    def front(self, x, z):
        return self.hit((x, -1.0, z), (0, 1, 0))

    def top(self, x, y):
        return self.hit((x, y, 1.2), (0, 0, -1))


def seam(places, half, lift, sunk=0.006):
    """A line laid on the hide through places (point, outward normal): a low strip with sloped sides, half wide at each."""
    P = np.array([p for p, _ in places]); N = np.array([n for _, n in places]); m = len(P)
    N = (N + np.roll(N, 1, 0) * 0 + np.vstack([N[:1], N[:-1]]) + np.vstack([N[1:], N[-1:]])); N /= np.linalg.norm(N, axis=1, keepdims=True)
    T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-12
    A = np.cross(N, T); A /= np.linalg.norm(A, axis=1, keepdims=True) + 1e-12
    w = np.interp(np.linspace(0, 1, m), np.linspace(0, 1, len(half)), half)[:, None]
    V = np.stack([P + A * w * g + N * h for g, h in ((-1, -sunk), (-0.85, lift * 0.6), (0, lift), (0.85, lift * 0.6), (1, -sunk))], 1).reshape(-1, 3); k = 5
    F = [[i * k + j, i * k + (j + 1) % k, i * k + k + (j + 1) % k, i * k + k + j] for i in range(m - 1) for j in range(k)] + [list(range(k))[::-1], [m * k - k + j for j in range(k)]]
    return outward((V, F))


def dense(pts, per=4):
    P = np.array(pts, float)
    return np.concatenate([a + (c - a) * np.linspace(0, 1, per, endpoint=False)[:, None] for a, c in zip(P, P[1:])] + [P[-1:]])


# ---- the cracks of light: runs as measured on the side view, in pixels, each with its half width at its ends and middle --------------
CRACKS = [([(650, 336), (659, 362), (653, 380), (674, 398), (688, 420)], (0.0015, 0.0075, 0.012, 0.0125)), ([(653, 380), (636, 376), (620, 381)], (0.007, 0.0055, 0.001)),
          ([(688, 420), (695, 392), (681, 354)], (0.0135, 0.0075, 0.001)), ([(686, 416), (683, 438), (672, 460)], (0.0125, 0.007, 0.001)), ([(684, 436), (697, 452)], (0.006, 0.001)),
          ([(690, 410), (712, 394), (724, 408), (739, 386), (754, 380)], (0.0115, 0.0085, 0.0075, 0.001)), ([(724, 408), (728, 428)], (0.006, 0.001)), ([(738, 408), (752, 402)], (0.004, 0.001)),
          ([(793, 366), (791, 390), (774, 404)], (0.001, 0.0085, 0.001)), ([(791, 390), (808, 404)], (0.0085, 0.001)), ([(818, 378), (834, 389), (852, 379)], (0.001, 0.0065, 0.001)), ([(834, 389), (840, 402)], (0.0055, 0.001)), ([(860, 387), (876, 380)], (0.0045, 0.001))]


def add_cracks(b, H):
    for s in (1, -1):
        for i, (P, w) in enumerate(CRACKS):
            L = []
            for px, py in dense(P, 4):
                y, z = -0.435 + (px - 457) * 0.00186, 0.682 - (py - 243) * 0.00186 + 0.012
                y = y if y < 0.13 else 0.13 + (y - 0.13) * 0.82                          # the tail's end is shorter for its bend
                p, n = H.side(s, y, z)
                if p is not None:
                    L.append((p, n))
            bone = "body" if P[0][0] < 800 else "tail"
            b.add(f"crackrim{s}{i}", seam(L, [q + 0.0042 for q in w], 0.0018), BLUE_DARK, bone, fuse=False)
            b.add(f"crack{s}{i}", seam(L, w, 0.005), GLOW, bone, fuse=False, glow=GLOW_LIGHT)
        # the brown splits of the cheek behind the eye, and the fold of the gill
        for i, P in enumerate(([(-0.225, 0.43), (-0.2, 0.42), (-0.185, 0.4), (-0.15, 0.396)], [(-0.2, 0.42), (-0.18, 0.435), (-0.152, 0.432)], [(-0.245, 0.39), (-0.225, 0.372), (-0.2, 0.37)])):
            L = [H.side(s, y, z) for y, z in dense(P, 3)]
            b.add(f"split{s}{i}", seam(L, (0.004, 0.0045, 0.001), 0.0022), MUD_LIGHT, "head", fuse=False)
        L = [H.side(s, y, z) for y, z in spline([(-0.118, 0.535, 0), (-0.088, 0.48, 0), (-0.078, 0.41, 0), (-0.1, 0.35, 0), (-0.14, 0.31, 0)], n=17)[:, :2]]
        b.add(f"gill{s}", seam(L, (0.001, 0.0055, 0.006, 0.0045, 0.001), 0.0018), BLUE_DARK, "body", fuse=False)
        for i, P in enumerate(([(-0.06, 0.52), (0.04, 0.522), (0.14, 0.5), (0.25, 0.474)], [(-0.04, 0.29), (0.05, 0.283), (0.12, 0.3)], [(-0.02, 0.262), (0.06, 0.256)])):
            L = [q for q in (H.side(s, y, z) for y, z in spline([(*q, 0) for q in P], n=15)[:, :2]) if q[0] is not None]
            b.add(f"fold{s}{i}", seam(L, (0.001, 0.0036, 0.0036, 0.001), 0.0014), BLUE_DARK if i == 0 else MUD_DARK, "body", fuse=False)


# ---- the rock on its brow --------------------------------------------------------------------------------------------------------------
def shard(b, name, p, n, up, w, h, t, seed, bone="head", colours=ROCKS):
    """A split of rock: broad at its foot, uneven, drawn to a slanting point along up, its face cut in planes."""
    rs = np.random.RandomState(seed); p, n = np.array(p, float), unit(*n); u = np.array(up, float); u = unit(*(u - n * (u @ n) * 0.75)); x = unit(*np.cross(u, n)); f = np.cross(x, u); P = []
    for a, c, g in ((-0.62, -0.5, 0.7), (0.5, -0.56, 0.7), (1.0, -0.05, 0.85), (0.72, 0.5, 0.75), (-0.96, 0.05, 0.85), (-0.55, 0.62, 0.7)):
        a, c = a * rs.uniform(0.86, 1.1), c * rs.uniform(0.88, 1.08)
        P += [p + x * a * w + u * c * h - f * t, p + x * a * w + u * c * h + f * t * g * 0.35]
    a, c = rs.uniform(-0.45, -0.2), rs.uniform(0.15, 0.45)                             # a broad flat face between two edges, and the point
    P += [p + x * a * w - u * h * 0.3 + f * t, p + x * c * w - u * h * 0.34 + f * t, p + x * a * 0.8 * w + u * h * 0.42 + f * t * 0.95, p + x * c * w + u * h * 0.3 + f * t * 0.98,
          p + x * (a + c) * w + u * h * 1.12 - f * t * 0.25, p + x * (a + c + 0.3) * w + u * h * 0.96 + f * t * 0.3]
    V, F = hull(P, merge=9); C = np.zeros((len(V), 3))
    for g in F:
        m = np.cross(V[g[1]] - V[g[0]], V[g[2]] - V[g[0]]); m /= np.linalg.norm(m) + 1e-12
        C[g] = np.clip(srgb(colours[rs.randint(len(colours))]) * (0.86 + 0.34 * max(m[2], 0) + rs.uniform(-0.07, 0.07)), 0, 1)
    b.add(name, (V, F), None, bone, tint=C, fuse=False, surface="shell")


# x, y of its foot, half width, height, thickness, how it leans to its side, how far it stands up rather than lies back
HEAP = [(-0.122, -0.345, 0.05, 0.072, 0.024, -0.35, 0.6), (-0.045, -0.378, 0.054, 0.076, 0.026, -0.1, 0.6), (0.04, -0.378, 0.05, 0.074, 0.025, 0.12, 0.65), (0.112, -0.346, 0.05, 0.075, 0.025, 0.35, 0.6),
        (-0.16, -0.262, 0.05, 0.08, 0.028, -0.6, 0.7), (0.158, -0.262, 0.052, 0.082, 0.028, 0.6, 0.65), (-0.092, -0.305, 0.062, 0.1, 0.032, -0.25, 1.0), (0.0, -0.32, 0.066, 0.104, 0.034, 0.05, 1.0), (0.09, -0.298, 0.062, 0.105, 0.033, 0.22, 1.1),
        (-0.142, -0.19, 0.058, 0.1, 0.03, -0.5, 1.0), (0.145, -0.19, 0.058, 0.105, 0.03, 0.55, 0.9), (-0.052, -0.24, 0.068, 0.14, 0.036, -0.15, 1.5), (0.06, -0.235, 0.07, 0.155, 0.038, 0.12, 1.6),
        (-0.1, -0.155, 0.06, 0.115, 0.032, -0.35, 1.1), (0.115, -0.15, 0.06, 0.12, 0.032, 0.35, 1.0), (0.0, -0.155, 0.066, 0.125, 0.034, 0.0, 1.1)]


def add_rock(b, H):
    for i, (x, y, w, h, t, lean, rise) in enumerate(HEAP):
        p, n = H.top(x, y); d = unit(lean, 1.0, rise)
        shard(b, f"rock{i}", p + n * t * 0.45, unit(*(n + (0, -0.25, 0))), d, w, h, t, 340 + i)
    # the river's pebbles down its back
    for i, (x, y, r) in enumerate(((0.07, -0.05, 0.026), (-0.075, -0.06, 0.025), (0.115, -0.02, 0.017), (-0.115, 0.01, 0.019), (0.085, 0.05, 0.022), (-0.06, 0.075, 0.021), (0.128, 0.05, 0.0135), (-0.12, 0.08, 0.013), (0.075, 0.14, 0.017), (-0.075, 0.16, 0.016), (0.03, 0.2, 0.014), (0.105, 0.115, 0.011), (-0.03, 0.235, 0.0125), (0.06, 0.25, 0.012))):
        p, n = H.top(x, y); x_ = unit(*np.cross((0.3, 1, 0), n)); M = np.stack([x_, np.cross(n, x_), n])
        b.add(f"pebble{i}", outward((p + ell((0, 0, 0), (r * 0.8, r * 1.15, r * 0.42), sub=2)[0] @ M, ell((0, 0, 0), (1, 1, 1), sub=2)[1])), MUD if i % 3 else ROCKS[0], "body", fuse=False, surface="shell")


# ---- the fins ----------------------------------------------------------------------------------------------------------------------------
def fin(b, name, A, B, bone, thick=0.017, seed=0, nu=15, nv=9, mud=0.52, bow=(0, 0, 0), rag=0.085):
    """
    A fin between two curves: A its root, B its free edge (places in the same order), the edge torn, ribs raised along it,
    blue at the root and caked with mud past a broken line at the share mud. bow: how far its middle is pushed out.
    """
    rs = np.random.RandomState(seed); A, B = spline(A, n=nu), spline(B, n=nu)
    n = np.cross(A[-1] - A[0], (B - A).mean(0)); n /= np.linalg.norm(n); u = np.linspace(0, 1, nu)
    cut = 1 - rag * (np.abs(np.sin(u * 17 + seed)) ** 1.5 + 0.6 * rs.rand(nu)) * np.clip(np.sin(np.pi * u) * 3, 0.15, 1)
    v = np.linspace(0, 1, nv); G = A[:, None] + (B - A)[:, None] * (v[None, :, None] * cut[:, None, None]) + np.array(bow)[None, None] * (np.sin(np.pi * v * 0.8))[None, :, None]
    rib = 0.5 + 0.5 * np.cos(u * (nu - 1) * math.pi)                                  # every other column a rib
    h = thick / 2 * (1 - 0.72 * v[None] ** 1.3) * (0.62 + 0.38 * rib[:, None]) * np.clip(np.sin(np.pi * (0.04 + 0.92 * u)) * 3, 0.35, 1)[:, None]
    top, low = G + n * h[..., None], G - n * h[..., None]; N = nu * nv; id_ = lambda i, j: i * nv + j
    F = [[id_(i, j), id_(i + 1, j), id_(i + 1, j + 1), id_(i, j + 1)] for i in range(nu - 1) for j in range(nv - 1)]; F += [[N + q for q in f[::-1]] for f in F]
    ring = [id_(i, 0) for i in range(nu)] + [id_(nu - 1, j) for j in range(1, nv)] + [id_(i, nv - 1) for i in range(nu - 2, -1, -1)] + [id_(0, j) for j in range(nv - 2, 0, -1)]
    F += [[c, a, N + a, N + c] for a, c in zip(ring, ring[1:] + ring[:1])]
    line = mud + 0.11 * np.sin(u * 19 + seed * 2) + 0.07 * np.sin(u * 41 + seed)
    k = smoothstep(-0.03, 0.03, v[None] - line[:, None])[..., None]; dark = (1 - 0.2 * (1 - rib))[:, None, None]
    C = (srgb(BLUE) * (1 - k) + srgb(MUD) * k) * dark * (1.05 - 0.22 * v[None, :, None])
    V = np.concatenate([top.reshape(-1, 3), low.reshape(-1, 3)])
    b.add(name, outward((V, F)), None, bone, tint=np.clip(np.concatenate([C.reshape(-1, 3)] * 2), 0, 1), fuse=False, surface="scales")


def add_fins(b):
    for s, sn in ((1, "R"), (-1, "L")):
        m = lambda L: [np.array(q) * (s, 1, 1) for q in L]
        fin(b, f"pec{sn}", m([(0.19, -0.142, 0.272), (0.202, -0.11, 0.262), (0.2, -0.075, 0.268)]), m([(0.235, -0.13, 0.125), (0.262, -0.075, 0.09), (0.272, -0.015, 0.1), (0.262, 0.03, 0.15)]), "fin" + sn, 0.03, 1, mud=0.42)
        fin(b, f"pelvic{sn}", m([(0.09, 0.055, 0.262), (0.098, 0.085, 0.262), (0.094, 0.115, 0.275)]), m([(0.128, 0.09, 0.165), (0.142, 0.135, 0.158), (0.138, 0.18, 0.2)]), "body", 0.022, 2, nu=11, nv=7, mud=0.42)
    # the back's fin and the tail are turned toward +X, so that both of the game's cameras see their faces
    fin(b, "dorsal", [(-0.045, -0.085, 0.565), (0.0, -0.01, 0.58), (0.04, 0.09, 0.545)], [(-0.015, 0.0, 0.672), (0.03, 0.045, 0.682), (0.072, 0.095, 0.655), (0.088, 0.13, 0.585)], "dorsal", 0.03, 3, mud=0.45)
    fin(b, "adipose", [(0.018, 0.205, 0.52), (0.035, 0.235, 0.512), (0.05, 0.26, 0.5)], [(0.045, 0.235, 0.562), (0.066, 0.262, 0.566), (0.082, 0.285, 0.535)], "tail", 0.026, 4, nu=9, nv=6, mud=0.4)
    fin(b, "anal", [(0.02, 0.17, 0.315), (0.035, 0.21, 0.335), (0.052, 0.25, 0.355)], [(0.05, 0.225, 0.23), (0.085, 0.27, 0.235), (0.11, 0.3, 0.29)], "tail", 0.024, 5, nu=11, nv=7, mud=0.42)
    fin(b, "tailup", [(0.1, 0.375, 0.41), (0.115, 0.385, 0.435), (0.108, 0.38, 0.47)], [(0.195, 0.438, 0.436), (0.217, 0.452, 0.512), (0.242, 0.466, 0.592), (0.24, 0.466, 0.65)], "tailFin", 0.034, 6, nu=17, mud=0.55)
    fin(b, "taillow", [(0.108, 0.38, 0.395), (0.115, 0.385, 0.42), (0.104, 0.378, 0.448)], [(0.235, 0.46, 0.262), (0.224, 0.455, 0.335), (0.206, 0.444, 0.4), (0.194, 0.436, 0.442)], "tailFin", 0.034, 7, nu=17, mud=0.52)


# ---- the mouth and the barbels ----------------------------------------------------------------------------------------------------------------
def add_mouth(b, H):
    X = np.linspace(-0.152, 0.152, 25); zed = lambda x: 0.363 - 0.03 * smoothstep(0.06, 0.155, abs(x)) + 0.004 * math.cos(x * 40)
    L = [H.front(x, zed(x)) for x in X]
    b.add("lip", outward(tube([p + n * -0.005 + (0, 0, -0.021) for p, n in L[1:-1]], np.interp(np.abs(X[1:-1]), [0, 0.1, 0.14], [0.021, 0.0205, 0.011]), seg=12, per=2)), MUD_LIGHT, "head", fuse=False, surface="skin")
    b.add("mouth", seam(L, (0.003, 0.007, 0.0075, 0.007, 0.003), 0.0065), INK, "head", fuse=False)
    b.add("lipup", outward(tube([p + n * -0.006 + (0, 0, 0.0165) for p, n in L[1:-1]], np.interp(np.abs(X[1:-1]), [0, 0.1, 0.14], [0.0165, 0.0165, 0.0095]), seg=12, per=2)), BLUE_LIGHT, "head", fuse=False, surface="skin")
    for s in (1, -1):                                                              # nostrils
        p, n = H.front(0.04 * s, 0.427)
        b.add(f"nostril{s}", outward((p + ell((0, 0, 0), (0.008, 0.004, 0.0055), sub=2)[0], ell((0, 0, 0), (1, 1, 1), sub=2)[1])), BLUE_DARK, "head", fuse=False)


def barbel(b, name, P, r0, r1, seg=10):
    Q = spline(P, n=26); V, F = tube(Q, np.interp(np.linspace(0, 1, 26), [0, 0.7, 1], [r0, (r0 + r1) * 0.55, r1]), seg=seg, per=1)
    t = np.concatenate([np.repeat(np.concatenate([[0, 0], np.linspace(0, 1, 26), [1, 1]]), seg), [0, 1]])[:, None]; k = smoothstep(0.66, 0.86, t)
    b.add(name, outward((V, F)), None, "head", tint=srgb(BLUE) * (1 - k) + srgb("#F2EBA2") * k, fuse=False, surface="skin")


def add_barbels(b):
    for s in (1, -1):
        m = lambda L: [np.array(q) * (s, 1, 1) for q in L]
        barbel(b, f"long{s}", m([(0.135, -0.325, 0.352), (0.172, -0.375, 0.338), (0.2, -0.402, 0.27), (0.212, -0.39, 0.185), (0.226, -0.36, 0.115), (0.25, -0.322, 0.084)]), 0.0165, 0.0055)
        barbel(b, f"short{s}0", m([(0.034, -0.375, 0.305), (0.036, -0.412, 0.272), (0.042, -0.412, 0.215), (0.05, -0.392, 0.17)]), 0.013, 0.0048)
        barbel(b, f"short{s}1", m([(0.09, -0.355, 0.302), (0.1, -0.395, 0.268), (0.11, -0.392, 0.208), (0.122, -0.368, 0.158)]), 0.0135, 0.0048)


def built_following(b, starts, **kw):
    """The bird's build, after which the loose pieces whose names begin so (cracks, seams, pebbles) take the weights of the
    hide they lie on, so that they bend with it where one bone's share passes into the next."""
    k = b.k; loose = [(p["name"], len(p["V"])) for p in k.parts if not p["fuse"] and not p["carve"]]
    ob = b.build(**kw); P, _, W = k.surfaces[kw.get("name") or k.name]; at = len(P)
    kd = KDTree(at)
    for i, p in enumerate(P.tolist()):
        kd.insert(p, i)
    kd.balance()
    for name, n in loose:
        if name.startswith(tuple(starts)):
            for i in range(at, at + n):
                w = W[kd.find(ob.data.vertices[i].co)[1]]; o = np.argsort(-w)[:4]; w = w / w[o].sum()
                for g in ob.vertex_groups:
                    g.remove([i])
                for j in o.tolist():
                    if w[j] > 0.01:
                        ob.vertex_groups[k.bones[j]].add([i], float(w[j]), "REPLACE")
        at += n
    return ob


def namazuro(src, out):
    k = Kit(src, coat="scales"); b = Bird(k)
    add_body(b)
    b.add("socket", ell((0.148, -0.312, 0.43), (0.04, 0.036, 0.034)), BLUE, "head", mirror=True)
    V, S = 0.0072, 4
    H = Hide(b.skin(V, S))
    add_cracks(b, H); add_rock(b, H); add_mouth(b, H); add_barbels(b); add_fins(b)
    built_following(b, ("crack", "gill", "fold", "split", "pebble"), voxel=V, smooth=S, band=0.006, wband=0.05)

    P, F, _ = k.surfaces[k.name]; T = Hide(BVHTree.FromPolygons(P.tolist(), F)); E = {}
    for s in (1, -1):
        n = unit(0.74 * s, -1, 0.1); o = np.array([0.155 * s, -0.335, 0.432]); E[s] = (T.hit(o + n * 0.3, -n)[0], n)
    RX, RY = 0.031, 0.0265
    PALE, IRIS, DARK, WHITE, LID, LINE = (srgb(c) for c in ("#DDE2D0", "#8C9C84", "#1A1E1C", "#FFFFFF", BLUE_LIGHT, "#141828"))
    def patch(p, n, s, half, col, lift, cut=None, rings=9, segs=40):
        """A round of the eye cast on the hide: col(u, v), u toward the face's side, its top cut by a line of the lid."""
        n = unit(*n); x = unit(*np.cross((0, 0, 1.0), n)) * s; y = np.array([0, 0, 1.0]); y = unit(*(y - n * (y @ n))); UV = [(0.0, 0.0)]
        for i in range(1, rings + 1):
            UV += [(i / rings * math.cos(q), i / rings * math.sin(q)) for q in np.linspace(0, 2 * math.pi, segs, endpoint=False)]
        UV = np.array(UV)
        if cut is not None:
            UV[:, 1] = np.minimum(UV[:, 1], cut[0] + cut[1] * UV[:, 0])
        Q = []
        for u, v in UV:
            h, _ = T.hit(p + x * u * half[0] + y * v * half[1] + n * 0.2, -n); Q.append((h if h is not None else p) + n * lift)
        Q = np.array(Q); N = len(Q); V_ = np.vstack([Q, Q - n * 0.006]); F_ = [[0, 1 + j, 1 + (j + 1) % segs] for j in range(segs)]
        F_ += [[1 + i * segs + j, 1 + i * segs + segs + j, 1 + i * segs + segs + (j + 1) % segs, 1 + i * segs + (j + 1) % segs] for i in range(rings - 1) for j in range(segs)]
        F_ += [[N + q for q in f[::-1]] for f in F_]; z = 1 + (rings - 1) * segs; F_ += [[z + (j + 1) % segs, z + j, N + z + j, N + z + (j + 1) % segs] for j in range(segs)]
        C = col(UV[:, 0], UV[:, 1])
        return outward((V_, F_)), np.vstack([C, C])
    def ball(u, v):
        c = np.tile(PALE, (len(u), 1)); r = np.hypot((u + 0.12) * RX / RY, v + 0.06)
        c[r < 0.72] = IRIS; c[r < 0.36] = DARK; c[np.hypot((u + 0.34) * RX / RY, v - 0.2) < 0.19] = WHITE
        return c
    flat = lambda q: (lambda u, v: np.tile(q, (len(u), 1)))
    def eyes(state):
        for s in (1, -1):
            p, n = E[s]
            if state in ("Open", "Fierce"):
                cut = (0.36, 0.3) if state == "Open" else (-0.02, 0.5)
                sh, C = patch(p, n, s, (RX * 1.24, RY * 1.26), flat(LINE), 0.0025, (cut[0] + 0.1, cut[1])); b.add(f"rim{s}", sh, None, "head", tint=C, fuse=False)
                sh, C = patch(p, n, s, (RX, RY), ball, 0.0052, cut, rings=14, segs=56); b.add(f"ball{s}", sh, None, "head", tint=C, fuse=False)
                q = np.linspace(-1.3, 1.2, 7); x = unit(*np.cross((0, 0, 1.0), n)) * s                   # the heavy lid under the stone
                L = []
                for u in q:
                    h, _ = T.hit(p + x * u * RX + np.array([0, 0, 1.0]) * (cut[0] + 0.2 + cut[1] * u) * RY + n * 0.2, -n); L.append(h + n * 0.003)
                b.add(f"lid{s}", outward(tube(L, [0.004, 0.0085, 0.0098, 0.0098, 0.0098, 0.0085, 0.004], seg=10, per=3)), BLUE_DARK, "head", fuse=False)
            else:
                f = {"Shut": lambda u: -0.1 - 0.42 * (1 - u * u), "Smile": lambda u: -0.3 + 0.6 * (1 - u * u)}.get(state)
                sh, C = patch(p, n, s, (RX * 1.16, RY * 1.12), flat(LID), 0.0032, (0.55, 0.2)); b.add(f"shut{s}", sh, None, "head", tint=C, fuse=False)
                U = np.linspace(-0.98, 0.98, 11); rows = [[(u, f(u)) for u in U]] if f else [[(-0.95, 0.0), (0, 0.22), (0.95, 0.5)], [(-0.95, 0.0), (0, -0.26), (0.95, -0.56)]]
                x = unit(*np.cross((0, 0, 1.0), n)) * s
                for j, R in enumerate(rows):
                    L = [T.hit(p + x * u * RX + np.array([0, 0, 1.0]) * v * RY + n * 0.2, -n)[0] + n * 0.004 for u, v in R]
                    b.add(f"line{s}{j}", outward(tube(L, np.interp(np.linspace(0, 1, len(L)), [0, 0.3, 0.7, 1], [0.0022, 0.0055, 0.0055, 0.0022]), seg=8, per=2)), "#141828", "head", fuse=False)
    plain = k.build
    def coloured(**kw):
        k.build = plain; ob = b.build(**kw); k.build = coloured
        return ob
    k.build = coloured; k.eye_states(eyes); k.build = plain
    k.export(out)


if __name__ == "__main__":
    namazuro(*args())
