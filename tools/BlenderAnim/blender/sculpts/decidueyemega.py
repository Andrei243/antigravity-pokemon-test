# Mega Decidueye, grown from decidueye.py through its own function: eyes and stitches lit a ghostly teal, two leaves for
# ears on its cowl, a cape of quills that falls behind it and fans out over the ground with glowing tips, and a bow of
# vine strung with light held before its breast.
#   blender --background --factory-startup --python sculpts/decidueyemega.py -- <the export's Decidueye-Mega.glb> <out.glb>
# A Mega of our own: no picture of it exists but the game's own first sculptor's shape.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import ell, tube, hull, lathe, loop, unit, outward, srgb, args, sibling

m = sibling("decidueye"); at, E, N, Q = m.at, m.V.E, m.V.N, m.q; UP = np.array([0, 0, 1.0])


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


TEAL, VINE, VINEDK, QUILL, QUILLDK, LEAF, LEAFDK = "#4CF0DC", "#3F7A3A", "#28502A", "#B07A46", "#7A5230", "#17805A", "#0B4A38"


def own(b):
    F = unit(*(N + UP * 0.3))
    for i, (x, y, u, v, d) in enumerate(((314, 196, 288, 132, 0.030), (352, 196, 380, 134, 0.010))): piece(b, f"earleaf{i}", kite(at(x, y, d), at(u, v, d - 0.02), 15 * Q, N, 6 * Q), "head", LEAF, "leaf"); piece(b, f"earvein{i}", kite(at(x, y - 6, d + 0.006), at((x + u * 3) / 4, (y + v * 3) / 4, d - 0.006), 6 * Q, N, 6 * Q), "head", LEAFDK, "leaf")
    piece(b, "peak", hull([at(*p) for p in ((304, 214, 0.075), (358, 214, 0.055), (330, 196, 0.080), (331, 232, 0.128), (318, 222, 0.112), (344, 222, 0.106), (331, 208, 0.060))], merge=4), "head", LEAFDK, "leaf")
    for i in range(11):
        t = i / 10; x0, x1 = 286 + 46 * t, 212 + 190 * t; y1 = 446 + 16 * math.sin(math.pi * t); d1 = -0.105 - 0.075 * math.sin(math.pi * t); a, z = np.array(at(x0, 286, -0.045 - 0.012 * math.sin(math.pi * t))), np.array(at(x1, y1, d1)); f = unit(*(-N + E * (t - 0.5) * 1.4)); piece(b, f"quillc{i}", kite(a, z, 21 * Q, f, 6 * Q, 0.62), "body", (QUILL, QUILLDK)[i % 2], "fur"); d = unit(*(z - a)); piece(b, f"tip{i}", kite(z - d * 34 * Q, z + d * 12 * Q, 9 * Q, f, 7.5 * Q, 0.5), "body", TEAL, glow=TEAL)
    piece(b, "mantle", T([(286, 280, -0.030), (308, 274, -0.066), (334, 282, -0.050)], [17, 24, 17]), "body", LEAF, "leaf")
    G = [(258, 190, 0.150), (232, 214, 0.182), (222, 258, 0.196), (230, 306, 0.206), (222, 352, 0.196), (234, 396, 0.182), (262, 418, 0.150)]; piece(b, "bow", T(G, [3, 7, 8, 9.5, 8, 7, 3]), "wingL", VINE, "leaf"); piece(b, "bowstring", T([G[0], ((G[0][0] + G[-1][0]) / 2 + 6, 304, 0.150), G[-1]], [1.8] * 3, 8), "wingL", TEAL, glow=TEAL)
    for i, (x, y, d, u, v) in enumerate(((232, 214, 0.182, 206, 194), (222, 258, 0.196, 196, 268), (222, 352, 0.196, 196, 340), (234, 396, 0.182, 208, 414))): piece(b, f"bowleaf{i}", kite(at(x, y, d), at(u, v, d + 0.012), 9 * Q, N, 3 * Q), "wingL", (LEAF, VINEDK)[i % 2], "leaf")


if __name__ == "__main__":
    m.EMBER = m.ORANGE = TEAL; m.ORANGEDK = "#1FA698"; grown("decidueye", own)
