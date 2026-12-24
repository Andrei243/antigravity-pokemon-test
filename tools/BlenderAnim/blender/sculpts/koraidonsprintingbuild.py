# Koraidon's four builds besides the Apex, sculpted again from nothing, from the drawings of the Sprinting and Gliding
# Builds: a red dragon astride two black tyres toothed in white, a blue mantle at its shoulder and a braided plume.
# Swimming, the tyres lie flat for floats; gliding, the plume opens into two great wings; Limited (no picture) stands on
# its four legs with the front tyre folded at its throat.
#   blender --background --factory-startup --python sculpts/koraidonsprintingbuild.py -- <the export's Koraidon-Sprinting-Build.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, slab, ring_band, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
MAIN, REDLT, REDDK, TYRE, TYRELT, TYREDK, WHITE, WHITEDK, BLUE, BLUEDK, MAGENTA, GOLD, MOUTH, INK = "#DA4636", "#EE6E58", "#9E2C26", "#34383E", "#4E545C", "#22252B", "#EFECE8", "#C4C0BE", "#3246B4", "#24327E", "#BC4E9E", "#F2D048", "#D87A98", "#17131A"
B = L_.Short(285, 447, 0.0017, 1.0); B.E, B.N = np.array([0, 1.0, 0]), np.array([1.0, 0, 0]); Q = B.q; at = lambda x, y, d: B.at(560 - x, y, d); E = -unit(*B.E); N = B.N; UP = np.array([0, 0, 1.0]); MX = lambda P: [(560 - x, y) for x, y in P]


