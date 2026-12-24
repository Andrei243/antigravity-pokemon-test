# Dartrix (No. 723) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/dartrix.py -- <the export's Dartrix.glb> <out.glb>
# From its two pictures: an owlet that has seen itself in a mirror. A white heart of a face with its eyes shut in satisfaction, one
# leaf of its hood grown into a sweeping forelock, a leaf for a bow tie, a brown waistcoat cut in points, and one wing held
# out to be admired. In the picture's pixels (560) on latias.py's shortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
BROWN, BROWNLT, BROWNDK, WHITE, WHITEDK, LEAF, LEAFLT, LEAFDK, ORANGE, ORANGELT, ORANGEDK, TAN, INK = "#7A5344", "#A07664", "#523428", "#F6F5F2", "#C9C9CE", "#92C860", "#BCE490", "#5E9438", "#E67640", "#F6A67C", "#AE4E20", "#D89A6A", "#17131A"
B = L_.Short(250, 546, 0.00204, 0.82); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def soft(P, n=2):
    """An outline with its corners rounded off."""
    P = [np.array(p, float) for p in P]
    for _ in range(n): P = [q for a, c in zip(P, P[1:] + P[:1]) for q in (a * 0.75 + c * 0.25, a * 0.25 + c * 0.75)]
    return [tuple(p) for p in P]


def leaf(J, n, P, w, bone, col, thick=0.012, m="leaf", back=None):
    """A long leaf along points of the world, widest past its middle, pointed at both ends, a keel down it."""
    P = [np.array(p) for p in P]; f = np.linspace(0, len(P) - 1, 15); C = np.stack([np.interp(f, range(len(P)), [p[j] for p in P]) for j in range(3)], 1); C[1:-1] = (C[:-2] + C[1:-1] * 2 + C[2:]) / 4; t = np.gradient(C, axis=0); t = t / np.linalg.norm(t, axis=1)[:, None]; g_ = np.array(back if back is not None else N, float); s = np.cross(t, g_); s = s / np.linalg.norm(s, axis=1)[:, None]; m_ = np.cross(s, t); h = np.interp(np.linspace(0, 1, 15), [0, 0.12, 0.35, 0.62, 0.85, 1], [0.18, 0.45, 0.85, 1.0, 0.62, 0.02]) * w * Q; k_ = np.interp(np.linspace(0, 1, 15), [0, 0.5, 1], [0.7, 1, 0.1]) * thick
    V = np.concatenate([[c - a * r, c + b_ * k * 0.5, c + a * r, c - b_ * k * 0.5] for c, a, b_, r, k in zip(C, s, m_, h, k_)]); F = [[i * 4 + j, i * 4 + (j + 1) % 4, i * 4 + 4 + (j + 1) % 4, i * 4 + 4 + j] for i in range(14) for j in range(4)] + [[3, 2, 1, 0], [56, 57, 58, 59]]; J(n, (V, F), bone, col, m)


