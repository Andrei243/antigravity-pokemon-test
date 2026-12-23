# Dambarel (No. 2400 of our own, grown from Bibarel) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/dambarel.py -- <the export's Dambarel.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/sinnoh/2400-Dambarel.jpg): Bibarel up on its feet, heavy as a bear: a
# broad pear of a body with a pale belly, a scowling head with a pale muzzle, a dark nose and two broad teeth of pale
# gold, a mantle of dark wet fur from the crown over the shoulders to a point on the breast, a twig behind one ear, and
# behind it the paddle of a tail, broad and grey, scored like the planks of a dam.
# For others: Fur (tufts that lie along any fused surface), Board (a bent plate with places on both its faces).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, unit, boxy, spline, outward, sibling, args

g = sibling("glacirune"); Bird, ramp, steady, lay_eyes = g.Bird, g.ramp, g.steady, g.lay_eyes
cutout = sibling("totemsight").cutout

BROWN, LIGHT, DARK, CREAM = "#AD7342", "#C48E5C", "#8C5A32", "#D4AE84"
WET, WET2, WET3 = "#5C4434", "#775C48", "#443024"
WOOD, WOOD2, SCORE = "#574E45", "#665D53", "#2C2723"
NOSE, GOLD, GOLD2, CLAW, INK = "#4A3A34", "#EFCF7C", "#D2A650", "#8A7C6E", "#1C1512"


class Fur:
    """Tufts of fur that lie on a fused surface (tree) and follow it, their last part alone lifting clear."""

    def __init__(self, b, tree):
        self.b, self.tree, self.n = b, tree, 0

    def skin(self, p):
        q = self.tree.find_nearest(Vector(p)); return np.array(q[0]), np.array(q[1])

    def tuft(self, name, root, way, length, width, stops, bone, flick=0.02, thick=0.42, sink=0.01, bend=0.0, n=8, stem=0.34):
        p, d, N0, P, N = np.array(root, float), np.array(way, float), None, [], []
        for i in range(n):
            t = i / (n - 1); q, m = self.skin(p)
            m = m if N0 is None else unit(*(m * 0.5 + N0 * 0.5)); N0 = m
            d = d - m * (d @ m); d /= np.linalg.norm(d); d = unit(*(d + np.cross(m, d) * bend / n))
            P.append(q + m * (-sink * (1 - t) ** 2 + width * thick * 0.5 * (1 - t) + flick * max(t - 0.45, 0) ** 1.6 / 0.38)); N.append(m)
            p = q + d * length / (n - 1)
        P, N = np.array(P), np.array(N); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
        N = N - T * (N * T).sum(1, keepdims=True); N /= np.linalg.norm(N, axis=1, keepdims=True); S = np.cross(T, N)
        t = np.linspace(0, 1, n); w = np.interp(t, [0, 0.26, 0.6, 0.85, 1], [stem, 1, 0.84, 0.46, 0.03])[:, None] * width / 2; h = w * thick
        ring = [(-1, 0), (-0.5, 0.8), (0, 1.15), (0.5, 0.8), (1, 0), (0, -0.7)]
        V = np.stack([P + S * w * a + N * h * c for a, c in ring], 1).reshape(-1, 3); k = len(ring)
        F = [[i * k + j, i * k + (j + 1) % k, i * k + k + (j + 1) % k, i * k + k + j] for i in range(n - 1) for j in range(k)]
        F += [list(range(k))[::-1], [k * n - k + j for j in range(k)]]
        C = ramp(np.repeat(t, k), stops) * np.tile([0.72, 0.95, 1.1, 0.95, 0.72, 0.6], n)[:, None]
        self.b.add(f"{name}{self.n}", outward((V, F)), None, bone, tint=np.clip(C, 0, 1), fuse=False, surface="fur"); self.n += 1


