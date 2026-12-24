# Solgaleo sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/solgaleo.py -- <the export's Solgaleo.glb> <out.glb>
# From its 3D picture, laid out in its pixels, read in a mirror so that it faces as the others do, on the plane the game's front
# camera sees (hypno.py's View; unfezant.py's Flank, pane and laid): a white lion made of the sun. Long armoured legs on
# black paws with gold claws, orange rings at the ankles, black sinew at the joints and across the loins; a mane of great
# white leaves tipped in orange and gold, swept back like a corona, and out of it eight long gold rays round a face of
# night blue, the mouth open and burning; a thin tail that carries a small eclipse.
#
# WRITTEN TO BE GROWN FROM: flat (pixels and depths to places, all at once), leaf (a pointed cushion along a curve) and line (a
# drawn stroke) serve the lot's other four.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, unit, spline, loop, outward, args, sibling

uf = sibling("unfezant"); hy, lx, lock, so, ball, limb, Z, plume, Head, pane, laid, Flank = uf.hy, uf.lx, uf.lock, uf.so, uf.ball, uf.limb, uf.Z, uf.plume, uf.Head, uf.pane, uf.laid, uf.Flank


def flat(V, X, Y, d):
    """Places from a View's pixels and depths, all at once."""
    X, Y, d = np.broadcast_arrays(np.asarray(X, float), np.asarray(Y, float), np.asarray(d, float)); return (V.m * (X - V.x0) * V.q)[..., None] * V.E + d[..., None] * V.N + ((V.g - Y) * V.q + 0.17 * d)[..., None] * Z


def line(*L, w=1.8, n=11):
    """A stroke through pixels, fine at its ends, as an outline."""
    C = spline([(*p, 0) for p in L], n=n)[:, :2]; T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); N = np.stack([-T[:, 1], T[:, 0]], 1) * (w / 2 * np.interp(np.linspace(0, 1, n), [0, 0.2, 0.8, 1], [0.4, 1, 1, 0.4]))[:, None]; return [tuple(p) for p in np.vstack([C + N, (C - N)[::-1]])]


def oval(X, Y, a, h, turn=0.0, n=18):
    t = math.radians(turn); return [(X + u * math.cos(t) - v * math.sin(t), Y + u * math.sin(t) + v * math.cos(t)) for u, v in so.oval(a, h, n=n)]


def roll(b, V, name, bone, L, colour, seg=18, per=7, **kw):
    """A round limb of its own along (X, Y, depth in metres, half its width in pixels)."""
    b.add(name, outward(tube([V(*p[:3]) for p in L], np.array([p[3] for p in L]) * V.q, seg=seg, per=per)), colour, bone, **{"fuse": False, "surface": "shell", **kw})


WHITE, WHITEDK, BLACK, ORANGE, GOLD, GOLDDK, NAVY, CYAN, YELLOW, INK = "#F2F3F6", "#C4CAD4", "#2E2B2A", "#F2561B", "#F3C31E", "#D29A12", "#122A96", "#49C6F6", "#E6CE1E", "#1B1918"
q = 0.00164
V = hy.View(q, 246, 482, flip=True)
D = lambda X: 0.85 * (np.asarray(X, float) - 236) * q                       # how near the body's middle plane stands
B = Head(V, V(236, 260, 0.0), 48)
H = Head(V, V(366, 124, 0.2), 48)
SIDE, FACE = Flank(V, B), Flank(V, H)
O = unit(*(V.N + 0.17 * Z))
LEGS = {"legR": ([(228, 262, 0.05, 40), (216, 300, 0.09, 34), (203, 340, 0.115, 28), (195, 372, 0.13, 24), (191, 408, 0.135, 19.5), (190, 436, 0.135, 23)], (191, 478, 0.165), (41, 21, 0.085), 5),
        "legL": ([(352, 262, 0.02, 40), (362, 300, 0.02, 33), (360, 340, 0.025, 28), (378, 375, 0.03, 24), (400, 412, 0.035, 18), (414, 442, 0.04, 20)], (436, 470, 0.075), (41, 17, 0.075), 4),
        "hindR": ([(120, 262, -0.13, 44), (112, 296, -0.1, 43), (96, 338, -0.09, 28), (70, 378, -0.1, 19), (60, 412, -0.1, 15), (59, 438, -0.1, 18)], (68, 462, -0.075), (31, 15.5, 0.065), 4),
        "hindL": ([(178, 268, -0.2, 40), (196, 306, -0.215, 36), (216, 344, -0.22, 24), (232, 380, -0.225, 16), (234, 412, -0.225, 14), (238, 434, -0.225, 16)], (252, 453, -0.205), (31, 14, 0.062), 4)}


