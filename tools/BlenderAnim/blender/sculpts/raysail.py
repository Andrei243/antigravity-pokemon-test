# Raysail (No. 2226 of our own, grown from Mantine) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/raysail.py -- <the export's Raysail.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/johto/2226-Raysail.jpg) and its three views: Mantine grown into a kite of
# the night sky: violet above and lilac beneath, its wings broad at the root and swept to points, each point drawn out
# into a long pale streamer that forks at its end; Mantine's paddles grown into two long horns that curve forward and
# down; four-pointed stars and pale licks of light over its back; a long whip of a tail that ends in a small pale fan.
# It is a broad diamond, its body domed and its wings arched, sloping down like a kite to the brow and to the tail, so that
# one whole slope of the stars is turned to each of the game's two cameras; the wings dip at the shoulder and rise to
# their points.
# The skeleton: body (0, 0, 0.111), fin (0.12, 0, 0.111), tail (0, 0.16, 0.091), head (0, -0.1, 0.131).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, sheet, srgb, inside, smoothstep, unit, spline, polygon, hull, outward, sibling, args

g_ = sibling("glacirune")
Bird, vane, ramp = g_.Bird, g_.vane, g_.ramp
steady = sibling("tripluma").steady
lay_eyes = sibling("pincerex").lay_eyes

VIOLET, DEEP, LIT, LILAC, LILAC2 = "#573F8A", "#3F2D6B", "#6A4FA4", "#B9BFEE", "#9AA2DE"
CREAM, BLUE, STREAM, STREAM2 = "#F8F0DC", "#BCD2EC", "#ECEBF8", "#BDD3EE"
INK, RIM, IRIS, IRIS2 = "#1E1636", "#2E2154", "#7FA6C2", "#D6E6F0"

X = [0, 0.06, 0.12, 0.2, 0.3, 0.4, 0.48, 0.53, 0.56]                                  # out along the wing, and there:
LEAD = [-0.24, -0.235, -0.215, -0.2, -0.165, -0.095, 0.0, 0.1, 0.19]                 # its leading edge
TRAIL = [0.285, 0.28, 0.265, 0.25, 0.24, 0.236, 0.236, 0.236, 0.234]                # its trailing edge
RISE = [0.12, 0.12, 0.12, 0.122, 0.132, 0.165, 0.215, 0.258, 0.29]                   # the height of its edges
ARCH = [0.205, 0.202, 0.19, 0.155, 0.122, 0.098, 0.068, 0.038, 0.006]               # how far its middle stands over them
HALF = [0.05, 0.048, 0.044, 0.038, 0.034, 0.03, 0.026, 0.023, 0.019]               # half its thickness


ORBIT, OR = np.array([0.147, -0.202, 0.158]), 0.045


def at_x(table, x):
    return np.interp(np.abs(x), X, table)


def middle(P):
    """The height of the ray's own middle sheet over a place."""
    a, b = at_x(LEAD, P[:, 0]), at_x(TRAIL, P[:, 0]); s = np.clip((P[:, 1] - (a + b) / 2) / ((b - a) / 2), -1, 1)
    return at_x(RISE, P[:, 0]) + at_x(ARCH, P[:, 0]) * (1 - s * s)


def slice_of(x0, x1, n):
    """The ray between two places across it, a closed solid."""
    m = 30; V = []
    for x in np.linspace(x0, x1, n):
        a, b, z, h, t = (float(at_x(T, x)) for T in (LEAD, TRAIL, RISE, ARCH, HALF))
        for q in np.linspace(0, 2 * math.pi, m, endpoint=False):
            s = -math.cos(q); V.append((x, (a + b) / 2 + s * (b - a) / 2, z + h * (1 - s * s) + t * math.copysign(abs(math.sin(q)) ** 0.62, math.sin(q)) * (1 - 0.25 * max(s, 0))))
    F = [[i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j] for i in range(n - 1) for j in range(m)]
    return outward((np.array(V), F + [list(range(m))[::-1], list(range((n - 1) * m, n * m))]))


