# Kommo-o (No. 784) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/kommoo.py -- <the export's Kommo-o.glb> <out.glb>
# From its two pictures: a dragon that rattles. A grey lean body hung with rows of gold-rimmed scales: down the throat,
# in two braids from the crown, over the shoulder and arms to the knuckles, down the hip like a skirt, and in a flower at
# the end of the tail; a white beak, a red plate on the brow, a white ruff, dark legs with gold claws. Laid out in the
# picture's pixels on latias.py's foreshortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g = L_.U, L_.C, L_.D, L_.g; squash = sibling("hydreigon").squash
GREY, GREYLT, GREYDK, GOLD, GOLDLT, GOLDDK, RED, REDDK, WHITE, WHITEDK, DARK, INK = "#93919A", "#B6B4BC", "#66646E", "#E4C448", "#F6E08C", "#A8861E", "#CC4A42", "#8E2A2C", "#F1F0EE", "#BDBCC2", "#35333B", "#17161B"
B = L_.Short(278, 548, 0.0015, 0.84); Q = B.q; at = B.at; E = unit(*B.E); N = B.N; UP = np.array([0, 0, 1.0])


def lens(n=26):
    """A round lens of radius one, light in points: rings from the middle of one face over the rim to the other's."""
    R = [(math.sin(a), math.cos(a)) for a in np.linspace(0, math.pi, 13)[1:-1]]; V = [(0, 0, 1.0)] + [(r * math.cos(t), r * math.sin(t), z) for r, z in R for t in np.linspace(0, 2 * math.pi, n, endpoint=False)] + [(0, 0, -1.0)]; m = len(R); F = [[0, 1 + i, 1 + (i + 1) % n] for i in range(n)]
    for j in range(m - 1):
        F += [[1 + j * n + i, 1 + (j + 1) * n + i, 1 + (j + 1) * n + (i + 1) % n, 1 + j * n + (i + 1) % n] for i in range(n)]
    return np.array(V), F + [[1 + m * n, 1 + (m - 1) * n + (i + 1) % n, 1 + (m - 1) * n + i] for i in range(n)]


def scale(k, name, c, way, R, bone, core=GREY, face=None, long=1.25, thick=0.42):
    """A gold-rimmed scale: a lens on the place c, long along way, its plate turned to face; a smaller lens of the core's
    colour set through it so that it shows on both sides."""
    c = np.array(c); f = unit(*(face if face is not None else N)); y = np.array(way, float); y = unit(*(y - f * (y @ f))); x = np.cross(y, f); r = R * Q
    for n_, s, t, col, up_ in (("rim", 1.0, thick, GOLD, 0.0), ("core", 0.66, thick * 1.28, core, 0.05)):
        V, F = lens(26 if R > 14 else 20); w = 1 - 0.18 * V[:, 1]; P = c + x * (V[:, :1] * r * s) * w[:, None] + y * (V[:, 1:2] * r * s * long + r * up_) + f * V[:, 2:3] * r * t; k.add(f"{name}{n_}", outward((P, F)), col, bone, fuse=False, surface="shell")


def chain(k, name, L, R, d, bone, cores=(GREY,), face=None, over=0.8, thick=0.42):
    """A row of scales along places of the picture, each lapping the one before."""
    P = [np.array(at(x, y, e)) for (x, y), e in zip(L, d if hasattr(d, "__len__") else [d] * len(L))]
    for i, p in enumerate(P):
        way = (P[i + 1] - p) if i + 1 < len(P) else (p - P[i - 1]); r = R[i] if hasattr(R, "__len__") else R
        scale(k, f"{name}{i}", p + (face if face is not None else N) * 0.002 * (len(P) - i), way, r, bone, cores[i % len(cores)] if len(cores) != len(P) else cores[i], face, thick=thick)


def tuft(k, name, p, q, r, d, bone, e=None):
    sibling("hydreigon").B = B; P = [at(*p, d), at((p[0] + q[0]) / 2, (p[1] + q[1]) / 2, d), at(*q, d if e is None else e)]; k.add(name, outward(squash(tube(P, [r * Q, r * 0.75 * Q, 0.6 * Q], seg=14, per=6), P, 0.55)), WHITE, bone, fuse=False, surface="fur")


