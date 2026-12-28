# Frescuta, the little painted saint (Carpathia No. 10186), sculpted from nothing on the skeleton and clips of the game's
# own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/frescuta.py -- <the export's Frescuta.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10186-Frescuta.jpg) and its brief (CP-dex-4, "186. Frescuta"): a
# small saint come off a painted wall. A gentle icon's face, a long oval with large calm eyes under heavy lids, thin arched
# brows, a nose drawn as one line and a small closed mouth, in a smooth blue hood hemmed in gold; behind it a broad gilt
# disc engraved with a ring of arches, a leaf in each; a pointed collar with a star; a bell of a robe wrapped over from its
# left, its hems red between gold; short sleeves, mitten hands, bare feet. From behind the same whole robe with two folds,
# the collar's point, and the disc plain gold with its rays.
#
# Everything is laid out in the picture's own pixels (a across, b down) and a depth t in the same measure. A Panel is an
# outline with all that is painted on it: the outline and every painted border are triangulated together, so the colours
# meet along exact lines on ONE skin and nothing is laid over anything (the game inks and speckles thin things laid on a
# surface). A solid is a front panel, a back panel and the wall between them, drawn away to the left as the picture has it.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils.geometry import delaunay_2d_cdt
from sculptkit import Kit, srgb, smoothstep, spline, volume, args

BLUE, BLUEHI, BLUELO, NAVY = "#2A5090", "#3B67A8", "#204079", "#1D3050"
GOLD, GOLDHI, GOLDLO, LINE = "#D6A857", "#EBCB82", "#B98237", "#7A4E22"
FIELD, FIELDHI, SIDE = "#D3AC5A", "#E8CB80", "#8E612C"
RED, REDHI, LEAF = "#A64D2B", "#BC6238", "#BC4A2B"
SKIN, SKINHI, SKINLO, SKINDK = "#E3CDAB", "#EBD8B9", "#D0B492", "#B99675"
MARK, MARKLO = "#D29E77", "#C98E68"
LASH, IRIS, IRISDK, WHITE, BROW, NOSE, LIPUP, LIPLOW = "#4C3A2F", "#84664B", "#544032", "#F0E6D2", "#86705E", "#8C6C52", "#A96A50", "#CB8D6E"

YAW = math.radians(31.5)                                                 # it faces the front camera, as its picture faces us
N = np.array((math.sin(YAW), -math.cos(YAW), 0.0)); R = np.array((math.cos(YAW), math.sin(YAW), 0.0)); UP = np.array((0, 0, 1.0))
U, MID, FLOOR = 0.000943, 500.0, 922.0
SHEAR = 0.34                                                             # how far to the left a place moves for each step back


def at(a, b, t, front=0.0):
    a, b, t = np.broadcast_arrays(*(np.asarray(q, float) for q in (a, b, t)))
    return (R * (a - SHEAR * (front - t) - MID)[..., None] + N * t[..., None] + UP * (FLOOR - b)[..., None]) * U


# ==== shapes on the picture ========================================================================================================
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


def petal(a, b, w, blunt=0.42, bow=0.0):
    """A leaf from its foot a to its tip b, w broad, broadest at blunt of its length, its line bowed aside."""
    a, b = np.array(a, float), np.array(b, float); d = b - a; o = np.array((-d[1], d[0])) / np.linalg.norm(d); s = np.linspace(0, 1, 11)
    h = np.where(s < blunt, np.sin(np.pi / 2 * s / blunt) ** 0.8, np.cos(np.pi / 2 * (s - blunt) / (1 - blunt)) ** 0.9) * w / 2; m = a + d * s[:, None] + o * (np.sin(np.pi * s) * bow)[:, None]
    return [np.vstack([m + o * h[:, None], (m - o * h[:, None])[-2:0:-1]])]


def star(c, long_, thin, points=4, turn=0.0, squash=1.0):
    return [np.array([(c[0] + math.sin(g) * r * squash, c[1] - math.cos(g) * r) for i, g in enumerate(np.linspace(0, 2 * math.pi, points * 2, endpoint=False) + math.radians(turn)) for r in ((long_ if i % 2 == 0 else thin),)])]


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


