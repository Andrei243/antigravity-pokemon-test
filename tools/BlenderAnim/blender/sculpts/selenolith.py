# Selenolith (No. 2337 of our own, grown from Lunatone) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/selenolith.py -- <the export's Selenolith.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/hoenn/2337-Selenolith.jpg): Lunatone's crescent closed into a full moon: a
# disc of grey stone sunk in a raised rim of pale stone, on which the crescent itself still stands, cream, broad on one
# side and drawn out to two horns; behind the disc the rest of the moon, a rough half ball of
# broken rock with craters in it. Its face is a scowl in the stone: two heavy brows running down to the nose, and under
# them two red eyes that give light, deep in dark sockets.
# The skeleton is Lunatone's: body and head both at (0, 0, 0.273).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, srgb, inside, smoothstep, unit, tube, lathe, sheet, outward, hull, sibling, args

iron = sibling("ironwyrm")                            # flat-faced rock, a colour to a face
steady, lay_eyes = sibling("tripluma").steady, sibling("pincerex").lay_eyes
glass, states = sibling("raitenko").glass, sibling("raitenko").states

FACE, FACE_DARK, FACE_LIGHT, FLOOR = "#8E8A7F", "#6F6B62", "#A5A195", "#6B675E"
STONE, CREAM, INK, SOCKET = "#B9B6AA", "#E6DFB6", "#4A4640", "#2C2422"
ROCK = ("#8F8B82", "#7C7970", "#A29F94", "#6C6961")
RED, HOT = "#F0282A", "#FF8478"

C = np.array([0.0, 0.0, 0.273])
R, IN = 0.213, 0.151                                 # the rim's outer edge and its inner one
TOP, FLAT = -0.088, -0.062                            # how far forward the rim stands, and the face in it


# ---- the face, a field of heights over the disc ------------------------------------------------------------------------
# craters as the drawing has them, moved off the eyes' height: middle, radius, depth
PITS = [(-0.05, 0.084, 0.027, 0.0105), (0.058, 0.093, 0.0215, 0.0095), (-0.093, -0.064, 0.019, 0.008), (0.062, -0.077, 0.027, 0.0105),
        (-0.026, -0.117, 0.0135, 0.006), (0.012, -0.063, 0.007, 0.003), (-0.105, 0.062, 0.009, 0.004), (0.118, -0.036, 0.008, 0.0035),
        (0.02, 0.125, 0.008, 0.0035), (-0.062, -0.1, 0.0075, 0.0035)]


def ridge(x, z, pts, wide, high):
    """A ridge along a broken line, its height and width told at each point."""
    p = np.array(pts, float); best = np.zeros_like(x)
    for i, (a, b) in enumerate(zip(p[:-1], p[1:])):
        d = b - a; t = np.clip(((x - a[0]) * d[0] + (z - a[1]) * d[1]) / (d @ d), 0, 1)
        q = np.hypot(x - a[0] - d[0] * t, z - a[1] - d[1] * t)
        w, h = wide[i] + (wide[i + 1] - wide[i]) * t, high[i] + (high[i + 1] - high[i]) * t
        best = np.maximum(best, h * np.clip(1 - (q / w) ** 2, 0, 1) ** 1.3)
    return best


def relief(x, z):
    """How far the face stands out at x, z from the disc's middle."""
    x, z = np.asarray(x, float), np.asarray(z, float); a = np.abs(x); r = np.hypot(x, z)
    h = 0.012 * (1 - (r / IN) ** 2)
    h += 0.0022 * np.sin(31 * x + 11 * z) * np.sin(27 * z - 14 * x + 1.0) + 0.0012 * np.sin(83 * x - 41 * z) * np.sin(77 * z + 23 * x)
    h += ridge(a, z, [(0.013, 0.004), (0.05, 0.03), (0.092, 0.05), (0.122, 0.047)], (0.021, 0.026, 0.023, 0.012), (0.019, 0.024, 0.017, 0.005))   # the brow
    h += ridge(a, z, [(0.0, 0.06), (0.0, 0.0), (0.0, -0.05)], (0.012, 0.02, 0.024), (0.0, 0.009, 0.007))                                         # the nose
    h += ridge(a, z, [(0.028, -0.026), (0.062, -0.041), (0.1, -0.024)], (0.011, 0.014, 0.011), (0.003, 0.0085, 0.003))                         # under the eye
    h -= 0.011 * np.exp(-(((a - 0.063) / 0.038) ** 2 + ((z + 0.002 - 0.32 * (a - 0.063)) / 0.02) ** 2) ** 1.6)                                 # the socket
    for px, pz, w, d in PITS:
        q = np.hypot(x - px, z - pz) / w * (1 + 0.07 * np.sin(3 * np.arctan2(z - pz, x - px) + 40 * px))
        h += d * (0.42 * np.exp(-((q - 1.12) / 0.2) ** 2) - (1 - smoothstep(0.62, 0.98, q)))
    return h


