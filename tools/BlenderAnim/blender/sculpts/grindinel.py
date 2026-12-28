# Grindinel (Carpathia No. 10112, Ice / Electric) sculpted again from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/grindinel.py -- <the export's Grindinel.glb> <out.glb>
# From its picture (docs/art/reference/gemini/carpathia/10112-Grindinel.jpg) and its brief (CP-dex-2b, "112"): a hailstorm
# in a heap. One smooth great hailstone with two lit eyes, and packed round it lumpy, dented ones of every size, pale blue
# ice with a deeper blue in its shade and white on its crowns alone; frost grows on them, icicles hang under them, and
# forked sparks of cyan and yellow leap from stone to stone across the dark between them, before and behind. Broken chips
# of ice drift round it in a loose ring.
#
# It is laid out in the picture's own pixels on the plane the front camera sees (at: its x and y, and how far toward that
# camera). Every stone is a loose mesh with its colours in its own points, lit from the upper left of whichever camera sees
# it and darker where it meets a neighbour; the middle stone alone is fused, for the eyes to lie on.
#
# The skeleton: body (0, 0, 0.391), ring (0, -0.03, 0.391).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, hull, srgb, inside, smoothstep, unit, spline, outward, sibling, args

m_ = sibling("murgila"); ramp, mix, tint, build = m_.ramp, m_.mix, m_.tint, m_.build
steady, lay_eyes = sibling("tripluma").steady, sibling("pincerex").lay_eyes

CROWN, LIT, BODY, SHADE, DEEP, GAP = "#D5E6F0", "#B0D1E6", "#89B6D8", "#5F8EBF", "#3B649B", "#14233F"
SMOOTH = "#BAD8E9"                                                                             # the middle stone, and its lids
CYAN, YELLOW, INK = "#3FDCF6", "#FFE45A", "#14233F"
E, N, UP = np.array((0.8525, 0.5227, 0)), np.array((0.5227, -0.8525, 0)), np.array((0, 0, 1.0))
Q = 0.0009                                                                                     # a pixel of the picture


def at(x, y, d=0.0):
    """A place of the picture, so far (px) toward the front camera."""
    return E * (x - 492) * Q + UP * (0.391 + (510 - y) * Q) + N * d * Q


# x, y, depth, half its width, height and depth (px), seed, its dents (degrees across toward the viewer's right, degrees up, size), fineness
FRONT = [("a", 412, 312, 14, 108, 96, 94, 3, [(-30, 16, 0.22), (24, 28, 0.17), (150, 10, 0.24), (205, -20, 0.16)], 5),
         ("d", 672, 376, 20, 92, 95, 88, 5, [(-26, 30, 0.2), (18, -26, 0.2), (170, 14, 0.24)], 5),
         ("f", 698, 592, 10, 103, 112, 98, 8, [(-16, 28, 0.17), (24, -24, 0.24), (-30, -16, 0.18), (160, 0, 0.22), (205, 30, 0.16)], 5),
         ("i", 386, 668, 20, 85, 80, 80, 12, [(24, -20, 0.27), (-16, -10, 0.17), (165, 5, 0.24)], 5),
         ("j", 304, 532, 4, 69, 87, 76, 15, [(12, 34, 0.24), (-24, -6, 0.18), (175, 12, 0.26)], 5),
         ("g", 555, 690, 38, 69, 65, 62, 21, [(-8, -34, 0.27), (30, -20, 0.2), (170, 0, 0.24)], 5),
         ("h", 495, 744, -26, 70, 60, 70, 26, [(-6, -22, 0.22), (160, 10, 0.24)], 4),
         ("b", 572, 301, -34, 54, 53, 58, 31, [(10, 24, 0.24)], 4), ("k", 338, 432, -28, 48, 50, 56, 35, [(-20, 10, 0.24)], 4),
         ("e", 748, 468, -34, 48, 50, 58, 38, [(24, 10, 0.24)], 4), ("m", 634, 676, -4, 42, 42, 48, 44, [], 4),
         ("p", 555, 326, 62, 34, 32, 32, 51, [], 4), ("q", 628, 636, 80, 21, 19, 18, 54, [], 3), ("r", 778, 573, 50, 18, 14, 15, 57, [], 3)]
