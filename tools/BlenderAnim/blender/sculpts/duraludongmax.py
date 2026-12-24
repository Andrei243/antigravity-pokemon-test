# Gigantamax Duraludon sculpted again from nothing, from its two pictures: a skyscraper of a dragon, windows down its dark
# tower, a pyramid of glass in its lap and two hands that open like black stars.
# Traced in its 3D picture's own pixels, 1120 to the side, each part with a depth toward the viewer.
#   blender --background --factory-startup --python sculpts/duraludongmax.py -- <the export's Duraludon-Gmax.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, slab, ring_band, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
MAIN, TOWER, TOWERLT, SHADE, GLASS, GLASSDK, GLASSLT, FRAME, WIN, BLACK, BLACKLT, RED, YEL, INK = "#ECEAF2", "#54474A", "#8C8084", "#A79AA6", "#2F8FC8", "#3C4AA8", "#38D4EE", "#9ADCEC", "#4FB4DC", "#1E2126", "#3A4048", "#E0203C", "#F6D23C", "#17131A"
B = L_.Short(280, 549, 0.00180, 0.76); Q = B.q / 2; at = lambda x, y, d=0.0: B.at(x / 2, y / 2, d); E = unit(*B.E); DX = np.array(B.E) * Q; N = B.N; UP = np.array([0, 0, 1.0]); KX = float(np.linalg.norm(DX))