def disc():
    """The disc and its rim as one closed skin: rings out from the face's middle, over the rim and round behind."""
    rows = [(r, None) for r in np.linspace(0.004, IN - 0.004, 44)]
    rows += [(IN - 0.001, FLAT - 0.004), (IN + 0.001, TOP + 0.016), (IN + 0.004, TOP + 0.005), (IN + 0.011, TOP), (IN + 0.03, TOP - 0.003), (R - 0.014, TOP), (R - 0.004, TOP + 0.007), (R, TOP + 0.02),
             (R, TOP + 0.05), (R - 0.004, TOP + 0.075), (R - 0.03, 0.0), (0.08, 0.004)]
    n = 128; th = np.linspace(0, 2 * math.pi, n, endpoint=False); V = [C + (0, FLAT - float(relief(0.0, 0.0)), 0)]
    for r, y in rows:
        o = 1 + (0.006 * np.sin(5 * th + 0.6) + 0.004 * np.sin(11 * th)) * (r > IN + 0.03)
        x, z = r * o * np.cos(th), r * o * np.sin(th)
        yy = FLAT - relief(x, z) if y is None else np.full(n, y) + 0.0016 * np.sin(9 * th + 30 * r) * (r > IN)
        V += list(np.stack([x, yy, z], 1) + C)
    V.append(C + (0, 0.004, 0)); m = len(rows)
    F = [[0, 1 + j, 1 + (j + 1) % n] for j in range(n)]
    F += [[1 + i * n + j, 1 + (i + 1) * n + j, 1 + (i + 1) * n + (j + 1) % n, 1 + i * n + (j + 1) % n] for i in range(m - 1) for j in range(n)]
    F += [[1 + (m - 1) * n + j, len(V) - 1, 1 + (m - 1) * n + (j + 1) % n] for j in range(n)]
    return outward((np.array(V), F))


def add_face(b):
    b.add("disc", disc(), FACE, "body")
    at = lambda P: (P[:, 0], P[:, 2] - C[2])
    rad = lambda P: np.hypot(*at(P))
    def low(P):
        return smoothstep(0.004, -0.008, relief(*at(P)) - 0.012 * (1 - (rad(P) / IN) ** 2)) * (rad(P) < IN)
    b.paint(lambda P: 0.45 * smoothstep(0.1, 0.6, np.sin(23 * P[:, 0] + 9) * np.sin(29 * P[:, 2] + 13 * P[:, 0]) + 0.35 * np.sin(61 * P[:, 0] - 47 * P[:, 2])), FACE_DARK)
    b.paint(lambda P: 0.8 * smoothstep(0.009, 0.026, relief(*at(P))) * (rad(P) < IN), FACE_LIGHT)
    for px, pz, w, d in PITS:
        b.paint(lambda P, px=px, pz=pz, w=w: 0.85 * inside(np.hypot(at(P)[0] - px, at(P)[1] - pz) - w * 0.78, 0.004) * (P[:, 1] < 0), FLOOR)
    b.paint(lambda P: 0.75 * smoothstep(IN - 0.026, IN - 0.002, rad(P)) * inside(rad(P) - IN, 0.003), FACE_DARK)                     # in the rim's shade
    b.paint(lambda P: inside(IN - rad(P), 0.0025), STONE)
    b.paint(lambda P: 0.6 * inside(IN - rad(P), 0.0025) * smoothstep(0.25, 0.75, np.sin(17 * P[:, 0] + 2) * np.sin(21 * P[:, 2] + 1) + 0.4 * np.sin(50 * P[:, 0] + 40 * P[:, 2])), "#A9A69A")


