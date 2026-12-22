# Codrulynx sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/codrulynx.py -- <the export's Codrulynx.glb> <out.glb>
# Carpathia No. 10003, Lynkit's final stage (docs/plans/decisions/CP-dex-1-plateau.md, "3. Codrulynx"). From its picture
# (docs/art/reference/gemini/carpathia/10003-Codrulynx.jpg): Firlynx grown old, great and heavy, the guardian of the deep
# forest: the same stride on limbs twice as thick, the head carried low and forward out of the shoulders; a mantle of
# dark fir boughs lying back over the neck, the shoulders and half the back, each a bough with its needles; a coat of
# deep green barred near black; gold eyes narrow under a dark lid; a shaggy ruff and a long beard of hanging lichen;
# tall ears topped with dark fir; broad clawed paws under shags of moss, and a tail that turns up to a spray of fir.
# The head's frame, the legs' way of making, the cuffs, ears, sprigs, bars and eyes are firlynx.py's.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, slab, inside, smoothstep, unit, spline, outward, sibling, args

F_ = sibling("firlynx")
lock, sprig, cuff, paw, bar, Frame = F_.lock, F_.sprig, F_.cuff, F_.paw, F_.bar, F_.Frame

# (the first six and the mane's two are read by codrulynxtale.py, which turns them to bark and moss)
COAT, DARK, BARK, PALE = "#426446", "#24382A", "#18221C", "#8F9680"
MANE, MANE2, SHADOW = "#22422C", "#2E5836", "#18221C"
LID = "#A3AE88"
FIR, FIR2 = "#1D3526", "#2A4B34"
MOSS, MOSS2 = "#34491F", "#46602A"
LICHEN, LICHEN2, LEAF = "#A9C290", "#84A270", "#6E9B3E"
EARIN, NOSE, INK, CLAW = "#6E6254", "#26241F", "#0E100E", "#B8AF98"


# ---- a stiff bough of fir, as Mioritar's Tale Form lays them on its arch (mioritartale.py); the mantle's are sprigs ------------
def bough_outline(length, width, teeth=6):
    """A fir bough's outline: a midrib with needles in points along both edges, narrowing to the tip."""
    top, bottom = [], []
    n = teeth * 2
    for i in range(n + 1):
        a = length * i / n
        w = width * (1 - 0.75 * i / n) * (1.0 if i % 2 else 0.6)
        top.append((a, w)); bottom.append((a, -w))
    return [(0.0, 0.0)] + top[1:] + [(length * 1.06, 0.0)] + bottom[1:][::-1]


def add_bough(k, name, root, n, toward, length, width, thick, color, bone):
    n = unit(*n)
    ex = np.array(toward, float); ex = ex - n * (ex @ n); ex = unit(*ex)
    ex = unit(*(ex + n * 0.12))                      # lifted a little off the body, so its face shows
    ez = np.cross(n, ex)
    k.add(name, slab(bough_outline(length, width), np.array(root) + n * thick * 0.3 - ex * length * 0.1, ex, ez, thick),
          color, bone, fuse=False, surface="leaf")


# Skeleton: body (0, 0.05, 0.54), head (0, -0.28, 0.692), ears (+-0.082, -0.332, 0.848), forelegs (+-0.12, -0.24, 0.42),
# hind legs (+-0.12, 0.3, 0.42), tail (0, 0.365, 0.608).
VOXEL = 0.0135
ZC = 0.58


