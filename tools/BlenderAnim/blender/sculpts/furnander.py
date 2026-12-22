# Furnander sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/furnander.py -- <the export's Furnander.glb> <out.glb>
# Carpathia's Fire starter's second stage (No. 10005), from its picture (10005-Furnander.jpg) and its brief
# (CP-dex-1-plateau.md, "5. Furnander"): Salamint grown into a heavy salamander, half upright, its trunk leaning well
# forward over bent legs set wide, its long blunt head low before its shoulders and turned a little aside; armoured in
# soot-black scales laid like the bricks of a hearth over back, arms, thighs and tail, a ridge of blocks down its spine;
# glowing cracks between the bricks; a heavy brow over an amber eye, a long mouth drawn up at its corner, the lower jaw
# and throat a paler taupe; a smith's apron of its own leather hung from a fold round the neck, in swags over the breast
# and ragged at the hem; arms bent before it, dark claws hanging; a thick tail that sweeps out along the ground and
# curls up to a great coal. The picture's smoke and sparks are left out: they are drawn effects.
#
# Fierander is this body at 1.25 with the smith's iron on it (fierander.py): hearth(src, out, K, smith) builds both.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, hull, lathe, sheet, loop, srgb, inside, smoothstep, unit, on_ell, spline, spread, outward, sibling, args

sm = sibling("salamint")                     # the line's ember colours (fierandertale.py turns these four white-hot)
F_ = sibling("firlynx")                       # the head's frame, lines laid on the skin, the smooth outline of an eye
lick, steady, lay_eyes, joined = F_.lick, F_.steady, F_.lay_eyes, F_.joined

SOOT, SKIN, BRICK, BRICK2, RIDGE = "#2A2521", "#443C34", "#50463B", "#463C33", "#5A4F43"
TAUPE, TAUPE2 = "#66554A", "#4A3D36"
LEATHER, LEATHER2, LEATHER3 = "#7A5138", "#5C3B28", "#8C6146"
CLAW, INK, COAL, COAL2 = "#1D1A19", "#0F0D0C", "#3A2B25", "#2C211D"
VOXEL = 0.0096


# ---- the body in the measures of a Furnander, set in the model K times as large -----------------------------------------
class Scaled:
    def __init__(self, k, K):
        self.k, self.K = k, K

    def add(self, name, shape, colour, bone, **kw):
        V, F = shape
        self.k.add(name, (np.asarray(V, float) * self.K, F), colour, bone, **kw)

    def paint(self, mask, colour, on=None):
        self.k.paint(lambda P: mask(P / self.K), colour, on=on)

    def skin(self, names, voxel=0.0096, smooth=4):
        """The skin of these parts alone (names they begin with), so that what stands beside them is never met."""
        whole = self.k.parts
        self.k.parts = [p for p in whole if p["name"].startswith(tuple(names))]
        P, F = self.k._fuse(voxel * self.K, smooth); self.k.parts = whole
        return BVHTree.FromPolygons((P / self.K).tolist(), F)


class Axis:
    """The middle line of a trunk, a limb or a tail, with the way that is its back at each place: a point of the skin is
    named by t (0..1 along it by length) and a (degrees round it from its back, toward the right)."""

    def __init__(self, pts, back, n=81):
        self.P = spline(pts, n=n); self.n = n
        T = np.gradient(self.P, axis=0); self.T = T / np.linalg.norm(T, axis=1, keepdims=True)
        b = np.array(back, float) if np.ndim(back) == 2 else np.tile(np.array(back, float), (2, 1))
        q = np.linspace(0, len(b) - 1, n)
        B = np.stack([np.interp(q, np.arange(len(b)), b[:, i]) for i in range(3)], 1)
        B -= self.T * (B * self.T).sum(1, keepdims=True); self.B = B / np.linalg.norm(B, axis=1, keepdims=True)
        self.S = np.cross(self.T, self.B)

    def at(self, t, a):
        t = np.asarray(t, float) * (self.n - 1); a = np.radians(np.asarray(a, float))
        g = lambda M: np.stack([np.interp(t, np.arange(self.n), M[:, i]) for i in range(3)], -1)
        D = g(self.B) * np.cos(a)[..., None] + g(self.S) * np.sin(a)[..., None]
        return g(self.P), D / np.linalg.norm(D, axis=-1, keepdims=True)

    def on(self, tree, t, a, lift=0.0):
        """The skin's points there, and the ways out."""
        C, D = self.at(t, a); G = np.zeros_like(C)
        for i in np.ndindex(C.shape[:-1]):
            q = tree.ray_cast(Vector(C[i]), Vector(D[i]))[0]
            G[i] = (np.array(q) if q is not None else C[i]) + D[i] * lift
        return G, D


def brick(tree, ax, t0, t1, a0, a1, h, bevel=0.17, sink=0.006, n=3, m=3, jit=None):
    """A scale like a brick laid on the skin between two places along an axis and two round it: a flat top standing h off
    it with a bevelled rim. n by m: how finely its top follows the skin (armour is a large one)."""
    U, V = np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 1, m), indexing="ij")
    if jit is not None:                                     # corners off the square by a little
        c = jit; U0 = U + (c[0] * (1 - V) + c[1] * V) * (1 - 2 * U) * 0.5; V = V + (c[2] * (1 - U) + c[3] * U) * (1 - 2 * V) * 0.5; U = U0
    place = lambda u, v: (t0 + (t1 - t0) * u, a0 + (a1 - a0) * v)
    inn = lambda x, g: 0.5 + (x - 0.5) * (1 - g)
    top, D = ax.on(tree, *place(inn(U, bevel), inn(V, bevel))); top = top + D * h
    rim, D2 = ax.on(tree, *place(U, V)); low = rim - D2 * sink; rim = rim + D2 * h * 0.35
    ring = [(i, 0) for i in range(n - 1)] + [(n - 1, j) for j in range(m - 1)] + [(i, m - 1) for i in range(n - 1, 0, -1)] + [(0, j) for j in range(m - 1, 0, -1)]
    r = len(ring)
    P = [top.reshape(-1, 3)] + [np.array([Q[i] for i in ring]) for Q in (top, rim, rim, low)]
    o = np.cumsum([0] + [len(p) for p in P])
    F = [[i * m + j, (i + 1) * m + j, (i + 1) * m + j + 1, i * m + j + 1] for i in range(n - 1) for j in range(m - 1)]
    for a, b in ((1, 2), (3, 4)):
        F += [[o[a] + (j + 1) % r, o[a] + j, o[b] + j, o[b] + (j + 1) % r] for j in range(r)]
    F.append([o[4] + j for j in range(r - 1, -1, -1)])
    return outward((np.concatenate(P), F))


