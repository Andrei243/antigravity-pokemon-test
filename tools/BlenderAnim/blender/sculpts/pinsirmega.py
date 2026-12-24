# Mega Pinsir sculpted again from nothing, from its two pictures: a round brown beetle on the wing, two thorned pincers of
# bone over a mouth of teeth, black wing cases striped with orange and wide yellow wings.
# Traced in its 3D picture's own pixels, 1120 to the side, each part with a depth toward the viewer.
#   blender --background --factory-startup --python sculpts/pinsirmega.py -- <the export's Pinsir-Mega.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, slab, ring_band, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
MAIN, LINE, BONE, BLACK, ORANGE, WING, YEL, INK = "#BC8E7A", "#84604F", "#ECEBE6", "#1B1B1D", "#EF7F22", "#E2D68C", "#F8EC3C", "#17131A"
B = L_.Short(280, 500, 0.00205, 0.70); Q = B.q / 2; at = lambda x, y, d=0.0: B.at(x / 2, y / 2, d); E = unit(*B.E); DX = np.array(B.E) * Q; N = B.N; UP = np.array([0, 0, 1.0]); KX = float(np.linalg.norm(DX))


def pinsirmega(src, out_):
    k = Kit(src, coat="shell"); b = k.bird = g.Bird(k); SH = {}; X = lambda P: B.back(P)[0] * 2.0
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
    EL("body", 520, 665, 0.010, 150, 186, 146); EL("shR", 676, 652, 0.030, 42, 56, 48, "armR"); EL("shL", 372, 686, 0.0, 38, 54, 46, "armL"); on = ["body"]
    [mark(f"seg{i}", ribbon(L, 2.8), on, "body", LINE, 0.004) for i, L in enumerate(([(400, 748), (470, 762), (560, 752), (660, 716)], [(420, 790), (500, 802), (590, 790), (646, 768)], [(456, 824), (520, 830), (590, 818)], [(552, 702), (600, 692), (640, 676)], [(552, 634), (596, 622), (636, 606)], [(374, 604), (400, 640), (432, 664)], [(420, 520), (440, 566), (462, 606)], [(500, 606), (530, 556), (584, 508)], [(562, 602), (610, 590), (648, 566)]))]
    mark("maw", [(436, 642), (468, 630), (490, 646), (520, 625), (548, 648), (551, 742), (520, 737), (496, 728), (464, 754), (440, 706)], on, "body", BLACK, 0.007); [mark(f"tL{i}", [(434 + 2 * i, y), (478 + 2 * i, y + 5), (480 + 2 * i, y + 17), (437 + 3 * i, y + 17)], on, "body", BONE, 0.016, step=8.0) for i, y in enumerate((642, 666, 690, 713, 734))]; [mark(f"tR{i}", [(546 + i, y), (506, y + 5), (506, y + 17), (549 + i * 0.6, y + 17)], on, "body", BONE, 0.016, step=8.0) for i, y in enumerate((632, 656, 680, 703, 724))]
    # the pincers of bone, thorn by thorn
    for s, L, R, th in ((-1, [(392, 566, 0.020), (340, 480, 0.020), (328, 380, 0.014), (346, 280, 0.010), (366, 196, 0.006)], [44, 45, 38, 25, 1.2], ((330, 300, 284, 240), (358, 312, 392, 266), (320, 370, 255, 330), (368, 470, 418, 350), (324, 480, 258, 434))), (1, [(616, 536, 0.030), (640, 430, 0.024), (628, 320, 0.016), (598, 240, 0.010), (544, 159, 0.006)], [50, 46, 36, 27, 1.2], ((600, 260, 636, 191), (590, 262, 536, 234), (640, 330, 690, 279), (612, 420, 530, 322), (656, 450, 716, 389)))):
        SP(f"pin{s}", L, R, "head", BONE); [SP(f"thorn{s}{i}", [(x, y, 0.026), ((x + u_) / 2, (y + v) / 2, 0.030), (u_, v, 0.030)], [19, 12, 1], "head", BONE) for i, (x, y, u_, v) in enumerate(th)]
    # wing cases and wings
    sheet("rimR", [(636, 500), (696, 446), (780, 446), (856, 470), (924, 540), (800, 610), (640, 600)], -0.074, 0.018, MAIN, "wingR", "shell"); sheet("caseR", [(640, 510), (700, 460), (780, 460), (850, 484), (908, 542), (800, 600), (640, 590)], -0.066, 0.018, BLACK, "wingR", "shell"); sheet("rimL", [(206, 622), (236, 536), (300, 490), (424, 452), (470, 492), (400, 600), (370, 626)], -0.084, 0.018, MAIN, "wingL", "shell"); sheet("caseL", [(218, 622), (248, 542), (306, 502), (420, 466), (456, 498), (390, 600), (370, 620)], -0.076, 0.018, BLACK, "wingL", "shell")
    [sheet(f"strp{i}", O, z, 0.018, ORANGE, bn, "shell") for i, (O, z, bn) in enumerate((([(704, 462), (740, 490), (770, 580), (732, 592), (724, 530)], -0.058, "wingR"), ([(800, 466), (840, 500), (858, 556), (826, 566), (818, 516)], -0.058, "wingR"), ([(258, 538), (290, 566), (302, 622), (272, 622), (272, 580)], -0.068, "wingL")))]; [SP(f"hook{i}", [(x, y, z), ((x + u_) / 2 + 4, (y + v) / 2, z), (u_, v, z)], [22, 14, 1.2], bn, ORANGE) for i, (x, y, u_, v, z, bn) in enumerate(((714, 456, 672, 328, -0.070, "wingR"), (818, 470, 764, 304, -0.070, "wingR"), (272, 512, 226, 360, -0.080, "wingL")))]
    sheet("wR", [(660, 612), (1095, 500), (960, 660), (886, 756), (780, 745), (670, 700)], -0.048, 0.008, WING, "wingR"); sheet("wL", [(26, 613), (380, 634), (420, 756), (290, 805), (180, 746), (90, 676)], -0.058, 0.008, WING, "wingL"); SP("eR", [(660, 612, -0.046), (900, 548, -0.046), (1096, 499, -0.046)], [11, 9, 5], "wingR", ORANGE); SP("eL", [(390, 634, -0.056), (200, 622, -0.056), (24, 612, -0.056)], [10, 9, 5], "wingL", ORANGE)
    [SP(f"vn{i}", [(x, y, z) for x, y in L], [8] * (len(L) - 1) + [4], bn, ORANGE, "skin", 8) for i, (L, z, bn) in enumerate((([(820, 574), (850, 604), (900, 604)], -0.044, "wingR"), ([(690, 676), (760, 674), (800, 680)], -0.044, "wingR"), ([(262, 668), (300, 716), (350, 718)], -0.054, "wingL"), ([(306, 716), (292, 764)], -0.054, "wingL")))]
    # arms and claws
    LIM("aR1", [(700, 640, 0.050), (780, 612, 0.080)], [15, 13], "armR"); SP("aR2", [(782, 616, 0.084), (822, 664, 0.110), (850, 712, 0.130)], [18, 40, 46], "armR", MAIN, "shell"); EJ("aRf", 912, 636, 0.110, 17, 36, 14, "armR", MAIN, "shell", -14); LIM("aL1", [(350, 666, 0.010), (300, 646, 0.020)], [15, 13], "armL"); SP("aL2", [(304, 646, 0.020), (214, 694, 0.050), (150, 748, 0.070)], [16, 30, 26], "armL", MAIN, "shell"); EJ("aLb", 116, 764, 0.080, 42, 34, 34, "armL", MAIN, "shell"); EJ("aLf", 186, 660, 0.050, 38, 15, 14, "armL", MAIN, "shell", -36)
    [SP(f"cl{i}", [(x, y, d), ((x + u_) / 2, (y + v) / 2, d + 0.006), (u_, v, d + 0.004)], [16, 13, 2], bn, BONE) for i, (x, y, u_, v, d, bn) in enumerate(((814, 730, 846, 764, 0.170, "armR"), (882, 694, 906, 740, 0.160, "armR"), (842, 698, 842, 662, 0.186, "armR"), (92, 742, 54, 744, 0.100, "armL"), (78, 768, 72, 814, 0.100, "armL"), (142, 754, 124, 806, 0.110, "armL")))]
    # legs
    EL("lL", 412, 848, 0.050, 66, 86, 76, "legL", MAIN, 28); EL("lR", 654, 818, 0.060, 56, 90, 68, "legR", MAIN, 4); [SP(f"tc{i}", [(x, y, d), ((x + u_) / 2, (y + v) / 2, d + 0.010), (u_, v, d + 0.006)], [r, r * 0.8, 1.6], bn, BONE) for i, (x, y, u_, v, d, r, bn) in enumerate(((346, 836, 300, 888, 0.080, 15, "legL"), (390, 846, 342, 896, 0.124, 17, "legL"), (384, 916, 345, 963, 0.090, 17, "legL"), (616, 802, 602, 868, 0.110, 15, "legR"), (672, 812, 680, 884, 0.120, 16, "legR"), (634, 896, 621, 941, 0.080, 15, "legR")))]
    EYE = [(-1.0, -0.8), (-0.1, 0.05), (0.85, 1.0), (1.0, -0.45), (0.0, -0.70)]; face([(530, 594, 0.140, N * 0.98 + E * 0.12), (430, 602, 0.120, N * 0.94 - E * 0.30)], (0.034, 0.030), EYE, iris(YEL, YEL, INK, 0, 0, (0.5, 0.5), (0.10, 0.22)), MAIN)


if __name__ == "__main__":
    pinsirmega(*args())
