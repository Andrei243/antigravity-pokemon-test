# Crinolith (No. 2346 of our own, grown from Cradily) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/crinolith.py -- <the export's Crinolith.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/hoenn/2346-Crinolith.jpg): the green sea lily turned to stone and grown
# into a palm of the old seas. Its eight tentacles are eight fronds that arch out of ringed stalks on its crown and hang
# round it; its head a ball of dark split rock with a brow, jaws and Cradily's yellow spots burning in the black
# between them; its banded neck a stem of stone drums, mossed; its foot a stump on arching roots.
# Bones: body (0, 0, 0.12) the roots, stalk (0, 0.04, 0.12) the stem, head (0, -0.1, 0.504) the head and its crown.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, lumpy, srgb, inside, smoothstep, unit, spline, spread, frames, volume, axes, outward, sibling, args

Bird = sibling("glacirune").Bird

LEAF_DARK, LEAF, LEAF_LIGHT, RIB = "#3C6438", "#578A45", "#A0B85C", "#ABBE72"
ROCK, ROCK2, ROCK3, BLACK = "#6A665C", "#58554B", "#7B776A", "#1B1A15"
STEM, STEM2, STEM_DARK = "#838460", "#7E7050", "#3C3C2B"
ROOT, ROOT_LIGHT, ROOT_DARK = "#86785A", "#A39674", "#564B36"
MOSS, MOSS2 = "#6E7E34", "#8A9A44"
SPOT, SPOT_GLOW = "#FFEE3A", (0.8, 0.62, 0.05)

H, HR = np.array([0.0, -0.078, 0.494]), np.array([0.1, 0.095, 0.083])
STALK = [(0, 0.008, 0.16), (0.004, 0.022, 0.235), (0.006, 0.026, 0.31), (0.002, 0.004, 0.38), (0, -0.038, 0.44)]


def way(a, e=0.0):
    """A direction a degrees round from the front toward +X and e degrees up."""
    a, e = math.radians(a), math.radians(e)
    return np.array([math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)])


def on_head(a, e, k=1.0):
    d = way(a, e)
    return H + d / math.sqrt(((d / HR) ** 2).sum()) * k