def joints_of(span, n, i, t):
    """Where course i's bricks part round the axis."""
    lo, hi = span(t); w = (hi - lo) / n
    return np.linspace(lo, hi, n + 1) if i % 2 == 0 else np.concatenate([[lo], lo + w * (np.arange(n) + 0.5), [hi]])


def bricks(tree, ax, courses, span, joints, h, gap_t, gap_a, seed, skip=()):
    """Courses of bricks round an axis, each course's joints set off from the last one's: a list of shapes. courses: the
    places along it where they part; span(t): how far round they reach (from, to); joints: how many bricks to a course."""
    rs = np.random.RandomState(seed); L = []
    for i, (t0, t1) in enumerate(zip(courses, courses[1:])):
        E = joints_of(span, joints, i, (t0 + t1) / 2)
        for j in range(len(E) - 1):
            q = rs.uniform(size=5)
            if (i, j) not in skip:
                L.append(brick(tree, ax, t0 + gap_t / 2, t1 - gap_t / 2, E[j] + gap_a / 2, E[j + 1] - gap_a / 2, h * (0.8 + 0.4 * q[0]), jit=(q[1:] - 0.5) * 0.3))
    return L


class Fire:
    """The glowing cracks, which run in the joints between the bricks: each a jagged line with its hotter heart, two pieces
    to a bone in the end."""

    def __init__(self):
        self.rim, self.heart = {}, {}

    def line(self, tree, ax, places, w, bone="body", lift=0.009, taper=(0.3, 0.0), fine=2, out=True):
        """places: (t, a) each a corner of the crack; w: half its width in its middle; taper: at its two ends."""
        p = np.array(places, float); q = np.concatenate([a + (b - a) * np.linspace(0, 1, fine, endpoint=False)[:, None] for a, b in zip(p, p[1:])] + [p[-1:]])
        C, D = ax.at(q[:, 0], q[:, 1]); n = len(q); s = np.linspace(0, 1, n)
        g = np.interp(s, [0, 0.3, 0.6, 1], [taper[0], 1, 0.8, taper[1]]); g[1:-1] *= 1 + 0.22 * np.cos(np.arange(1, n - 1) * 2.4)
        self.rim.setdefault(bone, []).append(F_.strip(tree, C, D, np.maximum(w * g, 0.0012), thick=0.007, lift=lift, across=3, out=out, far=0.2))
        self.heart.setdefault(bone, []).append(F_.strip(tree, C, D, np.maximum(w * 0.62 * g - 0.0022, 0.0007), thick=0.007, lift=lift + 0.002, across=3, out=out, far=0.2))

    def seam(self, tree, ax, courses, span, joints, start, turns, w, bone="body", stubs=True, **kw):
        """A crack down the joints of bricks laid with the same courses, span and joints: from the head of joint start[1] of
        course start[0] down that joint, along the course's foot to the next course's joint on the side of turns[0] (+1 or
        -1), down it, and so on; a short one runs off the other way at every corner."""
        i, j = start; mid = lambda i: (courses[i] + courses[i + 1]) / 2; E = joints_of(span, joints, i, mid(i)); P = [(courses[i], E[j])]; off = []
        for n, d in enumerate(tuple(turns) + (0,)):
            a = P[-1][1]; foot = courses[i + 1]; P += [((courses[i] + foot) / 2, a + 1.5 * (-1) ** n), (foot, a)]
            if d == 0:
                break
            i += 1; E = joints_of(span, joints, i, mid(i)); side = E[(E > a + 1) if d > 0 else (E < a - 1)]
            if len(side) == 0:
                break
            b = side.min() if d > 0 else side.max(); off.append((foot, a, -d * abs(b - a) * 0.62)); P.append((foot, b))
        self.line(tree, ax, P, w, bone, **kw)
        for t, a, d in off if stubs else ():
            self.line(tree, ax, [(t, a), (t + 0.004, a + d * 0.5), (t - 0.003, a + d)], w * 0.75, bone, taper=(1, 0), **kw)

    def lay(self, S):
        for b in self.rim:
            S.add("crack" + b, joined(self.rim[b]), sm.EMBER, b, fuse=False, glow=sm.CHIP_GLOW)
            S.add("crackheart" + b, joined(self.heart[b]), sm.GOLD, b, fuse=False, glow=sm.CHIP_GLOW)