def solid(k, name, F, B, front, back, wall, bone, f0, bulge=2.0, surface="cloth"):
    """A closed piece: the panel F with its heights front(a, b), the panel B behind it with its own, a wall between them.
    f0: the depth at which the picture was drawn (what lies behind it is moved to the left)."""
    X, K, T = [], [], []; n = 0; sides = []
    for P, h, way in ((F, front, 1), (B, back, -1)):
        V, G, tone = P.mesh(); Q, G, C = P.painted(V, G, tone); W = at(Q[:, 0], Q[:, 1], h(Q[:, 0], Q[:, 1]), f0); G = facing(Q, G, way)
        X.append(W); K.append(C); T += (G + n).tolist(); n += len(W); I, s = rim(V, P.f, P.O); sides.append((V[I], s))
    (A, sa), (D, sd) = sides; e = inset(np.vstack([A]), -1.0) if (A[:, 0] * np.roll(A[:, 1], -1) - np.roll(A[:, 0], -1) * A[:, 1]).sum() > 0 else A; o = e - A; o /= np.maximum(np.linalg.norm(o, axis=1, keepdims=True), 1e-9)
    ta = front(A[:, 0], A[:, 1]); tb = np.interp(sa, np.concatenate([sd - 1, sd, sd + 1]), np.tile(back(D[:, 0], D[:, 1]), 3)); L = len(A); rows = []
    for q, g in ((0.0, 0.0), (0.12, bulge), (0.88, bulge)):
        rows.append(np.arange(n, n + L)); X.append(at(A[:, 0] + o[:, 0] * g, A[:, 1] + o[:, 1] * g, ta * (1 - q) + tb * q, f0)); K.append(np.tile(srgb(wall), (L, 1))); n += L
    last = np.arange(n, n + len(D)); X.append(at(D[:, 0], D[:, 1], back(D[:, 0], D[:, 1]), f0)); K.append(np.tile(srgb(wall), (len(D), 1))); n += len(D); X = np.vstack(X); S = []; mid = at(*F.O.mean(0), 0.0, f0)
    for r0, r1 in zip(rows, rows[1:]): S += [[r0[i], r0[(i + 1) % L], r1[(i + 1) % L], r1[i]] for i in range(L)]
    i = j = 0; r = rows[-1]; M = len(D); order = int(np.argmin(np.abs(((sd - sa[0] + 0.5) % 1) - 0.5))); sd2 = np.roll(sd, -order) - sa[0]; sd2 = sd2 - np.round(sd2[0]); sd2 = (sd2 - sd2[0]) % 1 + sd2[0]; last = np.roll(last, -order); sa2 = sa - sa[0]
    while i < L or j < M:
        ni = sa2[i + 1] if i + 1 < L else 1.0; nj = sd2[j + 1] if j + 1 < M else 1.0 + sd2[0]
        if j >= M or (i < L and ni <= nj): S.append([r[i % L], r[(i + 1) % L], last[j % M]]); i += 1
        else: S.append([r[i % L], last[(j + 1) % M], last[j % M]]); j += 1
    p, q, t = X[[f[0] for f in S]], X[[f[1] for f in S]], X[[f[2] for f in S]]
    if (np.cross(q - p, t - p) * (p - mid)).sum() < 0: S = [f[::-1] for f in S]
    T += [[int(v) for v in f] for f in S]
    if volume(X, T) < 0: print("LOT: !! inside out", name)
    k.add(name, (X, T), np.vstack(K), bone, fuse=False, surface=surface)


def share(b, q):
    """Hung on the bone b by q and on the body for the rest."""
    def w(P, nb, bi): W = np.zeros((len(P), nb)); W[:, bi[b]] = q; W[:, bi["body"]] += 1 - q; return W
    return w


def mixed(a, b, f):
    """A colour that goes from a to b by f of the places."""
    a, b = srgb(a), srgb(b); return lambda Q: a + (b - a) * np.clip(f(Q), 0, 1)[:, None]


# ==== the disc =====================================================================================================================
DISC, DX, DY = (505.0, 331.0), 212.0, 225.0


def on_disc(g, r):
    """A place on the disc: g degrees round from the top (to the right), r of the way out."""
    g = np.radians(g); return np.stack([DISC[0] + np.sin(g) * DX * r, DISC[1] - np.cos(g) * DY * r], -1)


