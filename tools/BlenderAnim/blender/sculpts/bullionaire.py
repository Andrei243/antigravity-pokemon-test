# Bullionaire (No. 3000 of our own, grown from Gholdengo) sculpted again from nothing on the skeleton and clips of the game's
# own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/bullionaire.py -- <the export's Bullionaire.glb> <out.glb>
# From its drawing (references/pokemon/ours_Bullionaire_art.png) and its three views: a tall, thin ghost the colour of verdigris
# that wears its hoard. A small helm with two lights in the dark of it, a crown built of coins set on the helm and burning
# inside, a gold-rimmed yoke with wide shoulders, a long coat of lapped coins that opens over a body of mist and trails behind
# on one side, bare arms in steel bracers with long claws, and under all of it the stacks of coins it hovers on.
# It is laid out in the drawing's own pixels: at(X, Y, y) is the place that the game's front camera sees at the drawing's X, Y
# when it stands y deep; the coat is a surface S(angle, share of the way down) read from the drawing's width at each height
# and from the side view's depth. Coins are few and large: at the game's size a coin of the drawing's would be one pixel.
# Joints: body (0, 0, 0.44), arm (0.075, 0, 0.54), head (0, 0, 0.58), leg (0.045, 0, 0.32), which carry nothing.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, sheet, lathe, loop, srgb, unit, spline, smoothstep, outward, sibling, args

g = sibling("glacirune"); Bird, ramp = g.Bird, g.ramp
cutout = sibling("totemsight").cutout
share = sibling("gabite").share; states = sibling("raitenko").states

#          rim, face, edge
METALS = (("#D9B159", "#BA8B38", "#5E4420"), ("#A9AEAD", "#7E8486", "#404345"), ("#B67F52", "#94603C", "#4C2E1C"))
GOLD = ("#7E5B24", "#C89B42", "#EBCD7C")
STEEL = ("#4C4A4A", "#7C7873", "#A9A59C")
LINING, LINING2 = "#6B4C22", "#8A672F"
GHOST, PALE, DEEP = "#86C0B2", "#B4DCD1", "#4F8F85"
VOID = "#0D1C1D"
LIGHT = [(0, "#FFFFFF"), (0.45, "#D6FFFB"), (0.8, "#6FEDE6"), (1, "#35C4C2")]
Q, X0, G, Z0 = 0.00122, 383.0, 722.0, -0.03                                     # a pixel, the figure's middle, the ground, its height


def zz(Y):
    return (G - np.asarray(Y, float)) * Q + Z0


def at(X, Y, y=0.0):
    """The place the front camera sees at the drawing's X, Y, standing y deep (pixels, + away)."""
    return np.array([((X - X0) - 0.522 * y) * Q / 0.853, y * Q, float(zz(Y))])


def px(x, y, Y):
    """A place from the figure's own middle: x to its left (+X), y back, in pixels, at the drawing's height Y."""
    return np.stack(np.broadcast_arrays(np.asarray(x, float) * Q, np.asarray(y, float) * Q, zz(Y)), -1)


def tones(V, F, T, up=0.75):
    """One colour a point, from dark below to lit above by the way it faces."""
    N = np.zeros_like(V)
    for f in F:
        n = np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]])
        for i in f:
            N[i] += n
    N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)
    return ramp(np.clip(0.42 + up * 0.5 * N[:, 2] - 0.18 * N[:, 1], 0, 1), [(0, T[0]), (0.45, T[1]), (1, T[2])])


def metal(b, name, shape, T, bone, **kw):
    V, F = outward(shape); b.add(name, (V, F), None, bone, tint=tones(V, F, T), fuse=False, surface="metal", **kw)


