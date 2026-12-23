# Carturel, the tale book (Carpathia No. 10225), sculpted from nothing on the skeleton and clips of the game's own export
# of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/carturel.py -- <the export's Carturel.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10225-Carturel.jpg) and its brief (CP-dex-4b-towns-more.md, "225.
# Carturel: a tale book"), Psychic and Ghost: an old book of tales on the wing. It flies back first and tipped toward us:
# two pale eyes burn in the dark of its spine under pale brows, its two worn covers of brown leather, tooled in gold at
# the frame and the corners, open away to either side, and between them its leaves stand up like feathers, the tallest
# painted with a rider. From under its spine a great fan of loose pages is flung out to the side, the uppermost painted
# with vines, a hand's writing and a knight. A long wine-red marker edged in gold comes up out of its gutter, arches over
# a cover, winds down behind it and sweeps round below to a frayed pale end. From behind it is an open book to be read.
# The wisps of light in the air are a drawn effect and are left out.
#
# The paper is Filuta's (sibling("filuta"): Leaf, border, writing); here are Tilt (a sheet's own plane anywhere in the
# picture's space) and block (the thickness of a book, its leaves' edges drawn on it).
#
# Skeleton: body (0, 0, 0.602), wingL and wingR (-+0.06, 0.04, 0.602), tail (0, 0.08, 0.342). The wings of its clips beat
# up and down, a book's covers do not: the covers and the leaves take a third of it, more the further from the spine.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, tube, srgb, smoothstep, unit, spline, outward, sibling, args

fl = sibling("filuta")
cl, fr, u_, m, mix, flat, noise, Leaf, Stand = fl.cl, fl.fr, fl.u_, fl.m, fl.mix, fl.flat, fl.noise, fl.Leaf, fl.Stand

LEATHER, LEATHERLT, LEATHERDK, WORN, RUB = "#573A2D", "#7A543C", "#33211A", "#9A7238", "#241712"
GOLD, GOLDLT, GOLDDK = "#C79A48", "#EBCB80", "#7E5A28"
WINE, WINELT, WINEDK = "#7E2A3C", "#A03E50", "#561A2A"
TASSEL, TASSELDK = "#D8CDD6", "#A898A8"
GLOW, CORE, HALO, BROW = "#D6F7EC", "#FAFFFC", "#4E6A66", "#C6D6D0"
INKED, STEEL, HORSE, CAPE = "#54483E", "#8791A0", "#9A6B42", "#A8433A"

AT = Stand(530, 905, 0.00108, 0.08)
V3 = lambda x, up, t: np.array([x, up, t], float)
AXIS = unit(112, 292, 200)                                                       # up the spine, in the picture's right, up and toward us
C1 = V3(-250, 148, 0); C1[2] = -(AXIS[0] * C1[0] + AXIS[1] * C1[1]) / AXIS[2]; C1 = unit(*C1)
swing = lambda deg: C1 * math.cos(math.radians(deg)) - np.cross(AXIS, C1) * math.sin(math.radians(deg))              # a leaf's way out from the spine, deg from the near cover
C2 = swing(94)
SPAN = unit(*(C2 - C1)); H, W = 372.0, 292.0
TOPMID = V3(638, -408, 118)                                                        # the head of the spine: px, minus py, depth


class Tilt:
    """A sheet's own plane: O its nought (px, -py, t), X the way its x runs, Y the way its y runs (down the sheet), as
    directions in the picture's right, up and toward us. t stands off it on the side it is seen from."""

    def __init__(self, at, O, X, Y):
        self.at, self.O, self.X, self.Y, self.U = at, np.asarray(O, float), unit(*X), unit(*Y), at.U; self.N = np.cross(self.Y, self.X)

    def __call__(self, x, y, t=0.0):
        x, y, t = np.broadcast_arrays(*(np.asarray(v, float) for v in (x, y, t))); P = self.O + self.X * x[..., None] + self.Y * y[..., None] + self.N * t[..., None]; return self.at(P[..., 0], -P[..., 1], P[..., 2])


world = lambda d: AT.R * d[0] + u_.UP * d[1] + AT.T * d[2]
ORIGIN = AT(TOPMID[0], -TOPMID[1], TOPMID[2]); HINGE, EX = 60.0, 50.0


def beat(most=0.32):
    """How much of the wings' beat a place takes: more the further out it is along either cover."""
    def f(P):
        d = (P - ORIGIN) / AT.U; l = np.clip((d @ world(C1) - 25) / 300, 0, 1.2) ** 1.4 * most; r = np.clip((d @ world(C2) - 25) / 300, 0, 1.2) ** 1.4 * most; return {"wingL": l, "wingR": r, "body": 1 - l - r}
    return f