BACK = [("s", 446, 452, -112, 108, 100, 90, 61, [(168, 12, 0.22), (205, -14, 0.2)], 5), ("t", 592, 566, -122, 96, 100, 86, 66, [(172, 22, 0.2), (204, -18, 0.24)], 5),
        ("u", 612, 396, -108, 74, 72, 74, 71, [(176, 8, 0.24), (212, 28, 0.17)], 5), ("v", 432, 604, -116, 84, 80, 76, 75, [(172, -10, 0.24), (206, 22, 0.17)], 5),
        ("w", 524, 326, -100, 44, 42, 46, 81, [], 4), ("x", 534, 480, -200, 30, 28, 26, 84, [], 4), ("y", 512, 690, -118, 46, 44, 46, 88, [(180, 0, 0.24)], 4), ("z", 432, 340, -96, 40, 38, 40, 91, [], 4),
        ("aa", 402, 536, -116, 62, 46, 50, 95, [(178, 6, 0.24)], 4), ("bb", 512, 590, -138, 34, 38, 34, 98, [], 4), ("cc", 520, 384, -128, 30, 32, 32, 102, [], 4)]
MIDDLE = (491, 490, 74, 136, 139, 128)
SIZES = {n: (at(x, y, d), np.array((a, c, b)) * Q) for n, x, y, d, a, b, c, *_ in FRONT + BACK}
SIZES["mid"] = (at(*MIDDLE[:3]), np.array((MIDDLE[3], MIDDLE[5], MIDDLE[4])) * Q)


def own(P, name):
    """How far places stand from a stone's middle, in its own size (1: on its skin)."""
    c, r = SIZES[name]; w = P - c; return np.sqrt(((np.stack([w @ E, w @ N, w[:, 2]], 1) / r) ** 2).sum(1))


def rough(V, seed, f=1.0):
    """A smooth unevenness over a ball, about -1 to 1."""
    rs = np.random.RandomState(seed); s = 0
    for a in (1.0, 0.6, 0.42):
        for _ in range(4): s = s + a * np.sin(V @ (unit(*rs.normal(size=3)) * rs.uniform(2.2, 3.2) * f / a ** 0.8) + rs.uniform(0, 6.3))
    return s / 4.2


def normals(V, F):
    n = np.zeros_like(V)
    for f in F:
        c = np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]]); n[f] += c
    return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)


def ice(V, n, B, seed, name):
    """The colours of a stone: lit from the upper left of the camera that sees it, in broad clean fields with torn edges."""
    e, t, z = n @ E, np.tanh((n @ N) * 3.5), n[:, 2]; g = 0.66 * z + 0.36 * np.abs(n @ N) - 0.36 * e * t + 0.12 * rough(B, seed + 7, 1.5) + 0.035 * rough(B, seed + 9, 4.0)
    C = np.tile(srgb(BODY), (len(V), 1)); C = mix(C, LIT, smoothstep(0.3, 0.36, g)); C = mix(C, CROWN, smoothstep(0.72, 0.79, g)); C = mix(C, SHADE, smoothstep(-0.02, -0.09, g)); C = mix(C, DEEP, smoothstep(-0.42, -0.52, g))
    near = np.min([own(V, o) for o in SIZES if o != name], 0); return mix(C, DEEP, 0.75 * smoothstep(1.22, 1.03, near))