class Coins:
    """Any number of coins in one mesh, each of one metal: a broad flat rim round a face a little sunk."""

    def __init__(self, seed, shares=(0.68, 0.18, 0.14)):
        self.rs, self.shares, self.V, self.F, self.C, self.n, self.last = np.random.RandomState(seed), shares, [], [], [], 0, 0

    def pick(self):
        m = int(np.searchsorted(np.cumsum(self.shares), self.rs.rand()))
        if m and m == self.last:
            m = 0                                                                 # no two dull ones side by side
        self.last = m
        return m

    def put(self, V, F, C):
        self.V.append(V); self.F += [[q + self.n for q in f] for f in F]; self.C.append(C); self.n += len(V)

    def coin(self, c, n, up, r, thick=0.006, metal=None, long=1.0, seg=12, dark=0.0, both=False):
        n = unit(*n); y = np.array(up, float) - n * (np.array(up, float) @ n); y = unit(*y); x = np.cross(y, n); c = np.array(c, float)
        a = np.linspace(0, 2 * math.pi, seg, endpoint=False) + math.pi / seg; o = x * np.cos(a)[:, None] + y * np.sin(a)[:, None] * long
        rim, face, edge = (srgb(q) * self.rs.uniform(0.93, 1.07) for q in METALS[self.pick() if metal is None else metal])
        fall = lambda k: (1 - dark * np.clip(0.5 + 0.5 * k * np.sin(a), 0, 1))[:, None]
        R = [(0.97, -thick, edge), (1.0, -thick * 0.25, edge * 1.25), (0.94, 0.0, rim), (0.74, 0.0, rim), (0.66, -thick * 0.22, face)]
        if both:                                                                  # one that is seen from behind too
            R = [(0.68, -thick, face), (0.74, -thick, rim), (0.92, -thick, rim)] + R
        m = len(R) - 1; V = np.vstack([c + o * r * k + n * h for k, h, _ in R] + [c - n * thick * 0.22]); C = np.vstack([q * fall(k) for k, _, q in R] + [face * (1 - dark * 0.5)])
        F = [[i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j] for i in range(m) for j in range(seg)]
        self.put(V, F + [[m * seg + j, m * seg + (j + 1) % seg, (m + 1) * seg] for j in range(seg)] + [list(range(seg))[::-1]], C)

    def pile(self, x, y, z0, z1, r, h, metals, lean=(0, 0), seg=18):
        """A stack of thick coins, each a hair askew, with a dark seam between them. metals: (up to this share, metal)."""
        n = max(int(round((z1 - z0) / h)), 1); h = (z1 - z0) / n; a = np.linspace(0, 2 * math.pi, seg, endpoint=False)
        for i in range(n):
            t = (i + 0.5) / n; m = next(m for q, m in metals if t <= q); rim, face, edge = (srgb(q) * self.rs.uniform(0.94, 1.06) for q in METALS[m])
            p = np.array([x + lean[0] * t, y + lean[1] * t]) + self.rs.uniform(-1, 1, 2) * r * 0.075; o = np.stack([np.cos(a), np.sin(a)], 1) * r; z = z0 + i * h; top = i == n - 1
            R = [(0.9, 0.0, edge), (1.0, 0.13, face * 0.9), (1.0, 0.8, rim), (0.92, 1.0, rim)] + ([(0.74, 1.0, rim), (0.68, 0.86, face)] if top else [])
            V = np.vstack([np.column_stack([p + o * k, np.full(seg, z + h * u)]) for k, u, _ in R] + ([np.array([[*p, z + h * 0.86]])] if top else [])); C = np.vstack([np.tile(c, (seg, 1)) for *_, c in R] + ([face[None]] if top else []))
            L = len(R) - 1; F = [[j * seg + q, j * seg + (q + 1) % seg, (j + 1) * seg + (q + 1) % seg, (j + 1) * seg + q] for j in range(L) for q in range(seg)] + [list(range(seg))[::-1]]
            self.put(V, F + ([[L * seg + q, L * seg + (q + 1) % seg, (L + 1) * seg] for q in range(seg)] if top else [[L * seg + q for q in range(seg)]]), C)

    def done(self, b, name, bone):
        b.add(name, (np.vstack(self.V), self.F), None, bone, tint=np.clip(np.vstack(self.C), 0, 1), fuse=False, surface="metal")


# ==== the coat ==================================================================================================================
#        the drawing's height, half width, half depth, how far the middle lies to +X and back
COAT = np.array([(232, 31, 27, 0, 0), (262, 29, 26, 0, 1), (300, 35, 31, 0, 3), (340, 46, 39, 1, 6), (380, 59, 48, 2, 11), (420, 75, 59, 5, 17), (460, 93, 71, 9, 24), (500, 113, 83, 15, 32), (540, 131, 93, 21, 40), (580, 146, 101, 26, 47)], float)
OPEN = np.array([(336, 0), (350, 9), (380, 21), (420, 29), (460, 34), (500, 38), (570, 43)], float)


def hem(a):
    """The drawing's height of the hem at each angle (0 in front, 90 on its left, +X): two long points before, short behind."""
    a = np.abs((np.asarray(a, float) + 180) % 360 - 180)
    return 503 + 62 * np.exp(-((a - 52) / 42.0) ** 2) - 10 * smoothstep(150, 180, a)


