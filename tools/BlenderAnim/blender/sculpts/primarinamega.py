# Mega Primarina, grown from primarina.py through its own function: her hair a long train that falls to the ground behind
# her in two teal waves with a pink strand and pearls, a tiara of coral for her star, her fluke a fan of five blue lobes
# and a ring of floating spheres of water about her.
#   blender --background --factory-startup --python sculpts/primarinamega.py -- <the export's Primarina-Mega.glb> <out.glb>
# A Mega of our own: no picture of it exists but the game's own first sculptor's shape.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import ell, tube, hull, lathe, loop, unit, outward, srgb, args, sibling

m = sibling("primarina"); at, E, N, Q = m.at, m.V.E, m.V.N, m.q; UP = np.array([0, 0, 1.0])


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


SEA, SEADK, SEALT, PINK, PINKDK, PEARL, WATER, BLUE, BLUEDK, PALE = "#5CD2DC", "#36A8BA", "#96ECF0", "#F48CB4", "#D45E8C", "#FAF6F2", "#C4ECFA", "#2476E0", "#1450AE", "#BFE0FA"


def own(b):
    for s in (1, -1):
        G = [(236, 172, 10 * s), (270, 140, 26 * s), (326, 146, 40 * s), (366, 206, 48 * s), (376, 286, 52 * s), (380, 366, 56 * s), (404, 438, 60 * s), (446, 486, 62 * s)]; piece(b, f"train{s}", T(G, [16, 33, 42, 42, 41, 41, 34, 1], 30), "head", (SEA, "#54C6D2")[s < 0], "hair"); H = [(x + 6, y - 5, d + s * 33) for x, y, d in G[1:-1]]; piece(b, f"strand{s}", T(H, [6, 13, 14, 14, 13, 2], 18), "head", PINK, "hair")
        S = np.array(m.spline([(x + 4, y - 2, d + s * 12) for x, y, d in H], n=11))
        for i, p in enumerate(S[1:-1]): piece(b, f"pearlt{s}{i}", ell(at(*p), ((8 - 0.35 * i) * Q,) * 3, sub=3), "head", PEARL, "shell")
        for i, (x, y, u, v) in enumerate(((392, 300, 430, 330), (398, 360, 440, 380), (366, 420, 372, 482), (340, 380, 332, 450))): piece(b, f"curlt{s}{i}", T([(x - 14, y - 26, 52 * s), (x, y, 56 * s), (u, v, 62 * s)], [18, 16, 0.8]), "head", SEADK if i % 2 else SEA, "hair")
    c = (221, 150, 22)
    for i, (u, v, d, r) in enumerate(((196, 118, 22, 6), (206, 98, 26, 7), (222, 84, 30, 8), (240, 96, 30, 7), (254, 116, 28, 6))): piece(b, f"coral{i}", T([(c[0] + (u - c[0]) * 0.3, c[1] + 2, c[2] + 4), ((c[0] + u) / 2 + 2, (c[1] + v) / 2, (c[2] + d) / 2 + 4), (u, v, d)], [r, r * 0.8, r * 0.45]), "head", (PINK, PINKDK)[i % 2], "shell"); x, y = (c[0] + u) / 2 + 2, (c[1] + v) / 2; piece(b, f"twig{i}", T([(x, y, d), (x + (10 if u > 221 else -10), y - 10, d + 3)], [r * 0.65, r * 0.4], 12), "head", PINK, "shell")
    for i, (u, v, d) in enumerate(((66, 470, 84), (92, 494, 96), (136, 499, 104), (182, 494, 100), (222, 470, 84))): a = np.array(at(142, 428, 62)); z = np.array(at(u, v, d)); f = unit(*(N * 0.8 + UP * 0.5)); piece(b, f"lobe{i}", kite(a, z, 25 * Q, f, 8 * Q, 0.66), "tail", (BLUE, BLUEDK)[i % 2]); piece(b, f"lobetip{i}", kite(a + (z - a) * 0.62, z + (z - a) * 0.03, 17 * Q, f, 9.5 * Q, 0.5), "tail", PALE)
    n = 10; r = 150; o = np.array(at(244, 306, 0)); ring = [o + (E * math.cos(2 * math.pi * i / 60) + N * math.sin(2 * math.pi * i / 60)) * r * Q + UP * 13 * math.sin(4 * math.pi * i / 60) * Q for i in range(60)]; piece(b, "thread", loop(ring, 1.8 * Q, seg=8, per=1), "body", WATER, glow=WATER)
    for i in range(n): piece(b, f"water{i}", ell(ring[i * 6], ((15, 10)[i % 2] * Q,) * 3, sub=4), "body", (WATER, "#8FD4F2")[i % 2], glow=(WATER, "#8FD4F2")[i % 2])


if __name__ == "__main__":
    m.add_hair = lambda *a, **kw: None; grown("primarina", own, ("star", "fluke", "web"))
