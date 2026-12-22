# Ursabrun (Carpathia No. 10054) sculpted from nothing on the skeleton and clips of the game's own export of it:
#   blender --background --factory-startup --python sculpts/ursabrun.py -- <the export's Ursabrun.glb> <out.glb>
# From its picture (docs/art/reference/gemini/carpathia/10054-Ursabrun.jpg) and its brief: the great brown bear of the
# mountain. All its weight is ahead: a hump over the shoulders higher than anything else, forelegs like tree trunks bent
# at the elbow and set wide, long stone-grey claws, a head hung low before them. A grizzled silver mane starts between
# the ears, falls behind the cheeks and lies back over the hump in long locks; the coat is brown and runs down each
# leg by itself, in ragged tongues, into a warm dark brown; a pale honey crescent on the breast; moss and sprigs of fir on the flanks; small calm deep-set
# eyes in dark sockets on either side of a cream muzzle with an amber nose.
#
# The frame (head, ears, paws, creases, the fur behind the legs) is speleurs.py's, the coat lupling.py's Fur. The mane is
# falls named mane<row>, each with where its locks lie (part["locks"]: a lock's line, its way out of the skin, half its
# width), for ursabruntale.py, which lays a slab of granite on each.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, unit, spline, outward, sibling, args

sp = sibling("speleurs")
lu, mu, f_ = sp.lu, sp.mu, sp.f_
loft, mix, limb, lick, Fur, Frame = sp.loft, sp.mix, sp.limb, sp.lick, sp.Fur, sp.Frame

COAT, SHADE, DEEP, DARK, DARK2 = "#8A5E3E", "#65432C", "#4A3325", "#5A4032", "#48332A"
COAT2, MID, BROW = "#7E5538", "#724D37", "#33241D"
MANE, MANE2, MANE3, UNDER = "#A8A4A0", "#B5B1AC", "#979289", "#79746F"
CREAM, CREAM2, NOSE, INK, SOCKET = "#DDCDAD", "#BFAE8F", "#A56229", "#1E1714", "#38291F"
MOON, MOSS, MOSS2, FIR, FIR2 = "#DDB078", "#5E6D31", "#76853B", "#3F5A34", "#577544"
CLAW, EARIN = "#77706B", "#4B3226"

# Skeleton: body (0, 0, 0.55), head (0, -0.32, 0.62), ears (+-0.09, -0.39, 0.71), legs (+-0.13, -0.2, 0.48),
# hinds (+-0.13, 0.22, 0.48), tail (0, 0.36, 0.6).
VOXEL, SMOOTH = 0.0126, 3