class Board:
    """A bent plate: at(u, v, lift) is its upper face, u across (-1 to 1) and v along (0 to 1); a lift under -thick its lower one."""

    def __init__(self, line, wide, half, thick, end, n=60):
        self.P = spline(line, n=n); self.S = np.stack([np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(wide)), np.array(wide, float)[:, i]) for i in range(3)], 1)
        T = np.gradient(self.P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
        self.S -= T * (self.S * T).sum(1, keepdims=True); self.S /= np.linalg.norm(self.S, axis=1, keepdims=True); self.N = np.cross(self.S, T)
        self.half = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, 80), spline([(i, h, 0) for i, h in enumerate(half)], n=80)[:, 1])
        self.t, self.end, self.n, self.T = thick, end, n, T

    def at(self, u, v, lift=0.0, low=False):
        u, v, lift = np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float), np.asarray(lift, float))
        f = np.clip(v, 0, 1) * (self.n - 1); i = np.minimum(f.astype(int), self.n - 2); a = (f - i)[..., None]
        L = lambda X: X[i] * (1 - a) + X[i + 1] * a
        h = L(self.half[:, None]); dish = 0.12 * h * (u * u)[..., None]                       # its sides curl up a little
        s = -1.0 if low else 1.0
        return L(self.P) + L(self.S) * h * u[..., None] + L(self.N) * (dish + s * (self.t / 2 + lift[..., None]))

    def solid(self, nu=33, nv=40):
        """Its closed body, the far end cut to end(u), and for each point its u, v and which face it is on."""
        u = np.linspace(-1, 1, nu); v = np.linspace(0, 1, nv)
        U = u[:, None].repeat(nv, 1); E = np.array([self.end(x) for x in u])[:, None]; Vv = v[None] * E
        edge = np.minimum(1, (1 - np.abs(U)) * 9 + 0.25) * np.minimum(1, (E - Vv) * 14 + 0.3)
        A = self.at(U, Vv, self.t / 2 * (edge - 1)); B = self.at(U, Vv, self.t / 2 * (edge - 1), low=True); n = nu * nv; q = lambda i, j: i * nv + j
        F = [[q(i, j), q(i + 1, j), q(i + 1, j + 1), q(i, j + 1)] for i in range(nu - 1) for j in range(nv - 1)]; F += [[n + x for x in f[::-1]] for f in F]
        ring = [q(i, 0) for i in range(nu)] + [q(nu - 1, j) for j in range(1, nv)] + [q(i, nv - 1) for i in range(nu - 2, -1, -1)] + [q(0, j) for j in range(nv - 2, 0, -1)]
        F += [[d, c, n + c, n + d] for c, d in zip(ring, ring[1:] + ring[:1])]
        return outward((np.vstack([A.reshape(-1, 3), B.reshape(-1, 3)]), F)), np.tile(U.ravel(), 2), np.tile(Vv.ravel(), 2), np.tile(edge.ravel(), 2)


HC = np.array([0, -0.12, 0.815])


def add_body(k):
    pear = lambda V: V * np.stack([1 - 0.2 * V[:, 2], 1 - 0.14 * V[:, 2], np.ones(len(V))], 1)
    k.add("body", ell((0, 0.02, 0.4), (0.292, 0.262, 0.33), deform=pear), BROWN, "body")
    k.add("chest", ell((0, -0.01, 0.6), (0.245, 0.2, 0.165)), BROWN, "body")
    k.add("hump", ell((0, 0.055, 0.71), (0.2, 0.18, 0.165)), BROWN, "body")
    k.add("rump", ell((0.02, 0.19, 0.24), (0.15, 0.11, 0.12)), BROWN, "body")
    k.add("thigh", ell((0.185, -0.035, 0.21), (0.128, 0.165, 0.165), rot=(-12, 0, 0)), BROWN, "leg{s}", mirror=True)
    k.add("foot", ell((0.2, -0.16, 0.047), (0.09, 0.145, 0.047), deform=boxy(2.4)), BROWN, "leg{s}", mirror=True)
    for i, dx in enumerate((-0.052, 0.0, 0.052)):
        k.add(f"toe{i}", ell((0.203 + dx, -0.275 + abs(dx) * 0.4, 0.04), (0.031, 0.05, 0.037)), BROWN, "leg{s}", mirror=True)
    # the head: broad at the cheeks, a flat crown, the muzzle standing forward
    k.add("head", ell(HC, (0.196, 0.18, 0.162), deform=lambda V: V * np.stack([1 - 0.1 * V[:, 2], np.ones(len(V)), np.ones(len(V))], 1)), BROWN, "head")
    k.add("cheek", ell(HC + (0.1, -0.02, -0.072), (0.108, 0.125, 0.092)), BROWN, "head", mirror=True)
    k.add("bridge", ell((0, -0.265, 0.855), (0.075, 0.085, 0.066)), BROWN, "head")
    k.add("muzzle", ell((0.036, -0.31, 0.772), (0.062, 0.062, 0.056)), CREAM, "head", mirror=True)
    k.add("chin", ell((0, -0.285, 0.7), (0.058, 0.055, 0.038)), CREAM, "head")
    k.add("ear", ell((0.15, -0.055, 0.948), (0.045, 0.028, 0.046), rot=(0, 14, 0)), BROWN, "ear{s}", mirror=True)


