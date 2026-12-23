# Lickolossus (No. 2463 of our own, grown from Lickilicky) sculpted from nothing on the skeleton and clips of the game's
# own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/lickolossus.py -- <the export's Lickolossus.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/sinnoh/2463-Lickolossus.jpg): Lickilicky grown into a hill: a pear of a
# body on two fat legs, a dome of a head with a cream comb over its crown, small dark eyes far apart, and out of a wide
# open mouth a tongue as thick as an arm that folds over its breast, goes up over one shoulder, down across the back,
# twice round the belly and up over the other shoulder to end under its own fold; a cream bib with a point at each side,
# a cream belly banded with yellow, white nails, a great tail that rises to a hook.
# For others: Round (places on a fused trunk by degrees round it and height, or seen from ahead), poly (a polygon's
# signed distance, for paint).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, unit, boxy, spline, outward, eye_look, sibling, args

Bird = sibling("glacirune").Bird; steady = sibling("tripluma").steady
cutout = sibling("totemsight").cutout; build_worn = sibling("scimitail").build_worn

PINK, PINK2, DEEP = "#F4A6B2", "#F9BCC4", "#D98A98"
TONGUE, TONGUE2, FOLD = "#E27C7C", "#EE9A96", "#B4545A"
CREAM, CREAM2, YELLOW, YELLOW2 = "#F6E9BA", "#E9D79C", "#F8CF62", "#EDB648"
MOUTH, EYE, NAIL = "#5E2A30", "#33141E", "#F6F4F0"


class Round:
    """Places on a fused surface (tree): about(a, z) degrees round from the front toward +X, front(x, z) seen from ahead."""

    def __init__(self, tree, y=0.0):
        self.tree, self.y = tree, y

    def cast(self, o, d, h):
        q = self.tree.ray_cast(Vector(o), Vector(d)); d = np.array(d)
        if q[0] is None:
            return np.array(o) + d * 0.3
        n = np.array(q[1]); n = n if n @ d < 0 else -n
        return np.array(q[0]) + n * h

    def about(self, u, v, l):
        out = []
        for a, z, h in zip(np.ravel(u), np.ravel(v), np.ravel(l)):
            r = math.radians(a); o = np.array([math.sin(r), -math.cos(r), 0])
            out.append(self.cast(np.array([0, self.y, z]) + o * 0.6, -o, h))
        return np.array(out)

    def front(self, u, v, l):
        return np.array([self.cast((x, -0.9, z), (0, 1.0, 0), h) for x, z, h in zip(np.ravel(u), np.ravel(v), np.ravel(l))])


def poly(P2, pts):
    """The signed distance (below nought inside) of points (N x 2) from a polygon of any shape."""
    A = np.array(pts, float); B = np.roll(A, -1, 0); P2 = np.asarray(P2, float); best = np.full(len(P2), 9.0); odd = np.zeros(len(P2), bool)
    for a, b in zip(A, B):
        e = b - a; w = P2 - a; t = np.clip((w @ e) / (e @ e), 0, 1); best = np.minimum(best, np.linalg.norm(w - t[:, None] * e, axis=1))
        c = (a[1] > P2[:, 1]) != (b[1] > P2[:, 1])
        with np.errstate(divide="ignore", invalid="ignore"):
            odd ^= c & (P2[:, 0] < (b[0] - a[0]) * (P2[:, 1] - a[1]) / (b[1] - a[1]) + a[0])
    return np.where(odd, -best, best)


def flat_tube(pts, wide, deep, seg=22):
    """A tube whose section is wide across the model and deep square to that: a tongue."""
    from sculptkit import frames
    P = spline(pts, per=8); m = len(P); w, d = (np.interp(np.linspace(0, 1, m), np.linspace(0, 1, len(q)), q) for q in (wide, deep)); T, A, B = frames(P, face=(1, 0, 0))
    ang = np.linspace(0, 2 * math.pi, seg, endpoint=False); V = [P[0] - T[0] * d[0] * 0.8]
    for i, g in [(0, 0.7)] + [(i, 1.0) for i in range(m)] + [(m - 1, 0.7)]:
        o = 0 if g == 1 else (-1 if i == 0 else 1) * d[i] * 0.6
        V += [P[i] + T[i] * o + B[i] * w[i] * g * math.cos(h) + A[i] * d[i] * g * math.sin(h) for h in ang]
    V.append(P[-1] + T[-1] * d[-1] * 0.8); n = m + 2; e = len(V) - 1
    F = [[1 + i * seg + j, 1 + i * seg + (j + 1) % seg, 1 + (i + 1) * seg + (j + 1) % seg, 1 + (i + 1) * seg + j] for i in range(n - 1) for j in range(seg)]
    F += [[0, 1 + (j + 1) % seg, 1 + j] for j in range(seg)] + [[e, 1 + (n - 1) * seg + j, 1 + (n - 1) * seg + (j + 1) % seg] for j in range(seg)]
    return outward((np.array(V), F))


