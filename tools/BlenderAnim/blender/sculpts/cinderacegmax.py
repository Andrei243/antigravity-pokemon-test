# Gigantamax Cinderace sculpted again from nothing, from its two pictures: the striker small on top of a great burning ball
# with a grinning face, one long ear streaming out behind like a wing.
# Traced in its 3D picture's own pixels, 1120 to the side, each part with a depth toward the viewer.
#   blender --background --factory-startup --python sculpts/cinderacegmax.py -- <the export's Cinderace-Gmax.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, slab, ring_band, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
MAIN, AMBER, FLAME, FLAMEDK, WHITE, HIDE, RED, NAVY, GOLD, CLOUD, INK = "#FFD42A", "#F09A28", "#FA7414", "#EC5410", "#FFFFFF", "#F0E4EA", "#E03A22", "#1E2A5C", "#F0B030", "#E0204C", "#17131A"
B = L_.Short(265, 549, 0.00180, 0.97); Q = B.q / 2; at = lambda x, y, d=0.0: B.at(x / 2, y / 2, d); E = unit(*B.E); DX = np.array(B.E) * Q; N = B.N; UP = np.array([0, 0, 1.0]); KX = float(np.linalg.norm(DX))


def cinderacegmax(src, out_):
    k = Kit(src, coat="glow"); b = k.bird = g.Bird(k); SH = {}; X = lambda P: B.back(P)[0] * 2.0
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
    def face(places, half, out, look, lid, lids=None, **kw): b.build(voxel=0.0086, smooth=4, band=0.003, wband=0.034); L_.eyes(b, k, B, [(at(x, y, d), n) for x, y, d, n in places], half, out, look, lid, **{**dict(rimwide=1.18, cut=(0.12, 0.35), shut=1.0, lw=0.26), **kw}); k.export(out_)
    def iris(white, col, pupil=INK, cx=0.0, cy=0.0, r=(0.46, 0.66), p=(0.18, 0.44)):
        def look(u_, v): c = np.tile(srgb(white), (len(u_), 1)); c[np.hypot((u_ - cx) / r[0], (v - cy) / r[1]) < 1] = srgb(col); c[np.hypot((u_ - cx) / p[0], (v - cy) / p[1]) < 1] = srgb(pupil); return c
        return look
    EL("ball", 430, 728, 0.0, 372, 370, 340, "body", MAIN, 0, 6); EL("rim", 452, 744, -0.050, 368, 354, 330, "body", FLAMEDK, 0, 6); b.paint(lambda P: smoothstep(790, 1010, X(P)[:, 1]), FLAME, on=["ball"]); b.paint(lambda P: 0.75 * smoothstep(690, 860, X(P)[:, 1]), AMBER, on=["ball"])
    [mark(f"fc{i}", O, ["ball", "rim"], "body", "#FFF23A", 0.005, "glow", cut=3) for i, O in enumerate(([(372, 496), (560, 410), (562, 500), (554, 606), (516, 692), (446, 730), (388, 702), (362, 624)], [(70, 604), (100, 530), (140, 562), (140, 746), (110, 776), (72, 728)], [(170, 632), (270, 616), (220, 700)]))]; [mark(f"fd{i}", O, ["ball", "rim"], "body", WHITE, 0.010, "glow", cut=3) for i, O in enumerate(([(385, 505), (546, 427), (548, 500), (540, 602), (505, 680), (446, 714), (400, 690), (376, 620)], [(80, 606), (104, 548), (129, 570), (128, 740), (108, 760), (82, 720)], [(183, 640), (255, 628), (218, 684)]))]
    # the fire over it, orange with a yellow heart
    fl = lambda n, L, R, c=FLAME: SP(n, L, R, "body", c, "glow", 16)
    fl("f0", [(90, 480, 0.080), (190, 440, 0.120), (320, 372, 0.130), (450, 330, 0.120), (556, 278, 0.080), (630, 210, 0.060)], [30, 56, 58, 48, 38, 2]); fl("f0y", [(130, 500, 0.150), (230, 440, 0.180), (360, 372, 0.180), (500, 320, 0.150)], [6, 26, 24, 3], MAIN); fl("f1", [(190, 420, 0.060), (250, 320, 0.060), (320, 280, 0.050), (378, 258, 0.050)], [46, 42, 20, 2]); fl("f2", [(96, 460, 0.050), (130, 400, 0.050), (170, 368, 0.050)], [30, 20, 2]); fl("f3", [(620, 420, 0.100), (700, 360, 0.090), (760, 320, 0.080), (802, 292, 0.080)], [60, 46, 28, 2]); fl("f4", [(740, 480, 0.040), (790, 440, 0.040), (824, 464, 0.040)], [50, 26, 2]); fl("f5", [(760, 600, 0.020), (800, 520, 0.010), (824, 470, 0.010)], [46, 26, 2]); fl("f6", [(560, 380, 0.120), (590, 350, 0.110), (612, 318, 0.110)], [34, 18, 2]); fl("f7", [(630, 400, 0.100), (662, 366, 0.090), (676, 332, 0.090)], [30, 14, 2])
    fl("tl", [(740, 860, -0.040), (840, 800, -0.050), (900, 730, -0.050), (988, 668, -0.050)], [70, 50, 28, 2]); fl("tl2", [(800, 790, -0.040), (862, 760, -0.040), (858, 716, -0.040)], [40, 20, 2]); fl("tl3", [(880, 744, -0.030), (920, 712, -0.030), (960, 686, -0.030)], [10, 9, 2], MAIN)
    [fl(f"bk{i}", [(x, y, d), ((x + u_) / 2, (y + v) / 2 - 12, d - 0.030), (u_, v, d - 0.030)], [r, r * 0.6, 2]) for i, (x, y, d, u_, v, r) in enumerate(((300, 420, -0.130, 250, 280, 70), (440, 400, -0.150, 470, 270, 74), (580, 440, -0.150, 660, 320, 70), (700, 560, -0.150, 800, 470, 60), (180, 520, -0.130, 90, 420, 60), (360, 470, -0.230, 340, 330, 80), (520, 480, -0.230, 560, 350, 80)))]; EL("mound", 440, 380, 0.0, 130, 70, 150, "body", FLAME)
    # the striker
    for s, x, x2, d in (("L", 402, 398, 0.040), ("R", 440, 455, 0.030)): bn = "leg" + s; y1 = 262 if s == "L" else 246; SP(bn, [(x, 186, d), (x2, 220, d), (x2, y1, d)], [24, 25, 21], bn, RED, "cloth"); band(bn + "c", x2, y1 + 20, d, UP, 25, 13, bn, GOLD, "fur"); EJ(bn + "f", x2 + 2, y1 + 40, d + 0.018, 15, 10, 26, bn, "#26262E", "leather")
    SP("trs", [(424, 180, 0.036), (424, 150, 0.036), (424, 128, 0.036)], [28, 24, 22], "body", HIDE, "fur"); band("blt", 422, 174, 0.036, UP, 31, 8, "body", NAVY, "cloth"); band("col", 428, 130, 0.036, UP, 29, 9, "body", NAVY, "cloth"); [SP(f"cs{i}", [(458, 124 + 6 * i, 0.036), (480, 112 + 16 * i, 0.034)], [9, 1.5], "body", NAVY, "cloth", 6) for i in range(3)]
    EL("skull", 434, 100, 0.040, 36, 32, 36, "head", HIDE); EL("muzz", 416, 122, 0.056, 38, 18, 28, "head", HIDE); EJ("cap", 436, 80, 0.036, 34, 19, 34, "head", RED, "fur"); SP("tuft", [(420, 80, 0.050), (440, 70, 0.050), (458, 54, 0.044)], [12, 9, 1.5], "head", RED, "fur"); mark("brow", [(406, 96), (426, 100), (452, 88), (444, 80), (424, 90), (408, 84)], ["skull", "cap"], "head", GOLD, 0.008, step=5.0); SP("erB", [(462, 94, 0.030), (492, 88, 0.026), (530, 84, 0.024)], [12, 13, 2], "head", RED, "fur")
    SP("arL", [(398, 140, 0.050), (380, 176, 0.050), (374, 214, 0.050)], [12, 10, 8], "armL", HIDE, "fur"); band("al", 377, 196, 0.050, UP, 13, 12, "armL", GOLD, "cloth"); SP("arR", [(450, 140, 0.030), (466, 170, 0.026), (470, 190, 0.026)], [11, 9, 6], "armR", HIDE, "fur")
    SP("ear", [(462, 118, 0.020), (510, 178, 0.010), (580, 236, 0.0), (680, 282, -0.010), (790, 330, -0.010), (900, 364, -0.010), (980, 388, -0.010), (1040, 402, -0.010)], [18, 28, 38, 46, 56, 44, 26, 3], "head", WHITE, "fur", 24); [SP(f"ea{i}", [(x, y, -0.006), ((x + u_) / 2 + 6, (y + v) / 2, -0.006), (u_, v, -0.006)], [24, 20, 2], "head", WHITE, "fur") for i, (x, y, u_, v) in enumerate(((800, 366, 860, 452), (840, 370, 912, 450), (880, 376, 974, 433)))]; mark("est", [(478, 128), (500, 146), (540, 194), (574, 242), (552, 240), (510, 196), (484, 156)], ["ear"], "head", GOLD, 0.006, step=8.0)
    for i, (x, y, r) in enumerate(((468, 42, 12), (482, 48, 9), (493, 60, 6), (391, 62, 9), (390, 48, 6), (404, 41, 4))): EJ(f"cl{i}", x, y, 0.030, r, r, r, "head", CLOUD, "glow", sub=3)
    EYE = [(-1.0, -0.5), (0.0, -0.9), (0.9, -0.5), (1.0, 0.7), (0.1, 0.5), (-0.8, 0.0)]; face([(446, 102, 0.0, N * 0.98 + E * 0.15), (412, 102, 0.0, N * 0.75 - E * 0.65)], (0.0085, 0.0080), EYE, iris("#FFFFFF", "#D03020", INK, -0.1, 0, (0.45, 0.8), (0.2, 0.4)), HIDE, lw=0.34, lift=0.010)


if __name__ == "__main__":
    cinderacegmax(*args())