def add_body(k):
    k.add("trunk", loft([((0, y, z), w, lo, hi) for y, z, w, lo, hi in (
        (-0.31, 0.52, 0.11, 0.13, 0.14), (-0.26, 0.525, 0.175, 0.19, 0.235), (-0.17, 0.535, 0.22, 0.235, 0.325), (-0.06, 0.53, 0.22, 0.255, 0.32),
        (0.05, 0.52, 0.21, 0.255, 0.25), (0.15, 0.525, 0.205, 0.225, 0.2), (0.22, 0.525, 0.185, 0.19, 0.18), (0.27, 0.52, 0.135, 0.145, 0.14), (0.295, 0.515, 0.075, 0.08, 0.08))], (0, 0, 1), sq=2.12, seg=32), COAT, "body")
    k.add("rump", ell((0, 0.165, 0.515), (0.195, 0.15, 0.19)), COAT, "body")
    k.add("neck", loft([((0, -0.17, 0.64), 0.175, 0.17, 0.2), ((0, -0.27, 0.64), 0.16, 0.16, 0.175), ((-0.005, -0.35, 0.63), 0.13, 0.125, 0.13)], (0, 0, 1)), COAT, "head")
    for s, side, dy in ((1, "R", 0.0), (-1, "L", 0.05)):
        k.add(f"shoulder{side}", ell((0.17 * s, -0.17, 0.52), (0.105, 0.14, 0.18), rot=(-10, 0, 0)), COAT, f"leg{side}")
        limb(k, f"fore{side}", s, [((0.13, -0.19, 0.5), 0.1, 0.13, 0.14), ((0.178, -0.18, 0.4), 0.112, 0.125, 0.135), ((0.206, -0.15 + dy * 0.3, 0.3), 0.1, 0.1, 0.112),
                                   ((0.217, -0.185 + dy * 0.7, 0.2), 0.096, 0.098, 0.096), ((0.219, -0.23 + dy, 0.115), 0.085, 0.086, 0.082), ((0.219, -0.245 + dy, 0.055), 0.084, 0.08, 0.076)], DARK, f"leg{side}")
        sp.bear_foot(k, f"f{side}", (0.222 * s, -0.275 + dy, 0), 0.19, 0.2, 0.082, DARK, INK, f"leg{side}", yaw=9 * s, toes=5, claws=CLAW, claw=(0.5, 0.098), droop=0.32)
    for s, side, dy in ((1, "R", 0.0), (-1, "L", -0.05)):
        k.add(f"thigh{side}", ell((0.145 * s, 0.165, 0.42), (0.118, 0.15, 0.18)), COAT, f"hind{side}")
        limb(k, f"hind{side}", s, [((0.12, 0.17, 0.47), 0.112, 0.14, 0.13), ((0.162, 0.16, 0.38), 0.116, 0.138, 0.132), ((0.186, 0.13 + dy * 0.5, 0.28), 0.104, 0.112, 0.115),
                                   ((0.191, 0.175 + dy * 0.8, 0.18), 0.087, 0.088, 0.094), ((0.193, 0.205 + dy, 0.11), 0.08, 0.079, 0.083), ((0.193, 0.19 + dy, 0.055), 0.083, 0.078, 0.076)], DARK, f"hind{side}")
        sp.bear_foot(k, f"h{side}", (0.196 * s, 0.15 + dy, 0), 0.182, 0.205, 0.078, DARK, INK, f"hind{side}", yaw=8 * s, toes=4, claws=CLAW, claw=(0.36, 0.09), droop=0.35)
    # the tail: a short thick stub, its fur one bundle of thick locks closed over it
    k.add("tail", ell((0, 0.33, 0.572), (0.044, 0.042, 0.062), rot=(14, 0, 0)), COAT, "tail")
    for i, (x, low, c) in enumerate(((-0.034, 0.0, COAT2), (0.034, 0.008, COAT2), (-0.017, -0.006, COAT), (0.019, 0.0, COAT), (0.001, -0.016, COAT))):
        back = 0.012 * (1 - abs(x) / 0.034); P = np.array([(x * 0.5, 0.318, 0.64), (x * 1.05, 0.346 + back, 0.615), (x * 1.25, 0.362 + back, 0.57), (x * 1.0, 0.366 + back, 0.525), (x * 0.45, 0.362 + back, 0.478 + low)])
        k.add(f"tuft{i}", lu.lick(P, [0.012, 0.026, 0.03, 0.022, 0.0015], np.array((x * 14, 1, 0.15)), 0.55), c, "tail", fuse=False)


def head_frame(k):
    return Frame(k, (-0.018, -0.415, 0.595), 0.152, yaw=-24, pitch=-4, roll=-3)


def add_head(k, F):
    sp.bear_head(k, F, COAT, CREAM, NOSE, cheek=1.04, dome=0.96, muzzle=0.86, nose_r=0.3, nose_at=(-1.5, -0.13))
    F.add("brow", tube([(0.14, -0.96, 0.16), (0.38, -0.96, 0.25), (0.64, -0.8, 0.31), (0.86, -0.54, 0.26)], [0.09, 0.13, 0.13, 0.08]), COAT, both=True)
    F.add("lip", tube([(-0.26, -1.14, -0.68), (0, -1.28, -0.72), (0.26, -1.14, -0.68)], [0.1, 0.12, 0.1]), CREAM2)
    sp.bear_ear(k, F, (0.75, 0.1, 0.82), 0.27, COAT, EARIN, hair=COAT)


# Where the coat turns into the dark on each leg: (its side, before or behind, where round, how high it starts and ends, phase)
LEGS = ((1, -1, (0.2, -0.17), 0.47, 0.19, 0.0), (-1, -1, (0.2, -0.17), 0.44, 0.165, 2.1), (1, 1, (0.18, 0.16), 0.455, 0.175, 4.0), (-1, 1, (0.18, 0.16), 0.48, 0.21, 5.2))