def add_body(k):
    k.add("chest", ell((0, -0.2, 0.555), (0.16, 0.195, 0.195), rot=(8, 0, 0)), COAT, "body")
    k.add("middle", ell((0, 0.03, 0.56), (0.148, 0.27, 0.16)), COAT, "body")
    k.add("rump", ell((0, 0.255, 0.585), (0.15, 0.165, 0.16), rot=(-10, 0, 0)), COAT, "body")
    k.add("neck", tube([(0, -0.2, 0.64), (0, -0.31, 0.73), (0.004, -0.39, 0.785)], [0.165, 0.145, 0.12]), COAT, "head")
    for s, side, dy, el in ((1, "R", 0.012, 0.0), (-1, "L", -0.1, -0.035)):
        m = np.array([s, 1, 1.0]); x = 0.138
        E, W = np.array([x + 0.024, -0.178 + el, 0.365]), np.array([x + 0.018, -0.232 + dy, 0.168])
        k.add(f"shoulder{side}", ell(np.array([x - 0.004, -0.228 + el * 0.4, 0.5]) * m, (0.09, 0.122, 0.165), rot=(-12, 0, 0)), COAT, f"leg{side}")
        k.add(f"foreleg{side}", tube([np.array([x, -0.235, 0.46]) * m, E * m, (E + W) / 2 * m + (0, 0.004, 0), W * m, (W + (0, -0.01, -0.07)) * m], [0.1, 0.092, 0.084, 0.072, 0.07]), COAT, f"leg{side}")
        paw(k, f"f{side}", (W + (0.004, -0.045, -0.168)) * m, 0.205, 0.235, 0.1, COAT, BARK, f"leg{side}", yaw=6 * s, claws=CLAW)
        cuff(k, f"f{side}", (W + (0, -0.008, -0.07)) * m, 0.084, f"leg{side}", (MOSS, MOSS2, MOSS), n=13, seed=13 + s, L=0.085, flare=1.15, wide=0.44)
    for s, side, dy in ((1, "R", 0.08), (-1, "L", -0.06)):
        m = np.array([s, 1, 1.0]); x = 0.132
        N, Hk, A = np.array([x + 0.026, 0.205 + dy * 0.5, 0.365]), np.array([x + 0.02, 0.35 + dy, 0.25]), np.array([x + 0.018, 0.318 + dy, 0.13])
        k.add(f"thigh{side}", ell(np.array([x - 0.008, 0.27 + dy * 0.22, 0.49]) * m, (0.092, 0.135, 0.17), rot=(-16 if s > 0 else -4, 0, 0)), COAT, f"hind{side}")
        k.add(f"hindleg{side}", tube([np.array([x, 0.262 + dy * 0.2, 0.46]) * m, N * m + (0, 0.026, 0), (N + Hk) / 2 * m + (0, 0.006, -0.002), Hk * m, A * m, (A + (0, -0.01, -0.05)) * m], [0.112, 0.106, 0.084, 0.07, 0.062, 0.066]), COAT, f"hind{side}")
        paw(k, f"h{side}", (A + (0.004, -0.045, -0.13)) * m, 0.19, 0.22, 0.094, COAT, BARK, f"hind{side}", yaw=5 * s, claws=CLAW)
        cuff(k, f"h{side}", (A + (0, -0.008, -0.03)) * m, 0.08, f"hind{side}", (MOSS, MOSS2, MOSS), n=13, seed=17 + s, L=0.085, flare=1.15, wide=0.44)
        for i, (dx, dz, L) in enumerate(((0.0, 0.03, 0.1), (0.022, -0.012, 0.085))):
            k.add(f"hock{side}{i}", lock((Hk + (dx, 0.05, dz)) * m, (0, 0.5, -1), L, 0.03, (0, 1, 0.4), flick=0.12), COAT, f"hind{side}", fuse=False)
    # the pale underside
    k.paint(lambda P: inside(P[:, 2] - 0.445 - 0.014 * np.sin(P[:, 1] * 60), 0.008) * inside(np.abs(P[:, 0]) - 0.15, 0.01), PALE, on=["middle", "chest", "rump"])
    for s, side, el in ((1, "R", 0.0), (-1, "L", -0.035)):
        for i, (dx, dy, z, L) in enumerate(((0.0, 0.082, 0.43, 0.12), (0.03, 0.07, 0.385, 0.11), (-0.02, 0.075, 0.37, 0.1))):
            k.add(f"elbow{side}{i}", lock(((0.162 + dx) * s, -0.178 + el + dy, z), (0.05 * s, 0.4, -1), L, 0.032, (s * 0.6, 1, 0), flick=0.1), COAT, f"leg{side}", fuse=False)


