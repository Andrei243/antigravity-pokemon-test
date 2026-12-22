# Dozemount (No. 2143 of our own, grown from Snorlax) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/dozemount.py -- <the export's Dozemount.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/kanto/2143-Dozemount.jpg): Snorlax stood up at last, still asleep, and the
# woods have grown on it: a great brown bear with Snorlax's cream belly and cream face under a dark mask, its eyes two
# shut lines, its arms hung heavy before it; and over its head's height, across its back and down on both shoulders, a
# hill of moss with a gnarled old tree on it, saplings, flowers, grass, roots and a trailing vine; on its crown a bird
# has built a nest and laid three eggs.
# The skeleton is Snorlax's, that sits: the legs' joints are low enough for the short legs it stands on here.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, blade, hull, slab, torus, lathe, lumpy, srgb, inside, smoothstep, unit, spread, spline, axes, eye_look, on_ell, outward, sibling, args

g = sibling("glacirune")
lock, ramp = g.lock, g.ramp

FUR, FUR2, DARK, MASK = "#5E5145", "#6C5E50", "#453931", "#4B3F37"
CREAM, CREAM2, SHADE, LID = "#DDCFB0", "#CDBD9B", "#AB977C", "#78695A"
NOSE, INK, CLAW = "#4A403B", "#231B17", "#9A8D7E"
MOSS, MOSS2, MOSS3, HEM = "#6E8335", "#8AA04A", "#55692B", "#46562A"
LEAF, LEAF2, LEAF3, BARK, BARK2, ROOT = "#5F7A34", "#7B9646", "#46602A", "#5A4636", "#73593F", "#7A6549"
TWIG, TWIG2, TWIG3, EGG, SPOT = "#9A7D50", "#7C623F", "#B3965F", "#CAD6C2", "#A3AF98"
YELLOW, PINK, WHITE, HEART = "#F2BE36", "#E56F88", "#F2F0E6", "#D98A2A"

H, HR = np.array([0, -0.21, 0.79]), np.array([0.154, 0.147, 0.136])


# ---- the bear -------------------------------------------------------------------------------------------------------------
def add_body(k):
    def pear(V):
        V = V.copy(); V[:, 0] *= 1 + 0.06 * np.clip(-V[:, 2], 0, 1) - 0.05 * np.clip(V[:, 2], 0, 1)
        return V
    k.add("trunk", ell((0, 0.035, 0.43), (0.292, 0.25, 0.305), deform=pear), FUR, "body")
    k.add("belly", ell((0, -0.075, 0.395), (0.25, 0.205, 0.235)), FUR, "body")
    k.add("chest", ell((0, -0.04, 0.605), (0.262, 0.18, 0.15)), FUR, "body")
    k.add("breast", ell((0.1, -0.125, 0.565), (0.125, 0.098, 0.082)), FUR, "body", mirror=True)
    k.add("tail", ell((0.03, 0.3, 0.27), (0.055, 0.05, 0.062)), FUR, "body")
    # the cream of its front: a round belly, and a breast in two lobes under a ragged collar
    def front(P):
        x, z = P[:, 0], P[:, 2]
        belly = np.hypot(x / 0.236, (z - 0.4) / 0.232) - 1
        lobes = np.hypot((np.abs(x) - 0.098) / 0.128, (z - 0.562) / 0.075) - 1
        mid = np.maximum(np.abs(x) / 0.13 - 1, np.abs(z - 0.53) / 0.06 - 1)
        return np.minimum(np.minimum(belly, lobes), mid)
    ragged = lambda P: 0.09 * np.sin(P[:, 0] * 105) * smoothstep(0.57, 0.62, P[:, 2])
    k.paint(lambda P: inside(front(P) + ragged(P), 0.03) * (P[:, 1] < -0.02), CREAM, on=["trunk", "belly", "chest", "breast"])
    k.paint(lambda P: 0.75 * inside(front(P), 0.03) * (P[:, 1] < -0.02) * smoothstep(0.36, 0.19, P[:, 2]), SHADE, on=["trunk", "belly"])
    k.paint(lambda P: 0.6 * smoothstep(0.24, 0.12, P[:, 2]), DARK, on=["trunk", "leg", "foot"])


