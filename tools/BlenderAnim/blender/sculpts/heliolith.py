# Heliolith (No. 2338 of our own, grown from Solrock) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/heliolith.py -- <the export's Heliolith.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/hoenn/2338-Heliolith.jpg) and its three views: Solrock with twice its points
# and a corona: a ball of split orange rock with sixteen rays of the same rock round it, eight long and eight short; a
# seam of dark rock across its face, between the brow and the jaw, and a second one lower round its side, both going on
# behind; in the upper one two slanted eyes of light, and small coals glowing further round; behind the rays a ring of
# flame that gives its own light, all its tongues leaning one way.
# The skeleton is Solrock's, larger: body and rays both at (0, 0, 0.38).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, srgb, inside, smoothstep, unit, outward, hull, sibling, args

iron = sibling("ironwyrm")                            # flat-faced rock, a colour to a face
steady, lay_eyes = sibling("tripluma").steady, sibling("pincerex").lay_eyes
glass, states = sibling("raitenko").glass, sibling("raitenko").states

ROCK, ROCK_LIGHT, ROCK_DARK, CLEFT = "#CF6B2C", "#E68D3A", "#A84B24", "#6E2F1A"
BAND, GRAIN = "#322826", "#4A3A33"
LIT, FIRE, EMBER = "#FFE88C", "#FC7A1C", "#DD5C1C"

C = np.array([0.0, 0.0, 0.38])
BR = 0.147


# ---- the ball ----------------------------------------------------------------------------------------------------------------
# the seams in degrees: (round from the front toward +X, lower edge, upper edge)
SEAM = [(-180, 1, 21), (-110, 0, 20), (-69, -5, 19), (-44, -13, 18), (-30, -17, 13), (-14, -20, 5), (0, -21, -3), (14, -20, 5), (30, -17, 13), (44, -13, 18), (60, 1, 23), (80, 9, 28), (111, 12, 30), (145, 8, 27), (180, 1, 21)]
LOW = [(14, -78, -66), (36, -66, -45), (59, -51, -27), (80, -42, -20), (111, -31, -12), (160, -29, -9), (210, -33, -15), (245, -36, -24), (265, -31, -31)]


def rough(a, seed):
    """A broken edge: a few degrees up and down in straight runs."""
    rs = np.random.RandomState(seed); x = np.linspace(-180, 180, 41); y = rs.uniform(-2.6, 2.6, 41); y[-1] = y[0]
    return np.interp(a, x, y)


def band(D):
    """How deep in a seam each direction lies, in degrees (above nought: in it)."""
    a = np.degrees(np.arctan2(D[:, 0], -D[:, 1])); e = np.degrees(np.arcsin(np.clip(D[:, 2], -1, 1)))
    x, lo, hi = np.array(SEAM, float).T
    one = np.minimum(e - np.interp(a, x, lo) - rough(a, 1), np.interp(a, x, hi) + rough(a, 2) - e)
    x, lo, hi = np.array(LOW, float).T; q = np.where(a < 0, a + 360, a)
    two = np.minimum(e - np.interp(q, x, lo) - 0.7 * rough(a, 3), np.interp(q, x, hi) + 0.7 * rough(a, 4) - e)
    return np.maximum(one, np.where((q > 20) & (q < 265), two, -99))


_rs = np.random.RandomState(2338)
_i = np.arange(34) + 0.5; _p = np.arccos(1 - 2 * _i / 34); _t = math.pi * (1 + 5 ** 0.5) * _i
CUTS = np.stack([np.cos(_t) * np.sin(_p), np.sin(_t) * np.sin(_p), np.cos(_p)], 1) + _rs.normal(size=(34, 3)) * 0.16
CUTS /= np.linalg.norm(CUTS, axis=1, keepdims=True)
FAR = _rs.uniform(0.93, 0.99, 34); TONE = _rs.uniform(0, 1, 34)


