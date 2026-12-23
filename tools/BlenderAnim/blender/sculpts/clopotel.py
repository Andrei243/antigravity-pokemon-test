# Clopotel, the sheep bell (Carpathia No. 10083), sculpted from nothing on the skeleton and clips of the game's own export
# of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/clopotel.py -- <the export's Clopotel.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10083-Clopotel.jpg) and its brief (CP-dex-2-mountains, "83.
# Clopotel: a sheep bell"): a talanga, the four-cornered bell of beaten bronze a shepherd hangs on his lead ewe, caught in
# the middle of its swing. It leans, its mouth thrown forward, so that the dark inside and the round clapper with its slot
# are seen; the lip flares and has a chip out of it; the bronze is pitted, riveted, scratched and greened by rain. Two
# round dark eyes look out from under its shoulder. An old leather strap goes through its ring and is tied in a great
# bow, one loop far larger than the rest. The rings of sound in the air are a drawn effect and are left out.
#
# The frame of the made things of this lot is here; clopotitan, felinarel, ulcior and fluieras take it through
# sibling("clopotel"): strap (a flat band of leather between two edges drawn on the picture), stamp (a patch drawn on the
# picture and cast on what is behind it, for either camera), pillow (a full shape from an outline), bend, round_eyes.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, lathe, loop, srgb, smoothstep, unit, spline, outward, eye_look, sibling, args

fr = sibling("frescanta")                                                                      # its pipe, grid, Face and noise
v_, u_, m, mix, flat, noise = fr.v_, fr.u_, fr.m, fr.mix, fr.flat, fr.noise
TOWARD, RIGHT, UP, Place, around = fr.TOWARD, fr.RIGHT, fr.UP, fr.Place, fr.around


# ==== the lot's frame ==============================================================================================================
def about(axis, deg):
    """The turn by deg round an axis, as a matrix."""
    a = unit(*axis); t = math.radians(deg); K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]]); return np.eye(3) + math.sin(t) * K + (1 - math.cos(t)) * K @ K


def strap(k, name, E0, E1, thick, tone, bone, share=None, per=6, across=5, surface="leather", heart=None, closed=False):
    """A flat band between two edges (places, as many of each): a strap, a ribbon. tone(t along it, b across it -1..1, outer)
    gives its colours; outer is True on the side away from heart, the middle of a loop."""
    A, B = spline(E0, per=per, closed=closed), spline(E1, per=per, closed=closed); n = len(A); b = np.linspace(-1, 1, across); P = A[:, None] * ((1 - b) / 2)[None, :, None] + B[:, None] * ((1 + b) / 2)[None, :, None]
    M = P.mean(1); T = np.gradient(M, axis=0) if not closed else np.roll(M, -1, 0) - np.roll(M, 1, 0); W = B - A; N = np.cross(T, W); N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
    for i in range(1, n):
        if N[i] @ N[i - 1] < 0:
            N[i] = -N[i]
    if heart is not None and ((M - np.asarray(heart, float)) * N).sum() < 0:
        N = -N
    h = thick / 2 * np.where(np.abs(b) > 0.999, 0.55, 1.0); t = np.linspace(0, 1, n); up, dn = P + N[:, None] * h[None, :, None], P - N[:, None] * h[None, :, None]
    ring = np.concatenate([up, dn[:, ::-1]], 1); q = ring.shape[1]; V = ring.reshape(-1, 3); ix = np.arange(n * q).reshape(n, q); ix = np.vstack([ix, ix[:1]]) if closed else ix; F = [[int(ix[i, j]), int(ix[i, (j + 1) % q]), int(ix[i + 1, (j + 1) % q]), int(ix[i + 1, j])] for i in range(len(ix) - 1) for j in range(q)]
    if not closed:
        for r in (0, n - 1):
            F += [[int(ix[r, j]), int(ix[r, j + 1]), int(ix[r, q - 2 - j]), int(ix[r, q - 1 - j])][::1 if r else -1] for j in range(across - 1)]
    bb = np.concatenate([b, b[::-1]]); o = np.concatenate([np.ones(across, bool), np.zeros(across, bool)]); C = tone(np.repeat(t, q), np.tile(bb, n), np.tile(o, n)); m.tint(k, name, outward((V, F)), C, bone, share=share, surface=surface); return M