# ---- a frond closed into one blade (the first crown's, kept for whoever borrows it) -----------------------------------------------
def frond(b, name, pts, W, roll, n=23, bone="head", t0=0.0):
    """
    A palm's frond along the line pts: a rib, and on each side of it leaflets that close up at their roots into one
    blade and end in points of their own, lighter along the rib and streaked. roll: degrees the blade is turned about
    its line, its upper face toward the front.
    """
    L = spline(pts, n=60); T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    out_ = unit(*(np.array(pts[-1]) - np.array(pts[0])) * (1, 1, 0)); side = unit(*np.cross(out_, (0, 0, 1.0)))
    if side[1] > 0:
        side = -side                                                           # the blade's front edge
    A = side - T * (T @ side)[:, None]; A /= np.linalg.norm(A, axis=1, keepdims=True); B = np.cross(A, T)
    B *= np.sign(B[8, 2] or 1)                                                  # its upper face
    q = math.radians(roll); A, B = A * math.cos(q) - B * math.sin(q), B * math.cos(q) + A * math.sin(q)
    Vs, Fs, Cs, at = [], [], [], 0
    lo, mid, hi, rib = (srgb(c) for c in (LEAF_DARK, LEAF, LEAF_LIGHT, RIB))
    step = (1 - t0) / n
    long = float(np.linalg.norm(np.diff(L, axis=0), axis=1).sum()) * step
    for i in range(n + 1):
        t = t0 + step * (i + 0.2) if i < n else 0.97
        j = min(int(t * 59), 58); f = t * 59 - j
        p, tt, aa, bb = (X[j] * (1 - f) + X[min(j + 1, 59)] * f for X in (L, T, A, B))
        w = W * np.interp(t, [0, 0.12, 0.35, 0.65, 0.88, 1], [0.5, 0.82, 1.0, 0.95, 0.62, 0.36])
        for s in ((1, -1) if i < n else (0,)):
            th = math.radians(np.interp(t, [0, 0.5, 1], [60, 47, 26]))
            d = unit(*(tt * math.cos(th) + aa * s * math.sin(th) - bb * 0.16)) if s else tt
            le = w * (1.0 if s else 0.9); x = unit(*np.cross(d, bb)); u = np.cross(x, d)
            hw = long * (1.0 if s else 0.6)
            V = np.array([p - d * 0.004, p + d * le * 0.5 + x * hw * 0.6, p + d * le * 0.5 - x * hw * 0.6, p + d * le - u * le * 0.1, p + d * le * 0.42 + u * 0.0055, p + d * le * 0.42 - u * 0.0045, p + x * hw * 0.55, p - x * hw * 0.55])
            F = [[0, 6, 4], [6, 1, 4], [1, 3, 4], [3, 2, 4], [2, 7, 4], [7, 0, 4], [6, 0, 5], [1, 6, 5], [3, 1, 5], [2, 3, 5], [7, 2, 5], [0, 7, 5]]
            if volume(V, F) < 0:
                F = [g[::-1] for g in F]
            streak = 0.75 if (i + (s > 0)) % 2 else 0.25
            m = mid * (1 - streak) + hi * streak
            Vs.append(V); Fs += [[g + at for g in f_] for f_ in F]; at += len(V)
            Cs.append(np.stack([rib * 0.9, lo * 1.12, mid * 0.9, lo * 0.8, m, lo * 0.75, mid, mid]))
    b.add(name, (np.vstack(Vs), Fs), None, bone, tint=np.clip(np.vstack(Cs), 0, 1), fuse=False, surface="leaf")
    r = np.interp(np.linspace(0, 1, 20), [0, 0.3, 1], [0.0105, 0.0085, 0.0035])
    k = int(t0 * 59)
    V, F = tube(L[k:][np.linspace(0, len(L) - k - 1, 20).astype(int)] + B[k:][np.linspace(0, len(L) - k - 1, 20).astype(int)] * 0.003, r, seg=8, per=1)
    b.add(name + "rib", outward((V, F)), RIB, bone, fuse=False, surface="leaf")


# ---- the crown as the drawing has it: four pairs that rise out of the middle, arch and swing out, each leaflet its own -----------
EYE = 31.5                                                                       # degrees round from the front that the game looks from


