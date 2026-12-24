# Fraxure (No. 611) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/fraxure.py -- <the export's Fraxure.glb> <out.glb>
# From its two pictures: a stout young dragon with its mouth thrown open and its arms flung wide. A great green helmeted
# head with a horn of a crest and a second behind it, black round a red eye, two long tusks like spears, red at the
# points; a green mantle over the shoulders that comes to a point on a broad grey body, three red scales on the belly,
# heavy legs with red claws, and a short thick tail that ends in red. Laid out in the picture's pixels on lugia.py's Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, smoothstep, unit, outward, srgb, args, sibling

Z = sibling("zekrom"); L_, U, C, D, g, painted = Z.L_, Z.U, Z.C, Z.D, Z.g, Z.painted; squash = sibling("hydreigon").squash
GREEN, GREENLT, GREENDK, GREY, GREYLT, GREYDK, RED, REDDK, TUSK, MOUTH, TONGUE, SEAM, INK = "#7FA83A", "#A6CC5C", "#54762A", "#7C7977", "#9A9795", "#585554", "#D2413C", "#982A2C", "#B4B1AE", "#7E2430", "#F0A3A0", "#48662A", "#141214"
B = U.Board(290, 545, 0.0013, 0.0); Q = B.q; at = B.at
Z.B, Z.Q, Z.at = B, Q, at


def tusk(k, name, L, R, d, cut):
    P = [at(x, y, e) for (x, y), e in zip(L, d)]; V, F = tube(P, [r * Q for r in R], seg=20, per=14); sibling("hydreigon").B = B; V = np.array(V); S = np.array(C.spline(P, per=30)); i = np.argmin(((V[:, None] - S[None]) ** 2).sum(2), 1); t = i / (len(S) - 1); m = smoothstep(cut - 0.012, cut + 0.012, t); c = srgb(TUSK) + (srgb(RED) - srgb(TUSK)) * m[:, None]; V, F = outward((V, F)); k.bird.add(name, (V, F), None, "head", tint=c, fuse=False, surface="shell")


