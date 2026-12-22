# Cerbel, the fawn (Carpathia No. 10059), sculpted from nothing on the skeleton and clips of the game's own export of
# it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/cerbel.py -- <the export's Cerbel.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10059-Cerbel.jpg) and its brief (CP-dex-2-mountains.md, 59): a
# red deer fawn standing up on fine legs, one hind foot under it and one behind; a round head with great dark eyes in
# cream almonds and soft cream-lined ears; a cream throat and breast; white spots over the back; a tail held up; two
# green shoots with buds and leaves where its antlers will grow, a sprig of the same laid round its neck, and moss over
# its hooves.
#
# The deer's frame is here; capriorel.py, caprioara.py and cerbanor.py take it through sibling("cerbel"): leg and haunch
# (joints set where they are asked: a knee, a stifle, a hock, a fetlock), foot, deer_head, ear (a cupped blade with its
# lining), eyes, mouth, spots, coat (the colours of the hide) and Bunch (leaves, ivy, ferns and flowers as one piece).
# What it needs of a body turned, lofted and tinted it takes from murgila.py.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, srgb, smoothstep, unit, spline, eye_look, outward, polygon, sibling, args

m = sibling("murgila")
steady = sibling("tripluma").steady
mix, loft, tress = m.mix, m.loft, m.tress


# ==== the frame of the four deer ===============================================================================================
# A leg's profile in shares of the height of the back: (which stretch, how far along it, half width, ahead, behind)
FORE = ((0, 0.0, 0.085, 0.105, 0.115), (0, 0.35, 0.072, 0.082, 0.086), (0, 0.65, 0.054, 0.056, 0.06), (0, 0.9, 0.046, 0.047, 0.044), (1, 0.0, 0.0495, 0.056, 0.046), (1, 0.14, 0.043, 0.047, 0.045),
        (1, 0.4, 0.0355, 0.035, 0.039), (1, 0.8, 0.0365, 0.035, 0.041), (2, 0.0, 0.0435, 0.04, 0.051), (2, 0.5, 0.0375, 0.037, 0.039), (2, 1.0, 0.043, 0.046, 0.043))
HIND = ((0, 0.0, 0.1, 0.15, 0.17), (0, 0.5, 0.1, 0.14, 0.15), (1, 0.0, 0.088, 0.105, 0.125), (1, 0.35, 0.065, 0.07, 0.085), (1, 0.7, 0.05, 0.05, 0.06), (2, 0.0, 0.0485, 0.043, 0.066), (2, 0.12, 0.043, 0.039, 0.053),
        (2, 0.4, 0.0375, 0.036, 0.041), (2, 0.8, 0.0385, 0.036, 0.043), (3, 0.0, 0.045, 0.041, 0.053), (3, 0.5, 0.039, 0.038, 0.04), (3, 1.0, 0.0445, 0.047, 0.044))


def leg(k, name, joints, prof, h, colour, bone, fat=1.0, fine=1.0, low=0.03):
    """A leg as one form through its joints (x, y, z): shoulder, knee, fetlock, hoof; or hip, stifle, hock, fetlock, hoof.
    h: the height of the back, which the profile is in shares of; fat swells its top, fine all below the first joint but
    one; it ends low over the ground, inside its hoof."""
    J = np.array(joints, float); J[-1] = J[-1] + (0, 0, low); last = max(p[0] for p in prof); rows = []
    for q, f, w, a, b in prof:
        g = fat if q < last - 1 else fine
        if q == last - 1 and f < 0.2: g = fine
        rows.append((J[q] + (J[q + 1] - J[q]) * f, w * h * g, a * h * g, b * h * g))
    k.add(name, loft(rows, (0, 1, 0), per=4, seg=18), colour, bone)


def foot(k, name, at, r, h, colour, bone, pitch=0.0):
    """A cloven hoof at (x, y, 0) with its two dew claws over it behind."""
    x, y, z = at
    for g in (1, -1):
        rows = [((g * r * a, -r * lean, c * h), r * w, r * fr, r * bk) for a, lean, c, w, fr, bk in ((0.54, 0.34, 0.0, 0.5, 1.25, 0.9), (0.52, 0.2, 0.42, 0.48, 1.04, 0.88), (0.47, 0.02, 0.82, 0.44, 0.86, 0.84), (0.45, -0.02, 0.94, 0.4, 0.8, 0.8))]
        V, F = loft(rows, (0, 1, 0), per=3, seg=16, sq=2.4)
        V[:, 2] = np.clip(V[:, 2], 0, h)
        if pitch:
            a = math.radians(pitch); c = np.array([0, 0, h]); V = (V - c) @ np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]]).T + c
        k.add(f"{name}{g}", (V + (x, y, z), F), colour, bone, fuse=False, surface="shell")


