# Mega Skeledirge, grown from skeledirge.py through its own function: a great crown of fire on its skull in place of the two
# side flames, its red gone maroon, its ribs in bone white down its back and a tail flame shaped as a guitar's head.
#   blender --background --factory-startup --python sculpts/skeledirgemega.py -- <the export's Skeledirge-Mega.glb> <out.glb>
# A Mega of our own: no picture of it exists but the game's own first sculptor's shape.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import ell, tube, hull, lathe, loop, unit, outward, srgb, args, sibling

m = sibling("skeledirge"); V_ = m.Low(None, m.q, 250, 378, slope=-0.68); at, E, N, Q = V_.at, V_.E, V_.N, m.q; UP = np.array([0, 0, 1.0])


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


FIRE, FIRELT, FIREDK, VIOLET, VIOLETDK, LAV, BONE = "#FA8420", "#FFD23C", "#E2501C", "#A238E0", "#6E22A4", "#C9A6F2", "#F4F2F0"


def own(b):
    c = np.array(at(170, 168, 2)); ring = lambda t, r: (E * math.cos(t) + N * math.sin(t)) * r * Q
    piece(b, "brim", loop([c + ring(t, 38) for t in np.linspace(0, 2 * math.pi, 31)[:-1]], 10 * Q, seg=12, per=1), "head", FIRE, glow=FIRE); piece(b, "coal", ell(c + UP * 4 * Q, (34 * Q, 34 * Q, 20 * Q), sub=4), "head", FIRELT, glow=FIRELT)
    for i in range(10):
        t = 2 * math.pi * i / 10 + 0.2; h = (74, 56)[i % 2]; p = c + ring(t, 37); piece(b, f"tongue{i}", tube([p, p + ring(t, 10) + UP * h * 0.36 * Q, p + ring(t, 13) + UP * h * 0.7 * Q, p + ring(t, 24) + UP * h * Q], [13 * Q, 14 * Q, 9 * Q, 0.8 * Q], seg=16, per=7), "head", VIOLET, glow=VIOLET); piece(b, f"tonguef{i}", tube([p + ring(t, 3) - UP * 2 * Q, p + ring(t, 15) + UP * h * 0.26 * Q, p + ring(t, 17) + UP * h * 0.52 * Q], [13 * Q, 11 * Q, 0.8 * Q], seg=14, per=7), "head", FIRE, glow=FIRE)
    for i, (x, h, r) in enumerate(((0, 118, 19), (-19, 92, 15), (19, 88, 15))): p = c + E * x * Q; piece(b, f"spire{i}", tube([p, p + UP * h * 0.35 * Q + E * 4 * Q, p + UP * h * 0.7 * Q - E * 3 * Q, p + UP * h * Q + E * 5 * Q], [r * Q, r * 1.1 * Q, r * 0.6 * Q, 0.8 * Q], seg=18, per=8), "head", (FIRE, FIREDK, FIREDK)[i], glow=(FIRE, FIREDK, FIREDK)[i]); piece(b, f"spirec{i}", tube([p + N * 11 * Q, p + N * 13 * Q + UP * h * 0.3 * Q, p + N * 6 * Q + UP * h * 0.56 * Q], [r * 0.6 * Q, r * 0.7 * Q, 0.8 * Q], seg=14, per=7), "head", FIRELT, glow=FIRELT)
    p = np.array(at(461, 190, -16)); u = unit(*(UP * 0.92 + E * 0.36)); s = unit(*np.cross(N, u)); w = lambda h, k, t: p + (u * h + s * k) * Q + N * t * Q
    piece(b, "paddle", hull([w(h, k * e, t) for h, k, t in ((-6, 6, 6), (22, 13, 7), (30, 23, 6), (58, 24, 6), (86, 19, 6), (100, 9, 5), (108, 0, 4)) for e in (1, -1) for t in (t, -t)], merge=3), "tail", LAV, glow=LAV); piece(b, "paddlein", hull([w(h, k * e, t) for h, k in ((26, 9), (36, 14), (60, 15), (82, 11), (94, 0)) for e in (1, -1) for t in (8, -8)], merge=3), "tail", VIOLET, glow=VIOLET)
    for i, h in enumerate((38, 58, 78)):
        for e in (1, -1): piece(b, f"peg{i}{e}", tube([w(h, 18 * e, 0), w(h, 33 * e, 0), w(h, 38 * e, 0)], [4 * Q, 4 * Q, 7 * Q], seg=12, per=4), "tail", BONE, "shell")
    X = lambda P: V_.pic(P)[0]; Y = lambda P: V_.pic(P)[1]; ss = m.smoothstep if hasattr(m, "smoothstep") else sibling("latias").smoothstep
    for x in (236, 272, 308, 344, 380): b.paint(lambda P, x=x: ss(1.5, -1.5, np.abs(X(P) - x - 0.16 * (Y(P) - 250)) - np.interp(Y(P), [230, 300, 318], [8, 6, 0])) * (Y(P) < 320), BONE, on=["trunk"])


def bird_only(b, V, fire=m.add_fire):
    """The bird on its snout, without the two flames at the sides of its head."""
    sail = V.sail; V.sail = lambda *a, **kw: None; fire(b, V); V.sail = sail


if __name__ == "__main__":
    m.RED, m.REDDK, m.REDLT = "#94283A", "#5E1626", "#BC4A5A"; m.add_fire = bird_only; grown("skeledirge", own)
