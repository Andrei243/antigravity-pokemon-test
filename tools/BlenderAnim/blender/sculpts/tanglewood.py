# Tanglewood (No. 2465 of our own, grown from Tangrowth) sculpted from nothing on the skeleton and clips of the game's
# own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/tanglewood.py -- <the export's Tanglewood.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/sinnoh/2465-Tanglewood.jpg): Tangrowth grown into a piece of jungle: a
# broad-shouldered heap of teal and blue vines, two small round eyes in a dark hollow between the vines that hang over
# its face, a crown of fern on its head and lesser ones on its shoulders, moss and leaves with pink and yellow flowers
# over the shoulders, the back and the hips; arms of twisted vine, one held out before it, that end in a spray of roots
# with pink buds; red feet with roots grown down over them.
# For others: fern (a frond of leaflets, one mesh), foliage (leaves strewn over any surface, one mesh), creep (a line
# that wanders over a surface), blossom (a five-petalled flower), twined (a rope of vines round a line).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, lumpy, ell, tube, hull, srgb, inside, smoothstep, unit, spline, outward, frames, axes, boxy, volume, eye_look, sibling, args

g = sibling("glacirune"); Bird, ramp, steady = g.Bird, g.ramp, g.steady

VINE, VINE2, VINE3, CORE, HOLLOW = "#2C6480", "#3C8790", "#27506F", "#1B3A4E", "#122530"
LEAF, LEAF2, LEAF3, FERN, FERN2, RIB = "#4C8049", "#3A6A43", "#6B9C57", "#5E9A52", "#7DB566", "#3C6B3C"
FOOT, SHIN, ROOT = "#B0463F", "#7C413C", "#4A6460"
MOSS = "#35603F"
PINK, PINK2, GOLD, GOLD2, BUD = "#E58FB0", "#C65E88", "#F0C24E", "#C98A2C", "#DE8D92"


def ropes(b, name, lines, bone, colours, seg=7, per=2, mirror=False):
    """Many vines in one mesh: (points, radii) each, taking the colours in turn; lit a little along their upper side."""
    Vs, Fs, Cs, at = [], [], [], 0
    for i, (P, R) in enumerate(lines):
        V, F = outward(tube(P, R, seg=seg, per=per)); L = spline(P, per=per); near = ((V[:, None] - L[None]) ** 2).sum(2).argmin(1)
        up = np.clip((V - L[near])[:, 2] / (max(R) + 1e-6), -1, 1); c = srgb(colours[i % len(colours)])
        Vs.append(V); Fs += [[q + at for q in f] for f in F]; at += len(V); Cs.append(c * (0.86 + 0.22 * up)[:, None])
    b.add(name, (np.vstack(Vs), Fs), None, bone, tint=np.clip(np.vstack(Cs), 0, 1), fuse=False, mirror=mirror, surface="leaf")


def creep(tree, p, way, long, r, n=9, wander=0.0, seed=0, sunk=0.75):
    """A line that sets out from p along way over the surface, wandering, r clear of it as a vine that thick lies."""
    rs = np.random.RandomState(seed); d = np.array(way, float); p = np.array(p, float); out = []; f, h = rs.uniform(1.2, 2.4), rs.uniform(0, 6)
    for i in range(n):
        q = tree.find_nearest(Vector(p)); m = np.array(q[1]); s = np.array(q[0])
        out.append(s + m * r * sunk); d = d - m * (d @ m); d = unit(*d); e = np.cross(m, d) * wander * math.sin(h + f * i)
        p = s + unit(*(d + e)) * long / (n - 1)
    return out


