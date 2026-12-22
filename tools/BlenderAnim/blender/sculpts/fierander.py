# Fierander sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/fierander.py -- <the export's Fierander.glb> <out.glb>
# Carpathia's Fire starter's final stage (No. 10006), from its picture (10006-Fierander.jpg) and its brief
# (CP-dex-1-plateau.md, "6. Fierander"): the village smith (fierar) as a great salamander, Furnander's body at 1.25
# (furnander.py's hearth, its bones exactly 1.25 times Furnander's) in the smith's own iron: an anvil for a helmet, its
# flat face over the crown, its tongue coming down between the eyes and its two horns standing out to the sides, brow
# and face pushed out under it; glowing eyes, a long mouth whose jagged seam glows, bosses at the jaw's hinge; layered
# riveted plates that follow the shoulders, forearms, thighs and shins, a cap on each knee, a gorget at the throat, heavy
# iron plates down the spine with the hearth's cracks alight beside them; the apron cut straight at the breast and hung
# from two straps, belted, ragged at the hem; one hand reaching before it; and on the tail's end a hammer, a tapered peen
# to one side and a banded block with a glowing face to the other. The picture's sparks and smoke are left out.
#
# All of it is written in Furnander's measures and set 1.25 times as large. fierandertale.py turns this script's exact
# irons and fires red- and white-hot: IRON, IRON_D, RIVET here, EMBER, GOLD, CHIP and CHIP_GLOW in salamint.py.
import os, sys, math, types
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from sculptkit import tube, hull, lathe, unit, args, sibling, outward

fu = sibling("furnander")
sm, F_, joined, brick = fu.sm, fu.F_, fu.joined, fu.brick
IRON, IRON_D, RIVET = "#80848C", "#5E6168", "#AEB2BA"
K = 1.25

# the right arm half bent at its side, the left reaching forward with its claws spread
ARMS = {1: ((0.29, -0.07, 0.462), (0.268, -0.205, 0.395), (0.26, -0.252, 0.352), (-0.05, -0.5, -1)), -1: ((0.288, -0.115, 0.47), (0.268, -0.262, 0.44), (0.258, -0.318, 0.428), (-0.12, -1, -0.5))}
EYE = dict(at=(0.82, -0.74, 0.23), n=(0.7, -0.72, 0.02), half=(0.27, 0.205), iris=("#D8480F", "#FFA02E", "#2A0E06", (0.2, 0.62)), lid="#443C34", rim=fu.INK, line="#C08A5E")


def tree_of(*shapes):
    V, F = joined(shapes)
    return BVHTree.FromPolygons(np.asarray(V, float).tolist(), [list(f) for f in F])


def stud(p, n, r, h=0.55):
    """A rivet's round head on p, its way out n."""
    n = unit(*n); p = np.array(p, float)
    return lathe(p - n * r * 0.25, n, [(0, 0), (r, 0), (r * 0.98, r * h * 0.7), (r * 0.62, r * h * 1.25), (0, r * h * 1.45)], seg=9)


class Plates:
    """The iron, gathered bone by bone: plates, the darker under-plates they lie on, and the rivets."""

    def __init__(self):
        self.top, self.low, self.dots = {}, {}, {}

    def put(self, bone, *shapes, low=False):
        (self.low if low else self.top).setdefault(bone, []).extend(shapes)

    def plate(self, bone, tree, ax, t0, t1, a0, a1, h, rivets=(), n=4, m=9, r=0.0085, trim=(0.02, 3.5)):
        """A plate bent round a limb between two places along its axis and two round it, on a darker one a little larger;
        rivets: (0..1 along, 0..1 round) each."""
        self.put(bone, brick(tree, ax, t0 - trim[0], t1 + trim[0], a0 - trim[1], a1 + trim[1], h * 0.62, bevel=0.05, sink=0.01, n=n, m=m), low=True)
        self.put(bone, brick(tree, ax, t0, t1, a0, a1, h, bevel=0.08, sink=0.0, n=n, m=m))
        for u, v in rivets:
            p, d = ax.on(tree, t0 + (t1 - t0) * u, a0 + (a1 - a0) * v)
            self.dots.setdefault(bone, []).append(stud(p + d * h, d, r))

    def dot(self, bone, p, n, r):
        self.dots.setdefault(bone, []).append(stud(p, n, r))

    def lay(self, S):
        for kind, colour, D in (("iron", IRON, self.top), ("irond", IRON_D, self.low), ("rivets", RIVET, self.dots)):
            for b, L in D.items():
                S.add(f"{kind}{b}", joined(L), colour, b, fuse=False, surface="metal")


