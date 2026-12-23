# Zimbrel (Carpathia No. 10061) sculpted from nothing on the skeleton and clips of the game's own export of it:
#   blender --background --factory-startup --python sculpts/zimbrel.py -- <the export's Zimbrel.glb> <out.glb>
# From its picture (docs/art/reference/gemini/carpathia/10061-Zimbrel.jpg) and its brief (CP-dex-2-mountains.md, 61): a
# stocky woolly bison calf in tawny straw, its hump already the top of it and its back falling away to low hind parts; a
# great head under a mop of curls that spills over the brow, two stub horns out of them, leaf ears held level beneath; a
# broad brown muzzle, big dark eyes, a pale star on its forehead; a soft beard at the throat, short bent legs with wool
# to the hoofs, each hoof cloven, and a tail with a flick at its end.
#
# The two bison's frame is here; zimbrunt.py takes it through sibling("zimbrel"): relief (which places of the skin are
# hollow and which stand proud, for the colour of wool), curl and flick (wool that is one with the skin), limbs, hoofs,
# horn, leaf_ear, star and the muzzle's nostrils and mouth. The four-legged frame under it is lynkit.py's Side.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, tri, unit, spline, frames, polygon, outward, sibling, args

ly, ce = sibling("lynkit"), sibling("cerbel")
ie, lu, mu, f_ = ly.ie, ly.lu, ly.lu.mu, ly.f_
Side, Fur, Frame, loft, lick, mix, tint, build, tuft = ly.Side, ly.Fur, ly.Frame, ly.loft, ly.lick, ly.mix, ly.tint, ly.build, ly.tuft

COAT, LIGHT, SHADE, DEEP = "#E2BF85", "#F0D5A0", "#B98E66", "#9A7150"
MUZZLE, MUZZLED, NOST, LINE = "#B49370", "#987455", "#46372E", "#6E4F38"
HORN, HORND, HOOF, EARIN, STAR, STARRIM = "#7A7262", "#4C463C", "#6E6052", "#A07860", "#FFF7E4", "#A8804F"
RING, INK = "#F0D7A6", "#1D1815"


# ==== the frame of the two bison ==================================================================================================
def relief(k, P, rounds=26):
    """How far each point of the skin stands proud of the skin smoothed about it (below nought: in a hollow)."""
    P0, F, _ = k.surfaces[k.name]; n = len(P0)
    E = np.vstack([[(f[i], f[(i + 1) % len(f)]) for i in range(len(f))] for f in F]); a, b = np.concatenate([E[:, 0], E[:, 1]]), np.concatenate([E[:, 1], E[:, 0]])
    deg = np.maximum(np.bincount(a, minlength=n), 1)[:, None]; Q = P0.copy()
    for _ in range(rounds):
        Q = np.stack([np.bincount(a, Q[b, j], minlength=n) for j in range(3)], 1) / deg
    q = np.array([f[:4] if len(f) > 3 else [*f, f[2]] for f in F]); N = np.zeros((n, 3)); fn = np.cross(P0[q[:, 2]] - P0[q[:, 0]], P0[q[:, 3]] - P0[q[:, 1]])
    for j in range(4):
        for c in range(3):
            N[:, c] += np.bincount(q[:, j], fn[:, c], minlength=n)
    N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-12
    return ((P0 - Q) * N).sum(1)


def curl(p, n, d, R, w, hand=1, turn=235, lift=0.35, end=0.35):
    """A curl of wool: from p it runs along d and rolls over in the skin's own plane (n), R across, w half as thick."""
    p, n = np.array(p, float), unit(*n); d = np.array(d, float); d = unit(*(d - n * (d @ n))); s = np.cross(n, d) * hand; c = p + s * R; P = []
    for t in np.linspace(0, 1, 7):
        a = math.radians(turn) * t; r = R * (1 - (1 - end) * t); P.append(c + (-s * math.cos(a) + d * math.sin(a)) * r + n * w * lift * math.sin(math.pi * min(1, t * 1.25)))
    return tube(P, [w * g for g in (0.75, 0.95, 1, 0.95, 0.85, 0.7, 0.45)], seg=10, per=3)