def kommoo(src, out):
    k = Kit(src, coat="scales"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=GREY: b.add(n, s, c, bone)
    # the neck, breast and hip in one leaning line; the tail that climbs behind
    A("trunk", tube([at(170, 236, 0.0), at(178, 280, 0.0), at(194, 334, 0.0), at(228, 368, 0.0), at(276, 388, 0.0)], [25 * Q, 27 * Q, 47 * Q, 54 * Q, 50 * Q], seg=34, per=8)); A("tail", tube([at(290, 384, -0.02), at(352, 398, -0.045), at(412, 392, -0.06), at(464, 360, -0.065), at(494, 310, -0.065), at(494, 256, -0.06), at(462, 222, -0.055), at(424, 206, -0.05)], [44 * Q, 33 * Q, 25 * Q, 21 * Q, 17 * Q, 13 * Q, 10 * Q, 8 * Q], seg=26, per=9), "tail")
    # the legs, dark from the knee
    for n, L, R, d, S, W in (("legR", [(276, 392), (300, 420), (314, 446)], [43, 38, 25], [0.03, 0.045, 0.045], [(314, 446), (320, 476), (306, 506), (292, 522)], [22, 16, 13, 14]), ("legL", [(226, 396), (222, 424), (224, 446)], [38, 32, 22], [-0.05, -0.06, -0.06], [(224, 446), (232, 472), (222, 500), (210, 514)], [20, 14, 12, 13])):
        A(n, tube([at(x, y, e) for (x, y), e in zip(L, d)], [r * Q for r in R], seg=24, per=8), n); A(n + "shin", tube([at(x, y, d[-1]) for x, y in S], [r * Q for r in W], seg=20, per=8), n, DARK); h = S[-1]
        for i, (x, y, z) in enumerate(((-24, 9, 0.004), (-14, 16, 0.024), (6, 16, 0.026))):
            p, e = np.array(at(*h, d[-1])), np.array(at(h[0] + x * 1.25, h[1] + y, d[-1] + z * 1.2)); m = p + (e - p) * 0.55; A(f"toe{n}{i}", tube([p, m], [11 * Q, 8.5 * Q], seg=14), n, DARK); k.add(f"claw{n}{i}", outward(tube([m - (e - m) * 0.25, m + (e - m) * 0.4 + (0, 0, 0.004), e], [8.5 * Q, 7 * Q, 0.8 * Q], seg=14, per=5)), GOLD, n, fuse=False, surface="shell")
    # the arms: the far one held forward, the near one hanging to a heavy fist
    A("armL", tube([at(168, 330, -0.02), at(138, 364, -0.01), at(114, 412, 0.0), at(88, 446, 0.01)], [30 * Q, 23 * Q, 23 * Q, 27 * Q], seg=24, per=8), "armL"); A("armR", tube([at(218, 338, 0.055), at(212, 384, 0.085), at(204, 436, 0.1), at(188, 484, 0.11)], [33 * Q, 25 * Q, 25 * Q, 32 * Q], seg=24, per=8), "armR")
    for n, h, d, T in (("armL", (82, 456), 0.012, ((-22, 10, 0.01), (-10, 20, 0.024), (8, 24, 0.026), (22, 14, 0.012))), ("armR", (180, 498), 0.112, ((-26, 10, 0.012), (-14, 26, 0.024), (6, 30, 0.026), (24, 18, 0.014)))):
        for i, (x, y, z) in enumerate(T):
            p, e = np.array(at(*h, d)), np.array(at(h[0] + x * 1.3, h[1] + y * 1.35, d + z)); m = p + (e - p) * 0.62; A(f"fing{n}{i}", tube([p, m], [14 * Q, 10.5 * Q], seg=14), n); k.add(f"nail{n}{i}", outward(tube([m - (e - m) * 0.3, m + (e - m) * 0.4, e], [9 * Q, 7 * Q, 0.8 * Q], seg=14, per=5)), GOLD, n, fuse=False, surface="shell")
    # the head: a wedge with a white beak, the gold brow with its red plate
    A("skull", ell(at(160, 206, 0.012), (33 * Q, 28 * Q, 27 * Q), rot=(0, -8, 0), sub=5), "head"); A("snout", tube([at(148, 212, 0.018), at(118, 220, 0.026)], [23 * Q, 15 * Q], seg=22), "head"); A("jaw", tube([at(158, 226, 0.012), at(122, 234, 0.024)], [14 * Q, 8 * Q], seg=18), "head", GREYDK)
    k.add("beak", outward(tube([at(112, 217, 0.027), at(100, 217, 0.029), at(90, 207, 0.03), at(86, 188, 0.03)], [15.5 * Q, 14 * Q, 9 * Q, 1 * Q], seg=22, per=7)), WHITE, "head", fuse=False, surface="shell"); k.add("chin", outward(tube([at(128, 236, 0.024), at(112, 238, 0.029), at(99, 233, 0.031)], [9 * Q, 7.5 * Q, 1 * Q], seg=16, per=6)), WHITE, "head", fuse=False, surface="shell")
    for s, d in ((1, 0.05), (-1, -0.028)):
        f = unit(*(N * s * 0.8 + UP * 0.62 - E * 0.2)); scale(k, f"brow{s}", at(152, 183, d * 0.75), E * 0.9 + UP * 0.42, 21, "head", RED, f, 1.42, 0.4)
    k.add("crest", outward(tube([at(140, 182, 0.012), at(166, 164, 0.012), at(196, 150, 0.012)], [15 * Q, 14 * Q, 1 * Q], seg=18, per=7)), GOLD, "head", fuse=False, surface="shell")
    # the scales: braids from the crown, near and far; the throat; the shoulder and arms; the skirt; the tail's flower
    chain(k, "braidA", [(180, 204), (196, 232), (208, 262), (216, 292)], [21, 19, 16, 12], [0.052, 0.054, 0.052, 0.046], "head", (RED, RED, RED, GREY)); chain(k, "braidB", [(190, 176), (214, 190), (234, 212), (248, 238), (256, 266)], [19, 18, 16, 14, 11], [0.03, 0.036, 0.038, 0.034, 0.03], "head", (GREY,)); chain(k, "braidC", [(186, 178), (212, 194), (230, 220), (240, 250)], [18, 17, 14, 11], [-0.02, -0.03, -0.034, -0.032], "head", (GREY,), -N); chain(k, "braidD", [(178, 206), (194, 236), (204, 268)], [20, 17, 13], [-0.035, -0.04, -0.038], "head", (RED,), -N)
    ff = unit(*(N * 0.62 - E * 0.78)); chain(k, "throat", [(149, 244), (147, 272), (147, 300), (152, 328), (166, 354), (186, 378)], [17, 18, 19, 19, 19, 18], [0.012, 0.016, 0.02, 0.026, 0.034, 0.045], "body", (GREY, GREYLT), ff, thick=0.5)
    chain(k, "armRs", [(214, 366), (208, 398), (198, 428)], [22, 23, 24], [0.112, 0.128, 0.135], "armR"); scale(k, "fistR", at(184, 470, 0.146), -UP + E * -0.16, 37, "armR", RED, unit(*(N * 0.97 + UP * 0.1)), 1.24, 0.36); fl = unit(*(N * 0.6 - E * 0.6 + UP * 0.5)); chain(k, "armLs", [(132, 356), (114, 386), (94, 414), (74, 442)], [18, 19, 21, 23], [0.012, 0.018, 0.024, 0.03], "armL", (GREY,), fl)
    chain(k, "skirtR", [(252, 356), (280, 376), (306, 402), (328, 432), (346, 464)], [22, 24, 26, 28, 30], [0.07, 0.078, 0.082, 0.082, 0.078], "body", (GREY,), unit(*(N * 0.95 + UP * 0.25))); chain(k, "skirtL", [(250, 350), (276, 372), (300, 398), (318, 430)], [21, 23, 25, 27], [-0.07, -0.078, -0.08, -0.078], "body", (GREY,), -N)
    chain(k, "spine", [(300, 352), (326, 362), (352, 370), (378, 374), (402, 372), (426, 364)], [16, 15, 14, 13, 12, 11], [-0.01, -0.03, -0.042, -0.05, -0.055, -0.058], "tail", (GREYLT, WHITE), unit(*(N * 0.5 + UP * 0.85)), thick=0.5)
    c0 = (440, 208); PET = (((452, 172), 31, 90), ((484, 188), 28, 40), ((492, 222), 27, -10), ((466, 246), 25, -50), ((422, 238), 34, 215), ((398, 250), 24, 235), ((402, 206), 26, 172), ((416, 178), 24, 130))
    for i, (p, r, a) in enumerate(PET):
        w = E * (p[0] - c0[0]) - UP * (p[1] - c0[1]); scale(k, f"petal{i}", at(p[0], p[1], -0.046 + 0.012 * (i % 3)), w, r, "tail", GREY, unit(*(N * 0.96 + E * 0.18 * ((i % 2) * 2 - 1))), 1.32, 0.26)
    chain(k, "tailend", [(486, 262), (500, 284), (508, 308)], [15, 14, 12], [-0.045, -0.046, -0.048], "tail"); k.add("spur", outward(tube([at(436, 210, -0.03), at(414, 200, -0.026), at(396, 188, -0.024)], [9 * Q, 6 * Q, 0.6 * Q], seg=14, per=5)), WHITE, "tail", fuse=False, surface="shell")
    # the white ruff
    for i, (p, q, r, d, e) in enumerate((((196, 316), (186, 352), 15, 0.052, 0.07), ((210, 316), (208, 358), 17, 0.064, 0.084), ((226, 316), (238, 354), 17, 0.064, 0.082), ((236, 312), (268, 338), 17, 0.054, 0.066), ((236, 302), (278, 308), 16, 0.036, 0.04), ((180, 316), (160, 344), 14, 0.036, 0.046), ((230, 294), (262, 280), 14, 0.02, 0.018), ((232, 304), (268, 322), 16, -0.036, -0.046), ((212, 314), (222, 354), 16, -0.05, -0.066), ((190, 316), (182, 350), 14, -0.04, -0.052))):
        tuft(k, f"ruff{i}", p, q, r, d, "body", e)
    for i, (p, q) in enumerate((((300, 446), (292, 468)), ((316, 450), (314, 472)), ((330, 442), (338, 462)))):
        tuft(k, f"knee{i}", p, q, 12, 0.062, "legR")
    X = lambda P: B.back(P)[0]; b.paint(lambda P: 0.55 * smoothstep(0.0, -0.1, P @ N), GREYDK, on=["trunk", "tail", "leg", "arm", "skull"]); b.paint(lambda P: 0.55 * np.exp(-((X(P)[:, 0] - 288) / 20) ** 2 - ((X(P)[:, 1] - 410) / 22) ** 2) * (P @ N > 0.04), GREYLT, on=["leg"]); b.paint(lambda P: 0.5 * np.exp(-((X(P)[:, 1] - 196) / 8) ** 2), GREYLT, on=["skull"])
    ob = b.build(voxel=0.006, smooth=4, band=0.004, wband=0.035); C.share(ob, "tail", "body", 0.6); C.share(ob, "armR", "body", 0.8); C.share(ob, "armL", "body", 0.8); C.share(ob, "legR", "body", 0.8); C.share(ob, "legL", "body", 0.8); C.share(ob, "head", "body", 0.75)
    EYE = [(-1.0, -0.6), (-0.4, 0.0), (0.3, 0.45), (1.0, 0.75), (0.9, 0.0), (0.4, -0.65), (-0.4, -0.85)]
    def look(u, v):
        c = np.tile(srgb("#F2EFEC"), (len(u), 1)); q = np.hypot((u + 0.02) / 0.46, (v + 0.08) / 0.7); c[q < 1] = srgb("#D03A34"); c[q < 0.44] = srgb(INK); return c
    L_.eyes(b, k, B, [(at(143, 212, 0.016), N - E * 0.3 + UP * 0.02), (at(140, 210, 0.012), -N * 0.6 - E * 0.7 + UP * 0.02)], (0.021, 0.0145), EYE, look, GREY, rimwide=1.24, cut=(0.12, 0.5), shut=1.0, lw=0.24); k.export(out)


if __name__ == "__main__":
    kommoo(*args())