def add_mane(k):
    # the mass of it, near black under the boughs: round the neck, over both shoulders, down the back to its middle
    for name, c, r, bone, mirror in (("maneneck", (0, -0.28, 0.79), (0.18, 0.165, 0.15), "head", False), ("manetop", (0, -0.13, 0.775), (0.165, 0.2, 0.115), "body", False), ("manesh", (0.105, -0.2, 0.69), (0.122, 0.15, 0.15), "body", True),
                                     ("maneback", (0, 0.03, 0.715), (0.135, 0.16, 0.085), "body", False), ("manechest", (0.105, -0.335, 0.57), (0.07, 0.065, 0.14), "body", True)):
        k.add(name, ell(c, r), SHADOW, bone, mirror=mirror, surface="leaf")
    tree = F_.skin_of(k, VOXEL, 4)
    rs = np.random.RandomState(103)
    n = 0
    ax = 0.66                                          # the axis the boughs are rooted round
    ROWS = [(0.12, (0, 38), 0.27, 0.086), (0.03, (21, 56), 0.31, 0.094), (-0.07, (0, 42, 72), 0.33, 0.098), (-0.17, (24, 61, 92), 0.33, 0.1),
            (-0.26, (0, 46, 88), 0.32, 0.1), (-0.34, (27, 72, 110), 0.29, 0.09)]
    for r, (y, angles, L, w) in enumerate(ROWS):
        for a0 in angles:
            for s in ((1, -1) if a0 else (1,)):
                a = math.radians(a0 + rs.uniform(-4, 4)); yy = y + rs.uniform(-0.012, 0.012)
                d = np.array([math.sin(a) * s, 0, math.cos(a)])
                q = tree.ray_cast(Vector(np.array([0, yy, ax]) + d * 0.6), Vector(-d))
                p, nr = np.array(q[0]), unit(*(np.array(q[1]) * 0.6 + d * 0.4))
                f = abs(math.sin(a)) ** 1.5                                   # how far down the side: there they fall, on the back they lie back
                way = np.array([0.12 * s * math.sin(a), 1.0 - 0.35 * f, -0.12 - 0.85 * f])
                way = unit(*(way - nr * (way @ nr)))
                size = (1 + rs.uniform(-0.1, 0.12)) * (1 - 0.18 * f)
                k.add(f"bough{n}", F_.frond(p - way * L * 0.14 + nr * (0.006 + 0.004 * r), way + nr * (0.12 if a0 < 30 else 0.06), nr, L * size, w * size, bend=0.05 if a0 < 30 else 0.08), (MANE2, MANE)[(n + r) % 2],
                      "head" if y < -0.28 and a0 < 95 else "body", fuse=False, surface="leaf")
                n += 1
    # those that hang before the shoulders, either side of the breast
    for i, (x, y, z, dx, L) in enumerate(((0.13, -0.425, 0.71, 0.1, 0.31), (0.085, -0.44, 0.62, -0.03, 0.25), (0.175, -0.375, 0.64, 0.14, 0.28))):
        for s in (1, -1):
            nr = unit(x * 5 * s, -1, 0.1)
            k.add(f"boughfront{i}{s}", F_.frond((x * s, y, z), (dx * s, 0.16, -1), nr, L, 0.085, bend=0.04), (MANE2, MANE, MANE2)[i], "body", fuse=False, surface="leaf")
    # the breast between them, pale, in long points
    k.add("breast", ell((0, -0.36, 0.6), (0.085, 0.075, 0.17)), PALE, "body")
    for i, (x, z, dx, L, w, c) in enumerate(((0.0, 0.62, 0.0, 0.17, 0.045, PALE), (0.045, 0.6, 0.1, 0.16, 0.042, "#7B7965"), (-0.045, 0.6, -0.1, 0.16, 0.042, PALE), (0.022, 0.5, 0.04, 0.16, 0.044, PALE), (-0.024, 0.49, -0.05, 0.15, 0.042, "#7B7965"), (0.0, 0.42, 0.0, 0.13, 0.04, PALE))):
        k.add(f"bib{i}", lock((x, -0.425 + 0.3 * (0.6 - z) + 4 * x * x, z), (dx, 0.2, -1), L, w, (x * 5, -1, 0.1), flick=0.1), c, "body", fuse=False)


