# Floeguin (No. 2875 of our own, grown from Eiscue) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/floeguin.py -- <the export's Floeguin.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/galar/2875-Floeguin.jpg): Eiscue grown tall, its cube shrunk to a rough
# block of ice that is its face, icicles hanging from the chin, and the rest of the ice gone to its back: a long floe that
# lies from the nape to the tail like a sledge. A big blue penguin with a white front, leaning a little forward, long
# flippers held off its sides, a wedge of a tail, broad webbed feet, and yellow tufts that stream back from its temples.
# Skeleton: body (0, 0, 0.234), head (0, -0.01, 0.39), arm{s} (+-0.063, 0, 0.312), leg{s} (+-0.037, -0.01, 0.078).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, hull, srgb, inside, smoothstep, unit, spline, eye_look, outward, sibling, args

g = sibling("glacirune"); Bird, ramp, steady, lock = g.Bird, g.ramp, g.steady, g.lock
tone = sibling("guillotyne").tone
lick = sibling("kirinine").lick
mantle_solid = sibling("lupinacle").mantle_solid
spike = sibling("glacipincer").spike
ease = sibling("aurelias").ease

BLUE, BLUE_LT, BLUE_DK = "#3C5F86", "#5A82A8", "#2B446A"
WHITE, LILAC, LILAC_DK = "#DCE2EA", "#B7BED3", "#9AA3BF"
ICE, ICE_LT, ICE_DK, RIDGE = "#C3DCE6", "#DEEAEF", "#93B9CB", "#EAF2F5"
GOLD, GOLD_LT, GOLD_DK = "#E2B945", "#F2D56E", "#A98534"
FOOT, FOOT_DK = "#C5984F", "#94713A"
EYE, EYE_LT = "#2A445E", "#5F819C"


def loft(rows, m=36, square=2.0):
    """A closed body through level rings: (height, y of its middle, half width, half depth)."""
    R = np.array(rows, float); R = np.stack([np.interp(np.linspace(0, 1, 40), np.linspace(0, 1, 160), spline([(i, r, 0) for i, r in enumerate(R[:, c])], n=None, per=60)[np.linspace(0, 60 * (len(R) - 1), 160).astype(int), 1]) for c in range(4)], 1)
    a = np.linspace(0, 2 * math.pi, m, endpoint=False); e = 2 / square; X, Y = np.sign(np.cos(a)) * np.abs(np.cos(a)) ** e, np.sign(np.sin(a)) * np.abs(np.sin(a)) ** e
    V = np.vstack([np.stack([rx * X, y + ry * Y, np.full(m, z)], 1) for z, y, rx, ry in R] + [[(0, R[0, 1], R[0, 0]), (0, R[-1, 1], R[-1, 0])]]); n = len(R)
    F = [[i * m + j, i * m + (j + 1) % m, i * m + m + (j + 1) % m, i * m + m + j] for i in range(n - 1) for j in range(m)] + [[n * m, (j + 1) % m, j] for j in range(m)] + [[n * m + 1, n * m - m + j, n * m - m + (j + 1) % m] for j in range(m)]
    return outward((V, F))


TRUNK = [(0.068, 0.018, 0.03, 0.03), (0.082, 0.012, 0.088, 0.078), (0.128, 0.0, 0.119, 0.104), (0.18, -0.012, 0.127, 0.112), (0.24, -0.021, 0.124, 0.113), (0.32, -0.027, 0.107, 0.101), (0.39, -0.033, 0.086, 0.082), (0.44, -0.038, 0.07, 0.068), (0.475, -0.042, 0.05, 0.05)]
AX = lambda z: np.interp(z, [r[0] for r in TRUNK], [r[1] for r in TRUNK])


