# Racoroi, the armoured crayfish (Carpathia No. 10154, Water / Steel), sculpted from nothing on the skeleton and clips of the
# game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/racoroi.py -- <the export's Racoroi.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10154-Racoroi.jpg) and its brief (CP-dex-3b-river-and-caves-more,
# "154. Racoroi: an armoured crayfish"): a crayfish in a knight's harness of dull dark bronze, seen almost from the side. A
# carapace of fitted plates, a tail of six lapped bands that arches up behind into a fan of five; a small helmet with two
# slits and a small dark eye over a folded brown face; long thin feelers swept up and back; four pairs of thin legs like
# blades; one small claw held up, one down; and on a stout jointed arm the hammer: a cuff like a bucket and out of it a fist
# of three great blocks (a cube, a square band, a hooked cap) over dark red flesh, as long as the whole carapace.
#
# Laid out in the picture's own pixels: a place is (across, down, depth toward the game's front camera), AT puts it in the
# model. The armour is Panels (an outline and all that is painted on it triangulated together, so rims, rivets and glints
# are exact on one skin) wrapped about Sweeps (a line with a half height and a half breadth at each place).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils.geometry import delaunay_2d_cdt
from sculptkit import Kit, ell, srgb, smoothstep, spline, frames, volume, args

MID, LIT, DARK, DEEP, EDGE, GLINT = "#51442D", "#665737", "#3A3020", "#241C13", "#857650", "#A99B74"
FLESH, FLESHHI, FLESHLO = "#40221F", "#562D28", "#2A1513"
FACE, FACEHI, FACELO, TUSK = "#574529", "#6E593A", "#35281A", "#8B7850"
FEEL, FEELLO, INK = "#BC6A24", "#74401A", "#0E0B09"

FRONT = math.radians(31.5)                                               # the game's front camera; the creature itself is turned so that it sees its flank
T = np.array((math.sin(FRONT), -math.cos(FRONT), 0.0)); R = np.array((math.cos(FRONT), math.sin(FRONT), 0.0)); UP = np.array((0, 0, 1.0))
U, X0, D0, FLOOR = 0.00095, 592.0, 10.0, 822.0


def AT(p):
    p = np.asarray(p, float); return (R * (p[..., :1] - X0) + T * (p[..., 2:3] - D0) + UP * ((FLOOR - p[..., 1:2] + p[..., 2:3] * 0.1736) / 0.985)) * U


def plan(g):
    """A level direction, g degrees from the picture's right toward the viewer."""
    g = np.radians(np.asarray(g, float))[..., None]; return R * np.cos(g) + T * np.sin(g)


# ==== shapes on a plate ============================================================================================================
def curve(*runs, per=6):
    """Points through runs of points, each run a smooth curve, with a corner where one run ends and the next begins."""
    return np.vstack([spline([(x, y, 0) for x, y in r], per=per)[:-1, :2] if len(r) > 2 else np.array(r, float)[:-1] for r in runs] + [np.array(runs[-1][-1:], float)])


def ring(c, rx, ry=None, n=48, turn=0.0):
    s = np.linspace(0, 2 * math.pi, n, endpoint=False); p = np.stack([np.cos(s) * rx, np.sin(s) * (ry or rx)], 1); q = math.radians(turn)
    return p @ np.array(((math.cos(q), math.sin(q)), (-math.sin(q), math.cos(q)))) + np.array(c, float)


def wide(w, n):
    w = np.atleast_1d(np.array(w, float)); return np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(w)), w)


def stroke(pts, w, per=6, closed=False, raw=False):
    """A line w broad along pts (a number, or one at each of them): the outline of what the brush leaves."""
    Q = np.asarray(pts, float) if raw else spline([(x, y, 0) for x, y in pts], per=per, closed=closed)[:, :2]
    d = np.roll(Q, -1, 0) - np.roll(Q, 1, 0) if closed else np.gradient(Q, axis=0); d /= np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-9)
    o = np.stack([-d[:, 1], d[:, 0]], 1) * (wide(w, len(Q)) / 2)[:, None]
    if closed: return [Q + o, (Q - o)[::-1]]
    h = np.linalg.norm(o, axis=1); cap = lambda i, s: [Q[i] + s * d[i] * h[i] * math.cos(g) + o[i] * s * math.sin(g) for g in np.radians((50, 0, -50))]
    return [np.vstack([Q + o] + ([cap(-1, 1)] if h[-1] > 1 else []) + [(Q - o)[::-1]] + ([cap(0, -1)] if h[0] > 1 else []))]


def within(P, loops):
    """True for the places P that loops go round (a loop walked the other way is a hole)."""
    w = np.zeros(len(P), int)
    for L in loops:
        a = np.asarray(L, float); b = np.roll(a, -1, 0)
        for i in range(0, len(P), 4000):
            x, y = P[i:i + 4000, :1], P[i:i + 4000, 1:]; left = (b[:, 0] - a[:, 0]) * (y - a[:, 1]) - (x - a[:, 0]) * (b[:, 1] - a[:, 1])
            w[i:i + 4000] += ((a[:, 1] <= y) & (b[:, 1] > y) & (left > 0)).sum(1) - ((a[:, 1] > y) & (b[:, 1] <= y) & (left < 0)).sum(1)
    return w != 0


def turned(L):
    L = np.asarray(L, float); s = (L[:, 0] * np.roll(L[:, 1], -1) - np.roll(L[:, 0], -1) * L[:, 1]).sum(); return L if s > 0 else L[::-1]


def inset(O, d):
    """The outline O drawn in by d."""
    O = turned(O); e = np.roll(O, -1, 0) - np.roll(O, 1, 0); e /= np.maximum(np.linalg.norm(e, axis=1, keepdims=True), 1e-9); return O + np.stack([-e[:, 1], e[:, 0]], 1) * d


# ==== panels and solids ============================================================================================================
class Panel:
    """An outline and what is painted on it, one over the other. A colour is one, or a function of the places; clip: outlines
    that a painted shape is kept inside of. With no base only what is painted is there."""

    def __init__(self, O, base=None, grid=17.0):
        self.O, self.base, self.grid, self.areas = turned(O), base, grid, []

    def paint(self, loops, colour, clip=None):
        self.areas.append((loops, colour, clip)); return self

    def lines(self, L, runs):
        """Strokes along one line, broad ones first: (breadth, colour) each."""
        for w, c in runs: self.paint(stroke(L, w, raw=True), c)
        return self

    def mesh(self, seed=()):
        """The places (n x 2), the triangles, and each triangle's area (-1: the ground)."""
        X, E = [], []; g = self.grid
        def add(L):
            L = np.asarray(L, float); L = L[np.linalg.norm(L - np.roll(L, 1, 0), axis=1) > 0.05]; out = []
            for p, q in zip(L, np.roll(L, -1, 0)):
                k = max(1, int(math.ceil(np.linalg.norm(q - p) / (g * 0.8)))); out += [p + (q - p) * i / k for i in range(k)]
            s = len(X); X.extend(out); E.extend((s + i, s + (i + 1) % len(out)) for i in range(len(out)))
        add(self.O)
        for loops, _, clip in self.areas:
            for L in loops: add(L)
            for L in clip or (): add(L)
        fixed = np.array(X); lo, hi = self.O.min(0), self.O.max(0); free = [np.asarray(s, float) for s in seed]
        rows = [(x + (g / 2 if j % 2 else 0), y) for j, y in enumerate(np.arange(lo[1] + g / 2, hi[1], g * 0.87)) for x in np.arange(lo[0] + g / 2, hi[0], g)]; free.append(np.array(rows)); free = np.vstack(free)
        free = free[within(free, [self.O])]; near = np.full(len(free), 9e9)
        for i in range(0, len(fixed), 500): near = np.minimum(near, np.sqrt(((free[:, None] - fixed[None, i:i + 500]) ** 2).sum(2)).min(1))
        free = free[near > g * 0.42]
        V, _, F, *_ = delaunay_2d_cdt([tuple(p) for p in np.vstack([fixed, free]).tolist()], E, [], 0, 1e-3, False)
        V = np.array([v[:] for v in V]); F = np.array([list(f) for f in F]); m = V[F].mean(1); keep = within(m, [self.O]); F, m = F[keep], m[keep]; tone = np.full(len(F), -1)
        for i, (loops, _, clip) in enumerate(self.areas):
            q = within(m, loops)
            for L in clip or (): q &= within(m, [L])
            tone[q] = i
        if self.base is None: F, tone = F[tone >= 0], tone[tone >= 0]
        a, b, c = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]; s = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0]); F = F[np.abs(s) > 1e-6]; tone = tone[np.abs(s) > 1e-6]; self.f = F
        return V, F, tone

    def painted(self, V, F, tone):
        """The same with a point of its own for each colour that meets there: places, faces, colours."""
        key = np.stack([np.repeat(tone, 3), F.ravel()], 1); u, ix = np.unique(key, axis=0, return_inverse=True); Q = V[u[:, 1]]; C = np.zeros((len(u), 3))
        for i in np.unique(u[:, 0]):
            s = u[:, 0] == i; c = self.base if i < 0 else self.areas[i][1]; C[s] = c(Q[s]) if callable(c) else srgb(c)
        return Q, np.asarray(ix).reshape(-1, 3), C


