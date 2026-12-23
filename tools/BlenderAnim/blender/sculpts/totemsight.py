# Totemsight (No. 2178 of our own, grown from Xatu) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/totemsight.py -- <the export's Totemsight.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/johto/2178-Totemsight.jpg): Xatu grown into the totem it always stood
# like: a tall eagle, its wings folded round it like a cloak, and down its front where they part a second face, carved
# and painted, slant green eyes under red brows, a red nose, a mouth full of teeth, and under its chin a third small one;
# a white cheek with red marks, a horned brow, a hooked beak, a fan of white, red and green feathers behind its head;
# bars of bright green across the wings, and two long red and white feathers that trail from its tail.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, unit, earclip, on_ell, spline, outward, sibling, args

g = sibling("glacirune")
Bird, vane, ramp, lock = g.Bird, g.vane, g.ramp, g.lock
kr = sibling("kirinine")
inlay, surface_of = kr.inlay, kr.surface_of

GREEN, GREEN2, PALE = "#5F9164", "#76A874", "#8CBB82"
TEAL, TEAL2, MID, LIME = "#1F5B4E", "#174840", "#237F49", "#35DC58"
WHITE, SHADE, RED, RED2, YELLOW, CREAM = "#EDEDE2", "#CFCBD0", "#BE4434", "#8F2E26", "#EDB844", "#F0E3B8"
WOOD, HORN, HORN2, LEG, CLAW, INK, IRIS = "#A84A2E", "#A88674", "#7E6153", "#B79A86", "#6E5B50", "#1D2A26", "#6E8468"
VOXEL, SMOOTH = 0.0074, 4

# ---- the cloak's own shape: how wide and how deep it is at each height, its section a rounded square ------------------------
Z_ = [0.07, 0.12, 0.2, 0.32, 0.45, 0.56, 0.64, 0.7, 0.75]
RX_ = [0.082, 0.107, 0.128, 0.146, 0.157, 0.16, 0.152, 0.125, 0.085]
RY_ = [0.07, 0.092, 0.108, 0.12, 0.128, 0.13, 0.124, 0.105, 0.08]
CY, M = 0.015, 2.5


def cloak(a, z, lift=0.0):
    """Its surface a degrees round from the front toward +X at a height, lifted off by lift."""
    a, z = np.broadcast_arrays(np.asarray(a, float), np.asarray(z, float)); q = np.radians(a)
    rx, ry = np.interp(z, Z_, RX_), np.interp(z, Z_, RY_)
    r = (np.abs(np.sin(q) / rx) ** M + np.abs(np.cos(q) / ry) ** M) ** (-1 / M) + lift
    return np.stack([r * np.sin(q), CY - r * np.cos(q), z], -1)


