# Lupodac's Tale Form (plan 46 · CP12b, the tale of the Dacian wolf-standard, the draco carried before the host):
# Lupodac's own sculpt (lupodac.py, untouched, run through variant()) as the standard's wolf:
#   blender --background --factory-startup --python sculpts/lupodactale.py -- <the export's Lupodac-Tale.glb> <out.glb>
#
# The brief (CP12b): a draco banner on a pole; the mane a crimson war cloak. So: every fall of the dark mane turned to
# crimson, light and deep by turns as the base has it; a leather girth bound over it behind the shoulders, edged with
# bronze, with a socket on its near side; and out of the socket a dark pole rising up and back with the draco on its
# head: a bronze wolf's head, jaws open, crested, and behind it the windsock of the standard streaming back in bands of
# crimson and bone white to a torn end. The girth is laid over the base's own mane wherever that hangs (rays cast at it),
# and the pole stands on the girth, so both follow the base. The face and eyes are the base's to the digit (its KIT:
# eyes.* lines). The form's export has the species' skeleton unchanged.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from sculptkit import variant, args, sibling, tube, ell, outward, spline, srgb, unit

lu, base = sibling("lupling"), sibling("lupodac")
joined, spike, lick, loft = lu.joined, lu.spike, lu.lick, lu.loft

CRIMSON, CRIMSON2, POLE, LEATHER = "#A3212E", "#701520", "#3A2A1E", "#6B4526"
BRONZE, BRONZE2, CLOTH, WHITE, TOOTH, EYE = "#C9923F", "#8E5E28", "#B02432", "#EFE6D2", "#F4F1E8", "#2A1A12"
GIRTH, WIDE = np.array((0.0, 0.012, 0.4)), 0.042                          # the girth's middle, behind the forelegs, and its width
SOCKET, LEAN, REACH = 34, unit(0.12, 0.34, 0.93), 0.38                    # where round the girth the pole stands (degrees to +X from the top), its way, its length


def girth(k):
    """How far out the mane and the body stand round the girth's middle, smoothed: angles from the top toward +X, radii."""
    V, F, o = [], [], 0
    for p in k.parts:
        if p["bone"] in ("body", "head") and p["name"].startswith(("mane", "ruffle", "withers", "trunk")) and not p["carve"]:
            V += [tuple(v) for v in p["V"]]; F += [[i + o for i in f] for f in p["F"]]; o = len(V)
    tree = BVHTree.FromPolygons(V, F); A = np.radians(np.arange(0, 360, 7.5)); R = []
    for a in A:
        d = np.array((math.sin(a), 0, math.cos(a))); r = 0.07
        for y in (-0.5, 0, 0.5):
            c = GIRTH + (0, y * WIDE, 0); h = tree.ray_cast(Vector(c + d * 0.4), Vector(-d))[0]
            if h is not None:
                r = max(r, min((np.array(h) - c) @ d, 0.21))
        R.append(r)
    R = np.array(R); R = np.max([np.roll(R, i) for i in (-1, 0, 1)], 0)                    # over the points, not between them
    for _ in range(4):
        R = (np.roll(R, 1) + 2 * R + np.roll(R, -1)) / 4
    return A, R + 0.004


def band(A, R, y0, y1, thick):
    """A closed strap round the girth from y0 to y1 across it, its outer edges eased."""
    n = len(A); D = np.stack([np.sin(A), 0 * A, np.cos(A)], 1); m = 0.2 * (y1 - y0)
    prof = [(y0, -thick), (y0, 0.4 * thick), (y0 + m, thick), (y1 - m, thick), (y1, 0.4 * thick), (y1, -thick)]
    V = np.vstack([GIRTH + D * (R + t)[:, None] + (0, y, 0) for y, t in prof]); q = len(prof)
    F = [[a * n + i, a * n + (i + 1) % n, (a + 1) % q * n + (i + 1) % n, (a + 1) % q * n + i] for a in range(q) for i in range(n)]
    c = V[F[2 * n]].mean(0) - GIRTH; N = np.cross(V[F[2 * n][1]] - V[F[2 * n][0]], V[F[2 * n][2]] - V[F[2 * n][1]])     # its outer face must look out
    return V, F if N @ c > 0 else [f[::-1] for f in F]


def pipe(P, r, seg=14):
    """A sleeve of cloth through places P, radii r, closed at both ends."""
    P, V = np.array(P, float), []; T = np.gradient(P, axis=0)
    for p, t, q in zip(P, T, r):
        t = unit(*t); a = unit(*np.cross(t, (1.0, 0, 0.0))); b = np.cross(t, a)
        V += [p + (a * math.cos(w) + b * math.sin(w)) * q for w in np.linspace(0, 2 * math.pi, seg, endpoint=False)]
    n = len(P); F = [[i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j] for i in range(n - 1) for j in range(seg)]
    return outward((np.array(V), F + [list(range(seg))[::-1], list(range((n - 1) * seg, n * seg))]))


