# Luxio sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/luxio.py -- <the export's Luxio.glb> <out.glb>
# From its 3D picture: a sturdy cub all head and paws. The head is half as wide again as the trunk, a black cap that
# comes down in one point on a red nose between two angry eyes, with great round ears stood out from its sides and one
# lock curling up on the crown; under the blue face a mane that flares out past the cheeks and ends in a bib on the
# breast, two long locks hanging from it over the shoulders; a blue breast and blue forelegs with two yellow bands, a
# black rump and black hind legs on blue paws, three spikes over the rump, and a tail swept round to a yellow star.
# The other four-legged ones of this lot (luxray.py, ponyta.py, rapidash.py, absol.py) take Beast, lock, paw, poly_mask
# and paint_line from here.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Euler
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, unit, spline, slab, hull, outward, args, sibling

g = sibling("glacirune"); ramp = g.ramp
lick = sibling("kirinine").lick
so = sibling("somnarna"); ex = sibling("excavabbit")
cutout = sibling("totemsight").cutout

BLUE, BLUELT, BLACK, BLACKLT, YELLOW, STAR = "#72BCE4", "#8ACBEE", "#2B2A2D", "#37363A", "#F2C420", "#F8CE34"
NOSE, INK, WHITE, RING = "#DE3038", "#1B1A1E", "#EEF2F6", "#8A5A12"


# ---- what the lot shares ----------------------------------------------------------------------------------------------------
class Beast(g.Bird):
    """The kit with a head that is written looking straight ahead and stood turned about the neck: between look() and
    ahead() whatever is added, painted or cast is in the straight head's own places, a mirrored pair too."""
    M = None

    def look(self, pivot, yaw=0.0, pitch=0.0, size=1.0):
        """yaw: degrees toward +X; pitch: degrees the nose goes down."""
        a, p = math.radians(yaw), math.radians(pitch)
        X = np.array([[1, 0, 0], [0, math.cos(p), -math.sin(p)], [0, math.sin(p), math.cos(p)]])
        Z = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]])
        self.held = (Z @ X, np.array(pivot, float), size); self.M = self.held

    def ahead(self):
        self.M = None

    def again(self):
        self.M = self.held

    def out(self, V):
        V = np.asarray(V, float)
        if self.M is None:
            return V
        R, c, s = self.M
        return ((V - c) * s) @ R.T + c

    def back(self, P):
        P = np.asarray(P, float)
        if self.M is None:
            return P
        R, c, s = self.M
        return ((P - c) @ R) / s + c

    def add(self, name, shape, colour, bone, tint=None, mirror=False, **kw):
        if self.M is None or not mirror:
            return super().add(name, shape, colour, bone.format(s="R") if self.M is not None else bone, tint=tint, **({**kw, "mirror": True} if mirror else kw))
        V, F = shape; V = np.asarray(V, float)
        super().add(name + "R", (V, F), colour, bone.format(s="R"), tint=tint, **kw)
        super().add(name + "L", (V * (-1, 1, 1), [f[::-1] for f in F]), colour, bone.format(s="L"), tint=tint, **kw)

    def paint(self, mask, colour, on=None):
        M = self.M
        def f(P):
            was, self.M = self.M, M; Q = self.back(P); self.M = was
            return mask(Q)
        self.k.paint(f, colour, on=on)

    def each(self, name, make, colour, bone, **kw):
        """A pair whose two sides stand differently: make(s, side) gives the +X shape of side "R" and of side "L"."""
        for side, s in (("R", 1), ("L", -1)):
            V, F = make(side); V = np.asarray(V, float)
            self.add(name + side, (V, F) if s > 0 else (V * (-1, 1, 1), [f[::-1] for f in F]), colour, bone.format(s=side), **kw)


def lock(b, name, pts, radii, axis, colour, bone, f=0.5, fuse=True, mirror=False, seg=16, **kw):
    """A thick lock of fur along a curve, flattened across axis by f, its end a point."""
    V, F = tube(pts, radii, seg=seg, per=6); c = unit(*axis); L = spline(pts, per=24)
    near = L[np.argmin(((V[:, None, :] - L[None]) ** 2).sum(2), axis=1)]
    b.add(name, outward((V - np.outer(((V - near) @ c) * (1 - f), c), F)), colour, bone, fuse=fuse, mirror=mirror, **kw)


