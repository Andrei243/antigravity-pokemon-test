# Hawlucha (No. 701) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/hawlucha.py -- <the export's Hawlucha.glb> <out.glb>
# From its two pictures: a small hawk of a wrestler leaping from the top rope. A green mask with an orange ring round a
# fierce eye, two orange plumes, a red beak and a ragged white beard; red shoulders that run out into two flung arms, and
# under them wings of long green feathers spread like a cape; a white barrel of a chest, a fringed belt, white breeches
# tucked up, yellow feet. Laid out in the picture's pixels on latias.py's foreshortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, painted = L_.U, L_.C, L_.D, L_.g, L_.painted; squash = sibling("hydreigon").squash
GREEN, GREENLT, GREENDK, RED, REDLT, REDDK, WHITE, WHITEDK, ORANGE, YELLOW, YELLOWDK, MOUTH, INK = "#3C9C7C", "#66C2A0", "#226450", "#CC3A34", "#E66A5C", "#8C2224", "#F2F0EC", "#C2C2CC", "#F08A30", "#F2CE4C", "#C49A24", "#94404A", "#15161A"
B = L_.Short(250, 470, 0.0017, 0.82); Q = B.q; at = B.at


def feather(k, name, L, R, d, bone, base=GREEN, end=GREENLT, flat=0.36, surface="fur"):
    sibling("hydreigon").B = B; P = [at(x, y, e) for (x, y), e in zip(L, d if hasattr(d, "__len__") else [d] * len(L))]; V, F = outward(squash(tube(P, [r * Q for r in R], seg=18, per=7), P, flat)); S = np.array(C.spline(P, per=20)); i = np.argmin(((V[:, None] - S[None]) ** 2).sum(2), 1); t = i / (len(S) - 1); o = (V - S[i]) @ np.array([0, 0, 1.0]); c = srgb(base) + (srgb(end) - srgb(base)) * smoothstep(-0.2, 1.0, o / (np.abs(o).max() + 1e-9))[:, None] * 0.7; k.bird.add(name, (V, F), None, bone, tint=c, fuse=False, surface=surface)


