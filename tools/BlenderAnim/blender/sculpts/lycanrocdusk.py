# Lycanroc's Dusk Form sculpted again from nothing, from its two pictures: a low, ready crouch on long white-socked
# legs, an orange coat, a mane of great white locks that curl forward, dark rocks at the collar and a sweeping white tail
# with a grey tip; the head turned to whoever looks, green eyes under a slanted brow.
#   blender --background --factory-startup --python sculpts/lycanrocdusk.py -- <the export's Lycanroc-Dusk.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
MAIN, MAINLT, MAINDK, WHITE, WHITEDK, ROCK, ROCKLT, ROCKDK, PINK, GREEN, INK = "#E8782E", "#F49A52", "#A84E1A", "#F6F4F2", "#C6C0BE", "#5C534A", "#7C7268", "#3A342E", "#F0A5B6", "#3CB050", "#1B1A1C"
B = L_.Short(275, 543, 0.0021, 0.60); Q = B.q; at = lambda x, y, d: B.at(560 - x, y, d); E = -unit(*B.E); N = B.N; UP = np.array([0, 0, 1.0]); lit = sibling("regirock").lit


def lycanrocdusk(src, out):
    k = Kit(src, coat="fur"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=MAIN: b.add(n, s, c, bone); T = lambda L, R, sg=28: tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=9); J = lambda n, s, bone, c, m="skin": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    X = lambda P: B.back(P)[0] * np.array([-1.0, 1.0]) + np.array([560.0, 0.0]); P2 = lambda O, soft=1.2: (lambda P: smoothstep(soft, -soft, U.apart(X(P), O)))
    def plate(n, O, z, bone, col, th=0.012, m="metal", lean=None):
        """A plate in the picture's plane, thick in its middle; z a depth, or a rule of X and Y."""
        O = np.array(O, float); c = O.mean(0); d = z if callable(z) else (lambda x, y: z); R = []
        for f, e in ((1.0, 0.0022), (0.55, th)):
            for x, y in c + (O - c) * f: R += [np.array(at(x, y, d(x, y))) + N * e, np.array(at(x, y, d(x, y))) - N * e]
        J(n, hull(R, merge=4), bone, col, m)
    def tuft(n, x, y, u, v, d, r, bone, col, e=0.0): J(n, T([(x, y, d), ((x + u) / 2 + 2, (y + v) / 2, d + 0.010 + e / 2), (u, v, d + e)], [r, r * 0.72, 0.9], 13), bone, col, "fur")
    def flat(n, L, R, bone, col, f=0.35, m="metal", sg=18):
        P = [at(*p) for p in L]; S = np.array(C.spline(P, per=14)); V, F = tube(P, [r * Q for r in R], seg=sg, per=9); V = np.array(V); i = np.argmin(((V[:, None] - S[None]) ** 2).sum(2), 1); o = (V - S[i]) @ N; J(n, (V - np.outer(o * (1 - f), N), F), bone, col, m)
    A("body", T([(256, 388, 0.0), (300, 402, 0.0), (350, 404, 0.0)], [46, 36, 46], 38)); A("neck", T([(350, 398, 0.0), (376, 402, 0.04)], [44, 38], 30), "head")
    HC = np.array(at(384, 412, 0.075)); F_ = unit(*(N * 0.90 - E * 0.36 - UP * 0.42)); S_ = unit(*np.cross(UP, F_)); U_ = np.cross(F_, S_); H = lambda s, f, u: HC + (S_ * s + F_ * f + U_ * u) * Q
    def horn(n, L, col, m="fur", f=1.0, bone="head"): V, F = tube([H(*p[:3]) for p in L], [p[3] * Q for p in L], seg=18, per=8); J(n, (V, F), bone, col, m)
    A("skull", ell(HC, (39 * Q, 37 * Q, 35 * Q), sub=5), "head"); A("snout", tube([H(0, 22, -9), H(0, 46, -13), H(0, 60, -14)], [25 * Q, 17 * Q, 12 * Q], seg=26, per=8), "head", WHITE); A("chin", tube([H(0, 24, -20), H(0, 46, -22)], [17 * Q, 9 * Q], seg=20, per=6), "head", WHITE); J("nose", ell(H(0, 69, -10), (8 * Q, 7 * Q, 7 * Q), sub=3), "head", INK, "shell")
    for s in (1, -1):
        horn(f"ear{s}", [(24 * s, -4, 24, 15), (31 * s, -8, 48, 13), (34 * s, -12, 76, 0.8)], MAIN); horn(f"earin{s}", [(25 * s, 7, 28, 7), (31 * s, 3, 48, 7), (33 * s, -5, 64, 0.8)], PINK)
        for i, (a, c) in enumerate((((30, 4, 4, 17), (62, -4, 14, 0.8)), ((30, 2, -10, 17), (58, -2, -14, 0.8)), ((24, 6, -20, 15), (42, 6, -40, 0.8)))): horn(f"cheek{s}{i}", [(a[0] * s, a[1], a[2], a[3]), ((a[0] + c[0]) / 2 * s, (a[1] + c[1]) / 2, (a[2] + c[2]) / 2 + 2, a[3] * 0.72), (c[0] * s, c[1], c[2], 0.8)], MAIN if i < 2 else WHITE)
    horn("fringe", [(0, 14, 30, 10), (0, 10, 46, 9), (4, 2, 62, 0.8)], MAIN)
    # legs, white below, with claws of rock
    for t, L, R, bn, f in (("L", [(330, 420, 0.075), (312, 466, 0.090), (320, 512, 0.090)], [36, 21, 13.5], "legL", (346, 531)), ("R", [(388, 424, -0.050), (432, 470, -0.060), (474, 500, -0.060)], [34, 19, 13], "legR", (506, 510)), ("hL", [(240, 394, 0.060), (204, 432, 0.080), (166, 468, 0.080), (166, 492, 0.080)], [42, 24, 13, 12], "hindL", (190, 510)), ("hR", [(268, 408, -0.060), (290, 446, -0.075), (320, 474, -0.075)], [34, 20, 12.5], "hindR", (350, 486))):
        A("limb" + t, T(L, R, 26), bn); x, y, d = L[-1]; A("paw" + t, T([(x, y, d), ((x + f[0]) / 2, (y + f[1]) / 2 + 2, d), (*f, d)], [R[-1], 14, 13], 22), bn, WHITE)
        for i in (-1, 0, 1): A(f"toe{t}{i}", ell(at(f[0] + 4 - 3 * abs(i), f[1] + 2, d + 0.021 * i), (11 * Q, 11 * Q, 9 * Q), sub=3), bn, WHITE); J(f"claw{t}{i}", T([(f[0] + 6 - 3 * abs(i), f[1], d + 0.021 * i), (f[0] + 18 - 3 * abs(i), f[1] + 3, d + 0.022 * i), (f[0] + 30 - 4 * abs(i), f[1] + 11, d + 0.022 * i)], [7.5, 7, 0.8], 12), bn, ROCK, "shell")
    # the mane: great locks curling up and forward, short ones round the breast
    lk = lambda n, L, R, c=WHITE: J(n, T(L, R, 24), "body", c, "fur")
    lk("lockA", [(330, 396, 0.050), (306, 350, 0.060), (292, 324, 0.056), (296, 290, 0.046)], [30, 30, 20, 0.9]); lk("lockB", [(376, 384, 0.010), (396, 336, 0.016), (374, 292, 0.018), (328, 262, 0.018)], [34, 42, 34, 0.9]); lk("lockC", [(400, 392, -0.016), (430, 350, -0.024), (438, 316, -0.024), (424, 284, -0.020)], [30, 30, 18, 0.9]); lk("lockD", [(376, 370, 0.040), (348, 332, 0.060), (308, 314, 0.060)], [26, 24, 0.9]); lk("lockE", [(340, 386, -0.050), (320, 340, -0.066), (330, 296, -0.060)], [32, 30, 0.9]); lk("lockF", [(384, 380, -0.056), (400, 330, -0.066), (384, 286, -0.060)], [32, 32, 0.9])
    for i, (x, y, u, v, d, r) in enumerate(((330, 396, 262, 370, 0.080, 24), (328, 408, 284, 416, 0.090, 20), (336, 424, 286, 440, 0.082, 18), (330, 396, 266, 372, -0.080, 24), (336, 418, 286, 430, -0.086, 20), (372, 436, 366, 482, 0.030, 24), (392, 440, 410, 476, 0.0, 22), (352, 440, 338, 474, 0.040, 20))): tuft(f"ruff{i}", x, y, u, v, d, r, "body", WHITE if i % 3 else WHITEDK)
    # rocks at the collar
    def rock_(n, P, seed): V, F = hull([at(*p) for p in P], merge=4); b.add(n, (V, F), None, "body", tint=lit(V, F, (ROCKDK, ROCK, ROCKLT), seed), fuse=False, surface="shell")
    rock_("rockA", [(296, 384, 0.070), (312, 358, 0.080), (340, 348, 0.092), (374, 334, 0.080), (364, 358, 0.100), (326, 378, 0.094), (340, 366, 0.056), (372, 348, 0.060)], 1); rock_("rockB", [(418, 392, 0.030), (430, 374, 0.050), (482, 352, 0.020), (454, 398, 0.036), (428, 408, 0.044), (436, 386, 0.004)], 2); rock_("rockC", [(410, 446, 0.060), (440, 436, 0.040), (474, 470, 0.030), (430, 464, 0.056), (424, 452, 0.020)], 3); rock_("rockD", [(346, 446, 0.100), (324, 440, 0.110), (302, 448, 0.090), (330, 458, 0.110), (340, 452, 0.070)], 4); rock_("rockE", [(300, 386, -0.110), (320, 362, -0.120), (372, 342, -0.110), (352, 374, -0.130), (330, 380, -0.090)], 5)
    # the tail
    J("tail", T([(246, 372, 0.0), (222, 334, 0.0), (180, 318, 0.0), (140, 356, 0.0), (104, 394, 0.0), (66, 392, 0.0), (42, 356, 0.0)], [17, 32, 40, 44, 34, 18, 0.9], 34), "tail", WHITE, "fur"); J("tailb", T([(206, 316, 0.0), (188, 288, 0.0), (194, 260, 0.0)], [28, 17, 0.9], 24), "tail", WHITE, "fur"); J("tailc", T([(176, 312, 0.0), (136, 300, 0.0), (98, 296, 0.0)], [28, 17, 0.9], 24), "tail", WHITE, "fur"); J("tailtip", T([(112, 402, 0.0), (84, 404, 0.0), (58, 388, 0.0), (41, 354, 0.0)], [31, 25, 15, 0.9], 26), "tail", WHITEDK, "fur"); J("taild", T([(140, 372, 0.012), (134, 408, 0.012), (106, 424, 0.012)], [30, 20, 0.9], 24), "tail", WHITEDK, "fur")
    saw = lambda P, w=12: w * np.abs(((X(P)[:, 0] / 18) % 1) * 2 - 1); [b.paint(lambda P, y=y, s=s: smoothstep(-1.4, 1.4, X(P)[:, 1] - y - s * (X(P)[:, 0] - 300) - saw(P)), WHITE, on=["limb" + t]) for t, y, s in (("L", 462, 0.0), ("R", 440, 0.32), ("hL", 418, -0.25), ("hR", 448, 0.2))]
    b.paint(lambda P: 0.5 * smoothstep(406, 440, X(P)[:, 1]) * (X(P)[:, 1] < 450), MAINDK, on=["body"]); h3 = lambda P: [((P - HC) @ v) / Q for v in (S_, F_, U_)]
    def mask(P):
        s, f, u = h3(P); s = np.abs(s); return smoothstep(1.4, -1.4, U.apart(np.stack([s, u], 1), [(0, 2), (6, 0), (10, 22), (30, 20), (36, 2), (30, -14), (20, -30), (0, -40)])) * (f > 6)
    b.paint(mask, WHITE, on=["skull", "snout"]); b.paint(lambda P: smoothstep(1.3, -1.3, np.abs(h3(P)[0]) - np.interp(h3(P)[1], [30, 58], [9, 4])) * (h3(P)[1] > 14) * (h3(P)[2] > -4), MAIN, on=["skull", "snout"])
    b.build(voxel=0.0066, smooth=4, band=0.003, wband=0.034)
    EYE = [(-1.0, -0.55), (-0.5, 0.05), (0.2, 0.6), (0.95, 0.95), (1.0, 0.2), (0.55, -0.65), (-0.2, -0.9)]
    def look(u, v):
        c = np.tile(srgb("#FBFBF6"), (len(u), 1)); q = np.hypot((u - 0.08) / 0.62, (v + 0.02) / 0.80); c[q < 1] = srgb(GREEN); c[q < 0.46] = srgb(INK); return c
    L_.eyes(b, k, B, [(H(19 * s, 20, 3), unit(*(F_ * 0.92 + S_ * 0.38 * s + U_ * 0.1))) for s in sorted((1, -1), key=lambda s: S_ @ E * s)], (0.029, 0.026), EYE, look, MAIN, rimwide=1.14, cut=(0.12, 0.4), shut=1.0, lw=0.22); k.export(out)


if __name__ == "__main__":
    lycanrocdusk(*args())