def mouth(S, F, tree, M):
    """The mouth's seam alight from within, its fire running up and down between the teeth."""
    on = fu.on_head; M = [(a, min(z, -0.1)) for a, z in M if abs(a) < 90]
    S.add("mouthdark", on(tree, F, M, [0.03, 0.085, 0.09, 0.09, 0.09, 0.085, 0.03], per=6), fu.INK, "head", fuse=False)
    rim = [on(tree, F, M, [0.015, 0.045, 0.05, 0.045, 0.05, 0.045, 0.015], lift=0.004, per=6)]
    for s in (1, -1):
        for a, z, d in ((7, -0.275, -0.2), (17, -0.285, 0.17), (29, -0.315, -0.24), (41, -0.355, 0.16), (53, -0.335, -0.22), (67, -0.26, 0.17)):
            rim.append(on(tree, F, [(s * a, z), (s * (a + 1.5), z + d * 0.55), (s * (a + 0.5), z + d)], [0.062, 0.04, 0.004], lift=0.004, per=2))
    S.add("crackmouth", joined(rim), sm.EMBER, "head", fuse=False, glow=sm.CHIP_GLOW)
    S.add("crackmouthheart", on(tree, F, M[1:-1], [0.008, 0.028, 0.03, 0.022, 0.03, 0.028, 0.008], lift=0.0062, per=6), sm.GOLD, "head", fuse=False, glow=sm.CHIP_GLOW)


def helmet(S, F, P, head):
    """The anvil: its face flat over the crown, a tongue down the brow, a horn out to either side."""
    two = lambda L: [F.at((x * s, y, z)) for x, y, z in L for s in (1, -1)]
    crown = outward(hull(two([(0.5, -0.8, 1.0), (0.9, -0.34, 1.1), (0.92, 0.55, 1.1), (0.6, 0.86, 1.06), (0.98, -0.5, 0.72), (1.13, -0.2, 0.44), (1.15, 0.42, 0.36), (0.8, 0.98, 0.42), (0.54, -0.92, 0.8)])))
    tongue = outward(hull(two([(0.52, -0.72, 1.0), (0.56, -0.7, 0.7), (0.46, -1.16, 0.8), (0.5, -1.16, 0.62), (0.34, -1.36, 0.64), (0.37, -1.36, 0.46)])))
    P.put("head", crown, tongue)
    ring = [(0.55, -0.86, 0.89), (1.0, -0.42, 0.95), (1.19, -0.17, 0.42), (1.2, 0.0, 0.42), (1.04, -0.24, 1.0)]                 # a darker strap over the root of each horn
    for s in (1, -1):
        m = lambda x, y, z, s=s: F.at((x * s, y, z))
        P.put("head", outward(hull([m(x, y, z) for x, y, z in ((0.9, -0.34, 1.13), (0.9, -0.2, 1.13), (1.0, -0.36, 0.98), (1.02, -0.2, 0.98), (1.2, -0.3, 0.3), (1.2, -0.1, 0.3), (1.0, -0.3, 0.3), (0.86, -0.3, 0.98), (1.0, -0.1, 0.3))])), low=True)
        horn = outward(hull([m(x, y, z) for x, y, z in ((0.92, -0.12, 1.06), (0.92, 0.56, 1.06), (1.08, -0.16, 0.42), (1.08, 0.5, 0.38), (1.02, -0.22, 0.86), (1.75, -0.08, 1.07), (1.75, 0.38, 1.07), (1.74, -0.12, 0.88), (1.66, 0.1, 0.62), (2.5, 0.12, 1.12), (2.5, 0.2, 1.12), (2.52, 0.13, 1.02), (2.4, 0.17, 0.94))]))
        P.put("head", horn)
    t = tree_of(crown, tongue)
    for x, y in [(x * s, y) for x, y in ((0.27, -1.2), (0.6, -0.52), (0.68, 0.6)) for s in (1, -1)]:
        q, n, _, _ = t.ray_cast(Vector(F.at((x, y, 3.0))), Vector(-F.way((0, 0, 1))))
        if q is not None:
            P.dot("head", q, n, 0.0088)
    # bosses at the jaw's hinge, on the cheek and under it
    for s in (1, -1):
        for a, z, r in ((106, -0.3, 0.0235), (99, -0.62, 0.02)):
            c, d = F.at((0, -0.75, z)), F.way((math.sin(math.radians(a)) * s, -math.cos(math.radians(a)), 0))
            q, n, _, _ = head.ray_cast(Vector(c), Vector(d))
            if q is not None:
                P.put("head", lathe(np.array(q) - np.array(d) * 0.006, unit(*(np.array(n) + d * 0.3)), [(0, 0), (r, 0), (r, 0.012), (r * 0.82, 0.0155), (0, 0.0155)], seg=14)); P.dot("head", np.array(q) + np.array(n) * 0.0085, unit(*(np.array(n) + d * 0.3)), r * 0.52)