def fern(b, name, pts, W, bone, face, n=13, mirror=False, tones=(LEAF2, FERN, FERN2), droop=0.12):
    """A frond: a rib along pts and leaflets down both sides, broad below the middle and running to a point, W its half width."""
    m = 60; L = spline(pts, n=m); T, A, B = frames(L, face=face); Vs, Fs, Cs, at = [], [], [], 0
    long = float(np.linalg.norm(np.diff(L, axis=0), axis=1).sum()); lo, mid, hi = (srgb(c) for c in tones)
    for i in range(n + 1):
        t = 0.1 + 0.86 * i / n; j = min(int(t * (m - 1)), m - 1); w = W * np.interp(t, [0.1, 0.3, 0.5, 0.8, 1], [0.55, 1, 0.95, 0.55, 0.2]); hw = long * 0.86 / n * 0.47
        for s in ((1, -1) if i < n else (0,)):
            q = math.radians(np.interp(t, [0, 1], [66, 42])); d = unit(*(T[j] * math.cos(q) + A[j] * s * math.sin(q) - B[j] * droop)) if s else T[j]
            x = unit(*np.cross(d, B[j])); u = np.cross(x, d); u = u * np.sign(u @ B[j] or 1); p = L[j]
            V = np.array([p - d * 0.003, p + d * w * 0.35 + x * hw, p + d * w * 0.35 - x * hw, p + d * w * 0.75 + x * hw * 0.72, p + d * w * 0.75 - x * hw * 0.72, p + d * w, p + d * w * 0.4 + u * 0.005, p + d * w * 0.4 - u * 0.004])
            F = [[0, 1, 6], [1, 3, 6], [3, 5, 6], [5, 4, 6], [4, 2, 6], [2, 0, 6], [1, 0, 7], [3, 1, 7], [5, 3, 7], [4, 5, 7], [2, 4, 7], [0, 2, 7]]
            if volume(V, F) < 0:
                F = [f[::-1] for f in F]
            k = 0.35 + 0.65 * t; e = 0.86 if i % 2 else 1.0
            Vs.append(V); Fs += [[q_ + at for q_ in f] for f in F]; at += 8
            Cs.append(np.stack([lo, mid, mid, mid * (1 - k) + hi * k, mid * (1 - k) + hi * k, hi, lo * 0.4 + mid * 0.6, lo]) * e)
    r = np.interp(np.linspace(0, 1, 9), [0, 0.4, 1], [0.0085, 0.0068, 0.003]); V, F = outward(tube(L[np.linspace(0, m - 1, 9).astype(int)], r, seg=6, per=1))
    Vs.append(V); Fs += [[q_ + at for q_ in f] for f in F]; Cs.append(np.tile(srgb(RIB), (len(V), 1)))
    b.add(name, (np.vstack(Vs), Fs), None, bone, tint=np.clip(np.vstack(Cs), 0, 1), fuse=False, mirror=mirror, surface="leaf")


def foliage(b, name, tree, places, bone, seed, size=0.05, gap=0.024, tries=1400, tones=(LEAF2, LEAF, LEAF3), lift=0.5, most=400, down=False):
    """Leaves strewn over a surface wherever places(p, n) holds, none nearer another than gap, each lying down it and lifting its point."""
    rs = np.random.RandomState(seed); kept, Vs, Fs, Cs, at = [], [], [], [], 0; lo, mid, hi = (srgb(c) for c in tones)
    for _ in range(tries):
        d = rs.normal(size=3); d = unit(*d); o = np.array([0, 0, rs.uniform(0.15, 0.75)]); q = tree.ray_cast(Vector((d[0] * 0.33, d[1] * 0.25, 1.2)), Vector((0, 0, -1))) if down else tree.ray_cast(Vector(o + d * 0.7), Vector(-d))
        if q[0] is None or len(kept) >= most:
            continue
        p, m = np.array(q[0]), np.array(q[1])
        if not places(p, m) or any(((p - c) ** 2).sum() < gap * gap for c in kept):
            continue
        kept.append(p); w = np.array([m[0] * 0.5 + rs.uniform(-0.7, 0.7), m[1] * 0.5 + rs.uniform(-0.4, 0.4), -0.9]) + max(m[2] - 0.4, 0) * 3 * np.array([p[0] * 2, p[1] * 2, 0]); w = unit(*(w - m * (w @ m))); w = unit(*(w + m * lift * rs.uniform(0.5, 1.2)))
        x = unit(*np.cross(w, m)); u = np.cross(x, w); l = size * rs.uniform(0.75, 1.25); h = l * 0.33; p = p - m * 0.004
        V = np.array([p, p + w * l * 0.3 + x * h * 0.9, p + w * l * 0.3 - x * h * 0.9, p + w * l * 0.62 + x * h * 0.8, p + w * l * 0.62 - x * h * 0.8, p + w * l - u * l * 0.1, p + w * l * 0.45 + u * l * 0.13, p + w * l * 0.45 - u * l * 0.08])
        F = [[0, 1, 6], [1, 3, 6], [3, 5, 6], [5, 4, 6], [4, 2, 6], [2, 0, 6], [1, 0, 7], [3, 1, 7], [5, 3, 7], [4, 5, 7], [2, 4, 7], [0, 2, 7]]
        if volume(V, F) < 0:
            F = [f[::-1] for f in F]
        k = rs.rand(); c = lo * (1 - k) + mid * k if k < 0.35 else mid * (1 - k) + hi * k
        Vs.append(V); Fs += [[q_ + at for q_ in f] for f in F]; at += 8; Cs.append(np.stack([lo * 0.8, c * 0.92, c * 0.92, c, c, c * 1.12, c * 0.72, lo * 0.7]))
    b.add(name, (np.vstack(Vs), Fs), None, bone, tint=np.clip(np.vstack(Cs), 0, 1), fuse=False, surface="leaf")
    return kept


