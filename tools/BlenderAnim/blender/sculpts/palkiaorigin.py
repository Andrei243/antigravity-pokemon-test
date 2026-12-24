# Palkia in its Origin Forme sculpted again from nothing, from its two pictures: a pale centaur's body on hooves, fluted
# armour on its forelegs, pearls at the shoulders ringed with violet, a streaming tail.
# Traced in its 3D picture's own pixels, 1120 to the side, each part with a depth toward the viewer.
#   blender --background --factory-startup --python sculpts/palkiaorigin.py -- <the export's Palkia-Origin.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, slab, ring_band, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
MAIN, PURPLE, PEARL, PEACH, WING, HOOF, SHADE, INK = "#F1DBEE", "#A750C2", "#F9BFA4", "#FCD8C4", "#E5ECFB", "#E9EFFA", "#CDAFCB", "#17131A"
B = L_.Short(245, 549, 0.00205, 0.72); Q = B.q / 2; at = lambda x, y, d=0.0: B.at((1120 - x) / 2, y / 2, d * 1.10); E = -unit(*B.E); DX = -np.array(B.E) * Q; N = B.N; UP = np.array([0, 0, 1.0]); KX = float(np.linalg.norm(DX))


def palkiaorigin(src, out_):
    k = Kit(src, coat="skin"); b = k.bird = g.Bird(k); SH = {}; X = lambda P: np.array([1120.0, 0.0]) + B.back(P)[0] * np.array([-2.0, 2.0])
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
    def face(places, half, out, look, lid, lids=None, **kw): b.build(voxel=0.0080, smooth=4, band=0.003, wband=0.034); L_.eyes(b, k, B, [(at(x, y, d), n) for x, y, d, n in places], half, out, look, lid, **{**dict(rimwide=1.18, cut=(0.12, 0.35), shut=1.0, lw=0.26), **kw}); k.export(out_)
    def iris(white, col, pupil=INK, cx=0.0, cy=0.0, r=(0.46, 0.66), p=(0.18, 0.44)):
        def look(u_, v): c = np.tile(srgb(white), (len(u_), 1)); c[np.hypot((u_ - cx) / r[0], (v - cy) / r[1]) < 1] = srgb(col); c[np.hypot((u_ - cx) / p[0], (v - cy) / p[1]) < 1] = srgb(pupil); return c
        return look
    LIM("trunk", [(726, 590, 0.0), (650, 620, 0.0), (560, 636, 0.0), (510, 650, 0.0)], [92, 84, 78, 70], "body", MAIN, 32); LIM("neck", [(716, 560, 0.0), (722, 470, 0.0), (736, 400, 0.0), (746, 330, 0.0), (770, 276, 0.0)], [78, 54, 44, 36, 34], "head", MAIN)
    # head
    EL("skull", 782, 246, 0.0, 60, 38, 40, "head"); SP("crs", [(762, 236, 0.0), (792, 206, 0.0), (831, 167, 0.0)], [30, 24, 1.8], "head", MAIN); SP("brw", [(724, 236, 0.046), (780, 226, 0.060), (842, 240, 0.040)], [9, 13, 3], "head", MAIN); SP("jaw", [(715, 210, 0.030), (734, 256, 0.050), (770, 290, 0.050), (820, 304, 0.036), (848, 276, 0.030)], [2, 15, 17, 14, 1.8], "head", MAIN); SP("fg", [(752, 290, 0.050), (754, 314, 0.050)], [10, 1.6], "head", MAIN); hd = ["skull"]; mark("mt", [(764, 246), (800, 240), (828, 250), (832, 278), (800, 278), (774, 268)], hd, "head", PURPLE, 0.007, step=7.0); mark("ey0", [(756, 240), (794, 238), (786, 262), (762, 262)], hd, "head", "#1C161E", 0.011, step=6.0)
    [mark(f"zg{i}", ribbon(L, 4), ["neck"], "head", PURPLE, 0.006, step=7.0) for i, L in enumerate(([(692, 352), (706, 326), (724, 294)], [(724, 294), (716, 330), (720, 356)], [(720, 356), (744, 376), (768, 396)], [(768, 396), (768, 372), (762, 350)]))]
    # wings
    sheet("wR", [(640, 300), (560, 210), (508, 110), (487, 38), (445, 110), (430, 175), (447, 250), (460, 320), (495, 355), (512, 398), (560, 400), (610, 350)], 0.020, 0.018, WING, "wingR"); [mark(f"wl{i}", ribbon(L, 2), ["wR"], "wingR", SHADE, 0.004, step=9.0) for i, L in enumerate(([(436, 180), (500, 240), (600, 310)], [(464, 318), (520, 340), (580, 350)]))]; sheet("wL", [(680, 300), (700, 200), (740, 130), (769, 96), (750, 180), (720, 260)], -0.110, 0.018, WING, "wingL")
    # the pearls
    EJ("pR", 618, 376, 0.110, 74, 82, 66, "wingR", PEARL, "shell", sub=4); mark("pg", oval(596, 356, 34, 40), ["pR"], "wingR", PEACH, 0.003, "shell"); [EJ(f"nR{i}", x, y, d, 28, 24, 22, "wingR", PURPLE, "shell", a, 3) for i, (x, y, d, a) in enumerate(((600, 296, 0.130, 0), (652, 304, 0.140, 30), (676, 376, 0.150, 90), (628, 440, 0.150, 0), (560, 428, 0.120, 60), (546, 366, 0.100, 90), (612, 372, 0.020, 0)))]; SP("cR", [(692, 420, 0.100), (706, 380, 0.090), (692, 344, 0.080)], [12, 17, 12], "body", PURPLE); SP("cR2", [(650, 380, 0.090), (724, 392, 0.040)], [34, 30], "body", MAIN)
    EJ("pL", 822, 396, -0.110, 34, 72, 66, "wingL", MAIN, "shell", -16); [EJ(f"nL{i}", x, y, d, 22, 26, 22, "wingL", PURPLE, "shell", a, 3) for i, (x, y, d, a) in enumerate(((800, 330, -0.10, 0), (838, 350, -0.10, 0), (852, 398, -0.10, 0), (846, 442, -0.10, 0), (806, 464, -0.10, 0), (790, 396, -0.160, 0)))]; EJ("pLi", 836, 400, -0.112, 26, 52, 52, "wingL", PEARL, "shell", -16); SP("cL", [(784, 440, -0.040), (800, 396, -0.050), (780, 356, -0.040)], [9, 14, 9], "body", PURPLE)
    # violet arcs over the flank
    EL("hip", 610, 628, 0.040, 60, 74, 60, "body"); SP("arc", [(676, 482, 0.090), (590, 484, 0.130), (524, 550, 0.140), (506, 630, 0.140), (530, 700, 0.140), (566, 740, 0.130), (607, 759, 0.120)], [13, 21, 21, 20, 18, 12, 1.8], "body", PURPLE); SP("arc2", [(662, 546, 0.140), (612, 556, 0.150), (580, 610, 0.160), (586, 670, 0.160), (612, 706, 0.150), (646, 712, 0.140)], [10, 19, 20, 18, 14, 3], "body", PURPLE); EJ("bd", 548, 614, 0.140, 17, 38, 16, "body", PURPLE, "shell"); SP("crn", [(690, 470, 0.050), (640, 500, 0.090), (580, 560, 0.090)], [40, 26, 12], "body", MAIN)
    [mark(f"gi{i}", ribbon(L, 5), ["trunk"], "body", PURPLE, 0.007, step=8.0) for i, L in enumerate(([(736, 726), (756, 700), (768, 654)], [(762, 716), (784, 690), (792, 640)], [(790, 706), (806, 680), (808, 652)]))]
    # forelegs in fluted armour
    LIM("fR", [(690, 620, 0.070), (692, 720, 0.090), (692, 820, 0.090), (686, 920, 0.080), (676, 1010, 0.080), (677, 1046, 0.080)], [48, 42, 34, 28, 21, 24], "legR"); SP("hfR", [(677, 1050, 0.080), (677, 1090, 0.090)], [26, 30], "legR", HOOF); [SP(f"fl{i}", L, R, "legR", MAIN, "shell", 6) for i, (L, R) in enumerate((([(630, 600, 0.110), (660, 720, 0.130), (684, 836, 0.130)], [11, 11, 2]), ([(674, 580, 0.130), (680, 700, 0.146), (688, 836, 0.134)], [14, 14, 2]), ([(708, 580, 0.130), (702, 700, 0.146), (694, 836, 0.134)], [14, 14, 2]), ([(752, 600, 0.110), (728, 720, 0.130), (698, 836, 0.130)], [11, 11, 2])))]; sheet("fw0", [(622, 742), (656, 742), (674, 850), (660, 880)], 0.110, 0.022, MAIN, "legR", "shell"); sheet("fw1", [(752, 750), (720, 748), (704, 850), (716, 870), (736, 806)], 0.110, 0.022, MAIN, "legR", "shell")
    LIM("fL", [(770, 670, -0.020), (860, 692, -0.030), (930, 744, -0.030)], [56, 40, 25], "legL"); LIM("fL2", [(926, 748, -0.030), (884, 790, -0.030), (836, 850, -0.030), (806, 900, -0.030)], [26, 32, 19, 14], "legL"); EJ("hfL", 787, 918, -0.030, 23, 29, 24, "legL", HOOF, "shell", 24); [SP(f"fk{i}", L, [12, 11, 2], "legL", MAIN, "shell", 6) for i, L in enumerate(([(816, 642, 0.010), (880, 690, 0.020), (940, 744, 0.0)], [(856, 616, -0.020), (900, 676, -0.010), (946, 734, -0.020)]))]
    LIM("hR", [(530, 670, 0.030), (490, 750, 0.040), (450, 840, 0.040), (452, 910, 0.040)], [72, 42, 26, 28], "hindR"); SP("hfh", [(452, 890, 0.040), (458, 940, 0.040), (466, 972, 0.040)], [27, 38, 46], "hindR", HOOF); LIM("hL", [(604, 720, -0.130), (586, 800, -0.140), (588, 870, -0.140)], [52, 26, 24], "hindL"); SP("hfl", [(588, 860, -0.140), (604, 920, -0.140), (612, 952, -0.140)], [24, 32, 37], "hindL", HOOF)
    [SP(f"tl{i}", L, R, "tail", MAIN, "fur") for i, (L, R) in enumerate((([(530, 610, 0.0), (400, 622, -0.020), (260, 566, -0.040), (182, 461, -0.040)], [52, 34, 22, 1.8]), ([(520, 640, 0.010), (380, 664, 0.0), (240, 620, -0.010), (164, 527, -0.010)], [44, 32, 21, 1.8]), ([(520, 660, 0.020), (380, 706, 0.020), (280, 700, 0.020), (203, 654, 0.020)], [36, 23, 16, 1.8]), ([(510, 590, -0.030), (400, 606, -0.050), (320, 584, -0.060), (290, 512, -0.060)], [38, 26, 17, 1.8]), ([(500, 576, -0.040), (420, 596, -0.060), (376, 576, -0.070), (364, 531, -0.070)], [30, 18, 12, 1.8])))]
    shade(["trunk", "hR", "hip"], SHADE, 0.35); EYE = [(-1.0, -0.8), (-0.8, 0.5), (0.2, 0.8), (0.95, 0.9), (0.7, -0.3), (0.0, -1.0)]; face([(775, 251, 0.080, N * 0.98 + E * 0.10)], (0.0170, 0.0110), EYE, iris("#1C161E", "#E02028", "#FF9088", 0.0, 0.1, (0.34, 0.62), (0.12, 0.2)), "#1C161E", lw=0.24, lift=0.014)


if __name__ == "__main__":
    palkiaorigin(*args())