def flick(p, d, n, L, w, hook=0.35, f=0.7, sink=0.5, bend=0.0, tip=0.1):
    """A lock of wool one with the skin, thick at its sunk root, that lies along d and hooks up off the body (n) at its end;
    bend: how far it swings aside (to n x d) on the way, as a share of L."""
    p, d, n = np.array(p, float), unit(*d), np.array(n, float); n = unit(*(n - d * (n @ d))); s = np.cross(n, d) * bend
    return lick([p - d * L * sink, p, p + (d * 0.45 + n * hook * 0.05 + s * 0.12) * L, p + (d * 0.8 + n * hook * 0.42 + s * 0.5) * L, p + (d * (0.96 - 0.12 * abs(bend)) + n * hook + s) * L], [w * 0.85, w, w * 0.9, w * 0.58, w * tip], n, f)


def star(k, p, n, up, r, points, colour, rim, bone="head", inner=0.46, eps=0.0026, grow=1.24):
    """The brow's star: a pale patch of so many points on a darker one a little larger."""
    o = [(math.sin(a) * g, math.cos(a) * g) for i in range(points * 2) for a, g in ((math.pi * i / points, 1.0 if i % 2 == 0 else inner),)]
    k.decal(p, n, (r * grow, r * grow), rim, up=up, eps=eps, rings=6, segs=80, outline=polygon([(x, y * 1.0) for x, y in o]))
    k.decal(p, n, (r, r), colour, up=up, eps=eps + 0.0018, rings=6, segs=80, outline=polygon(o))


def horn(k, F, name, s, pts, radii, colours, bone="head", seg=16):
    """A horn along pts in the head's measures, s its side: colours (root, middle, tip) eased along it; a fourth and a fifth
    colour are strewn over it point by point, as the grain of granite is."""
    m = np.array([s, 1, 1.0]); Q = np.array([F.at(np.array(p) * m) for p in pts])
    V, fc = tube(Q, [r * F.g for r in radii], seg=seg, per=6); L = spline(Q, n=80); t = ((V[:, None] - L[None]) ** 2).sum(2).argmin(1) / 79
    C = mu.ramp(t, [(0, colours[0]), (0.45, colours[1]), (1, colours[2])]); g = np.random.RandomState(12).rand(len(V))
    for j, c in enumerate(colours[3:]):
        C[(g > 0.16 * j) & (g < 0.16 * (j + 1))] = srgb(c)
    tint(k, name, outward((V, fc)), C, bone, surface="shell")


def leaf_ear(k, F, side, root, d, L, w, tones, face=(0.2, -1, -0.15), fringe=True):
    """An ear held out to the side: a cupped leaf, lined, with wool along its lower edge."""
    s = 1 if side == "R" else -1; m = np.array([s, 1, 1.0]); r = F.at(np.array(root) * m); way = F.way(np.array(d) * m); coat, lining, deep = tones
    ce.ear(k, side, r, way * L * F.g, w * F.g, F.way(np.array(face) * m), ((coat, coat), lambda u, v: (deep if u < 0.42 and abs(v) < 0.42 else lining) if abs(v) < 0.68 and 0.1 < u < 0.84 else None), f"ear{side}", cup=0.4, thick=0.13)


def cast(tree, F, x, z, y=0.0, d=(0, -1, 0)):
    return ie.cast(tree, F, x, z, d=d, y=y)