def add_limbs(k):
    # arms hung from the shoulders, the hands before the hips
    A = [(0.255, 0.0, 0.625), (0.355, -0.035, 0.52), (0.402, -0.085, 0.39), (0.395, -0.145, 0.275)]
    k.add("arm", tube(A, [0.12, 0.12, 0.11, 0.09]), FUR, "arm{s}", mirror=True)
    k.add("hand", ell((0.392, -0.165, 0.235), (0.085, 0.088, 0.075)), FUR, "arm{s}", mirror=True)
    for i, (dx, dy) in enumerate(((-0.058, -0.032), (-0.02, -0.068), (0.026, -0.07), (0.066, -0.036))):
        p = np.array([0.392 + dx, -0.165 + dy, 0.19])
        k.add(f"finger{i}", ell(p, (0.03, 0.031, 0.034)), FUR, "arm{s}", mirror=True)
        k.add(f"claw{i}", outward(tube([p + (dx * 0.1, -0.014, -0.018), p + (dx * 0.15, -0.026, -0.047), p + (dx * 0.05, -0.02, -0.082)], [0.0185, 0.0155, 0.003], seg=9, per=3)), CLAW, "arm{s}", fuse=False, mirror=True, surface="shell")
    for i, (z, x, y) in enumerate(((0.42, 0.485, 0.0), (0.375, 0.488, -0.02), (0.33, 0.47, -0.045))):       # the elbow's fringe
        k.add(f"elbow{i}", lock((x - 0.038, y + 0.025, z + 0.04), (0.12, 0.16, -1), 0.1, 0.075, 0.034, up=(1, 0.5, 0.1), flick=0.12), FUR2 if i % 2 else FUR, "arm{s}", fuse=False, mirror=True)
    # short thick legs, set wide, on broad feet
    k.add("leg", tube([(0.15, 0.03, 0.22), (0.175, 0.012, 0.16), (0.182, 0.0, 0.118)], [0.13, 0.12, 0.108]), FUR, "leg{s}", mirror=True)
    k.add("foot", ell((0.187, -0.055, 0.052), (0.103, 0.125, 0.052)), FUR, "leg{s}", mirror=True)
    for i, dx in enumerate((-0.06, 0.0, 0.06)):
        p = np.array([0.19 + dx, -0.155 + 3.2 * dx * dx, 0.04])
        k.add(f"toe{i}", ell(p, (0.036, 0.036, 0.036)), FUR, "leg{s}", mirror=True)
        k.add(f"toeclaw{i}", outward(tube([p + (0, -0.018, 0.012), p + (0, -0.046, 0.004), p + (0, -0.064, -0.022)], [0.0235, 0.02, 0.005], seg=9, per=3)), CLAW, "leg{s}", fuse=False, mirror=True, surface="shell")


def mask_line(a):
    """How high the cream of the face comes, by the angle round the head from its front (radians)."""
    return H[2] + np.interp(np.abs(a), [0, 0.05, 0.13, 0.24, 0.42, 0.72, 0.98, 1.18, 1.36, 1.55, 1.75, 2.0], [0.098, 0.082, 0.028, -0.018, -0.05, -0.052, -0.022, 0.016, 0.02, -0.01, -0.08, -0.2])