class Bunch:
    """Leaves, stalks, ivy and flowers gathered into one loose piece, each point with its colour."""

    def __init__(self):
        self.S, self.C = [], []

    def add(self, shape, colour):
        V, F = outward(shape); V = np.asarray(V, float)
        C = srgb(colour) if isinstance(colour, str) else np.asarray(colour, float)
        self.S.append((V, F)); self.C.append(np.tile(C, (len(V), 1)) if C.ndim == 1 else C)
        return self

    def stalk(self, pts, r, colour, seg=8, per=5):
        r = [r] * len(pts) if np.isscalar(r) else r
        return self.add(tube(pts, r, seg=seg, per=per), colour)

    def leaf(self, base, d, length, width, light, dark, face=(0.52, -0.85, 0.3), curl=0.12, fold=0.25, thick=0.004, fat=0.8, n=6):
        """A leaf from base along d, its flat side toward face, folded on its midrib, one half light and one dark."""
        d = unit(*d); f = np.array(face, float); f = f - d * (f @ d); f = unit(*f) if np.linalg.norm(f) > 1e-3 else m.unit(*np.cross(d, (1, 0.01, 0)))
        s = np.cross(d, f); V, C = [], []; a, b = srgb(light), srgb(dark); base = np.array(base, float)
        for t in np.linspace(0, 1, n, endpoint=False):
            w = max(width / 2 * math.sin(math.pi * t ** fat) ** 0.85, width * 0.05); p = base + d * length * t + f * curl * length * t * t
            V += [p - s * w + f * fold * w, p, p + s * w + f * fold * w, p - f * thick]; C += [a, (a + b) / 2, b, b * 0.75]
        V.append(base + d * length + f * curl * length); C.append((a + b) / 2)
        F = [[3, 2, 1, 0]]
        for i in range(n - 1):
            F += [[i * 4 + j, i * 4 + (j + 1) % 4, i * 4 + 4 + (j + 1) % 4, i * 4 + 4 + j] for j in range(4)]
        e = (n - 1) * 4; F += [[e + j, e + (j + 1) % 4, e + 4] for j in range(4)]
        return self.add((np.array(V), F), np.array(C))

    def plate(self, line, base, d, face, size, colour, rim, dome=0.12, thick=0.006, mid=(0, 0.45)):
        """A flat shape from its outline (across, along) in shares of size, its middle raised: an ivy leaf, a petal."""
        d = unit(*d); f = np.array(face, float); f = unit(*(f - d * (f @ d))); s = np.cross(d, f); base = np.array(base, float)
        at = lambda x, y, z=0.0: base + (s * x + d * y) * size + f * z
        V = [at(x, y) for x, y in line] + [at(*mid, dome * size), at(*mid, dome * size - thick - 0.05 * size)]; q = len(line)
        F = [[i, (i + 1) % q, q] for i in range(q)] + [[(i + 1) % q, i, q + 1] for i in range(q)]
        return self.add((np.array(V), F), np.array([srgb(rim)] * q + [srgb(colour), srgb(rim) * 0.8]))

    IVY = [(0, 0.06), (0.2, -0.1), (0.46, 0.0), (0.56, 0.2), (0.34, 0.36), (0.44, 0.62), (0.2, 0.62), (0, 1.05), (-0.2, 0.62), (-0.44, 0.62), (-0.34, 0.36), (-0.56, 0.2), (-0.46, 0.0), (-0.2, -0.1)]

    def ivy(self, base, d, size, light, dark, face=(0.52, -0.85, 0.3)):
        return self.plate(self.IVY, base, d, face, size, light, dark)

    def flower(self, c, n, r, petals, colour, heart, eye, count=5, up=(0, 0, 1), cup=0.25, wide=0.62, turn=0.0):
        """A flower at c looking along n: count round petals, pale at their edge and heart-coloured within, about an eye."""
        n = unit(*n); u = np.array(up, float); u = unit(*(u - n * (u @ n))); w = np.cross(n, u); c = np.array(c, float)
        P = [(0.16, 0.05), (wide * 0.72, 0.5), (wide * 0.66, 0.86), (0.16, 1.0), (-0.16, 1.0), (-wide * 0.66, 0.86), (-wide * 0.72, 0.5), (-0.16, 0.05)]
        for i in range(count):
            a = 2 * math.pi * i / count + turn; d = u * math.cos(a) + w * math.sin(a)
            self.plate([(x * 0.9, y) for x, y in P], c + n * 0.002, d + n * cup, n - d * cup, r, heart, colour, dome=0.05, thick=0.004, mid=(0, 0.4))
        V, F = ell((0, 0, 0), (r * 0.26, r * 0.26, r * 0.2), sub=2); B = np.stack([w, u, n], 1)
        return self.add((V @ B.T + c + n * r * 0.12, F), eye)

    def fern(self, base, d, length, width, light, dark, face=(0.52, -0.85, 0.3), pairs=6, bend=0.25, r=0.004, stem=None):
        """A frond: a stalk that bends over with pairs of leaflets dwindling to its tip."""
        d = unit(*d); f = np.array(face, float); f = unit(*(f - d * (f @ d))); s = np.cross(d, f); base = np.array(base, float)
        at = lambda t: base + d * length * t + s * bend * length * t * t
        self.stalk([at(t) for t in np.linspace(0, 0.92, 5)], [r, r, r * 0.8, r * 0.6, r * 0.4], stem or dark, seg=6, per=3)
        for i in range(pairs):
            t = 0.16 + 0.72 * i / (pairs - 1); g = width * (1 - 0.62 * i / (pairs - 1)) * (0.75 if i == 0 else 1); q = unit(*(at(t + 0.02) - at(t)))
            for e in (1, -1):
                self.leaf(at(t), q * 0.75 + np.cross(q, f) * e, g, g * 0.42, light, dark, face=face, n=5, curl=0.05)
        return self.leaf(at(0.88), at(1.0) - at(0.88), length * 0.17, width * 0.36, light, dark, face=face, n=5)

    def bell(self, top, d, r, length, light, dark):
        """A bell of a flower hanging from top along d, its lip turned out."""
        from sculptkit import lathe
        V, F = lathe(top, d, [(0, 0), (r * 0.5, length * 0.03), (r * 0.74, length * 0.3), (r * 0.7, length * 0.62), (r * 1.12, length), (r * 0.8, length * 0.94), (0, length * 0.6)], seg=12)
        t = np.clip(((V - np.array(top, float)) @ unit(*d)) / length, 0, 1)
        return self.add((V, F), mix(np.tile(srgb(dark), (len(V), 1)), light, smoothstep(0.1, 0.8, t)))

    def put(self, k, name, bone, share=None, surface="leaf", glow=None):
        m.tint(k, name, m.join(self.S), np.vstack(self.C), bone, share=share, surface=surface, **({"glow": glow} if glow else {}))


