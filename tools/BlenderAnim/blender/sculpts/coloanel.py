# Coloanel, the Bead Pokémon (Carpathia No. 10197), sculpted from nothing on the skeleton and clips of the game's own export
# of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/coloanel.py -- <the export's Coloanel.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10197-Coloanel.jpg) and its brief: the smallest piece of Coloanfinit's
# column. Two rhombs of polished bronze stand one on the other, each cut in a few LARGE flat faces that meet along sharp edges:
# widest at the belt, small at the plates they touch by, a dark line in the joint. The upper one is its head: two of its faces
# carry a round lit eye sunk in a dark ring, the ridge between them is its nose, and the crease over them stands out in two
# brows drawn down to the middle. Broad streaks of light lie across the faces, the edges to the light are bright. Two short cut
# feet. It is made to be seen from behind as well: the lower rhomb is the same half turned round, the upper has large faces of
# its own there, and the streaks go on.
#
# Measured on the picture (of its height of 680 pixels): breadth 0.62, head's breadth 0.62 and height 0.50, the lower rhomb 0.62
# by 0.47, the eye's ring 0.11, the lit eye 0.07, joint 0.33 broad.
#
# The corners are the picture's own pixels; how deep each lies is worked out so that every face comes out flat (settle).
#
# Cut, a skin of triangles that can be cut along any line drawn on it, so that a colour ends where the line runs, is here;
# babut.py takes it through sibling("coloanel").
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, hull, srgb, smoothstep, unit, spline, EYE_STATES, args

# ==== the picture's camera, which is the game's own front one: 31.5 degrees round, 10 degrees up =====================================
A_, P_ = 0.55, math.radians(10.0)
RIGHT, FORE, HIGH = np.array([math.cos(A_), math.sin(A_), 0.0]), np.array([math.sin(A_), -math.cos(A_), 0.0]), np.array([0, 0, 1.0])
TOWARD, UP = FORE * math.cos(P_) + HIGH * math.sin(P_), HIGH * math.cos(P_) - FORE * math.sin(P_)
SUN = unit(-0.5, 0.8, 0.55)                                                       # the game's light, as either camera has it: right, up, near


class View:
    """The picture's pixels (px, py) and a depth t toward the camera as places: mid is the pixel over the middle, foot the one of the
    floor there, U a pixel's size. back=True: the same picture seen by the game's other camera, half a turn round."""

    def __init__(self, mid, foot, U, back=False):
        self.mid, self.foot, self.U = mid, foot, U; s = -1.0 if back else 1.0; self.R, self.T, self.H = RIGHT * s, (TOWARD - HIGH * TOWARD[2]) * s + HIGH * TOWARD[2], (UP - HIGH * UP[2]) * s + HIGH * UP[2]

    def __call__(self, px, py, t=0.0):
        px, py, t = (np.asarray(v, float)[..., None] for v in (px, py, t)); return ((px - self.mid) * self.R + (self.foot - py) * self.H + t * self.T) * self.U

    def of(self, P):
        P = np.asarray(P, float) / self.U; return np.stack([P @ self.R + self.mid, self.foot - P @ self.H, P @ self.T], -1)

    def sunny(self, N):
        N = np.asarray(N, float); return N @ (self.R * SUN[0] + HIGH * SUN[1] + (FORE if self.R @ RIGHT > 0 else -FORE) * SUN[2])