def paw(b, name, at, r, colour, bone, toes=3, dark=None):
    """A cat's round paw at each side's own place: at and the toes in an arc, a groove between them."""
    rx, ry, rz = r
    b.each(name, lambda s: ell(np.array(at[s]) + (0, 0.01, rz * 0.98), (rx * 0.93, ry * 0.9, rz)), colour, bone)
    for i in range(toes):
        q = (i - (toes - 1) / 2) / (toes / 2)
        b.each(f"{name}toe{i}", lambda s: ell(np.array(at[s]) + (q * rx * 0.92, -ry * (0.74 - 0.3 * q * q), rz * 0.7), (rx * 1.16 / toes, ry * 0.44, rz * 0.72)), colour, bone)


def ear(b, name, c, r, rot, face, middle, half, rim, inside_, bone="head"):
    """A round dish of an ear, a crisp piece of its own, with an oval of another colour laid in it: face is which of its axes
    looks out (0: x, outward; 1: -y, forward); middle and half place the oval in shares of the ear, first toward the front or
    out, then up."""
    b.add(name, ell(c, r, rot=rot), rim, bone, fuse=False, mirror=True, surface="fur")
    M = np.array(Euler([math.radians(a) for a in rot]).to_matrix()); n = (0, 1)[face]; u = (1, 0)[face]; sn, su = ((1, -1), (-1, 1))[face]
    def at(p, q, l):
        p, q, l = np.ravel(p), np.ravel(q), np.ravel(np.broadcast_to(l, np.shape(p))); V = np.zeros((len(p), 3))
        V[:, u] = p * r[u] * su; V[:, 2] = q * r[2]; V[:, n] = sn * (r[n] * np.sqrt(np.clip(1 - p ** 2 - q ** 2, 0.02, 1)) + l); return V @ M.T + np.array(c)
    b.add(name + "in", cutout(at, so.oval(half[0], half[1], middle), 0.0035, 0.008, 0.28), inside_, bone, fuse=False, mirror=True, surface="fur")


def in_poly(x, y, pts):
    res = np.zeros(len(x), bool)
    for (x1, y1), (x2, y2) in zip(pts, np.roll(pts, -1, axis=0)):
        res ^= ((y1 > y) != (y2 > y)) & (x < (x2 - x1) * (y - y1) / (y2 - y1 + 1e-12) + x1)
    return res


def poly_mask(x, y, pts, edge=0.0042):
    """A polygon painted with a soft edge: the signed distance to its outline, eased."""
    pts = np.array(pts, float); d = np.full(len(x), 9.0)
    for (x1, y1), (x2, y2) in zip(pts, np.roll(pts, -1, axis=0)):
        ex_, ey = x2 - x1, y2 - y1; t = np.clip(((x - x1) * ex_ + (y - y1) * ey) / (ex_ * ex_ + ey * ey + 1e-12), 0, 1)
        d = np.minimum(d, np.hypot(x - x1 - t * ex_, y - y1 - t * ey))
    return inside(np.where(in_poly(x, y, pts), -d, d), edge)


def mirrored(half):
    return half + [(-a, z) for a, z in half[::-1] if a > 1e-6]


def star(c, n, up, R, r, thick, turn=0.0, points=4, puff=0.55):
    """A star with full, rounded faces: R and r its points' and its hollows' reach."""
    n = unit(*n); x = unit(*np.cross(up, n)); y = np.cross(n, x); m = points * 8; V, F = [], []; c = np.array(c, float)
    th = np.linspace(0, 2 * math.pi, m, endpoint=False); w = np.abs(np.mod(th * points / (2 * math.pi) + 0.5, 1) - 0.5) * 2
    rad = r + (R - r) * (1 - w) ** 1.5
    rows = [(q, z) for q, z in ((0.0, 1.0), (0.3, 0.86), (0.6, 0.55), (0.85, 0.2), (1.0, 0.0), (0.85, -0.2), (0.6, -0.55), (0.3, -0.86), (0.0, -1.0))]
    ids = []
    for q, z in rows:
        if q == 0:
            ids.append([len(V)]); V.append(c + n * thick * z)
        else:
            ids.append(list(range(len(V), len(V) + m))); V += [c + (x * math.cos(t + turn) + y * math.sin(t + turn)) * d * q + n * thick * z for t, d in zip(th, rad)]
    for A, B in zip(ids, ids[1:]):
        for j in range(m):
            k = (j + 1) % m
            F.append([A[0], B[j], B[k]] if len(A) == 1 else [A[j], B[0], A[k]] if len(B) == 1 else [A[j], B[j], B[k], A[k]])
    return outward((np.array(V), F))