def add_ray(k):
    k.add("disc", slice_of(-0.17, 0.17, 21), VIOLET, "body")
    k.add("wing", slice_of(0.13, 0.56, 36), VIOLET, "fin{s}", mirror=True)
    k.add("back", ell((0, 0.02, 0.21), (0.17, 0.225, 0.13)), VIOLET, "body")
    k.add("throat", ell((0, -0.05, 0.13), (0.135, 0.185, 0.082)), LILAC, "body")
    k.add("brow", ell((0, -0.165, 0.158), (0.122, 0.085, 0.066)), VIOLET, "head")
    # the horns: thick at the corners of the head, curving forward, down and in
    k.add("horn", tube([(0.092, -0.18, 0.165), (0.118, -0.265, 0.158), (0.135, -0.345, 0.122), (0.13, -0.42, 0.07), (0.1, -0.48, 0.016)], [0.043, 0.034, 0.0275, 0.0205, 0.0085], seg=18), VIOLET, "head", mirror=True)
    # the swelling each eye sits in, outside the root of its horn
    k.add("orbit", ell(ORBIT, (OR, OR, OR)), VIOLET, "head", mirror=True)
    # two small fins at the root of the tail
    k.add("finlet", tube([(0.05, 0.17, 0.25), (0.07, 0.245, 0.252), (0.098, 0.325, 0.298)], [0.038, 0.027, 0.0065]), VIOLET, "body", mirror=True)
    k.add("tail", tube([(0, 0.18, 0.22), (0, 0.265, 0.17), (0.012, 0.33, 0.163), (0.045, 0.385, 0.182), (0.065, 0.46, 0.225), (0.07, 0.53, 0.285), (0.095, 0.595, 0.33)], [0.045, 0.03, 0.021, 0.0165, 0.0145, 0.0135, 0.013]), VIOLET, "tail")

    # lilac beneath, the line between them running along the edges and dipping round the face
    def under(P):
        x, y = np.abs(P[:, 0]), P[:, 1]
        low = middle(P) - 0.72 * at_x(HALF, P[:, 0])
        head = smoothstep(-0.02, -0.12, y) * (1 - smoothstep(0.12, 0.17, x))
        line = low * (1 - head) + (0.135 + 0.018 * smoothstep(0.02, 0.09, x)) * head
        return inside(P[:, 2] - line, 0.0055) * (y < 0.26)
    k.paint(under, LILAC, on=["disc", "wing", "back", "throat", "brow", "finlet"])
    k.paint(lambda P: under(P) * 0.7 * inside(0.05 - np.hypot(P[:, 0], P[:, 1] + 0.05) + 0.1, 0.08), LILAC2, on=["disc", "wing", "throat"])
    top = lambda P: 1 - under(P)
    k.paint(lambda P: 0.75 * top(P) * inside(np.abs(P[:, 1] - (at_x(LEAD, P[:, 0]) + at_x(TRAIL, P[:, 0])) / 2) / np.maximum((at_x(TRAIL, P[:, 0]) - at_x(LEAD, P[:, 0])) / 2, 0.02) - 0.45, 0.4), LIT, on=["disc", "wing", "back"])
    k.paint(lambda P: 0.8 * inside(np.abs(P[:, 1] + 0.51) - 0.055, 0.05), DEEP, on=["horn"])


def snap(P):
    """The wings' points put back on the very surface they were made from, in place: along an edge that runs nearly with
    the voxels the remesh leaves long steps that no smoothing takes out."""
    V, F = slice_of(0.13, 0.56, 90); trees = [BVHTree.FromPolygons((V * (s, 1, 1)).tolist(), F) for s in (1, -1)]
    f = smoothstep(0.17, 0.23, np.abs(P[:, 0]))
    for i in np.nonzero(f > 0)[0].tolist():
        P[i] += (np.array(trees[0 if P[i, 0] > 0 else 1].find_nearest(Vector(P[i]))[0]) - P[i]) * f[i]


