# Saguarox (No. 2332 of our own, grown from Cacturne) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/saguarox.py -- <the export's Saguarox.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/hoenn/2332-Saguarox.jpg) and its three views: Cacturne grown into a great
# saguaro that walks: a ribbed trunk of dark green with one torn pale diamond on its breast where Cacturne had four, the
# scarecrow's hat broad and drooping over a black face that is all burning eyes and a saw-toothed mouth. Long arms hang to
# its knees, a branch at each elbow, and from its shoulders two more rise as a saguaro's do, a white flower open on each;
# thorns the colour of straw stand on every rib.
# Joints: body (0, 0, 0.488), arm (0.077, 0, 0.561), head (0, -0.011, 0.634), leg (0.055, 0, 0.293).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, hull, srgb, inside, smoothstep, unit, spline, frames, outward, sibling, args

Bird = sibling("glacirune").Bird
cutout = sibling("totemsight").cutout
lick = sibling("kirinine").lick
steady, lay_eyes = sibling("tripluma").steady, sibling("pincerex").lay_eyes

GREEN, LIT, GROOVE, SHADE = "#43643C", "#557A45", "#223A2F", "#304B36"
HAT, HAT2, HATIN = "#72883F", "#55702F", "#1F3025"
PALE, PALE2, MASK, MAW = "#CBCE9C", "#A9AF7C", "#1B2A26", "#0B100F"
THORN, NAIL, NAIL2 = "#E2CD96", "#66793F", "#7F9350"
PETAL, PETAL2, SEPAL, HEART = "#F4F0D8", "#DAD6A8", "#B9AE74", "#E9B93C"

TC = np.array([0, 0.012, 0.0])                                                         # the trunk's axis
TZ = [0.255, 0.29, 0.35, 0.44, 0.53, 0.61, 0.68, 0.74, 0.79]                       # its heights and how wide it is at each
TR = [0.05, 0.106, 0.143, 0.156, 0.143, 0.12, 0.106, 0.099, 0.09]


def ribbed(P, R, n, deep, seg, per=6, face=None, turn=0.0):
    """A limb of cactus along a curve: n round ribs with a dark gully between each two. Its shape and, for each point, how high on a rib it is."""
    P = spline(P, per=per); m = len(P); r = np.interp(np.linspace(0, 1, m), np.linspace(0, 1, len(R)), R)
    T, A, B = frames(P, face=face)
    a = np.linspace(0, 2 * math.pi, seg, endpoint=False) + turn
    h = np.abs(np.cos(n * (a - turn) / 2)) ** 0.7                                      # 1 on a rib, 0 in a gully
    V, H = [], []
    def ring(c, i, q):
        V.extend(c + (A[i] * math.cos(t) + B[i] * math.sin(t)) * q * (1 - deep * (1 - g)) for t, g in zip(a, h)); H.extend(h)
    for e in (75, 50, 25):
        ring(P[0] - T[0] * r[0] * math.sin(math.radians(e)), 0, r[0] * math.cos(math.radians(e)))
    for i in range(m):
        ring(P[i], i, r[i])
    for e in (22, 45, 66, 82):
        ring(P[-1] + T[-1] * r[-1] * math.sin(math.radians(e)), -1, r[-1] * math.cos(math.radians(e)))
    k = m + 7; F = [[i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j] for i in range(k - 1) for j in range(seg)]
    F += [list(range(seg))[::-1], [(k - 1) * seg + j for j in range(seg)]]
    return outward((np.array(V), F)), np.array(H), (P, T, A, B, r)


def tinted(H, top=GREEN, low=GROOVE, lit=None, V=None):
    t = smoothstep(0.35, 0.8, H)[:, None]; C = srgb(low) * (1 - t) + srgb(top) * t
    if lit is not None:
        q = (smoothstep(0.8, 1.0, H) * 0.6)[:, None]; C = C * (1 - q) + srgb(lit) * q
    return C


def cast(tree, o, d):
    q = tree.ray_cast(Vector(o), Vector(unit(*d)))
    return (np.array(q[0]), np.array(q[1])) if q[0] is not None else (None, None)


