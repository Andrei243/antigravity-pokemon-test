# Cranialith (No. 2409 of our own, grown from Rampardos) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/cranialith.py -- <the export's Cranialith.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/sinnoh/2409-Cranialith.jpg): Rampardos turned to stone and slate blue: the
# dome is a crown of thick overlapping plates over scowling eyes, with a ram's horn curled at each side, a heavy stone
# jaw, a breast and belly of stone, slabs of rock on its thighs, knees and feet, a ridge of rock spikes down its back,
# and the tail swung up behind it into a great knobbed club of rock.
# For others: Rocks (slabs, spikes and boulders of flat faces set on any fused surface).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, hull, srgb, inside, smoothstep, unit, boxy, spline, spread, outward, sibling, args

g = sibling("glacirune"); Bird, ramp, steady, lay_eyes = g.Bird, g.ramp, g.steady, g.lay_eyes
tone, normals = sibling("guillotyne").tone, sibling("atlascross").normals

BLUE, BLUE3 = "#3B485C", "#263043"
STONE = ("#66645A", "#8D8B7E", "#403E37")
CROWN = ("#3F4F58", "#647780", "#28343C")
HORN = ("#4B514F", "#6C7C82", "#30332F")                    # stone, slate only where the light takes it
CLAW = ("#837F74", "#B1ADA0", "#4F4C45")
INK, EYE = "#14181F", "#E3E4CE"


class Rocks:
    """Loose stones of flat faces on a fused surface (tree); every one from the same dice, so two builds are alike."""

    def __init__(self, b, tree, seed=3):
        self.b, self.tree, self.n, self.rng = b, tree, 0, np.random.RandomState(seed)

    def put(self, name, points, metal, bone, merge=6.0, mirror=False):
        V, F = hull(points, merge); self.n += 1
        self.b.add(f"{name}{self.n}", (V, F), None, bone, tint=tone(V, F, metal), fuse=False, mirror=mirror, surface="shell")

    def slab(self, place, up, a, c, high, metal, bone, sides=6, tip=0.0, sink=0.012, tilt=0.0, mirror=False, jag=0.12, name="slab"):
        """A bevelled slab lying on the skin at the point nearest place: a half across, c half along up, high proud; tip
        draws its far end to a point, tilt lifts that end clear."""
        q = self.tree.find_nearest(Vector(place)); p, n = np.array(q[0]), np.array(q[1])
        y = np.array(up, float); y = unit(*(y - n * (y @ n))); x = np.cross(y, n); r = self.rng.uniform(1 - jag, 1 + jag, sides); P = []
        for i in range(sides):
            t = 2 * math.pi * (i + 0.5) / sides; u, v = math.cos(t) * r[i], math.sin(t) * r[i]
            if tip and v > 0.3:
                u *= 1 - tip; v *= 1 + 0.35 * tip
            for k, h in ((1.0, -sink), (1.0, high * 0.45), (0.68, high)):
                P.append(p + x * u * a * k + y * v * c * k + n * (h + tilt * max(v, 0) * c * (h > 0)))
        self.put(name, P, metal, bone, mirror=mirror)

    def spike(self, root, way, length, radius, metal, bone, sides=5, flat=1.0, across=None, mirror=False, blunt=0.1, name="spike"):
        """A thorn of rock: a ring at its root, a second a little way up, and a small broken end."""
        d = unit(*way); x = np.array(across, float) if across is not None else np.cross(d, (0.31, 0.2, 0.93)); x = unit(*(x - d * (x @ d))); y = np.cross(d, x); P = []
        for i in range(sides):
            t = 2 * math.pi * (i + 0.25) / sides; e = x * math.cos(t) + y * math.sin(t) * flat
            for k, h in ((1.0, -0.12), (0.82 * self.rng.uniform(0.9, 1.08), 0.3), (blunt, 1.0)):
                P.append(np.array(root, float) + e * radius * k + d * length * h)
        self.put(name, P, metal, bone, merge=2.0, mirror=mirror)

    def boulder(self, c, r, metal, bone, n=30, rough=0.09, name="boulder"):
        D = spread(n, 0.7) * self.rng.uniform(1 - rough, 1 + rough, n)[:, None]
        self.put(name, np.array(c) + D * np.array(r), metal, bone, merge=5.0)


