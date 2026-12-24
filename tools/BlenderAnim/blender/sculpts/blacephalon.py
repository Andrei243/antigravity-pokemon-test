# Blacephalon (No. 806) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/blacephalon.py -- <the export's Blacephalon.glb> <out.glb>
# From its two pictures: a clown whose head is a firework. A white ball studded with pink and blue, a star burst on each
# side of it that serves it for eyes, floating over a great ruffled collar; striped motley on a wasp of a body with two
# pompoms, one pink arm and one blue in frilled cuffs, legs like needles hung with balls, curled shoes. Laid out in the
# picture's pixels on lugia.py's Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g = L_.U, L_.C, L_.D, L_.g
WHITE, SHADE, PINK, BLUE, YELLOW, GREY, INK = "#F1EFEF", "#B2ADB6", "#DE4AAE", "#2C9CC6", "#F2E22E", "#6A666C", "#26222A"
B = U.Board(290, 552, 0.0014, 0.0); Q = B.q; at = B.at; E, N, UP = B.E, B.N, np.array([0, 0, 1.0])


def frill(k, name, c, axis, long, short, waves, amp, bone, thick=0.008, tilt=None, dish=0.0):
    """A ruffled disc about c: its edge waves in and out and up and down; long and short its half lengths."""
    a = unit(*axis); x = unit(*(np.array(tilt) - a * (np.array(tilt) @ a))); y = np.cross(a, x); n, m = 72, 9; V, F, K = [], [], []
    for s in (1, -1):
        for j in range(m):
            t = (j + 1) / m
            for i in range(n):
                p = 2 * math.pi * i / n; w = math.sin(waves * p) + 0.35 * math.sin((waves + 2) * p + 1.0); r = t * (1 + 0.07 * t * w); V.append(np.array(c) + x * math.cos(p) * long * r + y * math.sin(p) * short * r + a * (amp * t ** 2 * w - dish * t * t + s * thick * (0.5 - 0.3 * t))); K.append(srgb(WHITE) + (srgb(SHADE) - srgb(WHITE)) * (0.95 * max(0, -w) * t + (0.35 if s < 0 else 0) + 0.8 * max(0, 0.36 - t)))
    for s in (0, 1):
        o = s * n * m; V.append(np.array(c) + a * (1 - 2 * s) * thick * 0.5); K.append(srgb(SHADE))
    for s in (0, 1):
        o, cc = s * n * m, 2 * n * m + s
        for i in range(n):
            i2 = (i + 1) % n; f = [cc, o + i, o + i2]; F.append(f if s == 0 else f[::-1])
            for j in range(m - 1):
                f = [o + j * n + i, o + (j + 1) * n + i, o + (j + 1) * n + i2, o + j * n + i2]; F.append(f if s == 0 else f[::-1])
    e = (m - 1) * n
    for i in range(n):
        i2 = (i + 1) % n; F.append([e + i, n * m + e + i, n * m + e + i2, e + i2])
    k.bird.add(name, outward((np.array(V), F)), None, bone, tint=np.clip(np.array(K), 0, 1), fuse=False, surface="cloth")


