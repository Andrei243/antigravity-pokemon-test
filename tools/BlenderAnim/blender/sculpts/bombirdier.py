# Bombirdier (No. 962) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/bombirdier.py -- <the export's Bombirdier.glb> <out.glb>
# From its two pictures: a stork with a delivery and no scruples. A long white neck over a white apron so long that it lies in a bag on the
# ground, a sly lidded eye, a red bill with a knob on its end, one white wing thrown out in black fingers and black tails
# behind red legs. In the picture's pixels (560) on latias.py's shortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
WHITE, WHITEDK, BLACK, BLACKLT, RED, REDLT, REDDK, INK = "#F2EAEE", "#C4B8C4", "#3A3434", "#5E5656", "#DC4450", "#F47C84", "#982632", "#17131A"
B = L_.Short(262, 546, 0.00172, 0.80); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def soft(P, n=2):
    """An outline with its corners rounded off."""
    P = [np.array(p, float) for p in P]
    for _ in range(n): P = [q for a, c in zip(P, P[1:] + P[:1]) for q in (a * 0.75 + c * 0.25, a * 0.25 + c * 0.75)]
    return [tuple(p) for p in P]


def bombirdier(src, out):
    k = Kit(src, coat="fur"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=WHITE: b.add(n, s, c, bone); T = lambda L, R, sg=28: tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=9); J = lambda n, s, bone, c, m="skin": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    A("body", T([(150, 226, 0.0), (160, 280, 0.0), (162, 340, 0.0)], [58, 66, 54], 40)); A("neck", T([(124, 250, 0.02), (126, 200, 0.02), (152, 142, 0.01), (174, 96, 0.0), (180, 60, 0.0)], [58, 40, 24, 21, 24], 32), "head"); A("head", ell(at(172, 54, 0.0), (40 * Q, 34 * Q, 36 * Q), sub=5), "head")
    A("apron", T([(118, 230, 0.045), (118, 310, 0.055), (124, 380, 0.05), (120, 440, 0.045), (100, 490, 0.045), (66, 516, 0.05)], [48, 56, 42, 36, 36, 32], 38)); J("bag", ell(at(62, 522, 0.055), (62 * Q, 48 * Q, 25 * Q), sub=5), "body", WHITE, "fur"); [J(f"fold{i}", tube([np.array(at(64 + (x - 64) * f, y, 0)) + N * (0.055 + 48 * Q * z) for x, y, z, f in L], [0.0022] * len(L), seg=6, per=4), "body", WHITEDK, "fur") for i, L in enumerate(([(20, 526, 0.75, 1), (40, 512, 0.90, 1), (66, 508, 0.88, 1)], [(38, 536, 0.86, 1), (56, 524, 1.02, 1), (84, 518, 0.98, 1)]))]
    for i, (u, v) in enumerate(((206, 8), (220, 18), (228, 32), (226, 48))): J(f"crest{i}", T([(196, 44, 0.0), ((196 + u) / 2 + 2, (44 + v) / 2, 0.0), (u, v, 0.0)], [11, 12, 6], 18), "head", WHITE, "fur")
    J("billT", T([(166, 64, 0.0), (126, 80, 0.0), (76, 96, 0.0)], [19, 11, 5.5], 24), "head", RED, "shell"); J("billB", T([(160, 78, 0.0), (118, 90, 0.0), (74, 100, 0.0)], [11, 7, 4], 20), "head", RED, "shell"); J("knob", ell(at(60, 100, 0.0), (15 * Q, 9 * Q, 10 * Q), sub=4), "head", RED, "shell")
    # the near wing, thrown out: white coverts over black fingers
    leaf_ = lambda n, G, w, col, bone, z: J(n, (lambda V, F: (np.array(V) - N * ((np.array(V) - np.array(at(*G[1]))) @ N)[:, None] * 0.55, F))(*T([(x, y, d + z) for x, y, d in G], [w * 0.55, w, w * 0.92, w * 0.35], 20)), bone, col, "fur")
    for i, (G, w) in enumerate((([(366, 206, 0.12), (430, 194, 0.14), (500, 190, 0.15), (556, 200, 0.15)], 19), ([(356, 224, 0.12), (420, 232, 0.14), (480, 252, 0.15), (520, 272, 0.15)], 19), ([(340, 240, 0.115), (392, 266, 0.13), (440, 304, 0.14), (474, 328, 0.14)], 18), ([(316, 254, 0.11), (346, 284, 0.12), (376, 322, 0.13), (396, 350, 0.13)], 16), ([(294, 268, 0.105), (316, 298, 0.115), (336, 336, 0.12), (346, 356, 0.12)], 15), ([(270, 280, 0.10), (286, 312, 0.11), (296, 342, 0.115), (300, 362, 0.115)], 15), ([(246, 280, 0.10), (252, 312, 0.105), (254, 336, 0.11), (252, 354, 0.11)], 14))): leaf_(f"finger{i}", G, w, BLACK, "wingL", -0.006)
    J("wingarm", T([(166, 236, 0.09), (206, 266, 0.105), (250, 270, 0.11), (296, 238, 0.115), (340, 204, 0.12), (392, 190, 0.13)], [20, 25, 24, 25, 23, 6], 26), "wingL", WHITE, "fur")
    for i, (x, y, u, v, d) in enumerate(((372, 198, 396, 212, 0.13), (350, 212, 380, 236, 0.13), (330, 226, 358, 258, 0.125), (308, 240, 330, 276, 0.122), (286, 254, 302, 294, 0.12), (264, 266, 274, 308, 0.118), (240, 272, 246, 316, 0.115), (218, 270, 218, 306, 0.112))): leaf_(f"covert{i}", [(x, y - 8, d), ((x * 2 + u) / 3, (y * 2 + v) / 3, d + 0.004), ((x + u * 2) / 3, (y + v * 2) / 3, d + 0.004), (u, v, d)], 15, WHITE, "wingL", 0.004)
    J("shR", ell(at(108, 226, 0.02), (18 * Q, 30 * Q, 34 * Q), sub=4), "wingR", WHITE, "fur"); J("shL", ell(at(160, 192, 0.02), (13 * Q, 16 * Q, 24 * Q), sub=4), "body", WHITE, "fur")
    for i, (G, w) in enumerate((([(196, 232, -0.10), (222, 292, -0.135), (232, 352, -0.13), (236, 402, -0.12)], 34), ([(168, 236, -0.11), (190, 300, -0.14), (200, 360, -0.135), (206, 408, -0.12)], 34))): leaf_(f"far{i}", G, w, BLACK if i else WHITE, "wingR", 0.0)
    # black tails
    for i, (G, w) in enumerate((([(176, 300, 0.07), (178, 344, 0.075), (172, 384, 0.07), (166, 408, 0.06)], 30), ([(200, 300, 0.05), (212, 346, 0.05), (218, 390, 0.045), (222, 420, 0.04)], 30), ([(206, 300, -0.01), (226, 346, -0.01), (238, 388, -0.01), (246, 422, -0.01)], 30), ([(180, 300, -0.06), (194, 344, -0.06), (200, 384, -0.06), (204, 412, -0.055)], 30), ([(160, 304, -0.075), (160, 344, -0.08), (156, 380, -0.075), (152, 402, -0.07)], 28))): leaf_(f"tail{i}", G, w, BLACK, "tail", 0.0)
    for t, L, d, bn in (("L", [(176, 390, 0.045), (180, 430, 0.05), (170, 470, 0.05), (160, 512, 0.05)], 0.05, "legL"), ("R", [(182, 390, -0.045), (178, 430, -0.05), (190, 470, -0.05), (196, 496, -0.05)], -0.05, "legR")): J("shank" + t, T(L, [13, 9, 9.5, 10], 18), bn, RED, "shell"); x, y, _z = L[3]; [J(f"toe{t}{i}", T([(x, y, d), (x + u * 0.5, y + v * 0.6, d + w * 0.6), (x + u, y + v, d + w)], [10, 8, 5], 16), bn, RED, "shell") for i, (u, v, w) in enumerate(((-44, 24, 0.0), (-26, 26, 0.045), (26, 14, 0.02)))]; [J(f"nail{t}{i}", T([(x + u, y + v, d + w), (x + u * 1.22, y + v * 1.0 + 6, d + w * 1.15)], [5, 0.9], 10), bn, BLACK, "shell") for i, (u, v, w) in enumerate(((-44, 24, 0.0), (-26, 26, 0.045), (26, 14, 0.02)))]
    X = lambda P: B.back(P)[0]; dep = lambda P: P @ N; poly = lambda O, front=0.0, soft=1.3: (lambda P: smoothstep(soft, -soft, U.apart(X(P), O)) * (P @ N > front))
    b.paint(lambda P: 0.35 * smoothstep(300, 470, X(P)[:, 1]) * (X(P)[:, 0] > 120), WHITEDK, on=["apron", "body"])
    from mathutils import Vector
    tree = b.skin(0.007, 4); on = lambda x, y: (lambda h: 0.0 if h is None else 0.6 - (Vector(at(x, y, 0.6)) - h).length)(tree.ray_cast(Vector(at(x, y, 0.6)), Vector(-N))[0]); Z = sibling("zekrom"); Z.B, Z.Q, Z.at = B, Q, at
    def line(n, pts, r, col, bone, s=1, up=0.0006, rays=None):
        R = [tree.ray_cast(Vector(np.array(at(x, y, 0.0)) + N * 0.5 * s), Vector(-N * s))[0] for x, y in pts]; R = [np.array(p) + N * s * up for p in R if p is not None]; J(n, tube(R, [r] * len(R), seg=8, per=5), bone, col)
    [line(f"lash{s}", [(142, 58), (160, 48), (180, 46), (190, 50), (196, 42)], 0.0030, INK, "head", s) for s in (1, -1)]; [line(f"smile{s}", [(156, 76), (170, 76), (180, 66)], 0.0018, REDDK, "head", s) for s in (1, -1)]
    b.build(voxel=0.0062, smooth=4, band=0.0028, wband=0.034)
    EYE = [(-0.98, -0.45), (-0.4, 0.15), (0.2, 0.45), (0.95, 0.60), (0.70, 0.0), (0.1, -0.38), (-0.5, -0.55)]
    def look(u, v):
        c = np.tile(srgb(INK), (len(u), 1)); c[np.hypot((u + 0.12) / 0.16, (v - 0.10) / 0.20) < 1] = srgb("#FFFFFF"); return c
    L_.eyes(b, k, B, [(at(166, 52, 0.0), N * 0.97 - E * 0.2), (at(166, 52, 0.0), -N * 0.97 - E * 0.2)], (0.036, 0.026), EYE, look, WHITE, rimwide=1.0, cut=(0.15, 0.15), shut=0.9, lw=0.22); k.export(out)


if __name__ == "__main__":
    bombirdier(*args())