def bars(s):
    w = lambda m, a=0.3, b=0.05: [m * a, m, m * 0.92, m * b]
    t = lambda m: [0.0012, m, 0.0008]
    L = [(BARK, [(0.37, 20), (0.345, 46), (0.355, 74), (0.34, 96)], w(0.018), ZC), (BARK, [(0.27, 5), (0.3, 32), (0.285, 62), (0.31, 90)], w(0.021, 0.5), ZC), (BARK, [(0.175, 8), (0.205, 38), (0.185, 68), (0.205, 98)], w(0.021, 0.5), ZC),
         (DARK, [(0.23, 58), (0.232, 78), (0.215, 96)], t(0.014), ZC), (BARK, [(0.085, 40), (0.11, 62), (0.088, 84), (0.1, 112)], w(0.02, 0.6), ZC), (DARK, [(0.14, 84), (0.14, 100), (0.12, 116)], t(0.013), ZC),
         (BARK, [(0.0, 62), (0.018, 82), (-0.002, 100), (0.01, 118)], w(0.018, 0.6), ZC),
         # the shoulder and the haunch, down and forward
         (BARK, [(-0.12, 92), (-0.17, 104), (-0.25, 114), (-0.29, 122)], w(0.02), ZC), (BARK, [(-0.115, 112), (-0.17, 122), (-0.25, 130)], t(0.017), ZC), (BARK, [(-0.12, 128), (-0.18, 135), (-0.25, 140)], t(0.014), ZC),
         (BARK, [(0.395, 84), (0.34, 100), (0.27, 114), (0.225, 124)], w(0.02), ZC), (BARK, [(0.395, 104), (0.35, 116), (0.29, 127)], t(0.017), ZC), (BARK, [(0.38, 120), (0.34, 128), (0.28, 137)], t(0.014), ZC),
         (BARK, [(0.29, 92), (0.235, 104), (0.19, 112)], t(0.017), ZC), (BARK, [(0.24, 126), (0.2, 132), (0.165, 135)], t(0.015), ZC)]
    return [(c, [(y, a * s) for y, a in P], h, z) for c, P, h, z in L]


def add_bars(k):
    tree = F_.skin_of(k, VOXEL, 4)
    for s, side in ((1, "R"), (-1, "L")):
        for i, (c, P, h, z) in enumerate(bars(s)):
            k.add(f"bar{side}{i}", bar(tree, P, h, z, thick=0.012, lift=0.002, far=0.6), c, "body", fuse=False)
        # and across the front of each foreleg
        el, dy = (0.0, 0.012) if s > 0 else (-0.035, -0.1)
        axis = lambda z, s=s, el=el, dy=dy: np.array([0.155 * s, np.interp(z, [0.168, 0.365, 0.46], [-0.232 + dy, -0.178 + el, -0.235]), z])
        for i, (P, h) in enumerate((([(0.385, 118), (0.352, 70), (0.36, 22), (0.345, -8)], [0.001, 0.015, 0.013, 0.0008]), ([(0.315, 110), (0.285, 66), (0.292, 24)], [0.001, 0.0135, 0.0008]))):
            k.add(f"barleg{side}{i}", F_.hoop(tree, [(z, a * s) for z, a in P], h, axis, thick=0.012, lift=0.002, far=0.13), BARK, "body", fuse=False)


