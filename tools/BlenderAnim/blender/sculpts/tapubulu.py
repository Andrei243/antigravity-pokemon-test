# Tapu Bulu sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/tapubulu.py -- "<the export's Tapu Bulu.glb>" <out.glb>
# From its 3D picture, laid out in its pixels on the plane the game's front camera sees (tapukoko.py's Easel): a black bull that
# hangs in the air under its own mask. The mask is a great red yoke of planks, a block over the brow and a wing to each side
# with teeth along the edge, two horns tipped in gold on it; below, a heavy teardrop of a body with a ring in its nose,
# red hoops at the shoulders, thick arms in gold bells for hands, and for a tail a golden bell with a black clapper.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, unit, spline, loop, hull, outward, args, sibling

tk = sibling("tapukoko"); hy, lx, lock, so, ball, Z, Head, laid, Flank, line, oval, Easel, spike, cutout = tk.hy, tk.lx, tk.lock, tk.so, tk.ball, tk.Z, tk.Head, tk.laid, tk.Flank, tk.line, tk.oval, tk.Easel, tk.spike, tk.cutout
lit = sibling("regirock").lit
RED, REDLT, REDDK, BLACK, SLATE, GOLD, GOLDLT, GOLDDK, WHITE, BROWN, TEAL, INK = "#E2382F", "#F4564A", "#A8201E", "#2B302F", "#434B49", "#E8CF16", "#F7E53A", "#B39A0C", "#F6F5F3", "#5C454B", "#3EC4C6", "#141817"
q = 0.00147


def add_body(b, V):
    b.add("body", hy.turned(V, [(176, 0), (182, 28), (200, 42), (225, 53), (250, 59), (272, 57), (292, 44), (307, 22), (314, 0)], lambda y: 268 + 4 * smoothstep(240, 310, y), deep=0.88), BLACK, "body")
    V.flesh("stem", "body", [(291, 300, -4, 17), (292, 330, -4, 15), (292, 345, -4, 14)], BLACK); b.paint(lambda P: 0.7 * np.exp(-(((np.stack(V.pic(P), 1) - (248, 258)) / (30, 36)) ** 2).sum(1)) * (P @ V.N > 0), SLATE, on=["body"])
    V.flesh("armR", "armR", [(302, 268, 18, 22), (332, 284, 24, 21), (346, 310, 34, 21.5), (334, 334, 46, 19.5), (316, 345, 54, 15.5)], BLACK); V.flesh("armL", "armL", [(222, 276, 4, 20), (198, 292, 6, 20), (184, 316, 16, 20), (194, 336, 30, 17.5), (208, 346, 40, 14.5)], BLACK)
    for t, X, Y, d, e, r in (("R", 313, 278, 26, V.way(0.86, 0.28, 0.42), (21, 34)), ("L", 219, 280, 14, V.way(-0.9, 0.05, 0.42), (21, 33))):      # the hoops at the shoulders
        n = unit(*e); y = unit(*(Z - n * (Z @ n))); x = np.cross(y, n); c = V.at(X, Y, d); b.add("hoop" + t, outward(loop([c + (x * math.cos(a) * r[0] + y * math.sin(a) * r[1]) * q for a in np.linspace(0, 2 * math.pi, 24, endpoint=False)], 12.5 * q, seg=14, per=2)), RED, "body", fuse=False, surface="shell")
        for i, a in enumerate((0.6, 2.4, 3.9, 5.4)):
            o = x * math.cos(a) * r[0] + y * math.sin(a) * r[1]; w = unit(*o); p = c + o * q; b.add(f"notch{t}{i}", outward(loop([p + (w * math.cos(k) + n * math.sin(k)) * 12.7 * q for k in np.linspace(0, 2 * math.pi, 12, endpoint=False)], 0.75 * q, seg=6, per=2)), REDDK, "body", fuse=False, surface="skin")


