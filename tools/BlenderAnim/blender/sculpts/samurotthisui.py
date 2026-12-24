# Hisuian Samurott sculpted again from nothing, from its two pictures: head high under a dark shell helmet with a jagged
# horn, white whiskers streaming, armour of navy and red on its legs.
# Traced in its 3D picture's own pixels, 1120 to the side, each part with a depth toward the viewer.
#   blender --background --factory-startup --python sculpts/samurotthisui.py -- <the export's Samurott-Hisui.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, slab, ring_band, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
MAIN, NAVY, RED, WHITE, WHITE2, PALE, INK = "#04528F", "#2B315A", "#9C3A4A", "#EAF1FB", "#A9BAD9", "#7C9CB4", "#17131A"
B = L_.Short(280, 549, 0.00180, 0.76); Q = B.q / 2; at = lambda x, y, d=0.0: B.at(x / 2, y / 2, d); E = unit(*B.E); DX = np.array(B.E) * Q; N = B.N; UP = np.array([0, 0, 1.0]); KX = float(np.linalg.norm(DX))


def samurotthisui(src, out_):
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
    def face(places, half, out, look, lid, lids=None, **kw): b.build(voxel=0.0070, smooth=4, band=0.003, wband=0.034); L_.eyes(b, k, B, [(at(x, y, d), n) for x, y, d, n in places], half, out, look, lid, **{**dict(rimwide=1.18, cut=(0.12, 0.35), shut=1.0, lw=0.26), **kw}); k.export(out_)
    def iris(white, col, pupil=INK, cx=0.0, cy=0.0, r=(0.46, 0.66), p=(0.18, 0.44)):
        def look(u_, v): c = np.tile(srgb(white), (len(u_), 1)); c[np.hypot((u_ - cx) / r[0], (v - cy) / r[1]) < 1] = srgb(col); c[np.hypot((u_ - cx) / p[0], (v - cy) / p[1]) < 1] = srgb(pupil); return c
        return look
    LIM("trunk", [(452, 640, 0.0), (468, 740, 0.0), (590, 800, -0.010), (740, 812, -0.020)], [80, 106, 96, 84], "body", MAIN, 32); on = ["trunk"]; mark("bly", [(384, 740), (430, 778), (487, 735), (515, 765), (520, 846), (536, 890), (450, 862), (390, 806)], on, "body", PALE, 0.007, cut=3); LIM("neck", [(396, 500, 0.0), (430, 600, 0.0), (450, 660, 0.0)], [44, 66, 76], "head")
    EL("skull", 380, 446, 0.0, 66, 56, 56, "head"); LIM("snt", [(346, 456, 0.0), (300, 434, 0.0), (276, 412, 0.0)], [50, 32, 15], "head"); EJ("nos", 273, 422, 0.0, 11, 10, 13, "head", "#F03048")
    # helmet, spiral shell and horn
    EL("helm", 418, 424, 0.0, 82, 52, 68, "head", NAVY, 10); SP("brm", [(265, 397, 0.0), (320, 408, 0.0), (400, 396, 0.0)], [7, 21, 36], "head", NAVY); SP("rim", [(300, 402, 0.030), (400, 374, 0.040), (476, 388, 0.040)], [4, 9, 7], "head", RED); EJ("shl", 548, 478, -0.020, 104, 92, 84, "head", NAVY, "shell"); EJ("shl2", 602, 506, -0.030, 56, 62, 60, "head", NAVY, "shell"); sh = ["helm", "shl", "shl2"]
    [mark(f"sw{i}", O, sh, "head", RED, 0.008, step=8.0) for i, O in enumerate(([(404, 456), (416, 426), (442, 420), (426, 446), (430, 476), (456, 490), (482, 482), (452, 502), (420, 488)], [(470, 384), (530, 398), (566, 440), (530, 440), (518, 480), (540, 520), (548, 568), (522, 550), (512, 500), (500, 440)]))]; [SP(f"sk{i}", L, R, "head", c, "shell", 8) for i, (L, R, c) in enumerate((([(512, 400, 0.0), (532, 326, 0.0)], [24, 1.8], RED), ([(586, 450, 0.0), (638, 402, 0.0)], [24, 1.8], RED), ([(610, 490, 0.0), (669, 457, 0.0)], [28, 1.8], NAVY), ([(600, 556, -0.010), (644, 540, -0.010), (656, 496, -0.010)], [26, 18, 1.8], NAVY)))]
    SP("hrn", [(372, 392, 0.0), (340, 334, 0.0), (344, 286, 0.0), (302, 232, 0.0), (329, 131, 0.0)], [36, 27, 24, 19, 1.8], "head", NAVY, "shell", 8); SP("hn1", [(340, 304, 0.0), (432, 286, 0.0)], [20, 1.8], "head", NAVY, "shell", 8); SP("hn2", [(316, 244, 0.0), (255, 249, 0.0)], [14, 1.8], "head", NAVY, "shell", 8)
    # whiskers and beard
    [SP(f"wh{i}", L, R, "head", c, "fur") for i, (L, R, c) in enumerate((([(330, 462, 0.066), (376, 494, 0.080), (436, 512, 0.080), (482, 480, 0.080)], [6, 19, 21, 1.8], WHITE), ([(404, 514, 0.076), (476, 534, 0.080)], [19, 1.8], WHITE), ([(362, 520, 0.050), (430, 588, 0.090), (560, 612, 0.110), (670, 634, 0.110), (731, 577, 0.110)], [20, 38, 44, 26, 1.8], WHITE), ([(430, 606, 0.090), (516, 668, 0.110)], [26, 1.8], WHITE), ([(556, 630, 0.110), (634, 686, 0.110)], [30, 1.8], WHITE), ([(334, 512, 0.040), (326, 546, 0.050), (314, 584, 0.050)], [32, 24, 1.8], WHITE), ([(290, 456, -0.040), (232, 484, -0.060), (187, 422, -0.060)], [10, 18, 1.8], WHITE2), ([(330, 550, -0.040), (256, 562, -0.070), (230, 609, -0.070)], [18, 22, 1.8], WHITE2), ([(360, 570, -0.050), (310, 600, -0.060), (346, 650, -0.060)], [28, 24, 1.8], WHITE2)))]; SP("fg", [(312, 474, 0.050), (313, 488, 0.054)], [4, 1], "head", WHITE)
    # legs in their armour
    LIM("fL", [(410, 770, 0.0), (356, 880, 0.0), (322, 980, 0.0), (318, 1036, 0.0)], [66, 56, 34, 29], "legL"); LIM("fR", [(580, 780, 0.050), (606, 890, 0.070), (640, 990, 0.080), (642, 1036, 0.080)], [70, 58, 44, 40], "legR"); LIM("hR", [(748, 820, 0.030), (796, 920, 0.040), (850, 1002, 0.050)], [84, 56, 31], "hindR"); LIM("hL", [(690, 840, -0.110), (690, 940, -0.140), (724, 1024, -0.140)], [66, 46, 30], "hindL")
    sheet("rmL", [(342, 738), (346, 800), (316, 900), (298, 992), (279, 940), (292, 820)], 0.044, 0.030, NAVY, "legL", "shell"); sheet("rmR", [(548, 775), (600, 818), (598, 703), (630, 760), (648, 806), (668, 744), (684, 850), (680, 1000), (656, 1024), (608, 976), (590, 930), (600, 930), (570, 860), (580, 860)], 0.128, 0.034, NAVY, "legR", "shell"); mark("rrR", [(578, 830), (620, 854), (622, 768), (640, 836), (668, 806), (658, 890), (656, 950), (669, 956), (662, 1012), (636, 940), (640, 894)], ["rmR"], "legR", RED, 0.006, step=8.0); sheet("rmH", [(757, 853), (800, 866), (818, 816), (850, 900), (852, 980), (800, 952), (784, 916)], 0.090, 0.030, NAVY, "hindR", "shell"); mark("rrH", [(806, 858), (826, 850), (836, 906), (848, 962), (822, 920)], ["rmH"], "hindR", RED, 0.006, step=8.0)
    [SP(f"to{i}", [(x, y, d), (u_, v, d + e)], [r, 2], bn, RED, "shell") for i, (x, y, d, u_, v, e, r, bn) in enumerate(((306, 1034, 0.010, 239, 1049, 0.0, 20, "legL"), (322, 1034, 0.030, 334, 1072, 0.020, 20, "legL"), (612, 1040, 0.080, 568, 1082, 0.020, 22, "legR"), (656, 1046, 0.100, 707, 1102, 0.020, 34, "legR"), (858, 1002, 0.050, 915, 1033, 0.0, 26, "hindR"), (726, 1024, -0.130, 756, 1066, 0.0, 26, "hindL")))]
    # tail: two fins and the seamitar between
    SP("tf0", [(724, 768, -0.030), (708, 712, -0.030), (704, 666, -0.030)], [32, 25, 4], "tail", MAIN); SP("tf1", [(756, 768, 0.0), (850, 728, 0.0), (936, 696, 0.0)], [28, 27, 4], "tail", MAIN); sheet("tp", [(738, 758), (745, 690), (838, 700), (790, 748)], -0.010, 0.020, PALE, "tail"); sheet("swd", [(757, 738), (766, 666), (820, 640), (838, 600), (888, 591), (862, 626), (848, 672), (806, 698)], 0.020, 0.024, NAVY, "tail", "shell")
    EYE = [(-1.0, 0.1), (-0.2, 0.6), (0.9, 0.9), (0.9, 0.0), (0.3, -0.7), (-0.5, -0.7)]; face([(366, 448, 0.066, N * 0.98 - E * 0.10)], (0.0205, 0.0105), EYE, iris("#F6F2F4", "#E82838", INK, 0.05, 0.0, (0.36, 0.9), (0.12, 0.34)), NAVY, lw=0.30, lift=0.010)


if __name__ == "__main__":
    samurotthisui(*args())
