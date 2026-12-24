# Mega Houndoom sculpted again from nothing, from its two pictures: a hound of ash and coal in a harness of bone, spikes at
# its shoulders, tusks curling at its flanks, tall crooked horns and a barbed tail.
# Traced in its 3D picture's own pixels, 1120 to the side, each part with a depth toward the viewer.
#   blender --background --factory-startup --python sculpts/houndoommega.py -- <the export's Houndoom-Mega.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, slab, ring_band, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
MAIN, DARK, BONE, BONEDK, ORANGE, ORANGELT, REDC, RED, INK = "#514A44", "#2E2A28", "#F3EFEA", "#C9BFB8", "#F0822A", "#F8A840", "#EC3450", "#D8303C", "#17131A"
B = L_.Short(280, 549, 0.00180, 0.86); Q = B.q / 2; at = lambda x, y, d=0.0: B.at(x / 2, y / 2, d); E = unit(*B.E); DX = np.array(B.E) * Q; N = B.N; UP = np.array([0, 0, 1.0]); KX = float(np.linalg.norm(DX))


def houndoommega(src, out_):
    k = Kit(src, coat="fur"); b = k.bird = g.Bird(k); SH = {}; X = lambda P: B.back(P)[0] * 2.0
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
    # a deep chest before, the haunches behind
    EL("chest", 640, 612, 0.040, 122, 150, 122); LIM("trunk", [(636, 640, -0.040), (600, 640, -0.180), (570, 654, -0.300)], [118, 98, 92]); LIM("neck", [(642, 400, 0.080), (644, 520, 0.070)], [62, 76], "head"); EL("head", 643, 350, 0.090, 66, 66, 70, "head"); EL("muz", 648, 388, 0.160, 44, 33, 50, "head", ORANGE)
    hd = ["head", "muz", "neck"]; mark("blaze", [(643, 294), (656, 330), (660, 362), (628, 362), (630, 330)], hd, "head", ORANGELT, 0.008, step=8.0); mark("cheek", [(586, 380), (606, 372), (628, 356), (660, 356), (684, 372), (704, 356), (702, 408), (650, 424), (600, 412)], hd, "head", ORANGE, 0.007, step=8.0, cut=3); mark("nose", oval(648, 382, 13, 11), hd + ["cheek"], "head", INK, 0.012, step=6.0); [SP(f"fang{i}", [(x, 414, 0.226), (x + 2, 436, 0.224)], [7, 1], "head", BONE) for i, x in enumerate((628, 666))]
    for s, L in ((-1, [(596, 312, 0.060), (522, 236, 0.050), (552, 160, 0.040), (576, 112, 0.034), (568, 26, 0.030)]), (1, [(692, 312, 0.060), (766, 232, 0.040), (736, 160, 0.030), (712, 112, 0.026), (697, 20, 0.022)])): SP(f"horn{s}", L, [24, 28, 24, 20, 1.2], "earL" if s < 0 else "earR", BONE)
    # the harness of bone
    ch = ["chest", "trunk", "neck"]; mark("harness", [(566, 480), (600, 510), (642, 556), (690, 512), (722, 486), (742, 530), (712, 600), (692, 672), (580, 672), (566, 600), (528, 540)], ch, "body", BONE, 0.024, cut=3); SP("collar", [(560, 470, 0.050), (590, 514, 0.140), (644, 552, 0.176), (698, 512, 0.140), (726, 470, 0.050)], [18, 21, 21, 21, 18], "body", BONE); mark("belly", [(560, 654), (600, 684), (690, 684), (722, 654), (704, 736), (668, 766), (580, 770)], ch, "body", ORANGE, 0.012); [SP(f"tooth{i}", [(x, y, 0.180), (u_, v, 0.176)], [19, 1.2], "body", BONE) for i, (x, y, u_, v) in enumerate(((590, 672, 572, 736), (634, 668, 634, 749), (676, 672, 692, 742)))]
    for i, (L, R) in enumerate((([(570, 524, 0.120), (470, 484, 0.110), (364, 430, 0.100)], [38, 30, 1.2]), ([(544, 510, 0.0), (492, 410, -0.010), (490, 314, -0.014)], [34, 29, 1.2]), ([(706, 530, 0.120), (800, 510, 0.110), (874, 465, 0.100)], [38, 30, 1.2]), ([(728, 510, 0.0), (762, 420, -0.010), (751, 335, -0.014)], [34, 28, 1.2]), ([(510, 580, -0.040), (476, 650, 0.010), (506, 690, 0.060), (528, 630, 0.084), (507, 528, 0.090)], [30, 38, 36, 25, 1.2]), ([(750, 600, -0.040), (786, 676, 0.0), (850, 688, 0.030), (890, 620, 0.040), (888, 534, 0.040)], [30, 36, 28, 20, 1.2]))): SP(f"spike{i}", L, R, "body", BONE)
    # four legs in their cuffs
    for bn, L, R, fx, fy, fd, cf in (("legL", [(524, 640, 0.060), (506, 760, 0.070), (496, 890, 0.074), (490, 1040, 0.080)], [60, 46, 33, 28], 487, 1066, 0.110, ((497, 908, 0.074), (492, 1000, 0.078))), ("legR", [(716, 650, 0.040), (722, 770, 0.040), (734, 900, 0.044), (748, 1040, 0.050)], [58, 45, 33, 28], 758, 1066, 0.080, ((735, 906, 0.044), (744, 998, 0.048))), ("hindL", [(476, 690, -0.300), (436, 830, -0.300), (380, 940, -0.330), (362, 1052, -0.310)], [80, 50, 27, 25], 362, 1072, -0.280, ()), ("hindR", [(640, 700, -0.320), (628, 850, -0.320), (608, 950, -0.350), (620, 1052, -0.330)], [80, 46, 26, 25], 622, 1072, -0.300, ())):
        LIM(bn + "l", L, R, bn); EL(bn + "p", fx, fy, fd, 40, 24, 48, bn); [SP(f"{bn}c{i}", [(fx - 24 + 24 * i, fy + 2, fd + 0.070), (fx - 27 + 27 * i, fy + 26, fd + 0.094)], [13, 2], bn, REDC) for i in range(3)]; [band(f"{bn}b{i}", x, y, d, UP, 43, 22, bn, BONE, "shell", 8) for i, (x, y, d) in enumerate(cf)]
    # the barbed tail
    SP("tailr", [(520, 676, -0.360), (470, 680, -0.390)], [28, 16], "tail", BONE); SP("tail", [(480, 680, -0.390), (380, 676, -0.400), (290, 636, -0.400), (236, 560, -0.400), (232, 480, -0.390), (288, 398, -0.380)], [12, 11, 10, 10, 9, 9], "tail", MAIN, "fur"); sheet("barb", [(228, 386), (364, 308), (300, 380), (304, 388), (374, 320), (310, 458), (286, 402)], -0.380, 0.034, MAIN, "tail", "fur")
    shade(["trunk", "chest", "hind"], DARK, 0.5, 0.05, -0.30); EYE = [(0.8, -0.1), (0.1, -0.75), (-0.8, -0.8), (-1.0, -0.5), (0.2, 0.45), (1.0, 0.95)]; look = iris("#F6F2F2", RED, INK, 0.05, -0.1, (0.38, 0.75), (0.13, 0.4))
    face([(682, 352, 0.140, N * 0.92 + E * 0.36), (606, 352, 0.140, N * 0.92 - E * 0.36)], (0.021, 0.021), EYE, look, "#6A625A")


if __name__ == "__main__":
    houndoommega(*args())
