# Cerberhound (No. 2229 of our own, grown from Houndoom) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/cerberhound.py -- <the export's Cerberhound.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/johto/2229-Cerberhound.jpg): Houndoom grown into a mastiff with three
# heads: its own, higher, its jaw hanging open on fire under two ribbed ram's horns, and a smaller one out of each
# shoulder with two short horns and a flame at its lips; the orange gone from the coat, which is black over ash grey;
# the bone collar now a yoke over the shoulders with a pendant at the throat, bone half rings round each neck, four
# pairs of ribs over the back, a hook of bone on each shoulder, cuffs on the forelegs alone; the tail's arrowhead as long
# as its head.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, hull, lathe, srgb, inside, smoothstep, unit, spline, on_ell, outward, polygon, sibling, args

Bird = sibling("glacirune").Bird
cutout = sibling("totemsight").cutout
steady, lay_eyes = sibling("tripluma").steady, sibling("pincerex").lay_eyes
lick = sibling("kirinine").lick

COAT, ASH, ASH2 = "#32373C", "#68635F", "#4E4B4A"
BONE, BONE2, NOSE, INK = "#DDD5C2", "#B9AF9B", "#17181A", "#0F0D0E"
MAW, FLAME, HEART = "#5A1712", "#FF7420", "#FFD75A"
CAM = unit(0.52, -0.85, 0.17)


