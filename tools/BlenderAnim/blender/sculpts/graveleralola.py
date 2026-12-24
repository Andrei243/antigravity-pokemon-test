# Alolan Graveler sculpted again from nothing, from its two pictures: a boulder leaning on its fists, a brow and tufts of
# iron filings, gold crystals, a rolled lip under a crooked grin.
# Traced in its 3D picture's own pixels, 1120 to the side, each part with a depth toward the viewer.
#   blender --background --factory-startup --python sculpts/graveleralola.py -- <the export's Graveler-Alola.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, slab, ring_band, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
MAIN, SHADE, IRON, GOLD, GOLDDK, CORAL, DEEP, WHITE, INK = "#AEC0BC", "#75878A", "#2C3A4A", "#F8A818", "#D88410", "#F08078", "#7A1E20", "#FFFFFF", "#17131A"
B = L_.Short(280, 549, 0.00180, 0.76); Q = B.q / 2; at = lambda x, y, d=0.0: B.at(x / 2, y / 2, d); E = unit(*B.E); DX = np.array(B.E) * Q; N = B.N; UP = np.array([0, 0, 1.0]); KX = float(np.linalg.norm(DX))


def graveleralola(src, out_):
    k = Kit(src, coat="cloth"); b = k.bird = g.Bird(k); SH = {}; X = lambda P: B.back(P)[0] * 2.0
    def A(n, s, bone="body", c=MAIN): SH[n] = s; b.add(n, outward(s), c, bone)                                     # fused
    def J(n, s, bone, c, m="skin"): SH[n] = s; b.add(n, outward(s), c, bone, fuse=False, surface=m)                  # loose
    def T(L, R, sg=26):                                         # a tube whose girth eases from point to point as its path does
        W = np.column_stack([np.array([at(*p) for p in L]), np.array(R, float) * Q]); W = np.vstack([2 * W[0] - W[1], W, 2 * W[-1] - W[-2]]); O = []; m_ = len(L)
        for i in range(m_ - 1):
            a, p, q, e = W[i:i + 4]; lo, hi = min(p[3], q[3]), max(p[3], q[3])
            for t in np.linspace(0, 1, 5)[:-1]: v = 0.5 * (2 * p + (q - a) * t + (2 * a - 5 * p + 4 * q - e) * t * t + (3 * p - a - 3 * q + e) * t ** 3); v[3] = min(max(v[3], lo * 0.9), hi * 1.06); O.append(v)
        O = np.array(O + [W[-2]]); return tube(list(O[:, :3]), list(O[:, 3]), seg=sg, per=3)
    LIM = lambda n, L, R, bone="body", c=MAIN, sg=26: A(n, T(L, R, sg), bone, c); SP = lambda n, L, R, bone="body", c=MAIN, m="shell", sg=18: J(n, T(L, R, sg), bone, c, m)
    def egg(x, y, d, rx, ry, rz, a=0, sub=5):                 # an ellipsoid in the picture's plane, turned by a degrees
        V, F = ell((0, 0, 0), (1, 1, 1), sub=sub); a = math.radians(a); V = np.array(V); u, w, v = V[:, 0] * rx, V[:, 1] * rz * Q, V[:, 2] * ry; return np.array(at(x, y, d)) + np.outer(u * math.cos(a) + v * math.sin(a), DX) + np.outer(w, N) + np.outer(v * math.cos(a) - u * math.sin(a), UP * Q), F
    EL = lambda n, x, y, d, rx, ry, rz, bone="body", c=MAIN, a=0, sub=5: A(n, egg(x, y, d, rx, ry, rz, a, sub), bone, c); EJ = lambda n, x, y, d, rx, ry, rz, bone, c, m="skin", a=0, sub=4: J(n, egg(x, y, d, rx, ry, rz, a, sub), bone, c, m)
    H_ = lambda n, P, bone="body", c=MAIN, m=3, s="shell": J(n, hull([np.array(at(*p)) for p in P], merge=m), bone, c, s); RK = lambda n, x, y, d, rx, ry, rz, bone, c, m=14, s="shell": J(n, hull(list(egg(x, y, d, rx, ry, rz, 11, 1)[0]), merge=m), bone, c, s)
    def tris(names):                                           # the triangles of parts, in pixels with their depth
        R = []
        for n in names:
            V, F = SH[n]; V = np.array(V); p = np.column_stack([X(V), V @ N]); R += [p[[f[0], f[i], f[i + 1]]] for f in F for i in range(1, len(f) - 1)]
        return np.array(R)
    def over(W, P, miss):                                      # how far toward the viewer the parts reach at each point
        a, e, f = W[:, 0], W[:, 1] - W[:, 0], W[:, 2] - W[:, 0]; den = e[:, 0] * f[:, 1] - e[:, 1] * f[:, 0]; den = np.where(abs(den) < 1e-9, 1e-9, den); R = []
        for p in P:
            q = p - a[:, :2]; s = (q[:, 0] * f[:, 1] - q[:, 1] * f[:, 0]) / den; t = (e[:, 0] * q[:, 1] - e[:, 1] * q[:, 0]) / den; ok = (s >= -1e-3) & (t >= -1e-3) & (s + t <= 1.001); R.append((a[:, 2] + s * e[:, 2] + t * f[:, 2])[ok].max() if ok.any() else np.nan)
        R = np.array(R); return np.where(np.isnan(R), np.nanmin(R) if (~np.isnan(R)).any() else miss, R)
    def mark(n, O, on, bone, c, lift=0.006, m="skin", rings=0, step=14.0, cut=2):   # a crisp mark laid on parts, from any outline that doesn't cross itself
        from mathutils.geometry import tessellate_polygon
        O = np.array(O, float); o = []; [o.extend(p + (q - p) * t for t in np.linspace(0, 1, max(1, int(np.linalg.norm(q - p) / (step * 2.4))) + 1)[:-1]) for p, q in zip(O, np.roll(O, -1, 0))]; P = [tuple(p) for p in o]; W = [list(t) for t in tessellate_polygon([[(x, y, 0.0) for x, y in P]])]
        area = lambda t: (P[t[1]][0] - P[t[0]][0]) * (P[t[2]][1] - P[t[0]][1]) - (P[t[2]][0] - P[t[0]][0]) * (P[t[1]][1] - P[t[0]][1]); W = [t if area(t) > 0 else t[::-1] for t in W if abs(area(t)) > 1e-6]
        for _ in range(cut):
            M = {}; R = []
            def half(i, j):
                e = (min(i, j), max(i, j))
                if e not in M: M[e] = len(P); P.append(tuple((np.array(P[i]) + np.array(P[j])) / 2))
                return M[e]
            for a, e, f in W: x, y, z = half(a, e), half(e, f), half(f, a); R += [[a, x, z], [x, e, y], [z, y, f], [x, y, z]]
            W = R
        z = over(tris(on), np.array(P), 0.0); K = len(P); edge = {}
        for t in W:
            for a, e in zip(t, t[1:] + t[:1]): edge[(a, e)] = 1
        rim = [(a, e) for a, e in edge if (e, a) not in edge]; V = np.array([at(x, y, d + lift) for (x, y), d in zip(P, z)] + [at(x, y, d - 0.012) for (x, y), d in zip(P, z)])
        J(n, (V, W + [[K + i for i in t[::-1]] for t in W] + [f for a, e in rim for f in ([e, a, K + a], [e, K + a, K + e])]), bone, c, m)
    oval = lambda x, y, rx, ry, a=0, n=20: [(x + rx * math.cos(t) * math.cos(math.radians(a)) - ry * math.sin(t) * math.sin(math.radians(a)), y + rx * math.cos(t) * math.sin(math.radians(a)) + ry * math.sin(t) * math.cos(math.radians(a))) for t in np.linspace(0, 2 * math.pi, n + 1)[:-1]]
    ribbon = lambda L, w: [(x + w * nx, y + w * ny) for (x, y), (nx, ny) in zip(L, nrm(L))] + [(x - w * nx, y - w * ny) for (x, y), (nx, ny) in list(zip(L, nrm(L)))[::-1]]
    def nrm(L): P = np.array(L, float); t = np.gradient(P, axis=0); t /= np.linalg.norm(t, axis=1)[:, None] + 1e-9; return np.column_stack([-t[:, 1], t[:, 0]])
    sheet = lambda n, P, d, th, c, bone="body", m="skin": J(n, slab([((x - P[0][0]) * KX, (P[0][1] - y) * Q) for x, y in P], np.array(at(P[0][0], P[0][1], d)), unit(*DX), UP, th), bone, c, m)
    def drum(n, x, y, d, o, rs, bone, m="metal", sg=28, cap=6):  # rings one on another, facing o: (radius, colour)
        o = unit(*o); c_ = np.array(at(x, y, d)); [J(f"{n}{i}", lathe(c_ + o * i * 4 * Q, o, [(0, -14 * Q), (r * Q, -14 * Q), (r * Q, 2 * Q), (r * 0.86 * Q, cap * Q), (0, cap * Q)], seg=sg), bone, col, m) for i, (r, col) in enumerate(rs)]
    band = lambda n, x, y, d, o, r, w, bone, c, m="skin", sg=30: J(n, lathe(np.array(at(x, y, d)), unit(*o), [(0, -w * Q), (r * 0.98 * Q, -w * Q), (r * Q, 0), (r * 0.96 * Q, w * Q), (0, w * Q)], seg=sg), bone, c, m)
    P2 = lambda O, soft=2.4: (lambda P: smoothstep(soft, -soft, U.apart(X(P), O))); front = lambda f, z=0.0: (lambda P: f(P) * (P @ N > z)); shade = lambda on, c, f=0.45, z0=0.03, z1=-0.10: b.paint(lambda P: f * smoothstep(z0, z1, P @ N), c, on=on)
    def face(places, half, out, look, lid, lids=None, **kw): b.build(voxel=0.0070, smooth=4, band=0.003, wband=0.034); L_.eyes(b, k, B, [(at(x, y, d), n) for x, y, d, n in places], half, out, look, lid, **{**dict(rimwide=1.18, cut=(0.12, 0.35), shut=1.0, lw=0.26), **kw}); k.export(out_)
    def iris(white, col, pupil=INK, cx=0.0, cy=0.0, r=(0.46, 0.66), p=(0.18, 0.44)):
        def look(u_, v): c = np.tile(srgb(white), (len(u_), 1)); c[np.hypot((u_ - cx) / r[0], (v - cy) / r[1]) < 1] = srgb(col); c[np.hypot((u_ - cx) / p[0], (v - cy) / p[1]) < 1] = srgb(pupil); return c
        return look
    EL("rock", 535, 652, 0.0, 236, 240, 214); [EL(f"kn{i}", x, y, d, rx, ry, 34) for i, (x, y, d, rx, ry) in enumerate(((436, 444, 0.03, 38, 32), (556, 424, 0.03, 46, 28), (366, 500, 0.06, 38, 36), (312, 592, 0.02, 30, 28), (742, 556, 0.04, 34, 34), (768, 644, 0.0, 26, 28), (640, 500, 0.10, 22, 20), (380, 610, 0.15, 22, 20), (650, 440, -0.06, 50, 40), (480, 460, -0.12, 50, 40), (630, 560, -0.155, 58, 40), (430, 640, -0.150, 44, 60), (560, 770, -0.150, 66, 40)))]
    # brow plate and the ridges above it, the rolled lip
    EL("plate", 452, 660, 0.110, 128, 112, 88); [LIM(f"rg{i}", L, R) for i, (L, R) in enumerate((([(452, 500, 0.160), (462, 580, 0.180)], [18, 26]), ([(516, 512, 0.160), (520, 590, 0.170)], [15, 24]), ([(330, 556, 0.110), (380, 600, 0.150)], [12, 20]), ([(312, 620, 0.090), (366, 640, 0.140)], [10, 18])))]
    LIM("lipR", [(650, 620, 0.110), (690, 690, 0.120), (680, 760, 0.140), (610, 792, 0.170)], [44, 56, 54, 32]); LIM("lipL", [(362, 770, 0.120), (400, 842, 0.140), (470, 870, 0.150), (520, 838, 0.170)], [38, 54, 50, 26]); LIM("chin", [(500, 838, 0.150), (560, 830, 0.160), (620, 800, 0.150)], [40, 44, 40])
    on = ["rock", "plate", "lipR", "lipL", "chin"] + [f"rg{i}" for i in range(4)]; mark("mth", [(410, 786), (452, 770), (520, 740), (576, 710), (566, 744), (528, 772), (480, 788), (432, 790)], on, "body", CORAL, 0.008, step=8.0); mark("mth2", [(410, 786), (456, 768), (450, 789), (430, 790)], on, "body", DEEP, 0.012, step=8.0)
    [mark(f"ir{i}", O, on, "body", IRON, l, "metal", step=9.0) for i, (O, l) in enumerate((([(350, 692), (396, 688), (452, 712), (478, 652), (536, 604), (553, 640), (502, 690), (486, 736), (450, 742), (372, 726)], 0.024), ([(570, 640), (574, 602), (622, 574), (627, 610), (592, 656)], 0.018), ([(592, 672), (597, 640), (646, 598), (650, 628), (612, 674)], 0.022), ([(318, 736), (332, 717), (372, 740), (366, 760), (330, 756)], 0.018), ([(328, 764), (350, 757), (385, 768), (380, 781), (344, 779)], 0.022)))]
    # gold
    [RK(f"gd{i}", x, y, d, rx, ry, r, bn, GOLD, 10) for i, (x, y, d, rx, ry, r, bn) in enumerate(((580, 518, 0.150, 34, 32, 26, "body"), (780, 536, 0.040, 20, 20, 22, "armR"), (276, 850, 0.060, 26, 34, 26, "armL"), (402, 906, 0.110, 22, 14, 20, "body"), (752, 664, 0.080, 20, 20, 20, "body"), (976, 548, 0.020, 16, 18, 18, "lowArmR"), (600, 590, -0.190, 30, 34, 20, "body"), (440, 520, -0.150, 28, 28, 20, "body")))]
    # the arms, a great blunt finger and a thumb to each hand
    LIM("aR", [(670, 500, 0.0), (756, 500, 0.0), (820, 530, 0.0)], [50, 42, 54], "armR"); EL("fR", 878, 566, 0.0, 76, 86, 76, "lowArmR"); EL("pR", 960, 604, 0.010, 80, 60, 66, "lowArmR"); LIM("tR", [(890, 626, 0.050), (882, 668, 0.056), (888, 708, 0.056)], [28, 24, 17], "lowArmR"); H_("bR", [(x, y, d) for d in (-0.046, 0.066) for x, y in ((934, 590), (1036, 604), (1044, 626), (1040, 708), (1028, 720), (930, 700), (922, 684))], "lowArmR", MAIN, 3, "shell")
    LIM("aL", [(330, 690, 0.020), (276, 756, 0.030), (240, 810, 0.040)], [48, 42, 54], "armL"); EL("fL", 218, 846, 0.050, 82, 80, 76, "lowArmL"); EL("pL", 182, 946, 0.060, 70, 64, 64, "lowArmL"); LIM("tL", [(238, 950, 0.110), (254, 990, 0.116), (240, 1026, 0.116)], [28, 24, 17], "lowArmL"); H_("bL", [(x, y, d) for d in (0.006, 0.118) for x, y in ((114, 990), (180, 966), (206, 984), (204, 1050), (142, 1097), (124, 1080), (112, 1040))], "lowArmL", MAIN, 3, "shell")
    [SP(f"fl{i}", [(x, y, d), (u_, v, d)], [9, 12], bn, IRON, "metal", 6) for i, (x, y, u_, v, d, bn) in enumerate(((848, 500, 822, 434, 0.030, "lowArmR"), (874, 510, 860, 454, 0.060, "lowArmR"), (900, 540, 892, 486, 0.080, "lowArmR"), (893, 490, 904, 418, 0.0, "lowArmR"), (918, 500, 936, 434, 0.010, "lowArmR"), (944, 526, 968, 462, 0.020, "lowArmR"), (212, 792, 186, 730, 0.050, "lowArmL"), (194, 826, 166, 764, 0.110, "lowArmL"), (176, 806, 120, 770, 0.060, "lowArmL"), (186, 860, 144, 812, 0.120, "lowArmL"), (160, 842, 96, 804, 0.070, "lowArmL"), (150, 880, 80, 847, 0.080, "lowArmL")))]
    # two feet of short blunt toes
    [LIM(bn + "l", [(x, y - 60, d), (x, y, d)], [54, 34], bn) for bn, x, y, d in (("legL", 540, 870, 0.030), ("legR", 700, 820, -0.020))]; [H_(f"to{i}", [(x + a_, y + v, d + e) for a_ in (-22, 22) for v in (-26, 24) for e in (-0.020, 0.024)], bn, MAIN, 3, "shell") for i, (x, y, d, bn) in enumerate(((534, 898, 0.060, "legL"), (584, 888, 0.050, "legL"), (700, 836, 0.030, "legR"), (742, 814, 0.010, "legR")))]
    shade(["rock", "lipL", "lipR", "chin"], SHADE, 0.55, 0.02, -0.14); b.paint(lambda P: 0.45 * smoothstep(700, 930, X(P)[:, 1]), SHADE, on=["rock"]); EYE = [(-1.0, -0.8), (0.1, 0.45), (0.75, 1.0), (1.0, 0.0), (0.4, -0.65), (-0.3, -0.95)]; face([(530, 688, 0.17, N * 0.95 + E * 0.30), (418, 742, 0.17, N * 0.96 - E * 0.25)], (0.0270, 0.0200), EYE, iris(WHITE, INK, INK, -0.30, -0.35, (0.20, 0.36), (0.1, 0.1)), MAIN, lw=0.30, lift=0.012)


if __name__ == "__main__":
    graveleralola(*args())