# ---- the frame ---------------------------------------------------------------------------------------------------------------
# Skeleton: body (0, 0, 0.46), head (0, -0.06, 0.68), arms (+-0.17, -0.04, 0.62), legs (+-0.13, 0.02, 0.32), tail (0, 0.12, 0.28).
TRUNK = [(0, 0.1, 0.22), (0, 0.045, 0.36), (0, -0.03, 0.49), (0, -0.115, 0.61), (0, -0.19, 0.7)]
TAIL = [(0, 0.13, 0.27), (0.045, 0.265, 0.175), (0.145, 0.365, 0.122), (0.25, 0.385, 0.128), (0.325, 0.35, 0.205), (0.345, 0.315, 0.32), (0.325, 0.285, 0.445)]
TAILB = [(0, 0.2, 1), (0, 0, 1), (-0.2, -0.25, 1), (-0.75, -0.5, 0.7), (-0.95, -0.35, 0.1), (-0.95, -0.2, 0.0)]    # which way its back lies
TAILR = [0.145, 0.122, 0.104, 0.09, 0.076, 0.061, 0.046]
SHOULDER = np.array([0.195, -0.095, 0.592])
# elbow, wrist, hand and which way its claws hang, for the right arm and for the left (written as if it were the right)
ARMS = {1: ((0.278, -0.062, 0.462), (0.262, -0.192, 0.382), (0.255, -0.238, 0.338), (-0.05, -0.45, -1)), -1: ((0.275, -0.09, 0.465), (0.255, -0.225, 0.4), (0.246, -0.272, 0.36), (-0.05, -0.5, -1))}
STEP = {1: 0.018, -1: -0.062}                                    # how far back each foot stands


def legs_at(s):
    d = STEP[s]
    return [np.array(p) * (s, 1, 1) for p in ((0.135, 0.03, 0.33), (0.18, -0.055 + d * 0.5, 0.255), (0.198, -0.088 + d, 0.17), (0.196, -0.02 + d, 0.085))]


def claw(base, d, L, r, up=(0, 0, 1.0), hook=0.3):
    """A claw: thick at its root, hooked away from up."""
    base, d = np.array(base, float), unit(*d); up = np.array(up, float); up = unit(*(up - d * (up @ d)))
    return lick([base - d * r * 0.9, base + d * L * 0.36 + up * L * 0.05, base + d * L * 0.72 - up * L * hook * 0.35, base + d * L - up * L * hook], [r, r * 0.95, r * 0.6, 0.002], np.cross(d, up), 0.78)


def add_body(S):
    S.add("pelvis", ell((0, 0.065, 0.285), (0.178, 0.165, 0.145)), SOOT, "body")
    S.add("belly", ell((0, -0.005, 0.405), (0.186, 0.168, 0.16), rot=(-14, 0, 0)), SOOT, "body")
    S.add("chest", ell((0, -0.095, 0.56), (0.182, 0.142, 0.14), rot=(-30, 0, 0)), SOOT, "body")
    S.add("hump", ell((0, -0.03, 0.61), (0.15, 0.12, 0.1), rot=(-34, 0, 0)), SOOT, "body")
    S.add("neck", tube([(0, -0.09, 0.62), (0, -0.165, 0.7), (-0.004, -0.22, 0.75)], [0.142, 0.126, 0.112], seg=20), SKIN, "head")
    S.add("tail", tube(TAIL, TAILR, seg=20), SOOT, "tail")
    for s, side in ((1, "R"), (-1, "L")):
        m = np.array([s, 1, 1.0]); H, M, N, A = legs_at(s)
        S.add(f"thigh{side}", ell((H + N) / 2 + (0, 0.012, 0.022), (0.103, 0.128, 0.142), rot=(-30, 0, 0)), SOOT, f"leg{side}")
        S.add(f"shin{side}", tube([N + (0, 0.02, 0.012), (N + A) / 2 + (0.0, 0.006, 0), A, A - (0, 0.004, 0.022)], [0.078, 0.069, 0.064, 0.066], seg=18), SOOT, f"leg{side}")
        foot = A * (1, 1, 0) + (0.004 * s, -0.062, 0)
        S.add(f"foot{side}", ell(foot + (0, 0, 0.034), (0.074, 0.108, 0.036), rot=(0, 0, 8 * s)), SKIN, f"leg{side}")
        for i, x in enumerate((-0.058, -0.02, 0.02, 0.058)):
            q = math.radians((x * 260 + 8) * s); d = np.array([math.sin(q), -math.cos(q), 0])
            b = foot + np.array([x * s, -0.068 + 6.5 * x * x, 0.027])
            S.add(f"toe{side}{i}", ell(b, (0.0225, 0.043, 0.0265), rot=(0, 0, math.degrees(q))), SKIN, f"leg{side}")
            S.add(f"toeclaw{side}{i}", claw(b + d * 0.03 + (0, 0, 0.002), d + (0, 0, -0.04), 0.052, 0.0172, hook=0.24), CLAW, f"leg{side}", fuse=False, surface="shell")


def add_arms(S, arms):
    for s, side in ((1, "R"), (-1, "L")):
        m = np.array([s, 1, 1.0]); E, W, Q, d = (np.array(p, float) for p in arms[s]); d = unit(*d)
        S.add(f"shoulder{side}", ell(SHOULDER * m, (0.086, 0.092, 0.098), rot=(-12, 14 * s, 0)), SOOT, f"arm{side}")
        S.add(f"arm{side}", tube([SHOULDER * m, (SHOULDER + E) / 2 * m, E * m, (E * 0.55 + W * 0.45) * m, W * m], [0.08, 0.072, 0.066, 0.069, 0.05], seg=18), SOOT, f"arm{side}")
        S.add(f"hand{side}", ell(Q * m, (0.05, 0.047, 0.05)), SKIN, f"arm{side}")
        x = unit(*np.cross(d, (0, -1, 0.35))); x = x if x[0] > 0 else -x; n = np.cross(d, x); n = n if n[1] < 0 else -n
        for i, (a, r) in enumerate(((-0.036, 0.0155), (-0.013, 0.0175), (0.011, 0.0175), (0.034, 0.0155))):
            b = Q + x * a + d * (0.03 - 8 * a * a) + n * 0.014
            e = unit(*(d + x * a * 6 + n * 0.12))
            S.add(f"finger{side}{i}", tube([(b - e * 0.012) * m, (b + e * 0.03) * m], [r * 1.12, r], seg=12), SKIN, f"arm{side}")
            S.add(f"claw{side}{i}", claw((b + e * 0.043) * m, e * m, 0.05, r * 0.86, up=n * m, hook=0.34), CLAW, f"arm{side}", fuse=False, surface="shell")
        b = Q - x * 0.045 + n * 0.0 - d * 0.004; e = unit(*(d * 0.7 - x * 0.75 + n * 0.5))                 # the thumb
        S.add(f"thumb{side}", tube([(b - e * 0.01) * m, (b + e * 0.024) * m], [0.0175, 0.0155], seg=12), SKIN, f"arm{side}")
        S.add(f"thumbclaw{side}", claw((b + e * 0.034) * m, e * m, 0.042, 0.0135, up=n * m, hook=0.34), CLAW, f"arm{side}", fuse=False, surface="shell")