def grade(P):
    """How far down from the coat (1) into the dark of the legs (0) each place is: a tall run on each leg by itself, its
    edge in long tongues of hair."""
    tri = lambda a: np.abs((a % 2) - 1); G = np.ones(len(P))
    for s, h, (cx, cy), hi, lo, ph in LEGS:
        on = (P[:, 0] * s > 0) & (P[:, 1] * h > (0 if h < 0 else -0.02)); a = np.arctan2(P[:, 1] - cy, P[:, 0] * s - cx)
        jag = 0.3 * (tri(a * 2.2 + ph) ** 1.4 - 0.4) + 0.3 * (tri(a * 5.1 + 2.3 * ph) - 0.5) + 0.5 * np.exp(-((a - 1.57) / 0.6) ** 2)     # lower behind the elbow and the thigh
        G = np.where(on, np.clip((P[:, 2] - lo) / (hi - lo) + jag * smoothstep(0.1, 0.2, P[:, 2]), 0, 1), G)
    return np.where(P[:, 2] < 0.12, 0, G)


def skin(F):
    def colour(P, C):
        x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]; q = F.back(P); a = np.abs(q[:, 0])
        hd = inside(np.linalg.norm(q * (0.88, 0.6, 0.95), axis=1) - 1.25, 0.05) * (q[:, 1] < 0.35)
        body = 1 - hd; u = grade(P); leg = body * np.maximum(smoothstep(0.085, 0.125, x), smoothstep(0.24, 0.2, z))
        C = mix(C, COAT, body); C = mix(C, SHADE, 0.7 * body * smoothstep(0.36, 0.29, z) * (1 - leg))
        C = mix(C, MID, leg * smoothstep(0.9, 0.7, u)); C = mix(C, DARK, leg * smoothstep(0.52, 0.3, u))
        C = mix(C, DARK2, 0.7 * leg * smoothstep(0.16, 0.08, np.abs(x - 0.12) + 0.02) * smoothstep(0.3, 0.2, z) * smoothstep(0.13, 0.1, x))
        C = mix(C, SHADE, 0.75 * np.exp(-((x / 0.075) ** 2) ** 2 - ((z - 0.468) / 0.03) ** 2) * (y > 0.2))      # in the shade of the tail
        # the crescent on the breast: two horns up to the shoulders, broad and cleft in the middle
        c0 = 0.362 + 0.62 * x + 0.9 * x * x; w = 0.036 * np.sqrt(np.clip(1 - (x / 0.135) ** 2, 0, 1)) * (1 - 0.25 * smoothstep(0.02, 0.0, x))
        C = mix(C, MOON, smoothstep(0.004, -0.004, np.abs(z - c0) - w) * (y < -0.14) * (x < 0.135) * body)
        # grey under the mane
        r = np.hypot(x, z - 0.62); an = np.degrees(np.arctan2(x, z - 0.62)); lim = np.interp(y, [-0.5, -0.4, -0.3, -0.18, -0.05, 0.08, 0.13], [0, 50, 96, 92, 62, 26, 0])
        C = mix(C, UNDER, smoothstep(4, -4, an - lim) * (y > -0.47) * (y < 0.13) * (r > 0.05) * (1 - hd * (q[:, 1] < 0.2)))
        # the face: dark sockets, the cream muzzle that starts in a point between them
        C = mix(C, SHADE, 0.75 * smoothstep(-0.62, -0.86, q[:, 2]) * hd)
        w = np.interp(q[:, 2], [-1.0, -0.72, -0.4, -0.08, 0.1, 0.18], [0.42, 0.52, 0.47, 0.32, 0.22, 0.1])
        pal = smoothstep(0.03, -0.02, a - w) * smoothstep(-0.5, -0.62, q[:, 1]) * (q[:, 2] > -1.02) * smoothstep(0.2, 0.17, q[:, 2])
        C = mix(C, COAT, hd * (1 - pal) * smoothstep(-0.95, -0.8, q[:, 2]))
        s = np.hypot((a - 0.54) / 0.33, (q[:, 2] - 0.02 - 0.16 * (a - 0.5)) / 0.24)
        C = mix(C, SOCKET, smoothstep(1.06, 0.92, s) * (q[:, 1] < -0.4) * hd)
        C = mix(C, CREAM, pal * hd); return mix(C, CREAM2, pal * hd * smoothstep(-0.58, -0.68, q[:, 2]))
    return colour


