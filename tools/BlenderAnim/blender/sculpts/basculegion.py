# Basculegion (No. 902) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/basculegion.py -- <the export's Basculegion.glb> <out.glb>
# From its two pictures: a fish and the grudges it swam home with. A deep green body under a black back, jaws agape, painted in magenta like a
# war canoe, white blades of fins, and behind it no tail at all but the souls of the school, boiling pink and trailing off
# to mist. In the picture's pixels (560) on latias.py's shortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
GREEN, GREENLT, GREENDK, BLACK, PINK, PINKLT, PINKDK, MIST, WHITE, WHITEDK, MOUTH, RED, INK = "#54786A", "#86A698", "#36524A", "#343A38", "#E81860", "#F8709C", "#A00E44", "#F4B4CC", "#F2F4EE", "#BCC2B8", "#5A2420", "#E03050", "#17131A"
B = L_.Short(272, 420, 0.0018, 0.90); Q = B.q; SL = lambda x: -0.61 * B.k * (x - B.X0) * B.q; at = lambda x, y, d: B.at(x, y, d + SL(x)); E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def soft(P, n=2):
    """An outline with its corners rounded off."""
    P = [np.array(p, float) for p in P]
    for _ in range(n): P = [q for a, c in zip(P, P[1:] + P[:1]) for q in (a * 0.75 + c * 0.25, a * 0.25 + c * 0.75)]
    return [tuple(p) for p in P]


def sweep(M, T_=60, S_=44, up=None):
    """A body from (x, y, half height, half width) stations, its sections upright."""
    f = np.linspace(0, len(M) - 1, T_); C = [np.interp(f, range(len(M)), [p[j] for p in M]) for j in range(4)]; C = [np.concatenate([c[:1], (c[:-2] + 2 * c[1:-1] + c[2:]) / 4, c[-1:]]) for c in C]; P = np.array([at(x, y, 0.0) for x, y in zip(C[0], C[1])]); t = np.gradient(P, axis=0); t = t / np.linalg.norm(t, axis=1)[:, None]; V = []
    for i in range(T_):
        u = unit(*(UP - t[i] * (UP @ t[i]))); s = np.cross(t[i], u); V += [P[i] + (u * math.sin(a) * C[2][i] + s * math.cos(a) * C[3][i]) * Q for a in np.linspace(0, 2 * math.pi, S_ + 1)[:-1]]
    F = [[i * S_ + j, i * S_ + (j + 1) % S_, (i + 1) * S_ + (j + 1) % S_, (i + 1) * S_ + j] for i in range(T_ - 1) for j in range(S_)] + [list(range(S_))[::-1], [(T_ - 1) * S_ + j for j in range(S_)]]; return outward((np.array(V), F))


def strk(P, pts, w, soft=1.1):
    """How much of a drawn line lies on each point of the picture."""
    m = np.full(len(P), 1e9)
    for a, c in zip(pts, pts[1:]): a, c = np.array(a, float), np.array(c, float); f = np.clip(((P - a) @ (c - a)) / ((c - a) @ (c - a)), 0, 1); m = np.minimum(m, np.linalg.norm(P - a - f[:, None] * (c - a), axis=1))
    return smoothstep(soft, -soft, m - w)


