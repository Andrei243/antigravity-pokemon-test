# Gulpereel (No. 2367 of our own, grown from Huntail) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/gulpereel.py -- <the export's Gulpereel.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/hoenn/2367-Gulpereel.jpg): Huntail gone down into the dark: a long navy eel
# in a great open S, violet down its belly, a torn teal fin on violet spines along its whole back, a gape a third of the
# way to being a snake's with glass needles of teeth all lit, rows of lit spots on face and flanks, a blank white eye; and
# two lures: a lamp on a stalk that springs from its crown, arches back and hangs before its jaws, and at its tail's end,
# where Huntail's was a mock of a fish, a small fish that glows.
# The drawing's S stands upright in one plane, turned 37 degrees off straight back toward +X, so that both of the game's
# cameras see it broad; the head is turned back toward the front. Places below are the drawing's own pixels (PX). The bones
# lie low and level under it (body, seg1, seg2, seg3, head, tail), so every point's weights go by how far along the eel it
# is, the head and the tail following their bones only in part, and every loose piece takes the skin's (cling).
# Importable: loft (a solid through elliptical sections), web (a torn fin between two lines, in two tones), cling.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from mathutils.kdtree import KDTree
from sculptkit import Kit, ell, tube, hull, slab, srgb, inside, smoothstep, unit, spline, outward, sibling, args

gl = sibling("glacirune")
Bird, ramp = gl.Bird, gl.ramp
steady, lay_eyes = sibling("tripluma").steady, sibling("pincerex").lay_eyes

NAVY, NAVY2, VIOLET, VIOLET2 = "#222B56", "#2E3A6C", "#452F55", "#33233F"
TEAL, TEAL2, SPINE, MAW, MAW2, INK = "#2F7378", "#235259", "#2A1E3C", "#0B141E", "#1F4650", "#0A0E1C"
LIGHT, LIGHT2, WARM = "#A6ECF6", "#6CCFE2", "#D6FBFC"

A = math.radians(37)
E, Z, N = np.array([math.sin(A), math.cos(A), 0]), np.array([0, 0, 1.0]), np.array([math.cos(A), -math.sin(A), 0])
SX, SZ, SR = 0.00100, 0.00094, 0.00098


def px(x, y, n=0.0):
    """A place of the drawing (its pixels) in the plane of the S, n out of it toward the front camera."""
    return E * (x - 610) * SX + Z * ((962 - y) * SZ + 0.024) + N * n


# ==== pieces ===================================================================================================================
def loft(rows, seg=20, per=4, n=2.2):
    """A solid through sections: (middle, side axis, up axis, half width, half height) each, the ends rounded shut."""
    M = [np.concatenate([np.asarray(c, float), np.asarray(s, float), np.asarray(u, float), [w, h]]) for c, s, u, w, h in rows]
    M = np.array(M); k = len(M); t = np.linspace(0, k - 1, (k - 1) * per + 1)
    ext = np.vstack([2 * M[0] - M[1], M, 2 * M[-1] - M[-2]]); R = []
    for q in t:
        i = min(int(q), k - 2); f = q - i; p0, p1, p2, p3 = ext[i], ext[i + 1], ext[i + 2], ext[i + 3]
        R.append(0.5 * (2 * p1 + (p2 - p0) * f + (2 * p0 - 5 * p1 + 4 * p2 - p3) * f * f + (3 * p1 - p0 - 3 * p2 + p3) * f ** 3))
    R = np.array(R); a, z = R[0], R[-1]; ta, tz = unit(*(R[1][:3] - a[:3])), unit(*(z[:3] - R[-2][:3])); rows2 = []
    for g in (72, 40):
        r = a.copy(); r[:3] -= ta * min(a[9:]) * math.sin(math.radians(g)); r[9:] *= math.cos(math.radians(g)); rows2.append(r)
    rows2 += list(R)
    for g in (40, 72):
        r = z.copy(); r[:3] += tz * min(z[9:]) * math.sin(math.radians(g)); r[9:] *= math.cos(math.radians(g)); rows2.append(r)
    th = np.linspace(0, 2 * math.pi, seg, endpoint=False); c, s = np.cos(th), np.sin(th); e = (np.abs(c) ** n + np.abs(s) ** n) ** (1 / n)
    V = np.vstack([r[:3] + (c / e)[:, None] * r[3:6] * r[9] + (s / e)[:, None] * r[6:9] * r[10] for r in rows2]); m = len(rows2)
    F = [[i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j] for i in range(m - 1) for j in range(seg)]
    F += [list(range(seg))[::-1], [(m - 1) * seg + j for j in range(seg)]]
    return outward((V, F))