# ==== Zimbrel =====================================================================================================================
# Skeleton: body (0, 0.02, 0.34), tail (0, 0.37, 0.38), head (0, -0.26, 0.4), ears (+-0.13, -0.39, 0.42), forelegs
# (+-0.15, -0.18, 0.27), hind legs (+-0.15, 0.24, 0.27).
VOXEL, SMOOTH, YAW = 0.0067, 3, -17
ROWS = [(-0.27, 0.4, 0.06, 0.1, 0.12), (-0.235, 0.4, 0.105, 0.17, 0.19), (-0.17, 0.4, 0.14, 0.205, 0.265), (-0.09, 0.395, 0.15, 0.212, 0.29), (-0.01, 0.38, 0.15, 0.2, 0.25), (0.07, 0.36, 0.144, 0.18, 0.187),
        (0.145, 0.35, 0.138, 0.165, 0.148), (0.215, 0.342, 0.126, 0.15, 0.132), (0.27, 0.335, 0.098, 0.12, 0.108), (0.298, 0.33, 0.056, 0.07, 0.062)]


def add_body(k, T):
    T.trunk(ROWS, COAT, sq=2.2)
    # the cape of wool over hump and shoulders, a finger proud of the hide, its hind edge in points
    T.trunk([(-0.25, 0.4, 0.105, 0.15, 0.18), (-0.19, 0.4, 0.152, 0.19, 0.268), (-0.1, 0.4, 0.176, 0.185, 0.3), (-0.035, 0.405, 0.178, 0.155, 0.275), (0.0, 0.41, 0.17, 0.12, 0.243)], COAT, name="cape")
    T.add("neck", loft([((0, -0.17, 0.42), 0.12, 0.14, 0.17), ((0, -0.235, 0.45), 0.118, 0.13, 0.15), ((0.0, -0.3, 0.465), 0.112, 0.12, 0.12)], (0, 0, 1)), COAT, "head")
    for s, side, dy in ((1, "R", 0.012), (-1, "L", -0.045)):
        T.limb(f"fore{side}", s, [((0.085, -0.15, 0.35), 0.07, 0.085, 0.09), ((0.1, -0.16, 0.27), 0.068, 0.076, 0.08), ((0.106, -0.165 + dy * 0.4, 0.2), 0.056, 0.058, 0.062), ((0.106, -0.182 + dy * 0.75, 0.145), 0.047, 0.05, 0.046),
                                  ((0.105, -0.176 + dy * 0.95, 0.095), 0.041, 0.041, 0.043), ((0.105, -0.18 + dy, 0.058), 0.046, 0.046, 0.046)], COAT, f"leg{side}")
        mu.cloven(T, f"hoof{side}", 0.105 * s, -0.196 + dy, 0.045, 0.05, HOOF, f"leg{side}")
    for s, side, dy in ((1, "R", 0.0), (-1, "L", -0.05)):
        T.limb(f"hind{side}", s, [((0.078, 0.19, 0.37), 0.07, 0.095, 0.09), ((0.094, 0.18, 0.3), 0.071, 0.1, 0.095), ((0.102, 0.18 + dy * 0.3, 0.23), 0.06, 0.074, 0.08), ((0.104, 0.218 + dy * 0.7, 0.165), 0.047, 0.049, 0.052),
                                  ((0.104, 0.225 + dy * 0.9, 0.105), 0.042, 0.041, 0.046), ((0.104, 0.215 + dy, 0.06), 0.046, 0.046, 0.046)], COAT, f"hind{side}")
        mu.cloven(T, f"hhoof{side}", 0.104 * s, 0.201 + dy, 0.044, 0.05, HOOF, f"hind{side}")
    # the tail hangs, swept toward +X, and flicks up at its end
    k.add("tail", tube(T.pts([(0, 0.285, 0.42), (0.005, 0.322, 0.395), (0.02, 0.345, 0.335), (0.03, 0.356, 0.275)]), [0.024, 0.021, 0.018, 0.02], seg=14), COAT, "tail")
    for i, (d, L, w) in enumerate((((0.25, 0.35, -1), 0.085, 0.03), ((0.5, 0.6, -0.75), 0.075, 0.026), ((0.0, 0.1, -1), 0.07, 0.025), ((0.1, 0.8, -0.6), 0.06, 0.022))):
        k.add(f"tailend{i}", flick(T(0.03, 0.354, 0.282), T.way(*d), T.way(0.3, 1, 0.5), L, w, 0.4, 0.8), COAT, "tail")