# The mane, row by row from the tail end forward, each over the one behind it: (y, up and down of its axis, degrees each way,
# locks, how long, half as wide, the way of the middle one, the way of the outer ones, bone)
ROWS = (
    (0.06, 0.6, 26, 5, 0.12, 0.034, (0, 1, -0.05), (0.35, 1, -0.55), "body"),
    (0.0, 0.6, 42, 7, 0.13, 0.037, (0, 1, 0.1), (0.35, 0.9, -0.75), "body"),
    (-0.06, 0.6, 58, 9, 0.14, 0.039, (0, 1, 0.3), (0.3, 0.8, -0.95), "body"),
    (-0.115, 0.6, 72, 10, 0.14, 0.039, (0, 1, 0.45), (0.2, 0.7, -1.0), "body"),
    (-0.17, 0.6, 86, 11, 0.145, 0.039, (0, 0.95, 0.7), (0.15, 0.6, -1.1), "body"),
    (-0.22, 0.6, 96, 12, 0.145, 0.038, (0, 0.8, 0.9), (0.12, 0.5, -1.2), "body"),
    (-0.27, 0.6, 102, 12, 0.14, 0.036, (0, 0.8, 0.9), (0.12, 0.45, -1.2), "body"),
    (-0.32, 0.6, 96, 10, 0.095, 0.033, (0, 0.85, 0.8), (0.2, 0.55, -1.1), "head"),
    (-0.36, 0.6, 46, 6, 0.09, 0.03, (0, 0.95, 0.5), (0.4, 0.9, -0.3), "head"))


def add_mane(k, fur):
    rs = np.random.RandomState(12)
    way = lambda t: np.array(mid) * (1 - abs(t) ** 1.2) + np.array(out) * (1 if t > 0 else -1, 1, 1) * abs(t) ** 1.2
    def root(t, dy):
        a = math.radians(t * a0); o = np.array([0, y + dy, zc]); d = np.array([math.sin(a), 0, math.cos(a)]); h = fur.tree.ray_cast(Vector(o + d * 0.6), Vector(-d))[0]
        return np.array(h) if h is not None else o + d * 0.2
    for r, (y, zc, a0, n, L, w, mid, out, bone) in enumerate(ROWS):
        T = np.linspace(-1, 1, 2 * n + 1); locks = []
        for i in range(n):
            t = (i + 0.5) / n * 2 - 1; P, nn = fur.path(root(t, 0), way(t) + rs.uniform(-0.1, 0.1, 3), (L + 0.045) * rs.uniform(0.85, 1.18), w, 0.13, 0.3, 0.32, 0.7); locks.append((P, nn, w * rs.uniform(0.88, 1.12)))
        m = round(n * 1.6); T = np.linspace(-1, 1, 2 * m + 1)                                         # hair: longer and narrower than the locks
        fur.tier(f"mane{r}", [root(t, 0.008 * math.sin(t * 23 + r)) for t in T], [way(t) for t in T], m, L * 1.35 * np.array((0.4, 0.75, 1, 1, 1) if r > 3 else (1, 1)), 0.035, (MANE3, MANE, MANE2, MANE)[r % 4], "head" if r > 7 else "body", flick=0.09, lift=0.012 + 0.002 * (r % 3), thick=0.006, wild=0.34, ridge=0.36, sway=0.18, sharp=1.05, per=4)
        k.parts[-1]["locks"] = locks
    # a few long locks free of the falls: over the crest's end and behind the cheeks
    y, zc, a0, mid, out = -0.28, 0.6, 102, (0, 0.8, 0.9), (0.1, 0.35, -1.2)
    for i, (t, L, c) in enumerate(((0.5, 0.17, MANE2), (0.62, 0.2, MANE), (0.72, 0.18, MANE3), (0.81, 0.22, MANE2), (0.9, 0.2, MANE), (0.97, 0.17, MANE3), (-0.52, 0.16, MANE), (-0.63, 0.14, MANE2))):
        fur.lay(f"manelock{i}", root(t, 0), way(t), L * 0.86, 0.023, c, "body", flick=0.1, lift=0.7, free=0.4, sink=0.2, f=0.5)