def rim(V, F, O):
    """The outline as the panel's own points have it, in order, with how far round each lies."""
    n = {}
    for f in F.tolist():
        for p, q in zip(f, f[1:] + f[:1]): e = (min(p, q), max(p, q)); n[e] = n.get(e, 0) + 1
    I = np.array(sorted({v for e, k in n.items() if k == 1 for v in e})); a, b = O, np.roll(O, -1, 0); d = b - a; L = (d ** 2).sum(1); s = []
    for v in I:
        q = np.clip(((V[v] - a) * d).sum(1) / np.maximum(L, 1e-12), 0, 1); e = ((a + d * q[:, None] - V[v]) ** 2).sum(1); j = int(e.argmin()); s.append((j + q[j]) / len(O) if e[j] < 0.01 else -1)
    s = np.array(s); I, s = I[s >= 0], s[s >= 0] % 1.0; o = np.argsort(s, kind="stable"); return I[o], s[o]


def facing(Q, G, way):
    """The triangles turned to look out of the picture (way 1) or into the wall (-1)."""
    a, b, c = Q[G[:, 0]], Q[G[:, 1]], Q[G[:, 2]]; s = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0]); return np.where((s * way > 0)[:, None], G[:, ::-1], G)


def solid(k, name, F, B, front, back, place, wall, bone, bulge=1.5, surface="scales"):
    """A closed piece: the panel F with its heights front(a, b), the panel B behind it with its own, a wall between them.
    place(a, b, t) puts a place of the panel, t over its ground, in the model."""
    X, K, G_ = [], [], []; n = 0; sides = []
    for P, h, way in ((F, front, 1), (B, back, -1)):
        V, G, tone = P.mesh(); Q, G, C = P.painted(V, G, tone); G = facing(Q, G, way); X.append(place(Q[:, 0], Q[:, 1], h(Q[:, 0], Q[:, 1]))); K.append(C); G_ += (G + n).tolist(); n += len(Q); I, s = rim(V, P.f, P.O); sides.append((V[I], s))
    (A, sa), (D, sd) = sides; o = inset(A, -1.0) - A; o /= np.maximum(np.linalg.norm(o, axis=1, keepdims=True), 1e-9); L, M = len(A), len(D); W = np.tile(srgb(wall), (max(L, M), 1)); rows = []
    ta = front(A[:, 0], A[:, 1]); tb = np.interp(sa, np.concatenate([sd - 1, sd, sd + 1]), np.tile(back(D[:, 0], D[:, 1]), 3))
    for q, g in ((0.0, 0.0), (0.2, bulge), (0.85, bulge * 0.5)): rows.append(np.arange(n, n + L)); X.append(place(A[:, 0] + o[:, 0] * g, A[:, 1] + o[:, 1] * g, ta * (1 - q) + tb * q)); K.append(W[:L]); n += L
    order = int(np.argmin(np.abs(((sd - sa[0] + 0.5) % 1) - 0.5))); last = np.roll(np.arange(n, n + M), -order); X.append(place(D[:, 0], D[:, 1], back(D[:, 0], D[:, 1]))); K.append(W[:M]); n += M; X = np.vstack(X)
    s2 = np.roll(sd, -order) - sa[0]; s2 -= np.round(s2[0]); s2 = (s2 - s2[0]) % 1 + s2[0]; s1 = sa - sa[0]; S = [[r0[i], r0[(i + 1) % L], r1[(i + 1) % L], r1[i]] for r0, r1 in zip(rows, rows[1:]) for i in range(L)]; i = j = 0; r = rows[-1]
    while i < L or j < M:
        ni = s1[i + 1] if i + 1 < L else 1.0; nj = s2[j + 1] if j + 1 < M else 1.0 + s2[0]
        if j >= M or (i < L and ni <= nj): S.append([r[i % L], r[(i + 1) % L], last[j % M]]); i += 1
        else: S.append([r[i % L], last[(j + 1) % M], last[j % M]]); j += 1
    # the wall is wound against the front: the front's own triangles (way 1) walk its rim backward in the outline's order
    G_ += [[int(v) for v in f] for f in S]
    if volume(X, G_) < 0: G_ = [f[::-1] for f in G_]
    k.add(name, (X, G_), np.vstack(K), bone, fuse=False, surface=surface)


def off_rim(Q, O):
    """How far the places Q lie inside the outline O."""
    a, b = O, np.roll(O, -1, 0); d = b - a; L = np.maximum((d ** 2).sum(1), 1e-12); out = np.empty(len(Q))
    for i in range(0, len(Q), 1000):
        q = Q[i:i + 1000, None]; s = np.clip(((q - a) * d).sum(2) / L, 0, 1); out[i:i + 1000] = np.sqrt(((a + d * s[..., None] - q) ** 2).sum(2)).min(1)
    return out


def mixed(a, b, f):
    a, b = srgb(a), srgb(b); return lambda Q: a + (b - a) * np.clip(f(Q), 0, 1)[:, None]


def along(x, xs, ys):
    """A smooth run through values: ys at xs."""
    S = spline([(a, b, 0) for a, b in zip(xs, ys)], per=10) if len(xs) > 2 else np.array([(a, b, 0) for a, b in zip(xs, ys)], float); return np.interp(x, S[:, 0], S[:, 1])


class Sweep:
    """A line through places of the picture with a half height H (along n) and a half breadth W (along s) at each of them.
    A place on it is (x along it, y round it from n toward s, in pixels at the radius rho, t out from it). side: the angle in
    plan of s at each place, or None for a limb whose n looks at the viewer and whose s lies to the picture's right."""

    def __init__(self, pts, H, W, side=None, rho=64.0, power=2.3):
        P = AT(spline(pts, per=16)); self.s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]) / U; self.P, self.rho, self.p = P, rho, 2 / power; at = self.s[::16]; self.L = self.s[-1]; self.at = at
        t = np.gradient(P, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True); self.H, self.W = along(self.s, at, H), along(self.s, at, W)
        if side is None: n = T - t * (t @ T)[:, None]; n /= np.linalg.norm(n, axis=1, keepdims=True); s = np.cross(t, n); s = s * np.sign(s[0] @ R)
        else: s = plan(along(self.s, at, side)); s = s - t * (s * t).sum(1, keepdims=True); s /= np.linalg.norm(s, axis=1, keepdims=True); n = np.cross(s, t); n = n * np.sign(n[0] @ UP)
        self.t, self.n, self.S = t, n, s

    def frame(self, x):
        g = lambda M: np.stack([np.interp(x, self.s, M[:, i]) for i in range(3)], -1); over = np.where(x < 0, x, np.maximum(x - self.L, 0))[..., None]; return g(self.P) + g(self.t) * over * U, g(self.t), g(self.n), g(self.S)

    def __call__(self, x, y, t=0.0):
        x, y, t = np.broadcast_arrays(*(np.asarray(q, float) for q in (x, y, t))); C, _, n, s = self.frame(x); h, w = np.interp(x, self.s, self.H) + t, np.interp(x, self.s, self.W) + t; c, q = np.cos(y / self.rho), np.sin(y / self.rho)
        return C + (n * (np.sign(c) * np.abs(c) ** self.p * h)[..., None] + s * (np.sign(q) * np.abs(q) ** self.p * w)[..., None]) * U