def slabs(D):
    """The ball cut by planes: how far out it goes each way, whose plane that is, and how near the next one's edge is."""
    D = D + 0.017 * np.stack([np.sin(17 * D[:, 2] + 9 * D[:, 1]), np.sin(15 * D[:, 0] + 11 * D[:, 2] + 2), np.sin(19 * D[:, 0] - 8 * D[:, 1] + 1)], 1) + 0.005 * np.stack([np.sin(47 * D[:, 2]), np.sin(41 * D[:, 0] + 1), np.sin(43 * D[:, 1] + 2)], 1)   # no edge runs straight
    s = np.maximum(D @ CUTS.T, 1e-3) / FAR[None]; o = np.argsort(-s, axis=1)[:, :2]; g = np.arange(len(D))
    return 1 / np.maximum(s[g, o[:, 0]], 0.9), o[:, 0], s[g, o[:, 0]] - s[g, o[:, 1]]


def add_ball(b):
    def shape(V):
        D = V / np.linalg.norm(V, axis=1, keepdims=True); r, _, gap = slabs(D); r = np.minimum(r, 1.035)
        rock = r - 0.02 * inside(gap - 0.02, 0.02)
        a = np.arctan2(D[:, 0], -D[:, 1])
        grain = 0.93 + 0.006 * np.sin(70 * D[:, 2] + 5 * np.sin(3 * a) + 9 * a)
        m = smoothstep(-0.8, 1.2, band(D))
        return D * (rock * (1 - m) + grain * m)[:, None]
    b.add("ball", ell(C, (BR, BR, BR), deform=shape, sub=6), ROCK, "body")
    def of(P):
        D = P - C; return D / np.maximum(np.linalg.norm(D, axis=1, keepdims=True), 1e-9)
    def tone(P):
        D = of(P); _, i, _ = slabs(D); return TONE[i] + 0.55 * CUTS[i, 2] - 0.18 * CUTS[i, 1]
    b.paint(lambda P: smoothstep(0.62, 0.7, tone(P)), ROCK_LIGHT)
    b.paint(lambda P: 1 - smoothstep(0.2, 0.28, tone(P)), ROCK_DARK)
    b.paint(lambda P: 0.85 * inside(slabs(of(P))[2] - 0.009, 0.009), CLEFT)
    b.paint(lambda P: smoothstep(-2.2, -0.6, band(of(P))), CLEFT)
    b.paint(lambda P: smoothstep(-0.5, 0.7, band(of(P))), BAND)
    def grain(P):
        D = of(P); a = np.arctan2(D[:, 0], -D[:, 1])
        return 0.8 * smoothstep(0.35, 0.8, np.sin(70 * D[:, 2] + 5 * np.sin(3 * a) + 9 * a)) * smoothstep(1.5, 4, band(D))
    b.paint(grain, GRAIN)


def add_coals(b):
    """Small lights in the seams, less than the eyes: two before, and dull ones behind."""
    for i, (a, e, w, h, lit) in enumerate(((61, 11, 0.0165, 0.0095, 1), (55, -40, 0.0145, 0.0085, 1), (128, 19, 0.02, 0.014, 0), (172, 12, 0.012, 0.0085, 0), (215, 8, 0.019, 0.0135, 0), (146, -20, 0.0125, 0.0095, 0), (190, -20, 0.021, 0.0145, 0))):
        a, e = math.radians(a), math.radians(e); d = np.array([math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)])
        x = unit(*np.cross((0, 0, 1.0), d)); y = np.cross(d, x); s = math.radians(16 if lit else 25 * (-1) ** i); x, y = x * math.cos(s) + y * math.sin(s), y * math.cos(s) - x * math.sin(s)
        c = C + d * BR * 0.93; n = 10 if lit else 6; ring = []
        for j in range(n):
            q = 2 * math.pi * j / n + 0.2
            g = 1.0 if not lit else 1 / (abs(math.cos(q)) + abs(math.sin(q))) ** 0.55
            ring.append((math.cos(q) * g, math.sin(q) * g))
        pts = [c + x * u * w * f + y * v * h * f + d * o for f, o in ((1.15, -0.006), (1.0, 0.004), (0.55, 0.0075)) for u, v in ring]
        V, F = hull(pts, merge=1)
        g = np.clip(np.linalg.norm(np.stack([(V - c) @ x / w, (V - c) @ y / h], 1), axis=1), 0, 1)[:, None]
        tint = srgb("#FFC45C") * (1 - g) + srgb("#F07A20") * g if lit else srgb("#E8772A") * (1 - 0.35 * g)
        b.add(f"coal{i}", (V, F), None, "body", tint=tint, fuse=False, **({"glow": "#F07A20"} if lit else {}))