def stone(k, name, x, y, d, a, b, c, seed, dents, sub):
    """A hailstone: a ball worn into broad planes and swellings, with a few round dents in it."""
    B, F = ell((0, 0, 0), (1, 1, 1), sub=sub); rs = np.random.RandomState(seed); n = 17; i = np.arange(n) + 0.5; h = np.arccos(1 - 2 * i / n); w = math.pi * (1 + 5 ** 0.5) * i + rs.uniform(0, 6)
    P = np.stack([np.cos(w) * np.sin(h), np.sin(w) * np.sin(h), np.cos(h)], 1) + rs.normal(size=(n, 3)) * 0.14; P /= np.linalg.norm(P, axis=1, keepdims=True); f = B @ P.T / rs.uniform(0.86, 1.0, n)[None]
    r = 0.985 * 26 / np.log(np.exp(26 * f).sum(1)); r = r * (1 + 0.035 * rough(B, seed + 1)); pit, rim = np.zeros(len(B)), np.zeros(len(B))
    for q, u, s in dents:
        q, u = math.radians(q), math.radians(u); g = np.arccos(np.clip(B @ np.array((math.sin(q) * math.cos(u), math.cos(q) * math.cos(u), math.sin(u))), -1, 1)) / s
        r = r - s * 0.42 * np.clip(1 - g ** 2, 0, 1) + s * 0.1 * np.exp(-((g - 1.12) / 0.2) ** 2); low = (B[:, 2] - math.sin(u)) / s
        pit = np.maximum(pit, smoothstep(0.98, 0.86, g) * smoothstep(-0.35, 0.1, low + 0.25)); rim = np.maximum(rim, np.exp(-((g - 1.08) / 0.13) ** 2) * smoothstep(-0.2, -0.7, low))
    W = B * r[:, None] * np.array((a, c, b)) * Q; V = at(x, y, d) + W[:, :1] * E + W[:, 1:2] * N + W[:, 2:] * UP; V, F = outward((V, F))
    C = ice(V, normals(V, F), B, seed, name); C = mix(mix(C, SHADE, 0.85 * pit), CROWN, 0.8 * rim); tint(k, "stone" + name, (V, F), C, "body", surface="skin")


def joined(shapes, colours):
    V, F, C, o = [], [], [], 0
    for (v, f), c in zip(shapes, colours): V.append(v); F += [[i + o for i in g] for g in f]; C.append(c); o += len(v)
    return (np.vstack(V), F), np.vstack(C)


def frost(k, name, x, y, d, way, size, seed, n=5):
    """A burst of frost: a few flat blades of ice that fan out from one root."""
    rs = np.random.RandomState(seed); p = at(x, y, d); o = unit(*(E * way[0] + UP * way[1] + N * way[2])); s = unit(*np.cross(N, o)); S, C = [], []
    for i in range(n):
        a = math.radians(-72 + 144 * i / (n - 1) + rs.uniform(-10, 10)); u = unit(*(o * math.cos(a) + s * math.sin(a) + N * rs.uniform(-0.25, 0.35))); L = size * Q * (0.6 + 0.4 * math.cos(a) + rs.uniform(-0.16, 0.16)); w = size * Q * 0.21; g = unit(*np.cross(u, N)); t = np.cross(u, g)
        v = p - o * size * Q * 0.12; H = hull([v + g * w * 0.6, v - g * w * 0.6, v + t * w * 0.6, v - t * w * 0.6, v + u * L * 0.55 + g * w, v + u * L * 0.55 - g * w, v + u * L * 0.55 + t * w * 0.8, v + u * L * 0.55 - t * w * 0.8, v + u * L], merge=1); S.append(H); C.append(ramp(np.clip((H[0] - v) @ u / L, 0, 1), [(0, BODY), (0.45, LIT), (1, CROWN)]))
    V, C = joined(S, C); tint(k, name, V, C, "body", surface="skin")


def icicles(k, name, rows):
    """Icicles: (x, y, depth, length, thickness), each a drawn-out drop from its root down to a point."""
    S, C = [], []
    for x, y, d, L, w in rows:
        p = at(x, y, d); T = outward(tube([p + UP * 0.014, p, p - UP * L * Q * 0.45, p - UP * L * Q * 0.8, p - UP * L * Q], [w * Q, w * Q * 0.95, w * Q * 0.6, w * Q * 0.28, 0.0008], seg=8, per=2)); S.append(T); C.append(ramp(np.clip((p[2] - T[0][:, 2]) / (L * Q), 0, 1), [(0, LIT), (0.4, BODY), (1, "#7FB4DE")]))
    V, C = joined(S, C); tint(k, name, V, C, "body", surface="skin")


