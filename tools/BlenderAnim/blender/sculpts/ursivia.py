# Ursivia, the spinner (Carpathia No. 10236), sculpted from nothing on the skeleton and clips of the game's own export of
# it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/ursivia.py -- <the export's Ursivia.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10236-Ursivia.jpg) and its brief (CP-dex-6, "236. Ursivia: the
# spinner"): the youngest of the three Fates who come on the third night after a child's birth. A tall slender maiden with
# a lamb's gentle face, pale lavender, long ears that hang and are rose within, her fleece combed up in curling horns of
# wool. A cowl of spun wool wound round neck and shoulders runs down into a white robe: a close bodice, an overskirt whose
# folds gather on her hip and swing round her in rolls, a long skirt parted before one slender hoofed leg that sweeps away
# to one side. In one hand a distaff as tall as she is, dressed with rose wool, in the other a spindle; and out of the wool
# one golden thread that floats round her in loops.
#
# The three sisters' frame is here; ursifira.py, ursimora.py and strigoion.py take it through sibling("ursivia"): Place
# (the picture laid on the plane of the game's front camera: places are the picture's pixels and a depth toward the camera
# in the same pixels), Drape (a body of cloth given by its outline on the picture, row by row), swags and pleats (folds as
# lines that gather and fan out), Cloth (cloth as it hangs: laid on the kit with its lining, asked for points to sew a trim
# on), arm and hand, thread, stroke, build.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, srgb, smoothstep, unit, spline, frames, polygon, outward, sibling, args

m = sibling("murgila")                       # its tint, build, melt, join, Head, tress, Cloud and cloven
ramp, mix = m.ramp, m.mix

TOWARD, RIGHT, UP = np.array([0.522, -0.853, 0.0]), np.array([0.853, 0.522, 0.0]), np.array([0, 0, 1.0])


# ==== the sisters' frame ===========================================================================================================
class Place:
    """The picture's (px, py) and a depth t toward the camera, all in its pixels, as a place on the model: mid is the pixel
    over the model's middle, floor the one that stands at the height z0, U a pixel's size. A picture that faces right is
    read mirrored by whoever writes the numbers down."""

    def __init__(self, mid, floor, U, z0=0.0):
        self.mid, self.floor, self.U, self.z0 = mid, floor, U, z0

    def __call__(self, px, py, t=0.0):
        px, py, t = (np.asarray(v, float)[..., None] for v in (px, py, t))
        return (RIGHT * (px - self.mid) + TOWARD * t + UP * (self.floor - py)) * self.U + UP * self.z0

    def line(self, pts):
        return [self(*p) for p in pts]

    def back(self, P):
        """The picture's px, py and t of places on the model."""
        P = np.asarray(P, float); return P @ RIGHT / self.U + self.mid, self.floor - (P[..., 2] - self.z0) / self.U, P @ TOWARD / self.U


def around(pts, period=None):
    """A smooth curve through (x, y) points as a function of x; with a period it comes round to where it began."""
    pts = np.array(pts, float)
    if len(pts) == 1:
        return lambda x: np.full(np.shape(x), pts[0, 1])
    if period:
        pts = np.vstack([pts - (period, 0), pts, pts + (period, 0)])
    x, y = pts.T; d = np.diff(y) / np.diff(x); s = np.zeros(len(x)); s[0], s[-1] = d[0], d[-1]
    s[1:-1] = np.where(d[1:] * d[:-1] > 0, 2 * d[1:] * d[:-1] / np.where(d[1:] + d[:-1] == 0, 1, d[1:] + d[:-1]), 0)      # no swing past a point
    def f(q):
        q = np.asarray(q, float); i = np.clip(np.searchsorted(x, q) - 1, 0, len(x) - 2); h = x[i + 1] - x[i]; t = np.clip((q - x[i]) / h, 0, 1)
        return (2 * t ** 3 - 3 * t ** 2 + 1) * y[i] + (t ** 3 - 2 * t ** 2 + t) * h * s[i] + (3 * t ** 2 - 2 * t ** 3) * y[i + 1] + (t ** 3 - t ** 2) * h * s[i + 1]
    return f


def fn(v):
    return v if callable(v) else around(v) if isinstance(v, (list, tuple)) else (lambda q: np.full(np.shape(q), float(v)))


class Drape:
    """A body of cloth by its outline: rows of (py, left edge, right edge, depth of its middle, how far it stands to the
    front, how far to the back). Round it an angle runs in degrees: 0 toward the camera, 90 the picture's right, 180 behind,
    270 its left."""

    def __init__(self, at, rows):
        self.at = at; R = np.array(rows, float); y = np.concatenate([np.linspace(a, b, 14, endpoint=False) for a, b in zip(R[:-1, 0], R[1:, 0])] + [R[-1:, 0]])
        self.py = y; self.R = np.stack([around(R[:, [0, i]])(y) for i in range(1, 6)], 1)
        w = (self.R[:, 1] - self.R[:, 0]) / 2
        self.L = np.concatenate([[0], np.cumsum(np.hypot(np.diff(y), np.diff(w)))])                  # its length down the cloth, so that a pool on the ground is long

    def row(self, py):
        return [np.interp(py, self.py, self.R[:, i]) for i in range(5)]

    def put(self, th, py, off=0.0):
        l, r, t, f, b = self.row(py); a = np.radians(th); s, c = np.sin(a), np.cos(a); d = np.where(c > 0, f, b)
        return self.at((l + r) / 2 + ((r - l) / 2 + off) * s, py, t + (d + off) * c)

    def angle(self, px, py, behind=False):
        """The angle at which the cloth shows at the picture's px, py."""
        l, r = self.row(py)[:2]; a = math.degrees(math.asin(np.clip((px - (l + r) / 2) / ((r - l) / 2), -1, 1))); return 180 - a if behind else a

    def cloth(self, th, top, hem, relief=None, tone=None, nu=120, nv=60, closed=False, lift=0.0):
        """The cloth from angle th[0] to th[1] and from top to hem, each a number, points or a function (of the height for the
        angles, of the angle for top and hem). relief(angle, height) gives how far each point stands out and how deep it lies
        in a fold; tone(angle, height, depth in a fold) its colour."""
        a, b, top, hem = fn(th[0]), fn(th[1]), fn(top), fn(hem)
        u, q = np.meshgrid(np.linspace(0, 1, nu, endpoint=not closed), np.linspace(0, 1, nv), indexing="ij")
        mid = float(top(np.array(0.0)) * 0.4 + hem(np.array(0.0)) * 0.6)
        T = a(mid) + (b(mid) - a(mid)) * u
        for _ in range(3):
            L0, L1 = np.interp(top(T), self.py, self.L), np.interp(hem(T), self.py, self.L)
            Y = np.interp(L0 + (L1 - L0) * q, self.L, self.py); T = a(Y) + (b(Y) - a(Y)) * u
        P0 = self.put(T, Y, lift)
        if closed:
            Q = np.concatenate([P0[-2:], P0, P0[:2]]); N = np.cross(np.gradient(Q, axis=1), np.gradient(Q, axis=0))[2:-2]
        else:
            N = np.cross(np.gradient(P0, axis=1), np.gradient(P0, axis=0))
        N /= np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-9)
        o, s = relief(T, Y) if relief else (np.zeros_like(T), np.zeros_like(T))
        P = P0 + N * (o * self.at.U)[..., None]
        C = tone(T.ravel(), Y.ravel(), s.ravel()).reshape(nu, nv, 3) if tone else np.zeros((nu, nv, 3))
        return Cloth(P, N, C, self.at.U, closed, T, Y)


