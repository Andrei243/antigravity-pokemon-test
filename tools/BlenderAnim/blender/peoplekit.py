# Helpers for the people's files (style guide, "Characters from files"): the engine's frames, shapes written in the
# game's own axes (x to the character's left, y up, z to the front), and the zones a look's colours fill.
#
# A file is one build's wardrobe: a node a piece, named <slot>.<Shape>, skinned to the engine's skeleton for the build
# (people_frames.json, written by the engine's own test), with extras "colours" (zones or true), "tint" (whose colours
# fill the zones) and "hides" (the body's parts the piece covers).
import json, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sculptkit import Kit, ell, tube, boxy, srgb, inside, smoothstep, unit

# Zones: red the primary colour, green the accent, blue white, none ink; two full together are the paired zones
P = np.array([1.0, 0, 0])
A = np.array([0, 1.0, 0])
W = np.array([0, 0, 1.0])
K = np.zeros(3)
STRIPE = np.array([0, 1.0, 1.0])      # the accent on a look with stripes, else the primary
SHADE = np.array([1.0, 1.0, 0])       # the primary, darker
THIRD = np.array([1.0, 0, 1.0])       # the tint's third colour

HERE = os.path.dirname(os.path.abspath(__file__))


def frames():
    with open(os.path.join(HERE, "people_frames.json")) as fh:
        return json.load(fh)


def B(p):
    """A point or a direction of the game's (x, y up, z front) in Blender's (x, -z, y)."""
    return (p[0], -p[2], p[1])


def V(p):
    return np.array(p, float)


def skeleton_of(entry):
    """The build's bones for the kit, parents before children, in Blender's axes."""
    left = {b[0]: b for b in entry["bones"]}
    out, done = [], set()
    while left:
        for name, (n, parent, joint) in list(left.items()):
            if parent is None or parent in done:
                out.append((n, parent, B(joint)))
                done.add(n)
                del left[name]
    return out


def E(c, r, pitch=0.0, yaw=0.0, roll=0.0, deform=None, sub=3):
    """An ellipsoid in the game's axes: radii (across, up, front to back); turns in radians as the engine's Pitch."""
    return ell(B(c), (r[0], r[2], r[1]), rot=(math.degrees(pitch), math.degrees(-roll), math.degrees(yaw)),
               deform=deform, sub=sub)


def Box(c, half, pitch=0.0, yaw=0.0, roll=0.0, n=6, sub=3):
    """A rounded box."""
    return E(c, half, pitch, yaw, roll, deform=boxy(n), sub=sub)


def T(pts, radii, seg=12, per=4):
    """A round tube through points of the game's axes."""
    return tube([B(p) for p in pts], radii, seg=seg, per=per)


def _turn(Vs, pitch, yaw, roll):
    from mathutils import Euler
    if pitch or yaw or roll:
        m = np.array(Euler((pitch, -roll, yaw)).to_matrix())
        Vs = Vs @ m.T
    return Vs


def lathe(c, profile, pitch=0.0, yaw=0.0, roll=0.0, sx=1.0, sz=1.0, seg=24, closed=False):
    """
    A shape turned about the up axis: profile is (radius, height) pairs from the bottom up (the outer side going up),
    c its origin; sx and sz stretch it across and front to back. closed joins the last ring to the first (a torus).
    """
    ang = np.linspace(0, 2 * math.pi, seg, endpoint=False)
    Vs, F = [], []
    for r, h in profile:
        for a in ang:
            Vs.append((r * math.cos(a) * sx, r * math.sin(a) * sz, h))
    k = len(profile)
    for i in range(k if closed else k - 1):
        j = (i + 1) % k
        for s in range(seg):
            a, b = i * seg + s, i * seg + (s + 1) % seg
            F.append([a, b, j * seg + (s + 1) % seg, j * seg + s])
    if not closed:
        lo, hi = len(Vs), len(Vs) + 1
        Vs.append((0, 0, profile[0][1])); Vs.append((0, 0, profile[-1][1]))
        last = (k - 1) * seg
        for s in range(seg):
            F.append([lo, (s + 1) % seg, s])
            F.append([hi, last + s, last + (s + 1) % seg])
    Vs = _turn(np.array(Vs, float), pitch, yaw, roll) + np.array(B(c))
    return Vs, F


def rounded(profile, per=4):
    """A lathe's profile with its corners rounded off: a smooth curve through the same points (a hat's crown)."""
    p = [np.array(q, float) for q in profile]
    out = []
    for i in range(len(p) - 1):
        a, b, c, d = p[max(i - 1, 0)], p[i], p[i + 1], p[min(i + 2, len(p) - 1)]
        for k in range(per):
            t = k / per
            out.append(tuple(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)))
    return out + [tuple(p[-1])]


def opening(theta):
    """A decal's outline for a coat's open front: a wedge, wide at the collar, that comes to a point below."""
    x, y = math.cos(theta), math.sin(theta)
    # The nearest of the wedge's three sides along the ray: the top, and the two that meet at the foot
    return min(1 / d for d in (y, 2 * x - y, -2 * x - y) if d > 1e-6)


