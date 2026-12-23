# Gigantamax Blastoise sculpted on the skeleton and clips of the game's own export of the form (sculptkit.py):
#   blender --background --factory-startup --python sculpts/blastoisegmax.py -- <the export's Blastoise-Gmax.glb> <out.glb>
#
# The design, from the two pictures: Blastoise's blue body, head, arms and legs under a shell grown into a warship.
# Largest first: the shell, some seven tenths of the height and four fifths of the length, a faceted hull of flat
# plates tilted down toward the back, dark maroon-brown over its top and a greyer brown low down, with a thick wavy
# white hem along its lower edge; cannons bristling up and back from its top, a tall block of a funnel at its back with
# the wisps of red cloud beside it, and square ports on its sides with twin barrels in each; the head low at its
# front, the belly red under it; thick blue legs and arms with rows of white points, a broad flat tail behind.
#
# Copied from blastoise.py (which takes no arguments: its head, snout, brow, ears, limbs, paws, jaw and eyes, the head
# moved forward out of the shell), with its sibling squirtle.py's and wartortle.py's helpers.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import (Kit, ell, tube, srgb, inside, unit, hull, lathe, loop, polygon, sibling, args, max_cloud,
                       MAX_RED)

bl = sibling("blastoise_first")
sq, wt = bl.sq, bl.wt

BLUE, CREAM, CLAW = bl.BLUE, bl.CREAM, bl.CLAW
BELLY = "#A82E3A"
TOP, LOW, HEM = "#4C2E3A", "#8C706C", "#F0EAEA"
GUN, BORE, PORT, FRAME = "#5E4652", "#1E1418", "#3E2834", "#E2C4CC"
IRIS = "#2EB8A6"
WHITE = "#F6F4F2"

DH = np.array([0, -0.315, -0.285])             # the head carried forward and low, under the shell's front rim
H = bl.H + DH
HR, HS = bl.HR, bl.HS

SC = np.array([0, 0.05, 0.55])                  # the shell: an ellipsoid cut flat underneath
SR = np.array([0.62, 0.62, 0.46])
FRONT_Y = -9.0                                  # (no front face: the dome runs over the head)
RIM_A, RIM_B = 0.5, 0.46                        # its underside: z + RIM_B y = RIM_A, tilted down to the back
TOP_UP = 0.22                                  # the dark top above the plane that far over the underside's
HEM_FROM = 0.06                                # the hem runs behind this y


def rimf(P, up=0.0):
    P = np.atleast_2d(P)
    return P[:, 2] + RIM_B * P[:, 1] - RIM_A - up


RIM_N = np.array([0, RIM_B, 1.0]) / math.hypot(RIM_B, 1.0)


def shell_points():
    from sculptkit import spread
    D = spread(26, 0.3)
    D = np.vstack([D, D * (-1, 1, 1), [[0, 0, 1.0]]])          # the same plates on both sides
    P = SC + D / np.sqrt(((D / SR) ** 2).sum(1))[:, None]
    P[:, 1] = np.maximum(P[:, 1], FRONT_Y)
    f = rimf(P)
    low = f < 0
    P[low] -= np.outer(f[low] / (RIM_N @ np.array([0, RIM_B, 1.0])), RIM_N)
    return P


def crossings(V, F, up):
    """Where the hull's edges cross a plane parallel to its underside."""
    out = []
    for f in F:
        for a, b in zip(f, f[1:] + f[:1]):
            fa, fb = rimf(V[a], up)[0], rimf(V[b], up)[0]
            if fa * fb < 0:
                out.append(V[a] + (V[b] - V[a]) * fa / (fa - fb))
    return np.array(out)


def hit(c, d, V, F):
    """Where a ray from inside the hull meets its surface, and the face's normal there."""
    d = unit(*d)
    best, bn = 9.0, None
    for f in F:
        a, b, e = V[f[0]], V[f[1]], V[f[2]]
        n = np.cross(b - a, e - a); n /= np.linalg.norm(n)
        if n @ (a - c) < 0:
            n = -n
        if n @ d > 1e-6:
            t = n @ (a - c) / (n @ d)
            if 0 < t < best:
                best, bn = t, n
    return c + d * best, bn


