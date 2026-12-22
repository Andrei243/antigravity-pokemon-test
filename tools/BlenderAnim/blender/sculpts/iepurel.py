# Iepurel, the leveret (Carpathia No. 10037), sculpted from nothing on the skeleton and clips of the game's own export of
# it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/iepurel.py -- <the export's Iepurel.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10037-Iepurel.jpg) and its brief (CP-dex-1b-plateau-more.md, 37): a
# young brown field hare sitting on its long hind feet, ready to spring: the back a high arch, great folded haunches, the
# near hind foot under it and the far one already ahead, straight fine forelegs; a head held up and turned a little, big
# dark eyes in sandy almonds, sandy lips under a brown nose, tufts at cheek and nape; ears as long as the head and the
# neck together, black at their ends, one standing and one flopped over; a shaggy sandy breast, a pale belly, a tail
# turned up, brown before and sandy behind.
#
# The hares' frame is here; iepuroi.py, calusel.py and calusar.py take it through sibling("iepurel"): Turn (a body drawn
# facing front, then turned aside), ear (a cupped blade along any line, lined, dark at its end, that can flop) with what
# lies on it, leg and foot (the long hare's foot with its toes), head (skull, cheeks, lips, nose), mouth, almond and eyes.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, tri, unit, spline, frames, polygon, outward, sibling, args

lu = sibling("lupling")
Fur, Frame, loft, lick, mix, tint, build = lu.Fur, lu.Frame, lu.loft, lu.lick, lu.mix, lu.mu.tint, lu.build

COAT, SHADE, LIGHT = "#B5814F", "#8E603A", "#C99A66"
SAND, SANDD, LINING, LININGD = "#E6CA98", "#C9A877", "#C78F76", "#9C6650"
TIP, NOSE, INK, LINE = "#26221E", "#5E4234", "#1E1510", "#6A4630"
IRIS, PUPIL = "#4A5160", "#0E0F12"


# ==== the frame of the four hares ============================================================================================
class Turn:
    """A body drawn facing front and level, turned aside by yaw degrees (toward -X below nought) about the model's middle."""

    def __init__(self, yaw, o=(0, 0, 0)):
        a = math.radians(yaw)
        self.M = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]]); self.o = np.array(o, float)

    @classmethod
    def on(cls, o, f, up):
        """The same for a part drawn at nought facing front: set at o, facing f, its upper side toward up."""
        t = cls(0, o); f = unit(*f); up = np.array(up, float); up = unit(*(up - f * (up @ f))); t.M = np.stack([np.cross(f, up) * -1 if np.linalg.det(np.stack([np.cross(f, up), -f, up], 1)) < 0 else np.cross(f, up), -f, up], 1)
        return t

    def __call__(self, *p):
        return np.array(p, float) @ self.M.T + self.o

    def pts(self, P):
        return [self(*p) for p in P]

    def way(self, *d):
        return unit(*(np.array(d, float) @ self.M.T))

    def put(self, shape):
        return np.asarray(shape[0], float) @ self.M.T + self.o, shape[1]

    def back(self, P):
        return (P - self.o) @ self.M


EARW = ((0, 0.42), (0.1, 0.56), (0.28, 0.86), (0.48, 1.0), (0.66, 0.97), (0.82, 0.8), (0.92, 0.57), (0.97, 0.36), (1.0, 0.12))


