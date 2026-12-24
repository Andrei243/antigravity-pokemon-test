# Mega Steelix sculpted again from nothing, from its two pictures: a great ribbed hood of a head over a grinning face, a
# chain of boulders on hexagon joints, long prisms of crystal grown from them and shards afloat about it.
# Traced in its 3D picture's own pixels, 1120 to the side, each part with a depth toward the viewer.
#   blender --background --factory-startup --python sculpts/steelixmega.py -- <the export's Steelix-Mega.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, slab, ring_band, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
MAIN, LIGHT, DARK, JOINT, GLOW, CRYST, PINK, SHARD, WHITE, INK = "#9CAED0", "#BFCDE8", "#6F82A4", "#55585C", "#1C86CC", "#DDF5F0", "#F0B4E4", "#EEF3FC", "#F6F4EC", "#17131A"
B = L_.Short(282, 522, 0.00195, 0.74); Q = B.q / 2; at = lambda x, y, d=0.0: B.at(x / 2, y / 2, d); E = unit(*B.E); DX = np.array(B.E) * Q; N = B.N; UP = np.array([0, 0, 1.0]); KX = float(np.linalg.norm(DX))


def steelixmega(src, out_):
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
    HD, BO = "head", "seg7"
    # the head: a boss of steel, the rim round it, the ribs of the hood
    EL("skull", 300, 470, 0.060, 215, 138, 150, HD, a=-20); EL("bowl", 322, 492, 0.050, 232, 118, 165, HD, a=-24); EL("brow", 215, 462, 0.150, 105, 58, 90, HD, a=-18); EL("muz", 172, 515, 0.190, 58, 40, 60, HD, a=-8)
    SP("rim", [(96, 520, 0.090), (118, 582, 0.190), (200, 616, 0.235), (320, 600, 0.225), (440, 545, 0.180), (530, 452, 0.110), (556, 388, 0.040)], [26, 30, 32, 32, 30, 26, 14], HD, LIGHT); SP("rimb", [(96, 520, 0.090), (110, 430, 0.020), (190, 340, -0.060)], [26, 22, 10], HD, LIGHT)
    for i, (L, w) in enumerate((([(150, 440, 0.120), (205, 375, 0.080), (262, 330, 0.0), (312, 308, -0.080)], 24), ([(270, 418, 0.190), (320, 372, 0.130), (372, 334, 0.050), (416, 316, -0.050)], 28), ([(386, 470, 0.190), (430, 420, 0.140), (480, 385, 0.060), (520, 378, -0.010)], 26))): SP(f"rib{i}", L, [w * 0.7, w, w, w * 0.6], HD, LIGHT, "shell", 5)
    [SP(f"cheek{i}", [(x, y, 0.120), (u_, v, 0.030)], [20, 15], HD, MAIN, "shell", 5) for i, (x, y, u_, v) in enumerate(((112, 478, 40, 512), (104, 536, 26, 570), (108, 590, 30, 622)))]; [SP(f"tusk{i}", [(x, y, d), (u_, v, d + 0.020)], [25, 21], HD, LIGHT, "shell", 5) for i, (x, y, u_, v, d) in enumerate(((210, 600, 186, 696, 0.170), (276, 604, 276, 702, 0.180), (364, 580, 366, 686, 0.150)))]
    mark("teeth", [(146, 528), (168, 536), (202, 540), (196, 554), (168, 556), (148, 544)], ["muz", "skull"], HD, WHITE, 0.010, step=8.0); mark("notch", [(214, 402), (240, 398), (284, 366), (286, 380), (244, 416), (220, 416)], ["skull", "brow"], HD, DARK, 0.010); SP("lip", [(150, 556, 0.235), (230, 560, 0.240), (300, 545, 0.225), (352, 500, 0.190)], [9, 12, 12, 6], HD, LIGHT)
    # the chain
    for i, (x, y, d, r) in enumerate(((640, 480, 0.0, 142), (888, 582, -0.030, 92), (930, 792, -0.040, 66))): RK(f"rock{i}", x, y, d, r, r, r * 0.94, BO, MAIN)
    for i, (x, y, d, r) in enumerate(((538, 500, 0.115, 58), (828, 538, 0.060, 48), (914, 722, 0.030, 42), (918, 892, 0.0, 28))): RK(f"link{i}", x, y - 4, d - 0.050, r * 1.18, r * 1.18, r * 1.1, BO, LIGHT); drum(f"hex{i}", x, y, d, N * 0.94 + E * 0.10, ((r, JOINT), (r * 0.68, GLOW), (r * 0.42, JOINT)), BO, sg=6)
    # the prisms, each out of a collar of torn steel
    for i, (x, y, u_, v, r, d, e) in enumerate(((742, 400, 875, 155, 56, -0.040, -0.060), (505, 580, 426, 744, 38, 0.060, 0.090), (945, 575, 1100, 535, 30, -0.040, -0.050), (800, 625, 674, 645, 27, 0.030, 0.060), (975, 795, 1082, 813, 24, -0.040, -0.050), (872, 782, 778, 768, 15, 0.0, 0.010), (884, 915, 716, 1022, 34, 0.0, 0.040))):
        p, q = np.array((x, y, d), float), np.array((u_, v, e), float); w = lambda t: tuple(p + (q - p) * t); n_ = np.array((-(v - y), u_ - x, 0.0)) / math.hypot(u_ - x, v - y); SP(f"prism{i}", [w(0.0), w(0.30), w(0.80), w(1.0)], [r * 0.80, r, r * 0.72, r * 0.10], BO, CRYST, "shell", 7); SP(f"vein{i}", [tuple(np.array(w(0.12)) + n_ * r * 0.42 + (0, 0, r * Q * 0.52)), tuple(np.array(w(0.45)) + n_ * r * 0.40 + (0, 0, r * Q * 0.62)), tuple(np.array(w(0.86)) + n_ * r * 0.16 + (0, 0, r * Q * 0.30))], [r * 0.26, r * 0.34, r * 0.06], BO, PINK, "shell", 5)
        [SP(f"torn{i}{j}", [w(-0.06), tuple(np.array(w(0.10)) + n_ * r * f * 0.95 + (0, 0, h)), tuple(np.array(w(0.30)) + n_ * r * f * 0.95 + (0, 0, h))], [r * 0.6, r * 0.46, 1.0], BO, MAIN, "shell", 5) for j, (f, h) in enumerate(((1.0, 0.0), (0.35, r * Q * 0.9), (-0.45, r * Q * 0.85), (-1.0, 0.0)))]
    # shards afloat
    for i, (x, y, rx, ry, a, d) in enumerate(((246, 268, 34, 62, 20, -0.120), (250, 196, 18, 30, 20, -0.120), (176, 306, 13, 30, 12, -0.060), (318, 218, 10, 22, 30, -0.140), (518, 140, 58, 25, -8, -0.100), (424, 111, 22, 13, 10, -0.100), (536, 178, 32, 11, 4, -0.080), (606, 175, 22, 19, 0, -0.090), (724, 388, 30, 64, -12, 0.160), (681, 285, 16, 36, -14, 0.140), (673, 368, 14, 24, 0, 0.170), (694, 468, 15, 27, 0, 0.170), (778, 436, 13, 24, 0, 0.140), (676, 592, 15, 24, 14, 0.140), (616, 682, 36, 62, 12, 0.110), (551, 763, 17, 28, 12, 0.130), (616, 767, 18, 24, 24, 0.080), (356, 743, 46, 26, 30, 0.150), (315, 790, 15, 17, 0, 0.170), (440, 776, 24, 14, 30, 0.130))): J(f"shard{i}", hull([p for p in egg(x, y, d, rx, ry, min(rx, ry) * 0.55, a, 1)[0]], merge=22), BO, SHARD, "shell")
    shade(["skull"], DARK, 0.5); EYE = [(-1.0, -0.55), (-0.2, 0.15), (1.0, 0.95), (0.95, -0.25), (0.2, -0.75), (-0.6, -0.80)]; look = iris("#F4F4F2", "#2A7CC4", INK, -0.42, -0.1, (0.34, 0.9), (0.14, 0.5))
    face([(240, 494, 0.0, N * 0.97 - E * 0.20), (120, 470, -0.05, -E * 0.94 + N * 0.30)], (0.034, 0.021), EYE, lambda u_, v: np.where((u_ > 0.36)[:, None], srgb(INK), look(u_, v)), LIGHT)


if __name__ == "__main__":
    steelixmega(*args())
