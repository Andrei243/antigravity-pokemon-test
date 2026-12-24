# Hisuian Typhlosion sculpted again from nothing, from its two pictures: heavy and round on small feet, a dark cowl and
# back, ghost fire of violet and red streaming from its nape and three will-o'-wisps on its collar.
# Traced in its 3D picture's own pixels, 1120 to the side, each part with a depth toward the viewer.
#   blender --background --factory-startup --python sculpts/typhlosionhisui.py -- <the export's Typhlosion-Hisui.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, slab, ring_band, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
MAIN, INDIGO, VIOLET, RED, INK = "#F5E6A2", "#4B4172", "#CE3CEE", "#FB3232", "#17131A"
B = L_.Short(272, 549, 0.00180, 0.82); Q = B.q / 2; at = lambda x, y, d=0.0: B.at((1120 - x) / 2, y / 2, d); E = -unit(*B.E); DX = -np.array(B.E) * Q; N = B.N; UP = np.array([0, 0, 1.0]); KX = float(np.linalg.norm(DX))


def typhlosionhisui(src, out_):
    k = Kit(src, coat="fur"); b = k.bird = g.Bird(k); SH = {}; X = lambda P: np.array([1120.0, 0.0]) + B.back(P)[0] * np.array([-2.0, 2.0])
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
    LIM("back", [(660, 440, -0.050), (590, 540, -0.070), (548, 680, -0.075), (510, 820, -0.080), (470, 930, -0.080)], [80, 96, 86, 110, 84], "body", INDIGO, 32); LIM("trunk", [(650, 500, 0.0), (632, 570, 0.010), (612, 680, 0.010), (594, 780, 0.0), (586, 850, 0.0)], [74, 92, 94, 122, 138], "body", MAIN, 36); EL("belly", 582, 872, 0.0, 180, 122, 156)
    LIM("neck", [(664, 490, 0.0), (724, 430, 0.0), (790, 410, 0.0)], [76, 80, 82], "head", INDIGO); EL("facep", 802, 456, 0.030, 88, 60, 62, "head", MAIN); LIM("snt", [(840, 458, 0.030), (884, 478, 0.040), (896, 492, 0.040)], [48, 26, 14], "head", MAIN); EL("cowl", 834, 384, 0.0, 84, 50, 74, "head", INDIGO, 22); SP("ear", [(858, 372, 0.030), (874, 340, 0.030), (864, 310, 0.030)], [22, 15, 2], "head", INDIGO, "fur"); SP("ear2", [(810, 364, -0.040), (816, 334, -0.040), (806, 310, -0.040)], [20, 13, 2], "head", INDIGO, "fur"); hd = ["neck", "facep", "snt", "cowl"]
    [SP(f"bg{i}", [(x, y, 0.076), (u_, v, 0.088)], [15, 1.6], "head", INDIGO, "fur", 8) for i, (x, y, u_, v) in enumerate(((730, 396, 750, 424), (764, 392, 786, 424), (796, 390, 806, 420)))]; mark("smk", ribbon([(826, 456), (848, 478), (874, 490), (892, 494)], 1.8), hd, "head", "#8A6A48", 0.006, step=5.0)
    mark("cl", [(640, 440), (650, 520), (694, 588), (720, 593), (744, 578), (790, 520), (740, 470), (700, 440)], ["trunk", "neck"], "body", INDIGO, 0.008, cut=3); [(EJ(f"ws{i}", x, y, d, r, r, r * 0.8, "body", VIOLET, "glow", sub=3), SP(f"wt{i}", [(x + 6, y - r * 0.5, d), (u_, v, d)], [r * 0.6, 1.6], "body", VIOLET, "glow", 8), EJ(f"wr{i}", x - 2, y + 4, d + 0.018, r * 0.56, r * 0.6, r * 0.5, "body", RED, "glow", sub=3)) for i, (x, y, d, r, u_, v) in enumerate(((683, 512, 0.110, 26, 708, 474), (720, 560, 0.116, 28, 744, 511), (766, 550, 0.080, 23, 793, 514)))]
    # ghost fire
    G_ = (([(690, 370, 0.0), (694, 260, 0.0), (650, 184, 0.0), (556, 148, 0.0)], [44, 36, 20, 1.8]), ([(660, 360, 0.030), (606, 236, 0.030), (524, 204, 0.030), (528, 160, 0.030), (436, 182, 0.030)], [50, 38, 20, 13, 1.8]), ([(640, 370, 0.050), (560, 272, 0.050), (478, 262, 0.050), (421, 204, 0.050)], [54, 38, 18, 1.8]), ([(640, 390, 0.060), (540, 312, 0.060), (450, 304, 0.060), (366, 272, 0.060)], [54, 36, 17, 1.8]), ([(650, 400, 0.030), (540, 350, 0.030), (470, 344, 0.030), (420, 331, 0.030)], [48, 27, 12, 1.8]), ([(660, 430, 0.040), (596, 400, 0.040), (560, 404, 0.040), (494, 372, 0.040)], [44, 27, 15, 1.8]), ([(740, 350, -0.020), (762, 256, -0.020), (742, 200, -0.020), (686, 145, -0.020)], [36, 25, 15, 1.8]), ([(640, 360, -0.060), (570, 250, -0.070), (600, 190, -0.070), (560, 170, -0.070)], [50, 34, 17, 1.8]), ([(660, 400, -0.070), (560, 330, -0.080), (500, 300, -0.080)], [50, 34, 1.8]))
    [SP(f"gf{i}", L, R, "flame", VIOLET, "glow", 14) for i, (L, R) in enumerate(G_)]; [SP(f"gr{i}", [(p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t, p[2] + 0.034 * (1 - t * 0.35)) for p, q, t in ((L[0], L[1], 0.0), (L[0], L[1], 0.55), (L[0], L[1], 1.05))], [R[0] * 0.72, R[1] * 0.74, 1.8], "flame", RED, "glow", 12) for i, (L, R) in enumerate(G_[:7])]; EJ("gn", 640, 430, 0.060, 40, 30, 34, "flame", RED, "glow", 25)
    # arms, legs, tail
    LIM("aR", [(610, 520, 0.070), (536, 600, 0.110), (474, 660, 0.120)], [56, 40, 23], "armR"); [SP(f"cR{i}", [(476, 660, d), (u_, v, d + 0.006)], [12, 2], "armR", MAIN) for i, (u_, v, d) in enumerate(((418, 684, 0.120), (430, 692, 0.130), (446, 692, 0.136), (466, 690, 0.130)))]; LIM("aL", [(720, 596, 0.0), (796, 624, 0.020), (874, 594, 0.030)], [38, 28, 20], "armL"); [SP(f"cL{i}", [(876, 590, d), (u_, v, d)], [11, 2], "armL", MAIN) for i, (u_, v, d) in enumerate(((916, 572, 0.030), (920, 586, 0.040), (916, 600, 0.030)))]
    LIM("lR", [(450, 940, 0.020), (434, 1010, 0.040), (420, 1074, 0.060)], [66, 28, 17], "legR"); [SP(f"tR{i}", [(420, 1072, 0.060 + 0.012 * i), (400 + 14 * i, 1096, 0.080 + 0.014 * i)], [9, 2], "legR", MAIN) for i in range(3)]; LIM("lL", [(700, 930, 0.0), (694, 984, 0.010), (742, 1016, 0.030)], [70, 26, 13], "legL"); [SP(f"tL{i}", [(742, 1014, 0.030 + 0.012 * i), (762 - 8 * i, 1026, 0.040 + 0.020 * i)], [9, 2], "legL", MAIN) for i in range(3)]
    SP("tail", [(470, 950, -0.090), (370, 1000, -0.110), (270, 992, -0.110), (193, 1041, -0.110)], [56, 36, 24, 2], "tail", INDIGO, "fur"); [SP(f"tt{i}", [(x, y, -0.104), (u_, v, -0.104)], [18, 1.8], "tail", INDIGO, "fur", 8) for i, (x, y, u_, v) in enumerate(((352, 984, 330, 938), (350, 1010, 344, 1043)))]
    shade(["trunk", "belly"], "#C9B574", 0.35); EYE = [(-1.0, 0.75), (-0.2, 0.5), (0.8, -0.1), (1.0, -0.8), (0.3, -0.7), (-0.6, -0.1)]; face([(852, 438, 0.090, N * 0.96 + E * 0.24)], (0.0205, 0.0115), EYE, iris("#F8F4EC", "#C83028", INK, 0.2, -0.05, (0.34, 0.8), (0.12, 0.34)), MAIN, lw=0.30, lift=0.012)


if __name__ == "__main__":
    typhlosionhisui(*args())