class Cloth:
    """A piece of cloth as a grid of places, colours and the way it faces."""

    def __init__(self, P, N, C, U, closed=False, T=None, Y=None):
        self.P, self.N, self.C, self.U, self.closed, self.T, self.Y = P, N, C, U, closed, T, Y

    def on(self, u, q, lift=0.0):
        """Places on the cloth at shares u across it and q down it, lift pixels off it."""
        n, v = self.P.shape[:2]; x = np.asarray(u, float) * (n if self.closed else n - 1); y = np.clip(np.asarray(q, float) * (v - 1), 0, v - 1)
        i, j = np.floor(x).astype(int), np.minimum(np.floor(y).astype(int), v - 2); a, b = (x - i)[..., None], (y - j)[..., None]
        w = (lambda i: i % n) if self.closed else (lambda i: np.clip(i, 0, n - 1))
        g = lambda A: (A[w(i), j] * (1 - a) + A[w(i + 1), j] * a) * (1 - b) + (A[w(i), j + 1] * (1 - a) + A[w(i + 1), j + 1] * a) * b
        return g(self.P) + g(self.N) * lift * self.U

    def find(self, th, py):
        """The shares u, q nearest an angle and a height."""
        i = ((self.T - th) ** 2 * 4 + (self.Y - py) ** 2).argmin(); i, j = np.unravel_index(i, self.T.shape); n, v = self.T.shape
        return i / (n if self.closed else n - 1), j / (v - 1)

    sink = 3.0                               # how much deeper than its rim the lining lies, in thicknesses: it must not come up through a crease

    def shape(self, thick, lining, step=(2, 3)):
        P, N, C = self.P, self.N, self.C; nu, nv = P.shape[:2]; t = thick * self.U; idx = np.arange(nu * nv).reshape(nu, nv)
        V, K, F = [P.reshape(-1, 3)], [C.reshape(-1, 3)], []; n = nu * nv
        I = np.append(np.arange(nu), 0) if self.closed else np.arange(nu)
        def faces(ix, turn=False):
            q = np.stack([ix[:-1, :-1], ix[:-1, 1:], ix[1:, 1:], ix[1:, :-1]], -1).reshape(-1, 4); F.extend((q[:, ::-1] if turn else q).tolist())
        faces(idx[I])
        lin = srgb(lining) if isinstance(lining, str) else lining
        # the lining, coarser, and a rim that joins it to the cloth at every free edge
        a = np.unique(np.append(np.arange(0, nu, step[0]), nu - 1)) if not self.closed else np.arange(0, nu - nu % step[0], step[0]); b = np.unique(np.append(np.arange(0, nv, step[1]), nv - 1))
        edge = np.zeros((nu, nv), bool); edge[:, -1] = edge[:, 0] = True
        if not self.closed:
            edge[0] = edge[-1] = True
        Q = P[np.ix_(a, b)] - N[np.ix_(a, b)] * (np.where(edge, 1.0, self.sink)[np.ix_(a, b)] * t)[..., None]; low = (np.arange(len(a) * len(b)) + n).reshape(len(a), len(b)); V.append(Q.reshape(-1, 3)); K.append(np.tile(lin, (Q.shape[0] * Q.shape[1], 1))); n += len(low.ravel())
        faces(low[np.append(np.arange(len(a)), 0) if self.closed else np.arange(len(a))], True)
        def rim(o, p, turn):
            nonlocal n
            R = p[0] - p[1] * t; ix = np.arange(len(R)) + n; V.append(R); K.append(p[2] * 0.82); n += len(R)
            q = np.stack([o[:-1], ix[:-1], ix[1:], o[1:]], -1); F.extend((q[:, ::-1] if turn else q).tolist())
        for j, turn in ((nv - 1, False), (0, True)):
            rim(idx[I, j], (P[I, j], N[I, j], C[I, j]), turn)
        if not self.closed:
            for i, turn in ((0, False), (nu - 1, True)):
                rim(idx[i], (P[i], N[i], C[i]), turn)
        return np.vstack(V), F, np.vstack(K)

    def lay(self, k, name, bone="body", share=None, thick=4.0, lining="#888888", surface="cloth", step=(2, 3), mark=None):
        V, F, C = self.shape(thick, lining, step)
        m.tint(k, name, (V, F), mark(V, C) if mark else C, bone, share=share, surface=surface)
        return self

    def seam(self, k, name, path, r, colour, bone="body", share=None, lift=1.0, glow=None, surface="metal", n=None, seg=6):
        """A cord sewn along a path of (u, q) on the cloth: a trim, a vine, a line of stitching."""
        Q = spline([(a, b, 0) for a, b in path], n=n or max(6, 6 * len(path)))[:, :2]; P = self.on(Q[:, 0], Q[:, 1], lift)
        cord_of(k, name, P, r * self.U, colour, bone, share=share, glow=glow, surface=surface, seg=seg)


def cord_of(k, name, P, r, colour, bone, share=None, glow=None, surface=None, seg=6, ends=0.6):
    """A round cord through places already on the model."""
    q = np.linspace(0, 1, len(P)); R = (r if np.isscalar(r) else np.interp(q, np.linspace(0, 1, len(r)), r)) * np.clip(ends + (1 - ends) * np.minimum(q, 1 - q) / 0.12, 0, 1)
    V, F = outward(tube(P, R, seg=seg, per=1)); kw = dict(glow=glow) if glow else {}
    if surface:
        kw["surface"] = surface
    m.tint(k, name, (V, F), np.tile(srgb(colour), (len(V), 1)), bone, share=share, **kw)