def add_disc(k):
    light = lambda Q: 0.5 + 0.55 * ((Q[:, 0] - DISC[0]) / DX * 0.6 - (Q[:, 1] - DISC[1]) / DY * 0.8); O = ring(DISC, DX, DY, 96); F = Panel(O, mixed(FIELD, FIELDHI, light), 19)
    c = lambda r: ring(DISC, DX * r, DY * r, 84); F.paint([c(1.0), c(0.925)[::-1]], mixed(GOLD, "#F3DC9C", light)); F.paint(stroke(c(0.922), 6, raw=True, closed=True), LINE);
    for i in range(6):                                                       # the arches, and in each a leaf of three
        g = 60 * i
        if i == 3: continue                                                  # behind the neck
        s = np.linspace(-118, 118, 27) if i else np.linspace(-128, 128, 27); m = on_disc(g, 0.555); d = on_disc(g, 1.0) - np.array(DISC); d /= np.linalg.norm(d); e = np.array((-d[1], d[0]))
        L = [m + d * math.cos(math.radians(a)) * 65 + e * math.sin(math.radians(a)) * 62 for a in s]; F.lines(np.array(L), ((21, LINE), (11, "#CF963F" if abs(i - 3) != 1 else "#C07A34")))
        c0, c1 = (LEAF, LEAF) if i == 0 else (("#C98A35", "#C98A35") if i in (1, 5) else ("#B8602C", "#B8602C")); f = m - d * 26
        for a, h, w, bow in ((0, 68, 21, 0), (-48, 46, 16, 7), (48, 46, 16, -7)):
            q = math.radians(a); v = d * math.cos(q) + e * math.sin(q); foot = f + v * 10; F.paint(petal(foot - v * 4, foot + v * (h + 5), w + 9, bow=bow), LINE); F.paint(petal(foot, foot + v * h, w, bow=bow), c0)
    for g in (30, 90, 150, 210, 270, 330):                                   # a red gem between two arches, a wedge to each side of it
        if g in (150, 210): continue
        m = on_disc(g, 0.745); d = on_disc(g, 1.0) - np.array(DISC); d /= np.linalg.norm(d); e = np.array((-d[1], d[0]))
        for r, w, col in ((29, 19, LINE), (22, 12.5, LEAF)): F.paint([np.array([m + d * r, m + e * w, m - d * r, m - e * w])], col)
    B = Panel(ring(DISC, DX, DY, 96), mixed("#D2A04B", "#E4BB62", light), 21)
    for i in range(16):
        g = 22.5 * i; B.paint([np.array([on_disc(g - 1.8, 0.3), on_disc(g - 4.6, 0.8), on_disc(g, 0.86), on_disc(g + 4.6, 0.8), on_disc(g + 1.8, 0.3)])], "#F0D28C")
    B.paint([c(1.0), c(0.915)[::-1]], GOLD); B.paint(stroke(c(0.912), 6, raw=True, closed=True), SIDE); B.paint([c(0.27)], "#DDB765"); B.paint(stroke(c(0.27), 7, raw=True, closed=True), SIDE)
    lip = lambda a, b: smoothstep(0.915, 0.945, np.hypot((a - DISC[0]) / DX, (b - DISC[1]) / DY)); far = lambda a, b: np.hypot((a - DISC[0]) / DX, (b - DISC[1]) / DY)
    solid(k, "disc", F, B, lambda a, b: -44 + 5 * lip(a, b) + 6 * (1 - far(a, b) ** 2), lambda a, b: -80 - 5 * lip(a, b) - 5 * (1 - far(a, b) ** 2), SIDE, share("head", 0.5), -38)


# ==== the head =====================================================================================================================
FACE, FX, FY = (543.0, 380.0), 97.0, 113.0
HOOD = [(530, 213), (586, 226), (633, 263), (660, 315), (668, 370), (660, 425), (640, 468), (616, 500), (578, 519), (536, 526), (492, 517), (452, 496), (426, 466), (406, 428), (397, 385), (399, 338), (412, 290), (441, 247), (482, 221)]
EYES = (((516, 380), 1.25, 1.22, 1), ((608.5, 379), 1.2, 1.2, -1))         # the middle of each, its size over the picture's, which way its outer corner lies
UPPER = [(-27, 1.5), (-15, -5.5), (-1, -10.2), (12, -9.4), (21, -4), (26.5, 2.5)]
LOWER = [(26.5, 2.5), (15, 9.8), (1, 12), (-13, 8), (-27, 1.5)]