def stamp(k, tree, at, name, outline, colour, bone, lift=0.0016, centre=None, rings=5, back=False, share=None, smooth=False, n=None, surface="cloth", glow=None, far=420, from_=None):
    """A patch drawn on the picture and cast on what stands behind it, as the front camera sees it, or (back) the back one: its
    outline in the picture's pixels, star-shaped about centre. colour: one, or a function of the points' pixels."""
    o = np.asarray(outline, float)
    if smooth:
        o = spline([(a, b, 0) for a, b in o], per=4, closed=True)[:, :2]
    if n:
        q = np.vstack([o, o[:1]]); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]); t = np.linspace(0, s[-1], n, endpoint=False); o = np.stack([np.interp(t, s, q[:, 0]), np.interp(t, s, q[:, 1])], 1)
    c = o.mean(0) if centre is None else np.asarray(centre, float); L = len(o); Q = np.vstack([c[None]] + [c + (o - c) * r for r in np.linspace(0, 1, rings + 1)[1:]]); d = (TOWARD if back else -TOWARD) if from_ is None else from_; P, ok = [], []
    for x, y in Q:
        o_ = at(x, y, 0) - d * far * at.U; p = u_.cast(tree, o_, d); ok.append(p is not None); P.append(o_ if p is None else p - d * lift)
    P = np.array(P); F = [[0, 1 + j, 1 + (j + 1) % L] for j in range(L)] + [[1 + r * L + j, 1 + (r + 1) * L + j, 1 + (r + 1) * L + (j + 1) % L, 1 + r * L + (j + 1) % L] for r in range(rings - 1) for j in range(L)]; F = [f for f in F if all(ok[i] for i in f)]
    if not F:
        print("LOT: a patch missed", name); return
    g = sum(float(np.cross(P[f[1]] - P[f[0]], P[f[2]] - P[f[0]]) @ -d) for f in F); F = [f[::-1] for f in F] if g < 0 else F
    m.tint(k, name, (P, F), colour(Q) if callable(colour) else flat(colour, len(P)), bone, share=share, surface=surface, **({"glow": glow} if glow else {}))


def brush(k, tree, at, name, pts, half, colour, bone, lift=0.0014, back=False, share=None, per=6, across=3, surface="cloth", far=420, raw=False):
    """A stroke of a brush, flush with what it is painted on: places (px, py) of the picture, cast on it; half its half breadth, a
    number or points along it."""
    Q = np.asarray(pts, float) if raw else spline([(x, y, 0) for x, y in pts], per=per)[:, :2]; d = np.gradient(Q, axis=0); d /= np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-9); o = np.stack([-d[:, 1], d[:, 0]], 1); h = np.interp(np.linspace(0, 1, len(Q)), np.linspace(0, 1, len(np.atleast_1d(half))), np.atleast_1d(half)); G = Q[:, None] + o[:, None] * (h[:, None] * np.linspace(-1, 1, across)[None])[..., None]; w = TOWARD if back else -TOWARD; P, ok = np.zeros(G.shape[:2] + (3,)), np.zeros(G.shape[:2], bool)
    for i in range(len(Q)):
        for j in range(across):
            p = u_.cast(tree, at(G[i, j, 0], G[i, j, 1], 0) - w * far * at.U, w); ok[i, j] = p is not None; P[i, j] = 0 if p is None else p - w * lift
    V, F = P.reshape(-1, 3), []; ix = np.arange(len(V)).reshape(P.shape[:2]); g = ok.ravel()
    for i in range(len(Q) - 1):
        for j in range(across - 1):
            f = [int(ix[i, j]), int(ix[i + 1, j]), int(ix[i + 1, j + 1]), int(ix[i, j + 1])]
            if all(g[z] for z in f) and np.linalg.norm(V[f[0]] - V[f[2]]) < 70 * at.U:
                F.append(f if np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]]) @ -w > 0 else f[::-1])
    if not F:
        print("LOT: a stroke missed", name); return
    u = sorted({i for f in F for i in f}); r = {a: b for b, a in enumerate(u)}; m.tint(k, name, (V[u], [[r[i] for i in f] for f in F]), flat(colour, len(u)), bone, share=share, surface=surface)


