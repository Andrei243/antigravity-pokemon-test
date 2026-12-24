# Tyrogue (No. 236) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/tyrogue.py -- <the export's Tyrogue.glb> <out.glb>
# From its two pictures: a street fighter not yet ten. Down in a crouch with its open hands before it, one leg thrown out
# behind; a round lilac head too big for it, three blunt horns, an old scowl; bandaged waist and brown trunks and shoes.
# In the picture's pixels (560) on latias.py's shortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
LILAC, LILACLT, LILACDK, BROWN, BROWNLT, BROWNDK, WRAP, GOLD, WHITE, INK = "#CCAED2", "#EAD8EE", "#8E6E98", "#8E5A38", "#B47E54", "#5E3820", "#EEEAE4", "#EEB038", "#FCFCFA", "#17131A"
B = L_.Short(280, 548, 0.00185, 0.84); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def tyrogue(src, out):
    k = Kit(src, coat="skin"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=LILAC: b.add(n, s, c, bone); T = lambda L, R, sg=28: tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=9); J = lambda n, s, bone, c, m="skin": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    A("head", ell(at(230, 284, 0.02), (104 * Q, 98 * Q, 100 * Q), sub=5), "head"); A("jaw", ell(at(208, 330, 0.045), (74 * Q, 66 * Q, 52 * Q), sub=5), "head")
    for i, (L, R) in enumerate((([(196, 208, 0.02), (190, 176, 0.022), (188, 148, 0.022)], (30, 21, 18)), ([(248, 200, -0.01), (246, 180, -0.012), (244, 160, -0.012)], (24, 16, 13)), ([(158, 256, 0.075), (146, 228, 0.105), (142, 206, 0.115)], (26, 18, 13)))):
        A(f"horn{i}", T(L, R), "head")
    A("chest", T([(276, 350, 0.01), (312, 364, 0.0), (340, 366, -0.006)], [44, 42, 40])); J("band", T([(330, 364, -0.004), (352, 366, -0.008)], [46, 46], 34), "body", WRAP, "cloth"); A("trunks", T([(356, 368, -0.01), (386, 374, -0.012), (396, 382, -0.012)], [46, 50, 46]), c=BROWN)
    A("thighR", T([(392, 384, -0.02), (412, 410, -0.03)], [42, 32]), "legR", BROWN); A("shinR", T([(412, 408, -0.03), (446, 436, -0.045), (460, 470, -0.05), (460, 494, -0.05)], [24, 18, 14, 14]), "legR"); A("shoeR", ell(at(460, 512, -0.045), (40 * Q, 44 * Q, 36 * Q), sub=5), "legR", BROWN)
    A("thighL", T([(352, 384, 0.02), (306, 406, 0.045)], [38, 30]), "legL", BROWN); A("shinL", T([(306, 406, 0.045), (274, 440, 0.05), (264, 476, 0.04), (262, 502, 0.035)], [24, 19, 15, 15]), "legL"); A("shoeL", T([(270, 520, 0.035), (238, 524, 0.05), (206, 528, 0.062)], [27, 26, 20]), "legL", BROWN)
    # the open hands
    A("armR", T([(312, 366, 0.05), (326, 412, 0.09), (296, 442, 0.13), (258, 456, 0.15)], [21, 17, 15, 15]), "armR"); A("armL", T([(236, 372, 0.0), (206, 404, 0.02), (172, 434, 0.05), (146, 450, 0.06)], [18, 15, 14, 14]), "armL")
    for t, p, d, FG in (("R", (244, 458), 0.155, ((218, 398), (188, 462), (228, 510))), ("L", (138, 452), 0.065, ((134, 390), (74, 450), (106, 520)))):
        A("palm" + t, ell(at(*p, d), (21 * Q, 17 * Q, 21 * Q)), "arm" + t)
        for i, (x, y) in enumerate(FG):
            m = ((p[0] + x) / 2, (p[1] + y) / 2); A(f"finger{t}{i}", T([(*p, d), (m[0] + (6 if i == 0 else 0), m[1] - 3, d + 0.012), (x, y, d + 0.012)], [15, 12.5, 11], 20), "arm" + t)
    for n, L, r, bn in (("R", [(296, 442, 0.13), (270, 453, 0.144)], 18.5, "armR"), ("L", [(182, 426, 0.043), (160, 442, 0.054)], 17, "armL")):
        J("wrap" + n, T(L, [r, r], 24), bn, WRAP, "cloth")
    X = lambda P: B.back(P)[0]; dep = lambda P: P @ N; b.paint(lambda P: 0.45 * smoothstep(0.02, -0.16, dep(P)), LILACDK, on=["head", "jaw", "horn", "chest"]); b.paint(lambda P: 0.4 * smoothstep(336, 384, X(P)[:, 1]), LILACDK, on=["jaw", "head"]); b.paint(lambda P: 0.55 * np.exp(-((X(P)[:, 0] - 216) / 34) ** 2 - ((X(P)[:, 1] - 222) / 13) ** 2) * (dep(P) > 0), LILACLT, on=["head"]); b.paint(lambda P: 0.5 * smoothstep(388, 424, X(P)[:, 1]), BROWNDK, on=["trunks", "thigh"]); b.paint(lambda P: 0.6 * smoothstep(524, 540, X(P)[:, 1]), BROWNDK, on=["shoe"])
    tree = b.skin(0.0068, 4); Z = sibling("zekrom"); Z.B, Z.Q, Z.at = B, Q, at; Z.seams(k, tree, [[(184, 316), (206, 298), (230, 284)], [(126, 288), (140, 302), (154, 316)], [(166, 376), (184, 372), (206, 380)], [(297 + 31 * math.cos(t), 288 + 54 * math.sin(t)) for t in np.linspace(0.3, 0.3 + 2 * math.pi, 22)]], 0.0, "head", 0.0032)
    b.build(voxel=0.0066, smooth=4, band=0.0035, wband=0.034)
    EYE = [tuple(p[:2]) for p in C.spline([(x, y, 0) for x, y in ((-0.85, 0.3), (0.1, 0.95), (0.9, 0.95), (1.0, 0.1), (0.7, -0.75), (0.0, -1.0), (-0.7, -0.6))], per=3, closed=True)]
    def look(u, v):
        c = np.tile(srgb(WHITE), (len(u), 1)); q = np.hypot((u + 0.05) / 0.56, (v + 0.05) / 0.78); c[q < 1] = srgb(GOLD); c[np.hypot((u + 0.05) / 0.2, (v + 0.05) / 0.5) < 1] = srgb(INK); return c
    L_.eyes(b, k, B, [(at(212, 324, 0.04), N * 0.98 + E * 0.05), (at(140, 326, 0.04), N * 0.72 - E * 0.69)], (0.037, 0.047), EYE, look, LILAC, rimwide=1.08, cut=(0.35, 0.5), shut=0.9, lw=0.2); k.export(out)


if __name__ == "__main__":
    tyrogue(*args())
