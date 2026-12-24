# Braviary sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/braviary.py -- <the export's Braviary.glb> <out.glb>
# From its 3D picture, laid out in its pixels on the plane the game's front camera sees (hypno.py's View; unfezant.py's Flank and
# pane): a war chief of an eagle coming down on you. Wings thrown up, each a dozen long feathers laid one over the other,
# red above and dusk purple beneath, on a red arm; a cream ruff of a hundred points, a war bonnet of white plumes and a red
# mask over a great hooked beak, open; purple breeches fringed at the shank, two yellow fists of talons reaching forward,
# and a fan of a tail in red, gold and blue.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, unit, spline, outward, args, sibling

uf = sibling("unfezant"); hy, lx, lock, so, ball, limb, blob, Z, plume, Head, pane, Flank = uf.hy, uf.lx, uf.lock, uf.so, uf.ball, uf.limb, uf.blob, uf.Z, uf.plume, uf.Head, uf.pane, uf.Flank
RED, REDDK, PURPLE, PURPLEDK, CREAM, CREAMDK, WHITE, YELLOW, YELLOWDK, BLUE, GOLD, PINK, CLAW, INK = "#D8243A", "#A01526", "#665E8C", "#4E476F", "#EADFAE", "#CDBE86", "#F6F7F8", "#F8CF2C", "#D9A51E", "#0F74C4", "#F0BE38", "#D9777A", "#4A4F55", "#17171B"
q = 0.00168
V = hy.View(q, 238, 484)
D = lambda X: -0.5 * (np.asarray(X, float) - 238) * q
B = Head(V, V(250, 300, D(250)), 62)
H = Head(V, V(106, 314, D(106)), 62)
SIDE = Flank(V, B)


def flat(X, Y, d):
    """Places from pixels and depths, all at once."""
    X, Y, d = np.broadcast_arrays(np.asarray(X, float), np.asarray(Y, float), np.asarray(d, float)); return ((X - V.x0) * q)[:, None] * V.E + d[:, None] * V.N + ((V.g - Y) * q + 0.17 * d)[:, None] * Z


def add_body(b):
    b.add("trunk", B.ball(0, 0, 0, (0.095, 0.15, 0.106), 4), PURPLE, "body"); b.add("chest", B.ball(0, 0.085, -0.002, (0.083, 0.085, 0.09)), PURPLE, "body")
    limb(b, V, "neck", "head", [(188, 296, D(188), 42), (150, 304, D(150), 30), (112, 314, D(112), 25)], PURPLE)
    b.add("skull", H.ball(0, 0, 0, (0.047, 0.055, 0.046)), PURPLE, "head")
    limb(b, V, "legR", "legR", [(286, 326, 0.02, 40), (299, 358, 0.045, 36), (303, 390, 0.05, 27), (298, 420, 0.055, 19)], PURPLE); limb(b, V, "legL", "legL", [(222, 334, -0.03, 38), (214, 362, -0.03, 33), (204, 388, -0.015, 27), (184, 404, 0.005, 19)], PURPLE)
    def red(P):
        X, Y = SIDE.back(P); return smoothstep(2, -2, Y - np.interp(X, [150, 200, 235, 330], [300, 297, 286, 262])) * (X > 140)
    b.paint(red, RED, on=["trunk", "chest", "neck"]); b.paint(lambda P: 0.6 * smoothstep(0.24, 0.16, P[:, 2]), PURPLEDK, on=["leg", "trunk"])


