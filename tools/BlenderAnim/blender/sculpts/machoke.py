# Machoke (No. 67) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/machoke.py -- <the export's Machoke.glb> <out.glb>
# From its two pictures: a champion showing off his belt. A chest as broad as he is tall in the leg, shoulders like
# melons, fists set on his hips and the elbows out; a small saurian head with a jaw full of trouble under a cropped tan
# crest; thighs braced wide. In the picture's pixels (560) on latias.py's shortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g = L_.U, L_.C, L_.D, L_.g; blade = sibling("eternatus").blade
SKIN, SKINLT, SKINDK, CREST, CRESTDK, BLACK, BELT, GOLD, GOLDDK, RED, MOUTH, WHITE, INK = "#A2A8C6", "#C2C8E0", "#767CA0", "#B8A47C", "#8A784E", "#26262E", "#34504C", "#F2CC3C", "#B8902A", "#D43A44", "#9A2C38", "#F6F4F0", "#17151C"
B = L_.Short(275, 546, 0.0018, 0.84); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def machoke(src, out):
    k = Kit(src, coat="skin"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=SKIN: b.add(n, s, c, bone); J = lambda n, s, bone, c, m="metal": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    # the trunk: a slab of a chest, a waist, the hips
    A("chest", tube([at(204, 214, 0.012), at(276, 214, 0.0), at(350, 210, -0.012)], [46 * Q, 60 * Q, 48 * Q], seg=34, per=9)); A("pecL", ell(at(228, 232, 0.062), (47 * Q, 34 * Q, 37 * Q), sub=5)); A("pecR", ell(at(306, 232, 0.05), (47 * Q, 34 * Q, 37 * Q), sub=5)); A("core", tube([at(275, 232, 0.0), at(268, 284, 0.0), at(264, 322, 0.0)], [68 * Q, 58 * Q, 62 * Q], seg=34, per=9)); A("traps", tube([at(286, 188, -0.012), at(290, 150, 0.0)], [62 * Q, 42 * Q], seg=28, per=7)); A("hip", tube([at(236, 346, 0.0), at(300, 346, -0.004)], [42 * Q, 44 * Q], seg=26))
    # the arms
    for t, bn, L, R, D_ in (("L", "armL", [(190, 204), (156, 206), (118, 226), (100, 252), (106, 286), (118, 308)], (42, 42, 35, 32, 31, 27), (0.01, 0.012, 0.02, 0.034, 0.056, 0.07)), ("R", "armR", [(372, 200), (410, 202), (448, 226), (464, 256), (430, 284), (380, 304)], (45, 46, 39, 35, 34, 29), (-0.014, -0.012, 0.0, 0.016, 0.044, 0.07))):
        A("arm" + t, tube([at(*p, d) for p, d in zip(L, D_)], [r * Q for r in R], seg=28, per=9), bn)
    for t, bn, p, d, FG in (("L", "armL", (124, 324), 0.078, ((96, 346), (112, 354), (130, 356), (147, 350))), ("R", "armR", (346, 318), 0.086, ((314, 332), (326, 344), (342, 350), (358, 350)))):
        A("fist" + t, ell(at(*p, d), (38 * Q, 32 * Q, 32 * Q), sub=5), bn)
        for i, (x, y) in enumerate(FG):
            A(f"knuckle{t}{i}", tube([at(x + (p[0] - x) * 0.45, y - 24, d + 0.026), at(x, y - 7, d + 0.032), at(x + 2, y + 3, d + 0.012)], [13 * Q, 13 * Q, 12 * Q], seg=16, per=7), bn)
        A("thumb" + t, tube([at(p[0] + (24 if t == "L" else -16), p[1] - 14, d + 0.03), at(p[0] + (32 if t == "L" else -26), p[1] + 8, d + 0.036)], [12 * Q, 11.5 * Q], seg=16), bn)
    # the legs, braced
    for t, bn, L, R, D_ in (("L", "legL", [(228, 352), (188, 372), (146, 408), (146, 446), (156, 496), (152, 520)], (54, 57, 44, 40, 27, 26), (0.01, 0.03, 0.05, 0.04, 0.036, 0.036)), ("R", "legR", [(306, 352), (346, 380), (382, 424), (394, 460), (406, 500), (408, 522)], (56, 59, 45, 41, 28, 27), (-0.01, 0.0, 0.012, 0.004, 0.0, 0.0))):
        A("leg" + t, tube([at(*p, d) for p, d in zip(L, D_)], [r * Q for r in R], seg=28, per=9), bn)
    for t, bn, p, d, TO in (("L", "legL", (136, 526), 0.05, ((84, 533, 0.05), (94, 537, 0.074), (108, 540, 0.09), (124, 541, 0.1), (142, 540, 0.104))), ("R", "legR", (408, 530), 0.024, ((372, 540, 0.056), (388, 543, 0.066), (406, 544, 0.07), (424, 543, 0.066), (440, 540, 0.054)))):
        A("foot" + t, ell(at(*p, d), ((44 if t == "L" else 36) * Q, 40 * Q, 18 * Q), sub=5), bn)
        for i, (x, y, e) in enumerate(TO):
            A(f"toe{t}{i}", ell(at(x, y, e), (10 * Q, 11 * Q, 9 * Q), sub=4), bn)
    # the head
    A("skull", tube([at(288, 140, 0.0), at(278, 110, 0.006), at(264, 104, 0.01)], [44 * Q, 41 * Q, 34 * Q], seg=30, per=9), "head"); A("muzzle", tube([at(262, 114, 0.01), at(228, 112, 0.018), at(202, 114, 0.024)], [30 * Q, 22 * Q, 15 * Q], seg=26, per=9), "head"); A("jaw", tube([at(280, 140, 0.004), at(242, 146, 0.016), at(210, 146, 0.022)], [28 * Q, 19 * Q, 12 * Q], seg=24, per=8), "head")
    for i, (L, R) in enumerate((([(214, 96), (222, 78), (236, 72)], (6, 13, 13)), ([(230, 90), (240, 72), (256, 68)], (10, 15, 15)), ([(248, 86), (262, 70), (280, 68)], (14, 18, 17)), ([(268, 86), (286, 74), (306, 78)], (18, 21, 17)), ([(284, 96), (304, 92), (316, 104)], (17, 17, 9)))):
        for s in (1, -1):
            J(f"crest{i}{s}", tube([at(x, y, s * 0.012 + 0.006) for x, y in L], [r * Q for r in R], seg=20, per=8), "head", CREST if i % 2 == 0 else "#AC986E", "hair")
    # the trunks, the belt, its buckle
    X = lambda P: B.back(P)[0]; dep = lambda P: P @ N; poly = lambda O, front=0.0, soft=1.4: (lambda P: smoothstep(soft, -soft, U.apart(X(P), O)) * (P @ N > front))
    b.paint(lambda P: 0.5 * smoothstep(0.0, -0.1, dep(P)), SKINDK, on=["chest", "core", "traps", "arm", "leg", "skull"])
    cut = lambda P: np.interp(X(P)[:, 0], [180, 206, 262, 322, 352], [312, 330, 392, 338, 312]); b.paint(lambda P: smoothstep(1.4, -1.4, X(P)[:, 1] - cut(P)) * (X(P)[:, 1] > 290), BLACK, on=["core", "hip", "leg"])
    c = np.array(at(266, 294, 0.0)); J("belt", lathe(c, unit(*(UP + E * 0.03)), [(0, -20 * Q), (62.5 * Q, -20 * Q), (65.5 * Q, -14 * Q), (65.5 * Q, 14 * Q), (62.5 * Q, 20 * Q), (0, 20 * Q)], seg=48), "body", BELT, "leather")
    bd = unit(*(N * 0.94 - E * 0.34)); bc = c + bd * 66 * Q; ex = unit(*np.cross(UP, bd)); J("buckle", lathe(bc, bd, [(0, -0.01), (29 * Q, -0.01), (29 * Q, 0.004), (24 * Q, 0.008), (21 * Q, 0.005), (16 * Q, 0.005), (13 * Q, 0.0085), (0, 0.0085)], seg=36), "body", GOLD)
    for i, a in enumerate((-0.98, 0.62, 1.05, 2.2, 3.1, -1.9)):
        q = unit(*(N * math.cos(a) + E * math.sin(a))); J(f"stud{i}", lathe(c + q * 65.5 * Q, q, [(0, -0.004), (8.5 * Q, -0.004), (8 * Q, 0.003), (0, 0.0045)], seg=20), "body", GOLD)
    J("p", tube([bc + bd * 0.0095 + ex * x * Q + UP * z * Q for x, z in ((-4, -2), (-4, 26), (6, 26), (7, 16), (-3, 14))], [2.6 * Q] * 5, seg=10, per=4), "body", RED)
    # the veins that stand on his arms, the parting of the breast, the mouth
    for O, on in (([(108, 214), (142, 190), (146, 194), (112, 219)], "armL"), ([(110, 230), (148, 206), (151, 211), (114, 235)], "armL"), ([(76, 246), (92, 226), (90, 262), (84, 280)], "armL"), ([(98, 246), (104, 246), (106, 282), (100, 284)], "armL"), ([(116, 246), (122, 244), (126, 272), (121, 276)], "armL"), ([(396, 226), (440, 230), (442, 236), (398, 233)], "armR"), ([(404, 246), (450, 230), (454, 236), (408, 252)], "armR"), ([(396, 266), (462, 236), (464, 243), (400, 273)], "armR"), ([(404, 280), (470, 250), (470, 258), (412, 286)], "armR"), ([(442, 198), (464, 218), (462, 224), (440, 204)], "armR")):
        b.paint(poly(O, 0.0, 1.0), RED, on=[on])
    b.paint(poly([(192, 126), (214, 130), (250, 130), (290, 134), (284, 142), (240, 146), (206, 142), (194, 138)], 0.0, 1.1), MOUTH, on=["skull", "muzzle", "jaw"])
    for x, y, r in ((222, 204, 22), (322, 202, 22), (404, 180, 18), (152, 186, 15), (180, 350, 18), (346, 354, 18)):
        b.paint(lambda P, x=x, y=y, r=r: 0.6 * np.exp(-((X(P)[:, 0] - x) / r) ** 2 - ((X(P)[:, 1] - y) / (r * 0.55)) ** 2) * (dep(P) > 0), SKINLT, on=["pec", "chest", "arm", "leg"])
    from mathutils import Vector
    tree = b.skin(0.0062, 4); hit = lambda x, y: np.array(tree.ray_cast(Vector(np.array(at(x, y, 0.0)) + N * 0.6), Vector(-N))[0])
    for i, (x, y, L) in enumerate(((200, 127, 13), (222, 129, 17), (212, 143, -9), (204, 142, -8), (240, 130, 8))):
        h = hit(x, y); blade(b, f"fang{i}", h - N * 0.004, h + N * 0.002 - UP * L * Q, 5 * Q, 4 * Q, E, "head", WHITE, mid=0.25)
    Z = sibling("zekrom"); Z.B, Z.Q, Z.at = B, Q, at; Z.seams(k, tree, [[(266, 206), (267, 232), (266, 262)], [(188, 258), (222, 268), (258, 262)], [(276, 262), (312, 268), (346, 256)]], 0.0, "body", 0.0011); Z.seams(k, tree, [[(204, 104), (208, 107)]], 0.0, "head", 0.0022)
    ob = b.build(voxel=0.0062, smooth=4, band=0.004, wband=0.036)
    for t in ("armR", "armL", "legR", "legL"):
        C.share(ob, t, "body", 0.8)
    EYE = [(-1.0, -0.25), (0.0, 0.3), (1.0, 0.85), (0.95, 0.0), (0.6, -0.65), (-0.3, -0.75)]
    def look(u, v):
        cc = np.tile(srgb("#F8F6F4"), (len(u), 1)); q = np.hypot((u - 0.0) / 0.5, (v + 0.08) / 0.62); cc[q < 1] = srgb("#D8323C"); cc[np.hypot(u / 0.13, (v + 0.08) / 0.5) < 1] = srgb(INK); return cc
    L_.eyes(b, k, B, [(at(254, 104, 0.01), N * 0.94 - E * 0.34), (at(254, 104, 0.0), -N * 0.94 - E * 0.34)], (0.0305, 0.0215), EYE, look, SKIN, rimwide=1.16, cut=(0.12, 0.5), shut=1.0, lw=0.24); k.export(out)


if __name__ == "__main__":
    machoke(*args())