def ear(k, name, pts, width, face, bone, tones, tip=0.8, line=0.62, cup=0.3, thick=0.16, prof=EARW, ragged=0.03, down=0.0, nu=44, nv=23, lined=(0.1, 0.86)):
    """
    A hare's ear along pts: a cupped blade width wide at its widest, its hollow toward face at its root and carried round
    whatever way the line bends, so that a flopped one shows its back. tones: coat, lining, the lining's shade, its dark
    end. tip: how far up it the dark begins; down: how much further the dark runs down its edges. Gives at(u, v, lift),
    the places on its hollow, for what is laid there.
    """
    P = spline(pts, n=nu); T, A, B = frames(P); f = np.array(face, float)
    f0 = unit(*(f - T[0] * (f @ T[0]))); a = math.atan2(f0 @ A[0], f0 @ B[0])                     # the frame's own turn, so that its face starts at f0
    N = np.array([B[i] * math.cos(a) + A[i] * math.sin(a) for i in range(nu)]); S = np.cross(T, N)
    U = np.linspace(0, 1, nu); W = np.interp(U, [p[0] for p in prof], [p[1] for p in prof]); W = np.convolve(np.pad(W, 1, mode="edge"), [0.25, 0.5, 0.25], "valid") * width / 2
    vv = np.sin(np.linspace(-1, 1, nv) * math.pi / 2)
    hollow = lambda v: cup * (np.abs(v) ** 2.2 * 1.25 - 0.45)
    front = P[:, None] + S[:, None] * (W[:, None] * vv[None])[..., None] + N[:, None] * (W[:, None] * hollow(vv)[None])[..., None]
    rear = front - N[:, None] * ((W[:, None] * 0.35 + width * 0.12) * thick * 2 * (1 - np.abs(vv[None]) ** 3) + width * 0.012)[..., None]
    coat, lining, shade, dark = (srgb(c) for c in tones)
    uu, v2 = np.meshgrid(U, vv, indexing="ij"); jag = ragged * tri(v2 * 2.6 + 0.2)
    end = smoothstep(-0.012, 0.012, uu - (tip - down * np.abs(v2) ** 2) - jag)[..., None]
    lin = (smoothstep(0.05, -0.05, np.abs(v2) - line * np.interp(uu, [0, lined[0], 0.3, lined[1] - 0.22, lined[1] - 0.1, lined[1] - 0.03, lined[1], 1], [0.2, 0.75, 1, 1, 0.8, 0.45, -0.2, -0.2])))[..., None]
    base = np.tile(coat, (nu, nv, 1)); c0 = base * (1 - end) + dark * end
    deep = smoothstep(0.1, 0.75, np.abs(v2 + 0.12))[..., None] * 0.55
    cf = c0 * (1 - lin) + (lining * (1 - deep) + shade * deep) * lin
    V = np.vstack([front.reshape(-1, 3), rear.reshape(-1, 3)]); C = np.vstack([cf.reshape(-1, 3), c0.reshape(-1, 3)]); o = nu * nv; i = lambda a, b: a * nv + b; F = []
    for a in range(nu - 1):
        for b in range(nv - 1):
            F += [[i(a, b), i(a + 1, b), i(a + 1, b + 1), i(a, b + 1)], [o + i(a, b), o + i(a, b + 1), o + i(a + 1, b + 1), o + i(a + 1, b)]]
        F += [[i(a, 0), o + i(a, 0), o + i(a + 1, 0), i(a + 1, 0)], [i(a, nv - 1), i(a + 1, nv - 1), o + i(a + 1, nv - 1), o + i(a, nv - 1)]]
    for b in range(nv - 1):
        F += [[i(0, b), i(0, b + 1), o + i(0, b + 1), o + i(0, b)], [i(nu - 1, b), o + i(nu - 1, b), o + i(nu - 1, b + 1), i(nu - 1, b + 1)]]
    tint(k, name, outward((V, F)), C, bone)
    def at(u, v, lift=0.0, behind=False):
        g = lambda X: np.array([np.interp(u, U, X[:, j]) for j in range(3)]); w = float(np.interp(u, U, W)); n = unit(*g(N))
        back = (w * 0.35 + width * 0.12) * thick * 2 * (1 - abs(v) ** 3) + width * 0.012
        return g(P) + unit(*g(S)) * w * v + n * (w * float(hollow(np.array(v))) + (lift if not behind else -back - lift))
    return at


def leg(k, name, rows, colour, bone, sq=2.0, T=None):
    """An arm or a leg as one form: rows of (x, y, z), half its width, how far ahead, how far behind; T turns it with the body."""
    V = loft([((x, y, z), w, a, b) for (x, y, z), w, a, b in rows], (0, 1, 0), sq=sq)
    k.add(name, T.put(V) if T else V, colour, bone)