def add_fur(k, F):
    fur = Fur(k, VOXEL, SMOOTH, 11); g = F.g
    at = lambda L, m: [F.at(np.array(p) * m) for p in L]
    for s, side in ((1, "R"), (-1, "L")):
        m = np.array([s, 1, 1.0])
        fur.tier(f"ruffb{side}", at([(0.97, 0.4, 0.4), (1.12, 0.4, 0.0), (1.1, 0.36, -0.42), (0.82, 0.22, -0.82), (0.35, 0.05, -1.0)], m), F.way(np.array((0.3, 0.9, -0.9)) * m), 10, 0.55 * g, 0.16 * g, SHADE, "head", flick=0.18, thick=0.005, wild=0.35)
        fur.tier(f"ruff{side}", at([(0.98, 0.12, 0.35), (1.12, 0.08, -0.05), (1.08, 0.02, -0.45), (0.78, -0.12, -0.84), (0.3, -0.25, -1.0)], m), F.way(np.array((0.32, 0.9, -0.95)) * m), 10, 0.5 * g, 0.12 * g, COAT, "head", flick=0.16, lift=0.001, thick=0.004, wild=0.35, ridge=0.1); sp.bury(fur, 10)
        fur.tier(f"jaw{side}", at([(0.88, -0.12, -0.72), (0.66, -0.3, -0.88), (0.36, -0.45, -0.96), (0.02, -0.5, -0.99)], m), F.way(np.array((0.3, 0.6, -0.9)) * m), 7, 0.4 * g, 0.08 * g, SHADE, "head", flick=0.14, lift=0.001, thick=0.004, wild=0.35, ridge=0.1)
        # ragged dark brows, down toward the nose
        for i, (p, d, L) in enumerate((((0.24, -1.05, 0.13), (0.8, -0.1, 0.5), 0.26), ((0.38, -1.02, 0.2), (0.85, 0.1, 0.42), 0.28), ((0.55, -0.95, 0.26), (0.85, 0.3, 0.3), 0.3), ((0.72, -0.82, 0.28), (0.7, 0.6, 0.15), 0.26))):
            fur.lay(f"browhair{side}{i}", F.at(np.array(p) * m), F.way(np.array(d) * m), L * g, 0.062 * g, BROW, "head", flick=0.18, lift=0.2, free=0.4, sink=0.5, f=0.4)
        # a few short locks behind the elbow and the thigh, flat in the coat's own colour
        for i, (o, L, c, bone) in enumerate((((0.2, -0.05, 0.4), 0.06, COAT2, "leg"), ((0.18, 0.29, 0.44), 0.075, COAT2, "hind"))):
            line = [fur.tree.find_nearest(Vector((np.array(o) + (x, -4 * x * x, 0.1 * x)) * m))[0] for x in (-0.045, -0.02, 0.005, 0.03, 0.05)]
            fur.tier(f"elbow{side}{i}", [np.array(p) for p in line], np.array((0.03, 0.1, -1)) * m, 3, L, 0.05, c, f"{bone}{side}", flick=0.04, lift=0.002, thick=0.004, wild=0.35, ridge=0.2, sway=0.12); sp.bury(fur, 3)
        # broad low falls along the ribs and over the haunch, back and down
        for i, (pts, way, n, L, c, bone) in enumerate((
                (((0.1, 0.01, 0.76), (0.19, 0.0, 0.67), (0.22, -0.01, 0.56), (0.21, -0.01, 0.46)), (0, 1, -0.45), 5, 0.12, COAT2, "body"),
                (((0.08, 0.085, 0.72), (0.17, 0.08, 0.65), (0.21, 0.075, 0.55), (0.2, 0.07, 0.45)), (0, 1, -0.55), 5, 0.12, COAT, "body"),
                (((0.07, 0.17, 0.69), (0.15, 0.165, 0.63), (0.2, 0.15, 0.55)), (0, 1, -0.75), 4, 0.12, COAT2, f"hind{side}"))):
            fur.tier(f"rib{side}{i}", [np.array(p) * m for p in pts], np.array(way) * m, n, L, 0.05, c, bone, flick=0.05, lift=0.003, thick=0.004, wild=0.4, ridge=0.16, sway=0.2); sp.bury(fur, n)
    # the rump on either side of the tail, and the tail: a short thick stub
    for j, (s, z, n, c) in enumerate(((1, 0.53, 3, COAT2), (-1, 0.55, 3, COAT2), (1, 0.61, 3, COAT), (-1, 0.62, 3, COAT))):
        line = [fur.tree.ray_cast(Vector((x * s, 0.8, z - 0.25 * x)), Vector((0, -1, 0)))[0] or (x * s, 0.3, z) for x in np.linspace(0.07, 0.165, 6)]
        fur.tier(f"rump{j}", [np.array(p) for p in line], (0.15 * s, 0.2, -1), n, 0.1, 0.05, c, "body", flick=0.05, lift=0.003, thick=0.004, wild=0.4, ridge=0.16, sway=0.2); sp.bury(fur, n)
    return fur


