# Jynx (No. 124) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/jynx.py -- <the export's Jynx.glb> <out.glb>
# From its two pictures: a diva in the middle of a note. Curtains of pale hair parted over a round violet face with
# saucer eyes and lips in an O; a red gown that spreads over the floor in folds, a bodice edged in gold; short white
# sleeves and two open hands. In the picture's pixels (560) on latias.py's shortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, torus, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g = L_.U, L_.C, L_.D, L_.g; squash = sibling("hydreigon").squash
VIOLET, VIOLETLT, VIOLETDK, HAIR, HAIRLT, HAIRDK, RED, REDLT, REDDK, GOLD, WHITE, SHADE, LIP, LIPDK, INK = "#7A3E9A", "#9C62BA", "#54286E", "#EEE2A0", "#FAF4CC", "#BCA95E", "#CE343A", "#E8605C", "#8E1E28", "#F0CC48", "#F2F2F4", "#C2C4CE", "#EFA0AE", "#6A1E30", "#1A1218"
B = L_.Short(283, 540, 0.0018, 0.84); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def lock(b, name, L, R, d, bone="head", colour=HAIR, shade=HAIRDK, flat=0.6):
    sibling("hydreigon").B = B; P = [at(x, y, e) for (x, y), e in zip(L, d if hasattr(d, "__len__") else [d] * len(L))]; V, F = outward(squash(tube(P, [r * Q for r in R], seg=20, per=10), P, flat)); S = np.array(C.spline(P, per=14)); i = np.argmin(((V[:, None] - S[None]) ** 2).sum(2), 1); o = V - S[i]; o = o / np.maximum(1e-9, np.linalg.norm(o, axis=1))[:, None]; t = i / (len(S) - 1); c = srgb(colour) + (srgb(shade) - srgb(colour)) * (0.7 * smoothstep(0.2, -0.9, o @ unit(*(N * 0.5 + UP * 0.8))))[:, None]; h = (0.6 * np.exp(-((t - 0.42) / 0.12) ** 2) * smoothstep(0.1, 0.8, o @ unit(*(N * 0.8 + UP * 0.3))) * (colour == HAIR))[:, None]; b.add(name, (V, F), None, bone, tint=c * (1 - h) + srgb(HAIRLT) * h, fuse=False, surface="hair")