# ---- the head ------------------------------------------------------------------------------------------------------------------
# A deer's head in shares of its own length: (along it, half width, down, up); the poll at nought, the nose at -0.8
FAWN = ((0.12, 0.17, 0.2, 0.14), (0.02, 0.275, 0.32, 0.25), (-0.13, 0.32, 0.375, 0.305), (-0.29, 0.31, 0.365, 0.285), (-0.42, 0.25, 0.305, 0.205), (-0.54, 0.183, 0.24, 0.13), (-0.65, 0.152, 0.2, 0.102), (-0.745, 0.126, 0.158, 0.09))


def abreast(H, w=0.5):
    """The way a head's ears spread: half its own side, half square to the game's cameras, so that a turned head keeps
    both ears abreast."""
    x = H.way(1, 0, 0) * (1, 1, 0)
    return unit(*(unit(*x) * (1 - w) + np.array([0.853, 0.522, 0]) * w))


def deer_head(k, H, rows, coat, nose, bone="head", jowl=1.0, pad_r=1.0, out=0.0):
    """The skull as one form, its cheeks and brow, and a soft dark nose; the muzzle's lips swell round the mouth."""
    k.add("skull", H.put(loft([((0, y, 0), w, lo, hi) for y, w, lo, hi in rows], (0, 0, 1), sq=2.1, seg=26)), coat, bone)
    for s, b in ((1, "R"), (-1, "L")):
        k.add(f"cheek{b}", H.put(ell((s * 0.15, -0.2, -0.17), (0.14 * jowl, 0.24, 0.17 * jowl))), coat, bone)
        k.add(f"lip{b}", H.put(ell((s * 0.057, -0.695, -0.055), (0.088, 0.1, 0.08))), coat, bone)
    k.add("chin", H.put(ell((0, -0.63, -0.15), (0.095, 0.12, 0.058))), coat, bone)
    def pad(V):
        V = V.copy(); V[:, 0] *= 1 + 0.22 * V[:, 2]; return V
    k.add("nose", outward(H.put(ell((0, -0.795 + out, 0.032), (0.108 * pad_r, 0.075, 0.077 * pad_r), rot=(-14, 0, 0), deform=pad, sub=3))), nose, bone, fuse=False, surface="skin")


