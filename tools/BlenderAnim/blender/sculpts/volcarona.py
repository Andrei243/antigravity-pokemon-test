# Volcarona sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/volcarona.py -- <the export's Volcarona.glb> <out.glb>
# From its 3D picture, laid out in its pixels on the plane the game's front camera sees (hypno.py's View; unfezant.py's pane and
# laid): a sun moth. A great white bell of a mane that ends in ragged locks, four dark marks on its breast; out of it a
# small dark drop of a face between two red ringed horns, the eyes blue; below, a pale blue abdomen with a dark keel that
# tapers to a sting and swings toward you; behind it six thick petals of wings, orange that burns to red, cinders on them.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, unit, spline, outward, args, sibling

uf = sibling("unfezant"); hy, lx, lock, so, ball, limb, Z, plume, Head, pane, laid, Flank = uf.hy, uf.lx, uf.lock, uf.so, uf.ball, uf.limb, uf.Z, uf.plume, uf.Head, uf.pane, uf.laid, uf.Flank
WHITE, WHITEDK, ORANGE, RED, REDLT, REDDK, BLUE, DARK, DARKLT, CINDER, EYE, INK = "#F4F5F6", "#C9CED6", "#F67A12", "#CE2A32", "#EC3A3F", "#8E1C22", "#BCE6EA", "#45494E", "#5F646A", "#5B5F66", "#1C8FE3", "#17181C"
q = 0.00186
V = hy.View(q, 214, 462)
H = Head(V, V(181, 202, 0.115), 38)
PLANE = lambda X: -0.075 + 0.3 * (np.asarray(X, float) - 214) * q          # the wings' own plane, behind the body
DOWN = -unit(*(V.N + 0.17 * Z))


def flat(X, Y, d):
    """Places from pixels and depths, all at once."""
    X, Y, d = np.broadcast_arrays(np.asarray(X, float), np.asarray(Y, float), np.asarray(d, float)); return ((X - V.x0) * q)[..., None] * V.E + d[..., None] * V.N + ((V.g - Y) * q + 0.17 * d)[..., None] * Z


def oval(X, Y, a, h, turn=0.0, n=18):
    t = math.radians(turn); return [(X + u * math.cos(t) + v * math.sin(t), Y - u * math.sin(t) + v * math.cos(t)) for u, v in so.oval(a, h, n=n)]


def band(L, w):
    """A line drawn along pixels, as an outline."""
    P = spline([(*p, 0) for p in L], n=13)[:, :2]; T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); N = np.stack([-T[:, 1], T[:, 0]], 1) * w / 2; return [tuple(p) for p in np.vstack([P + N, (P - N)[::-1]])]


def add_body(b):
    b.add("bell", hy.turned(V, [(172, 0), (178, 22), (196, 47), (225, 64), (260, 70), (295, 73), (318, 70), (326, 50), (330, 0)], AXIS, deep=0.84), WHITE, "body")
    W, F = hy.turned(V, [(312, 0), (318, 48), (332, 78), (350, 87), (370, 84), (393, 61), (414, 33), (434, 12), (452, 0)], lambda y: np.interp(y, [320, 345, 370, 395, 415, 435, 452], [206, 196, 184, 167, 152, 139, 131]), deep=0.8)
    e = 0.13 * smoothstep(345, 452, V.pic(W)[1]); b.add("abdomen", (W + np.outer(e, V.N) + np.outer(0.17 * e, Z), F), BLUE, "body"); b.paint(lambda P: 0.55 * smoothstep(0.02, -0.09, P @ V.N), WHITEDK, on=["bell"])
    b.paint(lambda P: np.maximum(lx.poly_mask(*V.pic(P), KEEL, edge=2.5) * (P @ V.N > 0.04), smoothstep(436, 444, V.pic(P)[1])), DARK, on=["abdomen"])


KEEL = [(197, 306), (214, 328), (230, 350), (212, 372), (190, 395), (165, 422), (133, 451), (125, 424), (120, 394), (120, 364), (126, 340), (138, 322), (170, 316)]
AXIS = lambda y: 215 - 8 * smoothstep(180, 340, y)