def blossom(b, name, p, n, r, bone, gold=False, turn=0.0):
    """A five-petalled flower lying open on a surface."""
    p, n = np.array(p, float), unit(*n); x, y = axes(n); c, e = (srgb(GOLD), srgb(GOLD2)) if gold else (srgb(PINK), srgb(PINK2)); Vs, Fs, Cs, at = [], [], [], 0
    for i in range(5):
        a = turn + 2 * math.pi * i / 5; d = x * math.cos(a) + y * math.sin(a); s = np.cross(n, d)
        V, F = hull([p, p + d * r * 0.55 + s * r * 0.36 + n * r * 0.2, p + d * r * 0.55 - s * r * 0.36 + n * r * 0.2, p + d * r + s * r * 0.2 + n * r * 0.34, p + d * r - s * r * 0.2 + n * r * 0.34, p + d * r * 0.55 + n * r * 0.08, p + d * r * 0.5 + n * r * 0.34], merge=0)
        k = np.clip((V - p) @ d / r, 0, 1)[:, None]; Vs.append(V); Fs += [[q + at for q in f] for f in F]; at += len(V); Cs.append(e * (1 - k) + c * k)
    V, F = ell(p + n * r * 0.26, (r * 0.24,) * 3, sub=2); Vs.append(V); Fs += [[q + at for q in f] for f in F]; Cs.append(np.tile(srgb("#F6E08A" if not gold else "#A8642A"), (len(V), 1)))
    b.add(name, (np.vstack(Vs), Fs), None, bone, tint=np.vstack(Cs), fuse=False, surface="leaf")


def twined(pts, wide, r, count, twist, seed=0, n=13):
    """The lines of count vines wound round a line, wide its half thickness at each point: (points, radii) each."""
    P = spline(pts, n=n); T, A, B = frames(P); W = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(wide)), wide); rs = np.random.RandomState(seed); out = []
    for i in range(count):
        a0 = 2 * math.pi * i / count + rs.uniform(-0.2, 0.2); w = twist * rs.uniform(0.7, 1.25); a = a0 + w * np.linspace(0, 1, n) + 0.25 * np.sin(np.linspace(0, 5, n) + i)
        out.append(([P[j] + (A[j] * math.cos(a[j]) + B[j] * math.sin(a[j])) * W[j] for j in range(n)], [r * rs.uniform(0.85, 1.15)] * n))
    return out


FC = np.array([0.0, -0.165, 0.692])                     # the hollow of the face


def add_body(k):
    k.add("heap", ell((0, 0.0, 0.43), (0.222, 0.182, 0.25)), CORE, "body")
    k.add("shoulders", ell((0, 0.02, 0.585), (0.272, 0.172, 0.15)), CORE, "body")
    k.add("back", ell((0, 0.075, 0.55), (0.2, 0.135, 0.18)), CORE, "body")
    k.add("hips", ell((0, 0.0, 0.285), (0.21, 0.17, 0.12)), CORE, "body")
    # mounds of moss over the shoulders, the back and the hips
    k.add("moundR", ell((0.205, 0.035, 0.655), (0.112, 0.118, 0.072), deform=lumpy(5, 4, 0.09)), MOSS, "body")
    k.add("moundL", ell((-0.205, 0.035, 0.645), (0.104, 0.112, 0.064), deform=lumpy(5, 4, 0.09)), MOSS, "body")
    k.add("moundB", ell((0, 0.125, 0.6), (0.21, 0.098, 0.125), deform=lumpy(7, 4, 0.08)), MOSS, "body")
    k.add("moundH", ell((0.158, 0.03, 0.275), (0.092, 0.15, 0.078), deform=lumpy(7, 4, 0.08)), MOSS, "body", mirror=True)
    # a dimple in the front of the head for the eyes to look out of
    dent = lambda V: V * (1 - 0.13 * np.exp(-((V[:, 0] / 0.55) ** 2 + ((V[:, 2] + 0.02) / 0.32) ** 2) ** 2) * (V[:, 1] < 0))[:, None]
    k.add("head", ell((0, -0.04, 0.695), (0.138, 0.142, 0.122), deform=dent, sub=5), CORE, "head")


def mossy(p):
    """Whether a place is under the green."""
    x, y, z = p
    return (z > 0.6 and abs(x) > 0.125) or (y > 0.09 and z > 0.5 + 0.03 * math.sin(x * 23)) or (0.2 < z < 0.335 and abs(x) > 0.12 and y > -0.13) or (y > 0.1 and 0.21 < z < 0.33 and abs(x) > 0.05)