def flung(P):
    x, y, _ = AT.back(P); r = smoothstep(560, 940, x) * 0.34; return {"wingR": r, "body": 1 - r}


GRAIN, SCUFF = noise(7, 0.2, 0.07), noise(12, 0.1, 0.04)


def leather(seed=0.0, low=0.0):
    def tone(x, y, e):
        C = mix(flat(LEATHER, len(x)), LEATHERLT, smoothstep(0.0, 0.8, GRAIN(x * 0.004 + seed, y * 0.004)) * 0.75); C = mix(C, LEATHERDK, smoothstep(0.1, 0.8, -GRAIN(x * 0.003, y * 0.003 + seed)) * 0.6 + low); C = mix(C, WORN, smoothstep(0.2, 0.55, SCUFF(x * 0.0032 + seed * 3 + 0.35, y * 0.0032 + seed)) * 0.75); return mix(C, LEATHERLT, smoothstep(12, 3, e) * 0.8)
    return tone


def tooled(f, w, h, tag=""):
    """The gold on a cover: a double frame and a scrolled spray in every corner."""
    for q, r in ((26, 5.6),):
        f.band(f"{tag}frame{q}", [(q, q), (w - q, q), (w - q, h - q), (q, h - q)], r, GOLD, raw=True, closed=True, surface="metal", across=2)
    for i, (x, y, a, b) in enumerate(((37, 37, 1, 1), (w - 37, 37, -1, 1), (37, h - 37, 1, -1), (w - 37, h - 37, -1, -1))):
        P = lambda L: [(x + a * u, y + b * v) for u, v in L]; f.band(f"{tag}s{i}a", P([(4, 62), (10, 40), (26, 34), (34, 46), (26, 55), (19, 48)]), [2.0, 4.2, 4.6, 4.0, 2.4], GOLD, surface="metal"); f.band(f"{tag}s{i}b", P([(62, 4), (40, 10), (34, 26), (46, 34), (55, 26), (48, 19)]), [2.0, 4.2, 4.6, 4.0, 2.4], GOLD, surface="metal")
        f.patch(f"{tag}s{i}c", P([(4, 4), (22, 6), (30, 30), (6, 22)]), GOLDLT, centre=P([(15, 15)])[0], rings=1, surface="metal"); f.band(f"{tag}s{i}d", P([(24, 24), (40, 42), (58, 62)]), [4.0, 3.4, 0.8], GOLD, surface="metal")


def cover(k, name, S, share, bites, seed):
    """A board in old leather, W by H in its own plane, its corners knocked and its edges bitten."""
    r = 9; box = lambda *L: list(L); c = Leaf(k, S, ((box((r, 0), (W - r, 0)), False), (box((r, H), (W - r, H)), False), (box((r, 0), (0, r), (0, H - r), (r, H)), False), (box((W - r, 0), (W, r), (W, H - r), (W - r, H)), False)), lambda x, y: x * 0.0, thick=19, share=share, tag=name, size=(44, 48), tears=bites)
    c.make(leather(seed), leather(seed + 0.3, 0.25), rim=LEATHERDK); return c


def block(k, name, S, x0, x1, y0, y1, t0, t1, share, layers=7, seed=0):
    """The leaves of half a book: a thickness from t0 to t1 off its board, each gathering a little longer or shorter."""
    rs = np.random.RandomState(seed); V, C, F, at = [], [], [], 0; T = np.linspace(t0, t1, layers + 1); q = 22
    def ring(t, g):
        a, b, c, d = x0, x1 - g[0], y0 + g[1], y1 - g[2]; e = np.linspace(0, 1, q); L = [(a + (b - a) * s, c) for s in e] + [(b, c + (d - c) * s) for s in e] + [(b + (a - b) * s, d) for s in e] + [(a, d + (c - d) * s) for s in e]; X = np.array(L); sw = 9 * np.sin(np.clip((X[:, 0] - x0) / (x1 - x0), 0, 1) * math.pi) * (abs(t - t0) / abs(t1 - t0)); return S(X[:, 0], X[:, 1], t + np.sign(t1 - t0) * sw)
    rows = []
    for j in range(layers):
        g = np.array([0, 2.0, 2.0]); c = mix(flat(fl.PAPER if j % 2 else fl.PAPERDK, 1), fl.PAPERLT, np.array([rs.uniform(0, 0.4)]))[0]; rows += [(ring(T[j], g), c), (ring(T[j + 1], g), c)]
    n = 4 * q
    for P, c in rows:
        V.append(P); C.append(np.tile(c, (n, 1)))
    F = [[i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j] for i in range(len(rows) - 1) for j in range(n)]; e = len(rows) * n; V += [rows[0][0].mean(0)[None], rows[-1][0].mean(0)[None]]; C += [flat(fl.PAPER, 1)] * 2
    F += [[e, (j + 1) % n, j] for j in range(n)] + [[e + 1, e - n + j, e - n + (j + 1) % n] for j in range(n)]; m.tint(k, name, outward((np.vstack(V), F)), np.vstack(C), "body", share=share, surface="cloth")


