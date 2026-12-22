# Frescanta, the painted wall's spirit (Carpathia No. 10187), sculpted from nothing on the skeleton and clips of the game's
# own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/frescanta.py -- <the export's Frescanta.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10187-Frescanta.jpg) and its brief (CP-dex-4, "187. Frescanta: the
# painted wall's spirit"): a saint who has come off the wall of an old painted monastery with a hand's breadth of the wall
# still on its back. A hooded head with a calm painted face before a great gilded disc worked in rings and roundels; a robe
# of the deep blue of the frescoes, on which small saints, clouds and stars go by; two long sleeves that hang open before it,
# hemmed in red and gold and empty within. Below, the plaster breaks off and its pieces hang in the air.
#
# The made things' frame is here; felinaroi, orologiu, cobzar and sperietoare take it through sibling("frescanta"): Face (a
# surface given by a function, on which patches, lines and bands are laid in its own measures), pipe (a hollow shape through
# rings: a sleeve, a collar, a pot), grid (a sheet of points with its colours), and valvoara's and ursivia's frames.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, loop, srgb, smoothstep, unit, spline, outward, sibling, args

v_ = sibling("valvoara")
u_, m, ramp, mix, flat = v_.u_, v_.m, v_.ramp, v_.mix, v_.flat
TOWARD, RIGHT, UP, Place, Drape, around = v_.TOWARD, v_.RIGHT, v_.UP, v_.Place, v_.Drape, u_.around


# ==== the made things' frame =======================================================================================================
def noise(seed, *scales):
    """A quiet unevenness over two measures, about -1 to 1."""
    r = np.random.RandomState(seed); W = [(1 / s, r.uniform(0, 6.28, 6), r.uniform(0.6, 1.4, 6)) for s in scales]
    def f(a, b):
        t = 0
        for i, (w, p, g) in enumerate(W):
            t = t + (np.sin(a * w * g[0] + p[0] + 1.3 * np.sin(b * w * g[1] + p[1])) + np.sin(b * w * g[2] + p[2] + 1.3 * np.sin(a * w * g[3] + p[3]))) / 2 / (i + 1)
        return t / sum(1 / (i + 1) for i in range(len(W)))
    return f


def grid(k, name, P, C, bone, share=None, surface=None, out=None, closed=False):
    """A sheet of points (n x m x 3) with a colour each, turned to face away from the place out."""
    n, v = P.shape[:2]; ix = np.arange(n * v).reshape(n, v); ix = np.vstack([ix, ix[:1]]) if closed else ix
    F = np.stack([ix[:-1, :-1], ix[1:, :-1], ix[1:, 1:], ix[:-1, 1:]], -1).reshape(-1, 4); V = P.reshape(-1, 3)
    if out is not None:
        a, b, c = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]
        if (np.cross(b - a, c - a) * (a - np.asarray(out, float))).sum() < 0:
            F = F[:, ::-1]
    m.tint(k, name, (V, F.tolist()), np.asarray(C, float).reshape(-1, 3), bone, share=share, surface=surface)


def pipe(k, name, R, tone, bone, share=None, within=None, deep=0.8, wall=0.1, thick=None, surface="cloth", steps=8, inner=None):
    """A hollow shape through rings R (n x m x 3: along it, round it), open at its last ring: its outside in tone(i, j) (rows
    of colours, n x m x 3), a rim, and its inside, wall of its breadth smaller (or thick away from it), down to deep of its length in within's colour, shut
    there; its first ring is shut too."""
    R = np.asarray(R, float); n, q = R.shape[:2]; C = np.asarray(tone, float); mid = R.mean(1, keepdims=True); X, K = [mid[0]], [C[0].mean(0, keepdims=True)]; X.append(R.reshape(-1, 3)); K.append(C.reshape(-1, 3))
    def small(i):
        d = mid[i] - R[i]; L = np.linalg.norm(d, axis=1, keepdims=True); return R[i] + d * (wall if thick is None else np.minimum(thick / np.maximum(L, 1e-9), 0.8))
    rows = [n - 1] + list(np.unique(np.linspace((1 - deep) * (n - 1), n - 1.6, steps).astype(int))[::-1]); w = srgb(within) if isinstance(within, str) else within
    for s, i in enumerate(rows):
        X.append(small(i)); K.append(np.tile(w * (inner or 1.0) ** s if s else C[-1].mean(0) * 0.9, (q, 1)) if np.ndim(w) == 1 else w)
    X.append(mid[rows[-1]]); K.append(K[-1][:1]); V, K = np.vstack(X), np.vstack(K); a = 1; F = [[0, a + (j + 1) % q, a + j] for j in range(q)]; rings = [a + i * q for i in range(n + len(rows))]
    F += [[r0 + j, r0 + (j + 1) % q, r1 + (j + 1) % q, r1 + j] for r0, r1 in zip(rings, rings[1:]) for j in range(q)]; e = len(V) - 1; F += [[rings[-1] + j, rings[-1] + (j + 1) % q, e] for j in range(q)]
    m.tint(k, name, outward((V, F)), K, bone, share=share, surface=surface)