class Board:
    """A flat ground: c its middle, m the way it looks, a to the right along it, b down, t out."""

    def __init__(self, c, m, up=(0, 0, 1.0)):
        self.c = AT(np.array(c, float)); self.m = np.array(m, float) / np.linalg.norm(m); e = np.cross(np.array(up, float), self.m); self.e = e / np.linalg.norm(e); self.u = np.cross(self.m, self.e)

    def __call__(self, a, b, t=0.0):
        a, b, t = np.broadcast_arrays(*(np.asarray(q, float) for q in (a, b, t))); return self.c + (self.e * a[..., None] - self.u * b[..., None] + self.m * t[..., None]) * U


def plate(k, name, place, O, bone, base=None, thick=8.0, top=0.0, rims=None, rimw=8.0, edge=None, rivets=(), glints=(), marks=(), grid=17.0, surface="scales", inner=DEEP, groove=True, soft=5.0, r=6.0, closed=False):
    """A plate of armour: its ground in base's tones, a worn bright rim (all round, or along the lines rims), a dark line
    inside it, rivets, glints ((points, breadth) each), its edge rounded off. top: its height, a number or a function."""
    F = Panel(O, base or MID, grid); O = F.O; h = top if callable(top) else (lambda a, b: np.full(np.shape(a), float(top))); e = edge or EDGE
    if rims is None:
        F.paint([O, inset(O, rimw)[::-1]], e)
        if groove: F.paint(stroke(inset(O, rimw + 2.6), 5.2, raw=True, closed=True), DEEP)
    else:
        for L in rims:
            L = np.asarray(L, float); d = np.gradient(L, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True); o = np.stack([-d[:, 1], d[:, 0]], 1); o = o * np.sign(((O.mean(0) - L.mean(0)) * o.mean(0)).sum()); F.paint(stroke(L + o * rimw / 2, rimw, raw=True), e, [O])
            if groove: F.paint(stroke(L + o * (rimw + 2.6), 5.2, raw=True), DEEP, [O])
    for loops, c in marks: F.paint(loops, c, [O])
    for L, w in glints: F.paint(stroke(L, [w * 0.2, w, w, w * 0.2]), GLINT, [O])
    for c in rivets: F.paint([ring(c, r + 2.6, n=12)], DEEP); F.paint([ring(c, r, n=12)], EDGE)
    edges = [np.vstack([L, np.asarray(L)[::-1]]) for L in rims] if closed else [O]; drop = lambda a, b: np.clip(1 - np.min([off_rim(np.stack([a, b], 1), E) for E in edges], 0) / soft, 0, 1) ** 2 * soft * 0.6
    solid(k, name, F, Panel(O, inner, grid * 1.7), lambda a, b: h(a, b) - drop(a, b), lambda a, b: h(a, b) - (thick(a, b) if callable(thick) else thick), place, DARK, bone, surface=surface)


def loft(k, name, pts, radii, tone, bone, ring_=14, per=6, face=T, power=2.0, bump=None, surface="scales", glint=None):
    """A tapering limb through places of the picture: radii (across, deep) at each; tone(u, c, s) its colours, u along it, c
    toward the viewer, s to the side; bump(u, c, s) swells it."""
    P = AT(spline(pts, per=per)); m = len(P); r = np.array([q if np.ndim(q) else (q, q) for q in radii], float); x = np.linspace(0, len(r) - 1, m); w, h = np.interp(x, range(len(r)), r[:, 0]), np.interp(x, range(len(r)), r[:, 1]); t, A, B = frames(P, face=face); A = A * np.sign(A[0] @ R + 1e-9)
    P = np.vstack([P[:1] - t[:1] * h[0] * 0.35 * U, P, P[-1:] + t[-1:] * h[-1] * 0.35 * U]); w, h = (np.concatenate([[q[0] * 0.72], q, [q[-1] * 0.72]]) for q in (w, h)); A, B = (np.vstack([q[:1], q, q[-1:]]) for q in (A, B)); m += 2; u = np.concatenate([[0], np.linspace(0, 1, m - 2), [1]])
    g = np.linspace(0, 2 * math.pi, ring_, endpoint=False); c, s = np.cos(g), np.sin(g); pw = 2 / power; cc, ss = np.sign(c) * np.abs(c) ** pw, np.sign(s) * np.abs(s) ** pw; k_ = np.ones((m, ring_)) if bump is None else 1 + bump(u[:, None], c[None], s[None])
    V = P[:, None] + (A[:, None] * (ss[None] * w[:, None] * k_)[..., None] + B[:, None] * (cc[None] * h[:, None])[..., None]) * U; uu, C, S = np.broadcast_arrays(u[:, None], c[None], s[None]); K = tone(uu.ravel(), C.ravel(), S.ravel()); V = V.reshape(-1, 3)
    F = [[i * ring_ + j, i * ring_ + (j + 1) % ring_, (i + 1) * ring_ + (j + 1) % ring_, (i + 1) * ring_ + j] for i in range(m - 1) for j in range(ring_)] + [list(range(ring_))[::-1], list(range((m - 1) * ring_, m * ring_))]
    if volume(V, F) < 0: F = [f[::-1] for f in F]
    k.add(name, (V, F), K, bone, fuse=False, surface=surface)


def toned(*stops):
    """Colours by a measure: (value, colour) stops."""
    x = [q for q, _ in stops]; C = np.array([srgb(c) for _, c in stops]); return lambda v: np.stack([np.interp(v, x, C[:, i]) for i in range(3)], -1)