def foot(k, tag, heel, toe, w, h, colour, line, bone, toes=3, pad=None, T=None, lift=0.0, rise=1.0, spread=1.0):
    """
    A hare's foot flat on the ground from heel to toe (x, y): a narrow heel, a long arched instep, round toes parted by
    creases (toelines draws them, once the skin can be asked). w its width over the toes, h its height at the instep; lift
    raises the heel off the ground.
    """
    t = T if T else Turn(0); a, b = np.array([*heel, 0.0]), np.array([*toe, 0.0]); L = np.linalg.norm(b - a); f = (b - a) / L; s = np.array([-f[1], f[0], 0]); up = np.array([0, 0, 1.0])
    at = lambda u, x, z: a + f * L * u + s * w * x + up * (z * h + lift * max(0.0, 1 - u / 0.6) ** 1.3)
    r = w * 0.3
    rows = [(at(0.07, 0, 0.42), w * 0.3, h * 0.4, h * 0.5 * rise), (at(0.3, 0, 0.46), w * 0.33, h * 0.46, h * 0.54 * rise), (at(0.58, 0, 0.47), w * 0.4, h * 0.47, h * 0.5), (at(0.8, 0, 0.42), w * 0.46, h * 0.42, h * 0.42)]
    k.add(f"foot{tag}", t.put(loft(rows, (0, 0, 1), side=tuple(s))), colour, bone)
    X = np.linspace(-0.34, 0.34, toes) * spread
    for i, x in enumerate(X):
        q = at(1.0, x, 0.42) - f * (r * 1.05 + abs(x) * w * 0.32 / spread)
        k.add(f"foottoe{tag}{i}", t.put(ell(q + up * h * 0.06, (r * 0.72 * 3 / toes ** 0.98, r * 1.5, h * 0.5), rot=(0, 0, math.degrees(math.atan2(f[0], -f[1])) * 1.0 - x * 16))), pad or colour, bone)
    for i in range(toes - 1):
        x = (X[i] + X[i + 1]) / 2; e = -r * 0.2 - abs(x) * w * 0.32
        k.__dict__.setdefault("toes", []).append((f"crease{tag}{i}", t(*(at(1.0, x, 0.4) + f * (e - r * 1.35))), t.way(*f), t.way(0, 0, 1), r, w, line, bone))


def toelines(k, tree):
    """The creases between the toes of every foot added so far, laid on the skin from over the instep down the front."""
    for name, c, f, up, r, w, line, bone in k.__dict__.pop("toes", []):
        P = []
        for back, a in ((1.5, 0), (0.6, 0), (0, 10), (0, 30), (0, 48), (0, 66), (0, 84)):
            d = unit(*(f * math.sin(math.radians(a)) + up * math.cos(math.radians(a)))); o = c - f * r * back; h = tree.ray_cast(Vector(o + d * r * 3), Vector(-d))
            if h[0] is not None and (np.array(h[0]) - o) @ d < r * 2:
                P.append(np.array(h[0]) + d * w * 0.008)
        k.add(name, tube(P, [w * 0.01] + [w * 0.024] * (len(P) - 2) + [w * 0.016], seg=6, per=3), line, bone, fuse=False)


def head(F, coat, pale, nose, long=1.0, jowl=1.0, chin=1.0):
    """A hare's head in its Frame's measures, the skull about 1 in radius: a high skull, full cheeks, a muzzle that narrows to
    two round lips and a chin, a nose of three corners."""
    F.add("skull", ell((0, 0.06, 0.06), (0.84, 0.94, 0.86)), coat)
    F.add("cheek", ell((0.42, -0.2, -0.34), (0.44 * jowl, 0.56, 0.48)), coat, both=True)
    m = 1.0 * long
    F.add("muzzle", loft([((0, -0.3, -0.12), 0.62, 0.5, 0.56), ((0, -0.68 * m, -0.24), 0.46, 0.36, 0.42), ((0, -0.96 * m, -0.34), 0.31, 0.22, 0.24)], (0, 0, 1)), coat)
    F.add("lip", ell((0.165, -0.98 * m, -0.52), (0.235, 0.25, 0.205)), pale, both=True)
    F.add("chin", ell((0, -0.84 * m, -0.7), (0.23 * chin, 0.25, 0.16)), pale)
    d = lambda V: V * np.stack([1 + 0.5 * V[:, 2], np.ones(len(V)), np.ones(len(V))], 1)
    F.add("nose", outward(ell((0, -1.17 * m, -0.29), (0.15, 0.1, 0.1), sub=3, deform=d)), nose, fuse=False, surface="skin")


