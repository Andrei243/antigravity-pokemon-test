# Mega Hawlucha sculpted again from nothing, from its two pictures: a masked wrestler in mid leap, a scalloped cape,
# red arms with hooked fingers over great green wings.
# Traced in its 3D picture's own pixels, 1120 to the side, each part with a depth toward the viewer.
#   blender --background --factory-startup --python sculpts/hawluchamega.py -- <the export's Hawlucha-Mega.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, slab, ring_band, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
MAIN, WHITE, RED, GREEN, YELLOW, GOLD, CREAM, BLACK, ORANGE, MOUTH, TONGUE, LEG, INK = "#DCD4D0", "#F6F3F0", "#CE0A2C", "#009A70", "#F2C42C", "#CCA232", "#F0E794", "#26241F", "#F98A12", "#7A2026", "#E8766C", "#C9B14A", "#17131A"
B = L_.Short(215, 549, 0.00100, 0.74); Q = B.q / 2; at = lambda x, y, d=0.0: B.at(x / 2, y / 2, d * 0.556); E = unit(*B.E); DX = np.array(B.E) * Q; N = B.N; UP = np.array([0, 0, 1.0]); KX = float(np.linalg.norm(DX))


def hawluchamega(src, out_):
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
            V, F = SH[n]; V = np.array(V); p = np.column_stack([X(V), V @ N / 0.556]); R += [p[[f[0], f[i], f[i + 1]]] for f in F for i in range(1, len(f) - 1)]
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
    def face(places, half, out, look, lid, lids=None, **kw): b.build(voxel=0.0042, smooth=4, band=0.003, wband=0.034); L_.eyes(b, k, B, [(at(x, y, d), n) for x, y, d, n in places], half, out, look, lid, **{**dict(rimwide=1.18, cut=(0.12, 0.35), shut=1.0, lw=0.26), **kw}); k.export(out_)
    def iris(white, col, pupil=INK, cx=0.0, cy=0.0, r=(0.46, 0.66), p=(0.18, 0.44)):
        def look(u_, v): c = np.tile(srgb(white), (len(u_), 1)); c[np.hypot((u_ - cx) / r[0], (v - cy) / r[1]) < 1] = srgb(col); c[np.hypot((u_ - cx) / p[0], (v - cy) / p[1]) < 1] = srgb(pupil); return c
        return look
    LIM("trunk", [(390, 440, 0.0), (372, 560, 0.0), (375, 660, 0.0), (410, 760, 0.0), (445, 860, 0.0), (470, 904, 0.0)], [104, 134, 124, 94, 62, 46], "body", MAIN, 34); mark("vest", [(212, 500), (212, 600), (275, 642), (350, 565), (346, 618), (450, 545), (442, 592), (512, 556), (540, 440), (300, 440)], ["trunk"], "body", RED, 0.008, cut=3)
    # legs: one drawn up, one trailing
    LIM("thL", [(350, 700, 0.110), (312, 760, 0.150), (290, 800, 0.160)], [52, 40, 32], "legL"); SP("ftL", [(306, 790, 0.170), (262, 838, 0.180), (222, 862, 0.184)], [34, 27, 15], "legL", LEG); [SP(f"cw{i}", [(240, 850, 0.186), (u_, v, 0.190)], [15, 2], "legL", LEG) for i, (u_, v) in enumerate(((190, 880), (212, 887)))]; [SP(f"zg{i}", [(302, 776, 0.180), (u_, v, 0.206)], [18, 1.6], "legL", WHITE, "fur") for i, (u_, v) in enumerate(((246, 812), (274, 842)))]
    SP("ftR", [(462, 890, 0.0), (494, 950, 0.0), (508, 1006, 0.0)], [47, 32, 19], "legR", LEG); SP("spr", [(450, 912, 0.0), (376, 908, 0.0)], [16, 2], "legR", LEG); [SP(f"tR{i}", [(508, 1000, 0.0), (u_, v, d)], [13, 6], "legR", LEG) for i, (u_, v, d) in enumerate(((488, 1036, 0.02), (508, 1041, 0.03), (530, 1034, 0.0)))]
    # the cape and its scallops
    EL("cape", 364, 462, 0.0, 162, 74, 132, "body", YELLOW); cp = ["cape", "trunk"]; mark("hem", [(206, 440), (190, 540), (204, 578), (238, 546), (262, 558), (294, 586), (328, 546), (346, 536), (392, 562), (430, 505), (470, 512), (502, 528), (520, 470), (500, 430), (360, 424)], cp + ["vest"], "body", YELLOW, 0.012, "cloth", step=9.0, cut=3); [mark(f"sb{i}", O, ["hem"], "body", BLACK, 0.006, step=6.0) for i, O in enumerate(([(196, 540), (232, 528), (206, 566)], [(258, 540), (296, 532), (330, 530), (314, 556), (294, 574), (272, 560)], [(350, 522), (388, 516), (422, 496), (412, 530), (392, 550), (368, 538)], [(438, 498), (476, 490), (510, 466), (508, 500), (500, 516), (468, 504)]))]
    sheet("cpR", [(480, 470), (560, 380), (668, 300), (677, 336), (640, 392), (560, 454), (505, 490)], 0.070, 0.022, YELLOW); sheet("cpRb", [(498, 446), (580, 388), (656, 324), (604, 396), (540, 432)], 0.084, 0.010, BLACK); sheet("cpL", [(202, 490), (200, 420), (250, 338), (266, 366), (240, 430), (236, 490)], 0.040, 0.022, YELLOW); sheet("cpLb", [(212, 460), (216, 410), (252, 352), (256, 380), (226, 424)], 0.056, 0.010, BLACK)
    [SP(f"fl{i}", [(x, y, d), ((x + u_) / 2, (y + v) / 2, d + 0.030), (u_, v, d + 0.016)], [10, 17, 1.6], "body", CREAM, "fur", 9) for i, (x, y, d, u_, v) in enumerate(((300, 434, 0.150, 262, 506), (310, 434, 0.160, 322, 504), (330, 430, 0.160, 372, 474), (290, 430, 0.140, 228, 470), (284, 420, 0.130, 212, 434), (276, 408, 0.120, 230, 380), (370, 420, 0.150, 426, 458), (400, 412, 0.140, 474, 432), (430, 402, 0.120, 520, 406), (460, 390, 0.090, 548, 374), (470, 380, 0.070, 552, 348), (300, 400, 0.120, 296, 362), (350, 420, 0.160, 396, 470), (420, 396, 0.110, 500, 380)))]
    # head: black hood, gold mask, a cry
    EL("skull", 412, 298, 0.0, 98, 90, 86, "head", BLACK); EL("jowl", 348, 342, 0.030, 52, 60, 60, "head", WHITE); LIM("jaw", [(340, 376, 0.050), (316, 408, 0.070), (300, 434, 0.080)], [38, 24, 9], "head", WHITE); SP("beak", [(352, 236, 0.030), (314, 256, 0.050), (288, 292, 0.054)], [27, 24, 3], "head", GOLD); SP("crwn", [(346, 218, 0.040), (380, 208, 0.040), (418, 214, 0.034)], [6, 8, 2], "head", YELLOW); hd = ["skull", "jowl", "jaw"]
    mark("mth", [(314, 300), (342, 310), (366, 350), (350, 394), (328, 386), (320, 345)], hd, "head", MOUTH, 0.006, step=7.0); mark("tng", [(324, 374), (345, 358), (366, 362), (352, 394), (332, 392)], hd, "head", TONGUE, 0.011, step=6.0); mark("msk", [(374, 264), (400, 270), (440, 248), (480, 264), (496, 254), (499, 294), (512, 292), (506, 345), (480, 358), (440, 336), (405, 326), (378, 316), (392, 304)], hd, "head", GOLD, 0.008, step=8.0); mark("eyb", [(404, 280), (440, 273), (480, 285), (500, 310), (480, 339), (440, 329), (412, 305)], hd, "head", BLACK, 0.013, step=7.0)
    [SP(f"pl{i}", L, R, "head", ORANGE, "fur", 9) for i, (L, R) in enumerate((([(486, 256, 0.0), (492, 206, 0.0), (524, 186, 0.0), (620, 194, 0.0), (700, 188, 0.0)], [8, 14, 13, 17, 8]), ([(498, 280, 0.0), (544, 226, 0.0), (620, 200, 0.0), (700, 188, 0.0)], [6, 17, 16, 8]), ([(660, 190, 0.0), (710, 150, 0.0), (724, 82, 0.0)], [12, 12, 1.6]), ([(724, 190, -0.02), (790, 144, -0.02), (820, 76, -0.02)], [9, 12, 1.6]), ([(624, 192, 0.0), (612, 154, 0.0), (602, 124, 0.0)], [13, 9, 1.6])))]
    # arms and hooked fingers
    LIM("aR", [(520, 480, 0.0), (630, 420, 0.0), (716, 330, 0.0), (766, 262, 0.0)], [48, 46, 38, 34], "wingR", RED); [(SP(f"fR{i}", L, R, "wingR", RED), SP(f"kR{i}", C_, [18, 14, 2], "wingR", CREAM)) for i, (L, R, C_) in enumerate((([(752, 262, 0.02), (722, 226, 0.03), (714, 198, 0.03)], [24, 20, 17], [(728, 188, 0.040), (748, 200, 0.050), (758, 224, 0.050)]), ([(790, 262, 0.03), (840, 252, 0.04), (864, 230, 0.04)], [26, 20, 14], [(824, 210, 0.050), (846, 222, 0.056), (846, 242, 0.056)]), ([(800, 240, -0.01), (838, 208, -0.01), (842, 164, -0.01)], [20, 17, 15], [(824, 158, 0.0), (800, 166, 0.008), (774, 194, 0.008)])))]
    LIM("aL", [(222, 470, 0.0), (182, 392, 0.010), (166, 322, 0.020)], [36, 28, 25], "wingL", RED); [SP(f"fL{i}", L, R, "wingL", c) for i, (L, R, c) in enumerate((([(170, 316, 0.03), (206, 316, 0.04), (212, 300, 0.04)], [18, 12, 9], RED), ([(172, 306, 0.03), (206, 290, 0.03), (206, 262, 0.03)], [16, 14, 14], RED), ([(150, 330, 0.02), (122, 334, 0.03)], [16, 11], RED), ([(202, 254, 0.036), (182, 252, 0.040)], [8, 2], CREAM), ([(122, 326, 0.034), (134, 302, 0.036)], [8, 2], CREAM), ([(182, 296, 0.040), (166, 288, 0.044)], [6, 2], CREAM)))]
    sheet("wR", [(580, 470), (700, 360), (770, 305), (880, 285), (1000, 220), (1095, 108), (1085, 230), (1030, 330), (930, 405), (825, 432), (930, 445), (1010, 405), (1042, 362), (1025, 460), (960, 530), (850, 568), (740, 530), (850, 580), (920, 580), (970, 562), (920, 640), (830, 682), (720, 665), (668, 640), (740, 690), (850, 680), (790, 740), (700, 755), (610, 735), (560, 715), (660, 760), (762, 828), (680, 835), (585, 805), (640, 850), (695, 912), (600, 905), (510, 865), (470, 720), (500, 560)], -0.050, 0.016, GREEN, "wingR"); SP("rdR", [(770, 288, -0.04), (890, 270, -0.045), (1010, 206, -0.05), (1094, 108, -0.05)], [18, 11, 10, 2], "wingR", RED)
    sheet("wL", [(230, 440), (150, 380), (90, 330), (62, 250), (74, 160), (45, 240), (40, 350), (60, 440), (104, 490), (55, 442), (28, 328), (22, 420), (50, 530), (90, 575), (145, 590), (95, 592), (55, 552), (80, 630), (140, 668), (200, 662), (134, 672), (165, 705), (225, 722), (280, 600)], -0.050, 0.016, GREEN, "wingL"); SP("rdL", [(160, 376, -0.03), (92, 326, -0.04), (64, 246, -0.05), (74, 160, -0.05)], [18, 13, 9, 2], "wingL", RED)
    [SP(f"bt{i}", [(360 + (u_ - 360) * 0.62, 716 - (v - 716) * 0.10, 0.150 - 0.0006 * abs(u_ - 350)), (360 + (u_ - 360) * 0.8, 716 + (v - 716) * 0.7, 0.176 - 0.0006 * abs(u_ - 350)), (u_, v, 0.170 - 0.0006 * abs(u_ - 350))], [12, 18, 1.6], "body", WHITE, "fur", 9) for i, (u_, v) in enumerate(((215, 655), (205, 690), (185, 732), (218, 780), (360, 646), (308, 666), (396, 782), (344, 772), (440, 768), (452, 656), (516, 654), (530, 676), (541, 740), (492, 750), (262, 772), (404, 660)))]
    EYE = [(-1.0, 0.9), (-0.3, 0.75), (0.6, 0.35), (1.0, -0.2), (0.8, -0.9), (0.1, -0.8), (-0.7, -0.1)]; face([(454, 308, 0.150, N * 0.96 + E * 0.24)], (0.0130, 0.0085), EYE, iris("#F4F4F0", "#F4F4F0", "#F4F4F0", 0, 0, (0.5, 0.5), (0.2, 0.2)), BLACK, lw=0.2, lift=0.009)


if __name__ == "__main__":
    hawluchamega(*args())
