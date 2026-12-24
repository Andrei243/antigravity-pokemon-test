# Mienshao (No. 620) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/mienshao.py -- <the export's Mienshao.glb> <out.glb>
# From its two pictures: a stoat in a fighter's stance, all long lines. A small fine head with drowsy lilac lids and two
# gold-tipped whiskers, one thrown up and one back; a long neck and a slender leaning body belted in lilac; the arms
# raised at the elbow, their fur hanging as long sleeves that end in lilac tails; one leg bent before, one bearing the
# weight; a thin tail tipped in lilac. Laid out in the picture's pixels on lugia.py's Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, painted = L_.U, L_.C, L_.D, L_.g, L_.painted; squash = sibling("hydreigon").squash
WHITE, SHADE, SHADEDK, LILAC, LILACLT, LILACDK, GOLD, GOLDLT, ROSE, INK = "#E9E3DD", "#C3B9B8", "#9C9296", "#A48AC8", "#C2ADE0", "#74589C", "#EDC06A", "#F8DA98", "#B03048", "#2A1E2E"
B = U.Board(270, 545, 0.0014, 0.0); Q = B.q; at = B.at


def cord(k, name, L, R, d, bone, cut, base=WHITE, end=GOLD, flat=0.75, seg=16):
    """A whisker, a sleeve's tail or a tail: a tube along places of the picture, one colour to a clean cut and another on."""
    P = [at(x, y, e) for (x, y), e in zip(L, d if hasattr(d, "__len__") else [d] * len(L))]; per = 12; V, F = tube(P, [r * Q for r in R], seg=seg, per=per); V = squash((np.array(V), F), P, flat)[0]
    S = np.array(C.spline(P, per=30)); i = np.argmin(((V[:, None] - S[None]) ** 2).sum(2), 1); t = i / (len(S) - 1); m = smoothstep(cut - 0.012, cut + 0.012, t); c = srgb(base) + (srgb(end) - srgb(base)) * m[:, None]; V, F = outward((V, F)); k.bird.add(name, (V, F), None, bone, tint=c, fuse=False, surface="fur")