# ==== a skin that is cut along the lines drawn on it =================================================================================
class Cut:
    """Triangles F over points A (whatever numbers a point has: its place, its way out from a middle), a colour a corner C, a tag a
    face. cut(s) lays new points where s, a number a point, is nought; fill colours the faces inside."""

    def __init__(self, A, F, colour="#808080", tag=None):
        self.A, self.F = np.asarray(A, float), np.asarray(F, np.int64); n = len(self.F); self.C = np.tile(srgb(colour), (n, 3, 1)); self.tag = np.zeros(n, int) if tag is None else np.asarray(tag, int)

    def edges(self):
        n = np.int64(len(self.A)); e = np.stack([self.F, np.roll(self.F, -1, 1)], 2).astype(np.int64); key = e.min(2) * n + e.max(2); u, inv = np.unique(key, return_inverse=True); return u // n, u % n, inv.reshape(-1, 3)

    def split(self, a, b, inv, on, t):
        """New points at t from a to b on the edges that are on; every face shared among what it is cut into."""
        n = len(self.A); at = np.full(len(a), -1); at[on] = n + np.arange(on.sum()); w = t[on][:, None]; self.A = np.vstack([self.A, self.A[a[on]] * (1 - w) + self.A[b[on]] * w])
        m = at[inv]; F, C, G = self.F, self.C, self.tag; q = np.where(F < np.roll(F, -1, 1), t[inv], 1 - t[inv])[..., None]; D = C * (1 - q) + np.roll(C, -1, 1) * q; k = (m >= 0).sum(1)
        r = np.where(k == 1, np.argmax(m >= 0, 1), np.where(k == 2, (np.argmax(m < 0, 1) + 1) % 3, 0)); ix = (r[:, None] + np.arange(3)) % 3; row = np.arange(len(F))[:, None]; F, m, C, D = F[row, ix], m[row, ix], C[row, ix], D[row, ix]
        Fs, Cs, Gs = [], [], []
        def add(sel, *L):                                                          # each of L: three of 0..2 (a corner) or 3..5 (the point on the edge after it)
            if not sel.any(): return
            V, K = np.concatenate([F[sel], m[sel]], 1), np.concatenate([C[sel], D[sel]], 1)
            for tri in L: Fs.append(V[:, tri]); Cs.append(K[:, tri]); Gs.append(G[sel])
        add(k == 0, (0, 1, 2)); add(k == 1, (0, 3, 2), (3, 1, 2)); add(k == 2, (3, 1, 4), (0, 3, 4), (0, 4, 2)); add(k == 3, (0, 3, 5), (3, 1, 4), (5, 4, 2), (3, 4, 5))
        self.F, self.C, self.tag = np.concatenate(Fs), np.concatenate(Cs), np.concatenate(Gs)

    def refine(self, place, size, rounds=7):
        """Edges longer than size(their middles) are halved, until none is."""
        for _ in range(rounds):
            a, b, inv = self.edges(); P = place(self.A); L = np.linalg.norm(P[a] - P[b], axis=1); on = L > size((P[a] + P[b]) / 2)
            if not on.any(): return
            self.split(a, b, inv, on, np.full(len(a), 0.5))

    def cut(self, s, only=None, near=1e-6):
        """The lines where s is nought become edges; s for the points there are now is given back."""
        s = np.where(np.abs(s) < near, 0.0, np.asarray(s, float)); a, b, inv = self.edges(); on = s[a] * s[b] < 0
        if only is not None:
            use = np.zeros(len(a), bool); use[inv[only].ravel()] = True; on &= use
        if on.any():
            with np.errstate(divide="ignore", invalid="ignore"): t = np.where(on, s[a] / np.where(on, s[a] - s[b], 1), 0.5)
            self.split(a, b, inv, on, t); s = np.concatenate([s, np.zeros(on.sum())])
        return s

    def fill(self, draw, colour, tag=None, much=1.0):
        """The faces where draw(A) is below nought, cut out along its line, in colour (one, or a function of the corners' numbers)."""
        T = None if tag is None else np.isin(self.tag, np.atleast_1d(tag)); s = self.cut(draw(self.A), T); on = s[self.F].sum(1) < 0
        if tag is not None: on &= np.isin(self.tag, np.atleast_1d(tag))
        c = colour(self.A[self.F[on]].reshape(-1, self.A.shape[1])).reshape(-1, 3, 3) if callable(colour) else srgb(colour) if isinstance(colour, str) else colour; self.C[on] = self.C[on] * (1 - much) + c * much; return on

    def clip(self, sides, colour, tag):
        """What lies below nought for every one of sides (each a flat measure, so that faces of any size are cut exactly) in colour."""
        C = lambda s: s(self.A)[self.F].mean(1) < 0; done = []
        for s in sides:
            on = self.tag == tag
            for q in done: on &= C(q)
            if not on.any(): return
            self.cut(s(self.A), on); done.append(s)
        on = self.tag == tag
        for q in done: on &= C(q)
        self.C[on] = srgb(colour)

    def keep(self, on):
        self.F, self.C, self.tag = self.F[on], self.C[on], self.tag[on]; u = np.unique(self.F); at = np.zeros(len(self.A), int); at[u] = np.arange(len(u)); self.A, self.F = self.A[u], at[self.F]


def outside(poly):
    """How far a pixel lies outside a closed line of pixels (below nought: inside)."""
    q = np.asarray(poly, float); a, d = q, np.roll(q, -1, 0) - q; L = np.maximum((d ** 2).sum(1), 1e-12)
    def f(X):
        X = np.asarray(X, float)[..., :2].reshape(-1, 2); o = np.empty(len(X))
        for i in range(0, len(X), 6000):
            x = X[i:i + 6000, None] - a[None]; t = np.clip((x * d).sum(2) / L, 0, 1); r = np.sqrt(((x - t[..., None] * d) ** 2).sum(2)).min(1)
            y0, y1 = a[:, 1] - X[i:i + 6000, None, 1], np.roll(a[:, 1], -1) - X[i:i + 6000, None, 1]; c = ((y0 > 0) != (y1 > 0)) & (x[..., 0] < np.where(np.abs(d[:, 1]) < 1e-12, 0, d[:, 0] / np.where(np.abs(d[:, 1]) < 1e-12, 1, d[:, 1])) * x[..., 1]); o[i:i + 6000] = np.where(c.sum(1) % 2, -r, r)
        return o
    return f