def leaflets(b, name, pts, W, n, broad=0.62, bare=0.0, bone="head"):
    """
    A palm's frond along pts: a thin rib and n narrow leaflets a side, joined only at their roots, each folded along
    its middle and pointed, longest a third of the way out. broad: how far the blade is turned to face the game's two
    cameras (nought: its upper side is the arch's own). bare: the share of the line at its foot with no leaflet.
    """
    N = 90; L = spline(pts, n=N); T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    d = unit(*((np.array(pts[-1]) - np.array(pts[0])) * (1, 1, 0))); side = unit(*np.cross((0, 0, 1.0), d)); up = np.cross(T, side)
    up *= np.where(up @ d + up[:, 2] < 0, -1, 1)[:, None]; look = way(EYE); look = look * (1 if d @ look >= 0 else -1)
    B = up * (1 - broad) + look * broad; B -= T * (B * T).sum(1)[:, None]; B /= np.linalg.norm(B, axis=1, keepdims=True); A = np.cross(B, T)
    at = lambda X, t: np.array([np.interp(t * (N - 1), np.arange(N), X[:, j]) for j in range(3)])
    lo, mid, hi = (srgb(c) for c in (LEAF_DARK, LEAF, LEAF_LIGHT)); Vs, Fs, Cs, off = [], [], [], 0
    long = float(np.linalg.norm(np.diff(L, axis=0), axis=1).sum()) * (1 - bare); pitch = long / n
    for i in range(n + 1):
        t = bare + (1 - bare) * (i + 0.15) / (n + 0.45); q = (t - bare) / (1 - bare); p, tt, aa, bb = (at(X, t) for X in (L, T, A, B))
        l = W * np.interp(q, [0, 0.1, 0.32, 0.6, 0.85, 1], [0.42, 0.74, 1.0, 0.95, 0.66, 0.5])
        for s in ((1, -1) if i < n else (0,)):
            th = math.radians(np.interp(q, [0, 0.5, 1], [62, 50, 30])); e = unit(*(tt * math.cos(th) + aa * s * math.sin(th) - bb * 0.12)) if s else tt
            x = unit(*(tt - e * (tt @ e))) if s else aa; u = unit(*np.cross(x, e)); u = u if u @ bb > 0 else -u; sink = 0.0012 * ((i % 2) * 2 - 1)
            half = pitch * np.array([0.56, 0.5, 0.3]) if s else pitch * np.array([0.3, 0.4, 0.26]); V = []
            for k, (f, w) in enumerate(zip((0.0, 0.42, 0.76), half)):             # the leaflet swings a little toward the frond's tip
                c = p + e * l * f + tt * l * 0.1 * f * f + u * sink; V += [c + x * w, c + u * (0.0042 - 0.001 * k), c - x * w, c - u * 0.0032]
            V.append(p + e * l + tt * l * 0.1 + u * (sink - 0.002))
            F = [[4 * k + j, 4 * k + (j + 1) % 4, 4 * k + 4 + (j + 1) % 4, 4 * k + 4 + j] for k in range(2) for j in range(4)] + [[8 + j, 8 + (j + 1) % 4, 12] for j in range(4)] + [[3, 2, 1, 0]]
            F = F if volume(V, F) > 0 else [g[::-1] for g in F]
            Vs.append(np.array(V)); Fs += [[g + off for g in f] for f in F]; off += len(V)
            m = mid * (0.94 + 0.12 * (i % 2)); g = hi * 0.62 + m * 0.38; Cs.append(np.array([m * 0.72, g, m * 0.6, m * 0.55, m * 0.8, hi * 0.5 + m * 0.5, m * 0.66, m * 0.58, m * 0.85, m, m * 0.7, m * 0.6, lo * 1.1]))
    b.add(name, (np.vstack(Vs), Fs), None, bone, tint=np.clip(np.vstack(Cs), 0, 1), fuse=False, surface="leaf")
    j = np.linspace(int(bare * 0.8 * (N - 1)), N - 1, 24).astype(int); r = np.interp(np.linspace(0, 1, 24), [0, 0.3, 1], [0.0085, 0.006, 0.0028])
    b.add(name + "rib", outward(tube(L[j] + B[j] * 0.0015, r, seg=8, per=1)), RIB, bone, fuse=False, surface="leaf")


# each pair: degrees round from the game's eye, the line (how far out, how high) from its foot on the crown to its tip, leaflet, number, broad, how much of it is stalk
FAN = (
    ("top", 112, ((0.006, 0.575), (0.03, 0.675), (0.085, 0.752), (0.155, 0.758), (0.213, 0.7), (0.25, 0.61)), 0.07, 18, 0.7, 0.07),
    ("wide", 90, ((0.034, 0.566), (0.082, 0.645), (0.165, 0.706), (0.27, 0.673), (0.345, 0.55), (0.388, 0.385)), 0.075, 23, 0.62, 0.17),
    ("long", 65, ((0.034, 0.562), (0.09, 0.615), (0.165, 0.638), (0.24, 0.578), (0.285, 0.415), (0.32, 0.22)), 0.08, 23, 0.6, 0.18),
    ("back", 139, ((0.03, 0.562), (0.075, 0.625), (0.125, 0.655), (0.175, 0.605), (0.2, 0.51), (0.218, 0.405)), 0.062, 17, 0.6, 0.17))