class Face:
    """A surface to lay things on: at(a, b) gives its places for two arrays of its own measures; outside is any place on the
    side it is seen from, or a function of a place. Patches and lines lie lift (in the model's units) over it."""

    def __init__(self, k, at, middle, bone="body", share=None, step=1.0, lift=0.0016, tag="", flip=1):
        self.k, self.at, self.middle, self.bone, self.share, self.step, self.lift, self.tag, self.flip = k, at, np.asarray(middle, float), bone, share, step, lift, tag, flip

    def put(self, Q, lift=None):
        Q = np.asarray(Q, float); a, b = Q[..., 0], Q[..., 1]; e = self.step; P = self.at(a, b)
        n = np.cross(self.at(a + e, b) - self.at(a - e, b), self.at(a, b + e) - self.at(a, b - e)); n /= np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-12)
        s = np.where(((P - self.middle) * n).sum(-1, keepdims=True) * self.flip < 0, -1.0, 1.0); return P + n * s * (self.lift if lift is None else lift), n * s

    def patch(self, name, outline, colour, lift=None, centre=None, rings=4, n=None, smooth=False, surface="cloth"):
        """A patch by its outline (star-shaped about centre). colour: one, or a function of the points' measures."""
        o = np.asarray(outline, float)
        if smooth:
            o = spline([(a, b, 0) for a, b in o], per=5, closed=True)[:, :2]
        if n:
            q = np.vstack([o, o[:1]]); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]); t = np.linspace(0, s[-1], n, endpoint=False); o = np.stack([np.interp(t, s, q[:, 0]), np.interp(t, s, q[:, 1])], 1)
        c = o.mean(0) if centre is None else np.asarray(centre, float); L = len(o); Q = np.vstack([c[None]] + [c + (o - c) * r for r in np.linspace(0, 1, rings + 1)[1:]]); P, N = self.put(Q, lift)
        F = [[0, 1 + j, 1 + (j + 1) % L] for j in range(L)] + [[1 + r * L + j, 1 + (r + 1) * L + j, 1 + (r + 1) * L + (j + 1) % L, 1 + r * L + (j + 1) % L] for r in range(rings - 1) for j in range(L)]
        g = sum(float(np.cross(P[f[1]] - P[f[0]], P[f[2]] - P[f[0]]) @ N[f[0]]) for f in F); F = [f[::-1] for f in F] if g < 0 else F
        m.tint(self.k, self.tag + name, (P, F), colour(Q) if callable(colour) else flat(colour, len(P)), self.bone, share=self.share, surface=surface)

    def disc(self, name, c, r, colour, lift=None, n=18, rings=2, squash=1.0, **kw):
        self.patch(name, [(c[0] + math.cos(t) * r, c[1] + math.sin(t) * r * squash) for t in np.linspace(0, 2 * math.pi, n, endpoint=False)], colour, lift, centre=c, rings=rings, **kw)

    def line(self, name, pts, r, colour, lift=None, per=5, closed=False, seg=6, surface="metal", raw=False, ends=0.5):
        """A round line, r thick (in the model's units), along points of its measures."""
        Q = np.asarray(pts, float) if raw else spline([(a, b, 0) for a, b in pts], per=per, closed=closed)[:, :2]; P = self.put(Q, 0.0002 if lift is None else lift)[0]
        if closed:
            V, F = loop(P, r, seg=seg, per=1); m.tint(self.k, self.tag + name, (V, F), flat(colour, len(V)), self.bone, share=self.share, surface=surface)
        else:
            u_.cord_of(self.k, self.tag + name, P, r, colour, self.bone, share=self.share, surface=surface, seg=seg, ends=ends)

    def band(self, name, pts, half, colour, lift=None, per=6, surface="cloth", raw=False, across=3, closed=False):
        """A flat band along points of its measures, half its breadth to each side (a number, or one at each point)."""
        Q = np.asarray(pts, float) if raw else spline([(a, b, 0) for a, b in pts], per=per, closed=closed)[:, :2]
        d = np.roll(Q, -1, 0) - np.roll(Q, 1, 0) if closed else np.gradient(Q, axis=0); d /= np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-9); o = np.stack([-d[:, 1], d[:, 0]], 1); h = np.interp(np.linspace(0, 1, len(Q)), np.linspace(0, 1, len(np.atleast_1d(half))), np.atleast_1d(half)); t = np.linspace(-1, 1, across)
        G = Q[:, None] + o[:, None] * (h[:, None] * t[None])[..., None]; P, N = self.put(G, lift); c = colour(G.reshape(-1, 2)) if callable(colour) else flat(colour, len(Q) * across)
        n, v = P.shape[:2]; ix = np.arange(n * v).reshape(n, v); ix = np.vstack([ix, ix[:1]]) if closed else ix; F = np.stack([ix[:-1, :-1], ix[1:, :-1], ix[1:, 1:], ix[:-1, 1:]], -1).reshape(-1, 4); V = P.reshape(-1, 3); W = N.reshape(-1, 3)
        if (np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]) * W[F[:, 0]]).sum() < 0:
            F = F[:, ::-1]
        m.tint(self.k, self.tag + name, (V, F.tolist()), c, self.bone, share=self.share, surface=surface)

    def star(self, name, c, r, colour, points=4, thin=0.34, turn=0.0, long_=1.0, lift=None):
        o = [(c[0] + math.sin(t) * q, c[1] - math.cos(t) * q * long_) for i, t in enumerate(np.linspace(0, 2 * math.pi, points * 2, endpoint=False) + turn) for q in (r if i % 2 == 0 else r * thin,)]
        self.patch(name, o, colour, lift, centre=c, rings=2, surface="metal")

    def scroll(self, name, c, r0, r1, turns, turn, r, colour, hand=1, tail=(), **kw):
        """A curl drawn on it: from r0 round c out to r1, and on through tail."""
        t = np.linspace(0, 1, max(8, int(turns * 12))); a = math.radians(turn) + hand * 2 * math.pi * turns * t; q = r0 + (r1 - r0) * t
        P = [(c[0] + math.cos(x) * s, c[1] + math.sin(x) * s) for x, s in zip(a, q)] + list(tail); self.line(name, P, r, colour, per=2, **kw)