def add_foot(b, t, palm, toes, heel, d, fringe):
    a = "leg" + t; X, Y = palm; S = lambda L, r, c, n, **kw: b.add(n, outward(tube([V(*p) for p in L], np.array(r) * q, seg=14, per=6)), c, a, fuse=False, surface="shell", **kw)
    b.add("palm" + t, ball(V(X, Y, d), (20 * q, 0.036, 29 * q), unit(*(V.E + Z * 0.25)), Z), YELLOW, a, fuse=False, surface="shell")
    for i, (k, m, e, u) in enumerate(toes):          # knuckle, where the claw begins, its bend, its point
        S([(X + (k[0] - X) * 0.35, Y + (k[1] - Y) * 0.35, d + 0.02), (*k, d + 0.05), (*m, d + 0.065)], [11, 13, 9.5], YELLOW, f"toe{t}{i}"); S([((k[0] + 2 * m[0]) / 3, (k[1] + 2 * m[1]) / 3, d + 0.062), (*e, d + 0.075), (*u, d + 0.066)], [7.5, 8.5, 0.8], CLAW, f"claw{t}{i}")
    (k, e, u) = heel; S([(X + 4, Y + 10, d), (*k, d - 0.005)], [15, 11], YELLOW, "heel" + t); S([(k[0], k[1] - 2, d - 0.005), (*e, d), (*u, d + 0.004)], [7.5, 9, 0.8], CLAW, "spur" + t)
    for i, (p, e, z) in enumerate(fringe):
        plume(b, V, f"fringe{t}{i}", a, [(*p, d + z, 9), ((p[0] + e[0]) / 2, (p[1] + e[1]) / 2, d + z, 7.5), (*e, d + z, 0.7)], PURPLE, f=0.5, fuse=False, seg=10)


def wing(b, t, d, arm, sheet, feathers, front, back):
    """A wing: its feathers one over another from the tip inward, a sheet over their roots, and the red arm along its edge."""
    a = "wing" + t; w = lambda L: [(arm[0][0] + (p[0] - arm[0][0]) * 0.9, arm[0][1] + (p[1] - arm[0][1]) * 0.9, *p[2:]) for p in L]      # a tenth shorter than drawn: its beat keeps inside the board
    sheet, feathers, arm = tuple(w(L) for L in sheet), [w(L) for L in feathers], w(arm); at = lambda o: lambda X, Y, l: flat(X, Y, d(X, Y) + o + l)
    for i, (r, p, e, m, u) in enumerate(feathers):          # root, the notch above, the tip's upper and lower corner, the notch below
        r, p, e, m, u = (np.array(v, float) for v in (r, p, e, m, u)); g = unit(*(e - r), 0)[:2] * 6
        pane(b, f"feather{t}{i}", a, at(-0.0035 * (i % 2) - 0.0012 * i), [r, p, p * 0.4 + e * 0.6, e, e * 0.5 + m * 0.5 + g * 0.6], [r, u, u * 0.4 + m * 0.6, m, e * 0.5 + m * 0.5 + g * 0.6], 0.0042, 0.0042, lambda X, Y, r=r, e=e: shade(X, Y, r, e, front), n=18, m=7, back=back)
    pane(b, "sheet" + t, a, at(0.001), *sheet, 0.009, 0.009, lambda X, Y: np.tile(srgb(front[0]), (len(X), 1)), n=26, m=13, back=back)
    A = np.array(arm); b.add("arm" + t, outward(tube([V(X, Y, float(d(np.array([X]), np.array([Y]))[0]) + 0.004) for X, Y, _ in arm], A[:, 2] * q, seg=16, per=6)), RED, a, fuse=False)


def shade(X, Y, r, e, front):
    """A feather a little darker toward its root, with its shaft's side in shade."""
    v = np.clip(((X - r[0]) * (e - r)[0] + (Y - r[1]) * (e - r)[1]) / ((e - r) @ (e - r)), 0, 1)[:, None]; k = 0.65 * smoothstep(0.75, 0.25, v); return srgb(front[0]) * (1 - k) + srgb(front[1]) * k