def add_tail(k):
    T = [(0, 0.385, 0.655), (0.04, 0.48, 0.65), (0.1, 0.555, 0.665), (0.145, 0.6, 0.73), (0.16, 0.615, 0.8)]
    k.add("tail", tube(T, [0.066, 0.06, 0.064, 0.062, 0.044]), COAT, "tail")
    k.paint(lambda P: smoothstep(0.655, 0.71, P[:, 2] + 0.5 * (P[:, 1] - 0.56)) * (P[:, 1] > 0.5), FIR, on=["tail"])
    L = spline(T, per=8); Tn = np.gradient(L, axis=0); Tn /= np.linalg.norm(Tn, axis=1, keepdims=True)
    rs = np.random.RandomState(5)
    # a spray of fir round its end, each sprig lying along it and leaving it at the point
    for i in range(9):
        j = (15, 19, 24)[i % 3]; a = 2 * math.pi * (i / 9 + 0.04)
        q = Tn[j]; e1 = unit(*np.cross(q, (0.8, -0.6, 0))); e2 = np.cross(q, e1); o = e1 * math.cos(a) + e2 * math.sin(a)
        if o[2] < -0.6:
            continue                       # one under it would stand edge-on to the camera behind
        k.add(f"tailfir{i}", F_.frond(L[j] + o * 0.05, q + o * 0.12, o, 0.19 + 0.04 * rs.rand(), 0.062, teeth=4, bend=-0.08), (FIR, FIR2)[i % 2], "tail", fuse=False, surface="leaf")
    # pale hair hanging under it
    for i, (j, L2) in enumerate(((7, 0.12), (12, 0.13), (16, 0.11))):
        k.add(f"tailhair{i}", lock(L[j] - (0, 0, 0.05), (0.35, 0.75, -0.55), L2, 0.032, (0.3, 0.3, -1), flick=0.02), PALE, "tail", fuse=False)


def head_frame(k):
    return Frame(k, (0.01, -0.44, 0.802), 0.176, yaw=14, pitch=-3)


ALMOND = F_.smooth([(-1.0, -0.72), (-0.6, -0.1), (-0.05, 0.36), (0.5, 0.62), (1.2, 0.86, 1), (0.92, 0.0), (0.5, -0.6), (-0.05, -0.86), (-0.6, -0.92)])