# ==== Frescanta ====================================================================================================================
BLUE, BLUELT, BLUEDK, BLUEIN = "#325A94", "#4872AA", "#213860", "#1C2F52"
RED, REDDK, GOLD, GOLDLT, GOLDDK, GILT = "#A9532E", "#7C3A22", "#CFA052", "#EDCB7F", "#84592A", "#DDB060"
PLAS, PLASLT, PLASDK, CLOUD, CLOUDSH = "#9C876A", "#BBA688", "#6C5B47", "#D9CAB2", "#A3917A"
SKIN, SKINSH, MARK, INK, LIP, SLATE, BROWC = "#E6D2B2", "#C2AB8C", "#B25F3C", "#3A2E2C", "#A8573F", "#4C6076", "#8E7A62"
AT = Place(540, 1000, 0.00122, 0.148)
U = AT.U


def world(x, y, py):
    """A place by the robe's own measures, in the picture's pixels: across it, out before it, and the picture's height."""
    x, y, py = (np.asarray(q, float) for q in (x, y, py)); x, y, py = np.broadcast_arrays(x, y, py); return np.stack([x * U, -y * U, (1000 - py) * U + 0.148], -1)


WIDE = around([(286, 60), (296, 70), (312, 98), (336, 121), (372, 129), (450, 131), (600, 136), (840, 139), (950, 137)])
FORE = around([(286, 57), (296, 60), (320, 66), (345, 73), (450, 80), (700, 88), (950, 92)])
BACK = 46.0
jagged = lambda L: lambda x: np.interp(x, *np.array(L, float).T)
HEM = jagged([(-139, 826), (-124, 838), (-118, 862), (-98, 874), (-92, 860), (-74, 866), (-66, 900), (-50, 924), (-30, 918), (-22, 890), (-8, 884), (2, 896), (22, 898), (34, 926), (52, 944), (70, 934), (76, 904), (92, 898), (100, 868), (118, 862), (126, 836), (139, 800)])
HEMB = jagged([(-141, 806), (-120, 830), (-112, 862), (-90, 872), (-80, 852), (-62, 866), (-54, 904), (-30, 910), (-20, 934), (4, 938), (16, 902), (36, 896), (48, 912), (66, 906), (74, 860), (96, 852), (106, 818), (128, 812), (141, 778)])


def folds(x, py):
    """The robe hangs in broad shallow folds from the breast down."""
    x = np.asarray(x, float); q = x + 9 * np.sin(np.asarray(py) / 150 + 0.7); return (np.abs(np.sin(q * math.pi / 58)) ** 0.8 - 0.62) * 13 * smoothstep(380, 640, py) * smoothstep(139, 112, np.abs(x))


def robe(x, py):
    w, f = WIDE(py), FORE(py); s = np.clip(np.asarray(x, float) / w, -1, 1); return world(x, f * (1 - np.abs(s) ** 2.3) ** 0.62 + folds(x, py), py)