def add_head(k):
    k.add("neck", ell((0, -0.1, 0.69), (0.175, 0.145, 0.13)), FUR, "head")
    k.add("skull", ell(H, HR), FUR, "head")
    k.add("cheek", ell(H + (0.062, -0.045, -0.055), (0.092, 0.092, 0.068)), FUR, "head", mirror=True)
    k.add("muzzle", ell(H + (0, -0.135, -0.042), (0.076, 0.085, 0.057)), CREAM, "head")
    k.add("bridge", tube([H + (0, -0.105, 0.03), H + (0, -0.165, -0.008)], [0.046, 0.041]), CREAM, "head")
    k.add("chin", ell(H + (0, -0.105, -0.085), (0.066, 0.07, 0.036)), CREAM2, "head")
    k.add("ear", ell(H + (0.122, 0.025, 0.112), (0.05, 0.026, 0.05), rot=(-8, 12, 0)), FUR, "ear{s}", mirror=True)
    angle = lambda P: np.arctan2(P[:, 0], -(P[:, 1] - H[1]))
    head = ["skull", "cheek", "neck", "bridge", "muzzle", "chin"]
    edge = lambda P: P[:, 2] - mask_line(angle(P)) - 0.004 * np.sin(angle(P) * 40) * (np.abs(angle(P)) > 1.0)
    k.paint(lambda P: (P[:, 1] < H[1] + 0.05) * inside(H[2] - 0.112 - P[:, 2], 0.004), FUR, on=head)
    k.paint(lambda P: inside(edge(P), 0.0035) * inside(H[2] - 0.112 - P[:, 2] - 0.25 * np.clip(P[:, 1] - H[1] + 0.12, -0.3, 0), 0.004) * (P[:, 1] < H[1] + 0.05), CREAM, on=head)
    # the dark round each eye
    e = H + (0.078, -0.12, 0.012)
    k.paint(lambda P: 0.9 * inside(np.hypot((np.abs(angle(P)) - 0.58) / 0.36, (P[:, 2] - e[2] + 0.004) / 0.052) - 1, 0.12) * inside(mask_line(angle(P)) - P[:, 2], 0.004) * (P[:, 1] < H[1]), MASK, on=["skull", "cheek"])
    k.paint(lambda P: 0.5 * smoothstep(-0.05, -0.1, P[:, 2] - H[2]) * (P[:, 1] < H[1] - 0.08), CREAM2, on=["muzzle", "chin"])


def on_front(tree, x, z, y=-1.0):
    h = tree.ray_cast(Vector((x, y, z)), Vector((0, 1, 0)))
    return np.array(h[0]), np.array(h[1])


def add_face(k):
    k.add("nose", outward(ell(H + (0, -0.207, -0.012), (0.037, 0.024, 0.026), rot=(14, 0, 0), sub=3, deform=lambda V: V * np.stack([1 + 0.28 * V[:, 2], np.ones(len(V)), np.ones(len(V))], 1))), NOSE, "head", fuse=False, surface="leather")
    tree = k.skin(0.0095)
    # cream brows, the ears' cups, and a mild line of a mouth that turns up at its ends
    for s in (1, -1):
        n = unit(0.42 * s, -0.86, 0.42)
        k.decal(H + (0.062 * s, -0.108, 0.073), n, (0.029, 0.0115), "#BBAB8D", up=(-0.25 * s, 0, 1), eps=0.004, rings=7, segs=40)
        k.decal(H + (0.123 * s, 0.0, 0.112), unit(0.1 * s, -1, 0.1), (0.031, 0.031), DARK, eps=0.0035, rings=7, segs=36)
        L = [on_front(tree, x * s, H[2] + z)[0] for x, z in ((0.0, -0.072), (0.02, -0.079), (0.042, -0.078), (0.062, -0.07), (0.085, -0.066), (0.104, -0.057), (0.116, -0.044))]
        k.add(f"mouth{s}", tube(L, [0.0052, 0.0052, 0.0052, 0.005, 0.0046, 0.004, 0.0015], seg=7, per=3), INK, "head", fuse=False)
    L = [on_front(tree, 0.0, H[2] + z)[0] for z in (-0.034, -0.052, -0.072)]
    k.add("philtrum", tube(L, [0.0045, 0.0045, 0.005], seg=7, per=3), INK, "head", fuse=False)
    # the breast's fold over the belly, and the crease down the middle
    L = [on_front(tree, x, z)[0] for x, z in ((-0.215, 0.545), (-0.17, 0.503), (-0.1, 0.486), (-0.03, 0.502), (0, 0.513), (0.03, 0.502), (0.1, 0.486), (0.17, 0.503), (0.215, 0.545))]
    k.add("fold", tube(L, [0.002, 0.006, 0.0068, 0.006, 0.005, 0.006, 0.0068, 0.006, 0.002], seg=7, per=4), "#8F7B62", "body", fuse=False)
    L = [on_front(tree, x, z)[0] for x, z in ((-0.17, 0.33), (-0.11, 0.292), (-0.03, 0.275), (0.05, 0.276), (0.125, 0.297), (0.175, 0.337))]
    k.add("crease", tube(L, [0.0015, 0.0045, 0.005, 0.005, 0.0045, 0.0015], seg=7, per=4), "#A8946F", "body", fuse=False)
    # tufts at the cheeks
    for i, (y, z, d, L_, w) in enumerate(((-0.04, -0.005, (0.5, 0.55, -0.25), 0.062, 0.04), (-0.035, -0.038, (0.5, 0.5, -0.6), 0.07, 0.044), (-0.045, -0.072, (0.4, 0.4, -1), 0.066, 0.042))):
        k.add(f"tuft{i}", lock(H + (0.128 - 0.012 * i, y, z), d, L_, w, 0.026, up=(1, 0, 0.2), flick=0.12), CREAM if i < 2 else CREAM2, "head", fuse=False, mirror=True)


