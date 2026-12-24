# Primal Kyogre sculpted again from nothing, from its two pictures: a deep blue leviathan banking in the air, rings of light
# on its broad fins, ribbons of light down its back and four long flukes trailing.
# Traced in its 3D picture's own pixels, 1120 to the side, each part with a depth toward the viewer.
#   blender --background --factory-startup --python sculpts/kyogreprimal.py -- <the export's Kyogre-Primal.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, slab, ring_band, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
MAIN, DEEP, YEL, CYAN, GREY, WHITE, PINK, ORANGE, INK = "#2450D0", "#1A3490", "#FBF4B4", "#38D2F6", "#C2D2E4", "#F4F8FA", "#EE4480", "#F08A34", "#17131A"
B = L_.Short(282, 500, 0.00205, 0.72); Q = B.q / 2; at = lambda x, y, d=0.0: B.at(x / 2, y / 2, d); E = unit(*B.E); DX = np.array(B.E) * Q; N = B.N; UP = np.array([0, 0, 1.0]); KX = float(np.linalg.norm(DX))


def kyogreprimal(src, out_):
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
    LIM("body", [(238, 664, 0.050), (286, 612, 0.050), (392, 572, 0.036), (530, 528, 0.0), (650, 466, -0.060), (726, 392, -0.100), (762, 344, -0.114)], [48, 88, 118, 112, 66, 30, 2], "body", MAIN, 34); EL("jaw", 318, 686, 0.050, 116, 40, 66, "head", GREY, a=-3); LIM("dorsal", [(470, 460, -0.030), (530, 408, -0.050), (578, 356, -0.064)], [44, 28, 2]); bd = ["body"]
    # light down the back and on the head
    [mark(f"ln{i}", ribbon(L, w), bd, "body", c_, 0.007, rings=2) for i, (L, w, c_) in enumerate((([(276, 572), (330, 520), (420, 478), (520, 456), (600, 450)], 6, YEL), ([(414, 586), (470, 548), (536, 506), (596, 462)], 6, YEL), ([(600, 450), (660, 432), (716, 400), (748, 362)], 5, GREY), ([(572, 628), (556, 586), (530, 554), (538, 528), (600, 494), (654, 470), (680, 492), (686, 512)], 6, CYAN), ([(214, 640), (236, 652), (252, 668), (262, 700)], 6, GREY)))]
    mark("ey1", oval(354, 632, 74, 32, -34), bd, "body", YEL, 0.007); mark("ey2", oval(446, 624, 28, 15, -38), bd, "body", YEL, 0.007); mark("ringh", oval(250, 608, 24, 44, 32), bd, "body", GREY, 0.007); mark("ringi", oval(250, 608, 17, 36, 32), ["ringh"], "body", MAIN, 0.004); [mark(f"gill{i}", O, bd, "body", WHITE, 0.007, step=8.0) for i, O in enumerate(([(648, 548), (654, 530), (640, 562)], [(602, 588), (614, 568), (612, 594), (602, 612)]))]
    # the two fins, light in their palms
    fr_ = lambda d0, sx, sy, x0, y0: (lambda x, y: d0 + (x - x0) * sx + (y - y0) * sy)
    def fin(bn, O, dep, claws, ring, grey, pinks, sq, edges):
        O = [tuple(p) for p in O]; mx = np.mean(np.array(O, float), 0); H_("fin" + bn, [(x, y, dep(x, y) + 0.004 * e) for x, y in O for e in (1, -1)] + [(mx[0], mx[1], dep(*mx) + 0.026), (mx[0], mx[1], dep(*mx) - 0.026)], bn, MAIN, 8, "skin"); s_ = ["fin" + bn]
        [H_(f"cl{bn}{i}", [(x, y, dep(x, y) + 0.014 * e) for x, y in C_ for e in (1, -1)], bn, WHITE, 2) for i, C_ in enumerate(claws)]; mark("gr" + bn, grey, s_, bn, GREY, 0.005); x, y, rx, ry, a = ring; mark("rg" + bn, oval(x, y, rx, ry, a), s_, bn, CYAN, 0.009); mark("rw" + bn, oval(x, y, rx * 0.86, ry * 0.84, a), s_, bn, GREY, 0.012); mark("ry" + bn, oval(x, y, rx * 0.66, ry * 0.68, a), s_, bn, YEL, 0.015); [mark(f"pk{bn}{i}", P_, s_, bn, PINK, 0.010, step=8.0) for i, P_ in enumerate(pinks)]; mark("sq" + bn, sq, s_, bn, DEEP, 0.013); [mark(f"ed{bn}{i}", ribbon(L, 5), s_, bn, CYAN, 0.010, rings=2) for i, L in enumerate(edges)]
    fin("finL", [(330, 500), (300, 528), (210, 512), (130, 476), (78, 414), (72, 398), (160, 340), (258, 284), (300, 290), (346, 340), (374, 400), (378, 464)], fr_(-0.060, -0.00018, -0.00010, 340, 480), ([(30, 380), (54, 354), (100, 362), (74, 400)], [(90, 310), (120, 296), (152, 326), (120, 352)], [(156, 274), (192, 262), (212, 300), (170, 322)], [(256, 250), (296, 250), (294, 288), (242, 284)]), (254, 415, 70, 52, 5), [(86, 384), (160, 344), (254, 292), (262, 352), (196, 392)], ([(134, 342), (150, 334), (184, 374), (170, 380)], [(190, 314), (202, 306), (230, 348), (218, 354)], [(162, 362), (212, 336), (218, 346), (170, 374)]), [(166, 338), (192, 318), (204, 338), (176, 358)], ([(84, 380), (140, 392), (190, 400)], [(262, 286), (266, 330), (268, 364)]))
    fin("finR", [(500, 662), (560, 636), (640, 636), (720, 664), (796, 704), (846, 750), (838, 786), (770, 850), (690, 902), (612, 916), (566, 850), (536, 770), (532, 706)], fr_(0.110, 0.00016, 0.00006, 520, 660), ([(860, 752), (917, 766), (904, 810), (834, 788)], [(810, 812), (858, 856), (824, 890), (768, 850)], [(748, 864), (780, 916), (740, 946), (696, 900)], [(612, 914), (676, 914), (672, 978), (624, 978)]), (656, 746, 72, 54, -8), [(640, 800), (726, 762), (840, 780), (766, 846), (690, 896), (620, 906)], ([(678, 818), (690, 812), (726, 878), (714, 884)], [(732, 784), (744, 780), (794, 826), (786, 836)], [(686, 840), (752, 800), (758, 812), (692, 852)]), [(704, 830), (742, 808), (776, 838), (736, 866)], ([(842, 776), (780, 764), (726, 756)], [(618, 904), (640, 860), (634, 806)]))
    # four flukes, each with its line of light
    for i, (P, R, C_) in enumerate((([(626, 418, -0.080), (590, 356, -0.090), (614, 276, -0.090), (676, 206, -0.080), (752, 158, -0.070)], [34, 26, 23, 21, 20], 0), ([(640, 420, -0.070), (660, 378, -0.070), (690, 312, -0.066), (744, 272, -0.056), (808, 232, -0.046)], [30, 24, 22, 20, 18], 0), ([(720, 440, -0.070), (780, 446, -0.060), (812, 392, -0.056), (866, 326, -0.050), (966, 294, -0.040)], [26, 26, 22, 20, 19], 0), ([(730, 450, -0.060), (830, 496, -0.040), (906, 460, -0.030), (970, 372, -0.020), (1070, 308, -0.010)], [24, 30, 25, 22, 20], 0))):
        SP(f"fl{i}", P, R, "tail", DEEP if i % 2 else MAIN, "skin"); u = [np.array(p) for p in P]; SP(f"fy{i}", [tuple(u[1] * 0.7 + u[2] * 0.3 + (0, 0, R[2] * Q * 0.62)), tuple(u[2] + (0, 0, R[2] * Q * 0.66))], [R[2] * 0.45, R[2] * 0.40], "tail", YEL, "glow"); SP(f"fg{i}", [tuple(u[2] * 0.6 + u[3] * 0.4 + (0, 0, R[3] * Q * 0.62)), tuple(u[3] + (0, 0, R[3] * Q * 0.64)), tuple(u[4] + (0, 0, R[4] * Q * 0.62))], [R[3] * 0.40, R[3] * 0.42, R[4] * 0.40], "tail", GREY, "skin")
    shade(["body"], DEEP, 0.55); EYE = [(-1.0, 0.0), (-0.4, 0.8), (0.4, 0.8), (1.0, 0.0), (0.4, -0.8), (-0.4, -0.8)]; face([(304, 676, 0.0, N * 0.96 - UP * 0.20)], (0.030, 0.0175), EYE, iris("#F6E27A", ORANGE, INK, 0, 0, (0.55, 0.62), (0.22, 0.34)), MAIN)


if __name__ == "__main__":
    kyogreprimal(*args())