# ---- Luxio --------------------------------------------------------------------------------------------------------------------
H, HR = np.array([0, -0.205, 0.632]), np.array([0.186, 0.172, 0.176])
R = 0.18
FORE = {"R": (0.13, -0.225, 0.0), "L": (0.13, -0.165, 0.0)}
HIND = {"R": (0.13, 0.285, 0.0), "L": (0.13, 0.18, 0.0)}


def add_body(b):
    b.add("chest", ell((0, -0.1, 0.375), (0.15, 0.165, 0.155)), BLUE, "body")
    b.add("middle", ell((0, 0.06, 0.375), (0.138, 0.2, 0.135)), BLUE, "body")
    b.add("rump", ell((0, 0.21, 0.37), (0.14, 0.145, 0.142)), BLACK, "body")
    b.add("neck", ell((0, -0.13, 0.5), (0.13, 0.12, 0.11)), BLACK, "body")
    P = lambda t, s: np.array(t[s])
    b.each("foremass", lambda s: ell((0.108, -0.125, 0.33), (0.08, 0.095, 0.13)), BLUE, "leg{s}")
    b.each("fore", lambda s: tube([(0.118, -0.12, 0.33), (0.13, -0.115 + 0.3 * (FORE[s][1] + 0.12), 0.2), P(FORE, s) + (0, 0.02, 0.07)], [0.078, 0.07, 0.066]), BLUE, "leg{s}")
    b.each("thigh", lambda s: ell((0.105, 0.21 + 0.25 * (HIND[s][1] - 0.22), 0.315), (0.092, 0.135, 0.15), rot=(-12, 0, 0)), BLACK, "hind{s}")
    b.each("hind", lambda s: tube([(0.12, 0.2, 0.28), (0.13, HIND[s][1] + 0.05, 0.165), P(HIND, s) + (0, 0.03, 0.065)], [0.085, 0.063, 0.06]), BLACK, "hind{s}")
    paw(b, "forepaw", FORE, (0.08, 0.098, 0.05), BLUE, "leg{s}")
    paw(b, "hindpaw", HIND, (0.077, 0.095, 0.048), BLUE, "hind{s}")
    # where the blue breast ends and the black of the loins begins, a line that leans back toward the belly
    b.paint(lambda P: inside(0.045 + 0.1 * (0.42 - P[:, 2]) - P[:, 1], 0.0042) * (P[:, 2] > 0.2), BLACK, on=["middle", "chest", "rump", "thigh", "hind"])
    b.paint(lambda P: inside(0.475 - P[:, 2] - 0.25 * (P[:, 1] + 0.05), 0.0042) * (P[:, 1] > -0.1) * (P[:, 2] < 0.62) * (np.abs(P[:, 0]) < 0.17), BLACK)
    b.paint(lambda P: inside(P[:, 2] - 0.092, 0.0042), BLUE, on=["hind", "hindpaw"])
    b.paint(lambda P: inside(np.minimum(np.abs(P[:, 2] - 0.178), np.abs(P[:, 2] - 0.108)) - 0.017, 0.0042) * (P[:, 1] < 0.02), YELLOW, on=["fore"])