def draco(k, h, g):
    """The standard's head at h, g its measure, looking ahead: skull and snout in one, the jaw dropped, teeth, eyes, a crest."""
    at = lambda *p: h + np.array(p) * g
    head = [loft([(at(0, 0.7, 0.05), 0.62 * g, 0.6 * g, 0.58 * g), (at(0, 0.1, 0.12), 0.86 * g, 0.62 * g, 0.72 * g), (at(0, -0.6, 0.08), 0.68 * g, 0.36 * g, 0.62 * g), (at(0, -1.2, 0.02), 0.42 * g, 0.22 * g, 0.36 * g), (at(0, -2.0, 0.06), 0.34 * g, 0.18 * g, 0.28 * g)], (0, 0, 1), per=3, seg=16),
            loft([(at(0, 0.1, -0.42), 0.6 * g, 0.24 * g, 0.24 * g), (at(0, -0.7, -0.78), 0.42 * g, 0.18 * g, 0.16 * g), (at(0, -1.5, -1.12), 0.27 * g, 0.13 * g, 0.12 * g)], (0, 0, 1), per=3, seg=14)]
    for s in (1, -1):
        head.append(spike(at(0.55 * s, 0.25, 0.55), (0.45 * s, 0.75, 1), 1.35 * g, 0.36 * g, 0.16 * g, side=(1, 0, 0)))
        head.append(ell(at(0.52 * s, -0.42, 0.56), np.array((0.26, 0.34, 0.12)) * g, rot=(-18, 20 * s, 0), sub=2))
        head.append(spike(at(0.6 * s, 0.35, -0.2), (0.7 * s, 1, -0.35), 0.9 * g, 0.28 * g, 0.14 * g))
    for i, (y, z, L) in enumerate(((-0.25, 0.7, 0.7), (0.2, 0.78, 0.95), (0.62, 0.6, 0.9))):
        head.append(spike(at(0, y, z), (0, 1, 0.75), L * g, 0.14 * g, 0.26 * g, side=(1, 0, 0)))
    k.add("tdraco", joined(head), BRONZE, "body", fuse=False, surface="metal")
    teeth = [spike(at(x * s, y, z), (0, -0.05, w), L * g, 0.09 * g, 0.075 * g) for s in (1, -1) for x, y, z, w, L in
             ((0.26, -1.85, -0.02, -1, 0.42), (0.33, -1.45, -0.08, -1, 0.26), (0.38, -1.1, -0.1, -1, 0.24), (0.18, -1.45, -1.0, 1, 0.4), (0.28, -1.05, -0.86, 1, 0.24))]
    k.add("tteeth", joined(teeth), TOOTH, "body", fuse=False, surface="shell")
    k.add("tdracoeye", joined([ell(at(0.6 * s, -0.5, 0.36), np.array((0.13, 0.26, 0.14)) * g, rot=(-18, 0, 0), sub=2) for s in (1, -1)]), EYE, "body", fuse=False)
    # the collar the cloth is sewn to
    k.add("tcollar", pipe([at(0, 0.55, 0.04), at(0, 0.95, 0.0)], [0.84 * g, 0.84 * g]), BRONZE2, "body", fuse=False, surface="metal")


def own(k):
    deep = srgb(base.MANE2)
    for p in k.parts:
        if p["name"].startswith(("mane", "ruffle", "withers")):
            p["color"] = srgb(CRIMSON2 if np.abs(np.array(p["color"]) - deep).max() < 1e-4 else CRIMSON)
    A, R = girth(k); e = WIDE / 2
    k.add("tgirth", band(A, R, -e, e, 0.007), LEATHER, "body", fuse=False, surface="leather")
    for i, s in enumerate((-1, 1)):
        k.add(f"tedge{i}", band(A, R + 0.002, s * e - 0.0055, s * e + 0.0055, 0.0085), BRONZE, "body", fuse=False, surface="metal")
    # the socket on the girth and the pole in it
    a = math.radians(SOCKET); r = np.interp(SOCKET, np.degrees(A), R); foot = GIRTH + np.array((math.sin(a), 0, math.cos(a))) * (r + 0.016)
    k.add("tsocket", tube([foot - LEAN * 0.035, foot + LEAN * 0.05], [0.021, 0.025], seg=12, per=2), BRONZE, "body", fuse=False, surface="metal")
    top = foot + LEAN * REACH; g = 0.05
    k.add("tpole", tube([foot, top], [0.0135, 0.012], seg=10, per=2), POLE, "body", fuse=False, surface="shell")
    k.add("tknob", ell(top - LEAN * 0.045, (0.021, 0.021, 0.014), sub=2), BRONZE2, "body", fuse=False, surface="metal")
    h = top + (0, -0.005, 0.03)
    draco(k, h, g)
    # the windsock, sewn of six sleeves, each let into the one before it, on the wind
    n = 6; t = np.linspace(0, 1, n * 3 + 1)
    P = h + np.stack([0.035 * np.sin(t * 5.2) * t ** 0.5, 0.035 + 0.37 * t, -0.115 * t - 0.034 * np.sin(t * 6.0)], 1)
    W = np.interp(t, (0, 0.2, 0.5, 0.8, 1), (0.037, 0.045, 0.041, 0.028, 0.02))
    for j in range(n):
        i = slice(3 * j, 3 * j + 4); k.add(f"tsock{j}", pipe(P[i], W[i] * np.linspace(1.0, 1.13, 4)), CLOTH if j % 2 == 0 else WHITE, "body", fuse=False, surface="cloth")
    for i, (x, z, L) in enumerate(((0.35, 0.25, 0.12), (-0.25, -0.1, 0.15), (0.1, -0.5, 0.11))):
        q = P[-1] - (0, 0.012, 0)
        k.add(f"trag{i}", lick([q, q + np.array((x * 0.25, 0.33, z * 0.2)) * L, q + np.array((x * 0.7, 0.68, z * 0.9 + 0.1)) * L, q + np.array((x, 1.0, z)) * L], [0.014, 0.017, 0.013, 0.002], (1, 0, 0.2), 0.4), CLOTH, "body", fuse=False, surface="cloth")


if __name__ == "__main__":
    src, out = args()
    variant("lupodac", "lupodac", src, out, recolor={}, own=own)
