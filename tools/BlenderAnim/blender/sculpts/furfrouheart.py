# Furfrou in its Heart Trim, and the dog every other trim is clipped from (sculptkit.py):
#   blender --background --factory-startup --python sculpts/furfrouheart.py -- <the export's Furfrou-Heart.glb> <out.glb>
# Sculpted again from nothing, from the two pictures of each trim, on furfrou.py's Board and with its face: the dark
# narrow snout, the blue nose, the heavy blue lid. What a trim changes is everything else, so trim(src, out, name)
# lays one of three coats and then the trim's own pieces:
#   the clipped coat (Heart, Star, Diamond): dark skin under clouds of white fluff at the crown and the breast;
#   the smooth coat with a dark band at the waist (Debutante, Matron, Dandy), each under a hat;
#   the smooth coat whole (La-Reine, Kabuki, Pharaoh), its ears dressed and striped.
# furfroustar.py and the rest are a line each.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, lathe, ring_band, smoothstep, unit, outward, srgb, args, sibling

f_ = sibling("furfrou"); L_ = sibling("latias"); U, C, D, g = L_.U, L_.C, L_.D, L_.g; squash = sibling("hydreigon").squash
WHITE, SHADE, DARK, DARKLT, BLUE, RED, INK = "#EDE9E1", "#C6C0B8", "#4A4144", "#6A5F62", "#4E8AAE", "#CC3038", "#1C181A"
TINT = {"Heart": "#F083B4", "Star": "#54D6EE", "Diamond": "#FAA61E", "Debutante": "#F6E08A", "Matron": "#E495BE", "Dandy": "#84DC2C", "La-Reine": "#78CBE6", "Kabuki": "#EC4A38", "Pharaoh": "#3C8CE4"}
B = f_.B; Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def trim(src, out, name):
    k = Kit(src, coat="fur"); b = k.bird = g.Bird(k); TC = TINT[name]; X = lambda P: B.back(P)[0]
    A = lambda n, s, bone="body", c=WHITE: b.add(n, s, c, bone); J = lambda n, s, bone="body", c=WHITE, m="fur": b.add(n, outward(s), c, bone, fuse=False, surface=m); T = lambda L, R, sg=24: tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=8); LIM = lambda n, L, R, bone="body", c=WHITE: A(n, T(L, R, 28), bone, c)
    ball = lambda n, x, y, d, r, bone="body", c=WHITE, ry=None, rz=None, sub=4: A(n, ell(at(x, y, d), (r * Q, (rz or r) * Q, (ry or r) * Q), sub=sub), bone, c)
    clipped = name in ("Heart", "Star", "Diamond"); banded = name in ("Debutante", "Matron", "Dandy"); leg = DARK if clipped else WHITE

    def cloud(n, x, y, d, rx, ry, rz, r, m, bone="body", c=WHITE):                      # a mass of puffs over an oval
        ball(n, x, y, d, rx, bone, c, ry, rz, 5)
        for i in range(m):
            z = 1 - 2 * (i + 0.5) / m; t = i * 2.39996 + 0.4; q = math.sqrt(1 - z * z); w = r * (0.86 + 0.28 * ((i * 7) % 5) / 4); ball(f"{n}p{i}", x + rx * q * math.cos(t) * 0.92, y - ry * z * 0.92, d + rz * Q * q * math.sin(t) * 0.92, w, bone, c, sub=3)

    def cushion(n, O, c, ex, ey, th, bone, col, m="shell"):                            # a stuffed shape from its outline
        ex, ey = unit(*ex), unit(*ey); nn = np.cross(ex, ey); O = np.array(O, float); q = len(O); V, F = [], []; R = (0.35, 0.62, 0.82, 0.94, 1.0)
        for s in (1, -1):
            o = len(V); V.append(np.array(c) + nn * th * s); [V.append(np.array(c) + (ex * p[0] + ey * p[1]) * f * Q + nn * s * th * math.sqrt(max(0.0, 1 - f ** 2.4)) + nn * s * 0.0006) for f in R for p in O]
            for i in range(q):
                w = (i + 1) % q; G = [[o, o + 1 + i, o + 1 + w]] + [[o + 1 + a * q + i, o + 1 + (a + 1) * q + i, o + 1 + (a + 1) * q + w, o + 1 + a * q + w] for a in range(len(R) - 1)]; F += G if s > 0 else [f[::-1] for f in G]
        o = 1 + 4 * q; h = len(V) // 2; F += [[o + i, h + o + i, h + o + (i + 1) % q, o + (i + 1) % q] for i in range(q)]; J(n, (np.array(V), F), bone, col, m)
    star = lambda r, w=0.5, m=5: [(r * (1 if i % 2 == 0 else w) * math.sin(math.pi * i / m), r * (1 if i % 2 == 0 else w) * math.cos(math.pi * i / m)) for i in range(2 * m)]
    heart = lambda r: [(r * 0.062 * 16 * math.sin(t) ** 3, r * 0.062 * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t) + 1.5)) for t in np.linspace(0, 2 * math.pi, 33)[:-1]]
    diamond = lambda w, h: [(0, h), (w * 0.5, h * 0.45), (w, -h * 0.02), (w * 0.5, -h * 0.5), (0, -h), (-w * 0.5, -h * 0.5), (-w, -h * 0.02), (-w * 0.5, h * 0.45)]
    BROW = (unit(*(E * 0.86 + N * 0.5)), UP * 0.95 + N * -0.18 + E * 0.16); TAILF = (unit(*(E * 0.94 + N * -0.34)), UP * 0.96 + E * 0.24)

    # the face
    A("skull", ell(at(202, 206, 0.0), (43 * Q, 42 * Q, 44 * Q), sub=5), "head", DARK); A("face", T([(188, 222, 0.020), (160, 231, 0.032), (134, 233, 0.040), (122, 232, 0.042)], [31, 21, 13, 9], 26), "head", DARK); J("nose", ell(at(114, 228, 0.044), (13 * Q, 9 * Q, 9 * Q), sub=4), "head", BLUE, "skin"); LIM("neck", [(206, 226, 0.0), (212, 278, 0.0), (230, 330, 0.0)], [28, 34, 46], "head", DARK if name in ("Debutante", "Matron", "Dandy") else WHITE)
    # the legs and paws
    LG = (("legR", [(266, 384, 0.045), (268, 450, 0.060), (264, 498, 0.064), (262, 522, 0.064)], [40, 28, 27, 29]), ("legL", [(214, 390, -0.045), (204, 450, -0.060), (194, 490, -0.060), (190, 508, -0.060)], [36, 26, 24, 26]), ("hindR", [(376, 384, 0.035), (388, 436, 0.055), (402, 486, 0.060), (402, 516, 0.060)], [48, 32, 24, 27]), ("hindL", [(334, 396, -0.050), (338, 450, -0.065), (346, 492, -0.065), (344, 506, -0.065)], [38, 27, 22, 24]))
    for n, P, R in LG:
        LIM(n, P, [r * (0.66 if clipped else 1.0) for r in R], n, TC if name == "Diamond" and n[0] == "h" else leg); x, y, z = P[-1]; r = R[-1]; J("paw" + n, ell(at(x - 7, y + 14, z + 0.018), (r * 0.94 * Q, r * 0.95 * Q, r * 0.5 * Q), sub=4), n, DARK, "skin")
        for i in range(3): J(f"toe{n}{i}", ell(at(x - 7 + (i - 1) * r * 0.60, y + 17, z + 0.018 + r * Q * (0.74 if i == 1 else 0.62)), (r * 0.35 * Q,) * 3, sub=3), n, DARKLT if i == 1 else DARK, "skin")
    def socks(y0, flare, rows=None):                                                   # a sleeve of the trim's colour over each foot
        for n, P, R in LG:
            x, y, z = P[-1]; r = R[-1]; h = y - y0 - (12 if n in ("legL", "hindL") else 0)
            if rows: [ball(f"boot{n}{i}", x + (4, 2, 6)[i % 3], y - h * (1 - i / (rows - 1)) + 2, z - 0.002, r * (1.12, 1.18, 1.36)[i % 3], n, TC, r * 0.62) for i in range(rows)]
            else: LIM("sock" + n, [(x + 6, y - h, z), (x + 4, y - h * 0.4, z), (x + 3, y - 8, z)], [r * 0.98, r * 1.10, r * flare], n, TC)
    # the ears hang from the temples: (x, y) down the near one, its fellow set back and to the left
    def ears(Y, R, c, sway=0.0, flat=0.62):
        sibling("hydreigon").B = B
        for n, x0, d, w in (("earR", 238, 0.074, 1.0), ("earL", 176, -0.062, 0.84)): P = [at(x0 + sway * i + (8 if n == "earR" else -4) * i / len(Y), y + (0 if n == "earR" else 6), d + (0.012 * min(i, 1) if d > 0 else -0.008 * min(i, 1))) for i, y in enumerate(Y)]; A(n, squash(tube(P, [r * w * Q for r in R], seg=26, per=9), P, flat), n, c)
        return ((238, 0.090, "earR", 1.0), (172, -0.072, "earL", 0.84))
    ey = lambda n: [n]

    if clipped:
        LIM("trunk", [(236, 348, 0.0), (300, 366, 0.0), (376, 366, -0.010)], [50, 42, 41], "body", DARK)
        if name == "Heart": cloud("mop", 216, 148, -0.004, 72, 60, 60, 27, 26, "head"); cloud("nape", 262, 238, -0.010, 30, 52, 34, 20, 12, "head"); cloud("breast", 220, 350, 0.0, 66, 56, 62, 24, 24); [cloud(f"rump{s}", 378, 372, 0.048 * s, 27, 27, 20, 13, 10) for s in (1, -1)]
        elif name == "Star":
            cloud("mop", 212, 184, -0.004, 68, 56, 58, 24, 22, "head"); cloud("breast", 218, 344, 0.0, 58, 58, 58, 23, 24)
            for i, (P, R) in enumerate((([(206, 150, 0.0), (238, 104, 0.004), (282, 78, 0.0)], [34, 30, 1]), ([(252, 196, -0.020), (308, 190, -0.024), (366, 186, -0.028)], [38, 24, 1]), ([(248, 220, -0.010), (290, 236, -0.016), (326, 250, -0.020)], [32, 19, 1]), ([(150, 196, 0.020), (128, 156, 0.020), (156, 112, 0.010)], [24, 20, 1]), ([(256, 214, 0.066), (276, 176, 0.074), (246, 124, 0.060)], [22, 22, 1]), ([(192, 146, -0.030), (212, 108, -0.036), (250, 92, -0.040)], [26, 22, 1]))): LIM(f"swept{i}", P, R, "head")
            LIM("croup", [(376, 372, 0.0), (384, 410, 0.010)], [44, 36], "body", DARK)
        else: cloud("mop", 222, 134, -0.004, 58, 66, 54, 25, 26, "head"); cloud("nape", 260, 236, -0.008, 36, 62, 42, 23, 16, "head"); cloud("breast", 224, 356, 0.0, 60, 82, 60, 25, 28); [cloud(f"bun{s}", 248 if s > 0 else 178, 156, 0.056 * s, 20, 24, 14, 13, 7, "head") for s in (1, -1)]; cloud("croup", 358, 376, -0.004, 52, 50, 56, 22, 28, "body", TC)
        ears([196, 248, 306, 344], [18, 25, 29, 25], DARK); J("tail", T([(384, 350, -0.010), (394, 324, -0.010), (396, 296, -0.010)], [10, 7, 6], 14), "tail", DARK, "skin")
        c_ = at(398, 262, -0.010); bc = at(166, 198, 0.074)
        if name == "Heart": cushion("tailh", heart(50), c_, *TAILF, 0.032, "tail", TC); cushion("browh", heart(31), bc, *BROW, 0.020, "head", TC); socks(470, 1.3, 3)
        elif name == "Star": cushion("tails", star(54, 0.52), c_ + UP * 0.004, *TAILF, 0.026, "tail", TC); cushion("brows", star(38, 0.52), at(168, 206, 0.056), *BROW, 0.020, "head", TC); socks(468, 1.3, 4); [ball(f"roll{n}{i}", x0 + 8 * w, 318 + 17 * i + (0 if d > 0 else 6), d, 35 * w, n, TC, 11, 26) for x0, d, n, w in ((238, 0.084, "earR", 1.0), (172, -0.072, "earL", 0.84)) for i in range(3)]
        else:
            cushion("taild", diamond(33, 52), c_, *TAILF, 0.026, "tail", TC); cushion("browd", diamond(24, 40), at(176, 192, 0.054), *BROW, 0.018, "head", TC)
            for n, P, R in LG[2:]: [cloud(f"fluff{n}{i}", x + 2, y, z, r, r * 0.86, r * 0.9, 12, 9, n, TC) for i, ((x, y, z), r) in enumerate((((380, 420, 0.050) if n == "hindR" else (338, 420, -0.060), 30), ((396, 462, 0.058) if n == "hindR" else (346, 462, -0.065), 25), ((406, 504, 0.056) if n == "hindR" else (350, 494, -0.066), 27)))]
    else:
        LIM("trunk", [(232, 342, 0.0), (296, 356, 0.0), (344, 362, -0.004), (384, 372, -0.012)], [64, 57, 48, 52] if banded else [62, 54, 50, 50]); LIM("bosom", [(222, 312, 0.0), (228, 380, 0.0)], [48, 56])
        if banded: J("waist", ring_band(at(345, 361, -0.004), unit(*(E * 0.99 - UP * 0.10)), 52.5 * Q, 0.040, thick=0.006), "body", DARK, "skin")
    bib = lambda O, s=1.2, back=-0.055: (lambda P: smoothstep(s, -s, U.apart(X(P), O)) * (P @ N > back))
    if name == "Debutante":
        ax = unit(*(UP * 0.93 + E * 0.33 - N * 0.10)); hc = np.array(at(222, 146, 0.0)); J("brim", lathe(hc, ax, [(0, -3 * Q), (90 * Q, -5 * Q), (150 * Q, -12 * Q), (156 * Q, -8 * Q), (152 * Q, -3 * Q), (90 * Q, 5 * Q), (0, 8 * Q)], seg=60), "head", WHITE, "cloth"); J("dome", lathe(hc, ax, [(0, 0), (64 * Q, 0), (63 * Q, 18 * Q), (52 * Q, 42 * Q), (30 * Q, 56 * Q), (0, 61 * Q)], seg=48), "head", WHITE, "cloth"); J("ribbon", lathe(hc, ax, [(0, 3 * Q), (66.5 * Q, 3 * Q), (66 * Q, 16 * Q), (0, 17 * Q)], seg=48), "head", TC, "cloth")
        for i, (x, y, d, ang) in enumerate(((236, 110, 0.082, 1.25), (292, 122, 0.078, 0.35))): e1 = unit(*(E * math.cos(ang) + UP * math.sin(ang))); e2 = np.cross(N, e1); cushion(f"bow{i}", [(-4, 6), (18, 22), (48, 27), (62, 10), (60, -14), (44, -26), (16, -20), (-4, -6)], np.array(at(262, 146, 0.084)), e1, e2, 0.020, "head", TC, "cloth")
        ball("knot", 262, 142, 0.088, 11, "head", TC)
        for x0, d, n, w in ((254, 0.080, "earR", 1.0), (180, -0.066, "earL", 0.88)):
            [ball(f"curl{n}{i}", x0 + i, y, d, r * w, n, WHITE, h) for i, (y, r, h) in enumerate(((188, 22, 17), (212, 25, 17), (240, 28, 19), (272, 32, 21), (308, 37, 24)))]; ball(f"bell{n}", x0 + 5, 348, d, 44 * w, n, TC, 34); [J(f"fr{n}{i}", T([(x0 + 5 + 17 * j * w, 364, d + 0.004 * (1 - abs(j)) * 3), (x0 + 5 + 22 * j * w, 392, d + 0.012 * (1 - abs(j))), (x0 + 5 + 30 * j * w, 424 - 6 * abs(j), d)], [15, 14, 1], 14), n, TC) for i, j in enumerate((-1, 0, 1))]
        LIM("collar", [(212, 262, 0.0), (216, 284, 0.0)], [34, 40], "head", TC); b.paint(bib([(172, 270), (252, 262), (292, 300), (286, 340), (262, 390), (236, 344), (212, 392), (190, 350)]), TC, on=["neck", "trunk", "bosom"]); socks(468, 1.42); cushion("tailp", [(-6, -62), (22, -48), (40, -10), (38, 30), (16, 62), (-10, 54), (-34, 22), (-40, -18), (-28, -48)], at(436, 292, -0.010), *TAILF, 0.050, "tail", TC, "fur"); ball("tailb", 414, 346, -0.010, 18, "tail", TC)
    elif name == "Matron":
        A("cap", ell(at(196, 134, -0.004), (66 * Q, 58 * Q, 56 * Q), sub=5), "head", TC); J("peak", ell(at(136, 142, 0.026), (62 * Q, 52 * Q, 13 * Q), rot=(0, 24, 0), sub=5), "head", TC, "cloth"); LIM("caul", [(224, 126, -0.010), (250, 176, -0.010)], [50, 36], "head")
        for i, (x, y, d, r) in enumerate(((236, 176, 0.074, 33), (274, 134, 0.052, 31), (252, 100, 0.0, 28), (276, 128, -0.050, 28), (176, 176, -0.066, 28))): J(f"pom{i}", ell(at(x, y, d), (r * Q,) * 3, sub=5), "head", WHITE)
        for x0, d, n, w in ears([200, 260, 320, 366], [22, 31, 38, 41], WHITE): J("cuffe" + n, ell(at(x0 + 7, 368 + (0 if d > 0 else 6), d), (42 * w * Q, 28 * w * Q, 17 * Q), sub=4), n, TC); [J(f"lobe{n}{i}", T([(x0 + 7 + 15 * j * w, 374, d), (x0 + 7 + 26 * j * w, 398, d + 0.006), (x0 + 7 + 30 * j * w, 414 - 4 * abs(j), d + 0.004)], [13, 15, 13], 14), n, TC) for i, j in enumerate((-1, 0, 1))]
        LIM("collar", [(212, 258, 0.0), (216, 282, 0.0)], [34, 40], "head", TC); b.paint(bib([(168, 266), (252, 258), (290, 278), (304, 308), (290, 336), (264, 330), (252, 366), (222, 392), (190, 376), (172, 330)]), TC, on=["neck", "trunk", "bosom"]); socks(462, 1.30)
        for n, P, R in LG: x, y, z = P[-1]; [J(f"plume{n}{i}", T([(x + 14, y - 22 + 16 * i, z - 0.010), (x + 34, y - 38 + 24 * i, z - 0.012), (x + 56 - 12 * i, y - 60 + 40 * i, z - 0.012)], [10, 15 - 2 * i, 3], 14), n, TC) for i in range(3)]
        J("tail", ell(at(410, 288, -0.010), (52 * Q,) * 3, sub=5), "tail", TC); J("tails", T([(388, 348, -0.010), (398, 328, -0.010)], [10, 10], 12), "tail", TC)
    elif name == "Dandy":
        ax = unit(*(UP * 0.98 + E * 0.10 - N * 0.12)); hc = np.array(at(214, 172, 0.0)); J("brim", lathe(hc, ax, [(0, -4 * Q), (80 * Q, -4 * Q), (112 * Q, 6 * Q), (118 * Q, 13 * Q), (113 * Q, 16 * Q), (80 * Q, 6 * Q), (0, 6 * Q)], seg=60), "head", WHITE, "cloth"); J("crown", lathe(hc, ax, [(0, 0), (64 * Q, 0), (62 * Q, 36 * Q), (66 * Q, 72 * Q), (74 * Q, 98 * Q), (68 * Q, 102 * Q), (0, 100 * Q)], seg=52), "head", WHITE, "cloth"); J("band", lathe(hc, ax, [(0, 5 * Q), (67 * Q, 5 * Q), (65.5 * Q, 19 * Q), (0, 20 * Q)], seg=52), "head", TC, "cloth")
        J("moon", T([(178, 182, 0.076), (160, 188, 0.080), (158, 206, 0.082), (172, 218, 0.082)], [2, 10, 11, 2], 14), "head", TC, "shell")
        for x0, d, n, w in ears([198, 256, 316, 364], [20, 29, 35, 37], WHITE): J("cuffe" + n, lathe(at(x0 + 8, 388 + (0 if d > 0 else 6), d), UP, [(0, -34 * Q), (30 * w * Q, -34 * Q), (24 * w * Q, -12 * Q), (39 * w * Q, -8 * Q), (41 * w * Q, 24 * Q), (0, 26 * Q)], seg=36), n, TC, "cloth")
        LIM("collar", [(208, 258, 0.0), (214, 280, 0.0)], [34, 39], "head", TC); b.paint(bib([(176, 268), (226, 264), (240, 300), (254, 380), (228, 414), (198, 374), (194, 320), (180, 300)]), TC, on=["neck", "trunk", "bosom"]); socks(478, 1.34); d_ = unit(*(E * 0.36 + UP * 0.93)); J("tail", lathe(at(420, 288, -0.010), d_, [(0, -54 * Q), (36 * Q, -52 * Q), (38 * Q, -44 * Q), (25 * Q, -6 * Q), (25 * Q, 16 * Q), (33 * Q, 50 * Q), (30 * Q, 54 * Q), (0, 52 * Q)], seg=40), "tail", TC, "cloth")
    elif name == "La-Reine":
        A("mop", ell(at(222, 142, -0.004), (76 * Q, 70 * Q, 74 * Q), sub=5), "head"); LIM("napew", [(250, 190, -0.006), (250, 250, -0.006)], [50, 44], "head"); ball("puff", 172, 194, 0.036, 25, "head"); ball("puffb", 194, 188, 0.052, 19, "head"); LIM("horn", [(172, 146, 0.030), (146, 132, 0.036), (132, 104, 0.036)], [27, 33, 24], "head", TC); ball("hornb", 154, 166, 0.040, 17, "head", TC)
        ears([198, 250, 300, 344], [22, 31, 37, 36], WHITE, 3.0, 0.78)
        for x0, d, n, w in ((254, 0.088, "earR", 1.0), (180, -0.072, "earL", 0.84)): ball(f"roll{n}", x0 + 2, 362, d, 38 * w, n, TC, 20); ball(f"rolb{n}", x0 + 6, 384, d, 29 * w, n, TC, 14); J(f"wisp{n}", T([(x0 + 6, 390, d), (x0 + 12, 408, d + 0.004), (x0 + 2, 422, d)], [15, 9, 0.9], 14), n, TC)
        el = ["earR", "earL"]; b.paint(lambda P: smoothstep(-1.6, 1.6, X(P)[:, 1] + 0.42 * (X(P)[:, 0] - 246) - 292), TC, on=el); b.paint(lambda P: sum(smoothstep(4.6, 2.6, np.abs(X(P)[:, 1] + 0.42 * (X(P)[:, 0] - 246) - y)) for y in (222, 262, 302, 342)), DARK, on=el); b.paint(bib([(178, 254), (218, 254), (222, 320), (204, 330), (190, 300)]), TC, on=["neck", "bosom", "trunk"]); socks(488, 1.30); J("tail", ell(at(412, 252, -0.010), (42 * Q, 42 * Q, 54 * Q), sub=5), "tail", TC); ball("tailk", 398, 326, -0.012, 21, "tail", TC); J("tails", T([(400, 322, -0.012), (406, 296, -0.010)], [12, 17], 14), "tail", TC)
    elif name == "Kabuki":
        A("wig", ell(at(194, 156, 0.0), (64 * Q, 60 * Q, 54 * Q), sub=5), "head", TC); [J(f"knot{i}", T([(150 + 9 * i, 116, 0.030), ((150 + 9 * i + u) / 2, 98, 0.034), (u, v, 0.034)], [7, 10, 13], 5), "head", TC, "cloth") for i, (u, v) in enumerate(((132, 82), (160, 84)))]; [J(f"bang{i}", T([(x, 164, d), (x - 3, 184, d + 0.012), (x - 6, 206, d + 0.012)], [17, 16, 1], 14), "head", TC) for i, (x, d) in enumerate(((150, 0.030), (170, 0.054), (194, 0.074), (216, 0.082)))]
        for s in (1, -1): J(f"side{s}", T([(216, 156, 0.060 * s), (244, 178, 0.074 * s), (268, 206, 0.072 * s)], [26, 26, 2], 16), "head", TC)
        LIM("mane", [(196, 116, -0.004), (250, 124, -0.006), (296, 156, -0.008)], [50, 58, 38], "head"); J("manet", T([(262, 128, -0.006), (310, 150, -0.008), (346, 162, -0.008)], [44, 32, 2], 20), "head", WHITE); J("maneu", T([(256, 172, -0.006), (290, 192, -0.008), (300, 212, -0.008)], [36, 26, 2], 18), "head", WHITE)
        ears([196, 254, 320, 372, 420], [22, 33, 37, 28, 1], WHITE); el = ["earR", "earL"]; b.paint(lambda P: smoothstep(1.6, -1.6, X(P)[:, 1] + 0.55 * (X(P)[:, 0] - 240) - 312), TC, on=el); b.paint(lambda P: sum(smoothstep(4.6, 2.6, np.abs(X(P)[:, 1] + 0.75 * (X(P)[:, 0] - 240) - y)) for y in (258, 308, 356)), DARK, on=el)
        [cushion(f"jabot{i}", [(-22, 12), (22, 12), (26, -20), (8, -14), (0, -24), (-10, -14), (-26, -18)], at(188 + 3 * i, 262 + 30 * i, 0.060 + 0.010 * i), unit(*(E * 0.8 + N * 0.55)), UP, 0.014, "head", WHITE, "cloth") for i in range(3)]
        socks(446, 1.30); b.paint(lambda P: sum(smoothstep(2.8, 1.4, np.abs(X(P)[:, 1] - y)) for y in (470, 492)) * (X(P)[:, 1] > 450), DARK, on=["sock"]); [J(f"fan{i}", outward(squash(T([(392, 340, d), ((392 + u) / 2, (340 + v) / 2, d), (u, v, d)], [7, 18, 22], 4), [at(392, 340, d), at((392 + u) / 2, (340 + v) / 2, d), at(u, v, d)], 0.5)), "tail", TC, "cloth") for i, (u, v, d) in enumerate(((362, 254, 0.002), (402, 208, -0.010), (440, 230, -0.022), (446, 286, -0.030)))]
    elif name == "Pharaoh":
        A("mitre", ell(at(212, 146, -0.004), (62 * Q, 64 * Q, 58 * Q), sub=5), "head"); LIM("mitreb", [(196, 106, -0.004), (240, 112, -0.004), (276, 160, -0.006), (262, 200, -0.006)], [36, 42, 36, 40], "head"); LIM("scroll", [(172, 196, 0.044), (156, 168, 0.040), (154, 134, 0.038)], [21, 13, 30], "head", TC); ball("bead", 172, 200, 0.046, 23, "head", TC)
        hd = ["mitre", "mitreb"]; b.paint(lambda P: sum(smoothstep(1.4, -1.4, np.abs(X(P)[:, 1] - y - 0.03 * (X(P)[:, 0] - 200)) - np.interp(X(P)[:, 0], [160, 300], [11, 3])) for y in (112, 158)), TC, on=hd)
        ears([200, 262, 326, 374, 412], [22, 32, 39, 35, 14], WHITE); el = ["earR", "earL"]; b.paint(lambda P: smoothstep(-1.4, 1.4, X(P)[:, 1] - 330), TC, on=el); b.paint(lambda P: sum(smoothstep(1.12, 0.92, np.hypot((X(P)[:, 0] - (247 if y > 0 else 0)) / 25, (X(P)[:, 1] - y) / 6)) for y in (246, 284, 326, 372)) * (P @ N > 0.04), DARK, on=["earR"]); b.paint(lambda P: sum(smoothstep(1.12, 0.92, np.hypot((X(P)[:, 0] - 168) / 21, (X(P)[:, 1] - y) / 6)) for y in (252, 290, 332, 376)) * (P @ N < -0.02), DARK, on=["earL"])
        b.paint(bib([(170, 246), (222, 250), (246, 300), (256, 372), (222, 394), (184, 380), (172, 330)]), TC, on=["neck", "bosom", "trunk"]); socks(448, 1.30); b.paint(lambda P: smoothstep(1.4, -1.4, np.abs(X(P)[:, 1] - np.where(P @ N < 0, 474, 482)) - 9), WHITE, on=["sock"]); ball("tailk", 394, 334, -0.012, 20, "tail", TC); LIM("tails", [(394, 330, -0.012), (392, 300, -0.010), (400, 262, -0.010)], [13, 15, 36], "tail", TC); ball("tailc", 402, 252, -0.010, 37, "tail", TC, 44)
    b.paint(lambda P: 0.60 * smoothstep(0.0, -0.12, P @ N), SHADE, on=["trunk", "bosom", "leg", "hind", "neck"] if not clipped else ["breast", "nape"]); b.paint(lambda P: smoothstep(1.08, 0.94, np.hypot((X(P)[:, 0] - 193) / 25, (X(P)[:, 1] - 206) / 14)) * (P @ N > 0.0), BLUE, on=["skull", "face", "mop", "wig", "mitre", "cap", "puff"]); J("lash", T([(196, 200, 0.066), (218, 198, 0.076), (240, 188, 0.078)], [6, 7, 0.9], 12), "head", BLUE, "skin")
    ob = b.build(voxel=0.0064, smooth=4, band=0.003, wband=0.036); [C.share(ob, t, "body", 0.85) for t in ("legR", "legL", "hindR", "hindL")]
    EYE = [(-1.0, -0.3), (-0.4, 0.2), (0.3, 0.45), (1.0, 0.55), (0.95, -0.1), (0.4, -0.75), (-0.4, -0.75)]
    def look(u, v):
        c = np.tile(srgb("#F6F2F0"), (len(u), 1)); q = np.hypot((u + 0.02) / 0.46, (v + 0.12) / 0.62); c[q < 1] = srgb(RED); c[q < 0.4] = srgb(INK); return c
    L_.eyes(b, k, B, [(at(192, 219, 0.02), N - E * 0.30 + UP * 0.08), (at(182, 219, 0.015), -N * 0.42 - E * 0.88 + UP * 0.12)], (0.0255, 0.0175), EYE, look, BLUE, rimwide=1.12, cut=(0.12, 0.5), shut=1.0, lw=0.24); k.export(out)


if __name__ == "__main__":
    trim(*args(), "Heart")