def jynx(src, out):
    k = Kit(src, coat="skin"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=VIOLET: b.add(n, s, c, bone); J = lambda n, s, bone, c, m="cloth": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    # the face, the bust, the waist
    A("head", ell(at(274, 236, 0.03), (74 * Q, 68 * Q, 66 * Q), sub=5), "head"); A("neck", tube([at(276, 280, 0.0), at(276, 310, 0.0)], [44 * Q, 52 * Q], seg=26)); A("bust", tube([at(276, 312, 0.0), at(278, 350, 0.0), at(280, 392, 0.0)], [58 * Q, 60 * Q, 62 * Q], seg=32, per=8), c=RED); A("cupL", ell(at(240, 328, 0.088), (36 * Q, 30 * Q, 30 * Q), sub=5), c=RED); A("cupR", ell(at(312, 326, 0.076), (37 * Q, 30 * Q, 31 * Q), sub=5), c=RED)
    # the gown: a skirt in folds, spread wide, closed under the hem
    na, nv = 96, 22
    def gown(a, v):
        r = 58 + 122 * v ** 1.35 + (4 + 15 * v ** 1.5) * math.cos(8 * a + 0.8) * v; y = 372 + 166 * v ** 0.92 - 11 * v ** 3 * math.cos(4 * a + 0.4); return at(282, y, 0.0) + (E * r * 1.06 * math.sin(a) + N * r * 0.9 * math.cos(a)) * Q
    V = np.array([gown(a, v) for v in np.linspace(0, 1, nv) for a in np.linspace(0, 2 * math.pi, na, endpoint=False)]); F = [[i * na + j, i * na + (j + 1) % na, (i + 1) * na + (j + 1) % na, (i + 1) * na + j] for i in range(nv - 1) for j in range(na)] + [list(range(na))[::-1], [(nv - 1) * na + j for j in range(na)]]; a = np.tile(np.linspace(0, 2 * math.pi, na, endpoint=False), nv); v = np.repeat(np.linspace(0, 1, nv), na); f = np.cos(8 * a + 0.8); c = np.tile(srgb(RED), (len(V), 1)); m = (0.6 * smoothstep(-0.2, -1.0, f) * v ** 0.6 + 0.3 * smoothstep(0.1, -0.9, np.cos(a)))[:, None]; c = c * (1 - np.clip(m, 0, 0.8)) + srgb(REDDK) * np.clip(m, 0, 0.8); h = (0.5 * smoothstep(0.5, 1.0, f) * smoothstep(0.2, 0.7, v))[:, None]; b.add("gown", outward((V, F)), None, "body", tint=c * (1 - h) + srgb(REDLT) * h, fuse=False, surface="cloth")
    for i, (L, R, d) in enumerate((([(224, 398), (166, 420), (112, 434)], (26, 22, 1), (0.06, 0.07, 0.076)), ([(340, 396), (400, 430), (452, 462)], (26, 22, 1), (0.05, 0.05, 0.046)), ([(346, 384), (396, 404), (436, 426)], (22, 18, 1), (0.0, -0.01, -0.02)), ([(222, 390), (170, 404), (132, 414)], (22, 18, 1), (-0.02, -0.03, -0.04)))):
        lock(b, f"frill{i}", L, R, d, "body", RED, REDDK, 0.6)
    for i, (x0, x1) in enumerate(((258, 196), (288, 262))):          # the panel down its front
        P = []
        for t in np.linspace(0.08, 0.99, 24):
            x = x0 + (x1 - x0) * t ** 1.3; aa = min(np.linspace(-1.2, 1.2, 97), key=lambda s: abs((gown(s, t) - np.array(at(x, 0, 0))) @ unit(*B.E))); P.append(gown(aa, t) + unit(*(N * math.cos(aa) + E * math.sin(aa))) * 0.001)
        J(f"panel{i}", tube(P, [1.8 * Q] * len(P), seg=8, per=1), "body", REDDK)
    # the hair: a parting, curtains to the elbow, a sheet behind
    A("scalp", ell(at(288, 222, -0.05), (92 * Q, 74 * Q, 76 * Q), sub=5), "head", HAIR)
    for i, (L, R, d) in enumerate((
        ([(272, 158), (222, 172), (196, 250), (200, 330), (214, 392)], (16, 34, 32, 26, 1), (0.05, 0.07, 0.086, 0.1, 0.106)), ([(270, 154), (200, 172), (172, 256), (172, 336), (186, 396)], (18, 36, 34, 28, 1), (0.02, 0.024, 0.04, 0.056, 0.064)),
        ([(280, 158), (338, 174), (360, 250), (356, 330), (342, 400)], (16, 34, 32, 27, 1), (0.05, 0.06, 0.07, 0.084, 0.09)), ([(284, 154), (366, 172), (396, 256), (396, 338), (376, 406)], (18, 38, 36, 30, 1), (0.01, 0.0, 0.01, 0.026, 0.034)),
        ([(284, 152), (380, 180), (414, 262), (414, 340), (404, 400)], (18, 36, 32, 26, 1), (-0.03, -0.05, -0.05, -0.044, -0.04)), ([(268, 152), (190, 184), (164, 262), (166, 336), (174, 392)], (18, 36, 32, 26, 1), (-0.02, -0.036, -0.03, -0.024, -0.02)),
        ([(280, 150), (250, 190), (226, 280), (222, 360), (220, 408)], (30, 50, 48, 38, 1), (-0.05, -0.12, -0.14, -0.13, -0.126)), ([(284, 150), (320, 190), (346, 280), (352, 360), (356, 412)], (30, 50, 48, 38, 1), (-0.05, -0.12, -0.14, -0.13, -0.126)), ([(282, 150), (284, 190), (286, 290), (288, 370), (290, 418)], (30, 50, 48, 38, 1), (-0.06, -0.14, -0.16, -0.15, -0.146)))):
        lock(b, f"hair{i}", L, R, d, flat=0.66)
    for i, (L, R, d) in enumerate((([(274, 162), (244, 158), (216, 184), (206, 212)], (3, 15, 14, 1), (0.08, 0.1, 0.098, 0.09)), ([(278, 162), (314, 158), (338, 186), (344, 214)], (3, 15, 14, 1), (0.08, 0.092, 0.088, 0.076)), ([(204, 340), (222, 372), (226, 398)], (13, 11, 1), (0.112, 0.118, 0.114)), ([(352, 344), (334, 378), (328, 406)], (13, 11, 1), (0.096, 0.102, 0.1)), ([(390, 350), (372, 390), (362, 414)], (13, 11, 1), (0.04, 0.05, 0.05)))):
        lock(b, f"fringe{i}", L, R, d, flat=0.6)
    # the sleeves, the open hands
    for t, bn, S, SD, p, d, FG in (("L", "armL", [(204, 366), (168, 380), (130, 366)], (0.03, 0.05, 0.066), (94, 348), 0.074, [((74, 366), (52, 372)), ((70, 350), (44, 346)), ((74, 334), (52, 312)), ((92, 324), (84, 294)), ((112, 330), (134, 312))]), ("R", "armR", [(356, 366), (394, 384), (430, 372)], (0.0, 0.0, 0.004), (466, 344), 0.01, [((484, 366), (500, 380)), ((492, 348), (520, 346)), ((488, 330), (512, 306)), ((468, 320), (478, 288)), ((448, 328), (424, 314))])):
        J("sleeve" + t, tube([at(*q, e) for q, e in zip(S, SD)], [25 * Q, 29 * Q, 19 * Q], seg=26, per=9), bn, WHITE); J("cuff" + t, tube([at(*(np.array(S[2]) + (p - np.array(S[2])) * f), SD[2] + (d - SD[2]) * f) for f in (-0.1, 0.12)], [21 * Q, 20 * Q], seg=24, per=5), bn, SHADE)
        A("wrist" + t, tube([at(*S[2], SD[2]), at(*p, d)], [14 * Q, 18 * Q], seg=20), bn); A("palm" + t, ell(at(*p, d), (25 * Q, 17 * Q, 24 * Q), sub=5), bn)
        for i, (m, e) in enumerate(FG):
            A(f"fing{t}{i}", tube([at(*p, d), at(*m, d + 0.003), at(*e, d + 0.006)], [10 * Q, 8.8 * Q, 7.6 * Q], seg=16, per=8), bn)
    # painted: the gold edge of the bodice, the light on the cheeks
    X = lambda P: B.back(P)[0]; dep = lambda P: P @ N; W = lambda P: np.minimum(np.hypot((X(P)[:, 0] - 240) / 40, (X(P)[:, 1] - 334) / 33), np.hypot((X(P)[:, 0] - 312) / 41, (X(P)[:, 1] - 332) / 34)); b.paint(lambda P: smoothstep(1.24, 1.18, W(P)) * smoothstep(0.93, 0.99, W(P)) * (dep(P) > 0.03) * (X(P)[:, 1] < 372), GOLD, on=["bust", "cup", "neck"]); b.paint(lambda P: smoothstep(5, 3.6, np.abs(X(P)[:, 1] - 300)) * (dep(P) <= 0.03), GOLD, on=["bust", "neck"]); b.paint(lambda P: smoothstep(1.24, 1.3, W(P)) * smoothstep(326, 318, X(P)[:, 1]) * (dep(P) > 0.03), VIOLET, on=["bust"])
    b.paint(lambda P: 0.5 * np.exp(-((X(P)[:, 0] - 230) / 16) ** 2 - ((X(P)[:, 1] - 252) / 20) ** 2), VIOLETLT, on=["head"]); b.paint(lambda P: 0.45 * smoothstep(262, 296, X(P)[:, 1]), VIOLETDK, on=["head"]); b.paint(lambda P: 0.45 * smoothstep(0.0, -0.05, dep(P) - 0.07) * (X(P)[:, 0] < 200), VIOLETDK, on=["palmL", "fingL"])
    from mathutils import Vector
    tree = b.skin(0.0062, 4); hit = lambda x, y: np.array(tree.ray_cast(Vector(np.array(at(x, y, 0.0)) + N * 0.6), Vector(-N))[0]); l0 = hit(268, 262); ln = unit(*(N * 0.97 - E * 0.22)); ex = unit(*np.cross(UP, ln)); J("lips", tube([l0 + ln * 0.004 + (ex * 13 * math.cos(t) + UP * 18 * math.sin(t)) * Q for t in np.linspace(0, 2 * math.pi, 33)], [8.2 * Q] * 33, seg=16, per=1), "head", LIP, "skin"); b.add("throat", ell(l0 + ln * 0.002, (9 * Q, 4 * Q, 13 * Q), rot=(0, 0, 18), sub=4), LIPDK, "head", fuse=False, surface="skin")
    ob = b.build(voxel=0.0062, smooth=4, band=0.004, wband=0.034)
    a = np.linspace(0, 2 * math.pi, 17)[:-1]; EYE = [(math.cos(t), math.sin(t)) for t in a]
    def look(u, v):
        c = np.tile(srgb("#FAFAFA"), (len(u), 1)); c[np.hypot(u + 0.06, v) < 0.24] = srgb(INK); return c
    L_.eyes(b, k, B, [(at(300, 224, 0.04), N * 0.97 + E * 0.22), (at(246, 224, 0.04), N * 0.93 - E * 0.36)], (0.0235, 0.0255), EYE, look, VIOLET, rimwide=1.12, cut=(0.12, 0.5), shut=1.0, lw=0.24); k.export(out)


if __name__ == "__main__":
    jynx(*args())