def add_fan(b):
    """The crown of eight, its pairs even about the line the game looks along, so that both cameras see the drawing's fan."""
    o = H * (1, 1, 0) * 0.82; z = np.array([0, 0, 1.0])
    for name, a, line, W, n, broad, bare in FAN:
        for s in (1, -1):
            d = way(EYE + a * s) * (1, 1, 0); k = 1 if s > 0 else 0.985
            P = [o + d * r + z * (0.565 + (h - 0.565) * k) for r, h in line]; leaflets(b, f"{name}{s}", P, W, n, broad, bare)
            if name == "top":
                continue
            # its stalk, ringed, of the head's own stone, drawn in to the rib
            L = spline(P, n=90); m = 19; Q = L[np.linspace(0, int(89 * (bare + 0.1)), m).astype(int)]; Q[0] = Q[0] - z * 0.018; ringed = 1 + 0.15 * (np.arange(m) % 3 == 1)
            V, F = tube(Q, np.interp(np.linspace(0, 1, m), [0, 0.55, 1], [0.022, 0.0145, 0.0072]) * ringed, seg=10, per=1)
            row = np.concatenate([np.repeat(np.concatenate([[0, 0], np.arange(m), [m - 1, m - 1]]), 10), [0, m - 1]])
            c = np.where(((row % 3) == 0)[:, None], srgb(STEM_DARK)[None] * 1.2, srgb(ROOT)[None] * np.where((row % 3) == 1, 1.0, 0.8)[:, None])
            b.add(f"stalk{name}{s}", outward((V, F)), None, "head", tint=c, fuse=False, surface="shell")


# ---- the head: split rock over black ----------------------------------------------------------------------------------------------
def slate(b, name, outline, proud, colours, seed, sink=0.86, table=0.74, bone="head"):
    """A block of the head's stone: a convex outline in degrees round and up, its faces a tone each, lit from above."""
    rs = np.random.RandomState(seed); O = np.array(outline, float); m = O.mean(0); P = []
    for a, e in O:
        P += [on_head(a, e, sink), on_head(a, e, 1.0 + proud * 0.35), on_head(*(m + (np.array([a, e]) - m) * table), 1.0 + proud * rs.uniform(0.85, 1.15))]
    V, F = hull(P, merge=8); C = np.zeros((len(V), 3))
    for f in F:
        n = np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]]); n /= np.linalg.norm(n) + 1e-12
        C[f] = np.clip(srgb(colours[rs.randint(len(colours))]) * (0.92 + 0.3 * max(n[2], 0) + rs.uniform(-0.06, 0.06)), 0, 1)
    b.add(name, (V, F), None, bone, tint=C, fuse=False, surface="shell")


def add_head(b):
    b.add("skull", ell(H, HR * 0.97), BLACK, "head")
    S = (ROCK, ROCK2, ROCK3)
    for s in (1, -1):
        m = lambda L: [(a * s, e) for a, e in L]
        # the brows: two great slates that slope down to the bridge and bite the tops of the eyes
        slate(b, f"brow{s}", m([(2, 2), (4, 24), (22, 42), (46, 41), (56, 30), (34, 17)]), 0.2, (ROCK3, ROCK), 3 + s)
        slate(b, f"temple{s}", m([(60, 28), (52, 46), (76, 52), (96, 38), (92, 18), (76, 16)]), 0.15, S, 7 + s)
        # the jaws: a pair of blunt fangs of stone in the middle, a cheek each side
        slate(b, f"fang{s}", m([(1.5, -13), (17, -17), (24, -30), (13, -47), (3, -49)]), 0.17, (ROCK3, ROCK), 11 + s, table=0.7)
        slate(b, f"jaw{s}", m([(27, -31), (46, -23), (60, -36), (52, -58), (22, -56)]), 0.14, S, 15 + s)
        slate(b, f"cheek{s}", m([(66, -20), (80, -4), (100, -8), (104, -34), (74, -42)]), 0.15, S, 19 + s)
        slate(b, f"ear{s}", m([(84, 0), (96, 14), (122, 14), (128, -10), (106, -14)]), 0.16, S, 23 + s)
        slate(b, f"nape{s}", m([(104, 18), (100, 42), (134, 50), (156, 30), (146, 12), (124, 12)]), 0.15, S, 27 + s)
        slate(b, f"back{s}", m([(134, 10), (150, 14), (178, 8), (178, -22), (150, -30), (132, -14)]), 0.14, S, 31 + s)
        slate(b, f"under{s}", m([(100, -22), (128, -18), (150, -34), (140, -58), (100, -52)]), 0.12, S, 35 + s)
    slate(b, "forehead", [(-5, 30), (5, 30), (24, 50), (12, 64), (-12, 64), (-24, 50)], 0.17, (ROCK, ROCK3), 41)
    slate(b, "occiput", [(158, 14), (202, 14), (214, 40), (180, 54), (146, 40)], 0.13, S, 43)
    for i, (a, e, r) in enumerate(((25, 62, 0.03), (-40, 58, 0.028), (80, 60, 0.03), (-90, 58, 0.03), (150, 62, 0.03), (-150, 64, 0.03), (8, 74, 0.027), (-160, 84, 0.03))):
        b.add(f"crownmoss{i}", moss(on_head(a, e, 1.1), way(a, e), r, 60 + i), (MOSS, MOSS2)[i % 2], "head", fuse=False, surface="leaf")