def add_body(b):
    k = b.k
    k.add("trunk", loft(TRUNK), BLUE, "body")
    k.add("neck", tube([(0, -0.034, 0.43), (0, -0.046, 0.49), (0, -0.062, 0.55)], [0.066, 0.053, 0.05]), BLUE, "head")
    k.add("tail", outward((lambda q: (q[0] * np.array([1.0, 1, 1]), q[1]))(tube([(0.0, 0.06, 0.13), (0.008, 0.12, 0.108), (0.018, 0.18, 0.08), (0.026, 0.225, 0.062)], [0.07, 0.05, 0.028, 0.009]))), BLUE, "body")
    k.add("thigh", ell((0.062, 0.0, 0.092), (0.054, 0.06, 0.05)), LILAC, "leg{s}", mirror=True)
    # the white front, its border told in degrees round the body's own middle
    def round_(P):
        return np.degrees(np.arctan2(np.abs(P[:, 0]), -(P[:, 1] - AX(P[:, 2])))) - np.interp(P[:, 2], [0.03, 0.07, 0.1, 0.16, 0.24, 0.34, 0.4, 0.43, 0.445, 0.455, 0.46], [150, 128, 104, 84, 73, 67, 62, 52, 40, 20, -30])
    front = lambda P: inside(round_(P) * 0.0016, 0.0024)
    k.paint(lambda P: 0.6 * smoothstep(0.0, 0.06, P[:, 1] - AX(P[:, 2])) + 0.4 * smoothstep(0.2, 0.08, P[:, 2]), BLUE_DK, on=["trunk", "tail"])
    k.paint(lambda P: 0.5 * smoothstep(0.44, 0.52, P[:, 2]), BLUE_DK, on=["neck"])
    k.paint(front, WHITE, on=["trunk", "neck", "thigh"])
    k.paint(lambda P: front(P) * smoothstep(0.17, 0.115, P[:, 2] + 0.02 * np.cos(P[:, 0] * 30)), LILAC, on=["trunk", "thigh"])
    k.paint(lambda P: front(P) * 0.8 * smoothstep(0.416, 0.44, P[:, 2]), LILAC, on=["trunk", "neck"])
    k.paint(lambda P: 0.7 * smoothstep(0.085, 0.055, P[:, 2]) * inside(P[:, 1] - 0.06, 0.01), LILAC_DK, on=["thigh"])


def add_feet(b):
    o = np.array([0.066, -0.02, 0.0]); tips = []
    for i, (q, L) in enumerate(((-26, 0.078), (6, 0.088), (38, 0.076))):                 # three toes and the web between them
        a = math.radians(q); d = np.array([math.sin(a), -math.cos(a), 0]); P = [o - d * 0.006 + (0, 0, 0.024), o + d * L * 0.42 + (0, 0, 0.0205), o + d * L * 0.8 + (0, 0, 0.0135), o + d * L + (0, 0, 0.0085)]; tips.append(o + d * L * 0.93)
        V, F = tube(P, [0.0185, 0.016, 0.0128, 0.0075], seg=12, per=4); w = smoothstep(-0.1, 0.9, (V[:, 2] - 0.004) / 0.03)[:, None]; b.add(f"toe{i}", outward((V * np.array([1, 1, 1.0]), F)), None, "leg{s}", tint=srgb(FOOT_DK) * (1 - w) + srgb(FOOT) * w, fuse=False, mirror=True, surface="scales")
    for i in (0, 1):
        p, q = tips[i], tips[i + 1]; c = (p + q) / 2 + (o - (p + q) / 2) * 0.16; P = [o + (0, 0, 0.022), o + (0, 0, 0.004)] + [np.array([x[0], x[1], z]) for x, z in ((p, 0.0105), (p, 0.002), (c, 0.0125), (c, 0.002), (q, 0.0105), (q, 0.002))]
        V = np.array(P); b.add(f"web{i}", outward((V, [[0, 2, 4], [0, 4, 6], [1, 5, 3], [1, 7, 5], [2, 3, 5, 4], [4, 5, 7, 6], [0, 1, 3, 2], [0, 6, 7, 1]])), "#A9803F", "leg{s}", fuse=False, mirror=True, surface="scales")
    b.k.add("ankle", outward(tube([(0.063, -0.004, 0.066), (0.065, -0.012, 0.036), (0.066, -0.028, 0.022)], [0.027, 0.025, 0.021], seg=14)), FOOT, "leg{s}", fuse=False, mirror=True, surface="scales")
    for i in range(9):                                                               # the ragged hem of its feathers over the ankle
        a = 2 * math.pi * i / 9 + 0.2; o = np.array([math.sin(a), -math.cos(a), 0])
        b.add(f"hem{i}", lock(np.array([0.0625, -0.003, 0.066]) + o * 0.024, o * 0.22 + np.array([0, 0, -1]), 0.03 + 0.005 * (i % 2), 0.025, 0.012, up=o, flick=0.06), (LILAC, LILAC_DK)[i % 2], "leg{s}", fuse=False, mirror=True, surface="fur")


