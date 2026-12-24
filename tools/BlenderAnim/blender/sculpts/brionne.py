# Brionne (No. 729) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/brionne.py -- <the export's Brionne.glb> <out.glb>
# From its two pictures, turned about: a sea lion doing its best trick. It leaps with flippers up and tail curled, a ruffled skirt of
# sea foam about its middle, two pompoms on its ears, wide lashed eyes and a pink ball of a nose. In the picture's pixels
# (560) on latias.py's shortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
BLUE, BLUELT, BLUEDK, WHITE, WHITEDK, FOAM, FOAMDK, PINK, PINKLT, MOUTH, INK = "#4AA0D4", "#86CCF2", "#28689A", "#FAFAFC", "#CACEDA", "#BEE4E4", "#86B8BC", "#E88AAC", "#F8BCD0", "#C85868", "#17131A"
B = L_.Short(280, 548, 0.00215, 0.84); Q = B.q; at = lambda x, y, d: B.at(560 - x, y, d); E = -unit(*B.E); N = B.N; UP = np.array([0, 0, 1.0]); MX = lambda P: [(560 - x, y) for x, y in P][::-1]


def soft(P, n=2):
    """An outline with its corners rounded off."""
    P = [np.array(p, float) for p in P]
    for _ in range(n): P = [q for a, c in zip(P, P[1:] + P[:1]) for q in (a * 0.75 + c * 0.25, a * 0.25 + c * 0.75)]
    return [tuple(p) for p in P]