# ---- the head: long, blunt, low, its brow heavy --------------------------------------------------------------------------------
MOUTH = [(0, -0.27), (22, -0.3), (44, -0.36), (62, -0.3), (80, -0.12), (97, 0.0), (112, -0.03), (124, -0.16)]       # degrees from the front, height


def head_frame(S):
    return F_.Frame(S, (-0.004, -0.262, 0.762), 0.1, yaw=-17, pitch=-2)


def add_head(S, F):
    F.add("head", ell((0, 0.05, 0.08), (1.12, 1.08, 0.78)), SKIN)
    F.add("snout", ell((0, -0.92, 0.02), (0.88, 1.02, 0.6)), SKIN)
    F.add("nose", ell((0, -1.52, 0.0), (0.66, 0.42, 0.46)), SKIN)
    F.add("jaw", ell((0, -0.72, -0.46), (0.92, 1.22, 0.38)), SKIN)
    F.add("chin", ell((0, -1.42, -0.44), (0.62, 0.46, 0.3)), SKIN)
    F.add("jowl", ell((0.58, -0.08, -0.4), (0.52, 0.62, 0.46)), SKIN, both=True)
    F.add("brow", tube([(0.36, -1.12, 0.38), (0.64, -0.84, 0.52), (0.93, -0.42, 0.55), (1.02, 0.04, 0.4)], [0.12, 0.2, 0.22, 0.12]), SKIN, both=True)
    F.add("socket", ell((0.74, -0.52, 0.26), (0.36, 0.44, 0.32)), SKIN, both=True)
    line = lambda P: np.interp(np.degrees(np.arctan2(np.abs(P[:, 0]), -(P[:, 1] + 0.75))), [m[0] for m in MOUTH], [m[1] for m in MOUTH])
    def lower(P):
        q = F.back(P)
        return inside((q[:, 2] - line(q)) * F.g, 0.0035) * inside(q[:, 1] - 0.42, 0.12)
    S.paint(lower, TAUPE, on=["head", "snout", "nose", "jaw", "chin", "jowl", "neck"])
    # the throat
    S.paint(lambda P: inside(np.abs(np.degrees(np.arctan2(P[:, 0], -(P[:, 1] + 0.13 + 0.55 * (P[:, 2] - 0.66))))) - 66, 9) * inside(P[:, 2] - 0.73, 0.02), TAUPE, on=["neck", "chest", "jaw", "jowl"])
    S.paint(lambda P: 0.7 * inside(P[:, 1] + 0.2 - 0.6 * (0.72 - P[:, 2]), 0.03) * inside(P[:, 2] - 0.695, 0.015) * inside(np.abs(P[:, 0]) - 0.1, 0.03), TAUPE2, on=["neck", "chest"])


def on_head(tree, F, places, w, lift=0.0015, y0=-0.75, thick=0.007, per=4, far=3.2):
    """A line on the head seen from its own middle at y0: places are (degrees from the front toward the right, height)."""
    p = spline([(a / 100, z, 0) for a, z in places], per=per); a = np.radians(p[:, 0] * 100)
    C = F.at(np.stack([np.zeros(len(p)), np.full(len(p), y0), p[:, 1]], 1)); D = np.stack([np.sin(a), -np.cos(a), np.zeros(len(p))], 1) @ F.M.T
    H = np.interp(np.linspace(0, 1, len(p)), np.linspace(0, 1, len(w)), w) * F.g
    return F_.strip(tree, C, D, np.maximum(H, 0.0008), thick=thick, lift=lift, far=far * F.g, across=3)


def add_face(S, F, tree, smith):
    M = [(-a, z) for a, z in MOUTH[::-1]] + MOUTH[1:]
    if smith is None:
        S.add("mouth", on_head(tree, F, M, [0.02, 0.05, 0.055, 0.055, 0.055, 0.05, 0.02], per=6), INK, "head", fuse=False)
        # small teeth of shadow below the lip, and the plates of the jowl
        S.add("lips", joined([on_head(tree, F, [(s * a, z + 0.02), (s * a * 1.02, z - 0.16)], [0.035, 0.002]) for s in (1, -1) for a, z in ((14, -0.29), (30, -0.325), (46, -0.36), (70, -0.24))]), INK, "head", fuse=False)
    else:
        smith.mouth(S, F, tree, M)
    G = [on_head(tree, F, [(s * a, z) for a, z in L], [0.008, 0.022, 0.018, 0.004]) for s in (1, -1) for L in
         ([(86, -0.2), (92, -0.38), (88, -0.56)], [(104, -0.2), (110, -0.36), (106, -0.58)], [(74, -0.42), (92, -0.38), (110, -0.36)], [(100, 0.18), (106, 0.02)], [(34, -0.06), (46, 0.02), (54, -0.1)], [(60, 0.02), (72, -0.02), (84, 0.06)])]
    S.add("lines", joined(G), "#221E1C", "head", fuse=False)
    S.add("nostril", joined([on_head(tree, F, [(s * 13, 0.09), (s * 16, 0.17), (s * 19.5, 0.2)], [0.03, 0.05, 0.025], y0=-1.0, thick=0.003, lift=0.0008) for s in (1, -1)]), INK, "head", fuse=False)