def coil(c, r0, r1, turns, start, hand=1, tail=(), n=None):
    """A drawn curl: from r0 round c out to r1, hand 1 clockwise on the picture, start in degrees, and on through tail."""
    t = np.linspace(0, 1, n or max(8, int(turns * 11))); a = np.radians(start) + hand * 2 * math.pi * turns * t; r = r0 + (r1 - r0) * t; return [(c[0] + math.cos(x) * q, c[1] + math.sin(x) * q) for x, q in zip(a, r)] + list(tail)


def pillow(outline, centre, deep, rings=5):
    """A closed full shape from an outline in space (N x 3, star-shaped about centre): deep is how far it swells to each side."""
    o, c, d = np.asarray(outline, float), np.asarray(centre, float), np.asarray(deep, float); L = len(o); V = [c + d]; r_ = np.linspace(0, 1, rings + 1)[1:]
    for g in (1, -1):
        for r in (r_ if g > 0 else r_[:-1]):
            V.extend(c + (o - c) * r + d * g * math.sqrt(max(1 - r * r, 0)))
    V.append(c - d); up = lambda r, j: 1 + r * L + j % L; dn = lambda r, j: up(r, j) if r == rings - 1 else 1 + rings * L + r * L + j % L; e = len(V) - 1
    F = [[0, up(0, j), up(0, j + 1)] for j in range(L)] + [[e, dn(0, j + 1), dn(0, j)] for j in range(L)]
    F += [[up(r, j), up(r + 1, j), up(r + 1, j + 1), up(r, j + 1)] for r in range(rings - 1) for j in range(L)] + [[dn(r, j), dn(r, j + 1), dn(r + 1, j + 1), dn(r + 1, j)] for r in range(rings - 1) for j in range(L)]; return outward((np.array(V), F))


def oval(c, r, n=40, turn=0.0):
    a = np.linspace(0, 2 * math.pi, n, endpoint=False); x, y = np.cos(a) * r[0], np.sin(a) * r[1]; t = math.radians(turn); return np.stack([c[0] + x * math.cos(t) - y * math.sin(t), c[1] + x * math.sin(t) + y * math.cos(t)], 1)


def round_eyes(k, tree, at, E, r, look, lid, ink, bone, line=0.15, rim=None, wide=1.18, lift=0.002, turn=0.0, share=None, extra=None):
    """Two eyes in the five states, drawn on the picture at E, r their half sizes. look(u, v): u toward the picture's right on
    both, v up. In fierce and squeezed states the inner corners are the ones toward one another."""
    mid = np.mean([e[0] for e in E])
    def lay(state):
        for i, c in enumerate(E):
            s = 1 if c[0] > mid else -1; t = math.radians(turn)
            def col(Q, c=c, s=s):
                x, y = (Q[:, 0] - c[0]), -(Q[:, 1] - c[1]); u, v = (x * math.cos(t) - y * math.sin(t)) / r[0], (x * math.sin(t) + y * math.cos(t)) / r[1]
                return eye_look(state, lambda a, b: look(a * s, b), srgb(lid), srgb(ink), line=line)(u * s, v)
            if rim and state in ("Open", "Fierce"):
                stamp(k, tree, at, f"rim{i}", oval(c, (r[0] * wide, r[1] * wide), 40, turn), rim, bone, lift=lift * 0.55, centre=c, rings=5, share=share)
            stamp(k, tree, at, f"eye{i}", oval(c, r, 56, turn), col, bone, lift=lift, centre=c, rings=22, share=share)
        if extra:
            extra(state)
    eye_states(k, lay)


def eye_states(k, lay):
    """The kit's five states for eyes that are loose pieces on a body with nothing fused."""
    from sculptkit import EYE_STATES
    for s in EYE_STATES:
        lay(s); u_.build(k, None, name=f"eyes.{s}")