def mantle(P):
    """Below nought inside the mantle of wet fur: high on the back of the head, down over the shoulders to a point before and behind."""
    a = np.arctan2(P[:, 0], -(P[:, 1] + 0.0)); f = np.cos(a)                                 # 1 ahead, -1 behind
    low = 0.625 - 0.115 * np.clip(f, 0, 1) ** 5 - 0.06 * np.clip(-f, 0, 1) ** 3
    return low - P[:, 2]


def add_mantle(b, tree):
    fur = Fur(b, tree); rng = np.random.RandomState(5)
    stops = [(0, WET3), (0.35, WET), (0.8, WET2), (1, "#8A6E58")]
    # rows from the lowest up, each lying over the one below; places by the angle round (0 ahead) and height
    rows = [(0.648, 29, 0.15, 0.066, 0.0), (0.7, 27, 0.14, 0.064, 0.5), (0.755, 21, 0.13, 0.064, 0.0), (0.81, 15, 0.13, 0.062, 0.5)]
    for j, (z, n, L, w, off) in enumerate(rows):
        lim = 180 if j < 2 else (132, 112)[j - 2]                                          # the upper rows only behind the head
        for i in range(n):
            a = -lim + 2 * lim * (i + 0.5 + off * (lim == 180)) / n
            if lim < 180:
                a += 180
            r = math.radians(a); f = math.cos(r)
            dz = -0.06 * max(f, 0) ** 4 - (0.03 * max(-f, 0) ** 3 if j < 2 else 0)
            p = np.array([0.5 * math.sin(r), 0.0 - 0.5 * f, z + dz + rng.uniform(-0.012, 0.012)])
            q = tree.ray_cast(Vector(p), Vector(unit(-p[0], -p[1], 0)))
            if q[0] is None or (f > 0.55 and q[0][2] > 0.66):
                continue
            way = np.array([-0.32 * math.sin(r) * max(f, 0) - 0.18 * math.sin(r) * max(-f, 0), 0, -1.0])
            fur.tuft("wet", q[0], way, L * rng.uniform(0.85, 1.2) * (1.12 if abs(f) > 0.93 else 1), w * rng.uniform(0.9, 1.15), stops, "body", flick=0.018, bend=rng.uniform(-0.5, 0.5), sink=0.016)
    for j, (e, n, lim, w) in enumerate(((-4, 11, 100, 0.066), (18, 10, 96, 0.066), (40, 8, 88, 0.064), (60, 5, 66, 0.06))):
        for i in range(n):                                                                  # and up the back of the head to the crown
            r, h = math.radians(180 - lim + 2 * lim * (i + 0.5) / n + rng.uniform(-3, 3)), math.radians(e + rng.uniform(-3, 3))
            d = np.array([math.sin(r) * math.cos(h), -math.cos(r) * math.cos(h), math.sin(h)])
            q = tree.ray_cast(Vector(HC + d * 0.4), Vector(-d))
            if abs(q[0][0]) > 0.108 and q[0][2] > 0.9:                                       # not on an ear
                continue
            fur.tuft("cap", q[0], (d[0] * 0.5, 0.55 * max(d[1], 0.2), -1.0 if e < 35 else -0.45), 0.13 * rng.uniform(0.9, 1.15), w, stops, "head", flick=0.012, bend=rng.uniform(-0.4, 0.4), sink=0.016)


    for i, x in enumerate(np.linspace(-0.15, 0.15, 8)):                                     # and over the crease between the head and the hump
        for j, y in enumerate((0.035, 0.085)):
            q = tree.ray_cast(Vector((x + 0.02 * j, y - x * x * 1.5, 1.2)), Vector((0, 0, -1)))
            fur.tuft("nape", q[0], (x * 2.2, 1.0, -0.4), 0.13, 0.064, stops, "body" if j else "head", flick=0.012, bend=rng.uniform(-0.4, 0.4), sink=0.016)