def add_robe(k):
    hue, wear, rough = noise(5, 60, 21), noise(8, 13, 6), noise(9, 34, 12); a = np.sin(np.linspace(-math.pi / 2, math.pi / 2, 100)); a = np.sign(a) * np.abs(a) ** 0.92; q = np.linspace(0, 1, 124); A, Q = np.meshgrid(a, q, indexing="ij")
    Y = 286 + (HEM(A * 137) - 286) * Q; X = A * WIDE(Y); P = robe(X, Y); h = folds(X, Y); C = mix(flat(BLUE, X.size), BLUEDK, (smoothstep(-1, -7.5, h).ravel() * 0.75)); C = mix(C, BLUELT, (smoothstep(1.5, 4.5, h) * 0.45 + smoothstep(0.1, 1.0, hue(X, Y)) * 0.35).ravel()); C = mix(C, BLUEDK, smoothstep(0.1, 1.0, -hue(X, Y)).ravel() * 0.35)
    left = HEM(X) - Y; worn = smoothstep(14, -10, left - 20 - 26 * wear(X, Y) - 14 * rough(X, Y)); C = mix(C, PLASLT, worn.ravel()); C = mix(C, PLASDK, (worn * smoothstep(9, 0, left)).ravel() * 0.6)
    grid(k, "robe", P, C, "body", surface="cloth", out=world(0, -60, 640))
    e, d = robe(a * 60, 286.0), np.linspace(0, 1, 6); G = e[:, None] * (1 - d[None, :, None]) + world(a * 74, -BACK, 300.0)[:, None] * d[None, :, None]; grid(k, "nape", G, mix(flat(BLUEDK, 600), PLASLT, np.tile(smoothstep(0.3, 0.6, d), 100)), "body", surface="cloth", out=world(0, 0, 700))
    # the wall it brought along: its two edges, its rough back, and the break below
    chip = lambda s: 7 * np.round(1.6 * rough(np.asarray(s) * 1.7, 40.0)) / 1.6
    for s in (1, -1):
        g = np.linspace(0, 1, 90); y = 306 + (np.minimum(HEM(137.0 * s), HEMB(139.0 * s)) - 306) * g; w = WIDE(y); d = np.linspace(0, 1, 5); Y, D = np.meshgrid(y, d, indexing="ij"); W = w[:, None] + 3 + (5 + chip(y + 300 * s))[:, None] * smoothstep(0, 0.4, D); G = -2 - D * (BACK - 2); C = mix(flat(PLASLT, Y.size), PLASDK, (0.25 + 0.45 * rough(Y * 1.3, D * 60) + 0.35 * (D > 0.85)).ravel())
        grid(k, f"edge{s}", world(W * s, G, Y), C, "body", surface="shell", out=world(0, -20, 640))
        grid(k, f"lip{s}", world(np.stack([w - 1, w + 3], 1) * s, np.stack([w * 0 + 1, w * 0 - 2], 1), np.stack([y, y], 1)), flat(PLASDK, 180), "body", surface="shell", out=world(0, -20, 640))
    a = np.linspace(-1, 1, 46); q = np.linspace(0, 1, 74); A, Q = np.meshgrid(a, q, indexing="ij"); Y = 306 + (HEMB(A * 139) - 306) * Q; W = WIDE(Y) + 8 + np.stack([np.where(a_ > 0, chip(y_ + 300), chip(y_ - 300)) for a_, y_ in zip(a, Y)])
    lump = rough(A * 137, Y); lost = smoothstep(0.32, 0.4, noise(12, 46, 17)(A * 137, Y)); C = mix(flat(PLAS, Y.size), PLASLT, smoothstep(0, 0.9, lump).ravel() * 0.8); C = mix(C, PLASDK, smoothstep(0, -0.9, lump).ravel() * 0.6); C = mix(C, PLASDK, smoothstep(0.25, 1.0, noise(13, 9, 5)(A * 137, Y)).ravel() * 0.35)
    grid(k, "wall", world(A * W, -BACK - 3 * lump, Y), C, "body", surface="shell", out=world(0, 60, 640))
    B = Face(k, lambda a, b: world(a, -BACK - 5.0, b), world(0, 60, 640), step=2.0, tag="b", lift=0.0)                       # where the coat has gone the brick shows, in its courses
    for i, (x, y, w, h) in enumerate(((58, 420, 56, 46), (-52, 640, 64, 62), (64, 806, 40, 34))):
        r = np.random.RandomState(30 + i); T = np.linspace(0, 2 * math.pi, 15, endpoint=False); R = r.uniform(0.72, 1.08, 15); O = np.stack([x + np.cos(T) * w * R, y + np.sin(T) * h * R], 1); B.patch(f"hole{i}", O, PLASDK, lift=0.0002, centre=(x, y), rings=1, surface="shell"); f = lambda a, b: np.interp(np.arctan2((b - y) / h, (a - x) / w) % (2 * math.pi), np.append(T, 2 * math.pi), np.append(R, R[0])) - np.hypot((a - x) / w, (b - y) / h)
        for j in range(-3, 4):
            for c in range(-3, 4):
                a0 = x + c * 34 + (17 if j % 2 else 0); Q = [(a, y + j * 19 + b) for a in np.linspace(a0 - 15, a0 + 15, 7) for b in np.linspace(-7.5, 7.5, 5)]; Q = [q for q in Q if f(*q) > 0.09]
                if len(Q) > 7:
                    k.add(f"brick{i}{j}{c}", hull([world(a, -BACK - g, b) for a, b in Q for g in (4, 8)], merge=0), ("#9A5B3F", "#8A4E36", "#A8694A")[(j * 3 + c) % 3], "body", fuse=False, surface="shell")
    for i, L in enumerate(([(-100, 330), (-70, 400), (-86, 450), (-50, 520), (-60, 570)], [(120, 520), (90, 570), (100, 630), (60, 700), (70, 760)], [(10, 330), (20, 372)])):
        B.line(f"crack{i}", L, 2.2 * U, "#4A3D30", per=2, surface="shell")
    x = np.linspace(-1, 1, 60); d = np.linspace(0, 1, 6); X, D = np.meshgrid(x, d, indexing="ij"); f, b = robe(x * 137, HEM(x * 137)), world(x * (WIDE(900) + 8), -BACK, HEMB(x * 139)); G = f[:, None] * (1 - D[..., None]) + b[:, None] * D[..., None]; G[..., 2] += (np.sin(D * math.pi) ** 0.6 * (24 + 12 * rough(X * 160, D * 90))) * U
    grid(k, "break", G, mix(flat(PLAS, X.size), PLASDK, 0.55 + 0.4 * rough(X * 200, D * 120).ravel()), "body", surface="shell", out=world(0, 10, 400))

    # its own cracks: dark, a pale lip on one side
    S = Face(k, robe, world(0, -200, 640), step=1.0)
    for i, L in enumerate(([(-88, 360), (-80, 392), (-92, 420), (-78, 462), (-86, 500)], [(-126, 640), (-104, 668), (-84, 676), (-70, 700), (-44, 716)], [(-6, 640), (-14, 672), (-4, 700), (-24, 740), (-20, 790), (-34, 830)], [(60, 380), (72, 420), (58, 450), (70, 500)], [(118, 560), (96, 600), (104, 640), (80, 690)], [(40, 820), (52, 780), (44, 750)])):
        S.line(f"crack{i}", L, 1.9 * U, "#1A2B49", per=2, surface="cloth"); S.line(f"cracklip{i}", [(a + 2.8, b + 0.8) for a, b in L], 1.1 * U, "#8FAECB", per=2, surface="cloth")
    paint(S)


def cloud(S, name, c, w, h, seed=0, lift=0.0018):
    """A painted cloud: three heaps over a flat foot, and a curl in each of two."""
    x, y = c; o = [(-1.0, 0.36), (-0.86, -0.1), (-0.62, -0.2), (-0.5, -0.68), (-0.1, -0.98), (0.2, -0.68), (0.32, -0.42), (0.62, -0.5), (0.84, -0.12), (1.0, 0.2), (0.7, 0.5), (0.2, 0.42), (-0.3, 0.56), (-0.72, 0.52)]; o = [(a if seed % 2 else -a, b) for a, b in o]
    S.patch(name + "edge", [(x + a * (w + 3), y + b * (h + 3)) for a, b in o], REDDK, lift * 0.75, centre=c, smooth=True, n=40); S.patch(name, [(x + a * w, y + b * h) for a, b in o], lambda Q: mix(flat(CLOUD, len(Q)), CLOUDSH, smoothstep(-0.2, 0.7, (Q[:, 1] - y) / h) * 0.7), lift, centre=c, smooth=True, n=40)
    f = 1 if seed % 2 else -1; S.scroll(name + "curl", (x - 0.12 * w * f, y - 0.3 * h), 2.0, h * 0.42, 1.2, 90, 1.5 * U, REDDK, hand=f, lift=lift, surface="cloth"); S.scroll(name + "curl2", (x + 0.52 * w * f, y), 2.0, h * 0.3, 1.1, 0, 1.4 * U, REDDK, hand=-f, lift=lift, surface="cloth")