# ==== a hound's head, in units of its skull's radius, looking along -Y ========================================================
class Hound:
    def __init__(self, b, tag, bone, c, yaw, pitch, R, great=False):
        self.b, self.tag, self.bone, self.c, self.R, self.great = b, tag, bone, np.array(c, float), R, great
        a, p = math.radians(yaw), math.radians(-pitch)
        self.M = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]]) @ np.array([[1, 0, 0], [0, math.cos(p), -math.sin(p)], [0, math.sin(p), math.cos(p)]])
        self.skull = np.array([0.98, 1.06, 0.92])
        self.fused()
        self.mouth()
        self.horns()

    def at(self, p):
        return self.c + self.M @ (np.array(p, float) * self.R)

    def put(self, shape):
        return np.asarray(shape[0]) * self.R @ self.M.T + self.c, shape[1]

    def add(self, name, shape, colour, fuse=False, pair=False, bone=None, **kw):
        for s in ((1, -1) if pair else (1,)):
            V, F = shape
            V = np.asarray(V) * (s, 1, 1)
            piece = self.put((V, F))
            self.b.add(f"{name}{self.tag}{s if pair else ''}", piece if fuse else outward(piece), colour, (bone or self.bone).replace("{s}", "R" if s > 0 else "L"), fuse=fuse, **kw)

    def fused(self):
        g = self.great
        self.add("skull", ell((0, 0, 0), self.skull), COAT, fuse=True)
        self.add("cheek", ell((0.42, -0.35, -0.3), (0.5, 0.66, 0.5)), COAT, fuse=True, pair=True)
        self.add("snout", tube([(0, -0.6, -0.12), (0, -1.2, -0.2), (0, -1.78, -0.26)], [0.56, 0.45, 0.37], seg=18), ASH, fuse=True)
        self.add("lip", tube([(0.26, -0.7, -0.38), (0.24, -1.25, -0.42), (0.16, -1.72, -0.4)], [0.33, 0.27, 0.25], seg=12), ASH, fuse=True, pair=True)
        self.add("browf", tube([(0.17, -0.98, 0.3), (0.45, -0.88, 0.5), (0.78, -0.58, 0.62)], [0.13, 0.19, 0.14], seg=12), ASH2, fuse=True, pair=True)
        if g:
            self.add("jaw", tube([(0, -0.22, -0.74), (0, -0.76, -1.16), (0, -1.24, -1.46)], [0.46, 0.34, 0.27], seg=16), ASH, fuse=True)
        else:
            self.add("jaw", tube([(0, -0.35, -0.55), (0, -0.95, -0.66), (0, -1.5, -0.62)], [0.42, 0.32, 0.23], seg=16), ASH, fuse=True)
        def q(P):
            return (P - self.c) @ self.M / self.R
        near = lambda Q: (np.linalg.norm(Q * (1, 0.6, 1), axis=1) < 1.55)
        def ash(P):                                              # the muzzle, the cheeks under a line below the eye, the throat
            Q = q(P); line = np.interp(Q[:, 1], [-1.4, -1.0, -0.55, 0.1, 0.55], [0.6, 0.1, -0.24, -0.34, -1.1])
            return inside(Q[:, 2] - line, 0.05) * near(Q)
        self.b.paint(ash, ASH, on=[f"{n}{self.tag}" for n in ("skull", "cheek", "snout", "lip", "jaw")])
        self.add("nose", ell((0, -2.1, -0.06), (0.27, 0.2, 0.19), sub=3), NOSE, surface="shell")

    def mouth(self):
        if self.great:
            self.add("maw", ell((0, -0.95, -0.82), (0.4, 0.6, 0.36), rot=(24, 0, 0), sub=3), MAW, surface="skin")
            for i, (x, y, z, L) in enumerate(((0.3, -1.8, -0.52, 0.5), (0.38, -1.42, -0.6, 0.26), (0.1, -1.97, -0.5, 0.17))):
                self.add(f"fang{i}", lick([(x, y, z + 0.1), (x * 1.04, y - 0.02, z - L * 0.4), (x * 1.0, y + 0.03, z - L)], [0.1, 0.075, 0.008], (1, 0, 0), 0.9), BONE, pair=True, surface="shell")
            for i, (x, y, z, L) in enumerate(((0.22, -1.36, -1.3, 0.42), (0.33, -1.0, -1.1, 0.24))):
                self.add(f"tooth{i}", lick([(x, y, z - 0.12), (x * 1.04, y - 0.02, z + L * 0.4), (x * 1.0, y + 0.03, z + L)], [0.09, 0.07, 0.008], (1, 0, 0), 0.9), BONE, pair=True, surface="shell")
            # the fire in the throat, and what of it licks back along the cheeks
            for nm, gr, col in (("fire", 1.0, FLAME), ("heart", 0.62, HEART)):
                o = 0.05 * (nm == "heart")
                self.add(nm + "in", lick([(0, -0.7, -0.86), (0, -1.1, -0.98 + o), (0, -1.38, -0.98 + o), (0, -1.75, -0.72 + o)], [0.33 * gr, 0.34 * gr, 0.24 * gr, 0.02], (0, 0, 1), 0.9), col, glow=col)
                self.add(nm + "out", lick([(0.26 + o, -1.3, -0.98), (0.44 + o * 2, -1.12, -0.86), (0.6 + o * 2, -0.86, -0.62), (0.74 + o * 1.6, -0.66, -0.52), (0.84 + o, -0.62 - 0.25 * (1 - gr), -0.2 - 0.2 * (1 - gr))], [0.16 * gr, 0.27 * gr, 0.2 * gr, 0.12 * gr, 0.01], (1, -0.3, 0), 0.55), col, pair=True, glow=col)
        else:
            self.add("seam", tube([(0.03, -1.99, -0.55), (0.25, -1.84, -0.62), (0.41, -1.35, -0.62), (0.52, -0.85, -0.5), (0.58, -0.62, -0.32)], [0.035, 0.05, 0.05, 0.05, 0.02], seg=8, per=4), INK, pair=True)
            self.add("fang", lick([(0.31, -1.68, -0.52), (0.33, -1.7, -0.68), (0.3, -1.66, -0.88)], [0.095, 0.075, 0.008], (1, 0, 0), 0.9), BONE, pair=True, surface="shell")
            # a flame at the corner of its lips, on its outer side
            s = 1 if self.c[0] > 0 else -1
            for nm, gr, col in (("fire", 1.0, FLAME), ("heart", 0.58, HEART)):
                o = 0.07 * (nm == "heart")
                P = [(0.3 + o * 0.5, -1.72, -0.66), (0.62, -1.76 - o, -0.86 + o), (0.98, -1.72 - o, -0.76), (1.0, -1.7 - o, -0.46 - o), (1.24, -1.64, -0.16 - o * 4)]
                self.add(nm, lick([(s * x, y, z) for x, y, z in P], [0.1 * gr, 0.24 * gr, 0.23 * gr, 0.14 * gr, 0.01], (0.4 * s, -1, 0), 0.6), col, glow=col)

    def horns(self):
        if self.great:                                           # the ram's horns, ribbed, up and back and down beside the head
            L = spline([(0.4, 0.05, 0.62), (0.58, 0.16, 1.25), (0.98, 0.55, 1.72), (1.5, 1.08, 1.6), (1.82, 1.4, 1.02), (1.84, 1.36, 0.42), (1.72, 1.14, 0.05)], n=64)
            t = np.linspace(0, 1, 64); saw = (t * 11) % 1.0
            R = np.interp(t, [0, 0.3, 0.6, 0.85, 1], [0.34, 0.325, 0.26, 0.15, 0.02]) * (0.93 + 0.12 * saw)
            self.add("horn", tube(L, R, seg=14, per=1), BONE, pair=True, bone="head", surface="shell")
            self.add("ear", hull([(0.74, 0.1, 0.36), (0.72, 0.52, 0.2), (0.86, 0.2, 0.05), (0.62, 0.32, 0.5), (1.08, 0.12, 0.62), (1.24, 0.5, 0.5), (1.62, 0.55, 1.02)], merge=1), COAT, pair=True, bone="ear{s}")
            self.add("earin", hull([(0.86, 0.08, 0.36), (0.94, 0.14, 0.18), (1.1, 0.1, 0.55), (1.18, 0.24, 0.44), (1.5, 0.42, 0.88), (1.1, 0.3, 0.4)], merge=1), ASH, pair=True, bone="ear{s}")
        else:
            L = spline([(0.4, 0.0, 0.62), (0.62, 0.0, 1.05), (0.74, -0.04, 1.42), (0.6, -0.1, 1.82)], n=28)
            t = np.linspace(0, 1, 28); saw = (t * 4) % 1.0
            self.add("horn", tube(L, np.interp(t, [0, 0.5, 1], [0.3, 0.215, 0.02]) * (0.94 + 0.1 * saw), seg=12, per=1), BONE, pair=True, surface="shell")
            self.add("ear", hull([(0.72, 0.15, 0.36), (0.74, 0.5, 0.2), (0.84, 0.25, 0.05), (1.0, 0.62, 0.34), (1.22, 0.85, 0.36)], merge=1), COAT, pair=True)

    def eyes(self, state, half):
        k, E = self.b.k, []
        for s in (1, -1):
            de = unit(0.6 * s, -0.8, 0.12)
            p = self.at(on_ell((0, 0, 0), self.skull, de)[0] + np.array([0.0, 0, 0.1])); n = self.M @ unit(0.55 * s, -0.84, 0.06)
            E.append((steady(k, p, n, self.M[:, 2], reach=0.0024), n))
        lay_eyes(k, state, E, half, EYE, look, ASH2, INK, up=self.M[:, 2], rimwide=1.22, shut=1.0, line=0.2, rings=24, segs=72)


