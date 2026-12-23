# Siegephant (No. 2232 of our own, grown from Donphan) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/siegephant.py -- <the export's Siegephant.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/johto/2232-Siegephant.jpg): Donphan grown into a war elephant: the hide
# gone from pale blue to a warm grey brown, the tyre's tread drawn up off the back and left as dark bands down a trunk
# that reaches the ground before it, the ears broad and rimmed in steel, a crown of battlements over its brow, plates of
# steel and of rusty brown riveted on shoulder, flank, hip and shin, a mantle of rock over the back, and out of the rock
# a keep with a turret on each flank. The tusks carry a steel cuff and the tail a mace.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, hull, slab, sheet, lathe, srgb, inside, unit, spline, frames, outward, sibling, args

Bird = sibling("glacirune").Bird
cutout = sibling("totemsight").cutout
steady, lay_eyes = sibling("tripluma").steady, sibling("pincerex").lay_eyes
lick = sibling("kirinine").lick

HIDE, HIDE2 = "#8F8376", "#766B5F"
STEEL, STEEL2, STEEL3 = "#8496A1", "#A0AFB8", "#65747E"
KEEP, KEEP2, TREAD, TREAD2 = "#5E6B73", "#75848D", "#444C53", "#555F67"
RUST, RUST2, ROCK = "#7A6148", "#634E3A", "#6C5843"
IVORY, NAIL, INK = "#D6CBB2", "#A6A29A", "#1D1A19"

HC, HR = np.array([0, -0.262, 0.402]), np.array([0.102, 0.102, 0.118])                 # the head


# ---- places on the hide, found by a ray, for plates to be cut to ---------------------------------------------------------------
class Hide:
    def __init__(self, tree):
        self.tree = tree

    def cast(self, o, d, h, tries=0.0):
        q = self.tree.ray_cast(Vector(o), Vector(d))
        return (np.array(q[0]) if q[0] is not None else o + d * (0.5 - 0.16)) - d * h

    def of(self, ray):
        return lambda u, v, l: np.array([self.cast(*ray(a, c), h) for a, c, h in zip(np.ravel(u), np.ravel(v), np.ravel(l))])

    def back(self):                                                                         # u round from the spine, v along it
        def ray(u, v):
            a = u / 0.17; d = np.array([math.sin(a), 0, math.cos(a)])
            return np.array([0, v, 0.33]) + d * 0.5, -d
        return self.of(ray)

    def side(self):
        return self.of(lambda y, z: (np.array([0.5, y, z]), np.array([-1.0, 0, 0])))

    def front(self, s=-1):
        return self.of(lambda x, z: (np.array([x, 0.6 * s, z]), np.array([0, -1.0 * s, 0])))


def rivets(b, name, at, pts, lift, bone, r=0.0068, colour=STEEL2, mirror=False):
    p = at(np.array([q[0] for q in pts]), np.array([q[1] for q in pts]), np.full(len(pts), lift))
    for i, q in enumerate(p):
        b.add(f"{name}rivet{i}", ell(q, (r, r, r), sub=1), colour, bone, fuse=False, mirror=mirror, surface="metal")


def plated(b, name, at, O, lift, colour, bone, mirror=True, rim=None, studs=None, fine=0.024):
    """A riveted plate, with a darker one a little larger under it for its edge."""
    c = np.mean(O, axis=0)
    if rim:
        b.add(name + "rim", cutout(at, [tuple(c + (np.array(p) - c) * 1.13) for p in O], lift - 0.0045, 0.014, fine), rim, bone, fuse=False, mirror=mirror, surface="metal")
    b.add(name, cutout(at, O, lift, 0.014, fine), colour, bone, fuse=False, mirror=mirror, surface="metal")
    pts = [tuple(c + (np.array(p) - c) * 0.8) for p in O] if studs is None else studs
    if pts:
        rivets(b, name, at, pts, lift + 0.001, bone, mirror=mirror)