def fist(k, tag, c, f, p, r, colour, line, bone, thumb=1, grip=0.0, creases=True):
    """
    A closed paw about c, r in radius: f the way the forearm runs into it, p the way its palm looks and its four fingers curl,
    thumb: on which side of them it lies (1: f x p). grip: how far the fingers stand off to close round a shaft, whose
    place and way are given back.
    """
    c, f = np.array(c, float), unit(*f); p = np.array(p, float); p = unit(*(p - f * (p @ f))); w = np.cross(f, p) * thumb
    at = lambda a, b, x: c + (f * a + p * b + w * x) * r
    k.add(f"palm{tag}", ell(c, (r * 0.72,) * 3, deform=lambda V: V @ np.stack([f * 1.0, p * 0.92, w * 1.12])), colour, bone)
    g = grip; X = (-0.6, -0.2, 0.2, 0.56); R = (0.25, 0.275, 0.275, 0.25)
    path = [(0.2, -0.42), (0.68, -0.26), (0.86 + g * 0.4, 0.2 + g * 0.3), (0.58 + g * 0.2, 0.62 + g * 0.6), (0.12, 0.6 + g * 0.6)]
    for i, x in enumerate(X):
        q = 1 - 0.1 * abs(i - 1.4) / 1.6
        k.add(f"finger{tag}{i}", tube([at(a * q, b * q, x) for a, b in path], [R[i] * r * 0.85, R[i] * r, R[i] * r, R[i] * r, R[i] * r * 0.8], seg=12, per=4), colour, bone)
    k.add(f"thumb{tag}", tube([at(-0.1, 0.1, 0.72), at(0.3, 0.52, 0.86), at(0.66 + g * 0.2, 0.84 + g * 0.6, 0.56), at(0.72 + g * 0.2, 0.95 + g * 0.6, 0.16)], [r * 0.28, r * 0.29, r * 0.26, r * 0.2], seg=12, per=4), colour, bone)
    if creases:
        o = np.array([0.24 + g * 0.2, 0.12 + g * 0.3])
        for i in range(3):
            P = []
            for a, b in path[0:]:
                e = np.array([a, b]); n = e - o; n = n / np.linalg.norm(n); e = e * 0.985 + n * 0.215; P.append(at(e[0], e[1], (X[i] + X[i + 1]) / 2))
            k.add(f"knuckle{tag}{i}", tube(P, [r * 0.012, r * 0.045, r * 0.05, r * 0.05, r * 0.03], seg=6, per=4), line, bone, fuse=False)
    return c + (f * (0.3 + g * 0.2) + p * (0.32 + g * 0.3)) * r, w * thumb