def add_flippers(b):
    L = spline([(0.05, -0.024, 0.428), (0.106, -0.03, 0.345), (0.138, -0.034, 0.25), (0.158, -0.034, 0.16), (0.172, -0.03, 0.075)], n=30); t = np.linspace(0, 1, 30); T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    n0 = unit(0.86, -0.5, 0.2); W = np.interp(t, [0, 0.15, 0.35, 0.6, 0.82, 0.94, 1], [0.014, 0.034, 0.05, 0.048, 0.037, 0.023, 0.006]); H = np.interp(t, [0, 0.2, 0.6, 1], [0.014, 0.021, 0.0145, 0.005]); a = np.linspace(0, 2 * math.pi, 18, endpoint=False); V, C = [], []
    for i in range(30):
        n = unit(*(n0 - T[i] * (n0 @ T[i]))); s = np.cross(n, T[i]); q = np.cos(a); r = np.sin(a)
        V.append(L[i] + np.outer(q * W[i], s) + np.outer(np.sign(r) * np.abs(r) ** 0.8 * H[i], n))
        lead = s[1] * q                                                             # the edge that looks ahead is lit, the hind one dark
        C.append(srgb(BLUE) + (srgb(BLUE_LT) - srgb(BLUE)) * smoothstep(0.5, 0.95, -lead)[:, None] * 0.8 + (srgb(BLUE_DK) - srgb(BLUE)) * (0.7 * smoothstep(0.1, 0.9, lead) + 0.5 * smoothstep(0.75, 1, t[i]) + 0.6 * smoothstep(0.1, -0.7, r))[:, None].clip(0, 1))
    m = 18; V, C = np.vstack(V + [[L[0], L[-1] + T[-1] * 0.004]]), np.vstack(C + [[srgb(BLUE), srgb(BLUE_DK)]]); N = 30 * m
    F = [[i * m + j, i * m + (j + 1) % m, i * m + m + (j + 1) % m, i * m + m + j] for i in range(29) for j in range(m)] + [[N, (j + 1) % m, j] for j in range(m)] + [[N + 1, N - m + j, N - m + (j + 1) % m] for j in range(m)]
    b.add("flipper", outward((V, F)), None, "arm{s}", tint=np.clip(C, 0, 1), fuse=False, mirror=True, surface="skin")


# ---- the ice -------------------------------------------------------------------------------------------------------------
def block():
    """The rough block that is its face: two broad faces that meet in a ridge before, flat on top, undercut behind."""
    P = [(0.0, -0.112, 0.657), (0.044, -0.098, 0.655), (-0.044, -0.1, 0.654), (0.066, -0.05, 0.652), (-0.064, -0.05, 0.655), (0.05, -0.018, 0.648), (-0.05, -0.02, 0.65)]
    for z, rows in ((0.632, ((0, -0.18), (0.05, -0.158), (0.084, -0.106), (0.088, -0.05), (0.07, -0.014))), (0.58, ((0, -0.193), (0.054, -0.165), (0.09, -0.108), (0.088, -0.046), (0.066, -0.022))), (0.532, ((0, -0.182), (0.048, -0.158), (0.08, -0.106), (0.066, -0.062))), (0.512, ((0, -0.16), (0.036, -0.142), (0.052, -0.1)))):
        for i, (x, y) in enumerate(rows):
            P += [(x, y, z + 0.004 * math.sin(i * 2 + z * 90)), (-x * 0.98, y + 0.003 * math.sin(i * 3), z - 0.004 * math.sin(i * 2.6 + z * 70))]
    return hull(P, merge=7.0)