def add_body(b):
    b.add("barrel", ell((0, 0.03, 0.335), (0.158, 0.225, 0.182)), HIDE, "body")
    b.add("hump", ell((0, -0.1, 0.4), (0.128, 0.13, 0.15)), HIDE, "body")
    b.add("rump", ell((0, 0.14, 0.34), (0.15, 0.115, 0.17)), HIDE, "body")
    b.add("chest", ell((0, -0.17, 0.275), (0.12, 0.085, 0.105)), HIDE, "body")
    for nm, y, bone in (("fore", -0.128, "leg{s}"), ("hind", 0.158, "hind{s}")):
        b.add(nm + "top", ell((0.105, y, 0.25), (0.073, 0.088, 0.12)), HIDE, bone, mirror=True)
        b.add(nm, tube([(0.112, y, 0.24), (0.116, y - 0.006, 0.14), (0.116, y, 0.08)], [0.072, 0.064, 0.066]), HIDE, bone, mirror=True)
        b.add(nm + "foot", lathe((0.116, y - 0.004, 0.0), (0, 0, 1), [(0, 0.0), (0.066, 0.0), (0.076, 0.01), (0.075, 0.035), (0.064, 0.07), (0, 0.08)], seg=28), HIDE, bone, mirror=True)
        for i, a in enumerate((-62, -22, 18, 58)):
            q = math.radians(a)
            b.add(f"{nm}nail{i}", ell((0.116 + 0.068 * math.sin(q), y - 0.004 - 0.068 * math.cos(q), 0.0225), (0.0195, 0.0165, 0.0215), rot=(0, 0, a), sub=2), NAIL, bone, fuse=False, mirror=True, surface="shell")


TRUNK = [(0, -0.31, 0.43), (0, -0.352, 0.385), (0, -0.378, 0.3), (0, -0.385, 0.21), (-0.004, -0.4, 0.145), (-0.01, -0.438, 0.103), (-0.014, -0.475, 0.1)]
TRAD = [0.049, 0.055, 0.053, 0.047, 0.04, 0.0345, 0.036]


def add_head(b):
    b.add("head", ell(HC, HR), HIDE, "head")
    b.add("neck", ell((0, -0.2, 0.4), (0.105, 0.1, 0.115)), HIDE, "head")
    b.add("cheek", ell(HC + (0.06, -0.035, -0.06), (0.05, 0.062, 0.06)), HIDE, "head", mirror=True)
    b.add("tuskroot", ell((0.068, -0.325, 0.322), (0.038, 0.04, 0.044)), HIDE, "head", mirror=True)
    b.add("jaw", ell((0, -0.29, 0.3), (0.06, 0.055, 0.042)), HIDE, "head")
    b.add("trunk", tube(TRUNK, TRAD, seg=18), HIDE, "head")
    e = np.array(TRUNK[-1]); d = unit(-0.05, -1, -0.12)
    b.add("snout", lathe(e, d, [(0, 0.0), (0.035, 0.0), (0.043, 0.018), (0.043, 0.026), (0.0, 0.026)], seg=20), HIDE2, "head", fuse=False)
    for s in (1, -1):
        b.add(f"nostril{s}", ell(e + d * 0.026 + np.array([0.0165 * s, 0, 0.001]), (0.0105, 0.005, 0.0165), rot=(0, 14 * s, 0), sub=2), INK, "head", fuse=False)
    # the tread: dark bands over the trunk's outer face, each over the one below it
    P = spline(TRUNK, n=120); T, A, B = frames(P)
    f = np.linspace(0, 1, 120); R = np.interp(f, np.linspace(0, 1, 7), TRAD)
    n = 10
    for i in range(n):
        lo, hi = 0.105 + 0.085 * i, 0.105 + 0.085 * (i + 1) + 0.012
        def at(u, v, lo=lo, hi=hi):
            j = np.clip((lo + (hi - lo) * v) * 119, 0, 119).astype(int)
            out_ = np.cross(T[j], np.array([1.0, 0, 0])); out_ /= np.linalg.norm(out_, axis=-1, keepdims=True)
            out_ = np.where(out_[..., 1:2] * 1.0 - out_[..., 2:3] * 0.6 > 0, -out_, out_)
            x = np.cross(out_, T[j]); a = np.radians((82 + 22 * min(lo / 0.3, 1)) * (2 * u - 1))
            r = R[j] + 0.0035 + 0.0085 * v
            return P[j] + (out_ * np.cos(a)[..., None] + x * np.sin(a)[..., None]) * r[..., None]
        b.add(f"tread{i}", outward(sheet(at, 23, 5, 0.011)), (TREAD, TREAD2)[i % 2], "head", fuse=False, surface="metal")
        for s in (0.12, 0.88):
            p = at(np.array([[s]]), np.array([[0.62]]))[0, 0]; q = P[int(round((lo + (hi - lo) * 0.62) * 119))]
            b.add(f"treadrivet{i}{s}", ell(p + unit(*(p - q)) * 0.005, (0.0062,) * 3, sub=1), STEEL2, "head", fuse=False, surface="metal")
    # the tusks: down and out of the cheeks and forward, a steel cuff on each before its point
    TP = [(0.07, -0.34, 0.325), (0.094, -0.372, 0.258), (0.124, -0.418, 0.21), (0.146, -0.468, 0.205), (0.152, -0.505, 0.232)]
    b.add("tusk", outward(tube(TP, [0.029, 0.0275, 0.024, 0.0175, 0.0015], seg=14, per=6)), IVORY, "head", fuse=False, mirror=True, surface="shell")
    L = spline(TP, n=41); c, t = L[23], unit(*(L[25] - L[21]))
    b.add("tuskcuff", lathe(c - t * 0.018, t, [(0, 0), (0.03, 0.0), (0.0325, 0.004), (0.031, 0.036), (0.027, 0.039), (0, 0.039)], seg=20), STEEL, "head", fuse=False, mirror=True, surface="metal")