def add_vines(b, tree):
    face = lambda P: any(((p[0] - 0) / 0.088) ** 2 + ((p[2] - FC[2]) / 0.04) ** 2 < 1 and p[1] < -0.08 for p in P)
    rs = np.random.RandomState(12); C = np.array([0, 0.01, 0.46]); body, head = [], []
    for i in range(96):                                                                     # over the whole heap, mostly running down
        y = 1 - 2 * (i + 0.5) / 96; a = i * 2.39996; q = math.sqrt(1 - y * y); d = np.array([math.sin(a) * q, -math.cos(a) * q, y])
        h = tree.ray_cast(Vector(C + d * 0.7), Vector(-d)); p = np.array(h[0])
        if p[2] > 0.72 or p[2] < 0.2:
            continue
        r = rs.uniform(0.0165, 0.0225); s = rs.choice([-1, 1]); P = creep(tree, p + (0, 0, 0.05), (s * rs.uniform(0.2, 1.4) * -d[1], s * rs.uniform(0.2, 1.4) * d[0], -1), rs.uniform(0.26, 0.42), r, wander=0.55, seed=i)
        if not face(P) and np.mean([mossy(q) for q in P]) < 0.45:
            body.append((P, [r * 0.7] + [r] * 7 + [r * 0.7]))
    # the great vines across its front, one over the other
    for i, (pts, r) in enumerate((([(0.2, -0.05, 0.62), (0.13, -0.17, 0.56), (0.03, -0.215, 0.5), (-0.06, -0.21, 0.42), (-0.05, -0.2, 0.34), (0.04, -0.2, 0.29), (0.15, -0.16, 0.27), (0.215, -0.07, 0.31)], 0.0265),
                                  ([(-0.21, -0.06, 0.58), (-0.17, -0.14, 0.5), (-0.08, -0.205, 0.47), (0.03, -0.222, 0.42), (0.12, -0.2, 0.36), (0.2, -0.115, 0.34), (0.232, 0.0, 0.38)], 0.027),
                                  ([(-0.215, -0.02, 0.42), (-0.18, -0.12, 0.35), (-0.1, -0.185, 0.3), (0.0, -0.202, 0.26), (0.08, -0.175, 0.205)], 0.0245),
                                  ([(-0.1, -0.16, 0.6), (-0.125, -0.185, 0.52), (-0.105, -0.205, 0.42), (-0.13, -0.19, 0.33), (-0.12, -0.17, 0.23), (-0.135, -0.15, 0.15)], 0.0215),
                                  ([(0.2, 0.11, 0.5), (0.1, 0.19, 0.46), (-0.02, 0.215, 0.4), (-0.13, 0.17, 0.39), (-0.21, 0.07, 0.43)], 0.0265),
                                  ([(-0.2, 0.09, 0.5), (-0.1, 0.18, 0.41), (0.02, 0.205, 0.35), (0.13, 0.155, 0.34), (0.215, 0.05, 0.37)], 0.0255))):
        ropes(b, f"great{i}", [([np.array(p) for p in pts], [r * 0.8] + [r] * (len(pts) - 2) + [r * 0.7])], "body", ((VINE2,), (VINE,))[i % 2], seg=9, per=5)
    # over the head: parted at the crown, hung down either side of the face, and a pair like moustaches under the eyes
    top = np.array([0, -0.02, 0.815])
    for i in range(26):
        a = math.radians(-180 + 360 * (i + 0.5) / 26); f = math.cos(a); r = rs.uniform(0.0155, 0.02); o = np.array([math.sin(a), -f, 0])
        if f > 0.8:
            continue
        head.append((creep(tree, top + o * 0.035, o + (0, 0, -0.1), rs.uniform(0.15, 0.21) if f < 0.5 else 0.36, r, n=10, wander=0.4, seed=100 + i, sunk=0.9), [r * 0.8] + [r] * 8 + [r * 0.6]))
    for s in (1, -1):
        for P, r in (([(0.01, -0.125, 0.808), (0.05, -0.16, 0.782), (0.095, -0.155, 0.74), (0.118, -0.145, 0.67), (0.095, -0.185, 0.6), (0.11, -0.2, 0.53), (0.09, -0.215, 0.47)], 0.0205),
                     ([(-0.02, -0.14, 0.8), (0.03, -0.172, 0.765), (0.078, -0.178, 0.735), (0.104, -0.172, 0.69), (0.082, -0.19, 0.635), (0.06, -0.205, 0.575), (0.075, -0.215, 0.51)], 0.018),
                     ([(0.004, -0.19, 0.655), (0.03, -0.196, 0.66), (0.058, -0.19, 0.645), (0.07, -0.192, 0.61), (0.05, -0.205, 0.57), (0.035, -0.21, 0.52)], 0.0165)):
            head.append(([np.array(p) * (s, 1, 1) + (0.006 * (s > 0), 0, 0.004 * s) for p in P], [r * 0.75] + [r] * (len(P) - 2) + [r * 0.55]))
    for i, (x, z, L) in enumerate(((-0.014, 0.63, 0.2), (0.016, 0.635, 0.23), (0.0, 0.6, 0.16))):    # the beard between
        head.append((creep(tree, (x, -0.2, z), (0.15 * (i - 1), 0, -1), L, 0.0155, n=8, wander=0.5, seed=140 + i, sunk=1.0), [0.011] + [0.0155] * 6 + [0.009]))
    ropes(b, "vines", body, "body", (VINE, VINE3, VINE2, VINE, VINE3)); ropes(b, "mane", head, "head", (VINE2, VINE, "#357C8C", VINE3), seg=8, per=3)
    # curls behind the crown, and ends hanging from under the belly
    ropes(b, "curls", [([np.array((0.06, 0.02, 0.8)), np.array((0.1, 0.03, 0.835)), np.array((0.145, 0.02, 0.84)), np.array((0.16, 0.005, 0.815)), np.array((0.14, -0.005, 0.8))], [0.013, 0.013, 0.012, 0.01, 0.007]),
                       ([np.array((-0.05, 0.05, 0.8)), np.array((-0.1, 0.06, 0.83)), np.array((-0.135, 0.04, 0.85)), np.array((-0.155, 0.03, 0.83))], [0.013, 0.012, 0.01, 0.006])], "head", (VINE2, VINE), per=4)
    hang = []
    for i in range(13):
        a = 2 * math.pi * (i + 0.3) / 13; p = np.array([0.085 * math.sin(a), -0.11 * math.cos(a), 0.22]); l = rs.uniform(0.09, 0.14); hang.append(([p, p + (0.006, 0, -l * 0.5), p + (rs.uniform(-0.02, 0.02), 0, -l)], [0.013, 0.012, 0.006]))
    ropes(b, "hang", hang, "body", (VINE3, VINE, VINE2), per=3)


