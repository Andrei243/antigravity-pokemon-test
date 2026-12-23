# Auroramoth (No. 2873 of our own, grown from Frosmoth) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/auroramoth.py -- <the export's Auroramoth.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/galar/2873-Auroramoth.jpg): Frosmoth grown into a great silk moth of the
# snows: two pairs of wings of pale ice with frost along their leading edges, icicles along the trailing ones and a
# winding band of aurora across each, green in violet, that shines; a mane of long white fur round a small face with two
# great dark violet eyes, two feathers of frost for antennae, three pairs of furred legs with claws of ice, and a fat
# belly, ringed and smooth before and shaggy behind.
# Skeleton: body (0, 0, 0.255), wing{s} (+-0.042, -0.01, 0.287), head (0, -0.084, 0.297).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, unit, spline, eye_look, outward, sibling, args

g = sibling("glacirune"); Bird, ramp, steady, lock = g.Bird, g.ramp, g.steady, g.lock
cutout = sibling("totemsight").cutout
Fur = sibling("dambarel").Fur
ease_wings = sibling("ocellwing").ease_wings

FUR, FUR_LT, FUR_DK = "#BCD0E0", "#CDDCE8", "#89A7C1"
WING, WING_DK, FROST, VEIN = "#B4DAEA", "#94C4DC", "#DCEAF2", "#7FB1CB"
GREEN, TEAL, VIOLET = "#4DF087", "#4FB9A4", "#7A4FC0"
BARB, BARB_LT, RIB = "#86B9D0", "#B9DCE8", "#4F86A4"
CLAW, EYE, INK = "#8CCFE4", "#33265F", "#1B1436"
S, Z0, OX = 0.00066, 0.066, 545.0                                              # a pixel of the drawing, its foot, the wing's root in it
EX, UP = unit(0.985, 0.17, 0), np.array([0, 0, 1.0]); N = np.cross(EX, UP)
ROOT = np.array([0.03, 0.022, 0.0])
HC, HR = np.array([0, -0.066, 0.352]), np.array([0.044, 0.037, 0.036])
TC, TR = np.array([0, -0.012, 0.305]), np.array([0.07, 0.06, 0.077])


def wing(face, off):
    """A wing's face (1 before, -1 behind) in the drawing's own pixels, swept back a little toward its tip."""
    def at(u, v, l):
        d = np.maximum(OX - np.asarray(u, float), -30) * S * 0.98; z = Z0 + (888 - np.asarray(v, float)) * S
        return ROOT + np.outer(d, EX) + np.outer(z, UP) + np.outer(face * np.asarray(l, float) + off - 0.16 * d * np.abs(d), N)
    return at


FORE = [(560, 425), (530, 392), (478, 338), (400, 262), (310, 200), (220, 162), (130, 142), (62, 136), (33, 142), (35, 166), (58, 196), (66, 234), (78, 252), (80, 276), (94, 268), (104, 292), (107, 322), (118, 304), (124, 334), (138, 372), (158, 392), (163, 424), (166, 466), (178, 438), (194, 462), (212, 488), (216, 512), (228, 500), (252, 520), (292, 528), (345, 516), (425, 502), (520, 494), (565, 478)]
HIND = [(560, 478), (510, 484), (440, 487), (360, 496), (290, 516), (230, 550), (185, 590), (160, 624), (186, 630), (194, 652), (208, 664), (212, 690), (222, 674), (244, 690), (264, 706), (284, 708), (290, 736), (300, 712), (322, 718), (340, 722), (348, 750), (357, 722), (384, 712), (412, 676), (440, 618), (482, 566), (560, 535)]
RIME_F = [(556, 424), (530, 392), (478, 338), (400, 262), (310, 200), (220, 162), (130, 142), (62, 136), (33, 142), (36, 160), (70, 158), (100, 160), (134, 162), (176, 172), (190, 182), (200, 178), (208, 196), (216, 184), (222, 204), (232, 188), (262, 196), (300, 216), (346, 246), (396, 284), (448, 332), (496, 384), (512, 414), (522, 402), (534, 422)]
RIME_H = [(545, 480), (510, 484), (440, 487), (360, 496), (290, 516), (230, 550), (185, 590), (160, 624), (184, 616), (196, 604), (202, 618), (210, 594), (222, 584), (228, 598), (236, 572), (266, 552), (300, 532), (340, 516), (366, 510), (372, 520), (380, 507), (440, 498), (510, 496)]
AUR_F = [(92, 236), (128, 262), (180, 274), (232, 284), (270, 312), (292, 352), (328, 384), (384, 392), (428, 402), (462, 432), (506, 456)]
AUR_H = [(232, 668), (252, 634), (288, 612), (334, 606), (370, 590), (394, 560), (430, 536), (482, 520)]
VEINS = {"fore": [[(520, 410), (400, 316), (250, 226), (140, 202)], [(520, 448), (420, 470), (290, 482), (212, 470)], [(516, 440), (400, 432), (250, 392), (160, 372)], [(520, 462), (430, 484), (330, 506)]],
         "hind": [[(515, 500), (420, 520), (300, 560), (200, 632)], [(520, 512), (430, 590), (320, 660), (262, 690)], [(520, 520), (460, 590), (390, 670), (350, 712)]]}