def coat(a, v, lift=0.0):
    a, v, lift = np.broadcast_arrays(np.asarray(a, float), np.asarray(v, float), np.asarray(lift, float))
    Y = 232 + (hem(a) - 232) * v; w, d, cx, cy = (np.interp(Y, COAT[:, 0], COAT[:, i]) for i in (1, 2, 3, 4)); r = np.radians(a)
    fold = 1 + 0.035 * smoothstep(330, 520, Y) * np.cos(7 * r + 0.6)
    return px(cx + np.sin(r) * (w * fold + lift / Q), cy - np.cos(r) * (d * fold + lift / Q), Y)


def add_coat(b):
    wide = lambda v: np.interp(232 + (hem(20.0) - 232) * v, OPEN[:, 0], OPEN[:, 1])
    def lining(u, v):
        o = wide(v); return coat(o + (360 - 2 * o) * u, v * 0.985, -0.003)
    V, F = outward(sheet(lining, 73, 25, 0.006)); half = 73 * 25; out = np.linalg.norm(V[:half, :2] - px(0, 15, 400)[:2], axis=1).mean() > np.linalg.norm(V[half:, :2] - px(0, 15, 400)[:2], axis=1).mean()
    C = np.tile(srgb(LINING), (len(V), 1)); inner = slice(half, None) if out else slice(0, half); C[inner] = ramp(np.clip((V[inner, 2] - 0.2) / 0.35, 0, 1), [(0, LINING2), (1, "#3C2A14")])
    b.add("lining", (V, F), None, "body", tint=C, fuse=False, surface="metal")
    H = Coins(300); rows = 14; r = 0.0186
    for j in range(rows):
        v = (j + 0.75) / rows; o = float(wide(v)); A = np.linspace(o, 360 - o, 361); P = coat(A, v); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); n = max(int(round(s[-1] / 0.0318)), 6)
        t = ((np.arange(n) + 0.5 * (j % 2)) / n) if o < 1 else np.linspace(0.0, 1.0, n + (j % 2))
        for a in np.interp(t * s[-1], s, A):
            p = coat(a, v); da = coat(a + 1, v) - coat(a - 1, v); dv = coat(a, min(v + 0.02, 1.0)) - coat(a, v - 0.02); n_ = unit(*np.cross(dv, da)); down = unit(*dv); out = p - px(0, 15, 400); n_ = n_ * np.sign(n_[:2] @ out[:2])
            H.coin(p + n_ * 0.007, n_ - down * 0.2, -down, r * (0.88 + 0.16 * v), long=1.16, dark=0.42)
    H.done(b, "coat", "body")


# ==== the yoke, the shoulders ===================================================================================================
#       round the neck from the front by +X: x, y back, the drawing's height; the outer rim, then the neck's edge
RIM = [(0, -37, 243), (30, -34, 233), (52, -21, 216), (67, 3, 199), (59, 27, 202), (34, 42, 216), (0, 47, 228)]
NECK = [(0, -23, 222), (13, -20, 219), (22, -10, 214), (24, 2, 210), (20, 14, 206), (11, 21, 204), (0, 23, 203)]
ring = lambda L: L + [(-x, y, Y) for x, y, Y in L[-2:0:-1]]


def add_yoke(b):
    A, B = (np.array(spline([np.array(p, float) for p in ring(L)], closed=True, n=72)) for L in (RIM, NECK)); A, B = np.vstack([A, A[:1]]), np.vstack([B, B[:1]])
    def S(u, v):
        i = np.rint(u * 72).astype(int); P = B[i] + (A[i] - B[i]) * v[..., None]; P[..., 2] -= 7 * np.sin(np.pi * v); return px(P[..., 0], P[..., 1], P[..., 2])
    metal(b, "yoke", sheet(S, 73, 8, 0.008), STEEL, "body")
    metal(b, "rim", loop([px(*p) for p in A[:-1:3]], 0.0068, seg=8, per=2), GOLD, "body"); metal(b, "collar", loop([px(*p) for p in B[:-1:4]], 0.0046, seg=7, per=2), GOLD, "body")
    H = Coins(7, (0.6, 0.4, 0.0))
    for i, t in enumerate(np.linspace(-0.2, 0.2, 7)):
        if i == 3:
            continue
        j = int(round(t * 72)) % 72; q = S(np.array([[j / 72]]), np.array([[0.56]]))[0, 0]; e = S(np.array([[j / 72]]), np.array([[0.9]]))[0, 0] - S(np.array([[j / 72]]), np.array([[0.1]]))[0, 0]; w = S(np.array([[((j + 1) % 72) / 72]]), np.array([[0.56]]))[0, 0] - q
        n = unit(*np.cross(e, w)); n = n * np.sign(n[2] + 1e-9); H.coin(q + n * (0.009 + 0.006 * (i % 2)), n, -e, 0.0145, metal=(0, 1, 0, 0, 1, 0, 1)[i], dark=0.1)
    H.coin(px(0, -47, 240), (0, -1, 0.3), (0, 0, 1), 0.0215, thick=0.009, metal=0, long=1.12, seg=18); H.done(b, "gems", "body")