def saint(S, name, c, h, robe_, gown, f=1, pray=True):
    """A little painted saint, h tall: a gold round behind the head, a mantle, a gown, hands together."""
    x, y = c; g = lambda L: [(x + a * h * f, y + b * h) for a, b in L]; q = 0.0016
    S.disc(name + "halo", g([(0.03, -0.38)])[0], 0.17 * h, GOLDLT, q, n=22, surface="metal"); S.disc(name + "halo_", g([(0.03, -0.38)])[0], 0.125 * h, GOLD, q * 1.25, n=18, surface="metal")
    S.patch(name + "mantle", g([(0.02, -0.5), (0.12, -0.44), (0.15, -0.3), (0.2, -0.16), (0.24, 0.1), (0.25, 0.42), (0.1, 0.5), (-0.14, 0.5), (-0.17, 0.2), (-0.16, -0.06), (-0.1, -0.24), (-0.09, -0.42)]), robe_, q * 1.5, smooth=True, n=36, centre=g([(0.03, 0.02)])[0])
    S.patch(name + "gown", g([(-0.05, -0.08), (0.05, 0.02), (0.07, 0.48), (-0.1, 0.49), (-0.12, 0.2)]), gown, q * 1.9, n=20); S.disc(name + "head", g([(-0.015, -0.36)])[0], 0.075 * h, SKIN, q * 1.9, n=14, squash=1.25)
    if pray:
        S.patch(name + "hands", g([(-0.12, -0.12), (-0.27, -0.17), (-0.25, -0.06), (-0.1, 0.0)]), SKIN, q * 2.1, n=12)


def paint(S):
    """What goes by on the robe."""
    for s in (1, -1):
        S.band(f"border{s}", [((WIDE(y) - 7) * s, y) for y in np.linspace(352, HEM(130.0 * s) - 34, 24)], 4.5, GOLD, 0.0012, per=1, surface="metal")
    # the yoke: a gold band at the neck, a red one between two of gold that comes to a point on the breast
    S.band("neckgold", [(x, 294 + 5 * (1 - (x / 62) ** 2)) for x in np.linspace(-57, 57, 30)], 6.5, GILT, 0.0022, per=1, surface="metal")
    Y = [(-121, 338), (-100, 358), (-72, 378), (-50, 384), (-45, 402), (-24, 424), (0, 447), (24, 424), (45, 402), (50, 384), (72, 378), (100, 358), (121, 338)]
    S.band("yokegold", Y, 13.5, GOLD, 0.0018, per=4, surface="metal"); S.band("yokered", Y, 8.2, RED, 0.0026, per=4)
    S.star("breaststar", (0, 392), 24, GILT, points=4, thin=0.3, long_=1.3, lift=0.0022); S.star("breaststar_", (0, 392), 14, GOLDLT, points=4, thin=0.42, turn=math.pi / 4, lift=0.0026)
    for s in (1, -1):
        S.scroll(f"yokescroll{s}", (44 * s, 362), 3, 13, 1.35, 90, 2.0 * U, GILT, hand=s, tail=[(62 * s, 350), (78 * s, 338)]); S.scroll(f"yokescroll_{s}", (84 * s, 344), 2, 8, 1.2, 60, 1.8 * U, GILT, hand=-s)
    cloud(S, "cloudup", (-36, 556), 58, 26, 1); saint(S, "high", (-22, 500), 98, RED, GOLD, f=1); cloud(S, "cloudlow", (-84, 612), 44, 20, 0)
    saint(S, "low", (-70, 726), 138, RED, GOLDLT, f=-1); cloud(S, "cloudfoot", (-84, 822), 50, 40, 1); cloud(S, "cloudfoot_", (92, 800), 46, 42, 0); cloud(S, "cloudmid", (30, 872), 34, 22, 1); cloud(S, "cloudright", (74, 520), 46, 22, 0); saint(S, "right", (74, 462), 84, "#6E7E52", RED, f=1)
    S.line("arch", [(-118, 720), (-116, 660), (-98, 640), (-70, 634), (-40, 640), (-24, 662)], 1.8 * U, GILT, per=4)
    S.disc("moon", (70, 640), 21, GILT, 0.0018, n=26, surface="metal"); S.disc("moon_", (77, 634), 17, BLUE, 0.0024, n=22)
    for i, (x, y, r) in enumerate(((30, 600, 10), (100, 590, 8), (20, 700, 11), (60, 706, 8), (108, 690, 9), (-104, 470, 8), (-104, 540, 9), (36, 760, 9), (-12, 838, 10), (106, 440, 8))):
        S.star(f"star{i}", (x, y), r, GILT, points=4, thin=0.36, turn=0.2 * (i % 3))