def shell(k):
    V, F = hull(shell_points(), merge=4.0)
    k.add("shell", (V, F), LOW, "body", fuse=False, surface="shell")
    # The dark top: the hull above a plane, a hair larger, so its lower edge is a crisp line on the plates
    up = V[rimf(V, TOP_UP) > 0]
    cap = np.vstack([up, crossings(V, F, TOP_UP)])
    k.add("deck", hull(SC + (cap - SC) * 1.012, merge=4.0), TOP, "body", fuse=False, surface="shell")
    # The hem: a bold white roll all round the lower edge, swelling into scallops (the brightest line on the form)
    X = crossings(V, F, 0.012)
    mid = X.mean(axis=0)
    e1 = np.array([1.0, 0, 0]); e2 = np.cross(RIM_N, e1)
    ang = np.arctan2((X - mid) @ e2, (X - mid) @ e1)
    X = X[np.argsort(ang)]
    keep = [X[0]]
    for p in X[1:]:
        if np.linalg.norm(p - keep[-1]) > 0.025 and np.linalg.norm(p - keep[0]) > 0.025:
            keep.append(p)
    X = np.array(keep)
    th = np.arctan2((X - mid) @ e2, (X - mid) @ e1)
    out = (X - mid) / np.linalg.norm(X - mid, axis=1)[:, None]
    pts = X + out * 0.05 + np.outer(0.01 + 0.022 * np.sin(11 * th), RIM_N)
    k.add("hem", loop(pts, 0.042, seg=14, per=4), HEM, "body", fuse=False, surface="shell")
    # its scallops: round lobes swelling out of the roll at even steps round it
    from sculptkit import spline
    Q = spline(pts, per=6, closed=True, n=16)
    c = Q.mean(axis=0)
    for i, q in enumerate(Q):
        o = q - c; o[2] = 0; o /= np.linalg.norm(o)
        # each lobe long along the hem so neighbours run together, with a pinch between
        k.add(f"scallop{i}", ell(q + o * 0.014, (0.064, 0.11, 0.05), rot=(0, 0, math.degrees(math.atan2(o[1], o[0]))),
                                 sub=3), HEM, "body", fuse=False, surface="shell")
    return V, F


def cannon(k, name, at, d, length, r, col):
    d = unit(*d)
    base = np.array(at) - d * 0.05
    k.add(name, lathe(base, d, [(0, 0.0), (r, 0.0), (r, length - 0.03), (r * 1.18, length - 0.025),
                                (r * 1.18, length), (r * 0.6, length), (r * 0.6, length - 0.02), (0, length - 0.02)]),
          col, "body", fuse=False, surface="metal")
    k.add(name + "bore", lathe(base + d * (length - 0.018), d, [(0, 0), (r * 0.58, 0), (r * 0.58, 0.004), (0, 0.004)]),
          BORE, "body", fuse=False, surface="metal")