# ==== the bell =====================================================================================================================
BRONZE, BRONZELT, BRONZEHI, BRONZEDK, BRONZEDP, GREENED, INSIDE = "#976A3F", "#B7894F", "#DDBD7A", "#6E4A31", "#4A3021", "#6F8E78", "#120B08"
LEATHER, LEATHERLT, LEATHERDK, LEATHERIN = "#54402F", "#745C48", "#34281F", "#33271F"
W1, W2 = noise(4, 0.16, 0.06), noise(11, 0.09, 0.035)


def ring_of(f, q):
    """q places evenly set out along a closed line f(angle)."""
    x, y = f(np.linspace(0, 2 * math.pi, 4001)); s = np.concatenate([[0], np.cumsum(np.hypot(np.diff(x), np.diff(y)))]); t = np.linspace(0, s[-1], q, endpoint=False); return np.interp(t, s, x), np.interp(t, s, y)


def talanga(k, at, O, turn, long, top, mouth, pits=(), chip=None, thick=11, nr=84, q=152, bone="body", deep=0.86, n=4.4, prof=((0, 0.0), (0.12, 0.13), (0.4, 0.42), (0.72, 0.72), (0.9, 0.915), (0.965, 1.0), (1.0, 1.05)), lines=(0.905,)):
    """A four-cornered bell: O its crown's middle, turn a matrix whose columns are its right, its front and its way down; top
    and mouth its half breadth and half depth. pits: (px, py, r) seen on the picture. Returns its tree and its places."""
    s = np.concatenate([[0.0, 0.004, 0.012, 0.028, 0.05], np.linspace(0.075, 1, nr - 5)]); a = np.linspace(0, 2 * math.pi, q, endpoint=False); g = lambda c, p: np.sign(c) * np.abs(c) ** p
    w = around(prof)(s); dome = around([(0, 0.55), (0.012, 0.8), (0.03, 0.93), (0.06, 1.0), (1, 1.0)])(s); X, Y = ring_of(lambda a: (g(np.cos(a), 2 / n) * mouth[0], g(np.sin(a), 2 / n) * mouth[1]), q); X, Y = X / mouth[0], Y / mouth[1]; a = np.arctan2(Y, X)
    hx, hy = (top[0] + (mouth[0] - top[0]) * w) * dome, (top[1] + (mouth[1] - top[1]) * w) * dome
    S = np.tile(s[:, None], (1, q))
    L = np.stack([hx[:, None] * X[None], hy[:, None] * Y[None], S * long], -1)
    if chip:                                                                               # a bite out of the lip: the rings above it draw up round it
        c, half, high = chip; d = np.abs((np.degrees(a) - c + 180) % 360 - 180) / half; cut = np.clip(1 - d, 0, 1) ** 0.8 * high; L[..., 2] -= cut[None] * smoothstep(0.8, 1.0, S) * long
    P = O + L @ turn.T * at.U; N = np.cross(np.roll(P, -1, 1) - np.roll(P, 1, 1), np.gradient(P, axis=0)); N /= np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-9); N *= np.where((N * (P - P.mean((0, 1)))).sum() < 0, -1, 1)
    px, py, t = at.back(P); dark = np.zeros(P.shape[:2]); pale = np.zeros(P.shape[:2]); sink = 2.2 * W1(px * 0.0011, py * 0.0011 + t * 0.0009)
    for x, y, r, *b in pits:
        ok = (N @ (-TOWARD if b else TOWARD)) > 0.1; e = np.where(ok, np.hypot(px - x, (py - y) * 1.1) / r, 9.0); e = e * (1 + 0.42 * W2(px * 0.0036 + x, py * 0.0036)); sink = sink + smoothstep(1.0, 0.35, e) * r * 0.26; dark = np.maximum(dark, smoothstep(1.02, 0.72, e)); low = np.where(ok, np.hypot(px - x - r * 0.25, (py - y) * 1.25 - r * 0.5) / r, 9.0); pale = np.maximum(pale, smoothstep(1.05, 0.8, low) * smoothstep(0.88, 1.04, e) * (0.35 + 0.65 * smoothstep(-0.2, 0.5, W1(px * 0.003, py * 0.003 + y))))
    sink = sink * smoothstep(0.02, 0.1, S) * smoothstep(1.0, 0.94, S); P = P - N * (sink * at.U)[..., None]
    side = N @ turn[:, 0]; f = np.ravel; C = mix(flat(BRONZE, S.size), BRONZEDK, f(smoothstep(0.45, 0.85, side) * 0.8 + smoothstep(-0.45, -0.85, side) * 0.35)); C = mix(C, BRONZELT, f(smoothstep(0.05, 0.75, W1(px * 0.0012, py * 0.0008 + t * 0.001)) * 0.55 * smoothstep(0.7, 0.2, side))); C = mix(C, BRONZEDK, f(smoothstep(0.2, 0.8, -W2(px * 0.0012, py * 0.0012 + t * 0.0011)) * 0.45))
    q_ = np.arctan2(Y, X)[None] + S * 0; C = mix(C, GREENED, f(smoothstep(0.05, 0.55, W2(np.cos(q_) * 0.11 + S * 0.05, np.sin(q_) * 0.11 - S * 0.07) + 0.55 * smoothstep(0.62, 0.95, S) + 0.35 * smoothstep(0.3, 0.06, S) - 0.62 - 0.3 * (N @ TOWARD)) * 0.5)); C = mix(C, BRONZEDP, f(dark * 0.66)); C = mix(C, BRONZEHI, f(pale * 0.7)); C = mix(C, BRONZEHI, f(smoothstep(0.02, 0.04, S) * smoothstep(0.085, 0.055, S) * 0.75)); C = mix(C, BRONZEDP, f(sum(smoothstep(0.02, 0.005, np.abs(S - l)) for l in lines) * 0.6)); C = mix(C, BRONZEHI, f(smoothstep(0.965, 0.985, S) * 0.8)).reshape(P.shape)
    fr.pipe(k, "bell", P, C, bone, within=INSIDE, deep=deep, thick=thick * at.U, surface="metal", steps=9)
    p = k.parts[-1]; return m.tree_of((p["V"], p["F"])), P, N