# ---- the nest ---------------------------------------------------------------------------------------------------------------
def add_nest(k):
    c = H + (0, -0.012, 0.142); up = unit(0.03, -0.1, 1)
    k.add("bowl", lathe(c, up, [(0, -0.03), (0.07, -0.03), (0.098, 0.0), (0.104, 0.024), (0.092, 0.036), (0.074, 0.024), (0.05, 0.006), (0, 0.002)], seg=26), TWIG2, "head", fuse=False, surface="leaf")
    x, y = axes(up); rs = np.random.RandomState(2143)
    for i in range(46):
        a = 2 * math.pi * (i + rs.uniform(-0.4, 0.4)) / 46; r = rs.uniform(0.086, 0.107); h = rs.uniform(-0.016, 0.036)
        o = x * math.cos(a) + y * math.sin(a); t = -x * math.sin(a) + y * math.cos(a)
        d = unit(*(t * rs.choice([-1, 1]) + o * rs.uniform(-0.05, 0.4) + up * rs.uniform(-0.3, 0.35))); L = rs.uniform(0.045, 0.075)
        p = c + o * r + up * h
        k.add(f"twig{i}", outward(tube([p - d * L, p + o * 0.006, p + d * L], [0.0028, 0.0062, 0.002], seg=5, per=1)), (TWIG, TWIG2, TWIG3)[i % 3], "head", fuse=False, surface="leaf")
    for i, (u, v, q) in enumerate(((0.024, -0.03, 20), (-0.028, -0.024, -30), (0.0, 0.024, 5))):
        V, F = ell((0, 0, 0), (0.026, 0.026, 0.033), rot=(18 * (-1) ** i, q, 0), sub=3)
        p = c + x * u + y * v + up * 0.034
        k.add(f"egg{i}", outward((V + p, F)), EGG, "head", fuse=False, surface="shell")
        for j in range(9):
            n = unit(rs.uniform(-1, 1), rs.uniform(-1, 0.4), rs.uniform(0.1, 1))
            k.add(f"spot{i}{j}", outward(ell(p + n * 0.0262, (0.0044, 0.0044, 0.0042), sub=1)), SPOT, "head", fuse=False, surface="shell")
    for i, (dx, dy, dz, r) in enumerate(((0.07, -0.075, -0.02, 0.02), (0.09, -0.055, -0.024, 0.016), (-0.07, -0.078, -0.024, 0.015))):
        k.add(f"nestmoss{i}", outward(ell(c + (dx, dy, dz), (r, r, r * 0.8), deform=lumpy(4, 3, 0.25), sub=3)), MOSS2, "head", fuse=False, surface="leaf")


# ---- the hill it carries ------------------------------------------------------------------------------------------------------
MC, MR = np.array([0, 0.095, 0.615]), np.array([0.335, 0.262, 0.315])


def hem_z(a):
    """How low the moss hangs, a degrees round from behind (nought) to either side: a point down the back, a lap on each shoulder."""
    return np.interp(abs(a), [0, 20, 45, 70, 95, 118, 140, 180], [0.315, 0.36, 0.44, 0.475, 0.5, 0.56, 0.72, 0.86]) + 0.022 * math.sin(a * 0.21) + 0.014 * math.sin(a * 0.47 + 1)


