# Mudsdale (No. 750) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/mudsdale.py -- <the export's Mudsdale.glb> <out.glb>
# From its two pictures, turned about: a cart horse that has never hurried. A great arched neck under a dark mane bound in ropes dipped in
# clay, a sad patient eye, a barrel of a body and four boots of dried red mud wound ring on ring, one of them lifted to
# set down again. In the picture's pixels (560) on latias.py's shortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
HIDE, HIDELT, HIDEDK, MANE, MANELT, MANEDK, CLAY, CLAYLT, CLAYDK, WHITE, INK = "#8E6452", "#B48A76", "#5E3E32", "#3C444E", "#646E7A", "#262C34", "#DE6E50", "#F4A088", "#9E402A", "#FAFAF8", "#17131A"
B = L_.Short(275, 548, 0.0019, 0.82); Q = B.q; at = lambda x, y, d: B.at(560 - x, y, d); E = -unit(*B.E); N = B.N; UP = np.array([0, 0, 1.0]); MX = lambda P: [(560 - x, y) for x, y in P][::-1]


def mudsdale(src, out):
    k = Kit(src, coat="fur"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=HIDE: b.add(n, s, c, bone); T = lambda L, R, sg=28: tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=9); J = lambda n, s, bone, c, m="skin": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    A("barrel", T([(176, 304, 0.0), (240, 312, 0.0), (310, 304, 0.0), (366, 288, 0.0)], [80, 82, 82, 76], 44)); A("neck", T([(366, 270, 0.0), (396, 208, 0.0), (424, 148, 0.0)], [78, 64, 50], 40), "head"); A("skull", ell(at(442, 146, 0.0), (52 * Q, 44 * Q, 54 * Q), sub=5), "head"); A("muzzle", T([(452, 172, 0.0), (478, 214, 0.0), (488, 244, 0.0)], [42, 31, 24], 32), "head")
    J("blaze", T([(478, 150, 0.0), (494, 184, 0.0), (504, 226, 0.0), (500, 256, 0.0)], [8, 14, 19, 12], 24), "head", CLAY, "skin"); [J(f"nose{s}", ell(at(488, 240, 0.036 * s), (15 * Q, 8 * Q, 16 * Q), sub=3), "head", INK, "skin") for s in (1, -1)]; J("chin", ell(at(474, 256, 0.0), (22 * Q, 24 * Q, 13 * Q), sub=4), "head", CLAY, "skin")
    # the mane: rolls down the crest, a forelock dipped in clay
    for i, (x, y, r) in enumerate(((312, 164, 30), (330, 138, 36), (356, 110, 40), (386, 84, 42), (418, 64, 42), (452, 52, 38))): J(f"roll{i}", ell(at(x, y, 0.0), (r * Q, 40 * Q, r * 1.05 * Q), sub=4), "head", MANE, "fur")
    J("fore", T([(452, 62, 0.0), (478, 56, 0.0), (500, 76, 0.0)], [36, 36, 30], 30), "head", MANE, "fur"); o = np.array(at(492, 66, 0.0)); v = unit(*(E * 0.90 - UP * 0.42)); J("dip", lathe(o, v, [(0, 0), (33 * Q, 0), (36 * Q, 12 * Q), (32 * Q, 30 * Q), (0, 33 * Q)], seg=32), "head", CLAY, "skin"); A("mask", T([(424, 100, 0.0), (420, 150, 0.0), (400, 196, 0.0)], [52, 47, 34], 34), "head", MANE)
    [J(f"ear{s}", T([(452 + 14 * (s < 0), 90, 0.075 * s), (462 + 16 * (s < 0), 56, 0.095 * s), (468 + 26 * (s < 0), 28, 0.10 * s)], [17, 16, 1.5], 20), "ear" + ("L" if s > 0 else "R"), MANE, "fur") for s in (1, -1)]; [J(f"earin{s}", ell(at(462 + 16 * (s < 0), 62, 0.122 * s), (8 * Q, 5 * Q, 20 * Q), sub=3), "ear" + ("L" if s > 0 else "R"), HIDE, "skin") for s in (1, -1)]
    # the ropes, knotted, their ends dipped
    def rope(n, L, r, bone, dip=22):
        P = [np.array(at(*p)) for p in L]; f = np.linspace(0, len(P) - 1, 5); K = [np.array([np.interp(x, range(len(P)), [p[j] for p in P]) for j in range(3)]) for x in f]
        for i in range(4): a, c = K[i], K[i + 1]; J(f"{n}{i}", tube([a, a * 0.7 + c * 0.3, (a + c) / 2, a * 0.3 + c * 0.7, c], [r * q_ * Q for q_ in (0.62, 0.98, 1.08, 0.98, 0.62)], seg=20, per=4), bone, MANE, "fur")
        d = unit(*(K[4] - K[3])); J(n + "e", lathe(K[4] - d * 10 * Q, d, [(0, 0), (r * 0.8 * Q, 0), (r * 1.15 * Q, dip * Q), (r * 1.22 * Q, (dip + 8) * Q), (0, (dip + 10) * Q)], seg=26), bone, CLAY, "skin")
    for s in (1, -1): rope(f"ropeA{s}", [(372, 176, 0.115 * s), (306, 206, 0.165 * s), (238, 250, 0.175 * s), (182, 294, 0.165 * s)], 17, "head"); rope(f"ropeB{s}", [(380, 190, 0.125 * s), (326, 236, 0.18 * s), (278, 280, 0.185 * s), (264, 316, 0.18 * s)], 17, "head"); rope(f"ropeC{s}", [(398, 176, 0.115 * s), (386, 222, 0.150 * s), (368, 272, 0.17 * s)], 17, "head", 12)
    rope("ropeD", [(500, 120, -0.04), (504, 170, -0.06), (490, 226, -0.075), (482, 288, -0.075)], 13, "head")
    # the boots of mud, ring on ring, with a cleft hoof
    def boot(n, p, q, r, bone, rings=4):
        p, q = np.array(at(*p)), np.array(at(*q)); d = unit(*(q - p)); L = np.linalg.norm(q - p) / Q; pr = [(0, 0)]
        for i in range(rings): y0 = L * 0.72 * i / rings; h = L * 0.72 / rings; f_ = 0.74 + 0.28 * i / rings; pr += [(r * (f_ - 0.10) * Q, (y0 + 0.02 * h) * Q), (r * f_ * Q, (y0 + 0.25 * h) * Q), (r * (f_ + 0.03) * Q, (y0 + 0.6 * h) * Q), (r * (f_ - 0.10) * Q, (y0 + 0.98 * h) * Q)]
        pr += [(r * 0.98 * Q, L * 0.74 * Q), (r * 1.10 * Q, L * 0.97 * Q), (r * 1.06 * Q, L * Q), (0, L * Q)]; J("boot" + n, lathe(p, d, pr, seg=44), bone, CLAY, "skin"); f = unit(*(E * 0.75 + N * 0.66)); f = unit(*(f - d * (f @ d))); g_ = np.cross(f, d); e = q + f * r * 1.06 * Q; J("cleft" + n, hull([e - d * 2 * Q * 0 + g_ * w * 11 * Q + f * z * Q for w in (-1, 1) for z in (-12, 3.5)] + [e - d * 42 * Q + f * z * Q for z in (-14, 1.0)], merge=1), bone, INK, "shell")
    A("haunchL", T([(170, 300, 0.09), (146, 350, 0.12), (120, 404, 0.13)], [74, 56, 38], 34), "hindL"); boot("hL", (112, 398, 0.13), (106, 546, 0.13), 47, "hindL"); A("haunchR", T([(206, 320, -0.09), (230, 366, -0.12)], [66, 40], 32), "hindR"); boot("hR", (232, 368, -0.12), (232, 502, -0.12), 42, "hindR")
    A("legR", T([(362, 310, -0.07), (356, 366, -0.09)], [62, 40], 32), "legR"); boot("fR", (354, 366, -0.09), (358, 524, -0.09), 45, "legR"); A("legL", T([(350, 292, 0.10), (376, 310, 0.16)], [66, 44], 32), "legL"); boot("fL", (378, 290, 0.17), (432, 462, 0.215), 50, "legL")
    # the tail, dipped
    J("tail", T([(150, 246, 0.0), (112, 258, -0.01), (76, 304, -0.015), (62, 360, -0.015)], [24, 38, 44, 40], 34), "tail", MANE, "fur"); [J(f"taile{i}", T([(66, 336, z), (52 + 14 * i, 366, z), (30 + 30 * i, 398 - 3 * i, z)], [38, 32, 17], 26), "tail", CLAY, "skin") for i, z in enumerate((0.01, 0.02, -0.03))]
    for i, (x, y, r) in enumerate(((228, 226, 20), (204, 222, 23), (180, 226, 25), (156, 236, 25))): J(f"knot{i}", ell(at(x, y, 0.0), (r * Q, 21 * Q, 19 * Q), sub=4), "body", MANE, "fur")
    X = lambda P: B.back(P)[0]; dep = lambda P: P @ N; poly = lambda O, front=0.0, soft=1.3: (lambda P: smoothstep(soft, -soft, U.apart(X(P), O)) * (P @ N > front))
    X = lambda P: B.back(P)[0] * np.array([-1.0, 1.0]) + np.array([560.0, 0.0])
    b.paint(lambda P: 0.45 * smoothstep(340, 400, X(P)[:, 1]), HIDEDK, on=["barrel", "haunch"]); b.paint(lambda P: 0.4 * np.exp(-((X(P)[:, 0] - 190) / 40) ** 2 - ((X(P)[:, 1] - 252) / 18) ** 2), HIDELT, on=["barrel", "haunch"]); b.paint(lambda P: smoothstep(1.4, -1.4, X(P)[:, 1] - 190 + 0.5 * (X(P)[:, 0] - 440)) * 1.0, MANE, on=["skull"]); b.paint(lambda P: smoothstep(-1.4, 1.4, 300 - X(P)[:, 0] - 0.0 * X(P)[:, 1] + 0.62 * (300 - X(P)[:, 1]) + 26), MANE, on=["neck"]) if False else None
    b.build(voxel=0.0076, smooth=4, band=0.0035, wband=0.042)
    EYE = [(-0.95, 0.1), (0.0, 0.35), (0.95, 0.55), (0.8, -0.45), (0.2, -0.95), (-0.5, -0.8)]
    def look(u_, v_):
        c = np.tile(srgb(WHITE), (len(u_), 1)); c[np.hypot((u_ + 0.28) / 0.42, (v_ + 0.08) / 0.5) < 1] = srgb(INK); c[v_ < -0.62] = srgb(CLAY); c[np.hypot(u_ + 0.35, v_ - 0.1) < 0.12] = srgb(WHITE); return c
    L_.eyes(b, k, B, [(at(450, 158, 0.0), N * 0.93 + E * 0.35), (at(450, 158, 0.0), -N * 0.93 + E * 0.35)], (0.038, 0.034), EYE, look, MANELT, rimwide=1.08, cut=(0.2, 0.25), shut=0.9, lw=0.22); k.export(out)


if __name__ == "__main__":
    mudsdale(*args())