def eye(u, v):
    """Large and dark, a cream rim, a glint high on the picture's left."""
    C = np.tile(srgb("#EBD9B4"), (len(u), 1)); C[((u) / 0.7) ** 2 + ((v - 0.02) / 0.72) ** 2 < 1] = srgb("#5C3B22"); C[(u / 0.46) ** 2 + ((v + 0.0) / 0.48) ** 2 < 1] = srgb("#0E0908"); C[((u + 0.24) / 0.23) ** 2 + ((v - 0.34) / 0.25) ** 2 < 1] = (1, 1, 1); C[((u - 0.28) / 0.1) ** 2 + ((v + 0.34) / 0.1) ** 2 < 1] = srgb("#C79A62"); return C


def old_leather(t, b, o, seed=0.0):
    """A strap's colours: rubbed pale along its middle, dark at its edges and on its inner side."""
    C = mix(flat(LEATHER, len(t)), LEATHERLT, smoothstep(0.1, 0.8, np.sin(t * 9 + seed) * 0.5 + 0.5) * 0.75 * (np.abs(b) < 0.8)); C = mix(C, LEATHERDK, (np.abs(b) > 0.95) * 0.55); return mix(C, LEATHERIN, (~o) * 0.88)


# The bow, its edges on the picture: (px, py, depth) of the outer edge and of the inner one, from the knot round to the knot
BOWS = {
    "loopL": ([(520, 262, 6), (485, 212, -26), (448, 166, -30), (405, 180, -16), (371, 226, 10), (378, 282, 34), (416, 311, 34), (468, 306, 22), (522, 290, 10)],
              [(516, 278, 14), (497, 262, 20), (462, 236, 26), (434, 230, 24), (427, 250, 12), (438, 270, -14), (462, 280, -20), (492, 281, -8), (520, 284, 4)], (430, 245, 0)),
    "loopB": ([(544, 262, 10), (588, 190, -36), (636, 132, -66), (706, 114, -66), (774, 128, -50), (814, 178, -18), (812, 240, 10), (786, 288, 26), (735, 300, 20), (640, 292, -6), (560, 280, 10)],
              [(552, 278, 16), (618, 228, -8), (664, 182, -10), (712, 156, -10), (740, 168, -16), (750, 200, -34), (738, 236, -56), (716, 252, -62), (680, 262, -50), (630, 270, -20), (560, 272, 6)], (700, 205, -30)),
    "loopR": ([(562, 270, 10), (620, 240, -8), (682, 218, -14), (738, 226, 0), (770, 268, 28), (760, 326, 56), (712, 366, 62), (652, 342, 44), (572, 292, 16)],
              [(566, 278, 20), (612, 283, 36), (662, 284, 46), (706, 288, 44), (722, 302, 34), (712, 320, 6), (684, 322, -2), (640, 306, 4), (572, 288, 12)], (690, 295, 26)),
    "tailL": ([(528, 286, 4), (480, 296, 8), (424, 318, 14), (358, 322, 20)], [(530, 306, 8), (492, 324, 14), (440, 350, 20), (376, 364, 26)], None),
    "tailR": ([(560, 296, 12), (612, 318, 34), (672, 356, 52), (764, 392, 60)], [(566, 318, 14), (606, 352, 30), (652, 392, 50), (742, 420, 62)], None)}


