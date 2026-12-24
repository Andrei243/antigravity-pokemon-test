# Gigantamax Drednaw sculpted again from nothing, from its two pictures: a turtle reared up on two legs like a wrestler, a
# great blue jaw under a visor of orange shell, a ribbed tan belly, gold spurs at elbow and knee and a red hill of a back.
#   blender --background --factory-startup --python sculpts/drednawgmax.py -- <the export's Drednaw-Gmax.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, slab, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
MAIN, TEALLT, TEALDK, JAW, JAWDK, TAN, TANLT, ORANGE, ORANGEDK, REDS, REDSDK, GOLD, WHITE, PINK, CLOUD, INK = "#3FA3AC", "#6CC4C8", "#28707C", "#3C5E86", "#263E60", "#D8A868", "#F0CE94", "#DE7E24", "#9A4E18", "#8E2A26", "#5C1A1C", "#C08A24", "#FAFAF6", "#F25A9A", "#E22A5C", "#17131A"
B = L_.Short(290, 550, 0.0017, 0.86); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def drednawgmax(src, out):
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
    A("belly", ell(at(212, 336, 0.020), (132 * Q, 124 * Q, 138 * Q), sub=5), "body", TAN); A("rump", ell(at(330, 330, -0.030), (128 * Q, 124 * Q, 150 * Q), sub=5), "body")
    # the shell: a hill of red plates in an orange rim
    A("dome", ell(at(352, 224, -0.036), (128 * Q, 156 * Q, 184 * Q), rot=(0, 34, 0), sub=5), "body", REDS); stone = sibling("calyrex").stone
    for i, (x, y, z, r) in enumerate(((404, 130, 0.050, 44), (446, 196, 0.060, 46), (462, 268, 0.050, 42), (396, 116, -0.080, 46), (452, 190, -0.090, 48), (468, 270, -0.090, 42), (420, 160, -0.200, 44), (446, 240, -0.200, 42))): c0_ = np.array(at(352, 224, -0.036)); o = unit(*(np.array(at(x, y, z)) - c0_)); c = c0_ + o * (1.0 / np.linalg.norm([(o @ E) / 128, (o @ N) / 184, (o @ UP) / 150])) * Q * 0.97; a_ = unit(*np.cross(o, UP)); v = np.cross(o, a_); stone(b, f"crag{i}", [c + (a_ * math.cos(t) + v * math.sin(t)) * r * f * Q + o * h * Q for t in np.linspace(0, 2 * math.pi, 7)[:-1] + 0.3 * i for f, h in ((1.0, -20), (0.55, 16))] + [c + o * 27 * Q], "body", REDS, "#B04038", REDSDK, 3, "shell")
    RIM_ = [(150, 40), (220, 44), (290, 62), (344, 108), (384, 170), (424, 234), (452, 304), (456, 372), (430, 420)]; RZ = [0.060, 0.120, 0.160, 0.226, 0.262, 0.262, 0.232, 0.186, 0.130]
    for s in (1, -1): J(f"rim{s}", T([(x, y, -0.030 + s * z) for (x, y), z in zip(RIM_, RZ)], [20, 24, 25, 25, 25, 25, 23, 20, 5], 7), "body", ORANGE, "shell")
    # the visor over the head, its long horn
    H_("visor", [(130, 28, 0.060), (130, 28, -0.080), (200, 22, 0.150), (200, 22, -0.190), (324, 48, 0.110), (324, 48, -0.170), (296, 72, 0.170), (296, 72, -0.220), (150, 66, 0.140), (150, 66, -0.160), (120, 50, 0.0), (240, 70, 0.180), (240, 70, -0.230)], "head", ORANGE, 4); H_("hornv", [(28, 30, 0.020), (44, 48, 0.020), (150, 34, 0.080), (150, 34, -0.080), (150, 72, 0.070), (150, 72, -0.070), (36, 36, -0.010)], "head", ORANGE, 2); H_("cheekv", [(82, 96, 0.050), (116, 74, 0.090), (152, 70, 0.130), (150, 110, 0.130), (100, 120, 0.090), (120, 92, 0.020), (150, 90, 0.040)], "head", ORANGEDK, 2)
    A("jaw", ell(at(152, 184, 0.050), (104 * Q, 122 * Q, 58 * Q), sub=5), "head", JAW); A("jawb", ell(at(210, 176, 0.020), (86 * Q, 128 * Q, 62 * Q), sub=5), "head", JAW); A("brow", ell(at(196, 108, 0.040), (74 * Q, 112 * Q, 46 * Q), sub=5), "head", JAWDK)
    b.paint(lambda P: smoothstep(2.0, -2.0, np.abs(X(P)[:, 1] - 131 - 0.0009 * (X(P)[:, 0] - 170) ** 2 * 0.4) - 3.0) * (X(P)[:, 0] < 250), INK, on=["jaw", "brow", "jawb"])
    # the ribs of the belly
    for i, (x0, x1, x2) in enumerate(((126, 134, 176), (158, 166, 202), (190, 200, 232))): J(f"rib{i}", T([(x0, 300, 0.196 - 0.022 * (2 - i)), (x1, 350, 0.232 - 0.018 * (2 - i)), ((x1 + x2) / 2, 400, 0.226 - 0.012 * (2 - i)), (x2, 446, 0.170)], [13, 16, 15, 5], 6), "body", TANLT, "shell")
    # arms
    LIM("armR", [(392, 246, 0.120), (356, 250, 0.200), (300, 240, 0.250), (252, 232, 0.270)], [62, 60, 56, 50], "armR"); [J(f"knuck{i}", ell(at(220 + 17 * i, 190 - 5 * i, 0.270), (9 * Q, 10 * Q, 8 * Q), sub=3), "armR", "#F4B4C4", "shell") for i in range(3)]; LIM("armL", [(120, 290, -0.060), (76, 304, -0.050), (44, 306, -0.040)], [42, 36, 34], "armL")
    LIM("legR", [(356, 390, 0.130), (358, 440, 0.180), (356, 470, 0.186)], [92, 88, 80], "legR"); A("soleR", ell(at(356, 526, 0.186), (76 * Q, 76 * Q, 20 * Q), sub=5), "legR"); LIM("legL", [(188, 420, -0.090), (164, 462, -0.100), (156, 480, -0.100)], [70, 58, 52], "legL")
    LIM("tail", [(440, 440, -0.060), (490, 458, -0.066), (548, 464, -0.070)], [50, 31, 2], "body"); spur = lambda n, p, q, r, z, bone, z1=None: J(n, T([(*p, z), ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2, (z + (z1 or z)) / 2 + 0.004), (*q, z1 or z)], [r, r * 0.86, 0.9], 6), bone, GOLD, "shell")
    for i, a in enumerate((((248, 178), (236, 134), 13, 0.250, "armR"), ((270, 178), (268, 112), 16, 0.250, "armR"), ((292, 184), (300, 130), 13, 0.246, "armR"), ((40, 282), (44, 234), 13, -0.010, "armL"), ((62, 276), (76, 236), 11, -0.020, "armL"), ((302, 424), (268, 346), 17, 0.300, "legR"), ((336, 418), (312, 286), 21, 0.316, "legR"), ((378, 412), (396, 322), 18, 0.306, "legR"), ((118, 460), (90, 380), 20, -0.050, "legL"), ((478, 432), (482, 396), 11, -0.060, "body"), ((500, 440), (512, 412), 9, -0.064, "body"))): spur(f"spur{i}", *a)
    for bn, P, z, r in (("legR", ((312, 0.300), (354, 0.322), (400, 0.300)), 0, 15), ("legL", ((114, -0.050), (140, -0.020), (166, -0.020)), -22, 11)): [J(f"claw{bn}{i}", T([(x, 536 + z, d), (x, 510 + z, d + 0.006), (x, 474 + z * 1.6, d - 0.012)], [r, r * 0.8, 0.9], 14), bn, WHITE, "shell") for i, (x, d) in enumerate(P)]
    puffs("cla", [(118, 96, 0.120), (80, 90, 0.120), (50, 100, 0.110), (54, 122, 0.110)][::-1], "head", 13)
    cr = lambda P: X(P); b.paint(lambda P: smoothstep(1.8, -1.8, np.abs(X(P)[:, 1] - 448 + 0.0016 * (X(P)[:, 0] - 356) ** 2) - 1.6), TEALDK, on=["legR"]); b.paint(lambda P: 0.5 * smoothstep(0.0, -0.16, P @ N), TEALDK, on=["rump", "leg", "arm"])
    b.build(voxel=0.0084, smooth=4, band=0.003, wband=0.040)
    EYE = [(-1.0, 0.7), (1.0, 0.7), (0.9, -0.3), (0.2, -0.8), (-0.6, -0.4)]
    def look(u_, v): c = np.tile(srgb(PINK), (len(u_), 1)); c[np.hypot(u_ - 0.1, v - 0.1) < 0.26] = srgb("#FFE4F0"); return c
    L_.eyes(b, k, B, [(at(204, 108, 0.040), N * 0.99), (at(130, 108, 0.040), N * 0.45 - E * 0.90)], (0.030, 0.019), EYE, look, JAWDK, rimwide=1.16, cut=(0.12, 0.35), shut=1.0, lw=0.26); k.export(out)


if __name__ == "__main__":
    drednawgmax(*args())
