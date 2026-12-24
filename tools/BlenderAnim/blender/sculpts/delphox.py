# Delphox (No. 655) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/delphox.py -- <the export's Delphox.glb> <out.glb>
# From its two pictures: a fox sorceress striding in a red gown. A small gold head with a sharp muzzle under two gold ears
# and great flames of fur; a slender gold body with a white front; wide red sleeves, one hand at the waist, the other
# holding out a burning twig; a skirt that swells and sweeps to a ragged hem with orange flames on it, and a gold tail
# behind. Laid out in the picture's pixels on lugia.py's Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, painted = L_.U, L_.C, L_.D, L_.g, L_.painted; squash = sibling("hydreigon").squash
RED, REDLT, REDDK, FLAME, FLAMELT, GOLD, GOLDLT, GOLDDK, WHITE, WOOD, DARK, INK = "#A83024", "#C95040", "#741C18", "#E8622C", "#F8964C", "#ECCB54", "#F8E48C", "#B8922C", "#F4F0EA", "#7E5A34", "#4A4448", "#1E1618"
B = L_.Short(262, 545, 0.00165, 0.92); Q = B.q; at = B.at


def lock(k, name, L, R, d, bone, base, end, flat=0.6, cut=0.0):
    """A flame of fur: a tube along places of the picture to a point, one colour easing to another toward its tip."""
    sibling("hydreigon").B = B; P = [at(x, y, e) for (x, y), e in zip(L, d if hasattr(d, "__len__") else [d] * len(L))]; V, F = outward(squash(tube(P, [r * Q for r in R], seg=20, per=8), P, flat)); S = np.array(C.spline(P, per=20)); t = np.argmin(((V[:, None] - S[None]) ** 2).sum(2), 1) / (len(S) - 1); c = srgb(base) + (srgb(end) - srgb(base)) * smoothstep(cut, 1.0, t)[:, None]; k.bird.add(name, (V, F), None, bone, tint=c, fuse=False, surface="fur")