HC, HR = np.array([0, -0.035, 0.795]), np.array([0.158, 0.155, 0.128])


def add_body(k):
    k.add("belly", ell((0, 0.0, 0.375), (0.3, 0.268, 0.262), deform=boxy(2.1)), PINK, "body")
    k.add("chest", ell((0, 0.01, 0.55), (0.232, 0.205, 0.175)), PINK, "body")
    k.add("nape", ell((0, 0.02, 0.685), (0.145, 0.135, 0.09)), PINK, "head")
    # the head: a dome, the lip standing out over the mouth, broad jowls and a jaw let down
    k.add("head", ell(HC, HR), PINK, "head")
    k.add("snout", ell((0, -0.145, 0.8), (0.112, 0.082, 0.046)), PINK, "head")
    k.add("jowl", ell((0.085, -0.055, 0.735), (0.085, 0.115, 0.078)), PINK, "head", mirror=True)
    k.add("jaw", ell((0, -0.115, 0.688), (0.125, 0.092, 0.042)), PINK, "head")
    k.add("gape", ell((0, -0.2, 0.749), (0.098, 0.098, 0.036), deform=boxy(2.5)), MOUTH, "head", carve=True)
    # legs: fat haunches, a stub of shin, a broad foot
    k.add("thigh", ell((0.165, -0.025, 0.195), (0.128, 0.142, 0.158)), PINK, "leg{s}", mirror=True)
    k.add("shin", tube([(0.172, -0.03, 0.17), (0.174, -0.035, 0.095)], [0.106, 0.09]), PINK, "leg{s}", mirror=True)
    k.add("foot", ell((0.176, -0.078, 0.042), (0.096, 0.112, 0.043), deform=boxy(2.3)), PINK, "leg{s}", mirror=True)
    for i, (dx, y) in enumerate(((-0.055, -0.168), (0.002, -0.186), (0.06, -0.17))):
        k.add(f"toe{i}", ell((0.176 + dx, y, 0.026), (0.026, 0.028, 0.025), deform=boxy(2.4), sub=3), NAIL, "leg{s}", fuse=False, mirror=True, surface="shell")
    # the tail: as thick as a leg, out behind to +X, then up to a hook
    k.add("tail", tube([(0.0, 0.13, 0.22), (0.075, 0.27, 0.155), (0.185, 0.355, 0.165), (0.262, 0.392, 0.285), (0.272, 0.4, 0.43), (0.285, 0.41, 0.56), (0.34, 0.425, 0.665)],
                       [0.158, 0.146, 0.128, 0.105, 0.078, 0.053, 0.019], seg=20), PINK, "tail")


BIB = [(-0.2, 0.66), (0.2, 0.66), (0.235, 0.6), (0.232, 0.535), (0.205, 0.462), (0.172, 0.475), (0.115, 0.545), (0.0, 0.565), (-0.115, 0.545), (-0.172, 0.475), (-0.205, 0.462), (-0.232, 0.535), (-0.235, 0.6)]


def add_front(b, tree):
    """The banded belly: each band a piece of its own, bowed down as the belly is round."""
    k, on = b.k, Round(tree)
    half = lambda z: np.interp(z, [0.13, 0.165, 0.22, 0.3, 0.42, 0.55], [10, 23, 32, 35, 27, 17])
    sag = lambda a, z: z - 0.05 * (1 - (a / 35.0) ** 2) * np.interp(z, [0.15, 0.3, 0.55], [0.55, 1, 0.5])
    # z of the bands' lower edges, from the top down, cream and yellow in turn
    edges = [0.565, 0.522, 0.478, 0.44, 0.392, 0.352, 0.304, 0.266, 0.22, 0.187, 0.16]
    for i, (hi, lo) in enumerate(zip(edges, edges[1:])):
        up = [(half(hi) * u, sag(half(hi) * u, hi)) for u in np.linspace(-1, 1, 13)]
        dn = [(half(lo) * u, sag(half(lo) * u, lo)) for u in np.linspace(1, -1, 13)]
        at = lambda u, v, l: on.about(u, v, l)
        # degrees brought to the measure of the heights, so that no side is far longer than fine
        S = 180.0
        O = [(a / S, z) for a, z in up + dn]
        k.add(f"band{i}", cutout(lambda u, v, l: at(np.asarray(u) * S, v, l), O, 0.0032 + 0.0004 * (i % 2), 0.013, 0.02), (CREAM, YELLOW)[i % 2] if i < 6 else (CREAM2, YELLOW2)[i % 2], "body", fuse=False, surface="skin")


