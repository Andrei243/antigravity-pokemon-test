# Mega Quaquaval, grown from quaquaval.py through its own function: its crest fanned into nine great plumes round the
# back of its head, blue and teal by turns with an orange eye in each, a skirt of long feathers about its hips and two
# streamers of water beads from its wrists to the ground.
#   blender --background --factory-startup --python sculpts/quaquavalmega.py -- <the export's Quaquaval-Mega.glb> <out.glb>
# A Mega of our own: no picture of it exists but the game's own first sculptor's shape.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import ell, tube, hull, lathe, unit, outward, srgb, args, sibling

m = sibling("quaquaval"); L_ = sibling("latias"); B, Q, at, E, N, UP = m.B, m.Q, m.at, unit(*m.E), m.N, m.UP


def T(L, R, sg=24): return tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=9)


def grown(fn, own=None, skip=()):
    """The base sculpted by its own function, without the parts whose names begin as skip says, own(k)'s laid on it last."""
    Bird = m.g.Bird; add, build = Bird.add, Bird.build; Bird.add = lambda s, n, *a, **kw: None if n.startswith(tuple(skip)) and not getattr(s, "own", 0) else add(s, n, *a, **kw)

    def last(s, *a, **kw):
        if own and not kw.get("name"): s.own = 1; own(s.k)
        return build(s, *a, **kw)
    Bird.build = last; getattr(m, fn)(*args())


def piece(k, n, s, bone, c, sf="skin", glow=None): k.bird.add(n, outward(s), c, bone, fuse=False, surface=None if glow else sf, glow=glow)


TEAL, TEALDK, EYE = "#2FA8B4", "#1E7482", "#F0742C"


def own(k):
    b = k.bird; c = np.array(at(252, 96, -0.012)); F = unit(*(N * 0.80 + E * 0.42)); u = unit(*np.cross(UP, F)); w = np.cross(F, u)
    for i in range(9):
        a = math.radians(-12 + 204 * i / 8); v = u * math.cos(a) + w * math.sin(a); s = np.cross(F, v); ln = (96 + 14 * math.sin(math.radians(204 * i / 8))) * Q; back = -F * (0.010 + 0.006 * (i % 2)); col = (m.BLUE, TEAL)[i % 2]
        out = lambda f, z, wd: [c + back + v * ln * x * f + s * y * wd * Q + F * (z - 0.020 * x) for x, y in ((0.12, 0.35), (0.12, -0.35), (0.6, 0.8), (0.6, -0.8), (0.86, 1.0), (0.86, -1.0), (1.02, 0.62), (1.02, -0.62), (1.10, 0.0))]
        piece(k, f"fanplume{i}", hull(out(1.0, 0.005, 20) + out(1.0, -0.005, 20), merge=2), "head", col, "fur"); piece(k, f"fanvein{i}", hull(out(0.80, 0.0085, 9) + out(0.80, -0.0085, 9), merge=2), "head", (m.BLUELT, m.SKY)[i % 2], "fur"); piece(k, f"faneye{i}", ell(c + back + v * ln * 0.88 - F * 0.0176, (11 * Q, 11 * Q, 11 * Q), sub=3), "head", EYE); piece(k, f"fanpupil{i}", ell(c + back + v * ln * 0.88 - F * 0.0176 + F * 6 * Q, (6.5 * Q,) * 3, sub=3), "head", m.BLUEDK)
    h = np.array(at(222, 262, -0.004))
    for i in range(12):
        a = 2 * math.pi * i / 12; v = E * math.cos(a) + N * math.sin(a); P = [h + v * 34 * Q + UP * 8 * Q, h + v * 58 * Q - UP * 22 * Q, h + v * 72 * Q - UP * 66 * Q, h + v * 76 * Q - UP * (112 + 10 * (i % 2)) * Q]; piece(k, f"skirt{i}", tube(P, [10 * Q, 16 * Q, 17 * Q, 0.9 * Q], seg=18, per=8), "body", (m.BLUE, TEAL)[i % 2], "fur"); piece(k, f"skirteye{i}", ell(P[2] + v * 14 * Q - UP * 14 * Q, (6 * Q, 6 * Q, 8 * Q), sub=3), "body", EYE if i % 2 else m.SKY)
    for t, bn, L in (("R", "wingR", [(352, 218, 0.090), (396, 262, 0.110), (406, 326, 0.116), (384, 388, 0.108), (404, 448, 0.100), (438, 486, 0.096)]), ("L", "wingL", [(334, 278, -0.030), (352, 330, -0.060), (336, 384, -0.080), (352, 436, -0.090), (386, 478, -0.092)])):
        S = np.array(m.C.spline(L, per=12)); g = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(S[:, :2], axis=0), axis=1))]); n = int(g[-1] / 17)
        for i in range(n): p = [np.interp(g[-1] * i / (n - 1), g, S[:, j]) for j in range(3)]; r = 11.5 - 4.5 * i / n + (2 if i % 2 else 0); piece(k, f"bead{t}{i}", ell(at(*p), (r * Q,) * 3, sub=3), bn, (m.SKY, "#D6F6FC")[i % 2], "plastic")


if __name__ == "__main__":
    grown("quaquaval", own, ("wave", "plume", "fan", "trail"))