def add_wings(b):
    N = [(498, 30), (417, 92), (410, 116), (402, 150), (396, 172), (388, 194), (371, 220), (342, 241), (320, 258), (302, 270), (286, 277), (268, 284), (250, 290)]
    T = [((499, 30), (484, 63)), ((499, 62), (488, 90)), ((494, 97), (484, 120)), ((475, 132), (466, 153)), ((453, 163), (446, 186)), ((429, 195), (413, 214)), ((394, 222), (377, 239)), ((362, 246), (344, 261)), ((336, 268), (324, 276)), ((318, 280), (306, 288)), ((300, 287), (288, 294)), ((283, 294), (270, 299))]
    R = [(338, 117), (338, 126), (334, 138), (328, 152), (320, 168), (312, 184), (302, 202), (288, 218), (272, 232), (258, 244), (246, 256), (238, 266)]
    N[0] = (420, 72)
    near = lambda X, Y: np.interp(X, [215, 330, 505], [0.082, 0.115, 0.045])
    wing(b, "R", near, [(216, 290, 9), (222, 262, 10), (240, 240, 9.5), (285, 212, 8.5), (310, 165, 7), (332, 117, 6.5), (380, 93, 5), (440, 62, 3.8), (499, 30, 1)], ([(226, 286), (232, 252), (285, 212), (312, 166), (334, 120), (380, 94), (424, 70)], [(226, 286), (262, 284), (306, 262), (346, 226), (372, 184), (396, 126), (424, 70)]), [(R[i], N[i], *T[i], N[i + 1]) for i in range(12)], (PURPLE, PURPLEDK), RED)
    n = [(30, 78), (48, 80), (74, 92), (102, 105), (121, 106), (148, 123), (175, 146), (190, 176), (198, 196), (200, 215)]
    T = [((9, 40), (36, 52)), ((38, 44), (59, 62)), ((65, 53), (83, 71)), ((92, 69), (109, 88)), ((117, 81), (138, 101)), ((146, 101), (167, 124)), ((176, 134), (188, 152)), ((191, 171), (204, 190)), ((199, 197), (207, 212))]
    R = [(78, 160), (90, 163), (102, 168), (114, 173), (126, 180), (138, 190), (147, 202), (154, 214), (160, 224)]
    far = lambda X, Y: np.interp(X, [8, 75, 180, 230], [-0.14, -0.1, -0.055, -0.04])
    wing(b, "L", far, [(196, 250, 10), (170, 226, 9), (150, 205, 8), (128, 182, 7), (72, 163, 6), (42, 104, 4.5), (9, 40, 1)], ([(196, 248), (172, 224), (150, 202), (126, 180), (74, 162), (52, 124), (30, 82)], [(196, 248), (200, 214), (184, 176), (160, 144), (120, 120), (76, 98), (30, 82)]), [(R[i], n[i], *T[i], n[i + 1]) for i in range(9)], (RED, REDDK), PURPLE)


def add_tail(b):
    hub = np.array((316, 312)); E = [((458, 330), (474, 345)), ((474, 344), (464, 364)), ((463, 362), (430, 379)), ((431, 376), (390, 385)), ((392, 382), (356, 388)), ((360, 384), (328, 389))]
    for i, (e, m) in enumerate(E):
        e, m = np.array(e, float), np.array(m, float); c = e * 0.5 + m * 0.5; c = c + (c - hub) * 0.02
        def look(X, Y):
            v = np.hypot(X - hub[0], (Y - hub[1])) / np.linalg.norm(c - hub); k = [smoothstep(a - 0.012, a + 0.012, v)[:, None] for a in (0.68, 0.86)]; C = srgb(RED) * 0.82 * (1 - k[0]) + srgb(GOLD) * k[0]; return C * (1 - k[1]) + srgb(BLUE) * k[1]
        pane(b, f"tail{i}", "tail", lambda X, Y, l, i=i: flat(X, Y, 0.9 * D(X) + 0.004 * (i % 2) + 0.03 * (i - 2.5) / 5 + l), [hub, hub * 0.4 + e * 0.6, e * 0.97 + hub * 0.03, c], [hub, hub * 0.4 + m * 0.6, m * 0.97 + hub * 0.03, c], 0.006, 0.006, look, n=40, m=7)
    b.add("rumpred", outward(tube([V(290, 288, 0.85 * D(290)), V(322, 306, 0.9 * D(322)), V(346, 318, 0.9 * D(346))], np.array([26, 19, 5]) * q, seg=18)), RED, "tail", fuse=False)


