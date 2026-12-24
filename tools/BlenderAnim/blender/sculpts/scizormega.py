# Mega Scizor sculpted again from nothing, from its two pictures: a red insect of steel, waist like a thread, two great
# pincers with teeth of red and white held out, legs like blades, torn glassy wings.
# Traced in its 3D picture's own pixels, 1120 to the side, each part with a depth toward the viewer.
#   blender --background --factory-startup --python sculpts/scizormega.py -- <the export's Scizor-Mega.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, slab, ring_band, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
MAIN, REDDK, DARK, DARKLT, WHITE, CYAN, WING, WINGDK, INK = "#E4303A", "#A81E2A", "#54575B", "#74787C", "#F4F2F2", "#18B8E0", "#B8CCD2", "#8AA2AA", "#17131A"
B = L_.Short(280, 549, 0.0019, 0.70); Q = B.q / 2; at = lambda x, y, d=0.0: B.at(x / 2, y / 2, d); E = unit(*B.E); DX = np.array(B.E) * Q; N = B.N; UP = np.array([0, 0, 1.0]); KX = float(np.linalg.norm(DX))


def scizormega(src, out_):
    k = Kit(src, coat="shell"); b = k.bird = g.Bird(k); SH = {}; X = lambda P: B.back(P)[0] * 2.0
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
    # body: breast, thread of a waist, abdomen
    EL("breast", 546, 432, 0.0, 62, 56, 56); LIM("waist", [(542, 460, 0.0), (538, 512, 0.0), (548, 560, 0.0)], [32, 24, 44]); LIM("abd", [(545, 550, 0.0), (532, 630, 0.010), (512, 710, 0.020), (500, 792, 0.024)], [52, 82, 70, 6]); LIM("neck", [(540, 420, 0.0), (532, 370, 0.010)], [26, 24], "head")
    for i, (x, y, r, d) in enumerate(((512, 560, 50, 0.018), (500, 606, 56, 0.030), (486, 656, 46, 0.040))): SP(f"plate{i}", [(x + 4, y - 32, d + 0.010), (x, y, d + 0.040), (x - 6, y + 34, d + 0.034)], [r * 0.66, r * 0.92, r * 0.52], "body", DARK); 
    SP("platet", [(478, 690, 0.080), (464, 716, 0.082)], [18, 1], "body", DARK)
    # head, its three horns and the visor
    EL("head", 530, 322, 0.020, 72, 66, 64, "head", a=8); SP("hornC", [(532, 292, 0.016), (538, 210, 0.004), (541, 133, -0.004)], [42, 25, 1.2], "head", MAIN); SP("hornL", [(482, 300, 0.012), (450, 256, 0.006), (430, 221, 0.0)], [34, 20, 1.2], "head", MAIN); SP("hornR", [(572, 306, 0.0), (622, 244, -0.014), (662, 189, -0.022)], [36, 23, 1.2], "head", MAIN)
    mark("visor", [(489, 253), (514, 300), (560, 306), (600, 289), (556, 334), (522, 356), (514, 388), (494, 372), (474, 340), (437, 307), (479, 312)], ["head", "hornC", "hornL", "hornR"], "head", DARK, 0.012, step=9.0)
    # shoulders and arms
    for s, bn, c1, L in ((1, "armR", (630, 424, 0.030), [(640, 430, 0.050), (690, 428, 0.080), (735, 420, 0.110)]), (-1, "armL", (474, 428, -0.020), [(462, 430, -0.030), (420, 428, -0.030), (372, 422, -0.020)])): drum("shR" if s > 0 else "shL", *c1, E * s * 0.95 + N * 0.30, ((54, DARK), (38, DARKLT)), bn, "shell"); SP("rod" + bn, L, [24, 17, 24], bn, MAIN)
    # the pincers: a red jaw over a white one, dark between
    for bn, z, hub, U_, L_o, M, TU, TD, TW, SPK in (("armR", 0.120, (745, 396), ([(748, 400), (842, 322), (950, 262), (1040, 256), (1078, 312)], [62, 72, 74, 62, 18]), ([(782, 440), (862, 500), (940, 538), (1000, 526)], [34, 50, 50, 24]), ([(782, 404), (880, 424), (960, 444), (1010, 470)], [30, 40, 34, 10]), ((858, 402, 870, 442), (912, 382, 926, 430), (974, 356, 992, 406), (1050, 320, 1062, 380)), ((820, 392, 832, 412), (896, 362, 904, 398), (950, 336, 960, 380), (1018, 304, 1034, 352)), ((850, 478, 854, 430), (902, 506, 896, 424), (948, 520, 946, 454), (996, 530, 998, 485)), ((834, 520, 838, 566), (884, 548, 886, 596), (936, 570, 934, 630))),
        ("armL", -0.020, (350, 412), ([(346, 424), (262, 326), (170, 266), (84, 256), (38, 316)], [60, 68, 66, 56, 14]), ([(306, 452), (226, 482), (140, 506), (92, 486)], [32, 46, 45, 20]), ([(306, 416), (230, 420), (150, 430), (100, 456)], [28, 36, 30, 8]), ((232, 390, 235, 436), (186, 366, 183, 411), (128, 342, 122, 385), (60, 312, 55, 357)), ((266, 390, 262, 410), (206, 350, 206, 392), (148, 326, 146, 372), (84, 296, 82, 342)), ((248, 456, 243, 410), (200, 474, 206, 406), (152, 486, 152, 430), (104, 500, 100, 456)), ((262, 494, 262, 550), (206, 522, 208, 576), (150, 536, 154, 598)))):
        p3 = lambda P, dz=0.0: [(x, y, z + dz) for x, y in P]; SP("up" + bn, p3(U_[0]), U_[1], bn, MAIN, "shell", 26); SP("lo" + bn, p3(L_o[0], -0.006), L_o[1], bn, WHITE, "shell", 24); SP("mid" + bn, p3(M[0], -0.010), M[1], bn, DARK, "shell", 18)
        for nm, S, r, c_, dz in (("tu", [(x, y - 22, u_, v) for x, y, u_, v in TU], 24, MAIN, 0.024), ("td", TD, 24, DARK, 0.004), ("tw", [(x, y + 14, u_, v) for x, y, u_, v in TW], 19, WHITE, 0.022), ("sk", [(x, y - 16, u_, v) for x, y, u_, v in SPK], 15, WHITE, 0.0)): [SP(f"{nm}{bn}{i}", [(x, y, z + dz), (u_, v, z + dz)], [r, 1.2], bn, c_) for i, (x, y, u_, v) in enumerate(S)]
        drum("hub" + bn, *hub, z + 0.052, N, ((44, DARK), (23, CYAN)), bn)
    # hips and the blades of the legs
    EL("hipR", 610, 624, 0.040, 58, 66, 56, "legR", DARK); EL("hipL", 432, 616, -0.010, 58, 58, 52, "legL", DARK); LIM("knR", [(620, 660, 0.050), (636, 700, 0.056)], [24, 22], "legR", DARK); LIM("knL", [(416, 650, -0.010), (398, 700, -0.010)], [24, 22], "legL", DARK)
    for bn, L, R, tip in (("legR", [(646, 684, 0.056), (690, 790, 0.066), (760, 930, 0.074), (806, 1024, 0.078)], [50, 60, 44, 20], [(798, 1000, 0.078), (838, 1097, 0.080)]), ("legL", [(388, 676, -0.010), (352, 780, -0.006), (286, 920, 0.0), (240, 1010, 0.004)], [46, 54, 40, 18], [(240, 990, 0.004), (202, 1080, 0.006)])): SP("blade" + bn, L, R, bn, MAIN, "shell", 6); SP("tip" + bn, tip, [22, 1.2], bn, WHITE, "shell", 6)
    # wings
    SP("elyR", [(612, 392, -0.040), (650, 320, -0.060), (694, 258, -0.074)], [30, 36, 2], "wingR", MAIN); sheet("wR", [(646, 366), (688, 262), (752, 208), (808, 184), (826, 206), (804, 286), (742, 350), (690, 392)], -0.080, 0.006, WING, "wingR"); sheet("wRl", [(606, 480), (650, 452), (700, 450), (722, 490), (704, 536), (656, 563), (622, 530)], -0.080, 0.006, WING, "wingR"); sheet("wL", [(560, 236), (568, 178), (580, 214), (584, 300), (566, 330)], -0.110, 0.006, WING, "wingL")
    [SP(f"vein{i}", [(x, y, -0.080), ((x + u_) / 2, (y + v) / 2 - 8, -0.080), (u_, v, -0.080)], [5, 5, 2], "wingR", WINGDK, "skin", 8) for i, (x, y, u_, v) in enumerate(((672, 372, 762, 236), (680, 356, 806, 212), (690, 380, 800, 280), (626, 476, 688, 540), (640, 470, 712, 506)))]
    shade(["abd", "breast"], REDDK, 0.45); EYE = [(-1.0, -0.15), (-0.1, 0.35), (0.6, 0.95), (1.0, 1.0), (0.9, 0.0), (0.3, -0.75), (-0.6, -0.80)]; face([(548, 342, 0.0, N * 0.98 + E * 0.05), (482, 344, -0.02, N * 0.42 - E * 0.90)], (0.024, 0.020), EYE, iris("#F6F6F6", "#1E86C0", INK, -0.30, -0.15, (0.44, 0.72), (0.16, 0.4)), MAIN)


if __name__ == "__main__":
    scizormega(*args())