def hammer(S, P):
    c = np.array((0.268, 0.272, 0.525)); d = unit(0.93, 0.1, 0.03); up = unit(*(np.array((0, 0, 1.0)) - d * d[2])); w = np.cross(up, d)
    box = lambda x0, x1, a, b, cut=0.86: hull([c + d * x + w * i * a * (cut if q else 1) + up * j * b * (1 if q else cut) for x in (x0, x1) for i in (1, -1) for j in (1, -1) for q in (0, 1)])
    sec = lambda x, a, b: [c + d * x + w * i * a + up * j * b for i in (1, -1) for j in (1, -1)]
    P.put("tail", outward(hull(sec(-0.055, 0.066, 0.076) + sec(-0.1, 0.05, 0.058) + sec(-0.152, 0.016, 0.018) + [c - d * 0.16])), outward(box(-0.062, 0.018, 0.081, 0.09)), outward(box(0.046, 0.098, 0.083, 0.093)))
    P.put("tail", outward(box(-0.075, 0.09, 0.068, 0.077)), low=True)
    for x in (-0.022, 0.072):
        for n, o, e, k in ((w, 0.081 if x < 0.03 else 0.083, up, 0.056), (-w, 0.081 if x < 0.03 else 0.083, up, 0.056), (up, 0.09 if x < 0.03 else 0.093, w, 0.048), (-up, 0.09 if x < 0.03 else 0.093, w, 0.048)):
            for s in (1, -1):
                P.dot("tail", c + d * x + n * (o - 0.001) + e * k * s, n, 0.0085)
    # the striking face: broken iron round a glowing heart; and fire at the peen's end and in the joints
    face = outward(hull(sec(0.095, 0.074, 0.083) + sec(0.118, 0.062, 0.07) + [c + d * 0.123], merge=0))
    S.add("hammerblock", face, fu.COAL, "tail", fuse=False, surface="shell")
    for name, colour, k, lift in (("hammerface", sm.CHIP, 1.0, 0.1215), ("hammerheart", sm.GOLD, 0.5, 0.125)):
        L = []
        at = lambda p: c + d * (lift - 1.6 * (p[0] ** 2 + p[1] ** 2)) + w * p[0] + up * p[1]
        for Q, R in (([(-0.026, 0.066), (-0.004, 0.036), (-0.018, 0.006), (0.01, -0.02), (-0.004, -0.044), (0.014, -0.068)], [0.003, 0.012, 0.016, 0.017, 0.012, 0.003]), ([(-0.016, 0.006), (-0.036, -0.004), (-0.044, -0.028), (-0.06, -0.034)], [0.013, 0.011, 0.007, 0.002]),
                     ([(-0.004, 0.034), (0.022, 0.04), (0.034, 0.022), (0.057, 0.03)], [0.011, 0.01, 0.008, 0.002]), ([(0.01, -0.02), (0.034, -0.03), (0.05, -0.05)], [0.013, 0.009, 0.002])):
            L.append(F_.lick([at(p) for p in Q], [x * k + (0.0005 if k < 1 else 0) for x in R], np.cross(d, at(Q[-1]) - at(Q[0])) / np.linalg.norm(at(Q[-1]) - at(Q[0])), 0.42))
        S.add(name, joined(L), colour, "tail", fuse=False, glow=sm.CHIP_GLOW)
    S.add("hammertip", outward(hull(sec(-0.128, 0.0345, 0.0395) + sec(-0.153, 0.0185, 0.0205) + [c - d * 0.1645])), sm.CHIP, "tail", fuse=False, glow=sm.CHIP_GLOW)
    seam = [outward(box(0.026, 0.038, 0.0715, 0.0805))]
    S.add("hammerseam", joined(seam), sm.EMBER, "tail", fuse=False, glow=sm.CHIP_GLOW)


