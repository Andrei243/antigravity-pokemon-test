# Pyroar (No. 668) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/pyroar.py -- <the export's Pyroar.glb> <out.glb>
# From its two pictures: a lion that is its mane. A narrow tan face with cold blue eyes in the middle of a great burning mask of red
# and gold, crest, cheeks and beard; behind it a dark lean cat with pale stockings and a hook of a tail. In the picture's
# pixels (560) on latias.py's shortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
RED, REDLT, REDDK, GOLD, GOLDLT, GOLDDK, TAN, TANDK, BROWN, BROWNLT, TEAL, WHITE, INK = "#DE4632", "#F27E60", "#98261E", "#F4C038", "#FCE08A", "#BE8A1E", "#D6B07C", "#A07E50", "#5C4E50", "#80706E", "#2E9CA6", "#FAFAF8", "#17131A"
B = L_.Short(330, 546, 0.00186, 0.87); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def soft(P, n=2):
    """An outline with its corners rounded off."""
    P = [np.array(p, float) for p in P]
    for _ in range(n): P = [q for a, c in zip(P, P[1:] + P[:1]) for q in (a * 0.75 + c * 0.25, a * 0.25 + c * 0.75)]
    return [tuple(p) for p in P]


def pyroar(src, out):
    k = Kit(src, coat="fur"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=BROWN: b.add(n, s, c, bone); T = lambda L, R, sg=28: tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=9); J = lambda n, s, bone, c, m="skin": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    A("chest", T([(368, 340, -0.07), (330, 336, -0.12), (278, 330, -0.18), (228, 318, -0.25)], [60, 66, 62, 56], 40)); A("head", ell(at(374, 212, 0.05), (42 * Q, 52 * Q, 62 * Q), sub=5), "head", TAN); A("muzzle", ell(at(377, 250, 0.105), (25 * Q, 28 * Q, 24 * Q), sub=5), "head", TAN); A("mass", ell(at(372, 246, -0.045), (108 * Q, 50 * Q, 114 * Q), sub=5), "head", RED); A("massb", ell(at(372, 180, -0.05), (80 * Q, 42 * Q, 70 * Q), sub=5), "head", RED)
    # the mane, leaf on leaf
    M = lambda P: [(746 - x, y) for x, y in P]; cup = lambda d: (lambda u, v: d - 0.0000050 * (u - 373) ** 2)
    def flame(n, P, d, col, thick=0.03, both=True, fields=()):
        for t, O in (("a", P),) + ((("b", M(P)[::-1]),) if both else ()): pad(b, B, n + t, O, cup(d), col, "head", thick=thick, fields=[(F_ if t == "a" else M(F_), c_) for F_, c_ in fields])
    flame("crown", [(374, 214), (352, 170), (336, 146), (300, 138), (318, 120), (322, 92), (306, 64), (336, 76), (360, 98), (374, 118)], 0.052, RED); flame("wingc", soft([(342, 206), (312, 164), (290, 144), (264, 138), (240, 112), (240, 150), (244, 186), (262, 218), (292, 236), (330, 236)], 1), 0.034, RED); flame("cheek", soft([(346, 204), (322, 180), (290, 162), (262, 150), (246, 132), (246, 164), (252, 192), (268, 216), (296, 234), (326, 236), (346, 226)], 1), 0.078, GOLD)
    flame("side", soft([(350, 246), (312, 236), (276, 240), (256, 262), (254, 292), (270, 324), (300, 348), (330, 356), (360, 330), (372, 290)], 2), 0.060, RED); flame("sash", [(374, 262), (354, 280), (334, 312), (302, 346), (274, 364), (252, 376), (268, 396), (300, 408), (332, 396), (352, 366), (362, 332), (374, 304)], 0.122, GOLD)
    flame("crest", [(373, 214), (357, 176), (347, 144), (346, 112), (332, 78), (354, 90), (373, 116), (392, 90), (414, 78), (400, 112), (399, 144), (389, 176)], 0.094, GOLD, both=False); flame("beard", [(373, 294), (394, 328), (410, 368), (402, 398), (384, 420), (368, 444), (350, 412), (334, 384), (336, 354), (354, 324)], 0.142, RED, both=False, thick=0.036)
    # legs in stockings, big paws
    for t, L, fx, fy, d, r, bn in (("R", [(410, 360, 0.0), (410, 430, 0.02), (408, 490, 0.03)], 408, 520, 0.05, 36, "legR"), ("L", [(336, 366, 0.02), (342, 440, 0.05), (346, 504, 0.06)], 346, 532, 0.08, 36, "legL"), ("hL", [(214, 330, -0.23), (182, 400, -0.24), (200, 440, -0.25), (206, 490, -0.23)], 204, 512, -0.20, 33, "hindL"), ("hR", [(282, 344, -0.24), (276, 410, -0.26), (290, 448, -0.27), (304, 480, -0.26)], 306, 500, -0.24, 30, "hindR")):
        A("leg" + t, T(L, ([44, 33, 30] if len(L) == 3 else [54, 34, 25, 24]), 30), bn); A("paw" + t, ell(at(fx, fy - 4, d), (r * Q, r * 1.1 * Q, 23 * Q), sub=4), bn, TAN); [J(f"toe{t}{i}", ell(at(fx + i * r * 0.56, fy, d + 0.052), (r * 0.36 * Q, 15 * Q, 14 * Q), sub=4), bn, TAN, "fur") for i in (-1, 0, 1)]
    A("tail", T([(212, 292, -0.27), (200, 252, -0.28), (214, 206, -0.29), (208, 160, -0.29), (176, 134, -0.29), (138, 126, -0.29)], [20, 11, 10.5, 10, 9.5, 11], 20), "tail"); J("tuft", T([(144, 126, -0.29), (106, 126, -0.29), (76, 144, -0.288), (64, 172, -0.286), (76, 200, -0.286), (116, 210, -0.286)], [11, 19, 24, 22, 14, 0.9], 24), "tail", TAN, "fur"); J("tuftb", T([(78, 140, -0.288), (70, 122, -0.288), (68, 104, -0.288)], [16, 9, 0.8], 18), "tail", TAN, "fur")
    X = lambda P: B.back(P)[0]; dep = lambda P: P @ N; poly = lambda O, front=0.0, soft=1.3: (lambda P: smoothstep(soft, -soft, U.apart(X(P), O)) * (P @ N > front))
    zz = lambda P, y, a, w: X(P)[:, 1] - (y - a * np.abs(((X(P)[:, 0] / w) % 1) * 2 - 1)); [b.paint(lambda P, y=y: smoothstep(-1.3, 1.3, zz(P, y, 34, 26)), TAN, on=[n]) for n, y in (("legR", 456), ("legL", 470), ("leghL", 400), ("leghR", 440))]; b.paint(lambda P: 0.45 * smoothstep(1.2, 0.0, np.abs(X(P)[:, 0] - 377) - 4) * smoothstep(250, 262, X(P)[:, 1]) * (dep(P) > 0.08), TANDK, on=["muzzle"])
    for s in (1, -1): b.paint(lambda P, s=s: smoothstep(1.2, -1.2, U.apart(X(P), [(374 + s * a, y) for a, y in ((8, 212), (34, 184), (40, 200), (40, 232), (30, 240), (16, 226))][::s])) * (dep(P) > 0.02), BROWN, on=["head"])
    from mathutils import Vector
    tree = b.skin(0.007, 4); on = lambda x, y: (lambda h: 0.0 if h is None else 0.6 - (Vector(at(x, y, 0.6)) - h).length)(tree.ray_cast(Vector(at(x, y, 0.6)), Vector(-N))[0]); Z = sibling("zekrom"); Z.B, Z.Q, Z.at = B, Q, at
    J("nose", hull([np.array(at(377 + x, y, on(377, 238) + z)) for x, y in ((-13, 230), (13, 230), (0, 248), (-7, 242), (7, 242)) for z in (-0.03, 0.006)], merge=1), "head", INK, "skin"); Z.seams(k, tree, [[(377, 246), (377, 258)], [(362, 266), (370, 261), (377, 258), (385, 261), (393, 266)]], 0.0, "head", 0.0028)
    b.build(voxel=0.0072, smooth=4, band=0.0032, wband=0.036)
    EYE = [(-0.95, -0.35), (0.0, 0.2), (0.95, 0.75), (0.95, 0.1), (0.5, -0.65), (-0.2, -0.85), (-0.7, -0.75)]
    def look(u, v):
        c = np.tile(srgb(WHITE), (len(u), 1)); q = np.hypot((u + 0.08) / 0.5, (v + 0.12) / 0.62); c[q < 1] = srgb(TEAL); c[q < 0.5] = srgb(INK); c[np.hypot(u + 0.22, v - 0.12) < 0.13] = srgb(WHITE); return c
    L_.eyes(b, k, B, [(at(397, 214, 0.1), N * 0.92 + E * 0.38), (at(351, 214, 0.1), N * 0.92 - E * 0.38)], (0.030, 0.027), EYE, look, "#80706E", rimwide=1.1, cut=(0.25, 0.3), shut=0.9, lw=0.22); k.export(out)


if __name__ == "__main__":
    pyroar(*args())