EYE = [(-1.0, -0.62), (-0.5, -0.16), (0.1, 0.3), (0.6, 0.66), (1.0, 0.86), (0.98, 0.2), (0.6, -0.5), (0.05, -0.88), (-0.55, -0.95)]


def look(u, v):
    r = np.hypot((u + 0.05) / 0.9, (v + 0.12) / 0.85)
    C = np.tile(srgb("#E8381A"), (len(u), 1))
    C[r < 0.78] = srgb("#FF6A1E")
    C[r < 0.42] = srgb("#FFD86A")
    return C


# ==== the body =====================================================================================================================
def add_body(b):
    b.add("chest", ell((0, -0.115, 0.375), (0.112, 0.118, 0.137)), COAT, "body")
    b.add("body", ell((0, 0.035, 0.385), (0.093, 0.175, 0.105)), COAT, "body")
    b.add("rump", ell((0, 0.155, 0.382), (0.096, 0.09, 0.1)), COAT, "body")
    b.add("withers", ell((0, -0.075, 0.44), (0.088, 0.1, 0.07)), COAT, "body")
    # legs: great shoulders and thighs, bent, the paws broad
    b.add("shoulder", ell((0.09, -0.112, 0.335), (0.054, 0.076, 0.112), rot=(8, 0, 0)), COAT, "leg{s}", mirror=True)
    b.add("foreleg", tube([(0.094, -0.108, 0.29), (0.1, -0.086, 0.2), (0.102, -0.102, 0.11), (0.102, -0.112, 0.055)], [0.053, 0.041, 0.035, 0.034]), COAT, "leg{s}", mirror=True)
    b.add("thigh", ell((0.083, 0.16, 0.31), (0.057, 0.092, 0.118), rot=(-14, 0, 0)), COAT, "hind{s}", mirror=True)
    b.add("hindleg", tube([(0.092, 0.135, 0.25), (0.098, 0.165, 0.19), (0.102, 0.215, 0.128), (0.102, 0.195, 0.055)], [0.058, 0.044, 0.032, 0.033]), COAT, "hind{s}", mirror=True)
    for nm, y, bone in (("f", -0.137, "leg{s}"), ("h", 0.17, "hind{s}")):
        b.add(f"paw{nm}", ell((0.103, y, 0.033), (0.045, 0.056, 0.034)), COAT, bone, mirror=True)
        for i, dx in enumerate((-0.033, -0.011, 0.011, 0.033)):
            t = np.array([0.104 + dx, y - 0.044 + 9 * dx * dx, 0.022])
            b.add(f"toe{nm}{i}", ell(t, (0.0145, 0.022, 0.0215)), COAT, bone, mirror=True)
            b.add(f"claw{nm}{i}", lick([t + (0, -0.01, 0.004), t + (dx * 0.1, -0.026, 0.001), t + (dx * 0.15, -0.036, -0.0175)], [0.0092, 0.0078, 0.0012], (1, 0, 0), 0.85), BONE, bone, fuse=False, mirror=True, surface="shell")
    for i, (z, L) in enumerate(((0.235, 0.05), (0.205, 0.04))):                   # the ragged fur behind the elbow
        b.add(f"elbow{i}", lick([(0.1, -0.06, z + 0.02), (0.102, -0.04, z), (0.103, -0.02, z - L * 0.6)], [0.018, 0.0145, 0.0015], (1, 0, 0), 0.7), COAT, "leg{s}", fuse=False, mirror=True)