def stroke(pts, half):
    """How far a pixel lies outside a line drawn through pts, half its half breadth, a number or one at each of them."""
    q = np.asarray(pts, float); h = np.broadcast_to(np.asarray(half, float), len(q)); a, d = q[:-1], q[1:] - q[:-1]; L = np.maximum((d ** 2).sum(1), 1e-12)
    def f(X):
        X = np.asarray(X, float)[..., :2].reshape(-1, 2); o = np.empty(len(X))
        for i in range(0, len(X), 6000):
            x = X[i:i + 6000, None] - a[None]; t = np.clip((x * d).sum(2) / L, 0, 1); o[i:i + 6000] = (np.sqrt(((x - t[..., None] * d) ** 2).sum(2)) - (h[:-1] + (h[1:] - h[:-1]) * t)).min(1)
        return o
    return f


def curve(pts, per=6, closed=False):
    return spline([(x, y, 0) for x, y in pts], per=per, closed=closed)[:, :2]


class Laid:
    """The cut skins put into the kit as loose pieces, and their corners' own colours laid on once it has built them."""

    def __init__(self, k):
        self.k, self.L = k, []

    def add(self, name, V, c, bone, surface=None, smooth=False, shade=None, ways=None):
        """ways: the way out of each face, of each point or of each corner, for a skin whose slivers would not tell it."""
        F = c.F; x = V[F]; w = np.cross(x[:, 1] - x[:, 0], x[:, 2] - x[:, 0])
        if ways is not None and np.ndim(ways) == 3: N = ways
        elif ways is not None: N = np.repeat(ways[:, None], 3, 1) if len(ways) == len(F) and not smooth else ways[F]
        elif smooth: n = np.zeros((len(V), 3)); [np.add.at(n, F[:, j], w) for j in range(3)]; N = n[F]
        else: N = np.repeat(w[:, None], 3, 1)
        N = N / np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-15)
        if (x[:, 0] * np.cross(x[:, 1], x[:, 2])).sum() < 0 and shade is None: print("KIT: !! inside out:", name)
        S = np.zeros((len(V), 3)); n = np.zeros(len(V)); np.add.at(S, F.ravel(), c.C.reshape(-1, 3)); np.add.at(n, F.ravel(), 1)
        self.k.add(name, (V, [list(map(int, f)) for f in F]), S / np.maximum(n, 1)[:, None], bone, fuse=False, surface=surface); self.L.append((c.C, N))

    def solid(self, name, shape, C, bone, surface=None, smooth=False):
        """A plain shape with a colour a face."""
        V, F = shape; T, K = [], []
        for f, c in zip(F, C):
            for i in range(1, len(f) - 1): T.append((f[0], f[i], f[i + 1])); K.append(c)
        c = Cut(V, np.array(T)); c.C = np.repeat(np.array(K, float)[:, None], 3, 1); self.add(name, np.asarray(V, float), c, bone, surface, smooth, shade=1)

    def build(self, name=None):
        ob = self.k.build(name=name); L, self.L = self.L, []; n = sum(len(c) for c, _ in L); assert n == len(ob.data.polygons), (n, len(ob.data.polygons))
        C = np.concatenate([c.reshape(-1, 3) for c, _ in L]); ob.data.color_attributes["Color"].data.foreach_set("color", np.hstack([C, np.ones((len(C), 1))]).ravel().astype(np.float32))
        ob.data.normals_split_custom_set(np.concatenate([w.reshape(-1, 3) for _, w in L]).tolist()); return ob


# ==== the two rhombs =================================================================================================================
U = 0.666 / 672
AT, BACK = View(512.5, 838, U), View(512.5, 838, U, back=True)
S10, C10 = math.sin(P_), math.cos(P_)


def place(v):
    """(px, py, f): f how far a corner stands before the upright through the middle, in pixels, level."""
    px, py, f = v; return np.array([px - 512.5, f, (838 - py + f * S10) / C10])


# A corner by its pixels and its guessed depth; a name with a dash is the same corner half a turn round. Faces go round by corners.
HEAD = dict(T1=(414, 198, 6), T4=(500, 218, 100), J=(334, 284, 60), N=(413, 333, 168), C=(408, 418, 160), B=(367, 440, 105), L=(301, 357, 0), M=(637, 377, 165), D=(513, 453, 150), E=(500, 520, 100), BL=(405, 505, 4), K=(566, 296, 132), X=(598, 418, 146), G=(560, 330, 150), H=(480, 440, 130))
HFACE = dict(top=("T1", "T4", "T1'", "T4'"), brow=("T1", "J", "N", "K", "T4"), left=("J", "L", "B", "C", "N"), right=("N", "C", "D", "X", "M", "K"), side=("T4", "K", "M", "L'", "T1'"), chin=("B", "BL", "E", "X", "D", "C"), low=("M", "X", "E", "BL'", "L'"), jaw=("L", "BL", "B"),
             bside=("T4'", "M'", "L", "J", "T1"), blow=("M'", "E'", "BL", "L"), btop=("T1'", "L'", "G'", "T4'"), bmid=("G'", "L'", "H'", "M'"), bchin=("H'", "BL'", "E'", "M'"), bjaw=("L'", "BL'", "H'"), foot=("BL", "E'", "BL'", "E"))