def add_shoulders(b):
    H = Coins(33)
    for s in (1, -1):
        t = "R" if s > 0 else "L"; c0, c1 = np.array([46, 3, 226.0]), np.array([74, -2, 282.0]); ax = unit((c1 - c0)[0], (c1 - c0)[1], -(c1 - c0)[2]); e1 = unit(*np.cross((0, 1.0, 0), ax)); e2 = np.array([0, 1.0, 0])
        def cone(a, v, lift=0.0):
            c = c0 + (c1 - c0) * v; r = 18.5 + 12 * v; k = np.radians(a); o = e1 * math.cos(k) * r + e2 * math.sin(k) * r * 0.95; p = px(c[0] + o[0], c[1] + o[1], c[2] - o[2]); d = unit(*(e1 * math.cos(k) + e2 * math.sin(k))); return (p + d * lift) * (s, 1, 1), d * (s, 1, 1)
        cap = lambda u, v: np.stack([np.stack([cone(360 * uu, -0.42 + 0.72 * vv, 0.004 - 0.03 * (1 - vv) ** 3)[0] for uu, vv in zip(U, W)]) for U, W in zip(u, v)])
        metal(b, "pauldron" + t, sheet(cap, 25, 7, 0.007), STEEL, "arm" + t)
        metal(b, "band" + t, loop([cone(a, 0.3, 0.006)[0] for a in range(0, 360, 30)], 0.0056, seg=7, per=2), GOLD, "arm" + t)
        for j, v in enumerate((0.46, 0.71, 0.96)):
            n = 7
            for i in range(n):
                p, d = cone(360 * (i + 0.5 * (j % 2)) / n, v, 0.0085 + 0.0035 * (i % 2) - 0.001 * j); w = ax * (s, 1, 1); H.coin(p, d - w * 0.2, -w, 0.0152 + 0.0014 * j, long=1.2, dark=0.42)
        H.done(b, "sleeve" + t, "arm" + t); H = Coins(34)


# ==== the ghost: a column of mist that thins to a tail, its neck and its arms ===================================================
ARMS = {"R": [(432, 236, 2), (451, 272, 2), (463, 301, 0), (482, 332, -8), (500, 364, -18)], "L": [(342, 238, 2), (329, 272, 2), (317, 303, 0), (290, 328, -12), (263, 352, -26)]}


def add_ghost(b):
    trunk = [(0, 0, 214, 15, 14), (0, 0, 250, 24, 20), (0, 0, 300, 25, 22), (0, -2, 345, 34, 30), (0, -1, 390, 38, 34), (3, 3, 440, 40, 34), (9, 9, 490, 34, 28), (18, 14, 535, 25, 22), (30, 16, 575, 14, 14), (45, 12, 602, 4, 4)]
    P = np.array(trunk, float); n = 60; T = np.linspace(0, len(P) - 1, n); L = np.stack([np.interp(T, np.arange(len(P)), P[:, i]) for i in range(5)], 1)
    for _ in range(3):
        L[1:-1] = (L[:-2] + 2 * L[1:-1] + L[2:]) / 4
    A = np.linspace(0, 2 * math.pi, 28, endpoint=False); V = np.vstack([px(x + np.sin(A) * w, y - np.cos(A) * d, np.full(28, Y)) for x, y, Y, w, d in L] + [px(0, 0, 206)[None], px(48, 11, 606)[None]])
    F = [[i * 28 + j, i * 28 + (j + 1) % 28, (i + 1) * 28 + (j + 1) % 28, (i + 1) * 28 + j] for i in range(n - 1) for j in range(28)] + [[(j + 1) % 28, j, n * 28] for j in range(28)] + [[(n - 1) * 28 + j, (n - 1) * 28 + (j + 1) % 28, n * 28 + 1] for j in range(28)]
    b.add("trunk", outward((V, F)), GHOST, "body")
    b.add("neck", tube([px(0, 0, 226), px(0, 0, 208), px(0, -2, 188)], [23 * Q, 18 * Q, 16 * Q]), GHOST, "head")
    b.add("tail2", tube([px(22, 16, 500), px(6, 24, 545), px(-14, 28, 580), px(-8, 30, 612)], [18 * Q, 13 * Q, 8 * Q, 1.5 * Q]), GHOST, "body")
    b.add("tail3", tube([px(26, 22, 500), px(48, 32, 545), px(64, 34, 580), px(58, 34, 612)], [18 * Q, 12 * Q, 7 * Q, 1.5 * Q]), GHOST, "body")
    for t, L in ARMS.items():
        b.add("arm" + t, tube([at(*p) for p in L], [15 * Q, 12.5 * Q, 10.5 * Q, 8 * Q, 7 * Q], seg=16), GHOST, "arm" + t)
    b.paint(lambda P: 0.7 * smoothstep(zz(500), zz(600), P[:, 2]), PALE, on=["trunk", "tail"])
    b.paint(lambda P: 0.65 * smoothstep(zz(395), zz(335), P[:, 2]), DEEP, on=["trunk"])
    for x0, y0, x1, y1, w in ((-12, 365, 8, 500, 6.5), (13, 372, 30, 520, 6.5)):           # folds of the mist, long and few
        def fold(P, x0=x0, y0=y0, x1=x1, y1=y1, w=w):
            Y = G - (P[:, 2] - Z0) / Q; t = np.clip((Y - y0) / (y1 - y0), 0, 1); x = x0 + (x1 - x0) * t ** 1.7; k = np.sin(np.pi * t) ** 0.6 * w
            return 0.62 * smoothstep(5.0, -4.0, np.abs(P[:, 0] / Q - x) - k) * (P[:, 1] < 0.01) * (Y > y0) * (Y < y1)
        b.paint(fold, DEEP, on=["trunk"])