def torus(c, R, r, pitch=0.0, yaw=0.0, roll=0.0, sx=1.0, sz=1.0, seg=24, ring=8):
    """A ring lying flat about the up axis."""
    prof = [(R + r * math.cos(t), r * math.sin(t)) for t in np.linspace(0, 2 * math.pi, ring, endpoint=False)]
    return lathe(c, prof, pitch, yaw, roll, sx, sz, seg, closed=True)


def cone(a, b, ra, rb, seg=10):
    """A straight tapering spike from a to b (game's axes)."""
    return T([a, b], [ra, rb], seg=seg, per=2)


def strip(pts, halves, thick, seg=12):
    """
    A flat band down through points of the game's axes, facing the front: half as wide as halves says at each point and
    half thick through, its edges squared a little (a tie, a collar's point).
    """
    ang = np.linspace(0, 2 * math.pi, seg, endpoint=False)
    Vs, F = [], []
    for p, h in zip(pts, halves):
        for a in ang:
            c, s = math.cos(a), math.sin(a)
            x, z = np.sign(c) * abs(c) ** 0.7, np.sign(s) * abs(s) ** 0.8
            Vs.append(B((p[0] + x * h, p[1], p[2] + z * min(thick, h))))
    k = len(pts)
    for i in range(k - 1):
        for s in range(seg):
            a, b = i * seg + s, i * seg + (s + 1) % seg
            F.append([a, b, b + seg, a + seg])
    lo, hi = len(Vs), len(Vs) + 1
    Vs.append(B(pts[0])); Vs.append(B(pts[-1]))
    for s in range(seg):
        F.append([lo, (s + 1) % seg, s])
        F.append([hi, (k - 1) * seg + s, (k - 1) * seg + (s + 1) % seg])
    return np.array(Vs, float), F


def flat_top(shape, top):
    """A shape with everything over a height pressed down to it: a tube's round end made a flat rim (a boot's shaft)."""
    Vs, F = shape
    Vs = np.array(Vs, float)
    Vs[:, 2] = np.minimum(Vs[:, 2], top)
    return Vs, F


def pocket_edge(Q, y, half, tall, width):
    """The outline of a pocket across a hoodie's front, its sides slanting in to the top: a line `width` wide on each side of it."""
    up = np.clip((Q[:, 1] - (y - tall)) / (2 * tall), 0, 1)
    d = np.maximum(np.abs(Q[:, 0]) - half * (1 - 0.34 * smoothstep(0.3, 1.0, up)), np.abs(Q[:, 1] - y) - tall)
    return inside(np.abs(d) - width, 0.002) * (Q[:, 2] > 0)