def strip(tree, F, top, low, look, n=33, m=9, lift=0.03, thick=0.03):
    """A thin patch laid on the face between two lines of places (x, z) seen from before the head, coloured by look(u, v)."""
    a, b = (spline([(x, 0, z) for x, z in L], n=n) for L in (top, low)); U, W = np.linspace(-1, 1, n), np.linspace(1, -1, m); G = np.zeros((n, m, 3)); fw = F.way((0, -1, 0))
    for i in range(n):
        for j in range(m):
            q = a[i] + (b[i] - a[i]) * j / (m - 1); G[i, j] = cast(tree, F, q[0], q[2])
    V = np.vstack([(G + fw * lift * F.g).reshape(-1, 3), (G - fw * thick * F.g).reshape(-1, 3)]); o = n * m; I = lambda i, j: i * m + j; Q = []
    for i in range(n - 1):
        Q += [f for j in range(m - 1) for f in ([I(i, j), I(i + 1, j), I(i + 1, j + 1), I(i, j + 1)], [o + I(i, j), o + I(i, j + 1), o + I(i + 1, j + 1), o + I(i + 1, j)])]
        Q += [[I(i, 0), o + I(i, 0), o + I(i + 1, 0), I(i + 1, 0)], [I(i, m - 1), I(i + 1, m - 1), o + I(i + 1, m - 1), o + I(i, m - 1)]]
    for j in range(m - 1):
        Q += [[I(0, j), I(0, j + 1), o + I(0, j + 1), o + I(0, j)], [I(n - 1, j), o + I(n - 1, j), o + I(n - 1, j + 1), I(n - 1, j + 1)]]
    uu, vv = np.meshgrid(U, W, indexing="ij"); C = look(uu.ravel(), vv.ravel())
    return outward((V, Q)), np.vstack([C, C])


def cast(tree, F, x, z, lift=0.0, d=(0, -1, 0), y=0.0):
    """The place on the skin seen from before the head at (x, z) in its own measures."""
    w = F.way(d); o = F.at((x, y, z)); h = tree.ray_cast(Vector(o + w * F.g * 4), Vector(-w))
    return (np.array(h[0]) if h[0] is not None else o + w * F.g) + w * lift


def mouth(F, tree, ink, r=0.028, split=0.13, line=((0.0, -0.53), (0.1, -0.64), (0.23, -0.67), (0.34, -0.6))):
    """The split lip under the nose and the mouth's two curves."""
    k = F.k
    k.add("split", tube([cast(tree, F, 0, z) for z in (-0.38, -0.46, -0.54)], [r * F.g] * 3, seg=6, per=3), ink, F.bone, fuse=False)
    line = spline([(x, 0, z) for x, z in line], n=15)[:, [0, 2]]
    for s in (1, -1):
        k.add(f"mouth{s}", tube([cast(tree, F, s * x, z) for x, z in line], [r * F.g] * (len(line) - 2) + [r * F.g * 0.85, r * F.g * 0.6], seg=6, per=1), ink, F.bone, fuse=False)


def dark_eye(iris=IRIS, pupil=PUPIL):
    """A wild thing's great dark eye: near black, slate low in it, a wide glint high toward the nose and a small one low."""
    I, D = srgb(iris), srgb(pupil)
    def look(u, v):
        e = np.hypot(u, v); c = np.tile(D, (len(u), 1))
        g = smoothstep(0.15, -0.55, v) * smoothstep(0.92, 0.78, e); c = c * (1 - g[:, None]) + I * g[:, None]
        c[np.hypot(u + 0.02, v + 0.02) < 0.4] = D
        c[np.hypot((u + 0.22) / 0.3, (v - 0.36) / 0.32) < 1] = (0.97, 0.97, 0.97)
        c[np.hypot((u - 0.36) / 0.14, (v + 0.4) / 0.14) < 1] = (0.8, 0.82, 0.86)
        return c
    return look


ROUND = [(math.cos(t) * (1.0 if math.cos(t) > 0 else 1.04), math.sin(t) * (1.0 if math.sin(t) > 0 else 0.96)) for t in np.linspace(0, 2 * math.pi, 28, endpoint=False)]
ALMOND = [(p[0], p[1]) for p in spline([(-1.45, -0.62, 0), (-1.0, 0.25, 0), (-0.45, 0.9, 0), (0.3, 1.0, 0), (0.95, 0.72, 0), (1.12, 0.0, 0), (0.85, -0.72, 0), (0.2, -1.05, 0), (-0.6, -1.0, 0)], per=4, closed=True)]