# ---- bricks, ridge and cracks --------------------------------------------------------------------------------------------------
def axes_of(arms):
    ax = dict(neck=Axis([(0, -0.09, 0.62), (0, -0.165, 0.7), (0, -0.215, 0.745)], (0, 1, 0.6), n=21), trunk=Axis(TRUNK, (0, 1.0, 0.5)), tail=Axis(TAIL, TAILB))
    for s, side in ((1, "R"), (-1, "L")):
        m = np.array([s, 1, 1.0]); E, W = np.array(arms[s][0]), np.array(arms[s][1]); H, M_, N, A = legs_at(s)
        ax["arm" + side] = Axis([(SHOULDER + (-0.075, 0.0, 0.0)) * m, (SHOULDER + (0.0, 0.0, 0.004)) * m, (SHOULDER * 0.45 + E * 0.55) * m, E * m], [(0.1 * s, 0.1, 1), (0.8 * s, 0.1, 0.7), (s, 0.1, 0.2), (s, 0.1, 0.15)], n=41); ax["fore" + side] = Axis([E * m, W * m], (0.9 * s, -0.1, 0.55), n=21)
        ax["thigh" + side] = Axis([H + (0, 0.0, 0.07), H, N + (N - H) * 0.25], (0.85 * s, -0.5, 0.2), n=31); ax["shin" + side] = Axis([N, A], (0.55 * s, -0.8, 0.1), n=21)
    return ax


# how the bricks lie: courses along the axis, how far round, how many to a course
BACK = [0.08, 0.22, 0.36, 0.5, 0.64, 0.78, 0.92]
TAILC = [0.1, 0.19, 0.28, 0.37, 0.455, 0.54, 0.62, 0.7, 0.775, 0.845, 0.91, 0.965]
UPPER, FORE, THIGH, SHIN = [0.06, 0.29, 0.52, 0.75, 0.96], [0.14, 0.48, 0.84], [0.06, 0.29, 0.52, 0.75, 0.97], [0.16, 0.5, 0.82]
flank = lambda s: lambda t: (17, np.interp(t, [0.1, 0.4, 0.7, 0.93], [104, 104, 98, 88])) if s > 0 else (-np.interp(t, [0.1, 0.4, 0.7, 0.93], [104, 104, 98, 88]), -17)
tailside = lambda s: (lambda t: (17, 104)) if s > 0 else (lambda t: (-104, -17))
upper, fore, thigh, shin = (lambda t: (-84, 84)), (lambda t: (-92, 92)), (lambda t: (-80, 80)), (lambda t: (-78, 78))


def two(S, name, L, bone):
    """The bricks of a place in its two tones, a piece each."""
    S.add(f"hide{name}0", joined(L[::2]), BRICK, bone, fuse=False); S.add(f"hide{name}1", joined(L[1::2]), BRICK2, bone, fuse=False)


def add_hide(S, T, ax, smith):
    two(S, "back", bricks(T["trunk"], ax["trunk"], BACK, flank(1), 2, 0.014, 0.018, 5, 12) + bricks(T["trunk"], ax["trunk"], BACK, flank(-1), 2, 0.014, 0.018, 5, 13), "body")
    two(S, "tail", bricks(T["tail"], ax["tail"], TAILC, tailside(1), 1, 0.012, 0.012, 8, 22) + bricks(T["tail"], ax["tail"], TAILC, tailside(-1), 1, 0.012, 0.012, 8, 23), "tail")
    S.add("hideridgetail", joined([brick(T["tail"], ax["tail"], a + 0.006, b - 0.006, -15, 15, np.interp(a, [0.1, 0.9], [0.032, 0.015]), bevel=0.36) for a, b in zip(TAILC, TAILC[1:])]), RIDGE, "tail", fuse=False)
    # the crown and the back of the head
    H = [0.0, 0.13, 0.26, 0.39, 0.51, 0.62]
    two(S, "head", bricks(T["crown"], ax["head"], H, lambda t: np.interp(t, [0, 0.45, 0.6], [78, 72, 30]) * np.array((-1, 1)), 5, 0.008, 0.022, 4, 24)[: 11 if smith else None], "head")
    if smith is None:
        r = [0.1, 0.225, 0.35, 0.475, 0.6, 0.72, 0.83, 0.93]              # the ridge of blocks down the spine
        S.add("hideridge", joined([brick(T["trunk"], ax["trunk"], a + 0.008, b - 0.008, -15, 15, 0.04 - 0.016 * (i > 4), bevel=0.36) for i, (a, b) in enumerate(zip(r, r[1:]))]), RIDGE, "body", fuse=False)
        for s, d in ((1, "R"), (-1, "L")):
            two(S, "arm" + d, bricks(T["arm" + d], ax["arm" + d], UPPER, upper, 3, 0.013, 0.05, 9, 31 + s), f"arm{d}")
            two(S, "fore" + d, bricks(T["arm" + d], ax["fore" + d], FORE, fore, 3, 0.012, 0.06, 11, 33 + s), f"arm{d}")
            two(S, "thigh" + d, bricks(T["leg" + d], ax["thigh" + d], THIGH, thigh, 3, 0.013, 0.05, 8, 41 + s), f"leg{d}")
            two(S, "shin" + d, bricks(T["leg" + d], ax["shin" + d], SHIN, shin, 2, 0.011, 0.07, 11, 43 + s), f"leg{d}")