class Thorns:
    def __init__(self, b):
        self.b, self.n = b, 0

    def at(self, p, d, bone, L=0.034, r=0.0068):
        """A thorn of four flat sides, its foot sunk."""
        d = unit(*d); x = unit(*np.cross(d, (0.3, 0.9, 0.2))); y = np.cross(d, x); p = np.array(p, float)
        self.b.add(f"thorn{self.n}", hull(np.array([p - d * 0.008 + (x * math.cos(t) + y * math.sin(t)) * r for t in (0.4, 1.97, 3.54, 5.11)] + [p + d * L])), THORN, bone, fuse=False, surface="shell"); self.n += 1

    def along(self, limb, places, bone, n, turn=0.0, L=0.034):
        """Thorns on the ribs of a ribbed limb: (place along it 0..1, which rib)."""
        P, T, A, B, r = limb
        for t, i in places:
            j = int(round(t * (len(P) - 1))); a = turn + 2 * math.pi * i / n; o = A[j] * math.cos(a) + B[j] * math.sin(a)
            self.at(P[j] + o * r[j], o + T[j] * (0.55 if T[j][2] > -0.2 else -0.45), bone, L * 1.2)


# ---- the parts -------------------------------------------------------------------------------------------------------
def add_trunk(b, th):
    """The trunk, neck and head in one ribbed column, fused so that the eyes and the breast lie on it."""
    k = b.k; n, seg, m = 16, 128, 34
    a = np.linspace(0, 2 * math.pi, seg, endpoint=False); h = np.abs(np.cos(n * a / 2)) ** 0.8
    z = np.linspace(TZ[0], TZ[-1], m); R = spline(np.stack([TZ, TR, np.zeros(9)], 1), per=8); r = np.interp(z, R[:, 0], R[:, 1])
    V = [TC + (math.sin(t) * q * (1 - 0.075 * (1 - g)), -math.cos(t) * q * 0.88 * (1 - 0.075 * (1 - g)), e) for e, q in zip(z, r) for t, g in zip(a, h)]
    F = [[i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j] for i in range(m - 1) for j in range(seg)] + [list(range(seg))[::-1], [(m - 1) * seg + j for j in range(seg)]]
    split = 0.655
    for nm, bone, keep in (("trunk", "body", lambda e: e < split + 0.03), ("neck", "head", lambda e: e > split - 0.03)):
        w = [i for i in range(m) if keep(z[i])]; i0, i1 = w[0], w[-1]
        VV = np.array(V)[i0 * seg:(i1 + 1) * seg]; mm = i1 - i0 + 1
        FF = [[i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j] for i in range(mm - 1) for j in range(seg)] + [list(range(seg))[::-1], [(mm - 1) * seg + j for j in range(seg)]]
        k.add(nm, outward((VV, FF)), GREEN, bone)
    def gully(P):
        t = np.arctan2(P[:, 0], -(P[:, 1] - TC[1]) / 0.88)
        return np.abs(np.cos(n * t / 2))
    k.paint(lambda P: 0.55 * smoothstep(0.75, 1.0, gully(P)), LIT, on=["trunk", "neck"])
    k.paint(lambda P: 0.95 * (1 - smoothstep(0.12, 0.42, gully(P))), GROOVE, on=["trunk", "neck"])
    k.paint(lambda P: 0.7 * inside(P[:, 2] - 0.31, 0.04), GROOVE, on=["trunk"])
    # the black of the face: a mask under the hat whose lower edge is the saw of the upper jaw
    def face(P):
        t = np.arctan2(P[:, 0], -(P[:, 1] - TC[1]) / 0.88)
        return inside(np.abs(t) - 1.2, 0.03) * inside(0.692 - P[:, 2], 0.004)
    k.paint(face, MASK, on=["neck"])
    for t, e in ((-8, 0.6), (8, 0.6), (31, 0.56), (-31, 0.56), (54, 0.47), (-54, 0.47), (54, 0.64), (-54, 0.62), (99, 0.41), (-99, 0.41), (76, 0.36), (-76, 0.36), (31, 0.325), (-31, 0.325), (4, 0.315), (122, 0.52), (-122, 0.5), (144, 0.4), (-144, 0.4), (167, 0.56), (-167, 0.47), (170, 0.35), (122, 0.33), (-122, 0.33), (150, 0.66), (-150, 0.65)):
        t = math.radians(round((t - 0) / 22.5) * 22.5); q = np.interp(e, R[:, 0], R[:, 1]); o = np.array([math.sin(t), -math.cos(t) * 0.88, 0])
        th.at(TC + o * q + (0, 0, e), (math.sin(t), -math.cos(t), 0.6), "body" if e < 0.64 else "head", 0.037)


