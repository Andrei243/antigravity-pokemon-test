# Mega Gallade sculpted again from nothing, from its two pictures: a knight in a wide stance, one arm a great curved
# blade held across, a crescent for a crest and a torn cape on the wind.
# Traced in its 3D picture's own pixels, 1120 to the side, each part with a depth toward the viewer.
#   blender --background --factory-startup --python sculpts/gallademega.py -- <the export's Gallade-Mega.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, slab, ring_band, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
MAIN, SHADE, GREEN, BLUE, BLUELT, BLUEDK, RED, INK = "#EFF3F6", "#C2CED6", "#0AA469", "#62AECF", "#8CC8E2", "#4488AA", "#F0466A", "#17131A"
B = L_.Short(280, 549, 0.00178, 0.72); Q = B.q / 2; at = lambda x, y, d=0.0: B.at(x / 2, y / 2, d); E = unit(*B.E); DX = np.array(B.E) * Q; N = B.N; UP = np.array([0, 0, 1.0]); KX = float(np.linalg.norm(DX))


def gallademega(src, out_):
    k = Kit(src, coat="skin"); b = k.bird = g.Bird(k); SH = {}; X = lambda P: B.back(P)[0] * 2.0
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
    def face(places, half, out, look, lid, lids=None, **kw): b.build(voxel=0.0066, smooth=4, band=0.003, wband=0.034); L_.eyes(b, k, B, [(at(x, y, d), n) for x, y, d, n in places], half, out, look, lid, **{**dict(rimwide=1.18, cut=(0.12, 0.35), shut=1.0, lw=0.26), **kw}); k.export(out_)
    def iris(white, col, pupil=INK, cx=0.0, cy=0.0, r=(0.46, 0.66), p=(0.18, 0.44)):
        def look(u_, v): c = np.tile(srgb(white), (len(u_), 1)); c[np.hypot((u_ - cx) / r[0], (v - cy) / r[1]) < 1] = srgb(col); c[np.hypot((u_ - cx) / p[0], (v - cy) / p[1]) < 1] = srgb(pupil); return c
        return look
    # the cape
    sheet("capeL", [(420, 540), (320, 590), (200, 700), (100, 840), (28, 965), (60, 973), (160, 925), (206, 850), (200, 890), (250, 948), (325, 925), (360, 830), (358, 905), (400, 913), (475, 900), (480, 760), (470, 600)], -0.075, 0.016, BLUE, "body"); sheet("capeR", [(480, 520), (555, 531), (700, 500), (850, 473), (1000, 490), (1097, 530), (975, 638), (870, 612), (970, 650), (940, 725), (890, 750), (800, 815), (715, 790), (590, 720), (470, 640)], -0.080, 0.016, BLUE, "body")
    [SP(f"fold{i}", [(x, y, -0.070), ((x + u_) / 2, (y + v) / 2 + 6, -0.062), (u_, v, -0.066)], [5, 12, 3], "body", BLUEDK, "skin", 8) for i, (x, y, u_, v) in enumerate(((560, 600, 960, 540), (580, 660, 900, 700), (380, 640, 120, 900), (420, 700, 300, 900)))]
    # a slender trunk on a broad hip
    LIM("torso", [(452, 498, 0.0), (456, 560, 0.0), (470, 650, 0.0)], [50, 37, 42]); EL("hip", 472, 705, 0.0, 120, 66, 92); LIM("neck", [(440, 500, 0.0), (436, 450, 0.010)], [16, 16], "head"); mark("horn", [(452, 528), (469, 525), (473, 588)], ["torso"], "body", RED, 0.010, step=8.0); [mark(f"zz{i}", ribbon(L, 2.4), ["torso", "hip"], "body", SHADE, 0.006) for i, L in enumerate(([(440, 612), (462, 654), (474, 610)], [(474, 610), (492, 652), (502, 610)]))]
    # head
    EL("head", 424, 388, 0.020, 86, 80, 78, "head"); EJ("capb", 432, 368, -0.036, 94, 88, 82, "head", GREEN, sub=5); mark("fringe", [(344, 404), (346, 344), (378, 300), (436, 284), (494, 304), (526, 352), (496, 384), (446, 398), (412, 428), (390, 472), (364, 446)], ["head", "capb"], "head", GREEN, 0.016, step=10.0, cut=3)
    sheet("crest", [(374, 132), (430, 125), (490, 160), (530, 225), (543, 300), (524, 350), (440, 300), (408, 272), (426, 220), (412, 165)], 0.010, 0.036, BLUE, "head"); SP("band", [(424, 274, 0.040), (352, 306, 0.070), (324, 384, 0.076), (350, 448, 0.082), (388, 470, 0.084)], [16, 25, 20, 15, 4], "head", BLUE, "skin"); mark("stripe", [(396, 357), (376, 398), (378, 440), (392, 470), (366, 446), (360, 400), (374, 370)], ["fringe"], "head", BLUELT, 0.005, step=8.0)
    sheet("ear", [(484, 384), (598, 250), (560, 374), (606, 382), (516, 424), (478, 436)], 0.060, 0.030, MAIN, "head"); SP("earL", [(350, 336, 0.010), (341, 262, 0.0)], [13, 1.2], "head", MAIN)
    # the blade of the near arm
    LIM("upL", [(430, 505, 0.020), (350, 532, 0.060), (262, 556, 0.100)], [22, 17, 17], "armL"); SP("foreL", [(236, 552, 0.112), (300, 598, 0.130), (380, 660, 0.136), (440, 696, 0.130)], [26, 36, 30, 12], "armL", MAIN, "skin"); [SP(f"finL{i}", [(410, 680 + 6 * i, 0.140), (456 - 14 * i, 690 + 9 * i, 0.144)], [11, 3], "armL", MAIN, "skin") for i in range(3)]
    sheet("bladeW", [(52, 340), (110, 425), (200, 515), (330, 612), (420, 676), (400, 704), (300, 660), (190, 590), (100, 480), (58, 400)], 0.120, 0.026, MAIN, "armL", "metal"); sheet("bladeR", [(32, 293), (56, 345), (78, 424), (134, 514), (240, 610), (382, 704), (300, 690), (212, 642), (132, 580), (184, 594), (100, 500), (46, 400), (27, 330)], 0.122, 0.036, RED, "armL", "metal"); mark("slash", [(198, 519), (290, 565), (331, 611), (258, 586)], ["foreL", "bladeW"], "armL", RED, 0.008)
    # the far arm held out behind
    LIM("upR", [(480, 500, 0.0), (560, 482, -0.010), (622, 466, -0.020)], [22, 15, 18], "armR"); LIM("foreR", [(622, 466, -0.020), (720, 500, -0.010), (830, 516, 0.0), (899, 513, 0.004)], [25, 29, 19, 2], "armR"); LIM("elb", [(640, 470, -0.020), (560, 444, -0.030), (508, 426, -0.036)], [24, 17, 6], "armR"); mark("sl2", [(578, 428), (640, 432), (698, 452), (640, 452)], ["foreR", "elb"], "armR", RED, 0.010, step=8.0); mark("sl3", [(700, 453), (764, 470), (728, 468)], ["foreR"], "armR", RED, 0.010, step=8.0)
    # legs that flare to the ground
    LIM("legL", [(410, 740, 0.020), (300, 824, 0.050), (206, 930, 0.080), (150, 1040, 0.096)], [38, 40, 50, 68], "legL"); EL("footL", 142, 1064, 0.110, 74, 34, 74, "legL"); LIM("legR1", [(550, 735, 0.0), (630, 768, 0.010), (692, 800, 0.016)], [36, 33, 34], "legR"); LIM("legR2", [(692, 806, 0.016), (692, 900, 0.016), (682, 1000, 0.020)], [32, 40, 66], "legR"); EL("footR", 676, 1024, 0.030, 80, 34, 74, "legR")
    [mark(f"toe{i}", ribbon(L, 3.4), [p, q_], bn, SHADE, 0.006) for i, (L, p, q_, bn) in enumerate((([(134, 950), (96, 1010), (72, 1062)], "legL", "footL", "legL"), ([(190, 982), (166, 1040), (146, 1092)], "legL", "footL", "legL"), ([(686, 990), (692, 1030), (700, 1056)], "legR2", "footR", "legR"), ([(734, 972), (744, 1010), (752, 1034)], "legR2", "footR", "legR")))]
    EYE = [(-1.0, -0.2), (-0.5, 0.4), (0.4, 0.95), (1.0, 0.9), (0.95, 0.0), (0.5, -0.8), (-0.4, -0.9)]; face([(438, 418, 0.0, N * 0.99 + E * 0.05), (366, 420, -0.02, N * 0.40 - E * 0.90)], (0.030, 0.029), EYE, iris("#FAFAFA", RED, INK, -0.20, -0.05, (0.44, 0.70), (0.15, 0.42)), MAIN)


if __name__ == "__main__":
    gallademega(*args())
