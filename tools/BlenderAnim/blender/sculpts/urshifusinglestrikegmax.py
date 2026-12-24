# Gigantamax Urshifu of the Single Strike Style sculpted again from nothing, from its two pictures: a giant crouched to
# strike, a fist drawn up and one at its side, red signs over a white hide, burning fans at its knees.
# Traced in its 3D picture's own pixels, 1120 to the side, each part with a depth toward the viewer.
#   blender --background --factory-startup --python sculpts/urshifusinglestrikegmax.py -- <the export's Urshifu-Single-Strike-Gmax.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, slab, ring_band, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
MAIN, SHADE, MAUVE, RED, REDDK, WINE, BLACK, YEL, BROWN, CLOUD, INK = "#F0ECF0", "#BDB4C4", "#8E7086", "#C8283A", "#B01E14", "#6A1040", "#1E1A26", "#C4B03C", "#8C5E24", "#E0204C", "#17131A"
B = L_.Short(275, 549, 0.00180, 0.78); Q = B.q / 2; at = lambda x, y, d=0.0: B.at(x / 2, y / 2, d); E = unit(*B.E); DX = np.array(B.E) * Q; N = B.N; UP = np.array([0, 0, 1.0]); KX = float(np.linalg.norm(DX))


def urshifusinglestrikegmax(src, out_):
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
    # a trunk like a wedge, hips low
    LIM("trunk", [(650, 740, 0.0), (650, 620, 0.0), (630, 480, 0.0), (590, 380, 0.0)], [84, 110, 146, 134]); LIM("neck", [(590, 380, 0.0), (556, 290, 0.040)], [104, 78], "head", MAUVE); LIM("delt", [(470, 420, 0.050), (520, 400, 0.030)], [66, 80]); EL("hips", 640, 780, 0.0, 130, 86, 110); on = ["trunk", "neck", "hips", "delt"]
    [mark(f"sg{i}", O, on, "body", RED, 0.012, cut=3) for i, O in enumerate(([(630, 330), (662, 410), (690, 470), (680, 560), (664, 640), (664, 726), (640, 726), (644, 640), (652, 560), (636, 480), (612, 410), (560, 390), (440, 420), (520, 372), (600, 384), (626, 390)], [(540, 428), (560, 430), (584, 500), (636, 570), (580, 546), (552, 486)], [(744, 470), (740, 520), (686, 576), (716, 520), (730, 460)], [(546, 500), (590, 566), (620, 620), (646, 690), (640, 730), (600, 690), (550, 600), (588, 610), (550, 554), (578, 562)], [(716, 640), (690, 690), (664, 730), (664, 700), (690, 650), (720, 610)]))]
    # head, brow, hair, horns of hair
    EL("head", 528, 250, 0.080, 74, 70, 74, "head", REDDK); EL("facep", 508, 308, 0.150, 42, 48, 40, "head", BROWN); hd = ["head", "facep", "neck"]; mark("jag", [(478, 288), (490, 276), (506, 292), (524, 286), (534, 314), (520, 334), (494, 330), (482, 312)], hd, "head", "#F4F4F4", 0.008, step=8.0)
    for i, (x, y, u_, v, r, d, c) in enumerate(((470, 250, 454, 190, 22, 0.120, REDDK), (510, 236, 505, 174, 22, 0.130, REDDK), (490, 230, 480, 200, 34, 0.120, BLACK), (530, 230, 534, 198, 24, 0.110, BLACK), (560, 240, 556, 200, 24, 0.090, REDDK), (600, 280, 570, 330, 26, 0.080, REDDK), (560, 280, 550, 336, 20, 0.120, REDDK), (590, 250, 606, 296, 26, 0.050, REDDK))): SP(f"hr{i}", [(x, y, d), (u_, v, d + 0.006)], [r, 1.5], "head", c, "fur")
    SP("rib1", [(580, 250, 0.020), (606, 200, 0.020), (636, 162, 0.020), (680, 190, 0.030)], [22, 26, 28, 26], "head", REDDK, "fur"); SP("rib2", [(664, 200, 0.030), (720, 160, 0.030), (760, 100, 0.026)], [30, 36, 34], "head", RED, "fur"); [SP(f"rt{i}", [(748 + 9 * i, 110 - 4 * i, 0.026), (u_, v, 0.024)], [22, 1.5], "head", BLACK, "fur") for i, (u_, v) in enumerate(((733, 40), (762, 44), (792, 36), (822, 27)))]; SP("rib3", [(458, 230, 0.020), (444, 196, 0.016)], [22, 24], "head", BLACK, "fur"); [SP(f"rs{i}", [(434 + 10 * i, 190, 0.016), (u_, v, 0.014)], [14, 1.4], "head", BLACK, "fur") for i, (u_, v) in enumerate(((419, 152), (438, 156), (468, 146)))]
    # the fist drawn up
    LIM("aL1", [(470, 430, 0.060), (430, 520, 0.090), (376, 546, 0.110)], [76, 62, 58], "armL"); LIM("aL2", [(366, 540, 0.110), (320, 470, 0.120), (300, 420, 0.124)], [58, 56, 48], "armL"); mark("bnd", [(240, 398), (330, 392), (420, 534), (330, 460), (374, 566), (290, 500)], ["aL1", "aL2"], "armL", RED, 0.012); EL("fist", 300, 396, 0.126, 60, 34, 54, "armL"); [(EJ(f"kn{i}", x, y, 0.176, 21, 20, 20, "armL", RED, "fur"), EJ(f"nl{i}", x + 6, y - 32, 0.176, 22, 18, 22, "armL", YEL, "shell")) for i, (x, y) in enumerate(((246, 378), (276, 376), (308, 378), (342, 382)))]
    # the other fist at its side
    LIM("aR1", [(700, 440, -0.040), (748, 520, -0.050), (756, 600, -0.030)], [62, 46, 38], "armR"); [EJ(f"nr{i}", 726 + 16 * i, 636, -0.002 + 0.004 * i, 13, 26, 24, "armR", YEL, "shell") for i in range(4)]; EJ("th", 768, 604, 0.0, 20, 18, 20, "armR", YEL, "shell"); EJ("knr", 752, 664, -0.010, 38, 16, 30, "armR", WINE, "fur")
    # the near leg in its fan of fire
    fan = lambda n, x, y, d, S, bn: ([SP(f"{n}{i}", [(x + (u_ - x) * 0.25, y + (v - y) * 0.25, d), (u_, v, d - 0.006)], [r, 1.6], bn, REDDK, "fur", 5) for i, (u_, v, r) in enumerate(S)], EJ(n + "c", x, y, d, 108, 120, 40, bn, REDDK, "fur"))
    fan("fanL", 380, 720, 0.090, ((204, 508, 52), (332, 540, 46), (458, 498, 54), (512, 616, 44), (556, 724, 48), (540, 880, 52), (494, 934, 56), (252, 850, 40), (222, 744, 46), (212, 638, 48)), "legL"); LIM("lL", [(368, 750, 0.160), (344, 860, 0.170), (324, 960, 0.170), (330, 1030, 0.170)], [88, 78, 58, 56], "legL"); [mark(f"st{i}", O, ["lL"], "legL", RED, 0.010, step=9.0) for i, O in enumerate(([(286, 786), (292, 900), (286, 1000), (272, 1000)], [(332, 740), (334, 860), (314, 1002), (298, 1000), (316, 850)], [(381, 786), (380, 880), (350, 1004), (334, 1002), (362, 880)]))]; [(EJ(f"kk{i}", 234 + 34 * i, 1022 + 3 * i, 0.220, 20, 20, 20, "legL", RED, "fur"), SP(f"tt{i}", [(232 + 35 * i, 1050 + 3 * i, 0.226), (222 + 36 * i, 1082 + 3 * i, 0.240)], [22, 13], "legL", YEL)) for i in range(4)]
    # the far leg, the sash and its tails
    LIM("lR0", [(700, 780, -0.020), (770, 760, 0.0)], [84, 74], "legR"); LIM("lR", [(760, 820, -0.010), (730, 930, -0.010), (730, 1030, -0.010)], [62, 46, 42], "legR"); LIM("fR", [(716, 1052, 0.0), (772, 1056, 0.010)], [26, 20], "legR"); SP("tR", [(792, 1056, 0.016), (826, 1070, 0.016)], [20, 8], "legR", YEL); [SP(f"fr{i}", [(700, 890, 0.030), (u_, v, 0.036)], [30, 1.6], "legR", REDDK, "fur", 5) for i, (u_, v) in enumerate(((626, 918), (644, 958), (734, 912)))]
    SP("sash", [(486, 596, 0.110), (560, 650, 0.130), (640, 760, 0.130), (740, 836, 0.110), (820, 900, 0.090), (836, 960, 0.090)], [16, 44, 62, 62, 52, 40], "body", WINE, "fur"); [SP(f"sh{i}", [(814 + 14 * i, 950, 0.090), (u_, v, 0.090)], [16, 1.5], "body", WINE, "fur") for i, (u_, v) in enumerate(((788, 996), (816, 1014), (842, 1008), (868, 1010)))]; SP("sash2", [(540, 860, -0.050), (560, 940, -0.050), (620, 1000, -0.050), (684, 1010, -0.050)], [54, 50, 36, 2], "body", WINE, "fur"); [SP(f"wg{i}", [(800, 760, -0.050), (u_, v, -0.054)], [46, 1.6], "body", WINE, "fur", 5) for i, (u_, v) in enumerate(((862, 646), (924, 638), (914, 728), (870, 798)))]
    for i, (x, y, r, d) in enumerate(((564, 204, 17, 0.130), (590, 200, 13, 0.120), (610, 212, 10, 0.110), (622, 228, 7, 0.106), (440, 322, 18, 0.120), (414, 314, 14, 0.110), (400, 294, 10, 0.104), (404, 274, 6, 0.100))): EJ(f"cl{i}", x, y, d, r, r, r, "head", CLOUD, "glow", sub=3)
    shade(["trunk", "hips", "neck"], SHADE, 0.35); EYE = [(-1.0, -0.6), (0.0, -0.8), (1.0, -0.3), (0.95, 0.75), (0.1, 0.35), (-0.8, 0.0)]; face([(524, 264, 0.0, N * 0.99), (474, 276, 0.02, N * 0.6 - E * 0.8)], (0.0120, 0.0120), EYE, iris("#F8F8F8", "#F8F8F8", "#C02030", 0, 0, (0.5, 0.5), (0.22, 0.40)), REDDK, lw=0.36)


if __name__ == "__main__":
    urshifusinglestrikegmax(*args())