def breast(x, z, lift=0.0):
    """The front of it straight behind a place x aside, z up."""
    x, z = np.asarray(x, float), np.asarray(z, float)
    rx, ry = np.interp(z, Z_, RX_), np.interp(z, Z_, RY_)
    y = CY - ry * np.clip(1 - np.abs(x / rx) ** M, 0.02, 1) ** (1 / M)
    e = 0.004                                                              # lifted along the way the surface looks
    f = lambda X, Z: CY - np.interp(Z, Z_, RY_) * np.clip(1 - np.abs(X / np.interp(Z, Z_, RX_)) ** M, 0.02, 1) ** (1 / M)
    n = np.stack([(f(x + e, z) - f(x - e, z)) / (2 * e), -np.ones_like(x), (f(x, z + e) - f(x, z - e)) / (2 * e)], -1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    return np.stack([x, y, z], -1) + n * np.asarray(lift, float)[..., None]


def cutout(at, outline, lift, sunk=0.006, fine=0.022):
    """
    A flat shape of any outline (concave too) laid on a curved surface as a closed inlay: at(u, v, lift) is the surface,
    outline its corners in u, v. Its triangles are split until no side is longer than fine, so it follows the curve; its
    edges are its own, exact at any size, where paint would hatch and a decal must be star-shaped.
    """
    p = [np.array(q, float) for q in outline]
    if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(p, p[1:] + p[:1])) < 0:
        p = p[::-1]
    rim = []                                                               # its sides split first, evenly
    for a, b in zip(p, p[1:] + p[:1]):
        m = max(int(math.ceil(np.linalg.norm(b - a) / fine)), 1)
        rim += [a + (b - a) * i / m for i in range(m)]
    P, T = list(rim), [list(t) for t in earclip(np.array(rim))]
    edge = {(i, (i + 1) % len(rim)) for i in range(len(rim))}
    for _ in range(5):
        mids, new = {}, []
        def mid(i, j):
            if (i, j) in edge or (j, i) in edge or np.linalg.norm(P[i] - P[j]) <= fine * 1.25:
                return None
            key = (min(i, j), max(i, j))
            if key not in mids:
                mids[key] = len(P); P.append((P[i] + P[j]) / 2)
            return mids[key]
        for a, b, c in T:
            h = [mid(a, b), mid(b, c), mid(c, a)]
            while h[0] is None and any(q is not None for q in h):
                a, b, c = b, c, a; h = h[1:] + h[:1]
            ab, bc, ca = h
            if ab is None:
                new.append([a, b, c])
            elif bc is None and ca is None:
                new += [[a, ab, c], [ab, b, c]]
            elif ca is None:
                new += [[ab, b, bc], [a, ab, bc], [a, bc, c]]
            elif bc is None:
                new += [[a, ab, ca], [ab, b, c], [ab, c, ca]]
            else:
                new += [[a, ab, ca], [ab, b, bc], [ca, bc, c], [ab, bc, ca]]
        T = new
        if not mids:
            break
    P = np.array(P); n, m = len(P), len(rim)
    top, low = at(P[:, 0], P[:, 1], np.full(n, lift)), at(P[:, 0], P[:, 1], np.full(n, lift - sunk))
    F = [t[:] for t in T] + [[n + i for i in t[::-1]] for t in T]
    F += [[2 * n + i, 2 * n + m + i, 2 * n + m + (i + 1) % m, 2 * n + (i + 1) % m] for i in range(m)]
    return outward((np.vstack([top, low, top[:m], low[:m]]), F))


def px(dx, py):
    """A place of the carved face as measured on its sheet: pixels aside of its middle and down the picture."""
    return dx * 0.00141, (718 - py) * 0.00141


class Face:
    """The carved face's shapes, each laid on both halves of the breast."""

    def __init__(self, b):
        self.b, self.n = b, 0

    def __call__(self, pts, layer, colour, both=True, curve=False, sunk=0.006):
        q = [px(*p) for p in pts]
        if curve:
            q = [tuple(p[:2]) for p in spline([(*p, 0) for p in q], closed=True, per=4)]
        self.b.add(f"carve{self.n}", cutout(breast, q, 0.0045 + 0.0021 * layer, sunk), colour, "body", fuse=False, mirror=both, surface="shell")
        self.n += 1

    def disc(self, dx, py, r, layer, colour, squash=1.0):
        self([(dx + r * math.cos(t), py + r * squash * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 18, endpoint=False)], layer, colour)


def shrink(pts, c, f):
    return [(c[0] + (x - c[0]) * f, c[1] + (y - c[1]) * f) for x, y in pts]