def chip(k, name, x, y, d, r, seed):
    """A broken chip of ice, a tone to a face as the light falls on it."""
    rs = np.random.RandomState(seed); D = rs.normal(size=(9, 3)); D /= np.linalg.norm(D, axis=1, keepdims=True); W = D * r * Q * rs.uniform(0.85, 1.1, (9, 1)) * (0.86, 0.86, 1.12); V, F = hull(at(x, y, d) + W[:, :1] * E + W[:, 1:2] * N + W[:, 2:] * UP, merge=16); C = np.zeros((len(V), 3))
    for f in F:
        n = unit(*np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]])); g = 0.7 * n[2] + 0.36 * abs(n @ N) - 0.4 * (n @ E) * np.tanh(3 * (n @ N)); C[f] = srgb(CROWN if g > 0.72 else LIT if g > 0.36 else BODY if g > 0.02 else SHADE)
    tint(k, name, (V, F), C, "ring", surface="skin")


def cast(tree, x, y, side):
    """How far toward its camera (px of depth) the heap's skin stands at a place of the picture; side -1: from behind."""
    p = at(x, y, 0) + N * side * 1.0; h = tree.ray_cast(Vector(p), Vector(-N * side)); return None if h[0] is None else (np.array(h[0]) @ N) / Q


def bolt(k, name, tree, path, colour, w, fork=None, side=1):
    """A spark that leaps from stone to stone: a thin bent line of light held clear of the gap under it; fork: (from which
    of its bends, the places of its short branch). side -1: behind, its places still those of the front picture."""
    def skin(x, y):
        q = cast(tree, x, y, side); return -60.0 if q is None else q * side
    def run(P, w0, w1, start=None):
        P = np.array(P, float); D = np.array([skin(*p) for p in P]) + 13; D = np.maximum(D, min(D[0], D[-1]) * 0.7 + D * 0.3)
        for _ in range(5):
            for i in range(len(P) - 1):
                for t in (0.15, 0.3, 0.45, 0.6, 0.75, 0.9):
                    low = skin(*(P[i] + (P[i + 1] - P[i]) * t)) + 11 - (D[i] * (1 - t) + D[i + 1] * t)
                    if low > 0: D[i] += low * (1 - t) * 1.3; D[i + 1] += low * t * 1.3
        L = [at(x, y, q * side) for (x, y), q in zip(P, D)]
        if start is not None: L[0] = start
        R = np.interp(np.linspace(0, 1, len(P)), [0, 0.25, 0.75, 1], [w0, w, w, w1]) * Q; return L, tube(L, R, seg=6, per=1)
    L, T = run(path, w * 0.35, w * 0.25); S = [outward(T)]
    if fork: S.append(outward(run([path[fork[0]]] + fork[1], w * 0.8, w * 0.2, L[fork[0]])[1]))
    V, C = joined(S, [np.tile(srgb(colour), (len(s[0]), 1)) for s in S]); tint(k, name, V, C, "body", glow=colour)


c = lambda *P: [(110 + x / 1.9, 180 + y / 1.9) for x, y in P]                                 # places read off an enlargement of the picture
BOLTS = [(c((505, 452), (512, 398), (552, 342), (606, 334), (664, 300)), CYAN, 6.4, (2, c((546, 284)))), (c((1000, 440), (1044, 498), (1026, 560), (1046, 604), (1016, 676)), CYAN, 6.6, (1, c((1078, 462)))),
         (c((930, 612), (988, 632), (1012, 712), (986, 764)), CYAN, 6.4, (2, c((1072, 704)))), (c((1088, 516), (1138, 570), (1118, 640)), CYAN, 5.8, None), (c((466, 646), (444, 690), (466, 742), (428, 754), (442, 822)), CYAN, 6.2, (3, c((392, 706)))),
         (c((556, 742), (538, 800), (568, 836), (592, 892)), CYAN, 6.2, (1, c((504, 776)))), (c((768, 818), (738, 880), (690, 906), (600, 938)), CYAN, 6.6, (2, c((728, 944), (800, 968)))), (c((716, 220), (762, 236), (800, 250)), CYAN, 5.4, None), (c((872, 304), (912, 326), (950, 342)), CYAN, 5.4, None),
         (c((472, 384), (464, 440), (442, 472), (458, 496), (432, 536)), YELLOW, 5.8, None), (c((660, 296), (702, 284), (736, 302), (780, 286)), YELLOW, 5.6, (2, c((772, 322)))), (c((850, 752), (898, 794), (880, 836), (848, 898)), YELLOW, 6.2, (2, c((926, 830), (960, 800)))),
         (c((996, 424), (974, 464), (938, 480)), YELLOW, 5.4, None), (c((986, 906), (1002, 948), (968, 984)), YELLOW, 5.6, None), (c((618, 1014), (662, 1034), (716, 1012)), YELLOW, 5.6, None), (c((1160, 536), (1184, 562), (1160, 606)), YELLOW, 5.4, None)]