def guns(k, V, F):
    """The guns and the funnel; returns the middle of the funnel's top."""
    # Up and back out of the deck, in pairs
    for name, d, aim, L in (("gunf", (0.32, -0.32, 1), (0.25, 0.25, 1), 0.2), ("gunm", (0.5, 0.15, 0.9), (0.45, 0.4, 0.8), 0.19),
                            ("gunb", (0.35, 0.7, 0.75), (0.3, 0.75, 0.6), 0.17)):
        for s in (1, -1):
            p, _ = hit(SC, (d[0] * s, d[1], d[2]), V, F)
            cannon(k, f"{name}{'R' if s > 0 else 'L'}", p, (aim[0] * s, aim[1], aim[2]), L, 0.038, GUN)
    # The two great cannons in the middle of the deck, the largest
    for s in (1, -1):
        p, _ = hit(SC, (0.2 * s, -0.12, 1), V, F)
        cannon(k, f"great{'R' if s > 0 else 'L'}", p, (0.1 * s, 0.2, 1), 0.27, 0.056, GUN)
    # The funnel: a tall block at the back of the deck, leaning back
    p, n = hit(SC, (0, 0.55, 0.85), V, F)
    up, fw = unit(0, 0.25, 1), np.array([1.0, 0, 0])
    bk = np.cross(up, fw)
    c = p - up * 0.04
    pts = [c + fw * sx * 0.09 + bk * sy * 0.07 + up * h for sx in (-1, 1) for sy in (-1, 1) for h in (0, 0.17)]
    pts = [q + bk * 0.02 if (q - c) @ up > 0.1 else q for q in pts]
    k.add("funnel", hull(pts), TOP, "body", fuse=False, surface="shell")
    top = c + up * 0.17 + bk * 0.02
    # Square ports on the sides, twin barrels in each
    for j, d in enumerate(((1, 0.08, 0.12), (0.8, 0.6, -0.05))):
        for s in (1, -1):
            sd = "R" if s > 0 else "L"
            p, n = hit(SC, (d[0] * s, d[1], d[2]), V, F)
            a = np.cross(n, (0, 0, 1.0)); a /= np.linalg.norm(a)
            b = np.cross(a, n)
            for nm, half, lift, col in (("frame", 0.09, 0.006, FRAME), ("port", 0.064, 0.014, PORT)):
                pts = [p + n * (lift + t) + a * x * half + b * y * half for x in (-1, 1) for y in (-1, 1) for t in (-0.02, 0)]
                k.add(f"{nm}{j}{sd}", hull(pts), col, "body", fuse=False, surface="metal")
            for o in (-0.022, 0.022):
                cannon(k, f"twin{j}{sd}{'a' if o < 0 else 'b'}", p + n * 0.02 + a * o, n + b * 0.15, 0.1, 0.016, "#9A98A4")
    return top