TAIL = [(0, 0.12, 0.385), (0.03, 0.26, 0.29), (0.1, 0.4, 0.195), (0.215, 0.5, 0.165), (0.325, 0.535, 0.235), (0.37, 0.525, 0.35), (0.35, 0.5, 0.45)]
CURL = np.array([0.2, 0.42, 0.42])                          # the middle of the tail's curl: its stone side looks away from it
HC = np.array([0, -0.245, 0.735])


def add_body(k):
    k.add("hips", ell((0, 0.055, 0.37), (0.142, 0.155, 0.13), rot=(18, 0, 0)), BLUE, "body")
    k.add("trunk", ell((0, -0.02, 0.45), (0.137, 0.128, 0.16), rot=(28, 0, 0)), BLUE, "body")
    k.add("breast", ell((0, -0.082, 0.545), (0.15, 0.108, 0.095), rot=(22, 0, 0)), BLUE, "body")
    k.add("neck", tube([(0, -0.07, 0.58), (0, -0.135, 0.665), (0, -0.2, 0.72)], [0.1, 0.086, 0.074]), BLUE, "body")
    k.add("tail", tube(TAIL, [0.128, 0.104, 0.08, 0.066, 0.058, 0.052, 0.05]), BLUE, "tail")
    k.add("thigh", ell((0.148, 0.03, 0.315), (0.092, 0.128, 0.142), rot=(-14, 0, 0)), BLUE, "leg{s}", mirror=True)
    k.add("shin", tube([(0.165, -0.05, 0.245), (0.172, 0.018, 0.165), (0.172, 0.045, 0.1), (0.174, 0.012, 0.062)], [0.073, 0.056, 0.05, 0.05]), BLUE, "leg{s}", mirror=True)
    k.add("foot", ell((0.176, -0.028, 0.042), (0.074, 0.092, 0.043), deform=boxy(2.4)), BLUE, "leg{s}", mirror=True)
    for i, (dx, dy) in enumerate(((-0.052, 0.012), (0.0, 0.0), (0.052, 0.012))):
        k.add(f"toe{i}", tube([(0.176 + dx * 0.8, -0.08 + dy, 0.045), (0.176 + dx * 1.25, -0.142 + dy, 0.032)], [0.034, 0.03]), BLUE, "leg{s}", mirror=True)
    # the head: a blunt blue skull and muzzle over a heavy jaw of stone
    k.add("skull", ell(HC, (0.086, 0.1, 0.078)), BLUE, "head")
    k.add("crownbase", ell((0, -0.232, 0.782), (0.076, 0.096, 0.066), rot=(-16, 0, 0)), CROWN[0], "head")
    k.add("muzzle", ell((0, -0.342, 0.705), (0.06, 0.078, 0.044), rot=(8, 0, 0), deform=boxy(2.6)), BLUE, "head")
    k.add("jaw", ell((0, -0.31, 0.645), (0.071, 0.102, 0.04), rot=(10, 0, 0), deform=boxy(2.8)), STONE[0], "head")
    k.add("hinge", ell((0.062, -0.232, 0.672), (0.034, 0.05, 0.048)), STONE[0], "head", mirror=True)
    k.add("chin", ell((0, -0.395, 0.632), (0.034, 0.03, 0.036)), STONE[0], "head")