def add_bib(b, tree):
    """The bib's two points, each a piece of its own over the paint, for their edges."""
    on = Round(tree)
    for s in (1, -1):
        O = [(31 * s, 0.6), (57 * s, 0.607), (56.5 * s, 0.53), (52 * s, 0.462), (47 * s, 0.445), (42 * s, 0.462), (31 * s, 0.52)]
        b.k.add(f"bandpoint{s}", cutout(lambda u, v, l: on.about(np.asarray(u) * 180.0, v, l), [(a / 180.0, z) for a, z in O], 0.0036, 0.013, 0.022), CREAM, "body", fuse=False, surface="skin")


def add_tongue(b):
    """One rope of tongue in a mesh of its own: broad and flat in the mouth, round about the body."""
    k = b.k
    # out of the mouth, over and down, under, up over the +X shoulder, across the back, twice round, and up the other side
    main = [(0.0, -0.09, 0.735), (0.0, -0.19, 0.748), (-0.008, -0.285, 0.735), (-0.014, -0.338, 0.655), (0.0, -0.328, 0.572), (0.07, -0.288, 0.548), (0.15, -0.215, 0.6), (0.205, -0.1, 0.672), (0.185, 0.045, 0.7)]
    wide, deep = [0.066, 0.082, 0.085, 0.08, 0.066, 0.057, 0.055, 0.054, 0.052], [0.026, 0.031, 0.042, 0.05, 0.056, 0.057, 0.055, 0.054, 0.052]
    k.add("mouthful", flat_tube(main[:4], wide[:4], deep[:4]), TONGUE, "head")
    k.add("lick", flat_tube(main[2:], wide[2:], deep[2:]), TONGUE, "body")

    def ring(a, z, off):                                                                    # round the belly, a degrees from the front
        r = math.radians(a); e = math.sqrt(max(1 - ((z - 0.375) / 0.262) ** 2, 0.2))
        return np.array([math.sin(r) * (0.3 * e + off), -math.cos(r) * (0.268 * e + off), z])
    line = [np.array(main[-1]), np.array((0.08, 0.17, 0.655)), np.array((-0.06, 0.225, 0.565))]
    lap = [-165, -140, -110, -80, -50, -20, 0, 20, 50, 80, 110, 140, 170, 195, 220, 250, 280, 310, 340, 360, 380, 410, 440, 470, 500, 528, 546]
    zs = np.interp(lap, [-165, -110, 0, 110, 195, 250, 360, 470, 500, 528, 546], [0.485, 0.437, 0.397, 0.437, 0.43, 0.369, 0.33, 0.367, 0.366, 0.4, 0.468])
    fs = np.interp(lap, [470, 505, 528], [0.017, 0.03, 0.05])
    line += [ring(a, z, f) for a, z, f in zip(lap, zs, fs)]
    line += [np.array((-0.075, 0.255, 0.575)), np.array((-0.125, 0.18, 0.672)), np.array((-0.19, 0.03, 0.7)), np.array((-0.212, -0.09, 0.665)), np.array((-0.17, -0.2, 0.595)), np.array((-0.09, -0.262, 0.53)), np.array((-0.02, -0.275, 0.53))]
    k.add("rope", tube(line, [0.05, 0.045, 0.04] + [0.0375] * len(lap) + [0.041, 0.047, 0.053, 0.056, 0.058, 0.056, 0.05], seg=16, per=5), TONGUE, "body")
    # the furrow down its middle where it leaves the mouth, and light along its upper side
    L = spline([(0.0, -0.17, 0.778), (-0.01, -0.3, 0.775), (-0.024, -0.386, 0.68), (-0.026, -0.385, 0.62)], n=60)
    k.paint(lambda P: 0.85 * inside(np.sqrt(((P[:, None] - L[None]) ** 2).sum(2)).min(1) - 0.012, 0.006), FOLD)
    # and the cleft between the two turns
    turn = lambda P: np.degrees(np.arctan2(P[:, 0], -P[:, 1]))
    k.paint(lambda P: 0.8 * inside(np.abs(P[:, 2] - 0.3635 - 0.0395 * np.abs(turn(P)) / 110) - 0.005, 0.005) * (np.abs(turn(P)) < 138), FOLD, on=["rope"])
    # the comb: lobes over the crown from the brow back, in the same mesh though apart from the tongue
    for i, (y, z, r) in enumerate(((-0.105, 0.918, 0.038), (-0.07, 0.948, 0.04), (-0.02, 0.952, 0.043), (0.035, 0.935, 0.041), (0.082, 0.9, 0.039), (0.112, 0.852, 0.034), (0.122, 0.812, 0.025))):
        k.add(f"comb{i}", ell((0.0 + 0.012 * (i % 2), y, z), (0.031, r, r)), CREAM, "head", surface="hair")
    k.add("combroot", tube([(0, -0.1, 0.89), (0, -0.03, 0.918), (0, 0.045, 0.9), (0, 0.1, 0.84)], [0.028, 0.033, 0.032, 0.026]), CREAM, "head", surface="hair")
    comb = np.array([0.0, -0.01, 0.80])
    k.paint(lambda P: 0.7 * inside(np.linalg.norm(P - comb, axis=1) - 0.142, 0.014) * (P[:, 2] > 0.8) * (P[:, 1] > -0.2), CREAM2, on=["comb"])