def side_cast(H, tree, y, z, s, out=0.006):
    """The point of the head's side s at (along, up) on the level head, seen from beside and a little before it."""
    d = H.way(s * 0.94, -0.34, 0); o = H.at(0, y, z); h = tree.ray_cast(Vector(o + d * 0.5), Vector(-d))
    return np.array(h[0]) + np.array(h[1]) * out if h[0] is not None else o + d * 0.1


def mouth(k, H, tree, ink, line=((-0.79, -0.055), (-0.755, -0.092), (-0.67, -0.118), (-0.58, -0.112), (-0.525, -0.092)), r=0.0125, bone="head"):
    """The mouth's line from under the nose back to its corners, turned up a little."""
    for s, b in ((1, "R"), (-1, "L")):
        P = [side_cast(H, tree, y, z, s, 0.0) for y, z in line]
        k.add(f"mouth{b}", tress(P, [r * H.s] * (len(P) - 1) + [r * H.s * 0.5], None, 1.0, seg=7, per=3)[0], ink, bone, fuse=False)


def ear(k, b, root, to, width, face, colours, bone, cup=0.42, thick=0.1, roll=0.16, prof=((0, 0.34), (0.12, 0.62), (0.32, 0.93), (0.55, 1.0), (0.76, 0.84), (0.91, 0.5), (1.0, 0.12))):
    """
    An ear: a cupped blade from root along to, its hollow toward face. colours(u, v) gives the hollow's colour u along it and
    v across it (-1 the edge toward the crown, 1 the outer one), or nothing where the coat shows: ((coat, tip), hollow).
    """
    (coat, tip), lining = colours
    root, to = np.array(root, float), np.array(to, float); L = np.linalg.norm(to); d = to / L; f = np.array(face, float); f = unit(*(f - d * (f @ d)))
    s = np.cross(d, f); s = s if s[0] * (1 if b == "R" else -1) > 0 else -s
    U = np.array([0, 0.05, 0.1, 0.17, 0.25, 0.34, 0.43, 0.52, 0.61, 0.7, 0.78, 0.85, 0.905, 0.945, 0.98]); W = np.array([-1, -0.93, -0.84, -0.78, -0.62, -0.42, -0.2, 0, 0.2, 0.42, 0.62, 0.78, 0.84, 0.93, 1.0])
    q = spline([(x, 0, y) for x, y in prof], per=10); w = np.interp(U, q[:, 0], q[:, 2]) * width / 2
    V, C = [], []; A, T = srgb(coat), srgb(tip); n = len(W); m_ = 2 * n - 2
    for u, g in zip(U, w):
        p = root + d * L * u - f * L * 0.07 * math.sin(math.pi * u) * 0.6
        c = A * (1 - smoothstep(0.62, 0.92, np.array(u))) + T * smoothstep(0.62, 0.92, np.array(u))
        for v in W:
            V.append(p + s * g * v + f * g * (cup * (abs(v) ** 2.2) + roll * (abs(v) > 0.9)) - f * g * cup * 0.4)
            x = lining(u, v) if abs(v) < 0.8 and 0.04 < u < 0.93 else None
            C.append(c if x is None else srgb(x))
        for v in W[-2:0:-1]:
            V.append(p + s * g * v * 1.02 + f * g * (cup * (abs(v) ** 2.2) - cup * 0.4) - f * (thick * width * (1 - v ** 4) + 0.002)); C.append(c)
    V.append(root + to); C.append(T); V.append(root - d * 0.004); C.append(A)
    e = len(U) - 1
    F = [[i * m_ + j, i * m_ + (j + 1) % m_, (i + 1) * m_ + (j + 1) % m_, (i + 1) * m_ + j] for i in range(e) for j in range(m_)]
    F += [[e * m_ + j, e * m_ + (j + 1) % m_, len(V) - 2] for j in range(m_)] + [[(j + 1) % m_, j, len(V) - 1] for j in range(m_)]
    m.tint(k, f"ear{b}", outward((np.array(V), F)), np.array(C), bone)


