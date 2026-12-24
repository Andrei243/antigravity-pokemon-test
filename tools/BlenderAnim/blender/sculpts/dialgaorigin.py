# Dialga in its Origin Forme sculpted again from nothing, from its two pictures: a block of blue steel round a gem, great
# clawed forelegs, a fan of blades on its back and a pale star at its shoulder.
# Traced in its 3D picture's own pixels, 1120 to the side, each part with a depth toward the viewer.
#   blender --background --factory-startup --python sculpts/dialgaorigin.py -- <the export's Dialga-Origin.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, slab, ring_band, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
MAIN, DARK, CYAN, GEM, TIP, BLACKV, INK = "#2F649F", "#1D4576", "#7CE4F6", "#2B5FEA", "#A9BDD6", "#14181E", "#17131A"
B = L_.Short(245, 549, 0.00210, 0.74); Q = B.q / 2; at = lambda x, y, d=0.0: B.at(x / 2, y / 2, d * 1.10); E = unit(*B.E); DX = np.array(B.E) * Q; N = B.N; UP = np.array([0, 0, 1.0]); KX = float(np.linalg.norm(DX))


def dialgaorigin(src, out_):
    k = Kit(src, coat="shell"); b = k.bird = g.Bird(k); SH = {}; X = lambda P: B.back(P)[0] * 2.0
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
    def face(places, half, out, look, lid, lids=None, **kw): b.build(voxel=0.0084, smooth=4, band=0.003, wband=0.034); L_.eyes(b, k, B, [(at(x, y, d), n) for x, y, d, n in places], half, out, look, lid, **{**dict(rimwide=1.18, cut=(0.12, 0.35), shut=1.0, lw=0.26), **kw}); k.export(out_)
    def iris(white, col, pupil=INK, cx=0.0, cy=0.0, r=(0.46, 0.66), p=(0.18, 0.44)):
        def look(u_, v): c = np.tile(srgb(white), (len(u_), 1)); c[np.hypot((u_ - cx) / r[0], (v - cy) / r[1]) < 1] = srgb(col); c[np.hypot((u_ - cx) / p[0], (v - cy) / p[1]) < 1] = srgb(pupil); return c
        return look
    LIM("trunk", [(430, 470, 0.0), (520, 520, 0.0), (620, 545, -0.020), (670, 560, -0.030)], [72, 98, 88, 76], "body", MAIN, 30); LIM("chest", [(440, 380, 0.0), (430, 440, 0.0)], [66, 64], "body", DARK); [H_(f"sp{i}", [(x + a_, y + v, d) for a_, v in ((-w, -20), (w, -24), (w, 24), (-w + 8, 26)) for d in (-0.040, 0.050)], "body", DARK) for i, (x, y, w) in enumerate(((394, 430, 26), (378, 512, 32)))]
    H_("yoke", [(x, y, d) for d in (-0.130, 0.130) for x, y in ((330, 296), (520, 234), (608, 224), (632, 310), (520, 350), (410, 402), (328, 396))] + [(560, 250, 0.150), (540, 330, 0.150)], "body", MAIN, 6); H_("gem", [(288, 340, 0.0), (300, 300, 0.050), (300, 300, -0.050), (344, 296, 0.090), (344, 296, -0.090), (354, 330, 0.140), (354, 330, -0.140), (330, 398, 0.080), (330, 398, -0.080), (312, 366, 0.060), (312, 366, -0.060)], "body", GEM, 4, "glow"); mark("gl", [(344, 322), (440, 314), (510, 270), (602, 280), (530, 327), (440, 326), (346, 342)], ["yoke"], "body", GEM, 0.010, "glow", step=9.0); mark("yl", ribbon([(420, 262), (446, 306), (400, 396)], 2), ["yoke"], "body", DARK, 0.006)
    # neck and head
    LIM("neck", [(402, 300, 0.0), (392, 230, 0.0)], [36, 30], "head", DARK); EL("skull", 366, 162, 0.0, 50, 44, 46, "head"); H_("jaw", [(x, y, d) for d in (-0.040, 0.046) for x, y in ((308, 206), (330, 188), (404, 184), (424, 224), (362, 247))], "head", MAIN, 4); hd = ["skull"]; mark("vs", [(312, 166), (378, 134), (385, 152), (332, 172), (331, 192), (316, 192)], hd, "head", CYAN, 0.008, step=6.0); mark("vb", [(332, 171), (384, 150), (384, 176), (332, 190)], hd, "head", BLACKV, 0.006, step=6.0)
    SP("hn0", [(396, 122, 0.030), (268, 48, 0.040)], [17, 1.8], "head", MAIN, "shell", 8); SP("hn1", [(340, 158, 0.0), (208, 110, 0.0)], [14, 1.8], "head", MAIN, "shell", 8); sheet("cst", [(395, 108), (440, 90), (520, 74), (532, 84), (482, 146), (430, 170), (424, 190), (404, 190)], 0.0, 0.050, MAIN, "head", "shell"); SP("cy0", [(422, 232, 0.036), (408, 192, 0.044), (424, 126, 0.044), (480, 90, 0.030), (540, 76, 0.010)], [3, 8, 9, 8, 7], "head", CYAN, "glow"); SP("cy1", [(520, 82, 0.0), (562, 52, 0.0), (604, 31, 0.0)], [8, 15, 1.8], "head", CYAN, "glow", 6); SP("spk", [(430, 222, 0.0), (516, 191, 0.0)], [18, 1.8], "head", MAIN, "shell", 8)
    # the fan of blades
    sheet("fan", [(600, 250), (650, 235), (695, 120), (722, 92), (740, 120), (722, 228), (765, 240), (840, 160), (876, 148), (878, 185), (828, 272), (855, 300), (930, 260), (972, 256), (964, 298), (850, 395), (664, 474), (600, 440), (560, 360)], -0.060, 0.044, MAIN, "body", "shell"); [mark(f"ft{i}", O, ["fan"], "body", TIP, 0.004, step=9.0) for i, O in enumerate(([(697, 122), (722, 94), (738, 120), (734, 152), (686, 152)], [(842, 162), (874, 150), (876, 184), (856, 216), (816, 190)], [(930, 262), (970, 258), (962, 296), (926, 326), (892, 280)]))]; [mark(f"fr{i}", ribbon(L, 3), ["fan"], "body", DARK, 0.006, step=9.0) for i, L in enumerate(([(650, 400), (690, 280), (674, 232)], [(680, 420), (760, 280), (800, 230)], [(690, 440), (800, 370), (856, 340)]))]; sheet("fan2", [(548, 250), (546, 210), (556, 180), (574, 187), (590, 250)], -0.150, 0.030, TIP)
    H_("spur", [(664, 480, -0.05), (690, 470, -0.05), (741, 492, -0.05), (706, 546, -0.05), (690, 505, 0.0), (690, 505, -0.10)], "tail", MAIN); H_("bk", [(x, y, d) for d in (-0.200, -0.120) for x, y in ((560, 480), (640, 470), (650, 540), (570, 560))], "body", DARK)
    # the pale star at the shoulder
    [SP(f"cs{i}", L, R, "body", CYAN, "glow", 8) for i, (L, R) in enumerate((([(526, 428, 0.180), (570, 444, 0.190), (606, 460, 0.170), (616, 512, 0.150), (600, 572, 0.160), (560, 600, 0.180), (528, 612, 0.180)], [12, 18, 14, 22, 15, 16, 10]), ([(600, 446, 0.170), (662, 360, 0.150), (706, 304, 0.140), (775, 235, 0.140)], [11, 10, 28, 1.8]), ([(604, 576, 0.160), (680, 652, 0.140), (738, 690, 0.140), (793, 745, 0.140)], [11, 10, 27, 1.8])))]
    # the great forelegs
    LIM("fR", [(540, 520, 0.080), (450, 584, 0.120), (460, 690, 0.120), (500, 800, 0.120), (536, 880, 0.120)], [84, 60, 74, 72, 70], "legR"); EL("fRp", 548, 880, 0.120, 104, 54, 56, "legR"); [H_(f"cR{i}", [(x - w, 880, d), (x + w, 880, d), (x, 880, d + 0.050), (x, 880, d - 0.040), (x - w * 0.9, 930, d), (x + w * 0.9, 930, d), (u_, v, d)], "legR", TIP, 3) for i, (x, w, d, u_, v) in enumerate(((472, 32, 0.140, 529, 1072), (556, 32, 0.170, 590, 1028), (628, 28, 0.130, 666, 1038)))]; b.paint(lambda P: 0.8 * smoothstep(830, 930, X(P)[:, 1]), TIP, on=["fR", "fRp"])
    SP("wsR", [(388, 652, 0.130), (380, 616, 0.150), (350, 590, 0.150), (250, 522, 0.150), (145, 449, 0.150)], [2, 16, 9, 7, 2], "legR", CYAN, "glow", 8); LIM("fL", [(410, 560, -0.050), (366, 650, -0.050), (340, 740, -0.050), (326, 850, -0.050)], [60, 50, 54, 72], "legL"); EL("fLp", 324, 924, -0.050, 104, 60, 60, "legL"); [H_(f"cL{i}", [(x - w, 930, d), (x + w, 930, d), (x, 930, d + 0.050), (x, 930, d - 0.040), (x - w * 0.9, 980, d), (x + w * 0.9, 980, d), (u_, v, d)], "legL", TIP, 3) for i, (x, w, d, u_, v) in enumerate(((248, 28, -0.040, 255, 1099), (326, 30, -0.010, 322, 1071), (400, 28, -0.040, 397, 1081)))]; b.paint(lambda P: 0.8 * smoothstep(890, 980, X(P)[:, 1]), TIP, on=["fL", "fLp"]); SP("wsL", [(288, 748, -0.030), (300, 700, -0.020), (282, 680, -0.020), (240, 612, -0.020), (196, 539, -0.020)], [2, 14, 9, 7, 2], "legL", CYAN, "glow", 8)
    LIM("hR", [(668, 560, 0.0), (690, 660, 0.0), (726, 760, 0.0), (790, 890, 0.0), (822, 980, 0.0), (826, 1034, 0.0)], [82, 54, 44, 36, 20, 5], "hindR"); LIM("hL", [(590, 600, -0.160), (580, 700, -0.180), (596, 780, -0.180), (600, 900, -0.180), (606, 1000, -0.180)], [64, 46, 36, 28, 5], "hindL", DARK); shade(["trunk", "hR", "fL"], DARK, 0.4)
    EYE = [(-1.0, 0.1), (-0.2, 0.6), (0.9, 1.0), (1.0, -0.2), (0.3, -0.7), (-0.6, -0.8)]; face([(367, 163, 0.098, N * 0.98 - E * 0.10)], (0.0200, 0.0150), EYE, iris(BLACKV, "#F02028", "#FFB0A8", 0.0, 0.1, (0.55, 0.75), (0.16, 0.20)), BLACKV, lw=0.24, lift=0.012)


if __name__ == "__main__":
    dialgaorigin(*args())