def add_face(b, tree):
    """The mouth: a black gash round the front between two rows of the trunk's own green torn into teeth."""
    def at(u, v, l):
        q_ = []
        for a, e, h in zip(np.ravel(u), np.ravel(v), np.ravel(l)):
            t = a / 0.1; d = np.array([math.sin(t), -math.cos(t), 0]); p, _ = cast(tree, d * 0.4 + (0, TC[1], e), -d)
            q_.append((p if p is not None else d * 0.1 + (0, TC[1], e)) + d * h)
        return np.array(q_)
    X = np.linspace(-0.108, 0.108, 13)
    bow = lambda x: 0.677 + 0.9 * x * x
    up = [(x, bow(x) + (0.017 if i % 2 else 0.003)) for i, x in enumerate(X)]
    lo = [(x, bow(x) - (0.03 if i % 2 else 0.013) + 0.6 * x * x) for i, x in enumerate(X)]
    b.add("maw", cutout(at, up + lo[::-1], 0.0032, 0.012, 0.012), MAW, "head", fuse=False)
    # the lower teeth, bright, standing up into it; the upper ones hang from the mask
    for i in range(0, 12, 2):
        x0, x1, x2 = X[i], X[i + 1] if i + 1 < 13 else X[i], X[min(i + 2, 12)]
        b.add(f"tooth{i}", cutout(at, [(x0 + 0.002, lo[i][1] - 0.016), (x1 * 0.5 + x0 * 0.5, lo[i][1] + 0.0145), (x2 - 0.002 if i + 2 < 13 else x2, lo[i][1] - 0.016)], 0.0075, 0.012, 0.01), SHADE, "head", fuse=False)
        b.add(f"fang{i}", cutout(at, [(x1 - 0.0145, up[i][1] + 0.013), (x1 + 0.0145, up[i][1] + 0.013), (x1, up[i][1] - 0.0125)], 0.0075, 0.012, 0.01), MASK, "head", fuse=False)
    # the brow: two dark slabs that slope to the nose
    for s in (1, -1):
        O = [(0.006, 0.729), (0.03, 0.7435), (0.07, 0.761), (0.076, 0.775), (0.03, 0.772), (0.004, 0.757)]
        b.add(f"brow{s}", cutout(at, [(s * u, v) for u, v in O], 0.0125, 0.018, 0.012), "#223630", "head", fuse=False)


def add_breast(k):
    O = [(0, 1), (0.16, 0.74), (0.22, 0.66), (0.36, 0.5), (0.5, 0.36), (0.72, 0.24), (1.0, 0.1), (0.84, -0.08), (0.62, -0.24), (0.56, -0.4), (0.34, -0.56), (0.26, -0.76), (0.04, -1), (-0.14, -0.8), (-0.26, -0.7), (-0.36, -0.46), (-0.54, -0.34), (-0.66, -0.18), (-1.0, 0.04), (-0.78, 0.18), (-0.6, 0.34), (-0.46, 0.42), (-0.32, 0.62), (-0.18, 0.7)]
    from sculptkit import polygon
    def look(u, v):
        g = np.abs(np.sin(u * 5.2 + 0.15)); C = np.tile(srgb(PALE), (len(u), 1)); C[g < 0.12] = srgb(PALE2); return C
    k.decal((0, -0.12, 0.475), (0, -1, 0.05), (0.074, 0.108), look, eps=0.0035, outline=polygon(O), rings=22, segs=120)