def box(k, name, near, far, bone, tones, bevel=10.0, puff=0.05, glints=()):
    """A cast block: four corners toward the viewer and four behind them (from the upper left, clockwise), its edges rounded
    off and worn bright, its faces a little swollen. tones: near, far, top, foot, right, left. glints: (axis, end, (from, to)
    along each of the two others) in shares of the block."""
    X = np.array([near, far], float); size = np.array([np.linalg.norm(X[:, (1, 2)] - X[:, (0, 3)], axis=2).mean(), np.linalg.norm(X[:, (3, 2)] - X[:, (0, 1)], axis=2).mean(), np.linalg.norm(X[0] - X[1], axis=1).mean()]); r = np.minimum(2 * bevel / size, 0.6); V, F, C, seen = [], [], [], {}
    def put(p):                                                              # a place of the cube of -1..1 (right, down, near) in the picture
        q = np.clip(p, r - 1, 1 - r); d = (p - q) / r; d = d / max(np.linalg.norm(d), 1e-9); g = q + r * d; i = int(np.abs(p).argmax()); o = [j for j in range(3) if j != i]; g[i] *= 1 + puff * (1 - g[o[0]] ** 2) * (1 - g[o[1]] ** 2)
        x, y, z = (g + 1) / 2; top = lambda Q: Q[0] * (1 - x) * (1 - y) + Q[1] * x * (1 - y) + Q[2] * x * y + Q[3] * (1 - x) * y; return top(X[0]) * z + top(X[1]) * (1 - z)
    for n, (i, e) in enumerate(((2, 1), (2, -1), (1, -1), (1, 1), (0, 1), (0, -1))):
        o = [j for j in range(3) if j != i]; bars = [g for g in glints if g[0] == i and g[1] == e]; lines = [sorted({-1.0, r[j] / 2 - 1, r[j] - 1, -0.33 * (1 - r[j]), 0.33 * (1 - r[j]), 1 - r[j], 1 - r[j] / 2, 1.0} | {q for g in bars for q in g[2 + m]}) for m, j in enumerate(o)]
        for a0, a1 in zip(lines[0], lines[0][1:]):
            for b0, b1 in zip(lines[1], lines[1][1:]):
                m = ((a0 + a1) / 2, (b0 + b1) / 2); flat = all(abs(q) < 1 - r[j] for q, j in zip(m, o)); kind = 20 + n if not flat else 10 + n if any(g[2][0] < m[0] < g[2][1] and g[3][0] < m[1] < g[3][1] for g in bars) else n; f = []
                for a, b in ((a0, b0), (a1, b0), (a1, b1), (a0, b1)):
                    p = np.zeros(3); p[i], p[o[0]], p[o[1]] = e, a, b; w = put(p); key = (kind, *np.round(w, 3))
                    if key not in seen: seen[key] = len(V); V.append(AT(w)); C.append(srgb(GLINT) if 9 < kind < 20 else srgb(tones[n]) if kind < 10 or max((abs(p[j]) - 1) / r[j] for j in o) < -0.51 else srgb(EDGE))
                    f.append(seen[key])
                f = [v for q, v in enumerate(f) if v != f[q - 1]]
                if len(f) > 2: F.append(f if (e > 0) == (i != 1) else f[::-1])
    V = np.array(V)
    if volume(V, F) < 0: F = [f[::-1] for f in F]
    k.add(name, (V, F), np.array(C), bone, fuse=False, surface="scales")


def share(b, q, other="body"):
    """Hung on b by q (a number, or a function of the places) and on the body for the rest."""
    def w(P, nb, bi): W = np.zeros((len(P), nb)); a = q(P) if callable(q) else np.full(len(P), q); W[:, bi[b]] = a; W[:, bi[other]] += 1 - a; return W
    return w


# ==== the body and the tail ========================================================================================================
BODY = Sweep([(578, 470, 46), (640, 522, 10), (690, 553, -22), (735, 563, -50), (778, 541, -75), (802, 495, -92), (811, 445, -100), (815, 408, -104)],
             [66, 77, 70, 60, 55, 51, 46, 34], [74, 84, 80, 73, 67, 62, 56, 42], side=[60, 60, 60, 60, 57, 46, 34, 26], rho=70)


def tail_share(P):
    i = np.array([((BODY.P - p) ** 2).sum(1).argmin() for p in P]); return 0.8 * smoothstep(135, 250, BODY.s[i])


def add_body(k):
    hang = share("tail", tail_share); Y = 70 * math.radians(117); flesh = toned((-1, FLESHLO), (0.3, FLESHLO), (1, FLESH))
    C = [tuple(p) for p in [(590, 482, 40), (640, 526, 8), (690, 560, -24), (735, 572, -52), (784, 548, -78), (810, 498, -95), (817, 446, -102), (817, 424, -103)]]; seg = lambda u: np.abs((u * 9.0) % 1 - 0.5) * 2; loft(k, "under", C, [(60, 62), (68, 72), (62, 69), (55, 63), (49, 57), (45, 52), (40, 46), (30, 38)], lambda u, c, s: np.where(((seg(u) > 0.72) & (u < 0.9))[:, None], srgb(DEEP), np.where((seg(u) > 0.5)[:, None], srgb(EDGE), srgb(MID))), hang, ring_=18, per=14, bump=lambda u, c, s: 0.05 - 0.07 * (seg(u) > 0.72))
    tone = lambda Q: smoothstep(30, 112, np.abs(Q[:, 1] - 6)); ground = lambda Q: np.where((tone(Q) < 0.5)[:, None], mixed(LIT, MID, lambda q: tone(q) * 2)(Q), mixed(MID, DARK, lambda q: tone(q) * 2 - 1)(Q))
    rows = [(-8, 26, 6), (12, 98, 9), (86, 140, 8)] + [(a - 11, b, 7) for a, b in ((140, 176), (176, 214), (214, 253), (253, 292), (292, 332))] + [(321, 398, 5)]
    for i, (a, b, lip) in enumerate(rows):
        y = np.linspace(-1, 1, 25); last = i == len(rows) - 1; q = Y * (1.0 if i > 1 else 1.02); peak = 20 * np.clip(1 - np.abs(y) * 1.6, 0, 1) if last else 3 * np.cos(y * 2)
        back = np.stack([b + peak, y * q], 1); O = np.vstack([back, [(b - (b - a) * 0.42, q + 11), (a + 3, q - 4)], np.stack([np.full(9, float(a)), np.linspace(q - 14, -q + 14, 9)], 1), [(a + 3, -q + 4), (b - (b - a) * 0.42, -q - 11)]])
        w = b - a; m = (a + b) / 2 + 4; g = [([(m - w * 0.18, -8), (m, -6), (m + w * 0.12, -8)], 8), ([(m - w * 0.2, 34), (m, 38), (m + w * 0.16, 36)], 9)] if w < 60 else [([(a + 26, 26), (a + w * 0.45, 32), (b - 22, 30)], 11)]
        studs = [] if i == 0 else [(b - 24, s * (q - g_)) for s in (-1, 1) for g_ in (18, 50, 82)] if i == 1 else [(b - 17, s * (q - 22)) for s in (-1, 1)]
        top = (lambda A, B, a=a, b=b, lip=lip: -5 + (lip + 5) * smoothstep(a, b, A)) if i else (lambda A, B: 2 + 3 * np.cos(A * 0.62))
        plate(k, f"lame{i}", BODY, O, hang, ground, top=top, rivets=studs, glints=g if i in (1, 2) or last else (), grid=18, rimw=8 if i < 3 or last else 6.5, groove=i < 3 or last, edge=EDGE if i < 3 or last else "#7A6B46", r=7 if i == 1 else 6.5, marks=[] if i < 3 else [(stroke([(a + 14, y_) for y_ in np.linspace(-q + 6, q - 6, 21)], 7, raw=True), DEEP)])
    # the points under the tail
    for i, x in enumerate((205, 240, 275, 308)):
        for s in (1, -1):
            C0, t, n, sd = BODY.frame(np.array(float(x))); h, w = np.interp(x, BODY.s, BODY.H), np.interp(x, BODY.s, BODY.W); p = C0 + (-n * h * 0.72 + sd * s * w * 0.5) * U; d = -n * 0.62 + t * 0.62 + sd * s * 0.25; d /= np.linalg.norm(d); spike(k, f"point{i}{s}", p, d, 50, 13, hang, t)
    # the fan: five plates, the middle one before the others
    m = plan(-90 + 24 + 180); fan = Board((812, 426, -103), m); out = lambda g, l, a: (math.sin(math.radians(g)) * l + math.cos(math.radians(g)) * a, -math.cos(math.radians(g)) * l + math.sin(math.radians(g)) * a)
    for i, (g, L, w, dt) in enumerate(((-64, 104, 34, -20), (82, 98, 34, -20), (-27, 114, 36, -10), (48, 110, 37, -10), (12, 124, 39, 0))):
        O = np.array([out(g, *p) for p in ((-4, -15), (L * 0.5, -w * 0.7), (L - 14, -w), (L - 3, -w + 4), (L + 3, -w * 0.4), (L + 4, w * 0.4), (L - 3, w - 4), (L - 14, w), (L * 0.5, w * 0.7), (-4, 15))])
        band = [np.array([out(g, *p) for p in ((L - 15, -w - 2), (L + 9, -w - 2), (L + 9, w + 2), (L - 15, w + 2))])]; marks = [(band, EDGE), (stroke([out(g, L - 17, -w), out(g, L - 17, w)], 4.5, raw=True), DEEP)] + [(stroke([out(g, 40, 0), out(g, L - 30, 0)], 4.5, raw=True), DEEP)]
        d = np.array(out(g, 1, 0)); cup = lambda a, b, d=d, dt=dt: dt + 10 * ((a * d[0] + b * d[1]) / 110) ** 2; tone_ = mixed(MID, LIT, lambda Q, d=d: smoothstep(30, 110, Q @ d)); gl = [([out(g, L * 0.5, -w * 0.36), out(g, L * 0.64, -w * 0.4), out(g, L * 0.76, -w * 0.44)], 8)] if i in (3, 4) else ()
        F, B = Panel(O, tone_, 18), Panel(O, tone_, 20)
        for P in (F, B):
            P.paint([P.O, inset(P.O, 5)[::-1]], EDGE)
            for l_, c in marks: P.paint(l_, c, [P.O])
        for l_, w_ in gl: F.paint(stroke(l_, [w_ * 0.3, w_, w_ * 0.3]), GLINT, [F.O])
        solid(k, f"fan{i}", F, B, cup, lambda a, b, c=cup: c(a, b) - 9, fan, DARK, hang)