def add_body(b):
    limb(b, V, "trunk", "body", [(104, 262, D(104), 36), (142, 258, D(142), 47), (184, 254, D(184), 52), (232, 248, D(232), 60), (278, 240, D(278), 60)], WHITE, seg=28)
    for t, (L, foot, r, claws) in LEGS.items():
        limb(b, V, t, t, L, WHITE, seg=22)
    b.paint(lambda P: 0.7 * smoothstep(0.02, -0.1, (P @ V.N) - D(np.clip(V.pic(P)[0], 60, 330))), WHITEDK, on=["trunk", "leg", "hind"]); b.paint(lambda P: 0.5 * smoothstep(300, 330, V.pic(P)[1]) * (V.pic(P)[1] < 345), WHITEDK, on=["trunk", "legL"])


def add_feet(b):
    for t, (L, (X, Y, d), (w, h, deep), n) in LEGS.items():
        W, F = ball(V(X, Y - 3, d), (w * q, deep, h * 1.22 * q), V.E, Z, sub=4, deform=lambda U: np.sign(U) * np.abs(U) ** 0.66 * 0.94); low = V(X, Y, d)[2] - h * q * 0.86; W[:, 2] = np.where(W[:, 2] < low, low + (W[:, 2] - low) * 0.1, W[:, 2]); b.add("paw" + t, outward((W, F)), BLACK, t, fuse=False, surface="shell")
        front = unit(*(B.F * 0.75 + V.N * 0.65))
        for i in range(n):
            a = (i - (n - 1) / 2) / ((n - 1) / 2) * 0.95; e = unit(*(front * math.cos(a) + np.cross(Z, front) * math.sin(a))); c = V(X, Y, d) + e * np.array([w * q, deep, 0]).max() * 0.0; m = 1 / math.sqrt((e @ V.E / (w * q)) ** 2 + (e @ V.N / deep) ** 2)
            b.add(f"claw{t}{i}", outward(ball(c + e * m * 0.93 - Z * h * q * 0.12, (2.6 * q, m * 0.12, h * q * 0.62), np.cross(Z, e), Z, sub=2)), GOLD, t, fuse=False, surface="shell")
        # the orange ring above the ankle, the black shell over the instep
        A = np.array(L[-3:], float); p = [A[1] * (1 - k) + A[2 if k > 0 else 0] * k if k >= 0 else A[1] * (1 + k) - A[0] * k for k in (-0.28, -0.02, 0.22)]; r0 = L[-2][3] * 1.13
        b.add("ring" + t, outward(tube([V(*c[:3]) for c in p], [r0 * q * 1.02, r0 * q, r0 * q * 1.03], seg=22, per=3)), ORANGE, t, fuse=False, surface="shell")