def add_ruff(b):
    C = V(146, 268, D(146)); r = np.array([0.078, 0.074, 0.076]); M = np.stack([B.S, B.F, Z]); b.add("ruff", outward((ell((0, 0, 0), r * 0.93, sub=3)[0] @ M + C, ell((0, 0, 0), (1, 1, 1), sub=3)[1])), CREAMDK, "head", fuse=False)
    n = 92
    for i in range(n):
        z = 1 - 2 * (i + 0.5) / n; a = i * 2.39996; u = np.array([math.sqrt(1 - z * z) * math.cos(a), math.sqrt(1 - z * z) * math.sin(a), z])
        if u[1] > 0.62 or u[2] < -0.8:
            continue
        g = np.array([0, -1.0, 0.25]); g = g - u * (g @ u); g = g / (np.linalg.norm(g) + 1e-6); L = [(u * r * 0.9 - g * 0.012), (u * r * 1.05 + g * 0.012), (u * r * 1.14 + g * 0.036)]
        lock(b, f"tuft{i}", [p @ M + C for p in L], [0.012, 0.0115, 0.0009], u @ M, CREAMDK if i % 3 == 0 else CREAM, "head", f=0.45, fuse=False, seg=8)


def add_head(b):
    P = lambda n, L, c, f=0.4: plume(b, V, n, "head", [(X, Y, float(D(X)) + d, w) for X, Y, d, w in L], c, f=f, fuse=False, seg=14)
    # the war bonnet, the plumes of the cheek, the mask
    P("plume0", [(92, 306, 0.045, 9), (118, 276, 0.066, 14), (142, 254, 0.08, 9), (166, 238, 0.082, 0.7)], WHITE); P("plume1", [(86, 302, 0.03, 8), (92, 262, 0.035, 9), (99, 235, 0.03, 6), (107, 212, 0.022, 0.7)], WHITE); P("plume2", [(78, 300, -0.02, 6), (75, 262, -0.025, 6.5), (76, 219, -0.03, 0.7)], WHITE)
    P("cheek0", [(116, 308, 0.055, 8), (150, 296, 0.088, 10), (176, 294, 0.1, 6), (200, 294, 0.1, 0.7)], WHITE); P("cheek1", [(116, 312, 0.055, 9), (140, 322, 0.076, 9), (170, 336, 0.082, 0.7)], WHITE); P("cheek2", [(112, 316, 0.053, 8), (123, 334, 0.062, 7.5), (131, 358, 0.06, 0.7)], WHITE)
    P("cheek3", [(112, 306, -0.055, 8), (140, 300, -0.075, 9), (176, 300, -0.085, 0.7)], WHITE); P("cheek4", [(112, 314, -0.055, 8), (132, 330, -0.065, 8), (144, 350, -0.065, 0.7)], WHITE); P("plume3", [(92, 304, -0.045, 8), (116, 274, -0.06, 12), (148, 240, -0.07, 0.7)], WHITE)
    P("mask0", [(84, 321, 0.04, 6), (96, 311, 0.05, 11), (112, 300, 0.056, 7), (134, 286, 0.058, 0.7)], RED, 0.5); P("mask1", [(86, 318, 0.032, 8), (84, 300, 0.034, 9), (84, 268, 0.03, 0.7)], RED, 0.5); P("mask2", [(76, 318, 0.0, 7), (70, 298, -0.006, 7), (66, 270, -0.012, 0.7)], RED, 0.5); P("mask3", [(84, 314, -0.03, 8), (98, 300, -0.045, 8), (118, 284, -0.052, 0.7)], RED, 0.5)
    P("blaze", [(80, 331, 0.022, 8.5), (77, 318, 0.022, 6), (75, 306, 0.018, 0.7)], BLUE, 0.6)
    T = lambda n, L, c, k=1.0: b.add(n, outward((lambda S: S)(tube([V(X, Y, float(D(X)) + d) for X, Y, d, _ in L], np.array([p[3] for p in L]) * q, seg=22, per=7))), c, "head", fuse=False, surface="shell")
    T("bill", [(98, 338, 0.006, 15), (84, 337, 0.004, 17), (69, 343, 0.0, 14.5), (60, 355, -0.002, 9), (66, 375, -0.002, 0.9)], YELLOW); T("jaw", [(106, 341, 0.006, 11), (102, 356, 0.006, 11), (97, 368, 0.004, 7), (92, 380, 0.002, 1)], YELLOWDK)
    T("tongue", [(97, 345, 0.024, 7), (95, 357, 0.027, 6.5), (92, 368, 0.018, 2)], PINK)
    P("nostril", [(74, 340, 0.026, 1.4), (78, 336, 0.027, 1.6), (82, 335, 0.027, 0.7)], INK, 0.5)


