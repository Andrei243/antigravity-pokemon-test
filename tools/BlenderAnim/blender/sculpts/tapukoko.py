# Tapu Koko sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/tapukoko.py -- "<the export's Tapu Koko.glb>" <out.glb>
# From its 3D picture, laid out in its pixels, read in a mirror so that it faces as the others do, on the plane the game's front
# camera sees (hypno.py's View): a small black fighting cock with an orange blaze of a comb and tail, hung in the air
# between the two halves of its own mask, great yellow shells open toward it, teeth painted round their edges, a fan of
# yellow feathers on each and a black beak that has become a claw.
#
# WRITTEN TO BE GROWN FROM: Easel (a View with its depths in pixels too, and the pieces one draws with: roll, leaf, lump, fin) and
# Shell (half of a hollow egg with a rim, and marks laid round it by its own angles) serve the lot's other four.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, unit, spline, loop, hull, outward, args, sibling

so_ = sibling("solgaleo"); hy, lx, lock, so, ball, limb, Z, Head, pane, laid, Flank, flat, line, oval = so_.hy, so_.lx, so_.lock, so_.so, so_.ball, so_.limb, so_.Z, so_.Head, so_.pane, so_.laid, so_.Flank, so_.flat, so_.line, so_.oval
cutout = hy.cutout


class Easel(hy.View):
    """A View whose depths are pixels too, with what one draws on it. slope: how much nearer each pixel to the picture's right is."""

    def __init__(V, b, q, x0, ground, flip=False, slope=0.0):
        super().__init__(q, x0, ground, flip); V.b, V.slope = b, slope

    def K(V, X):
        return V.slope * (np.asarray(X, float) - V.x0)

    def at(V, X, Y, d=0.0):
        return V(X, Y, (float(V.K(X)) + d) * V.q)

    def on(V, d=0.0):
        """For pane and laid: the picture's own plane d pixels before the middle; d may be a function of X and Y."""
        return lambda X, Y, l: flat(V, X, Y, (V.K(X) + (d(np.asarray(X, float), np.asarray(Y, float)) if callable(d) else d)) * V.q + np.asarray(l))

    def roll(V, name, bone, L, colour, seg=16, per=7, **kw):
        V.b.add(name, outward(tube([V.at(*p[:3]) for p in L], np.array([p[3] for p in L]) * V.q, seg=seg, per=per)), colour, bone, **{"fuse": False, "surface": "shell", **kw})

    def flesh(V, name, bone, L, colour, seg=22, **kw):
        V.roll(name, bone, L, colour, seg=seg, **{"fuse": True, **kw})

    def leaf(V, name, bone, L, colour, f=0.45, face=None, **kw):
        A = np.array(L, float); W = spline(A[:, :3], n=9); r = np.maximum(spline([(i, w, 0) for i, w in enumerate(A[:, 3])], n=9)[:, 1], 0.6)
        lock(V.b, name, [V.at(*p) for p in W], r * V.q, V.N if face is None else face, colour, bone, f=f, **{"seg": 12, "fuse": False, "surface": "fur", **kw})

    def lump(V, name, bone, X, Y, d, r, colour, tilt=0.0, sub=3, **kw):
        """An egg: r half sizes across, up and deep in pixels; tilt degrees it leans to the picture's right."""
        a = math.radians(tilt); e = V.m * V.E; V.b.add(name, outward(ball(V.at(X, Y, d), np.array((r[0], r[2], r[1])) * V.q, e * math.cos(a) - Z * math.sin(a), Z * math.cos(a) + e * math.sin(a), sub=sub)), colour, bone, **{"fuse": False, "surface": "shell", **kw})

    def fin(V, name, bone, A, C, colour, d=0.0, thick=4.0, n=26, m=11, back=None, **kw):
        look = colour if callable(colour) else lambda X, Y: np.tile(srgb(colour), (len(X), 1)); pane(V.b, name, bone, V.on(d), A, C, thick * V.q, thick * V.q, look, n=n, m=m, back=back, **{"surface": "skin", **kw})

    def sail(V, name, bone, outline, colour, d=0.0, thick=3.0, fine=9.0, smooth=0, **kw):
        """A flat shape of any outline, thick pixels to each side of its middle."""
        O_ = [tuple(p) for p in spline([(*p, 0) for p in outline], per=smooth, closed=True)[:, :2]] if smooth else outline; o = V.on(d); g = lambda u, v, l: o(np.ravel(u), np.ravel(v), np.ravel(np.broadcast_to(l, np.shape(np.ravel(u)))))
        S = cutout(g, O_, thick * V.q, thick * V.q, fine); kw = {"fuse": False, "surface": "skin", **kw}; V.b.add(name, outward(S), None if callable(colour) else colour, bone, **({"tint": colour(*V.pic(np.array(S[0])))} if callable(colour) else {}), **kw)

    def tree(V, *names):
        """Loose pieces already added, by the beginnings of their names, to lay marks on."""
        W, F = [], []
        for p in V.b.k.parts:
            if p["name"].startswith(names):
                F += [[i + len(W) for i in f] for f in p["F"]]; W += [tuple(v) for v in p["V"]]
        return BVHTree.FromPolygons(W, F)

    def marks(V, name, bone, tree, M, d=60, lift=1.4, out=None, fine=7.0, **kw):
        laid(V.b, name, bone, tree, V.on(d), unit(*(V.N + 0.17 * Z)) if out is None else out, M, lift=lift * V.q, fine=fine, **kw)