def _fold(x, K, ref, amp, low):
    """Between lines K (lines x the grid's shape) the cloth rolls out: how far, and how deep each point lies in a crease."""
    K = K.copy()
    for i in range(1, len(K)):
        K[i] = np.maximum(K[i], K[i - 1] + 1e-3)
    n = np.clip((x[None] >= K).sum(0) - 1, 0, len(K) - 2); a = np.take_along_axis(K, n[None], 0)[0]; b = np.take_along_axis(K, n[None] + 1, 0)[0]
    f = np.clip((x - a) / (b - a), 0, 1); g = np.clip((b - a) / ref, 0, 1); beyond = (x < K[0]) | (x > K[-1])
    h = np.sin(np.pi * f ** low) ** 0.7
    s = np.maximum(smoothstep(0.24, 0.0, f), 0.75 * smoothstep(0.9, 1.0, f)) * (0.35 + 0.65 * g)
    return np.where(beyond, 0, amp * g * h), np.where(beyond, 0, s), n


def swags(lines, amp, ref=60, low=1.5):
    """Folds that swing round the figure: each line a crease, points of (angle, height); where they gather the rolls between
    them dwindle, where they part the rolls swell (to amp, once ref apart), fullest low down."""
    G = [around(L) for L in lines]
    return lambda T, Y: _fold(Y, np.stack([g(T) for g in G]), ref, amp, low)[:2]


def pleats(lines, amp, ref=14, low=1.0):
    """Folds that hang: each line a crease, points of (height, angle). amp: a number, or points of (height, how far)."""
    G = [around(L) for L in lines]; A = fn(amp)
    def f(T, Y):
        o, s, _ = _fold(T, np.stack([g(Y) for g in G]), ref, 1.0, low); return o * A(Y), s * np.clip(A(Y) / max(A(Y).max(), 1e-6) + 0.35, 0, 1)
    return f


def blend(f, g, w):
    """One relief going over into another by w(angle, height)."""
    def h(T, Y):
        (a, b), (c, d), q = f(T, Y), g(T, Y), w(T, Y); return a * (1 - q) + c * q, b * (1 - q) + d * q
    return h


def fan(a, b, n, seed, wob=0.3):
    """n + 1 uneven steps from a to b: where the pleats of a skirt lie."""
    r = np.random.RandomState(seed); s = 1 + wob * r.uniform(-1, 1, n); return a + (b - a) * np.concatenate([[0], np.cumsum(s) / s.sum()])


def grounded(at, high, low):
    """The share of a long robe: it goes with the body, and from the height high (in pixels) down more and more with the
    ground, so that a hem stays where it lies when she leans."""
    def f(P):
        w = smoothstep(high, low, at.back(P)[1]); return {"body": 1 - w, "root": w}
    return f


# ---- arms, hands, thread --------------------------------------------------------------------------------------------------------
def hand(W, fw, side, size, curls, thumb=(0.5, 0.5), splay=0.16, nail=0.0, fat=1.0):
    """A hand at the wrist W: fw along it, side toward its thumb. curls: for each finger, first to little, how far it bends
    (degrees) at each of its three joints, toward the palm. Returns its shapes and, with a nail, the claws'."""
    fw = unit(*fw); sd = np.array(side, float); sd = unit(*(sd - fw * (sd @ fw))); pn = np.cross(fw, sd); S, nails = [], []; W = np.array(W, float)
    r = size * 0.082 * fat; H = W + fw * size * 0.2
    S.append(tube([W, H + sd * size * 0.09, H + fw * size * 0.2 + sd * size * 0.13], [r * 1.35, r * 1.5, r * 1.15], seg=10, per=3)); S.append(tube([W, H - sd * size * 0.08, H + fw * size * 0.17 - sd * size * 0.12], [r * 1.35, r * 1.4, r * 1.05], seg=10, per=3))
    for i, c in enumerate(curls):
        x = (0.155, 0.052, -0.05, -0.145)[i]; L = size * (0.5, 0.56, 0.52, 0.42)[i]; d = unit(*(fw + sd * x * splay * 14)); p = H + fw * size * 0.18 + sd * size * x; P = [p - d * r * 0.6]; a = 0.0
        for j, g in enumerate(c):
            a += math.radians(g); e = d * math.cos(a) + pn * math.sin(a); p = p + e * L * (0.42, 0.32, 0.26)[j]; P.append(p)
        S.append(tube(P, [r, r * 0.96, r * 0.86, r * (0.62 if not nail else 0.8)], seg=8, per=3))
        if nail:
            nails.append(outward(tube([P[-1] - e * r * 0.5, p + e * nail * 0.5, p + unit(*(e + pn * 0.5)) * nail], [r * 0.8, r * 0.55, r * 0.06], seg=7, per=3)))
    out_, in_ = thumb; q = H + sd * size * 0.12 - fw * size * 0.06; d = unit(*(fw * 0.6 + sd * out_ * 1.6 + pn * in_)); e = unit(*(fw + sd * out_ * 0.4 + pn * in_ * 1.6)); P = [q, q + d * size * 0.2, q + d * size * 0.2 + e * size * 0.2]
    S.append(tube(P, [r * 1.15, r * 1.05, r * 0.72], seg=8, per=3))
    if nail:
        nails.append(outward(tube([P[-1] - e * r * 0.4, P[-1] + e * nail * 0.45, P[-1] + unit(*(e + pn * 0.4)) * nail * 0.9], [r * 0.75, r * 0.5, r * 0.06], seg=7, per=3)))
    return S, nails


def skin_piece(k, name, shapes, colour, bone, voxel, smooth=2, surface="skin", share=None):
    """Shapes run into one skin of its own, coloured by colour(P)."""
    P, F = m.melt(k, shapes, voxel, smooth); m.tint(k, name, (P, F), colour(P), bone, share=share, surface=surface); return P