# ==== the hands =================================================================================================================
def add_hands(b):
    for t, L in ARMS.items():
        s = 1 if t == "R" else -1; e, w = at(*L[2]), at(*L[4]); d = unit(*(w - e)); a = unit(*np.cross(d, (0, 1.0, 0.0))); c = np.cross(d, a); LL = np.linalg.norm(w - e)
        #  the bracer: a flared mouth at the elbow, running out in a point behind it, slim to the wrist
        prof = [(0.08, 0.0172), (0.16, 0.0156), (0.36, 0.0128), (0.66, 0.0106), (0.96, 0.0102)]
        def sleeve(u, v, e=e, d=d, a=a, c=c, LL=LL, s=s):
            k = 2 * math.pi * u; r = np.interp(0.08 + 0.88 * v, [p[0] for p in prof], [p[1] for p in prof]); l = (0.08 + 0.88 * v) * LL - 0.022 * (1 - v) ** 2 * np.clip(np.cos(k + (0 if s > 0 else math.pi)), 0, 1) ** 2
            return e + d * l[..., None] + a * (np.cos(k) * r)[..., None] + c * (np.sin(k) * r)[..., None]
        metal(b, "bracer" + t, sheet(sleeve, 21, 9, 0.006), STEEL, "arm" + t)
        for i, v in enumerate((0.0, 1.0)):
            U = np.linspace(0, 1, 12, endpoint=False); metal(b, f"cuff{t}{i}", loop(list(sleeve(U, np.full(12, v))), 0.0046 if i else 0.0042, seg=7, per=2), GOLD, "arm" + t)
        #  a long bony hand, its fingers spread and hooked
        side = np.array([0.853, 0.522, 0.0]) * s; away = np.array([0.522, -0.853, 0.0]); palm = w + d * 0.024; metal(b, "palm" + t, ell(palm, (0.0135, 0.0105, 0.021), rot=(0, (-32 if s > 0 else 38), 0), sub=3), STEEL, "arm" + t)
        down = np.array([0, 0, -1.0]); root = w + d * 0.034
        for i, (f, out, L1, L2, L3, h) in enumerate(((-1.35, -0.95, 0.03, 0.026, 0.026, 0.55), (-0.45, 0.35, 0.036, 0.03, 0.03, 0.75), (0.3, 0.75, 0.038, 0.033, 0.031, 0.8), (1.05, 1.2, 0.034, 0.03, 0.029, 0.85))):
            o = root + side * 0.0095 * f + (d * -0.012 if i == 0 else 0); k1 = unit(*(d * 0.9 + side * 0.42 * out + away * 0.1)); k2 = unit(*(down * 0.95 + side * (0.12 * out if i else -0.2))); k3 = unit(*(down * 0.8 - side * h * (1 if i else -0.5)))
            J = [o, o + k1 * L1, o + k1 * L1 + k2 * L2, o + k1 * L1 + k2 * L2 + k3 * L3]
            metal(b, f"finger{t}{i}", tube([J[0], (J[0] + J[1]) / 2, J[1], (J[1] + J[2]) / 2, J[2]], [0.0074, 0.0056, 0.0072, 0.0052, 0.0062], seg=9, per=3), STEEL, "arm" + t)
            metal(b, f"claw{t}{i}", tube([J[2] + (J[1] - J[2]) * 0.12, J[2] + (J[3] - J[2]) * 0.5 + down * 0.003, J[3]], [0.0082, 0.006, 0.0008], seg=9, per=4), GOLD, "arm" + t)