def add_lines(b, tree):
    at = lambda X, Y, l: flat(V, X, Y, np.full(np.size(X), 0.05)); up = 0.0024
    L = [(141, 240), (150, 233), (164, 234), (171, 226), (169, 250), (174, 276), (181, 298), (164, 296), (150, 292), (146, 270)]
    laid(b, "loins", "under", tree, at, O, [(L, BLACK), ([(192, 318), (233, 330), (232, 338), (213, 339), (193, 326)], BLACK), ([(345, 330), (381, 330), (381, 337), (350, 336)], BLACK), ([(68, 351), (88, 358), (84, 369), (75, 369)], BLACK), (oval(192, 447, 14, 6), BLACK), (oval(416, 437, 10, 4.5, 25), BLACK), (oval(61, 433, 9.5, 4), BLACK)], lift=up)
    laid(b, "sinew", "under", tree, at, O, [(line(*l, w=1.7), c) for l, c in (([(88, 264), (98, 252), (110, 254), (109, 273)], WHITEDK), ([(109, 274), (90, 272), (87, 281), (106, 286), (102, 302), (86, 301)], WHITEDK), ([(84, 302), (96, 308), (88, 320), (80, 328)], WHITEDK), ([(62, 376), (68, 366), (76, 376), (72, 392)], WHITEDK), ([(188, 338), (194, 348), (196, 368), (193, 388)], WHITEDK), ([(222, 350), (214, 362), (206, 378), (204, 392)], WHITEDK), ([(334, 348), (352, 340), (374, 350), (392, 378)], WHITEDK), ([(156, 245), (157, 268), (164, 292)], "#5A5450"), ([(164, 250), (166, 272), (176, 298)], "#5A5450"))], lift=up + 0.0012, fine=6)
    far = lambda X, Y, l: SIDE.turn(at(X, Y, l)); laid(b, "loinsb", "under", tree, far, unit(*(O - 2 * (O @ B.S) * B.S)), [(L, BLACK)], lift=up)


def leaf(b, name, at, out, A, C, marks=(), bone="head", thick=0.017, colour=WHITE, back=None, n=30, m=13):
    """A great pointed leaf of the mane, its marks laid on the side that shows."""
    tree = pane(b, name, bone, at, A, C, thick, thick, lambda X, Y: np.tile(srgb(colour), (len(X), 1)), n=n, m=m, back=back)
    if marks:
        laid(b, name + "m", bone, tree, at, out, marks, lift=0.0018, fine=9)