def braviary(src, out):
    k = Kit(src, coat="fur"); b = lx.Beast(k); add_body(b); tree = b.skin(0.0089, 3); add_ruff(b); add_head(b); add_wings(b); add_tail(b)
    add_foot(b, "R", (283, 434), [((270, 408), (254, 404), (247, 412), (246, 427)), ((288, 414), (274, 424), (266, 434), (261, 449)), ((250, 424), (238, 424), (231, 431), (236, 446))], ((282, 458), (276, 470), (275, 484)), 0.07, [((292, 410), (318, 399), 0.0), ((296, 420), (317, 437), 0.0), ((296, 428), (309, 456), -0.01), ((290, 436), (294, 468), -0.02), ((290, 404), (278, 392), 0.03), ((300, 406), (306, 396), -0.03)])
    add_foot(b, "L", (166, 408), [((150, 380), (132, 378), (124, 384), (117, 396)), ((160, 388), (146, 392), (138, 400), (135, 408)), ((136, 400), (124, 402), (118, 410), (122, 426))], ((174, 430), (167, 438), (155, 448)), 0.02, [((184, 398), (164, 368), 0.02), ((190, 396), (180, 370), 0.0), ((192, 408), (208, 418), 0.0), ((186, 414), (199, 435), 0.0), ((180, 414), (188, 438), 0.0)])
    b.build(voxel=0.0089, smooth=3, band=0.004, wband=0.05)
    h = tree.ray_cast(Vector(V(99, 325, 0.5)), Vector(-unit(*(V.N + 0.17 * Z)))); p = np.array(h[0]); n = unit(*(np.array(h[1]) + V.N * 0.6)); F = Flank(V, H); m = F.turn(p[None])[0]; nm = n - 2 * (n @ H.S) * H.S
    hy.gaze(b, tree, [(p, n), (m, nm)], (0.0225, 0.0225), [(-1.0, -0.3), (-0.9, 0.2), (-0.3, 0.6), (0.4, 0.9), (0.95, 0.75), (1.0, 0.0), (0.6, -0.75), (0.0, -0.95), (-0.6, -0.8)], [(None, WHITE, None), (so.oval(0.5, 0.52, (-0.12, -0.12)), "#7B8590", None), (so.oval(0.24, 0.26, (-0.12, -0.12)), INK, None), (so.oval(0.1, 0.1, (-0.24, 0.05)), "#FFFFFF", None)], INK, brow=(0.2, 0.45), rim=1.1, line=0.34, fine=0.014, base=0.004, shut="#DCD8EC")
    k.export(out)


if __name__ == "__main__":
    braviary(*args())