def moss(p, n, r, seed, flat=0.42):
    """A cushion of moss lying on a surface, lumpy, its rim ragged."""
    rs = np.random.RandomState(seed); n = unit(*n); x, y = axes(n); h = rs.uniform(0, 6)
    def f(V):
        a = np.arctan2(V[:, 1], V[:, 0]); g = 1 + 0.2 * np.sin(3 * a + h) + 0.13 * np.sin(7 * a + 2 * h)
        V = V * (1 + 0.1 * np.abs(np.sin(5 * V[:, :1] + h) * np.sin(6 * V[:, 1:2] + h)))
        return V * np.stack([g, g, np.ones(len(V))], 1)
    V, F = ell((0, 0, 0), (r, r * 0.85, r * flat), deform=f, sub=2)
    return outward((np.array(p) + V @ np.stack([x, y, n]), F))


SPOTS = ((49, 12, 0.0105, 1.25), (63, 13, 0.0092, 1.3), (51, -8, 0.0112, 1.1), (36, -19, 0.0088, 0.95), (64, -5, 0.0072, 1.2))


def blob(p, n, half, slant=0.0, fat=0.35, cut=None):
    """A round of light lying on a surface: half its half sizes, slant degrees its outer end is lifted."""
    n = unit(*n); x = unit(*np.cross((0, 0, 1.0), n)); y = np.cross(n, x); q = math.radians(slant)
    V, F = ell((0, 0, 0), (half[0], half[1], min(half) * fat), sub=3)
    if cut is not None:
        V[:, 1] = np.minimum(V[:, 1], cut(V[:, 0]))
    M = np.stack([x * math.cos(q) + y * math.sin(q), y * math.cos(q) - x * math.sin(q), n])
    return outward((np.array(p) + V @ M, F))


def add_spots(b):
    for s in (1, -1):
        for i, (a, e, r, tall) in enumerate(SPOTS):
            p = on_head(a * s, e, 0.985); n = way(a * s, e * 0.7)
            b.add(f"spot{s}{i}", blob(p, n, (r, r * tall), 12 * s, 0.6), SPOT, "head", fuse=False, glow=SPOT_GLOW)


