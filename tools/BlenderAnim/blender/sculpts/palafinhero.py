# Palafin's Hero Form sculpted again from nothing, from its two pictures: a barrel-chested dolphin of a hero saluting, a fist
# on its hip, a heart on its breast and two horns of water streaming from its helm.
# Traced in its 3D picture's own pixels, 1120 to the side, each part with a depth toward the viewer.
#   blender --background --factory-startup --python sculpts/palafinhero.py -- <the export's Palafin-Hero.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, slab, ring_band, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
MAIN, DEEP, ICE, ICELT, WHITE, RED, INK = "#1E6EDC", "#1550A8", "#88CEF6", "#D2EEFC", "#F6F7FA", "#C43C70", "#17131A"
B = L_.Short(292, 556, 0.00172, 0.80); Q = B.q / 2; at = lambda x, y, d=0.0: B.at(x / 2, y / 2, d); E = unit(*B.E); DX = np.array(B.E) * Q; N = B.N; UP = np.array([0, 0, 1.0]); KX = float(np.linalg.norm(DX))


def palafinhero(src, out_):
    k = Kit(src, coat="skin"); b = k.bird = g.Bird(k); SH = {}; X = lambda P: B.back(P)[0] * 2.0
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
    LIM("trunk", [(580, 470, 0.0), (572, 560, 0.0), (550, 690, 0.0), (524, 830, 0.0), (508, 950, 0.0)], [196, 178, 104, 48, 30], "body", MAIN, 34); EL("head", 596, 352, 0.010, 170, 150, 150, "head"); LIM("snout", [(560, 330, 0.110), (490, 322, 0.150), (428, 322, 0.160)], [58, 38, 14], "head"); on = ["trunk", "head"]; hd = ["head", "snout"]
    mark("smile", [(420, 314), (470, 336), (520, 349), (592, 348), (562, 388), (502, 396), (452, 370)], hd, "head", WHITE, 0.022, step=8.0, cut=3)
    mark("bib", [(400, 424), (430, 444), (470, 456), (520, 450), (550, 422), (580, 458), (640, 468), (710, 454), (764, 452), (766, 500), (740, 570), (690, 626), (604, 652), (566, 750), (517, 896), (512, 760), (500, 640), (440, 592), (396, 520)], on, "body", WHITE, 0.012, cut=3); mark("heart", [(424, 450), (450, 478), (520, 485), (548, 510), (580, 496), (640, 495), (702, 482), (704, 540), (672, 600), (612, 630), (570, 635), (548, 661), (530, 632), (480, 600), (432, 540), (418, 490)], on, "body", RED, 0.018, cut=3)
    # the mask and the horns of water
    mark("mask", [(596, 292), (620, 262), (662, 250), (736, 262), (702, 270), (736, 296), (692, 292), (660, 316), (598, 318)], hd, "head", ICE, 0.010, step=8.0); mark("maskL", oval(452, 282, 24, 28, 20), hd, "head", ICE, 0.010, step=8.0); [mark(f"cr{i}", ribbon(L, 2.4), hd, "head", DEEP, 0.005) for i, L in enumerate(([(532, 278), (544, 244), (570, 216)], [(510, 282), (518, 250), (536, 224)]))]
    SP("hornL", [(398, 430, 0.060), (384, 376, 0.060), (394, 288, 0.050), (446, 190, 0.040), (474, 112, 0.030), (424, 38, 0.024)], [22, 28, 30, 31, 26, 1.6], "head", ICE, "plastic"); EJ("frL", 400, 412, 0.070, 26, 24, 20, "head", ICE, "plastic"); SP("hornR", [(690, 418, 0.080), (760, 390, 0.060), (784, 310, 0.040), (740, 210, 0.030), (736, 130, 0.020), (790, 56, 0.010), (866, 4, 0.0)], [20, 46, 48, 35, 34, 28, 1.6], "head", ICE, "plastic"); H_("frR", [(770, 240, 0.040), (828, 250, 0.030), (864, 292, 0.024), (836, 352, 0.030), (800, 430, 0.040), (760, 460, 0.050), (780, 330, 0.064), (790, 330, -0.010)], "head", ICE, 5, "plastic")
    # the saluting arm
    LIM("aL1", [(420, 440, -0.020), (344, 410, -0.020), (300, 366, -0.010)], [50, 48, 42], "armL"); SP("glL", [(282, 340, 0.0), (256, 292, 0.010), (300, 232, 0.024)], [62, 58, 50], "armL", ICE, "plastic"); SP("cuffL", [(214, 344, 0.010), (270, 372, 0.020), (340, 364, 0.010)], [17, 21, 17], "armL", ICE, "plastic"); [SP(f"fL{i}", [(318, 220 - 7 * i, 0.040 - 0.012 * i), (366, 194 - 4 * i, 0.044 - 0.012 * i), (406, 188 - 2 * i, 0.044 - 0.012 * i)], [21, 16, 11], "armL", ICE, "plastic") for i in range(3)]; EJ("padL", 344, 470, 0.0, 34, 28, 26, "armL", ICE, "plastic")
    # the fist on the hip
    LIM("aR1", [(770, 500, -0.020), (850, 560, -0.010), (884, 630, 0.020)], [52, 52, 46], "armR"); SP("glR", [(862, 650, 0.050), (790, 684, 0.100), (720, 700, 0.130)], [54, 48, 36], "armR", ICE, "plastic"); SP("cuffR", [(828, 588, 0.060), (872, 640, 0.080), (880, 706, 0.080)], [17, 21, 17], "armR", ICE, "plastic"); [EJ(f"fR{i}", 676 + 4 * i, 680 + 20 * i, 0.150, 32, 13, 22, "armR", ICE, "plastic") for i in range(3)]; EJ("padR", 842, 482, -0.010, 40, 50, 30, "armR", ICE, "plastic")
    # the flukes it stands on, bound at the ankle
    LIM("flL", [(508, 990, 0.0), (430, 1014, 0.020), (330, 1050, 0.040)], [28, 34, 50], "legL"); LIM("flR", [(508, 990, 0.0), (580, 1040, 0.010), (670, 1062, 0.030)], [28, 38, 50], "legR"); [SP(f"rg{i}", [(504 - 34, 930 + 24 * i, 0.010), (504, 938 + 24 * i, 0.048), (504 + 34, 932 + 24 * i, 0.010)], [11, 14, 11], "body", ICE, "plastic") for i in range(4)]; band("rgb", 506, 966, 0.0, UP, 44, 46, "body", ICE, "plastic")
    EYE = [(-1.0, 0.0), (-0.5, 0.75), (0.4, 0.95), (1.0, 0.2), (0.5, -0.75), (-0.4, -0.85)]; face([(642, 283, 0.120, N * 0.98 + E * 0.10), (452, 283, 0.08, N * 0.70 - E * 0.70)], (0.0230, 0.0150), EYE, iris(ICELT, "#5CB4EC", INK, 0, 0, (0.62, 0.72), (0.24, 0.36)), ICE, lw=0.32, lift=0.014)


if __name__ == "__main__":
    palafinhero(*args())
