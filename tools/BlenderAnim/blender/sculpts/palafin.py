# Palafin (No. 964) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/palafin.py -- <the export's Palafin.glb> <out.glb>
# From its two pictures: a dolphin with a secret. A round friendly blue head and a laughing beak, a white face and belly, a white scribble of a
# wave down each side, a ring like a float on its tail, and a white-tipped fin. In the picture's pixels (560) on
# latias.py's shortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
BLUE, BLUELT, BLUEDK, WHITE, WHITEDK, PINK, PINKDK, RING, INK = "#58BCD4", "#96E0EC", "#3088A0", "#F2F6FA", "#C2CCD6", "#E08AAA", "#A84C70", "#88B8EC", "#17131A"
B = L_.Short(272, 450, 0.00196, 0.62); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def soft(P, n=2):
    """An outline with its corners rounded off."""
    P = [np.array(p, float) for p in P]
    for _ in range(n): P = [q for a, c in zip(P, P[1:] + P[:1]) for q in (a * 0.75 + c * 0.25, a * 0.25 + c * 0.75)]
    return [tuple(p) for p in P]


def sweep(M, T_=70, S_=48, up=None):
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


def palafin(src, out):
    k = Kit(src, coat="skin"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=BLUE: b.add(n, s, c, bone); T = lambda L, R, sg=28: tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=9); J = lambda n, s, bone, c, m="skin": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    A("body", sweep([(8, 276, 8, 9), (13, 275, 27, 29), (24, 274, 48, 51), (44, 272, 70, 74), (76, 268, 88, 92), (132, 260, 96, 98), (196, 258, 92, 92), (262, 272, 78, 76), (326, 296, 58, 56), (384, 328, 39, 38), (430, 356, 26, 26), (458, 374, 21, 19)])); A("beakT", sweep([(6, 402, 11, 20), (22, 390, 20, 29), (50, 376, 28, 34), (84, 356, 38, 42)])); A("beakB", sweep([(66, 422, 8, 17), (82, 410, 15, 25), (106, 388, 26, 36), (134, 360, 36, 46)]), "body", WHITE); J("maw", T([(56, 394, 0.0), (82, 384, 0.0), (106, 368, 0.0)], [13, 20, 22], 26), "body", PINK, "skin")
    fin_ = lambda n, G, W_, c, f_=0.62: J(n, (lambda V, F: (np.array(V) - N * (np.array(V) @ N - np.array(at(*G[1])) @ N)[:, None] * f_, F))(*T(G, W_, 28)), "body", c, "skin"); fin_("dorsalb", [(232, 190, 0.0), (236, 160, 0.0), (252, 136, 0.0)], [58, 38, 15], BLUE, 0.55); fin_("dorsal", [(244, 154, 0.0), (258, 134, 0.0), (276, 120, 0.0), (290, 112, 0.0)], [26, 21, 14, 1.4], WHITE, 0.55)
    for s in (1, -1):
        bn = "finL" if s > 0 else "finR"; V, F = T([(240, 306, 0.120 * s), (290, 322, 0.165 * s), (346, 350, 0.195 * s), (400, 378, 0.205 * s)], [30, 38, 28, 4], 28); V = np.array(V); o = np.array(at(290, 322, 0.165 * s)); w_ = unit(*(N * 0.86 * s + UP * 0.5)); V = V - w_ * ((V - o) @ w_)[:, None] * 0.55; J(f"flip{s}", (V, F), bn, BLUE, "skin")
        V, F = T([(204, 366, 0.070 * s), (214, 394, 0.085 * s), (230, 426, 0.105 * s)], [28, 24, 3], 24); V = np.array(V); o = np.array(at(214, 394, 0.085 * s)); V = V - N * ((V - o) @ N)[:, None] * 0.60; J(f"halo{s}", (V, F), "body", WHITE, "skin")
    # the ring and the flukes
    c = np.array(at(450, 364, 0.0)); ax_ = unit(*(np.array(at(470, 380, 0.0)) - np.array(at(420, 350, 0.0)))); e1 = unit(*np.cross(ax_, N)); e2 = np.cross(ax_, e1); J("ring", tube([c + (e1 * math.cos(a) + e2 * math.sin(a)) * 37 * Q for a in np.linspace(0, 2 * math.pi, 57)], [9.5 * Q] * 57, seg=18, per=1), "tail", RING, "plastic")
    for s in (1, -1): V, F = T([(462, 378, 0.0), (490, 396, 0.045 * s), (510, 418, 0.105 * s), (506 + 22 * s, 434 - 4 * s, 0.165 * s)], [20, 28, 24, 2], 26); V = np.array(V); o = np.array(at(490, 396, 0.045 * s)); w_ = unit(*np.cross(np.array(at(510, 418, 0.105 * s)) - o, E * 0.75 - UP * 0.6)); V = V - w_ * ((V - o) @ w_)[:, None] * 0.62; J(f"fluke{s}", (V, F), "tail", BLUE, "skin")
    X = lambda P: B.back(P)[0]; dep = lambda P: P @ N; poly = lambda O, front=0.0, soft=1.3: (lambda P: smoothstep(soft, -soft, U.apart(X(P), O)) * (P @ N > front))
    b.paint(poly([(44, 318), (56, 272), (82, 254), (112, 258), (132, 286), (144, 322), (170, 340), (240, 336), (300, 340), (360, 352), (424, 372), (420, 400), (300, 420), (120, 440), (60, 400), (72, 372), (84, 352), (56, 344)], -9), WHITE, on=["body"]); b.paint(lambda P: 0.4 * smoothstep(350, 396, X(P)[:, 1]) * (X(P)[:, 0] > 120), WHITEDK, on=["body"]); b.paint(lambda P: smoothstep(-1.2, 1.2, X(P)[:, 1] - 398) * (X(P)[:, 0] < 30), WHITE, on=["beakT"])
    def flow(pts):
        Z_ = np.array([[np.interp(t, range(len(pts)), [p[j] for p in pts]) for j in (0, 1)] for t in np.linspace(0, len(pts) - 1, 60)])
        for _ in range(10): Z_[1:-1] = (Z_[:-2] + 2 * Z_[1:-1] + Z_[2:]) / 4
        return [tuple(p) for p in Z_]
    for pts, w in (([(138, 274), (152, 252), (176, 238), (206, 236), (232, 246), (258, 260), (284, 254), (306, 242), (330, 246), (350, 264), (364, 288), (380, 302), (398, 300), (412, 304), (424, 320), (434, 332)], 4.2), ([(232, 246), (244, 228), (264, 222), (282, 232), (288, 252)], 3.6), ([(360, 288), (366, 276), (382, 278), (388, 298)], 3.0)): b.paint(lambda P, pts=pts, w=w: strk(X(P), flow(pts), w), WHITE, on=["body"])
    b.paint(lambda P: smoothstep(0.1, -0.1, np.hypot((X(P)[:, 0] - 206) / 24, (X(P)[:, 1] - 384 + 0.2 * (X(P)[:, 0] - 206)) / 8) - 1) * (np.abs(P @ N) > 0.03), PINKDK, on=["body"])
    b.build(voxel=0.0072, smooth=4, band=0.0028, wband=0.038)
    EYE = [(math.cos(t), math.sin(t)) for t in np.linspace(0, 2 * math.pi, 25)[:-1]]
    def look(u, v):
        q = np.hypot(u / 0.86, v / 0.88); c = np.tile(srgb("#FFFFFF"), (len(u), 1)); c[q < 1] = srgb("#2C6CB8"); c[(q < 1) & (v < 0.05)] = srgb("#F0788C"); c[np.hypot(u / 0.40, v / 0.48) < 1] = srgb(INK); c[np.hypot((u + 0.10) / 0.28, (v - 0.44) / 0.24) < 1] = srgb("#FFFFFF"); return c
    L_.eyes(b, k, B, [(at(98, 312, 0.0), N * 0.97 - E * 0.20 - UP * 0.10), (at(98, 312, 0.0), -N * 0.97 - E * 0.20 - UP * 0.10)], (0.036, 0.050), EYE, look, WHITE, rimwide=1.0, cut=(0.25, 0.35), shut=1.0, lw=0.2); k.export(out)


if __name__ == "__main__":
    palafin(*args())
