# Covoras sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/covoras.py -- <the export's Covoras.glb> <out.glb>
#
# Carpathia's woven rug (No. 10209, Normal), from its picture (docs/art/reference/gemini/carpathia/10209-Covoras.jpg)
# and its brief (CP-dex-4b-towns-more.md, "209. Covoras: a woven rug"): a small flat runner of woven wool, cream with a
# border of a black band and a red stripe all round, and down its field a file of stepped red diamonds, each with a
# black ring, a cream diamond and a black heart. It crawls like a caterpillar: one tall hump in its middle, a small one
# at its front end where two round dark eyes, set in red almonds of the weave, peek out; tassel feet all along both
# long edges, hanging from the humps and splayed on the ground; long fringes at both ends.
# The rug is woven through: the pattern is the same on its underside (a kilim's), which the hump's inside shows.
#
# Skeleton: root, body (0, 0.038, 0.187) at the hump's top, seg1 (0, -0.091, 0.064) and seg2 (0, 0.121, 0.114) on its
# two slopes, head (0, -0.3, 0.024) and tail (0, 0.3, 0.024) at the two ends. The rug is cut into five lengths, each
# on the bone it lies over; the end fringes go with head and tail, the tassels with the length they hang from.
#
# The first of its line (Covoras, Covoron): the palette, the rug as a woven sheet on a path, its border, its stepped
# diamonds, its tassels and fringes and its eye are here, and covoron.py grows from them through sibling("covoras").
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils.kdtree import KDTree
from sculptkit import Kit, ell, tube, sheet, lathe, outward, srgb, inside, smoothstep, unit, eye_look, args

# --- the line's palette (sampled from the pictures) -------------------------------------------------------------------
CREAM, RED, BLACK = "#E2D3BF", "#A43E36", "#2E1C16"
FRINGE, FRINGE_DK = "#D2C3AE", "#B8A792"
WHITE, IRIS, PUPIL = "#F6F0E6", "#4A2216", "#140906"


# --- the rug: a woven sheet laid along a path in the Y-Z plane --------------------------------------------------------
def spline(pts, per=40):
    """A Catmull-Rom curve through (y, z) points, sampled finely."""
    p = np.array(pts, float)
    ext = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    out = []
    for i in range(len(p) - 1):
        p0, p1, p2, p3 = ext[i], ext[i + 1], ext[i + 2], ext[i + 3]
        for j in range(per):
            t = j / per
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t
                              + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    out.append(p[-1])
    return np.array(out)