def dartrix(src, out):
    k = Kit(src, coat="fur"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=WHITE: b.add(n, s, c, bone); T = lambda L, R, sg=28: tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=9); J = lambda n, s, bone, c, m="skin": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    A("torso", T([(164, 360, 0.0), (166, 410, 0.0), (172, 444, 0.0)], [104, 98, 74], 44)); A("head", ell(at(164, 254, 0.0), (112 * Q, 106 * Q, 110 * Q), sub=5), "head", BROWN); A("chest", ell(at(166, 330, 0.0), (111 * Q, 105 * Q, 90 * Q), sub=5), c=BROWN)
    # points of the waistcoat, front and behind
    for i, a in enumerate(np.linspace(0, 2 * math.pi, 15)[:-1]):
        v = E * math.cos(a) + N * math.sin(a); f = max(0.0, math.sin(a)); o = np.array(at(166, 368, 0.0)); g_ = np.cross(v, UP); l = 34 + 30 * f ** 3 + 8 * (i % 2); J(f"point{i}", hull([o + v * 103 * Q + g_ * w * Q + UP * 27 * Q for w in (-24, 24)] + [o + v * 96 * Q + g_ * w * Q for w in (-20, 20)] + [o + v * 113 * Q + UP * 6 * Q, o + v * (108 - 4 * f) * Q - UP * l * Q], merge=3), "body", BROWN, "fur")
    # the hood: a small leaf on its left, a great forelock on its right
    dm = lambda u, v: 0.225 - 0.0000085 * (u - 164) ** 2 - 0.0000075 * (v - 262) ** 2; pad(b, B, "hoodR", soft([(182, 186), (190, 162), (214, 146), (240, 144), (260, 164), (270, 200), (268, 236), (258, 252), (256, 222), (246, 196), (226, 178), (204, 174)], 1), lambda u, v: dm(u, v) - 0.010, LEAF, "head", thick=0.05)
    pad(b, B, "forelock", soft([(148, 176), (134, 146), (102, 130), (68, 134), (44, 160), (44, 200), (58, 232), (88, 258), (124, 276), (160, 282), (134, 258), (114, 230), (106, 202), (112, 180), (130, 172)], 1), lambda u, v: dm(u, v) + 0.022 - 0.0000060 * (u - 164) ** 2, LEAF, "head", thick=0.06, fields=[([(130, 172), (112, 180), (106, 202), (114, 230), (134, 258), (160, 282), (120, 256), (98, 226), (92, 196), (102, 174)], LEAFDK)])
    J("bill", hull([np.array(at(180 + x, y, dm(180, 250) + z)) for x, y, z in ((-22, 226, -0.03), (22, 226, -0.03), (0, 218, 0.0), (0, 238, 0.045), (0, 276, 0.012), (-14, 252, -0.01), (14, 252, -0.01), (0, 250, -0.05))], merge=6), "head", ORANGE, "shell"); J("ridge", hull([np.array(at(178 + x, y, dm(180, 220) + z)) for x, y, z in ((-9, 196, -0.02), (9, 196, -0.02), (-15, 224, -0.014), (17, 224, -0.014), (0, 190, 0.0), (1, 236, 0.040), (0, 212, 0.022), (0, 214, -0.05))], merge=6), "head", WHITEDK, "shell")
    for t, w in (("L", -1), ("R", 1)): pad(b, B, "tie" + t, soft([(184, 312), (184 + 24 * w, 300), (184 + 52 * w, 308), (184 + 68 * w, 334), (184 + 64 * w, 352), (184 + 32 * w, 350), (184 + 8 * w, 336)], 1), lambda u, v: 0.232 - 0.0000085 * (u - 166) ** 2, LEAF, "body", thick=0.034, fields=[([(184 + 4 * w, 322), (184 + 34 * w, 324), (184 + 52 * w, 340), (184 + 30 * w, 330)], LEAFDK)])
    # wings: one folded, one held out
    J("wingL", ell(at(68, 390, 0.055), (38 * Q, 62 * Q, 106 * Q), rot=(0, 0, 0), sub=5), "wingL", WHITE, "fur"); [J(f"spot{i}", ell(at(x, y, d), (r * Q, 5 * Q, 25 * Q), sub=3), "wingL", TAN, "fur") for i, (x, y, d, r) in enumerate(((70, 362, 0.055 + 0.121, 13), (42, 364, 0.055 + 0.096, 8)))]
    for i, (P, r) in enumerate((([(262, 344), (330, 316), (400, 294), (476, 300)], 24), ([(268, 356), (340, 344), (430, 334), (518, 356)], 26), ([(272, 366), (346, 372), (430, 380), (502, 402)], 26), ([(272, 374), (336, 396), (402, 418), (470, 448)], 24), ([(270, 352), (330, 352), (390, 356), (430, 366)], 32))): J(f"plume{i}", T([(x, y, 0.03 + 0.00022 * (x - 262) + 0.008 * (i % 2)) for x, y in P], [r * 0.8, r, r * 1.02, r * 0.28], 26), "wingR", WHITE, "fur")
    for i, (x, y, r, tp) in enumerate(((306, 318, 17, 0), (346, 324, 18, 1), (304, 346, 17, 0), (340, 372, 18, 1), (308, 374, 16, 0), (292, 392, 14, 0))): leaf(J, f"cuff{i}", [at(250, 350, 0.08), at((250 + x) / 2 + 4, (350 + y) / 2, 0.112), at(x, y, 0.108)], r, "wingR", LEAF, 0.022); tp and leaf(J, f"cufft{i}", [at(x - 34, y + (4 if y < 350 else -6), 0.112), at(x - 12, y, 0.126), at(x + 8, y - 2, 0.114)], 12, "wingR", ORANGE, 0.02)
    # tail leaves and feet
    for i, (x, y, z) in enumerate(((140, 492, -0.10), (166, 478, -0.12), (188, 488, -0.10), (164, 500, -0.18))): leaf(J, f"tail{i}", [at(164, 428, -0.12), at((164 + x) / 2, 462, -0.17 + z * 0.1), at(x, y, z - 0.05)], 20, "body", LEAFDK, 0.018)
    for t, x, tx in (("L", 114, ((52, 544, 0.03), (78, 548, 0.075), (110, 540, 0.10), (154, 526, 0.05))), ("R", 214, ((168, 526, 0.05), (212, 540, 0.10), (246, 546, 0.075), (280, 532, 0.03)))):
        A("thigh" + t, T([(x + (6 if t == "L" else -4), 440, 0.0), (x, 484, 0.0)], [44, 26], 28), "leg" + t); J("shin" + t, T([(x, 482, 0.0), (x, 520, 0.01)], [16, 13], 20), "leg" + t, ORANGE, "scales"); [J(f"toe{t}{i}", T([(x, 520, 0.01), ((x + u) / 2, (518 + v) / 2 - 2, z * 0.7), (u, v - 4, z)], [13, 11.5, 5], 18), "leg" + t, ORANGE, "scales") for i, (u, v, z) in enumerate(tx)]
    X = lambda P: B.back(P)[0]; dep = lambda P: P @ N; poly = lambda O, front=0.0, soft=1.3: (lambda P: smoothstep(soft, -soft, U.apart(X(P), O)) * (P @ N > front))
    FACE = [(180, 192), (204, 172), (234, 172), (254, 196), (262, 230), (250, 266), (222, 292), (186, 306), (146, 296), (114, 268), (98, 232), (102, 196), (124, 174), (156, 172)]; b.paint(poly(FACE, 0.05), WHITE, on=["head", "chest"]); b.paint(lambda P: 0.35 * smoothstep(0.02, -0.2, dep(P)), BROWNDK, on=["head", "chest"]); b.paint(lambda P: 0.4 * smoothstep(420, 480, X(P)[:, 1]), WHITEDK, on=["torso", "thigh"])
    b.build(voxel=0.0078, smooth=5, band=0.0035, wband=0.042)
    EYE = [(math.cos(t), math.sin(t)) for t in np.linspace(0, 2 * math.pi, 25)[:-1]]
    def look(u, v):
        c = np.tile(srgb(WHITE), (len(u), 1)); w = 0.30 * np.clip(1 - np.abs(u) / 0.98, 0, 1) ** 0.5; c[np.abs(v - (0.42 - 0.85 * u * u)) < w * 0.62] = srgb(INK); return c
    L_.eyes(b, k, B, [(at(224, 212, 0.1), N * 0.95 + E * 0.28), (at(132, 212, 0.1), N * 0.96 - E * 0.2)], (0.050, 0.044), EYE, look, WHITE, rimwide=1.0, cut=(0.2, 0.35), shut=0.95, lw=0.18); k.export(out)


if __name__ == "__main__":
    dartrix(*args())