def add_face(b):
    f = Face(b)
    half = [(93, 296), (96, 330), (94, 392), (74, 408), (68, 440), (68, 592), (40, 628), (0, 655)]
    f([(0, 345)] + half + [(-x, y) for x, y in half[-2::-1]], 0, WHITE, both=False, sunk=0.012)
    f.disc(94, 364, 25, 0.4, WHITE)
    f.disc(95, 366, 17.5, 1.4, RED)
    # over the eyes: the green of the wings' lining, a red band with gold teeth
    f([(4, 356), (6, 318), (30, 280), (62, 256), (90, 246), (94, 282), (60, 300), (32, 326), (14, 362)], 1, TEAL)
    f([(12, 338), (30, 296), (64, 272), (56, 290), (30, 318)], 2, GREEN)
    f([(9, 374), (22, 340), (46, 310), (72, 293), (95, 284), (95, 301), (72, 309), (50, 324), (32, 346), (18, 378)], 2, RED)
    for x, y, s in ((40, 322, 8.5), (56, 308, 8.5), (74, 298, 8.5)):
        f([(x - s, y + 1), (x + s * 0.7, y - s * 0.95), (x + s * 0.75, y + s * 0.95)], 3, YELLOW)
    # the eyes
    E = [(20, 366), (32, 338), (50, 320), (72, 311), (93, 312), (88, 336), (76, 354), (56, 364), (38, 367)]
    f(E, 3, TEAL2, curve=True)
    f(shrink(E, (57, 343), 0.74), 4, CREAM, curve=True)
    f.disc(58, 342, 14.5, 5, IRIS)
    f.disc(58, 342, 7.6, 6, INK)
    f([(19, 378), (66, 374), (55, 402), (47, 386), (36, 402), (31, 386)], 2, RED)
    # the curls beside the mouth
    f([(66, 402), (48, 408), (40, 424), (46, 442), (62, 450), (54, 436), (53, 421), (66, 412)], 2, YELLOW)
    f([(66, 419), (58, 424), (58, 434), (66, 440)], 2, MID)
    # the mouth: a box of red lips round two rows of teeth
    f([(0, 440), (66, 456), (68, 494), (-68, 494), (-66, 456)], 5, RED, both=False, sunk=0.02)
    f([(0, 453), (52, 465), (53, 484), (-53, 484), (-52, 465)], 6.2, RED2, both=False)
    for x0, x1, a0, a1 in ((1.6, 16, 456, 459.5), (18.6, 33, 460, 463), (35.6, 50, 463.8, 466.8)):
        f([(x0, a0), (x1, a1), (x1, 482), (x0, 482)], 7.4, CREAM)
    # the small face under it
    f([(14, 510), (40, 500), (66, 498), (66, 511), (42, 515), (24, 528)], 1.5, TEAL)
    f([(-24, 497), (24, 497), (0, 530)], 1.5, YELLOW, both=False)
    f([(-13, 497), (13, 497), (0, 515)], 2.6, RED, both=False)
    e = [(17, 548), (26, 532), (44, 522), (62, 519), (58, 537), (44, 549), (30, 553)]
    f(e, 2, RED, curve=True)
    f(shrink(e, (40, 537), 0.56), 3, YELLOW, curve=True)
    f([(0, 528), (9, 546), (12, 562), (-12, 562), (-9, 546)], 2, TEAL, both=False)
    f.disc(12.5, 562, 8.5, 3, RED)
    f([(68, 540), (50, 556), (68, 574)], 1.5, YELLOW)
    f([(0, 574), (52, 566), (55, 590), (28, 606), (0, 612), (-28, 606), (-55, 590), (-52, 566)], 4, RED, both=False, sunk=0.014)
    f([(8, 581), (43, 576), (43, 588), (12, 595)], 5.2, YELLOW)
    f([(-7, 580), (7, 580), (0, 606)], 5.4, RED2, both=False)
    f([(0, 640), (67, 600), (67, 612), (0, 656), (-67, 612), (-67, 600)], 1.5, RED, both=False)
    # the nose stands out of it: a wooden bridge that swells to two nostrils, a gold stripe down it
    at = lambda dx, py, l: breast(np.array(px(dx, py)[0]), np.array(px(dx, py)[1]), l)
    b.add("nose", outward(tube([at(0, 352, 0.002), at(0, 385, 0.012), at(0, 412, 0.022), at(0, 424, 0.02)], [0.013, 0.017, 0.023, 0.017], seg=14, per=4)), WOOD, "body", fuse=False)
    b.add("nostril", outward(ell(at(17, 420, 0.012), (0.0215, 0.02, 0.0165), rot=(0, 24, 0), sub=3)), WOOD, "body", fuse=False, mirror=True)
    b.add("nosehole", outward(ell(at(19, 429, 0.024), (0.0095, 0.007, 0.0065), rot=(0, 20, 0), sub=2)), RED2, "body", fuse=False, mirror=True)
    b.add("nosestripe", outward(tube([at(0, 362, 0.0135), at(0, 388, 0.026), at(0, 412, 0.0415), at(0, 424, 0.034)], [0.002, 0.0055, 0.0075, 0.003], seg=8, per=4)), YELLOW, "body", fuse=False)


# ---- the body --------------------------------------------------------------------------------------------------------------
H, HR = np.array([0, -0.036, 0.843]), np.array([0.086, 0.1, 0.087])