def spike(k, name, p, d, L, r, bone, t):
    """A short thorn from the place p (in the model) along d."""
    a = np.cross(d, t); a /= max(np.linalg.norm(a), 1e-9); b = np.cross(d, a); g = np.linspace(0, 2 * math.pi, 8, endpoint=False); V, K = [], []
    for q, w, bow in ((-0.1, 0.8, 0), (0.12, 1, 0), (0.55, 0.62, 0.05), (1.0, 0.05, 0.16)): V += [p + (d * q * L + t * bow * L + (a * math.cos(x) + b * math.sin(x) * 0.7) * r * w) * U for x in g]; K += [srgb(DARK) if q < 0.4 else srgb(MID)] * 8
    F = [[i * 8 + j, i * 8 + (j + 1) % 8, i * 8 + 8 + (j + 1) % 8, i * 8 + 8 + j] for i in range(3) for j in range(8)] + [list(range(8))[::-1], list(range(24, 32))]; V = np.array(V)
    if volume(V, F) < 0: F = [f[::-1] for f in F]
    k.add(name, (V, F), np.array(K), bone, fuse=False, surface="scales")


def add_breast(k):
    front = Sweep([(546, 505, 58), (556, 585, 46), (574, 652, 22)], [72, 80, 34], [66, 72, 30], side=[60, 60, 60], rho=66, power=2.1)
    if front.n[0] @ plan(150) < 0: front.n = -front.n
    Y = 66 * math.radians(112); L = front.L; tone = lambda Q: smoothstep(-80, 60, Q[:, 1]) - 0.5 * smoothstep(60, 105, Q[:, 1]); base = mixed(DARK, LIT, tone); O = curve([(14, -Y), (10, 0), (14, Y)], [(14, Y), (L * 0.6, Y * 0.9), (L + 4, Y * 0.5)], [(L + 4, Y * 0.5), (L + 12, 0), (L + 4, -Y * 0.5)], [(L + 4, -Y * 0.5), (L * 0.6, -Y * 0.9), (14, -Y)])[:-1]
    plate(k, "breast", front, O, "body", base, grid=20, glints=[([(L * 0.45, 24), (L * 0.6, 22), (L * 0.78, 16)], 11)], marks=[(stroke([(26, 4), (L * 0.5, 4), (L, 2)], 4.5), DEEP)])
    O = curve([(-16, -Y), (-12, 0), (-16, Y)], [(-16, Y), (24, Y)], [(24, Y), (32, 0), (24, -Y)], [(24, -Y), (-16, -Y)])[:-1]; plate(k, "gorget", front, O, "body", mixed(MID, LIT, tone), top=9, grid=20, rimw=6, rivets=[(8, y) for y in (-34, 14, 62)], r=7)
    for n, c, q, col in (("nape_", (590, 470, 34), (58, 50, 54), DEEP), ("breast_", (578, 572, 12), (58, 60, 66), DARK)): k.add(n, ell(AT(c), tuple(v * U for v in q), sub=3), col, "body", fuse=False, surface="scales")
    loft(k, "neck", [(566, 500, 50), (540, 480, 74), (514, 462, 92)], [(56, 52), (46, 40), (38, 34)], lambda u, c, s: toned((-1, FLESHLO), (1, FLESH))(c), share("head", lambda P: 0.6 * smoothstep(0.0, 0.05, (P - AT((560, 500, 55))) @ plan(150))), surface="skin")


# ==== the head =====================================================================================================================
NOD = 0.6
HELM = Sweep([(584, 440, 28), (540, 428, 58), (492, 420, 92), (450, 414, 122), (422, 414, 140)], [58, 68, 60, 42, 16], [58, 66, 60, 44, 18], side=[36, 36, 36, 36, 36], rho=60, power=2.2)
EYE = (118.0, 63.0)                                                       # where the eye sits on it


def helm_top(a, b):
    """The brow over the visor stands a little out, and so does the ridge along the crown."""
    return 4 + 4 * np.exp(-(b / 13) ** 2) * smoothstep(20, 50, a) * smoothstep(178, 150, a)


