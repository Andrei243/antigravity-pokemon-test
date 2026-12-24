# Gigantamax Corviknight sculpted again from nothing, from its two pictures: a raven of blue steel with wings like a night
# sky slashed with red, and the blades of its back flown off as small red birds of their own.
#   blender --background --factory-startup --python sculpts/corviknightgmax.py -- <the export's Corviknight-Gmax.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, slab, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
MAIN, NAVYLT, NAVYDK, STEEL, RED, REDLT, GREY, GREYDK, CLOUD, INK = "#26244E", "#4A4880", "#17152E", "#3E4C8E", "#EE4656", "#FC7A80", "#85848E", "#55545E", "#E22A5C", "#0F0D14"
B = L_.Short(275, 482, 0.0017, 0.82); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def corviknightgmax(src, out):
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
    LIM("body", [(200, 262, 0.020), (206, 316, 0.010), (222, 352, 0.0)], [44, 60, 50], "body"); LIM("neck", [(192, 236, 0.024), (200, 276, 0.020)], [38, 48], "head"); A("head", ell(at(188, 230, 0.030), (34 * Q, 29 * Q, 31 * Q), sub=5), "head"); LIM("beak", [(170, 238, 0.054), (144, 246, 0.076), (122, 264, 0.086)], [23, 15, 3], "head"); LIM("beakl", [(172, 254, 0.054), (146, 266, 0.074)], [18, 9], "head", GREY)
    for i, (x, y, u_, v, r, z) in enumerate(((180, 212, 166, 188, 9, 0.030), (190, 208, 188, 180, 9, 0.026), (200, 210, 210, 184, 9, 0.020), (170, 216, 152, 200, 7, 0.036))): J(f"crest{i}", T([(x, y + 8, z), ((x + u_) / 2, (y + v) / 2, z), (u_, v, z)], [r * 1.3, r, 0.9], 12), "head", MAIN, "metal")
    for i in range(16): a = 2 * math.pi * i / 16; o = E * math.cos(a) + N * math.sin(a); p = np.array(at(198, 272 + 10 * (i % 2), 0.016)); J(f"ruff{i}", tube([p + o * 42 * Q, p + o * 52 * Q - UP * 16 * Q, p + o * 54 * Q - UP * (36 + 8 * (i % 3)) * Q], [13 * Q, 11 * Q, 0.9 * Q], seg=12, per=5), "head", MAIN if i % 2 else NAVYLT, "metal")
    # armour over breast and thighs
    for i, (x, y, z, rx, ry, rz) in enumerate(((184, 336, 0.080, 24, 26, 20), (226, 330, 0.082, 26, 24, 22), (208, 366, 0.070, 30, 20, 26))): J(f"plate{i}", ell(at(x, y, z), (rx * Q, rz * Q, ry * Q), sub=4), "body", STEEL if i % 2 else NAVYLT, "metal")
    for bn, x, y, z, u_ in (("legR", 250, 372, 0.060, 254), ("legL", 178, 376, -0.010, 190)):
        A("thigh" + bn, ell(at(x, y, z), (27 * Q, 27 * Q, 38 * Q), sub=5), bn, STEEL); LIM("shin" + bn, [(x + 2, y + 28, z), (u_, y + 48, z + 0.006), (u_ - 4, y + 64, z + 0.006)], [12, 9, 11], bn, GREY); [J(f"tal{bn}{i}", T([(u_ - 4, y + 62, z + 0.008), (u_ - 4 + dx, y + 72, z + 0.020), (u_ - 4 + dx * 1.5, y + 94 - abs(dx) * 0.4, z + 0.020)], [9, 8, 0.9], 12), bn, NAVYLT, "metal") for i, dx in enumerate((-18, 0, 16))]; J("cap" + bn, T([(x - 4, y - 24, z + 0.040), (x - 2, y + 6, z + 0.052), (x + 2, y + 34, z + 0.030)], [6, 13, 1], 12), bn, "#4C64B4", "metal")
    [flat(f"rect{i}", [(236, 372, -0.030), ((236 + u_) / 2, (372 + v) / 2, -0.036), (u_, v, -0.040)], [20, 15, 5], "tail", MAIN if i % 2 else NAVYLT, 0.3, "metal", 14) for i, (u_, v) in enumerate(((300, 384), (302, 402), (288, 418)))]
    # a wing: an arm of steel and long quills, each with its slash of red on both faces
    def quill(n, p, q, w, z0, z1, bone, red=True, bow=0.0):
        p, q = np.array(p, float), np.array(q, float); d = q - p; l = np.linalg.norm(d); d /= l; s = np.array([-d[1], d[0]]); f = np.array([0, 0.10, 0.30, 0.55, 0.78, 0.92, 1.0]); W_ = np.array([0.55, 0.80, 1.0, 1.0, 0.82, 0.48, 0.03]) * w; m = lambda t: p + d * l * t + s * bow * l * math.sin(math.pi * t); O = [tuple(m(t) + s * v) for t, v in zip(f, W_)] + [tuple(m(t) - s * v) for t, v in list(zip(f, W_))[::-1]]
        def bend(V): V = np.array(V); t = np.clip(((X(V) - p) @ d) / l, 0, 1); return V + np.outer(z0 + (z1 - z0) * t, N)
        def lay(nn, O, th, c, tip=None):
            V, F = slab([(x * kx, (-y) * Q) for x, y in O], np.array(at(0, 0, 0.0)), B.E, UP, th); V = bend(V); K = None
            if tip: t = np.clip(((X(V) - p) @ d) / l, 0, 1); a = smoothstep(0.74, 0.80, t)[:, None]; K = srgb(c) * (1 - a) + srgb(tip) * a
            b.add(nn, outward((V, F)), c if K is None else None, bone, fuse=False, surface="metal", **({} if K is None else {"tint": K}))
        lay(n, O, 0.012, MAIN, NAVYLT)
        if red: g0 = np.array([0.12, 0.26, 0.45, 0.62, 0.74]); w1 = np.array([0.03, 0.30, 0.36, 0.26, 0.03]) * w; lay(n + "r", [tuple(m(t) + s * v) for t, v in zip(g0, w1)] + [tuple(m(t) - s * v) for t, v in list(zip(g0, w1))[::-1]], 0.017, RED)
    for i, (p, q, w, bow) in enumerate((((276, 188), (542, 84), 34, -0.10), ((272, 210), (532, 164), 27, -0.05), ((270, 226), (504, 236), 25, -0.03), ((264, 240), (464, 282), 23, 0.0), ((258, 250), (410, 308), 20, 0.0), ((250, 258), (358, 322), 17, 0.0), ((242, 264), (308, 326), 14, 0.0))): quill(f"qR{i}", p, q, w, -0.020 - 0.012 * i, -0.110 - 0.010 * i, "wingR", True, bow)
    for i, (p, q, w) in enumerate((((140, 290), (12, 328), 19), ((144, 300), (30, 358), 16), ((148, 306), (58, 372), 15), ((152, 312), (84, 378), 14), ((156, 316), (110, 376), 13), ((160, 318), (134, 370), 11))): quill(f"qL{i}", p, q, w, -0.030 - 0.010 * i, -0.060 - 0.008 * i, "wingL", True, 0.06)
    LIM("armR", [(228, 276, 0.0), (264, 214, -0.020), (310, 150, -0.040), (380, 114, -0.070)], [26, 25, 21, 9], "wingR"); LIM("armL", [(170, 296, -0.020), (140, 286, -0.030), (92, 286, -0.040), (62, 296, -0.046)], [22, 20, 14, 6], "wingL")
    # the blades of its back, flown
    def bird(n, x, y, r, a, z):
        R = lambda px, py: (x + (px * math.cos(a) - py * math.sin(a)) * r, y + (px * math.sin(a) + py * math.cos(a)) * r); sl = lambda nn, O, th, c, dz=0.0: J(nn, slab([(R(*p)[0] * kx, -R(*p)[1] * Q) for p in O], np.array(at(0, 0, z + dz)), B.E, UP, th), "body", c, "metal")
        sl(n + "b", [(0, -1.0), (0.16, -0.2), (0.12, 0.5), (0, 0.95), (-0.14, 0.4), (-0.16, -0.2)], 0.016, RED); sl(n + "wl", [(-0.08, 0.10), (-0.55, -0.12), (-1.15, -0.60), (-0.62, 0.18), (-0.06, 0.44)], 0.010, MAIN, -0.004); sl(n + "wr", [(0.08, 0.10), (0.55, -0.12), (1.15, -0.60), (0.62, 0.18), (0.06, 0.44)], 0.010, MAIN, -0.004); sl(n + "vl", [(-0.10, 0.16), (-0.52, 0.02), (-0.90, -0.30), (-0.50, 0.15)], 0.015, RED, -0.004); sl(n + "vr", [(0.10, 0.16), (0.52, 0.02), (0.90, -0.30), (0.50, 0.15)], 0.015, RED, -0.004)
    bird("birdA", 402, 430, 44, 0.35, 0.090); bird("birdB", 396, 354, 24, 0.10, 0.050); bird("birdC", 82, 408, 26, 1.00, 0.070); bird("birdD", 112, 254, 13, 1.10, 0.050)
    puffs("cla", [(184, 182, 0.020), (164, 184, 0.030), (152, 200, 0.036), (152, 212, 0.036)][::-1], r0=9); puffs("clb", [(222, 190, 0.010), (244, 196, 0.004), (252, 212, 0.004), (232, 226, 0.010)], r0=11)
    b.build(voxel=0.0066, smooth=4, band=0.003, wband=0.034)
    EYE = [(-1.0, -0.5), (-0.4, 0.05), (0.4, 0.5), (1.0, 0.8), (0.8, -0.1), (0.2, -0.6), (-0.5, -0.7)]
    def look(u_, v): c = np.tile(srgb(RED), (len(u_), 1)); c[np.hypot(u_ + 0.05, v) < 0.26] = srgb(INK); return c
    L_.eyes(b, k, B, [(at(186, 228, 0.030), N * s * 0.94 - E * 0.34) for s in (1, -1)], (0.0215, 0.0145), EYE, look, NAVYLT, rimwide=1.2, cut=(0.12, 0.35), shut=1.0, lw=0.26); k.export(out)


if __name__ == "__main__":
    corviknightgmax(*args())
