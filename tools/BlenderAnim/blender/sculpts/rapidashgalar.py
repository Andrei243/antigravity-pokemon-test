# Galarian Rapidash sculpted again from nothing, from its two pictures: a white unicorn with a foreleg raised, ribbons of
# lilac and mint for a mane that fall to the ground and curl, a ringed violet horn, veils at its hooves.
# Traced in its 3D picture's own pixels, 1120 to the side, each part with a depth toward the viewer.
#   blender --background --factory-startup --python sculpts/rapidashgalar.py -- <the export's Rapidash-Galar.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, slab, ring_band, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
MAIN, SHADE, LILAC, LILACDK, MINT, MINTDK, PUR, INK = "#F5F2F6", "#D2CAD6", "#E0C2EC", "#C294C8", "#90E8D8", "#62C4B4", "#48126C", "#17131A"
B = L_.Short(290, 549, 0.00180, 0.74); Q = B.q / 2; at = lambda x, y, d=0.0: B.at((1120 - x) / 2, y / 2, d); E = -unit(*B.E); DX = -np.array(B.E) * Q; N = B.N; UP = np.array([0, 0, 1.0]); KX = float(np.linalg.norm(DX))


def rapidashgalar(src, out_):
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
    def face(places, half, out, look, lid, lids=None, **kw): b.build(voxel=0.0068, smooth=4, band=0.003, wband=0.034); L_.eyes(b, k, B, [(at(x, y, d), n) for x, y, d, n in places], half, out, look, lid, **{**dict(rimwide=1.18, cut=(0.12, 0.35), shut=1.0, lw=0.26), **kw}); k.export(out_)
    def iris(white, col, pupil=INK, cx=0.0, cy=0.0, r=(0.46, 0.66), p=(0.18, 0.44)):
        def look(u_, v): c = np.tile(srgb(white), (len(u_), 1)); c[np.hypot((u_ - cx) / r[0], (v - cy) / r[1]) < 1] = srgb(col); c[np.hypot((u_ - cx) / p[0], (v - cy) / p[1]) < 1] = srgb(pupil); return c
        return look
    LIM("trunk", [(470, 610, 0.0), (560, 616, 0.0), (660, 592, 0.0), (690, 590, 0.0)], [104, 98, 92, 88]); LIM("neck", [(466, 590, 0.0), (424, 480, 0.0), (420, 370, 0.010), (420, 280, 0.014)], [92, 62, 52, 56], "head"); LIM("head", [(424, 268, 0.020), (470, 320, 0.034), (518, 392, 0.044)], [72, 50, 25], "head"); mark("nos", oval(524, 412, 3, 8, 10, 8), ["head"], "head", PUR, 0.006, step=5.0)
    SP("horn", [(472, 236, 0.070), (542, 132, 0.070), (616, 29, 0.070)], [29, 18, 1.4], "head", PUR); ax_ = DX / KX * 0.575 * 1.0 + UP * 0.818; [band(f"hr{i}", x, y, 0.070, ax_, r, 5, "head", MAIN) for i, (x, y, r) in enumerate(((488, 212, 29), (524, 158, 23), (566, 98, 14)))]
    sheet("ear", [(362, 250), (364, 172), (390, 121), (410, 176), (404, 250)], 0.064, 0.026, MAIN, "earR"); sheet("earin", [(372, 244), (374, 180), (390, 133), (402, 180), (394, 240)], 0.080, 0.010, PUR, "earR")
    # ribbons of the mane, a darker thread along each
    def rib(n, L, R, bone, c, cd, f=0.0): SP(n, L, R, bone, c, "fur", 22); u = [np.array(p, float) for p in L]; SP(n + "t", [tuple(p + (0, 0, r * Q * 0.93)) for p, r in list(zip(u, R))[1:-1]], [4.5] * (len(L) - 2), bone, cd, "skin", 8)
    rib("mA", [(400, 200, 0.050), (310, 280, 0.080), (276, 390, 0.100), (318, 510, 0.110), (352, 590, 0.110), (338, 648, 0.110), (296, 634, 0.120)], [32, 56, 60, 66, 60, 38, 20], "mane", LILAC, LILACDK); rib("mB", [(440, 168, 0.010), (330, 200, 0.030), (246, 320, 0.040), (246, 500, 0.044), (180, 680, 0.050), (196, 800, 0.050), (220, 920, 0.050), (260, 1006, 0.050), (216, 1002, 0.060)], [20, 34, 44, 60, 56, 50, 50, 46, 22], "mane", MINT, MINTDK); rib("mC", [(420, 166, -0.020), (250, 214, -0.010), (152, 350, 0.0), (150, 520, 0.0), (92, 660, 0.010), (108, 800, 0.010), (124, 870, 0.010), (84, 846, 0.020)], [18, 40, 40, 46, 42, 48, 40, 20], "mane", LILAC, LILACDK); rib("mD", [(464, 180, 0.030), (432, 116, 0.020), (350, 100, -0.010), (262, 160, -0.020), (206, 230, -0.020)], [22, 34, 30, 26, 16], "mane", MINT, MINTDK)
    SP("fr1", [(388, 200, 0.070), (420, 226, 0.100), (462, 268, 0.104), (474, 296, 0.100), (450, 310, 0.104)], [22, 38, 24, 14, 3], "head", LILAC, "fur"); SP("fr2", [(478, 190, 0.050), (514, 214, 0.050), (512, 262, 0.060), (522, 302, 0.060)], [20, 24, 17, 3], "head", LILAC, "fur"); SP("beh", [(438, 390, -0.050), (490, 450, -0.050), (548, 508, -0.050)], [22, 24, 8], "mane", LILAC, "fur")
    # legs and veils
    LIM("lfR", [(436, 680, 0.060), (404, 800, 0.070), (386, 920, 0.070), (340, 1010, 0.070)], [74, 37, 29, 30], "legR"); LIM("lfL", [(330, 676, -0.040), (216, 758, -0.050), (258, 860, -0.050), (330, 896, -0.050)], [56, 35, 27, 22], "legL"); LIM("lhR", [(696, 640, 0.040), (724, 770, 0.050), (752, 836, 0.050), (736, 960, 0.050), (720, 1010, 0.050)], [92, 54, 33, 27, 28], "hindR"); LIM("lhL", [(580, 700, -0.060), (622, 790, -0.060), (594, 890, -0.060), (560, 1000, -0.060)], [62, 34, 26, 26], "hindL")
    for i, (L, R, bn) in enumerate((([(330, 990, 0.080), (420, 966, 0.096), (520, 1000, 0.090), (590, 990, 0.080), (656, 962, 0.076)], [44, 48, 34, 20, 1.5], "legR"), ([(276, 868, -0.040), (300, 820, -0.040), (390, 816, -0.040), (450, 802, -0.040), (518, 766, -0.040)], [48, 52, 34, 20, 1.5], "legL"), ([(728, 976, 0.060), (800, 946, 0.076), (890, 992, 0.070), (970, 950, 0.060), (1058, 914, 0.056)], [46, 50, 40, 26, 1.5], "hindR"), ([(570, 940, -0.060), (640, 906, -0.060), (720, 930, -0.060), (790, 906, -0.060)], [44, 42, 28, 1.5], "hindL"))): SP(f"veil{i}", L, R, bn, LILAC, "fur")
    [band(f"hoof{i}", x, y, z, o, 42, 27, bn, PUR, "shell") for i, (x, y, z, o, bn) in enumerate(((322, 1068, 0.080, UP, "legR"), (710, 1048, 0.060, UP, "hindR"), (552, 1040, -0.060, UP, "hindL"), (344, 900, -0.044, DX / KX * 0.9 + UP * -0.3, "legL")))]
    rib("tB", [(700, 520, -0.060), (800, 456, -0.070), (900, 500, -0.076), (926, 620, -0.080), (890, 760, -0.080), (930, 890, -0.080), (936, 930, -0.080)], [18, 34, 44, 42, 38, 44, 30], "tail", MINT, MINTDK); rib("tA", [(700, 530, -0.020), (800, 520, -0.030), (884, 600, -0.030), (890, 720, -0.030), (836, 850, -0.030), (850, 896, -0.030), (874, 872, -0.024)], [22, 48, 62, 60, 48, 34, 18], "tail", LILAC, LILACDK)
    shade(["trunk", "neck"], SHADE, 0.45); EYE = [(1.0, 0.85), (0.3, 0.35), (-0.7, -0.6), (-0.95, -0.85), (0.0, -0.75), (0.7, -0.4), (0.95, 0.2)]; face([(416, 306, 0.0, N * 0.99 + E * 0.05), (468, 300, -0.04, -N * 0.96 + E * 0.2)], (0.0235, 0.0215), EYE, iris(MINT, MINT, PUR, 0.02, -0.12, (0.6, 0.8), (0.28, 0.40)), MAIN, lw=0.28)


if __name__ == "__main__":
    rapidashgalar(*args())