def moss(k, name, tree, c, look, size, seed, bone="body", drop=1.6, rings=6, segs=44):
    """A cushion of moss grown on the coat: met on the way to c from look, size half as wide, drop as many times as tall,
    its rim eaten into bays; lighter on its crown."""
    rs = np.random.RandomState(seed); look = unit(*look); x = unit(*np.cross(look, (0, 0, 1.0))); u = np.cross(x, look); x = -x; V, C = [], []
    ph = rs.uniform(0, 6, 5)
    for i in range(rings + 1):
        r = i / rings
        for j in range(segs):
            th = 2 * math.pi * j / segs
            R = size * (1 + 0.24 * math.sin(3 * th + ph[0]) + 0.2 * math.sin(5 * th + ph[1]) + 0.15 * math.sin(8 * th + ph[2]) + 0.09 * math.sin(13 * th + ph[3]))
            p = np.array(c, float) + (x * math.cos(th) + u * math.sin(th) * drop + x * 0.35 * math.sin(th) * math.sin(ph[4])) * R * r
            h = tree.ray_cast(Vector(p + look * 0.25), Vector(-look)); q, n = (np.array(h[0]), np.array(h[1])) if h[0] is not None else (p, look)
            bump = 0.0085 * math.sqrt(max(0, 1 - r ** 4)) * (1 + 0.35 * math.sin(p[1] * 210 + 1.3 * math.sin(p[2] * 190)) * (r < 1)) - 0.004 * (r == 1)
            V.append(q + n * bump); C.append(mix(srgb(MOSS)[None], MOSS2, np.array([smoothstep(0.75, 0.2, r + 0.35 * math.sin(p[2] * 130 + p[1] * 90))]))[0])
    F = [[i * segs + j, i * segs + (j + 1) % segs, (i + 1) * segs + (j + 1) % segs, (i + 1) * segs + j] for i in range(rings) for j in range(segs)]
    V, F = np.array(V), np.array(F); a = np.cross(V[F[:, 2]] - V[F[:, 0]], V[F[:, 3]] - V[F[:, 1]])
    F = (F if (a @ look).sum() > 0 else F[:, ::-1])[segs:]; V[0] = V[:segs].mean(0)                      # one point in the middle
    fan = [[0, j, i] if (a @ look).sum() > 0 else [0, i, j] for i, j in zip(range(segs, 2 * segs), [*range(segs + 1, 2 * segs), segs])]
    F = [[0 if v < segs else int(v) - segs + 1 for v in f] for f in F.tolist() + fan]; V = np.vstack([V[:1], V[segs:]]); C = [C[0]] + C[segs:]
    mu.tint(k, name, (V, F), np.array(C), bone, surface="leaf")