def add_head(b, short=1.0, crown=1.0):
    """short: how far of his length the mane's side locks reach; crown: the same for the lock on the crown."""
    b.look((0, -0.12, 0.55), yaw=9)
    b.add("head", ell(H, HR), BLACK, "head")
    b.add("cheeks", ell(H + (0, -0.055, -0.055), (0.162, 0.125, 0.1)), BLUE, "head")
    b.add("snout", ell((0, -0.36, 0.575), (0.066, 0.04, 0.05)), BLUE, "head")
    def cut(P, share):
        P = np.array(P, float); return P[0] + (P - P[0]) * share
    # the lock on the crown: a broad foot, leaning forward, curling back at its point
    lock(b, "crown", cut([(0, -0.17, 0.75), (0, -0.235, 0.84), (0.0, -0.225, 0.92), (0.0, -0.15, 0.995)], crown), [0.09, 0.064, 0.036, 0.004], (1, 0.25, 0), BLACK, "head", f=0.72)
    # the mane: a collar of fur that flares out under the ears and turns up at its points, a second row lower, the bib
    b.add("collar", ell((0, -0.15, 0.51), (0.175, 0.15, 0.085)), BLACK, "head")
    for i, (P, r) in enumerate((([(0.1, -0.2, 0.555), (0.235, -0.185, 0.535), (0.31, -0.165, 0.548), (0.385, -0.13, 0.592)], [0.085, 0.07, 0.036, 0.004]),
                                ([(0.1, -0.19, 0.5), (0.2, -0.185, 0.465), (0.265, -0.165, 0.455), (0.33, -0.14, 0.475)], [0.07, 0.056, 0.03, 0.004]),
                                ([(0.09, -0.09, 0.54), (0.2, -0.05, 0.505), (0.26, -0.02, 0.5), (0.325, 0.03, 0.535)], [0.085, 0.066, 0.036, 0.004]),
                                ([(0.05, -0.05, 0.52), (0.1, 0.03, 0.485), (0.125, 0.075, 0.485), (0.15, 0.13, 0.51)], [0.08, 0.055, 0.03, 0.004]))):
        lock(b, f"side{i}", cut(P, short), r, (0.25, 1, 0.15) if i < 2 else (1, 1, 0), BLACK, "head", f=0.62, mirror=True)
    lock(b, "nape", [(0, -0.05, 0.54), (0, 0.04, 0.5), (0, 0.085, 0.5), (0, 0.145, 0.53)], [0.08, 0.055, 0.03, 0.004], (0, 0.3, 1), BLACK, "head", f=0.62)
    lock(b, "bib", [(0, -0.24, 0.48), (0, -0.285, 0.42), (0, -0.29, 0.34)], [0.095, 0.066, 0.005], (0, 1, 0.2), BLACK, "head", f=0.6)
    lock(b, "bibside", [(0.06, -0.23, 0.48), (0.1, -0.265, 0.43), (0.105, -0.27, 0.375)], [0.07, 0.045, 0.005], (0, 1, 0.2), BLACK, "head", f=0.6, mirror=True)
    # great round ears, stood out from the head's sides on a short root
    c = np.array([0.232, -0.15, 0.79])
    ear(b, "ear", c, (0.086, 0.034, 0.14), (0, 24, 14), 1, (-0.12, -0.16), (0.47, 0.6), BLUE, YELLOW)
    b.add("earroot", ell((0.165, -0.15, 0.7), (0.05, 0.034, 0.05)), BLUE, "head", mirror=True)
    # the face: blue under a black cap that runs down to one point on the nose
    FACE = mirrored([(0.0, 0.592), (0.03, 0.606), (0.065, 0.636), (0.105, 0.672), (0.15, 0.7), (0.21, 0.715), (0.235, 0.67), (0.235, 0.58), (0.2, 0.52), (0.13, 0.478), (0.0, 0.462)])
    def face(P):
        a = np.arctan2(P[:, 0], -(P[:, 1] - H[1])); return poly_mask(a * R, P[:, 2], FACE) * (np.abs(a) < 1.45) * (P[:, 1] < H[1] + 0.03)
    b.paint(lambda P: (np.abs(P[:, 0]) < 0.2) * inside(P[:, 1] - H[1], 0.01) * (P[:, 2] > 0.45), BLACK, on=["head", "cheeks", "snout"])
    b.paint(face, BLUE, on=["head", "cheeks", "snout"])
    b.ahead()