def skull(u, v, lift=0.0):
    """The head's surface u degrees round from the front toward +X and v degrees up."""
    u, v = np.radians(np.asarray(u, float)), np.radians(np.asarray(v, float))
    d = np.stack([np.sin(u) * np.cos(v), -np.cos(u) * np.cos(v), np.sin(v)], -1) * HR
    n = d / HR ** 2; n /= np.linalg.norm(n, axis=-1, keepdims=True)
    return H + d + n * np.asarray(lift, float)[..., None]


def add_body(b):
    zs, an = np.linspace(0.085, 0.75, 34), np.linspace(0, 360, 48, endpoint=False)
    V = np.vstack([cloak(an, z) for z in zs] + [[(0, CY, 0.08)], [(0, CY, 0.755)]]); m, n = len(an), len(zs)
    F = [[i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j] for i in range(n - 1) for j in range(m)]
    F += [[n * m, (j + 1) % m, j] for j in range(m)] + [[n * m + 1, (n - 1) * m + j, (n - 1) * m + (j + 1) % m] for j in range(m)]
    b.add("trunk", outward((V, F)), GREEN, "body")
    # the wings' shoulders: two great folds that rise beside the neck and part before the throat
    b.add("fold", tube([(0.03, -0.115, 0.555), (0.062, -0.112, 0.635), (0.098, -0.08, 0.7), (0.118, 0.0, 0.7), (0.11, 0.07, 0.65)], [0.018, 0.036, 0.05, 0.062, 0.056]), GREEN2, "body", mirror=True)
    b.add("shoulder", ell((0.112, 0.015, 0.625), (0.066, 0.108, 0.105)), GREEN2, "body", mirror=True)
    b.add("neck", tube([(0, 0.006, 0.66), (0, -0.004, 0.74), (0, -0.02, 0.83)], [0.09, 0.085, 0.083]), GREEN2, "head")
    b.add("skull", ell(H, HR), GREEN2, "head")
    b.add("thigh", tube([(0.055, 0.005, 0.2), (0.066, 0.0, 0.13), (0.07, -0.002, 0.095)], [0.056, 0.046, 0.034]), TEAL, "leg{s}", mirror=True)
    # white down the throat to a point between the folds
    def throat(P):
        half = np.interp(P[:, 2], [0.63, 0.66, 0.72, 0.78, 0.82], [0.0, 0.028, 0.058, 0.066, 0.06])
        return inside(np.abs(P[:, 0]) - half, 0.008) * (P[:, 1] < -0.02) * (P[:, 2] < 0.828)
    b.paint(throat, WHITE, on=["neck", "skull", "trunk"])
    # the back: a white ruff at the nape and bands of scallops below it
    way = lambda P: np.degrees(np.arctan2(P[:, 0], P[:, 1] - CY))
    for z0, z1, c, sc in ((0.49, 0.8, "#4B7E5A", 0.03), (0.45, 0.472, TEAL, 0.03), (0.415, 0.455, TEAL, 0.03), (0.38, 0.405, TEAL, 0.03)):
        b.paint(lambda P, z0=z0, z1=z1, sc=sc: inside(z0 + sc * np.abs(np.sin(np.radians(way(P) * 4.5))) - P[:, 2], 0.004) * inside(P[:, 2] - z1 - sc * np.abs(np.sin(np.radians(way(P) * 4.5))) * (z1 < 0.5), 0.004) * (np.abs(way(P)) < 62), c, on=["trunk"])