def add_necks(b):
    b.add("neckA", tube([(0, -0.1, 0.42), (0, -0.142, 0.5), (0, -0.158, 0.575)], [0.088, 0.074, 0.066]), COAT, "head")
    for s, n in ((1, "B"), (-1, "C")):
        b.add("neck" + n, tube([(0.055 * s, -0.105, 0.41), (0.1 * s, -0.145, 0.455), (0.142 * s, -0.17, 0.505)], [0.066, 0.056, 0.049]), COAT, "body")
    # ash down each throat and over the chest to the belly
    front = lambda P, x0, y0, sl, w: inside(np.abs((P[:, 0] - x0) - sl * (P[:, 1] - y0)) - w, 0.004)
    b.paint(lambda P: front(P, 0, 0, 0, 0.043) * (P[:, 1] < -0.13), ASH, on=["neckA"])
    for s, n in ((1, "B"), (-1, "C")):
        b.paint(lambda P, s=s: inside((P[:, 0] * s - 0.142) * -0.55 + (P[:, 1] + 0.17) * 0.83 + 0.2 * (P[:, 2] - 0.5) + 0.024, 0.004) * (P[:, 0] * s > 0.055), ASH, on=["neck" + n])
    b.paint(lambda P: inside(np.hypot(P[:, 0] / 0.083, (P[:, 2] - 0.345) / 0.115) - 1, 0.05) * (P[:, 1] < -0.12), ASH, on=["chest"])
    b.paint(lambda P: inside(P[:, 2] - 0.31 + 0.1 * np.clip(P[:, 1], 0, 1), 0.004) * (np.abs(P[:, 0]) < 0.09) * (P[:, 1] > -0.13) * (P[:, 1] < 0.13), ASH, on=["body", "chest"])