def soft_eye(dark="#221A1A", iris="#4A3A36", low="#6A5650"):
    """A great dark eye: near black, a warm light low in it, a wide glint high toward the nose and a small one opposite."""
    D, I, G = srgb(dark), srgb(iris), srgb(low)
    def look(u, v):
        c = np.tile(D, (len(u), 1)); e = np.hypot(u, v)
        c[(e < 0.86) & (v < 0.1 - 0.35 * np.abs(u))] = I
        c[(e < 0.8) & (v < -0.32 + 0.1 * np.abs(u))] = G
        c[np.hypot(u, v + 0.02) < 0.47] = D
        c[np.hypot((u + 0.26) / 0.27, (v - 0.4) / 0.3) < 1] = (0.96, 0.96, 0.96)
        c[np.hypot((u - 0.4) / 0.12, (v + 0.36) / 0.13) < 1] = (0.8, 0.8, 0.8)
        return c
    return look


ALMOND = [(-1.25, -0.72), (-0.95, 0.2), (-0.6, 0.78), (0.0, 1.0), (0.62, 0.84), (1.0, 0.3), (0.98, -0.3), (0.6, -0.78), (0.0, -0.98), (-0.7, -0.95)]


def ring(k, H, place, normal, half, colour, shape=ALMOND, eps=0.0022):
    """The pale almond each eye sits in, laid on the hide before the body is built: u runs to the back of the head."""
    for s in (1, -1):
        k.decal(H.at(place[0] * s, place[1], place[2]), H.way(normal[0] * s, normal[1], normal[2]), half, colour, eps=eps, rings=7, segs=64,
                outline=polygon([(u * s, v) for u, v in (spline([(a, b, 0) for a, b in shape], per=4, closed=True)[:, :2] if s > 0 else spline([(a, b, 0) for a, b in shape], per=4, closed=True)[::-1, :2])]))


LASH = {"Open": (((-1.02, 0.18), (-0.6, 0.86), (0.0, 1.06), (0.66, 0.86), (1.12, 0.62), (1.42, 0.86)),), "Fierce": (((-1.05, -0.32), (-0.4, 0.02), (0.3, 0.4), (0.9, 0.74), (1.42, 0.92)),),
        "Shut": (((0.72, -0.2), (1.15, -0.32), (1.42, -0.62)),), "Smile": (((0.75, -0.08), (1.1, -0.3), (1.42, -0.4)),), "Squeeze": ()}


def eyes(k, H, place, normal, half, look, lid, ink, lash=0.0038, line=0.16, lift=0.0042, lashes=LASH, bone="head"):
    """Both eyes in five states with their upper lashes drawn over them."""
    P, F, _ = k.surfaces[k.name]; tree = m.tree_of((P, F)); up = (0, 0, 1); sides = []
    for s in (1, -1):
        n = H.way(normal[0] * s, normal[1], normal[2]); sides.append((s, n, steady(k, H.at(place[0] * s, place[1], place[2]), n, up, reach=0.0024)))
    def lay(state):
        f = eye_look(state, look, srgb(lid), srgb(ink), line=line)
        for s, n, p in sides:
            k.decal(p, n, half, lambda u, v, s=s: f(u * s, v), up=up, eps=lift, rings=20, segs=60)
        for i, l in enumerate(lashes[state]):
            r = [lash * 0.45] + [lash] * (len(l) - 2) + [lash * 0.3]
            m.brow(k, H, tree, place, normal, l, half, r, ink, f=0.7, lift=lift + 0.0005, name=f"lash{i}")
    k.eye_states(lay)


# ---- the hide ------------------------------------------------------------------------------------------------------------------
def spots(k, tree, places, axis, colour, eps=0.0022):
    """White spots on a trunk: (y, degrees from the ridge of the back, + toward +X, size, how much longer than wide)."""
    for y, a, r, g in places:
        d = np.array([math.sin(math.radians(a)), 0, math.cos(math.radians(a))]); o = np.array([0, y, axis]); h = tree.ray_cast(Vector(o + d * 0.4), Vector(-d))
        n = np.array(h[1]); up = unit(*(np.array([0, -0.94, 0.34]) - n * (np.array([0, -0.94, 0.34]) @ n)))
        k.decal(np.array(h[0]), n, (r, r * g), colour, up=up, eps=eps, rings=2, segs=16)


def mottle(P, size, seed=1):
    """An uneven dapple about -1 to 1, its patches some size across, with no direction of its own: moss, bark."""
    rs = np.random.RandomState(seed); D = rs.normal(size=(9, 3)); D /= np.linalg.norm(D, axis=1, keepdims=True)
    f = 2 * math.pi / size * rs.uniform(0.55, 1.25, 9)
    return np.sin((P @ D.T) * f + rs.uniform(0, 6.28, 9)).sum(1) / 3.2