def strip(L, w, n=20):
    P = spline([(*p, 0) for p in L], n=n)[:, :2]; T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); M = np.stack([-T[:, 1], T[:, 0]], 1)
    w = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(w)), w)[:, None]
    return np.vstack([P + M * w, (P - M * w)[::-1]])


def light(at, line, over, under, stops, lift, seed, rays=0.0, n=64):
    """A band of the aurora along a line of the wing: over and under how far it reaches above and below, its upper hem
    torn into rays; stops its colours from the upper hem (-1) to the lower (1). Gives the shape and its points' colours."""
    P = spline([(*p, 0) for p in line], n=n)[:, :2]; T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); M = np.stack([-T[:, 1], T[:, 0]], 1); M *= np.sign(M[:, 1:2] + 1e-9)       # down the picture
    t = np.linspace(0, 1, n); fade = np.clip(np.minimum(t / 0.14, (1 - t) / 0.12), 0.03, 1) ** 0.6
    ray = 1 + rays * (0.5 + 0.5 * np.sin(t * 34 + seed)) ** 3 + rays * 0.6 * (0.5 + 0.5 * np.sin(t * 61 + 2.1 * seed)) ** 4
    q = np.array([-1, -0.72, -0.44, -0.2, 0, 0.22, 0.46, 0.74, 1.0]); m = len(q)
    U = np.concatenate([P[:, None] + (np.where(q < 0, q * over, 0)[None] * (fade * ray)[:, None])[..., None] * np.array([0.12, 1.0]) + (np.where(q > 0, q * under, 0)[None] * fade[:, None])[..., None] * M[:, None]], 1)
    A = at(U[..., 0].ravel(), U[..., 1].ravel(), np.full(n * m, lift)); B = at(U[..., 0].ravel(), U[..., 1].ravel(), np.full(n * m, lift - 0.004)); k = n * m; i_ = lambda i, j: i * m + j
    F = [[i_(i, j), i_(i + 1, j), i_(i + 1, j + 1), i_(i, j + 1)] for i in range(n - 1) for j in range(m - 1)]; F += [[k + x for x in f[::-1]] for f in F]
    ring = [i_(i, 0) for i in range(n)] + [i_(n - 1, j) for j in range(1, m)] + [i_(i, m - 1) for i in range(n - 2, -1, -1)] + [i_(0, j) for j in range(m - 2, 0, -1)]
    F += [[d, c, k + c, k + d] for c, d in zip(ring, ring[1:] + ring[:1])]
    C = ramp(np.tile(q, n), stops); e = np.repeat(np.clip(np.minimum(t / 0.1, (1 - t) / 0.1), 0, 1), m)[:, None]; C = C * e + srgb(WING) * (1 - e)
    return outward((np.vstack([A, B]), F)), np.vstack([C, C])