def add_ears(b):
    O = np.array([0.098, -0.225, 0.415]); ex, ez = unit(0.86, 0.5, -0.02), unit(0.0, 0.03, 1.0)
    out = [(-0.02, 0.06), (0.012, 0.115), (0.062, 0.146), (0.118, 0.14), (0.158, 0.1), (0.168, 0.045), (0.15, -0.015), (0.112, -0.076), (0.066, -0.128), (0.036, -0.134), (0.012, -0.09), (-0.01, -0.03)]
    c = np.array([0.075, 0.015])
    b.add("ear", slab(out, O, ex, ez, 0.024), STEEL, "ear{s}", fuse=False, mirror=True, surface="metal")
    small = [tuple(c + (np.array(p) - c) * 0.83) for p in out]
    b.add("earhide", slab(small, O, ex, ez, 0.034), HIDE2, "ear{s}", fuse=False, mirror=True)
    b.add("earback", ell(O + ex * 0.012, (0.04, 0.03, 0.07)), HIDE, "head", mirror=True)


def add_helm(b):
    """The brow plate, coming down to the trunk between the eyes and behind them to the cheek, and the crown on it."""
    def skull(u, v, l):
        a = np.asarray(u, float) / 0.105; q = np.sqrt(np.clip(1 - ((np.asarray(v, float) - HC[2]) / HR[2]) ** 2, 0.12, 1))
        n = np.stack([np.sin(a), -np.cos(a), np.zeros_like(a)], -1)
        return HC * (1, 1, 0) + n * (HR[:2].mean() * q + l)[..., None] + np.array([0, 0, 1.0]) * np.asarray(v, float)[..., None]
    half = [(0.0, 0.482), (0.19, 0.482), (0.202, 0.42), (0.192, 0.345), (0.165, 0.318), (0.142, 0.332), (0.152, 0.372), (0.155, 0.43), (0.128, 0.448), (0.092, 0.442), (0.05, 0.424), (0.02, 0.408), (0.0, 0.404)]
    b.add("helm", cutout(skull, half + [(-u, v) for u, v in half[-2:0:-1]], 0.0125, 0.02, 0.022), STEEL, "head", fuse=False, surface="metal")
    rivets(b, "helm", skull, [(0.0, 0.428), (0.05, 0.446), (-0.05, 0.446), (0.1, 0.462), (-0.1, 0.462), (0.168, 0.445), (-0.168, 0.445), (0.17, 0.348), (-0.17, 0.348)], 0.0135, "head")
    def crown(u, v, l):
        a = np.asarray(u, float) / 0.105; r = 0.098 + 0.10 * (np.asarray(v, float) - 0.47) + l
        return HC * (1, 1, 0) + np.stack([np.sin(a) * r, -np.cos(a) * r, np.asarray(v, float)], -1)
    O = [(-0.21, 0.464), (0.21, 0.464), (0.21, 0.535)]
    x = 0.21
    for i in range(6):                                                                    # its teeth, narrow at their tops
        w = 0.042
        O += [(x - 0.006, 0.535 + 0.0), (x - 0.01, 0.552), (x - w + 0.012, 0.552), (x - w, 0.512)]
        x -= 0.0756
        if i < 5:
            O += [(x, 0.512)]
    O = [p for i, p in enumerate(O) if i == 0 or np.hypot(p[0] - O[i - 1][0], p[1] - O[i - 1][1]) > 1e-4]
    b.add("crown", cutout(crown, O, 0.012, 0.022, 0.024), STEEL2, "head", fuse=False, surface="metal")
    b.add("crownband", outward(sheet(lambda u, v: crown(-0.212 + 0.424 * u, 0.47 + 0.022 * v, 0.014), 41, 3, 0.008)), STEEL3, "head", fuse=False, surface="metal")