def paints(k):
    front = lambda P: inside(np.abs(P[:, 0]) - 0.105 + 0.12 * np.clip(P[:, 2] - 0.53, 0, 0.14) / 0.14 * 0.55, 0.004) * inside(P[:, 1] - (0.02 - 0.55 * (P[:, 2] - 0.3)), 0.004)
    k.paint(front, STONE[0], on=["hips", "trunk", "breast", "neck"])
    # a blue seam from each shoulder to the pit of the neck
    k.paint(lambda P: front(P) * inside(np.abs(P[:, 2] - 0.578 - 0.42 * np.abs(P[:, 0])) - 0.0065, 0.004), BLUE, on=["breast", "neck", "trunk"])
    L = spline(TAIL, n=80)
    def under(P):
        i = ((P[:, None] - L[None]) ** 2).sum(2).argmin(1); o = P - L[i]; w = L[i] - CURL; w = w / np.linalg.norm(w, axis=1, keepdims=True)
        return inside(0.012 - (o * w).sum(1), 0.004)
    k.paint(under, STONE[0], on=["tail", "hips"])
    k.paint(lambda P: smoothstep(0.17, 0.03, P[:, 2]) * 0.45, BLUE3, on=["shin", "foot", "toe"])
    k.paint(lambda P: 0.55 * smoothstep(0.55, 0.62, P[:, 2]) * (P[:, 1] > -0.1), BLUE3, on=["neck"])