def add_wool(k, T):
    """Points of wool on the outline and along the cape's edge, the knees, the elbows, the pasterns and the belly: all one with the skin."""
    fur = Fur(k, VOXEL, SMOOTH, 3)
    def put(name, p, d, L, w, bone, hook=0.3, f=0.72, bend=0.0):
        q, n = fur.near(T(*p)); k.add(name, flick(q - n * w * 0.25, T.way(*d), n, L, w, hook, f, bend=bend), COAT, bone)
    # over the hump and down to the rump: the outline breaks in long low points
    for i, (y, z) in enumerate(((-0.2, 0.7), (-0.135, 0.72), (-0.07, 0.72), (-0.005, 0.68))):
        for x in ((-0.035, 0.04) if i % 2 else (0.0, 0.08, -0.08)):
            put(f"hump{i}{x}", (x, y, z), (x * 2, 1, 0.1 - 0.14 * i), 0.085, 0.036, "body", 0.35, bend=0.2 if i % 2 else -0.2)
    for s in (1, -1):
        b = "R" if s > 0 else "L"
        # the cape's hind edge: a row of points that hang over the flank, a second row on the shoulder
        for i, (x, z, dz) in enumerate(((0.112, 0.625, -0.3), (0.156, 0.575, -0.5), (0.176, 0.518, -0.75), (0.182, 0.458, -0.95), (0.18, 0.398, -1.1), (0.172, 0.342, -1.3), (0.155, 0.292, -1.8))):
            k.add(f"cape{s}{i}", flick(T(s * (x - 0.017), -0.012 - 0.014 * (i % 2), z), T.way(s * 0.02, 1, dz), T.way(s, 0, 0.3), 0.092 - 0.014 * (i % 2), 0.04, 0.1, 0.6, bend=0.15 * s), COAT, "body")
        for i, (y, z, dz) in enumerate(((-0.13, 0.58, -0.9), (-0.105, 0.5, -1.1), (-0.12, 0.41, -1.5))):
            put(f"fleck{s}{i}", (s * 0.19, y, z), (0, 0.75, dz), 0.075, 0.036, "body", 0.1, 0.5, 0.2 * s)
        # shaggy to the knee before, a fringe behind the thigh
        for i, (x, y, z, d, L) in enumerate(((0.165, -0.12, 0.27, (0, 0.45, -1), 0.075), (0.175, -0.175, 0.255, (0.05, 0.0, -1), 0.08), (0.14, -0.245, 0.265, (0.0, -0.1, -1), 0.075), (0.085, -0.235, 0.26, (0, -0.1, -1), 0.07))):
            put(f"elbow{b}{i}", (s * x, y, z), (d[0] * s, d[1], d[2]), L, 0.036, f"leg{b}", 0.1)
        for i, (x, y, z, d) in enumerate(((0.1, 0.28, 0.25, (0, 0.35, -1)), (0.17, 0.2, 0.235, (0, 0.2, -1)))):
            put(f"breech{b}{i}", (s * x, y, z), (d[0] * s, d[1], d[2]), 0.055, 0.034, f"hind{b}", 0.12)
    for i, (y, x) in enumerate(((-0.02, 0.05), (0.02, -0.04), (0.06, 0.05), (0.1, -0.03), (0.13, 0.04))):
        put(f"belly{i}", (x, y, 0.15), (0, 0.55, -1), 0.05, 0.036, "body", 0.05)
    # wool to the hoofs
    for tag, s, x, y, b in (("fR", 1, 0.105, -0.168, "legR"), ("fL", -1, 0.105, -0.225, "legL"), ("hR", 1, 0.104, 0.215, "hindR"), ("hL", -1, 0.104, 0.165, "hindL")):
        for i in range(7):
            a = 2 * math.pi * (i + 0.3) / 7; o = np.array([math.cos(a), math.sin(a), 0])
            k.add(f"cuff{tag}{i}", flick(T(s * x + o[0] * 0.034, y + o[1] * 0.034, 0.07), T.way(o[0] * 0.6, o[1] * 0.6, -1), T.way(*o), 0.036, 0.023, 0.25, 0.7, sink=0.7), COAT, b)
    # the breast: three rows of hanging points from the throat to between the legs
    for j, (z, y, X, L, w) in enumerate(((0.375, -0.31, (-0.085, -0.03, 0.03, 0.085), 0.1, 0.042), (0.315, -0.29, (-0.105, -0.055, 0.0, 0.055, 0.105), 0.1, 0.042), (0.255, -0.265, (-0.07, -0.025, 0.025, 0.07), 0.085, 0.038))):
        for i, x in enumerate(X):
            put(f"breast{j}{i}", (x, y, z), (x * 1.2, 0.05, -1), L * (1.1 if (i + j) % 2 else 0.9), w, "body", 0.16, 0.6, 0.15 if i % 2 else -0.15)