BODY = dict(TL=(404, 504, 6), TF=(502, 524, 96), Q=(525, 562, 132), V=(387, 688, 130), M=(646, 670, 132), D=(480, 825, 62), P=(348, 568, 48), W=(655, 531, 40), L=(302, 639, 0), BL=(390, 775, 0), S3=(702, 687, 14), S4=(674, 734, 14))
BFACE = {}
for n_, f_ in dict(kite=("TL", "P", "V", "Q", "TF"), cheek=("P", "L", "V"), great=("Q", "V", "D", "M"), wing=("TF", "Q", "M", "W", "TL'"), tip=("W", "M", "L'"), hip=("L'", "M", "BL'", "S4", "S3"), turn=("L'", "S3", "S4", "BL'"), low=("M", "D", "BL'"), dark=("L", "BL", "D", "V"), edge=("TL'", "W", "L'", "P'")).items():
    BFACE[n_] = f_; BFACE["b" + n_] = tuple(q[:-1] if q.endswith("'") else q + "'" for q in f_)
BFACE["top"], BFACE["foot"] = ("TL", "TF", "TL'", "TF'"), ("BL", "D'", "BL'", "D")
ON = {"K": ("T4", "M"), "X": ("M", "E"), "G": ("T4", "M")}                                     # corners that lie along an edge


def settle(V, faces, rounds=60):
    """The corners moved as little as may be, deep rather than aside, until each face is flat: places in pixels (right, fore, up)."""
    names = list(V); x0 = np.array([V[n] for n in names], float); x = x0.copy(); free = 1 / np.array([2.5, 2.5, 60.0])
    def corners(x):
        P = {n: place(v) for n, v in zip(names, x)}
        for n, (a, b) in ON.items():
            if n in P: q, d = P[a], P[b] - P[a]; P[n] = q + d * ((P[n] - q) @ d) / (d @ d)
        return P
    def at(P, n): return P[n[:-1]] * (-1, -1, 1) if n.endswith("'") else P[n]
    def miss(x, w):
        P = corners(x); r = [((x - x0) * free).ravel()]
        for f in faces.values():
            if len(f) > 3:
                q = np.array([at(P, n) for n in f]); q = q - q.mean(0); r.append(q @ np.linalg.svd(q)[2][2] * w * 1.0)
        return np.concatenate(r)
    for i in range(rounds):
        w = min(30.0, 0.5 * 1.25 ** i); r = miss(x, w); J = np.empty((len(r), x.size))
        for j in range(x.size):
            y = x.copy(); y.flat[j] += 1e-4; d = miss(y, w); n0 = x.size
            k = n0                                                                              # a face's way out may come out turned over: set right before the difference is taken
            for f in faces.values():
                if len(f) > 3:
                    if d[k:k + len(f)] @ r[k:k + len(f)] < 0: d[k:k + len(f)] *= -1
                    k += len(f)
            J[:, j] = (d - r) / 1e-4
        x = x - np.linalg.solve(J.T @ J + 1e-6 * np.eye(x.size), J.T @ r).reshape(x.shape)
    P = corners(x); worst = 0.0
    for f in faces.values():
        q = np.array([at(P, n) for n in f]); q = q - q.mean(0); worst = max(worst, np.abs(q @ np.linalg.svd(q)[2][2]).max())
    if worst > 0.2: print("KIT: !! the corners do not settle: %.2f pixels off flat" % worst)
    return {n + d: at(P, n + d) for n in names for d in ("", "'")}