class Shell:
    """Half of a hollow egg: C the middle of its opening, X and N its long way and the way it bulges, r its half sizes along X,
    across and out, thick its wall. at(a, h, l): the place a degrees round from X and h degrees down from the crown."""

    def __init__(s, C, X, N, r, thick):
        s.C, s.N = np.array(C, float), unit(*N); X = np.array(X, float); s.X = unit(*(X - s.N * (X @ s.N))); s.Y = np.cross(s.N, s.X); s.r, s.t = np.array(r, float), thick

    def __call__(s, a, h, l=0.0):
        a, h, l = np.broadcast_arrays(np.radians(np.asarray(a, float)), np.radians(np.asarray(h, float)), np.asarray(l, float)); u = np.stack([np.sin(h) * np.cos(a), np.sin(h) * np.sin(a), np.cos(h)], -1); n = u / s.r; n /= np.linalg.norm(n, axis=-1, keepdims=True)
        p = u * s.r + n * l[..., None]; return s.C + p[..., :1] * s.X + p[..., 1:2] * s.Y + p[..., 2:] * s.N

    def build(s, b, name, bone, out, into, rim, rr, n=27, deep=88.0):
        t = np.linspace(-0.985, 0.985, n); x, y = np.meshgrid(t, t, indexing="ij"); u, v = x * np.sqrt(1 - y * y / 2), y * np.sqrt(1 - x * x / 2); a, h = np.degrees(np.arctan2(v, u)), np.hypot(u, v) / 0.985 * deep
        A, I = s(a, h).reshape(-1, 3), s(a, h, -s.t).reshape(-1, 3); m = n * n; F = []; g = lambda i, j: i * n + j
        for i in range(n - 1):
            for j in range(n - 1):
                q = [g(i, j), g(i + 1, j), g(i + 1, j + 1), g(i, j + 1)]; F += [q, [m + k for k in q[::-1]]]
        R = [g(i, 0) for i in range(n)] + [g(n - 1, j) for j in range(1, n)] + [g(i, n - 1) for i in range(n - 2, -1, -1)] + [g(0, j) for j in range(n - 2, 0, -1)]
        F += [[R[i], m + R[i], m + R[(i + 1) % len(R)], R[(i + 1) % len(R)]] for i in range(len(R))]
        C = np.vstack([out(a.ravel(), h.ravel()) if callable(out) else np.tile(srgb(out), (m, 1)), into(a.ravel(), h.ravel()) if callable(into) else np.tile(srgb(into), (m, 1))])
        b.add(name, outward((np.vstack([A, I]), F)), None, bone, tint=C, fuse=False, surface="shell")
        if rim:
            b.add(name + "rim", outward(loop([s(k, deep, -s.t / 2) for k in np.linspace(0, 360, 28, endpoint=False)], rr, seg=10, per=2)), rim, bone, fuse=False, surface="shell")

    def lay(s, b, name, bone, M, lift, fine=10.0):
        """Marks on the outside, each (outline in degrees round and down, colour)."""
        k = s.r.mean() / 57.3; o = lambda u, v, l: s(np.ravel(u), np.ravel(v), np.ravel(np.broadcast_to(l, np.shape(np.ravel(u)))))
        for i, (O_, c) in enumerate(M):
            b.add(f"{name}{i}", outward(cutout(o, O_, lift * (1.0 if i % 2 == 0 else 1.9), lift, fine)), c, bone, fuse=False, surface="skin")


