# Mega Gardevoir sculpted again from nothing, from its two pictures: a ball gown of long white petals that sweep into a
# train, slender arms, a red heart open on both sides and a bob of green hair with white fins.
# Traced in its 3D picture's own pixels, 1120 to the side, each part with a depth toward the viewer.
#   blender --background --factory-startup --python sculpts/gardevoirmega.py -- <the export's Gardevoir-Mega.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, slab, ring_band, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
MAIN, SHADE, GREEN, GREENDK, PINK, PINKDK, MOUTH, INK = "#F1F3F4", "#C4CCD0", "#98D07A", "#6FA656", "#F084AC", "#D0608C", "#B8504E", "#17131A"
B = L_.Short(290, 549, 0.00178, 0.72); Q = B.q / 2; at = lambda x, y, d=0.0: B.at(x / 2, y / 2, d); E = unit(*B.E); DX = np.array(B.E) * Q; N = B.N; UP = np.array([0, 0, 1.0]); KX = float(np.linalg.norm(DX))


def gardevoirmega(src, out_):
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
    # the gown: petal over petal
    LIM("gown", [(290, 440, 0.0), (276, 600, 0.0), (268, 800, 0.0), (300, 960, -0.010)], [92, 196, 226, 190], "body", MAIN, 34); LIM("train", [(400, 560, -0.030), (510, 760, -0.040), (660, 905, -0.044), (860, 1010, -0.040), (1096, 1042, -0.036)], [110, 130, 98, 56, 3])
    for i, (L, R) in enumerate((([(230, 470, 0.120), (150, 680, 0.160), (130, 860, 0.160), (200, 1070, 0.120)], [40, 86, 92, 24]), ([(330, 500, 0.150), (320, 700, 0.210), (400, 900, 0.190), (520, 1020, 0.150), (650, 1096, 0.110)], [44, 112, 110, 70, 4]), ([(400, 540, 0.100), (470, 760, 0.110), (590, 930, 0.080), (740, 1040, 0.050), (900, 1072, 0.040)], [40, 74, 82, 54, 5]), ([(260, 560, 0.170), (230, 760, 0.205), (220, 930, 0.190), (280, 1092, 0.150)], [20, 74, 86, 30]))): SP(f"petal{i}", L, R, "body", MAIN, "skin", 26)
    SP("legs", [(290, 960, 0.040), (284, 1080, 0.050)], [16, 5], "body", MAIN, "skin")
    # trunk, heart, arms
    LIM("trunk", [(284, 440, 0.0), (288, 350, 0.0), (312, 280, 0.0), (320, 214, 0.010)], [60, 36, 19, 12]); sheet("heartA", [(236, 360), (178, 342), (164, 302), (176, 254), (204, 268), (222, 320)], 0.044, 0.018, PINK, "body"); sheet("heartB", [(240, 360), (207, 318), (208, 262), (221, 226), (244, 252), (277, 300)], 0.072, 0.018, PINKDK, "body"); sheet("heartC", [(288, 374), (296, 326), (304, 320), (315, 346), (306, 372)], 0.040, 0.014, PINKDK, "body")
    LIM("armR", [(312, 288, 0.010), (380, 326, 0.040), (436, 362, 0.056), (520, 392, 0.066), (600, 408, 0.070), (657, 410, 0.070)], [15, 14, 27, 28, 17, 1.5], "armR"); SP("thR", [(590, 414, 0.074), (628, 426, 0.076)], [9, 1.5], "armR", MAIN, "skin"); LIM("elR", [(410, 344, 0.050), (375, 300, 0.044)], [12, 1.5], "armR"); LIM("armL", [(270, 330, -0.020), (220, 388, -0.040), (160, 412, -0.050), (96, 428, -0.050), (48, 412, -0.050)], [14, 15, 23, 14, 1.5], "armL"); SP("thL", [(90, 432, -0.046), (62, 454, -0.046)], [8, 1.5], "armL", MAIN, "skin")
    # the head
    EL("head", 326, 164, 0.020, 82, 66, 68, "head"); EJ("hair", 336, 140, -0.036, 128, 114, 104, "head", GREEN, sub=5); mark("fringe", [(246, 188), (210, 130), (208, 86), (236, 48), (300, 26), (364, 34), (392, 80), (384, 126), (330, 128), (284, 148)], ["hair", "head"], "head", GREEN, 0.018, step=10.0, cut=3); [mark(f"hl{i}", ribbon(L, 2.6), ["fringe"], "head", GREENDK, 0.004) for i, L in enumerate(([(246, 176), (222, 120), (240, 60), (276, 34)], [(250, 170), (264, 112), (326, 66)]))]
    sheet("fin", [(382, 54), (430, 102), (536, 123), (432, 158), (457, 188), (396, 207), (336, 186), (376, 140), (392, 100)], 0.096, 0.022, MAIN, "head"); SP("bobR", [(322, 186, 0.070), (352, 222, 0.070), (412, 238, 0.040), (456, 196, 0.0)], [5, 22, 30, 30], "head", GREEN); SP("bobL", [(238, 192, 0.030), (258, 230, 0.040), (310, 252, 0.020)], [10, 19, 8], "head", GREEN); mark("mouth", oval(270, 190, 7, 11, -20), ["head"], "head", MOUTH, 0.006, step=6.0)
    shade(["gown", "train"], SHADE, 0.6); EYE = [(-1.0, 0.1), (-0.3, 0.55), (0.6, 0.95), (1.0, 0.95), (0.85, 0.0), (0.4, -0.75), (-0.4, -0.95), (-0.9, -0.5)]; face([(334, 148, 0.0, N * 0.99), (258, 162, -0.02, N * 0.35 - E * 0.93)], (0.036, 0.024), EYE, iris("#FAFAFA", "#E87098", INK, -0.28, -0.05, (0.42, 0.85), (0.13, 0.42)), MAIN)


if __name__ == "__main__":
    gardevoirmega(*args())