class Block:
    """A rhomb by its corners and faces: a Cut whose points are places, a tag a face; way: each face's way out, mid its middle."""

    def __init__(self, V, faces, drop=0.0):
        self.at = {n: (RIGHT * p[0] + FORE * p[1] + HIGH * (p[2] - drop)) * U for n, p in settle(V, faces).items()}; names = sorted({n for f in faces.values() for n in f}); ix = {n: i for i, n in enumerate(names)}
        A = [self.at[n] for n in names]; heart = np.mean(A, 0); F, G = [], []; self.no, self.way, self.mid, self.ring = {}, {}, {}, {}
        for i, (name, f) in enumerate(faces.items()):
            q = np.array([self.at[n] for n in f]); c = q.mean(0); n = np.linalg.svd(q - c)[2][2]; n = n if n @ (c - heart) > 0 else -n; f = list(f)
            w = np.array([np.cross(q[j] - c, q[(j + 1) % len(q)] - c) @ n for j in range(len(q))]); f = f if w.sum() > 0 else f[::-1]; c = c + sum(w[j] * (q[j] + q[(j + 1) % len(q)] - 2 * c) for j in range(len(q))) / (3 * w.sum())      # the middle of what it covers, from which every corner is seen
            self.no[name], self.way[name], self.mid[name], self.ring[name] = i, n, c, [self.at[n_] for n_ in f]; A.append(c)
            for j in range(len(f)): F.append((len(A) - 1, ix[f[j]], ix[f[(j + 1) % len(f)]])); G.append(i)
        self.skin = Cut(A, F, tag=G)

    def on(self, face, px, py, lift=0.0, view=None):
        """Where the picture's pixel falls on a face's plane, lifted off it by pixels."""
        v = view or AT; o = v(px, py, 0.0); n = self.way[face]; return o + v.T * ((self.mid[face] - o) @ n / (v.T @ n)) + n * lift * U

    def ways(self):
        return np.array(list(self.way.values()))[self.skin.tag]

    def fill(self, face, colour):
        self.skin.C[self.skin.tag == self.no[face]] = srgb(colour)

    def draw(self, face, pts, colour, view=None):
        """A shape of the picture's pixels, bulging everywhere, filled in on a face."""
        v = view or AT; q = np.asarray(pts, float); d = np.roll(q, -1, 0) - q; s = np.sign((d[:, 0] * np.roll(d[:, 1], -1) - d[:, 1] * np.roll(d[:, 0], -1)).sum())
        self.skin.clip([lambda A, a=a, e=e: ((v.of(A)[:, 0] - a[0]) * e[1] - (v.of(A)[:, 1] - a[1]) * e[0]) * s for a, e in zip(q, d)], colour, self.no[face])

    def ink(self, w, colour):
        """A thin line in every edge."""
        for f in self.no: self.rim(f, w, colour)

    def rim(self, face, w, colour, sides=None):
        """A band w pixels wide along a face's edges (sides: which of them, by the corners they run between), mitred."""
        q, n = np.array(self.ring[face]), self.way[face]; names = {tuple(np.round(p, 9)): m for m, p in self.at.items()}
        for a, b in zip(q, np.roll(q, -1, 0)):
            e = {names[tuple(np.round(a, 9))], names[tuple(np.round(b, 9))]}
            if sides is not None and e not in [set(s.split("-")) for s in sides]: continue
            i, d, l = unit(*np.cross(n, b - a)), unit(*(b - a)), np.linalg.norm(b - a) / U; self.skin.clip([lambda A: ((A - a) @ i) / U - w, lambda A: -((A - a) @ d) / U - 1.5 * w, lambda A: ((A - a) @ d) / U - l - 1.5 * w], colour, self.no[face])


# ==== the colours, sampled on the picture; the game's light lifts a lit face by a tenth and halves one in the shade ==================
PALE, LIGHT, MID, DARK, INK, SHINE = "#E9C98A", "#D2A460", "#A37243", "#7B5132", "#2B1A10", "#F8E6AC"
STREAK, GLINT, SOCKET, CYAN, HEART = "#C69858", "#FFF8D8", "#6A472C", "#A9E8F2", "#FBF6BC"


def shown(colour, sunny, soft=0.62):
    """A colour of the picture as it is to be painted on a face that the game's light finds (sunny over nought) or does not."""
    c = np.array([int(colour[i:i + 2], 16) / 255 for i in (1, 3, 5)]); c = c / (soft + (1.09 - soft) * float(smoothstep(0.0, 0.08, sunny))); c = np.clip(c, 0, 0.985); return "#%02X%02X%02X" % tuple(int(round(v * 255)) for v in c)


class Paint:
    """The colours of a block's faces for whichever camera sees them."""

    def __init__(self, b):
        self.b = b

    def sun(self, f):
        n = self.b.way[f]; v = AT if n @ TOWARD > (n - 2 * (n - HIGH * n[2])) @ TOWARD else BACK; return v.sunny(n)

    def base(self, **tones):
        for f, c in tones.items(): self.b.fill(f, shown(c, self.sun(f)))

    def rim(self, f, w, colour, sides=None):
        self.b.rim(f, w, shown(colour, self.sun(f)), sides)

    def draw(self, f, pts, colour, view=None):
        for g in ([f] if isinstance(f, str) else f): self.b.draw(g, pts, shown(colour, self.sun(g)), view)

    def star(self, f, c, r, turn, view=None):
        """A glint: a long thin star of four points, laid as two slivers."""
        a = math.radians(turn); u, v = np.array([math.cos(a), -math.sin(a)]), np.array([math.sin(a), math.cos(a)]); c = np.array(c, float)
        self.draw(f, [c + u * r, c + v * r * 0.17, c - u * r, c - v * r * 0.17], GLINT, view); self.draw(f, [c + v * r * 0.5, c + u * r * 0.13, c - v * r * 0.5, c - u * r * 0.13], GLINT, view)


def round_(x, y, r, n=30):
    """A round of n flat measures about nought in x and y, functions of the points."""
    return [lambda A, a=a: x(A) * math.cos(a) + y(A) * math.sin(a) - r for a in np.arange(n) * 2 * math.pi / n]