def add_mantle(k):
    rs = np.random.RandomState(12)
    n = 0
    D = spread(300, turn=0.4)
    for d in D:
        p = MC + d * MR
        a = math.degrees(math.atan2(d[0], d[1]))
        if p[2] < hem_z(a) or (p[1] < -0.09 and abs(p[0]) < 0.2 and p[2] < 0.93) or p[1] < -0.17:
            continue
        r = rs.uniform(0.042, 0.062)
        near = p[2] - hem_z(a) < 0.05
        k.add(f"moss{n}", ell(p - d * r * 0.55 + rs.uniform(-0.008, 0.008, 3), (r * 1.08, r * 1.08, r * (1.15 if near else 0.9)), sub=2), MOSS, "body", surface="leaf")
        n += 1
    k.add("hill", ell(MC + (0, 0.0, 0.03), MR * (0.9, 0.86, 0.88)), MOSS, "body", surface="leaf")
    # a lap over each shoulder, in lumps
    for s in (1, -1):
        for i, (x, y, z, r) in enumerate(((0.3, -0.01, 0.695, 0.088), (0.365, -0.02, 0.645, 0.084), (0.41, 0.02, 0.595, 0.078), (0.325, -0.09, 0.645, 0.066), (0.39, -0.075, 0.6, 0.066), (0.435, -0.03, 0.56, 0.056), (0.295, -0.125, 0.605, 0.05), (0.355, -0.125, 0.575, 0.046), (0.395, 0.08, 0.57, 0.074), (0.25, -0.1, 0.675, 0.062), (0.22, -0.14, 0.632, 0.038), (0.41, -0.09, 0.548, 0.04), (0.445, 0.03, 0.535, 0.05), (0.31, -0.145, 0.558, 0.032))):
            k.add(f"lap{i}{s}", ell((x * s, y, z), (r, r, r * 0.92), sub=3), MOSS, "body", surface="leaf")
        for i in range(9):                                                               # and drops of it along the hem
            a = 25 + 13 * i; q = math.radians(a)
            z = hem_z(a * s); c = math.sqrt(max(1 - ((z - MC[2]) / MR[2]) ** 2, 0.05))
            k.add(f"drop{i}{s}", ell((MC[0] + math.sin(q) * MR[0] * c * 1.0 * s, MC[1] + math.cos(q) * MR[1] * c, z - 0.004), (0.03, 0.03, 0.044 if i % 2 else 0.034), sub=2), MOSS, "body", surface="leaf")
    for i, (x, z) in enumerate(((0.0, 0.31), (0.05, 0.335), (-0.055, 0.33), (0.0, 0.36))):
        k.add(f"point{i}", ell((x, 0.268 - 0.12 * (0.42 - z), z), (0.046, 0.04, 0.05), sub=2), MOSS, "body", surface="leaf")
    # its colour: lit on its crowns, dark in its hollows and at its hem, dappled
    def lumps(P):
        q = P * 21
        return np.sin(q[:, 0] + 1.3 * np.sin(q[:, 2] * 0.7)) + np.sin(q[:, 1] * 1.1 + 2.0 + 0.8 * np.sin(q[:, 0] * 0.6)) + np.sin(q[:, 2] * 1.2 + 0.5)
    def low(P):
        a = np.degrees(np.arctan2(np.abs(P[:, 0]), P[:, 1] - MC[1]))
        return P[:, 2] - np.interp(a, [0, 20, 45, 70, 95, 118, 140, 180], [0.315, 0.36, 0.44, 0.475, 0.5, 0.54, 0.6, 0.8])
    k.paint(lambda P: 0.8 * smoothstep(0.4, 1.5, lumps(P)) * smoothstep(0.55, 0.75, P[:, 2]), MOSS2)
    k.paint(lambda P: 0.75 * smoothstep(-0.5, -1.7, lumps(P)), MOSS3)
    k.paint(lambda P: 0.8 * smoothstep(0.055, -0.01, low(P)), HEM)


class Hill:
    """The hill's own surface, for what grows on it."""

    def __init__(self, k):
        P, F, _ = k.k.surfaces["mantle"]; self.tree = BVHTree.FromPolygons(P.tolist(), F)

    def at(self, x, y, z):
        """Where a line from inside the hill through a place leaves it, and the way it looks there."""
        o = np.array([0, 0.09, 0.62]); d = unit(*(np.array([x, y, z]) - o))
        h = self.tree.ray_cast(Vector(o + d * 0.9), Vector(-d))
        return np.array(h[0]), unit(*h[1])


def crown(k, name, balls, seed):
    """A tree's head: lumpy balls, the upper ones paler."""
    for i, (c, r) in enumerate(balls):
        k.add(f"{name}{i}", outward(ell(c, (r, r, r * 0.78), rot=(0, 0, 40 * i + seed), deform=lumpy(4, 4, 0.2), sub=3)), (LEAF, LEAF2, LEAF, LEAF3)[(i + seed) % 4], "body", fuse=False, surface="leaf")