def add_crescent(b):
    """Lunatone's crescent, laid on the rim: as wide as the rim at the upper left of the drawing (-X), its horns nearly meeting on the other side."""
    lean = math.radians(156)
    def at(u, v):
        a = lean + math.radians(166) * (2 * u - 1)
        w = np.maximum(np.cos((2 * u - 1) * math.pi / 2 * 0.995) ** 0.72, 0.03) * (R - IN - 0.003)
        mid = np.interp(np.abs(2 * u - 1), [0, 0.6, 1], [(R + IN) / 2, (R + IN) / 2 + 0.002, R - 0.016])
        r = mid + (v - 0.5) * w
        arch = 0.0165 * np.sqrt(np.clip(1 - (2 * v - 1) ** 4, 0, 1)) * np.clip(w / 0.036, 0.02, 1)
        return np.stack([r * np.cos(a), TOP + 0.004 - arch, r * np.sin(a)], -1) + C
    V, F = outward(sheet(at, 81, 11, 0.008))
    r = np.hypot(V[:, 0], V[:, 2] - C[2])
    c = srgb(CREAM) * (1 - 0.42 * smoothstep(R - 0.02, R, r))[:, None]
    b.add("crescent", (V, F), None, "body", tint=c, fuse=False, surface="shell")


def crack(b, name, pts, w=0.0021):
    """A line in the face's stone, lying in its relief."""
    p = np.array(pts, float); q = np.vstack([p[i] + (p[i + 1] - p[i]) * np.linspace(0, 1, 5)[:, None] for i in range(len(p) - 1)])
    L = np.stack([q[:, 0], FLAT - relief(q[:, 0], q[:, 1]) - 0.0002, q[:, 1]], 1) + C
    t = np.linspace(0, 1, len(L)); keep = np.concatenate([[True], np.linalg.norm(np.diff(L, axis=0), axis=1) > 1e-5])
    b.add(name, outward(tube(L[keep], (w * np.minimum(1, 3 * (1 - t) + 0.2))[keep], seg=6, per=1)), INK, "body", fuse=False)


def add_rock(b):
    """The rest of the moon: a broken half ball behind the disc, wider than it by its splinters, with craters."""
    rock = iron.Rocks(b.k)
    core = iron.boulder(C + (0, 0.028, 0), (0, 1, 0), 0.226, 0.134, 11, n=90, low=-1)
    core = core[core[:, 1] > -0.034]
    rock("moon", core, ROCK, "body", merge=7)
    rs = np.random.RandomState(2337)
    for i in range(12):
        a = 2 * math.pi * (i + rs.uniform(-0.25, 0.25)) / 12
        g = rs.uniform(0.156, 0.172); y = rs.uniform(-0.012, 0.03)
        c = C + (g * math.cos(a), y, g * math.sin(a))
        pts = iron.boulder(c, (math.cos(a), rs.uniform(-0.3, 0.7), math.sin(a)), rs.uniform(0.055, 0.075), rs.uniform(0.042, 0.054), 40 + i, n=13, low=-1)
        rock(f"splinter{i}", pts[pts[:, 1] > -0.048], ROCK, "body", merge=8)
    shell = [p for p in b.k.parts if not p["fuse"] and p["name"].startswith(("moon", "splinter"))]
    V, F = [], []
    for p in shell:
        F += [[i + len(V) for i in f] for f in p["F"]]; V += p["V"].tolist()
    tree = BVHTree.FromPolygons(V, F)
    for i, (d, w) in enumerate((((0.4, 0.85, 0.46), 0.036), ((-0.25, 0.9, 0.12), 0.02), ((0.2, 0.95, -0.36), 0.04), ((-0.62, 0.7, -0.4), 0.029), ((0.78, 0.62, -0.02), 0.026), ((-0.4, 0.75, 0.62), 0.026),
                                ((0.97, 0.16, 0.3), 0.017), ((0.86, 0.18, -0.52), 0.019), ((-0.95, 0.22, 0.2), 0.017))):
        d = unit(*d); o = C + (0, 0.02, 0); h = tree.ray_cast(Vector(o + d * 0.6), Vector(-d)); n = unit(*(np.array(h[1]) + d * 0.6)); p = np.array(h[0]) + n * 0.006
        V, F = lathe(p, n, [(0, 0.0014), (w * 0.66, 0.0014), (w * 0.86, 0.0042), (w * 0.98, 0.0036), (w * 1.35, -0.004), (w * 1.3, -0.012), (0, -0.012)], seg=11)
        a = unit(*np.cross(n, (0.3, 0.2, 1))); V = p + (V - p) + np.outer((V - p) @ a, a) * 0.22 * (1 if i % 2 else -1)          # none of them round
        q = np.linalg.norm((V - p) - np.outer((V - p) @ n, n), axis=1)
        b.add(f"pit{i}", (V, F), None, "body", tint=np.where((q < w * 0.7)[:, None], srgb("#625F58"), srgb("#8D8A80")), fuse=False, surface="shell")
    for i, (a, g, y, s) in enumerate(((27, 0.246, 0.05, 0.016), (18, 0.243, 0.02, 0.009), (-38, 0.254, 0.0, 0.0185), (-46, 0.25, 0.05, 0.01), (208, 0.247, -0.03, 0.017), (218, 0.247, 0.0, 0.009), (134, 0.25, 0.04, 0.013))):
        q = math.radians(a)
        rock(f"stone{i}", iron.boulder(C + (g * math.cos(q), y, g * math.sin(q)), (0.3, 0.4, 1), s, s * 1.1, 70 + i, n=9, low=-1), ROCK, "body", merge=10)