def add_head(k):
    nod = share("head", NOD); L = HELM.L; Q = 60 * math.pi / 180; low = [(-4, 104), (18, 116), (48, 118), (66, 104), (80, 92), (104, 90), (136, 88), (L - 12, 92), (L + 4, 60)]
    O = np.vstack([curve([(x, g * Q) for x, g in low[:4]], [(x, g * Q) for x, g in low[3:]]), [(L + 9, 0)], curve([(x, -g * Q) for x, g in low[:4]], [(x, -g * Q) for x, g in low[3:]])[::-1], [(-9, 0)]])
    tone = lambda P: smoothstep(20, 110, np.abs(P[:, 1] - 8)); marks = []
    for s in (1, -1):
        marks += [(stroke([(64, s * 100), (74, s * 84), (96, s * 80), (132, s * 78), (L - 10, s * 80)], 7), EDGE), (stroke([(88, s * 22), (100, s * 34), (120, s * 38), (146, s * 34), (168, s * 40)], 5), DEEP)]
        for x, g in ((144, 58), (161, 60)): marks.append(([np.array([(x - 5, s * (g - 19)), (x + 6, s * (g - 18)), (x + 5, s * (g + 13)), (x - 6, s * (g + 12))])], INK))
        marks.append(([ring((EYE[0], s * EYE[1]), 19, 19, 24)], EDGE)); marks.append(([ring((EYE[0], s * EYE[1]), 15, 15, 24)], DEEP))
    plate(k, "helmet", HELM, O, nod, mixed(LIT, MID, tone), top=helm_top, rimw=7, marks=marks, rivets=[(42, s * 102) for s in (1, -1)], r=7, glints=[([(28, 34), (54, 40), (78, 40)], 11), ([(30, -30), (54, -36), (78, -36)], 11)], grid=14)
    band = np.array([(-22, -112 * Q), (0, -112 * Q), (0, 112 * Q), (-22, 112 * Q)]); plate(k, "nape", HELM, band, nod, MID, top=lambda a, b: 1 + 3 * np.cos(b * 0.42), rims=(), grid=9, marks=[(stroke([(-22, y), (0, y)], 4, raw=True), DARK) for y in np.arange(-105, 106, 15)])
    # the folded face under the visor, the two tusks, the guards of its cheeks
    skin = Sweep([(544, 464, 62), (500, 466, 95), (462, 468, 124), (436, 473, 143), (424, 480, 151)], [50, 55, 48, 31, 6], [50, 56, 47, 31, 6], side=[36] * 5, rho=54, power=2.2); L_ = skin.L; a = np.array
    folds = [a([(x * L_, s * y) for x, y in F]) for s in (1, -1) for F in (((0.26, 34), (0.44, 41), (0.62, 33), (0.80, 40), (0.93, 34)), ((0.20, 60), (0.40, 69), (0.60, 60), (0.78, 67), (0.94, 62)), ((0.24, 92), (0.46, 101), (0.68, 94), (0.92, 96)), ((0.52, 14), (0.68, 9), (0.84, 15)))]
    folds = [spline([(x, y, 0) for x, y in F], per=6)[:, :2] for F in folds]; near = lambda A, B: np.min([off_rim(np.stack([np.ravel(A), np.ravel(B)], 1), np.vstack([F, F[::-1]])) for F in folds], 0).reshape(np.shape(A)); q = 54 * math.radians(150)
    F = Panel(np.array([(0, -q), (L_ * 0.8, -q), (L_ + 3, -70), (L_ + 5, 0), (L_ + 3, 70), (L_ * 0.8, q), (0, q)]), lambda Q: toned((0, FACEHI), (0.45, FACE), (1, FACELO))(np.clip((np.abs(Q[:, 1]) - 12) / 118 - 0.10 * np.sin(np.pi * np.clip(near(Q[:, 0], Q[:, 1]) / 14, 0, 1)), 0, 1)), 11)
    for f in folds: F.paint(stroke(f, [2, 5.5, 6, 6, 5.5, 2], raw=True), FACELO)
    solid(k, "face", F, Panel(F.O, FACELO, 22), lambda A, B: 5 * smoothstep(0, 13, near(A, B)), lambda A, B: np.full(np.shape(A), -9.0), skin, FACELO, nod, surface="skin")
    k.add("within", ell(AT((570, 440, 37)), (55 * U, 55 * U, 55 * U), sub=3), DEEP, nod, fuse=False, surface="scales")
    for i, (x, y, d) in enumerate(((500, 524, 160), (450, 522, 148))): loft(k, f"tusk{i}", [(x, y, d), (x - 8, y - 16, d + 7), (x - 14, y - 40, d + 6)], [11, 9, 1.2], lambda u, c, s: toned((0, FACE), (0.35, TUSK), (1, "#A5946B"))(u), nod, ring_=10, surface="shell")
    for i, (c, g) in enumerate((((544, 484, 152), 62), ((440, 478, 46), 200))): plate(k, f"guard{i}", Board(c, plan(g) + UP * -0.1), np.array([(-34, -30), (10, -40), (36, -10), (6, 32), (-22, 22)]) * (1, 1), nod, mixed(LIT, MID, lambda Q: smoothstep(-20, 30, Q[:, 1])), rimw=6, top=lambda a, b: -0.006 * (a * a + b * b), groove=False)
    # the feelers: long and thin, swept up and back, a few nicks on each
    for i, (P, r) in enumerate((([(458, 442, 146), (424, 402, 172), (398, 382, 178), (402, 334, 176), (420, 288, 166), (452, 250, 150)], [6, 5.5, 5.8, 5.6, 4.4, 1.3]), ([(478, 438, 142), (448, 400, 178), (433, 380, 186), (458, 328, 184), (496, 282, 172), (548, 242, 152)], [6, 5.5, 5.8, 5.6, 4.4, 1.3]), ([(448, 446, 148), (416, 424, 170), (384, 416, 176), (368, 392, 176), (362, 362, 172)], [5.5, 5.5, 5.5, 4, 1.3]))):
        S = spline(P, per=6); q = np.interp(np.linspace(0, len(r) - 1, len(S)), range(len(r)), r); loft(k, f"feeler{i}", S, q, lambda u, c, s: toned((0, FEELLO), (0.3, FEEL), (0.75, FEEL), (1, FEELLO))(u), nod, ring_=8, per=1, surface="shell")
        for j in ((15, 18, 21) if i < 2 else (13, 16)):
            a = S[j]; t = S[j + 1] - S[j - 1]; t /= np.linalg.norm(t); o = np.array((t[1], -t[0], 0.0)); o = o if o[0] < 0 else -o; loft(k, f"nick{i}{j}", [a, a + o * 7 + t * 7, a + o * 12 + t * 19], [q[j] * 0.8, 3.6, 0.8], lambda u, c, s: np.tile(srgb(FEEL), (len(u), 1)), nod, ring_=6, per=2, surface="shell")


def lay_eyes(k):
    for state in ("Open", "Shut", "Squeeze", "Fierce", "Smile"):
        for s in (1, -1):
            x, y = EYE; P = Panel(ring((x, s * y), 30, 30, 20), None, 8); disc = ring((x, s * y), 13.6, 13.6, 28); line = lambda L, w: P.paint(stroke([(x + a, s * (y + b)) for a, b in L], w), INK)
            if state in ("Open", "Fierce"):
                P.paint([disc], INK); P.paint([ring((x + 3.2, s * (y - 4.6)), 4.0, 4.0, 14)], "#F4F1E6")
                if state == "Fierce": P.paint([np.array([(x - 22, s * (y - 22)), (x + 22, s * (y - 22)), (x + 22, s * (y - 1)), (x - 22, s * (y - 11))])], MID, [ring((x, s * y), 16.5, 16.5, 28)]); P.paint(stroke([(x - 18, s * (y - 10)), (x + 18, s * (y - 2))], 5, raw=True), DEEP)
            else:
                P.paint([ring((x, s * y), 15.4, 15.4, 28)], LIT)
                if state == "Shut": line([(-13, 1), (0, 6), (13, 1)], [3, 5.5, 3])
                elif state == "Smile": line([(-13, 5), (0, -4), (13, 5)], [3, 5.5, 3])
                else: line([(-12, -8), (0, -2), (12, 1)], [3, 5, 4]); line([(-12, 9), (0, 4), (12, 1)], [3, 5, 4])
            V, G, tone = P.mesh(); Q, G, C = P.painted(V, G, tone); X = HELM(Q[:, 0], Q[:, 1], helm_top(Q[:, 0], Q[:, 1]) + 3.2); a = G[0]; n = np.cross(X[a[1]] - X[a[0]], X[a[2]] - X[a[0]]); out = X[a[0]] - HELM(np.array(x), np.array(0.0), -60); G = G[:, ::-1] if n @ out < 0 else G
            k.add(f"eye{s}", (X, G.tolist()), C, share("head", NOD), fuse=False, surface="shell")
        k.build(name=f"eyes.{state}")


# ==== the arms =====================================================================================================================
def sleeve(k, name, W, bone, x0, x1, base, rivets=(), glints=(), top=0.0, wave=None, rimw=9.0, ends=(1, 1), grid=18, thick=8.0, marks=(), r=5.0):
    """A plate closed right round a limb, its seam behind; its two ends worn bright. wave(y): how the far end runs."""
    q = W.rho * math.pi; y = np.linspace(-q / 2, q * 1.5, 41); far = x1 + (wave(y / W.rho) if wave else 0 * y); near = np.full(41, float(x0)); O = np.vstack([np.stack([far, y], 1), np.stack([near, y], 1)[::-1]]); rims = [np.stack([l, y + (y - q / 2) * 8 / q], 1) for l, e in ((near, ends[0]), (far, ends[1])) if e]
    plate(k, name, W, O, bone, base, top=top, rims=rims, rimw=rimw, rivets=rivets, glints=glints, grid=grid, thick=thick, marks=marks, r=r, closed=True)


def ham(L):
    """The hammer drawn in toward the body a little and raised, for the game's cell."""
    P = np.array(L, float); q = np.clip((400 - P[..., 0]) / 200, 0, 1); P[..., 1] -= 38 * q; P[..., 0] = 400 + (P[..., 0] - 400) * np.where(P[..., 0] < 400, 0.86, 1); return P