# These are ridden in the field, so they stand straight ahead and in true length, not turned to the picture as others are
def ride(src, out, mode="sprinting"):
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
    LIM = lambda n, L, R, bone, c=None, sg=26: A(n, T(L, R, sg), bone, *(() if c is None else (c,)))
    saw = lambda P, w=12, p=20, i=0: w * np.abs(((X(P)[:, i] / p) % 1) * 2 - 1); front = lambda f, z=0.0: (lambda P: f(P) * (P @ N > z)); above = lambda y, k=0.0, x0=0.0, soft=1.5: (lambda P: smoothstep(soft, -soft, X(P)[:, 1] - y - k * (X(P)[:, 0] - x0) - saw(P)))
    squash = sibling("hydreigon").squash; sibling("hydreigon").B = B; dy = 40 if mode == "swimming" else 0; at0 = lambda x, y, d=0.0: B.at(560 - x, y, d); at = lambda x, y, d=0.0: at0(x, y + dy, d)
    H_ = lambda n, P, bone="body", c=MAIN, m=3, s="shell": J(n, hull([np.array(at(*p)) for p in P], merge=m), bone, c, s); kx = float(np.linalg.norm(np.array(at(1, 0, 0)) - np.array(at(0, 0, 0)))); sheet = lambda n, P, th, c, bone="body", z=0.0, s="shell": J(n, slab([(x * kx, (-y) * Q) for x, y in P], np.array(at(0, 0, z)), B.E, UP, th), bone, c, s)
    def edged(n, P, z, bone="body", c=None, r=None, th=0.012, inset=5):          # a plate with a rim of gold
        c = c or MAIN; r = r or GOLD; m_ = np.mean(np.array(P, float), 0); sheet(n + "r", P, th, r, bone, z); sheet(n, [tuple(m_ + (np.array(p) - m_) * max(0.2, 1 - inset / max(1, np.linalg.norm(np.array(p) - m_)))) for p in P], th * 1.7, c, bone, z)
    NB = [o.name for o in k.arm.data.bones] if hasattr(k, "arm") else []; swim, glide, stand = mode == "swimming", mode == "gliding", mode == "limited"; F1 = [(0, BLUE), (0.20, BLUE), (0.36, MAGENTA), (0.50, WHITE), (1, WHITE)]
    def feather(n, P, R, bone, stops, flatn=0.36):                       # a flat plume along places of the world, coloured down its length
        P = [np.array(p, float) for p in P]; sibling("hydreigon").B = B; V, F = squash(tube([tuple(p) for p in P], [r * Q for r in R], seg=16, per=8), P, flatn); V = np.array(V); S_ = np.array(C.spline([tuple(p) for p in P], per=16)); t = np.argmin(((V[:, None] - S_[None]) ** 2).sum(2), 1) / (len(S_) - 1); K = np.array([srgb(c) for _, c in stops]); b.add(n, outward((V, F)), None, bone, tint=np.stack([np.interp(t, [a for a, _ in stops], K[:, j]) for j in range(3)], 1), fuse=False, surface="fur")
    def tyre(n, x, y, r, w_, axis, bone, z=0.0):
        c = np.array(at0(x, y, z)); o = unit(*axis); a_ = unit(*np.cross(o, E if abs(o @ E) < 0.9 else UP)); v = np.cross(o, a_); J(n, lathe(c, o, [(r * 0.62 * Q, -w_ * 0.5 * Q), (r * 0.70 * Q, -w_ * 0.72 * Q), (r * 0.90 * Q, -w_ * 0.72 * Q), (r * 0.985 * Q, -w_ * 0.44 * Q), (r * Q, 0), (r * 0.985 * Q, w_ * 0.44 * Q), (r * 0.90 * Q, w_ * 0.72 * Q), (r * 0.70 * Q, w_ * 0.72 * Q), (r * 0.62 * Q, w_ * 0.5 * Q), (0, w_ * 0.4 * Q)] if False else [(0, -w_ * 0.46 * Q), (r * 0.60 * Q, -w_ * 0.46 * Q), (r * 0.68 * Q, -w_ * 0.72 * Q), (r * 0.90 * Q, -w_ * 0.72 * Q), (r * 0.985 * Q, -w_ * 0.44 * Q), (r * Q, 0), (r * 0.985 * Q, w_ * 0.44 * Q), (r * 0.90 * Q, w_ * 0.72 * Q), (r * 0.68 * Q, w_ * 0.72 * Q), (r * 0.60 * Q, w_ * 0.46 * Q), (0, w_ * 0.46 * Q)], seg=60), bone, TYRE, "leather")
        for s in (1, -1):
            J(f"{n}hub{s}", lathe(c + o * s * w_ * 0.42 * Q, o * s, [(0, 0), (r * 0.63 * Q, 0), (r * 0.60 * Q, 4 * Q), (0, 9 * Q)], seg=44), bone, MAIN, "scales")
            for i in range(9): t = 2 * math.pi * i / 9; p = lambda t_, r_, h: c + (a_ * math.cos(t_) + v * math.sin(t_)) * r_ * r * Q + o * s * h * Q; J(f"{n}fang{s}{i}", hull([p(t - 0.27, 0.66, w_ * 0.42 + 2), p(t + 0.27, 0.66, w_ * 0.42 + 2), p(t, 0.42, w_ * 0.42 + 7), p(t - 0.27, 0.64, w_ * 0.42 + 10), p(t + 0.27, 0.64, w_ * 0.42 + 10), p(t, 0.45, w_ * 0.42 + 11)], merge=1), bone, WHITE, "shell")
        for i in range(12):
            t = 2 * math.pi * i / 12 + 0.13; p = lambda t_, r_, h: c + (a_ * math.cos(t_) + v * math.sin(t_)) * r_ * r * Q + o * h * Q; J(f"{n}tread{i}", hull([p(t + e, 0.97, h) for e in (-0.10, 0.10) for h in (-w_ * 0.40, w_ * 0.40)] + [p(t + e, 1.09, h) for e in (-0.03, 0.05) for h in (-w_ * 0.28, w_ * 0.28)], merge=2), bone, TYRELT, "leather"); [J(f"{n}cut{i}{s}", hull([p(t + 0.24 + e, r_, s * h) for e in (-0.012, 0.012) for r_, h in ((0.70, w_ * 0.73), (0.90, w_ * 0.73), (0.985, w_ * 0.46), (0.80, w_ * 0.60))], merge=1), bone, TYREDK, "leather") for s in (1, -1)]
    T = lambda L, R, sg=16: tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=8); LIM = lambda n, L, R, bone="body", c=MAIN: A(n, tube([at(*p) for p in L], [r * Q for r in R], seg=28, per=9), bone, c)
    if swim: tyre("front", 392, 424, 96, 34, UP + N * 0.05, "body"); tyre("rear", 168, 426, 74, 32, UP + N * 0.05, "body")
    elif not stand: tyre("front", 395, 340, 107, 62, N, "body"); tyre("rear", 166, 362, 80, 54, N, "body")
    # the body, the neck and the head
    LIM("trunk", [(200, 292, 0.0), (250, 292, 0.0), (300, 284, 0.0), (330, 272, 0.0)], [50, 44, 46, 42]); up_ = 26 if stand else 0; HX = lambda x, y: (x - (18 if stand else 0), y - up_)
    LIM("neck", [(318, 262, 0.0), (*HX(356, 230), 0.0), (*HX(396, 206), 0.0), (*HX(436, 192), 0.0)], [46, 38, 31, 27], "head"); A("skull", ell(at(*HX(446, 186), 0.0), (36 * Q, 30 * Q, 26 * Q), sub=5), "head"); LIM("snout", [(*HX(462, 190), 0.0), (*HX(488, 204), 0.0), (*HX(504, 212), 0.0)], [23, 17, 10], "head"); LIM("jaw", [(*HX(446, 208), 0.0), (*HX(474, 218), 0.0), (*HX(494, 222), 0.0)] if not glide else [(442, 210, 0.0), (464, 232, 0.0), (482, 246, 0.0)], [19, 13, 7], "head")
    if glide: A("maw", ell(at(468, 220, 0.0), (22 * Q, 15 * Q, 10 * Q), rot=(0, 20, 0), sub=4), "head", MOUTH)
    for s in (1, -1):
        h = HX(0, 0); [J(f"horn{i}{s}", T([(x + h[0], y + h[1], z * s), (x1 + h[0], y1 + h[1], z1 * s), (u_ + h[0], v + h[1], z1 * s)], [r, r * 0.8, 0.9], 12), "head", MAIN, "scales") for i, (x, y, z, x1, y1, z1, u_, v, r) in enumerate(((470, 178, 0.026, 480, 150, 0.040, 464, 122, 8), (502, 202, 0.010, 516, 176, 0.018, 512, 140, 6), (410, 190, 0.030, 392, 168, 0.040, 374, 146, 14), (400, 206, 0.036, 376, 192, 0.048, 356, 178, 13), (404, 218, 0.034, 378, 216, 0.046, 352, 212, 12)))]
        J(f"cheekw{s}", T([(416 + h[0], 182 + h[1], 0.042 * s), (424 + h[0], 190 + h[1], 0.047 * s), (430 + h[0], 202 + h[1], 0.044 * s)], [5, 8, 1], 10), "head", WHITE, "shell")
    for i, (P, R, z) in enumerate((([(446, 170), (468, 146), (468, 112)], [15, 17, 1], 0.0), ([(452, 170), (484, 160), (496, 134)], [13, 13, 1], 0.022), ([(452, 170), (484, 164), (500, 146)], [13, 12, 1], -0.022), ([(440, 168), (412, 158), (382, 168)], [16, 17, 1], 0.026), ([(440, 168), (412, 158), (382, 168)], [16, 17, 1], -0.026), ([(470, 176), (490, 186), (504, 200)], [10, 9, 1], 0.012))): feather(f"crest{i}", [at(*HX(x, y), z * (0.6 + 0.6 * j)) for j, (x, y) in enumerate(P)], R, "head", [(0, BLUE), (1, BLUE if i != 5 else BLUEDK)], 0.6)
    for i, (x, y, u_, v) in enumerate(((376, 206, 348, 164), (356, 222, 326, 186), (336, 238, 304, 208), (318, 250, 284, 228))): x, y = HX(x, y) if i < 2 else (x, y); u_, v = HX(u_, v) if i < 2 else (u_, v); [feather(f"nape{i}{s}", [at(x, y, 0.010 * s), at((x + u_) / 2 + 2, (y + v) / 2, 0.020 * s), at(u_, v, 0.026 * s)], [15, 12, 1], "head" if i < 2 else "body", [(0, BLUE), (1, BLUEDK)], 0.55) for s in (1, -1)]
    # the mantle at each shoulder, its end curled up
    for s in (1, -1): feather(f"mantle{s}", [at(x, y, z * s) for x, y, z in ((330, 320, 0.092), (366, 296, 0.096), (366, 250, 0.092), (330, 212, 0.084), (290, 206, 0.080), (258, 186, 0.078))], [15, 27, 28, 20, 11, 1], "body", [(0, BLUE), (0.5, BLUE), (1, BLUEDK)], 0.42)
    # the hips' spikes and their white plume
    for s in (1, -1):
        for i, (P, R) in enumerate((([(168, 278), (130, 256), (108, 218)], [21, 16, 1]), ([(156, 292), (116, 276), (84, 250)], [21, 15, 1]), ([(152, 306), (114, 302), (80, 284)], [18, 12, 1]))): J(f"rump{i}{s}", T([(x, y, (0.034 + 0.010 * j) * s) for j, (x, y) in enumerate(P)], R, 14), "body" if "tail" not in NB else "tail", MAIN, "scales")
        for i, (u_, v) in enumerate(((134, 154), (128, 186))): q = 0.55 if stand else 1.0; feather(f"plume{i}{s}", [at(226, 262, 0.030 * s), at(226 + (176 - 226) * q, 262 + (234 - 262) * q, 0.044 * s), at(226 + (u_ - 226) * q, 262 + (v - 262) * q, 0.050 * s)], [13, 18, 1], "body", F1, 0.35)
    # what it wears on its head: a braid, two wings, or a small coil
    wb = lambda s: ("wingL" if s > 0 else "wingR") if "wingL" in NB else "head"
    if glide:
        for s in (1, -1):
            rt = np.array(at(436, 176, 0.026 * s)); W_ = unit(*(N * s * 0.90 - E * 0.30 + UP * 0.30)); bk = unit(*(-E * 0.94 - UP * 0.24 + N * s * 0.10)); LG = 0.44
            for i in range(9): t = 0.10 + 0.90 * i / 8; p = rt + W_ * LG * t * 0.92; q = p + bk * (0.09 + 0.15 * math.sin(math.pi * (0.18 + 0.60 * t))) + W_ * 0.10 * t; m0 = 0.62 * (1 - t); feather(f"quill{i}{s}", [p - bk * 0.01, p * 0.55 + q * 0.45, q], [13, 21, 1.5], wb(s), [(0, BLUE if t < 0.55 else MAGENTA if t < 0.78 else WHITE), (0.18 + 0.12 * (1 - t), BLUE if t < 0.42 else MAGENTA if t < 0.72 else WHITE), (0.34 + 0.24 * (1 - t), MAGENTA if t < 0.6 else WHITEDK), (0.52 + 0.24 * (1 - t), WHITEDK), (1, WHITEDK)], 0.22)
            feather(f"spar{s}", [rt, rt + W_ * LG * 0.35 + UP * 0.012, rt + W_ * LG * 0.72 + UP * 0.012, rt + W_ * LG * 1.12 + bk * 0.02], [14, 20, 15, 1], wb(s), [(0, BLUE), (0.56, BLUE), (0.70, MAGENTA), (0.80, WHITE), (1, WHITE)], 0.5)
    else:
        L = [(430, 172), (392, 134), (330, 126), (250, 158), (160, 182), (92, 168), (38, 150)] if not stand else [(412, 146), (388, 112), (350, 92), (308, 102), (300, 138), (326, 156), (344, 138)]; R = [22, 26, 23, 19, 14, 9, 2] if not stand else [16, 17, 15, 13, 11, 8, 3]; bn = "plume" if "plume" in NB else "head"; side = (0, 0.030, 0.076, 0.098, 0.090, 0.066, 0.050) if not stand else (0,) * 7; S_ = np.array(C.spline([at(x, y, d) for (x, y), d in zip(L, side)], per=5)); m = len(S_); rr = np.interp(np.arange(m), np.linspace(0, m - 1, len(R)), R); CC = np.stack([np.interp(np.linspace(0, 1, m), (0, 0.10, 0.22, 0.34, 1), [srgb(c)[j] for c in (BLUE, BLUE, MAGENTA, WHITE, WHITE)]) for j in range(3)], 1)
        for i in range(m - 1): V, F = tube([S_[i], (S_[i] + S_[i + 1]) / 2, S_[i + 1] + (S_[i + 1] - S_[i]) * 0.12], [rr[i] * 0.80 * Q, rr[i] * 1.02 * Q, rr[i + 1] * 0.90 * Q], seg=16, per=4); b.add(f"braid{i}", outward((np.array(V), F)), None, bn, tint=np.tile(CC[i], (len(V), 1)), fuse=False, surface="fur")
    # legs
    al, ar, hl, hr = ("armL", "armR") + (("hindL", "hindR") if "hindL" in NB else ("legL", "legR"))
    for s, an, hn in ((1, al, hl), (-1, ar, hr)):                          # this board's near side is the model's left
        z = lambda e: e * s
        if stand:
            LIM("arm" + an, [(306, 300, z(0.060)), (310, 350, z(0.086)), (300, 396, z(0.090)), (312, 428, z(0.092))], [36, 25, 20, 20], an); LIM("leg" + hn, [(206, 308, z(0.052)), (188, 356, z(0.092)), (166, 396, z(0.096)), (184, 428, z(0.098))], [50, 42, 25, 22], hn); ft = ((an, 322, 436, 0.094), (hn, 194, 436, 0.100))
        else:
            LIM("arm" + an, [(298, 296, z(0.060)), (300, 340, z(0.092)), (316, 376, z(0.100)), (286, 398, z(0.100)), (256, 388, z(0.098))], [34, 25, 20, 16, 15], an); LIM("leg" + hn, [(196, 300, z(0.052)), (196, 344, z(0.092)), (164, 392, z(0.098)), (190, 396, z(0.098)), (208, 392, z(0.096))], [50, 40, 20, 16, 14], hn); ft = ((an, 250, 384, 0.098), (hn, 214, 390, 0.096))
        for bn, x, y, d in ft:
            A("paw" + bn, ell(at(x, y, z(d)), (20 * Q, (18 if stand else 14) * Q, 12 * Q), sub=4), bn)
            for i in (-1, 0, 1): dx = (22 if stand else (-20 if bn in (al, ar) else 18)); J(f"toe{bn}{i}", T([(x + dx * 0.5, y + 2, z(d + 0.013 * i)), (x + dx, y + 4, z(d + 0.018 * i)), (x + dx * 1.55, y + (8 if stand else 2 - 6 * i), z(d + 0.020 * i))], [8.5, 8, 0.9], 12), bn, TYREDK if not stand else WHITE, "shell")
        for i, (x, y, w_, bn) in enumerate(((262, 290, 11, an), (278, 284, 10, an), (292, 276, 7, an), (172, 272, 10, hn), (190, 272, 11, hn), (206, 282, 8, hn))): pt = P2([(x - w_, y + w_ * 0.5), (x - w_ * 0.2, y - w_ * 0.8), (x + w_, y - w_ * 0.5), (x + w_ * 0.3, y + w_ * 0.8)]); b.paint((lambda p_, s_: (lambda P: smoothstep(1.3, -1.3, U.apart(X(P) - np.array([0, dy]), p_[0] if isinstance(p_, tuple) else p_)) * (P @ N * s_ > 0.03)))([(x - w_, y + w_ * 0.5), (x - w_ * 0.2, y - w_ * 0.8), (x + w_, y - w_ * 0.5), (x + w_ * 0.3, y + w_ * 0.8)], s), WHITE, on=["arm", "leg", "trunk"])
    if stand:
        LIM("throat", [(372, 226, 0.0), (376, 270, 0.0), (346, 318, 0.0)], [32, 42, 34], "body", TYRE); [J(f"tread{i}", ring_band(at(374 - 5 * abs(i - 1.2), 238 + 26 * i, 0.0), unit(*(UP + E * (0.35 - 0.30 * i))), (39, 43.5, 43, 38)[i] * Q, 0.012, thick=0.006), "body", TYRELT, "leather") for i in range(4)]; LIM("tail", [(176, 300, 0.0), (120, 324, 0.0), (74, 360, 0.0), (26, 372, 0.0)], [40, 25, 14, 2], "tail"); [J(f"barb{i}", T([(140 - 26 * i, 300 + 14 * i, 0.0), (128 - 26 * i, 284 + 14 * i, 0.0)], [8, 0.9], 8), "tail", WHITE, "shell") for i in range(4)]; b.paint(lambda P: smoothstep(-2, 2, X(P)[:, 1] - np.interp(X(P)[:, 0], [60, 120, 200, 300], [372, 336, 322, 316])), TYRE, on=["tail", "trunk"])
    else: b.paint(lambda P: smoothstep(-2, 2, X(P)[:, 1] - dy - 318), WHITE, on=["trunk"])
    b.paint(lambda P: 0.55 * smoothstep(0.0, -0.10, P @ N), REDDK, on=["neck", "trunk", "leg", "arm"]); b.paint(lambda P: 0.5 * smoothstep(1.8, 0.6, np.abs(X(P)[:, 1] - dy - HX(0, 209)[1] - 0.24 * (X(P)[:, 0] - HX(470, 0)[0]))) * (X(P)[:, 0] > HX(446, 0)[0]), INK, on=["snout", "jaw", "skull"])
    b.build(voxel=0.0062, smooth=4, band=0.003, wband=0.034)
    EYE = [(-1.0, 0.7), (-0.3, 0.45), (0.5, 0.0), (1.0, -0.5), (0.3, -0.75), (-0.6, -0.6)]
    def look(u_, v): c = np.tile(srgb(GOLD), (len(u_), 1)); q = np.hypot((u_ - 0.1) / 0.36, (v + 0.02) / 0.5); c[q < 1] = srgb("#B06030"); c[q < 0.5] = srgb(INK); return c
    E0 = E; L_.eyes(b, k, B, [(at(*HX(462, 188), 0.0), N * s * 0.96 + E * 0.24 + UP * 0.05) for s in (1, -1)], (0.026, 0.0185), [(-x, y) for x, y in EYE][::-1] if False else EYE, look, REDLT, rimwide=1.18, cut=(0.12, 0.5), shut=1.0, lw=0.24); k.export(out)


if __name__ == "__main__":
    ride(*args())