def add_hands(b, V):
    """A gold cuff that flares, then the bell itself, slit and open."""
    for t, L, m in (("R", [(330, 340, 46, 16.5), (318, 345, 54, 18), (308, 349, 60, 17)], (290, 354, 70)), ("L", [(200, 341, 34, 15.5), (210, 346, 42, 16.5), (219, 350, 50, 15.5)], (236, 358, 62))):
        a = "arm" + t; V.roll("cuff" + t, a, L, GOLD, seg=22, per=4)
        for i, (X, Y, d, w) in enumerate(L[:2]):
            p, e = V.at(X, Y, d), unit(*(V.at(*L[2][:3]) - V.at(*L[0][:3]))); y = unit(*(Z - e * (Z @ e))); x = np.cross(y, e); b.add(f"band{t}{i}", outward(loop([p + (x * math.cos(k) + y * math.sin(k)) * (w + 0.4) * q for k in np.linspace(0, 2 * math.pi, 16, endpoint=False)], 1.1 * q, seg=6, per=2)), GOLDDK, a, fuse=False, surface="skin")
        X, Y, d = m; V.lump("bell" + t, a, X, Y, d, (21, 21, 20), GOLD, sub=4)
        n = V.way(0.55 if t == "L" else -0.45, -0.25, 0.8); c = V.at(X, Y, d) + n * 13 * q; y = unit(*(Z - n * (Z @ n))); x = np.cross(y, n); b.add("mouth" + t, outward(ball(c, np.array((8.5, 9.0, 12.5)) * q, x, y, sub=3)), INK, a, fuse=False, surface="skin")
        b.add("lip" + t, outward(loop([c + n * 5.5 * q + (x * math.cos(k) * 10 + y * math.sin(k) * 14) * q for k in np.linspace(0.5, 2 * math.pi + 0.5, 18, endpoint=False)], 3.4 * q, seg=10, per=2)), GOLD, a, fuse=False, surface="shell")


def add_bell(b, V):
    V.roll("neck", "body", [(292, 332, -4, 8), (290, 366, -4, 8), (288, 380, -4, 9)], GOLD); c = lambda Y, r, a: V.at(286, Y, -4) + (V.E * math.cos(a) + V.N * math.sin(a)) * r * q
    R = [(376, 9), (383, 15), (391, 25), (400, 33), (412, 36), (426, 35), (440, 32.5), (454, 29.5), (464, 28.5)]; S = spline([(y, r, 0) for y, r in R], per=4)[:, :2]; m = 40; n = len(S); W, F = [], []
    for k, o in enumerate((0.0, 3.6)):
        W += [c(y, max(r - o, 1), 2 * math.pi * j / m) for y, r in S for j in range(m)]
    g = lambda k, i, j: k * n * m + i * m + j % m
    for i in range(n - 1):
        for j in range(m):
            F += [[g(0, i, j), g(0, i, j + 1), g(0, i + 1, j + 1), g(0, i + 1, j)], [g(1, i, j), g(1, i + 1, j), g(1, i + 1, j + 1), g(1, i, j + 1)]]
    for j in range(m):
        F += [[g(0, n - 1, j), g(0, n - 1, j + 1), g(1, n - 1, j + 1), g(1, n - 1, j)], [g(0, 0, j), g(1, 0, j), g(1, 0, j + 1), g(0, 0, j + 1)]]
    T = np.vstack([np.tile(srgb(GOLD), (n * m, 1)), np.tile(srgb(GOLDDK) * 0.6, (n * m, 1))]); b.add("tailbell", outward((np.array(W), F)), None, "body", tint=T, fuse=False, surface="shell")
    b.add("lipT", outward(loop([c(463, 27.5, a) for a in np.linspace(0, 2 * math.pi, 24, endpoint=False)], 3 * q, seg=10, per=2)), GOLD, "body", fuse=False, surface="shell"); V.leaf("clapper", "body", [(284, 440, -4, 11), (285, 456, -4, 11), (280, 468, -2, 7), (270, 473, 0, 0.8)], BLACK, 0.9, surface="shell")
    for i, y in enumerate((388, 393)):
        r = np.interp(y, *zip(*R)); b.add(f"ringT{i}", outward(loop([c(y, r + 0.3, a) for a in np.linspace(0, 2 * math.pi, 20, endpoint=False)], 1.0 * q, seg=6, per=2)), INK, "body", fuse=False, surface="skin")
    pts = []; k = 16                              # a crown of zigzag round it, tall and low by turns
    for i in range(k):
        a = 2 * math.pi * i / k; y = 442 if i % 2 == 0 else (418 if i % 4 == 1 else 428); pts.append(c(y, np.interp(y, *zip(*R)) + 0.4, a))
    for i in range(k):
        A, B = pts[i], pts[(i + 1) % k]; M = [A, (A + B) / 2 * 1.0, B]; o = V.at(286, 430, -4); e = M[1] - o; e[2] = 0; M[1] = M[1] + unit(*e) * 0.9 * q; b.add(f"zig{i}", outward(tube(M, [1.35 * q] * 3, seg=6, per=2)), INK, "body", fuse=False, surface="skin")