def surface(k, voxel, smooth):
    """The ray as it will be built, its rim drawn into a clean line, to lay things on; the points are kept for the build."""
    P, F = k._fuse(voxel, smooth)
    E = np.array(sorted({(min(a, b), max(a, b)) for f in F for a, b in zip(f, f[1:] + f[:1])})); i = np.concatenate([E[:, 0], E[:, 1]]); j = np.concatenate([E[:, 1], E[:, 0]])
    many = np.bincount(i, minlength=len(P))
    a, b = at_x(LEAD, P[:, 0]), at_x(TRAIL, P[:, 0]); s = np.abs((P[:, 1] - (a + b) / 2) / ((b - a) / 2))
    rim = (smoothstep(0.7, 0.9, s) * (1 - smoothstep(1.02, 1.12, s)) * smoothstep(0.1, 0.14, np.abs(P[:, 0]) + 0.2 * (P[:, 1] > 0.1) * (P[:, 2] < 0.2)))[:, None]
    for _ in range(6):
        snap(P)
        for _ in range(12):
            mean = np.stack([np.bincount(i, P[j, c], minlength=len(P)) for c in range(3)], 1) / many[:, None]
            P = P + (mean - P) * 0.6 * rim
    k.ray = P
    return BVHTree.FromPolygons(P.tolist(), F)


def drop(tree, x, y, z=1.0):
    h = tree.ray_cast(Vector((x, y, z)), Vector((0, 0, -1)))
    return np.array(h[0]), np.array(h[1])


def laid(b, tree, name, pts, wide, stops, bone, d=(0, 0, -1), mirror=True, thick=0.005):
    """A lick of light: a line cast along d on to the ray, its half widths and colours running along it."""
    L, d = spline(pts, per=7), unit(*d); m = len(L); t = np.linspace(0, 1, m)
    T = np.gradient(L, axis=0); S = np.cross(T, d); S /= np.linalg.norm(S, axis=1, keepdims=True); w = np.interp(t, np.linspace(0, 1, len(wide)), wide)
    G = np.zeros((m, 5, 3))
    for i in range(m):
        for j, g in enumerate((-1, -0.5, 0, 0.5, 1)):
            q = L[i] + S[i] * w[i] * g; h = tree.ray_cast(Vector(q - d * 0.8), Vector(d)); G[i, j] = np.array(h[0]) - d * 0.0008 if h[0] is not None else q
    V, F = outward(sheet(lambda u, v: G, m, 5, thick))
    b.add(name, (V, F), None, bone, tint=np.tile(np.repeat(ramp(t, stops), 5, 0), (2, 1)), fuse=False, mirror=mirror, surface="skin")


