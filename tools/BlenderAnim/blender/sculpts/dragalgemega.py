# Mega Dragalge sculpted again from nothing, from its two pictures: a sea dragon of dead leaves under a great cloak, red
# without and violet within, olive horns above it cupping two orbs, its limbs brown weed that trail away.
#   blender --background --factory-startup --python sculpts/dragalgemega.py -- <the export's Dragalge-Mega.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
MAIN, BROWNLT, BROWNDK, RED, REDDK, VIOLET, VIOLETDK, OLIVE, OLIVEDK, PINK, EYEC, INK = "#6A3A2E", "#8A5442", "#482620", "#DC5064", "#A6324A", "#7A4CB8", "#503082", "#9A9A58", "#6C6C38", "#F07A90", "#F04050", "#17131A"
B = L_.Short(290, 540, 0.0018, 0.82); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def dragalgemega(src, out):
    k = Kit(src, coat="fur"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=MAIN: b.add(n, s, c, bone); T = lambda L, R, sg=28: tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=9); J = lambda n, s, bone, c, m="skin": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    X = lambda P: B.back(P)[0]; P2 = lambda O, soft=1.2: (lambda P: smoothstep(soft, -soft, U.apart(X(P), O)))
    def plate(n, O, z, bone, col, th=0.012, m="metal", lean=None):
        """A plate in the picture's plane, thick in its middle; z a depth, or a rule of X and Y."""
        O = np.array(O, float); c = O.mean(0); d = z if callable(z) else (lambda x, y: z); R = []
        for f, e in ((1.0, 0.0022), (0.55, th)):
            for x, y in c + (O - c) * f: R += [np.array(at(x, y, d(x, y))) + N * e, np.array(at(x, y, d(x, y))) - N * e]
        J(n, hull(R, merge=4), bone, col, m)
    def tuft(n, x, y, u, v, d, r, bone, col, e=0.0): J(n, T([(x, y, d), ((x + u) / 2 + 2, (y + v) / 2, d + 0.010 + e / 2), (u, v, d + e)], [r, r * 0.72, 0.9], 13), bone, col, "fur")
    def flat(n, L, R, bone, col, f=0.35, m="metal", sg=18):
        P = [at(*p) for p in L]; S = np.array(C.spline(P, per=14)); V, F = tube(P, [r * Q for r in R], seg=sg, per=9); V = np.array(V); i = np.argmin(((V[:, None] - S[None]) ** 2).sum(2), 1); o = (V - S[i]) @ N; J(n, (V - np.outer(o * (1 - f), N), F), bone, col, m)
    LIM = lambda n, L, R, bone, c=None, sg=26: A(n, T(L, R, sg), bone, *(() if c is None else (c,)))
    saw = lambda P, w=12, p=20, i=0: w * np.abs(((X(P)[:, i] / p) % 1) * 2 - 1); front = lambda f, z=0.0: (lambda P: f(P) * (P @ N > z)); above = lambda y, k=0.0, x0=0.0, soft=1.5: (lambda P: smoothstep(soft, -soft, X(P)[:, 1] - y - k * (X(P)[:, 0] - x0) - saw(P)))
    lf = lambda n, L, R, bone="body", c=MAIN, f=0.4: flat(n, L, R, bone, c, f, "leaf", 14)
    LIM("belly", [(420, 260, 0.0), (404, 300, 0.0), (372, 326, 0.0)], [23, 34, 38], "body"); LIM("bodyb", [(372, 326, 0.0), (326, 318, 0.0), (292, 334, 0.0), (270, 374, 0.0), (240, 366, 0.0), (206, 372, 0.0)], [36, 27, 23, 18, 13, 9], "body", VIOLET); LIM("neck", [(424, 262, 0.0), (430, 232, 0.0), (438, 214, 0.006)], [22, 20, 22], "head"); A("head", ell(at(440, 214, 0.010), (27 * Q, 24 * Q, 22 * Q), sub=5), "head"); LIM("snout", [(452, 220, 0.020), (478, 230, 0.030), (498, 234, 0.034)], [17, 11, 6], "head"); LIM("jaw", [(448, 232, 0.016), (466, 246, 0.024)], [12, 6], "head")
    for i, (L, R) in enumerate((([(430, 210, 0.020), (400, 204, 0.030), (374, 186, 0.030), (352, 186, 0.030)], [10, 19, 16, 0.9]), ([(424, 220, 0.014), (396, 222, 0.026), (372, 218, 0.026)], [9, 13, 0.9]), ([(488, 226, 0.036), (506, 228, 0.040), (510, 244, 0.038)], [8, 7, 0.9]))): lf(f"headleaf{i}", L, R, "head")
    for i, (L, R) in enumerate((([(428, 244, 0.020), (436, 280, 0.034), (420, 320, 0.034)], [12, 17, 0.9]), ([(420, 250, 0.018), (402, 276, 0.034), (396, 306, 0.030)], [11, 14, 0.9]), ([(440, 250, 0.010), (456, 280, 0.014), (450, 314, 0.012)], [11, 14, 0.9]), ([(400, 332, 0.030), (420, 344, 0.040), (438, 326, 0.036)], [10, 13, 0.9]), ([(344, 336, 0.046), (320, 354, 0.050), (300, 384, 0.046)], [8, 7, 0.9]), ([(300, 320, 0.026), (284, 300, 0.030), (272, 316, 0.028)], [9, 8, 0.9]), ([(330, 304, 0.022), (322, 280, 0.026), (340, 268, 0.026)], [9, 8, 0.9]))): lf(f"bodyleaf{i}", L, R)
    # the cloak: broad cloths from the brow, red over violet
    def cloth(n, L, W_, d, bone, sx=1): 
        S_ = np.array(C.spline([(*p, 0) for p in L], per=8))[:, :2]; t = np.gradient(S_, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; w = np.interp(np.linspace(0, 1, len(S_)), np.linspace(0, 1, len(W_)), W_); s = np.stack([-t[:, 1], t[:, 0]], 1); D_ = np.interp(np.linspace(0, 1, len(S_)), np.linspace(0, 1, len(d)), d); m = 11; V = []; F = []; K = []; nn = N * 0.004
        for e in (1, -1):
            for j in range(len(S_)):
                for q_ in range(m): f = -1 + 2 * q_ / (m - 1); p = S_[j] + s[j] * w[j] * f; V.append(np.array(at(p[0], p[1], D_[j] - 0.034 * f * f * min(1, w[j] / 30) + 0.007 * math.sin(f * 7 + j * 0.22))) + nn * e); K.append(srgb(RED if e * sx > 0 else VIOLET))
        n_ = len(S_) * m; idx = lambda e, j, q_: e * n_ + j * m + q_
        for j in range(len(S_) - 1):
            for q_ in range(m - 1): F += [[idx(0, j, q_), idx(0, j + 1, q_), idx(0, j + 1, q_ + 1), idx(0, j, q_ + 1)], [idx(1, j, q_), idx(1, j, q_ + 1), idx(1, j + 1, q_ + 1), idx(1, j + 1, q_)]]
            F += [[idx(0, j, 0), idx(1, j, 0), idx(1, j + 1, 0), idx(0, j + 1, 0)], [idx(0, j, m - 1), idx(0, j + 1, m - 1), idx(1, j + 1, m - 1), idx(1, j, m - 1)]]
        for q_ in range(m - 1): F += [[idx(0, 0, q_), idx(0, 0, q_ + 1), idx(1, 0, q_ + 1), idx(1, 0, q_)], [idx(0, len(S_) - 1, q_), idx(1, len(S_) - 1, q_), idx(1, len(S_) - 1, q_ + 1), idx(0, len(S_) - 1, q_ + 1)]]
        b.add(n, outward((np.array(V), F)), None, bone, tint=np.array(K), fuse=False, surface="cloth")
    cloth("capeA", [(452, 186), (384, 158), (316, 150), (246, 216), (160, 300), (22, 420)], [18, 34, 44, 52, 46, 2], [0.050, 0.030, 0.0, -0.020, -0.030, -0.040], "capeL"); cloth("capeB", [(420, 168), (340, 138), (250, 148), (170, 190), (92, 232), (18, 326)], [16, 24, 30, 26, 24, 2], [0.030, 0.0, -0.040, -0.060, -0.070, -0.076], "capeL"); cloth("capeC", [(390, 160), (320, 122), (230, 156), (150, 192), (82, 214)], [14, 20, 22, 18, 2], [0.010, -0.030, -0.080, -0.100, -0.110], "capeL"); cloth("capeT", [(400, 170), (350, 136), (300, 112)], [18, 18, 1], [0.040, 0.030, 0.030], "capeL")
    cloth("capeR", [(446, 180), (500, 164), (528, 220), (528, 300), (490, 370), (392, 392)], [14, 26, 36, 46, 40, 2], [0.050, 0.020, -0.020, -0.040, -0.050, -0.050], "capeR", -1); cloth("capeH", [(400, 176), (450, 196), (500, 200), (530, 226)], [22, 25, 20, 3], [0.060, 0.066, 0.060, 0.050], "capeR")
    # horns that cup an orb each
    for i, (x, s) in enumerate(((388, -1), (470, 1))):
        J(f"stem{i}", T([(446 + 8 * s, 186, 0.040), (x - 4 * s + (0 if s > 0 else 10), 160, 0.044), (x, 142, 0.044)], [5, 5.5, 5], 12), "head", OLIVE, "leaf"); J(f"orb{i}", ell(at(x, 112, 0.044), (18 * Q, 18 * Q, 20 * Q), sub=5), "head", VIOLET, "shell"); J(f"orbh{i}", ell(at(x - 1, 118, 0.056), (12 * Q, 9 * Q, 14 * Q), sub=4), "head", RED, "shell")
        for e, L in ((s, [(x, 142, 0.044), (x + 26 * s, 130, 0.044), (x + 22 * s, 96, 0.044), (x + 48 * s, 84, 0.044), (x + 56 * s, 52, 0.044)]), (-s, [(x, 142, 0.044), (x - 22 * s, 130, 0.044), (x - 26 * s, 106, 0.044), (x - 16 * s, 76, 0.044)])): J(f"horn{i}{e}", T(L, [6, 9, 8.5] + ([8, 0.9] if len(L) == 5 else [0.9]), 14), "head", OLIVE, "leaf")
    # limbs of weed
    for i, (L, r, LV) in enumerate((([(350, 352, 0.040), (344, 410, 0.050), (326, 440, 0.050), (300, 452, 0.050)], 7, ((352, 440, 336, 470), (322, 440, 306, 462))), ([(400, 352, 0.020), (404, 392, 0.026), (418, 418, 0.026)], 6, ((398, 380, 384, 408), (408, 404, 394, 440))), ([(420, 256, 0.030), (376, 288, 0.050), (330, 300, 0.056), (276, 312, 0.056)], 5, ((350, 296, 346, 276),)), ([(456, 250, 0.020), (476, 290, 0.030), (474, 340, 0.030), (444, 376, 0.030)], 5, ()))): J(f"limb{i}", T(L, [r, r, r * 0.9, r * 0.7][: len(L)], 12), "body" if i < 2 else ("armL", "armR")[i - 2], MAIN, "leaf"); [lf(f"limbl{i}{j}", [(x, y, 0.046), ((x + u_) / 2 + 5, (y + v) / 2, 0.052), (u_, v, 0.048)], [4, 7, 0.9]) for j, (x, y, u_, v) in enumerate(LV)]
    for i, (L, R) in enumerate((([(304, 448, 0.050), (260, 470, 0.056), (206, 478, 0.056), (154, 498, 0.050)], [10, 24, 24, 0.9]), ([(280, 470, 0.050), (240, 498, 0.054), (190, 506, 0.050)], [14, 17, 0.9]), ([(416, 416, 0.026), (426, 448, 0.030), (408, 478, 0.028), (372, 492, 0.026)], [8, 17, 15, 0.9]), ([(420, 430, 0.026), (404, 456, 0.030), (392, 478, 0.028)], [9, 10, 0.9]), ([(216, 372, 0.0), (190, 380, 0.004), (160, 394, 0.004), (148, 414, 0.004)], [10, 16, 13, 0.9]), ([(206, 376, 0.010), (190, 404, 0.014), (176, 432, 0.012)], [9, 12, 0.9]), ([(210, 368, -0.010), (176, 368, -0.012), (142, 386, -0.012)], [9, 10, 0.9]))): lf(f"frond{i}", L, R)
    b.paint(front(P2([(344, 296), (396, 300), (404, 340), (372, 356), (342, 344)], 3.0), -9), RED, on=["belly", "bodyb"]); b.paint(lambda P: smoothstep(-2, 2, X(P)[:, 1] - np.interp(X(P)[:, 0], [230, 270, 300, 330, 360], [374, 388, 350, 336, 352])), MAIN, on=["bodyb"]); b.paint(lambda P: smoothstep(3, -3, X(P)[:, 0] - 222), RED, on=["bodyb"])
    b.build(voxel=0.0062, smooth=4, band=0.003, wband=0.030)
    EYE = [(math.cos(t), 0.75 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 21)[:-1]]
    def look(u_, v):
        c = np.tile(srgb(EYEC), (len(u_), 1)); c[np.hypot(u_ / 0.36, v / 0.40) < 1] = srgb(INK); c[np.hypot(u_ + 0.25, v - 0.25) < 0.16] = srgb("#FAFAF6"); return c
    L_.eyes(b, k, B, [(at(448, 220, 0.010), N * 0.94 + E * 0.24), (at(448, 220, 0.010), -N * 0.90 + E * 0.40)], (0.0185, 0.0175), EYE, look, BROWNLT, rimwide=1.22, cut=(0.12, 0.35), shut=1.0, lw=0.26); k.export(out)


if __name__ == "__main__":
    dragalgemega(*args())