def add_hammer(k):
    a0, a1 = AT((470, 555, 66)), AT((360, 528, 84)); hang = share("armL", lambda P: 0.6 * smoothstep(0.0, 1.0, ((P - a0) @ (a1 - a0)) / ((a1 - a0) @ (a1 - a0)))); full = share("armL", 0.6); red = toned((-1, FLESHLO), (0.1, FLESH), (0.9, FLESHHI))
    k.add("shoulder", ell(AT((466, 548, 62)), (40 * U, 40 * U, 40 * U), sub=3), DARK, "body", fuse=False, surface="scales")
    lit = lambda W, turn=0.0: mixed(DARK, LIT, lambda Q: smoothstep(-0.95, 0.85, np.sin(Q[:, 1] / W.rho + turn))); loft(k, "armflesh", ham([(474, 552, 64), (410, 546, 78), (352, 520, 86), (312, 490, 90)]), [(28, 28), (33, 32), (40, 40), (40, 40)], lambda u, c, s: red(c * 0.6), hang, surface="skin")
    A = Sweep(ham([(466, 556, 66), (420, 548, 76), (376, 536, 83)]), [31, 36, 40], [32, 38, 42], rho=38); sleeve(k, "upper", A, hang, 0, A.L, lit(A, math.pi), rivets=[(30, -12), (62, -10)], r=6.5, glints=[([(24, -34), (44, -34), (62, -34)], 8)], rimw=7)
    B = Sweep(ham([(364, 528, 84), (340, 514, 86), (312, 488, 88)]), [40, 48, 46], [44, 54, 51], rho=50); sleeve(k, "elbow", B, full, 0, B.L, lit(B), rimw=8, glints=[([(B.L * 0.3, 34), (B.L * 0.55, 40), (B.L * 0.75, 40)], 9)])
    C = Sweep(ham([(322, 512, 88), (300, 474, 90), (272, 426, 92), (250, 388, 92)]), [55, 65, 77, 84], [61, 72, 85, 94], rho=70, power=2.6); L = C.L
    sleeve(k, "cuff", C, full, 0, L - 4, lit(C), wave=lambda g: 15 * np.cos(2 * g) + 5 * np.cos(g), rimw=12, top=lambda a, b: 5 * smoothstep(L - 24, L - 8, a) + 5 * smoothstep(16, 0, a), rivets=[(L - 26, 0), (L - 34, -88), (L - 34, 92)], r=7, glints=[([(L * 0.22, -34), (L * 0.5, -48), (L * 0.74, -58)], 12), ([(L * 0.4, 62), (L * 0.6, 70), (L * 0.8, 76)], 12)], marks=[(stroke([(L * 0.18, -62), (L * 0.6, -84), (L * 0.84, -96)], 5), DEEP)], thick=10)
    # the fist: flesh, and three blocks lapped over it like the plates of a gauntlet
    f = lambda n, P, r: loft(k, n, ham(P), r, lambda u, c, s: red(c * 0.8 + s * 0.2), full, ring_=18, surface="skin"); f("wrist", [(262, 432, 88), (242, 388, 80), (228, 345, 66), (226, 300, 60)], [(74, 66), (62, 56), (52, 44), (44, 40)])
    big = lambda L: [(214 + (x - 210) * 1.14, 280 + (y - 272) * 1.14, d) for x, y, d in L]; f("finger", big([(168, 322, 62), (205, 286, 62), (238, 248, 62), (268, 216, 62), (298, 205, 62), (320, 212, 62), (334, 226, 62)]), [(56, 56), (58, 58), (52, 56), (41, 50), (31, 42), (19, 30), (5, 9)])
    k.add("web", ell(AT(ham((286, 378, 92))), (42 * U, 42 * U, 42 * U), sub=3), FLESHLO, full, fuse=False, surface="skin")
    core = lambda d: ham(big([(88, 270, d), (160, 262, d), (176, 384, d), (102, 387, d)])); box(k, "core", core(106), core(18), full, (DARK, DARK, MID, DARK, DARK, MID), 9)
    for tag, z in (("", lambda d: d + 20), ("back", lambda d: 104 - d)):      # the block, the same toward the viewer and behind
        near, far = (ham(big([(x, y, z(d)) for x, y, d in L])) for L in ([(60, 294, 108), (138, 297, 152), (166, 388, 136), (88, 390, 94)], [(110, 222, 50), (186, 230, 70), (204, 346, 62), (128, 328, 42)]))
        bar = [(1, -1, (-0.6, -0.5), (-0.5, 0.45)), (0, 1, (-0.45, -0.34), (-0.3, 0.5))]; tones = (DARK, MID, LIT, DARK, MID, MID)
        if tag: near, far, tones, bar = far, near, (MID, DARK, *tones[2:]), [(1, -1, (-0.6, -0.5), (-0.45, 0.5)), (0, 1, (-0.45, -0.34), (-0.5, 0.3))]
        box(k, "block" + tag, near, far, full, tones, 13, glints=bar)
    M = Sweep(ham(big([(150, 306, 62), (196, 274, 62), (232, 246, 62), (262, 222, 62), (292, 212, 62), (324, 222, 62), (352, 250, 62)])), [q * 1.14 for q in (92, 90, 86, 72, 54, 30, 2.4)], [q * 1.14 for q in (64, 66, 64, 58, 50, 34, 3)], side=[90] * 7, rho=62, power=4.2)
    top = mixed(LIT, DARK, lambda Q: 0.55 * smoothstep(44, 52, np.abs(Q[:, 1])) + 0.45 * smoothstep(60, 125, np.abs(Q[:, 1]))); worn = lambda a, b, w: [(stroke([(a, s * 48), ((a + b) / 2, s * 48), (b, s * 48)], w), EDGE) for s in (1, -1)]; f("gap", big([(230, 222, 62), (250, 204, 62), (271, 192, 62)]), [(42, 54), (42, 54), (38, 50)]); x = M.at; deg = 62 * math.pi / 180
    low = [(x[1] - 16, 118), (x[1] + 6, 134), (x[2], 128), (x[2] + 18, 112), (x[3] - 23, 104)]; O = np.vstack([curve([(a, q * deg) for a, q in low]), curve([(x[3] - 23, 104 * deg), (x[3] - 18, 0), (x[3] - 23, -104 * deg)])[1:-1], curve([(a, -q * deg) for a, q in low[::-1]]), curve([(x[1] - 16, -118 * deg), (x[1] - 12, 0), (x[1] - 16, 118 * deg)])[1:-1]])
    plate(k, "band", M, O, full, top, thick=18, rimw=8, top=4, marks=worn(x[1] - 10, x[3] - 22, [8, 8, 8]), glints=[([(x[1] + 14, s * 30), (x[2] - 8, s * 34), (x[2] + 16, s * 32)], 10) for s in (1, -1)] + [([(x[1] + 22, s * 74), (x[1] + 24, s * 92), (x[1] + 27, s * 106)], 8) for s in (1, -1)], rivets=[(x[2] + 2, s * 112) for s in (1, -1)], grid=15)
    side = [(x[3] - 11, 110), (x[4] - 6, 100), (x[5] - 4, 92), (x[6] - 14, 84)]; O = np.vstack([curve([(a, q * deg) for a, q in side]), [(M.L, 40), (M.L + 4, 0), (M.L, -40)], curve([(a, -q * deg) for a, q in side[::-1]]), curve([(x[3] - 11, -110 * deg), (x[3] - 6, 0), (x[3] - 11, 110 * deg)])[1:-1]])
    plate(k, "cap", M, O, full, top, thick=lambda a, b: 18 - 15 * smoothstep(x[4], x[6], a), rimw=8, marks=worn(x[3] - 7, x[6] - 6, [8, 8, 2]), top=lambda a, b: 9 - 8 * smoothstep(x[3], x[6], a), glints=[([(x[3] + 16, s * 28), (x[4] + 4, s * 30), (x[5] - 8, s * 30)], 9) for s in (1, -1)], grid=14)
    bite = lambda u, c, s: -0.30 * np.exp(-((u - 0.55) / 0.055) ** 2) * (s < -0.3) - 0.26 * np.exp(-((u - 0.78) / 0.05) ** 2) * (s < -0.3)
    loft(k, "thumb", ham([(290, 412, 108), (318, 368, 118), (324, 320, 128), (306, 284, 124), (274, 252, 116)]), [(30, 28), (34, 32), (29, 27), (20, 19), (3, 3)], lambda u, c, s: red(s * 0.9 + c * 0.2), full, ring_=18, per=7, bump=bite, surface="shell")