def delphox(src, out):
    k = Kit(src, coat="fur"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=GOLD: b.add(n, s, c, bone)
    # the body: slender, leaning back from the waist
    A("torso", tube([at(200, 290, 0.0), at(212, 324, 0.0), at(236, 356, 0.0), at(262, 386, 0.0)], [16 * Q, 29 * Q, 34 * Q, 33 * Q], seg=26, per=8))
    # the gown, one swelling shape swept back to a train, its hem ragged
    n, m = 72, 14; V, F, K = [], [], []; ax = [(268, 366, 30, 28), (262, 384, 52, 42), (266, 420, 74, 56), (278, 462, 98, 68), (302, 500, 138, 74), (314, 522, 160, 76)]; ys = np.linspace(0, 1, m); cols = np.array(ax, float); I = lambda c, t: np.interp(t, np.linspace(0, 1, len(ax)), cols[:, c])
    rng = np.random.RandomState(5); jag = np.array([(-1) ** i * (6 + 7 * rng.rand()) for i in range(n)])
    for j, t in enumerate(ys):
        for i in range(n):
            a = 2 * math.pi * i / n; co, si = math.cos(a), math.sin(a); rx, ry = I(2, t), I(3, t); x = I(0, t) + rx * co * (1.0 if co < 0 else 1.0 + 0.0 * t); fold = 1 + 0.045 * t * math.sin(9 * a); y = I(1, t) + (jag[i] * (t ** 8)) + 10 * t * t * max(0, si) - 14 * t ** 3 * max(0, co) ** 2; V.append(at(x * 1.0 + (fold - 1) * rx * co, y, ry * Q * si * fold))
            X_, Y_ = x, y; c = srgb(RED).copy(); c += (srgb(REDLT) - c) * 0.35 * max(0, math.sin(9 * a)) * t; c += (srgb(REDDK) - c) * (0.45 * max(0, -math.sin(9 * a)) * t + 0.35 * max(0, -si)); K.append(c)
    top, bot = len(V), len(V) + 1; V += [at(266, 360, 0.0), at(312, 506, 0.0)]; K += [srgb(RED), srgb(REDDK)]
    for j in range(m - 1):
        F += [[j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i] for i in range(n)]
    F += [[(i + 1) % n, i, top] for i in range(n)] + [[(m - 1) * n + i, (m - 1) * n + (i + 1) % n, bot] for i in range(n)]; V, F = outward((np.array(V), F)); b.add("gown", (V, F), None, "body", tint=np.clip(np.array(K), 0, 1), fuse=False, surface="cloth")
    lock(k, "train", [(380, 488), (426, 494), (462, 486), (496, 466)], [22, 22, 14, 1], [-0.01, -0.03, -0.04, -0.045], "body", RED, REDDK, 0.8)
    surf = lambda x, y: math.sqrt(max(0.0, 1 - ((x - np.interp(y, cols[:, 1], cols[:, 0])) / np.interp(y, cols[:, 1], cols[:, 2])) ** 2)) * np.interp(y, cols[:, 1], cols[:, 3]) * Q
    for i, (L, R) in enumerate((([(224, 480), (218, 446), (230, 408)], [19, 17, 1]), ([(240, 484), (242, 456), (238, 430)], [14, 13, 1]), ([(338, 464), (344, 430), (326, 396)], [22, 21, 1]), ([(366, 462), (374, 442), (372, 424)], [16, 13, 1]))):
        P = [at(x, y, surf(x, y) + 0.004) for x, y in L]; sibling("hydreigon").B = B; k.add(f"flame{i}", outward(squash(tube(P, [r * Q for r in R], seg=18, per=8), P, 0.42)), FLAME, "body", fuse=False, surface="cloth")
    # the feet
    for n_, x, y, d in (("legL", 214, 524, 0.03), ("legR", 390, 528, 0.055)):
        A("shin" + n_, tube([at(x + 6, y - 26, d - 0.012), at(x, y, d)], [13 * Q, 12 * Q], seg=16), n_, DARK)
        for i, (dx, dy, dd) in enumerate(((-24, 9, 0.012), (-12, 14, 0.028), (5, 14, 0.03))):
            A(f"toe{n_}{i}", tube([at(x, y, d), at(x + dx, y + dy, d + dd)], [10 * Q, 6.5 * Q], seg=14), n_, DARK)
    # the sleeves: the far one hanging from the arm that holds the twig, the near one drawn back to the waist
    A("armL", tube([at(206, 318, -0.02), at(172, 360, -0.01), at(128, 382, 0.01)], [13 * Q, 12 * Q, 9 * Q], seg=16, per=8), "armL", RED); lock(k, "sleeveL0", [(204, 320), (178, 356), (150, 384), (124, 388)], [13, 21, 24, 13], [-0.02, -0.01, 0.0, 0.01], "armL", RED, RED, 0.75); lock(k, "sleeveL1", [(176, 360), (176, 392), (184, 412), (208, 424)], [20, 26, 16, 1], -0.004, "armL", RED, REDDK, 0.6); lock(k, "sleeveL2", [(146, 384), (148, 402), (166, 420), (190, 428)], [17, 19, 13, 1], 0.002, "armL", RED, REDDK, 0.6)
    A("armR", tube([at(244, 330, 0.045), at(290, 336, 0.075), at(306, 356, 0.08), at(276, 354, 0.085)], [14 * Q, 14 * Q, 12 * Q, 9 * Q], seg=16, per=8), "armR", RED); lock(k, "sleeveR0", [(246, 326), (284, 322), (318, 336), (366, 354)], [14, 24, 22, 1], [0.045, 0.072, 0.075, 0.06], "armR", RED, REDDK, 0.65); lock(k, "sleeveR1", [(266, 332), (302, 346), (330, 356), (352, 368)], [17, 21, 14, 1], [0.065, 0.085, 0.08, 0.07], "armR", RED, REDDK, 0.6)
    for n_, h, d, T in (("armL", (110, 382), 0.014, ((-8, -4), (-9, 6), (-2, 13))), ("armR", (264, 352), 0.092, ((-4, 12), (6, 13), (-11, 4)))):
        A("hand" + n_, ell(at(*h, d), (12 * Q, 11 * Q, 10 * Q), sub=4), n_, DARK)
        for i, (x, y) in enumerate(T):
            A(f"fing{n_}{i}", tube([at(*h, d), at(h[0] + x * 1.5, h[1] + y * 1.5, d + 0.01)], [7.5 * Q, 5 * Q], seg=12), n_, DARK)
    # the twig and its fire
    k.add("twig", outward(tube([at(122, 430, 0.02), at(106, 386, 0.026), at(90, 342, 0.026), at(74, 320, 0.026), at(70, 302, 0.026)], [5.5 * Q, 5 * Q, 5 * Q, 4.6 * Q, 4 * Q], seg=10, per=6)), WOOD, "armL", fuse=False, surface="leather"); k.add("sprig", outward(tube([at(88, 338, 0.026), at(92, 322, 0.03), at(90, 310, 0.032)], [4 * Q, 3.4 * Q, 1 * Q], seg=10, per=5)), WOOD, "armL", fuse=False, surface="leather")
    for i, (L, R, d, c) in enumerate((([(68, 306), (62, 272), (78, 240), (92, 214), (108, 188)], [15, 23, 15, 9, 0.8], 0.026, "#E6442C"), ([(66, 304), (60, 280), (66, 256), (72, 238)], [13, 17, 10, 0.8], 0.037, "#F9B83C"), ([(66, 304), (60, 280), (66, 256), (72, 238)], [13, 17, 10, 0.8], 0.015, "#F9B83C"))):
        P = [at(x, y, d) for x, y in L]; k.add(f"fire{i}", outward(tube(P, [r * Q for r in R], seg=16, per=8)), c, "armL", fuse=False, glow=c)
    # the head: small and sharp, white at the cheek; ears and flames
    A("neck", tube([at(204, 300, 0.0), at(196, 270, 0.0)], [14 * Q, 15 * Q], seg=20)); A("skull", ell(at(190, 250, 0.0), (33 * Q, 27 * Q, 25 * Q), rot=(0, -8, 0), sub=5), "head"); A("muzzle", tube([at(182, 256, 0.004), at(160, 262, 0.01), at(146, 264, 0.013)], [18 * Q, 9 * Q, 4 * Q], seg=20, per=8), "head"); k.add("nose", ell(at(145, 263, 0.014), (4.2 * Q, 4 * Q, 3.8 * Q), sub=3), "#C0503C", "head", fuse=False)
    for i, (p, q, d, bone) in enumerate((((192, 234), (186, 170), -0.02, "earL"), ((206, 236), (232, 164), 0.052, "earR"))):
        m_ = ((p[0] + q[0]) / 2 + (4 if i else -5), (p[1] + q[1]) / 2); A(f"ear{i}", B.flat(tube([at(*p, d), at(*m_, d), at(*q, d)], [12 * Q, 12.5 * Q, 1 * Q], seg=18, per=8), d, 0.6), bone)
    FL = (([(214, 246), (252, 236), (296, 238), (322, 250)], [16, 26, 18, 1], 0.045), ([(216, 236), (260, 214), (304, 198), (344, 194)], [18, 33, 25, 1], 0.036), ([(214, 226), (246, 194), (272, 178), (298, 164)], [16, 29, 21, 1], 0.022), ([(230, 250), (264, 252), (300, 262)], [13, 15, 1], 0.052),
          ([(184, 240), (160, 218), (136, 206), (122, 206)], [13, 22, 14, 1], -0.03), ([(182, 236), (162, 206), (148, 186), (138, 180)], [14, 21, 14, 1], -0.036), ([(180, 246), (156, 236), (138, 236)], [12, 14, 1], -0.026))
    for i, (L, R, d) in enumerate(FL):
        bn = "earR" if i < 4 else "earL"; lock(k, f"tuft{i}", L, R, d, bn, FLAME, FLAMELT if i % 2 else "#F07C3C", 0.62)
    lock(k, "cheek", [(186, 262), (212, 262), (246, 258)], [11, 13, 1], 0.034, "head", WHITE, WHITE, 0.6); lock(k, "cheekL", [(182, 262), (202, 268), (228, 268)], [10, 12, 1], -0.03, "head", WHITE, WHITE, 0.6)
    lock(k, "ruff0", [(210, 300), (236, 292), (262, 266)], [13, 15, 1], -0.004, "body", GOLD, GOLDDK, 0.7); lock(k, "ruff1", [(212, 312), (244, 308), (276, 296)], [12, 14, 1], -0.01, "body", GOLD, GOLDDK, 0.7)
    lock(k, "bib", [(222, 344), (240, 378), (264, 396), (270, 418)], [11, 17, 16, 1], [0.045, 0.05, 0.058, 0.066], "body", WHITE, WHITE, 0.45)
    lock(k, "tail", [(368, 446), (424, 446), (476, 424), (518, 384)], [15, 42, 33, 1], [-0.03, -0.06, -0.07, -0.07], "tail", GOLD, GOLDLT, 0.8, 0.45)
    X = lambda P: B.back(P)[0]; b.paint(lambda P: smoothstep(-2, 2, X(P)[:, 1] - np.interp(X(P)[:, 0], [140, 160, 190, 222], [265, 262, 256, 256])), WHITE, on=["skull", "muzzle"]); b.paint(lambda P: 0.55 * smoothstep(0.0, -0.05, P @ B.N), GOLDDK, on=["torso", "neck", "skull"])
    ob = b.build(voxel=0.0054, smooth=4, band=0.004, wband=0.03); EYE = [(-1.0, -0.7), (-0.3, -0.05), (0.4, 0.45), (1.0, 0.9), (0.85, 0.0), (0.4, -0.55), (-0.4, -0.85)]
    def look(u, v):
        c = np.tile(srgb("#F8F2EC"), (len(u), 1)); q = np.hypot((u - 0.04) / 0.46, (v + 0.1) / 0.68); c[q < 1] = srgb("#C83A2C"); c[q < 0.44] = srgb(INK); return c
    L_.eyes(b, k, B, [(at(177, 250, 0.0), B.N * s - unit(*B.E) * 0.36 + np.array([0, 0, 0.1])) for s in (1, -1)], (0.0215, 0.0145), EYE, look, GOLD, rimwide=1.2, cut=(0.12, 0.5), shut=1.0, lw=0.24); k.export(out)


if __name__ == "__main__":
    delphox(*args())
