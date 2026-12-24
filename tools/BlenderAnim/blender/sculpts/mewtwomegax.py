# Mega Mewtwo X sculpted again from nothing, from its two pictures: a fighter of pale muscle, one fist on its hip and one
# hand raised, a violet yoke round its shoulders and a tail hooked behind.
# Traced in its 3D picture's own pixels, 1120 to the side, each part with a depth toward the viewer.
#   blender --background --factory-startup --python sculpts/mewtwomegax.py -- <the export's Mewtwo-Mega-X.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, slab, ring_band, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
MAIN, SHADE, PUR, PURDK, BLUE, INK = "#E9DFEF", "#BFAECB", "#A87698", "#7E5372", "#1E90D8", "#17131A"
B = L_.Short(280, 549, 0.00180, 0.78); Q = B.q / 2; at = lambda x, y, d=0.0: B.at((1120 - x) / 2, y / 2, d); E = -unit(*B.E); DX = -np.array(B.E) * Q; N = B.N; UP = np.array([0, 0, 1.0]); KX = float(np.linalg.norm(DX))


def mewtwomegax(src, out_):
    k = Kit(src, coat="skin"); b = k.bird = g.Bird(k); SH = {}; X = lambda P: np.array([1120.0, 0.0]) + B.back(P)[0] * np.array([-2.0, 2.0])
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
    def face(places, half, out, look, lid, lids=None, **kw): b.build(voxel=0.0064, smooth=4, band=0.003, wband=0.034); L_.eyes(b, k, B, [(at(x, y, d), n) for x, y, d, n in places], half, out, look, lid, **{**dict(rimwide=1.18, cut=(0.12, 0.35), shut=1.0, lw=0.26), **kw}); k.export(out_)
    def iris(white, col, pupil=INK, cx=0.0, cy=0.0, r=(0.46, 0.66), p=(0.18, 0.44)):
        def look(u_, v): c = np.tile(srgb(white), (len(u_), 1)); c[np.hypot((u_ - cx) / r[0], (v - cy) / r[1]) < 1] = srgb(col); c[np.hypot((u_ - cx) / p[0], (v - cy) / p[1]) < 1] = srgb(pupil); return c
        return look
    LIM("trunk", [(604, 330, 0.0), (598, 420, 0.0), (612, 500, 0.0), (624, 580, 0.0)], [80, 54, 54, 74]); EL("chest", 602, 356, 0.010, 92, 58, 74); EL("belly", 628, 606, 0.060, 82, 96, 82, "body", PUR); mark("seam", ribbon([(618, 320), (632, 400), (640, 460), (652, 506)], 2.6), ["trunk", "chest"], "body", SHADE, 0.008)
    # head
    LIM("neck", [(592, 240, 0.010), (600, 330, 0.0)], [34, 36], "head"); EL("head", 592, 178, 0.030, 94, 80, 82, "head"); EL("muz", 642, 240, 0.060, 40, 25, 42, "head"); LIM("browN", [(512, 134, 0.070), (582, 152, 0.120), (650, 212, 0.130)], [24, 27, 11], "head"); LIM("browF", [(684, 150, 0.060), (668, 184, 0.096), (656, 214, 0.120)], [22, 18, 9], "head"); LIM("hornR", [(530, 130, 0.030), (488, 82, 0.020), (462, 33, 0.016)], [30, 17, 1.4], "head"); LIM("hornL", [(638, 110, -0.020), (648, 78, -0.024), (651, 48, -0.026)], [18, 12, 1.4], "head"); mark("nose", oval(648, 254, 3.5, 3, 0, 8), ["muz"], "head", PURDK, 0.006, step=5.0)
    # the yoke
    SP("yokeR", [(456, 330, -0.030), (452, 282, 0.020), (508, 268, 0.084), (566, 314, 0.126), (606, 396, 0.112)], [20, 26, 34, 34, 8], "body", PUR, "skin"); SP("yokeL", [(604, 294, 0.070), (654, 288, 0.056), (688, 318, 0.044), (676, 360, 0.064), (646, 398, 0.084)], [16, 25, 24, 20, 5], "body", PUR, "skin"); SP("yokeB", [(458, 320, -0.040), (500, 390, -0.070), (556, 424, -0.060)], [22, 20, 10], "body", PUR, "skin")
    # arms
    LIM("upR", [(520, 346, 0.060), (456, 388, 0.080), (410, 432, 0.096)], [44, 36, 38], "armR"); LIM("foreR", [(396, 454, 0.100), (394, 520, 0.126), (440, 572, 0.146)], [60, 70, 58], "armR"); [LIM(f"fR{i}", [(x, y, 0.160), (u_, v, 0.180)], [22, r], "armR") for i, (x, y, u_, v, r) in enumerate(((468, 516, 504, 526, 17), (470, 556, 486, 584, 15), (440, 596, 448, 612, 13)))]; [mark(f"wr{i}", ribbon(L, 2.6), ["foreR", "upR"], "armR", SHADE, 0.008) for i, L in enumerate(([(352, 446), (400, 436), (440, 458)], [(340, 478), (380, 462), (420, 472)]))]
    LIM("upL", [(680, 368, -0.020), (712, 416, -0.010), (736, 450, 0.0)], [34, 28, 30], "armL"); LIM("foreL", [(738, 452, 0.0), (788, 432, 0.010), (806, 366, 0.020)], [30, 48, 44], "armL"); [(LIM(f"fL{i}", [(x, y, 0.024), (u_, v, 0.030)], [20, 13], "armL"), EL(f"fLb{i}", u_, v, 0.030, 23 / 0.78 * 0.86, 22, 21, "armL", MAIN, 0, 4)) for i, (x, y, u_, v) in enumerate(((776, 350, 762, 294), (814, 336, 822, 284), (832, 360, 841, 324)))]
    # legs
    EL("thR", 516, 572, 0.050, 82, 106, 86, "legR"); LIM("shR", [(470, 640, 0.050), (424, 706, 0.050), (366, 800, 0.050), (328, 900, 0.050), (322, 1000, 0.054)], [74, 52, 52, 56, 56], "legR"); EL("thL", 704, 588, -0.030, 60, 104, 74, "legL"); LIM("shL", [(706, 670, -0.030), (676, 760, -0.024), (680, 870, -0.020), (706, 976, -0.014)], [50, 44, 46, 50], "legL")
    [(LIM(f"toe{i}", [(x, y, d), (u_, v, d + e)], [28, 20], bn), EL(f"tob{i}", u_, v, d + e, 31, 31, 30, bn, MAIN, 0, 4)) for i, (x, y, u_, v, d, e, bn) in enumerate(((292, 1010, 274, 1064, 0.060, 0.020, "legR"), (360, 1010, 376, 1066, 0.070, 0.024, "legR"), (380, 990, 424, 1054, 0.040, -0.020, "legR"), (680, 984, 626, 1036, 0.0, 0.020, "legL"), (740, 996, 800, 1048, 0.004, 0.030, "legL"), (752, 980, 848, 1022, -0.020, -0.010, "legL")))]; [mark(f"rib{i}", ribbon(L, 2.6), ["thR"], "legR", SHADE, 0.007) for i, L in enumerate(([(504, 540), (540, 556), (566, 576)], [(494, 574), (530, 594), (560, 606)], [(470, 606), (510, 626), (548, 636)]))]
    # tail
    SP("tail", [(540, 480, -0.070), (450, 468, -0.110), (394, 406, -0.120), (362, 310, -0.120), (360, 216, -0.110)], [22, 24, 21, 18, 15], "tail", PUR, "skin"); EJ("bulb", 384, 230, -0.104, 34, 47, 36, "tail", PUR)
    shade(["trunk", "belly", "head"], SHADE, 0.35); EYE = [(0.95, 0.0), (0.5, -0.65), (-0.3, -0.85), (-1.0, -0.75), (-0.9, -0.55), (0.2, 0.4), (1.0, 0.95)]; face([(606, 206, 0.0, N * 0.98 + E * 0.12), (668, 208, 0.0, N * 0.45 + E * 0.88)], (0.033, 0.024), EYE, iris("#FAFAFC", BLUE, INK, -0.04, -0.12, (0.34, 0.8), (0.11, 0.42)), MAIN)


if __name__ == "__main__":
    mewtwomegax(*args())