def head_frame(k, T):
    return Frame(k, T(0, -0.345, 0.45), 0.147, yaw=0, pitch=-13)


def add_head(k, F):
    F.add("skull", loft([((0, 0.5, 0.1), 0.72, 0.7, 0.7), ((0, 0.1, 0.06), 0.96, 0.86, 0.86), ((0, -0.35, 0.02), 0.97, 0.88, 0.8), ((0, -0.8, -0.06), 0.8, 0.78, 0.62), ((0, -1.15, -0.18), 0.62, 0.6, 0.46)], (0, 0, 1), sq=2.2, seg=26), COAT, both=False)
    F.add("cheek", ell((0.5, -0.32, -0.36), (0.46, 0.56, 0.52)), COAT, both=True)
    F.add("muzzle", loft([((0, -1.0, -0.24), 0.5, 0.42, 0.36), ((0, -1.25, -0.3), 0.55, 0.38, 0.38), ((0, -1.46, -0.33), 0.51, 0.33, 0.33)], (0, 0, 1), sq=2.35, seg=26), COAT)
    F.add("chin", ell((0, -1.12, -0.62), (0.38, 0.34, 0.19)), MUZZLED)
    # wool along the jaw
    for i, (x, y, z, L) in enumerate(((0.32, -0.6, -0.76, 0.42), (-0.32, -0.6, -0.76, 0.42), (0.62, -0.28, -0.7, 0.46), (-0.62, -0.28, -0.7, 0.46), (0.0, -0.5, -0.8, 0.45), (0.82, 0.08, -0.48, 0.46), (-0.82, 0.08, -0.48, 0.46))):
        F.add(f"jaw{i}", flick((x, y, z), (x * 0.5, 0.45, -1), (0.4 * x, -1, -0.2), L, 0.28, 0.2, 0.6), COAT)


