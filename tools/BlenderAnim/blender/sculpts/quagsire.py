# Quagsire (No. 195) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/quagsire.py -- <the export's Quagsire.glb> <out.glb>
# From its two pictures: a happy sack of a salamander. No neck, no shoulders and no worry: a dome of a head with two dots
# for eyes over a grin as wide as it goes, one hand on its belly and the other up to say hello. The female's fin is the
# smaller. In the picture's pixels (560) on latias.py's shortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
BLUE, BLUELT, BLUEDK, VIOLET, NAVY, MOUTH, TONGUE, INK = "#6CBEDE", "#A6E2F2", "#3E86AC", "#7C6CC6", "#22405E", "#7E2A34", "#EE8E92", "#17131A"
B = L_.Short(300, 546, 0.0018, 0.88); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def quagsire(src, out, female=False):
    k = Kit(src, coat="skin"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=BLUE: b.add(n, s, c, bone); T = lambda L, R, sg=30: tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=9)
    A("trunk", T([(289, 176, 0.0), (297, 260, 0.0), (302, 330, 0.0), (306, 400, 0.0)], [103, 108, 119, 129], 48)); A("belly", ell(at(306, 410, 0.0), (134 * Q, 124 * Q, 112 * Q), sub=5)); A("chest", ell(at(304, 300, 0.0), (112 * Q, 104 * Q, 116 * Q), sub=5)); A("skull", ell(at(289, 172, 0.0), (109 * Q, 102 * Q, 102 * Q), sub=5), "head"); A("snout", ell(at(270, 194, 0.06), (92 * Q, 76 * Q, 70 * Q), sub=5), "head")
    A("armR", T([(376, 306, 0.04), (412, 276, 0.06), (438, 232, 0.075), (454, 208, 0.08)], [40, 33, 29, 27]), "armR"); A("armL", T([(236, 296, 0.13), (242, 344, 0.20), (264, 386, 0.245), (274, 400, 0.25)], [34, 31, 32, 30]), "armL")
    for i, (x, y) in enumerate(((432, 188), (458, 180), (482, 196))):
        A(f"fingR{i}", T([(454, 210, 0.082), (x, y, 0.09)], [17, 14], 20), "armR")
    for i, (x, y) in enumerate(((262, 428), (289, 430), (312, 414))):
        A(f"fingL{i}", T([(276, 400, 0.256), (x, y, 0.266)], [17, 14], 20), "armL")
    for t, x, s in (("L", 206, -1), ("R", 392, 1)):
        A("foot" + t, T([(x - s * 40, 500, 0.02), (x, 520, 0.05)], [42, 27]), "leg" + t)
        for i in (-1, 0, 1):
            A(f"toe{t}{i}", T([(x + i * 18, 522, 0.07), (x + s * 5 + i * 23, 531, 0.105 - abs(i) * 0.012)], [16, 14], 20), "leg" + t)
    A("tail", T([(212, 460, -0.06), (166, 476, -0.09), (126, 456, -0.10), (108, 430, -0.10)], [48, 52, 44, 30]), "tail")
    # fins: a violet one down its back, a dark one on the tail
    z = 0.62 if female else 1.0; L = [(296, 96), (316, 170), (330, 250), (336, 330), (326, 410)]; e = [-0.13, -0.18, -0.185, -0.205, -0.19]; V, F = tube([np.array(at(x, y, 0.0)) + N * (d * 0.92 - 0.028 * z) for (x, y), d in zip(L, e)], [r * Q for r in (6, 13, 16, 14, 5)], seg=20, per=9); b.add("fin", outward(sibling("hydreigon").squash((V, F), [np.array(at(x, y, 0.0)) + N * (d * 0.92 - 0.028 * z) for (x, y), d in zip(L, e)], 0.8)) if False else outward((V, F)), VIOLET, "body", fuse=False, surface="skin")
    b.add("tailfin", outward(T([(200, 416, -0.10), (166, 426, -0.10), (128, 410, -0.105), (100, 398, -0.105)], [5, 10, 9, 5], 18)), NAVY, "tail", fuse=False, surface="skin")
    X = lambda P: B.back(P)[0]; dep = lambda P: P @ N; poly = lambda O, front=0.0, soft=1.3: (lambda P: smoothstep(soft, -soft, U.apart(X(P), O)) * (P @ N > front)); HD = ["skull", "snout", "chest", "trunk"]
    b.paint(lambda P: 0.45 * smoothstep(0.02, -0.18, dep(P)), BLUEDK); b.paint(lambda P: 0.35 * smoothstep(420, 520, X(P)[:, 1]), BLUEDK, on=["belly", "foot"]); b.paint(lambda P: 0.55 * np.exp(-((X(P)[:, 0] - 262) / 36) ** 2 - ((X(P)[:, 1] - 100) / 14) ** 2) * (dep(P) > 0), BLUELT, on=["skull"])
    b.paint(poly([(203, 200), (240, 194), (280, 186), (320, 178), (357, 170), (354, 194), (344, 216), (326, 238), (300, 252), (272, 256), (246, 248), (224, 232), (210, 214)], 0.05), MOUTH, on=HD); b.paint(poly([(228, 230), (250, 214), (284, 204), (318, 204), (340, 212), (324, 234), (300, 248), (272, 252), (248, 245)], 0.05), TONGUE, on=HD)
    tree = b.skin(0.0068, 4); Z = sibling("zekrom"); Z.B, Z.Q, Z.at = B, Q, at; Z.seams(k, tree, [[(250, 160), (254, 165)], [(270, 158), (274, 163)]], 0.0, "head", 0.0026)
    b.build(voxel=0.0068, smooth=4, band=0.0035, wband=0.04)
    a = np.linspace(0, 2 * math.pi, 21)[:-1]; EYE = [(math.cos(t), math.sin(t)) for t in a]
    def look(u, v):
        c = np.tile(srgb(INK), (len(u), 1)); c[np.hypot(u + 0.25, v - 0.35) < 0.28] = srgb("#FFFFFF"); return c
    L_.eyes(b, k, B, [(at(334, 122, 0.0), N * 0.86 + E * 0.36 + UP * 0.32), (at(202, 142, 0.0), N * 0.62 - E * 0.74 + UP * 0.2)], (0.0135, 0.0155), EYE, look, BLUE, rimwide=1.02, cut=(0.1, 0.5), shut=1.7, lw=0.24); k.export(out)


if __name__ == "__main__":
    quagsire(*args())