def eye_at(i, L, lift=0.0, small=0.80):
    (x, y), sx, sy, s = EYES[i]; sx = sx * (1.0 if i == 0 else small); return [(x + a * sx * s, y + b * sy + lift) for a, b in L]


def face_r(a, b):
    return np.hypot((a - FACE[0]) / FX, (b - FACE[1]) / FY)


def head_t(a, b):
    """How far out the hood and the face in it stand."""
    r = face_r(a, b); d = np.hypot((a - 532) / 137, (b - 370) / 158); hood = 26 + 30 * np.sqrt(np.clip(1 - np.clip(d, 0, 1) ** 2.6, 0, 1)); hem = 56 - 60 * (r - 1.07) ** 2 / 0.05; face = 44 + 13 * np.clip(1 - r ** 2, 0, 1) ** 0.8
    return np.where(r < 1.0, face, np.where(r < 1.16, np.maximum(np.minimum(hem, 56), hood), hood))


def add_head(k):
    O = spline([(x, y, 0) for x, y in HOOD], per=6, closed=True)[:, :2]; e = lambda q, n=72: ring(FACE, FX * q, FY * q, n)
    F = Panel(O, mixed(BLUE, BLUEHI, lambda Q: smoothstep(30, 100, Q[:, 0] - 540 - (Q[:, 1] - 330) * 0.35)), 15)
    lobes = [FACE + (e(1, 144)[i] - FACE) * (1.205 + 0.045 * abs(math.sin(i * math.pi * 9 / 72)) ** 0.7) for i in range(144)]; F.paint([np.array(lobes)], GOLD)                    # the scalloped edge behind the hem
    for g, h in ((0, 32), (90, 25), (-90, 25)): q = math.radians(g); d = np.array((math.sin(q) * FX, -math.cos(q) * FY)); u = d / np.linalg.norm(d); o = np.array((-u[1], u[0])); p = np.array(FACE) + d * 1.16; F.paint([np.array([p - o * 12, p + u * h, p + o * 12])], GOLDHI)
    F.paint([e(1.165)], LINE); F.paint([e(1.135)], mixed(GOLD, GOLDHI, lambda Q: 0.35 - (Q[:, 1] - FACE[1]) / FY * 0.5)); F.paint([e(1.062)], RED); F.paint([e(1.022)], LINE)
    F.paint([e(0.985)], mixed(SKIN, SKINLO, lambda Q: smoothstep(0.72, 1.02, np.hypot((Q[:, 0] - FACE[0] - 8) / FX, (Q[:, 1] - FACE[1]) / FY)) * 0.9)); oval = [e(0.985)]; P = lambda L, c: F.paint(L, c, oval)
    # the painter's marks: a half rose at the hairline, curls at the temples and the cheeks, three leaves on the brow, one on the chin
    P([ring((562, 262), 34)], MARK); P([ring((562, 262), 24)], "#DDB272"); P([ring((562, 262), 17)], MARKLO)
    P(stroke([(440, 372), (464, 342), (494, 326), (511, 302), (513, 268)], [7, 11, 11, 11, 8]), MARK); P(stroke([(594, 270), (602, 300), (620, 322), (646, 342)], [8, 11, 11, 7]), MARK); P(stroke([(470, 316), (488, 306), (496, 286)], [4, 9, 3]), "#DDB272")
    P(petal((570, 346), (566, 303), 13), MARK); P(petal((560, 340), (536, 315), 11, bow=-4), MARK); P(petal((581, 340), (597, 314), 11, bow=4), MARK)
    P(stroke([(469, 398), (484, 411), (506, 419), (518, 434), (515, 452)], [3, 8, 11, 11, 3]), MARK); P(stroke([(452, 414), (470, 430), (488, 440), (500, 462)], [6, 9, 9, 4]), MARK); P(stroke([(642, 404), (624, 414), (614, 430), (613, 447)], [6, 9, 9, 3]), MARK)
    P(stroke([(494, 436), (504, 442), (508, 449)], [2, 8, 5]), MARK); P(petal((568, 494), (569, 470), 15), MARK)
    # the shade under the brows, the lids, the brows; the nose as one line down from the brow; the mouth
    for i in (0, 1):
        s = EYES[i][3]; up = eye_at(i, UPPER); P([curve(eye_at(i, [(-32, -2), (-21, -17), (-2, -25), (16, -22), (28, -10), (30, 4)]), eye_at(i, [(30, 4)] + LOWER[1:4] + [(-32, -2)]))[:-1]], SKINLO); P([curve(eye_at(i, [(-29, 0), (-16, -13), (-1, -18.5), (13, -17), (24, -8.5), (28, 1)]), eye_at(i, [(28, 1)] + UPPER[-2:0:-1] + [(-29, 0)]))[:-1]], SKINHI)
        P(stroke(eye_at(i, [(-28, -2), (-16, -13), (-1, -18.5), (13, -17), (24, -8.5)]), [2, 5, 5, 5, 2]), SKINDK); P(stroke(eye_at(i, [(-20, 11), (-4, 17), (14, 14)]), [2, 5, 2]), SKINLO)
        P(stroke(eye_at(i, [(-29, -21), (-15, -32), (2, -36), (18, -32), (28, -24)]), [2.5, 7, 8, 8, 5]), BROW)
    P([spline([(x, y, 0) for x, y in ((562, 354), (573, 351), (582, 366), (584, 390), (586, 412), (576, 423), (557, 420), (554, 409), (562, 396), (565, 376))], per=5, closed=True)[:, :2]], SKINLO); P(petal((575, 414), (571, 360), 9, 0.3), SKINHI)
    P(stroke([(590, 350), (584, 364), (583, 384), (588, 404), (587, 416), (579, 423), (568, 422), (558, 420), (554, 411)], [5, 5.5, 5.5, 5.5, 5.5, 6, 5, 5, 2.5]), NOSE)
    P([curve([(540, 446), (552, 442.5), (563, 437.5)], [(563, 437.5), (570, 440.5), (577, 437)], [(577, 437), (585, 440.5), (595, 443)], [(595, 443), (582, 448), (570, 449), (556, 450), (540, 446)])[:-1]], LIPUP); P([curve([(550, 449), (570, 448.5), (589, 446)], [(589, 446), (582, 456), (570, 460.5), (558, 457.5), (550, 449)])[:-1]], LIPLOW)
    P(stroke([(538, 446), (553, 449), (567, 448.5), (581, 447.5), (597, 442.5)], [2, 4, 4, 4, 2]), NOSE)
    B = Panel(spline([(x, y, 0) for x, y in HOOD], per=6, closed=True)[:, :2], BLUE, 24); solid(k, "hood", F, B, head_t, lambda a, b: np.full(np.shape(a), -46.0), NAVY, share("head", 0.5), 30)