def fraxure(src, out):
    k = Kit(src, coat="scales"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=GREY: b.add(n, s, c, bone)
    # the broad body, the mantle over it
    A("belly", tube([at(300, 336, 0.0), at(300, 394, 0.01), at(302, 440, 0.01)], [90 * Q, 98 * Q, 84 * Q], seg=38, per=8)); A("mantle", tube([at(252, 246, 0.0), at(286, 288, 0.0), at(300, 334, 0.0)], [72 * Q, 86 * Q, 93 * Q], seg=38, per=8), c=GREEN)
    for n, L, R, d, T in (("legR", [(370, 408), (396, 446), (408, 492)], [58, 56, 40], 0.06, ((-64, 38), (-22, 52), (24, 52), (56, 36))), ("legL", [(230, 412), (206, 442), (184, 490)], [50, 46, 33], -0.02, ((-48, 30), (-22, 34), (4, 34), (30, 28)))):
        A(n, tube([at(x, y, d + 0.012 * i) for i, (x, y) in enumerate(L)], [r * Q for r in R], seg=28, per=8), n); e = L[-1]; A(n + "foot", tube([at(e[0] - 8, e[1] + 14, d + 0.03), at(e[0] + 10, e[1] + 16, d + 0.03)], [30 * Q, 30 * Q], seg=22), n)
        for i, (x, y) in enumerate(T):
            z = d + 0.024 + 0.045 * math.sin((i + 0.5) / 4 * math.pi); a, w = np.array(at(e[0] + x * 0.5, e[1] + 20, z)), np.array(at(e[0] + x, e[1] + y, z + 0.02)); k.add(f"claw{n}{i}", outward(tube([a, (a + w) / 2 + (0, 0, 0.007), w], [15 * Q, 12 * Q, 1.2 * Q], seg=16, per=6)), RED, n, fuse=False, surface="shell")
    # the arms flung out, red three-fingered hands
    A("shR", ell(at(352, 262, 0.055), (34 * Q, 32 * Q, 33 * Q), sub=4), "armR", GREEN); A("armR", tube([at(356, 262, 0.055), at(396, 268, 0.075), at(434, 268, 0.09)], [27 * Q, 23 * Q, 17 * Q], seg=20, per=8), "armR", GREEN); A("armL", tube([at(210, 318, -0.01), at(172, 322, 0.0), at(136, 324, 0.01)], [28 * Q, 22 * Q, 15 * Q], seg=20, per=8), "armL", GREEN)
    for n, h, d, T in (("armR", (434, 268), 0.09, ((466, 236), (490, 268), (468, 298))), ("armL", (136, 324), 0.01, ((112, 298), (90, 322), (108, 350)))):
        p = np.array(at(*h, d)); k.add("palm" + n, ell(p, (18 * Q,) * 3, sub=4), RED, n, fuse=False, surface="skin")
        for i, q in enumerate(T):
            e = np.array(at(*q, d + 0.008)); k.add(f"finger{n}{i}", outward(tube([p, p + (e - p) * 0.6, e], [13 * Q, 10 * Q, 2.5 * Q], seg=14, per=6)), RED, n, fuse=False, surface="skin")
    # the tail
    P = [at(388, 396, -0.03), at(446, 384, -0.05), at(490, 338, -0.055), at(515, 268, -0.055)]; A("tail", tube(P, [62 * Q, 42 * Q, 26 * Q, 1.6 * Q], seg=26, per=8), "tail")
    # the head: a helm, a blunt snout, the under jaw thrown down
    A("skull", ell(at(196, 180, 0.03), (72 * Q, 58 * Q, 56 * Q), rot=(0, 6, 0), sub=5), "head", GREEN); A("snout", tube([at(172, 190, 0.045), at(140, 196, 0.06), at(124, 202, 0.066)], [44 * Q, 32 * Q, 20 * Q], seg=28, per=8), "head", GREEN); A("jaw", tube([at(232, 224, 0.03), at(222, 276, 0.045), at(186, 300, 0.07), at(160, 296, 0.08)], [36 * Q, 34 * Q, 27 * Q, 18 * Q], seg=26, per=8), "head"); A("lip", tube([at(250, 214, 0.05), at(190, 214, 0.075), at(136, 212, 0.08)], [16 * Q, 15 * Q, 12 * Q], seg=20, per=8), "head")
    A("crest", B.flat(tube([at(196, 142, 0.02), at(208, 116, 0.015), at(217, 88, 0.01)], [40 * Q, 24 * Q, 1.5 * Q], seg=24, per=8), 0.015, 0.6), "head", GREEN); A("crest2", B.flat(tube([at(286, 210, -0.005), at(282, 168, -0.012), at(270, 126, -0.015)], [44 * Q, 28 * Q, 1.5 * Q], seg=24, per=8), -0.01, 0.6), "body", GREEN)
    A("cheek", ell(at(212, 244, 0.03), (56 * Q, 56 * Q, 62 * Q), sub=5), "head")
    b.add("maw", ell(at(176, 247, 0.112), (42 * Q, 34 * Q, 41 * Q), rot=(0, 16, 0)), MOUTH, "head", carve=True); k.add("tongue", ell(at(182, 268, 0.076), (30 * Q, 24 * Q, 14 * Q), rot=(0, 24, 0), sub=4), TONGUE, "head", fuse=False, surface="skin")
    tusk(k, "tuskR", [(186, 214), (248, 206), (320, 198), (410, 192)], [9, 14, 14, 0.8], [0.1, 0.13, 0.14, 0.135], 0.56); tusk(k, "tuskL", [(140, 216), (104, 238), (74, 254), (36, 272)], [8, 13, 12, 0.8], [0.04, 0.03, 0.025, 0.02], 0.62)
    # colour: the grey mask, the mantle's point, red scales, the red of the tail
    X = lambda P: B.back(P)[0]
    b.paint(painted(B, [(112, 196), (140, 184), (172, 186), (196, 166), (246, 164), (262, 184), (262, 232), (232, 330), (120, 320), (100, 220)], ease=False), GREY, on=["skull", "snout", "lip"]); b.paint(lambda P: (P @ B.N < 0.02) * smoothstep(188, 194, X(P)[:, 1]) * (X(P)[:, 0] < 210), GREY, on=["skull", "snout"])
    edge = lambda x: np.interp(x, [180, 206, 254, 300, 400], [326, 334, 394, 356, 340]); b.paint(lambda P: np.where(P @ B.N > 0, smoothstep(3, -3, X(P)[:, 1] - edge(X(P)[:, 0])), smoothstep(3, -3, X(P)[:, 1] - 344)), GREEN, on=["belly", "mantle"]); b.paint(lambda P: np.where(P @ B.N > 0, smoothstep(-3, 3, X(P)[:, 1] - edge(X(P)[:, 0])), smoothstep(-3, 3, X(P)[:, 1] - 344)), GREY, on=["mantle"])
    b.paint(lambda P: 0.6 * smoothstep(0.02, -0.13, P @ B.N) * (X(P)[:, 1] < 344), GREENDK, on=["skull", "mantle", "crest", "arm", "sh"]); b.paint(lambda P: 0.6 * smoothstep(0.02, -0.13, P @ B.N) * (X(P)[:, 1] > 344), GREYDK, on=["belly", "leg", "tail"]); b.paint(lambda P: 0.6 * np.exp(-((X(P)[:, 0] - 176) / 34) ** 2 - ((X(P)[:, 1] - 146) / 16) ** 2), GREENLT, on=["skull"]); b.paint(lambda P: 0.5 * np.exp(-((X(P)[:, 0] - 392) / 26) ** 2 - ((X(P)[:, 1] - 424) / 24) ** 2) * (P @ B.N > 0.05), GREYLT, on=["leg"])
    for O in ([(236, 392), (258, 408), (280, 432), (270, 452), (244, 448), (232, 420)], [(296, 412), (326, 420), (332, 436), (314, 442), (298, 430)], [(280, 464), (308, 466), (312, 474), (298, 488)]):
        b.paint(painted(B, O, ease=False), RED, on=["belly"])
    b.paint(lambda P: smoothstep(330, 324, X(P)[:, 1]) * (X(P)[:, 0] > 462), RED, on=["tail"])
    ob = b.build(voxel=0.0066, smooth=4, band=0.004, wband=0.035); C.share(ob, "armR", "body", 0.8); C.share(ob, "armL", "body", 0.8); C.share(ob, "tail", "body", 0.6)
    EYE = [(-1.0, -0.25), (-0.5, 0.45), (0.3, 0.85), (1.0, 0.95), (1.0, 0.0), (0.6, -0.8), (-0.5, -0.8)]
    def look(u, v):
        c = np.tile(srgb(INK), (len(u), 1)); q = np.hypot((u - 0.02) / 0.42, (v + 0.02) / 0.74); c[q < 1] = srgb("#E04438"); c[q < 0.44] = srgb(INK); c[np.hypot((u + 0.12) / 0.1, (v - 0.32) / 0.16) < 1] = 1.0; return c
    L_.eyes(b, k, B, [(at(214, 186, 0.03), B.N * s - B.E * 0.3 + np.array([0, 0, 0.12])) for s in (1, -1)], (0.0345, 0.0255), EYE, look, GREY, rimwide=1.06, cut=(0.12, 0.5), shut=1.0, lw=0.22); k.export(out)


if __name__ == "__main__":
    fraxure(*args())