class Rug:
    """A rug's middle surface: a path from its front end (-Y) to its back end, `half` wide either side of x = 0."""

    def __init__(self, pts, half, thick):
        P = spline(pts)
        seg = np.linalg.norm(np.diff(P, axis=0), axis=1)
        S = np.concatenate([[0], np.cumsum(seg)])
        self.L = float(S[-1])
        # resampled evenly along its length
        self.s = np.linspace(0, self.L, 1500)
        self.yz = np.stack([np.interp(self.s, S, P[:, 0]), np.interp(self.s, S, P[:, 1])], 1)
        T = np.gradient(self.yz, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
        self.T = T
        self.N = np.stack([-T[:, 1], T[:, 0]], 1)       # the top side's normal (up where the rug lies flat)
        self.half, self.thick = half, thick
        self.kd = KDTree(len(self.s))
        for i, (y, z) in enumerate(self.yz.tolist()):
            self.kd.insert((0.0, y, z), i)
        self.kd.balance()
        self._cache = None

    def _i(self, s):
        return int(np.clip(round(s / self.L * (len(self.s) - 1)), 0, len(self.s) - 1))

    def mid(self, s, x=0.0):
        i = self._i(s)
        return np.array([x, self.yz[i, 0], self.yz[i, 1]])

    def top(self, s, x=0.0):
        """A point on the rug's top face, and the top's normal there."""
        i = self._i(s)
        n = np.array([0, self.N[i, 0], self.N[i, 1]])
        return self.mid(s, x) + n * self.thick / 2, n

    def along(self, s):
        i = self._i(s)
        return np.array([0, self.T[i, 0], self.T[i, 1]])

    def normal(self, s):
        i = self._i(s)
        return np.array([0, self.N[i, 0], self.N[i, 1]])

    def coords(self, P):
        """Each point's length along the rug and its place across it (cached for the paints of one build)."""
        if self._cache is not None and self._cache[0] is P:
            return self._cache[1]
        s = np.array([self.s[self.kd.find((0.0, p[1], p[2]))[1]] for p in P.tolist()])
        res = (s, P[:, 0])
        self._cache = (P, res)
        return res

    def piece(self, s0, s1, nu=34, per=0.004):
        """The woven sheet from s0 to s1, thick: a closed shape to fuse."""
        nv = max(4, int((s1 - s0) / per) + 1)
        half, S, YZ = self.half, self.s, self.yz
        def at(u, v):
            x = (u * 2 - 1) * half
            s = s0 + (s1 - s0) * v
            y = np.interp(s, S, YZ[:, 0]); z = np.interp(s, S, YZ[:, 1])
            return np.stack([x, y, z], -1)
        return sheet(at, nu, nv, self.thick)


def lay_rug(k, rug, cuts, colour=CREAM):
    """The rug in lengths, each on its bone: cuts are (from, to, bone) in its length, overlapping a little."""
    for j, (s0, s1, bone) in enumerate(cuts):
        k.add(f"rug{j}", rug.piece(max(0.0, s0 - 0.01), min(rug.L, s1 + 0.01)), colour, bone, surface="cloth")


def edge_distance(rug, s, x):
    return np.minimum(np.minimum(rug.half - np.abs(x), s), rug.L - s)


def border(k, rug, g=1.0, edge=0.0025):
    """The border all round: a cream edge, a black band, a thin cream line and a red stripe inside it."""
    def band(d0, d1):
        def m(P):
            s, x = rug.coords(P)
            d = edge_distance(rug, s, x)
            return inside(d0 - d, edge) * inside(d - d1, edge)
        return m
    k.paint(band(0.010 * g, 0.020 * g), BLACK)
    k.paint(band(0.024 * g, 0.034 * g), RED)


def stepped(v, step):
    return np.floor(v / step + 0.5) * step


def diamond(k, rug, sc, xc, a, b, rings, step=0.01, edge=0.0025):
    """
    A stepped diamond woven into the field at sc along the rug, xc across: a half-length a and a half-width b, and its
    rings from the outside in, (share of the whole at which the ring begins, colour), each inside the last.
    """
    def ring(m0):
        def m(P):
            s, x = rug.coords(P)
            ds, dx = stepped(np.abs(s - sc), step), stepped(np.abs(x - xc), step)
            return inside(ds / a + dx / b - m0, edge / min(a, b))
        return m
    for m0, col in rings:
        k.paint(ring(m0), col)


DIAMOND_RINGS = [(1.0, RED), (0.74, BLACK), (0.5, CREAM), (0.24, BLACK)]


def tassel(k, name, root, d, bone, length, r, colour=FRINGE, knot=FRINGE_DK):
    """A tassel: a knot where it is tied to the rug's edge and a tuft flaring a little to its cut end."""
    d = unit(*d)
    prof = [(0, 0), (0.75 * r, 0.04 * length), (1.0 * r, 0.16 * length), (0.62 * r, 0.3 * length),
            (0.82 * r, 0.55 * length), (1.08 * r, 0.9 * length), (0.9 * r, length), (0, length)]
    k.add(name, lathe(np.array(root, float) - d * 0.004, d, prof, seg=12), colour, bone, fuse=False, surface="cloth")
    k.add(name + "k", outward(ell(np.array(root, float) + d * 0.2 * length, (1.05 * r, 1.05 * r, 1.05 * r), sub=2)), knot,
          bone, fuse=False, surface="cloth")


def edge_tassels(k, rug, bone_of, every, length, r, hang=0.035, g=1.0):
    """Tassel feet all along both long edges: hanging straight down where the edge is raised, splayed on the ground."""
    n = 0
    for s in np.arange(every * 0.9, rug.L - every * 0.5, every):
        for side in (1, -1):
            e = rug.mid(s, side * (rug.half - 0.003 * g))
            if e[2] > hang:
                d = (side * 0.18, 0, -1)
                ln = min(length, e[2] - 0.004 * g)
            else:
                d = (side, 0, -0.02)
                ln = length * 0.85
            tassel(k, f"tassel{n}", e, d, bone_of(e[1]), ln, r)
            n += 1


def end_fringe(k, rug, front, n, length, r, bone, spread=0.2, curl=0.0, lift=0.0, g=1.0, name="fringe"):
    """Long fringes from one end of the rug, fanned out a little, each tied in a knot at the edge."""
    s = 0.0 if front else rug.L
    t = -rug.along(s) if front else rug.along(s)
    for j in range(n):
        x = (j / (n - 1) * 2 - 1) * (rug.half - 0.012 * g)
        e = rug.mid(s, x) - t * 0.004 * g
        out = unit(*(t + np.array([spread * x / rug.half, 0, 0])))
        wav = 0.006 * g * math.sin(j * 2.3)
        pts = [e, e + out * length * 0.35 + np.array([wav, 0, lift * 0.3]),
               e + out * length * 0.7 + np.array([-wav, 0, lift * 0.6]),
               e + out * length + np.array([wav * 1.5, 0, lift + curl])]
        pts = np.array(pts)
        pts[:, 2] = np.maximum(pts[:, 2], r * 1.05)
        k.add(f"{name}{j}", outward(tube(pts, [r * 1.1, r, r * 0.9, r * 0.8], seg=10, per=5)), FRINGE, bone,
              fuse=False, surface="cloth")
        k.add(f"{name}{j}k", outward(ell(e + out * 0.006 * g, (r * 1.6, r * 1.6, r * 1.6), sub=2)), FRINGE_DK, bone,
              fuse=False, surface="cloth")


def eye_open(lid=RED, half_shut=0.0):
    """An eye woven into the rug: a red almond round a white with a large dark iris, a solid pupil and a catch-light;
    half_shut lowers a red lid over its top with a dark lash line under it (Covoron's calm eyes)."""
    cl, cw, ci, cp = srgb(lid), srgb(WHITE), srgb(IRIS), srgb(PUPIL)
    ink = srgb(BLACK)
    def look(u, v):
        c = np.tile(cl, (len(u), 1))
        white = (u / 0.84) ** 2 + (v / 0.74) ** 2 < 1
        c[white] = cw
        c[white & ((u ** 2 + (v + 0.04) ** 2) < 0.56 ** 2)] = ci
        c[white & ((u ** 2 + (v + 0.04) ** 2) < 0.3 ** 2)] = cp
        c[((u - 0.2) ** 2 + (v - 0.2) ** 2) < 0.15 ** 2] = cw
        if half_shut:
            edge = 0.74 - 1.48 * half_shut + 0.12 * (1 - u * u)
            c[white & (v > edge)] = cl
            c[white & (np.abs(v - edge) < 0.13)] = ink
        return c
    return look


def lay_eyes(k, rug, s, xs, half, lid=RED, half_shut=0.0, eps=0.0022):
    """The eyes on the rug's top at s along it: one patch each at the places xs across, +u outward."""
    look = eye_open(lid, half_shut)
    lc, ink = srgb(lid), srgb(BLACK)
    def lay(state):
        for x in xs:
            c, n = rug.top(s, x)
            f = eye_look(state, look, lc, ink, line=0.16)
            if x < 0:
                f = (lambda g: (lambda u, v: g(-u, v)))(f)
            k.decal(c, n, half, f, up=rug.along(s), eps=eps, rings=20, segs=56)
    return lay


def board(k):
    """The game's board check on the built body: the span it shows at the board's turn against its square."""
    V = np.array([v.co[:] for v in k.ob.data.vertices])
    a = math.radians(31.5)
    proj = V[:, 0] * math.cos(a) + V[:, 1] * math.sin(a)
    h, w, l = V[:, 2].max(), np.ptp(V[:, 0]), np.ptp(V[:, 1])
    sq = 1.3 * max(h, 0.85 * max(w, l))
    print("KIT: board: shows %.3f in a square of %.3f (%.2f); four corners %.3f (%.2f)"
          % (np.ptp(proj), sq, np.ptp(proj) / sq, 0.853 * w + 0.522 * l, (0.853 * w + 0.522 * l) / sq))


# --- Covoras ----------------------------------------------------------------------------------------------------------
HALF, THICK = 0.115, 0.015
PATH = [(-0.322, 0.0085), (-0.29, 0.012), (-0.258, 0.042), (-0.228, 0.064), (-0.198, 0.05), (-0.165, 0.016),
        (-0.125, 0.022), (-0.085, 0.085), (-0.045, 0.158), (0.02, 0.19), (0.085, 0.165), (0.13, 0.095),
        (0.165, 0.03), (0.205, 0.0095), (0.26, 0.0085), (0.322, 0.0085)]


def bone_by_y(y):
    if y < -0.205:
        return "head"
    if y < -0.04:
        return "seg1"
    if y < 0.085:
        return "body"
    if y < 0.2:
        return "seg2"
    return "tail"


# Covoras's own weave (only covoras() reads these: Covoron's build takes nothing of them)
OWN_FIELD = "#8C332E"
OWN_RINGS = [(1.0, BLACK), (0.72, CREAM), (0.32, RED)]


def covoras(src, dest):
    k = Kit(src, coat="cloth")
    rug = Rug(PATH, HALF, THICK)
    # the lengths, by the bone each lies over
    cuts, s0 = [], 0.0
    edges = np.linspace(0, rug.L, 13)
    for a, b in zip(edges[:-1], edges[1:]):
        cuts.append((a, b, bone_by_y(rug.mid((a + b) / 2)[1])))
    lay_rug(k, rug, cuts)

    # the weave: the border round (a cream edge, a black band, a cream line), the field in the line's deep red, and
    # down it a file of diamonds, each a black ring, a cream diamond and a red heart (Covoron's field is this red)
    border(k, rug)
    def field(P):
        s, x = rug.coords(P)
        return inside(0.04 - edge_distance(rug, s, x), 0.0025)
    k.paint(field, OWN_FIELD)
    for sc in np.arange(0.235, rug.L - 0.09, 0.158):
        diamond(k, rug, sc, 0.0, 0.074, 0.074, OWN_RINGS)
    # a small black diamond between the eyes on the head's hump, tying them into the weave
    eye_s = 0.072
    diamond(k, rug, eye_s + 0.002, 0.0, 0.02, 0.016, [(1.0, BLACK)], step=0.006)

    # tassel feet along both edges, fringes at the ends
    edge_tassels(k, rug, bone_by_y, 0.052, 0.034, 0.0062)
    end_fringe(k, rug, True, 8, 0.05, 0.0038, "head", spread=0.35)
    end_fringe(k, rug, False, 8, 0.05, 0.0038, "tail", spread=0.35, name="rfringe")

    k.build(voxel=0.003, smooth=3, band=0.004, wband=0.05)
    board(k)
    k.eye_states(lay_eyes(k, rug, eye_s, (0.046, -0.046), (0.025, 0.021), lid=CREAM))
    k.export(dest)


if __name__ == "__main__":
    covoras(*args())