def add_mane(b):
    b.add("mane", ball(V(292, 168, 0.075), (74 * q, 0.13, 86 * q), unit(*(V.E + V.N * 0.3)), Z, sub=3), WHITE, "head"); b.add("ruff", ball(V(286, 226, 0.085), (62 * q, 0.13, 62 * q), unit(*(V.E + V.N * 0.3)), Z, sub=3), WHITE, "head")
    base = lambda o: lambda X, Y, l: flat(V, X, Y, 0.205 + o - 0.5 * (350 - np.asarray(X, float)) * q + np.asarray(l)); mid = lambda o: lambda X, Y, l: flat(V, X, Y, 0.1 + o - 0.35 * (350 - np.asarray(X, float)) * q + np.asarray(l)); back = -V.N
    U1 = ([(372, 104), (372, 72), (357, 40), (325, 26), (280, 18), (228, 20)], [(372, 104), (335, 98), (300, 82), (262, 62), (240, 40), (228, 20)], [([(322, 30), (356, 38), (367, 66), (344, 50)], ORANGE), ([(274, 19), (303, 24), (278, 27)], ORANGE), ([(230, 21), (272, 19), (270, 27), (247, 31), (256, 56)], GOLD)])
    U2 = ([(352, 122), (334, 88), (312, 68), (288, 56), (248, 60), (205, 66), (155, 88)], [(352, 122), (300, 128), (240, 118), (195, 107), (155, 88)], [([(252, 61), (289, 58), (313, 75), (282, 68)], ORANGE), ([(234, 63), (205, 70), (190, 80), (200, 80)], ORANGE), ([(158, 88), (190, 73), (208, 69), (184, 84), (178, 91), (190, 104)], GOLD)])
    M1 = ([(352, 172), (300, 164), (240, 188), (206, 232), (190, 272), (173, 299)], [(352, 172), (340, 222), (312, 256), (262, 276), (214, 288), (173, 299)], [([(297, 179), (272, 182), (251, 216), (284, 198)], ORANGE), ([(236, 230), (217, 243), (200, 264), (212, 263), (228, 248)], ORANGE), ([(200, 263), (175, 298), (203, 278), (213, 262)], GOLD)])
    leaf(b, "crest", mid(0.0), V.N, *U1, thick=0.024); leaf(b, "crestb", lambda X, Y, l: FACE.turn(base(-0.02)(X, Y, l)), unit(*(V.N - 2 * (V.N @ H.S) * H.S)), *U2, thick=0.02)
    leaf(b, "plume", base(-0.02), V.N, *U2, thick=0.022); leaf(b, "fall", base(0.035), V.N, *M1, thick=0.024); leaf(b, "fallb", lambda X, Y, l: FACE.turn(base(-0.01)(X, Y, l)), unit(*(V.N - 2 * (V.N @ H.S) * H.S)), *M1, thick=0.02)
    P = lambda n, L, c=WHITE, f=0.55: plume(b, V, n, "head", L, c, f=f, fuse=False, seg=14, surface="fur")
    for s, side in (("a", 1), ("b", -1)):
        for i, L in enumerate(([(372, 134, 0.235, 9), (290, 128, 0.2, 13), (238, 122, 0.17, 11), (187, 122, 0.12, 0.8)], [(352, 142, 0.235, 14), (260, 142, 0.18, 20), (185, 150, 0.11, 14), (116, 146, 0.03, 0.8)], [(345, 156, 0.22, 16), (268, 168, 0.18, 24), (222, 182, 0.14, 15), (185, 190, 0.1, 0.8)])):
            W = [V(*p[:3]) for p in L]; W = W if side > 0 else [FACE.turn(w[None])[0] for w in W]; lock(b, f"lock{s}{i}", W, np.array([p[3] for p in L]) * q, V.N if side > 0 else unit(*(V.N - 2 * (V.N @ H.S) * H.S)), WHITE if i != 1 else "#E7EAEF", "head", f=0.5, fuse=False, seg=12)
    P("drape0", [(322, 226, 0.19, 30), (296, 282, 0.2, 30), (272, 325, 0.19, 16), (256, 362, 0.18, 0.8)]); P("drape1", [(340, 240, 0.2, 24), (326, 292, 0.21, 22), (298, 326, 0.2, 10), (288, 344, 0.2, 0.8)], "#E7EAEF"); P("drape2", [(338, 268, 0.19, 18), (336, 308, 0.18, 13), (347, 343, 0.17, 0.8)]); P("drape3", [(300, 246, 0.17, 24), (272, 288, 0.17, 18), (258, 316, 0.16, 0.8)], "#E7EAEF")
    P("beard", [(368, 178, 0.29, 12), (364, 222, 0.29, 14), (364, 258, 0.28, 9), (363, 289, 0.27, 0.8)], f=0.7); P("breast", [(376, 196, 0.2, 24), (388, 240, 0.18, 24), (396, 290, 0.14, 0.8)], "#E7EAEF")


def add_rays(b):
    for i, L in enumerate(([(346, 92, 0.21, 9), (316, 62, 0.2, 8), (272, 20, 0.18, 0.8)], [(330, 113, 0.23, 9.5), (282, 105, 0.215, 8), (216, 93, 0.17, 0.8)], [(338, 150, 0.25, 10), (292, 170, 0.25, 8.5), (228, 196, 0.22, 0.8)], [(362, 166, 0.29, 11.5), (322, 206, 0.29, 9), (268, 265, 0.26, 0.8)], [(384, 170, 0.28, 11), (396, 222, 0.27, 8.5), (408, 282, 0.24, 0.8)], [(394, 140, 0.24, 10), (416, 170, 0.21, 8), (437, 208, 0.17, 0.8)], [(392, 124, 0.22, 9), (414, 118, 0.19, 7), (436, 115, 0.15, 0.8)], [(380, 98, 0.2, 8.5), (381, 66, 0.18, 7), (379, 35, 0.16, 0.8)])):
        roll(b, V, f"ray{i}", "head", L, GOLD, seg=14)


