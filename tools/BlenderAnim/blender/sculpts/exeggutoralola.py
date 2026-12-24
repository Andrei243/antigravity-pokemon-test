# Alolan Exeggutor sculpted again from nothing, from its two pictures: a palm tree with feet, its trunk ringed to the top,
# three laughing heads under a burst of fronds and a fourth on its tail.
# Traced in its 3D picture's own pixels, 1120 to the side, each part with a depth toward the viewer.
#   blender --background --factory-startup --python sculpts/exeggutoralola.py -- <the export's Exeggutor-Alola.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, slab, ring_band, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
MAIN, LINE, YELLOW, YELDK, LEAF, LEAFDK, GREEN, WHITE, MOUTH, TONGUE, INK = "#CB9368", "#8E5E3C", "#F3E07C", "#D4BC58", "#3E9A2C", "#2A7420", "#A8DC78", "#F8F8F4", "#7A2420", "#F07878", "#17131A"
B = L_.Short(270, 549, 0.00356, 0.92); Q = B.q / 2; at = lambda x, y, d=0.0: B.at(x / 2, y / 2, d * 2.0); E = unit(*B.E); DX = np.array(B.E) * Q; N = B.N; UP = np.array([0, 0, 1.0]); KX = float(np.linalg.norm(DX))


def exeggutoralola(src, out_):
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
            V, F = SH[n]; V = np.array(V); p = np.column_stack([X(V), V @ N / 2.0]); R += [p[[f[0], f[i], f[i + 1]]] for f in F for i in range(1, len(f) - 1)]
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
    def face(places, half, out, look, lid, lids=None, **kw): b.build(voxel=0.0128, smooth=4, band=0.003, wband=0.034); L_.eyes(b, k, B, [(at(x, y, d), n) for x, y, d, n in places], half, out, look, lid, **{**dict(rimwide=1.18, cut=(0.12, 0.35), shut=1.0, lw=0.26), **kw}); k.export(out_)
    def iris(white, col, pupil=INK, cx=0.0, cy=0.0, r=(0.46, 0.66), p=(0.18, 0.44)):
        def look(u_, v): c = np.tile(srgb(white), (len(u_), 1)); c[np.hypot((u_ - cx) / r[0], (v - cy) / r[1]) < 1] = srgb(col); c[np.hypot((u_ - cx) / p[0], (v - cy) / p[1]) < 1] = srgb(pupil); return c
        return look
    LIM("belly", [(530, 800, 0.0), (532, 870, 0.0), (536, 950, 0.0), (538, 990, 0.0)], [30, 62, 78, 74], "body", MAIN, 34); LIM("stem", [(532, 380, 0.0), (532, 560, 0.0), (530, 720, 0.0), (530, 820, 0.0)], [23, 21, 24, 30], "neck", MAIN, 30); LIM("cup", [(532, 390, 0.0), (532, 350, 0.0), (532, 318, 0.0)], [24, 40, 52], "head", MAIN, 30)
    on = ["stem", "belly", "cup"]; [band(f"rg{i}", x, y, 0.0, UP, r + 2.2, 2.6, "neck", LINE, "skin", 26) for i, (x, y, r) in enumerate(((532, 372, 29), (532, 419, 22), (532, 463, 22), (532, 506, 21.5), (531, 546, 21), (531, 586, 21.5), (531, 627, 22), (530, 672, 23), (530, 722, 24), (530, 776, 27), (530, 824, 33)))]; [mark(f"bl{i}", ribbon([(530 - w, y + 8), (530 - w * 0.4, y), (530 + w * 0.4, y), (530 + w, y + 8)], 2.6), on, "body", LINE, 0.005) for i, (y, w) in enumerate(((908, 66), (956, 72)))]
    # feet
    for bn, x, d in (("legL", 484, 0.030), ("legR", 590, 0.030)): LIM(bn + "l", [(x + (10 if x < 530 else -6), 1000, d), (x + 2, 1050, d + 0.010)], [36, 31], bn); EL(bn + "f", x, 1076, d + 0.036, 38, 20, 50, bn); [SP(f"{bn}t{i}", [(x - 20 + 20 * i, 1080, d + 0.088), (x - 24 + 24 * i, 1094, d + 0.110)], [11, 2.5], bn, WHITE) for i in range(3)]
    # the tail and its fourth head
    LIM("tail", [(570, 990, -0.050), (650, 1004, -0.070), (720, 960, -0.080), (762, 898, -0.080)], [44, 29, 20, 13], "tail"); EJ("nut", 780, 918, -0.074, 32, 34, 32, "tail", GREEN, "leaf"); [SP(f"tr{i}", [(x - 5, y, -0.070), (x + 5, y - 2, -0.070)], [r, r], "tail", LINE, "skin") for i, (x, y, r) in enumerate(())]
    def frond(n, x, y, d, u_, v, e, w, lift, bone):           # a frond: a keeled blade that arches out and hangs
        p, q = np.array((x, y, d), float), np.array((u_, v, e), float); m1, m2 = p + (q - p) * 0.35 + (0, -lift, 0), p + (q - p) * 0.72 + (0, -lift * 0.8, 0); SP(n, [tuple(p), tuple(m1), tuple(m2), tuple(q)], [w * 0.5, w, w * 0.72, 1.2], bone, LEAF, "leaf", 5)
    for i, (u_, v, e, w, lf) in enumerate(((372, 48, -0.040, 19, 30), (490, 34, -0.060, 14, 6), (606, 96, -0.030, 14, 8), (748, 102, -0.020, 19, 30), (702, 152, 0.040, 13, 14), (806, 218, 0.0, 22, 44), (300, 134, 0.0, 19, 40), (352, 194, 0.050, 13, 22), (282, 296, 0.020, 21, 52), (764, 324, 0.020, 21, 56), (342, 384, 0.050, 18, 54), (436, 388, 0.070, 15, 40), (636, 374, 0.070, 14, 40), (672, 352, 0.060, 15, 44), (420, 90, -0.120, 20, 20), (640, 80, -0.120, 20, 20), (330, 250, -0.130, 21, 44), (720, 250, -0.130, 21, 44), (530, 60, -0.130, 20, 10), (440, 330, -0.120, 20, 50), (640, 330, -0.120, 20, 50))): frond(f"fr{i}", 530 + (u_ - 530) * 0.08, 210, 0.0 if e > -0.1 else -0.030, u_, v, e, w * 1.15, lf, "leaves")
    frond("tf1", 762, 888, -0.080, 698, 892, -0.070, 13, 24, "tail"); frond("tf2", 764, 888, -0.080, 840, 858, -0.080, 13, 18, "tail")
    # the three heads
    EL("hA", 466, 284, 0.030, 44, 45, 44, "head", YELLOW); EL("hC", 602, 284, 0.030, 44, 48, 44, "head", YELLOW); EL("hB", 526, 268, 0.056, 48, 51, 50, "head", YELLOW); hd = ["hA", "hB", "hC"]
    mark("mB", [(494, 264), (526, 262), (556, 264), (550, 292), (536, 308), (514, 306), (498, 290)], hd, "head", MOUTH, 0.006, step=7.0); mark("tB", [(506, 278), (526, 270), (546, 278), (540, 302), (524, 306), (508, 298)], hd, "head", TONGUE, 0.010, step=7.0); mark("mA", [(428, 276), (464, 278), (470, 296), (458, 312), (440, 306), (430, 292)], hd, "head", MOUTH, 0.006, step=7.0); mark("tA", [(442, 290), (460, 284), (466, 298), (456, 311), (446, 306)], hd, "head", TONGUE, 0.010, step=7.0); mark("mC", [(596, 276), (612, 290), (636, 292), (630, 298), (610, 297), (598, 286)], hd, "head", TONGUE, 0.007, step=6.0)
    [mark(f"tooth{i}", O, hd, "head", WHITE, 0.012, step=5.0) for i, O in enumerate(([(498, 263), (508, 263), (504, 274)], [(544, 263), (554, 263), (549, 274)], [(436, 276), (445, 277), (441, 287)]))]; [mark(f"ew{i}", O, hd, "head", WHITE, 0.007, step=5.0) for i, O in enumerate(([(454, 260), (470, 252), (482, 258), (468, 264)], [(594, 256), (608, 258), (606, 266), (592, 262)], [(620, 262), (638, 266), (634, 274), (620, 270)]))]; [mark(f"el{i}", ribbon(L, 1.8), hd, "head", INK, 0.012) for i, L in enumerate(([(452, 260), (468, 257), (484, 259)], [(588, 258), (600, 260), (610, 264)], [(616, 265), (628, 269), (640, 273)]))]
    EYE = [(-1.0, 0.0), (-0.75, 0.62), (-0.1, 0.98), (0.6, 0.80), (1.0, 0.1), (0.75, -0.65), (0.1, -0.98), (-0.65, -0.72)]; face([(544, 240, 0.09, N * 0.96 + E * 0.24), (508, 240, 0.09, N * 0.96 - E * 0.22)], (0.0250, 0.0290), EYE, iris(WHITE, INK, INK, 0, 0, (0.20, 0.20), (0.1, 0.1)), YELLOW, lw=0.30, lift=0.012)


if __name__ == "__main__":
    exeggutoralola(*args())