YELLOW, YELLOWDK, BLACK, SLATE, ORANGE, ORANGEDK, WHITE, BROWN, TEAL, INK = "#F6DC12", "#D8B50C", "#2B3130", "#444C4A", "#F27A1C", "#D25E10", "#F6F6F4", "#5A4248", "#3FC2C8", "#15191A"
q = 0.00114


def teeth(n, a0=0.0, tip=54.0, wide=1.0, base=87.0):
    """A ring of teeth round a shell's edge: a brown one, a white one in it."""
    M = []; w = 360 / n
    for i in range(n):
        c = a0 + w * i; k = w * 0.5 * wide; s = 7.0 * (0 if i % 2 else 1); M += [([(c - k, base), (c + k, base), (c + k * 0.12, tip + s)], BROWN), ([(c - k * 0.6, base), (c + k * 0.62, base), (c + k * 0.11, tip + s + 13)], WHITE)]
    return M


def add_masks(b, V):
    C = {"L": Shell(V.at(193, 178, 26), V.way(0.57, 0.82, 0.0), V.way(-0.76, 0.5, -0.36), np.array((108, 80, 92)) * q, 7 * q), "R": Shell(V.at(326, 246, 0), V.way(0.2, 0.98, 0.0), V.way(0.93, -0.1, -0.3), np.array((86, 62, 66)) * q, 6 * q)}
    dark = lambda a, h: srgb(YELLOW) + (srgb(YELLOWDK) - srgb(YELLOW)) * smoothstep(70, 25, h)[:, None]
    for t, s in C.items():
        a = "arm" + ("R" if t == "L" else "L"); s.build(b, "mask" + t, a, YELLOW, dark, INK, 4.6 * q); M = teeth(12, 10)
        for c in (45, 135, 225, 315):
            M += [([(c - 17, 34), (c, 21), (c + 19, 34), (c, 49)], BROWN), ([(c - 10, 34), (c, 26), (c + 12, 34), (c, 43)], ORANGE if c % 90 == 45 and c in (45, 225) else WHITE)]
        s.lay(b, "tooth" + t, a, M, 1.1 * q)
        for i, (x, w) in enumerate(((-22, 0.0), (22, 180.0))):        # the seams of the shell
            L = [s(x + w + k, h, 0.4 * q) for k, h in ((0, 60), (0, 30), (0, 4))]; b.add(f"seam{t}{i}", outward(tube(L, [0.7 * q, 1.0 * q, 0.7 * q], seg=6, per=5)), YELLOWDK, a, fuse=False, surface="skin")
    F = lambda n, bone, root, tip, w, d: V.fin(n, bone, *blade(root, tip, w), YELLOW, d, 3.6)
    F("fanL0", "armR", (170, 108), (113, 82), 13, -14); F("fanL1", "armR", (176, 104), (136, 48), 15, -10); F("fanL2", "armR", (184, 100), (166, 36), 17, -14)
    F("fanR0", "armL", (374, 214), (411, 158), 9, -34); F("fanR1", "armL", (376, 214), (419, 186), 9.5, -30); F("fanR2", "armL", (376, 216), (410, 216), 10, -34)
    return C


def blade(r, t, w):
    """The two edges of a feather that widens to a square end."""
    r, t = np.array(r, float), np.array(t, float); a = (t - r) / np.linalg.norm(t - r); s = np.array([-a[1], a[0]]); E = [(0, 0.35), (0.5, 0.75), (0.9, 1.0), (0.985, 0.8), (1.0, 0.0)]
    return [tuple(r + (t - r) * v + s * w * u) for v, u in E], [tuple(r + (t - r) * v - s * w * u) for v, u in E]


def spike(b, name, bone, P, c0, c1, seed=0):
    """A stiff black horn with flat faces."""
    W, F = hull(P, merge=5); rg = sibling("regirock"); b.add(name, (W, F), None, bone, tint=rg.lit(W, F, (INK, c0, c1), seed), fuse=False, surface="shell")


