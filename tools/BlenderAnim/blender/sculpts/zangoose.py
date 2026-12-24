# Zangoose (No. 335) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/zangoose.py -- <the export's Zangoose.glb> <out.glb>
# From its two pictures: a cat ferret with a grudge. White all over but for the red of old fights: a scar across the eye
# and into the ear, a jagged flash on the breast, both forearms to the claws; a ruff, and a tail like two plumes. In the
# picture's pixels (560) on latias.py's shortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
FUR, FURLT, FURDK, RED, REDDK, CLAW, PINK, ROSE, INK = "#F0EEEA", "#FFFFFF", "#B4B0B8", "#D83A52", "#96243A", "#3A383E", "#F08CA0", "#F8C4CC", "#17131A"
B = L_.Short(238, 548, 0.00178, 0.9); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def zangoose(src, out):
    k = Kit(src, coat="fur"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=FUR: b.add(n, s, c, bone); T = lambda L, R, sg=28: tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=9); J = lambda n, s, bone, c, m="skin": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    A("belly", ell(at(212, 412, 0.0), (94 * Q, 84 * Q, 88 * Q), sub=5)); A("chest", T([(214, 372, 0.0), (214, 316, 0.0), (212, 280, 0.0)], [82, 64, 48], 40)); A("skull", ell(at(212, 206, 0.0), (57 * Q, 54 * Q, 50 * Q), sub=5), "head"); A("cheeks", ell(at(206, 230, 0.018), (54 * Q, 50 * Q, 38 * Q), sub=5), "head"); A("muzzle", ell(at(188, 232, 0.066), (28 * Q, 24 * Q, 20 * Q), sub=4), "head"); A("neck", T([(212, 240, 0.0), (212, 290, 0.0)], [44, 52], 32), "head")
    # ears, forked
    for n, L, col, bn in (("earL", ([(194, 178, -0.01), (206, 120, -0.012), (226, 66, -0.012)], [(190, 180, -0.012), (196, 130, -0.014), (206, 82, -0.014)]), FUR, "earL"), ("earR", ([(252, 186, 0.0), (304, 152, 0.0), (356, 120, 0.0)], [(248, 180, 0.0), (292, 146, 0.0), (340, 124, 0.0)]), RED, "earR")):
        for i, P in enumerate(L):
            J(f"{n}{i}", T(P, [27, 17, 0.8], 22), bn, col, "fur")
    for t, x, foot, d in (("L", 158, (134, 528), 0.03), ("R", 276, (282, 534), 0.03)):
        A("leg" + t, T([(x, 462, 0.0), ((x + foot[0]) / 2, 500, 0.012), (foot[0], foot[1] - 8, d)], [52, 38, 27]), "leg" + t)
        for i in (-1, 0, 1):
            A(f"toe{t}{i}", T([(foot[0] + i * 11, foot[1], d + 0.03), (foot[0] - 3 + i * 16, foot[1] + 8, d + 0.062 - abs(i) * 0.008)], [13, 5], 18), "leg" + t)
    for t, L, CL in (("L", [(156, 296, 0.02), (132, 340, 0.045), (114, 386, 0.07), (108, 404, 0.075)], ((84, 414), (106, 422), (126, 410))), ("R", [(276, 298, 0.02), (294, 344, 0.045), (308, 392, 0.07), (312, 412, 0.075)], ((290, 420), (314, 430), (338, 422)))):
        A("arm" + t, T(L, [32, 28, 33, 28], 28), "arm" + t)
        for i, (x, y) in enumerate(CL):
            d = 0.075 + (0.03 if i == 1 else 0.012); s = (i - 1) * 6; J(f"claw{t}{i}", T([(x, y - 8, d), (x + s * 0.4 - 2, y + 28, d + 0.018), (x + s - 8, y + 66, d + 0.012)], [11.5, 9.5, 0.8], 16), "arm" + t, CLAW, "shell")
        for i, (u, v) in enumerate(((-36, 12), (-22, 26), (24, 26), (36, 10))):
            x, y, d = L[3]; J(f"shag{t}{i}", T([(x + u * 0.4, y - 12, d - 0.01), (x + u * 0.8, y + v * 0.5, d), (x + u, y + v, d)], [16, 9, 0.8], 14), "arm" + t, RED, "fur")
    # the ruff, the tail's plumes
    for i in range(16):
        a = i * 2 * math.pi / 16; v = E * math.cos(a) + N * math.sin(a) * 0.95; p = np.array(at(212, 268, 0.0)); J(f"ruff{i}", tube([p + v * 40 * Q, p + v * 62 * Q - UP * 10 * Q, p + v * (82 + 6 * (i % 2)) * Q - UP * (22 + 10 * (i % 2)) * Q], [18 * Q, 12 * Q, 0.8 * Q], seg=14, per=7), "body", FUR, "fur")
    for i, (L, R) in enumerate((([(262, 446, -0.07), (330, 400, -0.11), (396, 330, -0.13), (446, 240, -0.13)], (54, 50, 30, 1)), ([(270, 458, -0.08), (356, 418, -0.12), (430, 344, -0.14), (494, 254, -0.145)], (50, 52, 32, 1)), ([(264, 470, -0.09), (350, 444, -0.15), (420, 380, -0.18), (474, 300, -0.19)], (44, 44, 26, 1)))):
        A(f"plume{i}", T(L, R, 28), "tail")
    X = lambda P: B.back(P)[0]; dep = lambda P: P @ N; poly = lambda O, front=0.0, soft=1.3: (lambda P: smoothstep(soft, -soft, U.apart(X(P), O)) * (P @ N > front))
    HD = ["skull", "cheeks", "neck", "muzzle"]; b.paint(lambda P: 0.42 * smoothstep(0.0, -0.14, dep(P)), FURDK); b.paint(lambda P: 0.32 * smoothstep(440, 520, X(P)[:, 1]), FURDK, on=["belly", "leg"])
    b.paint(poly([(180, 282), (200, 324), (230, 268), (243, 316), (226, 312), (202, 354), (176, 316), (164, 360), (150, 416), (142, 404), (150, 344)], 0.0), RED, on=["chest", "belly", "neck"]); b.paint(poly([(230, 176), (240, 190), (268, 160), (278, 200), (272, 236), (256, 252), (240, 246), (248, 232), (240, 216), (226, 196)], 0.0), RED, on=HD)
    b.paint(lambda P: smoothstep(-1.4, 1.4, X(P)[:, 1] - 354 - 16 * np.abs((((X(P)[:, 0] + dep(P) / Q * 0.8) / 22) % 1) * 2 - 1)), RED, on=["arm"])
    tree = b.skin(0.0068, 4); Z = sibling("zekrom"); Z.B, Z.Q, Z.at = B, Q, at; Z.seams(k, tree, [[(176, 246), (186, 238), (198, 248)], [(187, 226), (187, 238)]], 0.0, "head", 0.0026); J("nose", ell(np.array(at(187, 224, 0.112)), (7 * Q, 5 * Q, 5 * Q)), "head", PINK)
    b.build(voxel=0.0066, smooth=4, band=0.0035, wband=0.034)
    EYE = [(-1.0, -0.4), (-0.3, 0.1), (0.6, 0.7), (1.0, 0.8), (0.85, -0.2), (0.3, -0.85), (-0.5, -0.85)]
    def look(u, v):
        c = np.tile(srgb(PINK), (len(u), 1)); c[np.hypot((u + 0.1) / 0.13, (v + 0.1) / 0.55) < 1] = srgb(INK); return c
    L_.eyes(b, k, B, [(at(230, 208, 0.0), N * 0.95 + E * 0.25), (at(180, 210, 0.0), N * 0.88 - E * 0.46)], (0.0265, 0.0205), EYE, look, FUR, rimwide=1.16, cut=(0.18, 0.5), shut=1.0, lw=0.24); k.export(out)


if __name__ == "__main__":
    zangoose(*args())
