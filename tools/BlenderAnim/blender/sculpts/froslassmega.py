# Mega Froslass sculpted again from nothing, from its two pictures: a snow lady on a bank of cloud, her gown running down to a
# violet train with a star of ice, sleeves like great wings, a red sash and horns of ice.
# Traced in its 3D picture's own pixels, 1120 to the side, each part with a depth toward the viewer.
#   blender --background --factory-startup --python sculpts/froslassmega.py -- <the export's Froslass-Mega.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, slab, ring_band, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
MAIN, ICE, ICEDK, VEIL, RED, REDDK, PUR, VIOLET, VIOLDK, CLOUD, YEL, INK = "#F1F4F6", "#C4E8F0", "#7CC6E6", "#A9BEC6", "#DC6250", "#A84438", "#4A2458", "#8E96E4", "#5E4CC6", "#D4F4F6", "#F2E244", "#17131A"
B = L_.Short(280, 549, 0.00180, 0.78); Q = B.q / 2; at = lambda x, y, d=0.0: B.at((1120 - x) / 2, y / 2, d); E = -unit(*B.E); DX = -np.array(B.E) * Q; N = B.N; UP = np.array([0, 0, 1.0]); KX = float(np.linalg.norm(DX))


def froslassmega(src, out_):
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
    def face(places, half, out, look, lid, lids=None, **kw): b.build(voxel=0.0066, smooth=4, band=0.003, wband=0.034); L_.eyes(b, k, B, [(at(x, y, d), n) for x, y, d, n in places], half, out, look, lid, **{**dict(rimwide=1.18, cut=(0.12, 0.35), shut=1.0, lw=0.26), **kw}); k.export(out_)
    def iris(white, col, pupil=INK, cx=0.0, cy=0.0, r=(0.46, 0.66), p=(0.18, 0.44)):
        def look(u_, v): c = np.tile(srgb(white), (len(u_), 1)); c[np.hypot((u_ - cx) / r[0], (v - cy) / r[1]) < 1] = srgb(col); c[np.hypot((u_ - cx) / p[0], (v - cy) / p[1]) < 1] = srgb(pupil); return c
        return look
    # the bank of cloud, the gown and its train
    [EL(f"puff{i}", x, y, d, r, r * 0.82, r * 0.9, "body", CLOUD, 0, 4) for i, (x, y, r, d) in enumerate(((298, 1024, 56, 0.040), (338, 972, 48, -0.010), (384, 930, 40, -0.040), (400, 1044, 62, 0.080), (490, 1048, 66, 0.100), (580, 1052, 62, 0.090), (664, 1034, 62, 0.060), (744, 1016, 62, 0.020), (780, 972, 40, -0.020), (600, 990, 90, 0.0), (460, 990, 80, 0.0), (690, 980, 70, -0.050), (560, 970, 80, -0.080)))]
    SP("gown", [(612, 262, 0.0), (636, 330, 0.0), (640, 420, 0.0), (636, 540, 0.0), (630, 680, 0.0), (622, 800, 0.0), (640, 900, 0.0)], [20, 38, 48, 54, 60, 68, 76], "body", MAIN, "skin", 34); SP("low", [(626, 730, 0.0), (612, 820, 0.006), (560, 890, 0.030), (470, 935, 0.050), (384, 962, 0.060)], [62, 74, 70, 50, 26], "body", VIOLET, "skin", 30); SP("lowR", [(640, 760, 0.0), (672, 860, 0.0), (712, 920, -0.004), (772, 948, -0.006)], [50, 44, 24, 3], "body", VIOLET, "skin")
    gn = ["gown", "low", "lowR"]; mark("blend", [(572, 700), (610, 664), (650, 668), (690, 704), (690, 760), (640, 800), (570, 780)], gn, "body", "#C0C4EC", 0.004); [mark(f"hem{i}", ribbon(L, w), gn, "body", c_, l_) for i, (L, w, c_, l_) in enumerate((([(664, 716), (660, 790), (644, 850), (590, 916), (510, 962), (420, 984), (364, 962)], 9, VIOLDK, 0.010), ([(668, 850), (640, 890), (596, 936), (516, 980), (430, 1000), (380, 990)], 6, ICEDK, 0.010), ([(668, 720), (676, 800), (700, 880), (766, 942)], 7, VIOLDK, 0.010)))]
    for i in range(6): a = math.radians(30 + 60 * i); c_, s_ = math.cos(a), math.sin(a); mark(f"star{i}", [(580 + 12 * c_, 832 + 12 * s_), (580 + 32 * c_ - 11 * s_, 832 + 32 * s_ + 11 * c_), (580 + 54 * c_, 832 + 54 * s_), (580 + 32 * c_ + 11 * s_, 832 + 32 * s_ - 11 * c_)], gn, "body", ICE if i % 2 else "#8CE0EC", 0.016, step=8.0)
    [mark(f"gem{i}", [(x, y - r * 1.8), (x + r, y), (x, y + r * 1.8), (x - r, y)], gn, "body", ICEDK, 0.012, step=8.0) for i, (x, y, r) in enumerate(((616, 730, 14), (596, 686, 5), (688, 660, 6), (490, 890, 11), (440, 916, 5)))]
    # the sash and its bow
    band("sash", 638, 378, 0.0, UP * 0.99 - DX / KX * 0.06, 52, 28, "body", RED); sheet("bow", [(596, 372), (520, 336), (500, 324), (498, 346), (514, 386), (552, 424), (596, 402)], -0.056, 0.030, REDDK, "body"); band("cuffg", 636, 416, 0.0, UP, 54, 8, "body", MAIN)
    # her head, the mask, the horns
    LIM("neck", [(610, 240, 0.0), (612, 280, 0.0)], [17, 20], "head"); EL("head", 622, 180, 0.020, 60, 70, 60, "head"); hd = ["head"]; mark("mask", [(594, 154), (632, 170), (643, 216), (602, 201)], hd, "head", PUR, 0.007, step=8.0); mark("mask2", [(648, 176), (662, 144), (675, 164), (664, 195)], hd, "head", PUR, 0.007, step=8.0); mark("grin", [(582, 211), (600, 226), (616, 213), (638, 242), (612, 249), (592, 238)], hd, "head", PUR, 0.007, step=8.0)
    for i, L in enumerate(([(632, 146, 0.050), (640, 96, 0.050), (651, 32, 0.046)], [(680, 148, 0.0), (712, 98, -0.010), (710, 40, -0.010)])): SP(f"horn{i}", L, [20, 14, 1.2], "head", ICEDK, "shell", 5)
    # the hood that falls into the near sleeve, the sleeve's lining, the hand
    LIM("hood", [(606, 150, -0.010), (560, 180, -0.020), (532, 250, -0.030), (506, 330, -0.030)], [58, 44, 26, 18], "head"); sheet("lining", [(560, 220), (590, 330), (586, 480), (560, 570), (500, 624), (450, 644), (408, 610), (420, 470), (480, 330)], -0.050, 0.014, VEIL, "armR")
    SP("slv", [(546, 230, 0.030), (516, 330, 0.060), (452, 430, 0.090), (360, 540, 0.110), (282, 660, 0.110), (244, 720, 0.100)], [16, 34, 72, 86, 70, 30], "armR", MAIN, "skin", 28); mark("slvi", [(420, 480), (396, 560), (420, 592), (330, 712), (252, 752), (214, 712), (232, 606), (300, 500), (350, 484), (372, 506), (390, 478)], ["slv"], "armR", ICE, 0.006, step=12.0, cut=3); [mark(f"vn{i}", ribbon(L, 2.6), ["slv", "slvi"], "armR", ICEDK, 0.010) for i, L in enumerate(([(330, 600), (270, 660), (222, 724)], [(298, 548), (254, 590), (228, 630)]))]
    LIM("wrR", [(500, 480, 0.100), (484, 540, 0.120)], [24, 18], "armR"); [SP(f"fgR{i}", [(462 + 14 * i, 538, 0.126), (460 + 16 * i, 566 - 3 * abs(i - 1), 0.130)], [7, 2], "armR", MAIN, "skin") for i in range(3)]
    # the far arm, a finger to her chin
    LIM("armL", [(660, 340, -0.020), (700, 330, 0.010), (696, 296, 0.030)], [18, 20, 15], "armL"); [SP(f"fgL{i}", [(690, 290 + 6 * i, 0.040), (644 + 10 * i, 262 + 18 * i, 0.050)], [8, 2], "armL", MAIN, "skin") for i in range(3)]; SP("slvL", [(696, 300, 0.020), (736, 380, 0.020), (784, 480, 0.020), (846, 570, 0.014), (906, 652, 0.010)], [18, 38, 40, 27, 2], "armL", MAIN, "skin"); mark("slvLi", [(760, 408), (786, 420), (850, 520), (904, 648), (850, 608), (768, 480)], ["slvL"], "armL", ICE, 0.006, cut=3)
    EYE = [(0.6, -0.35), (-0.2, -0.75), (-1.0, -0.65), (-0.6, 0.0), (0.2, 0.55), (1.0, 0.75)]; face([(617, 187, 0.0, N * 0.99 + E * 0.03)], (0.0135, 0.0125), EYE, iris(YEL, YEL, INK, 0, 0, (0.5, 0.5), (0.13, 0.5)), PUR, lw=0.36, lift=0.014)


if __name__ == "__main__":
    froslassmega(*args())
