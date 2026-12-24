# Mega Mewtwo Y sculpted again from nothing, from its two pictures: a small light body afloat under a great head that runs
# on into a heavy violet tail, a loop of flesh over the skull, long toes hanging.
# Traced in its 3D picture's own pixels, 1120 to the side, each part with a depth toward the viewer.
#   blender --background --factory-startup --python sculpts/mewtwomegay.py -- <the export's Mewtwo-Mega-Y.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, slab, ring_band, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
MAIN, SHADE, PUR, PURDK, RED, INK = "#E9DFEF", "#BFAECB", "#A87698", "#7E5372", "#E83048", "#17131A"
B = L_.Short(290, 540, 0.00185, 0.80); Q = B.q / 2; at = lambda x, y, d=0.0: B.at(x / 2, y / 2, d); E = unit(*B.E); DX = np.array(B.E) * Q; N = B.N; UP = np.array([0, 0, 1.0]); KX = float(np.linalg.norm(DX))


def mewtwomegay(src, out_):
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
    LIM("tail", [(590, 270, 0.0), (700, 276, -0.020), (796, 372, -0.040), (806, 500, -0.060), (720, 650, -0.080), (590, 748, -0.090), (430, 822, -0.080), (326, 890, -0.060), (302, 950, -0.050)], [96, 100, 74, 60, 46, 31, 22, 16, 13], "tail", MAIN, 32); EL("bulb", 312, 984, -0.044, 42, 60, 42, "tail", PUR)
    EL("head", 536, 282, 0.030, 104, 116, 100, "head"); LIM("chin", [(520, 320, 0.050), (490, 362, 0.080)], [62, 24], "head"); SP("loop", [(478, 200, 0.030), (536, 116, 0.010), (612, 86, 0.0), (668, 118, 0.010), (668, 186, 0.030), (624, 262, 0.050)], [9, 16, 19, 24, 32, 20], "head", MAIN, "skin"); LIM("earL", [(452, 288, 0.030), (424, 232, 0.024), (406, 175, 0.020)], [26, 16, 1.4], "head"); LIM("earR", [(560, 296, 0.110), (546, 234, 0.110), (543, 169, 0.106)], [34, 24, 1.4], "head"); mark("nose", oval(493, 374, 3.5, 3, 0, 8), ["chin"], "head", PURDK, 0.006, step=5.0)
    LIM("neck", [(548, 380, 0.0), (548, 420, 0.0)], [13, 15]); LIM("trunk", [(546, 436, 0.0), (532, 510, 0.0), (522, 600, 0.0)], [44, 38, 50]); EL("hip", 526, 610, 0.010, 56, 58, 56)
    LIM("aL1", [(508, 440, 0.010), (490, 480, 0.024), (472, 524, 0.040)], [17, 13, 13], "armL"); LIM("aL2", [(472, 524, 0.040), (390, 500, 0.080), (332, 462, 0.096)], [14, 35, 26], "armL"); [EJ(f"fL{i}", x, y, d, rx, ry, 18, "armL", PUR, "skin", a) for i, (x, y, d, rx, ry, a) in enumerate(((320, 428, 0.110, 17, 30, 8), (368, 428, 0.096, 16, 27, -10), (324, 472, 0.130, 20, 24, 0)))]
    LIM("aR1", [(576, 440, 0.010), (592, 490, 0.030), (606, 538, 0.050)], [17, 13, 13], "armR"); LIM("aR2", [(612, 544, 0.050), (664, 524, 0.070), (676, 470, 0.080)], [16, 34, 28], "armR"); [EJ(f"fR{i}", x, y, d, rx, ry, 18, "armR", PUR, "skin", a) for i, (x, y, d, rx, ry, a) in enumerate(((652, 426, 0.100, 34, 19, -22), (664, 406, 0.080, 20, 22, 0), (636, 466, 0.110, 36, 20, -20)))]
    LIM("lL", [(478, 586, 0.020), (458, 650, 0.030), (480, 734, 0.040), (500, 780, 0.040), (446, 866, 0.050)], [50, 45, 33, 20, 14], "legL"); LIM("lR", [(574, 566, 0.040), (596, 650, 0.060), (648, 740, 0.070), (672, 800, 0.070), (670, 868, 0.070)], [50, 49, 36, 20, 16], "legR")
    [EJ(f"toe{i}", x, y, d, rx, ry, 26, bn, PUR, "skin", a) for i, (x, y, d, rx, ry, a, bn) in enumerate(((418, 920, 0.060, 31, 60, 6, "legL"), (474, 886, 0.040, 20, 36, -28, "legL"), (686, 936, 0.090, 32, 62, -16, "legR"), (714, 880, 0.060, 40, 22, 28, "legR"), (640, 900, 0.060, 17, 32, 10, "legR")))]
    b.paint(lambda P: smoothstep(690, 780, X(P)[:, 0] + 0.55 * (X(P)[:, 1] - 290)) + smoothstep(560, 600, X(P)[:, 1]), PUR, on=["tail"]); shade(["head"], SHADE, 0.35); EYE = [(-1.0, -0.65), (-0.2, 0.15), (1.0, 1.0), (0.95, 0.0), (0.5, -0.8), (-0.2, -0.95)]; face([(526, 332, 0.0, N * 0.99 + E * 0.04), (458, 344, -0.01, N * 0.45 - E * 0.88)], (0.037, 0.032), EYE, iris("#FAFAFC", RED, INK, -0.16, -0.12, (0.46, 0.75), (0.13, 0.44)), MAIN)


if __name__ == "__main__":
    mewtwomegay(*args())
