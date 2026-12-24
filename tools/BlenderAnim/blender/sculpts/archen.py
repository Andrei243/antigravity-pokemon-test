# Archen (No. 566) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/archen.py -- <the export's Archen.glb> <out.glb>
# From its two pictures: the first bird, and not sure of it yet. A lizard's red face under a blue hood with an eye as round as a
# button, a yellow body in a red collar, arms that end in claws and blue quills together, and one blue feather held up
# behind. In the picture's pixels (560) on latias.py's shortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
RED, REDLT, REDDK, BLUE, BLUELT, BLUEDK, YEL, YELLT, YELDK, WHITE, INK = "#D04A50", "#EC8084", "#8E2A34", "#3A92D4", "#7CC0F0", "#22609A", "#F2C060", "#FADF9C", "#BE8C34", "#FAFAF6", "#17131A"
B = L_.Short(280, 546, 0.00245, 0.88); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def stone(b, n, P, bone, base, light, dark, merge=3, surface="shell"):
    """A block with flat faces from its corners, each face shaded by the way it looks."""
    V, F = hull(P, merge=merge); V = np.array(V); K = np.zeros((len(V), 3)); L = unit(*(N * 0.55 - E * 0.25 + UP * 0.6))
    for f in F:
        q = V[list(f)]; m = np.cross(q[1] - q[0], q[2] - q[0]); a = float(np.clip((m / max(1e-12, np.linalg.norm(m))) @ L, -1, 1)); K[list(f)] = srgb(base) * (1 - abs(a)) + srgb(light if a > 0 else dark) * abs(a)
    b.add(n, (V, F), None, bone, tint=K, fuse=False, surface=surface)


def sharp(P, f=0.12):
    """A line's corners kept: each is two points close by."""
    P = [np.array(p, float) for p in P]; O = [P[0]]
    for a, p, c in zip(P, P[1:], P[2:]): O += [p + (a - p) * f, p + (c - p) * f]
    return O + [P[-1]]


def ringed(c, rs, zs, n=10, q=0.2, sq=1.0):
    return [np.array(c) + (E * math.cos(a) + N * math.sin(a) * sq) * r * Q - UP * z * Q for r, z in zip(rs, zs) for a in np.linspace(0, 2 * math.pi, n + 1)[:-1] + q]


def shag(J, n, c, d, r, count, size, bone, colour, up=None, lift=0.35, flat=1.0, seed=0):
    """A ring of pointed tufts round c, lying along d (a direction) with their tips outward by lift."""
    d = unit(*d); s = unit(*np.cross(d, (0.3, 0.1, 1.0) if abs(d[2]) < 0.9 else (1.0, 0.2, 0.0))); t = np.cross(d, s); c = np.array(c); rs = np.random.RandomState(seed)
    for i in range(count):
        a = i * 2 * math.pi / count + 0.2 * rs.rand(); v = s * math.cos(a) + t * math.sin(a) * flat; w = size * (0.85 + 0.35 * rs.rand()); J(f"{n}{i}", tube([c + v * r * 0.75 - d * w * 0.5, c + v * r * (0.98 + lift * 0.25) + d * w * 0.25, c + v * r * (1 + lift * 0.6) + d * w], [w * 0.42, w * 0.32, 0.0014], seg=12, per=6), bone, colour, "fur")