def brionne(src, out):
    k = Kit(src, coat="skin"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=BLUE: b.add(n, s, c, bone); T = lambda L, R, sg=28: tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=9); J = lambda n, s, bone, c, m="skin": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    A("head", ell(at(400, 372, 0.0), (76 * Q, 66 * Q, 66 * Q), sub=5), "head"); A("snout", T([(424, 384, 0.0), (448, 388, 0.0)], [46, 30], 30), "head"); A("body", T([(396, 396, 0.0), (346, 424, 0.0), (292, 436, 0.0), (230, 440, 0.0), (182, 426, 0.0), (152, 394, 0.0)], [54, 56, 58, 48, 34, 20], 42)); A("tail", T([(170, 414, 0.0), (148, 390, 0.0), (134, 366, 0.0)], [30, 19, 15], 26))
    for i, (L, z) in enumerate((([(140, 382), (108, 366), (84, 336)], 0.045), ([(140, 372), (146, 344), (158, 316)], -0.045))): A(f"fluke{i}", T([(*L[0], 0.0), (*L[1], z * 0.8), (*L[2], z)], [16, 30, 26], 26))
    J("ball", ell(at(486, 376, 0.0), (21 * Q,) * 3, sub=4), "head", PINK, "shell"); [J(f"jowl{s}", ell(at(448, 388, 0.036 * s), (24 * Q, 15 * Q, 21 * Q), sub=4), "head", WHITE, "skin") for s in (1, -1)]
    # the pompoms on their stalks
    for t, L in (("a", [(338, 350, 0.04), (312, 342, 0.05), (304, 324, 0.052), (290, 290, 0.055)]), ("b", [(420, 316, -0.02), (424, 300, -0.028), (418, 282, -0.03), (398, 260, -0.03)])): A("stalk" + t, T(L[:2], [24, 17], 22), "head"); J("bead" + t, ell(at(*L[2]), (18 * Q,) * 3, sub=4), "head", FOAM, "skin"); J("pom" + t, ell(at(*L[3]), (29 * Q,) * 3, sub=5), "head", WHITE, "fur")
    # flippers
    A("flipR", T([(344, 412, 0.10), (290, 404, 0.145), (244, 388, 0.165), (212, 362, 0.17)], [30, 24, 23, 30], 28), "legR"); J("mittR", T([(226, 376, 0.17), (206, 350, 0.172), (188, 320, 0.17)], [32, 38, 24], 30), "legR", WHITE, "skin"); A("flipL", T([(420, 392, -0.085), (456, 362, -0.12), (466, 326, -0.13)], [28, 22, 24], 26), "legL"); J("mittL", T([(466, 338, -0.13), (464, 312, -0.13), (456, 290, -0.13)], [25, 28, 17], 28), "legL", WHITE, "skin")
    # the skirt: three frills about the waist, ruffled
    ax = unit(*(np.array(at(238, 446, 0.0)) - np.array(at(330, 420, 0.0)))); ax = unit(*(ax * 0.35 - UP * 0.9)); s = unit(*np.cross(ax, N)); u = np.cross(ax, s); n_ = 90; ph = np.linspace(0, 2 * math.pi, n_ + 1)[:-1]
    def frill(n, o, prof, lobes, amp, col, q):
        o = np.array(o); V = []
        for r, z, w in prof: V += [o + ax * (z + 9 * w * math.cos(lobes * a + q)) * Q + (s * math.cos(a) * 1.12 + u * math.sin(a) * 0.92) * r * (1 + amp * w * math.cos(lobes * a + q)) * Q for a in ph]
        m = len(prof); F = [[i * n_ + j, i * n_ + (j + 1) % n_, (i + 1) * n_ + (j + 1) % n_, (i + 1) * n_ + j] for i in range(m - 1) for j in range(n_)] + [list(range(n_))[::-1], [(m - 1) * n_ + j for j in range(n_)]]; J(n, (np.array(V), F), "body", col, "cloth")
    PR = lambda R, H: [(R * 0.55, 0, 0.0), (R * 0.82, H * 0.18, 0.15), (R * 0.95, H * 0.5, 0.5), (R, H * 0.85, 1.0), (R * 0.93, H, 1.0), (R * 0.75, H * 0.94, 0.8), (R * 0.5, H * 0.6, 0.3)]
    frill("frillC", at(284, 412, 0.0), PR(86, 112), 7, 0.10, FOAMDK, 0.3); frill("frillB", at(280, 408, 0.0), PR(97, 98), 7, 0.10, FOAM, 1.9); frill("frillA", at(276, 398, 0.0), PR(108, 88), 6, 0.10, WHITE, 0.6)
    X = lambda P: B.back(P)[0]; dep = lambda P: P @ N; poly = lambda O, front=0.0, soft=1.3: (lambda P: smoothstep(soft, -soft, U.apart(X(P), O)) * (P @ N > front))
    X = lambda P: B.back(P)[0] * np.array([-1.0, 1.0]) + np.array([560.0, 0.0])
    b.paint(lambda P: smoothstep(-1.4, 1.4, np.hypot(X(P)[:, 0] - 148, X(P)[:, 1] - 392) - 56 - 6 * np.cos(X(P)[:, 1] / 7.0)), WHITE, on=["fluke"]); b.paint(lambda P: 0.45 * smoothstep(410, 460, X(P)[:, 1]), BLUEDK, on=["body", "head", "snout"]); b.paint(lambda P: 0.4 * np.exp(-((X(P)[:, 0] - 404) / 36) ** 2 - ((X(P)[:, 1] - 322) / 14) ** 2), BLUELT, on=["head"])
    b.paint(lambda P: smoothstep(1.2, -1.2, U.apart(X(P), [(388, 400), (404, 404), (426, 406), (434, 416), (424, 426), (402, 422)])), MOUTH, on=["head", "snout", "body"])
    from mathutils import Vector
    tree = b.skin(0.007, 4); on = lambda x, y: (lambda h: 0.0 if h is None else 0.6 - (Vector(at(x, y, 0.6)) - h).length)(tree.ray_cast(Vector(at(x, y, 0.6)), Vector(-N))[0]); Z = sibling("zekrom"); Z.B, Z.Q, Z.at = B, Q, at
    for s_ in (1, -1): h = np.array(tree.ray_cast(Vector(np.array(at(396, 404, 0.0)) + N * 0.35 * s_), Vector(-N * s_))[0]); J(f"fang{s_}", tube([h + UP * 0.006 - N * s_ * 0.005, h + N * s_ * 0.004, h + N * s_ * 0.003 - UP * 0.017], [0.0085, 0.006, 0.001], seg=12, per=6), "head", WHITE, "shell")
    for s_ in (1, -1):
        for i, L in enumerate(([(214, 352), (206, 332), (196, 312)], [(200, 358), (190, 336), (182, 318)])): J(f"slit{s_}{i}", tube([np.array(at(x, y, 0.17)) + N * s_ * (34 - 5 * j) * Q for j, (x, y) in enumerate(L)], [0.003, 0.0034, 0.0015], seg=8, per=5), "legR", WHITEDK) if s_ > 0 else None
    b.build(voxel=0.0072, smooth=5, band=0.0032, wband=0.04)
    EYE = [(math.cos(t_), math.sin(t_)) for t_ in np.linspace(0, 2 * math.pi, 25)[:-1]]; EYE = [(x, y) if not (x < -0.6 and y > 0.5) else (x * 1.1, y * 1.2) for x, y in EYE]
    def look(u_, v_):
        c = np.tile(srgb(INK), (len(u_), 1)); c[np.hypot(u_ / 0.24, (v_ + 0.1) / 0.5) < 1] = srgb(PINK); c[np.hypot(u_ - 0.1, v_ - 0.5) < 0.24] = srgb(WHITE); return c
    L_.eyes(b, k, B, [(at(392, 374, 0.0), N * 0.96 + E * 0.22), (at(392, 374, 0.0), -N * 0.96 + E * 0.22)], (0.040, 0.054), EYE, look, BLUE, rimwide=1.14, cut=(0.25, 0.35), shut=0.85, lw=0.2, inkside=None) if "inkside" in L_.eyes.__code__.co_varnames else L_.eyes(b, k, B, [(at(392, 374, 0.0), N * 0.96 + E * 0.22), (at(392, 374, 0.0), -N * 0.96 + E * 0.22)], (0.040, 0.054), EYE, look, BLUE, rimwide=1.1, cut=(0.25, 0.35), shut=0.85, lw=0.2)
    k.export(out)


if __name__ == "__main__":
    brionne(*args())