def blastoisegmax(src, out):
    k = Kit(src, coat="scales")

    def at(x, y, z):
        return H + (np.array([x, y, z]) - np.array([0, -0.1, 0.795])) * HS

    # The head, as Blastoise's, moved forward
    k.add("head", ell(H, HR), BLUE, "head")
    k.add("snout", ell(at(0, -0.19, 0.76), (0.106, 0.115, 0.076)), BLUE, "head")
    k.add("neck", tube([(0, -0.12, 0.5), (0, -0.3, 0.5)], [0.13, 0.115]), BLUE, "head")
    de = unit(0.55, -0.78, 0.26)
    k.add("brow", ell(H + unit(0.5, -0.74, 0.46) * 0.128, (0.048, 0.024, 0.02), rot=(0, 0, 32)), BLUE, "head",
          mirror=True)
    for s in (1, -1):
        sd = "R" if s > 0 else "L"
        def P(x, y, z):
            return at(x * s, y, z)
        k.add(f"ear{sd}", hull([P(0.045, -0.085, 0.865), P(0.115, -0.07, 0.85), P(0.085, -0.03, 0.86),
                                P(0.088, -0.07, 0.935)]), BLUE, "head", fuse=False, surface="scales")
        k.add(f"earin{sd}", hull([P(0.058, -0.088, 0.875), P(0.102, -0.078, 0.866), P(0.082, -0.07, 0.875),
                                  P(0.086, -0.08, 0.918)]), bl.EARIN, "head", fuse=False, surface="scales")

    # The body hunched forward and low under the shell; only a strip of its red front shows under the hem
    k.add("torso", ell((0, -0.04, 0.4), (0.3, 0.36, 0.23), rot=(-14, 0, 0)), BLUE, "body")
    k.paint(lambda P: inside(-rimf(P) - 0.07, 0.006) * inside(np.abs(P[:, 0]) - 0.28, 0.008) * (P[:, 1] > -0.2),
            BELLY, on=["torso"])

    # Nearly on all fours: thick arms reaching down and forward to hands on the ground; thick haunches, short wide
    # legs, broad feet; white claws
    sq.limb(k, "arm", [(0.2, -0.12, 0.5), (0.3, -0.25, 0.3), (0.3, -0.36, 0.1)], [0.125, 0.11, 0.095], BLUE, "arm{s}")
    sq.paw(k, "hand", (0.3, -0.4, 0.06), (0.09, 0.1, 0.062), (0.15, -1), BLUE, "arm{s}", amp=0.18)
    wt.claws(k, "handclaw", (0.31, -0.485, 0.04), (0.15, -1, -0.2), 0.04, 0.04, "arm{s}")
    k.add("thigh", ell((0.22, 0.15, 0.25), (0.19, 0.2, 0.18)), BLUE, "leg{s}", mirror=True)
    sq.limb(k, "leg", [(0.24, 0.12, 0.17), (0.26, 0.1, 0.07)], [0.14, 0.125], BLUE, "leg{s}")
    sq.paw(k, "foot", (0.27, 0.04, 0.05), (0.12, 0.15, 0.055), (0.1, -1), BLUE, "leg{s}", amp=0.12)
    wt.claws(k, "footclaw", (0.28, -0.1, 0.035), (0.08, -1, -0.1), 0.05, 0.04, "leg{s}")
    # A broad flat tail out from under the back of the shell, low, back and out to +X
    k.add("tailroot", tube([(0, 0.3, 0.25), (0.05, 0.48, 0.14)], [0.085, 0.065]), BLUE, "tail")
    k.add("tail", ell((0.1, 0.6, 0.07), (0.085, 0.18, 0.04), rot=(-8, 0, -24)), BLUE, "tail")

    # White points: a row round each shin, on each forearm, along the tail
    TRI = polygon([(-1, 0.8), (1, 0.8), (0, -1)])
    for z, a in ((0.13, 20), (0.13, 60), (0.15, -25)):
        d = unit(math.cos(math.radians(a)), -math.sin(math.radians(a)), 0)
        c = np.array([0.25, 0.11, z]) + d * 0.13
        k.decal(c, d, (0.026, 0.03), WHITE, outline=TRI, eps=0.004, mirror=True)
    k.decal((0.4, -0.3, 0.2), unit(1, -0.35, 0.1), (0.022, 0.026), WHITE, outline=TRI, eps=0.004, mirror=True)
    for t in (0.25, 0.55, 0.85):
        c = np.array([0.1, 0.6, 0.11]) + unit(0.41, 0.91, 0) * (t - 0.5) * 0.3
        k.decal(c, (0, 0, 1), (0.024, 0.024), WHITE, up=(0.41, 0.91, 0), outline=TRI, eps=0.004)

    # The cream jaw and throat, the mouth
    jz = at(0, -0.19, 0.76)[2] - 0.01
    def jaw(P):
        line = jz + 0.05 * np.clip(P[:, 1] - (H[1] - 0.1), 0, 1)
        return inside(P[:, 2] - line, 0.003) * (P[:, 1] < H[1] + 0.03)
    k.paint(jaw, CREAM, on=["head", "snout", "neck"])
    sq.smile(k, at(0, -0.288, 0.755), unit(0, -1, 0.05), (0.086, 0.025), curve=0.4, thick=0.5)

    # The shell, its guns and the red clouds beside the funnel
    V, F = shell(k)
    top = guns(k, V, F)
    # Two wisps trailing back from beside the funnel's top, a puff's width clear of it and no higher
    for i, s in enumerate((1, -1)):
        pts = [top + (0.2 * s, -0.06, -0.02), top + (0.25 * s, 0.01, 0.0), top + (0.28 * s, 0.09, -0.02),
               top + (0.27 * s, 0.17, -0.06)]
        k.add(f"maxcloud{i}", max_cloud(pts, 0.05), MAX_RED, "body", fuse=False, glow=MAX_RED)

    base = sq.round_eye(iris=IRIS, look_in=0.1)
    LID, INK = srgb(BLUE), srgb(sq.INK)
    def eye(u, v):
        c = base(u, v)
        edge = 0.42 + 0.2 * u
        c[v > edge + 0.18] = LID
        c[np.abs(v - edge - 0.02) <= 0.17] = INK
        return c
    def eyes(state):
        sq.eye_patch(k, state, H, HR[1], de, (0.034, 0.041), eye, BLUE, sq.INK)

    k.build(voxel=bl.VOXEL, band=0.004)
    k.eye_states(eyes)
    k.export(out)


if __name__ == "__main__":
    blastoisegmax(*args())
