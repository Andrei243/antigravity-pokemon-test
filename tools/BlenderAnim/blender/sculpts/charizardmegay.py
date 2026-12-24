# Mega Charizard Y sculpted again from nothing, from its two pictures: seated on its coiled tail under tall folded wings,
# small wings on its forearms, three horns swept back.
# Traced in its 3D picture's own pixels, 1120 to the side, each part with a depth toward the viewer.
#   blender --background --factory-startup --python sculpts/charizardmegay.py -- <the export's Charizard-Mega-Y.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, slab, ring_band, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
MAIN, CREAM, TEAL, WHITE, FLAME, GOLD, SHADE, INK = "#F8980E", "#F8EC88", "#0C6782", "#FAFAF6", "#FF4420", "#F4DA10", "#D07006", "#17131A"
B = L_.Short(280, 549, 0.00230, 0.78); Q = B.q / 2; at = lambda x, y, d=0.0: B.at(x / 2, y / 2, d * 1.20); E = unit(*B.E); DX = np.array(B.E) * Q; N = B.N; UP = np.array([0, 0, 1.0]); KX = float(np.linalg.norm(DX))


def charizardmegay(src, out_):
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
            V, F = SH[n]; V = np.array(V); p = np.column_stack([X(V), V @ N / 1.20]); R += [p[[f[0], f[i], f[i + 1]]] for f in F for i in range(1, len(f) - 1)]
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
    LIM("trunk", [(556, 530, 0.0), (590, 630, 0.0), (594, 740, 0.0), (574, 840, 0.0), (550, 890, 0.0)], [54, 74, 86, 112, 100], "body", MAIN, 34); LIM("neck", [(566, 550, 0.0), (548, 470, 0.0), (510, 410, 0.0)], [52, 48, 52], "head"); on = ["trunk", "neck"]; mark("bel", [(496, 492), (530, 476), (566, 512), (604, 572), (640, 650), (662, 740), (668, 830), (648, 926), (560, 972), (470, 960), (500, 860), (530, 760), (536, 640), (522, 560)], on, "body", CREAM, 0.008, cut=3)
    # head
    EL("skull", 484, 408, 0.0, 64, 50, 54, "head"); LIM("snt", [(446, 420, 0.0), (396, 436, 0.0), (374, 444, 0.0)], [42, 27, 19], "head"); LIM("jaw", [(506, 446, 0.0), (446, 470, 0.0), (396, 478, 0.0)], [38, 22, 12], "head", CREAM); SP("fg", [(406, 450, 0.040), (400, 476, 0.044)], [10, 1.6], "head", WHITE); SP("hn0", [(500, 384, 0.0), (556, 316, 0.0), (628, 248, 0.0)], [34, 27, 1.8], "head", MAIN, "scales"); SP("hn1", [(510, 394, 0.050), (540, 372, 0.056), (580, 348, 0.056)], [16, 14, 1.8], "head", MAIN, "scales"); SP("hn2", [(452, 372, 0.030), (461, 337, 0.030)], [13, 1.6], "head", MAIN, "scales"); mark("nos", oval(376, 432, 6, 4), ["snt"], "head", SHADE, 0.004, step=4.0)
    # wings
    sheet("wL", [(358, 205), (322, 320), (314, 450), (300, 535), (210, 625), (130, 690), (95, 915), (68, 860), (90, 740), (126, 670), (110, 630), (25, 730), (90, 570), (130, 500), (255, 380), (290, 280)], -0.060, 0.016, MAIN, "wingL", "scales"); sheet("wLt", [(310, 480), (370, 560), (430, 600), (504, 600), (430, 650), (330, 645), (225, 678), (208, 622), (300, 535)], -0.090, 0.012, TEAL, "wingL"); SP("wLa", [(520, 596, -0.050), (430, 588, -0.060), (340, 500, -0.050), (306, 440, -0.040), (316, 320, -0.045), (358, 205, -0.050)], [18, 16, 14, 18, 14, 2], "wingL", MAIN, "scales"); SP("wLr", [(304, 520, -0.046), (190, 640, -0.046), (110, 760, -0.050), (94, 912, -0.050)], [12, 11, 9, 2], "wingL", MAIN, "scales"); SP("wLs", [(304, 500, -0.050), (200, 540, -0.050), (120, 610, -0.050), (28, 726, -0.054)], [9, 7, 6, 2], "wingL", SHADE, "scales")
    sheet("wR", [(716, 253), (770, 290), (795, 370), (900, 455), (970, 540), (990, 610), (986, 690), (966, 650), (972, 740), (922, 862), (940, 700), (910, 620), (850, 540), (790, 490), (755, 450), (748, 340)], -0.080, 0.016, MAIN, "wingR", "scales"); sheet("wRt", [(630, 575), (700, 540), (760, 475), (850, 540), (895, 620), (830, 605), (780, 612), (720, 605)], -0.110, 0.012, TEAL, "wingR"); SP("wRa", [(620, 566, -0.060), (690, 532, -0.080), (762, 462, -0.076), (764, 350, -0.076), (717, 253, -0.080)], [20, 16, 18, 14, 2], "wingR", MAIN, "scales"); SP("wRr", [(766, 460, -0.066), (870, 550, -0.066), (944, 660, -0.070), (924, 860, -0.074)], [11, 10, 9, 2], "wingR", MAIN, "scales")
    # arms with their own small wings
    LIM("aR", [(630, 610, 0.020), (690, 668, 0.040), (764, 706, 0.050)], [36, 26, 16], "armR"); sheet("fR", [(685, 468), (740, 530), (795, 628), (772, 714), (742, 690), (676, 546), (712, 520)], 0.050, 0.014, MAIN, "armR", "scales"); [SP(f"cR{i}", [(766 + 5 * i, 712, 0.050 + 0.010 * i), (u_, v, 0.060 + 0.010 * i)], [8, 1.6], "armR", WHITE) for i, (u_, v) in enumerate(((764, 744), (778, 748), (792, 732)))]
    LIM("aL", [(520, 610, 0.050), (478, 690, 0.100), (546, 786, 0.140)], [40, 34, 18], "armL"); sheet("fL", [(290, 540), (372, 606), (394, 590), (470, 740), (536, 776), (524, 798), (430, 756), (340, 650)], 0.140, 0.014, MAIN, "armL", "scales"); SP("fLr", [(292, 544, 0.152), (400, 700, 0.156), (440, 754, 0.156), (530, 786, 0.150)], [4, 9, 10, 9], "armL", MAIN, "scales"); [SP(f"cL{i}", [(536 + 11 * i, 792, 0.150), (u_, v, 0.160)], [9, 1.6], "armL", WHITE) for i, (u_, v) in enumerate(((522, 814), (556, 822), (580, 816)))]
    # the tail coiled round behind, its flame up
    LIM("tl", [(440, 880, -0.080), (320, 836, -0.090), (290, 748, -0.120), (380, 716, -0.170), (520, 780, -0.220), (660, 840, -0.170), (760, 868, -0.120)], [84, 86, 64, 52, 46, 40, 25], "tail"); SP("tl2", [(740, 864, -0.130), (860, 893, -0.100), (984, 881, -0.090)], [30, 17, 5], "tail", MAIN, "scales"); mark("tb", [(212, 770), (236, 820), (300, 870), (360, 880), (350, 926), (280, 892), (226, 846), (208, 800)], ["tl"], "tail", CREAM, 0.007); [SP(f"ts{i}", [(x, y, -0.110), (u_, v, -0.110)], [15, 1.6], "tail", MAIN, "scales", 7) for i, (x, y, u_, v) in enumerate(((764, 858, 812, 824), (816, 872, 856, 836), (858, 882, 892, 846)))]
    EJ("fl0", 992, 846, -0.090, 46, 50, 44, "flame", GOLD, "glow"); SP("fl1", [(994, 834, -0.090), (1010, 760, -0.090), (1052, 690, -0.090), (1068, 620, -0.090), (1085, 532, -0.090)], [44, 48, 36, 20, 1.8], "flame", FLAME, "glow"); SP("fl2", [(990, 830, -0.056), (1006, 780, -0.044), (1026, 730, -0.050)], [30, 22, 2], "flame", "#FFA018", "glow")
    # legs
    EL("thL", 420, 894, 0.080, 78, 104, 84, "legL", MAIN, 14); LIM("shL", [(366, 960, 0.080), (332, 1040, 0.080), (338, 1062, 0.100)], [50, 42, 36], "legL"); EL("thR", 688, 896, 0.0, 74, 86, 84, "legR"); LIM("shR", [(642, 960, 0.030), (664, 1026, 0.030), (690, 1034, 0.050)], [44, 38, 30], "legR"); [SP(f"tc{i}", [(x, y, d), (u_, v, d + 0.020)], [15, 1.8], bn, WHITE) for i, (x, y, d, u_, v, bn) in enumerate(((316, 1062, 0.120, 324, 1100, "legL"), (346, 1064, 0.130, 366, 1102, "legL"), (372, 1056, 0.110, 406, 1096, "legL"), (680, 1040, 0.070, 712, 1070, "legR"), (700, 1034, 0.074, 738, 1070, "legR"), (712, 1024, 0.060, 758, 1066, "legR")))]
    shade(["trunk", "thL", "thR", "tl"], SHADE, 0.35); EYE = [(-1.0, -0.75), (-0.7, -0.05), (0.1, 0.5), (0.95, 1.0), (0.95, -0.6), (0.2, -0.85)]; face([(446, 406, 0.120, N * 0.99 - E * 0.08)], (0.0300, 0.0190), EYE, iris(WHITE, "#2088AA", INK, -0.05, 0.0, (0.36, 0.85), (0.14, 0.40)), MAIN, lw=0.30, lift=0.008)


if __name__ == "__main__":
    charizardmegay(*args())