def add_mask(b, V, M):
    """The yoke, in its own axes: s to its left, f forward, z up, in pixels."""
    P = lambda *L: [M(*(np.array(p, float) * q)) for p in L]
    def block(n, L, tones=(REDDK, RED, REDLT), seed=0, merge=5):
        W, F = hull(P(*L), merge=merge); b.add(n, (W, F), None, "head", tint=lit(W, F, tones, seed), fuse=False, surface="shell")
    block("brow", [(s * a, f, z) for s in (1, -1) for a, f, z in ((47, 84, -36), (45, 78, 26), (49, -66, -28), (42, -60, 40), (40, 20, 46))], seed=1); block("ridge", [(s * a, f, z) for s in (1, -1) for a, f, z in ((30, -84, 6), (26, -84, 62), (28, -40, 34), (24, -44, 58))], seed=2)
    for s in (1, -1):
        block(f"wing{s}", [(s * a, f, z) for a, f, z in ((42, 44, -30), (42, 34, 22), (40, -56, 30), (42, -70, -14), (120, 44, -33), (120, 22, 22), (120, -44, 24), (206, 40, -44), (206, 26, -10), (206, 4, 2), (206, -36, -4), (206, -46, -36))], seed=3 + s)
        # the hollow end, edged in black
        E = P(*[(s * 206.5, f, z) for f, z in ((40, -44), (26, -10), (4, 2), (-36, -4), (-46, -36))]); b.add(f"edge{s}", outward(loop([p for a_, b_ in zip(E, E[1:] + E[:1]) for p in (a_ * 0.96 + b_ * 0.04, a_ * 0.5 + b_ * 0.5, a_ * 0.04 + b_ * 0.96)], 3.2 * q, seg=8, per=2)), INK, "head", fuse=False, surface="shell")
    for s, base, tip in ((-1, (-25, 4, 38), (-22, 14, 122)), (1, (25, 4, 38), (16, 14, 128))):
        A, T = np.array(base, float), np.array(tip, float); out = np.array((s * 6, -10, 0.0)); L = [A, A + (T - A) * 0.3 + out * 0.7, A + (T - A) * 0.52 + out, A + (T - A) * 0.8 + out * 0.6, T]; W = P(*L); r = np.array([17.5, 15, 14, 8, 0.8]) * q
        k = 9; e = [unit(*(W[min(i + 1, 4)] - W[max(i - 1, 0)])) for i in range(5)]; ring = lambda i, g=1.0: [W[i] + (math.cos(a) * unit(*np.cross(e[i], M.F)) + math.sin(a) * unit(*np.cross(e[i], np.cross(e[i], M.F)))) * r[i] * g for a in np.linspace(0, 2 * math.pi, k, endpoint=False)]
        for n, (i, j), c in (("root", (0, 2), (INK, BLACK, SLATE)), ("gold", (2, 4), (GOLDDK, GOLD, GOLDLT))):
            pts = sum([ring(i_, 1.0 if n == "root" else 1.05) for i_ in range(i, j + 1)], []); Q, F = hull(pts, merge=2); b.add(f"horn{s}{n}", (Q, F), None, "head", tint=lit(Q, F, c, 7), fuse=False, surface="shell")
        V_ = W[3] * 0.22 + W[4] * 0.78; b.add(f"horn{s}tip", outward(tube([V_ - (W[4] - W[3]) * 0.05, V_, W[4] + (W[4] - W[3]) * 0.03], [3.0 * q, 2.6 * q, 0.6 * q], seg=9, per=3)), INK, "head", fuse=False, surface="shell")


def sharp(O_):
    """An outline whose corners stay corners where laid would round them."""
    return [tuple(np.array(p) * (1 - t) + np.array(e) * t) for p, e in zip(O_, O_[1:] + O_[:1]) for t in (0.0, 0.05, 0.95)]