def rider(f, x, y, s, flip=1, tag="rider"):
    """A knight on his horse, painted small and plain: s a pixel of the drawing."""
    P = lambda L: [(x + a * s * flip, y + b * s) for a, b in L]; up = f.lift + 0.0003
    f.patch(tag + "body", P([(-30, -6), (-10, -13), (14, -12), (30, -4), (29, 11), (10, 14), (-12, 12), (-30, 12)]), HORSE, centre=P([(0, 0)])[0], rings=1, lift=up)
    for i, (a, b, c) in enumerate((((-26, 6), (-32, 24), (-24, 42)), ((-18, 8), (-14, 26), (-20, 42)), ((18, 8), (30, 20), (24, 36)), ((25, 4), (42, 10), (44, 26)))):
        f.band(f"{tag}leg{i}", P([a, b, c]), [6.0 * s, 4.4 * s, 3.4 * s], HORSE, lift=up, across=2)
    f.band(tag + "neck", P([(22, -2), (34, -20), (42, -34)]), [12 * s, 8.5 * s, 6.5 * s], HORSE, lift=up + 0.0002, across=2); f.band(tag + "head", P([(38, -36), (50, -32), (60, -24)]), [7 * s, 6 * s, 4 * s], HORSE, lift=up + 0.0004, across=2); f.band(tag + "mane", P([(18, -10), (28, -26), (38, -42)]), [2 * s, 4.6 * s, 3 * s], INKED, lift=up + 0.0006, across=2); f.band(tag + "tail", P([(-28, -4), (-42, 4), (-46, 24)]), [3 * s, 5.4 * s, 2 * s], INKED, lift=up, across=2)
    f.patch(tag + "cape", P([(-6, -42), (4, -38), (-4, -12), (-24, -8), (-30, -18)]), CAPE, centre=P([(-10, -24)])[0], rings=1, lift=up + 0.0006); f.band(tag + "man", P([(3, -44), (5, -28), (4, -10)]), [7 * s, 8.5 * s, 7 * s], STEEL, lift=up + 0.0009, across=2); f.band(tag + "thigh", P([(4, -10), (14, 2), (12, 18)]), [6 * s, 5 * s, 3.4 * s], STEEL, lift=up + 0.0009, across=2)
    f.disc(tag + "helm", P([(5, -53)])[0], 9 * s, STEEL, lift=up + 0.0012, n=12, rings=1); f.band(tag + "lance", P([(-12, -4), (18, -30), (52, -62)]), 2.4 * s, INKED, lift=up + 0.0014, across=2)


def painted(f, w, h, x0=0.0, y0=0.0, who=None, tag="", lines=()):
    """A page of the book: rule and vine down its outer side and along its foot, writing, a rider."""
    f.band(tag + "rule", [(x0 + w - 16, y0 + 16), (x0 + w - 16, y0 + h - 16), (x0 + 22, y0 + h - 16)], 2.8, fl.RULE, raw=True, across=2)
    fl.vine(f, tag + "vine", [(x0 + w - 36, y0 + 24), (x0 + w - 38, y0 + h * 0.5), (x0 + w - 36, y0 + h - 40)], ((0.08, 0, 1.0), (0.36, 1, 0.9), (0.64, 0, 1.05), (0.95, 1, 0.95))); fl.vine(f, tag + "vineb", [(x0 + w - 66, y0 + h - 36), (x0 + w * 0.5, y0 + h - 36), (x0 + 34, y0 + h - 36)], ((0.36, 0, 1.0), (0.82, 1, 0.9)))
    if lines:
        fl.writing(f, tag + "hand", lines, half=3.0, seed=len(tag) + 2)
    if who:
        rider(f, *who, tag=tag + "rider")