def iron(S, F, T, ax):
    P = Plates(); t = T["trunk"]
    helmet(S, F, P, T["head"])
    fu.add_apron(S, t, ax, bib=True)
    # the spine: heavy plates, each lapping the one below it
    r = [0.09, 0.215, 0.34, 0.465, 0.59, 0.71, 0.825, 0.92]
    for i, (a, b) in enumerate(zip(r, r[1:])):
        P.plate("body", t, ax["trunk"], a + 0.012, b - 0.004, -21, 21, 0.044 - 0.004 * (i > 4), rivets=((0.5, 0.2), (0.5, 0.8)) if i % 2 else (), n=3, m=5, trim=(0.008, 2.5))
    # the gorget: two plates that meet under the throat
    n = ax["neck"]
    for s in (1, -1):
        P.plate("body", t, n, 0.0, 0.3, *sorted((s * 116, s * 177)), 0.017, n=3, m=7, trim=(0.03, 1.5))
    for s, d in ((1, "R"), (-1, "L")):
        A, L = T["arm" + d], T["leg" + d]; u, f, g, h = (ax[x + d] for x in ("arm", "fore", "thigh", "shin")); arm, leg = f"arm{d}", f"leg{d}"
        P.plate(arm, A, u, 0.13, 0.43, -98, 98, 0.034, rivets=((0.86, 0.12), (0.86, 0.5), (0.86, 0.88)), n=6, m=13, r=0.0098)
        P.plate(arm, A, u, 0.46, 0.64, -90, 90, 0.022, rivets=((0.6, 0.08), (0.6, 0.92)), n=4, m=12, r=0.0088)
        E, W = np.array(ARMS[s][0]) * (s, 1, 1), np.array(ARMS[s][1]) * (s, 1, 1); A = tree_of(tube([E - (W - E) * 0.2, E, E * 0.55 + W * 0.45, W, W + (W - E) * 0.2], [0.066, 0.066, 0.069, 0.05, 0.05], seg=20))
        P.plate(arm, A, f, 0.06, 0.5, -172, 172, 0.024, rivets=((0.5, 0.3), (0.5, 0.7)), n=4, m=19, r=0.0088, trim=(0.03, 0))
        P.plate(arm, A, f, 0.57, 0.97, -172, 172, 0.02, rivets=((0.5, 0.5),), n=4, m=19, r=0.008, trim=(0.03, 0))
        P.plate(leg, L, g, 0.1, 0.36, -80, 84, 0.032, rivets=((0.5, 0.06), (0.5, 0.94)), n=5, m=11, r=0.0092)
        P.plate(leg, L, g, 0.4, 0.62, -72, 76, 0.026, rivets=((0.5, 0.07), (0.5, 0.93)), n=4, m=10, r=0.0088)
        w = unit(0.5 * s, -1, 0.12); q = fu.legs_at(s)[2] + (0, 0.02, 0.03); q = np.array(L.ray_cast(Vector(q), Vector(w))[0])
        P.put(leg, lathe(q - w * 0.012, w, [(0, 0), (0.047, 0), (0.047, 0.018), (0.04, 0.03), (0.022, 0.039), (0, 0.042)], seg=16)); P.put(leg, lathe(q - w * 0.014, w, [(0, 0), (0.055, 0), (0.054, 0.018), (0, 0.018)], seg=16), low=True)
        P.plate(leg, L, h, 0.4, 0.8, -78, 78, 0.019, rivets=((0.5, 0.09), (0.5, 0.91)), n=4, m=9, r=0.0085)
    hammer(S, P)
    P.lay(S)


smith = types.SimpleNamespace(ARMS=ARMS, EYE=EYE, mouth=mouth, iron=iron)


def fierander(src, out):
    fu.hearth(src, out, K, smith)


if __name__ == "__main__":
    fierander(*args())