def add_head(b):
    k = b.k
    V, F = block(); k.add("ice", (V, F), ICE, "head", surface="shell")
    k.paint(lambda P: 0.85 * smoothstep(0.622, 0.65, P[:, 2]), ICE_LT, on=["ice"]); k.paint(lambda P: 0.75 * smoothstep(0.545, 0.518, P[:, 2]), ICE_DK, on=["ice"])
    k.paint(lambda P: 0.55 * smoothstep(-0.075, -0.03, P[:, 1]) * inside(0.02 - np.abs(P[:, 0]), 0.01), ICE_DK, on=["ice"])
    k.paint(lambda P: 0.75 * inside(np.abs(P[:, 0]) - 0.0035, 0.003) * inside(P[:, 1] + 0.15, 0.006) * inside(0.53 - P[:, 2], 0.006), RIDGE, on=["ice"])
    metal = ("#B4D6E3", ICE_LT, "#84B0C6")
    for i, (x, y, z, L, w) in enumerate(((-0.008, -0.166, 0.522, 0.125, 0.0175), (0.018, -0.158, 0.522, 0.066, 0.0125), (-0.036, -0.148, 0.522, 0.07, 0.013), (0.052, -0.118, 0.524, 0.044, 0.0125), (0.036, -0.138, 0.52, 0.034, 0.01), (-0.06, -0.112, 0.526, 0.038, 0.0115))):
        spike(b, f"icicle{i}", (x, y, z), (0.03 * math.sin(i * 2.0), 0.0, -1), L, w, metal, "head", seed=i + 4, k=6, sink=0.12, mid=0.5)