# ==== the helm ==================================================================================================================
K = 1.16                                                                         # the head a little over the drawing's size, about its chin
hy = lambda Y: 203 - (203 - np.asarray(Y, float)) * K
SHELL = np.array([(117, 0.03), (118.5, 0.3), (122, 0.52), (128, 0.72), (136, 0.87), (145, 0.96), (157, 1.0), (170, 0.985), (185, 0.93), (203, 0.86)])
GAP = np.array([(145.5, 3), (147, 30), (149.5, 43), (153, 50), (158, 52.5), (163, 49), (167, 41), (171, 31), (175, 26), (182, 23.5), (203, 21)], float)


def helm(a, Y, lift=0.0):
    """A place on the helm by its bearing (0 the nose, degrees toward +X) and the drawing's height."""
    a, Y, lift = np.broadcast_arrays(np.asarray(a, float), np.asarray(Y, float), np.asarray(lift, float)); k = np.interp(Y, SHELL[:, 0], SHELL[:, 1]); r = np.radians(a); up = np.clip((140 - Y) / 24, 0, 1)
    p = px(np.sin(r) * (30.5 * K * k), 4 - np.cos(r) * (36 * K * k), hy(Y)); n = np.stack([np.sin(r), -np.cos(r), 0 * r], -1) * (1 - 0.75 * up[..., None]) + np.array([0, 0, 1.0]) * up[..., None]
    return p + n * lift[..., None]


def add_helm(b):
    metal(b, "dome", sheet(lambda u, v: helm(360 * u + 180, 117 + 29.2 * v ** 1.4), 49, 12, 0.006), STEEL, "head")
    foot = lambda u: np.interp(np.abs(u - 0.5), [0, 0.14, 0.27, 0.34, 0.42, 0.5], [177, 178, 183, 189, 200, 204])
    def cheeks(u, v):
        Y = 145.6 + (foot(u) - 145.6) * v ** 1.15; o = np.interp(Y, GAP[:, 0], GAP[:, 1]); back = np.clip(1 - np.abs(u - 0.5) / 0.3, 0, 1); return helm(o + (360 - 2 * o) * u, Y, 0.017 * back ** 0.8 * smoothstep(0.45, 1.0, v) ** 1.6)
    metal(b, "cheeks", sheet(cheeks, 61, 22, 0.006), STEEL, "head")
    b.add("void", ell(px(0, 6, hy(161)), (27.5 * K * Q, 32.5 * K * Q, 37 * K * Q), sub=4), VOID, "head", fuse=False, surface="skin")
    for s in (1, -1):                                                              # the gold edge of the opening, and a flame of gold over each eye
        E = [(o * s, Y) for Y, o in GAP[1:]] + [(24 * s, 205)]; metal(b, f"edge{s}", tube([helm(*p, 0.002) for p in [(6 * s, 147.5)] + E], [0.0052] + [0.0056] * len(E), seg=8, per=3), GOLD, "head")
        metal(b, f"spur{s}", cutout(lambda u, v, l: helm(u, v, l), [(q * s, Y) for q, Y in ((8, 149), (20, 144), (27, 131), (34, 144), (48, 151), (34, 150), (22, 149))], 0.0072, 0.007, 9.0), GOLD, "head")
    nose = lambda u, v: helm((u - 0.5) * 2 * np.interp(v, [0, 0.35, 0.62, 1], [13, 8, 6.5, 3]), 121 + 51 * v, 0.0062 + 0.003 * np.cos((u - 0.5) * math.pi)); metal(b, "nasal", sheet(nose, 7, 16, 0.009), GOLD, "head")
    back = lambda u, v: helm(180 + (u - 0.5) * 2 * np.interp(v, [0, 0.55, 1], [13, 8, 2.5]), 121 + 54 * v, 0.0045 + 0.003 * np.cos((u - 0.5) * math.pi)); metal(b, "comb", sheet(back, 7, 16, 0.009), GOLD, "head")


