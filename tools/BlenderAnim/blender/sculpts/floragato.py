# Floragato (No. 907) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/floragato.py -- <the export's Floragato.glb> <out.glb>
# From its two pictures: a cat that has learnt a trick and means to charge for it. A mask of dark leaf over hooded pink eyes, a rosebud swung on
# its own vine, a bib and a flourish of dark curls down a pale coat, flounced cuffs, dark boots. In the picture's pixels
# (560) on latias.py's shortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
PALE, PALELT, PALEDK, DARK, DARKLT, MID, ROSE, ROSELT, ROSEDK, WHITE, INK = "#D6F2C8", "#EEFCE4", "#A2CC94", "#1C6034", "#3E8A54", "#5CB440", "#E2688A", "#F8B0C0", "#A83E5C", "#FAFCF6", "#17131A"
B = L_.Short(272, 548, 0.00170, 0.88); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def strk(P, pts, w, soft=1.1):
    """How much of a drawn line lies on each point of the picture."""
    m = np.full(len(P), 1e9)
    for a, c in zip(pts, pts[1:]): a, c = np.array(a, float), np.array(c, float); f = np.clip(((P - a) @ (c - a)) / ((c - a) @ (c - a)), 0, 1); m = np.minimum(m, np.linalg.norm(P - a - f[:, None] * (c - a), axis=1))
    return smoothstep(soft, -soft, m - w)