def along(P, L):
    """How far along a line of places each point lies nearest to it, 0 to 1."""
    L = np.asarray(L); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))]); s /= s[-1]
    return np.concatenate([s[((q[:, None] - L[None]) ** 2).sum(2).argmin(1)] for q in np.array_split(P, max(1, len(P) // 2000))])


GOLD, GOLDGLOW = "#FFD65C", "#FFC23A"


def thread(k, name, L, r, hold, colour=GOLD, glow=GOLDGLOW, seg=7, per=9, ends=0.8):
    """The golden thread through places on the model. hold: at shares of its length, whose it is there: [(0, {"armL": 1}), ...]."""
    P = spline(L, per=per); T = [h[0] for h in hold]; bones = sorted({b for _, w in hold for b in w})
    def share(V):
        t = along(V, P); return {b: np.interp(t, T, [w.get(b, 0) for _, w in hold]) for b in bones}
    cord_of(k, name, P, r, colour, bones[0], share=share, glow=glow, seg=seg, ends=ends)


def cast(tree, o, d):
    h = tree.ray_cast(Vector(o), Vector(d)); return None if h[0] is None else np.array(h[0])


def stroke(k, name, H, tree, pts, r, colour, bone="head", lift=0.0006, from_=(0, 1, 0), start=1.3, seg=6, **kw):
    """A line drawn on a face: points (x, z) of the level head, cast on it along from_ (straight back)."""
    d = H.way(*from_); P = []
    for x, z in pts:
        p = cast(tree, H.at(x, 0, z) - d * start * H.s, d)
        if p is not None:
            P.append(p - d * lift)
    if len(P) < 2:
        print("UR: a stroke missed", name); return
    R = [r * 0.4] + [r] * (len(P) - 2) + [r * 0.4]
    k.add(name, outward(tube(P, R, seg=seg, per=4)), colour, bone, fuse=False, **kw)


def mark(k, name, H, tree, place, normal, half, pts, r, colour, bone="head", lift=0.0008, seg=6, **kw):
    """A line drawn round a place on each side of a head: points (u, v) in halves of half, u to the back of the head on both
    sides, cast on the skin along the normal. place and normal are the +X side's on the level head."""
    for s in (1, -1):
        n = H.way(normal[0] * s, normal[1], normal[2]); c = H.at(place[0] * s, place[1], place[2]); x = unit(*np.cross(H.way(0, 0, 1), n)) * s; y = np.cross(n, x) * s; P = []
        for u, v in pts:
            p = cast(tree, c + x * u * half[0] + y * v * half[1] + n * 0.12, -n)
            if p is not None:
                P.append(p + n * lift)
        if len(P) > 1:
            k.add(f"{name}{s}", outward(tube(P, [r * 0.45] + [r] * (len(P) - 2) + [r * 0.45], seg=seg, per=4)), colour, bone, fuse=False, **kw)


def sleeve(at, stations, tone, folds=5, amp=7, seed=0, nu=44, nv=26, lean=0.0):
    """A wide sleeve that hangs from an arm: stations of (place on the arm, how far it stands over it, how far it hangs under it,
    its half width, how far its lowest edge runs on ahead), from the shoulder to the open cuff, all in pixels."""
    U = at.U; c = np.array([s[0] for s in stations]); k = spline(c, per=8); q = np.linspace(0, 1, len(k)); g = np.linspace(0, 1, nv); f = np.linspace(0, 1, len(stations))
    C = np.stack([np.interp(g, q, k[:, i]) for i in range(3)], 1); over, under, wide, ahead = (around(list(zip(f, [s[i] for s in stations])))(g) for i in (1, 2, 3, 4))
    T = np.gradient(C, axis=0); T[:, 2] = 0; T /= np.maximum(np.linalg.norm(T, axis=1, keepdims=True), 1e-9); S = np.cross(T, UP)
    ph = np.linspace(0, 2 * math.pi, nu, endpoint=False)[:, None]; co, si = np.cos(ph), np.sin(ph)                                   # 0 on the arm, half way round under it
    low = np.clip(-co, 0, 1); w = np.sign(si) * np.abs(si) ** (1 + 0.35 * low)
    P = C[None] + S[None] * (w * wide * U)[..., None] + UP * (np.where(co > 0, co * over, co * under) * U)[..., None] + T[None] * (low ** 1.3 * ahead * U)[..., None]
    N = np.cross(np.gradient(P, axis=1), np.roll(P, -1, 0) - np.roll(P, 1, 0)); N /= np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-9)
    if ((P - C[None]) * N).sum() < 0:
        P, N = P[::-1], -N[::-1]; ph = ph[::-1]
    e = np.abs(((ph / (2 * math.pi) * 2 * folds + 0.35 * np.sin(3 * g[None] + seed) + 0.17 * seed) % 1.0)); h = np.sin(np.pi * e) ** 0.7; a = np.clip(0.25 + g[None] * 0.9, 0, 1) * (0.35 + 0.65 * np.clip((1 - np.cos(ph)) / 2 * 1.4, 0, 1))
    P = P + N * (h * a * amp * U)[..., None]; s = smoothstep(0.55, 0.05, h) * a
    px, py, t = at.back(P); K = tone(np.zeros(P.shape[0] * P.shape[1]), py.ravel(), s.ravel()).reshape(P.shape)
    return Cloth(P, N, K, U, True, np.degrees(np.tile(ph, (1, nv))), py)


def build(k, skin=None, **kw):
    """murgila's build, and every shared piece's weights laid on again as they are (it rounds them to twentieths, which shows
    as steps on a long robe)."""
    parts = k.parts; ob = m.build(k, skin, **kw); name = kw.get("name") or k.name
    at = len(k.surfaces[name][0]) if any(p["fuse"] and not p["carve"] for p in parts) else 0
    for p in parts:
        if p["fuse"] or p["carve"]:
            continue
        n = len(p["V"])
        if p.get("share"):
            w = p["share"](p["V"]); w = {b: np.clip(q, 0, 1) for b, q in w.items()}; t = np.maximum(sum(w.values()), 1e-6)
            for b, q in w.items():
                g = ob.vertex_groups[b]; q = q / t
                for i in range(n):
                    if q[i] > 0.002:
                        g.add([at + i], float(q[i]), "REPLACE")
                    else:
                        g.remove([at + i])
        at += n
    return ob


def fleece(k, name, banks, wisps, tone, crown, shade, bone, seed=1, voxel=0.009, smooth=3, share=None):
    """Combed wool: billows heaped along paths (points, radii, how many to a heap), run into one skin, with wisps drawn out."""
    c = m.Cloud(seed)
    for pts, r, heap in banks:
        c.bank(pts, r, heap=heap)
    for w in wisps:
        c.wisp(*w)
    V, F = c.shape(k, voxel=voxel, smooth=smooth); S = lambda x: [(0, x), (1, x)]
    m.tint(k, name, (V, F), c.colours(V, S(tone), S(crown), S(shade), high=0.55, low=-0.25, edge=0.3), bone, share=share, surface="fur"); return c


def wound(k, name, line, girth, count, turns, r, tones, bone, seed=1, tip=0.35, share=None):
    """Combed wool wound on itself: thick locks laid slantwise round a line, each lying in the hollow of the one before."""
    rs = np.random.RandomState(seed); P = spline(line, n=41); g = np.interp(np.linspace(0, 1, 41), np.linspace(0, 1, len(girth)), girth) if len(girth) != 3 else np.interp(np.linspace(0, 1, 41), [0, 0.5, 1], girth)
    g = np.maximum(g, girth[0]); T, A, B = frames(P); mid, light, dark = tones
    V, F = outward(tube(P[::4], g[::4], seg=14, per=2)); m.tint(k, name + "core", (V, F), np.tile(srgb(dark) * 0.45 + srgb(mid) * 0.55, (len(V), 1)), bone, share=share, surface="fur")
    for row in range(3):
        for i in range(count):
            q0 = 0.02 + 0.24 * row + rs.uniform(-0.03, 0.03); q = np.linspace(q0, min(q0 + 0.5, 1.0), 9); a = 2 * math.pi * (i / count + row * 0.37 + turns * (q - q0) / 0.5)
            c = np.stack([np.interp(q * 40, np.arange(41), P[:, j]) for j in range(3)], 1); gg = np.interp(q * 40, np.arange(41), g); X = np.stack([np.interp(q * 40, np.arange(41), A[:, j]) for j in range(3)], 1); Y = np.stack([np.interp(q * 40, np.arange(41), B[:, j]) for j in range(3)], 1)
            R = r * np.interp(np.linspace(0, 1, 9), [0, 0.25, 0.6, 1], [0.5, 1, 0.95, tip * 0.4]); L = c + (np.cos(a)[:, None] * X + np.sin(a)[:, None] * Y) * (gg - R * 0.15)[:, None]
            V, s, b = m.tress(L, R, None, 1.0, seg=10, per=3);
            e = np.linalg.norm(V[0] - P[((V[0][:, None] - P[None]) ** 2).sum(2).argmin(1)], axis=1); near = np.interp(s, np.linspace(0, 1, 9), gg)
            C = mix(np.tile(srgb(mid), (len(e), 1)), light, smoothstep(near + r * 0.35, near + r * 0.85, e)); C = mix(C, dark, smoothstep(near + r * 0.3, near - r * 0.1, e) * 0.9); m.tint(k, f"{name}{row}{i}", V, C, bone, share=share, surface="fur")


# ==== Ursivia ======================================================================================================================
SKIN, SKINLT, SKINDK, BLUSH, ROSE, HOOF = "#CBC6EC", "#E4E2F6", "#9C95D2", "#F2C6DC", "#F0A9BE", "#E79FB4"
WOOL, WOOLLT, WOOLSH = "#F0E7D4", "#FAF5E8", "#C2AFA6"
ROBE, HEM, FOLD, LINING = "#F0E5D2", "#EBCDB6", "#B39C9E", "#BE9CA2"
PINK, PINKLT, PINKDK = "#EFBFCC", "#FADFE4", "#CF8EA4"
STAFF, STAFFDK = "#E2D49A", "#A8925E"
PLUM = "#5B4680"
AT = Place(515, 995, 0.00136)


def robe_tone(at, base=ROBE, low=HEM, fold=FOLD, y0=640, y1=960, light=WOOLLT):
    def f(T, Y, s):
        C = mix(np.tile(srgb(base), (len(T), 1)), low, smoothstep(y0, y1, Y) * 0.9); return mix(C, fold, s * 0.9)
    return f


def add_robe(k, at):
    share = grounded(at, 560, 900)
    # the skirt: from the waist to the ground, parted before the leg, away to the picture's right
    D = Drape(at, [(560, 432, 604, 0, 80, 84), (690, 412, 642, 0, 98, 102), (780, 402, 674, 0, 122, 134), (850, 384, 716, 0, 136, 158), (910, 366, 762, 0, 150, 182), (952, 346, 812, 0, 164, 206), (976, 326, 858, 0, 180, 228), (986, 306, 890, 0, 196, 246)])
    a, b = [(560, -40), (690, -39), (800, -30), (900, -17), (988, -6)], [(560, 324), (690, 322), (800, 320), (900, 318), (988, 316)]
    n = 17; f0, f1 = fan(-40, 324, n, 3), fan(-6, 316, n, 3); L = [[(560, p), (760, p * 0.6 + q * 0.4 + 2), (988, q)] for p, q in zip(f0, f1)]
    C = D.cloth((a, b), 600, lambda T: 985 - 6 * np.sin(np.radians(T * 3 + 40)) ** 2, relief=pleats(L, [(600, 3), (780, 9), (900, 15), (988, 19)], ref=16), tone=robe_tone(at), nu=170, nv=44)
    C.lay(k, "skirt", share=share, thick=4, lining=LINING, step=(1, 9))
    # the overskirt: rolls that gather on the hip and swing round
    D = Drape(at, [(390, 440, 590, 0, 58, 54), (440, 437, 548, 2, 48, 50), (480, 430, 566, 2, 58, 60), (530, 414, 594, 0, 84, 84), (600, 398, 632, 0, 108, 110), (680, 390, 654, 0, 122, 126), (790, 386, 676, 0, 130, 140)])
    lines = [[(-41, 400), (-25, 430), (0, 470), (40, 512), (90, 528), (140, 520), (200, 470), (270, 420), (322, 400)],
             [(-41, 440), (-10, 505), (40, 562), (90, 582), (140, 576), (200, 520), (270, 452), (322, 430)],
             [(-41, 485), (-10, 562), (40, 624), (90, 648), (140, 646), (200, 582), (270, 496), (322, 464)],
             [(-41, 540), (-10, 622), (40, 686), (90, 710), (140, 712), (200, 664), (270, 570), (322, 520)],
             [(-41, 588), (-10, 664), (40, 728), (90, 752), (140, 758), (200, 722), (270, 664), (322, 584)],
             [(-41, 612), (-10, 690), (40, 754), (90, 778), (140, 786), (200, 776), (260, 768), (292, 772), (322, 650)]]
    hem = [(x, y + 2) for x, y in lines[-1]]
    C = D.cloth((-40, 321), [(x, y + 2) for x, y in lines[0]], hem, relief=swags(lines, 21, ref=58), tone=robe_tone(at, y0=700, y1=1100), nu=128, nv=74)
    C.lay(k, "overskirt", share=share, thick=5, lining=LINING, step=(3, 6))
    # the bodice, close on her, a few folds drawn across it to the hip
    D = Drape(at, [(330, 452, 582, 0, 52, 48), (385, 440, 588, 2, 60, 52), (430, 440, 552, 3, 50, 48), (470, 434, 560, 2, 54, 54), (530, 418, 588, 0, 78, 78)])
    lines = [[(-180, 340), (-60, 372), (-20, 392), (30, 398), (90, 380), (180, 340)], [(-180, 398), (-60, 392), (-20, 420), (30, 452), (90, 470), (180, 398)], [(-180, 440), (-60, 412), (-20, 446), (30, 492), (90, 520), (180, 440)], [(-180, 500), (-60, 440), (-20, 480), (30, 540), (90, 560), (180, 500)]]
    D.cloth((-180, 180), 332, 528, relief=blend(swags(lines, 5, ref=60), lambda T, Y: (T * 0, T * 0), lambda T, Y: smoothstep(100, 150, np.abs(T))), tone=robe_tone(at, y0=900, y1=1200), nu=72, nv=44, closed=True).lay(k, "bodice", thick=4, lining=LINING, step=(4, 5))


def add_cowl(k, at):
    """Wool wound round neck and shoulders: rolls that come up from a point on her breast and go round behind."""
    D = Drape(at, [(226, 474, 556, -8, 40, 38), (252, 462, 576, -6, 54, 48), (300, 446, 588, -2, 66, 58), (345, 438, 597, 0, 74, 62), (385, 438, 594, 2, 74, 58), (425, 444, 580, 3, 62, 52)])
    lines = [[(-52, 322), (-35, 300), (0, 262), (60, 232), (110, 228), (180, 232), (240, 244), (290, 262), (325, 300)], [(-52, 370), (-35, 350), (0, 312), (60, 274), (110, 262), (180, 256), (240, 274), (290, 312), (325, 350)],
             [(-52, 394), (-35, 382), (0, 356), (60, 322), (110, 304), (180, 286), (240, 312), (290, 350), (325, 378)], [(-52, 410), (-35, 410), (0, 402), (50, 386), (110, 362), (180, 338), (240, 358), (290, 384), (325, 398)]]
    roll = swags(lines, 21, ref=40, low=1.2); over = lambda T, Y: (roll(T, Y)[0] + 10 * smoothstep(-12, -44, T), roll(T, Y)[1])                  # its near end laid over the far one
    D.cloth((-52, 326), [(x, y - 4) for x, y in lines[0]], lines[-1], relief=over, tone=lambda T, Y, s: mix(np.tile(srgb(WOOL), (len(T), 1)), WOOLSH, s), nu=100, nv=56).lay(k, "cowl", thick=5, lining=WOOLSH, step=(3, 4), surface="fur")


def skin_tone(at, light=(0.3, -0.5, 0.8)):
    def f(P):
        px, py, t = at.back(P); C = np.tile(srgb(SKIN), (len(P), 1)); return mix(C, BLUSH, smoothstep(690, 735, px) * 0.6 + smoothstep(330, 300, px) * 0.6)
    return f


# The arm that carries the distaff swings two thirds as far as its bone, or the wool would come across her face
CARRY = lambda P: {"armL": np.full(len(P), 0.66), "body": np.full(len(P), 0.34)}


def add_arms(k, at):
    U = at.U; A = lambda *p: at(*p)
    # her right hand on the distaff, at the shoulder's height, the elbow low
    L = at.line([(474, 352, -26), (450, 392, -20), (425, 432, 2), (382, 414, 34), (344, 392, 52)])
    H, _ = hand(at(340, 389, 53), at(312, 366, 62) - at(340, 389, 53), UP + RIGHT * 0.25, 52 * U, [(28, 62, 62)] * 4, thumb=(0.35, -0.5), fat=1.05)
    skin_piece(k, "armskinL", [tube(L, np.array([20, 17, 14.5, 12.5, 10.5]) * U, seg=14, per=5)] + H, skin_tone(at), "armL", 0.0056, share=CARRY)
    # and her left, that lets the spindle hang from two fingers
    L = at.line([(552, 346, 26), (574, 384, 28), (600, 438, 32), (650, 460, 46), (694, 468, 58)])
    H, _ = hand(at(692, 468, 58), RIGHT * 1.0 - UP * 0.1 + TOWARD * 0.1, TOWARD * 0.8 + UP * 0.5, 54 * U, [(50, 48, 30), (30, 34, 20), (12, 22, 14), (-2, 14, 8)], thumb=(0.2, 0.9), splay=0.1)
    skin_piece(k, "armskinR", [tube(L, np.array([20, 17, 14.5, 12.5, 10]) * U, seg=14, per=5)] + H, skin_tone(at), "armR", 0.0056)


def add_distaff(k, at):
    U = at.U
    L = [(277, 40, 60), (284, 110, 60), (300, 270, 62), (313, 340, 63), (322, 430, 66), (333, 530, 74), (350, 660, 92), (368, 800, 118), (382, 985, 158)]
    P = spline(at.line(L), per=10); n = len(P); r = np.interp(np.linspace(0, 1, n), [0, 0.03, 0.12, 0.3, 0.5, 0.8, 1], [2, 8, 12, 15, 12, 9, 7.5]) * U
    a = np.linspace(0, 1, n) * 26; T, X, B = frames(P)
    shp = []
    for j in range(2):                                                                     # two strands of wood, wound round one another
        o = np.cos(a + math.pi * j)[:, None] * X + np.sin(a + math.pi * j)[:, None] * B; shp.append(tube((P + o * (r * 0.42)[:, None])[::2], (r * 0.78)[::2], seg=9, per=2))
    V, F = m.join(shp); q = np.concatenate([np.repeat([j], len(s[0])) for j, s in enumerate(shp)]); C = np.where(q[:, None] == 0, srgb(STAFF), srgb("#CDBB7C")); h = along(V, P)
    d = np.linalg.norm(V - P[(((V[:, None] - P[None, ::1]) ** 2).sum(2)).argmin(1)], axis=1) / np.interp(h, np.linspace(0, 1, n), r)
    m.tint(k, "distaff", (V, F), mix(mix(C, STAFFDK, smoothstep(0.85, 0.5, d) * 0.9), "#C6AE98", smoothstep(0.6, 1, h) * 0.7), "armL", share=CARRY, surface="leaf")
    C, X, R_ = at.line([(292, 104, 60), (304, 190, 62), (302, 268, 62)]), RIGHT, TOWARD
    wound(k, "distaffwool", C, np.array([20, 52, 40]) * U, 4, 0.62, 30 * U, (PINK, PINKLT, PINKDK), "armL", 5, share=CARRY)
    for i, (P, r) in enumerate((([(320, 252, 82), (326, 276, 84), (316, 294, 84), (300, 296, 80)], 13), ([(284, 252, 86), (272, 276, 88), (264, 298, 86), (276, 312, 82)], 13), ([(268, 132, 74), (256, 122, 72), (254, 108, 66), (264, 104, 62)], 10), ([(344, 222, 70), (358, 236, 70), (360, 256, 68), (348, 262, 66)], 11))):
        V, a, b = m.tress(at.line(P), np.array([r, r, r * 0.6, 1]) * U, None, 1.0, seg=10, per=5); m.tint(k, f"tuft{i}", V, mix(np.tile(srgb(PINK), (len(a), 1)), PINKDK, smoothstep(0.7, 1, a) * 0.5), "armL", share=CARRY, surface="fur")
    # the thread's first turns round the wool
    for i, (y, x, w, dy) in enumerate(((214, 298, 46, 24), (182, 304, 50, 26))):
        th = np.linspace(-1.9, 1.9, 15); cord_of(k, f"turn{i}", np.array([at(x + (w + 6) * math.sin(q), y - dy * math.sin(q), 62 + 52 * math.cos(q)) for q in th]), 4.4 * U, GOLD, "armL", share=CARRY, glow=GOLDGLOW)


def add_spindle(k, at):
    U = at.U; a, b = at(727, 424, 62), at(690, 640, 62); p = lambda q: a + (b - a) * q
    k.add("spindle", outward(tube([p(0), p(0.04), p(0.1), p(0.5), p(0.9), p(1)], np.array([3.5, 7, 4.5, 4.8, 5.5, 1.5]) * U, seg=9, per=3)), "#7D6288", "armR", fuse=False, surface="shell")
    L = [p(q) for q in np.linspace(0.46, 0.86, 9)]; V, F = outward(tube(L, np.array([5, 12, 17, 20, 21, 19, 15, 10, 5.5]) * U, seg=16, per=4)); h = along(V, spline(L, per=6))
    m.tint(k, "cop", (V, F), mix(ramp(h, [(0, "#FBEFD8"), (0.45, PINKLT), (1, PINK)]), PINKDK, smoothstep(0.3, 0.9, np.sin(h * 70)) * 0.5), "armR", surface="fur")
    e = unit(*(b - a)); X = unit(*np.cross(e, TOWARD)); Y = np.cross(e, X); c = p(0.68); th = np.linspace(0, 2 * math.pi, 27)
    cord_of(k, "whirl", np.array([c + (X * math.cos(q) * 42 + Y * math.sin(q) * 40 + UP * 4 * math.sin(q * 2)) * U for q in th]), 4 * U, GOLD, "armR", glow=GOLDGLOW, ends=1.0)


def add_thread(k, at):
    B = {"body": 1}
    thread(k, "thread", at.line([(330, 236, 104), (350, 300, 112), (392, 388, 112), (438, 440, 92), (500, 474, 84), (572, 482, 90), (628, 456, 102), (680, 402, 100), (738, 376, 84), (792, 390, 66), (800, 424, 56), (764, 450, 58), (722, 452, 66)]), 4.8 * at.U,
           [(0, {"armL": 0.66, "body": 0.34}), (0.1, {"armL": 0.5, "body": 0.5}), (0.3, B), (0.62, B), (0.88, {"armR": 0.9, "body": 0.1}), (1, {"armR": 1})])
    thread(k, "thread2", at.line([(764, 390, 40), (742, 398, 48), (690, 420, 88), (620, 468, 116), (556, 540, 136), (480, 586, 150), (396, 612, 146), (310, 616, 118), (250, 594, 84), (254, 562, 50), (308, 546, 14), (380, 556, -10), (420, 566, -20)]), 4.6 * at.U, [(0, {"armR": 1}), (0.2, B), (1, B)])
    thread(k, "thread3", at.line([(650, 690, 60), (704, 696, 78), (766, 684, 80), (806, 698, 70), (800, 742, 66), (752, 786, 88), (680, 804, 124), (606, 800, 156)]), 4.6 * at.U, [(0, B), (1, B)])
    thread(k, "thread4", at.line([(790, 756, 70), (752, 760, 80), (724, 744, 80), (738, 728, 76), (758, 738, 76)]), 4.2 * at.U, [(0, B), (1, B)])


HEADC, HEADS, YAW = (504, 200, 6), 1.26, 14


def lamb_head(k, H, colour="#CBC6EC"):
    """A round young face: the skull, a short soft muzzle, cheeks, a small chin. In shares of its own breadth."""
    put = lambda n, s: k.add(n, H.put(s), colour, "head", surface="skin")
    put("skull", ell((0, 0.02, 0.1), (0.49, 0.5, 0.48))); put("brow", ell((0, -0.2, 0.1), (0.37, 0.3, 0.34)))
    put("muzzle", ell((0, -0.44, -0.24), (0.215, 0.235, 0.17))); put("bridge", tube([(0, -0.4, 0.12), (0, -0.52, -0.08), (0, -0.6, -0.2)], [0.17, 0.135, 0.105], seg=14, per=4))
    for s in (1, -1):
        put(f"cheek{s}", ell((0.25 * s, -0.2, -0.2), (0.2, 0.25, 0.2)))
    put("chin", ell((0, -0.38, -0.4), (0.15, 0.17, 0.1))); put("jaw", ell((0, -0.12, -0.3), (0.29, 0.3, 0.2)))


EYE, EYEN, EYEH = (0.262, -0.46, 0.0), (0.42, -1, 0.06), (0.185, 0.16)
ALMOND = [(-1.0, -0.3), (-0.6, 0.45), (-0.05, 0.85), (0.5, 0.84), (1.2, 0.56), (0.92, 0.0), (0.45, -0.66), (-0.1, -0.84), (-0.68, -0.72)]


_edge = polygon(ALMOND)


def maiden_eye(u, v):
    """A clear eye, rose, under a dark lash; only a soft line below."""
    C = np.tile(srgb("#FBF2FA"), (len(u), 1)); e = np.hypot((u + 0.02) / 0.6, (v + 0.02) / 0.8)
    C[e < 1] = srgb("#B9579F"); q = e < 0.86; C[q] = ramp(np.clip((v[q] + 0.7) / 1.3, 0, 1), [(0, "#FFD3EE"), (0.5, "#F08AD2"), (1, "#B04FA2")])
    C[np.hypot((u + 0.02) / 0.2, (v - 0.02) / 0.34) < 1] = srgb("#6A2E78"); C[np.hypot((u + 0.2) / 0.18, (v - 0.22) / 0.22) < 1] = (1, 1, 1); C[np.hypot((u - 0.22) / 0.1, (v + 0.32) / 0.13) < 1] = (1, 1, 1)
    r = np.hypot(u, v) / np.array([_edge(t) for t in np.arctan2(v, u)]); up = v > -0.12 - 0.2 * np.abs(u)
    C[up & (r > 0.77)] = srgb(PLUM); C[~up & (r > 0.9)] = srgb("#9C86C4"); return C


def add_head(k, at):
    H = m.Head(at(*HEADC), 3, YAW, 100 * at.U * HEADS); lamb_head(k, H)
    k.add("neck", tube(at.line([(510, 224, -4), (514, 262, -6), (516, 330, -4)]), np.array([33, 27, 34]) * at.U, seg=16, per=5), SKIN, "head", surface="skin")
    return H


def add_ears(k, H, at):
    """Long ears that hang out and down, broad at the end, rose within."""
    ear = sibling("cerbel").ear
    for s, b, to in ((1, "R", RIGHT * 1.28 - UP * 1.16 + TOWARD * 0.12), (-1, "L", -RIGHT * 0.98 - UP * 1.3 + TOWARD * 0.1)):
        ear(k, b, H.at(0.4 * s, 0.05, 0.26), np.array(to) * 100 * at.U * 1.12, 74 * at.U * 1.14, TOWARD * 0.9 - UP * 0.35 + RIGHT * 0.1 * s,
            ((SKIN, "#B9B0E4"), lambda u, v: (ROSE if u > 0.62 else "#D994B4") if u > 0.26 else SKINDK), "ear" + b, cup=0.3, roll=0.1, prof=((0, 0.3), (0.12, 0.42), (0.35, 0.66), (0.62, 0.95), (0.8, 1.0), (0.93, 0.72), (1.0, 0.22)))


def add_fleece(k, H, at):
    """Her wool: swept up off the brow into curling horns, and a great knot of it behind."""
    h = lambda *p: H.at(*p)
    k.add("cap", outward(H.put(ell((0, 0.09, 0.16), (0.49, 0.5, 0.5), sub=3))), "#E0D5CC", "head", fuse=False, surface="fur")
    wound(k, "knot", [h(0.02, 0.2, 0.66), h(0.03, 0.4, 0.4), h(0.02, 0.44, 0.0)], np.array([0.26, 0.4, 0.26]) * H.s, 4, 0.6, 0.2 * H.s, (WOOL, WOOLLT, WOOLSH), "head", 9)
    HORNS = [([(-0.03, -0.42, 0.42), (-0.1, -0.42, 0.62), (0.0, -0.34, 0.88), (0.13, -0.3, 1.08), (0.06, -0.3, 1.27)], (0.1, 0.17, 0.165, 0.11, 0.012)), ([(-0.22, -0.36, 0.4), (-0.33, -0.32, 0.58), (-0.3, -0.28, 0.76), (-0.2, -0.26, 0.86)], (0.08, 0.125, 0.09, 0.012)),
             ([(0.16, -0.4, 0.4), (0.24, -0.36, 0.56), (0.32, -0.3, 0.72), (0.27, -0.28, 0.9)], (0.08, 0.13, 0.095, 0.012)), ([(-0.38, -0.14, 0.32), (-0.5, -0.1, 0.52), (-0.5, -0.06, 0.78), (-0.36, -0.06, 0.98)], (0.1, 0.155, 0.115, 0.012)),
             ([(0.28, -0.26, 0.38), (0.46, -0.16, 0.54), (0.7, -0.06, 0.66), (0.86, 0.0, 0.86), (0.84, 0.02, 1.04)], (0.11, 0.165, 0.15, 0.1, 0.012)), ([(0.36, -0.04, 0.34), (0.56, 0.06, 0.42), (0.78, 0.14, 0.5), (0.92, 0.16, 0.66)], (0.1, 0.14, 0.11, 0.012))]
    for i, (P, r) in enumerate(HORNS):
        V, a, b = m.tress([h(*p) for p in P], np.array(r) * H.s, H.way(0.2, -1, 0.2), 0.78, seg=14, per=6)
        C = ramp(a, [(0, WOOLSH), (0.22, WOOL), (0.7, WOOLLT), (1, WOOLLT)]); m.tint(k, f"horn{i}", V, mix(C, WOOLSH, smoothstep(0.62, 1.0, np.abs(b)) * 0.75), "head", surface="fur")


def face_marks(k, H, tree):
    """The nose and the small smile, before the body is built, and the fleece spots of her brows."""
    s = H.s
    k.add("nosepad", outward(H.put(ell((0, -0.672, -0.135), (0.066, 0.03, 0.04), sub=2))), ROSE, "head", fuse=False, surface="skin")
    stroke(k, "nose", H, tree, [(0, -0.17), (0, -0.235)], 0.016 * s, PLUM)
    stroke(k, "smile", H, tree, [(-0.17, -0.225), (-0.1, -0.27), (0, -0.248), (0.1, -0.27), (0.17, -0.225)], 0.018 * s, PLUM)
    for g in (1, -1):
        stroke(k, f"brow{g}", H, tree, [(0.17 * g, 0.205), (0.24 * g, 0.235), (0.32 * g, 0.215)], 0.032 * s, WOOLLT, lift=-0.0006)


def ursivia(src, out):
    k = Kit(src, coat="skin"); at = AT
    H = add_head(k, at)
    # the legs: one set before the parting of the skirt, one a little behind it
    for n, L, x, y, t in (("near", [(484, 690, 40), (490, 800, 66), (494, 860, 80), (500, 915, 86), (502, 962, 98)], 0, 0, 0), ("far", [(556, 690, 20), (556, 820, 30), (556, 900, 28), (560, 955, 34)], 0, 0, 0)):
        k.add(f"leg{n}", tube(at.line(L), np.linspace(24, 13, len(L)) * at.U, seg=14, per=5), SKIN, "root", surface="skin"); e = at(*L[-1])
        m.cloven(k, f"hoof{n}", e[0], e[1] - 0.006, 0.024, 0.036, HOOF, "root")
    tree = m.tree_of(k._fuse(0.0062, 3))
    face_marks(k, H, tree)
    add_fleece(k, H, at); add_ears(k, H, at); add_cowl(k, at); add_robe(k, at); add_arms(k, at); add_distaff(k, at); add_spindle(k, at); add_thread(k, at)
    def skin(P, C):
        q = (P - H.o) @ H.M / H.s; f = P[:, 2] > at(0, 290)[2]
        C = np.tile(srgb(SKIN), (len(P), 1)); C = mix(C, SKINLT, smoothstep(-0.1, -0.45, q[:, 1]) * f * 0.85); C = mix(C, SKINDK, smoothstep(-0.36, -0.55, q[:, 2]) * f * 0.8)
        for s in (1, -1):
            C = mix(C, BLUSH, smoothstep(0.24, 0.06, np.linalg.norm((q - (0.36 * s, -0.36, -0.2)), axis=1)) * f); C = mix(C, SKINDK, smoothstep(0.26, 0.12, np.linalg.norm((q - (0.27 * s, -0.42, 0.09)) * (0.8, 1, 1.6), axis=1)) * f * 0.45)
        C = mix(C, BLUSH, smoothstep(0.24, 0.1, np.linalg.norm((q - (0, -0.62, -0.13)), axis=1)) * f * 0.9)
        return mix(C, HOOF, smoothstep(at(0, 925)[2], at(0, 965)[2], P[:, 2]) * (1 - f) * 0.5)
    build(k, skin, voxel=0.0062, smooth=3, band=0.008, wband=0.03)
    H.eyes(k, EYE, EYEN, np.array(EYEH) * H.s, maiden_eye, srgb("#B7AFE0"), srgb(PLUM), line=0.17, lift=0.0042, rings=24, segs=72, outline=ALMOND)
    k.export(out)


if __name__ == "__main__":
    ursivia(*args())