def blacephalon(src, out):
    k = Kit(src, coat="cloth"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=WHITE: b.add(n, s, c, bone)
    # the head: the ball and its studs
    hc = np.array(at(272, 92, 0.012)); hr = 78 * Q; A("ball", ell(hc, (hr, hr, hr), sub=6), "head"); f1, f2 = unit(*(N * 0.72 + E * 0.68 + UP * -0.1)), unit(*(-E * 0.93 + N * 0.18 + UP * 0.16)); i_ = 0
    for i in range(74):                                                            # studs spread evenly over the ball
        z = 1 - 2 * (i + 0.5) / 74; r = math.sqrt(1 - z * z); p = i * 2.399963; v = np.array([r * math.cos(p), r * math.sin(p), z])
        if v @ f1 > 0.80 or v @ f2 > 0.80:
            continue
        i_ += 1; k.add(f"stud{i}", ell(hc + v * hr, (6.6 * Q,) * 3, sub=2), PINK if i_ % 2 else BLUE, "head", fuse=False, surface="plastic")
    # the collar, wide and tilted, its dark hole; the thin stalk of a neck
    ax = unit(*(UP * 0.8 + E * 0.27 + N * 0.52)); lg = unit(*(E * 0.95 - UP * 0.32)); frill(k, "collar", at(238, 172, 0.0), ax, 158 * Q, 82 * Q, 8, 0.013, "body", 0.0085, lg, 0.012); V, F = ell((0, 0, 0), (1, 1, 1), sub=4); x = unit(*(lg - ax * (lg @ ax))); y = np.cross(ax, x); V = np.array(V); k.add("hole", (np.array(at(238, 172, 0.0)) + V[:, :1] * x * 17 * Q + V[:, 1:2] * y * 13 * Q + V[:, 2:3] * ax * 6 * Q, F), GREY, "body", fuse=False)
    A("neck", tube([at(242, 186, -0.004), at(246, 232, 0.0), at(272, 268, 0.0), at(302, 292, 0.0)], [13 * Q, 16 * Q, 18 * Q, 28 * Q], seg=24, per=8)); A("motley", tube([at(300, 290, 0.0), at(330, 306, 0.0), at(332, 330, 0.0)], [30 * Q, 48 * Q, 46 * Q], seg=32, per=8)); A("trouL", tube([at(308, 326, 0.012), at(318, 354, 0.02), at(326, 384, 0.024)], [42 * Q, 24 * Q, 5 * Q], seg=26, per=8), "legL"); A("trouR", tube([at(350, 318, -0.008), at(368, 340, -0.012), at(382, 362, -0.014)], [36 * Q, 20 * Q, 5 * Q], seg=26, per=8), "legR")
    k.add("pomA", ell(at(252, 270, 0.034), (27 * Q,) * 3, sub=5), WHITE, "body", fuse=False, surface="fur"); k.add("pomB", ell(at(316, 278, -0.05), (24 * Q,) * 3, sub=4), WHITE, "body", fuse=False, surface="fur")
    # the legs: needles, a ball on each, shoes that curl
    for n, L, d, BL, bc, T in (("legL", [(325, 376), (336, 424), (345, 462), (334, 496), (318, 520)], 0.024, (309, 438, 25), BLUE, [(318, 520), (296, 532), (276, 526), (270, 514)]), ("legR", [(381, 354), (376, 410), (372, 460), (374, 502), (378, 528)], -0.014, (386, 442, 26), PINK, [(376, 526), (392, 542), (410, 542), (414, 528)])):
        A(n, tube([at(x, y, d) for x, y in L], [4.5 * Q, 8.5 * Q, 13 * Q, 15.5 * Q, 14 * Q], seg=20, per=8), n); A("shoe" + n, tube([at(x, y, d + 0.004 * i) for i, (x, y) in enumerate(T)], [15 * Q, 12.5 * Q, 7.5 * Q, 2 * Q], seg=20, per=8), n); A("heel" + n, ell(at(L[3][0] + (12 if n == "legL" else -12), L[3][1] - 4, d - 0.012), (9 * Q,) * 3), n); k.add("ball" + n, ell(at(BL[0], BL[1], d + 0.03), (BL[2] * Q,) * 3, sub=5), bc, n, fuse=False, surface="plastic")
    # the arms, one pink and one blue, their cuffs and long curled hands
    for n, L, d, col, cu, ca, H in (("armL", [(232, 196), (196, 196), (174, 244), (134, 232)], -0.02, PINK, (116, 214), unit(*(-E * 0.75 + UP * 0.62 + N * 0.2)), [(112, 208), (86, 196), (70, 172), (68, 146)]), ("armR", [(300, 222), (342, 260), (388, 270), (416, 264)], 0.02, BLUE, (424, 262), unit(*(E * 0.95 + UP * 0.2 + N * 0.24)), [(428, 262), (456, 250), (484, 246), (502, 226)])):
        A(n, tube([at(x, y, d) for x, y in L], [8.5 * Q, 9 * Q, 9 * Q, 10 * Q], seg=18, per=8), n, col); frill(k, "cuff" + n, at(*cu, d), ca, 40 * Q, 40 * Q, 5, 0.006, n, 0.008, UP if n == "armR" else E, -0.006); A("hand" + n, tube([at(x, y, d) for x, y in H], [15 * Q, 18 * Q, 12.5 * Q, 1.5 * Q], seg=22, per=8), n)
    # the motley's stripes, slanting round
    X = lambda P: B.back(P)[0]
    def stripe(P):
        X_ = X(P); s = (X_[:, 1] + 0.28 * (X_[:, 0] - 300) + 260 * (P @ N) * 0.12 - 178) / 25.0; return s
    for i, col in ((0, BLUE), (1, YELLOW), (2, PINK), (3, YELLOW)):
        b.paint(lambda P, i=i: smoothstep(-0.05, 0.05, 0.5 - np.abs((stripe(P) - i + 1.5) % 4 - 1.5 - 0.0 + 0.0)), col, on=["neck", "motley", "trou"])
    b.paint(lambda P: 0.6 * smoothstep(0.0, -0.05, P @ N), SHADE, on=["leg", "shoe", "hand", "heel"]); b.paint(lambda P: 0.45 * smoothstep(0.02, -0.09, P @ N) + 0.35 * smoothstep(130, 172, X(P)[:, 1]), SHADE, on=["ball"])
    ob = b.build(voxel=0.0056, smooth=3, band=0.004, wband=0.03)
    # the bursts: a star of points, blue behind pink, a yellow heart
    n = 9; STAR = [((1.0 if i % 2 == 0 else 0.56) * math.cos(math.pi * i / n), (1.0 if i % 2 == 0 else 0.56) * math.sin(math.pi * i / n)) for i in range(2 * n)]
    def look(u, v):
        r, a = np.hypot(u, v), np.arctan2(v, u); t = np.abs(((a * n / math.pi) % 2) - 1); edge = 0.40 + 0.32 * t; c = np.tile(srgb(BLUE), (len(u), 1)); c[r < edge] = srgb(PINK); c[r < 0.27] = srgb(YELLOW); return c
    D.eyes5(b, k.name, [(hc + f1 * hr, f1), (hc + f2 * hr, f2)], (0.056, 0.064), STAR, look, WHITE, PINK, rim=BLUE, rimwide=1.0, cut=(0.12, 0.35), shut=0.9, lw=0.2); k.export(out)


if __name__ == "__main__":
    blacephalon(*args())
