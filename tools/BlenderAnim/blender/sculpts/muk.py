# Muk (No. 89) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/muk.py -- <the export's Muk.glb> <out.glb>
# From its two pictures: Grimer grown (grimer.py's sludge): a long low heap that climbs from a trailing skirt to a blunt snout
# hung over a cavern of a mouth, strings of slime between its lips, a narrow sullen eye, one arm thrown out before it and
# one planted on the ground. The pictures face right and are mirrored: M turns their pixels round.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, smoothstep, unit, outward, srgb, args, sibling

G = sibling("grimer"); U, D, C, g = G.U, G.D, G.C, G.g
SLUDGE, LIGHT, DARK, RIPPLE, INK = "#9A7CC4", "#B9A0DC", "#77599F", "#62468A", "#1A151F"
M = lambda X: 255 + (257 - X) * 0.74


def muk(src, out):
    B = U.Board(280, 494, 0.0021, 0.0); Q = B.q; UP = lambda Y: 494 + (Y - 494) * 1.2; at = lambda X, Y, d=0.0: B.at(M(X), UP(Y), d); k = Kit(src, coat="skin"); b = g.Bird(k); A = lambda n, s, bone="body": b.add(n, G.grounded(s), SLUDGE, bone)
    A("skirt", G.pool(at(200, 472), 132 * Q, 150 * Q, 34 * Q, 8, 0.13, G.TURN, 0.9)); A("roll", G.pool(at(214, 436, 0.02), 97 * Q, 116 * Q, 38 * Q, 6, 0.08, G.TURN, 2.2))
    A("heap", tube([at(120, 462, -0.03), at(154, 414, -0.02), at(188, 366, 0.0), at(228, 324, 0.02)], [40 * Q, 66 * Q, 74 * Q, 53 * Q], seg=34, per=8)); A("head", tube([at(214, 330, 0.02), at(256, 312, 0.05), at(304, 320, 0.075), at(334, 334, 0.085)], [52 * Q, 45 * Q, 33 * Q, 19 * Q], seg=28, per=8))
    A("jaw", tube([at(208, 420, 0.06), at(262, 424, 0.1), at(322, 414, 0.1)], [44 * Q, 37 * Q, 21 * Q], seg=26, per=8)); A("cheek", tube([at(206, 338, 0.09), at(200, 380, 0.11), at(214, 418, 0.115)], [30 * Q, 30 * Q, 30 * Q], seg=22, per=8))
    # the arm thrown out (the figure's own right, -X) and the one planted beside the mouth
    A("armL", tube([at(296, 394, -0.02), at(340, 382, 0.02), at(362, 386, 0.09), at(376, 413, 0.14)], [36 * Q, 33 * Q, 32 * Q, 27 * Q], seg=24, per=8), "armL"); G.blunt(b, "fingerL", at(372, 411, 0.14), (at(394, 442, 0.145), at(368, 451, 0.175), at(340, 438, 0.18)), 13.5 * Q, "armL", SLUDGE)
    A("armR", tube([at(160, 382, 0.06), at(132, 402, 0.12), at(114, 440, 0.16), at(110, 470, 0.175)], [40 * Q, 35 * Q, 30 * Q, 26 * Q], seg=24, per=8), "armR"); G.blunt(b, "fingerR", at(110, 470, 0.175), (at(88, 483, 0.185), at(110, 486, 0.22), at(140, 484, 0.215)), 12.5 * Q, "armR", SLUDGE)
    b.paint(lambda P: 0.5 * smoothstep(0.13, 0.0, P[:, 2]) + 0.4 * smoothstep(0.02, -0.13, P @ B.N), DARK); b.paint(lambda P: 0.7 * np.exp(-((B.back(P)[0] - np.array([M(236), UP(296)])) ** 2).sum(1) / 1000) * (P @ B.N > -0.02), LIGHT, on=["head", "heap"])
    R = [[(176, 312), (214, 296), (258, 286)], [(150, 350), (182, 340), (206, 346)], [(262, 334), (290, 340), (316, 330)], [(118, 380), (150, 372), (176, 384)], [(86, 428), (118, 440), (140, 432)], [(330, 366), (344, 384), (336, 404)], [(372, 362), (388, 382), (378, 404)], [(150, 420), (196, 412), (240, 424)], [(60, 470), (110, 456), (160, 470), (200, 462)], [(226, 462), (270, 450), (320, 460)], [(244, 436), (280, 444), (310, 436)]]
    b.paint(G.ripples(B, [[(M(x), UP(y)) for x, y in l] for l in R], 5.0), RIPPLE)
    # the cavern of the mouth, the tongue in it, the strings of slime
    b.add("maw", U.B.flat(ell(at(262, 374, 0.045), (66 * Q, 62 * Q, 42 * Q), sub=5), 0.0, 1.0), G.MAW, "body", fuse=False); b.add("tongue", ell(at(270, 394, 0.08), (50 * Q, 50 * Q, 17 * Q), sub=5), G.TONGUE, "body", fuse=False)
    for i, (x, d, r) in enumerate(((328, 0.13, 0.0042), (262, 0.2, 0.0042))):
        b.add(f"string{i}", outward(tube([at(x - 2, 338, d - 0.045), at(x, 374, d), at(x - 1, 416, d - 0.005)], [r * 2.1, r, r * 2.1], seg=12, per=8)), SLUDGE, "body", fuse=False, surface="skin")
    b.build(voxel=0.0072, smooth=6, band=0.004, wband=0.04)
    V, F, _ = k.surfaces[k.name]; tree = BVHTree.FromPolygons(V.tolist(), F); EYE = [(-1.0, -0.5), (-0.3, 0.05), (0.4, 0.42), (1.0, 0.55), (0.8, -0.2), (0.3, -0.6), (-0.4, -0.75)]; E = []
    def look(u, v):
        c = np.tile(srgb("#F3F1F6"), (len(u), 1)); c[np.hypot((u + 0.12) / 0.17, (v + 0.12) / 0.24) < 1] = srgb(INK); return c
    for s in (1, -1):
        m = unit(*(B.N * s * 0.86 - B.E * 0.4 + np.array([0, 0, 0.34]))); E.append((np.array(tree.ray_cast(Vector(at(262, 316, 0.03) + m * 0.5), Vector(-m))[0]), m))
    D.eyes5(b, k.name, E, (0.04, 0.025), EYE, look, SLUDGE, INK, rim=INK, rimwide=1.18, cut=(0.12, 0.35), shut=1.0, lw=0.2)
    k.export(out)


if __name__ == "__main__":
    muk(*args())