def add_head(b, tree, rocks):
    k = b.k; cast = lambda o, d: np.array(tree.ray_cast(Vector(o), Vector(unit(*d)))[0])
    # the crown: plates of slate lapped from the brow to a peak at the back
    rows = (((0.0, -0.333, 0.775), 0.036, 0.034, 0.026), ((0.052, -0.322, 0.772), 0.036, 0.03, 0.026), ((0.03, -0.3, 0.815), 0.038, 0.042, 0.026), ((0.078, -0.268, 0.8), 0.036, 0.042, 0.026), ((0.0, -0.268, 0.845), 0.037, 0.044, 0.028), ((0.052, -0.228, 0.845), 0.038, 0.044, 0.028))
    for i, (p, a, c, h) in enumerate(rows):
        rocks.slab(p, (p[0] * 1.2, 0.55, 0.8), a * 1.15, c * 1.15, h * 0.72, CROWN, "head", sides=7, tip=0.3, tilt=0.16, jag=0.07, mirror=p[0] > 0, name="plate")
    for p, d, L, r in (((0, -0.225, 0.835), (0, 0.95, 0.75), 0.085, 0.046), ((0.045, -0.195, 0.83), (0.28, 1, 0.6), 0.075, 0.042), ((0.0, -0.18, 0.81), (0.0, 1, 0.35), 0.075, 0.044)):
        rocks.spike(p, d, L, r, CROWN, "head", sides=6, mirror=p[0] > 0, blunt=0.3, name="peak")
    for s in (1, -1):                                                                        # the brow's points stand out over each eye
        P = [np.array(q) * (s, 1, 1) for q in ((0.014, -0.392, 0.748), (0.02, -0.375, 0.772), (0.07, -0.345, 0.765), (0.118, -0.292, 0.8), (0.128, -0.262, 0.822), (0.088, -0.262, 0.808), (0.095, -0.28, 0.772), (0.05, -0.36, 0.742), (0.03, -0.33, 0.795))]
        rocks.put("brow", P, CROWN, "head", merge=4.0)
    # the horns
    H = spline([(0.05, -0.215, 0.8), (0.115, -0.15, 0.872), (0.178, -0.045, 0.888), (0.226, 0.045, 0.815), (0.24, 0.05, 0.705), (0.238, -0.025, 0.62), (0.244, -0.122, 0.602), (0.266, -0.192, 0.645), (0.284, -0.212, 0.7)], n=67)
    t = np.linspace(0, 1, 67); r = np.interp(t, [0, 0.16, 0.5, 0.75, 0.9, 1], [0.052, 0.055, 0.05, 0.037, 0.022, 0.003]) * (1 + 0.05 - 0.17 * ((t * 9) % 1) ** 1.6)
    V, F = tube(H, r, seg=10, per=1); C = np.array([0.2, -0.05, 0.74]); N = normals(V, F); w = C - V; w /= np.linalg.norm(w, axis=1, keepdims=True)
    q = np.concatenate([np.repeat(np.clip((np.arange((len(V) - 2) // 10) - 2) / 66, 0, 1), 10), [0, 1]])
    under = smoothstep(0.1, 0.32, (N * w).sum(1))[:, None]; c = tone(V, F, HORN) * (1 - under) + tone(V, F, STONE) * under
    c = c * np.where((q * 9) % 1 > 0.84, 0.5, np.where((np.floor(q * 9) % 2) > 0, 0.88, 1.0))[:, None]
    b.add("horn", outward((V, F)), None, "head", tint=c, fuse=False, mirror=True, surface="shell")
    # the mouth: a dark line, fangs over it, a nostril
    line = [(0, 0.668), (0.03, 0.664), (0.058, 0.672)]
    P = [cast((x, -0.7, z), (0, 1, 0)) for x, z in line] + [cast((0.4, y, z), (-1, 0, 0)) for y, z in ((-0.34, 0.678), (-0.3, 0.684), (-0.262, 0.7))]
    for s in (1, -1):
        k.add(f"mouth{s}", outward(tube([np.array(p) * (s, 1, 1) for p in P], [0.0085, 0.0085, 0.0085, 0.0085, 0.008, 0.004], seg=7, per=3)), INK, "head", fuse=False)
    for i, (p, d, L) in enumerate(((P[1], (0.05, -0.3, -1), 0.03), (P[2] * 0.96, (0.2, -0.2, -1), 0.04), (P[3], (0.3, 0, -1), 0.034), (P[4], (0.3, 0, -1), 0.028), ((P[2] + P[3]) / 2, (0.25, -0.05, 1), 0.024))):
        rocks.spike(p, d, L, 0.0125, ("#CFCBBB", "#EFECE0", "#8F8B7E"), "head", mirror=True, blunt=0.12, name="fang")
    k.decal((0.028, -0.412, 0.722), unit(0.35, -1, 0.25), (0.0125, 0.0085), INK, eps=0.003, mirror=True, rings=6, segs=24)
    for p, a, c in (((0.075, -0.24, 0.655), 0.024, 0.03), ((0.07, -0.31, 0.632), 0.024, 0.026), ((0.0, -0.42, 0.625), 0.024, 0.026)):
        rocks.slab(p, (0, -0.4, 1), a, c, 0.011, STONE, "head", mirror=p[0] > 0)


def add_stones(b, tree, rocks):
    k = b.k
    for p, a, c, up in (((0.066, -0.2, 0.545), 0.062, 0.038, (0.1, 0, 1)), ((0.052, -0.18, 0.475), 0.05, 0.024, (0, 0, 1)), ((0.05, -0.17, 0.422), 0.048, 0.022, (0, 0, 1)), ((0.045, -0.14, 0.372), 0.043, 0.021, (0, 0, 1))):
        rocks.slab(p, up, a, c, 0.012, STONE, "body", sides=8, mirror=True, jag=0.06, name="belly")
    # the thighs' slabs, the knees' caps, the feet's rows
    for p, a, c in (((0.25, 0.03, 0.4), 0.031, 0.045), ((0.25, 0.085, 0.335), 0.029, 0.036), ((0.25, -0.03, 0.335), 0.022, 0.028), ((0.25, 0.035, 0.29), 0.026, 0.031)):
        rocks.slab(p, (0.1, 0.15, 1), a, c, 0.016, STONE, "leg{s}", mirror=True)
    rocks.slab((0.19, -0.15, 0.25), (0, 0, 1), 0.042, 0.045, 0.02, STONE, "leg{s}", sides=7, mirror=True, name="knee")
    for i, dx in enumerate((-0.05, 0.0, 0.05)):
        for j, (y, z) in enumerate(((-0.02, 0.12), (-0.07, 0.1), (-0.115, 0.08))):
            rocks.slab((0.176 + dx * (0.8 + 0.22 * j), y - 0.012 * (i == 1), z), (0, 0.8, 0.6), 0.02, 0.022, 0.0105, STONE, "leg{s}", mirror=True, name="scale")
        x = 0.176 + dx * 1.3; y = -0.16 + (0.012 if i != 1 else 0)
        k.add(f"claw{i}", outward(tube([(x, y, 0.036), (x + dx * 0.12, y - 0.034, 0.031), (x + dx * 0.16, y - 0.058, 0.004)], [0.0265, 0.0205, 0.0025], seg=8, per=3)), CLAW[0], "leg{s}", fuse=False, mirror=True, surface="shell")
    k.add("spur", outward(tube([(0.186, 0.075, 0.055), (0.19, 0.105, 0.03), (0.19, 0.115, 0.006)], [0.022, 0.014, 0.002], seg=8, per=3)), CLAW[0], "leg{s}", fuse=False, mirror=True, surface="shell")
    # the ridge of its back: great spikes at the shoulders, smaller to the hips, slabs on along the tail
    top = lambda x, y: np.array(tree.ray_cast(Vector((x, y, 1.0)), Vector((0, 0, -1)))[0])
    for x, y, L, r, d in ((0.0, 0.012, 0.14, 0.042, (0, 0.85, 0.75)), (0.05, 0.03, 0.17, 0.045, (0.32, 1, 0.75)), (0.105, 0.0, 0.11, 0.035, (0.55, 0.9, 0.7)), (0.0, 0.085, 0.13, 0.042, (0, 1, 0.55)), (0.062, 0.1, 0.12, 0.038, (0.35, 1, 0.5)), (0.0, 0.16, 0.085, 0.036, (0, 1, 0.6)), (0.07, 0.165, 0.07, 0.03, (0.4, 1, 0.6))):
        rocks.spike(top(x, y), d, L, r, STONE, "body", sides=5, flat=0.8, across=(1, 0, 0), mirror=x > 0, blunt=0.08)
    for p, a in (((0.045, -0.06, 0.8), 0.022), ((0.075, -0.02, 0.7), 0.026), ((0.0, -0.09, 0.8), 0.02)):
        rocks.slab(p, (0, 0.5, -1), a, a * 1.2, 0.02, STONE, "body", mirror=p[0] > 0)
    L = spline(TAIL, n=60)
    for i, (n, side) in enumerate(((14, 0), (20, 0.045), (21, -0.045), (27, 0), (33, 0.035), (34, -0.035), (39, 0.0), (45, 0.02), (50, -0.01))):
        w = unit(*(CURL - L[n])); T = unit(*(L[n + 1] - L[n - 1])); S = np.cross(T, w); z = 1 - 0.3 * i / 8
        rocks.slab(L[n] + w * 0.16 + S * side * 1.5, T, 0.028 * z, 0.036 * z, 0.026 * z, STONE, "tail", tilt=0.25, name="tailslab")
    # the club
    c, e = np.array([0.33, 0.475, 0.565]), L[-1]
    rocks.put("clubneck", [e + np.array(q) for q in [(0.058 * math.cos(a), 0.058 * math.sin(a), -0.045 + 0.012 * (i % 2)) for i, a in enumerate(np.linspace(0, 6.283, 8, endpoint=False))]] + [c + np.array((0.074 * math.cos(a), 0.074 * math.sin(a), -0.02)) for a in np.linspace(0.3, 6.583, 8, endpoint=False)], STONE, "tail", merge=4.0)
    rocks.boulder(c, (0.106, 0.1, 0.116), STONE, "tail", n=36, name="club")
    for i, d in enumerate(spread(13, 0.4)):
        if d[2] > -0.72:
            r = 0.031 * (1.0 if i % 3 else 1.25); rocks.spike(c + d * np.array((0.099, 0.094, 0.108)), d, 0.03, r, ("#79776B", STONE[1], STONE[2]), "tail", sides=6, blunt=0.6, name="knob")


def add_arms(k):
    k.add("shoulder", ell((0.158, -0.095, 0.553), (0.066, 0.068, 0.07)), BLUE, "arm{s}", mirror=True)
    k.add("arm", tube([(0.165, -0.1, 0.535), (0.188, -0.115, 0.455), (0.182, -0.19, 0.412), (0.165, -0.248, 0.385)], [0.058, 0.044, 0.041, 0.031]), BLUE, "arm{s}", mirror=True)
    k.add("palm", ell((0.162, -0.264, 0.377), (0.034, 0.034, 0.026), rot=(25, 0, 0)), BLUE, "arm{s}", mirror=True)
    for i, dx in enumerate((-0.026, 0.0, 0.026)):
        k.add(f"finger{i}", tube([(0.162 + dx * 0.8, -0.275, 0.375), (0.162 + dx * 1.35, -0.305, 0.352)], [0.0165, 0.0145]), BLUE, "arm{s}", mirror=True)
        k.add(f"nail{i}", outward(tube([(0.162 + dx * 1.35, -0.308, 0.35), (0.162 + dx * 1.45, -0.324, 0.33), (0.162 + dx * 1.45, -0.322, 0.308)], [0.0135, 0.0105, 0.002], seg=7, per=3)), CLAW[0], "arm{s}", fuse=False, mirror=True, surface="shell")


def cranialith(src, dest):
    k = Kit(src, coat="scales"); b = Bird(k)
    add_body(k); paints(k)
    tree = b.skin(0.0072, 3); rocks = Rocks(b, tree)
    add_head(b, tree, rocks); add_stones(b, tree, rocks)
    b.build(voxel=0.0072, smooth=3)
    eyes = [(steady(k, np.array((0.074 * s, -0.318, 0.74)), unit(0.72 * s, -0.72, 0.1), reach=0.0024), unit(0.72 * s, -0.72, 0.1)) for s in (1, -1)]
    cut = [(-1.0, -0.25), (-0.4, 0.12), (1.0, 0.75), (1.0, 0.0), (0.7, -0.65), (0.1, -0.85), (-0.6, -0.7)]
    def look(u, v):
        c = np.tile(srgb(EYE), (len(u), 1)); c[np.hypot((u + 0.12) / 0.26, (v + 0.12) / 0.5) < 1] = srgb(INK)
        c[np.hypot(u - 0.18, v - 0.12) < 0.13] = (1, 1, 1); return c
    k.eye_states(lambda state: lay_eyes(k, state, eyes, (0.031, 0.029), cut, look, BLUE, INK if state in ("Open", "Fierce") else "#B9C4CC", rimwide=1.28, line=0.17))
    n = len(k.parts); add_arms(k)
    arms = Rocks(b, b.skin(0.0072, 3), 8)
    arms.slab((0.24, -0.1, 0.585), (0, 0, 1), 0.034, 0.034, 0.014, STONE, "arm{s}", mirror=True); arms.slab((0.2, -0.17, 0.6), (0.3, 0, 1), 0.024, 0.03, 0.013, STONE, "arm{s}", mirror=True)
    arms.slab((0.24, -0.15, 0.44), (0, -0.7, -0.4), 0.024, 0.034, 0.016, STONE, "arm{s}", mirror=True); arms.slab((0.22, -0.215, 0.425), (0, -0.7, -0.4), 0.019, 0.024, 0.013, STONE, "arm{s}", mirror=True)
    arms.spike((0.198, -0.085, 0.452), (0.3, 1, 0.1), 0.05, 0.022, STONE, "arm{s}", mirror=True)
    b.build(voxel=0.0072, smooth=3, name="arms")
    k.export(dest)


if __name__ == "__main__":
    cranialith(*args())