def about(P, line):
    """Where each point is about a neck's line of centres (y, z): degrees round from straight ahead."""
    L = np.array(line, float); z = P[:, 2]; o = np.argsort(L[:, 1]); c = np.interp(z, L[o, 1], L[o, 0])
    return np.degrees(np.arctan2(np.abs(P[:, 0]), c - P[:, 1]))


def drawn(H, P):
    """The points in the level head's own measures."""
    return (P - H.o) @ H.M / H.s


# ==== Cerbel =====================================================================================================================
COAT, BACK, SHADE, CREAM, SPOT = "#B5623E", "#98482E", "#934C33", "#F0E2C6", "#F4E6D8"
NOSE, INK, HOOF, MOSS, PINK = "#40302C", "#2A1C1A", "#4C4036", "#77773C", "#D8AE9E"
GREEN, GREENL, GREEND = "#6FA83A", "#8CC04E", "#4E842E"
HT = 0.39

ROWS = ((-0.136, 0.316, 0.036, 0.062, 0.055), (-0.118, 0.324, 0.052, 0.084, 0.07), (-0.075, 0.318, 0.061, 0.092, 0.074), (-0.005, 0.32, 0.062, 0.084, 0.066), (0.06, 0.325, 0.06, 0.072, 0.067),
        (0.115, 0.324, 0.06, 0.07, 0.072), (0.148, 0.318, 0.05, 0.062, 0.062), (0.17, 0.312, 0.03, 0.04, 0.042))
HEAD = m.Head((-0.006, -0.152, 0.497), 14, 26, 0.2)
EYE, NRM, HALF = (0.27, -0.345, 0.045), (0.84, -0.5, 0.1), (0.0225, 0.0245)
NECK = [(-0.085, 0.33), (-0.118, 0.395), (-0.138, 0.45), (-0.15, 0.49)]


def lining(u, v):
    """Cream, a rosy hollow in its middle with a ragged edge."""
    return PINK if abs(v - 0.06) < 0.36 - 0.1 * abs(((u * 9) % 2) - 1) and 0.2 < u < 0.74 else CREAM


def shoots(k):
    """The two shoots: a stalk in an S, a pair of leaves, a bud of closed scales at its top."""
    for s, b in ((1, "R"), (-1, "L")):
        c = Bunch(); X = HEAD.way(s, 0, 0) * (1, 1, 0); f = (0.52, -0.85, 0.25)
        o = HEAD.at(0.14 * s, -0.1, 0.24)
        at = lambda a, z: o + X * a + (0, 0.012 * z / 0.1, z)
        c.stalk([at(0, -0.012), at(0.004, 0.018), at(0.022, 0.045), at(0.034, 0.07), at(0.031, 0.098)], [0.0105, 0.0085, 0.0075, 0.0068, 0.006], GREEN, seg=10)
        c.leaf(at(0.013, 0.036), X * -0.75 + (0, 0, 0.75), 0.034, 0.021, GREENL, GREEN, face=f)
        c.leaf(at(0.033, 0.066), X * 0.95 + (0, 0, 0.42), 0.036, 0.02, GREENL, GREEN, face=f)
        t = at(0.031, 0.098)
        c.add(ell(t + (0, 0, 0.018), (0.0115, 0.0115, 0.019), sub=2), GREEN)
        for i in range(5):
            a = 2 * math.pi * i / 5 + 0.3; d = np.array([math.cos(a), math.sin(a), 0])
            c.leaf(t + d * 0.004, d * 0.62 + (0, 0, 1), 0.027, 0.017, GREENL, GREEN, face=d, curl=-0.28, fold=-0.3)
        for i in range(4):
            a = 2 * math.pi * i / 4; d = np.array([math.cos(a), math.sin(a), 0])
            c.leaf(t + d * 0.006 + (0, 0, 0.017), d * 0.35 + (0, 0, 1), 0.026, 0.014, GREENL, GREEN, face=d, curl=-0.3, fold=-0.3)
        c.put(k, f"shoot{b}", "head")