class People:
    """A build's file being made: the kit on the build's skeleton, and the pieces' names and extras."""

    def __init__(self, build):
        self.entry = frames()[build]
        self.f = self.entry["frame"]
        self.build = build
        self.k = Kit(name=build, skeleton=skeleton_of(self.entry), sides=("L", "R"))
        self.voxel = 0.010
        self.made = []

    def add(self, name, shape, zone, bone, fuse=True, mirror=False):
        self.k.add(name, shape, zone, bone, fuse=fuse, mirror=mirror)

    def paint(self, mask, zone, on=None):
        """mask takes points in the game's axes."""
        self.k.paint(lambda Pb: mask(np.stack([Pb[:, 0], Pb[:, 2], -Pb[:, 1]], axis=1)), zone, on=on)

    def front(self, piece, y, half, band=0.012):
        """How far forward a piece already made stands at a height, over a width either side of the middle (a tie lies on it)."""
        Pb = self.k.surfaces[piece][0]
        on = Pb[(np.abs(Pb[:, 0]) < half + 0.004) & (np.abs(Pb[:, 2] - y) < band)]
        return float((-on[:, 1]).max()) if len(on) else 0.0

    def tie(self, on, knot_y, tip_y, knot, narrow, wide, thick):
        """
        A tie on a shirt already made: a knot a shade darker, and a blade that widens and comes to a point, lying on
        the shirt's front, hanging from whatever stands out most above, and moving as the shirt does (the piece is built with
        the shirt as its surface).
        """
        ys = list(np.linspace(knot_y, tip_y + wide * 1.1, 9)) + [tip_y]
        halves = list(np.linspace(narrow, wide, 9)) + [0.002]
        pts, last = [], None
        for y, h in zip(ys, halves):
            z = self.front(on, y, h)
            if last is not None:
                z = max(z, last[1] - 0.25 * (last[0] - y))
            last = (y, z)
            pts.append((0, y, z + thick * 0.55))
        self.k.add("tie", strip(pts, halves, thick), P, "under", fuse=False)
        self.k.add("knot", E((0, knot_y, self.front(on, knot_y, knot) + thick), (knot, knot * 0.95, knot * 0.62), deform=boxy(3), sub=3), SHADE,
                   "under", fuse=False)

    def hood(self, at, bone, wide=1.0, thick=1.0, pouch=1.0):
        """
        A hood lying down (plan 47 · WD4), in the collar's place: at(a) is the middle of its roll at an angle round the
        neck from the front, where the roll is thin, to the back, where it is thick and falls into a pouch between the
        shoulders; its edge, a cord in the accent colour, runs along the top of the roll, and the inside past it is darker.
        """
        n = 24
        behind = lambda a: 0.5 - 0.5 * math.cos(a)
        th = lambda a: (0.017 + 0.021 * behind(a) ** 1.3) * thick
        ang = [2 * math.pi * i / n for i in range(n + 1)]
        self.add("roll", T([at(a) for a in ang], [th(a) for a in ang], seg=14, per=2), P, bone)
        back = at(math.pi)
        def fall(Vb):
            # Flat against the back, narrower at its foot
            Vb = Vb.copy()
            Vb[:, 0] *= 1 - 0.28 * np.clip(-Vb[:, 2], 0, 1)
            return Vb
        self.add("pouch", E(back + V((0, -0.05, -0.004)) * pouch, V((0.088, 0.074, 0.036)) * pouch * (wide, 1, 1), pitch=0.14, deform=fall, sub=4), P, bone)
        # The edge stands on the roll's top, a little to its outside
        def edge(a):
            p = at(a); out = unit(math.sin(a), 0, math.cos(a))
            return p + np.array(out) * th(a) * 0.45 + (0, th(a) * 0.86, 0)
        mid = np.mean([at(a) for a in ang[:-1]], axis=0)
        ring = np.array([edge(a) for a in ang[:-1]])
        def within(Q):
            # Inside the edge, seen from above, and over the roll's middle
            az = np.arctan2(Q[:, 0] - mid[0], Q[:, 2] - mid[2]) % (2 * math.pi)
            r = np.hypot(Q[:, 0] - mid[0], Q[:, 2] - mid[2])
            rr = np.interp(az, ang[:-1] + [2 * math.pi], np.append(np.hypot(ring[:, 0] - mid[0], ring[:, 2] - mid[2]), math.hypot(ring[0, 0] - mid[0], ring[0, 2] - mid[2])))
            yy = np.interp(az, ang[:-1] + [2 * math.pi], np.append(ring[:, 1], ring[0, 1]))
            return inside(r - rr, 0.003) * (Q[:, 1] > yy - 0.03)
        self.paint(within, SHADE)
        self.add("edge", T([edge(a) for a in ang], [0.0085 * thick] * (n + 1), seg=8, per=2), A, bone, fuse=False)

    def cords(self, on, x, high, low, r):
        """Two cords hanging down the front of a hoodie already made, each with a knot at its end."""
        ys = np.linspace(high, low, 5)
        pts = [(x + 0.06 * (high - y), y, self.front(on, y, x + 0.01) + r * 0.5) for y in ys]
        self.add("cord", T(pts, [r] * 5, seg=8, per=2), P, "under", fuse=False, mirror=True)
        self.add("knot", E(pts[-1], (r * 1.5, r * 2.0, r * 1.5), sub=2), P, "under", fuse=False, mirror=True)

    def zip(self, on, high, low, half, thick):
        """A zip down the front of a coat already made, with a pale pull near its top."""
        ys = np.linspace(high, low, 14)
        self.k.add("zip", strip([(0, y, self.front(on, y, half) + thick * 0.3) for y in ys], [half] * 14, thick), P, "under", fuse=False)
        y = high - 0.1 * (high - low)
        self.k.add("pull", E((0, y, self.front(on, y, half) + thick * 1.1), (half * 1.1, half * 2.0, thick), sub=2), W * 0.82, "under", fuse=False)

    def buttons(self, on, x, ys, r, lift=0.0):
        """Pairs of buttons down the front of a coat already made, going as its cloth does; lift: over what else lies on it there (a lapel)."""
        for i, y in enumerate(ys):
            Pb = self.k.surfaces[on][0]
            near = Pb[(np.abs(Pb[:, 0] - x) < r * 1.2) & (np.abs(Pb[:, 2] - y) < r * 1.2)]
            z = float((-near[:, 1]).max()) if len(near) else self.front(on, y, x)
            self.k.add(f"btn{i}", E((x, y, z + r * 0.2 + lift), (r, r, r * 0.62), sub=2), P, "laid", fuse=False, mirror=True)

    def decal(self, c, n, half, zone, up=(0, 1, 0), **kw):
        self.k.decal(B(c), B(n), half, zone, up=B(up), **kw)

    def piece(self, name, tint, hides="", colours="zones", cut=None, surface=None, voxel=None, smooth=3):
        cutb = None
        if cut is not None:
            cutb = lambda Pb: cut(np.stack([Pb[:, 0], Pb[:, 2], -Pb[:, 1]], axis=1))
        self.k.build(voxel=voxel or self.voxel, smooth=smooth, name=name,
                     props={"colours": colours, "tint": tint, "hides": hides}, cut=cutb, surface=surface)
        self.made.append(name)

    def export(self, out):
        self.k.export(out)
        print("PEOPLE:", self.build, len(self.made), "pieces")