def add_tail(b, tree):
    k = b.k
    ends = lambda u: 1 - 0.21 * (1 - math.sqrt(max(1 - (u * 0.985) ** 2, 0))) - (0.05 if abs(u + 0.36) < 0.035 else 0) - (0.035 if abs(u - 0.33) < 0.03 else 0) + 0.012 * math.sin(u * 7)
    line = [(0.0, 0.17, 0.2), (0.06, 0.31, 0.135), (0.16, 0.41, 0.115), (0.285, 0.485, 0.185), (0.36, 0.52, 0.33), (0.385, 0.53, 0.5)]
    wide = [(1, 0, 0), (1, -0.2, 0), (1, -0.25, -0.05), (1, 0.05, -0.1), (1, 0.25, -0.12), (1, 0.3, -0.12)]
    p = Board(line, wide, [0.072, 0.082, 0.112, 0.146, 0.168, 0.162], 0.046, ends)
    shape, u, v, edge = p.solid()
    plank = np.floor((u + 0.36) / 0.345) % 2
    C = np.where(plank[:, None] > 0, srgb(WOOD), srgb(WOOD2)) * (0.72 + 0.28 * smoothstep(0.02, 0.4, v))[:, None] * (0.6 + 0.4 * smoothstep(0.3, 0.9, edge))[:, None]
    b.add("paddle", shape, None, "tail", tint=C, fuse=False, surface="shell")
    for low in (False, True):
        at = lambda a, c, l: p.at(a, c, l, low=low)
        for i, (x, v0, v1) in enumerate(((-0.36, 0.16, 0.97), (-0.015, 0.22, 0.985), (0.33, 0.18, 0.96))):
            t = np.linspace(v0, v1, 12); m = x * (0.75 + 0.25 * smoothstep(0, 0.7, t)) + 0.012 * np.sin(t * 11 + i); w = 0.034 * np.interp(t, [v0, v0 + 0.25, 1], [0.2, 0.9, 1])
            O = [(a - c, d) for a, c, d in zip(m, w, t)] + [(a + c, d) for a, c, d in zip(m, w, t)][::-1]
            b.add(f"groove{i}{low}", cutout(at, O, 0.003, 0.01, 0.09), SCORE, "tail", fuse=False, surface="shell")
        # tooth marks and knots
        for i, (x, y, dx, dy) in enumerate(((-0.62, 0.62, 0.17, 0.05), (0.13, 0.52, 0.12, -0.06), (0.62, 0.72, 0.15, 0.06), (-0.2, 0.8, 0.11, 0.045), (0.55, 0.44, 0.13, -0.04))):
            O = [(x - dx, y - dy), (x, y - 0.012), (x + dx, y + dy), (x, y + 0.012)]
            b.add(f"nick{i}{low}", cutout(at, O, 0.0028, 0.01, 0.09), SCORE, "tail", fuse=False, surface="shell")
        for i, (x, y) in enumerate(((0.17, 0.78), (-0.68, 0.82))):
            O = [(x + 0.062 * math.cos(h), y + 0.026 * math.sin(h)) for h in np.linspace(0, 2 * math.pi, 14, endpoint=False)]
            b.add(f"knot{i}{low}", cutout(at, O, 0.0028, 0.01, 0.09), SCORE, "tail", fuse=False, surface="shell")
    # the coat's fringe over its root
    fur = Fur(b, tree)
    for i, (x, z, L) in enumerate(((-0.1, 0.3, 0.12), (-0.05, 0.33, 0.13), (0.0, 0.315, 0.135), (0.055, 0.33, 0.13), (0.11, 0.3, 0.125), (0.155, 0.27, 0.11), (-0.02, 0.275, 0.1), (0.075, 0.275, 0.1))):
        fur.tuft("fringe", (x, 0.3, z), (0.12, 0.3, -1.0), L, 0.062, [(0, BROWN), (0.6, "#A36A38"), (1, DARK)], "body", flick=0.045, sink=0.014)