def add_hat(b, th):
    """The hat: a bell of a crown in ribs, a broad brim that droops at the sides and waves, dark beneath."""
    C = np.array([0.0, 0.004, 0.0]); n, seg = 14, 112
    a = np.linspace(0, 2 * math.pi, seg, endpoint=False); h = np.abs(np.cos(n * a / 2)) ** 0.7
    prof = [(0.006, 0.985), (0.03, 0.981), (0.055, 0.969), (0.074, 0.948), (0.085, 0.918), (0.091, 0.89), (0.099, 0.86), (0.117, 0.826), (0.15, 0.802), (0.19, 0.787), (0.222, 0.776), (0.236, 0.768)]
    under = [(0.234, 0.757), (0.2, 0.763), (0.15, 0.768), (0.1, 0.772), (0.05, 0.774)]
    def ring(r, z, rib):
        out_ = np.clip((r - 0.11) / 0.125, 0, 1)
        droop = -0.034 * out_ ** 1.5 * np.sin(a) ** 2 + 0.014 * out_ * np.sin(3 * a + 0.8) + 0.03 * out_ * np.cos(a) * 0.85
        w = r * (1 - 0.07 * (1 - h) * rib) * (1 + 0.035 * out_ * np.sin(2 * a + 1.1))
        return np.stack([C[0] + np.sin(a) * w + 0.012 * np.clip((z - 0.85) / 0.12, 0, 1), C[1] - np.cos(a) * w * 0.93 + 0.02 * np.clip((z - 0.8) / 0.17, 0, 1), z + droop], -1)
    V, T = [], []
    for i, (r, z) in enumerate(prof):
        V.append(ring(r, z, 1.0)); t = smoothstep(0.3, 0.8, h)[:, None]; T.append(srgb(HAT2) * (1 - t) + srgb(HAT) * t)
    for r, z in under:
        V.append(ring(r, z, 0.3)); T.append(np.tile(srgb(HATIN), (seg, 1)))
    k = len(V); V = np.concatenate(V); F = [[i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j] for i in range(k - 1) for j in range(seg)] + [list(range(seg))[::-1], [(k - 1) * seg + j for j in range(seg)]]
    b.add("hat", outward((V, F)), None, "head", tint=np.concatenate(T), fuse=False, surface="leaf")
    tree = BVHTree.FromPolygons(V.tolist(), F)
    for i in range(15):                                          # round the brim
        t = 2 * math.pi * (i + 0.3 * math.sin(4 * i)) / 15; j = int(t / (2 * math.pi) * seg) % seg; p = V[(len(prof) - 1) * seg + j]; o = unit(math.sin(t), -math.cos(t), 0.75 if i % 3 else 0.2)
        th.at(p - np.array(o) * 0.004, o, "head", 0.036, 0.0072)
    for i, (t, z) in enumerate(((20, 0.88), (-35, 0.9), (70, 0.93), (-80, 0.87), (110, 0.885), (-130, 0.92), (160, 0.88), (45, 0.835), (-60, 0.825), (-160, 0.84), (10, 0.95), (-15, 0.82), (130, 0.83))):
        t = math.radians(t); d = np.array([math.sin(t), -math.cos(t), 0]); p, nr = cast(tree, d * 0.5 + (0, 0, z), -d)
        th.at(p, nr + np.array([0, 0, 0.9]), "head", 0.038)
    for x, y in ((0.02, 0.0), (-0.025, 0.02), (0.045, 0.03)):
        p, nr = cast(tree, (x, y, 1.3), (0, 0, -1)); th.at(p, nr + np.array([x * 6, 0, 0.2]), "head", 0.036)


def flower(b, c, n, r, a):
    """A saguaro's flower: two rounds of white petals about a yellow heart, straw sepals behind."""
    n = unit(*n); x = unit(*np.cross((0, 0, 1), n)); y = np.cross(n, x); c = np.array(c, float); nm, bone = f"flower{a}", "body"
    for q, (m, L, lift, w, col, back) in enumerate(((9, 1.12, 0.12, 0.17, SEPAL, -0.18), (11, 1.0, 0.34, 0.185, PETAL2, -0.06), (9, 0.76, 0.62, 0.17, PETAL, 0.04))):
        for i in range(m):
            t = 2 * math.pi * (i + 0.5 * q) / m; o = x * math.cos(t) + y * math.sin(t)
            p = c + n * r * back
            b.add(f"{nm}p{q}{i}", lick([p + o * r * 0.12, p + o * r * L * 0.45 + n * r * lift * 0.35, p + o * r * L * 0.8 + n * r * lift * 0.8, p + o * r * L + n * r * lift * 1.15], [r * w * 0.6, r * w, r * w * 0.85, 0.001], n - o * lift * 0.8, 0.42), col, bone, fuse=False)
    V, F = ell((0, 0, 0), (r * 0.27, r * 0.27, r * 0.2), sub=2)
    b.add(nm + "heart", (c + n * r * 0.18 + V[:, :1] * x + V[:, 1:2] * y + V[:, 2:] * n, F), HEART, bone, fuse=False)