def add_head(k, L):
    b = Block(HEAD, HFACE, 4.0); p = Paint(b); s = b.skin
    p.base(top=PALE, brow=LIGHT, left=LIGHT, right=MID, side=MID, chin=DARK, low=DARK, jaw=DARK, bside=MID, blow=DARK, btop=LIGHT, bmid=MID, bchin=DARK, bjaw=DARK, foot=DARK)
    # the streaks, long and broad, all one way
    p.draw("side", [(600, 196), (628, 200), (609, 345), (582, 322)], STREAK); p.draw("side", [(637, 215), (647, 225), (625, 360), (616, 352)], STREAK)
    p.draw("right", [(441, 424), (462, 432), (566, 286), (535, 290)], STREAK); p.draw("right", [(473, 437), (486, 441), (560, 330), (553, 322)], STREAK)
    p.draw("chin", [(398, 482), (500, 461), (506, 472), (500, 530), (400, 520)], MID); p.draw("low", [(631, 414), (520, 512), (616, 497), (629, 440)], MID)
    p.draw("btop", [(400, 260), (440, 190), (470, 190), (420, 285)], PALE, BACK); p.draw("bside", [(596, 180), (630, 190), (600, 372), (566, 340)], STREAK, BACK); p.draw("bside", [(642, 200), (655, 215), (626, 372), (614, 362)], STREAK, BACK)
    p.draw("bmid", [(395, 440), (430, 452), (560, 270), (505, 270)], STREAK, BACK); p.draw("bmid", [(446, 460), (460, 464), (580, 290), (570, 280)], STREAK, BACK)
    p.draw("bchin", [(400, 486), (500, 466), (508, 476), (500, 530), (396, 524)], MID, BACK); p.draw("blow", [(631, 414), (520, 512), (616, 497), (629, 440)], MID, BACK)
    # the edges to the light bright, the rest a little paler than their face
    p.rim("top", 9, SHINE, ("T1-T4", "T4-T1'")); p.rim("brow", 9, SHINE, ("T1-T4", "T1-J", "T4-K")); p.rim("left", 8, SHINE, ("J-L",)); p.rim("left", 5, PALE, ("L-B", "B-C")); p.rim("right", 7, PALE, ("C-D", "D-X")); p.rim("right", 6, STREAK, ("X-M", "K-M"))
    p.rim("side", 8, LIGHT, ("K-M", "M-L'", "L'-T1'")); p.rim("low", 7, MID, ("L'-BL'",)); p.rim("chin", 6, MID, ("BL-B",)); p.rim("btop", 9, SHINE, ("T1'-L'", "T1'-T4'", "T4'-G'")); p.rim("btop", 6, SHINE, ("L'-G'",)); p.rim("bside", 8, LIGHT, ("M'-L", "J-L", "J-T1", "T4'-M'")); p.rim("bmid", 7, PALE, ("L'-H'", "H'-M'")); p.rim("blow", 7, MID, ("L-BL",))
    # a thin dark line in every edge
    b.ink(1.7, INK)
    for L_ in ([(440, 319), (463, 285), (508, 273), (547, 280), (562, 296)], [(397, 306), (394, 285), (366, 268.5), (346, 275)]):                                 # where each brow grows out of the forehead
        for (x0, y0), (x1, y1) in zip(L_, L_[1:]):
            n = np.array([y1 - y0, x0 - x1]) / math.hypot(x1 - x0, y1 - y0); n = n if n[1] < 0 else -n; p.draw("brow", [(x0 + n[0] * 0.7, y0 + n[1] * 0.7), (x1 + n[0] * 0.7, y1 + n[1] * 0.7), (x1 - n[0] * 5, y1 - n[1] * 5), (x0 - n[0] * 5, y0 - n[1] * 5)], INK)
    for f, c, r, a in (("brow", (488, 237), 19, 62), ("brow", (459, 274), 12, 62), ("right", (620, 382), 19, 72), ("side", (620, 382), 19, 72)): p.star(f, c, r, a)
    for f in ("btop", "bmid", "bside"): p.star(f, (516, 236), 17, 62, BACK)

    # the eyes' rings are sunk in their two faces
    E = []
    for f, c, tilt in (("left", (362, 358), -1), ("right", (500, 365), 1)):
        o, n = b.on(f, *c), b.way[f]; x = unit(*(RIGHT - n * (RIGHT @ n))); y = np.cross(n, x); X, Y = (lambda A, o=o, x=x: (A - o) @ x / U), (lambda A, o=o, y=y: (A - o) @ y / U)
        E.append((o, x, y, n, tilt)); T = b.no[f]; lit = p.sun(f)
        s.clip(round_(lambda A: X(A) - 1.0, lambda A: Y(A) + 2.6, 40.5), shown(SHINE if tilt < 0 else PALE, lit), T)
        s.clip(round_(X, Y, 39.0), INK, T); q = s.A[s.F].mean(1); s.keep(~((s.tag == T) & (np.hypot(X(q), Y(q)) < 38.9)))       # a hole, and a cup let into it
        c = dish(39.0 / math.cos(math.pi / 30), (0.0, 28.0 / 39, 35.4 / 39, 1.0), 30, math.pi / 30); m = np.linalg.norm(c.A[c.F].mean(1), axis=1); c.C[:] = srgb(INK); c.C[m < 36.0] = srgb(shown(SOCKET, 0.5)); c.C[m < 27.0] = srgb(INK); h = np.where(np.linalg.norm(c.A, axis=1) < 30, -10.0, 0.0)
        L.add("cup" + f, o + (c.A[:, :1] * x + c.A[:, 1:2] * y + h[:, None] * n) * U, c, "head", surface="metal", shade=1)
    L.add("head", s.A, s, "head", surface="metal", ways=b.ways())

    # the brows, wedges of the same stone: (px, py, face, lift) of their crest, their top and their foot
    for name, crest, top, foot in (("browR", [(438, 323, "right", 4), (484, 301, "right", 20), (515, 297, "right", 20), (561, 299, "right", 4)], [(464, 286, "brow", -3), (508, 274, "brow", -3), (546, 282, "brow", -3)], [(446, 330, "right", -3), (500, 329, "right", -3), (548, 314, "right", -3)]),
                                   ("browL", [(398, 322, "left", 4), (374, 298, "left", 17), (352, 291, "left", 14), (341, 293, "left", 0)], [(395, 285, "brow", -3), (366, 269, "brow", -3), (347, 276, "brow", -3)], [(393, 327, "left", -3), (372, 317, "left", -3), (340, 305, "left", -3)])):
        H = hull([b.on(f, x, y, l) for x, y, f, l in crest + top + foot], merge=1.0); C = []; mid = H[0].mean(0)
        for f in H[1]:
            q = H[0][f]; n = unit(*np.cross(q[1] - q[0], q[2] - q[0])); n = n if n @ (q.mean(0) - mid) > 0 else -n; z = AT.sunny(n); x = AT.of(q.mean(0))[0]; under = n[2] < 0.02
            C.append(srgb(shown(DARK if under else PALE if 462 < x < 492 or 362 < x < 378 else "#BC8850" if x > 520 else LIGHT, z, 0.72)))
        L.solid(name, H, C, "head", surface="body")
    return E