def feather(b, name, a0, a1, z0, z1, wide, lift, base, bars=(), flare=0.0, thick=0.013, colour2=None, arch=None, bone="body"):
    """A feather of the folded wing: it lies on the cloak from (a0, z0) to (a1, z1); bars are (height at the front, rise
    toward the back, width, colour), so that they run on from feather to feather; arch: marks near its rounded tip."""
    t = [0, 0.06, 0.2, 0.4, 0.6, 0.75, 0.86, 0.94, 0.985, 1.0]
    w = [0.6, 0.85, 1, 1, 0.98, 0.9, 0.74, 0.48, 0.2, 0.02]
    B = []
    for zf, rise, h, c in bars:                                            # where along it each bar begins and ends
        am = (a0 + a1) / 2; z = zf + rise * (am - 40) / 100
        q0, q1 = (z0 - z - h / 2) / (z0 - z1), (z0 - z + h / 2) / (z0 - z1)
        if q1 > 0.03 and q0 < 0.97:
            B.append((q0, q1, c))
    for q0, q1, c in arch or ():
        B.append((q0, q1, c))
    T = np.array(sorted(set(t + [min(max(q + e, 0), 1) for q0, q1, _ in B for q in (q0, q1) for e in (-0.002, 0.002)])))
    W = np.interp(T, t, w) * wide
    A, Z = a0 + (a1 - a0) * T, z0 + (z1 - z0) * T
    L = cloak(A, Z, lift * smoothstep(-0.12, 0.3, T) + flare * T ** 2)
    mid = cloak(a0, z0, 0.1) - cloak(a0, z0, 0.0)
    shp, f, c, s = vane(L, W, W, mid * (1, 1, 0), thick)
    # its marks slant with the wing's bars, or bow with the arch: the points themselves are moved along it, so they stay crisp
    V, faces = shp; f = np.repeat(T, 6); free = np.clip(np.minimum(f / 0.12, (1 - f) / 0.16), 0, 1)
    out_ = mid * (1, 1, 0); round_ = unit(-out_[1], out_[0], 0)
    V = V.copy(); V[:, 2] += 0.72 * ((V - np.repeat(L, 6, 0)) @ round_) * free if bars else -0.013 * (1 - np.abs(c)) * free
    shp = (V, faces)
    C = np.tile(srgb(base), (len(f), 1)) * (1 - 0.13 * (c > 0.5) + 0.1 * (np.abs(c) < 0.5))[:, None]
    for q0, q1, col in B:
        C[(f > q0) & (f < q1)] = srgb(col)
    b.add(name, shp, None, bone, tint=C, fuse=False, mirror=True)


def add_wings(b, tree):
    BARS = ((0.335, 0.2, 0.042, LIME), (0.245, 0.17, 0.022, LIME), (0.195, 0.15, 0.013, LIME))
    # the long feathers of the hand, from the front edge round to the back
    for i in range(8):
        a = 45 + 13.5 * i
        feather(b, f"hand{i}", a + 3, a - 1, 0.5, 0.072 + 0.0145 * i, 0.0262, 0.0125 + 0.0026 * (i % 2) + 0.0006 * i, (TEAL, MID)[i % 2], BARS, thick=0.014)
    # two rows of rounded feathers over their roots, an arch of green in each
    for i in range(7):
        a = 68 + 13.5 * i
        feather(b, f"row{i}", a, a - 1.5, 0.57, 0.35 + 0.015 * i + 0.012 * (i % 2), 0.0275, 0.0215 + 0.0022 * (i % 2), (GREEN, GREEN2)[i % 2], thick=0.014, arch=((0.66, 0.73, MID), (0.8, 0.87, PALE)))
    for i in range(6):
        a = 80 + 13.5 * i
        feather(b, f"cover{i}", a, a - 1, 0.62, 0.46 + 0.01 * i, 0.03, 0.029 + 0.002 * (i % 2), GREEN2, thick=0.014, arch=((0.62, 0.74, TEAL), (0.8, 0.87, LIME)))
    # bright stripes over the shoulder and down the neck's side
    for i, (P, w, c) in enumerate((([(0.085, 0.71), (0.02, 0.655), (-0.062, 0.615)], 0.0085, LIME), ([(0.1, 0.685), (0.03, 0.628), (-0.058, 0.585)], 0.012, TEAL), ([(0.108, 0.655), (0.035, 0.6), (-0.05, 0.56)], 0.0085, LIME))):
        inlay(b.k, tree, f"stripe{i}", spline([(*p, 0) for p in P], n=15)[:, :2], np.full(15, w) * np.interp(np.linspace(0, 1, 15), [0, 0.1, 0.9, 1], [0.4, 1, 1, 0.4]), c, "body")
    for i, (P, w, c) in enumerate((([(0.03, 0.872), (0.032, 0.828), (0.006, 0.785)], 0.006, LIME), ([(0.045, 0.866), (0.048, 0.82), (0.026, 0.776)], 0.0075, TEAL))):
        inlay(b.k, tree, f"neckstripe{i}", spline([(*p, 0) for p in P], n=13)[:, :2], np.full(13, w) * np.interp(np.linspace(0, 1, 13), [0, 0.15, 0.85, 1], [0.3, 1, 1, 0.3]), c, "head")
    # the ruff of white at the nape
    for i in range(1, 8):
        a = 180 + (i - 4) * 21
        d = np.array([math.sin(math.radians(a)), -math.cos(math.radians(a)), 0])
        low = 0.66 + 0.007 * abs(i - 4) + 0.014 * (i % 2); P = []
        for z in np.linspace(0.785, low, 7):
            h = tree.ray_cast(Vector(np.array([0, 0.0, z]) + d * 0.4), Vector(-d))
            P.append(np.array(h[0]) + d * (0.006 + 0.003 * (i % 2)))
        w = np.array([0.7, 0.9, 1, 0.95, 0.75, 0.42, 0.02]) * 0.03
        shp, *_ = vane(P, w, w, d, 0.016)
        b.add(f"ruff{i}", shp, WHITE if i % 2 == 0 else "#DADFD2", "head", fuse=False)