def arc(b, name, c, axis, r, a0, a1, w, bone, front):
    """A half ring of bone round a neck, open at the throat, its ends drawn to points."""
    axis = unit(*axis); f = unit(*(np.array(front) - axis * (axis @ front))); x = np.cross(axis, f)
    A = np.radians(np.linspace(a0, a1, 15))
    P = [np.array(c) + (f * math.cos(a) + x * math.sin(a)) * r - axis * 0.018 * math.cos(a) for a in A]
    R = w * np.interp(np.linspace(0, 1, 15), [0, 0.22, 0.5, 0.78, 1], [0.12, 0.95, 0.85, 0.95, 0.12])
    b.add(name, outward(tube(P, R, seg=10, per=3)), BONE, bone, fuse=False, surface="shell")


def caster(tree, ray):
    """A surface for cutouts: ray(u, v) gives where a ray begins and which way it goes; it lands on the body."""
    def at(u, v, l):
        out = []
        for a, c, h in zip(np.ravel(u), np.ravel(v), np.ravel(l)):
            o, d = ray(a, c); q = tree.ray_cast(Vector(o), Vector(d))
            p = np.array(q[0]) if q[0] is not None else o + d * 0.3
            out.append(p - d * h)
        return np.array(out)
    return at


def add_bones(b, tree):
    st = dict(fuse=False, surface="shell")
    # over the back: u round from the spine (metres at 0.1 out), v along it
    AX = 0.375
    def ray(u, v):
        a = u / 0.1; d = np.array([math.sin(a), 0, math.cos(a)])
        return np.array([0, v, AX]) + d * 0.4, -d
    back = caster(tree, ray)
    half = [(0.0, -0.022), (0.045, -0.034), (0.08, -0.03), (0.108, -0.048), (0.12, -0.075), (0.112, -0.1), (0.128, -0.13), (0.14, -0.155), (0.118, -0.163), (0.09, -0.14), (0.0, -0.14)]
    b.add("yoke", cutout(back, half + [(-u, v) for u, v in half[-2:0:-1]], 0.013, 0.02, 0.022), BONE, "body", **st)
    for i, (y, reach, w) in enumerate(((0.022, 0.158, 0.0135), (0.072, 0.142, 0.0125), (0.12, 0.122, 0.0115), (0.164, 0.1, 0.0105))):
        U = np.linspace(-reach, reach, 17); q = np.abs(U) / reach
        P = back(U, y - 0.012 + 0.036 * q ** 1.6, np.full(17, 0.004))
        b.add(f"rib{i}", outward(tube(P, w * np.interp(q, [0, 0.3, 0.7, 1], [1.05, 1.0, 0.8, 0.08]), seg=10, per=2)), BONE, "body", **st)
        b.add(f"spine{i}", ell(back([0.0], [y - 0.014], [0.012])[0], (0.013, 0.017, 0.013), sub=3), BONE, "body", **st)
    # the collar over the chest: two arms falling to the throat, seen from the front, and the pendant
    chest = caster(tree, lambda u, v: (np.array([u, -0.5, v]), np.array([0, 1.0, 0])))
    for s in (1, -1):
        O = [(0.0, 0.374), (0.036, 0.39), (0.07, 0.436), (0.104, 0.44), (0.104, 0.4), (0.09, 0.352), (0.073, 0.332), (0.056, 0.362), (0.026, 0.346), (0.0, 0.336)]
        b.add(f"collar{s}", cutout(chest, [(s * x, z) for x, z in O], 0.016, 0.024, 0.018), BONE, "body", **st)
    p = chest([0.0], [0.35], [0.026])[0]
    ring = [(-0.021, 0.034), (0.021, 0.034), (0.028, 0.012), (0.0, -0.047), (-0.028, 0.012)]
    b.add("pendant", hull([p + (x, 0.012, z) for x, z in ring] + [p + (x * 0.6, -0.006, z * 0.62 + 0.002) for x, z in ring], merge=1), BONE, "body", **st)
    # the hook on each shoulder, round an oval, seen from the side
    flank = caster(tree, lambda u, v: (np.array([0.5, u, v]), np.array([-1.0, 0, 0])))
    A = np.radians(np.linspace(-205, 25, 15))
    P = [flank([-0.112 + 0.043 * math.cos(a)], [0.36 + 0.05 * math.sin(a)], [0.003])[0] for a in A]
    b.add("hook", outward(tube(P, 0.0125 * np.interp(np.linspace(0, 1, 15), [0, 0.3, 0.6, 1], [0.3, 1, 1, 0.25]), seg=10, per=2)), BONE, "leg{s}", mirror=True, **st)
    b.add("oval", cutout(flank, [(-0.112 + 0.0185 * math.cos(a) + 0.35 * 0.03 * math.sin(a), 0.374 + 0.03 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 18, endpoint=False)], 0.009, 0.014, 0.02), BONE, "leg{s}", mirror=True, **st)
    b.add("cuff", lathe((0.102, -0.106, 0.071), (0, -0.06, 1), [(0, 0.0), (0.043, 0.0), (0.049, 0.006), (0.049, 0.036), (0.043, 0.042), (0, 0.042)], seg=28), BONE, "leg{s}", mirror=True, **st)


