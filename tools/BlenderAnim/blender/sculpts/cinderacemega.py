# Mega Cinderace, grown from cinderace.py through its own function: crimson for its red, its ears turned to flame past
# their middles, its ruff a white scarf with two long tails streaming behind, a captain's band of gold on its arm and a
# ball of fire on the sole that is about to strike.
#   blender --background --factory-startup --python sculpts/cinderacemega.py -- <the export's Cinderace-Mega.glb> <out.glb>
# A Mega of our own: no picture of it exists but the game's own first sculptor's shape.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import ell, tube, hull, lathe, unit, outward, srgb, args, sibling

m = sibling("cinderace"); L_ = sibling("latias"); B, Q, at, E, N, UP = m.B, m.Q, m.at, unit(*m.E), m.N, m.UP


def T(L, R, sg=24): return tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=9)


def grown(fn, own=None, skip=()):
    """The base sculpted by its own function, without the parts whose names begin as skip says, own(k)'s laid on it last."""
    Bird = m.g.Bird; add, build = Bird.add, Bird.build; Bird.add = lambda s, n, *a, **kw: None if n.startswith(tuple(skip)) and not getattr(s, "own", 0) else add(s, n, *a, **kw)

    def last(s, *a, **kw):
        if own and not kw.get("name"): s.own = 1; own(s.k)
        return build(s, *a, **kw)
    Bird.build = last; getattr(m, fn)(*args())


def piece(k, n, s, bone, c, sf="skin", glow=None): k.bird.add(n, outward(s), c, bone, fuse=False, surface=None if glow else sf, glow=glow)


m.RED, m.REDLT, m.REDDK = "#B4203A", "#DC5468", "#741026"
FIRE, FIRELT, FIREDK, WHITE, SHADE, GOLD = "#F2762A", "#FFC84A", "#C8341E", "#F4F4F6", "#CDD0DA", "#F2C840"


def own(k):
    b = k.bird
    for i, (L, R) in enumerate((([(196, 134, 0.006), (187, 92, 0.004), (166, 50, -0.006), (118, 26, -0.020)], [26, 27, 18, 0.9]), ([(312, 118, -0.016), (284, 74, -0.016), (238, 42, -0.024), (180, 34, -0.034)], [25, 26, 17, 0.9]))):
        piece(k, f"earfire{i}", T(L, R), "head", FIRE, glow=FIRE); piece(k, f"earheart{i}", T([(x + 2, y + 2, z + 0.019) for x, y, z in L[:3]] + [(L[3][0] + 22, L[3][1] + 4, L[3][2] + 0.008)], [3, 14, 9, 0.9]), "head", FIRELT, glow=FIRELT)
    for i, L in enumerate(([(190, 112, 0.0), (170, 92, -0.002), (146, 92, -0.006)], [(200, 140, 0.0), (176, 128, -0.004), (156, 134, -0.010)], [(296, 84, -0.02), (290, 54, -0.02), (268, 28, -0.026)])): piece(k, f"tongue{i}", T(L, [14, 10, 0.9]), "head", FIREDK, glow=FIREDK)
    piece(k, "crestfire", T([(286, 190, 0.052), (272, 150, 0.048), (240, 116, 0.036), (214, 78, 0.026)], [16, 22, 16, 0.9]), "head", FIREDK, "hair")
    c = np.array(at(288, 266, 0.0)); piece(k, "scarf", tube([c + (E * -1 * math.cos(a) * 25 + N * math.sin(a) * 25) * Q + UP * 3 * math.sin(a * 2) * Q for a in np.linspace(0, 2 * math.pi, 29)], [11.5 * Q] * 29, seg=16, per=1), "body", WHITE, "cloth")
    for i, (L, R) in enumerate((([(266, 262, -0.036), (226, 262, -0.060), (180, 284, -0.070), (128, 270, -0.066), (84, 288, -0.060)], [8, 15, 17, 16, 5]), ([(266, 268, -0.040), (232, 286, -0.068), (196, 322, -0.080), (150, 322, -0.078), (112, 346, -0.070)], [8, 14, 16, 14, 5]))):
        P = [at(*p) for p in L]; sibling("hydreigon").B = B; piece(k, f"scarftail{i}", m.squash(tube(P, [r * Q for r in R], seg=20, per=9), P, 0.42), "body", (WHITE, SHADE)[i], "cloth")
    a, z = np.array(at(248, 270, -0.031)), np.array(at(226, 257, -0.037)); d = unit(*(z - a)); u = unit(*np.cross(d, UP)); w = np.cross(d, u); piece(k, "band", tube([(a + z) / 2 + (u * math.cos(t) + w * math.sin(t)) * 13.5 * Q for t in np.linspace(0, 2 * math.pi, 25)], [6.5 * Q] * 25, seg=12, per=1), "armL", GOLD, "metal")
    f = (372, 226, 0.120); piece(k, "ball", ell(at(*f), (30 * Q,) * 3, sub=4), "legR", FIRE, glow=FIRE); piece(k, "ballheart", ell(np.array(at(*f)) + N * 11 * Q - UP * 2 * Q, (22 * Q,) * 3, sub=4), "legR", FIRELT, glow=FIRELT)
    for i, (x, y, u_, v, r) in enumerate(((356, 208, 346, 164, 13), (374, 202, 378, 150, 15), (392, 212, 412, 176, 12), (346, 226, 328, 200, 10), (398, 230, 424, 214, 10))): piece(k, f"lick{i}", T([(x, y, f[2]), ((x + u_) / 2 + 4, (y + v) / 2, f[2]), (u_, v, f[2])], [r, r * 0.7, 0.9]), "legR", (FIRE, FIREDK)[i % 2], glow=(FIRE, FIREDK)[i % 2])


if __name__ == "__main__":
    grown("cinderace", own)