BEHIND = [([(520, 372), (536, 420), (516, 452), (548, 498), (530, 540)], CYAN, 6.6, (3, [(588, 482)])), ([(500, 552), (478, 566), (490, 600), (520, 618), (512, 660)], CYAN, 6.6, (2, [(462, 604)])), ([(548, 340), (556, 372), (590, 362), (604, 336)], YELLOW, 5.8, None), ([(664, 470), (648, 496), (676, 512), (668, 540)], CYAN, 6.2, (1, [(618, 488)])),
          ([(372, 392), (350, 424), (366, 446), (338, 476)], CYAN, 6.2, None), ([(388, 540), (366, 566), (392, 580), (372, 606)], YELLOW, 6.0, (1, [(334, 562)])), ([(480, 676), (468, 704), (440, 700), (424, 728)], YELLOW, 5.8, None), ([(568, 664), (590, 688), (574, 706), (600, 734)], CYAN, 6.0, None), ([(660, 420), (690, 446), (676, 462), (708, 484)], YELLOW, 5.6, None)]
CHIPS = [(836, 398, 60, 33), (826, 500, 96, 21), (786, 330, 10, 16), (812, 556, 120, 12), (196, 640, 60, 33), (212, 470, -30, 19), (186, 566, 20, 14), (276, 716, 110, 17), (238, 706, 80, 10), (648, 764, 150, 24), (584, 798, 130, 18),
         (770, 268, -120, 22), (282, 262, -130, 20), (228, 390, -150, 26), (222, 450, -90, 11), (806, 446, -120, 14), (770, 660, -130, 24), (300, 660, -170, 15)]
SEED = [tuple(p) for p in spline([(u, v, 0) for u, v in ((-0.98, -1.0), (-1.05, -0.55), (-1.04, -0.05), (-0.88, 0.42), (-0.52, 0.78), (0.0, 0.95), (0.5, 0.95), (0.92, 0.66), (1.01, 0.15), (0.87, -0.32), (0.46, -0.68), (-0.1, -0.88), (-0.56, -0.98))], closed=True, n=52)[:, :2]]


def lamp(u, v):
    """A lit eye: a dark hollow, a ring of turquoise light round a yellow heart, bright within."""
    q, h = np.hypot((u + 0.06) / 0.8, (v + 0.03) / 0.88), np.hypot((u + 0.06) / 0.37, (v + 0.03) / 0.52); c = ramp(np.clip(q, 0, 2), [(0, "#9CFBF2"), (0.55, "#6DF3EE"), (0.78, "#27DDF2"), (0.98, "#1B93BC"), (1.2, "#17365A"), (2, "#14233F")])
    return mix(c, ramp(np.clip(h, 0, 1), [(0, "#FFFCDA"), (0.5, "#FFF59A"), (1, "#FFE75E")]), inside(h - 1, 0.12))


def add_middle(k):
    M, S = SIZES["mid"]; f = lambda P: (P - M) @ np.stack([E, N, UP], 1) / S
    def worn(V):
        return V * (1 + 0.012 * rough(V, 5, 0.8))[:, None]
    B, F = ell((0, 0, 0), (1, 1, 1), deform=worn, sub=5); W = B * S; k.add("middle", outward((M + W[:, :1] * E + W[:, 1:2] * N + W[:, 2:] * UP, F)), LIT, "body")
    def skin(P, C):
        B = f(P); B /= np.linalg.norm(B, axis=1, keepdims=True); n = B[:, :1] * E + B[:, 1:2] * N + B[:, 2:] * UP; e, z = B[:, 0], B[:, 2]; g = 0.62 * z - 0.42 * e + 0.05 * rough(B, 3, 2.0) + 0.03 * rough(B, 4, 5)
        C = np.tile(srgb(SMOOTH), (len(P), 1)); C = mix(C, BODY, smoothstep(-0.44, -0.5, g)); C = mix(C, SHADE, smoothstep(-0.66, -0.72, g))
        for x, y, a, b in ((-0.42, 0.52, 0.22, 0.13), (0.0, 0.62, 0.1, 0.06)): C = mix(C, "#DCE9F1", inside(np.hypot((e - x + 0.4 * (z - y)) / a, (z - y) / b) - 1, 0.12) * (B[:, 1] > 0))
        near = np.min([own(P, o) for o in SIZES if o != "mid"], 0); return mix(C, DEEP, 0.7 * smoothstep(1.2, 1.02, near))
    return skin


