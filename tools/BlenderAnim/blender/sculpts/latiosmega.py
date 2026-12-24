# Mega Latios sculpted again from nothing, from its two pictures: a level flight on two great violet pods, a long jagged
# blade grown from each, a white neck stretched ahead and slim legs trailing.
#   blender --background --factory-startup --python sculpts/latiosmega.py -- <the export's Latios-Mega.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, slab, ring_band, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
MAIN, WHITE, SHADE, VIOLETDK, RED, GOLD, INK = "#9484DC", "#F4F4F8", "#C6C8D6", "#6456A4", "#D8263A", "#F2C42E", "#17131A"
ICE, ICELT, ICEDK = MAIN, WHITE, VIOLETDK
B = L_.Short(285, 448, 0.0021, 0.67); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def latiosmega(src, out):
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
    H_ = lambda n, P, bone="body", c=MAIN, m=3, s="shell": J(n, hull([np.array(at(*p)) for p in P], merge=m), bone, c, s); kx = float(np.linalg.norm(np.array(at(1, 0, 0)) - np.array(at(0, 0, 0)))); sheet = lambda n, P, th, c, bone="body", z=0.0, s="shell": J(n, slab([(x * kx, (-y) * Q) for x, y in P], np.array(at(0, 0, z)), B.E, UP, th), bone, c, s)
    def edged(n, P, z, bone="body", c=None, r=None, th=0.012, inset=5):          # a plate with a rim of gold
        c = c or MAIN; r = r or GOLD; m_ = np.mean(np.array(P, float), 0); sheet(n + "r", P, th, r, bone, z); sheet(n, [tuple(m_ + (np.array(p) - m_) * max(0.2, 1 - inset / max(1, np.linalg.norm(np.array(p) - m_)))) for p in P], th * 1.7, c, bone, z)
    ice = lambda n, P, bone="body", m=3: stone(b, n, [np.array(at(*p)) for p in P], bone, ICE, ICELT, ICEDK, m, "metal"); stone = sibling("calyrex").stone
    def icy(n, P, z, th, bone): m_ = np.mean(np.array(P, float), 0); ice(n, [(x, y, z) for x, y in P] + [(m_[0] + (x - m_[0]) * 0.55, m_[1] + (y - m_[1]) * 0.55, z + e * th) for x, y in P for e in (1, -1)], bone)
    # the long spindle of a body and the neck stretched ahead of it
    LIM("neck", [(66, 214, 0.0), (92, 226, 0.0), (124, 248, 0.0), (166, 276, 0.0)], [18, 19, 25, 38], "head", WHITE); LIM("body", [(150, 272, 0.0), (206, 306, 0.0), (270, 336, 0.0), (340, 352, 0.0), (400, 356, 0.0), (452, 352, 0.0)], [36, 47, 50, 40, 22, 3], "body", WHITE)
    A("head", ell(at(48, 206, 0.0), (32 * Q, 22 * Q, 24 * Q), rot=(0, 0, 0), sub=5), "head", WHITE); LIM("snout", [(40, 212, 0.0), (22, 220, 0.0), (9, 223, 0.0)], [16, 10, 3], "head", WHITE)
    for s, L, F, r in ((1, [(74, 202, 0.026), (92, 176, 0.040), (102, 160, 0.046)], ((94, 146), (108, 142), (116, 154)), 11), (-1, [(50, 194, -0.022), (49, 176, -0.034), (48, 166, -0.036)], ((38, 156), (46, 148), (57, 156)), 9)):
        J(f"ear{s}", T(L, [r + 1, r, r - 1], 18), "head", WHITE); [J(f"earp{s}{i}", T([L[-1], ((L[-1][0] + x) / 2, (L[-1][1] + y) / 2, L[-1][2]), (x, y, L[-1][2] + 0.002)], [r * 0.6, r * 0.42, 0.8], 12), "head", WHITE) for i, (x, y) in enumerate(F)]
    # the pods, a blade and three claws to each
    LIM("shoulderR", [(232, 288, 0.030), (240, 268, 0.070), (250, 256, 0.096)], [26, 22, 20], "armR", WHITE); LIM("shoulderL", [(180, 294, -0.030), (170, 300, -0.070), (164, 304, -0.090)], [26, 22, 18], "armL", WHITE)
    J("podR", T([(168, 200, 0.128), (200, 206, 0.132), (260, 222, 0.138), (330, 246, 0.138), (400, 272, 0.132), (446, 292, 0.126)], [3, 24, 42, 46, 33, 12], 32), "armR", MAIN, "fur"); sheet("bladeR", [(262, 188), (330, 166), (404, 140), (470, 116), (512, 122), (550, 136), (520, 139), (526, 152), (500, 150), (504, 163), (474, 160), (446, 184), (410, 226), (396, 252), (330, 232)], 0.018, MAIN, "armR", 0.140, "fur")
    [J(f"clawR{i}", T([(436, 288 - 6 * i, 0.128 + 0.012 * (i - 1)), (452, 284 - 8 * i + 6, 0.130 + 0.018 * (i - 1)), (466, 294 - 14 * i, 0.130 + 0.022 * (i - 1))], [7, 5.5, 0.8], 12), "armR", WHITE, "shell") for i in range(3)]
    J("podL", T([(92, 272, -0.124), (108, 296, -0.130), (152, 322, -0.136), (214, 346, -0.136), (276, 360, -0.130), (322, 364, -0.124)], [3, 22, 35, 36, 25, 8], 28), "armL", MAIN, "fur"); sheet("bladeL", [(150, 294), (206, 262), (268, 224), (322, 206), (362, 214), (336, 222), (340, 234), (314, 236), (318, 248), (290, 252), (262, 290), (240, 330)], 0.016, MAIN, "armL", -0.140, "fur")
    [J(f"clawL{i}", T([(312, 366 - 5 * i, -0.126), (326, 366 - 7 * i, -0.128 + 0.010 * (i - 1)), (338, 370 - 11 * i, -0.128 + 0.014 * (i - 1))], [6, 5, 0.8], 12), "armL", WHITE, "shell") for i in range(3)]
    tri = lambda n, P, d, bone: J(n, tube([at(x, y, d) for x, y in P + P[:1]], [3.2 * Q] * 4, seg=8, per=6), bone, WHITE); tri("mark", [(190, 214), (198, 193), (222, 192)], 0.196, "armR")
    # slim legs trailing
    J("hipN", T([(222, 326, 0.056), (262, 330, 0.078), (308, 344, 0.084), (346, 364, 0.082)], [14, 27, 26, 12], 24), "tail", MAIN, "fur"); J("legN", T([(318, 352, 0.084), (362, 378, 0.086), (408, 402, 0.086), (424, 408, 0.086)], [19, 13, 9, 7], 20), "tail", MAIN, "fur"); [J(f"footN{i}", T([(418, 406, 0.086), (430, 404 + 6 * i, 0.088), (444, 402 + 9 * i, 0.088)], [7, 5, 0.8], 12), "tail", MAIN, "fur") for i in range(2)]
    J("legF", T([(238, 366, -0.040), (262, 392, -0.050), (282, 420, -0.056), (290, 432, -0.056)], [24, 15, 9, 7], 20), "tail", MAIN, "fur"); [J(f"footF{i}", T([(286, 428, -0.056), (292 + 5 * i, 436, -0.056), (292 + 12 * i, 446 - 3 * i, -0.055)], [6.5, 5, 0.8], 12), "tail", MAIN, "fur") for i in range(2)]
    b.paint(lambda P: smoothstep(-1.6, 1.6, X(P)[:, 1] - 338 - 0.06 * (X(P)[:, 0] - 250) + 60 * smoothstep(300, 380, X(P)[:, 0])), MAIN, on=["body"]); b.paint(lambda P: smoothstep(1.3, -1.3, X(P)[:, 1] - 206 + 0.42 * (X(P)[:, 0] - 24)) * (X(P)[:, 0] < 68), MAIN, on=["head", "snout"]); [b.paint(front(P2([(14, 224), (30, 222), (40, 230), (30, 236), (18, 231)], 1.0), 0.0) if s > 0 else (lambda P: P2([(14, 224), (30, 222), (40, 230), (30, 236), (18, 231)], 1.0)(P) * (P @ N < 0)), "#B8404A", on=["snout", "head"]) for s in (1, -1)]
    b.build(voxel=0.0066, smooth=4, band=0.003, wband=0.034)
    EYE = [(-1.0, -0.45), (-0.4, 0.3), (0.4, 0.8), (1.0, 0.75), (0.7, -0.3), (0.2, -0.75), (-0.5, -0.75)]
    def look(u_, v):
        c = np.tile(srgb("#FAFAF6"), (len(u_), 1)); q = np.hypot((u_ + 0.04) / 0.48, (v + 0.02) / 0.68); c[q < 1] = srgb(RED); c[np.hypot((u_ + 0.04) / 0.18, (v + 0.02) / 0.46) < 1] = srgb(INK); return c
    L_.eyes(b, k, B, [(at(40, 208, 0.0), N * s - E * 0.30 + UP * 0.08) for s in (1, -1)], (0.0235, 0.0195), EYE, look, WHITE, rimwide=1.18, cut=(0.12, 0.35), shut=1.0, lw=0.24); k.export(out)


if __name__ == "__main__":
    latiosmega(*args())
