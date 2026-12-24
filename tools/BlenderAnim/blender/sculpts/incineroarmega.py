# Mega Incineroar, grown from incineroar.py through its own function: broader in the arms, a champion's belt with a great
# gold plate bearing a paw, tall flames rising behind it from the band and red bracers studded with gold.
#   blender --background --factory-startup --python sculpts/incineroarmega.py -- <the export's Incineroar-Mega.glb> <out.glb>
# A Mega of our own: no picture of it exists but the game's own first sculptor's shape.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import ell, tube, hull, lathe, loop, unit, outward, srgb, args, sibling

m = sibling("incineroar"); at, E, N, Q = m.V, m.V.E, m.V.N, m.q; UP = np.array([0, 0, 1.0])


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


DARK, GOLD, GOLDDK, FIRE, FIRELT, FIREDK, RED = "#201C22", "#F4C83A", "#B98A1C", "#F2701E", "#FFC23C", "#C8321C", "#E0303A"


def own(b):
    n = 40; c = lambda a, Y, k=1.0: np.array(at(227 + 41 * k * math.sin(a), Y, -0.010 + 0.066 * k * math.cos(a)))
    for i, y in enumerate((350, 359, 368)): piece(b, f"band{i}", loop([c(2 * math.pi * j / n, y, 1.06) for j in range(n)], 7.5 * Q, seg=10, per=1), "body", DARK, "leather")
    O = unit(*(N - E * 0.30 + UP * 0.06)); p = np.array(at(214, 359, -0.010)) + O * 0.078; piece(b, "plate", lathe(p, O, [(0, -0.01), (31 * Q, -0.01), (33 * Q, 0.0), (30 * Q, 5 * Q), (25 * Q, 5 * Q), (23 * Q, 3 * Q), (0, 4 * Q)], seg=40), "body", GOLD, "metal"); u = unit(*np.cross(UP, O)); w = np.cross(O, u); disc = lambda x, y, r, h=4.0: ell(p + (u * x + w * y) * Q + O * h * Q, (r * Q,) * 3, sub=3)
    piece(b, "pawpad", ell(p - w * 6 * Q + O * 2.5 * Q, (9 * Q, 5 * Q, 7.5 * Q), rot=(0, 0, math.degrees(math.atan2(O[0], -O[1]))), sub=4), "body", DARK)
    for i, (x, y) in enumerate(((-11, 5), (-4, 11), (4, 11), (11, 5))): piece(b, f"pawtoe{i}", disc(x, y, 3.8, 3), "body", DARK)
    for s in (1, -1): a = math.radians(-17 + 52 * s); v = unit(*(N * math.cos(a) + E * math.sin(a))); piece(b, f"sideplate{s}", lathe(c(a, 359, 1.10), v, [(0, 0), (13 * Q, 0), (15 * Q, 4 * Q), (11 * Q, 9 * Q), (0, 10 * Q)], seg=28), "body", GOLD, "metal"); piece(b, f"sidegem{s}", ell(c(a, 359, 1.10) + v * 9 * Q, (6 * Q,) * 3, sub=3), "body", RED, "shell")
    for i in range(15):
        a = math.radians(74 + 212 * i / 14); v = N * math.cos(a) + E * math.sin(a); h = (92, 58, 112, 70, 100)[i % 5]; r = c(a, 348, 1.10); piece(b, f"flameb{i}", tube([r, r + v * 12 * Q + UP * h * 0.35 * Q, r + v * 9 * Q + UP * h * 0.7 * Q + E * 5 * Q * (-1) ** i, r + v * 20 * Q + UP * h * Q], [11 * Q, 14 * Q, 9 * Q, 0.8 * Q], seg=16, per=7), "body", (FIRE, FIREDK, FIRE)[i % 3], glow=(FIRE, FIREDK, FIRE)[i % 3])
        if i % 2 == 0: piece(b, f"flamec{i}", tube([r + v * 7 * Q, r + v * 20 * Q + UP * h * 0.28 * Q, r + v * 20 * Q + UP * h * 0.6 * Q], [8 * Q, 9 * Q, 0.8 * Q], seg=14, per=7), "body", FIRELT, glow=FIRELT)
    for t, L in (("armR", ((309, 182, 0.092), (316, 146, 0.103), 23, 17)), ("armL", ((160, 306, 0.016), (170, 330, 0.062), 24, 19))):
        a, z = np.array(at(*L[0])), np.array(at(*L[1])); d = unit(*(z - a)); ln = np.linalg.norm(z - a); piece(b, "bracer" + t, lathe(a, d, [(L[2] * 0.8 * Q, 0), ((L[2] + 3) * Q, 2 * Q), ((L[2] + 1) * Q, 7 * Q), ((L[3] + 1) * Q, ln - 6 * Q), ((L[3] + 4) * Q, ln - 2 * Q), (L[3] * 0.8 * Q, ln)], seg=32), t, RED, "leather"); x = unit(*np.cross(d, UP)); y = np.cross(d, x)
        for i in range(6): e = x * math.cos(i * math.pi / 3) + y * math.sin(i * math.pi / 3); piece(b, f"stud{t}{i}", ell(a + d * ln * 0.5 + e * ((L[2] + L[3]) / 2 + 2) * Q, (4.5 * Q,) * 3, sub=3), t, GOLD, "metal")


if __name__ == "__main__":
    for t in ("armR", "armL"): m.LIMBS[t] = [(x, y, d, w * 1.13) for x, y, d, w in m.LIMBS[t]]
    m.add_belt = lambda b: None; grown("incineroar", own)