def add_limbs(b, th):
    k = b.k
    for s, a in ((1, "R"), (-1, "L")):
        m = np.array([s, 1, 1.0]); f = lambda L: [np.array(p) * m for p in L]
        # the leg: ribbed, bent at a knob of a knee, on a broad foot with three horn toes
        (V, F), H, limb = ribbed(f([(0.075, 0.012, 0.315), (0.115, -0.012, 0.25), (0.127, -0.012, 0.18), (0.13, 0.008, 0.11), (0.134, 0.002, 0.052)]), [0.074, 0.08, 0.071, 0.066, 0.07], 9, 0.1, 54, face=(0, -1, 0))
        V[:, 2] = np.maximum(V[:, 2], 0.001 + 0.0 * V[:, 2])
        b.add("leg" + a, (V, F), None, "leg" + a, tint=tinted(H, lit=LIT), fuse=False)
        b.add("knee" + a, ell(np.array([0.13, -0.065, 0.196]) * m, (0.038, 0.027, 0.04), sub=3), "#507445", "leg" + a, fuse=False)
        (V, F), H, _ = ribbed(f([(0.136, 0.0, 0.036), (0.137, -0.034, 0.036), (0.14, -0.07, 0.03)]), [0.05, 0.056, 0.047], 9, 0.08, 45, face=(0, 0, 1))
        V[:, 2] = np.maximum(V[:, 2], 0.0)
        b.add("foot" + a, (V, F), None, "leg" + a, tint=tinted(H, top=SHADE), fuse=False)
        for i, dx in enumerate((-0.042, 0.0, 0.042)):
            t = np.array([0.14 + dx, -0.092 + 8 * dx * dx, 0.031]) * m; d = np.array([dx * 4 * s, -1, 0])
            q = lick([t - d * 0.008, t + d * 0.012 + (0, 0, 0.004), t + d * 0.034 - (0, 0, 0.004), t + d * 0.052 - (0, 0, 0.025)], [0.018, 0.0205, 0.0145, 0.0015], (1, 0, 0), 0.9)
            c = smoothstep(0.0, 0.03, q[0][:, 2] - 0.012)[:, None]
            b.add(f"nail{a}{i}", q, None, "leg" + a, tint=srgb(NAIL) * (1 - c) + srgb(NAIL2) * c, fuse=False, surface="shell")
        th.along(limb, ((0.28, 0), (0.42, 7), (0.5, 2), (0.55, 5), (0.68, 1), (0.72, 7), (0.8, 4), (0.84, 2), (0.33, 4), (0.62, 3)), "leg" + a, 9, 0.0, 0.028)

        # the arm: out from the shoulder, down past the hip, its hand hooked before the thigh
        (V, F), H, limb = ribbed(f([(0.085, 0.0, 0.605), (0.155, -0.004, 0.585), (0.212, -0.018, 0.51), (0.236, -0.045, 0.42), (0.24, -0.08, 0.345)]), [0.05, 0.06, 0.057, 0.055, 0.047], 8, 0.1, 48, face=(0, -1, 0))
        b.add("arm" + a, (V, F), None, "arm" + a, tint=tinted(H, lit=LIT), fuse=False)
        th.along(limb, ((0.25, 1), (0.33, 0), (0.4, 7), (0.47, 1), (0.52, 4), (0.6, 0), (0.66, 7), (0.74, 1), (0.8, 5), (0.86, 7), (0.38, 3), (0.7, 3), (0.86, 2)), "arm" + a, 8, 0.0, 0.029)
        h = np.array([0.241, -0.093, 0.318]) * m
        b.add("palm" + a, ell(h, (0.049, 0.04, 0.046), rot=(20, 0, 0), sub=3), GREEN, "arm" + a, fuse=False)
        for i, (dx, dy, L) in enumerate(((-0.031, -0.014, 0.102), (0.0, -0.02, 0.112), (0.031, -0.01, 0.1))):
            p = h + np.array([dx * s, dy, -0.022]); L *= 0.94
            b.add(f"finger{a}{i}", outward(tube([p, p + (dx * 0.45 * s, -0.016, -0.036), p + (dx * 0.55 * s, -0.012, -0.036 - L * 0.3), p + (dx * 0.35 * s, 0.006, -L)], [0.0205, 0.0205, 0.0185, 0.0145], seg=10, per=3)), (GREEN, SHADE)[i % 2], "arm" + a, fuse=False)
        p = h + np.array([-0.036 * s, -0.014, 0.006])
        b.add(f"thumb{a}", outward(tube([p, p + (-0.024 * s, -0.018, -0.008), p + (-0.032 * s, -0.022, -0.038), p + (-0.026 * s, -0.022, -0.062)], [0.0185, 0.017, 0.0155, 0.0125], seg=10, per=3)), GREEN, "arm" + a, fuse=False)
        # a branch at the elbow
        (V, F), H, limb = ribbed(f([(0.235, -0.015, 0.42), (0.283, -0.02, 0.43), (0.303, -0.022, 0.475), (0.307, -0.022, 0.525 if s > 0 else 0.505)]), [0.03, 0.034, 0.034, 0.03] if s > 0 else [0.026, 0.029, 0.029, 0.026], 7, 0.1, 35, face=(0, -1, 0))
        b.add("twig" + a, (V, F), None, "arm" + a, tint=tinted(H, lit=LIT), fuse=False)
        th.along(limb, ((0.55, 0), (0.75, 6), (0.95, 1), (0.98, 3), (0.8, 4), (1.0, 5)), "arm" + a, 7, 0.0, 0.026)

        # the great branch: out behind the shoulder and up beside the hat, a flower on a stub before it
        up = 0.02 if s > 0 else -0.065
        (V, F), H, limb = ribbed(f([(0.07, 0.05, 0.6), (0.165, 0.085, 0.6), (0.262, 0.08, 0.645), (0.302, 0.07, 0.74), (0.31, 0.062, 0.84 + up * 0.6), (0.3, 0.06, 0.915 + up)]), [0.05, 0.056, 0.06, 0.06, 0.06, 0.052] if s > 0 else [0.046, 0.05, 0.053, 0.053, 0.052, 0.046], 9, 0.1, 54, face=(0, -1, 0))
        b.add("branch" + a, (V, F), None, "body", tint=tinted(H, lit=LIT), fuse=False)
        th.along(limb, ((0.2, 5), (0.3, 7), (0.36, 0), (0.42, 5), (0.5, 7), (0.55, 1), (0.6, 5), (0.68, 0), (0.7, 7), (0.8, 2), (0.82, 8), (0.88, 0), (0.92, 6), (0.98, 2), (1.0, 4), (1.0, 7), (0.75, 4), (0.9, 4), (0.58, 3)), "body", 9, 0.0, 0.031)
        o = np.array([0.318, 0.03, 0.672]) * m; e = np.array([0.352, -0.012, 0.71 if s > 0 else 0.69]) * m
        (V, F), H, _ = ribbed([o - (0.03 * s, -0.03, 0.02), o, e], [0.03, 0.032, 0.027], 7, 0.1, 35, face=(0, -1, 0))
        b.add("stub" + a, (V, F), None, "body", tint=tinted(H, lit=LIT), fuse=False)
        flower(b, e + np.array([0.008 * s, -0.022, 0.03]), (0.25 * s + 0.2, -1, 0.35), 0.067 if s > 0 else 0.06, a)