# ---- the eyes: red light in a dark socket, cut by the brow ------------------------------------------------------------
SOCK = [(-1.0, -0.62), (-0.55, -0.22), (0.0, 0.18), (0.55, 0.55), (0.98, 0.78), (0.9, 0.1), (0.5, -0.55), (0.0, -0.85), (-0.55, -0.88)]
BALL = np.array([-0.08, -0.16]), np.array([0.46, 0.68])


def look(u, v):
    c = np.tile(srgb(SOCKET), (len(u), 1))
    q = np.hypot((u - BALL[0][0]) / BALL[1][0], (v - BALL[0][1]) / BALL[1][1])
    a = (1 - smoothstep(0.92, 1.04, q))[:, None]; h = (1 - smoothstep(0.3, 0.95, np.hypot((u - BALL[0][0]) / 0.4, (v - BALL[0][1] + 0.12) / 0.62)))[:, None]
    return c * (1 - a) + (srgb(RED) * (1 - h) + srgb(HOT) * h) * a


def add_eyes(b):
    k = b.k; n = unit(0.1, -1, 0.0); p = C + (0.063, FLAT, 0.001)
    P, F, _ = k.surfaces[k.name]; tree = BVHTree.FromPolygons(P.tolist(), F)
    p[1] = tree.ray_cast(Vector((p[0], -0.4, p[2])), Vector((0, 1, 0)))[0][1]
    E = [(steady(k, p * (s, 1, 1), n * (s, 1, 1), reach=0.0016), n * (s, 1, 1)) for s in (1, -1)]
    half = (0.043, 0.029)
    lens = [(math.cos(a) * BALL[1][0] + BALL[0][0], math.sin(a) * BALL[1][1] + BALL[0][1]) for a in np.linspace(0, 2 * math.pi, 14, endpoint=False)]

    def cut(u, v):                                              # the ball under the brow's edge
        return u, min(v, np.interp(u, [-1, -0.55, 0, 0.55, 1], [-0.62, -0.22, 0.18, 0.55, 0.78]) - 0.04)
    lens = [cut(*q) for q in lens]
    def lay(state):
        lay_eyes(k, state, E, half, SOCK, look, "#827E74", SOCKET, rimwide=1.1, shut=0.9, line=0.2, rings=36, segs=112, lift=-0.001)
        glass(b, state, E, half, lens, look, scale=0.97, lift=0.007)
    states(b, lay)


def selenolith(src, out):
    k = Kit(src, coat="shell"); b = iron.g.Bird(k)
    add_face(b)
    add_crescent(b)
    add_rock(b)
    for i, L in enumerate(([(0.012, 0.074), (0.02, 0.05), (0.017, 0.036)], [(-0.012, 0.068), (-0.016, 0.046), (-0.012, 0.032)], [(-0.03, 0.146), (-0.022, 0.12), (-0.034, 0.108)], [(0.146, 0.03), (0.125, 0.026), (0.113, 0.035)],
                           [(0.05, -0.14), (0.042, -0.118), (0.052, -0.11)], [(-0.146, -0.03), (-0.126, -0.036), (-0.118, -0.026)])):
        crack(b, f"crack{i}", L)
    b.build(voxel=0.0038, smooth=2, band=0.004)
    add_eyes(b)
    k.export(out)


if __name__ == "__main__":
    selenolith(*args())