def lay_eyes(k):
    """The five looks of the eyes, each a skin of its own a little over the face."""
    for state in ("Open", "Shut", "Squeeze", "Fierce", "Smile"):
        for i in (0, 1):
            s = EYES[i][3]; almond = curve(eye_at(i, UPPER), eye_at(i, LOWER), per=5)[:-1]; P = Panel(ring(EYES[i][0], 62, 62, 24), None, 9)
            if state in ("Open", "Fierce"):
                lid = eye_at(i, UPPER) if state == "Open" else eye_at(i, [(-31 + 7 * i, -10 + i), (-12, -7), (6, -2), (28, 6)]); shown = [almond]
                if state == "Fierce": shown = [almond, np.vstack([spline([(a, b, 0) for a, b in lid], per=5)[:, :2], np.array(eye_at(i, [(60, 6), (60, 44), (-60, 44), (-60, -10)]))])]
                c = np.array(eye_at(i, [(1.5, -1.5)])[0]); w = 1.0 if i == 0 else 0.9; P.paint([almond], WHITE, shown)
                for q, col in ((14.5, IRISDK), (11.2, IRIS), (5.6, IRISDK)): P.paint([ring(c, q * w, q, 28)], col, shown)
                P.paint([ring(c + (-4.5, -4.5), 3.2, 3.2, 10)], "#F6EEDD", shown); P.paint(stroke(eye_at(i, LOWER), [2, 3.5, 4, 3.5, 2]), SKINDK)
                L = np.array(lid); P.paint(stroke(np.vstack([L[:1] + (L[0] - L[1]) * (0.35 if i == 0 or state == "Open" else 0.05), L]), [2, 5, 8, 8.5, 8, 5, 3]), LASH)
            elif state == "Shut": P.paint(stroke(eye_at(i, [(-29, -1), (-15, 6), (0, 9), (14, 7.5), (27, 2)]), [3, 7, 8, 7, 3]), LASH)
            elif state == "Smile": P.paint(stroke(eye_at(i, [(-28, 6), (-15, -4), (0, -8), (14, -5), (27, 5)]), [3, 7.5, 8, 7.5, 3]), LASH)
            else: P.paint(stroke(eye_at(i, [(-22, -11), (0, -4), (20, 2)]), [3, 7, 6]), LASH); P.paint(stroke(eye_at(i, [(-22, 13), (0, 8), (20, 2)]), [3, 7, 6]), LASH)
            V, G, tone = P.mesh()
            Q, G, C = P.painted(V, G, tone); W = at(Q[:, 0], Q[:, 1], head_t(Q[:, 0], Q[:, 1]) + 3.6, 30); G = facing(Q, G, 1)
            k.add(f"eye{i}", (W, G.tolist()), C, share("head", 0.5), fuse=False, surface="cloth")
        k.build(name=f"eyes.{state}")