def grindinel(src, out):
    k = Kit(src, coat="skin"); skin = add_middle(k)
    tint(k, "dark", ell(at(500, 512, -20), (0.15, 0.1, 0.16), sub=4), np.tile(srgb(GAP), (642, 1)), "body", surface="skin")
    for s in FRONT + BACK: stone(k, *s)
    V, F, o = [], [], 0
    for p in k.parts:
        if p["name"].startswith("stone") or p["name"] in ("middle", "dark"): V += p["V"].tolist(); F += [[i + o for i in g] for g in p["F"]]; o = len(V)
    tree = BVHTree.FromPolygons(V, F)
    for i, (x, y, d, w, s) in enumerate(((482, 236, 10, (0.5, 1, 0.1), 40), (318, 366, 10, (-1, -0.2, 0.1), 38), (736, 302, 14, (0.8, 0.8, 0.1), 44), (272, 462, 0, (-0.6, 0.9, 0.1), 40), (790, 528, 6, (1, 0.35, 0.1), 42), (612, 742, 30, (0.6, -0.9, 0.2), 32), (566, 372, 150, (0.3, 0.8, 0.6), 34),
                                               (386, 380, -186, (0.3, 0.8, -0.6), 40), (662, 640, -176, (0.7, -0.5, -0.6), 38), (650, 338, -130, (0.5, 0.9, -0.5), 34))): frost(k, f"frost{i}", x, y, d, w, s, 100 + i)
    icicles(k, "drip0", [(262, 606, 0, 34, 9), (279, 610, 4, 52, 11), (296, 612, 0, 32, 9)]); icicles(k, "drip1", [(360, 740, 14, 36, 9), (379, 742, 18, 58, 12), (398, 740, 12, 34, 9)]); icicles(k, "drip2", [(700, 698, 6, 36, 9), (719, 698, 8, 54, 12), (762, 672, 4, 52, 11), (746, 684, 0, 34, 9)]); icicles(k, "drip3", [(478, 786, -44, 36, 9), (496, 788, -40, 56, 12), (514, 786, -44, 34, 9)]); icicles(k, "drip4", [(424, 668, -128, 40, 10), (442, 672, -126, 56, 12), (459, 668, -128, 34, 9)])
    for i, b in enumerate(BOLTS): bolt(k, f"bolt{i}", tree, *b)
    for i, b in enumerate(BEHIND): bolt(k, f"back{i}", tree, *b, side=-1)
    for i, (x, y, d, r) in enumerate(CHIPS): chip(k, f"chip{i}", x, y, d, r, 200 + i)
    build(k, skin=skin, voxel=0.006, smooth=2, band=0.006, wband=0.05)
    M, S = SIZES["mid"]; P = []
    for a in (16 + 27, 16 - 27):
        w = math.radians(a); d = np.array((math.sin(w), -math.cos(w), 0.15)); u = np.array((d @ E, d @ N, d[2])); r = 1 / np.sqrt(((u / S) ** 2).sum()); P.append((steady(k, M + d * r, unit(*d), reach=0.0024), unit(*d)))
    def lay(st):
        fine = dict(rings=14, segs=52) if st in ("Open", "Fierce") else dict(rings=18, segs=56)
        lay_eyes(k, st, P, (0.0295, 0.0285), SEED, lamp, SMOOTH, INK, rimwide=1.1, shut=1.0, line=0.19, **fine)
        if st == "Open":
            for q in k.decals: q["surface"] = "glow"
    k.eye_states(lay)
    k.export(out)


if __name__ == "__main__":
    grindinel(*args())