def duraludongmax(src, out_):
    k = Kit(src, coat="shell"); b = k.bird = g.Bird(k); SH = {}; X = lambda P: B.back(P)[0] * 2.0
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
    def face(places, half, out, look, lid, lids=None, **kw): b.build(voxel=0.0070, smooth=4, band=0.003, wband=0.034); L_.eyes(b, k, B, [(at(x, y, d), n) for x, y, d, n in places], half, out, look, lid, **{**dict(rimwide=1.18, cut=(0.12, 0.35), shut=1.0, lw=0.26), **kw}); k.export(out_)
    def iris(white, col, pupil=INK, cx=0.0, cy=0.0, r=(0.46, 0.66), p=(0.18, 0.44)):
        def look(u_, v): c = np.tile(srgb(white), (len(u_), 1)); c[np.hypot((u_ - cx) / r[0], (v - cy) / r[1]) < 1] = srgb(col); c[np.hypot((u_ - cx) / p[0], (v - cy) / p[1]) < 1] = srgb(pupil); return c
        return look
    # the tower
    H_("towlo", [(502, 545, 0.0), (650, 552, 0.115), (836, 540, 0.0), (690, 500, -0.170), (574, 300, 0.0), (676, 306, 0.080), (782, 300, 0.0), (680, 280, -0.110)], "body", TOWERLT, 2); H_("towup", [(572, 306, 0.001), (676, 312, 0.082), (783, 306, 0.001), (680, 290, -0.112), (616, 128, 0.0), (678, 138, 0.046), (736, 132, 0.0), (680, 112, -0.060)], "body", TOWER, 2)
    EL("top", 682, 132, 0.0, 44, 34, 44, "head", TOWER); H_("spA", [(646, 128, 0.0), (684, 124, 0.024), (680, 60, 0.0), (670, 34, 0.0), (656, 66, 0.0), (670, 120, -0.030)], "head", TOWER, 2); H_("spB", [(712, 140, 0.010), (738, 140, 0.0), (724, 74, 0.0), (722, 136, -0.026)], "head", TOWER, 2); H_("spC", [(618, 132, 0.0), (650, 132, 0.020), (648, 98, 0.0), (634, 112, 0.0), (636, 130, -0.030)], "head", TOWER, 2)
    for i, (y, x1, y1) in enumerate(((158, 734, 180), (200, 744, 224), (242, 754, 268), (294, 767, 326), (358, 780, 396), (430, 800, 474))): h = 11 + i * 1.6; mark(f"win{i}", [(682, y), (x1, y1 - 2), (x1, y1 + h), (682, y + h)], ["towlo", "towup"], "body", WIN, 0.006, step=10.0); [mark(f"wb{i}{j}", ribbon([(682 + (x1 - 682) * t, y + (y1 - y) * t - 2), (682 + (x1 - 682) * t, y + (y1 - y) * t + h + 2)], 1.8), [f"win{i}"], "body", TOWER, 0.004) for j, t in enumerate((0.25, 0.5, 0.75))]
    # the white skirt and the pyramid of glass
    H_("skirt", [(500, 546, 0.004), (650, 554, 0.120), (838, 538, 0.004), (690, 500, -0.180), (470, 760, 0.030), (560, 985, 0.150), (800, 990, 0.170), (948, 985, 0.040), (906, 780, 0.0), (820, 985, -0.220), (480, 985, -0.160)], "body", MAIN, 3)
    H_("glass", [(772, 508, 0.120), (596, 892, 0.250), (846, 896, 0.262), (912, 880, 0.130), (760, 890, 0.0)], "body", GLASS, 1); H_("glasst", [(772, 504, 0.123), (694, 676, 0.186), (806, 680, 0.192), (838, 672, 0.130), (766, 680, 0.080)], "body", GLASSDK, 1); H_("glassb", [(572, 896, 0.230), (846, 900, 0.266), (914, 884, 0.132), (572, 986, 0.230), (796, 986, 0.262), (896, 940, 0.140), (740, 980, 0.0)], "body", GLASSLT, 1)
    gl = ["glass", "glasst", "glassb"]; [mark(f"fr{i}", ribbon(L, w), gl, "body", FRAME, 0.006) for i, (L, w) in enumerate((([(772, 512), (684, 702), (598, 892)], 4), ([(772, 512), (812, 702), (846, 896)], 4), ([(772, 512), (846, 702), (910, 880)], 4), ([(700, 666), (752, 780), (800, 892)], 3), ([(650, 776), (700, 892), (704, 896)], 3), ([(742, 576), (800, 720), (842, 880)], 3), ([(790, 604), (740, 740), (680, 892)], 3), ([(824, 762), (790, 850), (772, 894)], 3), ([(694, 682), (760, 690), (828, 698)], 3), ([(646, 786), (740, 790), (834, 796)], 3), ([(598, 893), (720, 897), (846, 898)], 5), ([(640, 900), (616, 984), (612, 986)], 4), ([(756, 902), (712, 984), (710, 986)], 4)))]
    # the near hand: a white bell that opens into a black star of five
    star = [(255, 360), (398, 490), (404, 552), (388, 680), (203, 745), (196, 665), (112, 598), (60, 533), (238, 482)]; H_("bell", [(x, y, 0.150) for x, y in star] + [(420, 470, 0.110), (440, 720, 0.110), (330, 760, 0.120), (536, 626, 0.080), (546, 660, 0.080), (500, 706, 0.070), (480, 590, 0.030), (360, 620, 0.020)], "armL", MAIN, 4)
    c0 = (280, 566); [mark(f"petal{i}", [c0, a_, b_], ["bell"], "armL", (BLACK, BLACKLT)[i % 2], 0.008, m="metal") for i, (a_, b_) in enumerate(zip(star, star[1:] + star[:1]))]; [SP(f"cuffL{i}", [(504 + 18 * i, 600 + 14 * i, 0.100), (510 + 14 * i, 650 + 6 * i, 0.112), (470 + 18 * i, 704 - 4 * i, 0.094)], [5, 6, 5], "armL", SHADE, "metal", 8) for i in range(2)]
    # the far hand
    H_("bellR", [(876, 680, -0.060), (930, 625, -0.060), (964, 602, -0.060), (1026, 602, -0.050), (1056, 666, -0.050), (1038, 696, -0.050), (1000, 736, -0.060), (900, 740, -0.060), (950, 670, 0.0), (960, 680, -0.130)], "armR", MAIN, 4); mark("starR", [(1026, 604), (1008, 640), (1054, 666), (1036, 692), (974, 680)], ["bellR"], "armR", BLACK, 0.006, m="metal", step=8.0)
    # legs, toes, the wing of a hip behind
    SP("legL", [(446, 770, 0.120), (436, 890, 0.150), (446, 1010, 0.160)], [92, 116, 112], "legL", MAIN, "shell", 14); mark("shadL", [(370, 790), (430, 720), (520, 710), (540, 770), (470, 840), (390, 850)], ["legL"], "legL", SHADE, 0.006); SP("legR", [(880, 860, 0.040), (900, 950, 0.050)], [62, 68], "legR", MAIN, "shell", 14); H_("hipL", [(304, 766, 0.060), (340, 770, 0.100), (254, 910, 0.060), (270, 934, 0.060), (360, 938, 0.100), (340, 900, 0.0)], "legL", SHADE, 3)
    [SP(f"toe{i}", [(x, y, d), ((x + u_) / 2, (y + v) / 2, d + 0.010), (u_, v, d + 0.020)], [14, 13, 7], bn, MAIN, "shell", 6) for i, (x, y, u_, v, d, bn) in enumerate(((390, 1040, 256, 1074, 0.200, "legL"), (420, 1060, 304, 1092, 0.230, "legL"), (880, 1000, 790, 1012, 0.110, "legR"), (920, 996, 988, 996, 0.090, "legR")))]
    # the red cloud
    for i, (x, y, r, d) in enumerate(((516, 268, 27, 0.060), (548, 256, 21, 0.075), (580, 246, 16, 0.085), (612, 246, 12, 0.090), (640, 246, 7, 0.092), (746, 270, 28, 0.080), (782, 276, 20, 0.066), (808, 288, 16, 0.050), (826, 304, 12, 0.036), (830, 320, 7, 0.030))): EJ(f"cl{i}", x, y, d, r, r, r, "head", RED, "glow", sub=3)
    EYE = [(-1, -0.6), (-0.4, 0.9), (0.6, 0.9), (1, -0.4), (0.3, -1)]; face([(681, 124, 0.0, N), (644, 128, 0.0, N * 0.8 - E * 0.6)], (0.0085, 0.0100), EYE, iris(YEL, YEL, INK, 0, 0, (0.5, 0.5), (0.2, 0.5)), TOWER, lw=0.4)


if __name__ == "__main__":
    duraludongmax(*args())