# ---- the stem, the stump and its roots ----------------------------------------------------------------------------------------------
def add_stem(b):
    L = spline(STALK, n=200); cum = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))]); cum /= cum[-1]
    place = lambda t: np.array([np.interp(t, cum, L[:, j]) for j in range(3)])
    b.add("core", tube([place(t) for t in np.linspace(0, 1, 6)], [0.064, 0.058, 0.052, 0.046, 0.043, 0.04], seg=20), STEM_DARK, "stalk")
    E = [0.02, 0.2, 0.37, 0.53, 0.68, 0.82, 0.96]; rs = np.random.RandomState(5)
    for i, (t0, t1) in enumerate(zip(E, E[1:])):
        c, d = (place(t0) + place(t1)) / 2, place(t1) - place(t0); h = np.linalg.norm(d); d = d / h
        r = np.interp((t0 + t1) / 2, [0, 1], [0.081, 0.052]) * rs.uniform(0.97, 1.05)
        # a drum of stone: its lower lip out over the one below, its top drawn in
        rows = [(0, -0.4), (r * 0.96, -0.42), (r * 1.08, -0.33), (r * 1.08, -0.16), (r * 1.0, 0.1), (r * 0.94, 0.3), (r * 0.8, 0.44), (0, 0.46)]
        V, F = lathe(c, d, [(a, g * h) for a, g in rows], seg=30)
        V = V + (rs.normal(size=(len(V), 1)) * 0.0011) * ((V - c) / np.linalg.norm(V - c, axis=1, keepdims=True))
        up = (V - c) @ d / h; col = srgb(STEM)[None] * np.interp(up, [-0.43, -0.34, -0.15, 0.1, 0.46], [0.35, 1.05, 1.1, 0.95, 0.45])[:, None]
        mix = 0.5 + 0.5 * np.sin(np.arctan2(V[:, 0], -V[:, 1]) * 3 + i * 2.1); col = col * (1 - 0.3 * mix[:, None]) + srgb(STEM2)[None] * 0.3 * mix[:, None]
        b.add(f"drum{i}", (V, F), None, "stalk", tint=np.clip(col, 0, 1), fuse=False, surface="shell")
        for j, a in enumerate(((35, 150), (-60, 100), (70, -140), (-25, 170), (110, -80), (20, -120))[i]):      # moss over its lip
            p = c + way(a) * r * 0.97 + d * h * (0.18 if j else -0.05)
            b.add(f"stemmoss{i}{j}", moss(p, way(a), 0.021 * (1 if j else 0.85), 100 + 2 * i + j, 0.4), (MOSS, MOSS2)[(i + j) % 2], "stalk", fuse=False, surface="leaf")
        if i in (1, 2, 3, 4):                                                    # a tuft of small leaves out of a joint, by turns
            a = (84, -92, 100, -84)[i - 1]; p = c + way(a) * r * 0.95 - d * h * 0.3
            tuft(b, f"tuft{i}", p, way(a, 30), 0.052, "stalk", i)


def tuft(b, name, p, d, L, bone, seed, n=5):
    rs = np.random.RandomState(seed); x, y = axes(d); Vs, Fs, Cs, at = [], [], [], 0
    for i in range(n):
        q = 2 * math.pi * i / n + rs.uniform(-0.3, 0.3); w = unit(*(np.array(d) + (x * math.cos(q) + y * math.sin(q)) * (0.75 if i else 0.1))); l = L * rs.uniform(0.75, 1.1)
        u = unit(*np.cross(w, (0.52, -0.85, 0.17))); v = np.cross(u, w)
        V, F = hull([p - w * 0.012, p + w * l * 0.45 + u * l * 0.15, p + w * l * 0.45 - u * l * 0.15, p + w * l * 0.4 + v * l * 0.07, p + w * l * 0.4 - v * l * 0.07, p + w * l], merge=0)
        k = np.clip((V - p) @ w / l, 0, 1)[:, None]
        Vs.append(V); Fs += [[g + at for g in f] for f in F]; at += len(V); Cs.append(srgb(LEAF_DARK) * (1 - k) + srgb(LEAF) * k)
    b.add(name, (np.vstack(Vs), Fs), None, bone, tint=np.vstack(Cs), fuse=False, surface="leaf")


# degrees round from the front, how far it runs, how high its knee stands, its girth, which way it bends
ROOTS = ((14, 0.292, 0.15, 0.04, 14), (62, 0.3, 0.14, 0.036, -12), (104, 0.32, 0.145, 0.035, 10), (146, 0.3, 0.135, 0.034, -12), (188, 0.29, 0.14, 0.035, 10), (228, 0.31, 0.14, 0.034, 12), (270, 0.325, 0.148, 0.036, -10), (318, 0.31, 0.142, 0.038, -14))


