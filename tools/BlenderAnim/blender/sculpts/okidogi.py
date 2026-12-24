# Okidogi (No. 1014) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/okidogi.py -- <the export's Okidogi.glb> <out.glb>
# From its two pictures: a brute off its leash, and still wearing it. A bull-chested dog on two feet, green under a shaggy black pelt cut like a
# jacket and a kilt, a pink nose over a grin of saw teeth, and a poisoned chain flung out from its collar. In the picture's
# pixels (560) on latias.py's shortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
GREEN, GREENLT, GREENDK, BLACK, BLACKLT, BLACKDK, PINK, PINKDK, YEL, WHITE, INK = "#74B83C", "#A2DA6C", "#4A8420", "#3C383E", "#625C66", "#26222A", "#E458C4", "#A0308C", "#F4E030", "#FAFAF6", "#17131A"
B = L_.Short(282, 532, 0.00182, 0.82); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def strk(P, pts, w, soft=1.1):
    """How much of a drawn line lies on each point of the picture."""
    m = np.full(len(P), 1e9)
    for a, c in zip(pts, pts[1:]): a, c = np.array(a, float), np.array(c, float); f = np.clip(((P - a) @ (c - a)) / ((c - a) @ (c - a)), 0, 1); m = np.minimum(m, np.linalg.norm(P - a - f[:, None] * (c - a), axis=1))
    return smoothstep(soft, -soft, m - w)


