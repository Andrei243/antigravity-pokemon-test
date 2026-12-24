# Mega Inteleon, grown from inteleon.py through its own function: the crest swept back into a great yellow hood with a
# paler lobe at each side, the tails of a dark blue coat hung from a teal band at its waist, and a scope over one eye.
#   blender --background --factory-startup --python sculpts/inteleonmega.py -- <the export's Inteleon-Mega.glb> <out.glb>
# A Mega of our own: no picture of it exists but the game's own first sculptor's shape.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import ell, tube, hull, lathe, unit, outward, srgb, args, sibling

m = sibling("inteleon"); L_ = sibling("latias"); B, Q, at, E, N, UP = m.B, m.Q, m.at, unit(*m.E), m.N, m.UP


def T(L, R, sg=24): return tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=9)


def grown(fn, own=None, skip=()):
    """The base sculpted by its own function, without the parts whose names begin as skip says, own(k)'s laid on it last."""
    Bird = m.g.Bird; add, build = Bird.add, Bird.build; Bird.add = lambda s, n, *a, **kw: None if n.startswith(tuple(skip)) and not getattr(s, "own", 0) else add(s, n, *a, **kw)

    def last(s, *a, **kw):
        if own and not kw.get("name"): s.own = 1; own(s.k)
        return build(s, *a, **kw)
    Bird.build = last; getattr(m, fn)(*args())


def piece(k, n, s, bone, c, sf="skin", glow=None): k.bird.add(n, outward(s), c, bone, fuse=False, surface=None if glow else sf, glow=glow)


HOOD, LOBE, COAT, COATLT, TEAL, RING, LENS = "#E8D24A", "#F4ECA0", "#24407E", "#3A5CA8", "#2FA79A", "#2A2C34", "#BFF2F6"


def own(k):
    b = k.bird
    L_.pad(b, B, "hood", [(240, 100), (246, 66), (268, 34), (304, 8), (352, -6), (398, 0), (384, 24), (396, 44), (372, 62), (382, 88), (352, 100), (358, 130), (330, 136), (328, 164), (300, 176), (286, 160), (296, 130), (284, 104), (264, 86)], -0.010, HOOD, "head", thick=0.022)
    for s in (1, -1): L_.pad(b, B, f"lobe{s}", [(262, 90), (276, 58), (308, 40), (340, 44), (344, 72), (322, 94), (326, 118), (300, 128), (280, 114)], lambda u, v, s=s: s * (0.020 + 0.00052 * np.maximum(0, u - 262)) - 0.006, LOBE, "head", thick=0.014)
    piece(k, "edgeM", T([(238, 108, 0.0), (246, 68, 0.0), (270, 32, 0.0), (306, 6, 0.0), (354, -8, 0.0)], [6, 10, 10, 8, 1.5]), "head", "#2A56A4")
    c = np.array(at(250, 312, 0.0)); piece(k, "waist", tube([c + (E * math.cos(a) * 26 + N * math.sin(a) * 26) * Q for a in np.linspace(0, 2 * math.pi, 29)], [6.5 * Q] * 29, seg=12, per=1), "body", TEAL, "cloth")
    TAIL = [(238, 306), (268, 306), (292, 334), (318, 378), (344, 432), (352, 474), (330, 462), (318, 484), (300, 456), (284, 470), (268, 420), (252, 380), (240, 340)]
    for s in (1, -1): L_.pad(b, B, f"coattail{s}", TAIL, lambda u, v, s=s: s * (0.034 + 0.00034 * np.maximum(0, v - 306)), COAT, "body", thick=0.013); L_.pad(b, B, f"coatlining{s}", [(x * 0.9 + 28, y * 0.93 + 25) for x, y in TAIL], lambda u, v, s=s: s * (0.034 + 0.00034 * np.maximum(0, v - 306)) + 0.009 * s, COATLT, "body", thick=0.007)
    L_.pad(b, B, "coatback", [(252, 306), (280, 310), (306, 356), (330, 420), (326, 470), (304, 452), (288, 466), (272, 400)], 0.0, COAT, "body", thick=0.020)
    d = unit(*(N - E * 0.34 + UP * 0.04)); e = np.array(at(266, 137, 0.030)); piece(k, "scopebar", T([(290, 122, 0.036), (276, 130, 0.046)], [4, 5], 12), "head", RING, "metal"); piece(k, "scope", lathe(e, d, [(0, 0.0), (19 * Q, 0.0), (21 * Q, 5 * Q), (21 * Q, 24 * Q), (15.5 * Q, 25 * Q), (15.5 * Q, 20 * Q), (0, 20 * Q)], seg=30), "head", RING, "metal"); piece(k, "lens", ell(e + d * 19 * Q, (14.5 * Q,) * 3, sub=4), "head", LENS, glow=LENS)


if __name__ == "__main__":
    grown("inteleon", own, ("coat", "coatL", "sail", "edge"))
