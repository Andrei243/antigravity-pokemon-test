# Mega Tyranitar sculpted again from nothing, from its two pictures: a roaring tower of green armour, a second face of
# black and red in its breast, long blades trailing from its back and a tail split into spikes.
# Traced in its 3D picture's own pixels, 1120 to the side, each part with a depth toward the viewer.
#   blender --background --factory-startup --python sculpts/tyranitarmega.py -- <the export's Tyranitar-Mega.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, slab, ring_band, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
MAIN, DARK, LIGHT, BLACK, RED, REDDK, MOUTH, TONGUE, WHITE, INK = "#B6D67E", "#86AC54", "#CFE89C", "#18181A", "#D8082E", "#8E0A20", "#7A2A2C", "#E0786E", "#F6F6F2", "#17131A"
B = L_.Short(282, 549, 0.0019, 0.78); Q = B.q / 2; at = lambda x, y, d=0.0: B.at(x / 2, y / 2, d); E = unit(*B.E); DX = np.array(B.E) * Q; N = B.N; UP = np.array([0, 0, 1.0]); KX = float(np.linalg.norm(DX))


def tyranitarmega(src, out_):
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
    def face(places, half, out, look, lid, lids=None, **kw): b.build(voxel=0.0070, smooth=4, band=0.003, wband=0.034); L_.eyes(b, k, B, [(at(x, y, d), n) for x, y, d, n in places], half, out, look, lid, **{**dict(rimwide=1.18, cut=(0.12, 0.35), shut=1.0, lw=0.26), **kw}); k.export(out_)
    def iris(white, col, pupil=INK, cx=0.0, cy=0.0, r=(0.46, 0.66), p=(0.18, 0.44)):
        def look(u_, v): c = np.tile(srgb(white), (len(u_), 1)); c[np.hypot((u_ - cx) / r[0], (v - cy) / r[1]) < 1] = srgb(col); c[np.hypot((u_ - cx) / p[0], (v - cy) / p[1]) < 1] = srgb(pupil); return c
        return look
    # belly, breast, neck
    EL("belly", 345, 800, 0.0, 212, 200, 186); EL("chest", 330, 590, 0.010, 188, 168, 158); LIM("neck", [(336, 500, 0.0), (384, 410, 0.0), (408, 330, 0.004)], [118, 80, 62], "head")
    # the head thrown back in a roar
    EL("head", 382, 292, 0.016, 84, 54, 66, "head", a=-6); LIM("snout", [(360, 288, 0.020), (318, 298, 0.024), (280, 306, 0.026)], [46, 34, 20], "head"); LIM("jaw", [(400, 372, 0.012), (344, 394, 0.022), (300, 396, 0.026)], [34, 23, 13], "head"); hd = ["head", "snout", "jaw", "neck"]; mark("maw", [(276, 322), (320, 318), (366, 318), (366, 340), (344, 366), (308, 378), (300, 352)], hd, "head", MOUTH, 0.010, step=8.0); mark("tongue", [(304, 372), (312, 356), (340, 344), (364, 340), (344, 366), (320, 376)], ["maw"], "head", TONGUE, 0.006, step=8.0)
    [mark(f"th{i}", O, ["maw"], "head", WHITE, 0.012, step=6.0) for i, O in enumerate(([(270, 318), (280, 320), (272, 338)], [(290, 318), (302, 318), (296, 336)], [(284, 388), (294, 384), (288, 366)], [(308, 382), (320, 378), (312, 360)]))]
    LIM("horn", [(356, 268, 0.016), (376, 190, 0.012), (396, 111, 0.008)], [38, 24, 1.5], "head"); LIM("crest", [(382, 262, 0.030), (446, 254, 0.020), (520, 257, 0.010)], [24, 17, 1.2], "head"); [LIM(f"nsp{i}", [(x, y, 0.0), ((x + u_) / 2, (y + v) / 2, -0.010), (u_, v, -0.016)], [r, r * 0.62, 1.2], "head") for i, (x, y, u_, v, r) in enumerate(((430, 312, 518, 325, 30), (438, 396, 543, 408, 32)))]
    # the blades down its back
    for i, (L, R) in enumerate((([(430, 480, 0.020), (560, 440, 0.030), (690, 420, 0.020), (760, 404, 0.010), (820, 368, 0.0), (898, 344, -0.006)], [70, 62, 48, 40, 20, 1.2]), ([(500, 580, -0.030), (620, 575, -0.030), (720, 608, -0.036), (790, 626, -0.040), (880, 566, -0.050), (1004, 538, -0.056)], [50, 46, 46, 42, 26, 1.2]), ([(480, 700, -0.030), (590, 740, -0.040), (700, 766, -0.046), (790, 790, -0.050), (866, 830, -0.054)], [52, 46, 34, 20, 1.2]), ([(260, 500, -0.080), (200, 462, -0.090), (156, 436, -0.090), (118, 398, -0.090), (96, 376, -0.090)], [52, 42, 32, 14, 1.2]), ([(210, 640, -0.100), (130, 606, -0.110), (22, 590, -0.110)], [40, 24, 1.2]), ([(210, 740, -0.090), (120, 772, -0.100), (40, 828, -0.100)], [44, 30, 1.2]))): LIM(f"bl{i}", L, R)
    # arms
    LIM("armR", [(450, 610, 0.110), (530, 636, 0.150), (590, 660, 0.170), (630, 676, 0.176)], [70, 60, 46, 28], "armR"); LIM("armL", [(220, 634, 0.010), (160, 636, 0.030), (118, 650, 0.040)], [52, 40, 24], "armL"); [SP(f"c{i}", [(x, y, d), (u_, v, d + 0.008)], [13, 1], bn, WHITE) for i, (x, y, u_, v, d, bn) in enumerate(((618, 660, 662, 655, 0.186, "armR"), (634, 676, 676, 702, 0.190, "armR"), (618, 694, 622, 734, 0.186, "armR"), (118, 638, 95, 632, 0.050, "armL"), (112, 652, 88, 654, 0.054, "armL"), (118, 664, 100, 686, 0.050, "armL")))]
    # legs
    EL("thighR", 530, 895, 0.080, 112, 124, 104, "legR"); LIM("shinR", [(556, 940, 0.100), (586, 1010, 0.110), (602, 1050, 0.114)], [82, 60, 54], "legR"); EL("footR", 604, 1056, 0.130, 74, 34, 74, "legR"); EL("thighL", 206, 880, 0.010, 84, 96, 90, "legL"); LIM("shinL", [(190, 930, 0.020), (186, 1010, 0.030)], [66, 60], "legL"); EL("footL", 182, 1048, 0.040, 82, 30, 64, "legL"); LIM("kneeL", [(156, 960, 0.030), (104, 930, 0.030), (60, 896, 0.030)], [40, 26, 1.2], "legL")
    [SP(f"toe{i}", [(x, y, d), (u_, v, d + 0.030)], [22, 1.2], bn, WHITE) for i, (x, y, u_, v, d, bn) in enumerate(((556, 1060, 520, 1096, 0.170, "legR"), (602, 1066, 602, 1100, 0.190, "legR"), (650, 1060, 690, 1096, 0.170, "legR"), (108, 1040, 40, 1068, 0.060, "legL"), (128, 1058, 76, 1080, 0.080, "legL")))]
    # the tail
    LIM("tail", [(520, 930, -0.050), (650, 945, -0.080), (790, 965, -0.100), (930, 968, -0.110), (1096, 960, -0.112)], [130, 96, 62, 34, 1.5], "tail"); [LIM(f"ts{i}", [(x, y, d), ((x + u_) / 2, (y + v) / 2 + 6, d), (u_, v, d)], [r, r * 0.66, 1.3], "tail") for i, (x, y, u_, v, r, d) in enumerate(((750, 930, 968, 754, 34, -0.090), (830, 940, 946, 900, 26, -0.130), (790, 1000, 1022, 1057, 34, -0.080)))]
    # the second face
    on = ["chest", "belly", "neck"]; [mark(f"bk{i}", O, on + ["bl0"], "body", BLACK, 0.014, step=9.0) for i, O in enumerate(([(315, 626), (324, 574), (368, 536), (420, 532), (410, 590), (370, 624)], [(228, 592), (232, 542), (244, 532), (253, 580), (250, 624), (236, 620)], [(330, 648), (378, 650), (375, 680), (358, 692), (340, 680)], [(222, 682), (228, 652), (242, 646), (240, 668)], [(318, 450), (332, 512), (297, 547), (286, 515)], [(367, 435), (392, 480), (370, 475)], [(393, 404), (428, 420), (425, 445), (405, 425)]))]; mark("e2R", oval(368, 583, 30, 17, -42), ["bk0"], "body", RED); mark("e2L", oval(240, 582, 8, 26, -8), ["bk1"], "body", RED)
    mark("tongueb", [(280, 662), (316, 712), (306, 772), (375, 752), (355, 830), (307, 900), (250, 840), (222, 760), (243, 768), (246, 710)], on, "body", RED, 0.014, step=9.0, rings=6); [mark(f"tl{i}", ribbon(L, 2.6), ["tongueb"], "body", REDDK, 0.005) for i, L in enumerate(([(247, 710), (280, 708), (316, 712)], [(234, 792), (290, 800), (360, 797)], [(266, 860), (308, 866), (330, 862)]))]
    [mark(f"tk{i}", O, [p], bn, BLACK, 0.012, step=9.0) for i, (O, p, bn) in enumerate((([(480, 828), (518, 810), (540, 846), (500, 874), (482, 862)], "thighR", "legR"), ([(562, 812), (584, 830), (596, 852), (576, 846)], "thighR", "legR"), ([(170, 834), (208, 798), (212, 816), (185, 852)], "thighL", "legL")))]
    shade(["belly", "chest", "neck", "tail", "bl"], DARK, 0.5); EYE = [(-1.0, -0.6), (-0.1, 0.35), (1.0, 0.95), (0.7, -0.35), (0.1, -0.85), (-0.6, -0.85)]; face([(338, 290, 0.0, N * 0.98 - E * 0.12), (330, 288, 0.0, -N * 0.96 - E * 0.2)], (0.026, 0.0165), EYE, iris("#F6F6F2", "#D02030", INK, -0.35, -0.2, (0.34, 0.7), (0.13, 0.4)), MAIN)


if __name__ == "__main__":
    tyranitarmega(*args())