def add_locks(b):
    """The two long locks that hang from the mane over the breast and the top of each foreleg."""
    lock(b, "hang", [(0.085, -0.2, 0.475), (0.125, -0.248, 0.4), (0.142, -0.235, 0.32), (0.132, -0.214, 0.215)], [0.05, 0.054, 0.036, 0.003], (0.35, -1, 0.1), BLACK, "body", f=0.42, fuse=False, mirror=True, seg=12)
    lock(b, "spikeb", [(0.05, 0.13, 0.46), (0.085, 0.2, 0.53), (0.115, 0.28, 0.6)], [0.05, 0.036, 0.003], (1, -0.3, 0.2), BLACK, "body", f=0.6, fuse=False, mirror=True, seg=12)
    lock(b, "spikea", [(0, 0.22, 0.47), (0, 0.3, 0.545), (0, 0.39, 0.61)], [0.055, 0.04, 0.003], (1, 0, 0), BLACK, "body", f=0.65, fuse=False, seg=12)
    lock(b, "spikec", [(0.09, 0.28, 0.4), (0.15, 0.37, 0.42), (0.2, 0.47, 0.4)], [0.05, 0.034, 0.003], (0.6, -0.4, 0.8), BLACK, "body", f=0.6, fuse=False, mirror=True, seg=12)


def add_tail(b):
    T = [(0, 0.3, 0.45), (0.045, 0.42, 0.5), (0.14, 0.51, 0.56), (0.245, 0.525, 0.565), (0.32, 0.5, 0.485), (0.32, 0.47, 0.385)]
    b.add("tail", outward(tube(T, [0.03, 0.0235, 0.022, 0.021, 0.02, 0.019], seg=14, per=6)), BLACK, "tail", fuse=False)
    b.add("star", star((0.305, 0.44, 0.29), (0.42, -0.9, 0.1), (0, 0, 1), 0.128, 0.05, 0.046, turn=math.radians(4)), STAR, "tail", fuse=False, surface="shell")


def add_face(b, tree):
    f = so.Face(tree, (0, -0.4, 0.585), (0, -1, 0.1))
    b.add("nose", cutout(f.at, [(-0.036, 0.012), (0, 0.017), (0.036, 0.012), (0.024, -0.006), (0, -0.014), (-0.024, -0.006)], 0.0075, 0.012, 0.012), NOSE, "head", fuse=False, surface="skin")
    m = so.Face(tree, (0, -0.4, 0.532), (0, -1, -0.12))
    b.add("mouth", cutout(m.at, so.stroke([(-0.04, -0.017), (-0.02, 0.004), (0.0, 0.012), (0.02, 0.004), (0.04, -0.017)], 0.0095), 0.0045, 0.008, 0.012), INK, "head", fuse=False, surface="skin")


def add_eyes(b, tree):
    top = lambda O: so.clip(O, 0.34, 0.62)
    layers = [(None, WHITE, None), (top(so.oval(0.56, 0.6, (-0.12, -0.12))), RING, None), (top(so.oval(0.48, 0.52, (-0.12, -0.12))), YELLOW, None),
              (top(so.oval(0.22, 0.3, (-0.12, -0.12))), RING, None), (top(so.oval(0.1, 0.17, (-0.12, -0.12))), YELLOW, None)]
    d = unit(0.6, -0.8, 0.03)
    ex.eyes_of(b, tree, (0.108, -0.34, 0.602), d, (0.056, 0.067), top(so.oval(1, 1, n=60)), layers, INK, brow=(0.05, 0.62), rim=1.06, line=0.2, fine=0.021, lashes=([(-1.12, -0.36), (-0.3, 0.16), (0.4, 0.6), (1.1, 1.06)], 0.013), base=0.006)      # clear of the head, whose outline ticked its edge


def luxio(src, out, short=1.0, crown=1.0):
    k = Kit(src, coat="fur"); b = Beast(k)
    add_body(b); add_head(b, short, crown); add_locks(b); add_tail(b)
    b.again(); tree = b.skin(0.0086); add_face(b, tree); b.ahead()
    b.build(voxel=0.0086, band=0.005)
    b.again(); add_eyes(b, tree); b.ahead()
    k.export(out)


if __name__ == "__main__":
    luxio(*args())