def add_lights(b, tree):
    """The stars over its back and wings, the licks of light between them, and a scatter of sparks."""
    k = b.k
    licks = [([(0.055, -0.13, 0), (0.065, -0.085, 0), (0.05, -0.03, 0), (0.075, 0.03, 0), (0.06, 0.11, 0), (0.08, 0.19, 0)], [0.002, 0.015, 0.02, 0.016, 0.013, 0.0015], [(0, CREAM), (0.5, CREAM), (1, BLUE)]),
             ([(0.055, -0.045, 0), (0.1, -0.035, 0), (0.135, -0.075, 0), (0.175, -0.07, 0), (0.205, -0.1, 0)], [0.012, 0.0145, 0.011, 0.009, 0.0015], [(0, CREAM), (0.5, CREAM), (1, BLUE)]),
             ([(0.115, -0.045, 0), (0.14, 0.01, 0), (0.185, 0.03, 0), (0.2, 0.085, 0), (0.25, 0.11, 0)], [0.006, 0.0125, 0.0105, 0.0085, 0.0015], [(0, CREAM), (0.4, BLUE), (1, BLUE)]),
             ([(0.33, 0.08, 0), (0.36, 0.115, 0), (0.41, 0.115, 0)], [0.002, 0.0085, 0.0015], [(0, BLUE), (1, BLUE)])]
    for i, (P, w, c) in enumerate(licks):
        laid(b, tree, f"lick{i}", P, w, c, "body" if i < 2 else "fin{s}")
    star = polygon([(math.cos(a) * r, math.sin(a) * r) for a, r in zip(np.linspace(0, 2 * math.pi, 8, endpoint=False), [1, 0.36] * 4)])
    stars = [(0.0, -0.14, 0.056, CREAM, 0.2, False), (0.0, 0.16, 0.05, CREAM, 0.3, False), (0.19, 0.2, 0.036, BLUE, 0.1, True), (0.25, -0.07, 0.046, CREAM, 0.3, True), (0.3, 0.14, 0.038, CREAM, 0.0, True),
             (0.355, 0.0, 0.034, BLUE, 0.5, True), (0.42, 0.172, 0.032, CREAM, 0.2, True), (0.44, 0.012, 0.027, CREAM, 0.4, True), (0.12, -0.145, 0.034, BLUE, 0.1, True)]
    for x, y, r, c, turn, pair in stars:
        for s in ((1, -1) if pair else (1,)):
            p, n = drop(tree, x * s, y); u = (math.sin(turn * s), math.cos(turn), 0.0)
            k.decal(p, n, (r, r), c, up=u, eps=0.0045, outline=star, rings=5, segs=64)
    rs = np.random.RandomState(7); n = 0
    while n < 20:
        x, y = rs.uniform(0.08, 0.5), rs.uniform(-0.13, 0.19)
        if y < at_x(LEAD, x) + 0.03 or y > at_x(TRAIL, x) - 0.03 or any(math.hypot(x - q[0], y - q[1]) < q[2] + 0.02 for q in stars) or any(np.linalg.norm(spline(P, per=5)[:, :2] - (x, y), axis=1).min() < 0.022 for P, _, _ in licks):
            continue
        r = rs.uniform(0.0045, 0.0085); p, nr = drop(tree, x, y)
        k.add(f"spark{n}", ell(p, (r, r, 0.004), sub=2), (CREAM, STREAM2)[n % 3 == 0], "fin{s}" if x > 0.15 else "body", fuse=False, mirror=True); n += 1


def add_streamers(b):
    """From each wing's point a long pale streamer, up and back over it, forked at its end."""
    A = spline([(0.525, 0.155, 0.275), (0.55, 0.2, 0.335), (0.532, 0.25, 0.41), (0.48, 0.3, 0.452), (0.43, 0.345, 0.45), (0.395, 0.405, 0.468)], n=30)
    ends = [([(0.375, 0.46, 0.505), (0.37, 0.51, 0.555), (0.335, 0.555, 0.585)], 0.0145), ([(0.352, 0.462, 0.482), (0.325, 0.515, 0.508), (0.28, 0.55, 0.508)], 0.0125)]
    f = (0.45, -0.72, 0.53)
    w = np.interp(np.linspace(0, 1, 30), [0, 0.08, 0.3, 0.6, 1], [0.014, 0.024, 0.032, 0.029, 0.014])
    def tint(u, g, s):
        t = np.clip(0.5 + 0.9 * np.sin(u * 8.5 + 0.4) * g, 0, 1)[:, None]          # blue on one edge, then on the other: a ribbon that turns
        C = srgb("#F2F1FB") * (1 - t) + srgb("#9FBDE8") * t; q = (1 - smoothstep(0.0, 0.07, u))[:, None]
        return C * (1 - q) + srgb(LIT) * q
    shp, u, g, s = vane(A, w, w, f, 0.017, 12)
    b.add("streamer", shp, None, "fin{s}", tint=tint(u, g, s), fuse=False, mirror=True, surface="skin")
    for i, (q, r) in enumerate(ends):
        L = spline([A[-9], A[-4], *q], n=24); W = np.interp(np.linspace(0, 1, 24), [0, 0.15, 0.4, 0.75, 1], [0.003, r * 0.8, r, r * 0.85, 0.001])
        shp, u, g, s = vane(L, W, W, f, 0.0145, 12 + 10 * i)
        b.add(f"streamend{i}", shp, None, "fin{s}", tint=ramp(u, [(0, STREAM), (0.45, STREAM2), (1, "#A9C6E8")]), fuse=False, mirror=True, surface="skin")