def add_wings(b):
    st = dict(fuse=False, mirror=True, surface="leaf")
    for nm, off, O, rime, line in (("fore", 0.006, FORE, RIME_F, AUR_F), ("hind", -0.006, HIND, RIME_H, AUR_H)):
        V, F = cutout(wing(1, off), O, 0.004, 0.008, 34.0); d = OX - (V - ROOT) @ EX / (S * 0.98); v = 888 - (V[:, 2] - Z0) / S; q = np.clip((OX - d) / 500, 0, 1)
        low = smoothstep(0, 1, np.clip((v - (330 if nm == "fore" else 600)) / 170, 0, 1)) * smoothstep(0.1, 0.5, q)
        C = ramp(q, [(0, WING_DK), (0.3, "#A6D0E3"), (0.7, WING), (1, "#C2E1ED")]) * (1 - 0.35 * low[:, None]) + srgb("#CBE5EF") * 0.35 * low[:, None]
        b.add(nm, (V, F), None, "wing{s}", tint=C, **st)
        for f in (1, -1):
            at = wing(f, off); t = f"{nm}{'a' if f > 0 else 'b'}"
            for i, L in enumerate(VEINS[nm]):
                b.k.add(f"{t}vein{i}", cutout(at, strip(L, [3.4, 2.4, 1.2], 14), 0.0052, 0.003, 60.0), VEIN, "wing{s}", **st)
            big = 1.0 if nm == "fore" else 0.8
            s, C = light(at, line, 50 * big, 60 * big, [(-1, WING), (-0.7, "#8FC6D0"), (-0.42, "#7F86C4"), (-0.1, "#7658BC"), (0.3, "#7A5CC0"), (0.6, "#8F7CCB"), (1, WING)], 0.0064, 1.3, rays=0.6); b.add(t + "veil", s, None, "wing{s}", tint=C, **st)
            s, C = light(at, line, 27 * big, 22 * big, [(-1, "#6C6FBE"), (-0.7, TEAL), (-0.35, "#48D68E"), (0, GREEN), (0.3, GREEN), (0.62, "#5E86B0"), (1, "#7A5CC0")], 0.0082, 4.0, rays=0.5); b.add(t + "light", s, None, "wing{s}", tint=C, glow=GREEN, **st)
            b.k.add(t + "rime", cutout(at, rime, 0.0062, 0.005, 40.0), FROST, "wing{s}", **st)


def spine_of_belly():
    return spline([(0, 0.022, 0.262), (0, 0.05, 0.205), (0, 0.074, 0.148), (0, 0.092, 0.112), (0, 0.102, 0.092)], n=60)


def add_body(b):
    k = b.k
    k.add("thorax", ell(TC, TR), FUR, "body"); k.add("head", ell(HC, HR), FUR_LT, "head")
    k.add("nose", ell(HC + (0, -0.033, -0.012), (0.0135, 0.012, 0.0115)), "#BDD2E0", "head")
    L = spine_of_belly(); t = np.linspace(0, 1, 60); w = np.abs(np.sin(t * math.pi * 5.0)) ** 0.45
    r = np.interp(t, [0, 0.2, 0.45, 0.7, 0.88, 1], [0.05, 0.063, 0.066, 0.054, 0.035, 0.014]) * (0.93 + 0.07 * w)
    V, F = tube(L, r, seg=26, per=1); n = (len(V) - 2) // 26; q = np.concatenate([np.repeat(np.clip((np.arange(n) - 2) / 59, 0, 1), 26), [0, 1]]); w = np.abs(np.sin(q * math.pi * 5.0)) ** 0.4
    V = V * np.array([1.06, 1, 1])
    b.add("belly", outward((V, F)), None, "body", tint=(srgb("#C4D8E6") * w[:, None] + srgb("#8FAFC8") * (1 - w[:, None])), fuse=False, surface="skin")
    k.add("back", tube(L[::6] + np.array([0, 0.012, 0.0]), r[::6] * 0.93), FUR, "body")


def coat(q, way=0.0):
    """A lock's colours from root to tip: bluer at the root and low down, near white where it curls clear."""
    low = float(smoothstep(0.24, 0.1, q[2])) * 0.35 + way
    mix = lambda a, c, s: "#%02X%02X%02X" % tuple(int(round(int(a[i:i + 2], 16) * (1 - s) + int(c[i:i + 2], 16) * s)) for i in (1, 3, 5))
    return [(0, mix("#BCCFDF", FUR_DK, low)), (0.4, mix(FUR, FUR_DK, low)), (1, mix(FUR_LT, FUR, low))]