# ==== the robe =====================================================================================================================
def hem(P, L, w=36.0, wave=True, dots=False, flip=1):
    """A hem along the line L: red between two bands of gold, a light line that waves down the red."""
    L = spline([(x, y, 0) for x, y in L], per=8)[:, :2]; P.lines(L, ((w, GOLD), (w * 0.52, RED)))
    if wave:
        s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))]); n = max(1, round(s[-1] / 58)); t = np.linspace(s[-1] * 0.03, s[-1] * 0.97, int(n * 14)); Q = np.stack([np.interp(t, s, L[:, 0]), np.interp(t, s, L[:, 1])], 1); d = np.gradient(Q, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True)
        P.lines(Q + np.stack([-d[:, 1], d[:, 0]], 1) * (np.sin(t / s[-1] * n * 2 * math.pi) * w * 0.16 * flip)[:, None], ((5.5, GOLDHI),))


def scallops(P, L, n, w=7.5):
    """A line of small arcs, as the painter edges a cloth."""
    L = spline([(x, y, 0) for x, y in L], per=8)[:, :2]; s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))]); t = np.linspace(0, s[-1], n * 9 + 1); Q = np.stack([np.interp(t, s, L[:, 0]), np.interp(t, s, L[:, 1])], 1); d = np.gradient(Q, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True); o = np.stack([d[:, 1], -d[:, 0]], 1)
    P.lines(Q - o * (np.abs(np.sin(np.arange(len(t)) * math.pi / 9)) * 13)[:, None], ((w, GOLD),))


def round_t(l, r, high, power=2.4):
    """A height that swells between the edges l(b) and r(b)."""
    return lambda a, b: high * np.clip(1 - np.abs(np.clip((a - (l(b) + r(b)) / 2) / ((r(b) - l(b)) / 2), -1, 1)) ** power, 0, 1) ** 0.6