def add_floe(b):
    """The floe down its back: a slab of flat broken faces from the nape to over the tail, broader than the body it lies on."""
    outer = spline([(-0.004, 0.602, 0), (0.056, 0.578, 0), (0.106, 0.5, 0), (0.152, 0.406, 0), (0.184, 0.31, 0), (0.197, 0.21, 0), (0.184, 0.15, 0), (0.156, 0.118, 0)], n=8)[:, :2]
    inner = spline([(-0.03, 0.566, 0), (-0.024, 0.51, 0), (0.0, 0.45, 0), (0.03, 0.37, 0), (0.06, 0.29, 0), (0.08, 0.215, 0), (0.1, 0.16, 0), (0.125, 0.125, 0)], n=8)[:, :2]
    half = np.interp(np.linspace(0, 1, 8), [0, 0.12, 0.3, 0.5, 0.68, 0.84, 0.94, 1], [0.052, 0.092, 0.124, 0.137, 0.136, 0.118, 0.085, 0.045]); rs = np.random.RandomState(2875)
    ring = [(-1.0, 0.3), (-0.93, 0.72), (-0.55, 0.96), (0.02, 1.03), (0.5, 0.97), (0.92, 0.74), (1.0, 0.3), (0.75, -0.02), (0.0, -0.1), (-0.75, -0.02)]
    G = np.zeros((8, len(ring), 3))
    for i in range(8):
        for j, (a, d) in enumerate(ring):
            q = inner[i] + (outer[i] - inner[i]) * (d + (0.075 * rs.randn() if 0 < j < 6 else 0)); w = half[i] * (1 + (0.05 * rs.randn() if j < 7 else 0))
            G[i, j] = (a * w + 0.008 * rs.randn() * (j < 7), q[0], q[1] + 0.009 * rs.randn() * (0 < i < 7 and j < 7))
    top, side = ("#D6E6EC", "#E2ECF0", "#B9D2DD"), ("#B4D2DE", "#D3E4EB", "#98BBCC")
    (V, F), C = mantle_solid(G, [side, top, top, top, top, side, side, side, side, side], closed=False); f = np.repeat(rs.uniform(0.93, 1.05, len(V) // 3 + 9), 3)[:len(V), None]
    b.add("floe", (V, F), None, "body", tint=np.clip(C * f, 0, 1), fuse=False, surface="shell")


def add_crest(b):
    """The yellow tufts that spring from behind each temple and stream back, a few thick locks and their flicks."""
    rows = [([(0.07, -0.035, 0.612), (0.096, 0.03, 0.634), (0.115, 0.1, 0.624), (0.124, 0.17, 0.604), (0.132, 0.228, 0.622)], [0.015, 0.0205, 0.0175, 0.0105, 0.0012], GOLD, 0),
            ([(0.072, -0.03, 0.6), (0.1, 0.03, 0.612), (0.12, 0.092, 0.588), (0.13, 0.15, 0.55), (0.138, 0.2, 0.534)], [0.014, 0.018, 0.015, 0.009, 0.0012], "#D2A83E", 0),
            ([(0.066, -0.035, 0.624), (0.084, 0.02, 0.652), (0.1, 0.076, 0.655), (0.112, 0.13, 0.672)], [0.012, 0.0155, 0.011, 0.0012], GOLD_LT, 0),
            ([(0.092, 0.03, 0.622), (0.122, 0.1, 0.612), (0.14, 0.15, 0.62), (0.15, 0.185, 0.645)], [0.008, 0.0125, 0.0085, 0.0012], GOLD_LT, 0),
            ([(0.08, 0.0, 0.602), (0.112, 0.05, 0.588), (0.128, 0.09, 0.556), (0.134, 0.115, 0.528)], [0.009, 0.0125, 0.0085, 0.0012], GOLD_DK, 0),
            ([(0.055, -0.035, 0.63), (0.06, 0.012, 0.665), (0.072, 0.05, 0.672), (0.092, 0.088, 0.664)], [0.009, 0.0115, 0.0075, 0.0012], GOLD, 0)]
    for i, (P, r, col, _) in enumerate(rows):
        for s in (1, -1):
            Q = np.array(P) * np.array([s, 1, 1]); Q[:, 1] = Q[0, 1] + (Q[:, 1] - Q[0, 1]) * (1.0 if s > 0 else 0.86); V, F = lick(Q, r, (0.35 * s, 0, 1), 0.62)
            z = np.interp(V[:, 1], [Q[0, 1], Q[0, 1] + 0.05], [0.72, 1.0])[:, None]; b.add(f"tuft{i}{s}", (V, F), None, "head", tint=np.clip(srgb(col) * z, 0, 1), fuse=False, surface="fur")


def floeguin(src, dest):
    k = Kit(src, coat="skin"); b = Bird(k)
    add_body(b); add_feet(b); add_flippers(b); add_head(b); add_floe(b); add_crest(b)
    b.build(voxel=0.005, smooth=3, band=0.004, wband=0.045); ease(k.ob, {"arm": 0.55})
    E = []
    from mathutils.bvhtree import BVHTree
    P, F, _ = k.surfaces[k.name]; tree = BVHTree.FromPolygons(P.tolist(), F)
    for s in (1, -1):
        n = unit(0.5 * s, -0.86, 0.04); h = tree.ray_cast(Vector(np.array([0.046 * s, -0.168, 0.588]) + n * 0.1), Vector(-n)); E.append((steady(k, np.array(h[0]), n, reach=0.002), n))
    def look(u, v):
        r = np.hypot(u, v); t = np.clip(0.35 - 0.7 * v, 0, 1)[:, None]; c = srgb(EYE) * (1 - t) + srgb(EYE_LT) * t; c[r > 0.84] = srgb("#1A2C40"); c[np.hypot((u + 0.12) / 0.4, (v - 0.46) / 0.27) < 1] = srgb("#F6FAFC"); return c
    def lay(state):
        f = eye_look(state, look, srgb(ICE), srgb("#2A445E"), line=0.17)
        for s, (p, n) in zip((1, -1), E):
            h = (0.0155, 0.0215) if state in ("Open", "Fierce") else (0.02, 0.0215); k.decal(p, n, h, f if s > 0 else (lambda u, v: f(-u, v)), eps=0.0028, rings=24, segs=72)
    k.eye_states(lay)
    k.export(dest)


if __name__ == "__main__":
    floeguin(*args())
