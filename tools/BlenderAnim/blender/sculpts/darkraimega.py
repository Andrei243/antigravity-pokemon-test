# Mega Darkrai sculpted again from nothing, from its two pictures: an orb of night cracked with pale light, one eye burning
# in a mask of white flame, tatters of shadow streaming from it on every side.
# Traced in its 3D picture's own pixels, 1120 to the side, each part with a depth toward the viewer.
#   blender --background --factory-startup --python sculpts/darkraimega.py -- <the export's Darkrai-Mega.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, slab, ring_band, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
MAIN, GREY, WHITE, GLOW, LINE, INK = "#2B2B30", "#60607A", "#F4F4F8", "#E040F0", "#F0D8E4", "#17131A"
B = L_.Short(330, 470, 0.00205, 0.70); Q = B.q / 2; at = lambda x, y, d=0.0: B.at(x / 2, y / 2, d); E = unit(*B.E); DX = np.array(B.E) * Q; N = B.N; UP = np.array([0, 0, 1.0]); KX = float(np.linalg.norm(DX))


def darkraimega(src, out_):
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
    def face(places, half, out, look, lid, lids=None, **kw): b.build(voxel=0.0070, smooth=4, band=0.003, wband=0.034); L_.eyes(b, k, B, [(at(x, y, d), n) for x, y, d, n in places], half, out, look, lid, **{**dict(rimwide=1.18, cut=(0.12, 0.35), shut=1.0, lw=0.26), **kw}); k.export(out_)
    def iris(white, col, pupil=INK, cx=0.0, cy=0.0, r=(0.46, 0.66), p=(0.18, 0.44)):
        def look(u_, v): c = np.tile(srgb(white), (len(u_), 1)); c[np.hypot((u_ - cx) / r[0], (v - cy) / r[1]) < 1] = srgb(col); c[np.hypot((u_ - cx) / p[0], (v - cy) / p[1]) < 1] = srgb(pupil); return c
        return look
    EL("orb", 692, 652, 0.0, 168, 146, 152); on = ["orb"]
    mark("collar", [(568, 650), (680, 610), (650, 553), (730, 572), (762, 542), (800, 546), (826, 600), (862, 650), (818, 676), (832, 738), (782, 716), (668, 742), (694, 684)], on, "body", GREY, 0.008, cut=3)
    [mark(f"crack{i}", ribbon(L, 4.2), on, "body", LINE, 0.010, m="glow") for i, L in enumerate(([(568, 572), (606, 572), (640, 592), (672, 600)], [(638, 517), (672, 522), (706, 548)], [(578, 722), (622, 726), (648, 696), (676, 692)], [(646, 778), (692, 768), (712, 748)], [(830, 578), (816, 604)], [(816, 690), (828, 728)], [(774, 748), (784, 772)]))]
    # the mask of white flame
    SP("flame", [(770, 572, 0.150), (776, 530, 0.134), (770, 470, 0.110), (788, 420, 0.100), (770, 320, 0.090), (771, 222, 0.086)], [46, 42, 28, 27, 14, 1.2], "head", WHITE, "glow"); SP("drL", [(732, 590, 0.160), (730, 660, 0.166), (742, 700, 0.160), (737, 737, 0.156)], [26, 17, 14, 1.4], "head", WHITE, "glow"); SP("drR", [(812, 590, 0.136), (812, 660, 0.136), (814, 700, 0.132), (820, 742, 0.126)], [24, 14, 12, 1.4], "head", WHITE, "glow")
    # tatters of shadow
    for i, (L, R, bn) in enumerate((([(600, 640, -0.030), (500, 600, -0.030), (400, 636, -0.030), (322, 578, -0.030), (240, 616, -0.030), (110, 658, -0.030), (28, 624, -0.030)], [74, 54, 38, 40, 28, 20, 1.2], "trailL0"), ([(590, 700, -0.020), (480, 700, -0.010), (380, 692, -0.010)], [54, 32, 1.2], "trailL1"), ([(596, 730, 0.010), (510, 744, 0.020), (412, 762, 0.020)], [48, 28, 1.2], "trailL1"), ([(620, 750, 0.0), (560, 776, 0.0), (508, 803, 0.0)], [40, 22, 1.2], "trailL2"), ([(820, 650, -0.030), (900, 650, -0.040), (970, 664, -0.040), (1022, 712, -0.040), (1066, 676, -0.040), (1092, 640, -0.040)], [60, 46, 30, 19, 12, 1.2], "trailR0"), ([(690, 770, 0.020), (706, 836, 0.030), (668, 896, 0.030), (640, 872, 0.030), (598, 866, 0.030)], [36, 32, 21, 12, 1.2], "trailR1"), ([(710, 530, -0.030), (670, 460, -0.040), (612, 440, -0.040), (584, 396, -0.040), (592, 356, -0.040)], [46, 36, 19, 10, 1.2], "trailR2"), ([(640, 560, -0.030), (572, 498, -0.030), (546, 452, -0.030), (494, 460, -0.030), (454, 436, -0.030)], [44, 29, 21, 11, 1.2], "trailL0"), ([(750, 530, -0.040), (736, 470, -0.050), (690, 426, -0.050)], [28, 17, 1.2], "trailR2"), ([(600, 590, -0.020), (520, 560, -0.020), (474, 526, -0.020), (436, 520, -0.020)], [40, 26, 18, 1.2], "trailL1"))): SP(f"tat{i}", L, [q * 1.12 for q in R], bn, MAIN, "fur", 18)
    SP("wisp", [(470, 730, -0.030), (400, 742, -0.040), (350, 718, -0.040), (300, 710, -0.040)], [26, 23, 17, 1.2], "trailL2", GREY)
    EYE = [(-1.0, 0.1), (-0.4, 0.85), (0.5, 0.8), (1.0, -0.1), (0.4, -0.85), (-0.5, -0.8)]; face([(772, 654, 0.140, N * 0.99)], (0.026, 0.026), EYE, iris("#1A1020", GLOW, "#7A1890", 0, 0, (0.70, 0.74), (0.26, 0.34)), GREY, lw=0.34, lift=0.016)


if __name__ == "__main__":
    darkraimega(*args())