def add_wild(k, fur):
    """Moss on the shoulders, the flanks and a foreleg, sprigs of fir caught in it."""
    for i, (c, look, size, drop, bone) in enumerate((
            ((0.05, 0.13, 0.66), (0.85, 0.15, 1), 0.05, 1.3, "body"), ((0.15, 0.17, 0.59), (1, 0.25, 0.45), 0.042, 1.8, "body"), ((0.17, 0.06, 0.63), (0.9, 0, 0.55), 0.028, 1.9, "body"),
            ((0.2, -0.15, 0.52), (1, -0.15, 0.2), 0.034, 1.9, "legR"), ((0.25, -0.2, 0.27), (1, -0.35, 0.1), 0.032, 1.5, "legR"),
            ((-0.12, 0.13, 0.65), (-0.9, 0.1, 0.8), 0.045, 1.4, "body"), ((-0.2, -0.13, 0.5), (-1, -0.2, 0.2), 0.034, 1.8, "legL"), ((-0.25, -0.13, 0.26), (-1, -0.4, 0.1), 0.026, 1.6, "legL"))):
        moss(k, f"moss{i}", fur.tree, c, look, size, 30 + i, bone, drop)
    for i, (p, d, look, L, bone) in enumerate((((0.21, -0.17, 0.56), (0.35, -0.8, -0.5), (1, -0.3, 0.3), 0.085, "legR"), ((0.1, 0.2, 0.7), (0.35, 0.75, 0.55), (0.9, 0.0, 0.6), 0.1, "body"), ((0.19, 0.16, 0.52), (0.2, -0.1, -1), (1, 0.1, 0.1), 0.085, "body"),
                                               ((-0.21, -0.17, 0.55), (-0.55, -0.7, 0.2), (-1, -0.4, 0.3), 0.085, "legL"), ((-0.13, 0.17, 0.68), (-0.5, 0.6, 0.6), (-0.6, 0.2, 0.9), 0.09, "body"))):
        q, n = fur.near(p)
        for tone, part, c in zip(("u", "o"), f_.sprig(q + n * 0.008, unit(*(unit(*d) + n * 0.3)), n * 0.4 + unit(*look), L, L * 0.3, pairs=5, fat=1.5), (FIR, FIR2)):
            k.add(f"sprig{tone}{i}", part, c, bone, fuse=False, surface="leaf")


def add_face(k, F, fur):
    line = lambda name, pts, r, c, m=(1, 1, 1): sp.crease_line(fur, name, [F.at(np.array(p) * m) for p in pts], r, c, way=F.way((0.35 * m[0] if name[-1] in "RL" else 0, -1, 0)))
    line("philtrum", ((0, -1.6, -0.32), (0, -1.6, -0.56)), [0.0035, 0.0035], INK)
    for s, side in ((1, "R"), (-1, "L")):
        m = (s, 1, 1)
        line(f"mouth{side}", ((0.0, -1.5, -0.57), (0.14, -1.48, -0.6), (0.3, -1.22, -0.65), (0.42, -1.0, -0.71), (0.47, -0.88, -0.77)), [0.0045, 0.005, 0.005, 0.0045, 0.002], INK, m)


EYE = f_.smooth([(-1.0, -0.3), (-0.72, 0.04), (-0.1, 0.32), (0.5, 0.42), (1.0, 0.26, 1), (0.74, -0.34), (0.2, -0.72), (-0.35, -0.74), (-0.8, -0.5)])


def ursabrun(src, out):
    k = Kit(src, coat="fur")
    add_body(k)
    F = head_frame(k)
    add_head(k, F)
    fur = add_fur(k, F)
    add_mane(k, fur)
    add_wild(k, fur)
    add_face(k, F, fur)
    lu.build(k, skin(F), voxel=VOXEL, smooth=SMOOTH, band=0.006, wband=0.045)
    lu.eyes(k, F, (0.5, -0.92, 0.0), (0.46, -0.88, 0.05), (0.215, 0.236), EYE, sp.stone_eye(white="#D9CFBC", iris="#6E4526", lid=0.36, slope=0.14, drop=-0.12, size=(0.44, 0.52)), "#5E4535", INK, rim=INK, up=(0.0, 0, 1), line=0.16, rimwide=1.15)
    k.export(out)


if __name__ == "__main__":
    ursabrun(*args())