def archen(src, out):
    k = Kit(src, coat="scales"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=YEL: b.add(n, s, c, bone); T = lambda L, R, sg=28: tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=9); J = lambda n, s, bone, c, m="skin": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    A("body", ell(at(270, 420, 0.0), (41 * Q, 40 * Q, 44 * Q), sub=5)); A("rump", T([(276, 432, -0.02), (300, 420, -0.05), (322, 396, -0.055)], [30, 24, 14], 26), "tail", RED); A("skull", ell(at(256, 312, 0.0), (50 * Q, 46 * Q, 52 * Q), sub=5), "head", BLUE); A("neck", T([(262, 340, 0.0), (270, 390, 0.0)], [34, 24], 28), "head", BLUE); A("face", T([(244, 306, 0.0), (212, 310, 0.0), (178, 318, 0.0), (160, 326, 0.0)], [44, 39, 31, 21], 32), "head", RED); A("jaw", T([(248, 344, 0.0), (212, 350, 0.0), (184, 348, 0.0)], [16, 17, 13], 24), "head", RED)
    shag(J, "collar", at(270, 378, 0.0), UP * 0.45, 30 * Q, 11, 0.052, "body", RED, lift=1.8, seed=3); shag(J, "collarb", at(270, 384, 0.0), -UP * 0.4, 28 * Q, 9, 0.042, "body", RED, lift=1.5, seed=5)
    # arms that are wings: a feathered sleeve, claws, blue quills under it
    def wing(t, L, R, quills, blues, claws, bn, d0):
        A("arm" + t, T(L, R, 26), bn)
        for i, (p, q, r) in enumerate(quills): J(f"quill{t}{i}", T([(*p, d0), ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2, d0 + 0.006), (*q, d0)], [r, r * 1.05, r * 0.45], 18), bn, YEL, "fur")
        for i, (p, q, r) in enumerate(blues): J(f"blue{t}{i}", T([(*p, d0 - 0.03), ((p[0] * 0.4 + q[0] * 0.6), (p[1] * 0.4 + q[1] * 0.6), d0 - 0.034), (*q, d0 - 0.034)], [r * 0.7, r, r * 0.4], 18), bn, BLUE, "fur")
        for i, (p, q) in enumerate(claws): J(f"claw{t}{i}", T([(*p, d0 + 0.028), ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2, d0 + 0.034), (*q, d0 + 0.03)], [6.5, 5.5, 0.7], 14), bn, WHITE, "shell")
    sx = lambda G, x0, f: [tuple(sx(p, x0, f) if isinstance(p, (tuple, list)) else p for p in g_) if isinstance(g_[0], (tuple, list)) else (x0 + (g_[0] - x0) * f, *g_[1:]) for g_ in G] if isinstance(G, list) else (x0 + (G[0] - x0) * f, *G[1:])
    wing("L", *(lambda L, R, a, c, d: (sx(L, 246, 0.86), R, sx(a, 246, 0.86), sx(c, 246, 0.86), sx(d, 246, 0.86)))([(246, 400, -0.02), (208, 426, -0.02), (160, 416, -0.005), (124, 412, 0.01)], [17, 18, 25, 21], [((126, 408), (96, 402), 12), ((126, 418), (92, 422), 12), ((132, 430), (108, 442), 12), ((152, 434), (132, 456), 12), ((172, 436), (158, 456), 11)], [((130, 430), (72, 466), 15), ((138, 440), (76, 482), 14), ((146, 446), (96, 492), 14), ((156, 448), (118, 490), 13)], [((104, 400), (92, 390)), ((124, 398), (120, 384))][:0] + [((106, 408), (90, 392)), ((126, 404), (120, 384))]), "wingL", 0.01)
    wing("R", *(lambda L, R, a, c, d: (sx(L, 296, 0.86), R, sx(a, 296, 0.86), sx(c, 296, 0.86), sx(d, 296, 0.86)))([(296, 402, 0.02), (328, 430, 0.03), (360, 468, 0.045), (380, 492, 0.05)], [17, 22, 30, 26], [((392, 484), (424, 490), 13), ((394, 494), (424, 506), 13), ((386, 504), (410, 520), 13), ((370, 506), (382, 528), 12), ((352, 494), (354, 518), 12)], [((388, 470), (436, 456), 14), ((398, 480), (462, 478), 16), ((398, 494), (468, 514), 16), ((392, 504), (440, 542), 15)], [((364, 506), (360, 540)), ((386, 504), (398, 540))]), "wingR", 0.05)
    # the tail and its one feather
    [J(f"tuft{i}", T([(292 + 4 * i, 414 - 6 * i, -0.05), ((292 + x) / 2, (414 + y) / 2, -0.05 + z), (x, y, -0.05 + z)], [13, 12, 1], 18), "tail", RED, "fur") for i, (x, y, z) in enumerate(((308, 346, 0.02), (330, 362, 0.03), (352, 378, 0.0), (358, 402, 0.02), (330, 424, 0.03), (322, 356, -0.04)))]
    J("quillt", T([(316, 402, -0.05), (356, 372, -0.055), (398, 346, -0.06)], [8, 5.5, 4], 16), "tail", RED, "fur"); P = [np.array(at(x, y, -0.058)) for x, y in ((362, 368), (384, 322), (426, 306), (462, 292), (430, 346), (396, 368))]; c = np.mean(P, axis=0); stone(b, "feather", P + [c + N * 0.016, c - N * 0.016], "tail", BLUE, BLUELT, BLUEDK, 2, "fur")
    for t, x, fx, d in (("L", 254, 236, 0.0), ("R", 292, 298, 0.03)):
        A("thigh" + t, T([(x, 440, d * 0.7), (x, 466, d)], [22, 14], 22), "leg" + t); J("shin" + t, T([(x, 460, d), ((x + fx) / 2 + 4, 484, d), (fx + 4, 508, d)], [9, 8.5, 10], 18), "leg" + t, RED, "scales")
        for i, (u, v, z) in enumerate(((-32, 8, 0.01), (-10, 12, 0.05), (14, 10, 0.04))): J(f"toe{t}{i}", T([(fx + 4, 506, d), (fx + u * 0.6, 508 + v * 0.7, d + z * 0.7), (fx + u, 508 + v, d + z)], [10, 9, 8.5], 16), "leg" + t, RED, "scales"); J(f"nail{t}{i}", T([(fx + u, 506 + v, d + z), (fx + u * 1.2 - 1, 514 + v, d + z * 1.25 + 0.006), (fx + u * 1.32 - 2, 526 + v, d + z * 1.4 + 0.01)], [7.5, 6, 0.7], 14), "leg" + t, WHITE, "shell")
    X = lambda P: B.back(P)[0]; dep = lambda P: P @ N; poly = lambda O, front=0.0, soft=1.3: (lambda P: smoothstep(soft, -soft, U.apart(X(P), O)) * (P @ N > front))
    HD = ["skull", "face", "jaw", "neck"]; b.paint(lambda P: smoothstep(1.2, -1.2, X(P)[:, 0] - 246 - 0.10 * (300 - X(P)[:, 1])) * smoothstep(1.2, -1.2, X(P)[:, 1] - 364), RED, on=HD); b.paint(lambda P: smoothstep(-1.2, 1.2, X(P)[:, 0] - 246 - 0.10 * (300 - X(P)[:, 1])), BLUE, on=HD); b.paint(lambda P: 0.4 * smoothstep(0.02, -0.12, dep(P)), YELDK, on=["body"]); b.paint(lambda P: 0.55 * smoothstep(1.6, 0.3, np.abs(X(P)[:, 1] - 334)) * (X(P)[:, 0] < 244), REDDK, on=HD)
    from mathutils import Vector
    tree = b.skin(0.007, 4); on = lambda x, y: (lambda h: 0.0 if h is None else 0.6 - (Vector(at(x, y, 0.6)) - h).length)(tree.ray_cast(Vector(at(x, y, 0.6)), Vector(-N))[0]); Z = sibling("zekrom"); Z.B, Z.Q, Z.at = B, Q, at
    def line(n, pts, r, col, bone, s=1, up=0.0006, rays=None):
        R = [tree.ray_cast(Vector(np.array(at(x, y, 0.0)) + N * 0.5 * s), Vector(-N * s))[0] for x, y in pts]; R = [np.array(p) + N * s * up for p in R if p is not None]; J(n, tube(R, [r] * len(R), seg=8, per=5), bone, col)
    [line(f"scute{i}{s}", [tuple(p) for p in sharp(L)], 0.0026, REDDK, "head", s) for s in (1, -1) for i, L in enumerate(([(150, 312), (180, 316), (204, 306), (244, 312)], [(204, 306), (208, 284)], [(180, 316), (176, 332)], [(204, 306), (186, 292), (166, 300)]))]
    for s in (1, -1):
        for i, (x, y, l) in enumerate(((194, 338, 12), (230, 330, -12))):
            h = np.array(tree.ray_cast(Vector(np.array(at(x, y, 0.0)) + N * 0.35 * s), Vector(-N * s))[0]); J(f"fang{s}{i}", tube([h - N * s * 0.006 + UP * l * 0.6 * Q, h + N * s * 0.005, h + N * s * 0.004 - UP * l * Q], [6.5 * Q, 5 * Q, 0.7 * Q], seg=12, per=6), "head", WHITE, "shell")
    b.build(voxel=0.0066, smooth=4, band=0.003, wband=0.03)
    EYE = [(math.cos(t), math.sin(t)) for t in np.linspace(0, 2 * math.pi, 25)[:-1]]
    def look(u, v):
        c = np.tile(srgb(WHITE), (len(u), 1)); c[np.hypot((u + 0.02) / 0.36, v / 0.42) < 1] = srgb(INK); return c
    L_.eyes(b, k, B, [(at(266, 312, 0.0), N * 0.98 - E * 0.1), (at(266, 312, 0.0), -N * 0.98 - E * 0.1)], (0.041, 0.060), EYE, look, BLUE, rimwide=1.08, cut=(0.3, 0.4), shut=0.8, lw=0.2); k.export(out)


if __name__ == "__main__":
    archen(*args())