def round_neck(tree, turn, at=(-0.105, 0.372), tilt=34, out=0.004):
    """A point on the hide round the foot of the neck: turn degrees from straight ahead (+ toward +X), on a ring that
    lies lower at the breast than at the withers by tilt. Gives the point and the way off the hide there."""
    a, t = math.radians(turn), math.radians(tilt); d = np.array([math.sin(a), -math.cos(a) * math.cos(t), -math.cos(a) * math.sin(t)])
    o = np.array([0, *at]); h = tree.ray_cast(Vector(o + d * 0.4), Vector(-d)); n = np.array(h[1])
    return np.array(h[0]) + n * out, n


def sprig(k, tree):
    """The sprig laid round the neck: open at the breast, its leaves in pairs along it."""
    c = Bunch(); T = np.linspace(40, 320, 21); P = [round_neck(tree, t) for t in T]
    c.stalk([p for p, _ in P], [0.003] + [0.0058] * 19 + [0.003], GREEND, seg=8, per=3)
    for i, (p, n) in enumerate(P):
        d = unit(*(P[min(i + 1, 20)][0] - P[max(i - 1, 0)][0])) * (-1 if i < 10 else 1); u = np.cross(n, d)
        if i in (0, 20):
            c.leaf(p, d + n * 0.1, 0.036, 0.017, GREENL, GREEN, face=n)
        for e in (1, -1):
            if i % 2 == (e > 0):
                c.leaf(p, d * 0.7 + u * e + n * 0.4, 0.034 + 0.008 * (i % 4 < 2), 0.02, GREENL, GREEN, face=n)
    for t in (62, 298):                                                                 # a tuft that stands off at either side
        p, n = round_neck(tree, t)
        for g in (-0.6, 0, 0.6):
            c.leaf(p, n * 0.9 + (0, g, 0.8 - abs(g) * 0.4), 0.04, 0.018, GREENL, GREEN, face=(0.52, -0.85, 0.2) if t < 180 else (-0.52, -0.85, 0.2))
    c.put(k, "sprig", "body")


def skin(P, C):
    x, y, z = P.T; ax = np.abs(x)
    C = np.tile(srgb(COAT), (len(P), 1))
    C = mix(C, BACK, smoothstep(0.345, 0.392, z) * smoothstep(-0.11, -0.06, y) * 0.75)
    C = mix(C, SHADE, smoothstep(0.255, 0.16, z) * 0.45)
    # cream: the throat from the jaw to between the forelegs, the belly, the inner side of the legs
    a = about(P, NECK); w = np.interp(z, [0.25, 0.33, 0.43, 0.47], [40, 46, 42, 34])
    C = mix(C, CREAM, smoothstep(w + 5, w - 5, a) * smoothstep(0.22, 0.245, z) * smoothstep(0.455, 0.44, z) * (y < -0.07))
    C = mix(C, CREAM, smoothstep(0.268, 0.254, z + 0.25 * ax) * (y > -0.09) * (y < 0.12) * smoothstep(0.205, 0.225, z) * (ax < 0.047))
    C = mix(C, CREAM, smoothstep(0.036, 0.028, ax) * smoothstep(0.17, 0.2, z) * smoothstep(0.255, 0.245, z))
    C = mix(C, MOSS, smoothstep(0.066, 0.04, z))
    q = drawn(HEAD, P); f = (q[:, 1] < 0.1) & (np.abs(q[:, 0]) < 0.42) & (q[:, 2] > -0.45) & (z > 0.4)
    C = mix(C, COAT, f * smoothstep(-0.44, -0.4, q[:, 2]))
    return mix(C, CREAM, f * smoothstep(-0.47, -0.55, q[:, 1] + 0.35 * np.clip(q[:, 2], -0.2, 0.2) * -1) * smoothstep(0.05, 0.0, q[:, 2]))