def add_legs(b):
    k = b.k; rs = np.random.RandomState(31)
    k.add("thigh", ell((0.128, 0.0, 0.205), (0.106, 0.112, 0.105)), CORE, "leg{s}", mirror=True)
    k.add("shin", tube([(0.13, 0.0, 0.2), (0.135, -0.005, 0.09)], [0.082, 0.077]), SHIN, "leg{s}", mirror=True)
    k.add("heel", ell((0.137, -0.01, 0.045), (0.08, 0.085, 0.045), deform=boxy(2.3)), FOOT, "leg{s}", mirror=True)
    for i, (dx, y, r) in enumerate(((-0.055, -0.075, 0.036), (0.002, -0.095, 0.041), (0.06, -0.072, 0.036))):
        k.add(f"toe{i}", ell((0.138 + dx, y, 0.037), (r, 0.052, 0.037)), FOOT, "leg{s}", mirror=True)
    ends = []
    for i in range(11):                                                                     # vines down over the thigh, some on to the foot as roots
        a = 2 * math.pi * i / 11; o = np.array([math.sin(a), -math.cos(a), 0]); c = np.array([0.13, 0, 0]); l = rs.uniform(0.1, 0.15); r = rs.uniform(0.016, 0.02)
        ends.append(([c + o * 0.09 + (0, 0, 0.3), c + o * 0.118 + (0, 0, 0.23), c + o * 0.106 + (0.01 * math.sin(i * 2), 0, 0.16), c + o * 0.094 + (0, 0, max(0.3 - l * 1.7, 0.045))], [r, r, r * 0.85, r * 0.45]))
    ropes(b, "legvine", ends, "leg{s}", (VINE, VINE3, VINE2), per=4, mirror=True)
    roots = [([(0.135, -0.082, 0.16), (0.132, -0.09, 0.105), (0.11, -0.1, 0.075), (0.082, -0.108, 0.06), (0.058, -0.105, 0.03)], [0.013, 0.013, 0.0115, 0.009, 0.004]), ([(0.14, -0.082, 0.15), (0.142, -0.091, 0.1), (0.146, -0.118, 0.085), (0.135, -0.145, 0.06), (0.14, -0.15, 0.03)], [0.012, 0.012, 0.0105, 0.008, 0.004]),
             ([(0.145, -0.08, 0.155), (0.155, -0.088, 0.105), (0.18, -0.096, 0.08), (0.205, -0.098, 0.058), (0.222, -0.085, 0.03)], [0.013, 0.013, 0.0115, 0.009, 0.004])]
    ropes(b, "roots", [([np.array(p) for p in P], R) for P, R in roots], "leg{s}", (ROOT, "#567570", ROOT), per=4, mirror=True)


