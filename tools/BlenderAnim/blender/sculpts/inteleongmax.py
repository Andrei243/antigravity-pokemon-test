# Gigantamax Inteleon sculpted again from nothing, from its two pictures: a tail coiled on the ground and risen into a
# tower, a frill winding up it to a parasol, the marksman lying on top with its finger levelled.
# Traced in its 3D picture's own pixels, 1120 to the side, each part with a depth toward the viewer.
#   blender --background --factory-startup --python sculpts/inteleongmax.py -- <the export's Inteleon-Gmax.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, slab, ring_band, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
MAIN, DUSK, NAVY, FRILL, PLUM, UMBER, SKY, GOLD, CLOUD, INK = "#8CCAD8", "#5E4452", "#20307C", "#3E68B4", "#96589C", "#4E2C32", "#62A8CC", "#D89A40", "#E0204C", "#17131A"
B = L_.Short(280, 549, 0.00200, 0.92); Q = B.q / 2; at = lambda x, y, d=0.0: B.at((1120 - x) / 2, y / 2, d); E = -unit(*B.E); DX = -np.array(B.E) * Q; N = B.N; UP = np.array([0, 0, 1.0]); KX = float(np.linalg.norm(DX))


def inteleongmax(src, out_):
    k = Kit(src, coat="skin"); b = k.bird = g.Bird(k); SH = {}; X = lambda P: np.array([1120.0, 0.0]) + B.back(P)[0] * np.array([-2.0, 2.0])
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
    def face(places, half, out, look, lid, lids=None, **kw): b.build(voxel=0.0060, smooth=4, band=0.003, wband=0.034); L_.eyes(b, k, B, [(at(x, y, d), n) for x, y, d, n in places], half, out, look, lid, **{**dict(rimwide=1.18, cut=(0.12, 0.35), shut=1.0, lw=0.26), **kw}); k.export(out_)
    def iris(white, col, pupil=INK, cx=0.0, cy=0.0, r=(0.46, 0.66), p=(0.18, 0.44)):
        def look(u_, v): c = np.tile(srgb(white), (len(u_), 1)); c[np.hypot((u_ - cx) / r[0], (v - cy) / r[1]) < 1] = srgb(col); c[np.hypot((u_ - cx) / p[0], (v - cy) / p[1]) < 1] = srgb(pupil); return c
        return look
    TW = [(557, 1030, 30), (557, 940, 30), (558, 800, 28), (561, 600, 22), (562, 400, 18), (566, 250, 14), (564, 170, 14), (560, 120, 16)]; LIM("mast", [(x, y, 0.0) for x, y, r in TW], [r for x, y, r in TW], "body", MAIN, 28); b.paint(lambda P: smoothstep(560, 230, X(P)[:, 1]), DUSK, on=["mast"])
    ring = [(560 + 160 * math.cos(t), 1074 - 6 * (t / 6.2), 0.160 * math.sin(t)) for t in np.linspace(-0.2, 5.6, 26)]; SP("coil", ring, list(np.linspace(8, 24, 8)) + [24] * 18, "body", MAIN, "skin", 22); SP("coil2", [(560 + 160 * math.cos(5.6), 1068, 0.160 * math.sin(5.6)), (650, 1070, -0.050), (590, 1064, 0.0), (557, 1010, 0.0)], [24, 26, 28, 30], "body", MAIN, "skin", 22); SP("tip", [(716, 1076, -0.030), (738, 1066, -0.010), (752, 1044, 0.0)], [9, 6, 1.5], "body", MAIN)
    # the frill: one winding strip, its hem waving
    rad = lambda y: np.interp(y, [120, 170, 250, 400, 600, 800, 940, 1030], [16, 14, 14, 18, 22, 28, 30, 30]); mid = lambda y: np.interp(y, [120, 170, 250, 400, 600, 800, 940], [560, 564, 566, 562, 561, 558, 557])
    def frill(n, y0, y1, turns, c, ph):
        V, F = [], []; K = int(turns * 30)
        for i in range(K + 1):
            s = i / K; y = y0 + (y1 - y0) * s; a = ph + 2 * math.pi * turns * s; r = rad(y); w = (20 + 0.022 * y) * (1 + 0.22 * math.sin(a * 5.3)); w *= min(1, 0.15 + 6 * s, 0.15 + 6 * (1 - s)) if n in ("fz",) else 1
            for q, e in ((r - 5, -2.5), (r + w, -2.5 - 0.35 * w), (r + w, 2.5 - 0.35 * w), (r - 5, 2.5)): V.append(at(mid(y) + q * math.cos(a), y + e, q * math.sin(a) * Q))
        for i in range(K): F += [[4 * i + j, 4 * i + (j + 1) % 4, 4 * i + 4 + (j + 1) % 4, 4 * i + 4 + j] for j in range(4)]
        F += [[3, 2, 1, 0], [4 * K + j for j in range(4)]]; J(n, (np.array(V), F), "body", c, "cloth")
    frill("fr0", 960, 640, 3.0, FRILL, 2.2); frill("fr1", 640, 400, 2.5, "#4454A0", 2.2 + 6 * math.pi); frill("fr2", 400, 150, 3.0, NAVY, 2.2 + 11 * math.pi)
    hem = [(560 + r * math.cos(t), 1052 - 5 * math.sin(4 * t), r * Q * math.sin(t)) for r, t in ((152, t) for t in np.linspace(0, 6.283, 60)[:-1])]; [SP(f"hm{i}", [(560 + 156 * math.cos(t + e), 1050 - (0 if j != 1 else 12), 156 * Q * math.sin(t + e)) for j, e in enumerate((-0.22, 0.0, 0.22))], [6, 10, 6], "body", FRILL, "cloth", 8) for i, t in enumerate(np.linspace(0, 6.283, 17)[:-1])]
    # the parasol
    J("par", slab([(r * Q * math.cos(t), r * Q * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 73)[:-1] for r in (100 * (1 + 0.09 * math.cos(6 * t)),)], np.array(at(560, 106)), unit(*DX), N, 0.016), "tail", PLUM, "cloth"); J("par2", lathe(np.array(at(560, 122)), UP, [(0, -10 * Q), (30 * Q, -8 * Q), (62 * Q, -2 * Q), (84 * Q, 8 * Q), (84 * Q, 12 * Q), (0, 12 * Q)], seg=40), "tail", UMBER, "cloth"); [J(f"pr{i}", lathe(np.array(at(560, 122 + 4 * i)), UP, [(0, -2 * Q), (r * Q, -2 * Q), (r * Q, 6 * Q), (0, 6 * Q)], seg=36), "tail", c, "cloth") for i, (r, c) in enumerate(((74, "#7A4650"), (58, UMBER), (44, "#7A4650"), (28, UMBER)))]
    # the marksman
    SP("bd", [(490, 88, 0.0), (530, 82, 0.0), (566, 66, 0.0), (586, 50, 0.0)], [7, 12, 14, 11], "body", SKY); [SP(f"lg{s}", [(500, 88, z), (470, 92, z * 1.6), (476, 98, z * 2)], [8, 7, 4], "leg" + s, SKY) for s, z in (("L", 0.014), ("R", -0.014))]; EL("hd", 594, 42, 0.0, 22, 17, 17, "head", SKY); SP("sn", [(604, 46, 0.0), (624, 50, 0.0)], [11, 5], "head", SKY); SP("cr", [(590, 34, 0.0), (572, 24, 0.0), (566, 14, 0.0)], [12, 11, 2], "head", GOLD); SP("cr2", [(584, 46, 0.0), (568, 48, 0.0), (560, 40, 0.0)], [9, 7, 1.5], "head", GOLD)
    SP("aR", [(576, 66, 0.012), (612, 66, 0.022), (640, 50, 0.018)], [7, 6, 6], "armR", SKY); SP("gun", [(630, 48, 0.018), (680, 45, 0.018), (716, 41, 0.018)], [7, 5, 4], "armR", SKY); H_("gt", [(708, 28, 0.018), (736, 42, 0.018), (712, 52, 0.018), (716, 41, 0.010), (716, 41, 0.028)], "armR", NAVY); SP("aL", [(572, 68, -0.012), (606, 72, -0.020), (618, 90, -0.018)], [7, 6, 4], "armL", SKY)
    for i, (x, y, r, d) in enumerate(((474, 222, 15, 0.0), (480, 200, 12, 0.01), (500, 186, 9, 0.02), (520, 182, 6, 0.02), (606, 186, 20, 0.02), (636, 190, 15, 0.01), (660, 204, 11, 0.0), (674, 222, 6, 0.0), (596, 256, 12, 0.02), (574, 254, 7, 0.03))): EJ(f"cl{i}", x, y, d, r, r, r, "body", CLOUD, "glow", sub=3)
    EYE = [(-1.0, -0.5), (0.0, -0.8), (0.9, -0.3), (1.0, 0.7), (0.0, 0.6), (-0.8, 0.1)]; face([(602, 38, 0.0, N * 0.97 + E * 0.24)], (0.0062, 0.0058), EYE, iris("#F4E060", "#F4E060", INK, 0, 0, (0.5, 0.8), (0.25, 0.5)), SKY, lw=0.34, lift=0.006)


if __name__ == "__main__":
    inteleongmax(*args())