def floragato(src, out):
    k = Kit(src, coat="fur"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=PALE: b.add(n, s, c, bone); T = lambda L, R, sg=28: tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=9); J = lambda n, s, bone, c, m="skin": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    tuft = lambda n, x, y, u, v, d, r, bone, col, e=0.0, bow=2: J(n, T([(x, y, d), ((x + u) / 2 + bow, (y + v) / 2 + bow, d + 0.010 + e / 2), (u, v, d + e)], [r, r * 0.72, 0.9], 14), bone, col, "fur")
    A("head", ell(at(242, 136, 0.02), (80 * Q, 70 * Q, 68 * Q), sub=6), "head"); A("muzzle", ell(at(242, 178, 0.075), (44 * Q, 40 * Q, 28 * Q), sub=5), "head"); A("neck", T([(244, 180, 0.0), (250, 236, 0.0)], [42, 42], 32)); A("chest", T([(250, 234, 0.0), (256, 290, 0.0), (250, 340, 0.0)], [48, 60, 66], 38)); A("hips", ell(at(242, 394, 0.0), (90 * Q, 80 * Q, 66 * Q), sub=5))
    for s, L in ((-1, [(190, 104, 0.0), (170, 62, 0.0), (155, 10, 0.0)]), (1, [(300, 98, 0.0), (330, 54, 0.0), (349, 0, 0.0)])): A(f"ear{s}", T(L, [40, 32, 1.4], 30), "ear" + ("L" if s < 0 else "R"))
    # tufts at the cheeks, the tail's flounce, cuffs
    for i, (x, y, u, v, d, r) in enumerate(((180, 170, 184, 208, 0.045, 15), (186, 158, 166, 170, 0.05, 12), (178, 150, 160, 146, 0.045, 12), (322, 146, 366, 100, 0.02, 15), (326, 158, 376, 132, 0.02, 15), (316, 172, 356, 172, 0.03, 14))): tuft(f"cheek{i}", x, y, u, v, d, r, "head", PALE)
    for i, (x, y, u, v, r) in enumerate(((312, 372, 356, 352, 20), (318, 384, 366, 376, 20), (312, 394, 344, 402, 17))): tuft(f"tail{i}", x, y, u, v, -0.045, r, "tail", PALE)
    A("armL", T([(208, 250, 0.01), (170, 280, 0.03), (136, 306, 0.055)], [22, 23, 25], 26), "armL"); [tuft(f"cuffL{i}", x, y, u, v, 0.06 + z, r, "armL", PALE) for i, (x, y, u, v, z, r) in enumerate(((140, 298, 102, 280, 0.02, 18), (136, 306, 90, 314, 0.0, 18), (148, 306, 128, 340, 0.03, 17), (160, 300, 176, 330, 0.02, 17), (128, 292, 118, 262, -0.01, 15)))]; J("pawL", ell(at(124, 338, 0.06), (24 * Q, 22 * Q, 20 * Q), sub=4), "armL", DARK, "fur"); [J(f"digL{i}", ell(at(x, y, z), (11 * Q, 11 * Q, 13 * Q), sub=3), "armL", DARK, "fur") for i, (x, y, z) in enumerate(((106, 344, 0.075), (120, 356, 0.085), (138, 356, 0.075)))]; [J(f"nailL{i}", T([(x, y, z), (x - 1, y + 14, z + 0.004)], [4.5, 0.8], 10), "armL", WHITE, "shell") for i, (x, y, z) in enumerate(((102, 350, 0.082), (134, 364, 0.085)))]
    A("armR", T([(294, 236, 0.01), (326, 214, 0.05), (356, 204, 0.09)], [22, 20, 21], 26), "armR"); [tuft(f"cuffR{i}", x, y, u, v, 0.085 + z, r, "armR", PALE) for i, (x, y, u, v, z, r) in enumerate(((366, 196, 392, 158, -0.01, 17), (372, 206, 466, 212, -0.02, 24), (372, 214, 430, 264, -0.01, 20), (360, 214, 372, 252, 0.01, 17), (356, 198, 352, 170, 0.0, 14)))]; J("pawR", ell(at(388, 208, 0.115), (30 * Q, 24 * Q, 27 * Q), sub=4), "armR", DARK, "fur"); [J(f"digR{i}", ell(at(x, y, z), (r * Q, r * Q, r * Q), sub=4), "armR", DARK, "fur") for i, (x, y, z, r) in enumerate(((388, 184, 0.140, 20), (364, 220, 0.150, 21), (412, 226, 0.140, 22)))]; J("pad", ell(at(390, 234, 0.145), (10 * Q, 9 * Q, 8 * Q), sub=3), "armR", ROSE, "skin"); [J(f"nailR{i}", T([(x, y, z), (u, v, z + 0.006)], [5, 0.8], 10), "armR", WHITE, "shell") for i, (x, y, z, u, v) in enumerate(((376, 180, 0.168, 372, 194), (352, 226, 0.172, 342, 244)))]
    # the bud on its vine
    J("bud", ell(at(306, 192, 0.165), (25 * Q, 24 * Q, 25 * Q), sub=5), "armR", ROSE, "skin"); J("vine", T([(328, 196, 0.150), (350, 196, 0.135), (366, 190, 0.125), (380, 162, 0.115), (376, 146, 0.112)], [5, 6, 6, 6, 0.9], 14), "armR", MID, "leaf"); J("leafv", T([(348, 206, 0.120), (356, 250, 0.10), (358, 290, 0.095), (352, 322, 0.095)], [5, 9, 8, 0.9], 16), "armR", MID, "leaf")
    # boots
    for t, L, fx, fy, d in (("L", [(196, 414, 0.0), (176, 468, 0.015), (152, 520, 0.02)], 142, 534, 0.045), ("R", [(292, 414, 0.0), (316, 470, 0.015), (338, 520, 0.02)], 346, 538, 0.045)): A("leg" + t, T(L, [46, 32, 29], 32), "leg" + t); A("foot" + t, ell(at(fx, fy - 2, d), (36 * Q, 42 * Q, 20 * Q), sub=4), "leg" + t, DARK); [J(f"toe{t}{i}", ell(at(fx + 20 * i, fy + 1, d + 0.058 - 0.008 * abs(i)), (12 * Q, 13 * Q, 14 * Q), sub=3), "leg" + t, DARK, "fur") for i in (-1, 0, 1)]
    X = lambda P: B.back(P)[0]; dep = lambda P: P @ N; poly = lambda O, front=0.0, soft=1.3: (lambda P: smoothstep(soft, -soft, U.apart(X(P), O)) * (P @ N > front))
    zig = lambda P, w_, a_: a_ * np.abs(((X(P)[:, 0] / w_) % 1) * 2 - 1); [b.paint(lambda P: smoothstep(-1.3, 1.3, X(P)[:, 1] - 440 - zig(P, 30, 20)), DARK, on=[n]) for n in ("legL", "legR")]; b.paint(lambda P: smoothstep(1.3, -1.3, X(P)[:, 1] - 52 + 0.30 * (X(P)[:, 0] - 155)), MID, on=["ear-1"]); b.paint(lambda P: smoothstep(1.3, -1.3, X(P)[:, 1] - 46 - 0.25 * (X(P)[:, 0] - 349)), MID, on=["ear1"])
    b.paint(poly([(168, 116), (192, 122), (204, 84), (222, 110), (236, 120), (262, 68), (284, 106), (326, 110), (318, 150), (304, 172), (282, 186), (262, 194), (252, 186), (240, 196), (228, 186), (204, 184), (186, 164), (176, 140)], 0.03), DARK, on=["head", "muzzle"]); b.paint(poly([(206, 196), (250, 204), (300, 198), (284, 244), (252, 282), (222, 250)], 0.0), MID, on=["neck", "chest", "muzzle"])
    for O in ([(232, 252), (252, 238), (272, 262), (276, 300), (268, 340), (250, 382), (222, 380), (214, 362), (232, 358), (216, 330), (222, 290)],): b.paint(poly(O, 0.0), DARK, on=["chest", "hips"])
    for L, w in (([(258, 268), (276, 278), (286, 270)], 9), ([(286, 270), (287, 256)], 4.5), ([(258, 306), (284, 314), (296, 302)], 10), ([(296, 302), (297, 286)], 5), ([(254, 338), (276, 344), (288, 334)], 8), ([(234, 294), (212, 300), (202, 288)], 9), ([(202, 288), (201, 274)], 4.5), ([(232, 330), (208, 332), (196, 318)], 10), ([(196, 318), (196, 302)], 5)): b.paint(lambda P, L=L, w=w: strk(X(P), L, w) * (P @ N > 0), DARK, on=["chest", "hips"])
    from mathutils import Vector
    tree = b.skin(0.007, 4); on = lambda x, y: (lambda h: 0.0 if h is None else 0.6 - (Vector(at(x, y, 0.6)) - h).length)(tree.ray_cast(Vector(at(x, y, 0.6)), Vector(-N))[0]); Z = sibling("zekrom"); Z.B, Z.Q, Z.at = B, Q, at
    h = np.array(tree.ray_cast(Vector(np.array(at(240, 176, 0.5))), Vector(-N))[0]); J("nose", ell(h, (6 * Q, 4 * Q, 4.5 * Q), sub=3), "head", ROSE, "skin")
    for i, a in enumerate((0.3, 1.5, 2.8, 4.1, 5.3)): c = np.array(at(306, 192, 0.165)); J(f"petal{i}", tube([c + N * 25.3 * Q, c + (N * 20 + E * math.cos(a) * 15 + UP * math.sin(a) * 15) * Q, c + (N * 3 + E * math.cos(a + 0.4) * 25 + UP * math.sin(a + 0.4) * 24.6) * Q], [2 * Q, 4.4 * Q, 1 * Q], seg=10, per=5), "armR", ROSELT, "skin")
    b.build(voxel=0.0064, smooth=4, band=0.0028, wband=0.034)
    EYE = [(-0.98, -0.25), (-0.4, 0.15), (0.4, 0.55), (0.98, 0.70), (0.80, -0.10), (0.30, -0.70), (-0.4, -0.75)]
    def look(u, v):
        c = np.tile(srgb(WHITE), (len(u), 1)); c[np.hypot((u + 0.0) / 0.48, (v + 0.05) / 0.72) < 1] = srgb(ROSE); c[np.hypot((u + 0.0) / 0.15, (v + 0.02) / 0.52) < 1] = srgb(INK); return c
    L_.eyes(b, k, B, [(at(288, 146, 0.1), N * 0.93 + E * 0.36), (at(204, 156, 0.1), N * 0.93 - E * 0.36)], (0.038, 0.036), EYE, look, DARKLT, rimwide=1.05, cut=(0.15, 0.2), shut=0.9, lw=0.2); k.export(out)


if __name__ == "__main__":
    floragato(*args())