def add_body(k, L):
    b = Block(BODY, BFACE); p = Paint(b); s = b.skin
    p.base(kite=LIGHT, cheek=LIGHT, great=MID, wing=MID, tip="#8F6239", hip="#845834", low=DARK, dark=DARK, edge=DARK, bkite=LIGHT, bcheek=LIGHT, bgreat=MID, bwing=MID, btip="#8F6239", bhip="#845834", blow=DARK, bdark=DARK, bedge=DARK, top=DARK, foot=DARK, turn="#845834", bturn="#845834")
    for d, v in (("", AT), ("b", BACK)):
        g = lambda *n: [d + q for q in n]
        # the great face's streaks, and the light that gathers along the kite's lower edge
        if d: p.draw(g("great"), [(500, 580), (520, 566), (452, 760), (420, 716)], STREAK, v); p.draw(g("great"), [(541, 590), (552, 600), (478, 770), (468, 768)], STREAK, v); p.draw(g("wing"), [(600, 520), (622, 520), (612, 650), (586, 622)], STREAK, v)
        else: p.draw(g("great"), [(536, 584), (562, 602), (498, 712), (440, 762)], STREAK, v); p.draw(g("great"), [(569, 612), (579, 621), (520, 722), (512, 716)], STREAK, v)
        p.draw(g("kite"), [(366, 652), (414, 638), (467, 615), (440, 655), (384, 700), (360, 690)], SHINE, v); p.draw(g("kite"), [(464, 618), (510, 566), (534, 548), (530, 575), (450, 650)], SHINE, v)
        p.draw(g("dark"), [(330, 668), (352, 676), (424, 788), (392, 772)], MID, v)
        p.rim(d + "kite", 9, SHINE, ("P-V", "TL-P") if not d else ("P'-V'", "TL'-P'")); p.rim(d + "cheek", 8, SHINE, ("P-L",) if not d else ("P'-L'",)); p.rim(d + "great", 9, STREAK, ("Q-V", "V-D") if not d else ("Q'-V'", "V'-D'"))
        p.rim(d + "wing", 9, LIGHT, ("Q-M", "M-W") if not d else ("Q'-M'", "M'-W'")); p.rim(d + "tip", 7, STREAK, ("W-L'",) if not d else ("W'-L",)); p.rim(d + "hip", 7, STREAK, ("L'-S3", "S3-S4", "S4-BL'") if not d else ("L-S3'", "S3'-S4'", "S4'-BL"))
        # the shadow of the block above it
        p.draw(g("kite", "wing"), [(380, 480), (380, 514), (414, 528), (460, 536), (520, 540), (600, 552), (640, 553), (690, 540), (690, 480)], DARK, v)
    b.ink(1.7, INK)
    for f, c, r, a in (("kite", (463, 622), 23, 62), ("great", (463, 622), 23, 62), ("kite", (349, 569), 15, 75), ("cheek", (349, 569), 15, 75)): p.star(f, c, r, a)
    for f in ("bkite", "bgreat"): p.star(f, (470, 616), 21, 62, BACK)
    L.add("body", s.A, s, "body", surface="metal", ways=b.ways())