# ==== Iepurel ================================================================================================================
# Skeleton: body (0, 0.02, 0.2), head (0, -0.11, 0.29), ears (+-0.03, -0.11, 0.39), forelegs (+-0.055, -0.09, 0.2),
# hind legs (+-0.09, 0.1, 0.17), tail (0, 0.19, 0.22).
VOXEL, SMOOTH = 0.0052, 4
T = Turn(-20)
TAIL = [(0, 0.196, 0.212), (0, 0.238, 0.206), (0.0, 0.27, 0.232), (0.0, 0.274, 0.272), (0.0, 0.258, 0.305)]
TAILR = [0.022, 0.031, 0.034, 0.026, 0.01]


def add_body(k):
    add = lambda n, s, c, b, **kw: k.add(n, T.put(s), c, b, **kw)
    add("trunk", loft([((0, y, z), w, lo, hi) for y, z, w, lo, hi in (
        (-0.128, 0.252, 0.042, 0.05, 0.05), (-0.1, 0.25, 0.058, 0.078, 0.076), (-0.05, 0.25, 0.066, 0.096, 0.094), (0.01, 0.246, 0.069, 0.108, 0.106),
        (0.075, 0.238, 0.074, 0.112, 0.114), (0.135, 0.22, 0.077, 0.1, 0.112), (0.185, 0.2, 0.066, 0.078, 0.086), (0.212, 0.186, 0.042, 0.046, 0.05))], (0, 0, 1), sq=2.1, seg=28), COAT, "body")
    k.add("neck", loft([(T(0, -0.055, 0.29), 0.055, 0.062, 0.06), (T(0.0, -0.09, 0.33), 0.053, 0.056, 0.055), ((-0.014, -0.1, 0.375), 0.054, 0.052, 0.054)], (0, 1, 0)), COAT, "head")
    # forelegs, straight and fine, the elbow close under the breast
    for s, side, dy in ((1, "R", 0.0), (-1, "L", -0.026)):
        x = 0.048 * s
        leg(k, f"fore{side}", [((x * 0.8, -0.055, 0.25), 0.028, 0.042, 0.046), ((x, -0.05 + dy * 0.2, 0.2), 0.031, 0.037, 0.042), ((x * 1.04, -0.04 + dy * 0.4, 0.155), 0.026, 0.028, 0.034), ((x * 1.06, -0.062 + dy * 0.6, 0.105), 0.0205, 0.022, 0.023),
                               ((x * 1.08, -0.084 + dy * 0.9, 0.055), 0.0205, 0.021, 0.021), ((x * 1.08, -0.094 + dy, 0.03), 0.022, 0.022, 0.02)], COAT, f"leg{side}", T=T)
        foot(k, f"f{side}", (x * 1.08, -0.072 + dy), (x * 1.12, -0.156 + dy), 0.062, 0.043, COAT, LINE, f"leg{side}", toes=4, T=T)
    # hind legs folded: the haunch a great oval on the flank, the shank running back to the hock, the long foot flat
    for s, side, dy, dx in ((1, "R", 0.0, 0.0), (-1, "L", -0.062, 0.018)):
        X = lambda x: (x + dx) * s
        q = (18, 0, 0)
        add(f"haunch{side}", ell((X(0.066), 0.122 + dy * 0.45, 0.196), (0.046, 0.082, 0.092), rot=(24, 0, 6 * s)), COAT, f"hind{side}")
        leg(k, f"hind{side}", [((X(0.07), 0.07 + dy * 0.5, 0.165), 0.032, 0.036, 0.055), ((X(0.077), 0.085 + dy * 0.6, 0.128), 0.034, 0.036, 0.055), ((X(0.082), 0.124 + dy * 0.8, 0.095), 0.028, 0.028, 0.036), ((X(0.084), 0.153 + dy, 0.062), 0.024, 0.024, 0.026), ((X(0.084), 0.154 + dy, 0.036), 0.024, 0.026, 0.022)], COAT, f"hind{side}", T=T)
        foot(k, f"h{side}", (X(0.084), 0.172 + dy), (X(0.09), -0.026 + dy), 0.074, 0.054, COAT, LINE, f"hind{side}", toes=4, T=T)
    lu.brush(k, "tail", T.pts(TAIL), TAILR, COAT)