def add_mop(k, F):
    """The mop: a cap of wool under locks that fall from the crown, each swung aside to a hooked point, in three rows."""
    F.add("mop", ell((0, 0.05, 0.7), (0.95, 0.8, 0.5)), COAT)
    rad = math.radians
    at = lambda az, el, g=1.0: np.array([0, 0.05, 0.6]) + np.array([math.sin(rad(az)) * math.cos(rad(el)) * 1.0, -math.cos(rad(az)) * math.cos(rad(el)) * 0.86, math.sin(rad(el)) * 0.62]) * g
    out = lambda az, el: unit(math.sin(rad(az)) * math.cos(rad(el)), -math.cos(rad(az)) * math.cos(rad(el)), math.sin(rad(el)) * 1.2)
    rs = np.random.RandomState(11)
    # the fringe: broad locks that fall on the brow and swing aside to hooked points
    for i, (az, L, b) in enumerate(((-80, 0.5, -0.7), (-56, 0.44, 0.75), (-34, 0.46, -0.7), (-14, 0.36, 0.8), (6, 0.42, 0.75), (28, 0.36, -0.8), (50, 0.46, 0.75), (72, 0.42, -0.75), (92, 0.5, 0.7))):
        n = out(az, 16); F.add(f"fringe{i}", flick(at(az, 15, 1.02), (math.sin(rad(az)) * 0.4, -math.cos(rad(az)) * 0.3, -1), n, L, 0.2, 0.34, 0.8, sink=0.3, bend=b, tip=0.3), COAT)
    # over it, curls that roll one way and the other, and the same down the poll
    for j, (el, azs, R, w, down, turn) in enumerate(((38, (-84, -52, -22, 8, 38, 68, 98), 0.18, 0.15, -1, 200), (68, (-130, -70, -15, 45, 105, 170), 0.19, 0.155, 0.1, 210), (28, (124, 152, 180, 208, 236), 0.21, 0.16, -1, 200))):
        for i, az in enumerate(azs):
            n = out(az, el); hand = 1 if (i + j) % 2 else -1; side = np.cross(n, (0, 0, 1.0))
            F.add(f"curl{j}{i}", curl(at(az, el, 1.0) - side * hand * R * 0.9, n, (0, 0, down) if down < 0 else (math.sin(rad(az)), -math.cos(rad(az)), 0.1), R * rs.uniform(0.9, 1.12), w, hand, turn, lift=0.5, end=0.45), COAT)
    # hooks on the crown and at the temples, that break the outline
    for i, (x, y, d, b, L) in enumerate(((-0.86, 0, (-0.9, 0.1, 0.8), 0.75, 0.42), (-0.5, 0.05, (-0.5, 0.1, 1), -0.75, 0.42), (-0.12, 0.1, (-0.1, 0.1, 1), 0.8, 0.44), (0.26, 0.05, (0.5, 0.1, 1), 0.8, 0.42), (0.6, 0, (0.7, 0.1, 1), -0.75, 0.42), (0.88, 0.1, (0.9, 0.1, 0.6), -0.7, 0.42), (0.1, 0.55, (0.2, 0.7, 0.9), 0.6, 0.45))):
        F.add(f"hook{i}", flick((x, y, 1.08 - 0.42 * x * x), d, (0.3, -1, 0.1), L, 0.17, 0.05, 0.85, sink=0.4, bend=b, tip=0.3), COAT)


def skin(k, F, T):
    def colour(P, C):
        p = T.back(P); x, y, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]; q = F.back(P); h = relief(k, P)
        hd = inside(np.linalg.norm((q - (0, -0.35, 0.1)) * (0.8, 0.62, 0.72), axis=1) - 1.2, 0.05); muz = smoothstep(0.02, -0.02, q[:, 1] + 1.17 + 0.32 * (q[:, 2] + 0.3) + 0.04 * tri(q[:, 0] * 2.5)) * hd
        # the under side in shade, its edge in points
        jag = 0.012 * tri(y * 11 + p[:, 0] * 3)
        C = mix(C, SHADE, smoothstep(0.012, -0.012, z - np.interp(y, [-0.32, -0.22, -0.12, 0.0, 0.17, 0.27], [0.36, 0.31, 0.245, 0.25, 0.255, 0.25]) - jag) * smoothstep(0.112, 0.085, x) * (1 - hd) * smoothstep(0.1, 0.13, z))
        C = mix(C, SHADE, smoothstep(0.02, -0.03, q[:, 2] + 0.6 + 0.06 * tri(q[:, 0] * 3)) * hd * (1 - muz) * 0.8)
        # wool: its hollows deep, its crowns pale
        C = mix(C, SHADE, smoothstep(-0.0008, -0.004, h) * (1 - muz) * 0.95); C = mix(C, LIGHT, smoothstep(0.0022, 0.0062, h) * (1 - muz) * 0.75 * (z > 0.08))
        # the muzzle: paler over its nose, dark along the lip
        C = mix(C, MUZZLE, muz * smoothstep(-0.62, -0.52, q[:, 2])); C = mix(C, MUZZLED, muz * smoothstep(-0.52, -0.62, q[:, 2]))
        return mix(C, "#C6A681", muz * smoothstep(-0.02, 0.1, q[:, 2] + 0.12) * 0.8)
    return colour