def add_feet(L):
    """Two short feet, cut blocks a little narrower on the ground, a corner forward."""
    for bone, c, f, turn in (("legR", 587, 56, 24), ("legL", 431, -10, 36)):
        o = RIGHT * (c - 512.5) + FORE * f; P = []
        for z, r in ((76, 47), (32, 43), (0, 33)):
            for i in range(4):
                a = math.radians(turn + 90 * i); q = o + (RIGHT * math.sin(a) + FORE * math.cos(a)) * r + FORE * (6 if z < 50 else 0); P.append((q + HIGH * z) * U)
        H = hull(P, merge=1.0); mid = H[0].mean(0); C = []
        for g in H[1]:
            q = H[0][g]; n = unit(*np.cross(q[1] - q[0], q[2] - q[0])); n = n if n @ (q.mean(0) - mid) > 0 else -n; z = max(AT.sunny(n), BACK.sunny(n)); C.append(srgb(shown(LIGHT if AT.sunny(n) > 0.45 else MID if z > 0.05 else DARK, z, 0.7)))
        L.solid("foot" + bone, H, C, bone, surface="metal")


# ==== the eyes =======================================================================================================================
def dish(r, rings=(0.0, 0.3, 0.6, 0.85, 1.0), q=40, turn=0.0):
    """A flat round skin of radius r in its own (x, y)."""
    A, F = [(0.0, 0.0)], []; t = np.arange(q) * 2 * math.pi / q + turn
    for e in rings[1:]: A += [(math.cos(a) * r * e, math.sin(a) * r * e) for a in t]
    for j in range(q): F.append((0, 1 + j, 1 + (j + 1) % q))
    for i in range(len(rings) - 2):
        for j in range(q): a, b, c, d = 1 + i * q + j, 1 + i * q + (j + 1) % q, 1 + (i + 1) * q + j, 1 + (i + 1) * q + (j + 1) % q; F += [(a, c, d), (a, d, b)]
    return Cut(A, F)


def eyes(L, E, state):
    for i, (o, x, y, n, side) in enumerate(E):
        u = lambda A: A[:, 0] * side                                                                             # outward, away from the nose
        spot = lambda c, high: o + (c.A[:, :1] * x + c.A[:, 1:2] * y + (high if np.ndim(high) else np.full((len(c.A), 1), high)) * n) * U
        if state in ("Open", "Fierce"):
            c = dish(25.5); c.C[:] = srgb(INK); c.fill(lambda A: np.hypot(A[:, 0], A[:, 1]) - 23.5, CYAN); c.fill(lambda A: np.hypot(A[:, 0], A[:, 1]) - 14.5, HEART)
            L.add(f"lamp{i}", spot(c, -8.5 + 5.0 * np.sqrt(np.maximum(1 - (c.A ** 2).sum(1) / 26.0 ** 2, 0))[:, None]), c, "head", surface="glow", smooth=True, shade=1)
        if state == "Open": continue
        lid = dish(35.2, (0.0, 0.35, 0.7, 1.0)); lid.C[:] = srgb(shown(LIGHT if side < 0 else "#B98650", 1)); t = np.linspace(-1, 1, 15)
        if state == "Fierce":
            g = lambda A: 4.0 + 0.62 * u(A) - A[:, 1]; lid.fill(lambda A: -(g(A) + 5.0), INK); s = lid.cut(g(lid.A)); lid.keep(s[lid.F].sum(1) < 0)
        else:
            w = 27.0; line = {"Shut": [(w * a, 3 - 12 * (1 - a * a)) for a in t], "Smile": [(w * a, -9 + 17 * (1 - a * a)) for a in t], "Squeeze": [(21, 16), (-17, 0), (21, -16)]}[state]
            lid.refine(lambda A: A, lambda P: np.full(len(P), 5.0)); lid.fill(lambda A: stroke(line, 4.4)(np.stack([u(A), A[:, 1]], 1)), INK)
        lid.fill(lambda A: 32.6 - np.hypot(A[:, 0], A[:, 1]), INK); L.add(f"lid{i}", spot(lid, 0.6 if state != "Fierce" else 1.6), lid, "head", surface="metal", shade=1)


def coloanel(src, out):
    k = Kit(src, coat="metal"); L = Laid(k); E = add_head(k, L); add_body(k, L); add_feet(L)
    # what is in the joint: a dark plate, let into both blocks
    P = [(RIGHT * (a * 0.5) + FORE * (b * 0.5) + HIGH * z) * U for z in (296, 352) for a, b in ((-104, 4), (-10, 92), (104, -4), (10, -92))]; H = hull(P); L.solid("joint", H, [srgb(INK)] * len(H[1]), "body", surface="cloth")
    L.build()
    for state in EYE_STATES: eyes(L, E, state); L.build(f"eyes.{state}")
    k.export(out)


if __name__ == "__main__":
    coloanel(*args())
