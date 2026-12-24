# Miraidon's four modes besides the Ultimate, sculpted again from nothing, from the drawings of the Drive and Glide
# Modes: a violet machine of a dragon laid along two great rings of lilac light, a steel mask under a black visor, two
# engines for hips and a jet behind. Afloat, the rings lie flat; gliding, its feelers open into two fans of light;
# in Low-Power Mode (no picture) it stands on its four legs with the light of its breast folded in.
#   blender --background --factory-startup --python sculpts/miraidondrivemode.py -- <the export's Miraidon-Drive-Mode.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, slab, ring_band, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
MAIN, VIOLETLT, VIOLETDK, NAVY, LILAC, LILACDK, YELLOW, GLOW, SKY, STEEL, STEELDK, BLACK, BLACKLT, INK = "#4A3C9C", "#6E60C6", "#2E2470", "#1E2050", "#9C94D4", "#7C74B8", "#F8EC98", "#F6FEFC", "#58BCEC", "#D6D4E0", "#A2A0B2", "#2E2C32", "#4C4A52", "#15131F"
B = L_.Short(280, 440, 0.0017, 1.0); B.E, B.N = np.array([0, 1.0, 0]), np.array([1.0, 0, 0]); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


# These are ridden in the field, so they stand straight ahead and in true length, not turned to the picture as others are
def ride(src, out, mode="drive"):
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
    squash = sibling("hydreigon").squash; sibling("hydreigon").B = B; dy = 64 if mode == "aquatic" else 0; at0 = B.at; at = lambda x, y, d=0.0: at0(x, y + dy, d)
    H_ = lambda n, P, bone="body", c=MAIN, m=3, s="shell": J(n, hull([np.array(at(*p)) for p in P], merge=m), bone, c, s); kx = float(np.linalg.norm(np.array(at(1, 0, 0)) - np.array(at(0, 0, 0)))); sheet = lambda n, P, th, c, bone="body", z=0.0, s="shell": J(n, slab([(x * kx, (-y) * Q) for x, y in P], np.array(at(0, 0, z)), B.E, UP, th), bone, c, s)
    def edged(n, P, z, bone="body", c=None, r=None, th=0.012, inset=5):          # a plate with a rim of gold
        c = c or MAIN; r = r or GOLD; m_ = np.mean(np.array(P, float), 0); sheet(n + "r", P, th, r, bone, z); sheet(n, [tuple(m_ + (np.array(p) - m_) * max(0.2, 1 - inset / max(1, np.linalg.norm(np.array(p) - m_)))) for p in P], th * 1.7, c, bone, z)
    NB = [o.name for o in k.arm.data.bones] if hasattr(k, "arm") else []; swim, glide, stand = mode == "aquatic", mode == "glide", mode == "low"; 
    def ring(n, x, y, R, r, axis, bone):                                  # a ring of light: lilac without, yellow within, swirls of white and small stars
        c = np.array(at0(x, y, 0.0)); o = unit(*axis); a_ = unit(*np.cross(o, E if abs(o @ E) < 0.9 else UP)); v = np.cross(o, a_); n_, m_ = 64, 22; V, F, K = [], [], []
        for i in range(n_):
            t = 2 * math.pi * i / n_; e = a_ * math.cos(t) + v * math.sin(t)
            for j in range(m_): f = 2 * math.pi * j / m_; V.append(c + e * (R + r * math.cos(f)) * Q + o * r * 0.62 * math.sin(f) * Q); q = float(smoothstep(-0.10, -0.55, np.array(math.cos(f)))); K.append(srgb(LILAC) * (1 - q) + srgb(YELLOW) * q)
        F = [[i * m_ + j, ((i + 1) % n_) * m_ + j, ((i + 1) % n_) * m_ + (j + 1) % m_, i * m_ + (j + 1) % m_] for i in range(n_) for j in range(m_)]; b.add(n, outward((np.array(V), F)), None, bone, tint=np.array(K), fuse=False, surface="plastic"); on_ = lambda t, f, h=1.012: c + (a_ * math.cos(t) + v * math.sin(t)) * (R + r * h * math.cos(f)) * Q + o * r * h * 0.62 * math.sin(f) * Q
        for s in (1, -1):
            for i in range(9): t0 = 2 * math.pi * i / 9 + 0.1 * s; big = i % 2 == 0; L = [on_(t0 + 0.42 * u_ + 0.10 * math.sin(4 * u_), s * (0.05 + (2.0 if big else 1.35) * u_)) for u_ in np.linspace(0, 1, 12)]; J(f"{n}sw{s}{i}", tube(L, [r * (0.03 + (0.20 if big else 0.15) * math.sin(math.pi * j / 11)) * Q for j in range(12)], seg=8, per=1), bone, GLOW, "plastic")
            [J(f"{n}st{s}{i}", ell(on_(2 * math.pi * i / 14 + 0.21, s * (0.5 + 0.55 * ((i * 5) % 3) / 2)), (2.6 * Q,) * 3, sub=2), bone, GLOW, "plastic") for i in range(14)]
    T = lambda L, R, sg=16: tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=8); LIM = lambda n, L, R, bone="body", c=MAIN: A(n, tube([at(*p) for p in L], [r * Q for r in R], seg=28, per=9), bone, c)
    if swim: ring("front", 118, 420, 74, 36, UP + N * 0.05, "body"); ring("rear", 372, 422, 66, 33, UP + N * 0.05, "body")
    elif not stand: ring("front", 118, 328, 74, 37, N, "body"); ring("rear", 372, 338, 66, 34, N, "body")
    nb = "neck" if "neck" in NB else "body"; hy = -26 if stand else 0; H = lambda x, y: (x + (10 if stand else 0), y + hy)
    LIM("trunk", [(204, 252, 0.0), (246, 262, 0.0), (300, 264, 0.0), (350, 276, 0.0)], [40, 33, 31, 34]); LIM("neck", [(196, 240, 0.0), (*H(178, 218), 0.0), (*H(152, 204), 0.0)], [33, 25, 20], nb); [J(f"cuff{i}", ring_band(at(x + (6 if stand else 0), y + hy * f, 0.0), unit(*(E * 0.8 - UP * 0.6)), r * Q, 0.010, thick=0.005), nb, STEELDK, "metal") for i, (x, y, r, f) in enumerate(((172, 214, 24, 1.0), (186, 228, 28.5, 0.6)))]
    # the head: a steel mask, the black visor, a disc at each ear
    A("mask", ell(at(*H(122, 198), 0.0), (32 * Q, 25 * Q, 23 * Q), sub=5), "head", STEEL); LIM("snout", [(*H(104, 200), 0.0), (*H(84, 204), 0.0), (*H(74, 206), 0.0)], [21, 15, 10], "head", STEEL); sibling("hydreigon").B = B; P = [np.array(at(*H(x, y), 0.0)) for x, y in ((64, 196), (92, 180), (126, 170), (162, 160), (206, 158))]; J("visor", squash(tube([tuple(p) for p in P], [r * Q for r in (4, 13, 17, 13, 1.2)], seg=24, per=9), P, 1.0), "head", BLACK, "shell"); J("shine", T([(*H(96, 174), 0.018), (*H(126, 161), 0.022), (*H(156, 152), 0.016)], [1, 4, 1], 10), "head", BLACKLT, "shell")
    for s in (1, -1): J(f"ear{s}", lathe(at(*H(144, 200), 0.030 * s), N * s, [(0, -8 * Q), (13 * Q, -8 * Q), (13 * Q, 4 * Q), (8 * Q, 9 * Q), (0, 9 * Q)], seg=26), "head", LILAC, "metal"); [J(f"gill{s}{i}", T([(*H(156, 194 - 7 * i), 0.026 * s), (*H(180, 190 - 9 * i), 0.030 * s), (*H(196, 198 - 9 * i), 0.024 * s)], [5, 4.5, 1], 10), nb, STEEL, "metal") for i in range(2)]
    eb = lambda s: ("earR" if s > 0 else "earL") if "earR" in NB else "head"
    if glide:
        for s in (1, -1):
            rt = np.array(at(136, 178, 0.026 * s)); W_ = unit(*(N * s * 0.78 + E * 0.10 + UP * 0.66)); bk = unit(*(E * 0.96 - UP * 0.10 + N * s * 0.16)); bk = unit(*(bk - W_ * (bk @ W_))); LG = 0.42; n_, m_ = 26, 20; V, F, K = [], [], []; nn = unit(*np.cross(W_, bk)); cols = [(0, YELLOW), (0.36, YELLOW), (0.46, LILAC), (0.70, LILAC), (0.78, GLOW), (1, GLOW)]
            for e in (1, -1):
                for i in range(n_ + 1):
                    a = 0.02 + 0.92 * i / n_; d = W_ * math.cos(a) + bk * math.sin(a)
                    for j in range(m_ + 1): t = 0.03 + 0.97 * j / m_; V.append(rt + d * LG * t + nn * (0.0035 * e + 0.05 * t * t * math.sin(a))); K.append(np.array([np.interp(t, [c[0] for c in cols], [srgb(c[1])[q] for c in cols]) for q in range(3)]))
            w1 = m_ + 1; h = (n_ + 1) * w1; id_ = lambda e, i, j: e * h + i * w1 + j; F = [[id_(0, i, j), id_(0, i + 1, j), id_(0, i + 1, j + 1), id_(0, i, j + 1)] for i in range(n_) for j in range(m_)] + [[id_(1, i, j), id_(1, i, j + 1), id_(1, i + 1, j + 1), id_(1, i + 1, j)] for i in range(n_) for j in range(m_)]
            for j in range(m_): F += [[id_(0, 0, j), id_(0, 0, j + 1), id_(1, 0, j + 1), id_(1, 0, j)], [id_(0, n_, j + 1), id_(0, n_, j), id_(1, n_, j), id_(1, n_, j + 1)]]
            for i in range(n_): F += [[id_(0, i + 1, 0), id_(0, i, 0), id_(1, i, 0), id_(1, i + 1, 0)], [id_(0, i, m_), id_(0, i + 1, m_), id_(1, i + 1, m_), id_(1, i, m_)]]
            b.add(f"fan{s}", outward((np.array(V), F)), None, eb(s), tint=np.array(K), fuse=False, surface="plastic"); J(f"spar{s}", tube([rt, rt + W_ * LG * 0.5, rt + W_ * LG * 1.03], [5 * Q, 3.6 * Q, 1.6 * Q], seg=10, per=5), eb(s), STEEL, "metal")
    else:
        for s in (1, -1):
            for i, (x, y, u_, v, q) in enumerate(((134, 176, 176, 120, 0.8), (150, 190, 202, 176, 0.7)) if not stand else ((138, 176, 184, 150, 0.7), (150, 190, 192, 184, 0.6))): J(f"feel{i}{s}", T([(*H(x, y), 0.026 * s), (*H((x + u_) / 2, (y + v) / 2), 0.034 * s), (*H(u_, v), 0.042 * s)], [5 * q, 5.6 * q, 0.9], 8), eb(s), LILAC if not stand else LILACDK, "plastic"); J(f"feelg{i}{s}", T([(*H((x * 2 + u_) / 3, (y * 2 + v) / 3), 0.030 * s), (*H(u_, v), 0.043 * s)], [6.2 * q, 1.2], 6), eb(s), SKY if not stand else LILACDK, "plastic")
    # the scarf and the fin
    for s in (1, -1): P = [np.array(at(x, y, z * s)) for x, y, z in ((196, 296, 0.070), (184, 266, 0.076), (198, 232, 0.070), (232, 208, 0.064), (266, 212, 0.062), (284, 194, 0.062))]; J(f"scarf{s}", squash(tube([tuple(p) for p in P], [r * Q for r in (10, 21, 20, 13, 8, 1.2)], seg=18, per=9), P, 0.42), "body", NAVY, "plastic"); [J(f"flash{s}{i}", T([(192 + 7 * i, 276 - 15 * i, 0.094 * s), (198 + 9 * i, 254 - 13 * i, 0.094 * s), (212 + 11 * i, 236 - 8 * i, 0.088 * s)], [1, 5, 1], 8), "body", LILAC if i else SKY, "plastic") for i in range(2)]
    for s in (1, -1): J(f"fin{s}", T([(326, 256, 0.018 * s), (344, 214, 0.022 * s), (362, 158, 0.026 * s)], [19, 14, 1], 8), "body", BLACK, "shell")
    J("spine", T([(236, 226, 0.0), (290, 232, 0.0), (330, 244, 0.0)], [7, 9, 7], 12), "body", SKY, "plastic")
    # engines for hips, sleeves of violet, claws of steel
    tail_ = "tail" if "tail" in NB else "body"
    for s, an, hn in ((1, "armR", "hindR" if "hindR" in NB else "legR"), (-1, "armL", "hindL" if "hindL" in NB else "legL")):
        z = lambda e: e * s; ey_ = 26 if stand else 0; d_ = unit(*(E + UP * 0.02)) if not stand else unit(*(E * 0.62 - UP * 0.78)); c = np.array(at(338 - (22 if stand else 0), 288 + ey_, z(0.064))); r = 41; J("eng" + hn, lathe(c, d_, [(0, -56 * Q), (r * 0.62 * Q, -54 * Q), (r * 0.94 * Q, -34 * Q), (r * 1.04 * Q, 0), (r * 0.98 * Q, 30 * Q), (r * 0.76 * Q, 50 * Q), (r * 0.5 * Q, 54 * Q), (0, 54 * Q)], seg=40), hn, MAIN, "plastic"); J("engr" + hn, ring_band(c + d_ * 30 * Q, d_, r * 1.0 * Q, 0.010, thick=0.005), hn, NAVY, "plastic"); a_ = unit(*np.cross(d_, UP if not stand else E)); a_ = a_ if a_ @ N * s > 0 else -a_; w = np.cross(d_, a_); w = w if w @ UP > 0 else -w; BL = [(-20, 14), (24, 20), (-2, -2), (26, -12)]; on2 = lambda x, y: c + d_ * x * Q + (a_ * math.sqrt(max(0.05, 1 - (y / r) ** 2)) + w * y / r) * np.interp(x, [-54, -34, 0, 30, 50], [25, 39, 43.5, 41, 32]) * Q; J("bolt" + hn, tube([on2(*(np.array(BL[i]) * (1 - t) + np.array(BL[i + 1]) * t)) for i in range(3) for t in (0, 0.33, 0.67)] + [on2(*BL[-1])], [2.6 * Q] * 10, seg=8, per=1), hn, SKY, "plastic")
        if stand:
            LIM("shin" + hn, [(340, 356, z(0.076)), (352, 396, z(0.080)), (336, 420, z(0.084))], [20, 15, 17], hn); LIM("arm" + an, [(214, 268, z(0.060)), (204, 320, z(0.086)), (214, 366, z(0.092)), (202, 412, z(0.094))], [28, 20, 23, 19], an); ft = ((hn, 322, 428, 0.088), (an, 190, 426, 0.096))
        else:
            LIM("arm" + an, [(212, 262, z(0.056)), (236, 290, z(0.084)), (250, 304, z(0.094)), (214, 314, z(0.106)), (190, 318, z(0.112))] if s > 0 else [(206, 266, z(0.050)), (196, 292, z(0.074)), (184, 300, z(0.080)), (154, 302, z(0.086))], [24, 23, 25, 21, 17] if s > 0 else [22, 20, 19, 16], an); ft = ((hn, 390, 306, 0.078), (an, 172, 318, 0.114) if s > 0 else (an, 134, 302, 0.090))
        for bn, x, y, d in ft:
            A("paw" + bn, ell(at(x, y, z(d)), (16 * Q, 15 * Q, 13 * Q), sub=4), bn, STEEL); dx = 24 if (bn == hn and not stand) else -24; [J(f"claw{bn}{i}", T([(x + dx * 0.2, y + 6 * j + (3 if stand else 0), z(d + 0.012 * m)), (x + dx, y + 8 * j + (5 if stand else 0), z(d + 0.016 * m)), (x + dx * 1.75, y + 5 * j + (9 if stand else 0), z(d + 0.014 * m))], [8, 7.5, 0.9], 8), bn, STEEL if i else BLACK, "metal") for i, (j, m) in enumerate(((0, 1.2), (-1, 0.0), (1, 0.0), (0, -1.2)))]
    if stand: LIM("breast", [(184, 236, 0.0), (180, 272, 0.0), (208, 306, 0.0)], [31, 41, 32], "body", LILAC); b.paint(lambda P: smoothstep(-2, 2, X(P)[:, 0] - 0.35 * (X(P)[:, 1] - 260) - 178) * smoothstep(1, -1, X(P)[:, 0] - 0.35 * (X(P)[:, 1] - 260) - 200), YELLOW, on=["breast"]); [J(f"bflash{s}{i}", T([(150 + 6 * i, 250 + 22 * i, 0.046 * s), (162 + 7 * i, 244 + 20 * i, 0.066 * s), (184 + 8 * i, 252 + 18 * i, 0.076 * s)], [1, 5, 1], 8), "body", GLOW, "plastic") for s in (1, -1) for i in range(3)]; LIM("tail", [(364, 292, 0.0), (414, 312, 0.0), (460, 350, 0.0), (500, 356, 0.0)], [22, 14, 10, 7], tail_, STEEL); J("tailz", T([(500, 356, 0.0), (520, 340, 0.0), (546, 346, 0.0)], [8, 9, 0.9], 6), tail_, YELLOW, "plastic")
    else: J("jet", T([(396, 274, 0.0), (414, 278, 0.0), (440, 281, 0.0), (508, 283, 0.0)], [5, 14, 7, 0.9], 16), tail_, YELLOW, "plastic"); J("jetr", T([(428, 279, 0.0), (470, 281, 0.0), (514, 283, 0.0)], [3, 6.5, 0.9], 6), tail_, SKY, "plastic")
    b.paint(lambda P: 0.5 * smoothstep(0.0, -0.10, P @ N), VIOLETDK, on=["trunk", "neck", "arm", "shin"]); b.paint(lambda P: smoothstep(1.6, 0.5, np.abs(X(P)[:, 1] - dy - H(0, 213)[1] - 0.05 * (X(P)[:, 0] - 90))) * (X(P)[:, 0] < H(118, 0)[0]), INK, on=["snout", "mask"])
    b.build(voxel=0.0062, smooth=4, band=0.003, wband=0.034)
    EYE = [(-1.0, -0.4), (-0.4, 0.15), (0.4, 0.6), (1.0, 0.7), (0.8, -0.2), (0.1, -0.7), (-0.6, -0.7)]
    def look(u_, v): c = np.tile(srgb("#F4F8FC"), (len(u_), 1)); q = np.hypot((u_ + 0.05) / 0.46, (v + 0.02) / 0.66); c[q < 1] = srgb("#5C9CDC" if not stand else "#8C98B4"); c[q < 0.5] = srgb(INK); return c
    L_.eyes(b, k, B, [(at(*H(106, 192), 0.0), N * s * 0.94 - E * 0.30) for s in (1, -1)], (0.028, 0.0195), EYE, look, STEEL, rimwide=1.22, cut=(0.12, 0.5), shut=1.0, lw=0.24); k.export(out)


if __name__ == "__main__":
    ride(*args())