def add_head(b):
    W = lambda X, Y, d, r, n, c, **kw: b.add(n, ball(V(X, Y, d), (r[0] * q, r[2], r[1] * q), unit(*(H.S)), Z), c, "head", **kw)
    b.add("skull", H.ball(0, 0, 0.004, (0.062, 0.068, 0.055)), WHITE, "head"); b.add("muzzle", H.tube([(0, 0.02, -0.008, 0.04), (0, 0.07, -0.012, 0.026), (0, 0.098, -0.008, 0.012)], seg=20), WHITE, "head")
    b.add("jaw", H.ball(0, 0.026, -0.058, (0.044, 0.052, 0.042), 18), WHITE, "head")
    b.paint(lambda P: (lambda h: smoothstep(-0.0015, 0.0015, h[2] - 0.006 - 0.09 * np.maximum(h[1] - 0.03, 0) + 0.02 * np.abs(h[0]) / 0.06))(H.back(P)), NAVY, on=["skull", "muzzle"])


def add_face(b, tree):
    at = lambda X, Y, l: flat(V, X, Y, np.full(np.size(X), 0.3)); fine = 6
    laid(b, "mouth", "head", tree, at, O, [([(351, 151), (366, 143), (397, 138), (399, 150), (386, 180), (366, 187), (358, 176)], INK)], lift=0.0024, fine=fine)
    laid(b, "throat", "head", tree, at, O, [([(354, 152), (380, 146), (380, 162), (368, 174), (360, 173)], YELLOW), ([(382, 146), (394, 141), (395, 150), (383, 177), (367, 181), (381, 164)], ORANGE)], lift=0.0042, fine=fine)
    laid(b, "star", "head", tree, at, O, [([(366, 102), (377, 111), (384, 103), (386, 112), (398, 108), (391, 118), (398, 124), (388, 126), (380, 128), (372, 122), (376, 116)], WHITE)], lift=0.0026, fine=fine)
    laid(b, "blaze", "head", tree, at, O, [([(379, 116), (386, 121), (397, 118), (391, 127), (384, 125)], CYAN)], lift=0.0044, fine=fine)
    laid(b, "nose", "head", tree, at, O, [(line((376, 130), (385, 132), (377, 136), w=2.2), INK)], lift=0.003, fine=fine)


def add_tail(b):
    z = -0.31; limb(b, V, "tail", "tail", [(100, 266, D(100), 13), (76, 278, -0.25, 11), (44, 272, z, 11), (32, 248, z, 11), (44, 214, z, 9.5), (55, 184, z, 8.5), (50, 160, z, 8)], WHITE, seg=16)
    c = V(45, 138, z); b.add("corona", lx.star(c, V.N, Z, 23 * q, 18.5 * q, 0.02, points=9, puff=0.6), "#F6E31C", "tail", fuse=False, surface="shell"); b.add("moon", outward(ball(c, (13.5 * q, 0.027, 14.5 * q), V.E, Z)), BLACK, "tail", fuse=False, surface="shell")


def solgaleo(src, out):
    k = Kit(src, coat="skin"); b = lx.Beast(k); add_head(b); face = b.skin(0.007); add_face(b, face); add_body(b); add_mane(b); add_tail(b); tree = b.skin(0.008, 3); add_lines(b, tree); add_feet(b); add_rays(b)
    b.build(voxel=0.008, smooth=3, band=0.004, wband=0.05)
    h = face.ray_cast(Vector(V(354, 109, 0.3) + 0.2 * O), Vector(-O)); p = np.array(h[0]); n = unit(*(np.array(h[1]) + V.N * 0.3)); m = FACE.turn(p[None])[0]; nm = n - 2 * (n @ H.S) * H.S
    E = [(-1.0, -0.55), (-0.5, 0.05), (0.3, 0.65), (1.0, 1.0), (0.8, 0.0), (0.55, -0.8), (-0.3, -0.7)]
    hy.gaze(b, face, [(p, n), (m, nm)], (0.0225, 0.0175), E, [(None, CYAN, None), (so.oval(0.42, 0.42, (0.15, -0.05)), "#C8F1FF", None), (so.oval(0.14, 0.3, (0.1, -0.05)), "#1C3FB4", None)], INK, brow=(0.2, 0.45), rim=1.12, line=0.3, fine=0.01, base=0.004, shut="#8ADCFF")
    k.export(out)


if __name__ == "__main__":
    solgaleo(*args())