def add_beaks(b, V):
    A = V.at; X = lambda L, o=0: [A(p[0], p[1], p[2] + o) for p in L]          # the near claw stands before its mask
    spike(b, "beak0", "armR", X([(148, 118, 58), (192, 158, 62), (176, 196, 60), (120, 178, 62), (150, 150, 86), (165, 175, 84), (115, 143, 60)], 52), BLACK, SLATE, 1); spike(b, "beak1", "armR", X([(152, 119, 60), (160, 150, 80), (118, 145, 64), (97, 124, 58)], 52), BLACK, SLATE, 2)
    spike(b, "beak2", "armR", X([(122, 176, 60), (178, 188, 62), (152, 184, 86), (150, 240, 66), (107, 289, 64), (109, 262, 60), (128, 232, 74)], 52), BLACK, SLATE, 3)
    V.roll("armR", "armR", [(172, 172, 112, 10), (186, 206, 112, 10), (199, 240, 92, 7.5), (212, 268, 46, 5.5), (230, 272, 12, 7)], BLACK)
    spike(b, "beak3", "armL", X([(318, 292, 34), (334, 278, 36), (344, 310, 34), (352, 346, 32), (328, 405, 30), (324, 378, 30), (312, 322, 34), (330, 330, 50)]), BLACK, SLATE, 4); V.roll("armL", "armL", [(328, 300, 36, 8), (312, 286, 36, 6), (292, 281, 28, 5), (268, 282, 12, 6)], BLACK)
    V.lump("wristR", "armR", 214, 267, 40, (13.5, 18.5, 14), YELLOW); V.lump("wristL", "body", 269, 289, 14, (12, 16, 12), YELLOW, 20)
    V.roll("bandR", "armR", [(201, 267, 48, 1.0), (214, 268, 55, 1.4), (227, 267, 48, 1.0)], YELLOWDK, seg=8); V.roll("bandL", "body", [(258, 287, 19, 0.9), (269, 289, 27, 1.2), (280, 291, 18, 0.9)], YELLOWDK, seg=8)


def add_body(b, V):
    V.flesh("torso", "body", [(252, 262, 0, 14), (246, 276, 0, 18), (238, 296, 0, 15), (232, 316, 0, 14)], BLACK); V.lump("hips", "body", 236, 329, 0, (35, 17, 30), ORANGE)
    V.leaf("tail0", "body", [(232, 336, 4, 14), (244, 380, 10, 24), (262, 430, 8, 18), (273, 476, 4, 0.8)], ORANGE, 0.55); V.leaf("tail1", "body", [(214, 338, 4, 9), (203, 366, 6, 13), (197, 396, 6, 10), (191, 424, 4, 0.8)], ORANGE, 0.6); V.leaf("tail2", "body", [(256, 336, -4, 8), (274, 358, -6, 12), (294, 382, -8, 9), (308, 399, -10, 0.8)], ORANGE, 0.6)
    V.leaf("tail3", "body", [(240, 334, 20, 9), (246, 362, 26, 12), (252, 384, 24, 8), (258, 404, 20, 0.8)], ORANGE, 0.6); V.leaf("tail4", "body", [(230, 336, -18, 10), (222, 376, -26, 14), (226, 412, -26, 10), (232, 440, -24, 0.8)], ORANGEDK, 0.6); V.leaf("tail5", "body", [(246, 336, -18, 9), (262, 372, -28, 13), (274, 410, -30, 0.8)], ORANGEDK, 0.6)
    V.leaf("apron", "body", [(236, 332, 28, 11), (234, 314, 20, 7), (232, 296, 17, 0.8)], ORANGE, 0.4); V.leaf("elbow", "armR", [(212, 282, 34, 5), (206, 292, 32, 5), (202, 302, 30, 0.8)], ORANGE, 0.5)


