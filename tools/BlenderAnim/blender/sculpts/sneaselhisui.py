# Hisuian Sneasel sculpted again from nothing, from its two pictures: striding on long feet with one fist flung out, a
# violet plume for an ear, a purple mask with a gold gem between lashed eyes.
# Traced in its 3D picture's own pixels, 1120 to the side, each part with a depth toward the viewer.
#   blender --background --factory-startup --python sculpts/sneaselhisui.py -- <the export's Sneasel-Hisui.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, slab, ring_band, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
MAIN, MASK, PURPLE, VIOLET, GOLD, WHITE, INK = "#CDC9DE", "#7C74AE", "#7A5AA8", "#B692FA", "#F8C832", "#FFFFFF", "#17131A"
B = L_.Short(300, 549, 0.00200, 0.80); Q = B.q / 2; at = lambda x, y, d=0.0: B.at(x / 2, y / 2, d); E = unit(*B.E); DX = np.array(B.E) * Q; N = B.N; UP = np.array([0, 0, 1.0]); KX = float(np.linalg.norm(DX))


def sneaselhisui(src, out_):
    k = Kit(src, coat="fur"); b = k.bird = g.Bird(k); SH = {}; X = lambda P: B.back(P)[0] * 2.0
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
    def face(places, half, out, look, lid, lids=None, **kw): b.build(voxel=0.0076, smooth=4, band=0.003, wband=0.034); L_.eyes(b, k, B, [(at(x, y, d), n) for x, y, d, n in places], half, out, look, lid, **{**dict(rimwide=1.18, cut=(0.12, 0.35), shut=1.0, lw=0.26), **kw}); k.export(out_)
    def iris(white, col, pupil=INK, cx=0.0, cy=0.0, r=(0.46, 0.66), p=(0.18, 0.44)):
        def look(u_, v): c = np.tile(srgb(white), (len(u_), 1)); c[np.hypot((u_ - cx) / r[0], (v - cy) / r[1]) < 1] = srgb(col); c[np.hypot((u_ - cx) / p[0], (v - cy) / p[1]) < 1] = srgb(pupil); return c
        return look
    EL("skull", 645, 510, 0.030, 182, 156, 158, "head", MAIN, 0, 6); LIM("eaL", [(530, 430, 0.030), (500, 380, 0.030), (484, 336, 0.030)], [70, 36, 7], "head"); SP("eaR", [(764, 420, 0.010), (766, 320, 0.0), (782, 226, 0.0), (793, 138, 0.0)], [28, 50, 38, 2], "earR", VIOLET, "fur"); mark("vn", ribbon([(756, 340), (758, 280), (768, 222)], 2), ["eaR"], "earR", PURPLE, 0.005); [SP(f"et{i}", [(x, y, 0.040), (u_, v, 0.052)], [r, 1.8], "earR", MAIN, "fur", 8) for i, (x, y, u_, v, r) in enumerate(((752, 430, 764, 338, 26), (738, 424, 728, 392, 20), (776, 430, 790, 372, 20)))]
    hd = ["skull"]; mark("msk", [(604, 596), (584, 520), (640, 502), (622, 476), (655, 463), (645, 436), (674, 417), (710, 424), (726, 454), (754, 462), (756, 490), (790, 488), (802, 540), (784, 612), (722, 654), (650, 652), (628, 624)], hd, "head", MASK, 0.007, step=9.0, cut=3); mark("gem", oval(706, 497, 15, 44, -12), hd, "head", GOLD, 0.020, "shell", step=7.0); mark("mth", ribbon([(642, 612), (680, 626), (720, 624), (774, 604)], 2.4), hd, "head", "#4A3C78", 0.012, step=6.0); mark("nos", oval(722, 601, 9, 5), hd, "head", INK, 0.012, step=4.0); mark("fng", [(748, 614), (762, 610), (757, 626)], hd, "head", WHITE, 0.014, step=4.0)
    LIM("trunk", [(640, 640, 0.0), (640, 720, 0.0), (590, 810, 0.0), (566, 880, 0.0)], [58, 66, 104, 82], "body", MAIN, 32); mark("chs", [(560, 672), (700, 660), (716, 750), (682, 746), (660, 808), (620, 800), (594, 762), (612, 734), (560, 716)], ["trunk"], "body", MASK, 0.008, step=9.0, cut=3); mark("gm2", oval(655, 756, 12, 38, 18), ["trunk"], "body", GOLD, 0.018, "shell", step=7.0)
    LIM("aL", [(600, 694, 0.040), (450, 706, 0.060), (344, 756, 0.080), (240, 800, 0.090)], [32, 34, 44, 54], "armL"); EL("pL", 196, 792, 0.094, 72, 56, 54, "armL", PURPLE); EL("pL2", 222, 856, 0.080, 58, 46, 48, "armL", PURPLE); SP("hkL", [(146, 786, 0.094), (144, 734, 0.096), (180, 699, 0.096)], [22, 19, 2], "armL", PURPLE); b.paint(P2([(90, 660), (180, 748), (250, 745), (318, 726), (330, 746), (286, 772), (290, 816), (345, 788), (358, 802), (290, 872), (270, 930), (90, 930)], 3), PURPLE, on=["aL", "pL", "pL2"])
    LIM("aR", [(690, 694, 0.0), (744, 790, 0.020), (776, 812, 0.040), (850, 744, 0.060), (900, 668, 0.070)], [34, 38, 36, 44, 54], "armR"); EL("pR", 930, 640, 0.070, 62, 58, 52, "armR", PURPLE); SP("hkR", [(886, 616, 0.080), (826, 598, 0.094), (778, 629, 0.120)], [32, 20, 2], "armR", PURPLE); b.paint(P2([(740, 560), (1020, 560), (1020, 710), (862, 802), (884, 744), (830, 782), (826, 764), (842, 738), (812, 706), (830, 640)], 3), PURPLE, on=["aR", "pR"])
    # a long foot forward, the other leg behind
    LIM("lR", [(536, 870, 0.030), (516, 950, 0.050), (540, 1020, 0.060)], [54, 34, 32], "legR"); EL("fR", 580, 1034, 0.080, 100, 52, 50, "legR", MAIN, -18); [EJ(f"tR{i}", x, y, d, 34, 13, 17, "legR", "#EEEAF4", "skin", -14) for i, (x, y, d) in enumerate(((636, 976, 0.100), (640, 990, 0.130)))]
    LIM("lL", [(540, 890, -0.050), (440, 908, -0.080), (408, 966, -0.090), (404, 1020, -0.080)], [48, 36, 44, 32], "legL"); [SP(f"tL{i}", [(x, 1024, d), (u_, 1080, d)], [20, 5], "legL", "#EEEAF4") for i, (x, u_, d) in enumerate(((392, 398, -0.070), (418, 424, -0.080)))]
    [SP(f"tl{i}", [(490, 790, -0.090), ((490 + u_) / 2, (780 + v) / 2, -0.130), (u_, v, -0.140)], [18, r, 2], "tail", VIOLET, "fur", 9) for i, (u_, v, r) in enumerate(((302, 522, 34), (402, 528, 34), (275, 634, 28), (380, 770, 24)))]
    EYE = [(-1.0, -0.15), (-0.2, 0.42), (0.9, 0.95), (0.97, 0.1), (0.65, -0.7), (0.0, -1.0), (-0.6, -0.65)]; face([(784, 540, 0.110, N * 0.72 + E * 0.70), (614, 562, 0.170, N * 0.98 - E * 0.14)], (0.0560, 0.0420), EYE, iris(WHITE, "#E83852", INK, 0.05, 0.0, (0.24, 0.66), (0.10, 0.36)), MASK, lw=0.26, lift=0.012)


if __name__ == "__main__":
    sneaselhisui(*args())
