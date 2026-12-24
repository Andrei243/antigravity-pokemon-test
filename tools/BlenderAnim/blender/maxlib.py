# maxlib.py: a Mega Dynamax form is its Mega, whole, with the energy of its Max form laid over it. The Mega's own script is
# run as it stands, and just before its body is meshed the form's additions are laid on its kit, all of them loose pieces.
# Places are read off the Mega as the game's front camera sees it: (x, y, d) in units of a hundredth of its height, x from
# the middle of its breadth to the camera's right, y up from its feet, d toward the viewer from the middle of its depth.
import os, sys, math, runpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import sculptkit
from sculptkit import Kit, ell, tube, hull, slab, lathe, srgb, unit, outward

E, N, UP = unit(0.853, 0.522, 0), unit(0.522, -0.853, 0), np.array([0, 0, 1.0])
CRIMSON, DEEP, VIOLET, DVIOLET, CYAN, MAGENTA = "#B0243E", "#6E1630", "#7442AC", "#452670", "#52E4EE", "#D24CC8"


class Max:
    def __init__(s, k):
        s.k, s.n = k, 0; P = np.concatenate([np.array(p["V"], float) for p in k.parts if not p["carve"]])
        e, d = P @ (E * 0.99999), P @ N; s.x0, s.d0, s.z0 = (e.min() + e.max()) / 2, (d.min() + d.max()) / 2, P[:, 2].min(); s.u = (P[:, 2].max() - s.z0) / 100
        s.half = (e.max() - e.min()) / 2 / s.u; s.deep = (d.max() - d.min()) / 2 / s.u; low = P[P[:, 2] < s.z0 + 9 * s.u]; s.foot = [(v.min() + v.max()) / 2 for v in ((low @ E - s.x0) / s.u, (low @ N - s.d0) / s.u)] + [(v.max() - v.min()) / 2 for v in ((low @ E) / s.u, (low @ N) / s.u)]
        V, F, s.who, o = [], [], [], 0
        for p in k.parts:
            if p["carve"]: continue
            V += np.array(p["V"], float).tolist(); F += [[i + o for i in f] for f in p["F"]]; s.who += [p] * len(p["F"]); o = len(V)
        s.tree = BVHTree.FromPolygons(V, F)

    def at(s, x, y, d=0.0): return E * (s.x0 + x * s.u) + N * (s.d0 + d * s.u) + UP * (s.z0 + y * s.u)

    def hit(s, x, y, back=False):
        """The Mega's surface at a point of its picture: its depth, its outward normal and the bone it goes by."""
        w = -1 if back else 1; h = s.tree.ray_cast(Vector(s.at(x, y, 400 * w)), Vector(-N * w))
        if h[0] is None: h = s.tree.find_nearest(Vector(s.at(x, y, 0)))
        n = np.array(h[1]); n = n if n @ N * w > 0 else -n; return (np.array(h[0]) @ N - s.d0) / s.u, n, s.who[h[2]]["bone"]

    def add(s, shape, c, bone=None, glow=False, surface="shell", name=None):
        s.n += 1; s.k.add(f"max{s.n}{name or ''}", outward(shape), c, bone or "root", fuse=False, glow=c if glow else None, surface=None if glow else surface)

    def _bone(s, p, bone, back=False): return bone or s.hit(p[0], p[1], back)[2]

    def rod(s, L, R, c, bone=None, glow=True, seg=14, surface="shell"):                  # a smooth tapering stroke through points
        W = np.array([list(p) + [r] for p, r in zip(L, R)], float); W = np.vstack([2 * W[0] - W[1], W, 2 * W[-1] - W[-2]]); O = []
        for i in range(len(L) - 1):
            a, p, q, e = W[i:i + 4]; O += [np.append((0.5 * (2 * p + (q - a) * t + (2 * a - 5 * p + 4 * q - e) * t * t + (3 * p - a - 3 * q + e) * t ** 3))[:3], p[3] + (q[3] - p[3]) * t) for t in np.linspace(0, 1, 7)[:-1]]
        O = np.array(O + [W[-2]]); s.add(tube([s.at(*o[:3]) for o in O], [max(o[3], 0.15) * s.u for o in O], seg=seg, per=2), c, bone or "root", glow, surface)

    def puff(s, x, y, d, r, c, flat=0.9, bone=None): V, F = ell((0, 0, 0), (1, 1, 1), sub=3); V = np.array(V); s.add((s.at(x, y, d) + (np.outer(V[:, 0], E) + np.outer(V[:, 1], N)) * r * s.u + np.outer(V[:, 2], UP) * r * flat * s.u, F), c, bone, surface="cloth")

    def wisp(s, x, y, d=0, size=1.0, turn=1, c=CRIMSON, c2=DEEP, bone=None):             # a cloud adrift: a curled head of puffs and a tail that thins away
        for i, (a, b, r) in enumerate(((0, 0, 4.4), (-4.2, 1.4, 3.6), (3.8, 1.2, 3.9), (-0.4, 3.6, 3.4), (7.4, -0.4, 3.0))): s.puff(x + turn * a * size, y + b * size, d + (i % 2) * 1.2 * size, r * size, (c, c2)[i % 2], 0.86, bone)
        s.rod([(x + turn * 5 * size, y - 1 * size, d), (x + turn * 12 * size, y - 2.4 * size, d), (x + turn * 19 * size, y - 0.6 * size, d)], [3 * size, 1.8 * size, 0.2], c, bone, False, 12, "cloth")

    def clouds(s, rx=None, rd=None, size=1.0, x=None, cols=(CRIMSON, DEEP, VIOLET, DVIOLET), lit=CYAN, seed=3, y=0.0, n=9):
        """The Max clouds round its feet: billows heavy behind and at the sides, its feet left free in front, and long
        swathes that sweep round it and lick up and out."""
        f = s.foot; cx = f[0] if x is None else x; rx = rx or min(max(f[2] + 6, 29), s.half + 6); rd = rd or max(f[3] + 4, 21); g = np.random.RandomState(seed)
        for i in range(n):                                                   # from the front right round behind to the front left
            a = math.radians(-222 + 264 * i / (n - 1)) + g.uniform(-0.06, 0.06); w = (i / (n - 1) - 0.5) * 2; big = size * (0.78 + 0.5 * (1 - abs(abs(w) - 0.45)) * (0.75 + 0.5 * g.rand())); c, c2 = ((cols[0], cols[1]), (cols[2], cols[3]), (cols[1], cols[0]))[i % 3]; tang = np.array([-math.sin(a), math.cos(a)])
            for t, up, out, r in ((0, 0.5, 0, 7.6), (6.8, 0.42, 0.6, 5.7), (-6.6, 0.42, 0.4, 5.4), (1.6, 1.25, -1.0, 6.0), (-3.8, 1.35, -0.6, 4.4), (4.4, 1.75, -1.6, 4.0), (0.6, 2.5, -2.2, 3.0)):
                r *= big * (1 + 0.12 * g.uniform(-1, 1)); q = np.array([cx + (rx + out) * math.cos(a), f[1] + (rd + out) * math.sin(a)]) + tang * t * big; s.puff(q[0], y + 7.6 * big * up * 0.8, q[1], r, c if up < 1.3 or g.rand() < 0.6 else c2, 0.86)
        for sd, a0, a1, h, r, c, o in ((1, 48, -52, 26, 3.4, cols[2], 9), (-1, 44, -58, 31, 3.8, cols[0], 10), (1, 70, 0, 9, 2.6, cols[1], 9), (-1, 74, 4, 8, 2.2, lit, 9), (1, 52, -34, 36, 1.8, lit, 11)):     # the swathes
            A = np.radians(np.linspace(a0, a1, 6)); k = np.linspace(0, 1, 6); s.rod([(cx + sd * (rx + o - 2 * q * q) * math.cos(a), y + 1.8 + h * q ** 2.0, f[1] + (rd + o) * math.sin(a)) for a, q in zip(A, k)], [0.3, r * 0.7, r, r * 0.95, r * 0.6, 0.2], c, None, c == lit, 12, "cloth")

    def crystal(s, x, y, d, u, v, e, r, c, c2=None, bone=None, waist=0.52, glow=False, sides=6, turn=0.0):  # a faceted spike from its root to its point, its upper half another colour if asked
        d = s.hit(x, y)[0] - 1.5 if d is None else d; e = d if e is None else e; a, z = s.at(x, y, d), s.at(u, v, e); D = unit(*(z - a)); w = unit(*np.cross(D, N if abs(D @ N) < 0.9 else UP)); q = np.cross(D, w); G = [turn + 2 * math.pi * i / sides for i in range(sides)]; bone = bone or s._bone((x, y), None)
        ring = lambda t, k: [a + (z - a) * t + (w * math.cos(g) + q * math.sin(g)) * r * k * s.u for g in G]; m = 0.30
        if c2: s.add(hull(ring(0, 0.72) + ring(m, 0.94), merge=4), c, bone, glow); s.add(hull(ring(m, 0.94) + ring(max(waist, m + 0.08), 1.0) + [z], merge=4), c2, bone, glow)
        else: s.add(hull(ring(0, 0.72) + ring(waist, 1.0) + [z], merge=4), c, bone, glow)

    def flame(s, x, y, d, u, v, e, r, c="#FF7A22", c2="#FFD84A", bone=None, bend=0.25, glow=True):         # a tongue of fire with its heart
        bone = bone or s._bone((x, y), None); d = s.hit(x, y)[0] - 1.5 if d is None else d; e = d if e is None else e; L = math.hypot(u - x, v - y); nx, ny = -(v - y) / L, (u - x) / L; mid = lambda t, b: (x + (u - x) * t + nx * L * b, y + (v - y) * t + ny * L * b, d + (e - d) * t)
        s.rod([(x, y, d), mid(0.3, bend * 0.8), mid(0.65, -bend * 0.4), (u, v, e)], [r * 0.7, r, r * 0.62, 0.2], c, bone, glow)
        if c2: s.rod([(x, y, d + r * 0.5), mid(0.25, bend * 0.7)[:2] + (d + r * 0.62,), mid(0.55, -bend * 0.1)[:2] + (d + r * 0.4,)], [r * 0.4, r * 0.55, 0.2], c2, bone, glow)

    def emblem(s, x, y, r, c=CYAN, core="#FFFFFF", star=None, lean=0.5, lift=0.9, bone=None):              # the Key Stone's mark: a disc in a ring with a four-pointed star
        d, n, b = s.hit(x, y); bone = bone or b; n = unit(*(n * (1 - lean) + N * lean)); p = s.at(x, y, d) + n * lift * s.u; R = r * s.u; a = unit(*np.cross(UP, n)); z = np.cross(n, a)
        s.add(lathe(p, n, [(0, -0.35 * R), (0.92 * R, -0.35 * R), (0.92 * R, 0.02 * R), (0.8 * R, 0.08 * R), (0, 0.08 * R)], seg=30), core, bone, True); T = np.linspace(0, 2 * math.pi, 33)
        s.add(tube([p + (a * math.cos(t) + z * math.sin(t)) * R for t in T], [0.13 * R] * 33, seg=10, per=1), c, bone, True); O = [(math.cos(i * math.pi / 4) * R * (1.34 if i % 2 == 0 else 0.34), math.sin(i * math.pi / 4) * R * (1.34 if i % 2 == 0 else 0.34)) for i in range(8)]
        s.add(slab(O, p + n * 0.13 * R, a, z, 0.12 * R), star or c, bone, True)

    def orb(s, x, y, d, r, c="#5ACAFA", core="#E6FAFF", ring="#9AF2FA", bone=None):                         # a sphere of energy with a bright heart and rings of light
        p, R = s.at(x, y, d), r * s.u; bone = bone or "body"; s.add(ell(p, (R,) * 3, sub=4), c, bone, True); s.add(ell(p + N * R * 0.62, (R * 0.42,) * 3, sub=3), core, bone, True); T = np.linspace(0, 2 * math.pi, 41)
        for q, k in ((unit(*(N * 0.5 + UP)), 1.05), (unit(*(E - N * 0.3 + UP * 0.4)), 1.08)): a = unit(*np.cross(q, N)); z = np.cross(q, a); s.add(tube([p + (a * math.cos(t) + z * math.sin(t)) * R * k for t in T], [0.05 * R] * 41, seg=8, per=1), ring, bone, True)

    def bolt(s, P, r=0.8, c=CYAN, bone=None):                                                               # lightning through points
        for a, z in zip(P[:-1], P[1:]): s.add(tube([s.at(*a), (s.at(*a) + s.at(*z)) / 2, s.at(*z)], [r * s.u, r * 1.1 * s.u, r * 0.8 * s.u], seg=6, per=1), c, bone or "root", True)

    def hoop(s, x, y, d, rx, rd, r, c, bone=None, tilt=0.0, glow=True, seg=10):                             # a level ring about it
        T = np.linspace(0, 2 * math.pi, 49); s.add(tube([s.at(x + rx * math.cos(t), y + tilt * math.cos(t), d + rd * math.sin(t)) for t in T], [r * s.u] * 49, seg=seg, per=1), c, bone or "body", glow)

    def barrel(s, a, z, r, c, bore="#D8FCFF", bone=None, glow=False, rim=None, seg=8, rings=()):                              # an open barrel from a to z
        p, q = s.at(*a), s.at(*z); L = np.linalg.norm(q - p); R = r * s.u; o = unit(*(q - p)); bone = bone or "body"; s.add(lathe(p, o, [(0, 0), (0.86 * R, 0), (0.92 * R, L), (R, L * 1.02), (0.8 * R, L * 1.02), (0.74 * R, L * 0.8), (0, L * 0.8)], seg=seg), c, bone, glow); s.add(lathe(p, o, [(0, L * 0.801), (0.73 * R, L * 0.801), (0.73 * R, L * 0.82), (0, L * 0.82)], seg=16), bore, bone, True)
        for i, (k, col) in enumerate(rings): s.add(lathe(p, o, [(0, L * 0.82), (k * R, L * 0.82), (k * R, L * (0.84 + 0.012 * i)), (0, L * (0.84 + 0.012 * i))], seg=28), col, bone, True)
        if rim: s.add(lathe(p, o, [(0, -0.02 * L), (1.12 * R, -0.02 * L), (1.12 * R, 0.16 * L), (0, 0.16 * L)], seg=20), rim, bone, surface="metal")

    def star(s, x, y, d, r, c, n=4, inner=0.34, thick=3.0, turn=0.0, glow=True, bone=None):                  # a flat star facing the viewer
        O = [(math.cos(turn + i * math.pi / n) * r * s.u * (1 if i % 2 == 0 else inner), math.sin(turn + i * math.pi / n) * r * s.u * (1 if i % 2 == 0 else inner)) for i in range(2 * n)]; s.add(slab(O, s.at(x, y, d), E, UP, thick * s.u), c, bone or "body", glow)

    def band(s, L, w, c, bone=None, thick=0.5, seg=8):                                                        # a flat sash through points, standing on its edge
        W = np.array(L, float); W = np.vstack([2 * W[0] - W[1], W, 2 * W[-1] - W[-2]]); O = []
        for i in range(len(L) - 1): a, p, q, e = W[i:i + 4]; O += [0.5 * (2 * p + (q - a) * t + (2 * a - 5 * p + 4 * q - e) * t * t + (3 * p - a - 3 * q + e) * t ** 3) for t in np.linspace(0, 1, seg + 1)[:-1]]
        P = np.array([s.at(*o) for o in O + [W[-2]]]); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; B = UP - T * (T @ UP)[:, None]; B /= np.linalg.norm(B, axis=1)[:, None]; C = np.cross(T, B); K = len(P); V = []
        for i in range(K): h = w * s.u * min(1, 0.25 + 5 * i / K, 0.12 + 5 * (K - 1 - i) / K); V += [P[i] + B[i] * h * a + C[i] * thick * s.u * b for a, b in ((1, 0.4), (1, -0.4), (0, -1), (-1, -0.4), (-1, 0.4), (0, 1))]
        F = [[6 * i + j, 6 * i + (j + 1) % 6, 6 * i + 6 + (j + 1) % 6, 6 * i + 6 + j] for i in range(K - 1) for j in range(6)] + [[5, 4, 3, 2, 1, 0], [6 * (K - 1) + j for j in range(6)]]; s.add((np.array(V), F), c, bone or "body", surface="cloth")

    def line(s, P, r, c, bone=None, lift=0.4, glow=True, back=False):                                                    # a stroke drawn on its surface through points of the picture
        L = [p for a, z in zip(P[:-1], P[1:]) for p in ((a[0] + (z[0] - a[0]) * t, a[1] + (z[1] - a[1]) * t) for t in np.linspace(0, 1, 5)[:-1])] + [P[-1]]; H = [s.hit(p[0], p[1], back) for p in L]; lift = -lift if back else lift; s.add(tube([s.at(p[0], p[1], h[0] + lift) for p, h in zip(L, H)], [r * s.u * (0.5 if i in (0, len(L) - 1) else 1) for i in range(len(L))], seg=6, per=1), c, bone or H[len(H) // 2][2], glow)

    def ring(s, x, y, d, r, w, c, bone=None, glow=True):                                                     # a ring that faces the viewer
        T = np.linspace(0, 2 * math.pi, 41); s.add(tube([s.at(x + r * math.cos(t), y + r * math.sin(t), d) for t in T], [w * s.u] * 41, seg=8, per=1), c, bone or "body", glow)

    def beads(s, x, y, d, rx, rd, n, r, cols, tilt=0.0, bone=None, glow=False, a0=0.0, a1=360.0):             # beads on a ring round it
        for i in range(n): t = math.radians(a0 + (a1 - a0) * i / (n if a1 - a0 == 360 else n - 1)); s.add(ell(s.at(x + rx * math.cos(t), y + tilt * math.cos(t), d + rd * math.sin(t)), (r * s.u * (1 + 0.25 * (i % 2)),) * 3, sub=2), cols[i % len(cols)], bone or "body", glow)

    def rock(s, x, y, d, r, c, bone=None, seed=0):
        g = np.random.RandomState(seed + 5); V = g.normal(size=(12, 3)); V /= np.linalg.norm(V, axis=1)[:, None]; s.add(hull(list(s.at(x, y, d) + V * (r * s.u * np.array([1.1, 1.1, 0.8]))), merge=6), c, bone or "body")

    def petals(s, x, y, d, r0, r1, n, w, c, c2=None, a0=0.0, a1=360.0, lean=0.0, bone=None, sides=4, waist=0.55):  # crystals fanned round a point, facing the viewer
        for i in range(n): t = math.radians(a0 + (a1 - a0) * i / (n if a1 - a0 == 360 else n - 1)); s.crystal(x + r0 * math.cos(t), y + r0 * math.sin(t), d, x + r1 * math.cos(t), y + r1 * math.sin(t), None if d is None else d + lean, w, c, c2, bone or "body", waist, sides=sides)

    def parts(s, *names): return [p for p in s.k.parts if any(p["name"].startswith(n) for n in names)]

    def colour(s, c, *names, surface=None, glow=False):                                                     # some of the Mega's own parts in another colour
        got = s.parts(*names); assert got, names
        for p in got:
            p["color"] = srgb(c)
            if surface: p["surface"] = surface
            if glow and not p["fuse"]: p["glow"] = c


def grow(mega, lay):
    """Runs the Mega's script (its name in sculpts/, without .py) with the form's own additions: lay(m) is given a Max."""
    sculptkit.share_siblings(); build = Kit.build; done = []
    def first(self, *a, **kw):
        if not done: done.append(1); lay(Max(self))
        return build(self, *a, **kw)
    Kit.build = first; here = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sculpts"); sys.path.insert(0, here); runpy.run_path(os.path.join(here, mega + ".py"), run_name="__main__")