def add_mane(b):
    """The mane's skirt: it leaves the bell under the marks, flares and ends in broad pointed locks, parted in front over the keel."""
    m, r = 193, 13; TIP = np.array([0, 9, 1, 14, 3, 11, 0, 13, 2, 10, 1, 12, 0, 14, 2, 9, 1, 13, 0, 11, 3, 12, 1, 10], float)
    def at(u, v):
        a = 2 * math.pi * u; w = (a - 0.0) / (2 * math.pi) * 24; i = np.floor(w).astype(int) % 24; t = w - np.floor(w); odd = i % 2 == 1; lo, hi = np.where(odd, TIP[(i + 1) % 24], TIP[i]), np.where(odd, TIP[i], TIP[(i + 1) % 24]); jag = lo + (hi - lo) * np.where(odd, 1 - t, t) ** 1.7
        back = (a - 6.18 + math.pi) % (2 * math.pi) - math.pi; part = 44 * np.exp(-(back / 0.16) ** 2); side = 6 * np.sin(a); low = 327 + 1.9 * jag + side - part; y = 289 + (low - 289) * v
        R = np.interp(y, [289, 300, 320, 340, 358], [66, 74, 83.5, 90, 95]) + 0.12 * jag * v ** 3; X = AXIS(y) + R * np.sin(a); d = R * q * 0.87 * np.cos(a); return flat(X, y, d)
    fold = lambda u, v: np.abs((u * 12) % 1 - 0.5) * 2
    def tone(u, v):
        g = (0.55 * smoothstep(0.55, 1.0, v) * (1 - fold(u, v)) + 0.55 * smoothstep(0.0, -0.8, np.cos(2 * math.pi * u)))[:, None]; g = np.clip(g, 0, 1); return srgb(WHITE) * (1 - g) + srgb(WHITEDK) * g
    c = flat([210], [260], [0.0])[0]; sibling("gardevoir").cloth(b, "mane", at, m, r, 0.013, tone, lambda u, v: np.tile(srgb(WHITEDK) * 0.85, (len(u), 1)), "body", centre=(c[0], c[1]), surface="fur")
    for i, L in enumerate(([(246, 238, -0.1, 7), (274, 216, -0.12, 6), (295, 192, -0.125, 0.7)], [(250, 240, -0.1, 7), (276, 229, -0.12, 6), (300, 220, -0.13, 0.7)], [(196, 236, -0.12, 7), (188, 210, -0.15, 6), (180, 190, -0.16, 0.7)])):
        plume(b, V, f"tuft{i}", "body", L, WHITEDK, fuse=False, seg=10)


def add_marks(b, tree):
    at = lambda X, Y, l: flat(X, Y, np.full(np.size(X), 0.1)); o = -DOWN
    laid(b, "keel", "body", tree, at, o, [(KEEL, DARK)], lift=0.0026)
    laid(b, "ring", "body", tree, at, o, [(band([(121, 371), (145, 368), (178, 377), (207, 396)], 1.8), "#2E2B2A"), (band([(168, 328), (200, 338), (232, 356), (257, 378)], 1.8), "#2E2B2A")], lift=0.004, fine=6)
    laid(b, "spot", "body", tree, at, o, [(oval(256, 352, 5.5, 6), CINDER), (oval(224, 378, 7.5, 5.5), CINDER), (oval(187, 401, 3.6, 3.6), CINDER)], lift=0.0026)
    laid(b, "backspot", "body", tree, at, -V.N, [(oval(x, y, 6, 6), CINDER) for x, y in ((160, 380), (232, 376), (198, 396))], lift=0.0026)
    left = lambda X, Y, l: flat(X, Y, np.full(np.size(X), 0.06)); w = unit(*(V.N * 0.72 - V.E * 0.7 + Z * 0.12))
    laid(b, "side", "body", tree, left, w, [(oval(110, 366, 5, 3, 40), CINDER), (oval(113, 389, 2.6, 4), CINDER)], lift=0.0026)
    laid(b, "mark", "body", tree, at, o, [(oval(212, 258, 17.5, 7.5, 12), DARKLT), (oval(211, 280, 17.5, 7.5, 5), DARKLT)], lift=0.0042); laid(b, "markl", "body", tree, left, w, [(oval(150, 257, 11, 8, -22), DARKLT), (oval(149, 279, 11.5, 8, -15), DARKLT)], lift=0.0042)


def add_head(b):
    b.add("face", hy.turned(V, [(165, 0), (169, 14), (180, 26), (197, 31), (213, 28), (229, 17), (242, 7), (253, 0)], lambda y: 182 - 5 * smoothstep(200, 250, y), deep=0.95, d=0.115), DARK, "head")
    for t, L in (("R", [(193, 252, 0.15, 1), (206, 230, 0.15, 8), (221, 203, 0.14, 12), (223, 173, 0.13, 12.5), (221, 147, 0.125, 9), (228, 128, 0.12, 5), (239, 113, 0.12, 0.8)]), ("L", [(162, 255, 0.13, 1), (153, 234, 0.115, 6), (145, 208, 0.1, 9.5), (152, 176, 0.09, 10.5), (163, 152, 0.085, 8), (161, 137, 0.085, 4.5), (154, 127, 0.085, 0.8)])):
        P, r = np.array(V.line(L)), np.array([p[3] for p in L]) * q; W, F = outward(tube(P, r, seg=16, per=14)); C = spline(P, per=30); at = np.argmin(((W[:, None] - C[None]) ** 2).sum(2), 1) / len(C)
        g = np.zeros(len(W))
        for c in (0.24, 0.38, 0.51, 0.63, 0.75):
            g = np.maximum(g, inside(np.abs(at - c) - 0.008, 0.008))
        tint = srgb(REDLT) * (1 - g[:, None]) + srgb(REDDK) * g[:, None]; b.add("horn" + t, (W, F), None, "head", tint=tint, fuse=False, surface="shell")


