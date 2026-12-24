# Ash-Greninja sculpted again from nothing, from its two pictures: the ninja frog stood on one long leg with the other
# folded, a red blade and a pale visor on its brow, one blue horn and one black, its tongue wound about its neck and
# thrown up behind, and a shuriken of water on its back.
#   blender --background --factory-startup --python sculpts/greninjaash.py -- <the export's Greninja-Ash.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
MAIN, BLUELT, NAVY, BLACK, RED, ROSE, ROSEDK, CREAM, CYAN, CYANLT, WHITE, INK = "#2C62C4", "#5A8EE4", "#1A3576", "#2C2E38", "#DC3C34", "#F08CA0", "#BE5870", "#EFE5A6", "#58C6E6", "#A6E6F6", "#F6F6FA", "#141722"
B = L_.Short(250, 546, 0.0017, 0.92); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def greninjaash(src, out):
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
    LIM("trunk", [(222, 286, 0.0), (234, 316, 0.0), (236, 352, 0.0)], [28, 24, 27], "body")
    LIM("thighR", [(244, 354, 0.02), (252, 386, 0.044), (256, 420, 0.050)], [26, 34, 28], "legR"); LIM("shinR", [(254, 428, 0.048), (252, 462, 0.040), (246, 506, 0.036), (244, 526, 0.036)], [18, 11, 9, 11], "legR"); LIM("thighL", [(222, 356, 0.0), (188, 372, 0.030), (156, 380, 0.052)], [27, 37, 28], "legL"); LIM("shinL", [(158, 388, 0.050), (206, 400, 0.010), (246, 408, -0.020), (262, 440, -0.026), (272, 474, -0.026)], [22, 13, 10, 9, 10], "legL")
    LIM("armR", [(246, 288, 0.0), (292, 298, 0.012), (328, 304, 0.018), (366, 326, 0.022), (386, 332, 0.024)], [18, 15, 19, 10, 11], "armR"); LIM("armL", [(206, 296, -0.03), (190, 326, -0.050), (208, 350, -0.060)], [18, 13, 12], "armL")
    def digits(n, w, T_, bone, r=9):
        for i, t in enumerate(T_): A(f"{n}{i}", T([w, tuple((np.array(w) + np.array(t)) / 2), t], [r, r * 0.8, r * 1.35], 14), bone)
        for i in range(len(T_) - 1): a, e, p = (np.array(at(*t)) for t in (T_[i], T_[i + 1], w)); J(f"web{n}{i}", hull([x + y for x in (p, p + (a - p) * 0.72, p + (e - p) * 0.72) for y in ((0, 0, 0.004), (0, 0, -0.004), N * 0.004, -N * 0.004)], merge=3), bone, CREAM)
    digits("footR", (244, 528, 0.036), ((212, 540, 0.050), (242, 543, 0.094), (278, 540, 0.056)), "legR"); digits("footL", (272, 474, -0.026), ((262, 494, -0.010), (278, 500, 0.002), (290, 488, -0.036)), "legL", 8); digits("handR", (388, 332, 0.024), ((394, 352, 0.040), (420, 336, 0.044), (436, 318, 0.030), (418, 312, 0.012)), "armR", 7.5); digits("handL", (208, 350, -0.060), ((226, 360, -0.050), (214, 372, -0.056)), "armL", 7.5)
    for i, (x, y, d, r, bn) in enumerate(((258, 408, 0.090, 21, "legR"), (152, 380, 0.076, 21, "legL"), (326, 300, 0.044, 14, "armR"))): J(f"blister{i}", ell(at(x, y, d), (r * Q, 12 * Q, r * 1.1 * Q), sub=4), bn, WHITE)
    # the head in its mask, the scarf of tongue
    A("head", ell(at(206, 236, 0.030), (58 * Q, 48 * Q, 37 * Q), sub=5), "head"); LIM("snout", [(196, 252, 0.060), (184, 264, 0.092)], [32, 18], "head")
    n = 26; J("scarf", tube([at(214 + 56 * math.cos(a), 280 + 16 * math.sin(a), 0.020 + 0.085 * math.sin(a)) for a in np.linspace(-0.3, 2 * math.pi - 0.3, n)], [15 * Q] * n, seg=18, per=2), "body", ROSE); J("tongue", T([(262, 264, -0.030), (268, 220, -0.050), (290, 150, -0.056), (326, 104, -0.052), (372, 82, -0.050), (404, 88, -0.050)], [12, 13, 14, 17, 21, 17], 24), "head", ROSE)
    hn = lambda n_, O, d, c, th=0.017: plate(n_, O, d, "head", c, th, "skin")
    hn("hornL", [(160, 120), (180, 176), (184, 216), (158, 220), (148, 184)], 0.040, MAIN); hn("hornR", [(320, 142), (276, 206), (246, 226), (226, 214), (232, 176)], 0.030, BLACK); hn("finL", [(120, 196), (150, 204), (164, 232), (142, 240), (124, 218)], 0.020, NAVY, 0.014); hn("visor", [(160, 182), (196, 196), (236, 196), (284, 192), (262, 210), (224, 220), (176, 216)], 0.076, CYAN, 0.012); hn("blade", [(216, 164), (210, 206), (194, 236), (168, 236), (164, 226), (184, 200)], 0.124, RED, 0.012)
    for i, (x, y, u, v, d, r) in enumerate(((244, 236, 284, 222, 0.050, 14), (246, 246, 292, 246, 0.050, 14), (242, 256, 276, 272, 0.050, 12), (244, 238, 280, 230, -0.030, 14), (244, 250, 276, 264, -0.030, 13), (166, 238, 140, 244, 0.060, 9))): tuft(f"side{i}", x, y, u, v, d, r, "head", BLACK)
    J("dash", T([(240, 244, 0.092), (256, 246, 0.084), (274, 240, 0.062)], [0.9, 4, 0.9], 12), "head", RED)
    # the water shuriken behind it
    c = np.array(at(250, 296, -0.090))
    for i, (u, v) in enumerate(((330, 200), (376, 382), (176, 330), (170, 252))): z = np.array(at(u, v, -0.105)); d = z - c; s = unit(*np.cross(N, d)); J(f"water{i}", hull([c + s * 6 * Q, c - s * 6 * Q] + [c + d * 0.42 + s * 17 * Q * e + N * 0.004 * f for e in (1, -1) for f in (1, -1)] + [c + d * 0.4 + N * 0.013, c + d * 0.4 - N * 0.013, z], merge=3), "body", CYAN, "metal"); J(f"waterlt{i}", hull([c + d * 0.62 + s * 10 * Q * e + N * 0.0095 * f for e in (1, -1) for f in (1, -1)] + [c + d * 0.76 + s * 6 * Q * e + N * 0.007 * f for e in (1, -1) for f in (1, -1)], merge=2), "body", CYANLT, "metal")
    b.paint(front(P2([(204, 292), (226, 300), (226, 326), (238, 340), (220, 336), (206, 314)])), CREAM, on=["trunk"]); b.paint(lambda P: 0.5 * smoothstep(0.0, -0.07, P @ N), NAVY); b.paint(front(P2([(160, 262), (196, 254), (226, 262), (220, 272), (180, 280)]), 0.05), CREAM, on=["snout", "head"]); b.paint(front(P2([(210, 228), (238, 222), (240, 238), (232, 262), (214, 256)]), 0.03), BLACK, on=["head"])
    b.build(voxel=0.0058, smooth=4, band=0.003, wband=0.032)
    for t in ("armR", "armL"): C.share(b.ob if hasattr(b, "ob") else None, t, "body", 0.8) if hasattr(b, "ob") else None
    EYE = [(1.0, -0.1), (0.9, 0.2), (0.3, 0.35), (-0.4, 0.75), (-1.0, 0.95), (-0.95, 0.0), (-0.45, -0.75), (0.5, -0.7)]
    def look(u, v):
        c = np.tile(srgb(WHITE), (len(u), 1)); q = np.hypot((u - 0.05) / 0.42, (v + 0.12) / 0.55); c[q < 1] = srgb("#D8463C"); c[q < 0.4] = srgb(INK); return c
    f = unit(*(N * 0.9 + UP * 0.1)); L_.eyes(b, k, B, [(at(224, 242, 0.04), unit(*(f + E * 0.38))), (at(164, 238, 0.04), unit(*(f - E * 0.55)))], (0.030, 0.0235), EYE, look, MAIN, rimwide=1.1, cut=(0.12, 0.5), shut=1.0, lw=0.24); k.export(out)


if __name__ == "__main__":
    greninjaash(*args())