def add_fire(S, T, ax, smith):
    f = Fire(); t, a = T["trunk"], ax["trunk"]
    f.seam(t, a, BACK, flank(1), 2, (0, 1), (1, -1, 1, -1), 0.0095); f.seam(t, a, BACK, flank(1), 2, (3, 1), (1, -1), 0.0105)
    f.seam(t, a, BACK, flank(-1), 2, (1, 1), (-1, 1, -1, 1), 0.0095); f.seam(t, a, BACK, flank(-1), 2, (0, 1), (1, -1), 0.0095)
    # the sides of the neck, where the hide is bare: a star of cracks
    n = ax["neck"]
    for s in (1, -1):
        for P, w in (([(0.52, 78), (0.68, 66), (0.76, 74), (0.95, 60)], 0.0105), ([(0.55, 78), (0.5, 98), (0.6, 108), (0.52, 124)], 0.0105), ([(0.53, 78), (0.36, 72), (0.3, 84), (0.16, 80)], 0.0095), ([(0.55, 80), (0.72, 92), (0.8, 90)], 0.0085)):
            f.line(t, n, [(x, y * s) for x, y in P], w, "head", lift=0.004, taper=(1, 0), fine=3)
    if smith is None:
        for s, d in ((1, "R"), (-1, "L")):
            f.seam(T["arm" + d], ax["arm" + d], UPPER, upper, 3, (1, 1 + (s < 0)), (s,), 0.0085, f"arm{d}", lift=0.008); f.seam(T["arm" + d], ax["fore" + d], FORE, fore, 3, (0, 1 + (s > 0)), (-s,), 0.0082, f"arm{d}", lift=0.008)
            f.seam(T["leg" + d], ax["thigh" + d], THIGH, thigh, 3, (1, 1 + (s < 0)), (s, -s), 0.009, f"leg{d}", lift=0.008)
    q, b = T["tail"], ax["tail"]
    mid = lambda s: s * 60.5
    for s, i, w in ((1, 1, 0.0105), (-1, 1, 0.0105), (1, 4, 0.0095), (-1, 5, 0.0095), (1, 7, 0.0075), (-1, 8, 0.0075)):
        t0, t1 = TAILC[i], TAILC[i + 1]; f.line(q, b, [(t0, 100 * s), (t0 + 0.003, 74 * s), (t0, 48 * s), (t0, 18 * s), ((t0 + t1) / 2, 17 * s)], w, "tail", lift=0.0085, fine=3)
        f.line(q, b, [(t0, 62 * s), (t0 + (t1 - t0) * 0.5, 58 * s), (t1, 61 * s), (t1, 40 * s)], w * 0.85, "tail", lift=0.0085, taper=(1, 0), fine=3)
    f.lay(S)


# ---- the apron ---------------------------------------------------------------------------------------------------------------------
def drape(tree, half, top, hem, nu=27, nv=30, off=0.016, slack=0.12, swag=0.015):
    """The apron's cloth as a grid of points: it lies on the breast, hangs from where the body falls away, gathers in swags
    over the breast and in upright folds toward its hem. half(v), top(u), hem(u): its half width and its two edges."""
    U, V = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv), indexing="ij")
    X = (2 * U - 1) * half(V); Z = top(U) + (hem(U) - top(U)) * V
    Y = np.zeros_like(X)
    for i in range(nu):
        for j in range(nv):
            q = tree.ray_cast(Vector((X[i, j], -0.6, Z[i, j])), Vector((0, 1, 0)))[0]
            y = q[1] if q is not None and q[1] < -0.02 else (-0.115 if j < 6 else -0.02)
            Y[i, j] = y if j == 0 else min(y, Y[i, j - 1] + slack * (Z[i, j - 1] - Z[i, j]) + (0.004 if j < 3 else 0))
    for _ in range(3):
        Y[:, 1:-1] = np.minimum(Y[:, 1:-1], (Y[:, :-2] + 2 * Y[:, 1:-1] + Y[:, 2:]) / 4)
        Y[1:-1] = np.minimum(Y[1:-1], (Y[:-2] + 2 * Y[1:-1] + Y[2:]) / 4 + 0.001)
    q = (Z - top(U)) + 1.5 * X ** 2                                                      # below the neck, in curves that hang
    Y -= off + swag * np.sin(q * 62) * np.exp(-((V - 0.24) / 0.26) ** 2) + 0.016 * np.sin((2 * U - 1) * 8.2 + 0.7 + 1.2 * V) * smoothstep(0.4, 1.0, V)
    return np.stack([X, Y, Z], -1)