EYE = [(-1.0, -0.55), (-0.5, -0.05), (0.0, 0.34), (0.5, 0.68), (0.92, 0.85), (1.0, 0.3), (0.75, -0.45), (0.25, -0.85), (-0.35, -0.9), (-0.8, -0.78)]


def look(u, v):
    r = np.clip(np.hypot(u - 0.05, v + 0.1), 0, 1)[:, None]
    return srgb("#FFF6A0") * (1 - r) + srgb("#FAD62E") * r


def saguarox(src, out):
    k = Kit(src, coat="leaf"); b = Bird(k); th = Thorns(b)
    add_trunk(b, th)
    tree = b.skin(0.0085, 3)
    add_breast(k); add_face(b, tree); add_hat(b, th); add_limbs(b, th)
    b.build(voxel=0.0085, smooth=3, band=0.006, wband=0.05)
    n = unit(0.42, -0.9, 0.0); p = np.array([0.046, -0.07, 0.732])
    E = [(steady(k, p * (s, 1, 1), n * (s, 1, 1), reach=0.0026), n * (s, 1, 1)) for s in (1, -1)]
    k.eye_states(lambda state: lay_eyes(k, state, E, (0.031, 0.023), EYE, look, MASK, "#0B100F" if state in ("Open", "Fierce") else "#D9BE2E", rimwide=1.16, shut=0.95, line=0.2, rings=40, segs=128))
    k.export(out)


if __name__ == "__main__":
    saguarox(*args())