def add_tail(b):
    # the green feathers that cover its root
    for i, (a, z1, c, l) in enumerate(((0, 0.15, PALE, 0.03), (24, 0.17, GREEN, 0.024), (46, 0.19, MID, 0.018))):
        for sg in ((1, -1) if a else (1,)):
            A = 180 - sg * a
            t = np.linspace(0, 1, 9); L = cloak(np.full(9, A), 0.4 + (z1 - 0.4) * t, l + 0.062 * t ** 1.6)
            w = np.array([0.6, 0.9, 1, 1, 0.98, 0.88, 0.68, 0.38, 0.02]) * 0.034
            shp, f, c_, s = vane(L, w, w, (cloak(A, 0.4, 0.1) - cloak(A, 0.4)) * (1, 1, 0), 0.016)
            b.add(f"cover_{i}{sg}", shp, None, "tail", tint=ramp(f, [(0, GREEN2), (1, c)]), fuse=False)
    # short ones under them, white and red
    for i, (x, dx, c, L) in enumerate(((0.03, 0.09, WHITE, 0.2), (-0.03, -0.06, WHITE, 0.19), (0.0, 0.02, RED, 0.215), (0.055, 0.15, RED2, 0.17), (-0.055, -0.11, RED2, 0.16))):
        P = [np.array([x, 0.105, 0.265]) + unit(dx * 3, 1, -1.25) * L * q + np.array([0, 0.02, 0.012]) * q ** 2 for q in np.linspace(0, 1, 8)]
        w = np.array([0.5, 0.85, 1, 1, 0.95, 0.75, 0.42, 0.02]) * 0.022
        shp, *_ = vane(P, w, w, (0, 0.7, 0.7), 0.013)
        b.add(f"under{i}", shp, c, "tail", fuse=False)
    # and the two long ones: red, a white shaft, white barbs, a white window at the end; both swing to its right
    for i, P in enumerate(([(0.045, 0.11, 0.27), (0.085, 0.185, 0.155), (0.15, 0.275, 0.07), (0.225, 0.35, 0.045), (0.282, 0.4, 0.082), (0.31, 0.425, 0.14)],
                           [(-0.035, 0.115, 0.265), (-0.03, 0.2, 0.15), (-0.002, 0.305, 0.075), (0.045, 0.4, 0.052), (0.085, 0.462, 0.088), (0.104, 0.49, 0.145)])):
        L = spline(P, n=31); t = np.linspace(0, 1, 31)
        face = np.array(unit(0.6, -0.55, 0.62))                                  # so that both cameras see its broad side
        w = 0.04 * np.interp(t, [0, 0.15, 0.4, 0.7, 0.88, 0.95, 1], [0.5, 0.62, 0.78, 1, 1.05, 0.85, 0.1])
        shp, f, c, s = vane(L, w, w, face, 0.014)
        b.add(f"long{i}", shp, None, "tail", tint=ramp(f, [(0, RED2), (0.25, RED), (1, "#C84B39")]), fuse=False)
        T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
        S = np.cross(T, face); S /= np.linalg.norm(S, axis=1, keepdims=True)
        q = slice(5, 25)
        shp, *_ = vane(L[q], np.full(20, 0.0036), np.full(20, 0.0036), face, 0.024)
        b.add(f"shaft{i}", shp, WHITE, "tail", fuse=False)
        for j, m in enumerate((12, 16, 20)):
            for sg in (1, -1):
                R = [L[m] , L[m + 2] + S[m + 2] * sg * w[m] * 0.5, L[m + 3] + S[m + 3] * sg * w[m] * 0.9]
                shp, *_ = vane(R, [0.004, 0.0045, 0.003], [0.004, 0.0045, 0.003], face, 0.021)
                b.add(f"barb{i}{j}{sg}", shp, WHITE, "tail", fuse=False)
        shp, *_ = vane(L[24:30], np.array([0.3, 0.9, 1, 1, 0.8, 0.1]) * 0.0165, np.array([0.3, 0.9, 1, 1, 0.8, 0.1]) * 0.0165, face, 0.031)
        b.add(f"window{i}", shp, CREAM, "tail", fuse=False)


