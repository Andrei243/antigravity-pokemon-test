# Gigantamax Rillaboom sculpted again from nothing, from its two pictures: a forest grown into a kit of drums, the great
# drum in the middle with its rings and green heart, cymbals in the trees, arms of leaves with a stick each, and the
# drummer himself small at the top of it all.
#   blender --background --factory-startup --python sculpts/rillaboomgmax.py -- <the export's Rillaboom-Gmax.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, slab, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
MAIN, BARKLT, BARKDK, SKIN_, SKINDK, HEART, LEAF, LEAFDK, HIDE, HIDEDK, STICK, FACE, CLOUD, INK = "#8E6A48", "#B08A60", "#5E442E", "#F2E6AE", "#CDBE84", "#1E9A50", "#1C7048", "#0E4230", "#E0B498", "#8C5E50", "#A85A5A", "#43323A", "#E22A5C", "#17131A"
B = L_.Short(278, 546, 0.0017, 0.80); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def rillaboomgmax(src, out):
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
    def puffs(n, P, bone="body", r0=9.0):              # the red cloud of a giant: a chain of puffs from large to small
        L = np.array(C.spline([tuple(p) for p in P], per=4)); [J(f"{n}{i}", ell(at(p[0] + 0.30 * r0 * math.sin(i * 2.3), p[1] + 0.34 * r0 * math.cos(i * 1.9), p[2]), (r * Q, r * Q, r * Q), sub=3), bone, CLOUD, "skin") for i, p in enumerate(L[::1]) for r in (r0 * (1.12 - 0.80 * i / len(L)) * (1.0, 0.68, 0.86)[i % 3],)]
    def drum(n, c, o, r, h, skin, side, rings=(), rim=None, taper=0.92):
        c = np.array(at(*c)); o = unit(*o); q = Q; J(n, lathe(c, o, [(0, -h * q), (r * taper * q, -h * q), (r * 1.03 * q, -h * 0.4 * q), (r * q, 0), (0, 0)], seg=40), "body", side, "shell"); J(n + "s", lathe(c, o, [(0, -2 * q), (r * 0.97 * q, -2 * q), (r * 0.95 * q, 3 * q), (0, 5 * q)], seg=44), "body", skin, "shell")
        if rim: J(n + "rim", tube([c + (unit(*np.cross(o, UP)) * math.cos(t) + np.cross(o, unit(*np.cross(o, UP))) * math.sin(t)) * r * q for t in np.linspace(0, 2 * math.pi, 37)], [rim[0] * q] * 37, seg=10, per=1), "body", rim[1], "shell")
        for i, (f, col) in enumerate(rings): J(f"{n}r{i}", lathe(c + o * (4.4 + 1.4 * i) * q, o, [(0, -2 * q), (r * f * q, -2 * q), (r * f * 0.985 * q, 1.4 * q), (0, 2.2 * q)], seg=44), "body", col, "shell")
    fw = N * 0.97 - E * 0.06 + UP * 0.10; drum("great", (274, 436, 0.130), fw, 84, 110, SKIN_, MAIN, ((0.84, "#E4D69A"), (0.79, SKIN_), (0.62, "#E4D69A"), (0.57, SKIN_), (0.39, HEART)), (5, SKINDK), 0.96)
    for i, (x, bn, d) in enumerate(((222, "legL", 0.100), (326, "legR", 0.100), (240, "legL", -0.040), (316, "legR", -0.040))): s = -1 if x < 274 else 1; LIM(f"foot{i}", [(x - 4 * s, 494, d), (x + 14 * s, 520, d + 0.004), (x + 22 * s, 536, d + 0.006)], [24, 21, 24], bn)
    def tom(n, x, y, z, r, h):                                    # a small drum with a zigzag of bark
        drum(n, (x, y, z), UP * 0.80 + N * 0.60, r, h, HIDE, MAIN, (), (3.2, BARKDK)); c = np.array(at(x, y, z)); o = unit(*(UP * 0.80 + N * 0.60)); a_ = unit(*np.cross(o, N)); v = np.cross(o, a_); [J(f"{n}z{i}", hull([c + (a_ * math.cos(t + e) + v * math.sin(t + e)) * r * 1.05 * Q + o * hh * Q for e, hh in ((-0.24, -4), (0.24, -4), (0.0, -h * 0.55))] + [c + (a_ * math.cos(t) + v * math.sin(t)) * r * 0.9 * Q - o * 8 * Q], merge=1), "body", BARKDK, "shell") for i, t in enumerate(np.linspace(0, 2 * math.pi, 13)[:-1])]
    for i, (x, y) in enumerate(((214, 350), (274, 344), (334, 350))): tom(f"tom{i}", x, y, 0.080, 27, 32)
    # the stumps
    for n, x, bn, z in (("sL", 156, "legL", -0.020), ("sR", 372, "legR", -0.050)):
        LIM(n, [(x, 420, z), (x, 470, z), (x, 490, z)], [38, 40, 38], "body"); drum(n + "d", (x, 400, z + 0.010), UP * 0.88 + N * 0.44, 41, 24, LEAFDK, BARKDK, (), (4, "#5C5A34")); [J(f"{n}t{i}", T([(x - 26 + 26 * i, 410, z + 0.066 - 0.012 * abs(i - 1)), (x - 24 + 25 * i, 440, z + 0.072 - 0.012 * abs(i - 1))], [11, 1], 8), "body", "#5C5A34", "shell") for i in range(3)]
        for i, dx in enumerate((-1, 1)): LIM(f"{n}l{i}", [(x + 18 * dx, 484, z), (x + 32 * dx, 520, z + 0.004), (x + 42 * dx, 536, z + 0.006)], [23, 17, 19], bn)
        [J(f"{n}k{i}", ell(at(x + dx, y, z + 0.066), (5 * Q, 3.5 * Q, 9 * Q), sub=3), "body", BARKDK, "shell") for i, (dx, y) in enumerate(((-16, 456), (8, 466), (22, 448)))]
    # the two trees and their cymbals
    LIM("treeR", [(462, 214, -0.010), (466, 270, 0.0), (480, 330, 0.010), (478, 400, 0.020), (482, 460, 0.024)], [3, 17, 25, 33, 38], "body"); [LIM(f"rootR{i}", [(482, 452, 0.024), (x, 506, z), (u_, 536, z)], [36, 24, 14], "legR") for i, (x, u_, z) in enumerate(((452, 414, 0.050), (506, 534, 0.030), (484, 490, 0.080)))]; LIM("brR", [(478, 330, 0.010), (454, 306, 0.020), (440, 290, 0.030)], [15, 11, 9], "body"); LIM("treeL", [(70, 500, 0.0), (90, 462, 0.0), (92, 410, 0.0), (78, 370, 0.0)], [16, 19, 16, 13], "body"); LIM("brL", [(80, 384, 0.0), (52, 356, 0.006), (24, 348, 0.010)], [12, 9, 7], "body"); LIM("brLb", [(82, 384, 0.0), (104, 350, 0.006), (124, 320, 0.010)], [13, 10, 7], "body"); LIM("rootL", [(76, 490, 0.0), (96, 520, 0.0), (112, 538, 0.0)], [17, 14, 12], "legL"); LIM("twig", [(384, 440, -0.040), (412, 456, -0.040), (426, 420, -0.040)], [12, 10, 2], "body")
    def cymbal(n, x, y, z, r, o): c = np.array(at(x, y, z)); o = unit(*o); J(n, lathe(c, o, [(0, -13 * Q), (r * 0.3 * Q, -12 * Q), (r * Q, -5 * Q), (r * 1.02 * Q, 0), (r * 0.96 * Q, 2 * Q), (0, 3 * Q)], seg=40), "body", HIDEDK, "shell"); J(n + "s", lathe(c + o * 1.8 * Q, o, [(0, 0), (r * 0.93 * Q, 0), (r * 0.90 * Q, 2 * Q), (0, 3 * Q)], seg=40), "body", HIDE, "shell")
    cymbal("cy0", 426, 266, 0.060, 53, N * 0.90 - E * 0.30 + UP * 0.30); cymbal("cy1", 150, 300, 0.040, 40, N * 0.86 + E * 0.36 + UP * 0.34); cymbal("cy2", 50, 324, 0.030, 42, N * 0.60 + E * 0.26 + UP * 0.74); cymbal("cy3", 480, 268, 0.040, 25, N * 0.70 + UP * 0.70); cymbal("cy4", 40, 352, 0.020, 26, N * 0.50 + UP * 0.80)
    # the arms of leaves, a stick in each hand
    import random; rn = random.Random(7)
    def foliage(n, L, R, bone, stick):
        LIM(n, L, [r * 0.62 for r in R], bone, LEAFDK); S_ = np.array(C.spline([at(*p) for p in L], per=6)); m = len(S_); rr = np.interp(np.arange(m), np.linspace(0, m - 1, len(R)), R)
        for i in range(m):
            tn = unit(*(S_[min(i + 1, m - 1)] - S_[max(i - 1, 0)])); a_ = unit(*np.cross(tn, N)); v = np.cross(tn, a_)
            for j in range(5): t = 2 * math.pi * j / 5 + i * 0.7; o = a_ * math.cos(t) + v * math.sin(t); p = S_[i] + o * rr[i] * 0.40 * Q; J(f"{n}f{i}{j}", hull([p + np.cross(o, tn) * e * rr[i] * 0.34 * Q for e in (1, -1)] + [p + tn * 0.25 * rr[i] * Q, p - tn * 0.25 * rr[i] * Q, p + o * rr[i] * rn.uniform(0.75, 1.05) * Q - tn * 0.3 * rr[i] * Q], merge=1), bone, LEAF if (i + j) % 3 else HEART, "leaf")
        p, q = stick; J(n + "st", T([p, q], [4.4, 4.0], 10), bone, STICK, "shell"); J(n + "sth", ell(at(*q), (7.5 * Q, 7.5 * Q, 11 * Q), sub=3), bone, STICK, "shell")
    foliage("arm0", [(300, 334, -0.020), (344, 310, -0.040), (362, 268, -0.050), (364, 224, -0.050)], [15, 19, 21, 27], "armR", ((360, 220, -0.050), (348, 170, -0.050))); foliage("arm1", [(312, 356, -0.050), (376, 356, -0.080), (440, 326, -0.090), (500, 276, -0.080), (512, 236, -0.070)], [15, 21, 23, 21, 25], "armR", ((514, 236, -0.070), (532, 190, -0.060))); foliage("arm2", [(246, 336, -0.020), (212, 334, -0.040), (184, 296, -0.050), (174, 252, -0.050)], [14, 17, 19, 26], "armL", ((178, 246, -0.050), (196, 196, -0.050))); foliage("arm3", [(236, 358, -0.050), (190, 392, -0.080), (134, 374, -0.090), (96, 330, -0.080), (96, 296, -0.070)], [15, 20, 22, 20, 24], "armL", ((100, 290, -0.070), (110, 236, -0.060)))
    # the drummer
    A("apeb", ell(at(274, 332, 0.020), (30 * Q, 26 * Q, 26 * Q), sub=5), "head", FACE); A("ape", ell(at(274, 306, 0.040), (25 * Q, 24 * Q, 24 * Q), sub=5), "head", FACE); A("muz", ell(at(272, 316, 0.072), (14 * Q, 10 * Q, 10 * Q), sub=4), "head", "#8A6A6A"); A("nosea", ell(at(272, 311, 0.082), (6 * Q, 5 * Q, 4 * Q), sub=3), "head", "#E8743C"); [J(f"mop{i}", hull([p0 + sd * e * 6.5 * Q for e in (1, -1)] + [p0 + o * 13 * Q + sd * e * 5 * Q + UP * 3 * Q for e in (1, -1)] + [p0 + o * 8 * Q + UP * 9 * Q, p0 + o * 27 * Q - UP * (5 if i % 2 else -4) * Q], merge=1), "head", LEAF if i % 3 else HEART, "leaf") for i in range(16) for t in (2 * math.pi * i / 16,) for o in (E * math.cos(t) + N * math.sin(t),) for sd in (E * -math.sin(t) + N * math.cos(t),) for p0 in (np.array(at(274, 291 - 5 * (i % 2), 0.036)) + o * 10 * Q,)]; A("cap", ell(at(274, 288, 0.034), (21 * Q, 20 * Q, 13 * Q), sub=4), "head", LEAFDK); J("sprig", T([(274, 282, 0.034), (282, 262, 0.034), (274, 250, 0.034)], [5, 4, 0.9], 8), "head", LEAF, "leaf"); [J(f"arma{s}", T([(274 + 20 * s, 328, 0.040), (274 + 40 * s, 334, 0.066), (274 + 52 * s, 322, 0.080)], [9, 8, 8], 12), "head", FACE) for s in (1, -1)]; [J(f"sticka{s}", T([(274 + 50 * s, 326, 0.084), (274 + 66 * s, 300, 0.090)], [3, 3], 8), "head", STICK, "shell") for s in (1, -1)]
    puffs("cla", [(248, 250, 0.040), (266, 246, 0.040), (290, 250, 0.040), (304, 244, 0.040)][::-1], "head", 9)
    b.build(voxel=0.0072, smooth=4, band=0.003, wband=0.034)
    EYE = [(-1.0, -0.1), (-0.4, 0.2), (0.4, 0.55), (1.0, 0.75), (0.85, -0.2), (0.2, -0.7), (-0.6, -0.6)]
    def look(u_, v): c = np.tile(srgb("#F2C040"), (len(u_), 1)); c[np.hypot(u_ / 0.42, v / 0.6) < 1] = srgb(INK); return c
    L_.eyes(b, k, B, [(at(274 + 10 * s, 302, 0.040), N * 0.94 + E * 0.30 * s) for s in (-1, 1)], (0.0125, 0.0105), EYE, look, FACE, rimwide=1.15, cut=(0.12, 0.35), shut=1.0, lw=0.30); k.export(out)


if __name__ == "__main__":
    rillaboomgmax(*args())