def box(c, hx, hy, z0, z1, flare=1.0):
    return hull([np.array(c) + (sx * hx * g, sy * hy * g, z) for sx in (1, -1) for sy in (1, -1) for z, g in ((z0, 1.0), (z1, flare))], merge=1)


def keep(b, name, c, hx, hy, z0, z1, mirror=False, teeth=3, rows=True):
    """A tower: its wall, a parapet that stands out over it, a dark floor inside, and merlons round the parapet."""
    st = dict(fuse=False, mirror=mirror, surface="metal"); c = np.array(c, float)
    b.add(name, box(c, hx, hy, z0, z1 - 0.034, 0.97), KEEP, "body", **st)
    px, py = hx * 1.1, hy * 1.1
    b.add(name + "sill", box(c, px * 0.985, py * 0.985, z1 - 0.044, z1 - 0.036), STEEL3, "body", **st)
    for nm, dx, dy, ex, ey in (("e", px - 0.007, 0, 0.007, py), ("w", 0.007 - px, 0, 0.007, py), ("n", 0, py - 0.007, px, 0.007), ("s", 0, 0.007 - py, px, 0.007)):
        b.add(name + "para" + nm, box(c + (dx, dy, 0), ex, ey, z1 - 0.036, z1 - 0.008), KEEP2, "body", **st)
    b.add(name + "floor", box(c, px - 0.01, py - 0.01, z1 - 0.036, z1 - 0.024), "#343B40", "body", **st)
    done = set()
    for along, across, axis in ((px, py, 0), (py, px, 1)):
        for i in range(teeth):
            t = -1 + 2 * i / (teeth - 1); w = along * (0.17 if teeth > 2 else 0.28)
            for s in (1, -1):
                o = [t * (along - w), s * (across - 0.007)]; e = [w, 0.0072]
                if axis:
                    o, e = o[::-1], e[::-1]
                b.add(f"{name}tooth{axis}{i}{s}", box(c + (o[0], o[1], 0), e[0], e[1], z1 - 0.012, z1 + 0.022), KEEP2, "body", **st)
    if rows:
        for s in (1, -1):
            for i in range(3):
                t = (-0.72, 0.0, 0.72)[i]
                for q in ((px * t, s * py), (s * px, py * t)):
                    b.add(f"{name}rv{s}{i}{q[0]:.3f}", ell(c + (q[0], q[1], z1 - 0.023), (0.0062,) * 3, sub=1), STEEL2, "body", **st)