def web(b, name, base, edge, normal, bone, thick=0.011, tones=(VIOLET, TEAL2, TEAL), nv=5, sweep=None):
    """A torn fin: a thin skin from the points of base to those of edge, a colour running from its root to its edge."""
    B, G = np.array(base, float), np.array(edge, float); m = len(B); v = np.linspace(0, 1, nv)
    P = B[:, None] + (G - B)[:, None] * v[None, :, None]
    if sweep is not None:
        P = P + np.asarray(sweep)[:, None] * (v * (1 - v))[None, :, None]
    Nn = np.broadcast_to(np.asarray(normal, float), B.shape); h = (thick / 2 * (1 - 0.65 * v))[None, :, None] * Nn[:, None]
    V = np.vstack([(P + h).reshape(-1, 3), (P - h).reshape(-1, 3)]); s = m * nv; g = lambda i, j: i * nv + j; F = []
    for i in range(m - 1):
        for j in range(nv - 1):
            F += [[g(i, j), g(i + 1, j), g(i + 1, j + 1), g(i, j + 1)], [s + g(i, j), s + g(i, j + 1), s + g(i + 1, j + 1), s + g(i + 1, j)]]
        for j in (0, nv - 1):
            q = [g(i, j), s + g(i, j), s + g(i + 1, j), g(i + 1, j)]; F.append(q if j == 0 else q[::-1])
    for i in (0, m - 1):
        for j in range(nv - 1):
            q = [g(i, j), g(i, j + 1), s + g(i, j + 1), s + g(i, j)]; F.append(q if i == 0 else q[::-1])
    t = np.tile(np.tile(v, m), 2)
    b.add(name, outward((V, F)), None, bone, tint=ramp(t, [(0.0, tones[0]), (0.3, tones[0]), (0.62, tones[1]), (1.0, tones[2])]), fuse=False, surface="skin")
    b.k.parts[-1]["anchor"] = np.tile(np.repeat(B, nv, 0), (2, 1))


def cling(b, **kw):
    """Builds the body, then gives every loose piece's points the weights of the skin nearest them, or nearest the place
    its part names as its anchor (a spine's root, a fish's tail), so that fins, spots and teeth never part from a body
    that bends."""
    k = b.k; loose = [(p["name"], np.broadcast_to(p.get("anchor", p["V"]), p["V"].shape).copy()) for p in k.parts if not p["fuse"] and not p["carve"]]
    ob = b.build(**kw); P, _, W = k.surfaces[k.name]; kd = KDTree(len(P))
    for i, p in enumerate(P.tolist()):
        kd.insert(p, i)
    kd.balance(); at = len(P); G = [ob.vertex_groups[n] for n in k.bones]
    for name, V in loose:
        for i, v in enumerate(V.tolist()):
            w = W[kd.find(v)[1]]; w = w / w.sum(); o = np.argsort(-w)[:4]
            for g, vg in enumerate(G):
                vg.remove([at + i])
            for g in o:
                if w[g] > 0.01:
                    G[g].add([at + i], float(w[g]), "REPLACE")
        at += len(V)
    return ob