def add_paint(b, V, M):
    """The teeth along the wings' lower edges, before and behind, and the diamonds by the brow."""
    T = V.tree("wing", "brow"); g = lambda s, f0: lambda X, Y, l: np.stack([M(s * x * q, f0 * q, z * q) for x, z in zip(np.ravel(X), np.ravel(Y))])
    for s in (1, -1):
        for w, f0, out in (("f", 60, M.F), ("b", -80, -M.F)):
            low = lambda x: -31 - 13 * max(0, (x - 120) / 86) if w == "f" else -14 - 22 * max(0, (x - 60) / 146); D = []
            for i in range(5):
                x = 62 + 27 * i; k = 13.5; z0 = low(x); h = (36, 27, 38, 27, 31)[i]; D += [([(x - k, z0 + 1), (x + k, z0 + 0.5), (x + 3, z0 + h)], BROWN), ([(x - k * 0.62, z0 + 1), (x + k * 0.66, z0 + 0.5), (x + 2.5, z0 + h * 0.66)], WHITE)]
            D += [([(192, low(192) + 1), (204, low(204) + 1), (204, low(204) + 20), (192, low(192) + 26)], BROWN), ([(196, low(196) + 1), (203, low(203) + 1), (202, low(203) + 11)], WHITE)]
            if w == "f":
                D += [([(50, 14), (62, 3), (74, 14), (62, 25)], BROWN), ([(55, 14), (62, 8), (69, 14), (62, 20)], WHITE), ([(50, -8), (58, -16), (66, -8), (58, 0)], BROWN), ([(54, -8), (58, -12.5), (62.5, -8), (58, -3.5)], GOLD)]
            for i, (O_, c) in enumerate(D):
                laid(b, f"tooth{s}{w}{i}_", "head", T, g(s, f0), out, [(sharp(O_), c)], lift=(1.0 if i % 2 == 0 else 2.0) * q, fine=14)
    for i, z in enumerate((-20, 2)):               # the planks' joints across the brow
        laid(b, f"plank{i}_", "head", T, g(1, 90), M.F, [([(-40, z), (-6, z + 1), (-6, z + 2.4), (-40, z + 1.4)], REDDK), ([(4, z + 9), (38, z + 8), (38, z + 9.4), (4, z + 10.4)], REDDK)], lift=1.0 * q, fine=14)


def add_face(b, V, tree):
    V.marks("band", "body", tree, [([(254, 227), (276, 230), (288, 220), (292, 228), (278, 238), (256, 234)], RED), ([(216, 231), (224, 224), (228, 231), (219, 239)], RED)], lift=1.0)
    V.marks("war", "body", tree, [([(272, 243), (290, 239), (302, 232), (305, 238), (291, 245), (274, 247)], WHITE), ([(249, 266), (278, 255), (286, 249), (293, 238), (292, 260), (270, 270), (249, 280)], WHITE), ([(214, 257), (221, 266), (231, 269), (233, 281), (220, 275), (213, 269)], WHITE), ([(214, 238), (222, 240), (215, 243)], WHITE)], lift=1.0)
    n = V.way(-0.42, 0, 0.9); c = V.at(238, 228, 50); y = Z; x = unit(*np.cross(y, n)); b.add("ringN", outward(loop([c + (x * math.cos(k) * 12.5 + y * math.sin(k) * 14.5) * q for k in np.linspace(0, 2 * math.pi, 24, endpoint=False)], 3.6 * q, seg=12, per=2)), WHITE, "body", fuse=False, surface="shell")
    V.leaf("nose", "body", [(240, 204, 42, 8), (240, 216, 50, 8.5), (241, 233, 50, 0.8)], GOLD, 0.6, surface="shell")


def tapu_bulu(src, out):
    k = Kit(src, coat="skin"); b = lx.Beast(k); V = Easel(b, q, 262, 528); M = Head(V, V.at(252, 149, 8), 27, 3); add_body(b, V); tree = b.skin(0.0052); add_face(b, V, tree); add_hands(b, V); add_bell(b, V); add_mask(b, V, M); add_paint(b, V, M); b.build(voxel=0.0052, smooth=3, band=0.0026, wband=0.03)
    O = unit(*(V.N + 0.17 * Z)); E = []; F = Flank(V, Head(V, V.at(262, 215, 0), 27))
    h = tree.ray_cast(Vector(V.at(263, 217, 60) + 0.2 * O), Vector(-O)); p = np.array(h[0]); n = unit(*(np.array(h[1]) + V.N * 0.3)); S_ = F.B.S; m = F.turn(p[None])[0]
    hy.gaze(b, tree, [(p, n), (m, n - 2 * (n @ S_) * S_)], (9.5 * q, 8.5 * q), [(-1.0, -0.2), (-0.5, 0.45), (0.2, 0.8), (0.9, 0.75), (1.0, 0.0), (0.5, -0.8), (-0.4, -0.85)], [(None, TEAL, None), (so.oval(0.62, 0.68, (0.0, 0.0)), GOLD, None), (so.oval(0.32, 0.4, (0.0, 0.0)), INK, None), (so.oval(0.14, 0.15, (-0.16, 0.24)), "#FFFFFF", None)], INK, brow=(0.2, 0.4), rim=1.12, line=0.34, fine=0.006, base=0.0024, shut="#DDE3E1", head="body")
    k.export(out)


if __name__ == "__main__":
    tapu_bulu(*args())