def bow(k, at, B, knot, thick, bone, share=None, tone=old_leather, jag=None):
    """A strap tied in a bow: its bands by their edges, and the knot, a fold of leather wound over their middle."""
    line = lambda L: [at(*p) for p in L]
    for i, (n, (a, b, h)) in enumerate(B.items()):
        strap(k, n, line(a), line(b), thick * AT.U, lambda t, x, o, i=i: tone(t, x, o, i * 1.7), bone, share=share, heart=None if h is None else at(*h))
        if h is None and jag:
            jag(k.parts[-1])
    (x, y, t), (w, h, d), lean = knot; s, a = np.linspace(-1, 1, 15), np.linspace(0, 2 * math.pi, 44, endpoint=False); S, A = np.meshgrid(s, a, indexing="ij"); r = (1 - 0.32 * np.abs(S) ** 5) * (0.9 + 0.12 * S ** 2) * (1 + 0.055 * np.sin(A * 7 + S * 1.5)); X, D = np.cos(A) * w * r, np.sin(A) * d * r; Y = S * h; c, e = math.cos(math.radians(lean)), math.sin(math.radians(lean)); P = at(x + X * c - Y * e, y + X * e + Y * c, t + D)
    V = np.vstack([P.reshape(-1, 3), P[0].mean(0), P[-1].mean(0)]); q = len(a); n = q * len(s); F = [[i * q + j, i * q + (j + 1) % q, (i + 1) * q + (j + 1) % q, (i + 1) * q + j] for i in range(len(s) - 1) for j in range(q)] + [[n, (j + 1) % q, j] for j in range(q)] + [[n + 1, n - q + j, n - q + (j + 1) % q] for j in range(q)]
    g = np.append(np.sin(A * 7 + S * 1.5).ravel(), [0, 0]); K = lambda t, b, o: tone(np.full(1, t), np.full(1, b), np.full(1, o))[0]; C = mix(mix(np.tile(K(0.0, 0.0, True), (len(V), 1)), K(0.17, 0.0, True), smoothstep(0.2, 1, g) * 0.9), K(0.0, 0.0, False), smoothstep(0.3, 1, -g) * 0.6); m.tint(k, "knot", outward((V, F)), C, bone, share=share, surface="leather")


# ==== Clopotel =====================================================================================================================
AT = Place(505, 832, 0.00084, 0.096)
SWING = about(TOWARD, -14) @ about(RIGHT, -31) @ about(UP, -20) @ np.stack([RIGHT, TOWARD, -UP], 1)
PITS = ((481, 432, 27), (546, 402, 25), (338, 592, 31), (440, 604, 21), (566, 552, 22), (552, 640, 19), (395, 440, 13), (640, 440, 15), (644, 610, 17), (660, 520, 12),
        (430, 500, 30, 1), (560, 470, 24, 1), (500, 610, 26, 1), (380, 600, 20, 1), (610, 590, 22, 1))