def add_fur(b, tree):
    fur = Fur(b, tree); rng = np.random.RandomState(2873)
    for j, (e, n, L, w) in enumerate(((-58, 5, 0.085, 0.05), (-24, 8, 0.095, 0.056), (12, 8, 0.092, 0.056), (50, 6, 0.08, 0.054))):       # the ruff over breast and shoulders
        for i in range(n):
            a, h = 2 * math.pi * (i + 0.5 * (j % 2)) / n + rng.uniform(-0.06, 0.06), math.radians(e + rng.uniform(-4, 4)); d = np.array([math.sin(a) * math.cos(h), -math.cos(a) * math.cos(h), math.sin(h)]); q = tree.ray_cast(Vector(TC + d * 0.25), Vector(-d))[0]
            if q is None or np.linalg.norm((np.array(q) - HC) / (HR * 1.1)) < 1.0 or (q[1] < -0.02 and math.hypot(q[0], q[2] - HC[2]) < 0.052):
                continue
            way = np.array([d[0], d[1], 0]) * 0.55 if e > 40 else np.array([-d[0] * 0.25, 0, 0]) if e < 0 else np.array([d[0], d[1], 0]) * 0.3
            fur.tuft("ruff", q, way + (0, 0, -1.0), L * rng.uniform(0.88, 1.2), w * rng.uniform(0.85, 1.15), coat(q, 0.12 * (i % 3 == 0)), "body", flick=0.011, bend=rng.uniform(-0.5, 0.5), sink=0.006, n=7, thick=0.17)
    for j, (r, n, L, w) in enumerate(((0.06, 9, 0.074, 0.046), (0.043, 9, 0.056, 0.036))):                          # the mane that springs from the edge of its face
        for i in range(n):
            a = 2 * math.pi * (i + 0.5 * (j % 2)) / n + rng.uniform(-0.06, 0.06); d = np.array([math.sin(a), 0, math.cos(a)]); lower = float(smoothstep(0.1, -0.5, d[2]))
            q = tree.ray_cast(Vector(HC + d * r * np.array([1.1, 0, 0.92]) + (0, -0.3, 0)), Vector((0, 1, 0)))[0]
            if q is None or (j == 2 and lower < 0.6):
                continue
            fur.tuft("mane", q, (d[0], 0.45, d[2] - 0.35), L * rng.uniform(0.9, 1.2) * (1 + 0.35 * lower), w * rng.uniform(0.9, 1.1), coat(q, 0.1 * (i % 2)), "body" if j < 1 else "head", flick=0.013, bend=rng.uniform(-0.4, 0.4), sink=0.005, n=7, thick=0.17)
    for i, (x, L) in enumerate(((0.0, 0.05), (0.014, 0.046), (-0.014, 0.046), (0.03, 0.044), (-0.03, 0.044))):                                 # a fringe on its brow
        q = tree.ray_cast(Vector((x, -0.3, HC[2] + 0.02)), Vector((0, 1, 0)))[0]
        if q is not None:
            fur.tuft("brow", q, (x * 10, 0.3, 1.0), L, 0.021, coat(q), "head", flick=0.012, sink=0.006, n=7, thick=0.17)
    for i, (x, z, way, L, w) in enumerate(((0.006, 0.004, (0.25, 0, 1), 0.034, 0.013), (-0.006, 0.004, (-0.25, 0, 1), 0.034, 0.013), (0.0, 0.012, (0, 0, 1), 0.036, 0.014),
                                           (0.012, -0.022, (0.35, 0, -1), 0.034, 0.018), (-0.012, -0.022, (-0.35, 0, -1), 0.034, 0.018), (0.024, -0.018, (0.7, 0, -1), 0.038, 0.02), (-0.024, -0.018, (-0.7, 0, -1), 0.038, 0.02), (0.0, -0.026, (0, 0, -1), 0.036, 0.018), (0.034, -0.014, (1, 0.3, -0.6), 0.036, 0.02), (-0.034, -0.014, (-1, 0.3, -0.6), 0.036, 0.02),
                                           (0.02, 0.026, (0.5, 0.4, 0.8), 0.04, 0.02), (-0.02, 0.026, (-0.5, 0.4, 0.8), 0.04, 0.02))):                             # the short fur of its face: up between the eyes, down the cheeks
        q = tree.ray_cast(Vector((x, -0.3, HC[2] + z)), Vector((0, 1, 0)))[0]
        if q is not None:
            fur.tuft("face", q, way, L, w, coat(q, 0.0), "head", flick=0.006, sink=0.004, n=6, thick=0.24)
    P = spine_of_belly(); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    for j, (s, n, L, w) in enumerate(((0.14, 5, 0.105, 0.062), (0.42, 5, 0.1, 0.062), (0.7, 4, 0.08, 0.05))):                     # the shag down its back, a hem to each ring
        o = P[int(s * 59)]; y = T[int(s * 59)]; back = unit(*(np.array([0, 1.0, 0]) - y * y[1])); x = np.cross(back, y)
        for i in range(n):
            a = math.radians(-112 + 224 * (i + 0.5) / n + rng.uniform(-5, 5)); d = back * math.cos(a) + x * math.sin(a); q = tree.ray_cast(Vector(o + d * 0.2), Vector(-d))[0]
            if q is not None:
                fur.tuft("shag", q, y + d * 0.1, L * rng.uniform(0.9, 1.2), w * rng.uniform(0.9, 1.15), coat(q, 0.12 * (i % 2)), "body", flick=0.012, bend=rng.uniform(-0.4, 0.4), sink=0.005, n=7, thick=0.17)
    for i in range(5):                                                                                                                      # its tail's end
        a = 2 * math.pi * i / 5 + 0.3; o = P[-3]; d = T[-1] + 0.35 * np.array([math.sin(a), 0.4 * math.cos(a), 0])
        b.add(f"end{i}", lock(o + np.array([math.sin(a), math.cos(a) * 0.7, 0]) * 0.008, d, 0.036 + 0.006 * (i % 2), 0.02, 0.012, up=(math.sin(a), math.cos(a), 0.2), flick=0.12), (FUR, FUR_LT)[i % 2], "body", fuse=False, surface="fur")


