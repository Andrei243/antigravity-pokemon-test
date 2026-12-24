# Gigantamax Urshifu of the Rapid Strike Style sculpted again from nothing, from its two pictures: a giant in a crane's
# stance, blue signs over a white hide, a knee raised in a fan of blue feathers, ribbons whipping round it.
# Traced in its 3D picture's own pixels, 1120 to the side, each part with a depth toward the viewer.
#   blender --background --factory-startup --python sculpts/urshifurapidstrikegmax.py -- <the export's Urshifu-Rapid-Strike-Gmax.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, slab, ring_band, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
MAIN, SHADE, BLUE, BLUEDK, BLUELT, YEL, BROWN, CLOUD, INK = "#F0ECF0", "#BDB4C4", "#2440D8", "#14248E", "#4C64D8", "#C8B43C", "#7E4E1E", "#E0204C", "#17131A"
B = L_.Short(280, 549, 0.00180, 0.80); Q = B.q / 2; at = lambda x, y, d=0.0: B.at(x / 2, y / 2, d); E = unit(*B.E); DX = np.array(B.E) * Q; N = B.N; UP = np.array([0, 0, 1.0]); KX = float(np.linalg.norm(DX))


def urshifurapidstrikegmax(src, out_):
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
    LIM("trunk", [(520, 740, 0.0), (500, 620, 0.0), (490, 480, 0.0), (510, 350, 0.0), (530, 260, 0.0)], [104, 96, 118, 132, 100]); EL("hips", 510, 720, 0.010, 118, 90, 108); on = ["trunk", "hips"]
    # the head thrown back
    EL("head", 482, 158, 0.030, 74, 76, 74, "head", BLUEDK); EL("face", 524, 148, 0.074, 40, 42, 46, "head", BROWN); EL("jaw", 516, 190, 0.074, 42, 26, 40, "head"); SP("sL", [(498, 128, 0.080), (490, 78, 0.080), (486, 26, 0.076)], [24, 16, 1.5], "head", BLUEDK, "fur"); SP("sLw", [(500, 134, 0.100), (494, 92, 0.098)], [14, 2], "head", MAIN, "fur"); SP("sR", [(546, 118, 0.050), (544, 78, 0.046), (543, 38, 0.044)], [18, 12, 1.5], "head", BLUEDK, "fur")
    [SP(f"hr{i}", [(x, y, d), (u_, v, d + 0.004)], [r, 1.6], "head", BLUE, "fur") for i, (x, y, u_, v, r, d) in enumerate(((452, 120, 440, 82, 26, 0.060), (440, 150, 424, 206, 28, 0.090), (470, 140, 480, 214, 28, 0.110), (430, 180, 432, 262, 30, 0.070)))]
    SP("rbA", [(430, 150, 0.050), (366, 196, 0.060), (340, 250, 0.060), (398, 232, 0.110)], [16, 20, 12, 5], "head", BLUE, "fur"); SP("rbB", [(560, 160, 0.030), (604, 164, 0.030), (640, 186, 0.030)], [12, 14, 5], "head", BLUE, "fur")
    for i, (L, R) in enumerate((([(396, 226, 0.130), (410, 290, 0.150), (392, 356, 0.150)], [24, 25, 22]), ([(512, 224, 0.140), (514, 300, 0.156), (560, 364, 0.150), (608, 404, 0.130)], [26, 28, 28, 14]))): SP(f"stw{i}", L, R, "body", MAIN, "fur"); SP(f"stb{i}", [(x - 14, y + 4, z - 0.012) for x, y, z in L], [r * 1.06 for r in R], "body", BLUE, "fur")
    mark("chest", [(450, 290), (500, 264), (486, 330), (560, 420), (520, 470), (560, 500), (500, 560), (430, 560), (436, 440), (460, 380), (430, 340)], on, "body", BLUE, 0.010, cut=3); mark("chestw", [(462, 300), (490, 284), (476, 350), (456, 372), (440, 330)], on + ["chest"], "body", MAIN, 0.008, step=9.0)
    # the arm across and the fist
    LIM("aL1", [(430, 300, 0.030), (330, 380, 0.040), (296, 450, 0.060)], [70, 56, 50], "armL"); LIM("aL2", [(296, 452, 0.070), (350, 456, 0.110), (396, 430, 0.140)], [48, 44, 38], "armL"); mark("bl", [(306, 410), (380, 372), (368, 396), (404, 404), (330, 402)], ["aL1", "aL2"], "armL", BLUE, 0.012); EJ("fist", 424, 402, 0.150, 54, 42, 44, "armL", BLUE, "fur"); [SP(f"nl{i}", [(410 + 24 * i, 440 - 3 * i, 0.180), (418 + 24 * i, 474 + 4 * i, 0.184)], [16, 11], "armL", YEL) for i in range(4)]; SP("tasA", [(370, 490, 0.040), (300, 536, 0.040), (240, 516, 0.036), (190, 524, 0.030)], [18, 20, 19, 20], "armL", BLUE, "fur"); [SP(f"ta{i}", [(186, 520 + 6 * i, 0.030), (u_, v, 0.030)], [12, 1.4], "armL", BLUE, "fur") for i, (u_, v) in enumerate(((153, 550), (176, 566), (202, 571)))]
    # the arm flung out
    LIM("aR1", [(590, 260, 0.0), (690, 244, 0.010), (750, 210, 0.020)], [84, 66, 48], "armR"); LIM("aR2", [(750, 210, 0.020), (800, 140, 0.040), (846, 122, 0.050)], [46, 36, 32], "armR"); SP("fin", [(700, 200, 0.0), (770, 118, 0.016), (840, 96, 0.024), (900, 120, 0.030)], [8, 14, 14, 6], "armR", BLUE, "fur"); mark("br", [(560, 220), (640, 194), (580, 250), (564, 330), (604, 392), (530, 330), (526, 256)], ["aR1", "trunk"], "armR", BLUE, 0.014); [SP(f"nr{i}", [(840 + 16 * i, 128 + 8 * i, 0.070), (872 + 14 * i, 164 + 6 * i, 0.074)], [17, 13], "armR", YEL) for i in range(4)]; SP("thb", [(806, 160, 0.070), (822, 206, 0.080), (854, 208, 0.080)], [18, 20, 9], "armR", YEL)
    # the raised knee in its fan
    [SP(f"fan{i}", [(720, 520, 0.030), ((720 + u_) / 2, (520 + v) / 2, 0.036), (u_, v, 0.030)], [58, 52, 28], "legR", BLUE, "fur", 14) for i, (u_, v) in enumerate(((664, 296), (770, 282), (866, 304), (872, 512), (836, 604), (592, 636), (556, 486), (590, 420)))]; LIM("lR", [(716, 520, 0.140), (704, 610, 0.160), (680, 700, 0.160), (672, 770, 0.160)], [92, 84, 60, 50], "legR"); [mark(f"st{i}", O, ["lR"], "legR", BLUELT, 0.010, step=9.0) for i, O in enumerate(([(682, 545), (680, 660), (664, 780), (648, 778), (662, 650)], [(752, 500), (738, 620), (698, 780), (680, 778), (706, 640)], [(782, 566), (762, 660), (722, 780), (706, 778), (740, 660)]))]; [(EJ(f"kk{i}", 636 + 28 * i, 800 + 3 * i, 0.206, 17, 24, 18, "legR", BLUELT, "fur"), SP(f"tt{i}", [(634 + 28 * i, 832 + 2 * i, 0.210), (634 + 27 * i, 890, 0.220)], [17, 2.0], "legR", YEL)) for i in range(4)]
    # the leg it stands on, the long sash
    LIM("lL", [(510, 800, 0.0), (520, 900, 0.0), (556, 1010, 0.0), (556, 1050, 0.0)], [94, 84, 54, 48], "legL"); mark("sl", [(478, 876), (500, 960), (518, 1040), (500, 1040), (482, 960)], ["lL"], "legL", BLUE, 0.010); LIM("fL", [(560, 1062, 0.0), (490, 1066, 0.030)], [28, 20], "legL"); SP("tL", [(478, 1074, 0.040), (418, 1096, 0.044)], [20, 5], "legL", YEL)
    SP("sash", [(450, 440, 0.130), (440, 560, 0.140), (400, 670, 0.140), (310, 750, 0.130), (264, 820, 0.120), (300, 890, 0.120)], [54, 78, 70, 56, 40, 22], "body", BLUEDK, "fur"); [SP(f"sh{i}", [(296 + 6 * i, 880 - 8 * i, 0.120), (u_, v, 0.120)], [14, 1.4], "body", BLUE, "fur") for i, (u_, v) in enumerate(((340, 912), (348, 880), (330, 862)))]; SP("hipb", [(330, 780, 0.070), (430, 806, 0.110), (520, 814, 0.120), (612, 786, 0.110)], [26, 34, 34, 22], "body", BLUELT, "fur"); SP("trl", [(800, 620, -0.040), (846, 720, -0.040), (810, 810, -0.040), (730, 826, -0.030)], [36, 34, 28, 14], "body", BLUEDK, "fur"); SP("tasB", [(850, 440, 0.0), (896, 392, 0.0), (946, 420, 0.0), (944, 456, 0.0)], [16, 20, 20, 20], "body", BLUE, "fur"); [SP(f"tb{i}", [(934 + 8 * i, 452, 0.0), (u_, v, 0.0)], [11, 1.4], "body", BLUE, "fur") for i, (u_, v) in enumerate(((890, 490), (920, 496), (962, 497)))]
    for i, (x, y, r, d) in enumerate(((396, 134, 17, 0.080), (398, 110, 13, 0.076), (410, 92, 9, 0.072), (426, 78, 5, 0.070), (598, 80, 17, 0.030), (616, 96, 13, 0.030), (622, 116, 9, 0.030), (612, 134, 5, 0.030))): EJ(f"cl{i}", x, y, d, r, r, r, "head", CLOUD, "glow", sub=3)
    shade(["trunk", "hips"], SHADE, 0.35); EYE = [(-1.0, -0.6), (0.0, -0.8), (1.0, -0.3), (0.95, 0.75), (0.1, 0.35), (-0.8, 0.0)]; face([(550, 134, 0.10, N * 0.9 + E * 0.44), (504, 132, 0.12, N * 0.95 - E * 0.3)], (0.0125, 0.0115), EYE, iris("#F8F8F8", "#F8F8F8", "#2030A0", 0, 0, (0.5, 0.5), (0.22, 0.40)), BROWN, lw=0.36)


if __name__ == "__main__":
    urshifurapidstrikegmax(*args())