def clopotel(src, out):
    k = Kit(src, coat="metal"); at = AT; O = at(514, 378, -78); tree, P, N = talanga(k, at, O, SWING, 428, (112, 84), (205, 146), PITS, chip=(116, 9, 0.12))
    for i, (x, y) in enumerate(((277, 640), (567, 679), (622, 700), (676, 742), (640, 440), (668, 475), (668, 590))):                       # rivets
        c = u_.cast(tree, at(x, y, 420), -TOWARD)
        if c is not None:
            V, F = ell(c, np.full(3, 8.5 * at.U), sub=2); m.tint(k, f"rivet{i}", (V, F), mix(flat(BRONZEDK, len(V)), BRONZEHI, smoothstep(-0.2, 0.9, ((V - c) / (8.5 * at.U)) @ unit(*(UP - RIGHT * 0.5 + TOWARD * 0.4))) * 0.8), "body", surface="metal")
    for i, L in enumerate((((492, 634), (512, 616), (534, 598)), ((498, 600), (510, 628), (524, 660)), ((410, 412), (420, 436)), ((628, 520), (640, 552)))):
        v_.drawn(k, tree, at, f"scratch{i}", L, 2.6, BRONZEDP, "body", per=3)
    down = SWING[:, 2]; tw = SWING[:, 1]                                                                                        # the ring on its crown
    c = O - down * 4 * at.U + SWING[:, 1] * 26 * at.U; L = [c + (SWING[:, 0] * math.cos(t) * 66 + UP * math.sin(t) * 84 + TOWARD * math.sin(t) * 22) * at.U for t in np.linspace(-0.12, math.pi + 0.12, 15)]
    c = O - down * 4 * at.U + tw * 26 * at.U; L = [c + (SWING[:, 0] * math.cos(t) * 66 + UP * math.sin(t) * 84 + TOWARD * math.sin(t) * 22) * at.U for t in np.linspace(-0.12, math.pi + 0.12, 15)]
    V, F = outward(tube(L, [13.5 * at.U] * 15, seg=12, per=2)); m.tint(k, "ring", (V, F), mix(flat(BRONZE, len(V)), BRONZEHI, smoothstep(0.3, 0.9, W1(V[:, 0] * 2, V[:, 2] * 2)) * 0.7), "body", surface="metal")
    swing = lambda P: {"clapper": np.full(len(P), 0.4), "body": np.full(len(P), 0.6)}                                  # as far as the bell leaves it room
    C = at(463, 776, 96); r = 51 * at.U; P = [at(486, 470, -20), at(478, 620, 45), at(468, 732, 88)]; V, F = outward(tube(P, np.array([10, 10, 11]) * at.U, seg=10, per=5)); m.tint(k, "stem", (V, F), flat(BRONZEDK, len(V)), "clapper", share=swing, surface="metal")        # the clapper, a crotal with its slot
    V, F = ell(C, np.full(3, r), sub=4); d = (V - C) / r; q = d @ unit(*(UP * 0.8 - RIGHT * 0.45 + TOWARD * 0.6)); K = mix(mix(flat("#A67B48", len(V)), BRONZEDK, smoothstep(0.1, -0.7, q)), BRONZEHI, smoothstep(0.72, 0.95, q)); m.tint(k, "ball", (V, F), K, "clapper", share=swing, surface="metal"); bt = m.tree_of((V, F))
    stamp(k, bt, at, "hole", oval((489, 787), (12, 12), 20), INSIDE, "clapper", share=swing, centre=(489, 787), rings=2); v_.drawn(k, bt, at, "slot", [(487, 790), (476, 806), (459, 822)], 4.5, INSIDE, "clapper", share=swing, per=4)
    v_.drawn(k, bt, at, "slotb", [(500, 760), (470, 790), (440, 800)], 4.5, INSIDE, "clapper", share=swing, per=4, back=True)
    bow(k, lambda x, y, t=0: AT(x, np.asarray(y, float) - 16, t), BOWS, ((541, 282, 26), (36, 47, 30), 6), 9, "bow")
    u_.build(k, None)
    round_eyes(k, tree, at, ((381, 508), (538, 522)), (41, 43), eye, "#8A6238", "#24150C", "body", rim="#2A190E", wide=1.17, turn=-6)
    k.export(out)


if __name__ == "__main__":
    clopotel(*args())