def add_back(b, hide):
    back, side = hide.back(), hide.side()
    st = dict(fuse=False, surface="shell")
    # the steel hoop over the hump, then the rock mantle, its edge ragged, a seam of steel under it
    def hoop(u, v):
        U = -0.19 + 0.38 * u; W = -0.196 + 0.036 * v
        return back(U, W + 0.12 * (np.ravel(U).reshape(U.shape) / 0.19) ** 2, np.full(U.size, 0.012)).reshape(U.shape + (3,))
    b.add("hoop", outward(sheet(hoop, 29, 4, 0.016)), STEEL2, "body", fuse=False, surface="metal")
    half = [(0.0, -0.168), (0.05, -0.16), (0.09, -0.142), (0.13, -0.11), (0.168, -0.09), (0.2, -0.05), (0.232, -0.028), (0.24, 0.03), (0.226, 0.085), (0.232, 0.12), (0.2, 0.165), (0.15, 0.18), (0.13, 0.215), (0.07, 0.205), (0.0, 0.222)]
    b.add("mantle", cutout(back, half + [(-u, v) for u, v in half[-2:0:-1]], 0.024, 0.032, 0.03), ROCK, "body", **st)
    for s in (1, -1):
        rivets(b, f"mantle{s}", back, [(s * u, v) for u, v in ((0.05, -0.145), (0.125, -0.092), (0.19, -0.038), (0.222, 0.03), (0.208, 0.105), (0.14, 0.165))], 0.025, "body", colour=STEEL)
    # rocks heaped about the towers' feet
    rs = np.random.RandomState(2232)
    for i, (u, v, r) in enumerate(((0.165, -0.05, 0.036), (0.2, 0.0, 0.042), (0.205, 0.055, 0.04), (0.18, 0.108, 0.04), (0.12, 0.15, 0.036), (0.05, 0.17, 0.034), (0.11, -0.098, 0.034), (0.045, -0.115, 0.034))):
        for s in (1, -1):
            c = back([s * u], [v], [0.014])[0]; n = unit(*(c - (0, v, 0.33))) + np.array([0, 0, 0.8]); n = unit(*n)
            pts = [c + unit(*rs.normal(size=3)) * r * rs.uniform(0.75, 1.0) for _ in range(10)] + [c + n * r * rs.uniform(1.2, 1.7)]
            b.add(f"rock{i}{s}", hull(pts, merge=8), (RUST, ROCK, RUST2)[(i + (s > 0)) % 3], "body", **st)
    keep(b, "keep", (0, 0.03, 0), 0.093, 0.088, 0.47, 0.686, teeth=4)
    keep(b, "turret", (0.137, 0.045, 0), 0.036, 0.056, 0.42, 0.578, mirror=True, teeth=3, rows=False)
    # shoulder, flank and hip
    U = [(-0.214, 0.33), (-0.145, 0.414), (-0.076, 0.356), (-0.074, 0.284), (-0.122, 0.256), (-0.164, 0.292), (-0.21, 0.288)]
    W = [(-0.206, 0.292), (-0.164, 0.294), (-0.122, 0.26), (-0.074, 0.286), (-0.08, 0.236), (-0.142, 0.19), (-0.2, 0.228)]
    plated(b, "epaul2", side, W, 0.013, RUST2, "leg{s}", rim=STEEL3, studs=[(-0.142, 0.21), (-0.19, 0.245), (-0.092, 0.25)])
    plated(b, "epaul1", side, U, 0.02, RUST, "leg{s}", rim=STEEL3, studs=[(-0.196, 0.306), (-0.145, 0.392), (-0.092, 0.35), (-0.09, 0.294), (-0.125, 0.276)])
    plated(b, "strap", side, [(-0.022, 0.31), (0.044, 0.31), (0.041, 0.2), (-0.025, 0.2)], 0.008, RUST2, "body", studs=[(0.0, 0.262), (0.024, 0.262), (0.0, 0.22), (0.024, 0.22)])
    plated(b, "flank", side, [(-0.054, 0.4), (0.088, 0.4), (0.088, 0.33), (0.06, 0.274), (-0.024, 0.274), (-0.054, 0.33)], 0.018, STEEL, "body", rim=STEEL3)
    plated(b, "flankfore", side, [(-0.102, 0.445), (-0.06, 0.41), (-0.06, 0.335), (-0.084, 0.35)], 0.012, STEEL2, "body", studs=[])
    plated(b, "hip", side, [(0.106, 0.4), (0.19, 0.44), (0.226, 0.39), (0.18, 0.318), (0.12, 0.33)], 0.018, RUST, "body", rim=STEEL3)
    # the linked plates round the rump, and the breast's plate
    behind = hide.front(1)
    q = lambda a, r: (math.sin(math.radians(a)) * 0.137 * r, 0.335 + math.cos(math.radians(a)) * 0.15 * r)
    A = np.linspace(-82, 82, 13)
    b.add("arch", cutout(behind, [q(a, 1.09) for a in A] + [q(a, 0.9) for a in A[::-1]], 0.014, 0.02, 0.024), STEEL2, "body", fuse=False, surface="metal")
    for i in range(12):                                                                    # hung from it, a chain of small plates that ends at the tail's foot
        a = (91 + 13.5 * (i // 2)) * (1 if i % 2 else -1); w = 6.2
        b.add(f"link{i}", cutout(behind, [q(a - w, 0.93), q(a - w * 1.05, 1.08), q(a + w * 1.05, 1.08), q(a + w, 0.93)], 0.012, 0.018, 0.03), (STEEL, STEEL3)[(i // 2) % 2], "body", fuse=False, surface="metal")
    plated(b, "breast", hide.front(), [(-0.06, 0.262), (0.06, 0.262), (0.078, 0.225), (0.05, 0.18), (-0.05, 0.18), (-0.078, 0.225)], 0.014, STEEL, "body", mirror=False, rim=STEEL3)


def add_greaves(b):
    for nm, y, bone in (("fore", -0.128, "leg{s}"), ("hind", 0.158, "hind{s}")):
        def shin(u, v, l, y=y):
            a = np.asarray(u, float) / 0.07 + 0.2; r = 0.0665 + l
            return np.stack([0.116 + np.sin(a) * r, y - 0.003 - np.cos(a) * r, np.asarray(v, float)], -1)
        plated(b, nm + "greave", shin, [(-0.066, 0.136), (0.066, 0.136), (0.072, 0.07), (0.064, 0.058), (-0.064, 0.058), (-0.072, 0.07)], 0.009, STEEL3, bone, studs=[(-0.052, 0.074), (0.052, 0.074)])
        plated(b, nm + "knee", shin, [(-0.034, 0.19), (0.034, 0.19), (0.057, 0.153), (0.034, 0.112), (-0.034, 0.112), (-0.057, 0.153)], 0.018, STEEL, bone)
        b.add(nm + "belt", lathe((0.116, y - 0.001, 0.086), (0, 0, 1), [(0, 0), (0.0665, 0.0), (0.0705, 0.003), (0.0705, 0.015), (0.0665, 0.018), (0, 0.018)], seg=28), RUST2, bone, fuse=False, mirror=True, surface="leather")


def add_tail(b):
    P = [(0, 0.235, 0.41), (0.012, 0.27, 0.35), (0.036, 0.3, 0.275), (0.068, 0.325, 0.215)]
    b.add("tail", outward(tube(P, [0.024, 0.0175, 0.0145, 0.0135], seg=12, per=5)), HIDE, "tail", fuse=False)
    o, d = np.array(P[-1]), unit(0.42, 0.3, -0.72)
    b.add("mace", lathe(o - d * 0.006, d, [(0, 0), (0.028, 0.0), (0.035, 0.006), (0.035, 0.05), (0.03, 0.055), (0, 0.055)], seg=20), STEEL2, "tail", fuse=False, surface="metal")
    b.add("macetip", lathe(o + d * 0.044, d, [(0, 0), (0.029, 0.0), (0, 0.054)], seg=8), STEEL3, "tail", fuse=False, surface="metal")


EYE = [(-1.0, -0.42), (-0.4, -0.04), (0.25, 0.34), (0.8, 0.62), (1.0, 0.35), (0.85, -0.4), (0.3, -0.85), (-0.35, -0.95), (-0.85, -0.8)]


def look(u, v):
    C = np.tile(srgb("#F1EEE6"), (len(u), 1)); r = np.hypot((u + 0.12) / 0.54, (v + 0.14) / 0.74)
    C[r < 1] = srgb("#4A5058"); C[r < 0.6] = srgb(INK)
    C[np.hypot((u + 0.28) / 0.13, (v - 0.04) / 0.17) < 1] = (1, 1, 1)
    return C


def siegephant(src, out):
    k = Kit(src, coat="skin"); b = Bird(k)
    add_body(b)
    hide = Hide(b.skin(0.0095))
    add_back(b, hide); add_greaves(b); add_tail(b)
    add_head(b); add_ears(b); add_helm(b)
    b.build(voxel=0.0085, smooth=5, band=0.006, wband=0.045)
    n = unit(0.66, -0.75, 0.02)
    E = [(steady(k, np.array([0.0875 * s, -0.326, 0.399]), n * (s, 1, 1), reach=0.0026), n * (s, 1, 1)) for s in (1, -1)]
    k.eye_states(lambda state: lay_eyes(k, state, E, (0.031, 0.0235), EYE, look, HIDE, INK, rimwide=1.2, shut=1.0, line=0.2, rings=24, segs=72))
    k.export(out)


if __name__ == "__main__":
    siegephant(*args())