def add_robe(k):
    blue = mixed(BLUELO, BLUE, lambda Q: smoothstep(590, 700, Q[:, 1])); left = lambda b: np.interp(b, [560, 640, 740, 860], [418, 396, 376, 350]); right = lambda b: np.interp(b, [560, 640, 740, 860], [636, 652, 672, 696]); sw = round_t(left, right, 1.0)
    # the feet
    for i, (O, c, bone) in enumerate(((curve([(441, 820), (438, 868), (446, 902), (458, 919), (470, 912), (482, 888), (489, 858), (490, 820)], [(490, 820), (441, 820)]), (456, 0), "legL"), (curve([(577, 806), (576, 858), (580, 888), (587, 902), (598, 893), (610, 866), (619, 832), (621, 806)], [(621, 806), (577, 806)]), (592, 0), "legR"))):
        F = Panel(O, mixed(SKIN, SKINLO, lambda Q: smoothstep(870, 848, Q[:, 1])), 14); x, y = (461, 903) if i == 0 else (591, 889); F.paint(petal((x, y), (x + 2, y - 34), 13), MARKLO); m = O.mean(0)
        dome = lambda a, b, m=m: 9 * np.clip(1 - ((a - m[0]) / 26) ** 2, 0, 1) ** 0.5; solid(k, f"foot{i}", F, Panel(O, SKINLO, 16), lambda a, b, d=dome: -6 + d(a, b), lambda a, b, d=dome: -34 - d(a, b), NAVY, share(bone, 0.25), 0)
    # the bell of the robe: whole behind, with its hem and two folds; in front, the piece that shows between the two wraps
    O = curve([(418, 560), (396, 640), (376, 740), (349, 852)], [(349, 852), (400, 861), (470, 864), (545, 862), (620, 850), (694, 832)], [(694, 832), (672, 740), (652, 640), (636, 560)], [(636, 560), (418, 560)])
    F = Panel(O, BLUELO, 20); hem(F, [(470, 838), (520, 846), (560, 845), (600, 832), (640, 806)], 34, wave=False)
    folds = [((468, 640), (452, 740), (430, 850)), ((566, 640), (582, 740), (604, 848))]; run = lambda f, b: np.interp(b, [p[1] for p in f], [p[0] for p in f])
    B = Panel(O, mixed(BLUELO, BLUE, lambda Q: smoothstep(0.0, 0.75, 1 - np.abs((Q[:, 0] - (left(Q[:, 1]) + right(Q[:, 1])) / 2) / ((right(Q[:, 1]) - left(Q[:, 1])) / 2)) ** 1.6)), 15)
    for f in folds: B.paint(stroke([f[0], f[1], f[2]], [3, 11, 17]), BLUELO)
    hem(B, [(343, 837), (400, 845), (470, 848), (545, 846), (620, 834), (700, 814)], 34); scallops(B, [(364, 796), (420, 803), (480, 806), (545, 803), (610, 794), (682, 776)], 7)
    crease = lambda a, b: sum(np.exp(-((a - run(f, b)) / 13) ** 2) for f in folds) * smoothstep(640, 780, b) * 8
    solid(k, "robe", F, B, lambda a, b: 2 + 12 * sw(a, b), lambda a, b: -46 - (10 + 16 * smoothstep(600, 760, b)) * sw(a, b) + crease(a, b), NAVY, "body", 34)
    # the wrap from its right, then the one from its left laid over it
    O = curve([(560, 600), (636, 560)], [(636, 560), (652, 640), (672, 740), (694, 833)], [(694, 833), (664, 831), (630, 820), (596, 797), (560, 760)], [(560, 760), (548, 690), (560, 600)])
    F = Panel(O, mixed(BLUE, BLUEHI, lambda Q: smoothstep(-44, 0, Q[:, 0] - right(Q[:, 1])) * 0.8), 16); hem(F, [(552, 736), (590, 772), (628, 800), (662, 811), (704, 814)], 36, flip=-1); scallops(F, [(600, 730), (628, 760), (684, 782)], 2); solid(k, "wrap0", F, Panel(O, BLUELO, 40), lambda a, b: 14 + 12 * sw(a, b), lambda a, b: np.full(np.shape(a), -8.0), NAVY, "body", 34)
    O = curve([(418, 560), (396, 640), (377, 740), (350, 856)], [(350, 856), (400, 858), (446, 849), (490, 830), (536, 800), (580, 757), (612, 702), (630, 648), (636, 590)], [(636, 590), (418, 560)])
    F = Panel(O, blue, 16); hem(F, [(618, 585), (612, 640), (595, 694), (566, 742), (524, 784), (482, 812), (440, 830), (398, 839), (348, 838)], 37); scallops(F, [(583, 640), (566, 690), (530, 735), (484, 770), (434, 792), (376, 800)], 6)
    F.paint(stroke([(454, 612), (446, 648), (430, 690)], [3, 8, 2]), BLUELO)
    solid(k, "wrap1", F, Panel(O, BLUELO, 40), lambda a, b: 26 + 14 * sw(a, b), lambda a, b: np.full(np.shape(a), -4.0), NAVY, "body", 34)
    # the hands and the sleeves
    H0 = curve([(352, 650), (330, 672), (318, 700), (311, 722), (315, 738), (328, 741), (341, 728), (349, 712)], [(349, 712), (352, 726), (362, 728), (368, 712), (374, 690), (384, 668)], [(384, 668), (352, 650)]); H1 = curve([(700, 640), (714, 676), (727, 700), (725, 713), (711, 714), (698, 704)], [(698, 704), (694, 712), (684, 709), (677, 690), (662, 670)], [(662, 670), (700, 640)])
    S0 = curve([(424, 556), (396, 562), (362, 596), (326, 634)], [(326, 634), (346, 662), (374, 684), (407, 704)], [(407, 704), (430, 672), (446, 640), (458, 600)], [(458, 600), (424, 556)]); S1 = curve([(620, 556), (652, 562), (680, 592), (710, 624)], [(710, 624), (694, 652), (676, 674), (653, 694)], [(653, 694), (644, 650), (630, 604)], [(630, 604), (620, 556)])
    for i, (H, S, bone, hl, sc, m) in enumerate(((H0, S0, "armL", [(318, 616), (344, 640), (376, 664), (424, 690)], [(362, 594), (390, 624), (438, 654)], (322, 716)), (H1, S1, "armR", [(714, 604), (690, 634), (670, 657), (642, 678)], [(684, 586), (662, 616), (640, 638)], (711, 690)))):
        c = H.mean(0); d = lambda a, b, c=c: 7 * np.clip(1 - np.hypot((a - c[0]) / 40, (b - c[1]) / 46) ** 2, 0, 1) ** 0.5; F = Panel(H, mixed(SKIN, SKINLO, lambda Q, i=i: smoothstep(0, -26, (Q[:, 1] - (690 if i == 0 else 678)))), 13); s = -1 if i == 0 else 1
        F.paint(petal((m[0], m[1] + 13), (m[0] - s * 7, m[1] - 18), 12), MARKLO)
        solid(k, f"hand{i}", F, Panel(H, SKINLO, 15), lambda a, b, d=d: 6 + d(a, b), lambda a, b, d=d: -24 - d(a, b), (NAVY, SKINDK)[i], share(bone, 0.6), 26); c = S.mean(0)
        d = lambda a, b, c=c: 13 * np.clip(1 - np.hypot((a - c[0]) / 74, (b - c[1]) / 84) ** 2, 0, 1) ** 0.5; F, B = Panel(S, BLUE, 15), Panel(S, BLUE, 15)
        for P in (F, B): hem(P, hl, 33, flip=s); scallops(P, sc if i == 0 else sc[::-1], 2, 7)
        solid(k, f"sleeve{i}", F, B, lambda a, b, d=d: 26 + d(a, b), lambda a, b, d=d: -42 - d(a, b), (NAVY, BLUELO)[i], share(bone, 0.6), 30)
    # the collar, whose point lies on the breast, and its star; the same point behind
    E = [(384, 556), (416, 578), (450, 594), (494, 600)], [(494, 600), (505, 628), (526, 646), (546, 653), (557, 667)], [(557, 667), (572, 650), (592, 639), (606, 622), (612, 598)], [(612, 598), (640, 584), (656, 566), (664, 550)]; low = curve(*E)
    O = np.vstack([curve([(446, 492), (430, 524), (398, 542), (384, 556)])[:-1], low[:-1], curve([(664, 550), (640, 534), (622, 520), (612, 494)])]); tip = lambda a, b: smoothstep(490, 640, b)
    def collar(star_):
        P = Panel(O, BLUE, 13); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(low, axis=0), axis=1))]); t = np.linspace(0, s[-1], 90); Q = np.stack([np.interp(t, s, low[:, 0]), np.interp(t, s, low[:, 1])], 1); clip = [turned(O)]
        for w, col in ((58, GOLD), (44, RED), (15, GOLD)): P.paint(stroke(Q, w, raw=True), col, clip)
        P.paint(stroke([(438, 494), (462, 521), (500, 535), (540, 538), (582, 533), (608, 516), (622, 492)], 21), GOLD, clip)
        if star_: P.paint(star((552, 588), 31, 9.5, squash=0.93), GOLDHI); P.paint(star((552, 588), 17, 9, turn=45), GOLDHI)
        for S in () if not star_ else ([(443, 552), (437, 541), (447, 532), (462, 536), (474, 549), (492, 555), (512, 551)], [(600, 556), (612, 546), (626, 541), (641, 546)]): P.paint(stroke(S, [5, 7, 7, 7, 5]), GOLD, clip)
        return P
    f = lambda a, b: 38 + 14 * tip(a, b) + 8 * smoothstep(60, 110, np.abs(a - 526)) * smoothstep(520, 550, b); solid(k, "collar", collar(True), collar(False), f, lambda a, b: -64 - 22 * tip(a, b), NAVY, "body", 44)


def frescuta(src, out):
    k = Kit(src, coat="cloth"); add_disc(k); add_head(k); add_robe(k)
    k.build(); lay_eyes(k); k.export(out)


if __name__ == "__main__":
    frescuta(*args())