def okidogi(src, out):
    k = Kit(src, coat="fur"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=BLACK: b.add(n, s, c, bone); T = lambda L, R, sg=28: tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=9); J = lambda n, s, bone, c, m="skin": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    tuft = lambda n, x, y, u, v, d, r, bone, col, e=0.0, bow=2: J(n, T([(x, y, d), ((x + u) / 2 + bow, (y + v) / 2 + bow, d + 0.010 + e / 2), (u, v, d + e)], [r, r * 0.72, 0.9], 14), bone, col, "fur")
    A("torso", T([(272, 214, 0.0), (278, 270, 0.0), (276, 316, 0.0)], [106, 122, 100], 46)); A("back", T([(320, 236, -0.09), (386, 262, -0.12), (436, 296, -0.13)], [78, 60, 40], 38)); A("waist", T([(272, 330, 0.0), (272, 382, 0.0)], [86, 78], 40), "body", GREEN); A("neck", T([(262, 214, 0.05), (256, 176, 0.09)], [62, 56], 34), "head", GREEN)
    A("head", ell(at(258, 126, 0.12), (60 * Q, 52 * Q, 54 * Q), sub=6), "head", GREEN); A("snout", T([(228, 148, 0.17), (206, 144, 0.225), (192, 142, 0.262)], [37, 26, 18], 30), "head", GREEN); A("jaw", T([(234, 178, 0.16), (210, 180, 0.205)], [36, 25], 28), "head", GREEN); J("nose", ell(at(188, 128, 0.288), (11 * Q, 10 * Q, 10 * Q), sub=4), "head", PINK, "skin")
    for s, L in ((-1, [(212, 106, 0.11), (196, 82, 0.10), (190, 66, 0.09)]), (1, [(290, 104, 0.09), (288, 78, 0.08), (278, 54, 0.075)])): J(f"ear{s}", T(L, [25, 21, 1.4], 24), "ear" + ("L" if s < 0 else "R"), BLACK, "fur"); J(f"earin{s}", T([(L[0][0] - 2, L[0][1] - 4, L[0][2] + 0.034), (L[1][0] - 1, L[1][1] + 2, L[1][2] + 0.026), (L[2][0], L[2][1] + 14, L[2][2] + 0.008)], [8, 10, 0.9], 16), "ear" + ("L" if s < 0 else "R"), PINK, "fur")
    # the grin
    J("gums", T([(186, 160, 0.262), (206, 170, 0.274), (232, 166, 0.246), (248, 150, 0.206)], [2, 9, 10, 2], 18), "head", INK, "skin"); [J(f"tooth{i}", hull([np.array(at(x + dx, y + dy, z + dz)) for dx, dy in ((-7, -s * 6), (7, -s * 6), (0, s * 8)) for dz in (0.0, 0.016)], merge=1), "head", WHITE, "shell") for i, (x, y, z, s) in enumerate(((194, 160, 0.268, 1), (208, 164, 0.276, 1), (222, 163, 0.264, 1), (236, 157, 0.244, 1), (201, 173, 0.270, -1), (215, 175, 0.268, -1), (229, 171, 0.254, -1)))]
    # the pelt's ragged edges
    for i, (x, y, u, v, d, r) in enumerate(((160, 190, 110, 176, 0.05, 26), (160, 206, 104, 204, 0.05, 28), (168, 224, 116, 236, 0.06, 26), (372, 186, 430, 166, 0.02, 26), (376, 202, 442, 198, 0.02, 28), (380, 220, 432, 230, 0.03, 26), (468, 256, 512, 272, -0.12, 20), (460, 300, 500, 320, -0.13, 20), (430, 360, 404, 444, -0.12, 30), (400, 340, 370, 420, -0.11, 28))): tuft(f"pelt{i}", x, y, u, v, d, r, "body", BLACK)
    for i in range(10): a = i * 2 * math.pi / 10 + 0.1; c = np.array(at(276, 330, 0.0)); v = E * math.cos(a) + N * math.sin(a); J(f"hem{i}", ell(c + v * 88 * Q, (30 * Q, 30 * Q, 20 * Q), sub=3), "body", BLACK, "fur")
    for i, (x, y, u, v, d, r) in enumerate(((206, 384, 142, 384, 0.07, 26), (214, 396, 160, 414, 0.08, 24), (232, 398, 196, 428, 0.09, 21), (330, 384, 414, 388, 0.05, 26), (324, 396, 388, 414, 0.06, 24), (310, 398, 344, 428, 0.08, 21), (290, 384, 330, 440, -0.12, 30), (230, 384, 210, 436, -0.11, 28))): tuft(f"kilt{i}", x, y, u, v, d, r, "body", BLACK)
    # arms
    A("armL", T([(180, 236, 0.02), (146, 276, 0.05), (110, 306, 0.09), (92, 306, 0.11)], [48, 40, 34, 28], 34), "armL"); A("handL", T([(82, 304, 0.12), (58, 296, 0.135), (44, 282, 0.14)], [30, 32, 25], 30), "armL", GREEN); J("palm", ell(at(72, 288, 0.180), (21 * Q, 10 * Q, 22 * Q), sub=4), "armL", PINK, "skin"); [A(f"fingL{i}", T(L, [14, 13.5, 11], 20), "armL", GREEN) for i, L in enumerate(([(42, 284, 0.15), (20, 266, 0.165), (14, 232, 0.17)], [(46, 272, 0.12), (34, 248, 0.12), (38, 222, 0.125)], [(48, 296, 0.17), (30, 286, 0.195), (28, 262, 0.20)], [(82, 280, 0.14), (84, 254, 0.15), (80, 232, 0.155)]))]
    A("armR", T([(376, 240, 0.02), (432, 284, 0.04), (464, 340, 0.055), (466, 372, 0.06)], [54, 48, 42, 36], 36), "armR"); A("gloveR", T([(466, 360, 0.06), (468, 398, 0.07), (456, 424, 0.075)], [42, 46, 32], 34), "armR", GREEN); [A(f"fingR{i}", T([(446 + 15 * i, 414, 0.09), (438 + 15 * i, 438 - 3 * i, 0.10)], [13, 11], 18), "armR", GREEN) for i in range(4)]; A("thumbR", T([(434, 388, 0.10), (414, 390, 0.115), (402, 384, 0.12)], [15, 13, 10], 20), "armR", GREEN)
    # legs
    for t, L, fx, bn in (("L", [(222, 398, 0.02), (208, 436, 0.03), (204, 482, 0.03)], 196, "legL"), ("R", [(322, 398, 0.0), (344, 438, 0.01), (348, 486, 0.01)], 366, "legR")): A("leg" + t, T(L, [52, 41, 31], 34), bn, GREEN); A("foot" + t, ell(at(fx, 508, 0.055), (43 * Q, 50 * Q, 25 * Q), sub=5), bn, GREEN); [J(f"toe{t}{i}", ell(at(fx - 2 + 24 * i, 512, 0.125 - 0.010 * abs(i)), (15 * Q, 15 * Q, 18 * Q), sub=3), bn, GREEN, "fur") for i in (-1, 0, 1)]
    # collar and chain
    c = np.array(at(268, 192, 0.055)); ax_ = unit(*(UP * 0.92 + N * 0.30 - E * 0.22)); e1 = unit(*np.cross(ax_, N)); e2 = np.cross(ax_, e1); J("collar", tube([c + (e1 * math.cos(a) + e2 * math.sin(a)) * 60 * Q for a in np.linspace(0, 2 * math.pi, 49)], [10 * Q] * 49, seg=16, per=1), "head", PINK, "metal")
    for i, (x, y, d, rx, ry, w, tl) in enumerate(((354, 146, 0.03, 32, 22, 10.5, 0.25), (426, 120, 0.03, 32, 22, 10.5, 0.10), (498, 92, 0.03, 36, 36, 14, 0.0))): o = np.array(at(x, y, d)); a1 = E * math.cos(tl) + UP * math.sin(tl); a2 = -E * math.sin(tl) + UP * math.cos(tl); J(f"link{i}", tube([o + (a1 * math.cos(a) * rx + a2 * math.sin(a) * ry) * Q for a in np.linspace(0, 2 * math.pi, 41)], [w * Q] * 41, seg=18, per=1), "head", PINK, "metal")
    [J(f"stud{i}", T([(x, y, 0.03), (u, v, 0.03)], [14, 15], 20), "head", PINK, "metal") for i, (x, y, u, v) in enumerate(((510, 60, 518, 40), (532, 94, 554, 94)))]
    X = lambda P: B.back(P)[0]; dep = lambda P: P @ N; poly = lambda O, front=0.0, soft=1.3: (lambda P: smoothstep(soft, -soft, U.apart(X(P), O)) * (P @ N > front))
    b.paint(poly([(238, 72), (286, 66), (326, 96), (326, 156), (300, 164), (284, 150), (264, 156), (250, 140), (242, 112)], 0.0), BLACK, on=["head", "neck"]); b.paint(lambda P: 1.0 * (P @ N < 0.06), BLACK, on=["head"]); MARKS = ([(262, 146), (282, 150), (300, 138), (304, 118), (292, 102), (276, 98)], [(234, 88), (228, 100), (226, 112)])
    b.paint(poly([(200, 212), (262, 216), (320, 212), (306, 238), (288, 246), (314, 256), (300, 292), (262, 324), (230, 288), (216, 256), (244, 246), (222, 240)], 0.05), GREEN, on=["torso", "neck"]); b.paint(poly([(182, 340), (360, 340), (352, 360), (300, 352), (270, 360), (236, 352), (194, 360)], 0.0), GREEN, on=["waist"]); b.paint(poly([(246, 372), (272, 356), (300, 372), (330, 366), (322, 384), (290, 390), (272, 402), (250, 390), (222, 384), (214, 368)], 0.0), BLACK, on=["waist"]) if False else None; [b.paint(lambda P, a_=a_: smoothstep(1.3, -1.3, np.abs(X(P)[:, 1] - 462) - 20), BLACK, on=[a_]) for a_ in ("legL", "legR")]
    from mathutils import Vector
    tree = b.skin(0.007, 4); on = lambda x, y: (lambda h: 0.0 if h is None else 0.6 - (Vector(at(x, y, 0.6)) - h).length)(tree.ray_cast(Vector(at(x, y, 0.6)), Vector(-N))[0]); Z = sibling("zekrom"); Z.B, Z.Q, Z.at = B, Q, at
    def line(n, pts, r, col, bone, s=1, up=0.0006, rays=None):
        R = [tree.ray_cast(Vector(np.array(at(x, y, 0.0)) + N * 0.5 * s), Vector(-N * s))[0] for x, y in pts]; R = [np.array(p) + N * s * up for p in R if p is not None]; J(n, tube(R, [r] * len(R), seg=8, per=5), bone, col)
    [line(f"mark{i}", L, 0.0062, PINK, "head") for i, L in enumerate(MARKS)]
    b.build(voxel=0.0076, smooth=4, band=0.003, wband=0.040)
    EYE = [(-0.98, -0.40), (-0.2, 0.0), (0.6, 0.42), (0.98, 0.55), (0.80, -0.15), (0.20, -0.62), (-0.5, -0.66)]
    def look(u, v):
        c = np.tile(srgb(YEL), (len(u), 1)); c[np.hypot((u + 0.25) / 0.17, (v + 0.22) / 0.24) < 1] = srgb(INK); return c
    L_.eyes(b, k, B, [(at(252, 120, 0.2), N * 0.96 + E * 0.18), (at(218, 116, 0.2), N * 0.55 - E * 0.82)], (0.030, 0.026), EYE, look, BLACKLT, rimwide=1.08, cut=(0.15, 0.2), shut=0.9, lw=0.22); k.export(out)


if __name__ == "__main__":
    okidogi(*args())