def add_sleeve(k, s):
    """A long sleeve held out before it, empty: from the shoulder to an open cuff as tall as a door."""
    bone = "armR" if s > 0 else "armL"; h = unit(0.12 * (s < 0) * -1, -1, 0); p = np.cross(h, UP) * -s; L = 212 if s > 0 else 196; g = np.concatenate([np.linspace(-0.2, 0.52, 20), np.linspace(0.55, 1, 24)]); th = np.linspace(0, 2 * math.pi, 76, endpoint=False)
    top = around([(-0.2, 352), (0, 350), (0.18, 372), (0.42, 420), (0.7, 454), (1, 470 if s > 0 else 484)])(g); low = around([(-0.2, 430), (0, 476), (0.16, 580), (0.36, 676), (0.65, 762), (0.86, 800), (1, 812 if s > 0 else 818)])(g); w = around([(-0.2, 34), (0, 47), (0.25, 49), (0.6, 41), (1, 34)])(g); A = world(112 * s, 4, 0) * (1, 1, 0)
    crease = noise(20 + s, 1.0)
    def at(a, t):
        """a: how far along it, 0 to 1; t: round it in turns from its top, the outer side first."""
        a, t = np.asarray(a, float), np.asarray(t, float); T, B, W = (np.interp(a, g, q) for q in (top, low, w)); c = np.cos(2 * math.pi * t); q = (1 - c) / 2; o = np.sin(2 * math.pi * t); f = np.sin(a * 21 + 4.5 * q + s) * smoothstep(0.6, 0.35, a) * smoothstep(0.03, 0.2, q) * 5 + np.sin(a * 5 + q * 13) * 2.2 * smoothstep(0.2, 0.5, q) * smoothstep(0.95, 0.6, a)
        W = W * np.sign(o) * np.abs(o) ** 0.8 * (1 - 0.42 * q ** 1.7) + np.sign(o) * f * np.abs(o) ** 0.5; return A + h * ((a * L - 44 * q ** 1.4 * a) * U)[..., None] + p * (W * U)[..., None] * 1 + UP * ((1000 - (T + (B - T) * q)) * U + 0.148)[..., None]
    G, H = np.meshgrid(g, th / (2 * math.pi), indexing="ij"); R = at(G, H); q = (1 - np.cos(2 * math.pi * H)) / 2; f = np.sin(G * 21 + 4.5 * q + s) * smoothstep(0.6, 0.35, G); hue = noise(31 + s, 0.16, 0.06)(G, q)
    C = mix(flat(BLUE, G.size), BLUEDK, (np.clip(-f, 0, 1) * 0.6 + smoothstep(0.2, 1, -hue) * 0.4).ravel()); C = mix(C, BLUELT, (np.clip(f, 0, 1) * 0.35 + smoothstep(0.1, 1, hue) * 0.4).ravel())
    e = G.ravel(); C[e > 0.585] = srgb(GOLD); C[e > 0.625] = srgb(RED); C[e > 0.9] = srgb(GOLD); C = C.reshape(*G.shape, 3); hold = lambda P: {bone: np.full(len(P), 0.46), "body": np.full(len(P), 0.54)}
    pipe(k, f"sleeve{s}", R, C, bone, share=hold, within=BLUEIN, deep=0.72, thick=9 * U, inner=0.93, steps=9); V = k.parts[-1]["V"]
    S = Face(k, at, A - h * 60 * U + UP * (0.148 + 370 * U), bone, hold, step=0.004, tag=f"s{s}"); mid = lambda a: A + h * a
    S.middle = R.reshape(-1, 3).mean(0)
    # the hem's waving gold line with a dot in each bend, its edge, the scallops above it
    for o in (1, -1):
        t = np.linspace(0.05, 0.47, 90); S.line(f"wave{o}", [(0.76 + 0.062 * math.sin(x * 2 * math.pi * 11), x * o) for x in t], 3.0 * U, GILT, lift=0.0014, raw=True)
        for i in range(10):
            for x, a in ((i + 0.25) / 11, 0.7), ((i + 0.75) / 11, 0.82):
                if 0.06 < x < 0.46:
                    S.patch(f"dot{o}{i}{a}", [(a + 0.022 * math.cos(q), x * o + 0.0065 * math.sin(q)) for q in np.linspace(0, 2 * math.pi, 9, endpoint=False)], GILT, centre=(a, x * o), rings=1, surface="metal")
        c = np.linspace(0.06, 0.45, 100); S.line(f"scallop{o}", [(0.545 - 0.028 * abs(math.sin(x * math.pi * 34)), x * o) for x in c], 1.7 * U, GILT, raw=True)
    S.line("rim", [(0.995, t) for t in np.linspace(0, 1, 60, endpoint=False)], 4.2 * U, GILT, closed=True, per=1, raw=True)

    for i, (a, t, r) in enumerate(((0.3, 0.29, 0.055), (0.44, 0.24, 0.05), (0.36, 0.38, 0.05), (0.16, 0.24, 0.045), (0.47, 0.35, 0.04))):
        for o_ in (1, -1):
            S.patch(f"star{i}{o_}", [(a + math.sin(x) * r * (1 if j % 2 == 0 else 0.36), (t + math.cos(x) * r * 0.33 * (1 if j % 2 == 0 else 0.36)) * o_) for j, x in enumerate(np.linspace(0, 2 * math.pi, 8, endpoint=False))], GILT, centre=(a, t * o_), rings=2, surface="metal")


FACEOVAL = [(0.0, 0.53), (0.2, 0.49), (0.35, 0.33), (0.41, 0.08), (0.39, -0.14), (0.325, -0.35), (0.2, -0.51), (0.0, -0.585)]


def add_head(k):
    H = m.Head(AT(520, 213, 8), 3, 2, 128 * U); v_.visage(k, H, SKIN, nose=1.05)
    k.add("hood", H.put(ell((0, 0.1, 0.05), (0.56, 0.52, 0.63), deform=lambda V: V * (1 + 0.06 * smoothstep(0.2, 1.0, V[:, 2:3]) * (0, 1, 1)))), BLUE, "head", surface="cloth")
    k.add("throat", m.loft([(AT(524, y, t), w * U, d * U, d * U) for y, t, w, d in ((236, 4, 62, 60), (262, 6, 55, 54), (284, 8, 53, 52), (306, 6, 52, 50))], TOWARD, per=5, seg=30, side=RIGHT), BLUE, "head", surface="cloth")
    return H


def oval(q):
    """How far a place of the level head lies within the face's opening: 0 on its edge, less inside."""
    z = np.array([p[1] for p in FACEOVAL][::-1]); x = np.array([p[0] for p in FACEOVAL][::-1]); w = np.interp(q[:, 2], z, x, left=0, right=0); return np.abs(q[:, 0]) - w