def limb(k, name, P, R, colour=BARK):
    k.add(name, outward(tube(P, R, seg=9, per=4)), colour, "body", fuse=False, surface="leaf")


def flower(k, name, p, n, colour, r=0.026):
    x, y = axes(n)
    O = [(math.cos(t) * r * (0.52 + 0.48 * abs(math.cos(2.5 * t))), math.sin(t) * r * (0.52 + 0.48 * abs(math.cos(2.5 * t)))) for t in np.linspace(0, 2 * math.pi, 30, endpoint=False)]
    k.add(name, slab(O, np.array(p) + np.array(n) * 0.014, x, y, 0.01), colour, "body", fuse=False, surface="leaf")
    k.add(name + "eye", outward(ell(np.array(p) + np.array(n) * 0.02, (r * 0.3,) * 3, sub=1)), HEART if colour != YELLOW else "#A8621E", "body", fuse=False, surface="leaf")


def add_growth(k):
    hill = Hill(k)
    P0, F0, _ = k.k.surfaces[k.k.name]; bear = BVHTree.FromPolygons(P0.tolist(), F0)
    def cling(p, r):
        """A place a thing r thick lies at, on whichever of bear and moss is outermost there."""
        hits = [t.find_nearest(Vector(p))[:2] for t in (bear, hill.tree)]
        q, n = max(hits, key=lambda h: Vector(h[0] - Vector((0, 0.05, 0.5))).length if (h[0] - Vector(p)).length < 0.09 else -1)
        return np.array(q) + np.array(n) * r * 0.7
    # the old tree, back on the right shoulder: a bent trunk on spread roots, its head in flat clouds
    p, n = hill.at(0.19, 0.1, 0.86)
    limb(k, "trunk", [p - (0, 0, 0.03), p + (0.012, 0.0, 0.035), p + (0.042, 0.004, 0.066), p + (0.036, 0.008, 0.105), p + (0.062, 0.01, 0.138)], [0.036, 0.0255, 0.021, 0.0185, 0.013])
    limb(k, "branchA", [p + (0.038, 0.004, 0.072), p + (0.085, -0.004, 0.09), p + (0.122, -0.006, 0.108)], [0.014, 0.011, 0.007])
    limb(k, "branchB", [p + (0.036, 0.008, 0.1), p + (0.0, -0.002, 0.125), p + (-0.036, -0.006, 0.138)], [0.013, 0.01, 0.007])
    for i, (dx, dy) in enumerate(((-0.085, -0.03), (-0.045, 0.06), (0.055, -0.065), (0.08, 0.03), (-0.02, -0.075))):
        e, m = hill.at(p[0] + dx, p[1] + dy, p[2] - 0.02)
        limb(k, f"root{i}", [p + (dx * 0.1, dy * 0.1, 0.018), (p + e) / 2 + np.array(n) * 0.012, e + m * 0.002], [0.0165, 0.0125, 0.004], BARK2 if i % 2 else BARK)
    crown(k, "head", [(p + (0.055, 0.008, 0.165), 0.062), (p + (0.128, -0.008, 0.128), 0.05), (p + (-0.045, -0.006, 0.152), 0.052), (p + (0.088, 0.02, 0.15), 0.052), (p + (0.0, 0.012, 0.176), 0.05)], 1)
    # a lesser one behind it, a bush on the right shoulder and a sapling on the left
    p, n = hill.at(0.3, 0.17, 0.74)
    limb(k, "smalltrunk", [p - n * 0.02, p + (0.028, 0.0, 0.03), p + (0.05, 0.0, 0.075)], [0.02, 0.015, 0.0095], BARK2)
    crown(k, "smallhead", [(p + (0.052, 0.0, 0.105), 0.045), (p + (0.085, -0.01, 0.078), 0.034), (p + (0.022, 0.01, 0.088), 0.034)], 2)
    p, n = hill.at(0.27, -0.05, 0.78)
    for i, (d, L) in enumerate((((0.2, -0.3, 1), 0.075), ((0.75, -0.2, 0.8), 0.07), ((-0.45, -0.35, 0.9), 0.068))):
        d = unit(*d); limb(k, f"stem{i}", [p - d * 0.02, p + d * L * 0.6, p + d * L], [0.0105, 0.0085, 0.006], BARK2)
        k.add(f"bush{i}", outward(ell(p + d * L * 1.05, (0.031, 0.031, 0.026), deform=lumpy(4, 3, 0.25), sub=3)), (LEAF2, LEAF, LEAF)[i], "body", fuse=False, surface="leaf")
    p, n = hill.at(-0.34, -0.04, 0.68)
    limb(k, "sprig", [p - n * 0.02, p + (-0.028, -0.008, 0.045), p + (-0.03, -0.01, 0.1), p + (-0.05, -0.012, 0.14)], [0.0125, 0.01, 0.0085, 0.005], BARK2)
    for i, (dx, dz, d) in enumerate(((-0.026, 0.05, (-1, -0.2, 0.35)), (-0.03, 0.075, (0.95, -0.3, 0.5)), (-0.036, 0.1, (-1, -0.2, 0.6)), (-0.042, 0.115, (0.7, -0.3, 0.9)), (-0.05, 0.136, (-0.5, -0.2, 1)))):
        k.add(f"sprigleaf{i}", lock(p + (dx, -0.012, dz), d, 0.058, 0.042, 0.016, up=(0.2, -1, 0.3), flick=0.05), (LEAF2, LEAF)[i % 2], "body", fuse=False, surface="leaf")
    # flowers, on every side of the hill
    for i, ((x, y, z), c, r) in enumerate((((0.13, -0.05, 0.9), YELLOW, 0.029), ((0.19, -0.02, 0.86), YELLOW, 0.026), ((0.25, -0.1, 0.7), PINK, 0.028), ((0.36, -0.07, 0.64), WHITE, 0.025), ((0.385, -0.02, 0.63), WHITE, 0.024), ((0.37, 0.1, 0.7), PINK, 0.027), ((0.36, 0.13, 0.63), PINK, 0.023),
                                              ((-0.27, -0.09, 0.7), PINK, 0.026), ((-0.31, -0.07, 0.64), YELLOW, 0.026), ((-0.2, 0.05, 0.86), WHITE, 0.024), ((0.05, 0.34, 0.68), WHITE, 0.027), ((0.09, 0.35, 0.62), WHITE, 0.024), ((-0.13, 0.31, 0.72), YELLOW, 0.029), ((-0.18, 0.28, 0.66), YELLOW, 0.025),
                                              ((0.2, 0.3, 0.54), PINK, 0.028), ((-0.05, 0.36, 0.5), PINK, 0.027), ((-0.28, 0.22, 0.56), WHITE, 0.026))):
        p, n = hill.at(x, y, z); flower(k, f"flower{i}", p, n, c, r)
    # tufts of grass that break its outline, and two stones
    for i, (x, y, z) in enumerate(((0.0, 0.06, 0.95), (-0.09, 0.02, 0.93), (0.22, 0.12, 0.88), (-0.2, 0.09, 0.87), (-0.31, 0.08, 0.76), (0.37, 0.02, 0.72), (-0.07, 0.3, 0.8), (0.18, 0.31, 0.72), (-0.22, 0.3, 0.5), (0.03, 0.37, 0.42), (0.06, -0.02, 0.94))):
        p, n = hill.at(x, y, z); a = axes(n)[0]
        for j, (q, L) in enumerate(((-0.45, 0.045), (0.05, 0.06), (0.5, 0.042))):
            k.add(f"grass{i}{j}", lock(p - n * 0.008, n * 0.8 + a * q + np.array([0, 0, 0.5]), L, 0.0165, 0.012, up=np.cross(n, a), flick=0.1), (LEAF2, MOSS2, LEAF)[j], "body", fuse=False, surface="leaf")
    for i, (x, y, z, r) in enumerate(((-0.03, -0.0, 0.93, 0.026), (-0.12, 0.27, 0.82, 0.024))):
        p, n = hill.at(x, y, z); rs = np.random.RandomState(i)
        k.add(f"stone{i}", hull([p + unit(*rs.normal(size=3)) * r * (1.2, 1, 0.75) for _ in range(12)], merge=4), "#7E6F5F", "body", fuse=False, surface="shell")
    # roots that hang from the hem, before the arms and down the back
    for i, (P, r) in enumerate((([(0.265, -0.125, 0.6), (0.262, -0.158, 0.55), (0.235, -0.182, 0.5), (0.248, -0.195, 0.445)], 0.0125), ([(0.31, -0.115, 0.56), (0.325, -0.145, 0.52), (0.31, -0.17, 0.478)], 0.0105), ([(-0.31, -0.115, 0.56), (-0.335, -0.14, 0.51), (-0.318, -0.17, 0.455), (-0.335, -0.19, 0.41)], 0.0125), ([(-0.375, -0.02, 0.53), (-0.435, -0.045, 0.485), (-0.45, -0.075, 0.43)], 0.0105),
                                ([(0.09, 0.285, 0.35), (0.1, 0.305, 0.3), (0.075, 0.3, 0.255), (0.09, 0.295, 0.215)], 0.0125), ([(-0.09, 0.285, 0.35), (-0.115, 0.3, 0.305), (-0.1, 0.295, 0.26)], 0.0105), ([(0.24, 0.22, 0.45), (0.262, 0.23, 0.39), (0.25, 0.22, 0.335)], 0.0115))):
        limb(k, f"hang{i}", [cling(p, r) for p in spline(P, n=7)], np.linspace(r, 0.003, 7), ROOT)
    # and a vine looped over the right arm
    V = [(0.285, -0.12, 0.585), (0.33, -0.165, 0.505), (0.4, -0.165, 0.468), (0.462, -0.1, 0.475), (0.48, -0.01, 0.515), (0.44, 0.07, 0.56)]
    V = [cling(p, 0.0095) for p in spline(V, n=11)]
    limb(k, "vine", V, [0.0095] * 10 + [0.006], LEAF3)
    L = spline(V, n=31)
    for i, j in enumerate((4, 9, 13, 18, 23)):
        o = unit(*(L[j] - (0.36, 0.0, 0.52)))
        k.add(f"vineleaf{i}", lock(L[j] + o * 0.01, o * 0.5 + np.array([0.2 * (-1) ** i, 0, -1]), 0.05, 0.036, 0.014, up=o, flick=0.08), (LEAF2, LEAF)[i % 2], "body", fuse=False, surface="leaf")