def add_tail(b):
    b.add("tailroot", ell((0.004, 0.232, 0.385), (0.04, 0.05, 0.04), rot=(-40, 0, 0)), COAT, "body")
    P = [(0.0, 0.2, 0.4), (0.03, 0.285, 0.345), (0.082, 0.335, 0.32), (0.142, 0.352, 0.345), (0.176, 0.342, 0.415), (0.17, 0.318, 0.48), (0.142, 0.296, 0.525)]
    b.add("tail", outward(tube(P, [0.034, 0.024, 0.019, 0.016, 0.0145, 0.013, 0.012], seg=12, per=6)), COAT, "tail", fuse=False)
    o = np.array(P[-1]) + (-0.002, -0.002, 0.004); d = unit(-0.62, -0.42, 0.66)
    n = unit(*(CAM - d * (CAM @ d))); s = np.cross(n, d)
    for g in (1, -1):
        pts = [(0.15, 0), (0.0, 0.0), (-0.034, 0.047 * g), (-0.012, 0.043 * g)]
        b.add(f"arrow{g}", hull([o + d * a + s * c for a, c in pts] + [o + d * a + n * h for a, h in ((0.05, 0.0135), (0.05, -0.0135), (0.0, 0.0125), (0.0, -0.0125))], merge=1), "#3B3030", "tail", fuse=False, surface="shell")


def cerberhound(src, out):
    k = Kit(src, coat="fur"); b = Bird(k)
    add_body(b)
    tree = b.skin(0.0085)
    add_bones(b, tree)
    add_necks(b)
    heads = [Hound(b, "A", "head", (0, -0.196, 0.63), 5, -4, 0.071, True)]
    for s, n in ((1, "B"), (-1, "C")):
        heads.append(Hound(b, n, "body", (0.166 * s, -0.196, 0.528), 32 * s, -5, 0.0555))
    for i, (z, r) in enumerate(((0.555, 0.077), (0.505, 0.084))):
        arc(b, f"neckring{i}", (0, -0.15 + 0.02 * i, z), (0, -0.35, 1), r, 62, 298, 0.0145, "head", (0, -1, 0))
    for s, n in ((1, "B"), (-1, "C")):
        for i, (t, r) in enumerate(((0.72, 0.0565), (0.32, 0.062))):
            c = np.array([0.1 * s, -0.145, 0.455]) + np.array([0.042 * s, -0.025, 0.05]) * t
            arc(b, f"neckring{n}{i}", c, (0.6 * s, -0.4, 0.75), r, 70, 290, 0.0115, "body", (0.55 * s, -0.85, 0))
    add_tail(b)
    b.build(voxel=0.0072, smooth=4, band=0.005, wband=0.04)
    k.eye_states(lambda state: [h.eyes(state, (0.029, 0.0225) if h.great else (0.0235, 0.0185)) for h in heads])
    k.export(out)


if __name__ == "__main__":
    cerberhound(*args())
