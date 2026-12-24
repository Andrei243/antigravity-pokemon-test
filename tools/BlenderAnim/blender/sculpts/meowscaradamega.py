# Mega Meowscarada, grown from meowscarada.py through its own function: its white fur turned leaf green, its cloak grown
# into four great fronds that fall to the ground lined in pink, a full bloom of pink and violet at its throat and a
# spinning flower over its paw.
#   blender --background --factory-startup --python sculpts/meowscaradamega.py -- <the export's Meowscarada-Mega.glb> <out.glb>
# A Mega of our own: no picture of it exists but the game's own first sculptor's shape.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import ell, tube, hull, lathe, unit, outward, srgb, args, sibling

m = sibling("meowscarada"); L_ = sibling("latias"); B, Q, at, E, N, UP = m.B, m.Q, m.at, unit(*m.E), m.N, m.UP


def T(L, R, sg=24): return tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=9)


def grown(fn, own=None, skip=()):
    """The base sculpted by its own function, without the parts whose names begin as skip says, own(k)'s laid on it last."""
    Bird = m.g.Bird; add, build = Bird.add, Bird.build; Bird.add = lambda s, n, *a, **kw: None if n.startswith(tuple(skip)) and not getattr(s, "own", 0) else add(s, n, *a, **kw)

    def last(s, *a, **kw):
        if own and not kw.get("name"): s.own = 1; own(s.k)
        return build(s, *a, **kw)
    Bird.build = last; getattr(m, fn)(*args())


def piece(k, n, s, bone, c, sf="skin", glow=None): k.bird.add(n, outward(s), c, bone, fuse=False, surface=None if glow else sf, glow=glow)


m.WHITE, m.SHADE = "#4E8E50", "#2F6138"; m.lock.__defaults__ = (m.WHITE, m.SHADE, 0.6, "fur")
LEAF, LEAFDK, LEAFLT, PINK, PINKLT, VIOLET, HEART, OLIVE = "#2C7A3E", "#17401F", "#4CB060", "#E0568C", "#F6A2C2", "#A05CC4", "#B02A60", "#E6E49A"


def frond(k, n, L, w, d, col):
    """A leaf from its spine in the picture and its half breadths, pink within and dark at its two points."""
    S = np.array(m.C.spline([(*p, 0) for p in L], per=8))[:, :2]; t = np.gradient(S, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; W_ = np.interp(np.linspace(0, 1, len(S)), np.linspace(0, 1, len(w)), w); s = np.stack([-t[:, 1], t[:, 0]], 1); g = lambda f, e: [tuple(p) for p in np.concatenate([S[:e] + s[:e] * W_[:e, None] * f, S[e - 1:e] + t[e - 1:e] * W_[e - 1] * f * 0.6, (S[:e] - s[:e] * W_[:e, None] * f)[::-1]])]; e = len(S)
    dep = lambda u, v: d + (0.00016 if d > -0.05 else -0.00006) * np.maximum(0, v - 180); L_.pad(k.bird, B, n, g(1.0, e), dep, col, "body", thick=0.015); L_.pad(k.bird, B, n + "in", [tuple(p) for p in np.array(g(0.72, int(e * 0.93)))], lambda u, v: dep(u, v) + 0.010, PINK, "body", thick=0.008)
    for q in (1, -1): p = S[-1] + s[-1] * W_[-1] * 0.55 * q; piece(k, f"{n}pt{q}", T([(*(p - t[-1] * 16), dep(0, p[1])), (*(p + s[-1] * q * 8), dep(0, p[1]) + 0.004), (*(p + t[-1] * 14 + s[-1] * q * 26), dep(0, p[1]) + 0.008)], [13, 12, 0.9]), "body", LEAFDK, "leaf")


def own(k):
    frond(k, "outL", [(212, 172), (170, 262), (132, 370), (112, 474)], [14, 36, 44, 30], -0.030, LEAF); frond(k, "outR", [(264, 172), (316, 258), (362, 364), (388, 472)], [14, 36, 44, 30], -0.044, LEAF); frond(k, "inL", [(230, 172), (204, 270), (188, 380), (182, 484)], [16, 36, 40, 28], -0.096, LEAFLT); frond(k, "inR", [(250, 172), (282, 270), (302, 380), (312, 484)], [16, 36, 40, 28], -0.096, LEAFLT)
    c = np.array(at(235, 152, 0.020)); F = unit(*(N * 0.86 - E * 0.3 + UP * 0.32)); u = unit(*np.cross(UP, F)); w = np.cross(F, u)
    for i in range(9):
        a = 2 * math.pi * i / 9; v = u * math.cos(a) + w * math.sin(a) * 0.72; r = 1.0 if math.sin(a) < 0.3 else 0.62; piece(k, f"petalm{i}", hull([p for x, y, h in ((0.06, 0, 0), (0.45, 0.30, 0.10), (0.45, -0.30, 0.10), (0.85, 0.32, 0.22), (0.85, -0.32, 0.22), (1.08, 0.0, 0.30), (0.6, 0, 0.24)) for p in (c + (v * x + np.cross(F, v) * y) * 62 * r * Q + F * (h * 26 + 24) * Q, c + (v * x + np.cross(F, v) * y) * 62 * r * Q + F * (h * 26 + 18) * Q)], merge=2), "body", (PINK, VIOLET)[i % 2] if i < 8 else PINKLT, "leaf")
    piece(k, "heart", ell(c + F * 32 * Q, (13 * Q,) * 3, sub=4), "body", HEART)
    h = np.array(at(368, 30, 0.032)); F = unit(*(N * 0.7 + UP * 0.72)); u = unit(*np.cross(UP, F)); w = np.cross(F, u)
    for i in range(6): a = math.pi * i / 3; v = u * math.cos(a) + w * math.sin(a); s = np.cross(F, v); piece(k, f"spin{i}", hull([h + (v * x + s * y) * 40 * Q + F * z * Q for x, y in ((0.1, 0.0), (0.5, 0.26), (0.62, -0.10), (1.0, 0.30), (0.95, 0.02)) for z in (-2.5, 2.5)], merge=2), "armR", OLIVE, "leaf")
    piece(k, "spinhub", ell(h, (11 * Q,) * 3, sub=3), "armR", PINK)


if __name__ == "__main__":
    grown("meowscarada", own, ("cloak", "ruff"))