def add_legs(b):
    for i in range(9):
        a = 40 * i; q = math.radians(a); d = np.array([math.sin(q), -math.cos(q), 0])
        b.add(f"cuff{i}", lock(np.array([0.068, 0.0, 0.142]) + d * 0.026, d * 0.22 + (0, 0, -1), 0.088, 0.038, 0.018, up=d), (TEAL, TEAL2)[i % 2], "leg{s}", fuse=False, mirror=True)
    o = np.array([0.071, -0.004, 0.0])
    b.add("shin", outward(tube([o + (0, 0.002, 0.11), o + (0, 0.004, 0.066), o + (0, 0, 0.03)], [0.022, 0.0205, 0.027], seg=14, per=4)), LEG, "leg{s}", fuse=False, mirror=True, surface="scales")
    for i, (a, L) in enumerate(((-30, 0.088), (6, 0.105), (42, 0.092), (182, 0.058))):
        q = math.radians(a); d = np.array([math.sin(q), -math.cos(q), 0])
        P = [o + d * 0.004 + (0, 0, 0.031), o + d * L * 0.4 + (0, 0, 0.03), o + d * L * 0.72 + (0, 0, 0.023), o + d * L * 0.95 + (0, 0, 0.018)]
        b.add(f"toe{i}", outward(tube(P, [0.024, 0.0185, 0.0185, 0.013], seg=12, per=3)), LEG, "leg{s}", fuse=False, mirror=True, surface="scales")
        b.add(f"claw{i}", outward(tube([P[3] - d * 0.006 + (0, 0, 0.004), P[3] + d * 0.017 + (0, 0, 0.004), P[3] + d * 0.038 - (0, 0, 0.015)], [0.0125, 0.0105, 0.0015], seg=10, per=3)), CLAW, "leg{s}", fuse=False, mirror=True, surface="shell")