# ---- the rays ------------------------------------------------------------------------------------------------------------------
def add_rays(b):
    rock = iron.Rocks(b.k); rs = np.random.RandomState(16)
    Y = np.array([0, 1.0, 0])
    def ray(name, ang, tip, root, wide, deep, y0, lean, chips):
        a = math.radians(ang); d = np.array([math.cos(a), 0, math.sin(a)]); s = np.array([-math.sin(a), 0, math.cos(a)])
        o = C + Y * y0; up = max(d[2], 0) + 0.4 * max(d[0], 0)
        cols = (ROCK, ROCK_LIGHT, "#DB7A32") if up > 0.5 else (ROCK, "#BC5E2A", ROCK_DARK) if d[2] < -0.3 else (ROCK, "#DB7A32", "#BC5E2A")
        at = lambda r, w, t: o + d * r + s * w + Y * (t + lean * (r - root))
        pts = []
        for r, f in ((root, 1.0), (root + (tip - root) * 0.42, 0.66)):
            for j in range(6):
                q = math.pi / 3 * j + 0.35
                pts.append(at(r + rs.uniform(-0.01, 0.01), math.cos(q) * wide * f * rs.uniform(0.86, 1.08), math.sin(q) * deep * f * rs.uniform(0.86, 1.08)))
        pts += [at(root + (tip - root) * 0.8, 0.22 * wide * rs.uniform(0.8, 1.2) * g, h * deep * 0.24) for g, h in ((1, 0.6), (-1, -0.6), (0.2, 1), (-0.2, -1))]
        pts += [at(tip, 0.003 * g, 0.002 * g) for g in (1, -1)]
        rock(name, pts, cols, "rays", merge=9, wild=0.08)
        for c, (r0, r1, w, side, t) in enumerate(chips):           # slabs split off its root, each lying against it
            q = [at(root + (tip - root) * r, w0 * wide * side + e * wide * w * g, t * deep + 0.42 * deep * h) for r, w0, g in ((r0, 0.55, 1.0), (r0 + (r1 - r0) * 0.6, 0.4, 0.75)) for e in (-1, 1) for h in (-1, 1)]
            q.append(at(root + (tip - root) * r1, 0.22 * wide * side, t * deep * 0.5))
            rock(f"{name}c{c}", q, cols, "rays", merge=4, wild=0.12)
    for i in range(8):
        a = 45 * i
        up = i % 4 == 2; slant = i % 2
        tip = 0.303 if up else 0.284 if not slant else 0.292
        ray(f"ray{i}", a + rs.uniform(-2, 2), tip, 0.112, 0.046, 0.043, -0.02 if slant else 0.0, 0.05 if slant else 0.0,
            ((-0.05, 0.5, 0.36, 1, -0.62), (-0.05, 0.34, 0.4, -1, -0.7), (0.0, 0.42, 0.36, -1, 0.65)))
        ray(f"short{i}", a + 22.5 + rs.uniform(-2.5, 2.5), 0.248 + 0.012 * (i in (0, 3, 4, 7)), 0.118, 0.028, 0.028, 0.016, 0.0, ((-0.05, 0.45, 0.42, (-1) ** i, -0.6),))


# ---- the corona ---------------------------------------------------------------------------------------------------------------
# where each leaves the ring, how far out it goes, how wide it is there, in degrees
TONGUES = [(6, 0.23, 7), (19, 0.268, 12), (33, 0.238, 6), (50, 0.292, 15), (68, 0.246, 7), (88, 0.232, 9), (107, 0.264, 11), (119, 0.24, 6), (141, 0.272, 14), (158, 0.236, 6), (176, 0.262, 11), (197, 0.23, 8), (212, 0.27, 13), (227, 0.244, 6), (249, 0.262, 12), (262, 0.234, 6), (283, 0.28, 14), (300, 0.24, 7), (318, 0.232, 8), (337, 0.274, 13), (350, 0.242, 6)]