def cerbel(src, out):
    k = Kit(src, coat="fur")
    k.add("trunk", loft([((0, y, z), w, lo, hi) for y, z, w, lo, hi in ROWS], (0, 0, 1), sq=2.1, seg=26), COAT, "body")
    k.add("neck", loft([((0, -0.06, 0.3), 0.05, 0.06, 0.05), ((0, -0.085, 0.335), 0.053, 0.069, 0.06), ((0, -0.112, 0.385), 0.044, 0.056, 0.046), ((-0.001, -0.132, 0.435), 0.0375, 0.044, 0.039)], (0, 1, 0.45)), COAT, "body")
    k.add("nape", loft([((-0.001, -0.132, 0.435), 0.0375, 0.044, 0.039), ((-0.004, -0.147, 0.485), 0.038, 0.04, 0.042)], (0, 1, 0.45)), COAT, "head")
    k.add("breast", ell((0, -0.1, 0.292), (0.054, 0.056, 0.074)), COAT, "body")
    for s, b in ((1, "R"), (-1, "L")):
        k.add(f"blade{b}", ell((s * 0.036, -0.1, 0.305), (0.029, 0.044, 0.075), rot=(-14, s * 4, 0)), COAT, f"leg{b}")
        k.add(f"haunch{b}", ell((s * 0.034, 0.108, 0.292), (0.034, 0.064, 0.082), rot=(14, s * 4, 0)), COAT, f"hind{b}")
    # up on its toes: the near fore under it, the far one stepping out; the near hind left behind, the far one under
    J = {"foreR": ((0.04, -0.098, 0.3), (0.043, -0.102, 0.142), (0.043, -0.098, 0.05), (0.043, -0.108, 0)), "foreL": ((-0.04, -0.105, 0.3), (-0.043, -0.136, 0.146), (-0.043, -0.146, 0.051), (-0.043, -0.158, 0)),
         "hindR": ((0.038, 0.115, 0.325), (0.046, 0.082, 0.245), (0.045, 0.17, 0.188), (0.045, 0.172, 0.054), (0.045, 0.162, 0)),
         "hindL": ((-0.038, 0.105, 0.325), (-0.046, 0.052, 0.245), (-0.045, 0.118, 0.182), (-0.045, 0.088, 0.054), (-0.045, 0.074, 0))}
    for n, j in J.items():
        bone = ("leg" if n[0] == "f" else "hind") + n[-1]
        leg(k, n, j, FORE if n[0] == "f" else HIND, HT, COAT, bone, low=0.028)
        foot(k, "hoof" + n, j[-1], 0.0195, 0.03, HOOF, bone)
        k.add("claw" + n, ell(np.array(j[-2]) + (0, 0.0135, -0.018), (0.011, 0.006, 0.0095), sub=2), HOOF, bone, fuse=False, surface="shell")
    deer_head(k, HEAD, FAWN, COAT, NOSE)
    tree = m.tree_of(k._fuse(0.0062, 4))
    ring(k, HEAD, (0.27, -0.355, 0.035), NRM, (0.0335, 0.0345), CREAM)
    mouth(k, HEAD, tree, INK)
    for s, b in ((1, "R"), (-1, "L")):
        r = HEAD.at(0.24 * s, -0.03, 0.14); to = abreast(HEAD) * s * 0.104 + (0, 0, 0.078)
        k.add(f"earfoot{b}", ell(r - to * 0.03, (0.015, 0.015, 0.016)), COAT, "head")
        ear(k, b, r, to, 0.08, HEAD.way(0.3 * s, -1, 0.1) + (0.3, 0, 0), ((COAT, SHADE), lining), f"ear{b}")
    m_ = tress([(0, 0.158, 0.352), (0.004, 0.187, 0.372), (0.012, 0.2, 0.404), (0.018, 0.197, 0.436), (0.022, 0.186, 0.452)], [0.015, 0.021, 0.021, 0.014, 0.002], (0.35, 1, 0.2), 0.62, seg=14)
    m.tint(k, "tail", m_[0], np.where((((m_[0][0] - (0.01, 0.196, 0.4)) @ unit(-0.1, 1, 0.1)) + 0.25 * (m_[0][0][:, 2] - 0.4) > 0.0035)[:, None], srgb(CREAM), srgb(COAT)), "tail")
    S = [(-0.055, 24, 0.0065, 1.2), (-0.03, 44, 0.007, 1.3), (-0.012, 16, 0.0075, 1.3), (0.012, 34, 0.0085, 1.35), (0.02, 58, 0.0065, 1.2), (0.038, 14, 0.008, 1.3), (0.055, 40, 0.009, 1.3), (0.068, 62, 0.007, 1.2), (0.086, 22, 0.009, 1.2),
         (0.1, 46, 0.0085, 1.2), (0.122, 28, 0.007, 1.1), (0.125, 62, 0.0075, 1.1), (0.092, 76, 0.006, 1.1), (-0.062, 56, 0.0055, 1.2)]
    spots(k, tree, S + [(y + 0.006, -a - 3, r, g) for y, a, r, g in S], 0.315, SPOT)
    shoots(k)
    sprig(k, tree)
    m.build(k, skin=skin, voxel=0.0056, smooth=4, band=0.007, wband=0.032)
    eyes(k, HEAD, EYE, NRM, HALF, soft_eye(), COAT, INK)
    k.export(out)


if __name__ == "__main__":
    cerbel(*args())