def add_green(b, tree):
    """Moss and leaves on the shoulders, the back and the hips, the ferns out of them, and the flowers."""
    foliage(b, "moss", tree, lambda p, n: mossy(p) and p[2] > 0.45 and p[2] < 0.745, "body", 5, size=0.068, gap=0.026, tries=3200, lift=0.42)
    foliage(b, "topmoss", tree, lambda p, n: mossy(p) and p[2] > 0.6 and n[2] > 0.45 and abs(p[0]) + p[1] > 0.12, "body", 6, size=0.066, gap=0.03, tries=900, lift=0.5, down=True)
    foliage(b, "skirt", tree, lambda p, n: mossy(p) and p[2] < 0.45, "body", 7, size=0.066, gap=0.028, tries=2600, lift=0.42)
    for i, (x, z, r) in enumerate(((0.125, 0.545, 0.05), (-0.135, 0.56, 0.042), (-0.135, 0.4, 0.034), (0.02, 0.335, 0.03))):       # tufts among the vines of its front
        q = tree.ray_cast(Vector((x, -0.9, z)), Vector((0, 1, 0))); p, n = np.array(q[0]) + (0, -0.022, 0), np.array(q[1])
        rs = np.random.RandomState(60 + i)
        for j in range(9):
            a = 2 * math.pi * j / 9 + rs.uniform(-0.3, 0.3); u, v = axes(n); w = u * math.cos(a) + v * math.sin(a) + n * 0.35 + (0, 0, -0.35); l = r * rs.uniform(0.9, 1.25); s = unit(*np.cross(unit(*w), n)); w = unit(*w)
            b.add(f"tuft{i}{j}", hull([p, p + w * l * 0.45 + s * l * 0.3, p + w * l * 0.45 - s * l * 0.3, p + w * l * 0.5 + n * l * 0.16, p + w * l], merge=0), (LEAF2, LEAF, LEAF3)[j % 3], "body", fuse=False, surface="leaf")
    face = (0.35, -0.9, 0.25)
    # the crown: a fan of tall fronds with others leaning out before and behind it
    for i, (a, y, L, w) in enumerate(((-78, -0.05, 0.215, 0.042), (-54, 0.07, 0.25, 0.05), (-31, -0.06, 0.262, 0.054), (-11, 0.1, 0.25, 0.053), (14, -0.03, 0.27, 0.056), (36, 0.07, 0.262, 0.054), (59, -0.05, 0.25, 0.05), (81, 0.05, 0.215, 0.042), (-22, 0.2, 0.2, 0.048), (30, 0.22, 0.2, 0.048))):
        q = math.radians(a); p = np.array([0.03 * math.sin(q), 0.0 + y * 0.3, 0.79]); d = np.array([math.sin(q), y * 2.0, math.cos(q)]); bow = np.array([0.0, 0.0, 0.035 + 0.05 * abs(math.sin(q))]); o = np.array([math.sin(q) * 0.04, y * 0.25, 0])
        fern(b, f"crown{i}", [p, p + d * L * 0.4 + bow * 0.8, p + d * L * 0.75 + bow * 0.8 + o * 0.6, p + d * L + o * 1.2 + bow * 0.05], w, "head", (0.25 + 0.3 * math.sin(q), -1 if y < 0.15 else 0.9, 0.35), n=15)
    for s, base in ((1, (0.2, 0.045, 0.685)), (-1, (-0.205, 0.045, 0.675))):
        for i, (a, L) in enumerate(((8, 0.15), (38, 0.17), (66, 0.15), (-22, 0.11))):
            q = math.radians(a) * s; p = np.array(base); d = np.array([math.sin(q), 0.12, math.cos(q)]); L = L * (1.0 if s > 0 else 0.85)
            fern(b, f"side{s}{i}", [p, p + d * L * 0.5 + (0, 0, 0.012), p + d * L + (0.012 * s, 0.01, -0.012 * abs(a) / 30)], 0.03, "body", (0.3 * s, -0.9, 0.3), n=9)
    # fronds hanging down the back and over the hips
    for i, (x, y, z, dx, L, w) in enumerate(((-0.13, 0.17, 0.54, -0.25, 0.17, 0.04), (0.0, 0.215, 0.53, 0.05, 0.2, 0.045), (0.13, 0.17, 0.545, 0.25, 0.18, 0.04), (0.1, 0.165, 0.34, 0.2, 0.16, 0.036), (-0.09, 0.17, 0.33, -0.15, 0.15, 0.036))):
        p = np.array([x, y, z]); d = unit(dx, 0.22, -1); fern(b, f"trail{i}", [p, p + d * L * 0.5 + (0, 0.018, 0), p + d * L], w, "body", (dx, 1, 0.3), n=9)
    for i, (x, y, z, dx, L) in enumerate(((-0.15, -0.155, 0.3, -0.12, 0.15), (-0.075, -0.18, 0.285, 0.1, 0.17), (0.17, -0.135, 0.31, 0.2, 0.15), (0.2, -0.05, 0.3, 0.4, 0.14), (-0.205, -0.05, 0.29, -0.4, 0.13))):
        p = np.array([x, y, z]); d = unit(dx, -0.12, -1); fern(b, f"apron{i}", [p, p + d * L * 0.5 + (0, -0.012, 0), p + d * L], 0.034, "body", (dx, -1, 0.3), n=9)
    for i, (x, y, z, gold, r) in enumerate(((0.14, -0.3, 0.685, 0, 0.03), (0.185, -0.3, 0.655, 0, 0.032), (0.2, -0.3, 0.605, 0, 0.028), (0.125, -0.3, 0.635, 1, 0.027), (0.115, -0.3, 0.54, 1, 0.031), (0.03, -0.3, 0.485, 0, 0.026), (0.07, -0.3, 0.345, 1, 0.028), (0.16, -0.3, 0.34, 0, 0.032), (0.125, -0.3, 0.3, 0, 0.026),
                                         (-0.17, -0.3, 0.64, 0, 0.031), (-0.1, -0.3, 0.315, 0, 0.027), (0.06, 0.4, 0.64, 1, 0.03), (-0.08, 0.4, 0.655, 0, 0.032), (0.15, 0.4, 0.6, 0, 0.032), (-0.14, 0.4, 0.58, 1, 0.029), (0.0, 0.4, 0.59, 0, 0.028), (0.12, 0.4, 0.33, 1, 0.028), (-0.14, 0.4, 0.31, 0, 0.03))):
        q = tree.ray_cast(Vector((x, y * 2, z)), Vector((0, -np.sign(y), 0)))
        if q[0] is None:
            q = tree.find_nearest(Vector((x, y * 0.4, z)))
        n = np.array(q[1]); blossom(b, f"flower{i}", np.array(q[0]) + n * (0.028 if mossy(q[0]) else 0.034), unit(*(n + np.array([0.1, 0.35 * np.sign(y), 0.2]))), r, "body", gold=bool(gold), turn=i)


