# Urshifu's Rapid Strike Style sculpted again from nothing, from its two pictures: a bear in a crane's stance, one arm raised
# over its head and one thrust out, a knee lifted, white mantle and black ribbons on the wind.
# Traced in its 3D picture's own pixels, 1120 to the side, each part with a depth toward the viewer.
#   blender --background --factory-startup --python sculpts/urshifurapidstrike.py -- <the export's Urshifu-Rapid-Strike.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, slab, ring_band, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
MAIN, DARK, WHITE, YEL, SHADE, INK = "#676B71", "#1E2927", "#F2F1EE", "#F8DC28", "#44484E", "#17131A"
B = L_.Short(285, 550, 0.00180, 0.80); Q = B.q / 2; at = lambda x, y, d=0.0: B.at((1120 - x) / 2, y / 2, d); E = -unit(*B.E); DX = -np.array(B.E) * Q; N = B.N; UP = np.array([0, 0, 1.0]); KX = float(np.linalg.norm(DX))


def urshifurapidstrike(src, out_):
    k = Kit(src, coat="fur"); b = k.bird = g.Bird(k); SH = {}; X = lambda P: np.array([1120.0, 0.0]) + B.back(P)[0] * np.array([-2.0, 2.0])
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
    # trunk and mantle
    LIM("trunk", [(540, 650, 0.0), (520, 520, 0.0), (516, 410, 0.0), (524, 320, 0.0)], [128, 112, 118, 108]); EL("hips", 556, 640, 0.010, 142, 126, 124); on = ["trunk", "hips"]; EJ("mantle", 528, 306, 0.006, 124, 100, 118, "body", WHITE, "fur", 8, 5); SP("hem", [(404, 390, 0.060), (470, 392, 0.130), (548, 366, 0.146), (610, 392, 0.130), (664, 412, 0.090)], [14, 16, 16, 15, 6], "body", DARK, "fur"); [SP(f"rag{i}", [(x, y, d), (u_, v, d + 0.004)], [30, 1.5], "body", WHITE, "fur") for i, (x, y, u_, v, d) in enumerate(((640, 350, 668, 414, 0.080), (440, 330, 406, 376, 0.070), (580, 350, 616, 404, 0.120), (560, 320, 512, 312, 0.150)))]
    SP("back", [(452, 260, -0.080), (400, 400, -0.080), (374, 540, -0.070), (380, 680, -0.060), (396, 800, -0.056), (340, 896, -0.050), (280, 920, -0.050), (214, 888, -0.050)], [34, 42, 64, 62, 46, 40, 30, 1.6], "body", DARK, "fur"); [SP(f"fe{i}", [(x, y, d), ((x + u_) / 2 - 8, (y + v) / 2, d), (u_, v, d)], [r, r * 0.8, 1.6], "body", DARK, "fur") for i, (x, y, u_, v, r, d) in enumerate(((360, 550, 262, 682, 46, -0.050), (360, 620, 313, 740, 40, -0.040), (560, 700, 552, 768, 44, 0.110)))]; SP("trail", [(640, 760, -0.060), (720, 834, -0.060), (800, 832, -0.060), (850, 796, -0.060), (876, 750, -0.060)], [36, 30, 24, 14, 1.6], "body", DARK, "fur"); SP("trail2", [(800, 826, -0.060), (872, 790, -0.060)], [18, 1.6], "body", DARK, "fur")
    [SP(f"flap{i}", L, R, "body", MAIN, "fur") for i, (L, R) in enumerate((([(600, 560, 0.110), (616, 660, 0.136), (620, 756, 0.130)], [62, 50, 2]), ([(660, 580, 0.060), (706, 660, 0.080), (744, 742, 0.080)], [56, 46, 2]), ([(520, 590, 0.120), (516, 660, 0.132), (520, 722, 0.126)], [44, 32, 2]), ([(560, 720, 0.090), (590, 800, 0.120), (592, 836, 0.120)], [40, 26, 2])))]
    # the head
    EL("head", 652, 224, 0.050, 88, 74, 84, "head"); EL("muz", 688, 290, 0.106, 48, 40, 50, "head", YEL); hd = ["head", "muz"]; mark("chk", [(560, 220), (606, 200), (642, 232), (600, 262)], hd, "head", WHITE, 0.008); mark("brw", [(690, 236), (700, 206), (716, 238), (712, 256), (694, 254)], hd, "head", WHITE, 0.010, step=8.0); mark("nose", oval(706, 262, 17, 13, 8), hd, "head", DARK, 0.014, step=8.0)
    SP("bR", [(674, 252, 0.130), (686, 196, 0.130), (704, 140, 0.126)], [19, 13, 1.2], "head", DARK); SP("bL", [(738, 250, 0.100), (756, 202, 0.096), (776, 150, 0.090)], [15, 11, 1.2], "head", DARK); [SP(f"hr{i}", [(x, y, d), (u_, v, d)], [r, 1.6], "head", MAIN, "fur") for i, (x, y, u_, v, r, d) in enumerate(((620, 180, 548, 148, 34, 0.040), (610, 200, 556, 180, 28, 0.050), (690, 190, 742, 190, 26, 0.050)))]; EJ("ear", 620, 172, 0.110, 20, 24, 14, "head", SHADE, "fur"); SP("beard", [(712, 332, 0.080), (752, 368, 0.080), (790, 356, 0.080), (820, 322, 0.080)], [18, 21, 16, 1.6], "head", WHITE, "fur")
    SP("bandh", [(600, 206, 0.116), (534, 206, 0.120), (476, 256, 0.110), (500, 280, 0.120)], [14, 20, 14, 6], "head", DARK, "fur"); SP("bandh2", [(530, 206, 0.130), (560, 260, 0.144), (600, 312, 0.146)], [21, 24, 12], "head", DARK, "fur")
    # the raised arm
    LIM("aR1", [(456, 270, -0.030), (436, 210, -0.030), (470, 150, -0.020), (516, 104, -0.010)], [66, 50, 46, 38], "armR"); EJ("padR", 506, 78, 0.014, 40, 24, 30, "armR", WHITE, "fur", -14); [SP(f"cR{i}", L, [15, 14, 2], "armR", YEL) for i, L in enumerate(([(528, 50, 0.020), (560, 38, 0.024), (580, 66, 0.024)], [(520, 56, 0.040), (556, 50, 0.050), (576, 72, 0.050)], [(556, 112, 0.010), (582, 104, 0.014), (590, 84, 0.014)]))]
    # the arm thrust out
    LIM("aL1", [(476, 440, 0.090), (590, 474, 0.130), (690, 480, 0.150), (774, 436, 0.156)], [84, 68, 56, 42], "armL"); SP("wrap", [(712, 420, 0.180), (756, 404, 0.184), (786, 420, 0.180)], [10, 16, 10], "armL", DARK, "fur"); EJ("padL", 828, 430, 0.170, 50, 36, 42, "armL", WHITE, "fur", 14); [(EJ(f"kn{i}", x, y, 0.200, 15, 15, 14, "armL", WHITE, "fur"), SP(f"cL{i}", [(x + 4, y + 12, 0.200), (x + 20, y + 36, 0.204), (x + 20, y + 56, 0.200)], [15, 16, 5], "armL", YEL)) for i, (x, y) in enumerate(((808, 472), (832, 462), (856, 448), (880, 436)))]
    # the leg it stands on, the knee it lifts
    LIM("lR", [(500, 760, 0.0), (504, 880, 0.0), (490, 980, 0.0), (484, 1060, 0.0)], [84, 60, 46, 42], "legR"); LIM("ftR", [(470, 1068, 0.010), (560, 1070, 0.020)], [28, 22], "legR", DARK); SP("tR", [(584, 1072, 0.024), (626, 1098, 0.024)], [22, 3], "legR", YEL); EJ("tRw", 572, 1054, 0.030, 26, 14, 20, "legR", WHITE, "fur", 14); b.paint(lambda P: smoothstep(1010, 1040, X(P)[:, 1] - 0.5 * np.abs(X(P)[:, 0] - 500)), DARK, on=["lR"]); LIM("lL", [(610, 730, 0.110), (612, 820, 0.140), (622, 880, 0.150)], [66, 48, 40], "legL", DARK); [(EJ(f"tk{i}", x, 896 - 3 * i, 0.180, 17, 24, 18, "legL", WHITE, "fur"), SP(f"tc{i}", [(x, 920 - 3 * i, 0.184), (x + 2, 950, 0.190), (x + 6, 976, 0.186)], [18, 15, 1.6], "legL", YEL)) for i, x in enumerate((606, 636, 666))]
    shade(["trunk", "hips"], SHADE, 0.4); EYE = [(-1.0, -0.5), (-0.2, -0.8), (0.8, -0.6), (1.0, 0.7), (0.2, 0.2), (-0.7, -0.2)]; face([(676, 256, 0.0, N * 0.99), (726, 254, 0.02, N * 0.55 + E * 0.82)], (0.0150, 0.0130), EYE, iris("#F4F4F4", "#26262A", INK, 0.0, -0.2, (0.5, 0.8), (0.2, 0.4)), MAIN, lw=0.34)


if __name__ == "__main__":
    urshifurapidstrike(*args())