def add_head(k, F):
    F.add("head", ell((0, 0, 0), (1.0, 0.98, 0.9)), COAT)
    F.add("cheek", ell((0.52, -0.3, -0.34), (0.5, 0.54, 0.44)), COAT, both=True)
    F.add("bridge", tube([(0, -0.68, 0.34), (0, -1.0, 0.04), (0, -1.17, -0.18)], [0.31, 0.27, 0.235]), COAT)
    F.add("browridge", tube([(0.16, -0.93, 0.2), (0.42, -0.86, 0.32), (0.74, -0.6, 0.36)], [0.1, 0.13, 0.1]), COAT, both=True)
    F.add("muzzle", ell((0.185, -1.0, -0.4), (0.3, 0.31, 0.235)), PALE, both=True)
    F.add("chin", ell((0, -0.9, -0.63), (0.26, 0.27, 0.17)), PALE)
    def lips(P):
        q = F.back(P); x = np.abs(q[:, 0])
        top = np.interp(x, [0.0, 0.16, 0.36, 0.52, 0.62, 0.78, 0.86], [-0.3, -0.18, -0.22, -0.42, -0.38, -0.5, -0.8])
        return inside((q[:, 2] - top) * F.g, 0.004) * inside(x - 0.8, 0.04) * (q[:, 1] < -0.1) * (q[:, 2] > -1.1)
    k.paint(lips, PALE, on=["head", "cheek", "muzzle", "chin", "bridge"])
    F.add("nose", outward(ell((0, -1.36, -0.165), (0.185, 0.115, 0.12), sub=3, deform=lambda V: V * np.stack([1 + 0.4 * V[:, 2], np.ones(len(V)), np.ones(len(V))], 1))), NOSE, fuse=False, surface="skin")
    F.add("lipline", outward(tube([(0, -1.33, -0.27), (0, -1.31, -0.43)], [0.02, 0.022], seg=6, per=3)), INK, fuse=False)
    F.add("mouth", outward(tube([(0.0, -1.307, -0.44), (0.13, -1.28, -0.515), (0.28, -1.17, -0.55), (0.4, -1.02, -0.52)], [0.024, 0.026, 0.022, 0.008], seg=6, per=4)), INK, both=True, fuse=False)
    # the marks of its youth gone near black
    F.patch((0, -0.62, 0.7), (0, -0.75, 0.75), (0.1, 0.27), BARK, up=(0, 0.7, 0.7), outline=[(-0.8, 1), (0.7, 1), (1, 0.4), (0.25, -1), (-0.6, 0.1)])
    F.patch((0.24, -0.62, 0.68), (0.2, -0.75, 0.75), (0.075, 0.22), BARK, up=(-0.2, 0.7, 0.7), both=True, outline=[(-0.8, 1), (0.7, 1), (0.8, 0.2), (-0.5, -1), (-0.9, 0.1)])
    F.patch((0.14, -0.86, 0.45), (0.15, -0.9, 0.42), (0.045, 0.11), BARK, up=(0.3, 0.3, 1), both=True)
    F.patch((0.34, -0.86, 0.5), (0.3, -0.85, 0.55), (0.085, 0.125), BARK, up=(-0.1, 0.4, 1), both=True)
    F.patch((0.82, -0.5, 0.12), (0.85, -0.55, 0.05), (0.22, 0.062), BARK, up=(0.1, 0.1, 1), both=True, outline=[(-1, 0.2), (0, 1), (1, 0.2), (0.9, -1), (0.1, -0.4), (-0.6, -0.4)])
    F.patch((0.76, -0.6, -0.17), (0.8, -0.65, -0.1), (0.24, 0.062), BARK, up=(-0.15, -0.1, 1), both=True, outline=[(-1, 0.0), (0, 1), (1, -0.2), (0.9, -1.2), (0.1, -0.3), (-0.6, -0.5)])
    # tall ears, their fir grown to a dark top
    tip, d, ac, face = F_.ear(F, (0.56, 0.14, 0.68), (0.5, 0.12, 1), 1.35, 0.46, (COAT, FIR, EARIN, LID, PALE))
    for i, (o, way, L, w) in enumerate((((0.0, 0, -0.08), d + ac * 0.2, 1.08, 0.24), ((-0.06, 0.04, -0.16), d - ac * 0.3, 0.66, 0.17), ((0.04, 0.0, -0.18), d + ac * 0.8, 0.52, 0.15))):
        a, b = sprig(tip + np.array(o), way, face, L, w, pairs=7 if i == 0 else 5, bend=0.03, fat=1.75)
        F.add(f"sprig{i}a", a, FIR, both=True, bone="ear{s}", fuse=False, surface="leaf")
        F.add(f"sprig{i}b", b, FIR2, both=True, bone="ear{s}", fuse=False, surface="leaf")
    # the mantle's first boughs, up between the ears
    for i, (x, y, z, dx, dz, L) in enumerate(((0.0, 0.16, 0.86, 0.0, 0.55, 0.85), (0.24, 0.22, 0.84, 0.35, 0.42, 0.8), (-0.24, 0.22, 0.84, -0.35, 0.42, 0.8))):
        F.add(f"boughhead{i}", F_.frond((x, y, z), (dx, 1, dz), (0, -dz, 1), L, 0.33, bend=0.1), MANE if i else MANE2, fuse=False, surface="leaf")


# the ruff: flicks of the coat out from the cheeks, long shags of it under them, lichen among and before them
RUFF = [((0.9, 0.0, 0.3), (1, 0.16, -0.1), 0.62, 0.15, COAT), ((0.94, -0.1, 0.08), (1, 0.12, -0.32), 0.72, 0.17, MANE2), ((0.92, -0.18, -0.14), (0.95, 0.08, -0.6), 0.74, 0.175, COAT), ((0.9, 0.12, -0.05), (0.9, 0.2, -0.7), 0.85, 0.185, COAT),
        ((0.86, -0.08, -0.36), (0.6, 0.08, -1), 0.95, 0.18, COAT), ((0.72, 0.02, -0.55), (0.32, 0.08, -1), 1.05, 0.175, COAT), ((0.8, 0.2, -0.4), (0.62, 0.2, -1), 0.9, 0.18, MANE2),
        ((0.74, -0.36, -0.5), (0.36, 0.0, -1), 0.78, 0.125, LICHEN2), ((0.62, -0.42, -0.6), (0.2, 0.0, -1), 1.05, 0.13, LICHEN), ((0.5, -0.46, -0.68), (0.02, 0.02, -1), 0.72, 0.115, LICHEN2)]
