# Greedent (No. 820) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/greedent.py -- <the export's Greedent.glb> <out.glb>
# From its two pictures: a squirrel in front of its larder. A great round tail of a haystack behind it with twigs caught in the fur, a merry
# buck-toothed face over cheeks like a moustache, crumbs on them, and two small paws held to a full brown belly. In the
# picture's pixels (560) on latias.py's shortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
PINK, PINKLT, PINKDK, BROWN, BROWNLT, BROWNDK, GOLD, WHITE, MOUTH, TONGUE, INK = "#CC9A8C", "#E8C0B4", "#966458", "#8A4C36", "#B0745C", "#5E3022", "#E8A848", "#FAFAF6", "#8E2C36", "#E8808A", "#17131A"
B = L_.Short(290, 548, 0.0019, 0.86); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def soft(P, n=2):
    """An outline with its corners rounded off."""
    P = [np.array(p, float) for p in P]
    for _ in range(n): P = [q for a, c in zip(P, P[1:] + P[:1]) for q in (a * 0.75 + c * 0.25, a * 0.25 + c * 0.75)]
    return [tuple(p) for p in P]


def greedent(src, out):
    k = Kit(src, coat="fur"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=PINK: b.add(n, s, c, bone); T = lambda L, R, sg=28: tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=9); J = lambda n, s, bone, c, m="skin": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    # the tail: a broad wheel of fur, brown along its far edge
    A("tail", ell(at(322, 312, -0.16), (178 * Q, 112 * Q, 224 * Q), sub=6), "tail"); A("tailb", ell(at(196, 330, -0.17), (108 * Q, 92 * Q, 160 * Q), sub=5), "tail", BROWN)
    for i, (L, r, c) in enumerate((([(206, 126, -0.14), (212, 98, -0.13), (206, 70, -0.13)], 19, PINK), ([(420, 124, -0.14), (438, 100, -0.13), (426, 68, -0.13)], 20, PINK), ([(424, 122, -0.14), (440, 124, -0.13), (450, 114, -0.13)], 13, PINK), ([(136, 210, -0.14), (132, 160, -0.13), (160, 112, -0.13)], 22, BROWN), ([(220, 220, -0.11), (252, 206, -0.09), (286, 186, -0.09)], 21, BROWN), ([(226, 236, -0.10), (246, 236, -0.08), (270, 240, -0.08)], 16, BROWN), ([(222, 246, -0.10), (238, 252, -0.08), (252, 268, -0.08)], 13, BROWN), ([(110, 270, -0.15), (76, 280, -0.14), (48, 262, -0.14)], 24, BROWN), ([(112, 294, -0.15), (90, 304, -0.14), (72, 318, -0.14)], 17, BROWN), ([(112, 310, -0.15), (100, 322, -0.14), (82, 328, -0.14)], 13, BROWN), ([(196, 330, -0.08), (180, 334, -0.07), (156, 330, -0.07)], 15, BROWN), ([(170, 440, -0.17), (160, 466, -0.16), (138, 470, -0.16)], 24, BROWN), ([(192, 452, -0.17), (196, 474, -0.16), (188, 490, -0.16)], 22, BROWN))): J(f"twig{i}", T(L, [r, r * 0.9, r * 0.3], 22), "tail", c, "fur")
    # its body in front
    A("body", T([(398, 330, 0.06), (400, 400, 0.06), (400, 452, 0.05), (400, 474, 0.05)], [66, 92, 98, 72], 44)); A("head", ell(at(392, 296, 0.115), (72 * Q, 62 * Q, 62 * Q), sub=5), "head")
    for t, w in (("L", -1), ("R", 1)):
        J("cheek" + t, T([(392 + 14 * w, 318, 0.195), (392 + 58 * w, 326, 0.185), (392 + 88 * w, 308, 0.155), (392 + 98 * w, 282, 0.145)], [32, 38, 23, 3], 30), "head", BROWN, "fur"); J("lip" + t, ell(at(382 + 14 * w, 318, 0.235), (19 * Q, 14 * Q, 13 * Q), sub=4), "head", BROWN, "fur"); [J(f"crumb{t}{i}", ell(at(392 + x * w, y, z), (4.4 * Q, 4 * Q, 4.4 * Q), sub=2), "head", GOLD, "skin") for i, (x, y, z) in enumerate(((46, 302, 0.250), (62, 296, 0.248), (56, 314, 0.258)))]
        J("antler" + t, T([(392 + 28 * w, 246, 0.10), (392 + 33 * w, 222, 0.10)], [18, 15], 20), "head", PINK, "fur"); [J(f"tine{t}{i}", T([(392 + 33 * w, 230, 0.10), (392 + 33 * w + u, 214, 0.10), (392 + 33 * w + u * 1.9, 198, 0.10)], [14.5, 10, 1], 18), "head", BROWN, "fur") for i, u in enumerate((-9, 9))]; J("nub" + t, T([(392 + 52 * w, 258, 0.10), (392 + 58 * w, 238, 0.10)], [15, 6], 18), "head", GOLD, "skin")
        A("arm" + t, T([(400 + 70 * w, 368, 0.09), (400 + 88 * w, 408, 0.15), (400 + 66 * w, 426, 0.21), (400 + 42 * w, 416, 0.245)], [42, 37, 27, 20], 30), "arm" + t); [J(f"fing{t}{i}", T([(400 + 40 * w, 408 + 9 * i, 0.258), (400 + 28 * w, 410 + 8 * i, 0.262)], [8.5, 6], 14), "arm" + t, PINK, "fur") for i in range(3)]
        J("foot" + t, ell(at(400 + 62 * w, 540, 0.17), (27 * Q, 32 * Q, 13 * Q), sub=4), "leg" + t, PINK, "fur"); A("thigh" + t, ell(at(400 + 62 * w, 486, 0.09), (58 * Q, 60 * Q, 56 * Q), sub=4), "leg" + t)
    J("nose", ell(at(384, 306, 0.252), (17 * Q, 9 * Q, 8 * Q), sub=4), "head", GOLD, "skin"); J("maw", ell(at(386, 354, 0.196), (25 * Q, 16 * Q, 31 * Q), sub=4), "head", MOUTH, "skin"); J("tongue", ell(at(388, 368, 0.208), (17 * Q, 13 * Q, 16 * Q), sub=4), "head", TONGUE, "skin"); [J(f"tooth{i}", hull([np.array(at(x + dx, y, z)) for dx in (-6, 6) for y, z in ((332, 0.226), (354, 0.234), (332, 0.246), (354, 0.244))], merge=1), "head", WHITE, "shell") for i, x in enumerate((378, 392))]
    for i, (x, y, u, v) in enumerate(((330, 492, 306, 478), (340, 508, 304, 508), (472, 492, 496, 478), (464, 508, 496, 506))): J(f"tuft{i}", T([(x, y, 0.205), ((x + u) / 2, (y + v) / 2 + 3, 0.222), (u, v, 0.215)], [19, 13, 1], 18), "body", BROWN, "fur")
    X = lambda P: B.back(P)[0]; dep = lambda P: P @ N; poly = lambda O, front=0.0, soft=1.3: (lambda P: smoothstep(soft, -soft, U.apart(X(P), O)) * (P @ N > front))
    b.paint(poly([(352, 392), (400, 384), (450, 392), (478, 430), (482, 480), (460, 516), (400, 530), (344, 516), (326, 470), (332, 424)], 0.04), BROWN, on=["body", "thigh"]); b.paint(lambda P: 0.4 * smoothstep(0.0, -0.34, dep(P)), PINKDK, on=["tail"]); b.paint(lambda P: 0.4 * smoothstep(0.0, -0.34, dep(P)), BROWNDK, on=["tailb"]); b.paint(poly([(340, 292), (362, 270), (388, 284), (412, 268), (440, 288), (440, 310), (340, 312)], 0.1), PINKLT, on=["head"]); b.paint(lambda P: 0.35 * smoothstep(330, 480, X(P)[:, 1]), PINKDK, on=["tail"])
    b.build(voxel=0.0092, smooth=5, band=0.004, wband=0.046)
    EYE = [(math.cos(t), math.sin(t)) for t in np.linspace(0, 2 * math.pi, 25)[:-1]]
    def look(u, v):
        c = np.tile(srgb(INK), (len(u), 1)); c[np.hypot(u / 0.42, (v + 0.12) / 0.62) < 1] = srgb("#5A565E"); c[np.hypot(u + 0.05, v - 0.4) < 0.3] = srgb(WHITE); return c
    L_.eyes(b, k, B, [(at(402, 279, 0.1), N * 0.98 + E * 0.12), (at(368, 282, 0.1), N * 0.98 - E * 0.15)], (0.0195, 0.034), EYE, look, PINKLT, rimwide=1.0, cut=(0.25, 0.4), shut=1.1, lw=0.24); k.export(out)


if __name__ == "__main__":
    greedent(*args())