def mienshao(src, out):
    sibling("hydreigon").B = B
    k = Kit(src, coat="fur"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=WHITE: b.add(n, s, c, bone)
    # neck, breast and the leaning trunk, the hips
    A("trunk", tube([at(212, 180, 0.01), at(216, 232, 0.0), at(224, 284, 0.0), at(240, 344, 0.0), at(268, 404, 0.0), at(292, 440, 0.0)], [21 * Q, 27 * Q, 37 * Q, 36 * Q, 46 * Q, 48 * Q], seg=32, per=8))
    LEGS = (("legR", [(300, 430), (312, 466), (320, 494), (326, 516)], [54, 32, 15, 14], 0.045, ((-10, 30), (8, 34), (26, 28))), ("legL", [(248, 414), (198, 424), (188, 446), (222, 464), (204, 482), (184, 486)], [36, 31, 21, 15, 13, 11], -0.015, ((-28, 8), (-24, 16), (-8, 18))))
    for n, L, R, d, T in LEGS:
        P = [at(x, y, d) for x, y in L]; A(n, tube(P, [r * Q for r in R], seg=24, per=8), n, LILAC); e = L[-1]
        for i, (x, y) in enumerate(T):
            a, z = np.array(at(e[0] + x * 0.3, e[1] + y * 0.25, d + 0.012)), np.array(at(e[0] + x, e[1] + y, d + 0.03 - 0.008 * abs(i - 1))); A(f"toe{n}{i}", tube([a, a + (z - a) * 0.45], [9 * Q, 7.5 * Q], seg=12), n, LILAC); k.add(f"claw{n}{i}", outward(tube([a + (z - a) * 0.35, a + (z - a) * 0.72, z], [6.5 * Q, 5 * Q, 0.6 * Q], seg=12, per=5)), "#F6F4F4", n, fuse=False, surface="shell")
    # the arms: up to the elbow and over it, the fur of the forearm hanging
    A("upR", tube([at(224, 262, 0.055), at(214, 324, 0.095), at(208, 340, 0.1)], [27 * Q, 25 * Q, 21 * Q], seg=22, per=8), "armR"); A("upR2", tube([at(214, 334, 0.098), at(192, 292, 0.115), at(158, 246, 0.12)], [23 * Q, 24 * Q, 19 * Q], seg=22, per=8), "armR"); A("foR", tube([at(158, 244, 0.12), at(128, 282, 0.12), at(106, 336, 0.115), at(98, 384, 0.11)], [19 * Q, 25 * Q, 30 * Q, 30 * Q], seg=24, per=8), "armR")
    A("upL", tube([at(222, 262, -0.02), at(240, 238, -0.055), at(222, 214, -0.066), at(192, 212, -0.055)], [30 * Q, 28 * Q, 22 * Q, 18 * Q], seg=20, per=8), "armL"); A("foL", tube([at(192, 212, -0.055), at(176, 262, -0.035), at(172, 318, -0.03), at(176, 366, -0.03)], [18 * Q, 21 * Q, 22 * Q, 21 * Q], seg=22, per=8), "armL")
    for n, d, T, r in (("armR", 0.11, (((82, 372), (64, 418), (44, 446)), ((98, 380), (88, 430), (64, 468)), ((112, 376), (110, 420), (92, 452))), 16), ("armL", -0.03, (((164, 360), (156, 392), (138, 422)), ((178, 362), (180, 396), (164, 424)), ((188, 358), (196, 388), (190, 408))), 12)):
        for i, L in enumerate(T):
            cord(k, f"sleeve{n}{i}", L, [r, r * 0.92, 1], d + 0.006 * (1 - i), n, -1, LILAC, LILAC, 0.8)
    # the head: small and fine, the muzzle long, two short ears
    A("skull", ell(at(216, 154, 0.02), (47 * Q, 35 * Q, 32 * Q), rot=(0, 8, 0), sub=5), "head"); A("muzzle", tube([at(196, 152, 0.025), at(166, 158, 0.034), at(146, 157, 0.04)], [25 * Q, 13 * Q, 5 * Q], seg=22, per=8), "head"); A("jowl", ell(at(214, 170, 0.02), (32 * Q, 22 * Q, 27 * Q), sub=4), "head"); A("earR", tube([at(252, 156, 0.05), at(276, 156, 0.062), at(292, 160, 0.065)], [16 * Q, 12 * Q, 1.2 * Q], seg=16, per=6), "earR"); A("earL", tube([at(238, 134, -0.01), at(252, 120, -0.018), at(264, 104, -0.022)], [14 * Q, 10 * Q, 1.2 * Q], seg=16, per=6), "earL")
    k.add("nose", ell(at(146, 156, 0.041), (4.6 * Q, 4.6 * Q, 4 * Q), sub=3), ROSE, "head", fuse=False, surface="skin")
    cord(k, "whL", [(164, 152), (150, 134), (152, 104), (166, 72)], [6, 8.5, 9.5, 7], [0.02, 0.018, 0.014, 0.01], "head", 0.72); cord(k, "whR", [(192, 176), (232, 196), (278, 214), (314, 224)], [6, 9, 11, 9], [0.055, 0.085, 0.092, 0.09], "head", 0.62)
    for n, p, T, d in (("a", (164, 78), ((152, 58), (170, 50), (184, 62)), 0.01), ("b", (308, 222), ((334, 210), (338, 226), (326, 238)), 0.09)):
        for i, q in enumerate(T):
            cord(k, f"fork{n}{i}", [p, ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2), q], [6.5, 5, 0.7], d, "head", -1, GOLD, GOLD)
    # the tail
    cord(k, "tail", [(296, 398), (344, 396), (376, 340), (408, 292), (452, 262), (484, 250)], [13, 11, 11, 11, 13, 13], [-0.03, -0.05, -0.055, -0.055, -0.05, -0.05], "tail", 0.78, WHITE, LILAC, 1.0)
    for i, q in enumerate(((522, 234), (532, 248), (514, 260))):
        cord(k, f"tailfork{i}", [(476, 252), ((484 + q[0]) / 2, (252 + q[1]) / 2), q], [11, 9, 0.8], -0.05, "tail", -1, LILAC, LILAC)
    X = lambda P: B.back(P)[0]; b.paint(lambda P: 0.7 * smoothstep(0.02, -0.12, P @ B.N), SHADE, on=["trunk", "up", "fo", "skull", "jowl"]); b.paint(lambda P: 0.7 * smoothstep(0.02, -0.12, P @ B.N), LILACDK, on=["leg"])
    b.paint(lambda P: smoothstep(17, 14, np.abs(X(P)[:, 1] - 331)), LILAC, on=["trunk"]); b.paint(lambda P: smoothstep(366, 372, X(P)[:, 1]), LILAC, on=["foR"]); b.paint(lambda P: smoothstep(350, 356, X(P)[:, 1]), LILAC, on=["foL"]); b.paint(lambda P: smoothstep(402, 407, X(P)[:, 1]), LILAC, on=["trunk", "leg"])
    b.paint(painted(B, [(200, 124), (222, 116), (248, 124), (252, 138), (226, 142)]), LILAC, on=["skull"]); b.paint(painted(B, [(152, 146), (176, 142), (190, 146), (172, 152)]), GOLD, on=["muzzle"]); b.paint(lambda P: 0.5 * np.exp(-((X(P)[:, 0] - 300) / 22) ** 2 - ((X(P)[:, 1] - 424) / 20) ** 2) * (P @ B.N > 0.03), LILACLT, on=["leg"])
    ob = b.build(voxel=0.0058, smooth=4, band=0.004, wband=0.035); C.share(ob, "armR", "body", 0.75); C.share(ob, "armL", "body", 0.75); C.share(ob, "legR", "body", 0.8); C.share(ob, "legL", "body", 0.8)
    EYE = [(-1.0, -0.05), (-0.5, 0.35), (0.2, 0.55), (1.0, 0.75), (0.8, 0.0), (0.35, -0.6), (-0.4, -0.55)]
    def look(u, v):
        c = np.tile(srgb("#F6F0F0"), (len(u), 1)); q = np.hypot((u + 0.02) / 0.52, (v + 0.12) / 0.62); c[q < 1] = srgb(ROSE); c[q < 0.4] = srgb(INK); c[v > 0.12 + 0.18 * u] = srgb(LILAC); c[np.abs(v - 0.12 - 0.18 * u) < 0.07] = srgb(INK); return c
    V, F, _ = k.surfaces[k.name]; tree = BVHTree.FromPolygons(V.tolist(), F); where = []
    for s in (1, -1):
        d = unit(*(B.N * s - B.E * 0.36 + np.array([0, 0, 0.06]))); where.append((np.array(tree.ray_cast(Vector(np.array(at(204, 158, 0.02)) + d * 0.3), Vector(-d))[0]), d))
    D.eyes5(b, k.name, where, (0.0315, 0.0175), EYE, look, LILAC, INK, rim=LILACDK, rimwide=1.12, cut=(0.12, 0.5), shut=1.0, lw=0.22); k.export(out)


if __name__ == "__main__":
    mienshao(*args())
