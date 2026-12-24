# Gigantamax Charizard sculpted again from nothing, from its two pictures: a mountain of a dragon on two great feet, its
# wings and collar turned to fire, a glowing belly and a furnace in its mouth.
# Traced in its 3D picture's own pixels, 1120 to the side, each part with a depth toward the viewer.
#   blender --background --factory-startup --python sculpts/charizardgmax.py -- <the export's Charizard-Gmax.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, slab, ring_band, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
MAIN, BROWN, WHITE, YEL, FLAME, ORANGE, CLAW, LILAC, CLOUD, INK = "#EA7A16", "#7C3E0C", "#F6E4E8", "#F4D818", "#FFE61C", "#FFA012", "#F6E6E4", "#9A92BC", "#E0204C", "#17131A"
B = L_.Short(230, 549, 0.00210, 0.80); Q = B.q / 2; at = lambda x, y, d=0.0: B.at((1120 - x) / 2, y / 2, d * 1.10); E = -unit(*B.E); DX = -np.array(B.E) * Q; N = B.N; UP = np.array([0, 0, 1.0]); KX = float(np.linalg.norm(DX))


def charizardgmax(src, out_):
    k = Kit(src, coat="scales"); b = k.bird = g.Bird(k); SH = {}; X = lambda P: np.array([1120.0, 0.0]) + B.back(P)[0] * np.array([-2.0, 2.0])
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
            V, F = SH[n]; V = np.array(V); p = np.column_stack([X(V), V @ N / 1.10]); R += [p[[f[0], f[i], f[i + 1]]] for f in F for i in range(1, len(f) - 1)]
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
    def face(places, half, out, look, lid, lids=None, **kw): b.build(voxel=0.0086, smooth=4, band=0.003, wband=0.034); L_.eyes(b, k, B, [(at(x, y, d), n) for x, y, d, n in places], half, out, look, lid, **{**dict(rimwide=1.18, cut=(0.12, 0.35), shut=1.0, lw=0.26), **kw}); k.export(out_)
    def iris(white, col, pupil=INK, cx=0.0, cy=0.0, r=(0.46, 0.66), p=(0.18, 0.44)):
        def look(u_, v): c = np.tile(srgb(white), (len(u_), 1)); c[np.hypot((u_ - cx) / r[0], (v - cy) / r[1]) < 1] = srgb(col); c[np.hypot((u_ - cx) / p[0], (v - cy) / p[1]) < 1] = srgb(pupil); return c
        return look
    LIM("trunk", [(700, 500, 0.0), (760, 600, 0.0), (800, 700, 0.0), (806, 760, 0.0)], [128, 160, 172, 160], "body", MAIN, 38); EL("shd", 640, 442, 0.0, 170, 66, 130, "body", BROWN); EL("shd2", 850, 470, -0.020, 70, 60, 100, "body", BROWN); mark("bel", [(790, 520), (812, 494), (870, 484), (920, 492), (956, 590), (974, 700), (960, 840), (890, 896), (690, 922), (706, 800), (704, 660), (734, 620), (730, 570), (764, 556)], ["trunk", "shd2"], "body", WHITE, 0.008, "glow", cut=3)
    [mark(f"dm{i}", O, ["trunk", "bel"], "body", YEL, 0.014, "glow", step=7.0) for i, O in enumerate(([(866, 700), (890, 684), (898, 720), (880, 742), (862, 730)], [(944, 702), (960, 700), (950, 744), (930, 756)], [(830, 780), (866, 754), (890, 776), (864, 822), (834, 812)], [(910, 776), (926, 790), (912, 816), (894, 812)], [(878, 824), (888, 820), (886, 842), (864, 846)], [(740, 758), (790, 756), (824, 802), (780, 806)], [(756, 848), (792, 834), (820, 852), (790, 866)], [(916, 706), (932, 654), (944, 700), (926, 740)]))]; [mark(f"dn{i}", O, ["trunk", "bel"], "body", WHITE, 0.019, "glow", step=7.0) for i, O in enumerate(([(752, 764), (786, 762), (812, 796), (784, 799)], [(766, 848), (792, 841), (810, 852), (790, 859)], [(923, 704), (932, 672), (938, 700), (927, 726)]))]
    # neck and roaring head
    LIM("neck", [(858, 490, 0.0), (800, 390, 0.0), (726, 300, 0.0), (692, 230, 0.0), (706, 160, 0.0)], [66, 52, 38, 35, 36], "head", BROWN); EL("skull", 724, 130, 0.0, 48, 36, 38, "head", BROWN); LIM("snt", [(744, 112, 0.0), (784, 86, 0.0), (800, 84, 0.0)], [28, 20, 16], "head", BROWN); LIM("jaw", [(724, 170, 0.0), (776, 190, 0.0), (814, 184, 0.0)], [24, 13, 6], "head", BROWN); EJ("fur", 754, 148, 0.0, 30, 28, 28, "head", "#FFF080", "glow"); EJ("fur2", 780, 118, 0.0, 20, 22, 20, "head", "#C84A20"); [SP(f"tt{i}", [(x, y, d), (u_, v, d)], [6, 1.2], "head", WHITE) for i, (x, y, d, u_, v) in enumerate(((800, 96, 0.012, 802, 112), (784, 104, 0.018, 786, 118), (806, 178, 0.006, 808, 166)))]; SP("hr", [(700, 130, 0.020), (636, 156, 0.030)], [18, 2], "head", BROWN, "scales"); SP("hr2", [(700, 130, -0.030), (650, 134, -0.040)], [16, 2], "head", BROWN, "scales")
    fl = lambda n, L, R, bn, c=FLAME: SP(n, L, R, bn, c, "glow", 16)
    fl("hf0", [(676, 150, 0.030), (610, 166, 0.030), (550, 172, 0.030)], [14, 12, 1.8], "head"); fl("hf1", [(676, 162, 0.0), (630, 180, 0.0), (590, 186, 0.0)], [13, 12, 1.8], "head", ORANGE); fl("hf2", [(660, 146, -0.020), (610, 144, -0.020), (580, 146, -0.020)], [12, 10, 1.8], "head")
    # wings of fire
    [fl(f"wa{i}", L, R, "wingR", c) for i, (L, R, c) in enumerate((([(560, 430, -0.090), (450, 340, -0.110), (396, 240, -0.120), (290, 210, -0.120), (160, 270, -0.120), (12, 243, -0.120)], [54, 92, 92, 78, 46, 2], FLAME), ([(410, 230, -0.130), (370, 130, -0.130), (240, 116, -0.130), (130, 97, -0.130)], [80, 58, 28, 2], FLAME), ([(330, 120, -0.120), (262, 76, -0.120), (232, 33, -0.120)], [34, 18, 1.8], FLAME), ([(470, 350, -0.130), (530, 250, -0.140), (508, 150, -0.140), (435, 102, -0.140)], [80, 52, 40, 2], FLAME), ([(500, 370, -0.150), (440, 280, -0.170), (350, 260, -0.170), (170, 322, -0.160)], [80, 74, 50, 2], ORANGE), ([(300, 250, -0.110), (220, 296, -0.110), (190, 322, -0.110)], [40, 20, 1.8], FLAME), ([(420, 300, -0.060), (400, 220, -0.050), (320, 190, -0.050), (220, 230, -0.060)], [34, 34, 24, 2], ORANGE), ([(500, 340, -0.070), (530, 270, -0.080), (520, 200, -0.090)], [26, 20, 2], ORANGE)))]
    [fl(f"wb{i}", L, R, "wingL", c) for i, (L, R, c) in enumerate((([(860, 420, -0.110), (940, 366, -0.130), (1010, 400, -0.140), (1089, 411, -0.140)], [46, 46, 34, 2], FLAME), ([(900, 370, -0.130), (940, 326, -0.140), (962, 334, -0.140)], [36, 18, 2], ORANGE), ([(890, 430, -0.120), (930, 450, -0.130), (926, 490, -0.130)], [46, 28, 2], FLAME), ([(840, 380, -0.100), (806, 330, -0.100), (808, 294, -0.100)], [34, 18, 2], FLAME), ([(960, 370, -0.150), (1020, 360, -0.160), (1050, 346, -0.160)], [32, 18, 2], ORANGE)))]
    [fl(f"co{i}", [(x, y, d), ((x + u_) / 2 + 10, (y + v) / 2, d), (u_, v, d)], [r, r * 0.62, 1.8], "body", c) for i, (x, y, d, u_, v, r, c) in enumerate(((620, 390, 0.030, 584, 264, 34, FLAME), (668, 392, 0.050, 650, 258, 38, ORANGE), (720, 396, 0.060, 726, 292, 38, FLAME), (770, 410, 0.070, 790, 340, 30, ORANGE), (580, 400, -0.040, 548, 310, 40, FLAME), (700, 400, -0.110, 690, 320, 46, FLAME)))]
    # arms
    LIM("aR", [(640, 470, 0.120), (560, 510, 0.200), (496, 560, 0.220)], [66, 62, 46], "armR"); EL("aRb", 486, 540, 0.190, 44, 50, 46, "armR", BROWN); EL("aRc", 610, 460, 0.140, 80, 40, 60, "armR", BROWN); [(SP(f"cR{i}", [(x, y, d), ((x + u_) / 2 + 4, (y + v) / 2, d + 0.012), (u_, v, d + 0.012)], [23, 17, 2], "armR", CLAW), SP(f"cq{i}", [(x + 2, y - 6, d + 0.016), ((x + u_) / 2 + 4, (y + v) / 2 - 8, d + 0.024)], [16, 3], "armR", LILAC)) for i, (x, y, d, u_, v) in enumerate(((476, 590, 0.240, 521, 652), (592, 498, 0.270, 611, 587), (662, 520, 0.250, 667, 605)))]
    LIM("aL", [(900, 530, -0.080), (980, 566, -0.080), (1036, 556, -0.080)], [44, 27, 27], "armL", BROWN); [SP(f"cL{i}", [(x, y, -0.060), (u_, v, -0.056)], [13, 1.8], "armL", CLAW) for i, (x, y, u_, v) in enumerate(((1000, 576, 1026, 613), (1046, 572, 1062, 618), (1056, 556, 1089, 594)))]
    # legs
    EL("thR", 600, 742, 0.110, 128, 150, 130, "legR"); mark("ths", [(470, 760), (478, 690), (540, 630), (620, 620), (676, 650), (672, 720), (620, 790), (540, 800)], ["thR"], "legR", BROWN, 0.006, cut=3); LIM("shR", [(596, 860, 0.110), (580, 940, 0.120)], [88, 80], "legR", BROWN); EL("ftR", 556, 984, 0.160, 124, 46, 90, "legR"); [(SP(f"tR{i}", [(x, y, d), ((x + u_) / 2 - 4, (y + v) / 2 - 6, d + 0.030), (u_, v, d + 0.040)], [33, 25, 2], "legR", CLAW), SP(f"tq{i}", [(x + 4, y - 8, d + 0.034), ((x + u_) / 2 + 6, (y + v) / 2 - 14, d + 0.054)], [20, 3], "legR", LILAC)) for i, (x, y, d, u_, v) in enumerate(((426, 992, 0.180, 354, 1056), (506, 1008, 0.210, 450, 1098), (606, 1012, 0.200, 590, 1098)))]
    EL("thL", 948, 800, -0.080, 82, 104, 96, "legL", BROWN); LIM("shL", [(870, 890, -0.040), (920, 936, -0.040), (980, 956, -0.040)], [60, 40, 27], "legL"); [SP(f"tL{i}", [(x, y, d), (u_, v, d + 0.010)], [15, 1.8], "legL", CLAW) for i, (x, y, d, u_, v) in enumerate(((976, 966, -0.020, 1025, 987), (990, 954, -0.030, 1060, 972), (990, 940, -0.050, 1072, 957)))]
    # tail and its fire
    LIM("tail", [(600, 820, -0.120), (440, 800, -0.140), (330, 720, -0.140), (312, 620, -0.140), (346, 530, -0.140)], [96, 92, 60, 46, 34], "tail"); mark("tlb", [(352, 530), (374, 540), (366, 620), (380, 690), (470, 734), (470, 790), (380, 770), (326, 700), (318, 610)], ["tail"], "tail", BROWN, 0.006, cut=3); [fl(f"tf{i}", L, R, "flame", c) for i, (L, R, c) in enumerate((([(350, 540, -0.140), (306, 440, -0.140), (278, 370, -0.140), (296, 312, -0.140), (270, 280, -0.140)], [36, 50, 27, 24, 2], FLAME), ([(300, 480, -0.130), (240, 460, -0.130), (212, 418, -0.130)], [32, 18, 2], ORANGE), ([(330, 480, -0.150), (360, 440, -0.150), (372, 404, -0.150)], [36, 18, 2], ORANGE), ([(340, 530, -0.110), (320, 470, -0.090), (300, 410, -0.096)], [22, 22, 2], ORANGE)))]
    for i, (x, y, r, d) in enumerate(((350, 446, 19, -0.06), (378, 440, 14, -0.05), (400, 452, 10, -0.05), (404, 476, 6, -0.05), (228, 510, 16, -0.08), (222, 486, 12, -0.08), (236, 466, 9, -0.08), (252, 456, 6, -0.08))): EJ(f"cd{i}", x, y, d, r, r, r, "tail", CLOUD, "glow", sub=3)
    EYE = [(-1.0, 0.9), (-0.1, 0.5), (0.9, -0.2), (0.8, -0.8), (-0.4, -0.7)]; face([(728, 114, 0.070, N * 0.98 + E * 0.05)], (0.0170, 0.0110), EYE, iris("#FFE04A", "#FFE04A", INK, 0.0, 0.0, (0.5, 0.8), (0.16, 0.5)), BROWN, lw=0.28, lift=0.008)


if __name__ == "__main__":
    charizardgmax(*args())
