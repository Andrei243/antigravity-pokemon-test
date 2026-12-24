# Mega Aggron sculpted again from nothing, from its two pictures: a squat fortress of white plate over dark steel, a
# wedge of a helm with three horns, two great steel blades behind the shoulders.
# Traced in its 3D picture's own pixels, 1120 to the side, each part with a depth toward the viewer.
#   blender --background --factory-startup --python sculpts/aggronmega.py -- <the export's Aggron-Mega.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, slab, ring_band, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
MAIN, STEEL, STEELDK, SHADE, BLACK, RED, CYAN, CLAW, INK = "#E6E8EA", "#5A6067", "#3E4349", "#B4BABF", "#1A1A1E", "#D8645C", "#3CC4F0", "#F6F6F4", "#17131A"
B = L_.Short(284, 549, 0.0021, 0.72); Q = B.q / 2; at = lambda x, y, d=0.0: B.at(x / 2, y / 2, d); E = unit(*B.E); DX = np.array(B.E) * Q; N = B.N; UP = np.array([0, 0, 1.0]); KX = float(np.linalg.norm(DX))


def aggronmega(src, out_):
    k = Kit(src, coat="skin"); b = k.bird = g.Bird(k); SH = {}; X = lambda P: B.back(P)[0] * 2.0
    def A(n, s, bone="body", c=MAIN): SH[n] = s; b.add(n, outward(s), c, bone)                                     # fused
    def J(n, s, bone, c, m="skin"): SH[n] = s; b.add(n, outward(s), c, bone, fuse=False, surface=m)                  # loose
    T = lambda L, R, sg=26: tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=9); LIM = lambda n, L, R, bone="body", c=MAIN, sg=26: A(n, T(L, R, sg), bone, c); SP = lambda n, L, R, bone="body", c=MAIN, m="shell", sg=18: J(n, T(L, R, sg), bone, c, m)
    def egg(x, y, d, rx, ry, rz, a=0, sub=5):                 # an ellipsoid in the picture's plane, turned by a degrees
        V, F = ell((0, 0, 0), (1, 1, 1), sub=sub); a = math.radians(a); V = np.array(V); u, w, v = V[:, 0] * rx, V[:, 1] * rz * Q, V[:, 2] * ry; return np.array(at(x, y, d)) + np.outer(u * math.cos(a) + v * math.sin(a), DX) + np.outer(w, N) + np.outer(v * math.cos(a) - u * math.sin(a), UP * Q), F
    EL = lambda n, x, y, d, rx, ry, rz, bone="body", c=MAIN, a=0: A(n, egg(x, y, d, rx, ry, rz, a), bone, c); EJ = lambda n, x, y, d, rx, ry, rz, bone, c, m="skin", a=0, sub=4: J(n, egg(x, y, d, rx, ry, rz, a, sub), bone, c, m)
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
    # belly, breastplate and the plates down the back
    EL("belly", 555, 830, 0.0, 262, 205, 200); EL("chest", 490, 650, 0.010, 212, 160, 180); LIM("neck", [(470, 600, 0.0), (430, 520, 0.02)], [120, 100], "body", STEEL); shade(["belly", "chest"], SHADE, 0.6)
    H_("backp", [(640, 420, -0.06), (800, 495, -0.10), (880, 640, -0.12), (905, 745, -0.11), (800, 760, -0.02), (660, 600, 0.03), (600, 470, -0.02), (700, 640, -0.22), (560, 460, -0.20)], "body", MAIN, 5)
    mark("vee", [(490, 745), (572, 682), (688, 722), (640, 780), (588, 800)], ["belly", "chest"], "body", STEEL, 0.012); mark("collar", [(330, 625), (390, 560), (470, 540), (545, 520), (520, 575), (440, 632), (375, 642)], ["chest", "neck"], "body", STEEL, 0.012)
    # the shoulders, the blades behind them, the plated arms
    EJ("ballR", 638, 592, 0.105, 104, 94, 84, "armR", STEEL, "metal"); EJ("ballL", 226, 590, -0.035, 62, 100, 70, "armL", STEEL, "metal")
    sheet("bladeR", [(636, 530), (640, 440), (624, 372), (693, 262), (716, 320), (724, 392), (712, 455), (694, 530)], 0.050, 0.034, STEEL, "body", "metal"); sheet("bladeL", [(200, 560), (150, 490), (118, 410), (114, 380), (120, 320), (148, 265), (188, 340), (214, 460)], -0.060, 0.030, STEEL, "body", "metal")
    SP("uparmR", [(690, 580, 0.120), (760, 640, 0.145)], [48, 60], "armR", STEEL); SP("gauntR", [(735, 655, 0.140), (765, 720, 0.166), (800, 790, 0.180)], [60, 82, 62], "armR", MAIN, "shell", 26); EJ("handR", 810, 822, 0.186, 56, 60, 48, "armR", STEEL, "metal"); [SP(f"clR{i}", [(x, y, 0.205), (u_, v, 0.215)], [17, 1.2], "armR", CLAW) for i, (x, y, u_, v) in enumerate(((792, 845, 810, 912), (826, 852, 826, 926), (852, 850, 852, 916)))]; SP("spR", [(822, 705, 0.190), (828, 610, 0.196), (834, 508, 0.200)], [20, 14, 1], "armR", CLAW); mark("socR", oval(816, 672, 26, 20, 60), ["gauntR"], "armR", BLACK)
    SP("uparmL", [(214, 620, -0.02), (196, 700, 0.010)], [46, 44], "armL", STEEL); SP("gauntL", [(176, 700, 0.020), (125, 790, 0.060), (92, 868, 0.080)], [46, 76, 58], "armL", MAIN, "shell", 26); EJ("handL", 88, 890, 0.086, 60, 55, 48, "armL", STEEL, "metal"); [SP(f"clL{i}", [(x, y, 0.110), (u_, v, 0.120)], [16, 1.2], "armL", CLAW) for i, (x, y, u_, v) in enumerate(((44, 905, 46, 970), (66, 905, 72, 976), (96, 885, 98, 962)))]; SP("spL", [(100, 730, 0.060), (90, 660, 0.060), (80, 586, 0.056)], [17, 11, 1], "armL", CLAW)
    # legs like towers
    EL("thighR", 782, 872, 0.070, 132, 120, 120, "legR"); LIM("shinR", [(792, 930, 0.080), (796, 990, 0.090)], [104, 86], "legR"); EL("thighL", 312, 890, 0.030, 112, 118, 116, "legL"); LIM("shinL", [(320, 940, 0.040), (322, 990, 0.046)], [98, 82], "legL")
    H_("kneeR", [(652, 900, 0.150), (720, 902, 0.205), (800, 985, 0.215), (888, 986, 0.170), (905, 912, 0.120), (690, 1015, 0.150), (800, 905, 0.200), (780, 950, 0.080)], "legR", MAIN, 4); H_("kneeL", [(206, 905, 0.110), (300, 900, 0.165), (368, 918, 0.140), (358, 1018, 0.140), (252, 988, 0.150), (222, 985, 0.100), (290, 960, 0.040)], "legL", MAIN, 4)
    for bn, x, y, d, C_ in (("legR", 796, 1040, 0.105, ((766, 1040, 768, 1094), (822, 1040, 834, 1094), (872, 1032, 912, 1084))), ("legL", 316, 1042, 0.060, ((226, 1030, 166, 1074), (262, 1036, 212, 1084), (306, 1046, 272, 1098)))): EL("foot" + bn, x, y, d + 0.012, 108, 54, 98, bn, STEEL); [SP(f"toe{bn}{i}", [(a_, b_, d + 0.075), (u_, v, d + 0.110)], [25, 1.5], bn, CLAW) for i, (a_, b_, u_, v) in enumerate(C_)]
    SP("tail", [(820, 880, -0.10), (900, 900, -0.14), (980, 925, -0.16), (1050, 920, -0.17)], [120, 104, 78, 40], "tail", MAIN, "shell", 30); [band(f"band{i}", x, y, z, DX / KX * 0.97 - UP * 0.16, r, 13, "tail", STEEL, "metal") for i, (x, y, z, r) in enumerate(((925, 908, -0.146, 106), (1012, 926, -0.162, 72)))]; SP("tip", [(1056, 905, -0.17), (1098, 868, -0.17)], [24, 6], "tail", STEEL, "metal")
    # the wedge of a helm over a small face
    EL("facep", 312, 552, 0.172, 66, 62, 76, "head"); H_("jawp", [(258, 625, 0.200), (330, 545, 0.200), (385, 560, 0.150), (378, 620, 0.150), (322, 706, 0.195), (300, 560, 0.080), (330, 620, 0.210)], "head", MAIN, 4)
    H_("helm", [(190, 500, 0.140), (190, 455, 0.110), (245, 405, 0.100), (258, 512, 0.225), (335, 508, 0.235), (440, 340, 0.040), (516, 290, -0.040), (525, 385, -0.010), (482, 495, 0.130), (330, 420, -0.110), (470, 330, -0.150), (505, 420, -0.120), (240, 470, 0.0)], "head", MAIN, 4)
    H_("chkL", [(190, 490, 0.140), (204, 548, 0.176), (254, 630, 0.205), (264, 596, 0.215), (268, 548, 0.225), (330, 506, 0.235), (240, 500, 0.215), (220, 540, 0.120)], "head", MAIN, 4); H_("chkR", [(334, 504, 0.232), (384, 520, 0.215), (420, 578, 0.185), (482, 492, 0.130), (430, 470, 0.180), (400, 510, 0.110)], "head", MAIN, 4)
    SP("nose", [(214, 500, 0.150), (203, 410, 0.140), (189, 312, 0.126)], [30, 20, 1.2], "head", CLAW); drum("sock", 412, 462, 0.200, N * 0.8 - E * 0.6, ((36, STEEL),), "head"); SP("hornR", [(425, 455, 0.180), (340, 432, 0.235), (252, 411, 0.275)], [31, 20, 1.2], "head", CLAW); SP("hornL", [(200, 440, 0.040), (160, 426, 0.030), (118, 411, 0.020)], [22, 13, 1], "head", CLAW)
    [mark(f"hole{i}", oval(x, y, rx, ry, a), ["helm", "chkL"], "head", BLACK) for i, (x, y, rx, ry, a) in enumerate(((453, 403, 24, 15, 20), (484, 352, 16, 9, 12), (231, 533, 14, 16, 0)))]
    mark("grin", [(258, 626), (262, 588), (294, 572), (300, 556), (333, 543), (331, 568), (306, 580), (298, 598), (268, 602)], ["facep", "jawp"], "head", RED, 0.010, step=8.0)
    EYE = [(-1.0, -0.8), (0.0, 0.1), (1.0, 1.0), (0.75, 0.0), (0.4, -0.95), (-0.3, -0.95)]; face([(302, 533, 0.0, N * 0.98 - E * 0.10)], (0.026, 0.022), EYE, iris(CYAN, CYAN, INK, -0.35, -0.35, (0.5, 0.5), (0.20, 0.28)), "#C8CCD0")


if __name__ == "__main__":
    aggronmega(*args())