def add_arms(k):
    k.add("shoulder", ell((0.222, -0.01, 0.585), (0.09, 0.1, 0.11)), BROWN, "arm{s}", mirror=True)
    k.add("arm", tube([(0.245, -0.015, 0.57), (0.318, -0.06, 0.45), (0.318, -0.17, 0.355), (0.285, -0.245, 0.315)], [0.084, 0.078, 0.066, 0.05]), BROWN, "arm{s}", mirror=True)
    k.add("paw", ell((0.28, -0.262, 0.302), (0.058, 0.05, 0.042), rot=(20, 0, 0)), BROWN, "arm{s}", mirror=True)
    for i, dx in enumerate((-0.036, 0.0, 0.036)):
        k.add(f"finger{i}", ell((0.279 + dx, -0.297, 0.28), (0.02, 0.03, 0.022), rot=(35, 0, 0)), BROWN, "arm{s}", mirror=True)
        k.add(f"hook{i}", tube([(0.279 + dx, -0.312, 0.273), (0.279 + dx * 1.15, -0.334, 0.252), (0.279 + dx * 1.15, -0.338, 0.226)], [0.0145, 0.011, 0.002], seg=8, per=3), CLAW, "arm{s}", fuse=False, mirror=True, surface="shell")


def dambarel(src, dest):
    k = Kit(src, coat="fur"); b = Bird(k)
    add_body(k)
    low = lambda P: 0.03 * np.cos(P[:, 0] * 30)
    belly = lambda P: inside(np.sqrt((P[:, 0] / 0.2) ** 2 + ((P[:, 2] - 0.37) / 0.31) ** 2) - 1 + 0.0 * low(P), 0.012) * inside(P[:, 1] + 0.06, 0.004)
    k.paint(belly, CREAM, on=["body", "chest"])
    k.paint(lambda P: belly(P) * smoothstep(0.24, 0.09, P[:, 2]) * 0.8, "#A98264", on=["body"])
    k.paint(lambda P: smoothstep(0.2, 0.03, P[:, 2]) * 0.55 * (np.abs(P[:, 0]) > 0.07), DARK, on=["thigh", "foot", "toe"])
    # a paler cheek and brow, the head's lower edge darker
    k.paint(lambda P: 0.75 * inside(np.linalg.norm((P - np.array([0, -0.26, 0.765])) / np.array([0.19, 0.12, 0.062]), axis=1) - 1, 0.12) * (P[:, 1] < -0.13), LIGHT, on=["cheek", "head"])

    shade = lambda P: inside(mantle(P), 0.004) * inside(-(P[:, 1] + 0.055) - 0.1 * smoothstep(0.72, 0.64, P[:, 2]) * 4, 0.004)
    k.paint(lambda P: shade(P) * (P[:, 2] < 0.97), WET3, on=["body", "chest", "hump", "head", "cheek"])
    tree = b.skin(0.0085, 3); n = len(k.parts)
    k.add("over", ell((0.222, -0.01, 0.585), (0.108, 0.116, 0.121)), BROWN, "body", mirror=True)           # the shoulders the mantle lies on
    over = b.skin(0.0085, 3); del k.parts[n:]
    add_mantle(b, over); add_tail(b, tree)
    for i, (dx, y) in enumerate(((-0.055, -0.3), (0.0, -0.322), (0.055, -0.3))):
        k.add(f"claw{i}", tube([(0.203 + dx, y + 0.01, 0.047), (0.203 + dx * 1.12, y - 0.028, 0.04), (0.203 + dx * 1.15, y - 0.052, 0.006)], [0.0225, 0.018, 0.003], seg=9, per=3), CLAW, "leg{s}", fuse=False, mirror=True, surface="shell")
    # nose, teeth, whiskers
    k.add("nose", ell((0, -0.352, 0.85), (0.05, 0.034, 0.036), deform=lambda V: V * np.stack([1 + 0.25 * V[:, 2], np.ones(len(V)), np.ones(len(V))], 1), sub=3), NOSE, "head", fuse=False, surface="skin")
    for s in (1, -1):
        V, F = ell((0.0235 * s, -0.348, 0.694), (0.0225, 0.013, 0.05), deform=boxy(5), sub=3)
        b.add(f"tooth{s}", (V, F), None, "head", tint=ramp((V[:, 2] - 0.645) / 0.1, [(0, "#FBEBB6"), (0.45, GOLD), (1, GOLD2)]), fuse=False, surface="shell")
    for i, (z, dz, L) in enumerate(((0.8, 0.035, 0.115), (0.782, 0.0, 0.125), (0.764, -0.035, 0.11))):
        k.add(f"whisker{i}", tube([(0.085, -0.335, z), (0.085 + L * 0.55, -0.345, z + dz * 0.7), (0.085 + L, -0.325, z + dz * 0.8 - 0.012)], [0.0045, 0.0038, 0.002], seg=6, per=3), INK, "head", fuse=False, mirror=True)
    lip = [np.array(tree.ray_cast(Vector((x, -0.6, z)), Vector((0, 1, 0)))[0]) + (0, -0.002, 0) for x, z in ((0, 0.83), (0, 0.8), (0, 0.775), (0, 0.752))]
    k.add("lip", tube(lip, [0.0055] * 4, seg=6, per=3), INK, "head", fuse=False)
    for s in (1, -1):                                                                        # the mouth's line under each half of the muzzle
        P = [np.array(tree.ray_cast(Vector((x * s, -0.6, z)), Vector((0, 1, 0)))[0]) + (0, -0.002, 0) for x, z in ((0.004, 0.75), (0.03, 0.735), (0.058, 0.731), (0.083, 0.745))]
        k.add(f"mouth{s}", tube(P, [0.0055, 0.006, 0.006, 0.003], seg=6, per=3), INK, "head", fuse=False)
    # the twig behind its ear
    for i, (P, R) in enumerate((([(0.145, 0.0, 0.93), (0.225, 0.02, 0.975), (0.3, 0.03, 1.015), (0.37, 0.03, 1.02)], [0.0155, 0.0145, 0.0125, 0.009]), ([(0.285, 0.028, 1.005), (0.305, 0.03, 1.05), (0.345, 0.03, 1.078)], [0.011, 0.009, 0.007]))):
        k.add(f"twig{i}", tube(P, R, seg=8, per=4), "#7D654C", "head", fuse=False, surface="shell")
    k.decal((0.153, -0.12, 0.95), unit(0.1, -1, 0.1), (0.025, 0.027), "#7A4A38", eps=0.003, mirror=True, rings=8, segs=32)
    b.build(voxel=0.0085, smooth=3)
    eyes = [(steady(k, np.array((0.088 * s, -0.26, 0.872)), unit(0.42 * s, -0.9, 0.12), reach=0.0024), unit(0.42 * s, -0.9, 0.12)) for s in (1, -1)]
    cut = [(-1.0, 0.1), (1.0, 0.72), (1.02, 0.1), (0.8, -0.6), (0.35, -0.95), (-0.25, -0.95), (-0.75, -0.6)]
    def look(u, v):
        c = np.tile(srgb("#F2E8DA"), (len(u), 1)); r = np.hypot(u + 0.12, (v + 0.12))
        c[r < 0.72] = srgb("#5A3820"); c[r < 0.5] = srgb(INK); c[np.hypot(u - 0.1, v - 0.12) < 0.17] = (1, 1, 1)
        return c
    def lay(state):
        lay_eyes(k, state, eyes, (0.036, 0.039), cut, look, BROWN, INK, rimwide=1.2, line=0.2)
        for s, (p, n) in zip((1, -1), eyes):                                                 # the scowl
            x = unit(*np.cross((0, 0, 1.0), n)) * s; y = np.array([0, 0, 1.0])
            lift = 0.006 if state in ("Open", "Fierce") else 0.012
            f = p + n * 0.006 + y * lift - (y * 0.006 if state == "Fierce" else 0)
            k.add(f"brow{s}", outward(tube([f - x * 0.052 - y * 0.006, f - x * 0.01 + y * 0.013, f + x * 0.03 + y * 0.033, f + x * 0.058 + y * 0.034], [0.009, 0.0135, 0.0115, 0.004], seg=8, per=4)), "#7A4A26", "head", fuse=False)
    k.eye_states(lay)
    add_arms(k)
    cap = lambda P: inside(0.578 + 0.022 * np.cos(np.arctan2(P[:, 1] + 0.01, np.abs(P[:, 0]) - 0.2) * 7) - P[:, 2], 0.004)
    k.paint(cap, WET3); k.build(voxel=0.0085, smooth=3, name="arms")
    k.export(dest)


if __name__ == "__main__":
    dambarel(*args())
