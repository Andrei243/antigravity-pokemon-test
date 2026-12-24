# Mega Rillaboom, grown from rillaboom.py through its own function: a great log of a drum strapped across its back with
# vines, its mane spread over its shoulders and a branch with a ball of leaves in each fist.
#   blender --background --factory-startup --python sculpts/rillaboommega.py -- <the export's Rillaboom-Mega.glb> <out.glb>
# A Mega of our own: no picture of it exists but the game's own first sculptor's shape.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import ell, tube, hull, lathe, loop, unit, outward, srgb, args, sibling

m = sibling("rillaboom"); at, E, N, Q = m.at, m.E, m.N, m.Q; UP = np.array([0, 0, 1.0])


def T(L, R, sg=24): return tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=9)


def grown(fn, own, skip=(), recolour={}):
    """The base sculpted by its own function, without the parts whose names begin as skip says, own(b)'s laid on it last."""
    Bird, Kit = m.lx.Beast if hasattr(m, "lx") else m.g.Bird, m.Kit; add, build, kadd = Bird.add, Bird.build, Kit.add; Bird.add = lambda s, n, *a, **kw: None if n.startswith(tuple(skip)) and not getattr(s, "own", 0) else add(s, n, *a, **kw)
    Kit.add = lambda s, n, sh, c, *a, **kw: kadd(s, n, sh, recolour.get(c, c) if isinstance(c, str) else c, *a, **kw)

    def last(s, *a, **kw):
        if kw.get("name") and not kw["name"].startswith("eyes") and not any(p["fuse"] for p in s.k.parts): return None
        if not kw.get("name") and not getattr(s, "own", 0): s.own = 1; own(s)
        return build(s, *a, **kw)
    Bird.build = last; getattr(m, fn)(*args())


def piece(b, n, s, bone, c, sf="skin", glow=None): b.add(n, outward(s), c, bone, fuse=False, **(dict(glow=glow) if glow else dict(surface=sf)))


def kite(a, z, w, F, th, wide=0.42):
    """A leaf or a blade from a to z, w its half breadth, F the way its face looks, th half its thickness."""
    a, z = np.array(a, float), np.array(z, float); d = z - a; s = unit(*np.cross(F, d)); F = unit(*np.cross(d, s)); c = a + d * wide
    return hull([a + s * w * 0.3, a - s * w * 0.3, c + s * w, c - s * w, a + d * 0.72 + s * w * 0.72, a + d * 0.72 - s * w * 0.72, c + F * th, c - F * th, a + F * th * 0.6, a - F * th * 0.6, z], merge=4)


BARK, BARKDK, FACE, RING, MOSS, VINE = "#8A5A34", "#5E3A20", "#E6CC94", "#4A2E1C", "#4E9A48", "#3C7434"; G3 = (m.GREEN, m.GREENDK, m.GREENLT)


def own(b):
    a, z = np.array(at(136, 158, -0.130)), np.array(at(398, 146, -0.130)); d = unit(*(z - a)); ln = np.linalg.norm(z - a); piece(b, "drum", lathe(a, d, [(0, 4 * Q), (44 * Q, 4 * Q), (46 * Q, 0), (58 * Q, 0), (60 * Q, 8 * Q), (55 * Q, 20 * Q), (54 * Q, ln / 2), (55 * Q, ln - 20 * Q), (60 * Q, ln - 8 * Q), (58 * Q, ln), (46 * Q, ln), (44 * Q, ln - 4 * Q), (0, ln - 4 * Q)], seg=44), "body", BARK, "leather"); x = unit(*np.cross(d, UP)); y = np.cross(d, x)
    for i, (o, v) in enumerate(((a, -d), (z, d))):
        for j, (r, h, c) in enumerate(((45, 1.0, FACE), (30, 2.2, RING), (26, 3.4, "#D8B878"), (12, 4.6, RING), (8.5, 5.8, FACE))): piece(b, f"face{i}{j}", lathe(o - v * 4 * Q, v, [(0, 0), (r * Q, 0), (r * Q, h * Q), (0, h * Q)], seg=36), "body", c, "leather")
    for i, f in enumerate((0.16, 0.5, 0.84)): piece(b, f"hoop{i}", loop([a + d * ln * f + (x * math.cos(t) + y * math.sin(t)) * 55.5 * Q for t in np.linspace(0, 2 * math.pi, 37)[:-1]], 5.5 * Q, seg=10, per=1), "body", BARKDK, "leather")
    for i in range(16): t = math.radians(38 + 104 * ((i * 7) % 16) / 15); o = (x * math.cos(t) + y * math.sin(t)); o = o if o @ UP > 0 else -o; m.leaf(b, f"moss{i}", a + d * ln * (0.08 + 0.84 * i / 15) + o * 53 * Q, d * (-1) ** i * 0.8 + o * 0.5, o, 42 * Q, 20 * Q, "body", G3[i % 3])
    for i, L in enumerate(([(196, 128, -0.076), (184, 136, 0.020), (196, 172, 0.100), (240, 226, 0.150), (296, 270, 0.132), (334, 300, 0.066)], [(330, 128, -0.076), (344, 138, 0.010), (330, 176, 0.098), (286, 224, 0.154), (232, 268, 0.136), (200, 298, 0.070)])): piece(b, f"harness{i}", T(L, [7] * 6, 14), "body", VINE, "leaf")
    for i, t in enumerate(range(5)): v = E * math.cos(t * 1.257) + UP * math.sin(t * 1.257); m.leaf(b, f"knot{i}", at(264, 246, 0.160), v + N * 0.2, N, 30 * Q, 18 * Q, "body", G3[i % 3])
    for s, X0 in ((-1, 176), (1, 346)):
        for i in range(11): t = i / 10; ph = t * 3.0 - 0.5; o = unit(*(E * s * 0.8 + N * math.cos(ph) + UP * 0.6)); p = np.array(at(X0 + 14 * s * math.sin(ph + 0.5), 158 + 12 * (i % 2), 0.0)) + N * 52 * math.cos(ph) * Q + UP * 6 * Q; m.leaf(b, f"pad{s}{i}", p, E * s * 0.95 - UP * 0.7 + N * 0.45 * math.cos(ph), o, 62 * Q, 28 * Q, "body", G3[i % 3])
    for s, bn, L in ((-1, "armL", [(104, 480, 0.200), (88, 410, 0.212), (62, 334, 0.206), (52, 300, 0.200)]), (1, "armR", [(418, 480, 0.205), (436, 408, 0.216), (464, 334, 0.210), (474, 300, 0.204)])):
        piece(b, f"stick{s}", T(L, [10, 10, 11, 12], 16), bn, BARK, "leather"); c = np.array(at(*L[-1])) + UP * 12 * Q; piece(b, f"ballcore{s}", ell(c, (22 * Q,) * 3, sub=4), bn, m.GREENDK, "leaf")
        for i in range(20): h = 1 - 1.9 * (i + 0.5) / 20; t = i * 2.4; o = np.array([math.sqrt(1 - h * h) * math.cos(t), math.sqrt(1 - h * h) * math.sin(t), h]); m.leaf(b, f"ball{s}{i}", c + o * 18 * Q, unit(*np.cross(o, (0.3, 0.2, 1))) * 0.6 + o * 0.7 + UP * 0.2, o, 26 * Q, 16 * Q, bn, G3[i % 3])


if __name__ == "__main__":
    grown("rillaboom", own)
