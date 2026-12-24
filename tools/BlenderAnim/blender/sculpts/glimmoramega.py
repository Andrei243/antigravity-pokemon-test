# Mega Glimmora sculpted again from nothing, from its two pictures: a great needle of grey ore standing out of a teal flower
# with a skirt of violet petals, and six huge petals of blue crystal afloat about it.
#   blender --background --factory-startup --python sculpts/glimmoramega.py -- <the export's Glimmora-Mega.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, slab, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
MAIN, BLUELT, BLUEDK, TEAL, TEALLT, VIOLET, VIOLETLT, LILAC, STEEL, STEELLT, RED, INK = "#1B3EB4", "#3A62DC", "#122A80", "#36C2AE", "#7CE6D6", "#6660BC", "#8C86DC", "#A49AD0", "#6E8AAE", "#B4C6DC", "#F2423E", "#17131A"
B = L_.Short(290, 545, 0.0017, 0.80); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def glimmoramega(src, out):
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
    c0 = (212, 262, 0.030); LIM("needle", [(214, 263, 0.084), (150, 249, 0.100), (84, 233, 0.114), (12, 215, 0.130)], [18, 15.5, 10, 1.2], "head", STEEL); J("ridge", T([(208, 247, 0.090), (150, 236, 0.104), (84, 224, 0.117), (30, 217, 0.124)], [3, 4, 3, 0.9], 8), "head", STEELLT, "metal")
    A("heart", ell(at(222, 264, 0.020), (30 * Q, 30 * Q, 28 * Q), sub=5), "body", VIOLET); A("bulb", ell(at(322, 286, -0.040), (46 * Q, 31 * Q, 33 * Q), rot=(0, 6, 0), sub=5), "body", LILAC); LIM("bulbt", [(362, 288, -0.040), (384, 290, -0.040)], [13, 9], "body", LILAC)
    for i, (u_, v, r, d) in enumerate(((162, 230, 14, 0.050), (212, 208, 14, 0.050), (262, 226, 15, 0.046), (260, 280, 15, 0.048), (222, 318, 14, 0.052), (168, 304, 14, 0.054))): J(f"teal{i}", T([(212, 262, 0.052), ((212 + u_) / 2, (262 + v) / 2, d + 0.010), (u_, v, d - 0.004)], [8, r, 0.9], 18), "head", TEAL, "leaf")
    for i, (u_, v, r, d, z) in enumerate(((302, 168, 23, 0.0, -0.016), (346, 200, 25, -0.030, -0.050), (206, 178, 18, 0.010, 0.0), (180, 214, 15, 0.024, 0.020), (374, 236, 26, 0.010, 0.004), (344, 326, 24, 0.024, 0.026), (308, 358, 24, 0.020, 0.020), (270, 398, 22, 0.016, 0.014), (210, 376, 20, 0.026, 0.030), (178, 326, 16, 0.030, 0.034), (262, 170, 19, -0.040, -0.070), (330, 270, 24, -0.070, -0.100), (296, 340, 22, -0.066, -0.096), (220, 350, 18, -0.040, -0.066))): x, y = 218 + (u_ - 218) * 0.52, 263 + (v - 263) * 0.52; J(f"skirt{i}", T([(222, 264, 0.012), (x + 6, y - 4, d + 0.012), (u_, v, z)], [12, r, 0.9], 22), "body", VIOLET if i % 2 else VIOLETLT, "shell")
    # six afloat
    def petal(n, L, R, bone, tip):
        P = [at(*p) for p in L]; S_ = np.array(C.spline(P, per=10)); u0 = np.linspace(0, 1, len(S_)); R_ = np.interp(u0, np.linspace(0, 1, len(R)), [max(R[0], R[1] * 0.9)] + list(R[1:])); R_ = np.convolve(np.pad(R_, 6, mode='edge'), np.ones(13) / 13, 'valid') if R[1] > 25 else R_; g0 = 0.24 if R[1] > 25 else 0.05; R_ = R_ * np.sqrt(np.clip(1 - np.clip(1 - u0 / g0, 0, 1) ** 2, 0.0004, 1)); R_[-1] = R[-1]; V, F = tube([tuple(p) for p in S_], [r * Q for r in R_], seg=34, per=1); V = np.array(V); i = np.argmin(((V[:, None] - S_[None]) ** 2).sum(2), 1); V = S_[i] + (V - S_[i]) * 1.0; V = V - np.outer(((V - S_[i]) @ N) * 0.34, N); t = smoothstep(tip, 1.0, i / len(S_))[:, None]; q_ = smoothstep(0.0, 0.5, i / len(S_))[:, None]; K = (srgb(BLUEDK) * (1 - q_) + srgb(MAIN) * q_) * (1 - t) + srgb(TEAL) * t; b.add(n, outward((V, F)), None, bone, tint=K, fuse=False, surface="shell"); m = len(S_)
        for j, o in enumerate((-0.42, 0.10, 0.56)):
            I = range(int(m * 0.34), int(m * 0.80), 3); w = np.interp(np.arange(m), np.linspace(0, m - 1, len(R)), R) * Q; tn = np.gradient(S_, axis=0); tn /= np.linalg.norm(tn, axis=1)[:, None]; [J(f"{n}v{j}{e}", tube([S_[a] + np.cross(N, tn[a]) * o * w[a] + N * e * (0.66 * w[a] * math.sqrt(max(0.05, 1 - o * o)) + 0.0006) for a in I], [0.0022] * len(I), seg=6, per=1), bone, TEAL) for e in (1, -1)]
    petal("p0", [(178, 84, -0.030), (190, 62, -0.030), (232, 50, -0.030), (280, 62, -0.030), (318, 84, -0.030), (338, 98, -0.030)], [14, 30, 37, 32, 17, 6], "petal0", 0.80); petal("p1", [(322, 116, -0.090), (352, 116, -0.090), (402, 124, -0.090), (456, 134, -0.090), (500, 154, -0.090), (522, 200, -0.090)], [6, 42, 56, 49, 24, 1], "petal1", 0.86); petal("p2", [(56, 196, 0.040), (72, 180, 0.040), (106, 178, 0.040), (144, 192, 0.040), (172, 200, 0.040), (194, 206, 0.040)], [20, 36, 40, 27, 17, 13], "petal2", 0.72); petal("p3", [(318, 370, 0.070), (346, 368, 0.070), (402, 384, 0.070), (456, 400, 0.070), (506, 404, 0.070), (546, 402, 0.070)], [10, 52, 68, 56, 28, 1], "petal3", 0.84); petal("p4", [(48, 336, 0.060), (62, 346, 0.060), (90, 366, 0.060), (128, 382, 0.060), (164, 388, 0.060), (190, 390, 0.060)], [18, 36, 41, 31, 19, 14], "petal4", 0.72); petal("p5", [(150, 446, 0.090), (170, 452, 0.090), (206, 470, 0.090), (252, 490, 0.090), (300, 500, 0.090), (346, 488, 0.090)], [16, 40, 52, 42, 22, 5], "petal5", 0.84)
    for i, (x, y, r, c_) in enumerate(((384, 236, 5, MAIN), (430, 252, 5, MAIN), (480, 258, 5, MAIN), (508, 300, 7, MAIN), (536, 294, 5, TEAL), (508, 340, 7, MAIN), (322, 460, 6, MAIN), (390, 474, 5, MAIN), (484, 480, 7, MAIN), (536, 506, 6, MAIN))): z = -0.02 + 0.012 * (i % 4); H_(f"chip{i}", [(x - r, y, z), (x + r, y + 1, z), (x, y - r * 1.5, z), (x + 1, y + r * 1.4, z), (x, y, z + r * Q), (x, y, z - r * Q)], "body", c_, 1)
    b.build(voxel=0.0062, smooth=4, band=0.003, wband=0.030)
    EYE = [(math.cos(t), 0.9 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 21)[:-1]]
    def look(u_, v): return np.tile(srgb(RED), (len(u_), 1))
    L_.eyes(b, k, B, [(at(186, 257, 0.090), N * 0.96 + UP * 0.12), (at(206, 261, 0.086), N * 0.96 + UP * 0.12)], (0.0105, 0.0145), EYE, look, STEELLT, rimwide=1.24, cut=(0.12, 0.35), shut=1.0, lw=0.30); k.export(out)


if __name__ == "__main__":
    glimmoramega(*args())
