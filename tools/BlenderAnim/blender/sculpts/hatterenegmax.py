# Gigantamax Hatterene sculpted again from nothing, from its two pictures: a rosy flask of a gown on a dark foot,
# a small pale face deep in a great hood, two long tresses ending in blades.
# Traced in its 3D picture's own pixels, 1120 to the side, each part with a depth toward the viewer.
#   blender --background --factory-startup --python sculpts/hatterenegmax.py -- <the export's Hatterene-Gmax.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, slab, ring_band, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
MAIN, WHITE, WINE, HOOD, BRIM, DARK, PALE, ROSE, FOOT, CLOUD, INK = "#F2BCC8", "#F4F0F2", "#6A424C", "#3A3440", "#5C526A", "#4A4250", "#BCD2EE", "#E68EA0", "#7C7274", "#E0204C", "#17131A"
B = L_.Short(280, 549, 0.00180, 0.76); Q = B.q / 2; at = lambda x, y, d=0.0: B.at((1120 - x) / 2, y / 2, d); E = -unit(*B.E); DX = -np.array(B.E) * Q; N = B.N; UP = np.array([0, 0, 1.0]); KX = float(np.linalg.norm(DX))


def hatterenegmax(src, out_):
    k = Kit(src, coat="cloth"); b = k.bird = g.Bird(k); SH = {}; X = lambda P: np.array([1120.0, 0.0]) + B.back(P)[0] * np.array([-2.0, 2.0])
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
    # the gown and its foot
    LIM("gown", [(700, 480, 0.0), (672, 540, 0.0), (660, 610, 0.0), (640, 700, 0.0), (606, 800, 0.0), (540, 900, 0.0), (492, 980, 0.0), (486, 1050, 0.0)], [84, 150, 184, 192, 158, 106, 74, 68], "body", MAIN, 40)
    b.paint(P2([(400, 890), (500, 862), (556, 790), (640, 730), (690, 640), (790, 670), (820, 760), (740, 860), (640, 940), (570, 1020), (400, 1000)], 16), WHITE, on=["gown"]); b.paint(P2([(420, 625), (500, 580), (580, 552), (660, 545), (750, 568), (860, 660), (930, 420), (420, 420)], 3), WINE, on=["gown"]); b.paint(P2([(380, 930), (440, 950), (500, 1004), (590, 1016), (700, 1120), (380, 1120)], 5), FOOT, on=["gown"])
    [mark(f"cu{i}", ribbon(L, w), ["gown"], "body", c, 0.005, step=8.0) for i, (L, w, c) in enumerate((([(700, 516), (736, 498), (772, 492), (800, 530), (816, 572)], 3, ROSE), ([(700, 556), (672, 566), (650, 582), (646, 606), (664, 622), (692, 620)], 4, "#FBE2E8"), ([(588, 632), (612, 654), (650, 658), (690, 626)], 4, "#FBE2E8"), ([(590, 650), (586, 690), (598, 730), (626, 744), (652, 718)], 4, "#FBE2E8"), ([(806, 640), (784, 666), (782, 700), (800, 716)], 4, "#FBE2E8"), ([(760, 748), (738, 790), (724, 836)], 4, "#FBE2E8")))]
    for i, (L, R) in enumerate((([(470, 1060, 0.030), (300, 1078, 0.050), (102, 1072, 0.050)], [36, 20, 2]), ([(460, 1050, 0.000), (290, 1064, 0.0), (150, 1056, -0.010)], [40, 22, 2]), ([(440, 1044, -0.040), (340, 1060, -0.060), (262, 1036, -0.070)], [40, 24, 2]), ([(500, 1062, 0.020), (556, 1078, 0.030), (614, 1076, 0.030)], [34, 18, 2]), ([(490, 1062, -0.050), (520, 1080, -0.100), (560, 1078, -0.140)], [34, 18, 2]))): SP(f"toe{i}", L, R, "body", FOOT, "skin")
    [SP(f"tw{i}", L, [2, 7, 2], "body", WHITE, "skin") for i, L in enumerate(([(410, 1040, 0.082), (440, 1074, 0.090), (490, 1090, 0.080)], [(270, 1050, 0.060), (320, 1086, 0.076), (410, 1090, 0.080)]))]
    # throat, hood, brim
    EL("throat", 734, 436, 0.020, 84, 62, 76, "head", WINE); EL("hood", 730, 305, 0.0, 192, 150, 165, "head", HOOD, a=-14); EJ("brim", 790, 248, -0.020, 168, 190, 70, "head", BRIM, "cloth", a=8, sub=5); EL("facep", 782, 338, 0.100, 104, 88, 66, "head", PALE); b.paint(P2([(640, 352), (720, 340), (800, 346), (900, 372), (900, 460), (640, 460)], 9), ROSE, on=["facep"]); hd = ["hood", "facep"]
    mark("frg", [(640, 330), (662, 306), (720, 276), (790, 268), (850, 280), (884, 330), (900, 290), (880, 220), (800, 196), (700, 214), (640, 270)], hd, "head", HOOD, 0.012, step=9.0); mark("pin", [(816, 258), (842, 236), (870, 260), (846, 286), (832, 300), (820, 288)], hd + ["frg"], "head", "#D8B0CC", 0.022, step=7.0); [mark(f"glt{i}", oval(x, y, 7, 5), hd + ["frg"], "head", "#9CD4F0", 0.020, step=5.0) for i, (x, y) in enumerate(((836, 218), (852, 224), (872, 238)))]
    [mark(f"ln{i}", O, hd + ["frg"], "head", "#221E28", 0.018, step=7.0) for i, O in enumerate(([(684, 262), (700, 238), (758, 214), (730, 246)],))]
    EL("knot", 524, 250, -0.030, 68, 72, 60, "head", DARK); LIM("knob", [(588, 158, -0.030), (650, 176, -0.030), (720, 220, -0.030)], [36, 44, 60], "head", DARK); EJ("bead", 570, 176, 0.026, 44, 46, 44, "head", WINE, "cloth")
    # the two tresses and the third behind
    SP("trA", [(500, 236, -0.030), (430, 280, 0.0), (350, 380, 0.020), (270, 410, 0.040), (190, 394, 0.050), (130, 384, 0.050)], [36, 32, 34, 35, 38, 46], "armR", DARK, "hair"); SP("blA", [(138, 384, 0.050), (92, 420, 0.050), (84, 480, 0.050), (112, 570, 0.050), (190, 670, 0.050), (300, 750, 0.050), (400, 812, 0.050), (460, 858, 0.050), (488, 896, 0.050)], [36, 54, 59, 60, 50, 38, 28, 18, 3], "armR", PALE, "hair", 24)
    SP("trB", [(522, 310, 0.030), (460, 390, 0.080), (394, 470, 0.110), (400, 526, 0.130), (456, 520, 0.150)], [28, 30, 31, 32, 34], "armR", DARK, "hair"); SP("blB", [(446, 524, 0.150), (500, 480, 0.165), (560, 400, 0.180), (620, 342, 0.190), (682, 336, 0.196), (740, 384, 0.196), (775, 438, 0.190)], [30, 34, 33, 28, 24, 15, 2], "armR", PALE, "hair", 22)
    SP("trC", [(812, 650, -0.080), (880, 716, -0.090), (960, 804, -0.090), (1030, 900, -0.090), (1090, 998, -0.090)], [26, 22, 17, 11, 2], "body", DARK, "hair")
    for i, (x, y, r) in enumerate(((577, 82, 21), (616, 80, 16), (644, 88, 12), (662, 104, 8), (482, 168, 16), (458, 150, 13), (458, 126, 10), (478, 110, 6))): EJ(f"cl{i}", x, y, 0.0, r, r, r, "head", CLOUD, "glow", sub=3)
    shade(["gown"], "#C88C9C", 0.35); EYE = [(-0.7, -0.75), (0.0, -1.0), (0.7, -0.7), (0.98, 0.1), (0.75, 0.75), (0.1, 1.0), (-0.6, 0.75), (-0.95, 0.0)]; face([(848, 314, 0.13, N * 0.92 + E * 0.38), (768, 306, 0.15, N * 0.98 - E * 0.1)], (0.0125, 0.0185), EYE, iris("#2A2432", "#2A2432", "#C8DCF4", 0, 0, (0.5, 0.5), (0.25, 0.25)), PALE, lw=0.30, lift=0.012)


if __name__ == "__main__":
    hatterenegmax(*args())