def add_antennae(b):
    line = [(690, 432), (676, 388), (644, 322), (604, 252), (574, 196), (560, 152)]; Q = 0.98
    P = spline([(*p, 0) for p in line], n=61)[:, :2]; T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); M = np.stack([-T[:, 1], T[:, 0]], 1); t = np.linspace(0, 1, 61)
    wide = np.interp(t, [0, 0.12, 0.3, 0.55, 0.8, 1], [5, 27, 47, 46, 31, 5])
    def at(u, v, l):
        x = 0.013 + (690 - np.asarray(u, float)) * S * Q; z = Z0 + (888 - np.asarray(v, float)) * S; h = z - 0.375
        return np.stack([x, -0.068 - 0.1 * h + 0.5 * h * h + 0.12 * (x - 0.013), z], -1) + np.outer(np.asarray(l, float), unit(0.14, -0.98, 0.12))
    O = {1: [], -1: []}; teeth = 15
    for s in (1, -1):
        for i in range(teeth):
            a = 5 + int(i * 51 / teeth); c = min(a + 5, 60); e = min(a + 3, 60)
            O[s] += [tuple(P[a] + s * M[a] * wide[a] * 0.36), tuple(P[c] + s * M[c] * wide[c] * (1.0 if i % 3 else 0.86)), tuple(P[e] + s * M[e] * wide[e] * 0.44)]
    out_ = [tuple(P[1] + M[1] * 5)] + O[1] + [tuple(P[60])] + O[-1][::-1] + [tuple(P[1] - M[1] * 5)]
    V, F = cutout(at, out_, 0.0036, 0.0072, 34.0)
    q = np.stack([690 - (V[:, 0] - 0.013) / (S * Q), 888 - (V[:, 2] - Z0) / S], 1); i = ((q[:, None] - P[None]) ** 2).sum(2).argmin(1); o = np.abs(((q - P[i]) * M[i]).sum(1)) / np.maximum(wide[i], 5)
    b.add("plume", (V, F), None, "head", tint=ramp(np.clip(o, 0, 1), [(0, "#6BA2BD"), (0.45, BARB), (1, BARB_LT)]), fuse=False, mirror=True, surface="leaf")
    b.k.add("rib", outward(tube(at(P[::6, 0], P[::6, 1], np.zeros(11)), np.interp(np.linspace(0, 1, 11), [0, 0.3, 1], [0.0068, 0.0058, 0.0022]), seg=8, per=2)), RIB, "head", fuse=False, mirror=True, surface="leaf")