def add_apron(S, tree, ax, bib=False):
    """bib: cut straight across the breast, hung from two straps and belted (the smith's own, fierander.py)."""
    hem = lambda u: np.interp(u, [0, 0.09, 0.17, 0.26, 0.36, 0.5, 0.6, 0.7, 0.78, 0.88, 1], [0.255, 0.19, 0.215, 0.16, 0.185, 0.1, 0.155, 0.125, 0.18, 0.15, 0.245])
    # its upper corners are drawn up to the fold round the neck, its breast hangs deep between them
    if bib:
        G = drape(tree, lambda v: np.interp(v, [0, 0.15, 0.42, 0.6, 1], [0.118, 0.13, 0.13, 0.126, 0.15]), lambda u: 0.578 + 0.014 * np.abs(2 * u - 1), hem, swag=0.007)
    else:
        G = drape(tree, lambda v: np.interp(v, [0, 0.1, 0.22, 0.45, 0.75, 1], [0.128, 0.138, 0.152, 0.15, 0.138, 0.146]), lambda u: 0.585 + 0.125 * np.abs(2 * u - 1) ** 2.2, hem)
    S.add("apron", outward(sheet(lambda u, v: G, 27, 30, 0.013)), LEATHER, "body", fuse=False, surface="leather")
    # shadows in its folds: long tapers on the cloth, and its hem darker
    def fold(P, w, colour, name):
        q = [G[int(round(u * 26)), int(round(v * 29))] + (0, -0.0072, 0) for u, v in P]
        S.add(name, lick(q, [0.002] + [w] * (len(q) - 2) + [0.002], (0, 1, 0), 0.4), colour, "body", fuse=False, surface="leather")
    fold([(0.08, 0.13), (0.24, 0.27), (0.46, 0.345), (0.7, 0.35), (0.93, 0.28)], 0.0065, LEATHER2, "fold0"); fold([(0.07, 0.31), (0.24, 0.45), (0.44, 0.52), (0.64, 0.53)], 0.0055, LEATHER2, "fold1")
    fold([(0.3, 0.6), (0.34, 0.75), (0.33, 0.94)], 0.008, LEATHER2, "fold2"); fold([(0.68, 0.56), (0.66, 0.72), (0.7, 0.92)], 0.008, LEATHER2, "fold3"); fold([(0.5, 0.64), (0.52, 0.78), (0.5, 0.9)], 0.0065, LEATHER3, "fold4")
    if bib:
        # two straps over the shoulders, a buckle to each, and the belt
        for s, i in ((1, -3), (-1, 2)):
            t, w = np.array([0.76, 0.86, 0.9, 0.84, 0.72, 0.62]), np.array([146, 112, 78, 52, 38, 34.0]) * s
            C, D = ax["trunk"].at(np.interp(np.linspace(0, 5, 21), range(6), t), np.interp(np.linspace(0, 5, 21), range(6), w))
            V = F_.strip(tree, C, D, np.full(21, 0.0165), thick=0.011, lift=0.014, across=3, out=True)
            e = V[0][:3].mean(0); g = G[i, 1] + (0, -0.006, -0.012)
            S.add(f"strap{s}", V, LEATHER3, "body", fuse=False, surface="leather")
            q = np.linspace(g, e, 4); q[1:3, 1] -= 0.008
            S.add(f"strapend{s}", lick([g - (e - g) * 0.12] + list(q[:]), [0.013, 0.0165, 0.0165, 0.0165, 0.0165], (0, -1, 0.3), 0.36), LEATHER3, "body", fuse=False, surface="leather")
            S.add(f"buckle{s}", lathe(g + (0, -0.004, 0), (0, -1, 0.25), [(0, 0), (0.0125, 0), (0.012, 0.007), (0.006, 0.011), (0, 0.0115)], seg=12), "#8A7A66", "body", fuse=False, surface="metal")
        j = int(np.argmin(np.abs(G[13, :, 2] - 0.385))); q = [(G[i, j, 0], G[max(i - 3, 0):i + 4, j, 1].min() - 0.004, 0.385 - 0.006 * math.sin(math.pi * i / 26)) for i in (0, 4, 9, 13, 17, 22, 26)]
        S.add("belt", lick(q, [0.0125] * len(q), (0, -1, 0), 0.5), LEATHER2, "body", fuse=False, surface="leather")
        return
    # the fold round the neck it hangs from
    N = Axis([(0, -0.06, 0.56), (0, -0.125, 0.66), (0, -0.18, 0.72)], (0, 1, 0.7), n=21)
    a = np.linspace(-180, 180, 24, endpoint=False)
    P, D = N.on(tree, np.interp(np.abs(a), [0, 60, 110, 180], [0.86, 0.72, 0.42, 0.2]), a, lift=0.012)
    P = P[np.abs(a) < 95]                                   # from one corner of the apron over the back to the other
    S.add("collar", tube([G[0, 0] + (0.004, -0.002, -0.012)] + list(P[:]) + [G[-1, 0] + (-0.004, -0.002, -0.012)], [0.012] + [0.019] * len(P) + [0.012], seg=10, per=2), LEATHER2, "body", fuse=False, surface="leather")
    P2 = P + (0, -0.012, 0.018)
    S.add("collar2", tube([G[1, 0] + (0, -0.004, -0.004)] + list(P2) + [G[-2, 0] + (0, -0.004, -0.004)], [0.009] + [0.0135] * len(P2) + [0.009], seg=8, per=2), LEATHER, "body", fuse=False, surface="leather")