BEARD = [((0.03, -0.97, -0.72), (0.05, 0.05, -1), 1.12, 0.15, LICHEN), ((0.2, -0.92, -0.68), (0.14, 0.05, -1), 0.66, 0.13, LICHEN2), ((-0.16, -0.94, -0.7), (-0.08, 0.05, -1), 0.84, 0.14, LICHEN2), ((0.34, -0.8, -0.66), (0.12, 0.04, -1), 0.95, 0.12, LICHEN),
         ((-0.34, -0.8, -0.66), (-0.12, 0.04, -1), 0.6, 0.125, LICHEN), ((-0.46, -0.6, -0.68), (-0.05, 0.05, -1), 0.9, 0.12, LICHEN2)]


def add_ruff(F):
    F.add("puff", ell((0.72, 0.04, -0.36), (0.3, 0.32, 0.42)), COAT, both=True)
    for i, (p, d, L, w, c) in enumerate(RUFF):
        n = unit(p[0] * 0.75, -0.85 if p[1] < 0.15 else 0.4, 0.2)
        F.add(f"ruff{i}", lock(p, d, L, w, n, flick=0.1 if d[0] > 0.7 else 0.03, f=0.45, shape=(0.6, 1.0, 0.85, 0.5)), c, both=True, fuse=False, surface="leaf" if c in (LICHEN, LICHEN2) else None)
    for i, (p, d, L, w, c) in enumerate(BEARD):
        P = np.array(p); v = unit(*d); s = 1 if i % 2 else -1
        F.add(f"beard{i}", F_.lick([P - v * 0.1 + (0, 0.05, 0), P + v * L * 0.25, P + v * L * 0.5 + (0.04 * s, -0.02, 0), P + v * L * 0.78 - (0.035 * s, 0, 0), P + v * L], [w * 0.9, w, w * 0.72, w * 0.42, 0.01], (0, 1, 0), 0.65), c, fuse=False, surface="leaf")
    # two young leaves caught in the hair of each cheek
    for i, (p, d) in enumerate((((0.88, -0.5, -0.3), (0.5, 0.1, 0.7)), ((0.84, -0.52, -0.52), (0.7, 0.05, 0.35)))):
        F.add(f"leaf{i}", lock(p, d, 0.36, 0.1, (0.6, -0.85, 0), flick=0.05, f=0.45), LEAF, both=True, fuse=False, surface="leaf")


def codrulynx(src, out):
    k = Kit(src, coat="fur")
    add_body(k)
    add_mane(k)
    add_tail(k)
    F = head_frame(k)
    add_head(k, F)
    add_ruff(F)
    E = [(np.array([0.43 * s, -0.86, 0.08]), np.array([0.42 * s, -0.9, 0.06])) for s in (1, -1)]
    half = (0.27, 0.215)
    F.patch(E[0][0], E[0][1], (half[0] * 1.55, half[1] * 1.7), LID, both=True, outline=ALMOND, eps=0.003, rings=12, segs=64)
    add_bars(k)
    F_.follow(k, lambda: k.build(voxel=VOXEL, smooth=4, band=0.01, wband=0.065), ("bar",))
    up = F.way((0, 0, 1))
    places = [(F_.steady(k, F.at(c), F.way(n), up, reach=0.003), F.way(n)) for c, n in E]
    look = F_.iris("#D89A24", "#FFE68A", "#1A1408", (0.13, 0.62), glint=(-0.26, 0.12, 0.17))
    k.eye_states(lambda state: F_.lay_eyes(k, state, places, (half[0] * F.g, half[1] * F.g), ALMOND, look, LID, INK, up=up, rimwide=1.34, line=0.18, lift=0.0015))
    k.export(out)


if __name__ == "__main__":
    codrulynx(*args())