def add_head(b):
    g.beak(b, H, lambda t: ramp(t, [(0, HORN), (0.45, "#B4917C"), (0.8, HORN), (1, HORN2)]), HORN2, size=1.12)
    # the horned brow, swept back to a point past the cheek
    P = [H + np.array(p) for p in ((0.018, -0.107, 0.022), (0.048, -0.096, 0.044), (0.079, -0.06, 0.058), (0.1, -0.006, 0.062), (0.113, 0.044, 0.088))]
    b.add("brow", outward(tube(P, [0.0125, 0.0165, 0.018, 0.0145, 0.002], seg=12, per=5)), HORN, "head", fuse=False, mirror=True, surface="shell")
    # red lines over the crown
    for x, w in ((0.0, 0.005), (0.026, 0.0045)):
        L = [on_ell(H, HR, (x / HR[0] * 0.9, -math.cos(math.radians(q)), math.sin(math.radians(q))), lift=0.001)[0] for q in (34, 52, 70, 90, 112)]
        b.add(f"crownline{x}", outward(tube(L, [0.0015, w, w * 1.1, w, 0.0012], seg=7, per=4)), RED, "head", fuse=False, mirror=x > 0)
    # the white of the cheek, two lobes, and three red marks on it
    white = [(40, -22), (58, -19), (74, -8), (90, 4), (104, -2), (108, -16), (100, -25), (108, -36), (98, -48), (80, -48), (60, -44), (44, -36)]
    white = [tuple(p[:2]) for p in spline([(*p, 0) for p in white], closed=True, per=4)]
    b.add("cheek", cutout(skull, white, 0.0045, sunk=0.012, fine=9), WHITE, "head", fuse=False, mirror=True)
    for i, (u, v, r, l, w) in enumerate(((95, -10, 48, 6.5, 3.4), (77, -21, 56, 7.5, 3.7), (59, -30, 66, 6.2, 3.4))):       # three red marks, fanned under the eye
        c, s = math.cos(math.radians(r)), math.sin(math.radians(r))
        b.add(f"mark{i}", cutout(skull, [(u + (x * c + y * s) * 1.15, v + y * c - x * s) for x, y in ((-w * 0.7, -l), (w * 0.7, -l), (w, l), (-w, l))], 0.0072, sunk=0.005, fine=9), RED, "head", fuse=False, mirror=True)
    # the fan behind its head: white, a red chevron, a green point, dark ones between
    lean = unit(0, 0.5, 1); face = unit(0, -1, 0.5); x = np.array([1.0, 0, 0])
    o = np.array([0, 0.042, 0.875])
    def plume(name, a, L, w, off, stops, both):
        q = math.radians(a); d = x * math.sin(q) + lean * math.cos(q); s = np.cross(d, face)
        t = np.array(sorted({0, 0.12, 0.3, 0.5, 0.68, 0.8, 0.9, 0.97, 1.0} | {round(z + e, 4) for z, _ in stops[1:] for e in (-0.003, 0.003)}))
        W = w * np.interp(t, [0, 0.12, 0.3, 0.5, 0.68, 0.8, 0.9, 0.97, 1.0], [0.35, 0.6, 0.86, 1, 0.98, 0.82, 0.55, 0.22, 0.01])
        P = [o + d * (0.03 + L * v) + face * off - face * 0.02 * v * v + s * 0.012 * v * v * (1 if a > 0 else 0) for v in t]
        (V, faces), f, c, sd = vane(P, W, W, face, 0.0135)
        f = np.repeat(t, 6)
        V = V - d * (0.014 * np.abs(c) * np.clip(np.minimum(f / 0.2, (1 - f) / 0.2), 0, 1))[:, None]       # the band a chevron
        shp = (V, faces)
        C = np.zeros((len(f), 3))
        for z, col in stops:
            C[f >= z] = srgb(col)
        b.add(name, shp, None, "head", tint=C * (1 - 0.12 * (c > 0.5))[:, None], fuse=False, mirror=both)
    for i, (a, L) in enumerate(((0, 0.14), (27, 0.162), (54, 0.15), (81, 0.146), (108, 0.112))):
        plume(f"fan{i}", a, L, 0.0235, 0.003 * (i % 2), [(0, WHITE), (0.44, RED), (0.66, TEAL)], i > 0)
    for i, (a, L) in enumerate(((13.5, 0.122), (40.5, 0.124), (67.5, 0.12), (94.5, 0.1))):
        plume(f"fanback{i}", a, L, 0.02, -0.013, [(0, GREEN), (0.4, TEAL2)], True)


def look(u, v):
    """The seer's eye: grey green round a dark pupil, in cream."""
    c = np.tile(srgb(CREAM), (len(u), 1))
    r = np.hypot((u + 0.08) / 0.5, (v + 0.02) / 0.72)
    c[r < 1] = srgb(IRIS); c[r < 0.55] = srgb(INK)
    c[np.hypot((u + 0.24) / 0.14, (v - 0.24) / 0.2) < 1] = (1, 1, 1)
    return c


def totemsight(src, out):
    kit = Kit(src, coat="fur")
    b = Bird(kit)
    b.decal = kit.decal
    add_body(b)
    tree = surface_of(kit, VOXEL, SMOOTH)
    add_face(b)
    add_wings(b, tree)
    add_tail(b)
    add_legs(b)
    add_head(b)
    b.build(voxel=VOXEL, smooth=SMOOTH, band=0.005, wband=0.035)
    g.eyes(b, H, HR, look, GREEN2, INK, de=(0.6, -0.79, 0.06), half=(0.034, 0.0265))
    kit.export(out)


if __name__ == "__main__":
    totemsight(*args())