# ---- the coal ------------------------------------------------------------------------------------------------------------------------
def coal(S, c, r, d, seed=5):
    """The coal on the tail's end: a rough lump of lumps, fire where the tail holds it and in the seams that run up from
    there."""
    rs = np.random.RandomState(seed); c = np.array(c, float); d = unit(*d); e1 = unit(*np.cross(d, (0.3, -1, 0))); e2 = np.cross(d, e1)
    def rock(p, q, n=16):
        return hull(np.array(p) + spread(n, rs.uniform(0, 3)) * q * rs.uniform(0.84, 1.08, n)[:, None], merge=16)
    at = lambda h, a, k: c + (d * h + (e1 * math.cos(math.radians(a)) + e2 * math.sin(math.radians(a))) * k) * r
    L = [rock(at(0.22, 0, 0.0), r * 0.84, 22)] + [rock(at(h, a, k), r * q) for h, a, k, q in ((0.0, 20, 0.42, 0.6), (-0.02, 95, 0.42, 0.62), (0.02, 170, 0.42, 0.6), (0.0, 245, 0.42, 0.61), (0.05, 310, 0.42, 0.58), (0.6, 60, 0.32, 0.55), (0.62, 200, 0.34, 0.52), (0.84, 320, 0.16, 0.42))]
    S.add("coal0", joined(L[::2]), COAL, "tail", fuse=False, surface="shell"); S.add("coal1", joined(L[1::2]), COAL2, "tail", fuse=False, surface="shell")
    tree = BVHTree.FromPolygons(*joined_lists(L))
    f = Fire(); ax = Axis([c - d * r * 0.9, c, c + d * r * 1.2], e1, n=21)
    for a0, up in ((8, 0.62), (58, 0.5), (132, 0.66), (208, 0.52), (277, 0.6), (338, 0.44)):
        f.line(tree, ax, [(0.05, a0), (0.2, a0 + 12), (0.32, a0 - 6), (up, a0 + 10)], 0.0125, "tail", lift=0.001, taper=(1.5, 0), fine=3, out=False)
    for a0, h in ((35, 0.9), (150, 0.55), (190, 1.0), (262, 0.72)):
        f.line(tree, ax, [(h, a0), (h + 0.05, a0 + 10), (h + 0.1, a0 + 6)], 0.009, "tail", lift=0.001, taper=(0, 0), fine=3, out=False)
    for k, colour, n in ((0, sm.EMBER, "coalfire"), (1, sm.GOLD, "coalheart")):
        S.add(n, joined((f.rim if k == 0 else f.heart)["tail"]), colour, "tail", fuse=False, glow=sm.CHIP_GLOW)
    S.add("coalbed", lathe(c - d * r * 0.9, d, [(0, 0), (r * 0.36, 0.0), (r * 0.62, r * 0.3), (r * 0.5, r * 0.6), (0, r * 0.6)], seg=10), sm.EMBER, "tail", fuse=False, glow=sm.CHIP_GLOW)


def joined_lists(L):
    V, F = joined(L)
    return np.asarray(V, float).tolist(), [list(f) for f in F]


# the eye under its brow: its top cut on a slope down to the snout
LID = F_.smooth([(-1.0, -0.34), (-0.5, 0.06), (0.1, 0.42), (0.95, 0.72, 1), (0.98, -0.05), (0.6, -0.7), (0.0, -0.95), (-0.62, -0.82)])


def hearth(src, out, K=1.0, smith=None):
    """The salamander of the hearth at K times Furnander's size; smith (fierander.py) lays its iron over it."""
    k = Kit(src, coat="scales"); S = Scaled(k, K); arms = getattr(smith, "ARMS", ARMS)
    add_body(S); add_arms(S, arms)
    F = head_frame(S); add_head(S, F)
    # the underside of trunk and tail a warmer brown
    S.paint(lambda P: inside(P[:, 1] - 0.02 + 0.7 * (P[:, 2] - 0.4), 0.02) * inside(P[:, 2] - 0.6, 0.03), "#40352F", on=["belly", "chest", "pelvis"])
    # and that of the tail ringed in pale folds
    A = Axis(TAIL, TAILB)
    def under(P):
        i = np.array([int(np.argmin(((A.P - p) ** 2).sum(1))) for p in P]); d = P - A.P[i]
        return inside((d * A.B[i]).sum(1) + 0.52 * np.linalg.norm(d, axis=1), 0.006) * np.where((i * 2 % 9 == 0) | (i * 2 % 9 == 1), 0.35, 1.0)
    S.paint(under, "#5A483C", on=["tail"])
    T = dict(trunk=S.skin(("pelvis", "belly", "chest", "hump", "neck")), tail=S.skin(("tail",)), crown=S.skin(("head", "snout", "brow", "neck", "hump")), head=S.skin(("head", "snout", "nose", "jaw", "chin", "jowl", "brow", "socket")),
             armR=S.skin(("shoulderR", "armR")), armL=S.skin(("shoulderL", "armL")), legR=S.skin(("thighR", "shinR")), legL=S.skin(("thighL", "shinL")))
    ax = axes_of(arms); ax["head"] = Axis([F.at((0, 0.95, -0.05)), F.at((0, 0.2, 0.0)), F.at((0, -1.3, 0.0))], F.way((0, 0, 1)))
    add_face(S, F, T["head"], smith)
    add_hide(S, T, ax, smith); add_fire(S, T, ax, smith)
    if smith is None:
        add_apron(S, T["trunk"], ax)
        coal(S, (0.315, 0.275, 0.52), 0.088, unit(-0.15, -0.12, 1))
    else:
        smith.iron(S, F, T, ax)
    F_.follow(k, lambda: k.build(voxel=VOXEL * K, smooth=4, band=0.007 * K, wband=min(0.026 * K, 0.028)), ("hide", "crack"))
    E = getattr(smith, "EYE", dict(at=(0.8, -0.72, 0.24), n=(0.7, -0.72, 0.02), half=(0.29, 0.23), iris=("#8A5426", "#D08C3E", "#140E0A", (0.2, 0.62)), lid="#443C34", rim=INK))
    up = F.way((0, 0, 1)); places = []
    for s in (1, -1):
        m = np.array([s, 1, 1.0]); n = F.way(np.array(E["n"]) * m)
        places.append((steady(k, F.at(np.array(E["at"]) * m) * K, n, up, reach=min(0.0026 * K, 0.003)), n))
    look = F_.iris(*E["iris"], glint=(-0.3, 0.1, 0.19))
    k.eye_states(lambda state: lay_eyes(k, state, places, (E["half"][0] * F.g * K, E["half"][1] * F.g * K), LID, look, E["lid"], E["rim"] if state in ("Open", "Fierce") else E.get("line", "#A08C78"), up=up, rimwide=1.22, line=0.17, lift=0.001))
    k.export(out)


if __name__ == "__main__":
    hearth(*args())
