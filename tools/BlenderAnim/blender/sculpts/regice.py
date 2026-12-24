# Regice (No. 378) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/regice.py -- <the export's Regice.glb> <out.glb>
# From its two pictures: a statue the ice made of itself. An eight-sided crystal with a point for a head and no face but
# seven lights; arms that are crystals too, splinters standing off its back, two skirts of ice and two spikes to stand
# on. All of flat faces. In the picture's pixels (560) on latias.py's shortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
ICE, ICELT, ICEDK, DEEP, LIGHT, INK = "#8CCCE8", "#C8ECF8", "#5CA0CC", "#3E7CB0", "#F8DC5C", "#17131A"
B = L_.Short(278, 548, 0.00182, 0.86); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def ice(b, n, P, bone, front=0.55):
    """A crystal: the hull of its corners, each face shaded by the way it looks, as if light stood in it."""
    V, F = hull(P, merge=3); V = np.array(V); K = np.zeros((len(V), 3))
    for f in F:
        q = V[list(f)]; m = np.cross(q[1] - q[0], q[2] - q[0]); m = m / max(1e-12, np.linalg.norm(m)); a = float(np.clip(m @ unit(*(N * front - E * 0.25 + UP * 0.45)), -1, 1)); c = srgb(ICE) * (1 - abs(a)) + (srgb(ICELT) if a > 0 else srgb(ICEDK)) * abs(a); K[list(f)] = c
    b.add(n, (V, F), None, bone, tint=K, fuse=False, surface="shell")


def ring(c, r, n, z, squash=0.92, q=0.3927):
    return [np.array(c) + (E * math.cos(a) + N * math.sin(a) * squash) * r + UP * z for a in np.linspace(0, 2 * math.pi, n + 1)[:-1] + q]


def shard(p, q, r, n=6, cap=0.3):
    p, q = np.array(p), np.array(q); d = q - p; L = np.linalg.norm(d); d = d / L; s = unit(*np.cross(d, N * 0.9 + UP * 0.2)); t = np.cross(d, s); R = lambda f, w: [p + d * L * f + (s * math.cos(a) + t * math.sin(a)) * r * Q * w for a in np.linspace(0, 2 * math.pi, n + 1)[:-1]]
    return [p + d * L * 0.0] + R(cap * 0.8, 1.0) + R(1 - cap, 0.98) + [q]


def regice(src, out):
    k = Kit(src, coat="shell"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=ICE: b.add(n, s, c, bone); T = lambda L, R, sg=28: tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=9); J = lambda n, s, bone, c, m="skin": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    c = np.array(at(278, 548, 0.0)); Z = lambda y: (548 - y) * Q; body = [c + UP * Z(80)] + ring(c, 98 * Q, 8, Z(152)) + ring(c, 118 * Q, 8, Z(398)) + ring(c, 84 * Q, 8, Z(442)); A("core", hull([c + UP * Z(270) + (np.array(p) - c - UP * Z(270)) * 0.985 for p in body], merge=3)); ice(b, "body", body, "body")
    for n, P in (("horn0", ((196, 184, -0.06), (88, 108, -0.10), 27)), ("horn1", ((190, 236, -0.03), (82, 190, -0.07), 24)), ("horn2", ((338, 170, -0.08), (372, 100, -0.13), 25)), ("horn3", ((346, 250, -0.12), (420, 190, -0.17), 22))):
        ice(b, n, shard(at(*P[0]), at(*P[1]), P[2]), "body")
    for t, top, mid, low, d, FG in (("L", (172, 214), (150, 296), (126, 396), 0.09, ((44, 416), (76, 446), (126, 448))), ("R", (380, 206), (420, 284), (452, 376), 0.03, ((520, 350), (486, 396), (446, 418)))):
        p, m, q = (np.array(at(*x, d)) for x in (top, mid, low)); v = unit(*(q - p)); s = unit(*np.cross(v, N)); u = np.cross(s, v); R = lambda o, w: [o + (s * math.cos(a) + u * math.sin(a) * 0.9) * w * Q for a in np.linspace(0, 2 * math.pi, 7)[:-1]]; ice(b, "arm" + t, R(p, 30) + R(p + (m - p) * 0.5, 52) + R(q - (q - m) * 0.4, 55) + R(q, 26), "arm" + t)
        for i, (x, y) in enumerate(FG):
            o = np.array(low) + (np.array([x, y]) - np.array(low)) * 0.12 + np.array([(i - 1) * 10, 0]) * (1 if t == "L" else -1); ice(b, f"finger{t}{i}", shard(at(*o, d + 0.02), at(x, y, d + 0.03), 13, 6, 0.24), "arm" + t)
    for t, x, y, r, d, tip in (("L", 220, 458, 74, 0.05, (227, 548)), ("R", 346, 444, 66, -0.03, (348, 524))):
        o = np.array(at(x, y, d)); ice(b, "skirt" + t, ring(o, r * Q, 6, 17 * Q, 0.95, 0.2) + ring(o, r * Q * 1.04, 6, -4 * Q, 0.95, 0.2) + ring(o, r * Q * 0.86, 6, -18 * Q, 0.95, 0.2), "leg" + t); ice(b, "spike" + t, ring(o, r * 0.58 * Q, 6, -14 * Q, 0.95, 0.2) + ring(o, r * 0.5 * Q, 6, -24 * Q, 0.95, 0.2) + [np.array(at(*tip, d))], "leg" + t)
    b.build(voxel=0.007, smooth=1, band=0.003, wband=0.02)
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    V, F, _ = k.surfaces[k.name]; tree = BVHTree.FromPolygons(V.tolist(), F); S = []
    for x, y in ((272, 218), (296, 217), (322, 216), (346, 216), (366, 215), (322, 193), (322, 240)):
        h, m, *_ = tree.ray_cast(Vector(at(x, y, 0.6)), Vector(-N)); S.append((np.array(h), unit(*np.array(m))))
    def lay(state):
        w, v = {"Open": (1.0, 1.0), "Shut": (1.05, 0.22), "Squeeze": (0.6, 0.6), "Fierce": (1.15, 0.62), "Smile": (1.05, 0.45)}[state]
        for p, m in S:
            k.decal(p, m, (0.0165 * w, 0.0165 * v), "#7E5C14", eps=0.009, rings=5, segs=28); k.decal(p, m, (0.0135 * w, 0.0135 * v), LIGHT, eps=0.0115, rings=5, segs=28)
    k.eye_states(lay); k.export(out)


if __name__ == "__main__":
    regice(*args())