# ==== the crown =================================================================================================================
def add_crown(b):
    c = px(0, 5, hy(117)); r0 = 39.5 * Q; z = -0.006                                  # set down on the helm's top
    metal(b, "crownband", lathe(c, (0, 0, 1), [(r0 - 0.006, z), (r0 + 0.004, z), (r0 + 0.006, z + 0.003), (r0 + 0.003, z + 0.006), (r0 + 0.004, z + 0.016), (r0 + 0.0075, z + 0.019), (r0 + 0.0075, z + 0.0235), (r0 - 0.004, z + 0.0235), (r0 - 0.006, z)], seg=40), GOLD, "head")
    wall = lambda u, v: c + np.stack([np.sin(2 * math.pi * u) * (r0 + 0.007 * v), -np.cos(2 * math.pi * u) * (r0 + 0.007 * v), z + 0.022 + 0.026 * v], -1); metal(b, "crownwall", sheet(wall, 41, 4, 0.006), ("#6B4C22", "#A67C34", "#C99B45"), "head")
    H = Coins(5, (0.62, 0.38, 0.0))
    def ring(a, h, r, out=0.0, m=None):
        o = np.array([math.sin(math.radians(a)), -math.cos(math.radians(a)), 0]); h = 0.02 + (h - 0.02) * 0.8; R = r0 + 0.005 + 0.2 * (h - 0.02) + out; H.coin(c + o * R + (0, 0, z + h), o - (0, 0, 0.19), (0, 0, 1), r * 0.86, 0.0075, m, both=True)
    for i in range(11):
        ring(360 * (i + 0.5) / 11, 0.036, 0.0168, 0.0045)
    for i in range(5):                                                             # five peaks, the one before the highest
        a = 72 * i; tall = 1.0 if i == 0 else 0.72
        ring(a, 0.062, 0.0165, 0.011, 1 if i in (0, 2) else 0); ring(a - 24, 0.06, 0.0138, 0.005, 1 if i in (1, 4) else 0); ring(a + 24, 0.06, 0.0138, 0.005, 0)
        ring(a, 0.064 + 0.03 * tall, 0.0178 if i == 0 else 0.0165, 0.006, 0)
        if i == 0:
            ring(a, 0.124, 0.017, 0.001, 0)
    H.done(b, "crowncoins", "head")


def add_fire(b, k):
    """The ghost's own light: it burns in the crown and curls off the helm behind, a mesh of its own that glows."""
    c = px(0, 5, hy(117)); F = lambda n, L, R: b.add(n, tube([c + np.array(p) for p in L], R, seg=16, per=6), GHOST, "head", surface="glow")
    F("bowl", [(0, 0, 0.012), (0, 0, 0.044)], [0.038, 0.04])
    F("tongue0", [(0.004, 0.004, 0.045), (0.016, 0.012, 0.08), (0.004, 0.012, 0.11), (0.018, 0.018, 0.137), (0.036, 0.026, 0.153)], [0.03, 0.025, 0.0175, 0.0105, 0.001])
    F("tongue1", [(0.022, 0.012, 0.045), (0.042, 0.024, 0.075), (0.037, 0.024, 0.098), (0.05, 0.03, 0.118)], [0.022, 0.0145, 0.009, 0.001])
    F("tongue2", [(-0.018, 0.01, 0.045), (-0.036, 0.018, 0.07), (-0.029, 0.02, 0.092), (-0.04, 0.022, 0.108)], [0.02, 0.013, 0.008, 0.001])
    b.paint(lambda P: 0.85 * smoothstep(c[2] + 0.06, c[2] + 0.17, P[:, 2]), "#E2F6F1"); b.build(voxel=0.0068, smooth=4, name="fire")
    W = lambda n, L, R: b.add(n, tube([at(*p) for p in L], [r * Q for r in R], seg=14, per=6), GHOST, "head", surface="glow")
    W("curl0", [(388, 196, 22), (404, 186, 36), (428, 180, 46), (446, 164, 52), (446, 142, 54), (462, 124, 56), (482, 118, 58)], [15, 14, 12, 11, 9, 6, 0.6])
    W("curl1", [(424, 184, 46), (448, 184, 54), (466, 174, 58), (482, 172, 60)], [11, 9, 6, 0.6])
    b.paint(lambda P: 0.7 * smoothstep(zz(165), zz(110), P[:, 2]), "#DDF4EF"); b.build(voxel=0.0068, smooth=4, name="wisps")