def add_head(b, V, H):
    b.add("skull", H.ball(0, 0, 0, np.array((28, 26, 27)) * q), BLACK, "head"); b.add("bill", outward(H.tube([(0, 20 * q, -8 * q, 8.5 * q), (0, 30 * q, -12 * q, 6 * q), (0, 34 * q, -20 * q, 0.7 * q)], seg=14)), ORANGE, "head", fuse=False, surface="shell")
    for s in (1, -1):                              # the cowl's points over the brow and down the cheeks
        lock(b, f"brow{s}", [H(*(np.array(p) * q)) for p in ((s * 4, 24, 0), (s * 5, 22, 14), (s * 6, 8, 25), (s * 6, -14, 27))], np.array([2, 6, 8, 5]) * q, H.U, ORANGE, "head", f=0.6, fuse=False, seg=10); lock(b, f"jowl{s}", [H(*(np.array(p) * q)) for p in ((s * 14, -6, -14), (s * 20, 6, -22), (s * 12, 20, -24))], np.array([10, 8, 0.8]) * q, H.F, ORANGE, "head", f=0.6, fuse=False, seg=10)
    V.leaf("spur", "head", [(276, 236, 4, 9), (294, 234, 4, 6), (313, 232, 2, 0.8)], ORANGE)
    COMB = [(240, 236), (232, 213), (247, 214), (241, 202), (257, 203), (246, 188), (262, 187), (252, 169), (270, 168), (261, 142), (285, 145), (266, 100), (243, 40), (266, 62), (281, 78), (293, 100), (302, 124), (301, 88), (290, 39), (304, 62), (316, 96), (323, 162), (326, 137), (349, 157), (328, 184), (304, 206), (288, 224), (290, 236), (272, 248), (252, 246)]
    V.sail("comb", "head", COMB, lambda X, Y: srgb(ORANGE) + (srgb(ORANGEDK) - srgb(ORANGE)) * smoothstep(150, 250, Y)[:, None], -2, 5.0)
    V.leaf("flame0", "head", [(322, 164, -2, 5), (315, 118, -2, 12), (306, 72, -2, 9), (290, 37, -2, 0.8)], YELLOW, 0.75); V.leaf("flame1", "head", [(337, 160, -2, 9), (337, 124, -2, 11), (337, 98, -2, 7), (337, 72, -2, 0.8)], YELLOW, 0.75)


def tapu_koko(src, out):
    k = Kit(src, coat="skin"); b = lx.Beast(k); V = Easel(b, q, 243, 556, flip=True); H = Head(V, V.at(256, 246, 8), 24, 6); O = unit(*(V.N + 0.17 * Z))
    add_head(b, V, H); face = b.skin(0.0034); add_body(b, V); tree = b.skin(0.0042); add_masks(b, V); add_beaks(b, V)
    V.marks("breast", "body", tree, [([(229, 274), (238, 279), (236, 271), (240, 270), (242, 290)], WHITE)], lift=1.0)
    F = Flank(V, H)
    for s in (1, -1):                              # white and yellow war paint sweeping back over each eye
        for i, (L, w, c) in enumerate((([(9, 30), (13, 14), (10, 0)], 4.0, WHITE), ([(17, 26), (20, 13), (17, 2)], 4.5, WHITE), ([(23, 20), (25, 8), (22, 0)], 4.0, YELLOW))):
            P = []
            for x, z in [p[:2] for p in spline([(*p, 0) for p in L], n=7)]:
                h = face.ray_cast(Vector(H(s * x * q, 60 * q, z * q)), Vector(-H.F))[0]; P.append(np.array(h) if h is not None else H(s * x * q, 0, z * q))
            lock(b, f"paint{s}{i}", P, np.array([0.6, 0.8, 0.95, 1, 0.9, 0.7, 0.25]) * w * 0.6 * q, H.F, c, "head", f=0.35, fuse=False, seg=8, surface="skin")
    b.build(voxel=0.004, smooth=3, band=0.002, wband=0.02); E = []
    for s in (1, -1):
        d = H.way(s * 0.34, 1, -0.08); h = face.ray_cast(Vector(H(s * 12.5 * q, 0, -4 * q) + d * 0.1), Vector(-d)); E.append((np.array(h[0]), d))
    hy.gaze(b, face, E, (9.5 * q, 8 * q), [(-1.0, -0.35), (-0.4, 0.3), (0.4, 0.8), (1.0, 0.95), (0.9, 0.0), (0.4, -0.8), (-0.4, -0.85)], [(None, WHITE, None), (so.oval(0.6, 0.72, (0.0, -0.08)), TEAL, None), (so.oval(0.3, 0.38, (0.0, -0.06)), "#7A2A1C", None), (so.oval(0.15, 0.18, (-0.14, 0.16)), "#FFFFFF", None)], INK, brow=(0.2, 0.4), rim=1.2, line=0.32, fine=0.005, base=0.0016, shut="#E9ECEC")
    k.export(out)


if __name__ == "__main__":
    tapu_koko(*args())
