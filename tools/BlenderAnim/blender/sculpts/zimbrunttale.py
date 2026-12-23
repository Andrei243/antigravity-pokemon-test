# Zimbrunt's Tale Form (plan 46 · CP12a, the aurochs of the mountain's tale): Zimbrunt's own sculpt (zimbrunt.py,
# untouched, run through variant()) as the mountain itself:
#   blender --background --factory-startup --python sculpts/zimbrunttale.py -- <the export's Zimbrunt-Tale.glb> <out.glb>
#
# The brief (CP12a): boulders on its hump, granite horns, an amber star. So: a crag of grey boulders bedded in the wool
# of the hump to their middles, the greatest at its top and smaller ones down both shoulders, split along flat faces, moss on
# three of them; the black horns turned to speckled granite; the star on the brow amber; and grey stones in place of the
# earth over its hoofs. The face and eyes are the base's to the digit (its KIT: eyes.* lines). The form's export has the
# species' skeleton unchanged. The boulders are set down on the wool as it is drawn (zimbrunt.hump), so they follow the
# base if it is made again.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from sculptkit import variant, args, sibling, hull, srgb, unit, tube, spline

z = sibling("zimbrunt")

GRANITE = ("#A39E96", "#8B867F", "#6F6B67", "#5F5C59", "#C9C4BA")          # the horns: root, middle, tip and their two grains
AMBER = ("#FFB22E", "#7A3A10")
STONE, STONE2, MOSS, MOSS2 = "#A09B92", "#878279", "#6F8248", "#86994F"
FACETS, CRACK = ("#C6C0B5", "#ADA79D", "#948E86", "#7E7973", "#6B6762", "#5A5653"), "#2B2927"
# over the body (across, along), how large, how it is stretched (across, along, up), whether moss has taken its top
BOULDERS = (((0.0, -0.13), 0.17, (1.1, 1.2, 1.15), True), ((0.17, 0.0), 0.165, (0.95, 1.15, 1.0), True), ((-0.18, -0.02), 0.165, (0.95, 1.15, 1.0), False), ((0.23, -0.24), 0.15, (0.9, 1.15, 1.05), False), ((-0.24, -0.26), 0.145, (0.9, 1.15, 1.05), True), ((0.0, -0.37), 0.125, (1.25, 0.95, 0.95), True), ((-0.02, 0.11), 0.165, (1.15, 1.0, 1.0), False))
FORE = unit(0.25, -0.5, 0.83)                                                      # the top one's upper face, where the moss is seen from before


def boulder(r, stretch, rs, planes=8, first=()):
    """A block broken along a few flat faces: a ball of points cut deep by so many planes, broad sides and hard edges."""
    P = rs.normal(size=(500, 3)); P /= np.linalg.norm(P, axis=1, keepdims=True); N = []
    for n in first:
        N.append(n); P = P - np.outer(np.maximum(P @ n - 0.7, 0), n)
    while len(N) < planes:                                                         # planes that lie well apart
        n = unit(*rs.normal(size=3))
        if all(n @ m < (0.55 if planes < 9 else 0.66) for m in N):
            N.append(n); P = P - np.outer(np.maximum(P @ n - rs.uniform(0.6, 0.72), 0), n)
    return P * r * np.array(stretch)


def crack(k, V, F, c, r):
    """A split down the top boulder's near side: a dark line in three bends laid on its faces."""
    t = BVHTree.FromPolygons(V.tolist(), [list(f) for f in F]); d = unit(0.52, -0.85, 0.0); s = np.array([0.85, 0.52, 0.0]); L = []
    B = spline([(a, h, 0) for a, h in ((0.02, 0.8), (0.2, 0.62), (0.12, 0.45), (0.34, 0.28), (0.26, 0.08), (0.42, -0.12), (0.34, -0.32), (0.44, -0.5))], n=40)
    for a, h, _ in B:
        q = t.ray_cast(Vector(c + s * a * r + (0, 0, h * r) + d * 3 * r), Vector(-d))
        if q[0] is not None:
            L.append(np.array(q[0]) + np.array(q[1]) * (0.004 if q[1].dot(d) > 0 else -0.004))
    if len(L) > 2:
        k.add("talecrack", tube(L, np.linspace(0.0125, 0.008, len(L)), seg=6, per=1), CRACK, "body", fuse=False)


def own(k):
    rs = np.random.RandomState(35); T = z.Side(k, z.YAW); fur = z.Fur(k, z.VOXEL, z.SMOOTH, 1); tree = fur.tree; W = []
    for i, ((x, y), r, st, green) in enumerate(BOULDERS):
        h = tree.ray_cast(Vector(T(x, y, 2.0)), Vector((0, 0, -1))); p, n = np.array(h[0]), np.array(h[1]); c = p - unit(*(n + (0, 0, 0.4))) * r * (-0.12 if i == 0 else 0.1)
        V, F = hull(boulder(r, st, rs, 10 if i == 0 else 8, (FORE,) if i == 0 else ()) + c, merge=9.0); V = np.asarray(V, float); C = np.tile(srgb(FACETS[1]), (len(V), 1)); tone = {}
        for f in sorted(F, key=lambda f: -np.linalg.norm(np.cross(*(V[list(f)][1:3] - V[f[0]]))) * len(f)):              # the broad faces first, so that no two of them are alike
            tone[tuple(f)] = (1, 3, 0, 4, 2, 5)[len(tone) % 6]
        for j, f in enumerate(F):                                                  # each face a grey of its own
            Q = V[list(f)]; a = Q - Q.mean(0); m = np.cross(a, np.roll(a, -1, 0)).sum(0); m = m / (np.linalg.norm(m) + 1e-9); m = m if m @ (Q.mean(0) - V.mean(0)) > 0 else -m
            C[list(f)] = srgb((MOSS2, MOSS)[j % 2]) if green and m[2] > 0.7 else srgb(FACETS[tone[tuple(f)]])
        z.zi.tint(k, f"taleboulder{i}", (V, F), C, "body", surface="shell")
        if i == 0:
            crack(k, V, F, c, r)
        else:
            W.append((c, r))
    for i, (c, r) in enumerate(W):                                                 # locks of the hump's wool that lie up against each stone's foot
        o = unit(*((c - T(0, -0.1, c[2])) * (1, 1, 0) + 1e-6))
        for j, a in enumerate((-55, 0, 55)):
            w = np.array([o[0] * math.cos(math.radians(a)) - o[1] * math.sin(math.radians(a)), o[0] * math.sin(math.radians(a)) + o[1] * math.cos(math.radians(a)), 0]); q, n = fur.near(c + w * r * 1.15 - (0, 0, r * 0.35))
            k.add(f"talelock{i}{j}", z.flick(q - n * 0.012, unit(*(np.array([0, 0, 1.0]) - w * 0.25)), n, r * 0.75, 0.062, 0.1, 0.62, sink=0.5, bend=0.25 * (1 if j % 2 else -1)), z.MANE, "body")


if __name__ == "__main__":
    src, out = args()
    variant("zimbrunt", "zimbrunt", src, out, own=own, recolor={z.CLOD: STONE, z.CLOD2: STONE2}, horns=GRANITE, star=AMBER)