def add_tailfan(b):
    c, d = np.array([0.095, 0.593, 0.328]), unit(0.35, 0.72, 0.6); s = unit(*np.cross(d, (0.5, -0.8, 0.3)))
    nu, nv = 25, 8
    def at(u, v):                                           # one fin, its edge scalloped between three points
        a = (u - 0.5) * 1.55; r = 0.098 * (0.06 + 0.94 * v) * (1 - 0.24 * np.abs(np.sin(2 * np.pi * u)) ** 0.8 * v)
        return c - d * 0.016 + (np.cos(a) * r)[..., None] * d + (np.sin(a) * r)[..., None] * s
    u, v = (np.tile(g.ravel(), 2) for g in np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv), indexing="ij"))
    half = (u > 0.5)[:, None]; C = srgb(CREAM) * half + srgb(BLUE) * (1 - half); root = inside(v - 0.3, 0.05)[:, None]
    b.add("fan", outward(sheet(at, nu, nv, 0.013)), None, "tail", tint=C * (1 - root) + srgb(VIOLET) * root, fuse=False, surface="skin")


def add_face(b, tree):
    f = (0, 1, 0)
    laid(b, tree, "mouth", [(-0.075, -0.5, 0.119), (-0.045, -0.5, 0.106), (0, -0.5, 0.101), (0.045, -0.5, 0.106), (0.075, -0.5, 0.119)], [0.001, 0.0038, 0.0042, 0.0038, 0.001], [(0, RIM), (1, RIM)], "head", d=f, mirror=False)
    for i, y in enumerate((-0.12, -0.09, -0.06)):                # the gills, three strokes behind the cheek
        laid(b, tree, f"gill{i}", [(0.118, y, 0.105), (0.103, y + 0.005, 0.083), (0.08, y, 0.066)], [0.001, 0.0038, 0.001], [(0, "#6E72BC"), (1, "#6E72BC")], "body", d=(-0.75, 0, 0.66))


EYE = [(-1.0, -0.3), (-0.62, 0.2), (-0.1, 0.5), (0.5, 0.56), (1.0, 0.16), (0.85, -0.45), (0.3, -0.85), (-0.35, -0.85), (-0.8, -0.65)]


def eye(u, v):
    r = np.hypot(u, v * 0.92)
    c = np.tile(srgb(IRIS), (len(u), 1)); c[v < -0.2] = srgb("#A9CADC")
    c[np.hypot(u / 0.72, v / 0.95) > 1] = srgb(IRIS2)
    c[np.hypot(u / 0.38, (v - 0.02) / 0.5) < 1] = srgb(INK)
    c[np.hypot(u + 0.24, v - 0.26) < 0.2] = 1.0
    return c


def add_eyes(k):
    n = unit(0.55, -0.79, 0.22); p = ORBIT + n * OR
    E = [(steady(k, p * (s, 1, 1), n * (s, 1, 1), reach=0.0026), n * (s, 1, 1)) for s in (1, -1)]
    k.eye_states(lambda st: lay_eyes(k, st, E, (0.031, 0.0275), EYE, eye, VIOLET, RIM, rimwide=1.25, rings=24, segs=72))


def raysail(src, out):
    k = Kit(src, coat="skin"); b = Bird(k)
    add_ray(k)
    tree = surface(k, 0.0072, 6)
    add_lights(b, tree)
    add_face(b, tree)
    add_streamers(b)
    add_tailfan(b)
    def onto(P, W, bones):
        P[:] = k.ray
        return W
    k.weigh = onto                                          # the kit's hook for a piece's weights is handed its points
    b.build(voxel=0.0072, smooth=6, band=0.006, wband=0.06)
    add_eyes(k)
    k.export(out)


if __name__ == "__main__":
    raysail(*args())