def add_corona(b):
    n, m = 456, 9; th = np.linspace(0, 360, n, endpoint=False)
    edge = np.full(n, 0.22) + 0.004 * np.sin(np.radians(7 * th))
    for a, r, w in TONGUES:
        d = np.abs((th - a + 180) % 360 - 180)
        edge = np.maximum(edge, 0.218 + (r + 0.013 - 0.218) * np.clip(1 - d / w, 0, 1) ** 1.5)
    inner = 0.166 + 0.005 * np.sin(np.radians(9 * th)) + 0.003 * np.sin(np.radians(17 * th + 40))
    u = np.linspace(0, 1, m); r = inner[:, None] + (edge - inner)[:, None] * u[None]
    q = np.radians(th[:, None] + 235 * np.clip(r - 0.218, 0, 1) ** 1.12)                      # the tongues lean one way round
    y0 = 0.06 + 0.004 * np.sin(np.radians(5 * th))[:, None]
    half = 0.0085 * np.sqrt(np.clip(1 - (2 * u - 1) ** 6, 0, 1))[None] * np.clip((edge[:, None] - r + 0.012) / 0.03, 0.25, 1) + 0.0008
    top = np.stack([C[0] + r * np.cos(q), y0 - half, C[2] + r * np.sin(q)], -1).reshape(-1, 3); low = top + np.stack([np.zeros((n, m)), 2 * half, np.zeros((n, m))], -1).reshape(-1, 3)
    N = n * m; F = []
    for i in range(n):
        j = (i + 1) % n
        for c in range(m - 1):
            F += [[i * m + c, i * m + c + 1, j * m + c + 1, j * m + c], [N + i * m + c, N + j * m + c, N + j * m + c + 1, N + i * m + c + 1]]
        F += [[i * m, j * m, N + j * m, N + i * m], [i * m + m - 1, N + i * m + m - 1, N + j * m + m - 1, j * m + m - 1]]
    k = np.interp(r, [0.161, 0.172, 0.188, 0.21, 0.237, 0.297], [0.55, 0.15, 0, 0.12, 0.62, 1.0])
    k = np.maximum(k, 0.55 * smoothstep(0.012, 0.0, edge[:, None] - r)).reshape(-1, 1)
    c = np.stack([np.interp(k[:, 0], [0, 0.35, 1], [srgb(h)[i] for h in ("#FFEB9A", "#FDB650", "#F07A26")]) for i in range(3)], 1)
    b.add("corona", outward((np.vstack([top, low]), F)), None, "rays", tint=np.vstack([c, c]), fuse=False, glow="#FFA53C")


# ---- the eyes -----------------------------------------------------------------------------------------------------------------
SLANT = [(-1.0, -0.5), (-0.6, 0.1), (-0.1, 0.62), (0.45, 0.9), (1.0, 0.98), (0.88, 0.3), (0.5, -0.38), (0.0, -0.8), (-0.5, -0.86)]


def look(u, v):
    r = np.hypot((u - 0.02) / 0.95, (v - 0.02) / 0.85)
    k = np.stack([np.interp(r, [0, 0.45, 0.7, 0.98, 1.15], [srgb(h)[i] for h in ("#FFF6C4", LIT, "#FFB53C", FIRE, EMBER)]) for i in range(3)], 1)
    return k


def add_eyes(b):
    k = b.k; a, e = math.radians(27), math.radians(-2.5)
    d = np.array([math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)]); p = C + d * BR * 0.93; n = unit(d[0] * 0.95, d[1], d[2])
    E = [(steady(k, p * (s, 1, 1), n * (s, 1, 1), reach=0.0016), n * (s, 1, 1)) for s in (1, -1)]
    half = (0.0375, 0.0215)
    def lay(state):
        lay_eyes(k, state, E, half, SLANT, look, BAND, EMBER, rimwide=1.18, shut=1.0, line=0.24, rings=32, segs=104)
        glass(b, state, E, half, SLANT, look, scale=0.88, lift=0.0095)
        for q in k.parts:                                       # its glass goes on a head, which this skeleton has not
            q["bone"] = "body"
    states(b, lay)


def heliolith(src, out):
    k = Kit(src, coat="shell"); b = iron.g.Bird(k)
    add_ball(b)
    add_coals(b)
    add_rays(b)
    add_corona(b)
    b.build(voxel=0.0034, smooth=1, band=0.004)
    add_eyes(b)
    k.export(out)


if __name__ == "__main__":
    heliolith(*args())