def add_arms(b):
    k = b.k
    k.add("shoulder", ell((0.232, -0.01, 0.585), (0.082, 0.09, 0.09)), PINK, "arm{s}", mirror=True)
    k.add("arm", tube([(0.24, -0.015, 0.58), (0.305, -0.045, 0.5), (0.345, -0.1, 0.415)], [0.085, 0.084, 0.07]), PINK, "arm{s}", mirror=True)
    k.add("hand", ell((0.347, -0.115, 0.392), (0.066, 0.068, 0.058)), PINK, "arm{s}", mirror=True)
    for i, (x, y, z) in enumerate(((0.312, -0.172, 0.378), (0.352, -0.182, 0.362), (0.392, -0.158, 0.365))):
        k.add(f"claw{i}", ell((x, y, z), (0.018, 0.021, 0.024), rot=(-25, 0, 0), sub=3), NAIL, "arm{s}", fuse=False, mirror=True, surface="shell")


def look(u, v):
    c = np.tile(srgb(EYE), (len(u), 1))
    c[np.hypot((u + 0.05) / 0.5, (v + 0.5) / 0.34) < 1] = srgb("#6E3444")
    c[np.hypot((u + 0.28) / 0.34, (v - 0.4) / 0.32) < 1] = (1, 1, 1)
    return c


def lickolossus(src, out):
    k = Kit(src, coat="fur"); b = Bird(k)
    add_body(k)
    k.paint(lambda P: 0.55 * smoothstep(0.2, 0.05, P[:, 2]), DEEP)
    k.paint(lambda P: 0.6 * smoothstep(0.86, 0.93, P[:, 2]), PINK2, on=["head"])
    S = 0.232
    k.paint(lambda P: inside(poly(np.stack([np.arctan2(P[:, 0], -P[:, 1]) * S, P[:, 2]], 1), BIB), 0.0035) * (P[:, 1] < 0.02), CREAM)
    k.paint(lambda P: inside(0.648 + 0.02 * smoothstep(0.0, -0.12, P[:, 1]) - P[:, 2], 0.004), PINK)
    k.paint(lambda P: 0.6 * smoothstep(0.86, 0.93, P[:, 2]), PINK2, on=["head"])
    # the mouth's inside, by distance from its axis
    k.paint(lambda P: inside(np.linalg.norm((P - np.array([0, -0.19, 0.749])) / np.array([0.1, 0.108, 0.037]), axis=1) - 1.02, 0.03), MOUTH)
    tree = b.skin(0.0085, 5)
    add_front(b, tree); add_bib(b, tree)
    for s in (1, -1):
        k.decal((0.021 * s, -0.215, 0.832), unit(0.1 * s, -0.8, 0.6), (0.0085, 0.0062), "#A35A6C", eps=0.003, rings=6, segs=24)
    build_worn(b, ["band"], voxel=0.0095, smooth=5, band=0.008, wband=0.05)
    n = unit(0.56, -0.78, 0.3)
    p = HC + np.array([0, 0, 0.035]) + n * (0.13, 0.13, 0.05)
    E = [(steady(k, p * (s, 1, 1), n * (s, 1, 1), reach=0.0024), n * (s, 1, 1)) for s in (1, -1)]
    def eyes(state):
        f = eye_look(state, look, srgb(PINK), srgb(EYE), line=0.24)
        for s, (q, m) in zip((1, -1), E):
            k.decal(q, m, (0.0225, 0.03), f if s > 0 else (lambda u, v, f=f: f(-u, v)), eps=0.004, rings=30, segs=96, surface="shell" if state in ("Open", "Fierce") else None)
    k.eye_states(eyes)
    add_tongue(b); k.build(name="tongue", voxel=0.0122, smooth=4, band=0.008, wband=0.05)
    add_arms(b); k.build(name="arms", voxel=0.009, smooth=4)
    k.export(out)


if __name__ == "__main__":
    lickolossus(*args())