ARMR = ([(0.215, 0.0, 0.6), (0.3, -0.005, 0.535), (0.345, -0.02, 0.42), (0.352, -0.045, 0.3), (0.345, -0.06, 0.2)], [0.062, 0.07, 0.068, 0.058, 0.044])
ARML = ([(-0.215, 0.0, 0.59), (-0.29, -0.015, 0.505), (-0.325, -0.07, 0.42), (-0.335, -0.16, 0.38), (-0.345, -0.235, 0.4)], [0.06, 0.068, 0.062, 0.052, 0.04])


def bud(b, name, p, d, r, bone):
    d = unit(*d); x, y = axes(d); V, F = ell((0, 0, 0), (r, r, r * 1.45), deform=lambda V: V * np.stack([(1 + 0.12 * np.cos(3 * np.arctan2(V[:, 1], V[:, 0]))) * (1 - 0.25 * V[:, 2])] * 2 + [np.ones(len(V))], 1), sub=3)
    c = ramp(V[:, 2] / r / 2.9 + 0.5, [(0, "#A8646C"), (0.4, BUD), (1, "#F0ACAE")]); b.add(name, outward((V @ np.stack([x, y, d]) + np.array(p) + d * r * 0.9, F)), None, bone, tint=c, fuse=False, surface="leaf")


