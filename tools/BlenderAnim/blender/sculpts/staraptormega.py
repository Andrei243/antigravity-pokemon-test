# Mega Staraptor sculpted again from nothing, from its two pictures: talons first out of a stoop, dark wings flung up,
# a red forelock curling past its beak, yellow bars on arm and tail.
# Traced in its 3D picture's own pixels, 1120 to the side, each part with a depth toward the viewer.
#   blender --background --factory-startup --python sculpts/staraptormega.py -- <the export's Staraptor-Mega.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, slab, ring_band, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
MAIN, WHITE, DARK, DARK2, ORANGE, YELLOW, GOLD, CLAW, INK = "#AEA29E", "#F5F3F1", "#4A4038", "#5C5148", "#F86434", "#F2D86C", "#F2A616", "#3C4440", "#17131A"
B = L_.Short(215, 549, 0.00200, 0.72); Q = B.q / 2; at = lambda x, y, d=0.0: B.at(x / 2, y / 2, d); E = unit(*B.E); DX = np.array(B.E) * Q; N = B.N; UP = np.array([0, 0, 1.0]); KX = float(np.linalg.norm(DX))


def staraptormega(src, out_):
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
    LIM("trunk", [(396, 560, 0.0), (372, 650, 0.0), (380, 750, 0.0), (420, 850, 0.0), (450, 910, -0.010)], [82, 118, 134, 112, 66], "body", MAIN, 34); EL("bib", 334, 640, 0.040, 74, 76, 78, "body", WHITE); on = ["trunk", "bib"]; mark("brs", [(238, 752), (290, 742), (330, 700), (352, 740), (404, 762), (384, 790), (404, 800), (380, 836), (394, 842), (356, 886), (306, 862), (276, 836), (292, 830), (250, 800), (270, 796)], on, "body", WHITE, 0.008, step=9.0); [SP(f"cf{i}", [(x, y, d), (u_, v, d + 0.010)], [r, 1.6], "body", c, "fur", 8) for i, (x, y, d, u_, v, r, c) in enumerate(((300, 650, 0.130, 274, 728, 24, WHITE), (340, 640, 0.150, 346, 700, 24, WHITE), (376, 630, 0.130, 392, 690, 22, WHITE), (290, 680, 0.120, 282, 790, 26, MAIN), (330, 670, 0.140, 350, 752, 24, MAIN), (380, 660, 0.130, 406, 746, 26, MAIN), (270, 640, 0.110, 230, 744, 22, MAIN)))]
    # head, crests, beak and forelock
    EL("skull", 384, 530, 0.020, 96, 80, 84, "head"); hd = ["skull", "bib", "trunk"]; EL("chk", 372, 590, 0.050, 72, 44, 70, "head", WHITE); SP("swp", [(396, 588, 0.090), (460, 560, 0.080), (526, 484, 0.060)], [26, 20, 1.8], "head", WHITE, "fur"); SP("swp2", [(400, 550, 0.090), (460, 528, 0.080), (524, 484, 0.064)], [18, 13, 1.6], "head", MAIN, "fur"); [SP(f"cr{i}", L, R, "head", MAIN, "fur") for i, (L, R) in enumerate((([(410, 500, 0.0), (440, 450, 0.0), (420, 380, 0.0), (368, 326, 0.0)], [36, 26, 16, 1.8]), ([(380, 480, 0.030), (396, 430, 0.030), (340, 384, 0.030)], [30, 17, 1.6]), ([(430, 510, -0.02), (456, 450, -0.02), (450, 398, -0.02)], [26, 13, 1.6])))]
    [SP(f"fk{i}", L, R, "head", ORANGE, "fur") for i, (L, R) in enumerate((([(352, 492, 0.100), (280, 488, 0.130), (204, 530, 0.140), (166, 604, 0.140), (196, 692, 0.140)], [16, 36, 46, 34, 1.8]), ([(280, 486, 0.140), (362, 475, 0.130)], [20, 1.8]), ([(230, 500, 0.140), (306, 459, 0.130)], [20, 1.8]), ([(262, 560, 0.150), (290, 534, 0.150), (348, 522, 0.140)], [16, 13, 1.6]), ([(262, 540, 0.150), (246, 588, 0.150), (264, 634, 0.150)], [17, 10, 1.6]), ([(420, 610, 0.090), (440, 670, 0.090), (455, 738, 0.080)], [13, 18, 1.8]), ([(424, 620, 0.070), (462, 632, 0.060)], [12, 1.6]), ([(262, 660, 0.080), (212, 718, 0.080)], [14, 1.6])))]
    SP("bkU", [(366, 580, 0.110), (326, 580, 0.134), (300, 598, 0.140)], [23, 19, 5], "head", GOLD); SP("bkL", [(356, 594, 0.110), (326, 606, 0.126)], [16, 6], "head", GOLD); SP("bkT", [(326, 574, 0.146), (304, 572, 0.150), (288, 590, 0.148)], [13, 13, 2], "head", CLAW); SP("brw", [(306, 556, 0.128), (360, 544, 0.124), (424, 548, 0.090)], [5, 14, 7], "head", MAIN, "fur")
    # wings
    sheet("wR", [(490, 722), (560, 630), (640, 520), (690, 400), (700, 300), (740, 220), (840, 110), (980, 24), (984, 40), (935, 142), (870, 174), (912, 176), (835, 270), (930, 225), (1008, 222), (960, 300), (870, 358), (972, 368), (930, 425), (870, 452), (945, 470), (880, 525), (770, 550), (858, 608), (800, 628), (716, 622), (782, 690), (690, 695), (728, 738), (640, 728), (665, 792), (590, 760), (612, 818), (540, 780)], -0.050, 0.018, DARK, "wingR")
    [EJ(f"fe{i}", (x + u_) / 2, (y + v) / 2, -0.034, math.hypot(u_ - x, v - y) / 2, r, 9, "wingR", DARK2, "fur", math.degrees(math.atan2(v - y, u_ - x)), 3) for i, (x, y, u_, v, r) in enumerate(((700, 400, 822, 218, 28), (690, 480, 850, 334, 30), (670, 530, 800, 456, 30), (640, 600, 740, 560, 28), (590, 660, 630, 700, 26), (540, 700, 580, 744, 24)))]
    LIM("aR", [(470, 690, 0.0), (556, 580, -0.010), (626, 460, -0.020), (668, 340, -0.020)], [54, 36, 30, 34], "wingR"); [SP(f"tp{i}", [(x, y, -0.014), (u_, v, -0.014)], [r, 1.8], "wingR", MAIN, "fur", 8) for i, (x, y, u_, v, r) in enumerate(((676, 340, 714, 232, 30), (650, 350, 646, 272, 20), (680, 380, 732, 350, 20)))]; [mark(f"yb{i}", O, ["aR"], "wingR", YELLOW, 0.007, step=8.0) for i, O in enumerate(([(518, 584), (552, 548), (562, 588), (540, 614)], [(584, 508), (610, 476), (624, 510), (606, 542)], [(612, 394), (652, 398), (658, 452), (630, 424)]))]
    sheet("wL", [(250, 500), (180, 440), (130, 390), (126, 260), (145, 272), (143, 232), (175, 184), (193, 240), (195, 380), (240, 325), (263, 316), (262, 380), (240, 450), (300, 430), (300, 450)], -0.110, 0.018, DARK, "wingL"); LIM("aL", [(320, 650, -0.060), (236, 580, -0.090), (190, 490, -0.096), (164, 420, -0.096)], [50, 32, 31, 34], "wingL"); [SP(f"tq{i}", [(x, y, -0.090), (u_, v, -0.090)], [r, 1.8], "wingL", MAIN, "fur", 8) for i, (x, y, u_, v, r) in enumerate(((150, 420, 112, 374, 20), (166, 420, 154, 354, 22), (190, 430, 214, 394, 18)))]; [mark(f"yc{i}", O, ["aL"], "wingL", YELLOW, 0.007, step=8.0) for i, O in enumerate(([(148, 484), (180, 498), (212, 474), (214, 500), (170, 520)], [(216, 604), (250, 606), (270, 596), (264, 616), (226, 626)]))]
    # tail
    [SP(f"tk{i}", [(x, y, -0.080), ((x + u_) / 2, (y + v) / 2, -0.110), (u_, v, -0.110)], [26, r, 4], "tail", DARK, "fur", 8) for i, (x, y, u_, v, r) in enumerate(((470, 920, 660, 1066, 30), (520, 900, 700, 1040, 30), (450, 930, 572, 1036, 26), (430, 930, 454, 1066, 20), (410, 930, 392, 1088, 20)))]; [SP(f"tg{i}", L, R, "tail", MAIN, "fur") for i, (L, R) in enumerate((([(490, 810, -0.060), (610, 910, -0.080), (740, 1000, -0.080), (822, 1077, -0.080)], [44, 38, 24, 1.8]), ([(560, 870, -0.090), (700, 950, -0.100), (800, 1000, -0.100), (888, 1034, -0.100)], [34, 24, 15, 1.8]), ([(600, 890, -0.110), (720, 940, -0.120), (800, 962, -0.120), (890, 962, -0.120)], [28, 20, 12, 1.8]), ([(480, 900, -0.080), (560, 960, -0.100), (640, 1020, -0.100)], [34, 30, 12])))]
    [mark(f"ye{i}", O, ["tg0", "tg1", "tg2"], "tail", YELLOW, 0.006, step=7.0) for i, O in enumerate(([(634, 930), (668, 938), (650, 904), (682, 924), (694, 964), (664, 956)], [(704, 996), (734, 1004), (722, 978), (748, 994), (764, 1024), (736, 1020)], [(720, 958), (752, 962), (738, 938), (764, 954), (780, 984), (752, 976)]))]
    # talons
    LIM("shR", [(450, 880, 0.040), (462, 910, 0.050)], [48, 34], "legR"); SP("lgL", [(400, 880, 0.060), (376, 960, 0.080), (338, 996, 0.100)], [34, 24, 22], "legL", GOLD); [EJ(f"kR{i}", x, y, d, 25, 27, 24, "legR", GOLD, "scales", sub=3) for i, (x, y, d) in enumerate(((370, 926, 0.120), (406, 920, 0.140), (446, 924, 0.140), (478, 936, 0.100)))]; SP("hkR", [(476, 940, 0.090), (464, 990, 0.090), (452, 1010, 0.100)], [25, 18, 14], "legR", GOLD); [SP(f"cR{i}", L, [16, 14, 2], "legR", CLAW) for i, L in enumerate(([(362, 940, 0.140), (368, 978, 0.150), (388, 1006, 0.150)], [(398, 940, 0.160), (396, 984, 0.170), (408, 1022, 0.170)], [(426, 942, 0.160), (416, 976, 0.170), (416, 1006, 0.170)], [(456, 1008, 0.110), (440, 1026, 0.120), (410, 1014, 0.120)]))]
    [EJ(f"kL{i}", x, y, d, 23, 26, 24, "legL", GOLD, "scales", sub=3) for i, (x, y, d) in enumerate(((262, 1014, 0.130), (292, 1006, 0.150), (322, 1002, 0.150)))]; SP("hkL", [(340, 1000, 0.110), (374, 1030, 0.110), (362, 1066, 0.120)], [24, 19, 13], "legL", GOLD); [SP(f"cL{i}", L, [15, 13, 2], "legL", CLAW) for i, L in enumerate(([(256, 1034, 0.140), (264, 1060, 0.150), (286, 1078, 0.150)], [(284, 1030, 0.160), (288, 1062, 0.170), (308, 1084, 0.170)], [(312, 1028, 0.160), (312, 1060, 0.170), (328, 1084, 0.170)], [(362, 1070, 0.130), (340, 1088, 0.140), (308, 1088, 0.140)]))]
    EYE = [(-1.0, -0.4), (-0.2, 0.5), (0.8, 1.0), (1.0, 0.2), (0.4, -0.6), (-0.4, -0.8)]; face([(376, 568, 0.130, N * 0.98 + E * 0.10)], (0.0210, 0.0110), EYE, iris("#3A2A28", "#F03A2A", INK, -0.05, 0.0, (0.34, 0.75), (0.12, 0.30)), WHITE, lw=0.30, lift=0.012)


if __name__ == "__main__":
    staraptormega(*args())