def add_roots(b):
    b.add("stump", ell((0, 0.008, 0.1), (0.124, 0.121, 0.1), deform=lambda V: np.stack([V[:, 0], V[:, 1], np.maximum(V[:, 2], -0.9)], 1)), "#46462E", "body")
    b.add("collar", ell((0, 0.008, 0.165), (0.088, 0.088, 0.045)), ROOT_DARK, "body")
    c = np.array([0, 0.008, 0]); z = np.array([0, 0, 1.0]); M = []
    for i, (a, L, kn, r, bend) in enumerate(ROOTS):
        W = lambda q, f, h: c + way(a + bend * q) * f + z * h
        P = [W(0, 0.055, 0.155), W(0.1, 0.115, kn + 0.012), W(0.1, L * 0.55, kn * 0.98), W(1.1, L * 0.7, kn * 0.42), W(0.9, L * 0.86, 0.024), W(1.4, L, 0.0125)]
        b.add(f"root{i}", tube(P, [r * 1.08, r * 1.02, r * 0.95, r * 0.78, r * 0.56, 0.0135], seg=14), ROOT, "body")
        for j, (q, f, tw) in enumerate(((0.7, 0.72, 1), (0.8, 0.8, -1))):          # it parts into toes before the ground
            o = W(q, L * f, kn * 0.42 if j == 0 else kn * 0.24); e = c + way(a + tw * (17 if j == 0 else 11) + bend * q) * L * (0.95 if j else 0.9) + z * 0.0125
            b.add(f"toe{i}{j}", tube([o, (o + e) / 2 + z * 0.012, e], [r * 0.6, r * 0.5, 0.013], seg=12), ROOT, "body")
        # a splinter of old stump over each root's head
        d = way(a + 14); p = c + d * 0.082 + z * 0.15; h = (0.14, 0.1, 0.13, 0.095, 0.135, 0.1, 0.13, 0.115)[i]; x = np.array([-d[1], d[0], 0])
        V, F = hull([p + x * 0.044, p - x * 0.044, p + d * 0.036 - z * 0.02, p - d * 0.03, p + z * h * 0.55 + x * 0.019 + d * 0.008, p + z * h * 0.5 - x * 0.021 + d * 0.006, p + z * h - d * 0.004, p + z * h * 0.5 + d * 0.017], merge=4)
        k = np.clip((V[:, 2] - p[2]) / h, 0, 1)[:, None]
        b.add(f"splinter{i}", (V, F), None, "body", tint=srgb(ROOT_DARK) * (1 - k) + srgb("#857F62") * k, fuse=False, surface="shell")
        M.append((W(0.28, L * 0.46, kn + r * 0.93), r))
        for j, (g, f) in enumerate(((24, 0.13),)):                                  # and a thin root straight down between the arches
            o = c + way(a + g) * 0.105 + z * 0.15; e = c + way(a + g + 5) * (f + 0.035)
            b.add(f"rootlet{i}{j}", tube([o, c + way(a + g + 4) * f + z * 0.12, c + way(a + g - 3) * f * 1.02 + z * 0.055, e + z * 0.0095], [0.0145, 0.0145, 0.0125, 0.0105], seg=10), "#6A5E42", "body")
    # grain along the wood and shade under it, paler over the knees
    b.paint(lambda P: 0.55 * smoothstep(0.1, 0.19, P[:, 2]) * inside(0.1 - np.hypot(P[:, 0], P[:, 1]), 0.03), ROOT_LIGHT, on=["root"])
    b.paint(lambda P: 0.4 * (np.sin(np.arctan2(P[:, 0], -P[:, 1]) * 46 + 40 * P[:, 2]) > 0.72), ROOT_DARK, on=["root", "toe"])
    b.paint(lambda P: 0.6 * (1 - smoothstep(0.0, 0.05, P[:, 2])), ROOT_DARK, on=["root", "toe"])
    for i, (p, r) in enumerate(M):
        a = ROOTS[i][0]
        b.add(f"rootmoss{i}", moss(p, way(a, 72), r * 1.12, 200 + i, 0.42), (MOSS, MOSS2)[i % 2], "body", fuse=False, surface="leaf")
        q = way(a + 24)
        for j, (f, h, l) in enumerate(((0.104, 0.165, 0.085), (0.112, 0.15, 0.06))):   # moss hanging in the arches
            o = c + way(a + 20 + 9 * j) * f + z * h
            b.add(f"drip{i}{j}", hull([o + (0, 0, 0.012), o + np.array([-q[1], q[0], 0]) * 0.013, o - np.array([-q[1], q[0], 0]) * 0.013, o + q * 0.009, o - z * l]), (MOSS2, MOSS)[(i + j) % 2], "body", fuse=False, surface="leaf")
        if i % 2:
            tuft(b, f"grass{i}", c + way(a + 22) * 0.095 + z * 0.175, way(a + 22, 62), 0.066, "body", 30 + i, n=6)