def add_face(k, H, tree):
    P = []; O = FACEOVAL + [(-x, z) for x, z in FACEOVAL[-2:0:-1]]; Q = spline([(x, z, 0) for x, z in O], per=6, closed=True)[:, :2]
    for x, z in Q:
        p = u_.cast(tree, H.at(x, -1.3, z), H.way(0, 1, 0)); P.append(p - H.way(0, 1, 0) * 0.002)
    V, F = loop(P, 5.6 * U, seg=8, per=1); m.tint(k, "facerim", (V, F), flat(GILT, len(V)), "head", surface="metal")
    for i in range(0, 32):                                                                                              # beads of gold round it, and a point at the crown, the temples and the cheeks
        j = int(i / 32 * len(Q)); x, z = Q[j]; d = unit(x, 0, z * 0.8); L, w = 0.15, 0.052
        if z < -0.42:
            continue
        if i not in (0, 5, 8, 11, 21, 24, 27):
            p = u_.cast(tree, H.at(x + d[0] * 0.052, -1.3, z + d[2] * 0.052), H.way(0, 1, 0)); k.add(f"bead{i}", ell(p, np.array([0.05, 0.05, 0.05]) * H.s, sub=2), GILT, "head", fuse=False, surface="metal"); continue
        a = np.array([x, 0, z]); s = np.array([-d[2], 0, d[0]]); C = []
        for q in (a + s * w, a - s * w, a + d * (L + 0.04)):
            h = u_.cast(tree, H.at(q[0], -1.3, q[2]), H.way(0, 1, 0)); C.append(h)
        if all(c is not None for c in C) and max(np.linalg.norm(C[0] - C[1]), np.linalg.norm(C[2] - C[0])) < 0.05:
            n = H.way(d[0] * 0.5, -1, d[2] * 0.5); k.add(f"ray{i}", hull([c + n * e for c in C for e in (0.0035, -0.004)], merge=0), GILT, "head", fuse=False, surface="metal")
    line = lambda name, pts, r, c, **kw: u_.stroke(k, name, H, tree, pts, r * H.s, c, **kw)
    line("mouth", [(-0.105, -0.348), (-0.04, -0.342), (0, -0.352), (0.04, -0.342), (0.105, -0.348)], 0.019, LIP); line("lower", [(-0.06, -0.386), (0, -0.4), (0.06, -0.386)], 0.021, "#BF7358")
    for s in (1, -1):
        line(f"brow{s}", [(0.055 * s, 0.13), (0.13 * s, 0.185), (0.24 * s, 0.185), (0.34 * s, 0.11)], 0.017, BROWC); line(f"cheek{s}", [(0.35 * s, -0.04), (0.3 * s, -0.1), (0.29 * s, -0.17), (0.24 * s, -0.23)], 0.021, MARK); line(f"leaf{s}", [(0.05 * s, 0.24), (0.09 * s, 0.3), (0.125 * s, 0.34)], 0.017, MARK); line(f"temple{s}", [(0.21 * s, 0.43), (0.22 * s, 0.34), (0.3 * s, 0.3), (0.36 * s, 0.2)], 0.024, MARK)
    line("leaf", [(0, 0.22), (0, 0.29), (0, 0.375)], 0.022, MARK); line("crownmark", [(-0.11, 0.49), (-0.07, 0.43), (0, 0.41), (0.07, 0.43), (0.11, 0.49)], 0.019, MARK); line("chin", [(-0.05, -0.53), (0, -0.485), (0.05, -0.53)], 0.017, MARK)


def add_disc(k):
    """The gilded disc: a rim, a ring of roundels, a ring of petals, alike on both faces."""
    n = unit(*(TOWARD * 0.965 - RIGHT * 0.24 + UP * 0.03)); x = unit(*np.cross(UP, n)); y = np.cross(n, x); c = AT(543, 166, -72); R = 152 * U; T = 11 * U; hold = lambda P: {"head": np.full(len(P), 0.6), "body": np.full(len(P), 0.4)}
    prof = [(0, T * 0.55, GOLD), (0.52, T * 0.55, GOLD), (0.525, T * 0.8, GOLDDK), (0.555, T * 0.85, GOLDDK), (0.56, T * 0.6, GOLD), (0.885, T * 0.6, GOLD), (0.89, T, GOLDDK), (0.915, T * 1.05, GOLDDK), (0.92, T * 1.2, GILT), (0.985, T * 1.2, GILT), (1.0, T, GOLDDK), (1.0, 0, GOLDDK)]; prof = prof + [(r, -h, col) for r, h, col in prof[-2::-1]]
    V, F = lathe(c, n, [(r * R, h) for r, h, _ in prof], seg=84); K = np.vstack([np.tile(srgb(col), (1 if r == 0 else 84, 1)) for r, _, col in prof]); m.tint(k, "disc", (V, F), K, "head", share=hold, surface="metal")
    for s in (1, -1):
        S = Face(k, lambda a, b, s=s: c + n * s * T * 0.6 + x * np.asarray(a)[..., None] * R + y * np.asarray(b)[..., None] * R, c, "head", hold, step=0.01, tag=f"d{s}", lift=0.001); S.middle = c - n * s
        for i in range(15):
            a = 2 * math.pi * (i + 0.5) / 15; p = (math.cos(a) * 0.722, math.sin(a) * 0.722)
            S.line(f"round{i}", [(p[0] + math.cos(t) * 0.118, p[1] + math.sin(t) * 0.118) for t in np.linspace(0, 2 * math.pi, 18, endpoint=False)], 2.3 * U, GOLDDK, closed=True, per=1, raw=True, seg=5); S.line(f"ring{i}", [(p[0] + math.cos(t) * 0.068, p[1] + math.sin(t) * 0.068) for t in np.linspace(0, 2 * math.pi, 14, endpoint=False)], 1.9 * U, GOLDDK, closed=True, per=1, raw=True, seg=5); S.disc(f"eye{i}", p, 0.036, GOLDLT, n=10, rings=1, surface="metal")
            b = a + math.pi / 15
            for q in (0.605, 0.84):
                S.disc(f"stud{i}{q}", (math.cos(b) * q, math.sin(b) * q), 0.024, GOLDDK, n=6, rings=1, surface="metal")
        for i in range(30):
            a = 2 * math.pi * i / 30; u, w = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)]); g = lambda r, h: [tuple(u * (0.42 + l * r) + w * t * h) for l, t in ((-0.09, 0.5), (-0.02, 0.85), (0.05, 1), (0.085, 0.6), (0.1, 0), (0.085, -0.6), (0.05, -1), (-0.02, -0.85), (-0.09, -0.5))]
            S.patch(f"petal{i}", g(1.0, 0.042), GOLDDK, 0.0008, rings=1, surface="metal"); S.patch(f"petal_{i}", g(0.82, 0.031), GOLDLT, 0.0016, rings=1, surface="metal")
    for i, L in enumerate(([(0.93, 0.3), (0.86, 0.26), (0.82, 0.3), (0.74, 0.24)], [(0.55, -0.79), (0.52, -0.7), (0.56, -0.62)])):
        S = Face(k, lambda a, b: c + n * T * 1.2 + x * np.asarray(a)[..., None] * R + y * np.asarray(b)[..., None] * R, c - n, "head", hold, step=0.01, tag="split"); S.line(f"{i}", L, 1.7 * U, "#5A3B1E", per=2)