def basculegion(src, out):
    k = Kit(src, coat="scales"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=GREEN: b.add(n, s, c, bone); T = lambda L, R, sg=28: tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=9); J = lambda n, s, bone, c, m="skin": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    A("body", sweep([(108, 250, 26, 40), (140, 262, 54, 54), (180, 278, 78, 62), (228, 284, 86, 66), (280, 282, 74, 58), (326, 278, 52, 42), (356, 276, 36, 30)])); A("upper", sweep([(44, 226, 12, 15), (62, 226, 21, 26), (90, 230, 27, 38), (124, 236, 36, 48)]), "head"); A("jaw", sweep([(48, 300, 7, 12), (72, 312, 14, 22), (108, 324, 22, 36), (146, 326, 32, 48)]), "head"); J("maw", ell(at(112, 280, 0.0), (44 * Q, 46 * Q, 40 * Q), sub=5), "head", MOUTH, "skin")
    # tail of souls
    A("soul", T([(326, 280, 0.0), (372, 280, 0.0), (412, 274, 0.0), (440, 268, 0.0)], [56, 48, 42, 30], 36), "tail", PINK)
    for i, (L, R) in enumerate((([(306, 214, 0.0), (300, 226, 0.0)], [22, 26]), ([(318, 300, 0.045), (308, 318, 0.045)], [26, 24]), ([(318, 300, -0.045), (308, 318, -0.045)], [26, 24]), ([(330, 330, 0.0), (344, 336, 0.0)], [24, 18]), ([(330, 256, 0.05), (316, 250, 0.05)], [24, 20]), ([(330, 256, -0.05), (316, 250, -0.05)], [24, 20]), ([(400, 290, 0.0), (412, 324, 0.0), (418, 340, 0.0)], [36, 24, 14]), ([(404, 262, 0.0), (418, 218, 0.0), (418, 196, 0.0)], [38, 26, 14]))): A(f"lobe{i}", T(L, R, 28), "tail", PINK)
    for i, (L, r) in enumerate((([(324, 238, 0.0), (346, 222, 0.0), (344, 206, 0.0), (360, 214, 0.0)], 12), ([(366, 250, 0.0), (378, 240, 0.0), (380, 226, 0.0)], 12), ([(416, 206, 0.0), (434, 212, 0.0), (452, 208, 0.0), (458, 198, 0.0)], 14), ([(300, 338, 0.0), (326, 350, 0.0), (344, 344, 0.0)], 11))): J(f"wisp{i}", T(L, [r, r * 0.8] + [r * 0.6] * (len(L) - 3) + [0.9], 18), "tail", PINK, "skin")
    J("curlA", T([(318, 206, 0.030), (296, 206, 0.036), (292, 226, 0.036), (308, 232, 0.034)], [2.2, 3, 3, 2], 12), "tail", PINKDK, "skin"); [J(f"curlB{s}", T([(330, 288, 0.082 * s), (304, 288, 0.092 * s), (294, 312, 0.092 * s), (312, 326, 0.09 * s), (322, 312, 0.09 * s)], [2.2, 3, 3, 3, 2], 12), "tail", PINKDK, "skin") for s in (1, -1)]; J("mistA", T([(438, 270, 0.0), (462, 280, 0.0), (468, 250, 0.0), (470, 212, 0.0), (480, 198, 0.0), (488, 222, 0.0), (496, 250, 0.0), (508, 238, 0.0), (514, 226, 0.0)], [26, 22, 17, 12, 9, 8, 7, 6, 1], 22), "tail", MIST, "skin"); [J(f"drop{i}", ell(at(x, y, 0.0), (r * Q, r * Q, r * 1.3 * Q), sub=3), "tail", MIST, "skin") for i, (x, y, r) in enumerate(((506, 208, 5), (520, 214, 4.5), (522, 246, 6), (518, 264, 4)))]
    # fins
    def fin(n, O, bone, z, k_=0.0, y0=0, th=0.016): c_ = np.mean(O, axis=0); J(n, hull([np.array(at(x, y, z + k_ * (y - y0))) + N * e * th * (0.5 if (abs(x - c_[0]) + abs(y - c_[1])) > 22 else 1) for x, y in O for e in (-1, 1)], merge=1), bone, WHITE, "scales")
    fin("dorsA", [(242, 214), (276, 146), (290, 176), (284, 216)], "body", 0.0); fin("dorsB", [(276, 214), (302, 168), (312, 190), (306, 218)], "body", 0.0); fin("dorsC", [(300, 214), (318, 190), (326, 208), (322, 224)], "body", 0.0)
    for s in (1, -1): fin(f"pect{s}", [(186, 300), (214, 306), (256, 328), (312, 408), (252, 374), (206, 346)], "body", 0.118 * s, 0.0005 * s, 300, 0.010); fin(f"vent{s}", [(300, 334), (340, 342), (362, 350), (344, 360), (322, 392), (310, 366)], "body", 0.045 * s, 0.0008 * s, 334, 0.010); fin(f"chin{s}", [(82, 330), (108, 338), (106, 366), (56, 412), (76, 368)], "head", 0.055 * s, 0.0009 * s, 330, 0.010)
    for s in (1, -1):
        J(f"brow{s}", T([(98, 212, 0.082 * s), (122, 204, 0.092 * s), (148, 190, 0.085 * s)], [3, 8, 0.9], 16), "head", PINK, "scales"); J(f"lash{s}", T([(62, 214, 0.040 * s), (74, 204, 0.050 * s), (82, 192, 0.050 * s)], [2, 6, 0.9], 14), "head", PINK, "scales"); [J(f"barb{s}{i}", T([(x, y, z * s), ((x + u) / 2, (y + v) / 2, (z + 0.008) * s), (u, v, z * s)], [7, 7, 0.9], 14), "head", PINK, "scales") for i, (x, y, u, v, z) in enumerate(((52, 302, 48, 346, 0.018), (66, 312, 58, 340, 0.030), (88, 322, 86, 352, 0.058), (100, 326, 104, 350, 0.066)))]
        for i, (x, y, l, z) in enumerate(((62, 244, 20, 0.040), (84, 250, 15, 0.062), (106, 256, 13, 0.080), (60, 300, -20, 0.034), (82, 308, -14, 0.056), (104, 310, -12, 0.076))): J(f"tooth{s}{i}", T([(x, y, z * s), (x, y + l * 0.5, (z + 0.003) * s), (x + 1, y + l, z * s)], [5, 4, 0.8], 12), "head", WHITE, "shell")
    X = lambda P: B.back(P)[0]; dep = lambda P: P @ N; poly = lambda O, front=0.0, soft=1.3: (lambda P: smoothstep(soft, -soft, U.apart(X(P), O)) * (P @ N > front))
    Z_ = lambda pts, w, c, on: b.paint(lambda P: strk(X(P), pts, w), c, on=on); ALL = ["body", "upper", "jaw"]; b.paint(lambda P: smoothstep(1.4, -1.4, X(P)[:, 1] - np.interp(X(P)[:, 0], [40, 80, 120, 200, 270, 330], [216, 210, 204, 208, 218, 240])), BLACK, on=ALL); b.paint(lambda P: 0.45 * smoothstep(316, 366, X(P)[:, 1]), GREENDK, on=["body"])
    Z_([(128, 208), (170, 206), (230, 210), (290, 226), (320, 242)], 4.5, PINK, ALL); Z_([(166, 212), (190, 226), (196, 250), (204, 238), (214, 254), (222, 244), (232, 258), (242, 248)], 2.8, PINK, ALL); Z_([(100, 256), (124, 238), (146, 268), (166, 224), (186, 240), (200, 268)], 6, PINK, ALL); Z_([(100, 256), (118, 262), (132, 280)], 4.5, PINK, ALL); Z_([(168, 250), (180, 276), (178, 304), (152, 330), (140, 320), (112, 322)], 6, PINK, ALL); [b.paint(lambda P, x=x, y=y, r=r, h=h: smoothstep(0.12, -0.12, np.hypot((X(P)[:, 0] - x) / r, (X(P)[:, 1] - y) / h) - 1), PINK, on=["body"]) for x, y, r, h in ((244, 302, 9, 12), (212, 262, 6, 7), (252, 262, 5, 8), (262, 316, 7, 6), (286, 286, 5, 7), (276, 338, 7, 5), (232, 336, 5, 4), (290, 316, 5, 5), (254, 346, 5, 4))]
    b.paint(lambda P: smoothstep(1.4, -1.4, X(P)[:, 0] - 0) * 0, MIST, on=["soul"]) if False else None
    b.build(voxel=0.0068, smooth=4, band=0.003, wband=0.036)
    EYE = [(math.cos(t), math.sin(t)) for t in np.linspace(0, 2 * math.pi, 25)[:-1]]
    def look(u, v):
        c = np.tile(srgb(WHITE), (len(u), 1)); q = np.hypot((u + 0.05) / 0.52, v / 0.7); c[q < 1] = srgb(RED); c[np.hypot((u + 0.05) / 0.16, v / 0.46) < 1] = srgb(INK); return c
    L_.eyes(b, k, B, [(at(110, 230, 0.0), N * 0.95 - E * 0.22 + UP * 0.15), (at(110, 230, 0.0), -N * 0.95 - E * 0.22 + UP * 0.15)], (0.026, 0.032), EYE, look, GREENLT, rimwide=1.05, cut=(0.25, 0.35), shut=0.9, lw=0.22); k.export(out)


if __name__ == "__main__":
    basculegion(*args())