def hawlucha(src, out):
    k = Kit(src, coat="fur"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=WHITE: b.add(n, s, c, bone)
    A("chest", tube([at(222, 236, 0.0), at(220, 290, 0.0), at(214, 340, 0.0), at(212, 384, 0.0)], [44 * Q, 57 * Q, 44 * Q, 42 * Q], seg=34, per=8))
    # the breeches and feet: the far knee down, the near one drawn up
    A("legL", tube([at(196, 388, -0.01), at(178, 414, 0.0), at(172, 436, 0.004)], [35 * Q, 30 * Q, 21 * Q], seg=24, per=8), "legL"); A("legR", tube([at(230, 384, 0.03), at(266, 396, 0.06), at(292, 398, 0.066)], [37 * Q, 33 * Q, 22 * Q], seg=24, per=8), "legR")
    for n, P, d, T in (("legL", [(176, 440), (200, 446)], (-0.02, -0.035), ((16, -10), (20, 4), (10, 14))), ("legR", [(298, 398), (332, 404)], (0.062, 0.06), ((22, 0), (18, 13), (4, 18)))):
        A("shank" + n, tube([at(*p, e) for p, e in zip(P, d)], [12 * Q, 11 * Q], seg=16), n, YELLOW)
        for i, (x, y) in enumerate(T):
            p = P[-1]; k.add(f"toe{n}{i}", outward(tube([at(*p, d[-1]), at(p[0] + x * 0.7, p[1] + y * 0.6, d[-1] + 0.008), at(p[0] + x * 1.25, p[1] + y * 1.25, d[-1] + 0.008)], [9.5 * Q, 8 * Q, 1.5 * Q], seg=14, per=6)), YELLOW, n, fuse=False, surface="skin")
    # the red shoulders and arms, hands of three yellow talons
    A("yoke", tube([at(172, 268, 0.012), at(220, 256, 0.022), at(276, 246, 0.022)], [27 * Q, 36 * Q, 28 * Q], seg=26, per=8), c=RED); A("armR", tube([at(270, 244, 0.022), at(332, 238, 0.012), at(388, 244, 0.0), at(424, 248, 0.0)], [28 * Q, 21 * Q, 16 * Q, 17 * Q], seg=22, per=8), "wingR", RED); A("armL", tube([at(178, 272, 0.0), at(138, 292, -0.02), at(96, 306, -0.03), at(74, 314, -0.03)], [25 * Q, 17 * Q, 14 * Q, 16 * Q], seg=20, per=8), "wingL", RED)
    for n, h, d, T in (("wingR", (430, 249), 0.0, ((-8, -30, 0.02), (30, -10, 0.02), (28, 16, 0.02), (-8, 30, 0.02))), ("wingL", (70, 315), -0.03, ((-6, -26, 0.02), (-30, -4, 0.02), (-20, 22, 0.02)))):
        for i, (x, y, z) in enumerate(T):
            k.add(f"talon{n}{i}", outward(tube([at(*h, d), at(h[0] + x * 0.62, h[1] + y * 0.62, d + z), at(h[0] + x, h[1] + y, d + z * 0.8)], [11 * Q, 10 * Q, 5.5 * Q], seg=14, per=6)), RED if i == 9 else YELLOW, n, fuse=False, surface="skin")
    # the wings: long feathers fanned from the arm, the longest along the leading red one
    FR = (([(404, 250), (450, 280), (486, 304), (522, 330)], [14, 20, 17, 1]), ([(386, 252), (432, 296), (474, 330), (512, 366)], [14, 25, 22, 1]), ([(362, 250), (400, 302), (432, 346), (462, 388)], [15, 26, 23, 1]), ([(336, 250), (362, 304), (386, 348), (406, 390)], [15, 26, 23, 1]), ([(310, 250), (326, 298), (342, 336), (356, 372)], [15, 25, 21, 1]), ([(286, 256), (294, 296), (306, 328), (318, 354)], [15, 23, 18, 1]))
    for i, (L, R) in enumerate(FR):
        feather(k, f"wR{i}", L, R, [0.0, -0.012 - 0.005 * i, -0.016 - 0.006 * i, -0.02 - 0.006 * i], "wingR", GREEN if i % 2 == 0 else "#348C70")
    feather(k, "leadR", [(420, 250), (460, 280), (494, 304), (524, 330)], [10, 9, 7, 1], [0.004, 0.0, -0.004, -0.008], "wingR", RED, REDLT, 0.7)
    FL = (([(80, 314), (66, 346), (60, 372), (56, 404)], [11, 19, 16, 1]), ([(92, 312), (88, 354), (92, 388), (100, 424)], [12, 22, 19, 1]), ([(112, 306), (116, 352), (126, 384), (138, 416)], [13, 23, 20, 1]), ([(134, 300), (144, 340), (156, 368), (166, 396)], [13, 22, 18, 1]))
    for i, (L, R) in enumerate(FL):
        feather(k, f"wL{i}", L, R, [-0.03, -0.042 - 0.004 * i, -0.046 - 0.004 * i, -0.048 - 0.004 * i], "wingL", GREEN if i % 2 == 0 else "#348C70")
    feather(k, "leadL", [(72, 318), (56, 350), (50, 376), (47, 402)], [9, 8, 6, 1], [-0.026, -0.032, -0.036, -0.04], "wingL", RED, REDLT, 0.7); feather(k, "cape", [(276, 262), (290, 320), (284, 380), (296, 440)], [16, 27, 23, 1], [-0.03, -0.055, -0.065, -0.07], "body", "#348C70", GREEN, 0.4)
    # the head: a round mask thrust forward, the beak, plumes, beard
    A("skull", ell(at(220, 184, 0.03), (63 * Q, 56 * Q, 58 * Q), rot=(0, -10, 0), sub=5), "head", GREEN); A("face", tube([at(196, 190, 0.045), at(160, 192, 0.062), at(144, 188, 0.068)], [44 * Q, 29 * Q, 18 * Q], seg=28, per=8), "head", GREEN); A("beard", tube([at(204, 222, 0.045), at(178, 222, 0.062)], [32 * Q, 25 * Q], seg=24), "head", WHITE)
    b.add("gape", ell(at(172, 217, 0.105), (15 * Q, 14 * Q, 11 * Q), rot=(0, 22, 0)), MOUTH, "head", carve=True)
    k.add("beak", outward(tube([at(156, 178, 0.068), at(138, 176, 0.076), at(127, 186, 0.08), at(126, 198, 0.08)], [19 * Q, 17 * Q, 11 * Q, 1.5 * Q], seg=20, per=8)), RED, "head", fuse=False, surface="shell")
    for i, (L, d) in enumerate((([(252, 140), (276, 118), (304, 108)], 0.03), ([(256, 146), (290, 136), (326, 144)], 0.045), ([(248, 136), (264, 112), (282, 92)], 0.008))):
        feather(k, f"plume{i}", L, [9, 15, 1], d, "head", ORANGE, "#FAB060", 0.6)
    for i, (p, q, r, d) in enumerate((((184, 232), (174, 268), 17, 0.082), ((202, 234), (202, 284), 19, 0.084), ((222, 234), (232, 274), 18, 0.078))):
        feather(k, f"goatee{i}", [p, ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2), q], [r, r * 0.8, 1], d, "head", WHITE, WHITE, 0.32)
    # the fringe of the belt
    for i in range(11):
        a = math.radians(-100 + 200 * i / 10); x, z = 213 + 46 * math.sin(a), 0.006 + 46 * Q * math.cos(a); L = 30 + 9 * (i % 2); feather(k, f"fringe{i}", [(x, 366), (x + 5 * math.sin(a), 366 + L * 0.5), (x + 13 * math.sin(a), 366 + L)], [12, 10, 1], [z * 0.93, z, z + 0.008 * math.cos(a)], "body", WHITE, WHITE, 0.55)
    # colour: the red bib with its points, the orange line and the cheek's tongue of red
    X = lambda P: B.back(P)[0]; zig = lambda x: 300 + 9 * (2 * np.abs(((x - 170) / 30) % 1 - 0.5) * 2 - 1); b.paint(lambda P: smoothstep(2, -2, X(P)[:, 1] - np.where(P @ B.N > 0.0, zig(X(P)[:, 0]), 306)), RED, on=["chest", "yoke", "arm"]); b.paint(lambda P: 0.55 * smoothstep(0.0, -0.09, P @ B.N), REDDK, on=["yoke", "arm"]); b.paint(lambda P: 0.55 * smoothstep(0.0, -0.09, P @ B.N) * (X(P)[:, 1] > 306), WHITEDK, on=["chest", "leg"]); b.paint(lambda P: 0.55 * smoothstep(0.02, -0.07, P @ B.N), GREENDK, on=["skull", "face"]); b.paint(lambda P: 0.55 * np.exp(-((X(P)[:, 1] - 142) / 12) ** 2) * (P @ B.N > 0.02), GREENLT, on=["skull"])
    b.paint(lambda P: smoothstep(-2, 2, X(P)[:, 1] - np.interp(X(P)[:, 0], [130, 160, 200, 226, 270], [196, 197, 206, 226, 250])) * (X(P)[:, 0] < 240), WHITE, on=["skull", "face"]); b.paint(painted(B, [(238, 250), (262, 196), (270, 222), (278, 226), (268, 254)], ease=False), RED, on=["skull"]); b.paint(lambda P: smoothstep(236, 242, X(P)[:, 1]) * (X(P)[:, 0] > 226), RED, on=["skull"])
    b.paint(lambda P: smoothstep(1.06, 0.96, np.hypot((X(P)[:, 0] - 213) / 36, (X(P)[:, 1] - 169) / 30)) * (np.abs(P @ B.N - 0.03) > 0.02), ORANGE, on=["skull", "face"])
    ob = b.build(voxel=0.006, smooth=4, band=0.004, wband=0.035); C.share(ob, "wingR", "body", 0.8); C.share(ob, "wingL", "body", 0.8); C.share(ob, "legR", "body", 0.8); C.share(ob, "legL", "body", 0.8)
    EYE = [(-1.0, -0.2), (-0.6, 0.5), (0.2, 0.85), (1.0, 0.95), (1.0, 0.1), (0.6, -0.75), (-0.4, -0.85)]
    def look(u, v):
        c = np.tile(srgb(INK), (len(u), 1)); q = np.hypot((u + 0.26) / 0.62, (v + 0.02) / 0.86); c[q < 1] = srgb("#F4D23C"); c[np.hypot((u + 0.3) / 0.13, (v + 0.02) / 0.5) < 1] = srgb(INK); return c
    L_.eyes(b, k, B, [(at(219, 169, 0.03), B.N * s - unit(*B.E) * 0.26 + np.array([0, 0, 0.12])) for s in (1, -1)], (0.0345, 0.028), EYE, look, ORANGE, rimwide=1.06, cut=(0.12, 0.5), shut=1.0, lw=0.22); k.export(out)


if __name__ == "__main__":
    hawlucha(*args())