def add_muzzle(k, F, tree, r=0.026):
    for s in (1, -1):
        F.k.decal(cast(tree, F, s * 0.26, -0.26), F.way((s * 0.38, -1, 0.12)), (0.14 * F.g, 0.105 * F.g), NOST, up=F.way((s * -0.45, 0, 1)), eps=0.0022, rings=4, segs=28)
        P = [cast(tree, F, x * s, z, y=y, d=d) for x, y, z, d in ((0.0, 0, -0.6, (0, -1, 0)), (0.18, 0, -0.6, (0, -1, 0)), (0.36, -0.6, -0.57, (s * 0.5, -1, 0)), (0.3, -1.16, -0.56, (s, -0.3, 0)), (0.3, -1.0, -0.54, (s, -0.2, 0)), (0.3, -0.88, -0.47, (s, -0.2, 0)))]
        k.add(f"lips{s}", tube(P, [r * F.g] * 5 + [r * F.g * 0.4], seg=6, per=4), LINE, "head", fuse=False)


EYE = [(p[0], p[1]) for p in spline([(-1.1, -0.45, 0), (-0.85, 0.35, 0), (-0.3, 0.9, 0), (0.35, 0.95, 0), (0.9, 0.55, 0), (1.05, -0.1, 0), (0.75, -0.72, 0), (0.1, -0.98, 0), (-0.6, -0.86, 0)], per=4, closed=True)]


def zimbrel(src, out):
    k = Kit(src, coat="fur"); T = Side(k, YAW)
    add_body(k, T); add_wool(k, T)
    F = head_frame(k, T)
    add_head(k, F); add_mop(k, F)
    fur = Fur(k, VOXEL, SMOOTH, 1); tree = fur.tree
    for s, side in ((1, "R"), (-1, "L")):
        horn(k, F, f"horn{side}", s, [(0.8, -0.05, 0.6), (1.1, -0.1, 0.68), (1.3, -0.12, 0.88), (1.33, -0.12, 1.16)], [0.17, 0.165, 0.125, 0.03], (HORN, HORND, HORND))
        leaf_ear(k, F, side, (0.82, 0.05, 0.3), (1, 0.12, -0.12), 0.82, 0.54, (COAT, EARIN, "#845E48"))
    add_muzzle(k, F, tree)
    star(k, cast(tree, F, 0.0, 0.42), F.way((0, -1, 0.5)), F.way((0.12, 0, 1)), 0.25 * F.g, 5, STAR, STARRIM)
    E, N, H = (0.72, -0.7, 0.1), (0.74, -0.67, 0.1), (0.235, 0.235)
    F.patch(E, N, (H[0] * 1.42, H[1] * 1.4), RING, both=True, outline=EYE, eps=0.002, rings=8, segs=56)
    build(k, skin(k, F, T), voxel=VOXEL, smooth=SMOOTH, band=0.005, wband=0.035)
    lu.eyes(k, F, E, N, H, EYE, ie.dark_eye("#4E4038", "#17120F"), RING, INK, rim=INK, up=(0, 0, 1), line=0.16, rimwide=1.14, lift=0.0044)
    k.export(out)


if __name__ == "__main__":
    zimbrel(*args())