def head_frame(k):
    return Frame(k, (-0.022, -0.118, 0.408), 0.0815, yaw=-14, pitch=2, roll=3)


def add_ears(k, F):
    tones = (COAT, LINING, LININGD, TIP)
    r, l = F.at((0.4, 0.1, 0.62)), F.at((-0.4, 0.08, 0.62))
    ear(k, "earR", [r, r + (0.008, 0.004, 0.07), r + (0.022, 0.012, 0.15), r + (0.026, 0.02, 0.252)], 0.096, (0.25, -1, 0.05), "earR", tones, tip=0.84, down=0.2, lined=(0.08, 0.88), line=0.66)
    f = unit(-0.42, -0.9, 0.0)                                                     # the far one stands a little and falls over the way it faces
    ear(k, "earL", [l, l + (-0.014, -0.004, 0.052), l + f * 0.022 + (-0.028, 0, 0.102), l + f * 0.07 + (-0.036, 0, 0.13), l + f * 0.122 + (-0.044, 0, 0.108), l + f * 0.158 + (-0.052, 0, 0.05)], 0.116, f, "earL", tones, tip=0.76, cup=0.2, lined=(0.1, 0.6), down=0.08)


def skin(F):
    def colour(P, C):
        p = T.back(P); x, y, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]; q = F.back(P)
        hd = inside(np.linalg.norm(q * (1, 0.72, 0.9), axis=1) - 1.25, 0.05)
        # the pale belly, and the breast from the throat down to between the forelegs
        C = mix(C, SANDD, smoothstep(0.158, 0.146, z + 0.35 * np.maximum(x - 0.03, 0)) * (z > 0.115) * smoothstep(-0.015, 0.005, y) * smoothstep(0.17, 0.14, y) * smoothstep(0.056, 0.048, x))
        w = np.interp(z, [0.17, 0.195, 0.22, 0.26, 0.32, 0.36], [0.02, 0.026, 0.05, 0.055, 0.053, 0.05])
        C = mix(C, SAND, smoothstep(0.004, -0.004, x - w) * smoothstep(-0.07, -0.08, y) * smoothstep(0.16, 0.17, z) * (1 - hd))
        C = mix(C, SHADE, smoothstep(0.28, 0.14, z) * 0.28 * (y > -0.02) * (z > 0.05) * (1 - hd))
        # the tail's outer side
        return mix(C, SAND, smoothstep(0.244, 0.25, y))
    return colour


