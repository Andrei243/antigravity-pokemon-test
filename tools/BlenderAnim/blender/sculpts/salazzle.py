# Salazzle (No. 758) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/salazzle.py -- <the export's Salazzle.glb> <out.glb>
# From its two pictures, turned about: a queen with nothing to prove. A long bent neck, a narrow snout and a lazy violet eye, one hand at
# the hip and one set down, legs folded under her, flames of pink up a purple breast and a tail that coils round it all.
# In the picture's pixels (560) on latias.py's shortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
GREY, GREYLT, GREYDK, PURPLE, PURPLEDK, PINK, PINKDK, VIOLET, WHITE, INK = "#5E5C60", "#86848A", "#3C3A3E", "#5C5478", "#3C3654", "#E4487C", "#A22650", "#A48AE0", "#FAFAFC", "#17131A"
B = L_.Short(290, 546, 0.0019, 0.84); Q = B.q; at = lambda x, y, d: B.at(560 - x, y, d); E = -unit(*B.E); N = B.N; UP = np.array([0, 0, 1.0]); MX = lambda P: [(560 - x, y) for x, y in P][::-1]


def salazzle(src, out):
    k = Kit(src, coat="scales"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=GREY: b.add(n, s, c, bone); T = lambda L, R, sg=28: tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=9); J = lambda n, s, bone, c, m="skin": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    A("chest", T([(376, 216, 0.0), (376, 252, 0.0), (362, 296, 0.0), (344, 340, 0.0)], [26, 40, 33, 44], 38)); A("hips", ell(at(330, 352, 0.0), (52 * Q, 48 * Q, 44 * Q), sub=5)); A("neck", T([(374, 214, 0.0), (352, 178, 0.0), (330, 148, 0.0), (328, 116, 0.0)], [26, 22, 25, 38], 34), "head"); A("skull", ell(at(338, 102, 0.0), (45 * Q, 36 * Q, 42 * Q), sub=5), "head"); A("snout", T([(354, 112, 0.0), (384, 126, 0.0), (412, 134, 0.0), (424, 142, 0.0)], [32, 21, 14, 12], 28), "head"); A("snub", ell(at(422, 146, 0.0), (10 * Q, 11 * Q, 13 * Q), sub=4), "head")
    # arms: one at the hip, one set on the ground
    A("armL", T([(350, 226, 0.075), (300, 238, 0.12), (258, 246, 0.14)], [21, 15, 11], 24), "armL"); A("armLb", T([(258, 246, 0.14), (286, 262, 0.145), (308, 262, 0.14)], [11, 10, 11], 22), "armL"); [J(f"fingL{i}", T([(304, 262, 0.142), (u - 4, v - 14, 0.155), (u, v, 0.155)], [7, 5.5, 1.5], 14), "armL", GREY, "scales") for i, (u, v) in enumerate(((290, 292), (302, 298), (316, 296), (332, 286)))]
    A("armR", T([(388, 230, -0.075), (396, 282, -0.09), (390, 336, -0.085), (382, 392, -0.075)], [21, 14, 12, 12], 24), "armR"); [J(f"fingR{i}", T([(382, 390, -0.075), ((382 + u) / 2 + 3, (392 + v) / 2 - 4, (z - 0.075) / 2), (u, v, z)], [9, 6.5, 1.5], 14), "armR", GREY, "scales") for i, (u, v, z) in enumerate(((352, 440, -0.02), (376, 452, 0.0), (408, 448, -0.02), (440, 432, -0.06), (468, 412, -0.09)))]
    # legs folded
    A("legL", T([(326, 346, 0.06), (278, 344, 0.12), (250, 388, 0.15), (232, 432, 0.15)], [50, 42, 38, 25], 34), "legL"); A("shinL", T([(236, 426, 0.15), (206, 452, 0.15), (188, 478, 0.15), (188, 500, 0.15)], [23, 15, 11, 12], 26), "legL"); [J(f"toeL{i}", T([(188, 498, 0.15), ((188 + u) / 2 + 2, (498 + v) / 2 - 4, (0.15 + z) / 2 + 0.006), (u, v, z)], [10, 7, 1.5], 14), "legL", GREY, "scales") for i, (u, v, z) in enumerate(((152, 544, 0.13), (182, 548, 0.18), (232, 544, 0.20), (268, 528, 0.19)))]
    A("legR", T([(344, 344, -0.05), (402, 322, -0.10), (440, 330, -0.13), (430, 356, -0.14)], [46, 41, 34, 28], 32), "legR"); A("shinR", T([(434, 356, -0.14), (420, 396, -0.15), (424, 440, -0.14)], [24, 13, 12], 24), "legR"); [J(f"toeR{i}", T([(424, 438, -0.14), ((424 + u) / 2, (438 + v) / 2 - 4, (z - 0.14) / 2), (u, v, z)], [10, 7, 1.5], 14), "legR", GREY, "scales") for i, (u, v, z) in enumerate(((392, 478, -0.12), (424, 486, -0.10), (456, 476, -0.13)))]
    # the tail coiled round, pink beneath; two tendrils
    L = [(300, 352, -0.04), (230, 346, -0.08), (172, 380, -0.08), (168, 416, -0.05), (216, 432, 0.0), (270, 438, 0.04), (286, 466, 0.06), (256, 492, 0.055), (196, 496, 0.02), (136, 482, 0.0), (102, 478, 0.0), (94, 500, 0.004), (130, 520, 0.008)]; R = [40, 40, 36, 32, 27, 23, 20, 18, 16, 13, 11, 8, 1]; V, F = outward(T(L, R, 32)); V = np.array(V); S = np.array([at(*p) for p in L]); fr = np.linspace(0, 12, 97); C_ = np.stack([np.interp(fr, range(13), S[:, j]) for j in range(3)], 1); j = np.argmin(((V[:, None] - C_[None]) ** 2).sum(2), 1); w = smoothstep(2.6, 3.2, fr[j]) * smoothstep(0.1, 0.35, ((V - C_[j]) @ unit(*(N * 0.8 - UP * 0.35))) / (np.interp(fr[j], range(13), R) * Q)); b.add("tail", (V, F), None, "tail", tint=srgb(GREY) * (1 - w[:, None]) + srgb(PINK) * w[:, None], fuse=False, surface="scales")
    [J(f"tendril{i}", T([(*p, z) for p in L_t], [13, 10, 7, 1], 18), "body", GREY, "scales") for i, (L_t, z) in enumerate((([(318, 320), (270, 314), (226, 282), (190, 268)], -0.05), ([(306, 338), (236, 326), (160, 318), (98, 340)], -0.03)))]
    X = lambda P: B.back(P)[0]; dep = lambda P: P @ N; poly = lambda O, front=0.0, soft=1.3: (lambda P: smoothstep(soft, -soft, U.apart(X(P), O)) * (P @ N > front))
    X = lambda P: B.back(P)[0] * np.array([-1.0, 1.0]) + np.array([560.0, 0.0])
    b.paint(poly([(364, 212), (394, 216), (410, 244), (396, 268), (380, 300), (372, 340), (350, 380), (318, 392), (316, 340), (336, 300), (350, 262)], 0.0), PURPLE, on=["chest", "hips"]); b.paint(poly([(290, 330), (316, 336), (322, 372), (290, 420), (254, 444), (264, 408), (278, 380), (276, 352)], 0.0), PURPLE, on=["legL", "hips"]); b.paint(poly([(366, 336), (392, 346), (420, 338), (440, 348), (428, 380), (380, 372)], -0.3), PURPLE, on=["legR"])
    FL = [[(356, 194), (370, 206), (374, 222), (366, 236), (372, 254), (392, 258), (400, 238), (396, 222), (412, 240), (408, 262), (390, 276), (368, 272), (352, 254), (358, 234), (352, 216)], [(342, 292), (336, 306), (346, 316), (340, 328), (350, 340), (342, 362), (326, 366), (336, 344), (326, 330), (332, 318), (324, 304)], [(386, 196), (400, 206), (404, 222), (396, 214)], [(368, 318), (378, 326), (374, 342), (366, 336)]]
    [b.paint(poly(O, 0.0, 1.1), PINK, on=["chest", "hips", "neck"]) for O in FL]; b.paint(lambda P: 0.4 * np.exp(-((X(P)[:, 0] - 330) / 22) ** 2 - ((X(P)[:, 1] - 74) / 9) ** 2), GREYLT, on=["skull"])
    from mathutils import Vector
    tree = b.skin(0.007, 4); on = lambda x, y: (lambda h: 0.0 if h is None else 0.6 - (Vector(at(x, y, 0.6)) - h).length)(tree.ray_cast(Vector(at(x, y, 0.6)), Vector(-N))[0]); Z = sibling("zekrom"); Z.B, Z.Q, Z.at = B, Q, at
    for s in (1, -1):
        for i, G in enumerate(([(314, 116), (324, 130), (344, 138), (366, 136), (384, 142), (404, 146), (416, 152)],)): h = [tree.ray_cast(Vector(np.array(at(x, y, 0.0)) + N * 0.4 * s), Vector(-N * s))[0] for x, y in G]; J(f"smile{s}{i}", tube([np.array(p) + N * s * 0.0004 for p in h if p is not None], [0.0026] * sum(p is not None for p in h), seg=8, per=4), "head", GREYDK)
    b.build(voxel=0.0066, smooth=4, band=0.003, wband=0.034)
    EYE = [(-0.95, -0.2), (-0.4, 0.45), (0.3, 0.7), (0.98, 0.95), (0.75, 0.1), (0.3, -0.5), (-0.3, -0.7), (-0.8, -0.55)]
    def look(u, v):
        c = np.tile(srgb(VIOLET), (len(u), 1)); c[u > 0.6] = srgb(WHITE); c[np.hypot((u + 0.05) / 0.13, (v + 0.02) / 0.5) < 1] = srgb(INK); c[v > 0.28 + 0.4 * u] = srgb(GREYDK); return c
    L_.eyes(b, k, B, [(at(346, 100, 0.0), N * 0.95 + E * 0.25), (at(346, 100, 0.0), -N * 0.95 + E * 0.25)], (0.042, 0.030), EYE, look, GREYLT, rimwide=1.12, cut=(0.15, 0.25), shut=0.9, lw=0.22); k.export(out)


if __name__ == "__main__":
    salazzle(*args())