def crinolith(src, out):
    k = Kit(src, coat="shell"); b = Bird(k)
    add_head(b); add_spots(b); add_fan(b); add_stem(b); add_roots(b)
    for p in k.parts:                                                           # the little tufts are the moss's olive, not the fronds' green: the shiny's are gold and its fronds orange
        if p["name"].startswith(("tuft", "grass")):
            p["tint"] = p["tint"] * (1.9, 0.78, 0.48)
    b.build(voxel=0.0062, smooth=3, band=0.006, wband=0.03)

    E = {s: (on_head(25 * s, 0.5, 1.0), way(27 * s, 2)) for s in (1, -1)}; HALF = (0.0268, 0.0225)
    def eyes(state):
        for s in (1, -1):
            p, n = E[s]; n = unit(*n); x = unit(*np.cross((0, 0, 1.0), n)) * s; y = np.cross(n, x) * s
            st = dict(fuse=False)
            if state in ("Open", "Fierce"):
                cut = lambda u, g=(0.0148, 0.36) if state == "Open" else (0.0048, 0.52): g[0] + g[1] * u * s
                V, F = blob(p + n * 0.002, n, HALF, 0, 0.5, cut=cut)
                b.add(f"eye{s}", (V, F), SPOT, "head", glow=SPOT_GLOW, **st)
                if state == "Fierce":
                    L = [p + x * u + y * (0.0095 + 0.52 * u) + n * (0.0135 - 9 * u * u) for u in np.linspace(-0.026, 0.026, 7)]
                    b.add(f"lid{s}", outward(tube(L, [0.003, 0.0058, 0.0066, 0.0066, 0.0066, 0.0058, 0.003], seg=8, per=2)), ROCK, "head", surface="shell", **st)
            else:
                w = 0.0245; U = np.linspace(-1, 1, 9)
                f = {"Shut": lambda u: -0.002 - 0.0085 * (1 - u * u) + 0.003 * u, "Smile": lambda u: -0.009 + 0.0125 * (1 - u * u) + 0.002 * u}.get(state)
                rows = [[(u * w, f(u)) for u in U]] if f else [[(-w, -0.003), (0, 0.0045), (w, 0.0105)], [(-w, -0.003), (0, -0.0085), (w, -0.0125)]]
                for j, R in enumerate(rows):
                    P = [p + x * u + y * v + n * (0.0045 - 7 * u * u) for u, v in R]
                    b.add(f"line{s}{j}", outward(tube(P, np.interp(np.linspace(0, 1, len(P)), [0, 0.3, 0.7, 1], [0.0018, 0.0046, 0.0046, 0.0018]), seg=8, per=2)), SPOT, "head", glow=SPOT_GLOW, **st)
    plain = k.build
    def coloured(**kw):
        k.build = plain; ob = b.build(**kw); k.build = coloured
        return ob
    k.build = coloured; k.eye_states(eyes); k.build = plain
    k.export(out)


if __name__ == "__main__":
    crinolith(*args())