def add_fur(k, F):
    fur = Fur(k, VOXEL, SMOOTH, 9); g = F.g
    soft = dict(flick=0.12, wild=0.3, sway=0.16, ridge=0.22, thick=0.003, lift=0.0046)
    at = lambda L, s=1: [F.at(np.array(p) * (s, 1, 1)) for p in L]
    B = lambda L, s=1: [T(p[0] * s, p[1], p[2]) for p in L]
    # the breast, in three falls, longest at the bottom where it hangs between the forelegs
    fan = [T.way(-0.45, 0.15, -1), T.way(0, 0.1, -1), T.way(0.45, 0.15, -1)]
    for j, (z, y, w, n, L) in enumerate(((0.214, -0.14, 0.036, 5, 0.044), (0.242, -0.148, 0.05, 7, 0.042), (0.272, -0.15, 0.056, 8, 0.04), (0.3, -0.146, 0.058, 8, 0.04), (0.326, -0.136, 0.056, 7, 0.036))):
        fur.tier(f"breast{j}", B([(-w, y + 0.05, z + 0.012), (-w * 0.6, y + 0.014, z), (0, y, z - 0.003), (w * 0.6, y + 0.014, z), (w, y + 0.05, z + 0.012)]), fan, n, [L * 0.6, L, L, L, L, L * 0.6], 0.014, SAND if j % 2 == 0 else "#EED6A8", "body", **dict(soft, ridge=0.26, flick=0.1, sharp=1.1))
    # the nape and the ridge between the shoulders
    fur.tier("nape", B([(-0.05, -0.05, 0.352), (-0.026, -0.026, 0.366), (0, -0.018, 0.37), (0.026, -0.026, 0.366), (0.05, -0.05, 0.352)]), T.way(0, 0.8, -1), 5, 0.03, 0.013, COAT, "body", **dict(soft, flick=0.06, sharp=1.0, sway=0.08))
    for s, side in ((1, "R"), (-1, "L")):
        dy = -0.062 if s < 0 else 0
        fur.tier(f"cheek{side}", at([(0.74, -0.2, 0.06), (0.86, -0.12, -0.24), (0.76, -0.14, -0.6), (0.4, -0.2, -0.84)], s), F.way((0.4 * s, 1, -0.5)), 5, 0.42 * g, 0.16 * g, COAT, "head", **dict(soft, flick=0.24))
        fur.tier(f"ruff{side}", at([(0.7, 0.2, 0.3), (0.82, 0.24, -0.1), (0.72, 0.22, -0.55), (0.35, 0.1, -0.86)], s), F.way((0.36 * s, 1, -0.6)), 5, 0.42 * g, 0.16 * g, COAT, "head", **dict(soft, flick=0.24))
        # behind the shoulder, and behind the thigh
        fur.tier(f"shoulder{side}", B([(0.06, -0.048, 0.316), (0.068, -0.03, 0.29), (0.07, -0.022, 0.262)], s), T.way(0.1 * s, 1, -0.35), 3, 0.03, 0.01, COAT, "body", **soft)

        for j, (x, y, z) in enumerate(((0.05, 0.192, 0.15), (0.074, 0.19, 0.158), (0.09, 0.178, 0.148))):
            fur.lay(f"breech{side}{j}", T(x * s, y + dy * 0.45, z), T.way(0, 0.45, -1), 0.045, 0.012, COAT, f"hind{side}", flick=0.24, free=0.5, sink=0.7, lift=0.0)

    # tufts on the crown, blown back
    for i, ((x, y, z), P, w) in enumerate((((0.02, -0.4, 0.78), ((0.03, -0.16, 1.02), (0.06, 0.14, 1.16)), 0.13), ((-0.2, -0.24, 0.82), ((-0.22, 0.0, 1.02), (-0.24, 0.32, 1.1)), 0.13), ((0.2, -0.2, 0.84), ((0.2, 0.06, 1.0), (0.24, 0.4, 1.06)), 0.13))):
        F.add(f"tuft{i}", lick([(x, y, z), *P], [w * 0.8, w * 0.85, 0.01], (0.3, -0.7, 0.6), 0.5), COAT, fuse=False)
    lu.brush_fur(fur, "brush", T.pts(TAIL), TAILR, ((0.12, 100, 260, 4, 0.036, SAND), (0.12, -90, 90, 4, 0.036, COAT), (0.34, 80, 280, 5, 0.04, SAND), (0.34, -80, 80, 4, 0.04, COAT), (0.56, 70, 290, 5, 0.04, SAND), (0.56, -70, 70, 3, 0.04, COAT)), end=(6, 0.05, 0.012, (SAND, COAT)), flick=0.2)
    return fur


def iepurel(src, out):
    k = Kit(src, coat="fur")
    add_body(k)
    F = head_frame(k)
    head(F, COAT, SAND, NOSE, long=1.12)
    fur = add_fur(k, F)
    toelines(k, fur.tree)
    mouth(F, fur.tree, LINE)
    F.patch((0.64, -0.6, 0.12), (0.76, -0.64, 0.1), (0.4, 0.42), SAND, both=True, outline=ALMOND, eps=0.0022, rings=8, segs=64)
    add_ears(k, F)
    build(k, skin(F), voxel=VOXEL, smooth=SMOOTH, band=0.005, wband=0.026)
    lu.eyes(k, F, (0.655, -0.6, 0.12), (0.76, -0.64, 0.1), (0.275, 0.31), ROUND, dark_eye(), SAND, INK, line=0.15, lift=0.0042)
    k.export(out)


if __name__ == "__main__":
    iepurel(*args())