def dozemount(src, out):
    kit = Kit(src, coat="fur")
    k = g.Bird(kit)
    k.decal = kit.decal
    add_body(k)
    add_limbs(k)
    add_head(k)
    add_face(k)
    add_nest(k)
    k.build(voxel=0.0104, smooth=4, band=0.007, wband=0.035)
    add_mantle(k)
    k.build(voxel=0.013, smooth=2, band=0.01, wband=0.05, name="mantle")
    add_growth(k)
    k.build(name="growth")

    # --- the eyes, always shut: a dark line that sags, on a lid a little paler than the mask round it ---------------------------------
    CL, CI = srgb(LID), srgb(INK)
    def slit(u, v):
        c = np.tile(CL, (len(u), 1))
        c[(np.abs(u) < 0.94) & (np.abs(v + 0.2 - 0.38 * u * u) < 0.25)] = CI
        return c
    def asleep(state):
        """Fierce is the same line tilted down toward the nose: the kit's would draw a lid across it."""
        if state != "Fierce":
            return slit if state == "Open" else eye_look(state, slit, CL, CI, line=0.22)
        def look(u, v):
            c = np.tile(CL, (len(u), 1))
            c[(np.abs(u) < 0.94) & (np.abs(v - 0.5 * u + 0.05) < 0.25)] = CI
            return c
        return look
    de = unit(0.58, -0.8, 0.1); p, n = on_ell(H, HR, de)
    p = p + (0, 0, -0.004)
    E = [(g.steady(kit, p * (s, 1, 1), n * (s, 1, 1), reach=0.0024), n * (s, 1, 1)) for s in (1, -1)]
    def eyes(state):
        f = asleep(state)
        for s, (q, m) in zip((1, -1), E):
            kit.decal(q, m, (0.043, 0.031), f if s > 0 else (lambda u, v: f(-u, v)), eps=0.0045, rings=24, segs=72)
    kit.eye_states(eyes)
    kit.export(out)


if __name__ == "__main__":
    dozemount(*args())
