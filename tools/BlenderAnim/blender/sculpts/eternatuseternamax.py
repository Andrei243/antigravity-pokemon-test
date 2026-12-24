# Eternamax Eternatus sculpted again from nothing, from its two pictures: a hand of dark armour as large as the sky, its
# palm a rose star with a white heart, a crimson eye at each fingertip and the ruin of its body trailing off behind.
#   blender --background --factory-startup --python sculpts/eternatuseternamax.py -- <the export's Eternatus-Eternamax.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, slab, ring_band, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
MAIN, NAVYLT, NAVYDK, ROSE, ROSELT, ROSEDK, MAROON, WHITE, CLOUD, INK = "#23306E", "#3E4E9C", "#141A3E", "#EC5C84", "#FBA6BC", "#B43658", "#8A2A48", "#FFF4F8", "#E22A5C", "#0D0C18"
B = L_.Short(285, 486, 0.0018, 0.80); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def eternatuseternamax(src, out):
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
    A("palm", ell(at(220, 312, 0.030), (78 * Q, 62 * Q, 72 * Q), sub=5), "body", ROSE); A("palmb", ell(at(256, 324, 0.010), (66 * Q, 60 * Q, 54 * Q), sub=5), "body", ROSE); V = None
    # the star of the palm and its four crystals
    J("star", hull([np.array(at(220 + r * math.cos(t), 304 + r * math.sin(t), 0.134 + e)) for i, t in enumerate(np.linspace(0, 2 * math.pi, 9)[:-1] + 0.39) for r, e in ((22, 0.0),)] + [np.array(at(220, 304, 0.156)), np.array(at(220, 304, 0.090))], merge=1), "body", WHITE, "metal"); [J(f"ray{i}", T([(220, 304, 0.140), (220 + 58 * math.cos(t), 304 + 58 * math.sin(t), 0.118)], [8, 0.9], 6), "body", WHITE, "metal") for i, t in enumerate(np.linspace(0, 2 * math.pi, 9)[:-1] + 0.39)]
    def gem(n, p, q, w, z, bone="body"): p, q = np.array(p, float), np.array(q, float); d = q - p; m = p + d * 0.42; s = np.array([-d[1], d[0]]) / np.linalg.norm(d) * w; J(n, hull([np.array(at(*v, z)) for v in (p, q, m + s, m - s)] + [np.array(at(*m, z + 0.026)), np.array(at(*m, z - 0.020))], merge=2), bone, MAIN, "metal")
    for i, (p, q, w) in enumerate((((214, 294), (196, 262), 13), ((226, 294), (252, 262), 13), ((206, 306), (150, 306), 19), ((236, 312), (300, 318), 19), ((219, 322), (220, 388), 22))): gem(f"gem{i}", p, q, w, 0.150)
    # five fingers: plates of armour one out of another, a spur to each, a crimson eye in the tip
    def finger(n, L, R, bone, tipd):
        S_ = np.array(C.spline([at(*p) for p in L], per=24)); m = len(S_); rr = np.interp(np.arange(m), np.linspace(0, m - 1, len(R)), R); LIM(n + "core", L, [r * 0.55 for r in R], bone, NAVYDK); K_ = 6
        for i in range(K_):
            a, z = int(m * i / K_ * 0.94), min(m - 1, int(m * (i + 1.25) / K_ * 0.94)); d = unit(*(S_[z] - S_[a])); l = np.linalg.norm(S_[z] - S_[a]); r0, r1 = rr[a], rr[z]; J(f"{n}p{i}", lathe(S_[a], d, [(0, 0), (r0 * 0.70 * Q, 0), (r0 * 1.04 * Q, l * 0.16), (r1 * 0.90 * Q, l * 0.80), (r1 * 0.66 * Q, l), (0, l)], seg=8), bone, MAIN if i % 2 else NAVYLT, "metal"); up = unit(*(UP - d * (UP @ d))) if abs(d @ UP) < 0.95 else -E
            for s in (1, -1): p = S_[a] + d * l * 0.35 + up * r0 * 0.85 * Q * s; J(f"{n}s{i}{s}", tube([p, p + up * r0 * 0.45 * s * Q - d * r0 * 0.1 * Q, p + up * r0 * 0.80 * s * Q - d * r0 * 0.55 * Q], [r0 * 0.34 * Q, r0 * 0.22 * Q, 0.9 * Q], seg=8, per=4), bone, NAVYDK, "metal")
        e = S_[-1]; d = unit(*(np.array(at(*tipd)) - e)); r = rr[-1] * 1.5; q_ = np.array(at(*tipd)); up = unit(*np.cross(N, d)); J(n + "tip", hull([e - d * r * 0.9 * Q + up * r * 0.9 * Q, e - d * r * 0.9 * Q - up * r * 0.9 * Q, e + up * r * Q, e - up * r * Q, e + N * r * 0.62 * Q, e - N * r * 0.62 * Q, q_], merge=2), bone, NAVYDK, "metal")
        for s in (1, -1): J(f"{n}eye{s}", ell(e + d * r * 0.35 * Q + N * s * r * 0.40 * Q, (r * 0.52 * Q, r * 0.30 * Q, r * 0.44 * Q), sub=4), bone, ROSE, "metal"); J(f"{n}glint{s}", ell(e + d * r * 0.40 * Q + up * r * 0.12 * Q + N * s * r * 0.66 * Q, (r * 0.20 * Q, r * 0.10 * Q, r * 0.16 * Q), sub=3), bone, WHITE, "metal")
    finger("f0", [(206, 262, 0.0), (196, 220, 0.004), (174, 180, 0.010), (152, 138, 0.014)], [30, 24, 21, 17], "head", (142, 92, 0.016)); finger("f1", [(176, 276, -0.020), (140, 250, -0.030), (96, 234, -0.036), (56, 238, -0.040)], [27, 21, 17, 14], "armL", (14, 256, -0.040)); finger("f2", [(170, 338, 0.020), (130, 338, 0.030), (94, 350, 0.034), (64, 366, 0.034)], [28, 22, 18, 15], "armL", (30, 388, 0.034)); finger("f3", [(290, 352, 0.050), (320, 374, 0.070), (352, 398, 0.080), (380, 424, 0.080)], [34, 28, 24, 19], "armR", (412, 468, 0.080)); finger("f4", [(290, 270, 0.030), (322, 242, 0.044), (356, 214, 0.050), (390, 200, 0.050)], [33, 29, 26, 21], "armR", (432, 184, 0.050))
    J("spur", T([(244, 252, -0.010), (264, 206, -0.020), (290, 150, -0.026)], [19, 12, 0.9], 6), "head", MAIN, "metal")
    # the arm that joins it and the wreck of the body behind
    LIM("wrist", [(290, 316, -0.010), (340, 316, -0.030), (394, 336, -0.050), (440, 346, -0.070), (474, 328, -0.090), (490, 296, -0.100), (486, 278, -0.110)], [44, 33, 28, 23, 18, 15, 13], "body", ROSE); [J(f"cuff{i}", ring_band(at(x, y, z), unit(*(E * dx + UP * dy)), r * Q, 0.010, thick=0.006), "body", ROSELT, "metal") for i, (x, y, z, dx, dy, r) in enumerate(((366, 324, -0.040, 1, -0.3, 32), (452, 342, -0.076, 1, 0.2, 23)))]; J("thorn", T([(456, 336, -0.070), (454, 318, -0.070), (440, 306, -0.070)], [11, 8, 0.9], 6), "body", MAIN, "metal"); J("thornb", T([(452, 322, -0.070), (478, 304, -0.070)], [8, 0.9], 6), "body", MAIN, "metal")
    J("wreck", T([(272, 216, -0.130), (320, 210, -0.150), (390, 218, -0.160), (460, 236, -0.160), (540, 272, -0.150)], [1, 22, 34, 31, 1.5], 14), "body", MAROON, "metal"); [J(f"rib{i}", ring_band(at(300 + 34 * i, 211 + 0.0024 * (34 * i) ** 1.75, -0.144 - 0.004 * min(i, 3)), unit(*(E - UP * 0.10 * i * 0.5)), (17, 28, 34, 35, 33, 27)[i] * Q, 0.022, thick=0.010), "body", NAVYDK if i % 2 else ROSEDK, "metal") for i in range(6)]
    [J(f"spine{i}", T([(x, 204, -0.156), (x + dx, v, -0.156)], [5, 0.9], 6), "body", ROSEDK, "metal") for i, (x, dx, v) in enumerate(((364, -2, 162), (382, -2, 158), (398, 0, 172), (416, 4, 162), (434, 6, 166), (450, 8, 172)))]
    for j, L in enumerate((((330, 246), (380, 272), (450, 276), (520, 292)), ((350, 262), (400, 292), (460, 290), (500, 284)), ((410, 236), (440, 262), (470, 258), (520, 276)))): S_ = np.array(C.spline([at(x, y, -0.150 + 0.020 * j) for x, y in L], per=6)); [J(f"bead{j}{i}", tube([S_[i], S_[i + 1]], [7.5 * Q, 7.5 * Q], seg=10, per=1), "body", (ROSE, NAVYDK, MAROON)[i % 3], "metal") for i in range(0, len(S_) - 1)]
    b.paint(lambda P: 0.55 * smoothstep(0.45, 0.8, np.sin(P[:, 0] * 160 + 3 * np.sin(P[:, 2] * 90)) * np.sin(P[:, 2] * 140 + 2 * np.sin(P[:, 0] * 70))), ROSELT, on=["palm", "palmb", "wrist"]); b.paint(lambda P: smoothstep(40, 14, np.hypot(X(P)[:, 0] - 220, X(P)[:, 1] - 304)) * (P @ N > 0), WHITE, on=["palm", "palmb"])
    b.build(voxel=0.0068, smooth=4, band=0.003, wband=0.034)
    EYE = [(math.cos(t), 0.8 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 21)[:-1]]
    def look(u_, v): c = np.tile(srgb(ROSELT), (len(u_), 1)); c[np.hypot(u_ / 0.55, v / 0.55) < 1] = srgb(WHITE); return c
    L_.eyes(b, k, B, [(at(186, 344, 0.030), N * 0.92 - E * 0.2 - UP * 0.3), (at(256, 346, 0.030), N * 0.92 + E * 0.2 - UP * 0.3)], (0.010, 0.0085), EYE, look, ROSE, rimwide=1.05, cut=(0.12, 0.35), shut=1.0, lw=0.24); k.export(out)


if __name__ == "__main__":
    eternatuseternamax(*args())