# ==== the eel's line ===========================================================================================================
ROWS = [(462, 312, 72), (540, 243, 58), (625, 209, 51), (720, 228, 53), (786, 290, 59), (800, 375, 61), (748, 453, 57), (650, 500, 53), (540, 546, 54), (438, 606, 60), (398, 682, 63), (440, 744, 60), (520, 758, 55),
        (610, 748, 45), (700, 712, 37), (790, 662, 30), (868, 640, 26), (922, 668, 24), (926, 732, 21), (885, 785, 17), (826, 818, 14), (772, 846, 11.5)]
LINE = spline([px(x, y) for x, y, _ in ROWS], n=400)
_d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(LINE, axis=0), axis=1))]); LONG = _d[-1]; ARC = _d / LONG
KEY = np.array([ARC[((LINE - px(x, y)) ** 2).sum(1).argmin()] for x, y, _ in ROWS])          # how far along each row is
T = np.gradient(LINE, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
D = np.stack([-(T @ Z), T @ E], 1); D = D[:, :1] * E + D[:, 1:] * Z                              # the back's side of it


def at(t):
    """How far along (0 the nape, 1 the tail's end): its middle, its way, its back's way, its radius."""
    g = lambda M: np.array([np.interp(t, ARC, M[:, i]) for i in range(3)])
    return g(LINE), unit(*g(T)), unit(*g(D)), float(np.interp(t, KEY, [r for _, _, r in ROWS])) * SR


def row(i):
    """The share of the length at a row of ROWS (a fraction goes between two)."""
    return float(np.interp(i, np.arange(len(KEY)), KEY))


def nearest(P):
    j = np.concatenate([((q[:, None] - LINE[None]) ** 2).sum(2).argmin(1) for q in np.array_split(P, max(len(P) // 4000, 1))])
    return ARC[j], P - LINE[j], j


def weigh(P, W, bones):
    t, _, _ = nearest(P); W = np.zeros_like(W); f, u, _ = back_of(P)
    t = np.where((f > -5) & (u > -165), 0.0, t)                       # the jaw hangs near the lower turn, and is none of it
    stops = [("head", row(1.6)), ("seg3", row(4)), ("seg2", row(6.6)), ("seg1", row(9.6)), ("body", row(14.0)), ("tail", 1.0)]
    past = np.ones(len(P)); L = 0.055
    for i, (n, e) in enumerate(stops):
        s = smoothstep(e - L, e + L, t) if i < len(stops) - 1 else np.zeros(len(P)); W[:, bones[n]] = past * (1 - s); past = past * s
    # the head and the tail turn about joints that lie far under them: each goes with its bone in part, and gains it slowly
    h = W[:, bones["head"]] * smoothstep(row(2.0), 0.0, t) * 0.8; W[:, bones["seg3"]] += W[:, bones["head"]] - h; W[:, bones["head"]] = h
    q = W[:, bones["tail"]] * smoothstep(row(13.0), row(19), t) * 0.6; W[:, bones["body"]] += W[:, bones["tail"]] - q; W[:, bones["tail"]] = q
    return W


def add_body(b):
    b.add("eel", tube([px(x, y) for x, y, _ in ROWS], [r * SR for _, _, r in ROWS], seg=24, per=7), NAVY, "seg2")

    def belly(P):
        t, off, j = nearest(P); off = off / (np.linalg.norm(off, axis=1, keepdims=True) + 1e-9); k = -(off * D[j]).sum(1)
        lim = np.interp(t, [0, row(2), row(5), row(9), row(11), row(13), row(16)], [0.5, 0.36, 0.16, 0.04, 0.2, 0.66, 1.2])
        return inside(lim - k, 0.03) * (np.linalg.norm(P - HO, axis=1) > 0.05)
    b.paint(belly, VIOLET, on=["eel"])

    def back(P):
        t, off, j = nearest(P); off = off / (np.linalg.norm(off, axis=1, keepdims=True) + 1e-9)
        return 0.8 * inside(0.8 - (off * D[j]).sum(1), 0.1)
    b.paint(back, NAVY2, on=["eel"])


def add_fins(b):
    """The torn fin down the whole back and the shorter ones under the body: spines that lean toward the tail, the skin
    bitten back between them."""
    def run(name, t0, t1, tall, count, side, lean, seed):
        U = np.linspace(t0, t1, count * 6 + 1); B, G, S = [], [], []
        for i, t in enumerate(U):
            c, d, n, r = at(t); n = n * side; H = np.interp(t, *tall) * SR; f = (i / 6) % 1.0; j = i // 6
            deep = 0.3 + 0.22 * math.sin(j * 2.7 + seed); bite = 1 - deep * math.sin(math.pi * f) ** 0.7 - 0.12 * (i % 6 == 3) * ((j * 7 + 3) % 5 < 2)
            H2 = H * (0.88 + 0.12 * math.sin(j * 1.9 + seed) * (1 - f) + 0.12 * math.sin((j + 1) * 1.9 + seed) * f) * bite * (1 if 0 < i < len(U) - 1 else 0.3)
            root = c + n * (r - 0.007); way = unit(*(n + d * lean)); B.append(root); G.append(root + way * (H2 + 0.007))
            if i % 6 == 0 and 0 < i < len(U) - 1:
                S.append((root, way, H * (1.14 + 0.12 * math.sin(j * 1.9 + seed)) + 0.007, d))
        web(b, name, B, G, N, "seg2")
        for i, (p, w, H, d) in enumerate(S):
            b.add(f"{name}spine{i}", outward(tube([p, p + w * H * 0.5 - d * H * 0.05, p + w * H + d * H * 0.05], [0.0085, 0.0062, 0.0012], seg=6, per=2)), SPINE, "seg2", fuse=False); b.k.parts[-1]["anchor"] = p
    K = lambda *q: ([row(i) for i, _ in q], [h for _, h in q])
    run("dorsal", row(0.35), row(16.6), K((0.35, 26), (1.1, 100), (2.3, 118), (3.4, 104), (4.6, 70), (6, 50), (7.5, 38), (9.6, 26), (11.5, 36), (13.5, 62), (15.5, 52), (16.6, 24)), 32, 1, 0.62, 0.0)
    run("anal", row(10.2), row(15.6), K((10.2, 34), (11.4, 52), (13, 58), (14.6, 40), (15.6, 16)), 11, -1, 0.75, 1.0)
    run("vent", row(1.75), row(3.6), K((1.75, 44), (2.6, 60), (3.6, 24)), 5, -1, 0.7, 2.0)
    # a pair of ragged fins behind the gills
    for s in (1, -1):
        o = px(482, 318, 0.062 * s); R = [o + E * x * SX + Z * y * SZ + N * n * s for x, y, n in ((66, 84, 0.034), (100, 62, 0.05), (106, 26, 0.058), (92, -10, 0.05), (62, -32, 0.034))]
        base = [o + Z * g for g in np.linspace(0.026, -0.03, 5)]; B, G = [], []
        for i in range(25):
            q = i / 6; j = min(int(q), 3); f = q - j
            B.append(base[j] + (base[j + 1] - base[j]) * f); e = R[j] + (R[j + 1] - R[j]) * f; G.append(B[-1] + (e - B[-1]) * (0.94 - 0.3 * math.sin(math.pi * f) ** 0.8))
        n = unit(*(N * s - E * 0.55)); web(b, f"pec{s}", B, G, n, "head")
        for i in range(5):
            b.add(f"pecray{s}{i}", outward(tube([base[i], base[i] + (R[i] - base[i]) * 0.5, R[i]], [0.0095, 0.007, 0.0014], seg=6, per=2)), SPINE, "head", fuse=False); b.k.parts[-1]["anchor"] = base[i]


def lens(p, n, d, L, w, h=0.0055):
    """A lit spot lying on the skin: an oval L long along d and w wide."""
    d = unit(*(d - n * (d @ n))); c = np.linspace(0, 2 * math.pi, 12, endpoint=False); o = np.zeros(12)
    V = np.vstack([np.stack([np.cos(c), np.sin(c), o], 1), np.stack([np.cos(c) * 0.66, np.sin(c) * 0.66, o + 0.75], 1), [[0, 0, 1.0], [0, 0, -1.0]]])
    F = [[i, (i + 1) % 12, 12 + (i + 1) % 12, 12 + i] for i in range(12)] + [[12 + i, 12 + (i + 1) % 12, 24] for i in range(12)] + [[(i + 1) % 12, i, 25] for i in range(12)]
    return outward((p + V[:, :1] * d * L / 2 + V[:, 1:2] * np.cross(n, d) * w / 2 + V[:, 2:] * n * h, F))


def add_spots(b):
    n = 0
    def spot(t, ang, L, w):
        nonlocal n
        c, d, up, r = at(t)
        for s in (1, -1):
            q = math.radians(ang); o = N * s * math.cos(q) + up * math.sin(q)
            b.add(f"spot{n}", lens(c + o * (r - 0.001), o, d, L * SR, w * SR), LIGHT if L > 14 else LIGHT2, "seg2", fuse=False, glow=LIGHT); n += 1
    # the row along the back's edge of the flank: long, short, long
    t, i = row(0.35), 0
    while t < row(17.2):
        slim = float(np.interp(t, [row(0), row(5), row(12), row(17)], [1.0, 0.9, 0.8, 0.52])); L = (38, 17, 52, 18)[i % 4] * slim
        spot(t + L * SR / LONG / 2, 38 - 14 * (t > row(11)), L, (22, 17, 22, 17)[i % 4] * slim); t += (L + 25 * slim) * SR / LONG; i += 1
    # a second one of dots under it, thinning out
    for i, f in enumerate(np.linspace(0.6, 14.6, 16)):
        spot(row(f), (2, 11, -4)[i % 3], 15 if i % 4 else 30, 14)
    # a long streak on the arch
    for s in (1, -1):
        P = []
        for f in np.linspace(1.7, 3.5, 7):
            c, d, up, r = at(row(f)); o = N * s * math.cos(math.radians(16)) + up * math.sin(math.radians(16)); P.append(c + o * (r + 0.0005))
        b.add(f"streak{s}", outward(tube(P, [0.001, 0.005, 0.0068, 0.0072, 0.0066, 0.0045, 0.001], seg=6, per=2)), LIGHT, "seg2", fuse=False, glow=LIGHT)


# ==== the head ===================================================================================================================
HO = px(446, 330)                                                      # the head's own middle, at the root of the gape
YAW = math.radians(13)
HF, HX = np.array([-math.sin(YAW), -math.cos(YAW), 0]), np.array([math.cos(YAW), -math.sin(YAW), 0])
BIG = 1.12


def hd(f, u, x=0.0):
    """A place on the head: how far forward, up and to +X, in the drawing's pixels."""
    return HO + (HF * f + Z * u + HX * x) * SR * BIG


UPPER = [(-45, 0, 74, 80), (0, 6, 84, 84), (55, 26, 88, 62), (110, 44, 84, 46), (175, 54, 70, 33), (228, 52, 50, 22), (262, 46, 31, 14)]
LOWER = [(-20, -30, 72, 62), (30, -58, 84, 56), (75, -84, 86, 42), (130, -106, 78, 28), (190, -120, 60, 19), (240, -126, 38, 13)]
UB = lambda f: np.interp(f, [40, 80, 110, 175, 228, 262], [-22, -8, 0, 22, 31, 32])                    # the edge of the upper lip
JT = lambda f: np.interp(f, [40, 75, 130, 190, 240], [-30, -46, -79, -102, -113])                      # and of the lower
WU = lambda f: np.interp(f, [40, 110, 175, 228, 268], [84, 82, 69, 49, 26])
WL = lambda f: np.interp(f, [40, 75, 130, 190, 248], [82, 84, 77, 59, 30])


def back_of(P):
    q = (P - HO) / (SR * BIG); return q @ HF, q @ Z, q @ HX


def add_head(b):
    k = SR * BIG
    b.add("skull", loft([(hd(f, u), HX, Z, w * k, h * k) for f, u, w, h in UPPER], seg=26), NAVY, "head")
    b.add("jaw", loft([(hd(f, u), HX, Z, w * k, h * k) for f, u, w, h in LOWER], seg=26), NAVY, "head")
    b.add("throat", ell(hd(-14, -30), (0.072, 0.075, 0.08)), NAVY, "head")
    for s in (1, -1):
        b.add(f"socket{s}", ell(hd(166, 57, 39 * s), (0.036, 0.046, 0.036)), NAVY, "head")
    # the depth of the gape, and the lit skin stretched at its corners
    b.add("maw", ell(hd(52, -28), (66 * k, 46 * k, 40 * k)), MAW, "head")

    def gape(P):
        f, u, x = back_of(P)
        top = inside(u - UB(f) - 3, 3.0) * inside(np.abs(x) - 0.86 * WU(f), 2.5); low = inside(JT(f) - 3 - u, 3.0) * inside(np.abs(x) - 0.86 * WL(f), 2.5)
        return top * low * inside(38 - f, 5) * inside(f - 300, 5)
    b.paint(gape, MAW)

    def corners(P):
        f, u, x = back_of(P)
        return 0.85 * inside(np.abs(f - 74) - 17, 5) * inside(58 - np.abs(x), 6) * inside(u - UB(f), 4) * inside(JT(f) - u, 4)
    b.paint(corners, MAW2)

    def crown(P):
        f, u, x = back_of(P); return 0.7 * inside(np.interp(f, [-40, 60, 175, 262], [58, 74, 74, 52]) - u, 9) * (np.linalg.norm(P - HO, axis=1) < 0.4)
    b.paint(crown, NAVY2, on=["skull"])
    # teeth like needles of glass, long and short, round both lips
    n = 0
    def tooth(f, x, up, L, r, out):
        nonlocal n
        e = UB(f) + 5 if up else JT(f) - 5; g = -1 if up else 1
        p = hd(f, e, x); q = hd(f + 5 + out, e + g * (L + 5), x * 1.02)
        b.add(f"tooth{n}", outward(tube([p, p + (q - p) * 0.55 + (HF * 0.004), q], [r * SR, r * 0.72 * SR, 0.0009], seg=6, per=2)), WARM if L > 26 else LIGHT, "head", fuse=False, glow=LIGHT, surface="shell"); n += 1
    for i, (f, L) in enumerate(((94, 15), (118, 24), (143, 17), (166, 36), (189, 20), (211, 33), (233, 24), (252, 42))):
        for s in (1, -1):
            tooth(f, s * WU(f) * 0.88, True, L, 5.2 + L * 0.075, 0)
    for i, (f, L) in enumerate(((104, 17), (130, 26), (155, 18), (178, 34), (200, 20), (221, 40), (240, 25))):
        for s in (1, -1):
            tooth(f, s * WL(f) * 0.88, False, L, 5.2 + L * 0.075, 0)
    tooth(268, 0, True, 28, 7, 2); tooth(250, 0, False, 26, 7, 2)
    tooth(266, 14, True, 18, 5.5, 1); tooth(266, -14, True, 18, 5.5, 1)
    b.add("nostrilR", lens(hd(236, 62, 40), unit(*(HX + Z * 0.8)), HF, 0.016, 0.008, 0.003), INK, "head", fuse=False)
    b.add("nostrilL", lens(hd(236, 62, -40), unit(*(-HX + Z * 0.8)), HF, 0.016, 0.008, 0.003), INK, "head", fuse=False)


def add_marks(b, tree):
    """The face's lit spots, where the drawing has them: over the eye, along the lip, round the hinge, down the jaw."""
    n = 0
    for x, y, L, w, a in ((474, 187, 19, 17, 0), (540, 180, 31, 19, 0), (610, 184, 18, 16, 0), (492, 246, 33, 18, 5), (590, 257, 58, 22, -8), (682, 291, 27, 22, -30), (738, 326, 24, 20, -45), (778, 372, 19, 17, -60),
                          (434, 306, 16, 15, 0), (492, 328, 20, 17, -20), (556, 354, 25, 18, -20), (634, 377, 38, 20, -10), (705, 398, 18, 16, 0),
                          (722, 480, 17, 16, 0), (669, 511, 34, 22, 35), (606, 553, 26, 20, 40), (553, 600, 20, 18, 0), (497, 646, 18, 16, 0), (440, 688, 16, 14, 0), (766, 531, 28, 20, 65), (707, 582, 18, 16, 0), (636, 618, 17, 15, 0)):
        f, u = 446 - (140 + x / 3), 330 - (200 + y / 3)
        if JT(f) - 11 < u < UB(f) + 11 and f > 45:                       # the gape is the build's own: what falls in it goes to the nearer lip
            u = UB(f) + 11 if u > (UB(f) + JT(f)) / 2 else JT(f) - 11
        for s in (1, -1):
            o = hd(f, u, 0) + HX * s * 0.4; hit = tree.ray_cast(Vector(o), Vector(-HX * s))
            if hit[0] is None:
                continue
            p, nr = np.array(hit[0]), np.array(hit[1]); q = math.radians(a)
            b.add(f"mark{n}", lens(p, nr, HF * math.cos(q) * -1 + Z * math.sin(q), L / 3 * 1.35 * SR * BIG, w / 3 * 1.35 * SR * BIG, 0.0045), LIGHT, "head", fuse=False, glow=LIGHT); n += 1
    # the gills' two long lights
    for i, L in enumerate(([(880, 275), (922, 330), (934, 395), (922, 452)], [(635, 712), (740, 676), (822, 616), (866, 548)])):
        for s in (1, -1):
            P = []
            for x, y, _ in spline([(*q, 0) for q in L], n=9):
                hit = tree.ray_cast(Vector(hd(446 - (140 + x / 3), 330 - (200 + y / 3)) + HX * s * 0.4), Vector(-HX * s))
                if hit[0] is not None:
                    P.append(np.array(hit[0]) + np.array(hit[1]) * 0.0005)
            if len(P) > 4:
                b.add(f"gill{i}{s}", outward(tube(P, np.interp(np.linspace(0, 1, len(P)), [0, 0.3, 0.7, 1], [0.0012, 0.006, 0.006, 0.0012]), seg=6, per=1)), LIGHT, "head", fuse=False, glow=LIGHT)


# ==== the two lures ==============================================================================================================
def add_lamp(b):
    P = [hd(168, 74), hd(152, 108, -2), hd(112, 142, -5), hd(66, 176, -8), hd(54, 194, -10), hd(74, 194, -12), hd(130, 176, -16), hd(208, 163, -22), hd(282, 134, -28), hd(328, 80, -32), hd(340, 30, -34)]
    R = [0.0165, 0.012, 0.0105, 0.0115, 0.012, 0.0115, 0.0105, 0.0095, 0.009, 0.0085, 0.008]
    V, F = tube(P, R, seg=9, per=5)
    L = spline(P, per=8); t = ((V[:, None] - L[None]) ** 2).sum(2).argmin(1) / (len(L) - 1)
    m = int(len(V))
    dark = outward(tube(P[:4], R[:4], seg=9, per=5)); lit = outward(tube(P[3:], R[3:], seg=9, per=4))
    b.add("stalk", dark, NAVY2, "head", fuse=False)
    b.add("stalklight", lit, LIGHT2, "head", fuse=False, glow=LIGHT2)
    c = P[-1] - Z * 0.022
    b.add("lamp", ell(c - Z * 0.008, (0.026, 0.026, 0.036), sub=3), WARM, "head", fuse=False, glow=WARM)


def add_fish(b):
    """The second lure: a small fish of light, half as large again as the drawing's, broad to both cameras."""
    o, d = px(782, 842), unit(*(-E * 1.0 - Z * 0.4)); u = unit(*(Z - d * (Z @ d))); L = 0.19
    P = lambda t, h=0.0, n=0.0: o + d * L * t + u * h + N * n
    V, F = loft([(P(t, h), N, u, w, r) for t, h, w, r in ((0.17, 0, 0.0085, 0.011), (0.34, 0.001, 0.019, 0.024), (0.55, 0.001, 0.03, 0.038), (0.74, 0, 0.031, 0.038), (0.89, -0.002, 0.023, 0.028), (0.98, -0.004, 0.011, 0.015))], seg=18, n=2.0)
    h = (V - P(0.5)) @ u
    b.add("fish", (V, F), None, "tail", tint=ramp((h + 0.036) / 0.072, [(0.0, "#7FD6E6"), (0.45, "#B4F0F6"), (1.0, WARM)]), fuse=False, glow=LIGHT)
    S = lambda pts: [(t * L, h) for t, h in pts]
    b.add("fishtail", slab(S([(0.23, 0.01), (0.12, 0.014), (-0.06, 0.056), (0.0, 0.004), (-0.1, -0.05), (0.12, -0.015), (0.23, -0.01)]), o, d, u, 0.014), LIGHT, "tail", fuse=False, glow=LIGHT)
    b.add("fishback", slab(S([(0.66, 0.03), (0.5, 0.068), (0.44, 0.058), (0.36, 0.062), (0.32, 0.016)]), o, d, u, 0.013), LIGHT, "tail", fuse=False, glow=LIGHT)
    b.add("fishvent", slab(S([(0.46, -0.028), (0.32, -0.052), (0.3, -0.012)]), o, d, u, 0.012), LIGHT, "tail", fuse=False, glow=LIGHT)
    for s in (1, -1):
        b.add(f"fishpec{s}", slab([(0, 0.012), (0.05, 0.004), (0.058, -0.014), (0.03, -0.018), (0, -0.01)], P(0.66, -0.018, 0.026 * s), unit(*(-d * 0.8 + N * s * 0.5 - u * 0.6)), u, 0.011), LIGHT2, "tail", fuse=False, glow=LIGHT2)
        n = unit(*(N * s + d * 0.25)); c = P(0.82, 0.007, 0.0275 * s)
        b.add(f"fisheye{s}", lens(c, n, d, 0.021, 0.021, 0.004), "#173048", "tail", fuse=False)
        b.add(f"fishglint{s}", lens(c + n * 0.003 + u * 0.004, n, d, 0.0075, 0.0075, 0.003), WARM, "tail", fuse=False)
    for p in b.k.parts:
        if p["name"].startswith("fish"):
            p["anchor"] = LINE[-1]
        elif p["name"].startswith(("stalk", "lamp")):
            p["anchor"] = hd(160, 80)


ROUND = [(math.cos(a), math.sin(a)) for a in np.linspace(0, 2 * math.pi, 14, endpoint=False)]


def look(u, v):
    C = np.tile(srgb("#F2FFFF"), (len(u), 1)); C[np.hypot(u, v) > 0.72] = srgb("#B9F2F6")
    return C


def gulpereel(src, out):
    k = Kit(src, coat="scales"); b = Bird(k)
    add_body(b); add_head(b)
    tree = b.skin(0.0075)
    add_marks(b, tree); add_fins(b); add_spots(b); add_lamp(b); add_fish(b)
    k.weigh = weigh
    cling(b, voxel=0.0075, smooth=4, band=0.006)
    G = []
    for s in (1, -1):
        n = unit(*(HX * s * 0.88 + HF * 0.38 + Z * 0.14)); hit = tree.ray_cast(Vector(hd(166, 57, 39 * s) + n * 0.3), Vector(-n)); p = np.array(hit[0])
        G.append((steady(k, p, n, reach=0.0022), n))

    def lay(state):
        shut = state in ("Shut", "Squeeze", "Smile")
        lay_eyes(k, state, G, (0.0265, 0.0265), ROUND, look, NAVY, LIGHT if shut else INK, rimwide=1.28, shut=1.0, line=0.17 if state == "Squeeze" else 0.24, rings=42, segs=128, lift=0.001)
    k.eye_states(lay)
    k.export(out)


if __name__ == "__main__":
    gulpereel(*args())
