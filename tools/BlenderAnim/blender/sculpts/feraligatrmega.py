# Mega Feraligatr sculpted again from nothing, from its two pictures: the great jaw agape, a vast spiked fan rising
# from its back, red spikes on brow and cuffs, a yellow and slate breastplate.
# Traced in its 3D picture's own pixels, 1120 to the side, each part with a depth toward the viewer.
#   blender --background --factory-startup --python sculpts/feraligatrmega.py -- <the export's Feraligatr-Mega.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, slab, ring_band, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
MAIN, YELLOW, SLATE, RED, REDDK, MOUTH, TONGUE, WHITE, GOLD, INK = "#0CB0EC", "#ECCB62", "#456A80", "#E83C5A", "#B82844", "#6E1E26", "#E88274", "#FBFBF8", "#F0A820", "#17131A"
B = L_.Short(295, 549, 0.00190, 0.80); Q = B.q / 2; at = lambda x, y, d=0.0: B.at(x / 2, y / 2, d); E = unit(*B.E); DX = np.array(B.E) * Q; N = B.N; UP = np.array([0, 0, 1.0]); KX = float(np.linalg.norm(DX))


def feraligatrmega(src, out_):
    k = Kit(src, coat="scales"); b = k.bird = g.Bird(k); SH = {}; X = lambda P: B.back(P)[0] * 2.0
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
    def face(places, half, out, look, lid, lids=None, **kw): b.build(voxel=0.0074, smooth=4, band=0.003, wband=0.034); L_.eyes(b, k, B, [(at(x, y, d), n) for x, y, d, n in places], half, out, look, lid, **{**dict(rimwide=1.18, cut=(0.12, 0.35), shut=1.0, lw=0.26), **kw}); k.export(out_)
    def iris(white, col, pupil=INK, cx=0.0, cy=0.0, r=(0.46, 0.66), p=(0.18, 0.44)):
        def look(u_, v): c = np.tile(srgb(white), (len(u_), 1)); c[np.hypot((u_ - cx) / r[0], (v - cy) / r[1]) < 1] = srgb(col); c[np.hypot((u_ - cx) / p[0], (v - cy) / p[1]) < 1] = srgb(pupil); return c
        return look
    LIM("trunk", [(585, 560, 0.0), (600, 680, 0.0), (605, 790, 0.0), (605, 880, 0.0), (600, 930, 0.0)], [76, 106, 128, 138, 110], "body", MAIN, 34); on = ["trunk"]; mark("slt", [(500, 805), (555, 885), (700, 775), (690, 868), (585, 956), (500, 884)], on, "body", SLATE, 0.007, cut=3); mark("ylw", [(505, 738), (548, 776), (660, 685), (702, 786), (556, 893), (504, 818)], on, "body", YELLOW, 0.013, cut=3); mark("sm", ribbon([(548, 780), (551, 840), (556, 888)], 1.6), on, "body", "#A88C3C", 0.017)
    # head, open jaw
    LIM("neck", [(596, 620, 0.0), (520, 575, 0.050)], [92, 78], "head"); EL("skull", 474, 536, 0.080, 74, 62, 68, "head"); LIM("snt", [(452, 576, 0.110), (396, 612, 0.140), (352, 636, 0.150)], [50, 36, 25], "head"); EL("gum", 452, 646, 0.100, 60, 52, 48, "head", MOUTH); LIM("jaw", [(538, 600, 0.080), (526, 660, 0.090), (480, 702, 0.110), (430, 706, 0.130)], [38, 34, 24, 15], "head", YELLOW); EJ("tng", 444, 664, 0.146, 22, 40, 20, "head", TONGUE, a=18)
    [SP(f"th{i}", [(x, y, d), (u_, v, d + 0.004)], [10, 1.6], "head", WHITE) for i, (x, y, d, u_, v) in enumerate(((446, 612, 0.160, 448, 640), (484, 596, 0.150, 482, 616), (396, 636, 0.166, 396, 658), (396, 706, 0.144, 390, 684), (452, 702, 0.156, 460, 676), (474, 694, 0.150, 478, 668)))]; mark("nos", oval(366, 634, 5, 9, 30), ["snt"], "head", INK, 0.006, step=5.0)
    [SP(f"br{i}", [(x, y, d), ((x + u_) / 2, (y + v) / 2, d), (u_, v, d)], [r, r * 0.74, 1.6], "head", RED, "shell", 8) for i, (x, y, d, u_, v, r) in enumerate(((392, 560, 0.120, 358, 440, 26), (436, 500, 0.090, 410, 350, 42), (480, 490, 0.060, 487, 412, 26), (350, 610, 0.0, 349, 528, 20)))]
    # the fan
    sheet("fan", [(660, 560), (560, 500), (470, 470), (388, 378), (420, 360), (478, 353), (432, 232), (545, 234), (540, 180), (548, 116), (612, 124), (680, 152), (735, 85), (795, 28), (814, 100), (818, 150), (920, 143), (838, 252), (908, 282), (830, 358), (834, 420), (810, 520), (760, 548)], -0.110, 0.040, RED); sheet("fan2", [(640, 545), (540, 470), (500, 420), (560, 380), (700, 380), (800, 440), (780, 500), (720, 546)], -0.080, 0.030, REDDK); [SP(f"rb{i}", [(640, 520, -0.086), ((640 + u_) / 2, (520 + v) / 2, -0.084), (u_, v, -0.090)], [16, 13, 3], "body", REDDK, "shell", 8) for i, (u_, v) in enumerate(((480, 280), (570, 170), (770, 90), (870, 170), (850, 300)))]
    sheet("bk", [(690, 700), (750, 660), (786, 640), (790, 700), (726, 762), (694, 740)], -0.050, 0.030, REDDK); [SP(f"bs{i}", [(x, y, -0.150), (u_, v, -0.250)], [36, 2], "body", RED, "shell", 8) for i, (x, y, u_, v) in enumerate(((620, 640, 640, 600), (610, 760, 630, 730)))]
    # arms
    LIM("aR", [(660, 596, 0.0), (770, 586, 0.0), (836, 600, 0.0), (852, 670, 0.0), (850, 742, 0.010)], [48, 36, 34, 42, 50], "armR"); EJ("cfR", 832, 636, 0.0, 56, 36, 50, "armR", RED, "scales"); [SP(f"sR{i}", [(x, y, d), (u_, v, d)], [r, 1.6], "armR", RED, "shell", 8) for i, (x, y, d, u_, v, r) in enumerate(((722, 596, 0.0, 722, 510, 32), (800, 626, 0.020, 834, 554, 24), (848, 640, 0.0, 868, 580, 22), (870, 666, 0.0, 888, 676, 20)))]; band("bnR", 680, 594, 0.0, E, 45, 16, "armR", SLATE); [SP(f"cR{i}", [(x, y, d), (u_, v, d + 0.006)], [12, 2], "armR", SLATE) for i, (x, y, d, u_, v) in enumerate(((806, 776, 0.030, 798, 808), (834, 786, 0.044, 834, 814), (862, 784, 0.034, 864, 810), (886, 772, 0.010, 890, 804)))]
    LIM("aL", [(480, 620, -0.040), (340, 600, -0.040), (300, 652, -0.020), (242, 716, 0.0), (196, 742, 0.010)], [44, 32, 34, 40, 34], "armL"); EJ("cfL", 272, 662, -0.010, 54, 32, 48, "armL", RED, "scales", 38); [SP(f"sL{i}", [(x, y, d), (u_, v, d)], [r, 1.6], "armL", RED, "shell", 8) for i, (x, y, d, u_, v, r) in enumerate(((246, 660, 0.010, 226, 606, 24), (286, 640, 0.0, 263, 582, 24), (306, 640, -0.020, 312, 608, 18)))]; [SP(f"cL{i}", [(x, y, d), (u_, v, d)], [12, 2], "armL", SLATE) for i, (x, y, d, u_, v) in enumerate(((168, 744, 0.030, 136, 767), (184, 764, 0.040, 170, 794), (206, 766, 0.030, 192, 797), (262, 740, 0.010, 240, 786)))]
    # legs and tail
    EL("thL", 468, 880, 0.040, 72, 96, 78, "legL"); LIM("shL", [(490, 950, 0.050), (540, 996, 0.060), (456, 1020, 0.100)], [54, 40, 28], "legL"); EL("thR", 762, 888, 0.020, 76, 102, 84, "legR"); LIM("shR", [(776, 960, 0.030), (786, 1024, 0.040), (770, 1052, 0.070)], [58, 40, 38], "legR"); LIM("kn", [(540, 940, 0.0), (680, 940, 0.0)], [70, 70])
    mark("kL", [(405, 902), (480, 914), (480, 958), (420, 950), (406, 930)], ["thL", "shL"], "legL", SLATE, 0.012); mark("kR", [(694, 926), (800, 900), (808, 950), (706, 980)], ["thR", "shR"], "legR", SLATE, 0.012); [SP(f"tc{i}", [(x, y, d), (u_, v, d + 0.030)], [15, 2], bn, SLATE) for i, (x, y, d, u_, v, bn) in enumerate(((430, 1022, 0.110, 392, 1040, "legL"), (446, 1032, 0.124, 410, 1057, "legL"), (478, 1036, 0.130, 444, 1063, "legL"), (740, 1062, 0.100, 710, 1092, "legR"), (770, 1070, 0.110, 756, 1099, "legR"), (804, 1064, 0.090, 806, 1094, "legR")))]
    LIM("tail", [(740, 920, -0.080), (830, 916, -0.120), (900, 886, -0.130), (956, 845, -0.130)], [84, 58, 38, 4], "tail"); SP("ts0", [(860, 880, -0.126), (858, 784, -0.126)], [34, 2], "tail", SLATE, "shell", 8); SP("ts1", [(906, 868, -0.130), (906, 798, -0.130)], [20, 2], "tail", RED, "shell", 8)
    shade(["trunk", "thL", "thR", "tail"], "#0878B4", 0.4); EYE = [(-1.0, -0.95), (-0.95, -0.2), (-0.5, 0.65), (0.2, 1.0), (0.9, 0.75), (0.95, 0.1), (0.4, -0.5), (-0.4, -0.8)]; face([(470, 537, 0.140, N * 0.99 + E * 0.10)], (0.0265, 0.0330), EYE, iris(WHITE, GOLD, INK, -0.38, -0.22, (0.26, 0.42), (0.10, 0.22)), MAIN, lw=0.30)


if __name__ == "__main__":
    feraligatrmega(*args())