def add_wings(b):
    def look(reds, soft):
        def f(X, Y):
            m = lx.poly_mask(X, Y, reds, edge=soft)[:, None]; return srgb(ORANGE) * (1 - m) + srgb(RED) * m
        return f
    W = [("R", [(236, 246), (255, 212), (256, 180), (264, 152), (281, 126), (307, 99), (337, 79), (370, 67), (400, 64)], [(236, 246), (268, 254), (300, 248), (324, 226), (347, 208), (362, 180), (367, 140), (379, 101), (400, 64)], [(230, 158), (262, 157), (288, 156), (312, 152), (326, 172), (333, 196), (350, 215), (420, 215), (420, 40), (230, 40)], [(307, 141, 6.5, 14, -22), (346, 121, 5.5, 12, -18), (315, 190, 3.5, 6, -15)], 0.0),
         ("R", [(232, 288), (285, 246), (318, 235), (350, 236), (386, 248), (424, 273), (459, 291)], [(232, 288), (285, 326), (322, 345), (356, 347), (388, 330), (424, 307), (459, 291)], [(421, 240), (421, 340), (500, 340), (500, 240)], [(348, 271, 6, 10, -15), (322, 302, 3.2, 6, -10)], 0.012),
         ("R", [(236, 322), (298, 306), (318, 326), (328, 354), (333, 390), (346, 416), (370, 427)], [(236, 322), (234, 376), (244, 408), (266, 430), (295, 443), (330, 445), (352, 437), (370, 427)], [(236, 405), (272, 404), (300, 388), (316, 362), (322, 340), (400, 330), (400, 460), (236, 460)], [(298, 368, 6, 13, -8), (303, 414, 4.5, 8, -8)], -0.004),
         ("L", [(190, 244), (146, 238), (124, 216), (115, 188), (116, 150), (112, 118), (91, 87)], [(190, 244), (206, 200), (205, 168), (196, 140), (177, 114), (152, 94), (124, 85), (91, 87)], [(220, 158), (180, 162), (156, 176), (140, 196), (118, 215), (80, 220), (80, 60), (220, 60)], [(131, 134, 4.8, 10.5, 6)], 0.0),
         ("L", [(190, 286), (148, 234), (116, 236), (88, 252), (66, 267), (47, 279)], [(190, 286), (152, 340), (114, 334), (92, 319), (69, 296), (47, 279)], [(68, 240), (68, 330), (10, 330), (10, 240)], [(118, 267, 4.6, 9, 6)], 0.012),
         ("L", [(190, 330), (142, 372), (117, 394), (100, 411), (83, 423)], [(190, 330), (194, 392), (172, 422), (142, 437), (112, 439), (83, 423)], [(150, 380), (150, 380.5), (182, 400), (182, 460), (60, 460), (60, 380)], [(140, 404, 5, 9, 20)], -0.004)]
    for i, (t, A, B, reds, spots, o) in enumerate(W):
        at = lambda X, Y, l, o=o: flat(X, Y, PLANE(X) + o + l); tree = pane(b, f"wing{i}", "wing" + t, at, A, B, 0.02, 0.02, look(reds, 11.0), n=46, m=23, surface="shell")
        M = [(oval(*s[:4], s[4]), CINDER) for s in spots]; laid(b, f"cinder{i}", "wing" + t, tree, at, V.N, M, lift=0.002); laid(b, f"ash{i}", "wing" + t, tree, at, -V.N, M, lift=0.002)


def volcarona(src, out):
    k = Kit(src, coat="fur"); b = lx.Beast(k); add_head(b); face = b.skin(0.0072); add_body(b); tree = b.skin(0.0072); add_marks(b, tree); add_mane(b); add_wings(b); b.build(voxel=0.0072, smooth=4, band=0.003, wband=0.03)
    h = face.ray_cast(Vector(V(195, 215, 0.5)), Vector(DOWN)); p = np.array(h[0]); n = unit(*(np.array(h[1]) + V.N * 0.2)); F = Flank(V, H); m = F.turn(p[None])[0]; nm = n - 2 * (n @ H.S) * H.S
    t = math.radians(-20); turn = lambda O: [(u * math.cos(t) - v * math.sin(t) * 1.9, u * math.sin(t) / 1.9 + v * math.cos(t)) for u, v in O]
    lens = [(0, 1.05), (0.62, 0.6), (0.92, 0.0), (0.62, -0.6), (0, -1.05), (-0.62, -0.6), (-0.92, 0.0), (-0.62, 0.6)]; L = lambda O: turn(O)
    hy.gaze(b, face, [(p, n), (m, nm)], (0.0155, 0.0285), L(lens), [(None, EYE, None), (L([(-0.06, 1.0), (0.06, 1.0), (0.1, 0.0), (0.06, -1.0), (-0.06, -1.0), (-0.1, 0.0)]), "#0D3F70", None), (L([(-0.9, 0.05), (0.9, 0.05), (0.9, -0.05), (-0.9, -0.05)]), "#0D3F70", None), (so.oval(0.24, 0.15, (-0.12, -0.34)), "#FFFFFF", None)], INK, brow=(0.25, 0.4), rim=1.16, line=0.22, fine=0.01, base=0.003, shut="#7FC4F4")
    k.export(out)


if __name__ == "__main__":
    volcarona(*args())
