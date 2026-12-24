# Ultra Necrozma sculpted again from nothing, from its two pictures: a dragon of white light on four torn wings, a mail of
# gold crystal down its breast, two great gold prisms for its feet and a barbed tail.
#   blender --background --factory-startup --python sculpts/necrozmaultra.py -- <the export's Necrozma-Ultra.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, slab, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
MAIN, WHITE, SHADE, GOLD, GOLDLT, GOLDDK, INK = "#FBFAF2", "#FFFFFF", "#DAD8CC", "#EEC83A", "#FBE88C", "#B8901C", "#17131A"
B = L_.Short(285, 480, 0.0018, 0.88); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def necrozmaultra(src, out):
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
    k.bird = b; NZ = sibling("necrozma"); NZ.B, NZ.at, NZ.Q = B, at, Q; cut = lambda n, P, bone="body", **kw: NZ.cut(k, n, P, bone, **kw); spike = lambda n, p, q, r, d, bone="body", e=None, **kw: NZ.spine(k, n, p, q, r, d, bone, e, **kw); claw = lambda n, L, R, d, bone: NZ.claw(k, n, L, R, d, bone); wire = lambda n, L, R, bone: NZ.bar(k, n, L, R, bone)
    def prism(n, P, z, th, bone, **kw):                     # a cut crystal from its outline: a ridge down the middle of each face
        m_ = np.mean(np.array(P, float), 0); cut(n, [(x, y, z) for x, y in P] + [(m_[0] + (x - m_[0]) * 0.45, m_[1] + (y - m_[1]) * 0.45, z + e * th) for x, y in P for e in (1, -1)], bone, merge=5, **kw)
    GT = dict(tones=(GOLDDK, GOLD, GOLDLT)); mx = lambda P: [(570 - x, y) for x, y in P]
    LIM("body", [(286, 176, 0.020), (288, 210, 0.012), (290, 262, 0.0), (278, 310, -0.010), (240, 356, -0.040)], [16, 40, 42, 40, 36], "body"); LIM("tailc", [(250, 350, -0.040), (200, 388, -0.070), (150, 408, -0.090), (104, 430, -0.100), (78, 462, -0.100), (72, 478, -0.100)], [36, 26, 18, 12, 6, 1], "body"); LIM("hipL", [(264, 296, 0.010), (246, 332, 0.040), (236, 362, 0.060)], [34, 25, 20], "legL"); LIM("hipR", [(312, 284, 0.010), (336, 300, 0.020), (356, 330, 0.030)], [34, 24, 17], "legR")
    for i, (p, q, r) in enumerate((((214, 372), (202, 294), 12), ((168, 398), (148, 330), 11), ((126, 416), (100, 370), 9))): J(f"barb{i}", T([(*p, -0.070), ((p[0] + q[0]) / 2 - 2, (p[1] + q[1]) / 2, -0.074), (*q, -0.076)], [r * 1.4, r, 0.9], 12), "body", WHITE, "shell")
    # mail of crystal
    for i, (x, y, r) in enumerate(((262, 204, 17), (286, 214, 19), (310, 204, 17), (272, 232, 18), (300, 232, 18), (286, 250, 18), (276, 262, 13), (298, 262, 13), (287, 284, 14))): c = np.array(at(x, y, 0.012 + math.sqrt(max(0.0, (43 * Q) ** 2 - ((x - 287) * kx) ** 2)) - 0.00022 * (y - 204))); J(f"mail{i}", hull([c + (E * math.cos(t) * 0.9 + UP * math.sin(t) * 1.15) * r * f * Q + N * h * Q for t in np.linspace(0, 2 * math.pi, 7)[:-1] for f, h in ((1.0, -14), (1.0, 1), (0.55, 9))], merge=3), "body", (GOLD, GOLDLT, GOLD, GOLDDK, GOLD, GOLDLT, GOLDDK, GOLD, GOLD)[i], "metal")
    for s in (1, -1): spike(f"pauld{s}", (286 + 28 * s, 206), (286 + 36 * s, 176), 9, 0.050, "body", **GT)
    # the head
    A("head", ell(at(285, 140, 0.030), (21 * Q, 24 * Q, 23 * Q), sub=5), "head"); LIM("snout", [(285, 150, 0.050), (285, 164, 0.070)], [15, 8], "head"); J("horn", T([(285, 126, 0.030), (285, 106, 0.026), (284, 82, 0.020)], [17, 9, 0.9], 6), "head", WHITE, "shell")
    for s in (1, -1): x = lambda v: 285 + v * s; J(f"hornb{s}", T([(x(12), 134, 0.020), (x(28), 124, 0.010), (x(46), 106, 0.0), (x(64), 95, -0.010)], [8, 8, 7, 0.9], 12), "head", WHITE, "shell"); flat(f"hornw{s}", [(x(24), 126, 0.008), (x(36), 130, 0.004), (x(40), 148, 0.0)], [9, 8, 0.9], "head", WHITE, 0.3, "shell"); [J(f"whisk{s}{i}", T([(x(14), 146 + 5 * i, 0.030), (x(a), c_, 0.026)], [4.5, 0.9], 8), "head", WHITE, "shell") for i, (a, c_) in enumerate(((46, 152), (40, 172)))]; J(f"brow{s}", hull([np.array(at(x(a), y, z)) for a, y, z in ((2, 146, 0.082), (6, 158, 0.082), (20, 138, 0.062), (16, 126, 0.060), (8, 134, 0.074), (3, 164, 0.086), (10, 142, 0.050))], merge=2), "head", GOLD, "metal")
    # four torn wings
    def wing(n, P, z0, bow, bone):
        zz = lambda x: z0 + bow * ((x - 285) / 270.0) ** 2; V, F = slab([(x * kx, (-y) * Q) for x, y in P], np.array(at(0, 0, 0.0)), B.E, UP, 0.008); V = np.array(V); V = V + np.outer(zz(X(V)[:, 0]), N); b.add(n, outward((V, F)), WHITE, bone, fuse=False, surface="cloth"); return zz
    up_ = [[(262, 190), (232, 188), (196, 160), (150, 126), (92, 108)], [(150, 130), (128, 144), (150, 158)], [(196, 162), (168, 190), (226, 196)]]
    feather = [[(248, 190), (206, 172), (152, 132), (104, 112), (32, 120), (92, 130), (134, 150), (196, 188)], [(222, 186), (150, 142), (96, 134), (34, 154), (100, 154), (150, 172)], [(226, 190), (160, 158), (104, 152), (48, 176), (110, 172), (150, 184), (140, 200), (172, 194), (206, 204), (248, 194)]]; low = [(238, 264), (206, 244), (160, 224), (104, 206), (90, 190), (54, 222), (30, 262), (18, 316), (56, 286), (94, 272), (128, 264), (134, 274), (152, 262), (176, 262), (182, 272), (204, 262)]
    for s, f_, bn in ((1, lambda P: P, "wingL"), (-1, mx, "wingR")):
        for i, P in enumerate(feather): zz = wing(f"fea{s}{i}", f_(P), -0.040 - 0.008 * i, 0.060, bn)
        zz = wing(f"low{s}", f_(low), -0.036, 0.050, bn)
        for n, L in (("a", [(232, 186), (196, 162), (152, 130), (140, 114)]), ("c", [(212, 250), (160, 228), (112, 214), (106, 200), (126, 208)])): L = f_(L); [cut(f"gold{s}{n}{i}", [(p[0] + a, p[1] + c_, zz(p[0]) + e + 0.012) for p in (L[i], L[i + 1]) for a, c_, e in ((0, -7, 0), (0, 7, 0), (0, 0, 0.012), (0, 0, -0.016))], bn, merge=3, **GT) for i in range(len(L) - 1)]
        for i, (u_, v) in enumerate(((132, 126), (138, 96), (158, 112))): u_, v = f_([(u_, v)])[0]; h = f_([(142, 116)])[0]; spike(f"tal{s}{i}", h, (u_, v), 5, zz(h[0]) + 0.012, bn, **GT)
    # the feet: great prisms and their talons
    prism("footL", [(202, 332), (222, 352), (240, 334), (258, 338), (256, 418), (230, 430), (206, 408)], 0.080, 0.040, "legL", **GT); prism("footR", [(334, 322), (354, 336), (376, 316), (394, 310), (380, 388), (356, 402), (330, 384)], 0.050, 0.036, "legR", **GT)
    for i, (L, bn, d) in enumerate((([(214, 404), (194, 428), (182, 456)], "legL", 0.074), ([(230, 416), (210, 446), (212, 474)], "legL", 0.110), ([(246, 408), (236, 438), (242, 454)], "legL", 0.080), ([(340, 384), (334, 412), (340, 440)], "legR", 0.050), ([(360, 392), (366, 424), (374, 458)], "legR", 0.080), ([(376, 376), (398, 404), (412, 446)], "legR", 0.050))): p, q, w = L; cut(f"talA{i}", [(p[0] - 13, p[1], d), (p[0] + 13, p[1], d), (p[0], p[1], d + 0.022), (p[0], p[1], d - 0.022), (q[0] - 9, q[1], d + 0.010), (q[0] + 9, q[1], d + 0.010), (q[0], q[1], d + 0.028), (q[0], q[1], d - 0.006)], bn, merge=3, **GT); spike(f"talB{i}", q, w, 9, d + 0.010, bn, d + 0.020, **GT)
    b.build(voxel=0.0060, smooth=4, band=0.003, wband=0.034)
    EYE = [(-1.0, -0.6), (-0.4, 0.05), (0.3, 0.55), (1.0, 0.9), (0.9, 0.0), (0.4, -0.6), (-0.4, -0.8)]; HUES = [srgb(h) for h in ("#46B8E0", "#4A62D4", "#E8483C", "#F0A030")]
    def look(u_, v): i = np.clip(np.floor((u_ + 1.0) * 2.0), 0, 3).astype(int); return np.array(HUES)[i]
    L_.eyes(b, k, B, [(at(285 + 11 * s, 146, 0.036), N * 0.92 + E * 0.38 * s) for s in (-1, 1)], (0.0145, 0.0105), EYE, look, GOLD, rimwide=1.20, cut=(0.12, 0.35), shut=1.0, lw=0.28); k.export(out)


if __name__ == "__main__":
    necrozmaultra(*args())