def add_legs(b):
    rows = ([(0.05, -0.05, 0.268), (0.068, -0.082, 0.245), (0.056, -0.104, 0.218), (0.041, -0.108, 0.2)], [(0.056, -0.03, 0.235), (0.082, -0.066, 0.205), (0.074, -0.082, 0.168), (0.062, -0.08, 0.148)], [(0.045, -0.002, 0.205), (0.064, -0.044, 0.172), (0.056, -0.05, 0.136), (0.047, -0.054, 0.114)])
    for i, P in enumerate(rows):
        k = (0.9, 1.0, 1.08)[i]; L = spline(P, n=22); t = np.linspace(0, 1, 22); r = k * np.interp(t, [0, 0.3, 0.6, 0.85, 1], [0.018, 0.0195, 0.0155, 0.0135, 0.009]); V, F = tube(L, r, seg=10, per=1); m = (len(V) - 2) // 10; q = np.concatenate([np.repeat(np.clip((np.arange(m) - 2) / 21, 0, 1), 10), [0, 1]])
        b.add(f"leg{i}", outward((V, F)), None, "body", tint=ramp(q, [(0, FUR_DK), (0.3, "#BDD0DF"), (0.7, FUR), (1, "#A8C0D4")]), fuse=False, mirror=True, surface="fur")
        T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
        for j, (s, n, ln) in enumerate(((5, 5, 0.034), (11, 5, 0.03), (16, 5, 0.025))):                                                          # its fur, a cuff of locks at three places
            x = unit(*np.cross(T[s], (0.2, 1, 0.1))); y = np.cross(T[s], x)
            for c in range(n):
                a = 2 * math.pi * (c + 0.5 * j) / n; o = x * math.cos(a) + y * math.sin(a)
                b.add(f"cuff{i}{j}{c}", lock(L[s] + o * r[s] * 0.72, T[s] + o * 0.24, ln * k, 0.0185 * k, 0.0095, up=o, flick=0.1), (FUR, "#BACEDE", FUR_LT)[(c + j) % 3], "body", fuse=False, mirror=True, surface="fur")
        e, d = L[-1], unit(*(T[-1] + (0, -0.25, -0.5)))
        for c, a in enumerate((-0.55, 0.0, 0.55)):
            w = unit(*(d + np.array([a, 0, 0]))); b.add(f"claw{i}{c}", outward(tube([e, e + w * 0.013 * k, e + w * 0.021 * k + (0, 0.002, -0.006), e + w * 0.024 * k + (0, 0.007, -0.013)], np.array([0.0062, 0.0056, 0.0036, 0.0008]) * k, seg=7, per=3)), CLAW, "body", fuse=False, mirror=True, surface="shell")


def auroramoth(src, dest):
    k = Kit(src, coat="fur"); b = Bird(k)
    add_body(b)
    k.paint(lambda P: 0.7 * smoothstep(0.27, 0.23, P[:, 2]), FUR_DK, on=["thorax", "back"])
    tree = b.skin(0.0042, 3)
    add_fur(b, tree); add_antennae(b); add_legs(b); add_wings(b)
    b.build(voxel=0.0057, smooth=3, band=0.005, wband=0.03); ease_wings(k, 0.62)
    n0 = unit(0.62, -0.78, 0.06); E = []
    for s in (1, -1):
        n = n0 * (s, 1, 1); h = tree.ray_cast(Vector(HC + (0.0275 * s, 0, 0.006) + n * 0.2), Vector(-n)); E.append((steady(k, np.array(h[0]), n, reach=0.0015), n))
    def look(u, v):
        t = np.clip(0.5 - 0.5 * v, 0, 1)[:, None]; c = srgb("#241A48") * (1 - t) + srgb("#5A4596") * t; r = np.hypot(u, v); c[r > 0.86] = srgb(INK)
        c[np.hypot((u + 0.3) / 0.26, (v - 0.42) / 0.22) < 1] = srgb("#EDF2FA"); c[np.hypot((u - 0.28) / 0.15, (v + 0.4) / 0.12) < 1] = srgb("#A898DC"); return c
    def lay(state):
        f = eye_look(state, look, srgb(FUR_LT), srgb(EYE), line=0.15)
        for s, (p, n) in zip((1, -1), E):
            k.decal(p, n, (0.0168, 0.0205), f if s > 0 else (lambda u, v: f(-u, v)), eps=0.0026, rings=22, segs=64)
    k.eye_states(lay)
    k.export(dest)


if __name__ == "__main__":
    auroramoth(*args())
