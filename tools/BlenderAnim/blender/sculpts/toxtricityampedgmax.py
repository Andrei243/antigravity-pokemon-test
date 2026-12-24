# Gigantamax Toxtricity sculpted again from nothing, from its two pictures: a violet lizard stretched along the ground on
# four great hands, stars for eyes, a mane like a skyline of yellow and blue flame and a pink pylon growing out of its back.
#   blender --background --factory-startup --python sculpts/toxtricityampedgmax.py -- <the export's Toxtricity-Amped-Gmax.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, slab, ring_band, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
MAIN, PURPLELT, PURPLEDK, PINK, PINKLT, PINKDK, GOLD, ORANGE, SKY, SKYLT, STARC, TONGUE, CLOUD, INK = "#4A2468", "#6E3E92", "#2C1540", "#E47AB4", "#F8B8D8", "#A8487E", "#FCE04A", "#F6A83A", "#7CD4F0", "#D2F2FC", "#FAEE48", "#B49AC8", "#E22A5C", "#17131A"
B = L_.Short(290, 548, 0.0017, 0.84); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def toxtricityampedgmax(src, out):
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
    LIM("trunk", [(120, 338, 0.0), (200, 336, 0.0), (300, 336, 0.0), (390, 322, 0.0), (430, 316, 0.0)], [56, 60, 62, 64, 56], "body"); A("head", ell(at(96, 332, 0.010), (62 * Q, 62 * Q, 44 * Q), sub=5), "head"); LIM("snout", [(70, 338, 0.020), (44, 348, 0.030)], [38, 22], "head"); LIM("jawp", [(110, 366, 0.010), (70, 366, 0.020), (52, 366, 0.024)], [36, 25, 15], "head", PINK); J("tongue", T([(60, 366, 0.040), (44, 380, 0.050), (34, 402, 0.052), (34, 414, 0.050)], [17, 18, 14, 4], 16), "head", TONGUE)
    b.paint(lambda P: smoothstep(-1.8, 1.8, X(P)[:, 1] - np.interp(X(P)[:, 0], [40, 90, 160, 240, 320, 400], [364, 362, 372, 366, 378, 372])), PINK, on=["trunk", "head", "snout"]); b.paint(lambda P: 0.75 * smoothstep(322, 300, X(P)[:, 1]), PURPLEDK, on=["trunk", "head", "snout"])
    # horns and spikes of the back
    J("hornN", T([(116, 312, 0.070), (150, 288, 0.074), (180, 262, 0.070), (212, 238, 0.062)], [30, 30, 22, 0.9], 10), "head", PURPLEDK, "shell"); J("hornF", T([(116, 306, -0.060), (150, 280, -0.064), (196, 246, -0.056)], [26, 24, 0.9], 10), "head", PURPLEDK, "shell"); J("cheek", T([(128, 330, 0.092), (170, 326, 0.104), (216, 326, 0.094)], [14, 21, 0.9], 12), "head", PURPLELT, "shell"); fan = lambda n, P, z, c, bone="head", th=0.014: sheet(n, P, th, c, bone, z)
    # the mane: sheets of flame, one before another
    fan("fl0", [(50, 318), (50, 262), (64, 288), (106, 182), (118, 262), (140, 228), (146, 264), (178, 194), (178, 262), (204, 282), (196, 330), (60, 330)], 0.0, ORANGE); fan("fl0b", [(56, 318), (58, 290), (70, 302), (104, 232), (120, 284), (138, 262), (148, 288), (172, 240), (174, 300), (180, 326), (66, 328)], 0.0, GOLD, th=0.022); fan("fl1", [(206, 300), (212, 226), (222, 256), (264, 182), (268, 236), (304, 196), (300, 244), (330, 214), (324, 300)], -0.012, ORANGE, "body"); fan("fl2", [(200, 310), (208, 262), (226, 278), (250, 226), (262, 262), (292, 222), (300, 252), (330, 214), (330, 246), (356, 206), (352, 262), (330, 320)], 0.026, SKY, "body"); fan("fl2b", [(210, 310), (218, 286), (232, 294), (252, 254), (266, 284), (292, 250), (304, 276), (328, 246), (338, 262), (326, 316)], 0.026, SKYLT, "body", 0.022); fan("fl3", [(120, 300), (150, 246), (170, 270), (200, 210), (214, 270), (240, 240), (240, 310)], -0.040, SKYLT)
    # the pylon
    J("pylon", T([(404, 320, -0.020), (400, 270, -0.020), (396, 200, -0.020), (394, 120, -0.020), (393, 54, -0.020)], [48, 38, 24, 13, 1], 10), "body", PINK, "shell")
    for i, (y, a, z) in enumerate(((104, 72, 0.0), (138, 64, 0.0))): [J(f"arm{i}{s}", T([(394, y, -0.020), (394 + a * 0.45 * s, y + 9, -0.020), (394 + a * s, y - (6 if s > 0 else -14), -0.020)], [13, 10, 0.9], 6), "body", PINK, "shell") for s in (1, -1)]; J(f"col{i}", ring_band(at(394, y + 2, -0.020), UP, 17 * Q, 0.012, thick=0.008), "body", PINKDK, "shell")
    def coil(n, p, q, r, m): p, q = np.array(at(*p)), np.array(at(*q)); d = unit(*(q - p)); l = np.linalg.norm(q - p); J(n, tube([p, p + d * l * 0.7, q], [r * 0.45 * Q, r * 0.36 * Q, 0.9 * Q], seg=14, per=5), "body", PINK, "shell"); [J(f"{n}d{i}", lathe(p + d * l * (0.22 + 0.16 * i), d, [(0, -4 * Q), (r * (1 - 0.12 * i) * Q, -3 * Q), (r * 1.02 * (1 - 0.12 * i) * Q, 1 * Q), (0, 6 * Q)], seg=28), "body", PINKLT if i % 2 else PINK, "shell") for i in range(m)]
    coil("coilA", (424, 270, 0.0), (480, 194, 0.010), 33, 4); coil("coilB", (366, 260, -0.060), (322, 192, -0.080), 26, 4)
    for i, (x, y, z, u_, v, r) in enumerate(((318, 304, 0.080, 322, 276, 20), (358, 294, 0.088, 362, 262, 20), (440, 300, 0.050, 466, 294, 17), (424, 296, 0.060, 416, 262, 15))): J(f"stud{i}", T([(x, y, z), (u_, v, z - 0.006)], [r, 0.9], 6), "body", PINKLT, "shell")
    # great hands: arm, wrist of spikes, long flat fingers with pink beneath
    def hand(n, bone, L, R, fingers, z, y0): 
        LIM(n, L, R, bone, PURPLEDK if n in ("farA", "farB") else MAIN)
        for i, (p, q, r) in enumerate(fingers): F_ = [(p[0], p[1], z), ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2 + 2, z + 0.010), (q[0], q[1], z + 0.012)]; sibling("hydreigon").B = B; P = [np.array(at(*f)) for f in F_]; [J(f"{n}g{i}{e}", (lambda V, F: ((np.array(V) - np.array([0, 0, P[0][2]])) * np.array([1, 1, s_]) + np.array([0, 0, P[0][2] + dz * Q]), F))(*tube([p_ * np.array([1, 1, 0]) + np.array([0, 0, P[0][2] + (p_[2] - P[0][2]) / s_]) for p_ in P], [r * 0.9 * Q, r * Q, r * 0.62 * Q], seg=22, per=7)), bone, c, "skin") for e, c, s_, dz in ((0, PURPLEDK, 0.42, 3), (1, PINK, 0.36, -4))]
    hand("near", "legR", [(420, 330, 0.080), (414, 382, 0.120), (400, 436, 0.140), (392, 476, 0.146)], [52, 48, 50, 56], (((370, 480), (164, 500), 27), ((390, 500), (292, 530), 31), ((420, 490), (524, 526), 29)), 0.160, 540); hand("farA", "legL", [(150, 376, -0.080), (110, 412, -0.110), (84, 436, -0.120)], [28, 21, 21], (((84, 442), (24, 458), 13), ((90, 446), (56, 464), 12)), -0.110, 460); hand("hind", "hindR", [(454, 316, -0.040), (494, 344, -0.070), (506, 392, -0.080), (504, 424, -0.080)], [44, 36, 28, 25], (((500, 432), (536, 440), 15), ((496, 432), (470, 440), 13)), -0.070, 440); hand("farB", "hindL", [(330, 372, -0.090), (296, 400, -0.110), (290, 424, -0.110)], [26, 19, 17], (((292, 430), (268, 438), 12),), -0.110, 440)
    for i, (x, y, z, u_, v, r) in enumerate(((342, 460, 0.210, 312, 422, 25), (392, 462, 0.236, 392, 402, 32), (442, 464, 0.206, 480, 434, 26), (90, 428, -0.080, 84, 402, 11), (102, 440, -0.090, 116, 424, 10))): J(f"cuff{i}", T([(x, y, z), ((x + u_) / 2, (y + v) / 2, z + 0.004), (u_, v, z - 0.004)], [r, r * 0.66, 0.9], 6), "legR" if i < 3 else "legL", PINKLT, "shell")
    [J(f"scale{i}", ell(at(x, y, 0.050), (24 * Q, 26 * Q, 15 * Q), sub=4), "body", c, "shell") for i, (x, y, c) in enumerate(((236, 388, SKYLT), (290, 388, SKY), (330, 384, GOLD)))]
    puffs("cla", [(370, 56, -0.020), (342, 62, -0.016), (328, 78, -0.012), (334, 92, -0.012)][::-1], r0=11); puffs("clb", [(424, 60, -0.020), (446, 66, -0.020), (462, 80, -0.020), (458, 92, -0.020)], r0=13)
    b.build(voxel=0.0076, smooth=4, band=0.003, wband=0.038)
    EYE = [(-1.0, -0.4), (-0.5, 0.45), (0.3, 0.75), (1.0, 0.5), (0.7, -0.4), (-0.2, -0.7)]
    def look(u_, v):
        c = np.tile(srgb(SKYLT), (len(u_), 1)); t = np.arctan2(v, u_ * 0.8); r = np.hypot(u_, v); s_ = 0.24 + 0.62 * np.abs(((t / (2 * math.pi) * 6) % 1) - 0.5) ** 1.6 * 3.0; c[r < s_] = srgb(STARC); return c
    L_.eyes(b, k, B, [(at(104, 326, 0.010), N * s * 0.94 - E * 0.22 + UP * 0.22) for s in (1, -1)], (0.056, 0.036), EYE, look, PURPLELT, rimwide=1.10, cut=(0.12, 0.35), shut=1.0, lw=0.22); k.export(out)


if __name__ == "__main__":
    toxtricityampedgmax(*args())