# ==== the pages flung out ==========================================================================================================
ROOT = (531, 690)
MAIN = ([(776, 420), (816, 394), (858, 360), (902, 318)], [(531, 690), (600, 666), (684, 652), (768, 640)], [(776, 420), (744, 484), (690, 556), (612, 634), (531, 690)], [(902, 318), (890, 398), (866, 478), (826, 560), (768, 640)])


def fan(k, i, turn, size, back):
    """A loose page: the uppermost one's outline turned about its root on the picture, size its length, back how far behind."""
    t = math.radians(turn); c, s = math.cos(t), math.sin(t)
    def go(L):
        return [(ROOT[0] + ((x - ROOT[0]) * c - (y - ROOT[1]) * s) * size, ROOT[1] + ((x - ROOT[0]) * s + (y - ROOT[1]) * c) * size) for x, y in L]
    def deep(x, y):
        a, b = x - ROOT[0], y - ROOT[1]; r = np.hypot(a, b); across = (a * c + b * s) * 0.707 + (-a * s + b * c) * 0.707                # off the page's own middle line
        return 6 - back + 0.5 * np.maximum(-b, 0) * smoothstep(0, 60, r) - 0.16 * np.maximum(a - 170, 0) + 20 * np.sin(r / 105.0) - 0.0011 * across ** 2
    f = Leaf(k, AT, tuple(go(L) for L in MAIN), deep, (), thick=10, share=flung, tag=f"fan{i}", size=(36, 48) if i == 0 else (18, 28), tears=((go([(858, 360)])[0], 12, (3, 11)), (go([(866, 478)])[0], 13, (-12, -5)), (go([(684, 652)])[0], 11, (0, -9))))
    dim = 0.0 if i == 0 else 0.22
    def tone(x, y, e):
        r = np.hypot(x - ROOT[0], y - ROOT[1]); C = mix(flat(fl.PAPER, len(x)), fl.PAPERLT, smoothstep(140, 300, r) * 0.7); C = mix(C, fl.PAPERDK, dim + smoothstep(150, 20, r) * 0.75); C = mix(C, fl.AGED, smoothstep(24, 5, e + 8 * GRAIN(x * 0.0016, y * 0.0016)) * 0.6); return mix(C, fl.BROWNED, smoothstep(8, 2, e) * 0.7)
    f.make(tone, tone); return f


def bookmark(k):
    """The marker: places along it (px, py, t) with half its breadth as a step on the picture and in depth."""
    L = [((640, 420, 60), (16, 2, -8)), ((612, 312, 62), (21, -6, 4)), ((556, 226, 48), (19, -15, 8)), ((474, 184, 20), (3, -20, 12)), ((398, 206, -30), (-16, -15, 10)), ((354, 282, -84), (-22, -4, 6)), ((326, 372, -130), (-24, -4, 0)), ((288, 462, -176), (-21, -14, 4)),
         ((250, 552, -160), (-22, -14, 6)), ((216, 648, -100), (-26, -2, 6)), ((224, 740, -44), (-22, 12, -2)), ((266, 802, 0), (-6, 21, -10)), ((334, 800, 26), (7, 20, -14)), ((394, 772, 46), (7, 21, -12)), ((452, 772, 50), (-2, 22, -8)), ((506, 792, 50), (-7, 20, -6))]
    E = [[AT(c[0] + g * d[0], c[1] + g * d[1], c[2] + g * d[2]) for c, d in L] for g in (1, -1)]
    def tone(t, b, o):
        C = mix(flat(WINE, len(t)), WINELT, smoothstep(0.0, 1.0, np.sin(t * 21 + 1)) * 0.8 * o); C = mix(C, WINEDK, (~o) * 0.45 + smoothstep(0.2, 1.0, np.sin(t * 21 + 4.1)) * 0.5); return mix(mix(C, GOLD, np.abs(b) > 0.6), GOLDLT, (np.abs(b) > 0.95) * 0.5)
    U_ = np.array([AT(*c) for c, _ in L]); Q = spline(U_, n=200); s = np.linspace(0, 1, 200)
    def share(P):
        i = np.argmin(((P[:, None] - Q[None]) ** 2).sum(2), axis=1); w = smoothstep(0.3, 1.0, s[i]) * 0.42; return {"tail": w, "body": 1 - w}
    cl.strap(k, "marker", E[0], E[1], 10 * AT.U, tone, "tail", share=share, per=8, across=9, surface="cloth")
    for i, (a, b, c) in enumerate((((500, 806, 50), (536, 836, 46), (548, 884, 34)), ((502, 796, 50), (556, 806, 52), (602, 850, 48)), ((505, 786, 50), (566, 786, 56), (628, 806, 58)), ((500, 806, 48), (512, 846, 40), (498, 884, 32)))):                       # its frayed end
        V, F = outward(tube([AT(*a), AT(*b), AT(*c)], np.array([13, 11, 4]) * AT.U, seg=8, per=6)); q = np.linalg.norm(V - AT(*a), axis=1) / AT.U; m.tint(k, f"fray{i}", (V, F), mix(flat(WINELT, len(V)), TASSEL, smoothstep(0, 40, q)), "tail", share=share, surface="cloth")


