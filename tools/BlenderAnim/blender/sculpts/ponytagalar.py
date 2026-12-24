# Galarian Ponyta sculpted again from nothing, from its two pictures: a white foal under a great cloud of lilac mane, its
# tail a second cloud going to mint, puffs at its hooves and one large dark eye.
# Traced in its 3D picture's own pixels, 1120 to the side, each part with a depth toward the viewer.
#   blender --background --factory-startup --python sculpts/ponytagalar.py -- <the export's Ponyta-Galar.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, slab, ring_band, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
MAIN, SHADE, LILAC, LILACDK, MINT, MINTDK, PUR, INK = "#F5F2F6", "#D2CAD6", "#E0C2EC", "#C2A2D2", "#90E8D8", "#6CC6B8", "#48126C", "#17131A"
B = L_.Short(275, 549, 0.00180, 0.72); Q = B.q / 2; at = lambda x, y, d=0.0: B.at(x / 2, y / 2, d); E = unit(*B.E); DX = np.array(B.E) * Q; N = B.N; UP = np.array([0, 0, 1.0]); KX = float(np.linalg.norm(DX))


def ponytagalar(src, out_):
    k = Kit(src, coat="fur"); b = k.bird = g.Bird(k); SH = {}; X = lambda P: B.back(P)[0] * 2.0
    def A(n, s, bone="body", c=MAIN): SH[n] = s; b.add(n, outward(s), c, bone)                                     # fused
    def J(n, s, bone, c, m="skin"): SH[n] = s; b.add(n, outward(s), c, bone, fuse=False, surface=m)                  # loose
    T = lambda L, R, sg=26: tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=9); LIM = lambda n, L, R, bone="body", c=MAIN, sg=26: A(n, T(L, R, sg), bone, c); SP = lambda n, L, R, bone="body", c=MAIN, m="shell", sg=18: J(n, T(L, R, sg), bone, c, m)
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
    LIM("trunk", [(330, 670, 0.0), (430, 688, 0.0), (545, 682, 0.0)], [86, 90, 88]); EL("chest", 318, 670, 0.0, 80, 112, 84); LIM("neck", [(318, 630, 0.0), (296, 545, 0.006), (276, 480, 0.010)], [74, 60, 60], "head"); EL("head", 246, 500, 0.020, 112, 92, 92, "head"); LIM("muz", [(176, 536, 0.034), (122, 556, 0.040)], [58, 44], "head"); mark("nos", oval(98, 575, 4, 10, 20, 10), ["muz"], "head", PUR, 0.006, step=6.0)
    sheet("ear", [(252, 392), (330, 374), (446, 385), (354, 500), (286, 440)], 0.090, 0.026, MAIN, "earR"); sheet("earin", [(286, 431), (342, 408), (426, 403), (342, 489)], 0.106, 0.012, PUR, "earR"); LIM("earL", [(200, 420, -0.060), (226, 370, -0.080), (262, 330, -0.090)], [20, 18, 2], "earL")
    # the cloud of the mane
    for i, (x, y, d, rx, ry, rz) in enumerate(((318, 296, 0.0, 118, 78, 96), (228, 318, 0.020, 76, 58, 80), (420, 324, -0.010, 82, 80, 84), (436, 436, -0.020, 68, 92, 70), (196, 392, 0.040, 60, 44, 60), (380, 400, -0.030, 90, 90, 70), (300, 350, 0.040, 70, 50, 56))): EL(f"puff{i}", x, y, d, rx, ry, rz, "head", LILAC, 0, 4)
    SP("lock", [(258, 384, 0.090), (222, 432, 0.126), (142, 462, 0.120)], [44, 36, 6], "head", LILAC, "fur"); SP("lock2", [(190, 400, 0.080), (142, 420, 0.090), (128, 456, 0.090)], [26, 18, 4], "head", LILAC, "fur"); SP("horn", [(170, 410, 0.110), (154, 368, 0.112), (136, 330, 0.112)], [23, 16, 1.4], "head", PUR); band("hr", 162, 384, 0.111, -DX / KX * 0.35 + UP * 0.93, 21, 5, "head", MAIN)
    EL("mint1", 426, 556, -0.020, 50, 54, 50, "head", MINT); EL("mint2", 196, 680, -0.030, 62, 104, 56, "head", MINT); EL("mint3", 214, 790, -0.030, 50, 60, 44, "head", MINT); [LIM(f"mt{i}", [(x, y, d), ((x + u_) / 2, (y + v) / 2 + 6, d), (u_, v, d)], [r, r * 0.66, 1.5], "head", MINT) for i, (x, y, u_, v, r, d) in enumerate(((214, 268, 243, 197, 24, 0.0), (208, 330, 174, 252, 20, 0.020), (462, 344, 523, 299, 28, -0.010), (170, 790, 82, 772, 30, -0.030), (190, 830, 118, 874, 32, -0.030), (230, 810, 276, 882, 28, -0.030)))]
    # legs in their puffs
    for bn, L, R, p_, h in (("legR", [(332, 740, 0.060), (358, 850, 0.070), (366, 960, 0.070)], [66, 38, 27], ((345, 1006, 0.080, 66, 52, 62), (330, 964, 0.076, 36, 32, 44), (378, 966, 0.076, 34, 30, 42)), (320, 1078, 0.080)), ("legL", [(292, 760, -0.050), (302, 860, -0.050), (292, 936, -0.050)], [48, 31, 25], ((254, 984, -0.050, 54, 46, 52), (240, 940, -0.050, 32, 30, 38), (300, 942, -0.050, 32, 28, 38)), (244, 1046, -0.050)), ("hindR", [(580, 716, 0.050), (606, 810, 0.056), (652, 862, 0.056), (656, 940, 0.056)], [76, 50, 30, 25], ((652, 990, 0.060, 60, 50, 56), (628, 946, 0.060, 32, 30, 40), (684, 946, 0.060, 32, 30, 40)), (634, 1058, 0.060)), ("hindL", [(480, 770, -0.060), (494, 830, -0.060), (482, 910, -0.060)], [50, 29, 25], ((468, 964, -0.060, 54, 48, 50), (440, 924, -0.060, 30, 28, 36), (494, 922, -0.060, 30, 28, 36)), (448, 1026, -0.060))):
        LIM("l" + bn, L, R, bn); [EL(f"p{bn}{i}", *q_, bn, LILAC, 0, 4) for i, q_ in enumerate(p_)]; x, y, z = h; band("h" + bn, x, y - 4, z, UP, 40, 24, bn, PUR, "shell"); x, y, z = p_[0][:3]; SP("tu" + bn, [(x + 44, y + 24, z), (x + 70, y + 26, z), (x + 88, y + 2, z)], [15, 10, 1], bn, LILAC, "fur")
    # the cloud of the tail
    for i, (x, y, d, rx, ry, rz, c_) in enumerate(((640, 530, -0.020, 84, 92, 84, LILAC), (730, 480, -0.020, 90, 76, 84, LILAC), (850, 498, -0.020, 90, 82, 84, LILAC), (930, 580, -0.020, 76, 76, 80, LILAC), (780, 610, -0.010, 110, 100, 90, LILAC), (884, 730, -0.010, 120, 90, 90, MINT), (790, 760, -0.010, 60, 60, 70, MINT), (980, 700, -0.020, 60, 74, 74, MINT), (890, 850, -0.010, 134, 90, 90, MINT), (950, 790, -0.020, 74, 80, 78, MINT))): EL(f"tl{i}", x, y, d, rx, ry, rz, "tail", c_, 0, 4)
    [LIM(f"tt{i}", [(x, y, -0.010), ((x + u_) / 2, (y + v) / 2 + 6, -0.010), (u_, v, -0.010)], [r, r * 0.7, 1.5], "tail", MINT) for i, (x, y, u_, v, r) in enumerate(((730, 416, 676, 366, 26), (784, 418, 738, 353, 28), (970, 640, 1024, 576, 32), (790, 800, 720, 808, 28), (830, 910, 768, 926, 30), (880, 920, 972, 970, 40), (930, 890, 982, 896, 30), (860, 930, 918, 1010, 36)))]
    shade(["trunk", "chest", "neck"], SHADE, 0.45); EYE = [(-0.92, -0.80), (-0.98, -0.30), (-0.92, 0.25), (-0.68, 0.68), (-0.30, 0.92), (0.15, 0.98), (0.60, 0.80), (0.92, 0.40), (0.98, 0.0), (0.80, -0.38), (0.45, -0.68), (0.0, -0.88), (-0.50, -0.96)]
    def look(u_, v): c = np.tile(srgb(PUR), (len(u_), 1)); c[np.hypot((u_ + 0.42) / 0.30, (v - 0.34) / 0.42) < 1] = srgb("#FFFFFF"); c[(v < -0.44 + 0.35 * u_) & (v < -0.20)] = srgb(MINT); return c
    face([(230, 510, 0.0, N * 0.99), (150, 500, -0.02, N * 0.30 - E * 0.94)], (0.0275, 0.0350), EYE, look, MAIN, lw=0.20)


if __name__ == "__main__":
    ponytagalar(*args())
