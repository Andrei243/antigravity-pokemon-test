# Zacian (No. 888) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/zacian.py -- <the export's Zacian.glb> <out.glb>
# From its two pictures: a hero's wolf in an old coat. A blue mantle that hangs in long points from the throat and in a torn hem along the
# belly, cream legs in black shoes, a rope of pink plaits looped from collar to hip on each side, a pink crest at the shoulder
# and a long pink tail. In the picture's pixels (560) on latias.py's shortened Board, the picture turned about.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
BLUE, BLUELT, BLUEDK, PINK, PINKLT, PINKDK, CREAM, CREAMDK, BLACK, YEL, WHITE, INK = "#3E90DC", "#86C0F2", "#265E9C", "#E48A78", "#F6B8AA", "#A85646", "#F4EAD8", "#C6B49A", "#2A2628", "#F0D050", "#FAFAF6", "#17131A"
B = L_.Short(290, 548, 0.0019, 0.82); Q = B.q; at = lambda x, y, d: B.at(560 - x, y, d); E = -unit(*B.E); N = B.N; UP = np.array([0, 0, 1.0]); MX = lambda P: [(560 - x, y) for x, y in P][::-1]


def zacian(src, out):
    k = Kit(src, coat="fur"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=BLUE: b.add(n, s, c, bone); T = lambda L, R, sg=28: tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=9); J = lambda n, s, bone, c, m="skin": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    X = lambda P: B.back(P)[0] * np.array([-1.0, 1.0]) + np.array([560.0, 0.0])
    def limb(t, L, R, bone, col): A("limb" + t, T(L, R, 28), bone, col)
    def tuft(n, x, y, u, v, d, r, bone, col, e=0.0): J(n, T([(x, y, d), ((x + u) / 2 + 2, (y + v) / 2, d + 0.010 + e / 2), (u, v, d + e)], [r, r * 0.72, 0.9], 13), bone, col, "fur")
    A("body", T([(372, 312, 0.0), (300, 314, 0.0), (240, 306, 0.0), (178, 306, 0.0)], [72, 58, 50, 58], 42)); A("neck", T([(396, 306, 0.0), (430, 256, 0.0), (468, 220, 0.0)], [66, 52, 42], 36), "head"); A("head", ell(at(482, 216, 0.0), (42 * Q, 38 * Q, 38 * Q), sub=5), "head"); A("snout", T([(494, 228, 0.0), (520, 238, 0.0), (538, 242, 0.0)], [29, 19, 12], 28), "head", CREAM); J("nose", ell(at(545, 238, 0.0), (7 * Q, 9 * Q, 7 * Q), sub=3), "head", PINK, "skin")
    J("earN", T([(462, 202, 0.030), (478, 178, 0.042), (487, 150, 0.046)], [17, 14, 0.9], 22), "head", BLUE, "fur"); J("earNi", T([(474, 196, 0.046), (482, 178, 0.058), (487, 160, 0.055)], [7, 6, 0.9], 16), "head", BLACK, "fur"); J("earF", T([(480, 198, -0.045), (496, 180, -0.060), (512, 166, -0.066), (522, 180, -0.066)], [16, 14, 9, 1], 22), "head", BLUE, "fur")
    # the mantle's long points at the throat, its hem, the rump's shag
    for s in (1, -1):
        for i, (x, y, u, v, r) in enumerate(((458, 262, 472, 408, 24), (436, 300, 438, 462, 28), (416, 320, 418, 442, 24), (396, 340, 372, 420, 22), (478, 250, 488, 330, 15))): tuft(f"mantle{s}{i}", x, y, u, v, (0.050 + 0.012 * i) * s, r, "head" if i in (0, 4) else "body", BLUE, 0.012 * s)
        for i, (x, u) in enumerate(((338, 332), (314, 306), (290, 284), (266, 258), (242, 236), (220, 210))): tuft(f"hem{s}{i}", x, 346 - 3 * i, u, 390 - 6 * i, 0.070 * s, 15, "body", BLUE)
        for i, (x, y, u, v) in enumerate(((152, 350, 118, 420), (160, 380, 112, 470), (166, 400, 104, 494), (140, 320, 116, 372))): tuft(f"shag{s}{i}", x, y, u, v, 0.090 * s, 22 - 2 * i, "hindL" if s > 0 else "hindR", BLUE)
    for i, (x, y, u, v) in enumerate(((196, 254, 176, 234), (222, 260, 212, 244), (372, 256, 368, 236), (166, 262, 142, 252))): tuft(f"ridge{i}", x, y, u, v, 0.0, 13, "body", BLUE)
    limb("L", [(372, 350, 0.075), (378, 410, 0.080), (394, 470, 0.080), (414, 520, 0.080)], [44, 27, 17, 15], "legL", CREAM); limb("R", [(356, 350, -0.075), (338, 420, -0.080), (330, 474, -0.080), (336, 516, -0.080)], [42, 25, 16, 14], "legR", CREAM); limb("hL", [(176, 318, 0.080), (166, 390, 0.090), (130, 446, 0.090), (126, 520, 0.090)], [58, 40, 21, 15], "hindL", CREAM); limb("hR", [(190, 330, -0.080), (206, 396, -0.090), (166, 440, -0.090), (156, 502, -0.090)], [54, 36, 20, 14], "hindR", CREAM)
    for t, x, y, u, d, bn in (("L", 416, 526, 442, 0.080, "legL"), ("R", 340, 516, 362, -0.080, "legR"), ("hL", 130, 526, 156, 0.090, "hindL"), ("hR", 160, 508, 180, -0.090, "hindR")): A("paw" + t, T([(x, y, d), (u - 6, y + 8, d)], [16, 17], 24), bn, CREAM); [J(f"toe{t}{i}", T([(u - 10, y + 6, d + 0.021 * i), (u + 2, y + 9, d + 0.023 * i), (u + 13 - 3 * abs(i), y + 17, d + 0.023 * i)], [11, 12, 2], 16), bn, BLACK, "shell") for i in (-1, 0, 1)]
    # crest, rope and tail
    for s in (1, -1):
        J(f"crest{s}", T([(396, 346, 0.128 * s), (396, 306, 0.142 * s), (370, 272, 0.130 * s), (338, 252, 0.112 * s), (312, 222, 0.10 * s)], [4, 13, 17, 14, 0.9], 22), "body", PINK, "fur"); J(f"crestb{s}", T([(366, 276, 0.125 * s), (336, 262, 0.110 * s), (302, 246, 0.098 * s)], [14, 13, 0.9], 20), "body", PINK, "fur"); J(f"moon{s}", T([(384, 330, 0.128 * s), (376, 296, 0.136 * s), (346, 274, 0.124 * s), (322, 272, 0.112 * s)], [1, 9, 8, 1], 18), "body", BLACK, "fur")
        G = [np.array(at(*p)) for p in ((438, 290, 0.112 * s), (418, 334, 0.150 * s), (376, 370, 0.158 * s), (320, 386, 0.142 * s), (262, 382, 0.160 * s), (212, 358, 0.192 * s), (166, 330, 0.200 * s))]; f = np.linspace(0, len(G) - 1, 100); P = np.stack([np.interp(f, range(len(G)), [p[j] for p in G]) for j in range(3)], 1)
        for _ in range(8): P[1:-1] = (P[:-2] + 2 * P[1:-1] + P[2:]) / 4
        J(f"rope{s}", tube([p for p in P], [(6.0 + 6.5 * abs(math.sin(i * math.pi / 9))) * Q for i in range(100)], seg=14, per=1), "body", PINK, "fur"); J(f"sheath{s}", T([(442, 226, 0.095 * s), (446, 262, 0.115 * s), (438, 292, 0.116 * s), (428, 312, 0.13 * s)], [2, 20, 19, 8], 22), "head", PINK, "fur"); J(f"tassel{s}", T([(172, 332, 0.200 * s), (146, 322, 0.196 * s), (106, 306, 0.180 * s)], [9, 16, 1], 20), "body", PINK, "fur"); J(f"tasselb{s}", T([(162, 330, 0.200 * s), (142, 340, 0.192 * s), (118, 338, 0.180 * s)], [8, 10, 1], 18), "body", PINK, "fur")
        for i, (x, y, u, v) in enumerate(((474, 226, 474, 190), (482, 230, 466, 204))): J(f"cheek{s}{i}", T([(x, y, 0.068 * s), ((x + u) / 2 - 3, (y + v) / 2, 0.076 * s), (u, v, 0.074 * s)], [8, 6, 0.8], 14), "head", PINK, "fur")
    J("beard", T([(500, 256, 0.0), (504, 276, 0.0), (498, 296, 0.0)], [14, 13, 1], 20), "head", PINK, "fur")
    for i, (L, r) in enumerate((([(150, 296, 0.0), (92, 330, 0.0), (52, 390, 0.0), (40, 484, 0.0)], 40), ([(150, 300, 0.012), (100, 346, 0.016), (76, 410, 0.018), (70, 492, 0.014)], 40), ([(150, 310, -0.010), (120, 360, -0.012), (102, 420, -0.014), (96, 490, -0.012)], 34), ([(140, 296, 0.0), (72, 330, 0.0), (28, 390, 0.0), (18, 452, 0.0)], 30))): J(f"tail{i}", T(L, [16, r, r * 0.92, 1.2], 20), "tail", PINK, "fur")
    for i, (L, r) in enumerate((([(176, 276, 0.0), (132, 284, 0.0), (92, 318, 0.0)], 26), ([(176, 280, 0.03), (134, 292, 0.03), (108, 330, 0.03)], 22), ([(176, 280, -0.03), (134, 292, -0.03), (108, 330, -0.03)], 22))): J(f"root{i}", T(L, [r, r, 1], 24), "tail", BLUE, "fur")
    pass
    dep = lambda P: P @ N; P2 = lambda O: (lambda P: smoothstep(1.2, -1.2, U.apart(X(P), O))); b.paint(lambda P: smoothstep(1.3, -1.3, X(P)[:, 1] - 392 - 12 * np.sin(X(P)[:, 0] / 4.6)), BLUE, on=["limbL", "limbR"]); b.paint(lambda P: smoothstep(1.3, -1.3, X(P)[:, 1] - 424 + 0.8 * (X(P)[:, 0] - 130) - 8 * np.sin(X(P)[:, 1] / 4)), BLUE, on=["limbhL", "limbhR"]); b.paint(lambda P: 0.35 * smoothstep(320, 372, X(P)[:, 1]), BLUEDK, on=["body"])
    b.paint(P2([(478, 210), (504, 214), (520, 228), (510, 234), (506, 254), (496, 260), (492, 236), (478, 228)]), BLACK, on=["head", "snout", "neck"]); b.paint(P2([(506, 236), (520, 230), (548, 232), (548, 262), (510, 262), (500, 252)]), CREAM, on=["snout", "head"]); [b.paint(P2(O), WHITE, on=["body", "limb"]) for O in ([(332, 294), (344, 304), (364, 324), (374, 344), (356, 334), (342, 316)], [(364, 292), (376, 304), (388, 326), (376, 318), (368, 306)], [(136, 318), (160, 312), (168, 288), (174, 308), (196, 306), (176, 320), (166, 340), (160, 322)])]
    b.build(voxel=0.0076, smooth=4, band=0.003, wband=0.034)
    EYE = [(-0.95, 0.15), (-0.4, 0.55), (0.3, 0.6), (0.95, 0.15), (0.6, -0.5), (0.0, -0.7), (-0.6, -0.45)]
    def look(u, v):
        q = np.hypot(u + 0.1, v); c = np.tile(srgb(WHITE), (len(u), 1)); c[q < 0.55] = srgb(YEL); c[q < 0.24] = srgb(INK); return c
    L_.eyes(b, k, B, [(at(498, 222, 0.0), N * 0.92 + E * 0.38), (at(498, 222, 0.0), -N * 0.92 + E * 0.38)], (0.025, 0.018), EYE, look, "#77727C", rimwide=1.0, cut=(0.25, 0.3), shut=0.9, lw=0.24); k.export(out)


if __name__ == "__main__":
    zacian(*args())