def carturel(src, out):
    k = Kit(src, coat="leather"); up = -AXIS; bt = beat()
    L0 = TOPMID - SPAN * HINGE; R0 = TOPMID + SPAN * HINGE
    left = Tilt(AT, L0 + C1 * W, -C1, up); right = Tilt(AT, R0, C2, up)
    a = cover(k, "near", left, bt, (((0, 96), 16, (10, 0)), ((0, 250), 14, (9, 2)), ((120, H), 14, (0, -8)), ((226, H), 12, (2, -7)), ((62, 0), 12, (0, 7))), 0.0); b = cover(k, "far", right, bt, (((W, 120), 15, (-9, 0)), ((170, 0), 13, (0, 7))), 0.5)
    tooled(a.face(1), W, H); tooled(b.face(1), W, H)
    for i, L in enumerate((((96, 60), (108, 96), (100, 128), (118, 168)), ((236, 150), (204, 176), (196, 206)), ((150, 300), (128, 268), (138, 240)))):
        a.face(1).band(f"crack{i}", L, [1.2, 3.2, 2.8, 1.0], RUB, across=2)
    # the spine: a rounded back with its raised bands
    spine = Leaf(k, Tilt(AT, L0, SPAN, up), ((([(-8, -4), (HINGE * 2 + 8, -4)]), False), (([(-8, H + 4), (HINGE * 2 + 8, H + 4)]), False), (([(-8, -4), (-8, H + 4)]), False), (([(HINGE * 2 + 8, -4), (HINGE * 2 + 8, H + 4)]), False)), lambda x, y: 42 * np.sqrt(np.clip(1 - ((x - HINGE) / (HINGE + 12)) ** 2, 0, 1)) + 5 * sum(np.exp(-((y - q) / 6.0) ** 2) for q in (26, 262, 330)) - 6, thick=16, tag="spine", size=(30, 56)); dark = leather(0.8)
    back = lambda x, y, e: mix(dark(x, y, e + 20), RUB, smoothstep(84, 44, np.abs(y - 128)) * 0.85)
    spine.make(back, leather(0.2, 0.3), rim=LEATHERDK); s = spine.face(1)
    for q in (26, 262, 330):
        for d in (-12, 12):
            s.band(f"line{q}{d}", [(4, q + d), (HINGE, q + d), (HINGE * 2 - 4, q + d)], 3.6, GOLD, surface="metal", across=2)
    s.star("star", (HINGE, 296), 17, GOLD, points=4, thin=0.42)
    # the leaves: half the book on each board, and those that stand up between
    nearin = Tilt(AT, L0, C1, up); farin = Tilt(AT, R0, C2, up)
    block(k, "halfL", nearin, 2, W - 14, 12, H - 12, 9, 56, bt, seed=1); block(k, "halfR", farin, 2, W - 14, 12, H - 12, -9, -56, bt, seed=2)
    plain = lambda dk: (lambda x, y, e: mix(mix(mix(flat(fl.PAPER, len(x)), fl.PAPERLT, smoothstep(60, 200, x) * 0.7), fl.PAPERDK, dk + smoothstep(70, 0, x) * 0.7), fl.AGED, smoothstep(26, 5, e + 8 * GRAIN(x * 0.0016, y * 0.0016)) * 0.62))
    for i, (deg, o, lift_, top, wide, bend) in enumerate(((17, 0.12, -6, -34, 262, 26), (40, 0.36, -52, -150, 236, 34), (58, 0.62, -34, -112, 246, 10), (77, 0.86, 0, -22, 262, -22))):
        O = L0 + (R0 - L0) * o; S = Tilt(AT, O, swing(deg), up); f = Leaf(k, S, ([(4, 14), (wide * 0.4, 6 + lift_ * 0.7), (wide * 0.75, top * 0.62), (wide, top)], [(4, H - 14), (wide * 0.5, H - 20), (wide + 8, H - 34)], [(4, 14), (4, H - 14)], [(wide, top), (wide + 16, top * 0.3 + 60), (wide + 8, H - 34)]), lambda x, y, b=bend: b * np.sin(np.clip(x, 0, 300) / 300.0 * math.pi) + 10 * np.sin(y / 70.0) * smoothstep(80, 240, x), thick=9, share=bt, tag=f"leaf{i}", size=(24, 32), tears=(((wide * 0.75, top * 0.62), 14, (2, 13)), ((wide + 14, 150), 14, (-12, 0))))
        f.make(plain(0.0), plain(0.1))
        for g in (1, -1):
            if i < 3:
                painted(f.face(g), wide, H - 40, 0, 0, who=(wide * 0.46, 62 if i else 96, 1.1, 1 if i else -1), tag="p" if g > 0 else "pb", lines=(((46, 180), (186, 180)), ((46, 214), (180, 214)), ((46, 248), (186, 248))))
    for tag, S, g in (("nearpage", nearin, 1), ("farpage", farin, -1)):                                     # what lies open to whoever reads it from behind
        f = Leaf(k, S, ([(4, 16), (W - 20, 16)], [(4, H - 16), (W - 20, H - 16)], [(4, 16), (4, H - 16)], [(W - 20, 16), (W - 20, H - 16)]), lambda x, y, g=g: g * (66 + 11 * np.sin(np.clip((x - 2) / (W - 16), 0, 1) * math.pi)), thick=8, share=bt, tag=tag, size=(24, 30)); f.make(plain(0.0), plain(0.0)); painted(f.face(g), W - 20, H - 30, 0, 14, tag="q")
    # the pages flung out, the uppermost painted
    P = [fan(k, i, t, z, i * 13) for i, (t, z) in enumerate(((0, 1.0), (4.5, 1.02), (9.5, 1.02), (15, 1.0), (22, 0.95), (31, 0.9), (50, 0.8), (64, 0.72), (80, 0.62)))]; f = P[0].face(1)
    f.band("rule", [(796, 422), (838, 392), (886, 348), (876, 402), (850, 480), (812, 554), (760, 626), (680, 638), (600, 658)], 2.9, fl.RULE, across=2); fl.vine(f, "vine", [(862, 388), (846, 440), (822, 500), (788, 560), (748, 608), (690, 620), (630, 634)], ((0.04, 1, 1.0), (0.2, 0, 1.15), (0.36, 1, 1.0), (0.52, 0, 1.15), (0.68, 1, 1.0), (0.84, 0, 1.1)))
    fl.writing(f, "hand", (((792, 436), (840, 428)), ((776, 462), (828, 456)), ((762, 488), (808, 484))), half=2.8, seed=4); rider(f, 722, 566, 0.92)
    bookmark(k)
    # the eyes' hollow and the brows
    s.patch("halo", cl.oval((EX, 132), (56, 40), 40), lambda Q: mix(back(Q[:, 0], Q[:, 1], 60.0), HALO, 0.6 * np.maximum(*[smoothstep(1.0, 0.25, np.hypot((Q[:, 0] - x) / 36, (Q[:, 1] - 134) / 40)) for x in (EX - 30, EX + 30)]) * 0.75), centre=(EX, 132), rings=9)
    for g in (1, -1):
        s.band(f"brow{g}", [(EX + g * 9, 98), (EX + g * 27, 82), (EX + g * 52, 87)], [2.0, 5.0, 2.0], BROW, lift=s.lift + 0.0012); k.parts[-1]["glow"] = BROW
    u_.build(k, None)
    def eye(u, v):
        C = np.tile(srgb(GLOW), (len(u), 1)); return mix(C, CORE, smoothstep(0.8, 0.35, np.hypot(u + 0.05, v + 0.05)))
    almond = fr.spline([(-0.98, -0.12, 0), (-0.55, 0.6, 0), (0.2, 0.92, 0), (0.86, 0.72, 0), (1.0, 0.1, 0), (0.7, -0.66, 0), (0.0, -0.95, 0), (-0.7, -0.72, 0)], per=6, closed=True)[:, :2]; fl.eyes(s, ((EX - 30, 134), (EX + 30, 134)), (23, 28), eye, CORE, w=5.4, glow=GLOW, shape=almond, lift=0.0016, arcs=(23, 20))
    k.export(out)


if __name__ == "__main__":
    carturel(*args())
