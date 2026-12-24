# Mega Samurott, grown from samurott.py through its own function: its coat gone navy and its shells to steel, a tall crescent
# of gold on the helm, plates of armour on shoulder and flank and its two seamitars half drawn.
#   blender --background --factory-startup --python sculpts/samurottmega.py -- <the export's Samurott-Mega.glb> <out.glb>
# A Mega of our own: no picture of it exists but the game's own first sculptor's shape.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import ell, tube, hull, lathe, loop, unit, outward, srgb, args, sibling

m = sibling("samurott"); at, E, N, Q = m.at, unit(*m.B.E), m.B.N, m.Q; UP = np.array([0, 0, 1.0])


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


GOLD, GOLDDK, STEEL, STEELDK, CREAM, CORD = "#F2C23C", "#B4862A", "#AEBBCB", "#76849A", "#E9DDB4", "#A8323C"
SWAP = {"#E6D094": STEEL, "#D3BA78": "#8E9BAF", "#DDC686": "#9FACBF", "#B99C5C": STEELDK}


def armour(b, n, x, y, z, s, tilt, w=44):
    """Three plates one under another on the side s, each edged below."""
    for i in range(3):
        c = np.array(at(x + tilt * i, y + 25 * i, z)) + N * s * (0.008 * i); O = unit(*(N * s + UP * 0.28)); u = unit(*np.cross(UP, O)); v = np.cross(O, u)
        for nm, k, dy, th, col in (("e", 1.05, -4, 9, GOLD if i == 2 else CREAM), ("p", 1.0, 0, 12, STEEL if i % 2 == 0 else "#97A5B8")): W = w * (1 - 0.10 * i) * k; piece(b, f"{n}{nm}{i}", hull([c + (u * a * W + v * (h + dy)) * Q + O * t * th * Q for a, h, t in ((-1, 12, 0), (-0.94, -12, 0), (-0.5, -19, 0.2), (0, -22, 0.3), (0.5, -19, 0.2), (0.94, -12, 0), (1, 12, 0), (-0.6, 10, 0.8), (0.6, 10, 0.8), (0, 12, 1), (-0.5, -8, 0.9), (0.5, -8, 0.9), (0, -10, 1.1), (0, 0, -0.8))], merge=3), "body", col, "metal")


def own(b):
    F = unit(*(-E * 0.78 + N * 0.52 + UP * 0.12)); s_ = unit(*np.cross(UP, F)); c = np.array(at(168, 104, 0.092)); piece(b, "brow", lathe(c, F, [(0, 0), (20 * Q, 0), (22 * Q, 5 * Q), (17 * Q, 10 * Q), (12 * Q, 9 * Q), (0, 12 * Q)], seg=32), "head", GOLD, "metal")
    for s in (1, -1): piece(b, f"crescent{s}", tube([c + F * 5 * Q + (s_ * s * a + UP * h) * Q for a, h in ((4, 8), (40, 22), (70, 62), (76, 112), (56, 160))], [9 * Q, 13 * Q, 13 * Q, 9 * Q, 0.9 * Q], seg=20, per=9), "head", GOLD, "metal")
    armour(b, "shN", 266, 258, 0.142, 1, 8, 62); armour(b, "shF", 262, 262, -0.094, -1, 8, 62); armour(b, "flN", 374, 266, 0.020, 1, 6, 50); armour(b, "flF", 364, 268, -0.192, -1, 6, 50)
    for t, d, bn in (("N", 0.170, "legL"), ("F", -0.120, "legR")):
        a, z = np.array(at(352, 430, d)), np.array(at(312, 296, d + 0.012 * (1 if d > 0 else -1))); x = unit(*(z - a)); piece(b, "sheath" + t, tube([a, a + (z - a) * 0.5 - E * 6 * Q, z], [6 * Q, 13 * Q, 14 * Q], seg=18, per=8), "body", STEELDK, "metal"); piece(b, "blade" + t, kite(z - x * 8 * Q, z + x * 92 * Q - E * 22 * Q, 13 * Q, N, 5 * Q, 0.4), "body", CREAM, "shell"); piece(b, "guard" + t, lathe(z - x * 4 * Q, x, [(0, 0), (20 * Q, 0), (20 * Q, 7 * Q), (0, 7 * Q)], seg=24), "body", GOLD, "metal")
        for i, f in enumerate((0.3, 0.62)): piece(b, f"cord{t}{i}", lathe(a + (z - a) * f - E * 5 * Q, x, [(0, -4 * Q), (14.5 * Q, -4 * Q), (14.5 * Q, 4 * Q), (0, 4 * Q)], seg=20), "body", CORD, "cloth")


if __name__ == "__main__":
    m.BLUE, m.BLUELT, m.NAVY = "#2A3C6A", "#4E659C", "#18223F"; e_ = m.L_.eyes; m.L_.eyes = lambda *a, **kw: e_(*a[:7], "#6F86BA", **kw); grown("samurott", own, (), {**SWAP, "#2E6AB4": "#2A3C6A"})