def add_chips(k):
    """What has broken off and not yet fallen."""
    r = np.random.RandomState(7)
    for i, (px, py, t, w, h, turn) in enumerate(((459, 902, 20, 12, 18, 20), (486, 934, 34, 7, 8, 0), (536, 944, 26, 19, 24, 35), (636, 892, 8, 18, 30, -22), (661, 832, -8, 8, 9, 10), (592, 966, 6, 9, 12, -30), (571, 988, 14, 7, 8, 12))):
        c = AT(px, py, t); a = math.radians(turn); q = []
        for j in range(6):
            b = 2 * math.pi * j / 6 + r.uniform(-0.3, 0.3); e = r.uniform(0.8, 1.05); X, Z = math.cos(b) * w * e, math.sin(b) * h * e; X, Z = X * math.cos(a) - Z * math.sin(a), X * math.sin(a) + Z * math.cos(a); q.append((X, Z))
        front, back = np.array([1, 0, 0]), np.array([0, -1, 0]); d = 7 if w > 10 else 5
        k.add(f"chip{i}", hull([c + (front * X * 1.1 - back * g + UP * Z) * U for X, Z in q for g in (-d, d)], merge=0), PLASLT if i % 2 else PLAS, "root", fuse=False, surface="shell")
        if w > 10:
            k.add(f"chipblue{i}", hull([c + (front * X * 0.98 + back * g + UP * Z * 0.94) * U for X, Z in q for g in (d - 1, d + 1.6)], merge=0), BLUE, "root", fuse=False, surface="cloth")


EYE, EYEN, EYEH = (0.185, -0.42, 0.035), (0.22, -1, 0.0), (0.128, 0.082)
LIDDED = v_.soft([(-1.1, -0.22), (-0.5, 0.26), (0.1, 0.42), (0.65, 0.28), (1.15, -0.16), (0.6, -0.62), (0.0, -0.8), (-0.6, -0.64)])


def frescanta(src, dest):
    k = Kit(src, coat="cloth"); H = add_head(k); tree = m.tree_of(k._fuse(0.0062, 3)); add_face(k, H, tree); add_robe(k); add_sleeve(k, 1); add_sleeve(k, -1); add_disc(k); add_chips(k)
    def skin(P, C):
        q = (P - H.o) @ H.M / H.s; f = smoothstep(0.02, -0.02, oval(q)) * smoothstep(0.0, -0.12, q[:, 1]); px, py, _ = AT.back(P); w = noise(41, 40, 15)(px, py); B = mix(mix(flat(BLUE, len(P)), BLUELT, smoothstep(0, 1, w) * 0.4 + smoothstep(0.1, 0.6, q[:, 2]) * 0.2), BLUEDK, smoothstep(0, -1, w) * 0.4 + smoothstep(262, 290, py) * 0.45)
        S = mix(mix(flat(SKIN, len(P)), SKINSH, smoothstep(0.24, 0.42, np.abs(q[:, 0])) * 0.65 + smoothstep(-0.44, -0.56, q[:, 2]) * 0.5), SKINSH, smoothstep(0.075, 0.03, np.abs(np.abs(q[:, 0]) - 0.075)) * smoothstep(0.1, 0.02, q[:, 2]) * smoothstep(-0.26, -0.16, q[:, 2]) * 0.7)
        for s in (1, -1):
            S = mix(S, SKINSH, smoothstep(1.0, 0.5, np.linalg.norm((q[:, [0, 2]] - (0.185 * s, 0.08)) / (0.17, 0.09), axis=1)) * 0.75)
        return mix(B, S, f)
    u_.build(k, skin, voxel=0.0062, smooth=3, band=0.006, wband=0.03)
    look = v_.gaze([(0, "#8896A0"), (1, "#566472")], white="#F1E8D6", lash=INK, pupil="#2A303A", size=(0.52, 0.86), at=(0.0, -0.1), glint=0.17, low="#A8927A", outline=LIDDED, lid=0.24)
    H.eyes(k, EYE, EYEN, np.array(EYEH) * H.s, look, srgb(SKINSH), srgb(INK), line=0.2, lift=0.0032, rings=20, segs=60, outline=LIDDED)
    k.export(dest)


if __name__ == "__main__":
    frescanta(*args())