def claw(k, tag, bone, G, H, W, big, thumb, inner, rivets):
    """A small claw: a gauntlet and the two dark red fingers that come out of it; inner: the side their teeth are on."""
    S = Sweep(G, H, W, rho=42, power=2.6); L = S.L; red = toned((-1, FLESHLO), (0.0, FLESH), (0.9, FLESHHI)); sleeve(k, tag + "cuff", S, bone, 0, L, mixed(DARK, LIT, lambda Q: smoothstep(-0.95, 0.7, np.sin(Q[:, 1] / 42))), rivets=[(L * a, b) for a, b in rivets], r=6.5, glints=[([(L * 0.35, 26), (L * 0.55, 30), (L * 0.75, 30)], 9)], wave=lambda g: 7 * np.cos(2 * g), rimw=8)
    for n, (P, r), way in (("big", big, inner), ("thumb", thumb, -inner)):
        teeth = lambda u, c, s, way=way: sum(-0.24 * np.exp(-((u - q) / 0.045) ** 2) for q in (0.42, 0.6, 0.76)) * (s * way > 0.25); loft(k, tag + n, P, r, lambda u, c, s, way=way: red(-s * way * 0.8 + c * 0.3) * 1.0, bone, ring_=14, per=8, bump=teeth, surface="shell")


def add_claws(k):
    up = share("armR", 0.35); low = share("legR", 0.3); dome = lambda n, c, g, rx, ry, h, bone, stud=(), tilt=0.1: plate(k, n, Board(c, plan(g) + UP * tilt), ring((0, 0), rx, ry, 32), bone, mixed(LIT, DARK, lambda Q: smoothstep(-ry * 0.7, ry * 0.9, Q[:, 1])), top=lambda a, b: h * np.sqrt(np.clip(1 - (a / rx) ** 2 * 0.9 - (b / ry) ** 2 * 0.9, 0, 1)), rivets=stud, glints=[([(-rx * 0.4, -ry * 0.42), (-rx * 0.1, -ry * 0.56), (rx * 0.2, -ry * 0.5)], 8)], thick=12, grid=14)
    # the one held up beside the head
    loft(k, "upflesh", [(596, 530, 96), (640, 512, 122), (696, 484, 134), (694, 450, 136)], [28, 24, 27, 28], lambda u, c, s: np.tile(srgb(FLESHLO), (len(u), 1)), up, surface="skin"); dome("pauldron", (597, 534, 112), 74, 40, 48, 26, "body", [(-14, 26)])
    A = Sweep([(622, 514, 120), (660, 498, 130), (702, 484, 135)], [27, 31, 32], [28, 33, 34], rho=32); sleeve(k, "uparm", A, up, 0, A.L, mixed(LIT, DARK, lambda Q: smoothstep(-0.7, 0.95, np.sin(Q[:, 1] / 32))), rivets=[(40, -4)], rimw=7, r=6.5)
    claw(k, "up", up, [(700, 470, 136), (690, 426, 139), (664, 374, 140)], [31, 38, 34], [33, 43, 37], ([(686, 392, 140), (686, 350, 140), (656, 316, 139), (598, 296, 137)], [(25, 21), (26, 22), (18, 15), (2, 2)]), ([(652, 408, 146), (624, 378, 146), (602, 348, 145), (586, 314, 143)], [(21, 18), (20, 17), (13, 12), (2, 2)]), -1, [(0.72, 4)])
    # and the one held low before it
    k.add("knuckle", ell(AT((612, 596, 96)), (31 * U, 31 * U, 31 * U), sub=3), MID, "body", fuse=False, surface="scales"); k.add("knuckle_", ell(AT((652, 628, 118)), (38 * U, 38 * U, 38 * U), sub=3), MID, low, fuse=False, surface="scales")
    claw(k, "low", low, [(664, 646, 140), (628, 668, 158), (586, 686, 168)], [42, 50, 44], [44, 54, 47], ([(592, 672, 170), (556, 666, 174), (524, 690, 176), (504, 730, 175)], [(23, 20), (23, 20), (16, 14), (2, 2)]), ([(606, 716, 168), (572, 738, 172), (532, 750, 173), (490, 744, 172)], [(23, 20), (22, 19), (13, 12), (2, 2)]), 1, [(0.28, 32), (0.74, -40)])


# ==== the legs =====================================================================================================================
def add_legs(k):
    on = lambda a, l, py: (590 + 0.5 * l - 0.866 * a, py, 10 + 0.866 * l + 0.5 * a); tone = lambda u, c, s: toned((-1, DARK), (-0.15, DARK), (0.1, MID), (0.8, LIT))(c * 0.75 - s * 0.45)
    for side, rows in ((1, ((14, 36, 56), (-30, -66, -98), (-76, -140, -196), (-112, -204, -268))), (-1, ((26, 160, 236), (8, 88, 142), (-28, 12, 34), (-66, -40, -30)))):
        for i, (h, n, t) in enumerate(rows):
            tag = f"{'near' if side > 0 else 'far'}{i}"; hip, knee = on(h, 34 * side, 612), on(n, 104 * side, (664, 640, 632, 628)[i] if side > 0 else (628, 634, 648, 664)[i]); tip = np.array(on(t, 132 * side, 0)); tip[1] = FLOOR + tip[2] * 0.1736 - 1.5; hip, knee = np.array(hip), np.array(knee); bone = share("legR" if side > 0 else "legL", lambda P, h=AT(hip): 0.7 * smoothstep(0.02, 0.09, np.linalg.norm(P - h, axis=1)))
            loft(k, tag + "thigh", [hip, (hip + knee) / 2 + (0, -8, 0), knee], [19, 18, 14], tone, bone, ring_=12, per=4); d = tip - knee; d /= np.linalg.norm(d); o = np.array((d[1], -d[0], 0.0)); o = o * (1 if o[0] * (tip[0] - 590) > 0 else -1); mid = (knee + tip) / 2 + o * 10
            blade = lambda u, c, s: toned((-1, DARK), (-0.05, DARK), (0.05, LIT), (0.45, LIT), (0.55, MID), (1, MID))(s * (1 if tip[0] < 590 else -1) * -1 + c * 0.2); loft(k, tag + "shin", [knee + d * 22, knee + d * 62 + o * 5, mid + d * 24, tip], [(23, 15), (20, 13), (12, 9), (1.4, 1.4)], blade, bone, ring_=12, per=6, power=1.6)
            cap = lambda u, c, s: np.where((u > 0.86)[:, None], srgb(EDGE), toned((-1, DARK), (0.0, MID), (0.7, LIT))(c * 0.7 - s * 0.5)); loft(k, tag + "cap", [knee - d * 34 - o * 2, knee - d * 16, knee + d * 14, knee + d * 40, knee + d * 47], [(3, 3), (15, 14), (23, 20), (27, 23), (24, 20)], cap, bone, ring_=14, per=5)


def racoroi(src, out):
    k = Kit(src, coat="scales"); add_body(k); add_breast(k); add_head(k); add_hammer(k); add_claws(k); add_legs(k); k.build(); lay_eyes(k); k.export(out)


if __name__ == "__main__":
    racoroi(*args())
