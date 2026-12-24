# Giratina in its Origin Forme sculpted again from nothing, from its two pictures: a banded serpent curled on itself, a
# gold helm and ruff, six dark streamers with red claws and gold-tipped spikes along its length.
# Traced in its 3D picture's own pixels, 1120 to the side, each part with a depth toward the viewer.
#   blender --background --factory-startup --python sculpts/giratinaorigin.py -- <the export's Giratina-Origin.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, slab, ring_band, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
MAIN, DARK, RED, GOLD, YELLOW, OCHRE, INK = "#A9B1B8", "#4B4F54", "#C00C28", "#F6C21A", "#FBEA14", "#D69C10", "#17131A"
B = L_.Short(275, 549, 0.00230, 0.70); Q = B.q / 2; at = lambda x, y, d=0.0: B.at(x / 2, y / 2, d * 1.0); E = unit(*B.E); DX = np.array(B.E) * Q; N = B.N; UP = np.array([0, 0, 1.0]); KX = float(np.linalg.norm(DX))


def giratinaorigin(src, out_):
    k = Kit(src, coat="skin"); b = k.bird = g.Bird(k); SH = {}; X = lambda P: B.back(P)[0] * 2.0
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
            V, F = SH[n]; V = np.array(V); p = np.column_stack([X(V), V @ N / 1.0]); R += [p[[f[0], f[i], f[i + 1]]] for f in F for i in range(1, len(f) - 1)]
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
    def face(places, half, out, look, lid, lids=None, **kw): b.build(voxel=0.0090, smooth=4, band=0.003, wband=0.034); L_.eyes(b, k, B, [(at(x, y, d), n) for x, y, d, n in places], half, out, look, lid, **{**dict(rimwide=1.18, cut=(0.12, 0.35), shut=1.0, lw=0.26), **kw}); k.export(out_)
    def iris(white, col, pupil=INK, cx=0.0, cy=0.0, r=(0.46, 0.66), p=(0.18, 0.44)):
        def look(u_, v): c = np.tile(srgb(white), (len(u_), 1)); c[np.hypot((u_ - cx) / r[0], (v - cy) / r[1]) < 1] = srgb(col); c[np.hypot((u_ - cx) / p[0], (v - cy) / p[1]) < 1] = srgb(pupil); return c
        return look
    CL = [(222, 520, 42, "head"), (236, 610, 50, "seg6"), (264, 700, 62, "seg6"), (308, 800, 88, "seg5"), (376, 896, 108, "seg4"), (490, 950, 114, "seg3"), (620, 936, 114, "seg3"), (744, 880, 102, "seg2"), (832, 790, 88, "seg1"), (870, 700, 76, "seg1"), (868, 616, 66, "body"), (816, 558, 44, "tail"), (740, 530, 25, "tail"), (650, 514, 3, "tail")]
    W_ = np.array([(x, y, r) for x, y, r, bn in CL], float); W_ = np.vstack([2 * W_[0] - W_[1], W_, 2 * W_[-1] - W_[-2]]); cr = lambda i, t: 0.5 * (2 * W_[i + 1] + (W_[i + 2] - W_[i]) * t + (2 * W_[i] - 5 * W_[i + 1] + 4 * W_[i + 2] - W_[i + 3]) * t * t + (3 * W_[i + 1] - W_[i] - 3 * W_[i + 2] + W_[i + 3]) * t ** 3)
    for i in range(len(CL) - 1): R_ = [cr(i, t) for t in np.linspace(0, 1, 6)]; A(f"cl{i}", tube([at(q[0], q[1], 0.0) for q in R_], [max(q[2], 2.0) * Q for q in R_], seg=36, per=3), CL[i + 1][3], MAIN)
    FN = np.concatenate([[cr(i, t)[:2] for t in np.linspace(0, 1, 40)] for i in range(len(CL) - 1)]); LN = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(FN, axis=0), axis=1))])
    def along(P): p = X(P); return LN[np.array([((FN - a) ** 2).sum(1).argmin() for a in p])]
    where = lambda x, y: LN[((FN - (x, y)) ** 2).sum(1).argmin()]; ring_ = lambda x, y, h, c: b.paint((lambda s0: lambda P: smoothstep(h + 5, h - 5, abs(along(P) - s0)))(where(x, y)), c, on=["cl"])
    b.paint(lambda P: smoothstep(where(430, 930) + 2, where(430, 930) - 2, along(P)), DARK, on=["cl"]); [ring_(*a) for a in ((228, 572, 12, RED), (240, 628, 14, RED), (262, 696, 20, RED), (304, 792, 33, RED), (366, 884, 34, RED), (560, 944, 50, DARK), (572, 942, 22, RED), (716, 894, 44, DARK), (722, 890, 17, RED), (868, 620, 36, DARK), (868, 620, 18, RED), (780, 545, 13, RED))]; mark("gsp", [(348, 736), (420, 690), (470, 740), (430, 776), (392, 880), (368, 800)], ["cl2", "cl3", "cl4"], "seg5", MAIN, 0.008, step=9.0)
    # helm
    EL("skull", 118, 474, 0.0, 66, 60, 54, "head", GOLD); H_("helm", [(x, y, d) for d in (-0.052, 0.052) for x, y in ((150, 412), (212, 398), (250, 520), (150, 552), (120, 430))] + [(311, 354, 0.050), (311, 354, -0.050), (256, 512, 0.060), (256, 512, -0.060), (190, 470, 0.090), (190, 470, -0.090)], "head", YELLOW, 6); H_("chn", [(52, 569, 0.0), (40, 526, 0.030), (40, 526, -0.030), (70, 545, 0.050), (70, 545, -0.050), (150, 552, 0.060), (150, 552, -0.060), (150, 520, 0.050), (150, 520, -0.050), (60, 520, 0.0)], "head", GOLD, 5); EJ("dom", 106, 442, 0.0, 46, 36, 44, "head", "#C6CCD2", "shell")
    SP("hr0", [(40, 490, 0.020), (46, 440, 0.030), (80, 384, 0.030), (131, 330, 0.030)], [14, 14, 14, 1.8], "head", OCHRE, "shell", 8); SP("hr1", [(150, 480, 0.060), (170, 440, 0.060), (164, 404, 0.060), (147, 364, 0.060)], [22, 20, 12, 1.8], "head", GOLD, "shell", 8); hd = ["skull", "chn"]; mark("eb", [(48, 536), (60, 512), (100, 500), (144, 486), (128, 522), (64, 541)], hd, "head", "#141216", 0.010, step=7.0); SP("bk", [(68, 466, 0.070), (66, 500, 0.084), (62, 536, 0.080)], [9, 12, 2], "head", GOLD, "shell", 8)
    # the ruff
    [sheet(f"rf{i}", O, d, 0.024, c, bn, "shell") for i, (O, d, c, bn) in enumerate((([(262, 470), (318, 425), (334, 480), (370, 512), (354, 562), (300, 612), (232, 662), (268, 590), (284, 520)], 0.100, YELLOW, "seg6"), ([(350, 560), (404, 515), (394, 558), (415, 580), (394, 640), (330, 690), (262, 708), (308, 640), (330, 590)], 0.116, YELLOW, "seg6"), ([(380, 625), (440, 590), (434, 625), (467, 642), (410, 700), (300, 747), (346, 690)], 0.132, YELLOW, "seg6"), ([(70, 556), (160, 560), (206, 640), (190, 700), (160, 752), (125, 712), (130, 680), (104, 640)], -0.070, OCHRE, "seg6"), ([(240, 470), (300, 440), (340, 500), (320, 600), (250, 640)], -0.110, OCHRE, "seg6"), ([(280, 560), (350, 560), (400, 620), (340, 700), (270, 700)], -0.126, OCHRE, "seg6")))]
    # six streamers
    [(SP(f"te{i}", L, R, bn, DARK, "skin", 22), SP(f"tc{i}", [K0, K1], [k, 1.8], bn, RED, "shell", 10)) for i, (L, R, bn, K0, K1, k) in enumerate((
        ([(290, 440, 0.030), (390, 270, 0.070), (510, 224, 0.110), (640, 212, 0.140), (780, 148, 0.160), (900, 112, 0.170), (962, 114, 0.170)], [18, 42, 48, 54, 48, 53, 46], "tendrilR0", (996, 124, 0.170), (1064, 146, 0.170), 32),
        ([(350, 490, 0.040), (490, 346, 0.090), (650, 334, 0.140), (790, 276, 0.170), (900, 266, 0.180), (1004, 270, 0.180)], [22, 42, 51, 48, 52, 49], "tendrilR1", (1036, 278, 0.180), (1102, 298, 0.180), 32),
        ([(410, 590, 0.060), (540, 500, 0.110), (690, 454, 0.150), (830, 428, 0.180), (930, 400, 0.190), (1032, 406, 0.190)], [16, 38, 43, 40, 53, 46], "tendrilR2", (1064, 416, 0.190), (1128, 438, 0.190), 31),
        ([(190, 420, -0.040), (206, 290, -0.090), (296, 184, -0.130), (430, 172, -0.150), (520, 110, -0.160), (604, 106, -0.160)], [18, 34, 46, 50, 52, 44], "tendrilL0", (634, 108, -0.160), (682, 112, -0.160), 26),
        ([(300, 440, -0.080), (380, 310, -0.140), (510, 308, -0.190), (640, 290, -0.210), (720, 250, -0.220)], [18, 46, 44, 44, 40], "tendrilL1", (746, 240, -0.220), (794, 222, -0.220), 25),
        ([(340, 540, -0.090), (440, 456, -0.150), (530, 466, -0.190), (630, 500, -0.200), (736, 482, -0.200)], [18, 46, 44, 42, 34], "tendrilL2", (760, 480, -0.200), (806, 474, -0.200), 22)))]
    # spikes
    [(SP(f"sg{i}", [A_, B_], [r, r * 0.94], bn, MAIN, "skin", 20), SP(f"sy{i}", [B_, C_], [r * 0.98, 1.8], bn, c, "shell", 16)) for i, (A_, B_, C_, r, bn, c) in enumerate((((492, 812, 0.170), (572, 803, 0.190), (742, 783, 0.200), 44, "seg4", GOLD), ((626, 910, 0.180), (686, 914, 0.200), (840, 915, 0.210), 44, "seg3", GOLD), ((726, 876, 0.120), (790, 879, 0.130), (919, 881, 0.140), 26, "seg2", GOLD), ((250, 826, -0.060), (170, 825, -0.080), (71, 824, -0.080), 32, "seg4", OCHRE), ((330, 920, -0.080), (276, 934, -0.090), (179, 937, -0.090), 30, "seg4", OCHRE)))]
    [SP(f"gs{i}", [A_, C_], [r, 1.8], bn, GOLD, "shell", 14) for i, (A_, C_, r, bn) in enumerate((((820, 662, 0.0), (659, 669, 0.0), 30, "body"), ((916, 664, 0.0), (1082, 672, 0.0), 30, "body"), ((776, 566, 0.0), (697, 649, 0.0), 24, "tail"), ((806, 534, 0.0), (886, 456, 0.0), 24, "tail")))]
    EYE = [(-1.0, -0.5), (-0.1, 0.4), (0.9, 0.95), (0.9, 0.0), (0.2, -0.8), (-0.6, -0.9)]; face([(114, 503, 0.110, N * 0.98 + E * 0.05)], (0.0260, 0.0170), EYE, iris("#141216", "#E0142C", "#141216", 0.0, 0.0, (0.42, 0.72), (0.14, 0.24)), "#141216", lw=0.24, lift=0.016)


if __name__ == "__main__":
    giratinaorigin(*args())