# ==== the stacks ================================================================================================================
def add_stacks(b):
    H = Coins(9); g_, s_, c_ = 0, 1, 2
    for X, Y, y, r, m, lean in ((347, 530, -14, 19, ((0.3, s_), (0.36, c_), (1, g_)), (-0.006, 0)), (376, 508, 34, 18, ((1, g_),), (0, 0)), (382, 582, -44, 20, ((0.12, c_), (1, g_)), (0.002, 0)), (425, 548, -20, 20, ((0.45, s_), (0.55, c_), (0.86, s_), (0.9, c_), (1, s_)), (0.012, 0)),
                                (460, 600, 4, 19, ((0.14, c_), (0.8, g_), (0.9, c_), (1, g_)), (0.004, 0)), (311, 654, 0, 19, ((0.3, g_), (0.55, c_), (1, s_)), (0, 0)), (488, 656, 30, 17, ((0.3, c_), (1, s_)), (0, 0)), (404, 628, 62, 19, ((0.4, c_), (1, g_)), (0, 0)), (352, 664, 58, 18, ((1, s_),), (0, 0))):
        p = at(X, 700, y); H.pile(p[0], p[1], float(zz(722)), float(zz(Y)), r * Q, 0.0178, m, lean)
    for X, Y, y, n, m in ((282, 712, -18, (-0.45, -0.3, 0.8), g_), (456, 706, -38, (0.7, -0.75, 0.35), g_), (414, 718, -72, (0.0, -0.05, 1), c_)):
        H.coin(at(X, Y, y), n, (0.3, 0.6, 0.7), 0.0225, 0.0095, m, seg=18)
    H.done(b, "stacks", "root")


# ==== the lights in the helm ====================================================================================================
def add_eyes(b, k):
    inner = lambda s: (lambda u, v, l: helm(27.0 * s + np.asarray(u) * s, 157.5 - np.asarray(v), np.asarray(l) - 0.0065))
    circle = lambda w, h: [(w * math.cos(t), h * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 22, endpoint=False)]
    def lens(name, s, O, lift, look):
        V, F = cutout(inner(s), O, lift, 0.004, 5.0); m = len(V); C = np.tile(look, (m, 1)) if np.ndim(look) == 1 else look(V); b.add(name, (V, F), None, "head", tint=C, fuse=False, surface="glow", glow="#62D8D2")
    def lay(state):
        for s in (1, -1):
            t = "R" if s > 0 else "L"; mid = inner(s)(np.array([0.0]), np.array([0.0]), np.array([0.0]))[0]
            glow = lambda V, mid=mid: ramp(np.linalg.norm((V - mid) * (1, 1, 1.25), axis=1) / 0.0215, LIGHT)
            if state in ("Open", "Fierce"):
                O = circle(18.5, 9.2)
                if state == "Fierce":
                    O = [(u, min(v, 3.0 + 0.36 * u)) for u, v in O]
                lens("halo" + t, s, [(u * 1.22, v * 1.24 if v < 0 or state == "Open" else v * 1.1) for u, v in O], 0.0012, srgb("#1C6E70")); lens("eye" + t, s, O, 0.0034, glow)
            else:
                L = {"Shut": [(-17, -1.0), (-8, -3.6), (0, -4.4), (8, -3.6), (17, -1.0)], "Smile": [(-17, -4.0), (-8, 1.6), (0, 3.4), (8, 1.6), (17, -4.0)], "Squeeze": [(17, 6.5), (4, 2.6), (-13, -0.5), (4, -3.6), (17, -7.0)]}[state]
                P = np.array([inner(s)(np.array([u]), np.array([v]), np.array([0.004]))[0] for u, v in L]); V, F = tube(P, [0.0022, 0.0036, 0.004, 0.0036, 0.0022], seg=8, per=4); b.add("eye" + t, outward((V, F)), "#7FF0EA", "head", fuse=False, surface="glow", glow="#62D8D2")
    states(b, lay)


def bullionaire(src, out):
    k = Kit(src, coat="metal"); b = Bird(k)
    add_ghost(b); add_stacks(b); add_coat(b); add_yoke(b); add_shoulders(b); add_hands(b); add_helm(b); add_crown(b)
    for p in k.parts:
        if p["fuse"]:
            p["surface"] = "skin"
    def weigh(P, W, bi):                                                          # the tail's end stays by the stacks
        t = 0.8 * smoothstep(zz(500), zz(600), P[:, 2]); m = W[:, bi["body"]] * t; W[:, bi["body"]] -= m; W[:, bi["root"]] += m; return W
    k.weigh = weigh
    b.build(voxel=0.0066, smooth=4, band=0.006, wband=0.035)
    add_fire(b, k); add_eyes(b, k)
    for o in k.arm.children:
        if o.type == "MESH":
            for t in "RL":
                if "arm" + t in o.vertex_groups and "body" in o.vertex_groups:
                    share(o, "arm" + t, "body", 0.62)
    k.export(out)


if __name__ == "__main__":
    bullionaire(*args())