def add_arms(b):
    k = b.k; rs = np.random.RandomState(41)
    for side, (P, W) in (("R", ARMR), ("L", ARML)):
        k.add(f"arm{side}", tube(P, [w * 1.02 for w in W], seg=14), CORE, f"arm{side}")
        L = twined(P, [w * 0.93 for w in W], 0.0255, 9, 2.6, seed=ord(side)); s = 1 if side == "R" else -1; e, d = np.array(P[-1]), unit(*(np.array(P[-1]) - np.array(P[-2])))
        ropes(b, f"twine{side}", [(q, [r[0] * 0.8] + r[1:-1] + [r[-1] * 0.7]) for q, r in L], f"arm{side}", (VINE2, VINE, VINE2, VINE3), seg=8, per=3)
        lines = []; x, y = axes(d)
        for i in range(11):                                                                 # the spray of roots it ends in
            a = 2 * math.pi * i / 11; o = x * math.cos(a) + y * math.sin(a); r = 0.0125
            if side == "R":
                l = rs.uniform(0.11, 0.155); q = [e + o * 0.03 - d * 0.05, e + o * 0.045 + d * 0.03, e + o * 0.055 + (0.012 * math.sin(i * 2.1), 0, -l * 0.6), e + o * (0.06 + 0.02 * math.sin(i * 1.7)) + (0, 0, -l)]; q = [np.array([p[0], p[1], max(p[2], 0.03)]) for p in q]
                lines.append((q, [r * 1.2, r * 1.1, r * 0.9, r * 0.45]))
                if i in (2, 6, 9):
                    bud(b, f"budR{i}", q[-1], q[-1] - q[-2], 0.019, "armR")
            else:
                l = rs.uniform(0.085, 0.12); w = unit(*(d * 0.75 + o * 0.95 + (0, 0, 0.12))); q = [e + o * 0.028 - d * 0.05, e + o * 0.04 + d * 0.02, e + w * l * 0.62 + d * 0.02, e + w * l + (0, 0, 0.03 * math.sin(i * 2.3)) + d * 0.02]
                lines.append((q, [r * 1.2, r * 1.15, r * 0.95, r * 0.55]))
                if i % 2 == 0:
                    bud(b, f"budL{i}", q[-1], q[-1] - q[-2], 0.0205, "armL")
        ropes(b, f"spray{side}", lines, f"arm{side}", ("#4F9696", VINE2, VINE), seg=7, per=4)
        # loose ends, leaves and flowers along it
        free = []
        for i, t in enumerate((1, 2, 3)):
            c = np.array(P[t]); o = unit(0.5 * s, -0.4 + 0.5 * i, 0.1); free.append(([c + o * W[t] * 0.8, c + o * (W[t] + 0.028) + (0, 0, -0.012), c + o * (W[t] + 0.045) + (0, 0, -0.05), c + o * (W[t] + 0.03) + (0, 0, -0.085)], [0.011, 0.0105, 0.009, 0.005]))
            for j in (0, 1):
                w = unit(*(o + (0.3 * (j * 2 - 1), 0.2, 0.55 - 0.3 * j))); q = c + o * W[t]; z = unit(*np.cross(w, (0, -1, 0.2)))
                V, F = hull([q, q + w * 0.028 + z * 0.013, q + w * 0.028 - z * 0.013, q + w * 0.026 + (0, -0.006, 0.004), q + w * 0.058], merge=0); b.add(f"armleaf{side}{i}{j}", (V, F), LEAF if j else FERN, f"arm{side}", fuse=False, surface="leaf")
        ropes(b, f"free{side}", free, f"arm{side}", (VINE2, VINE), per=4)
        for i, (t, gold) in enumerate(((1, False), (2, False), (2, True))):
            c = np.array(P[t]) + (0, 0, 0.03 * i); o = unit(0.55 * s, -1, 0.15 + 0.3 * i) if i < 2 else unit(s, 0.6, 0.3); blossom(b, f"armflower{side}{i}", c + o * (W[t] + 0.027), o, 0.027, f"arm{side}", gold=gold, turn=i)


def look(u, v):
    c = np.tile(srgb("#F4F1E4"), (len(u), 1)); r = np.hypot(u - 0.0, v - 0.02)
    c[r < 0.5] = srgb("#0C1014"); c[np.hypot(u + 0.2, v - 0.24) < 0.17] = (1, 1, 1)
    return c


def brow_cut(th, at=0.2, slope=0.5):
    """A round eye's outline cut straight by a brow that falls toward the nose: the Fierce eye, rim and all."""
    d = math.sin(th) - slope * math.cos(th)
    return min(1.0, at / d) if d > 1e-6 else 1.0


def tanglewood(src, out):
    k = Kit(src, coat="leaf"); b = Bird(k)
    add_body(k)
    k.paint(lambda P: inside(np.hypot(P[:, 0] / 0.095, (P[:, 2] - FC[2]) / 0.05) - 1, 0.1) * (P[:, 1] < -0.06), HOLLOW)

    tree = b.skin(0.0085, 3)
    add_vines(b, tree); add_legs(b); add_green(b, tree)
    b.build(voxel=0.0095, smooth=3, band=0.006, wband=0.05)
    E = [(steady(k, np.array((0.037 * s, FC[1], FC[2] + 0.004)), unit(0.12 * s, -1, 0.06), reach=0.0024), unit(0.12 * s, -1, 0.06)) for s in (1, -1)]
    def eyes(state):
        f = eye_look("Open" if state == "Fierce" else state, look, srgb(HOLLOW), srgb("#0A1218" if state in ("Open", "Fierce") else "#B9CFC9"), line=0.2)
        for s, (p, n) in zip((1, -1), E):
            o = (lambda th, s=s: brow_cut(th if s > 0 else math.pi - th)) if state == "Fierce" else None
            if state in ("Open", "Fierce"):
                k.decal(p, n, (0.03, 0.03), "#0A1218", eps=0.0035, rings=6, segs=48, outline=o)
            k.decal(p, n, (0.0245, 0.0245), f if s > 0 else (lambda u, v, f=f: f(-u, v)), eps=0.0055, rings=30, segs=72, surface="shell" if state in ("Open", "Fierce") else None, outline=o)
    k.eye_states(eyes)
    add_arms(b); b.build(name="arms", voxel=0.0095, smooth=3)
    k.export(out)


if __name__ == "__main__":
    tanglewood(*args())
