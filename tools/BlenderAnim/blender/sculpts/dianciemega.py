# Mega Diancie sculpted again from nothing, from its two pictures: a princess of pink crystal, a cut stone for a crown, a
# white bodice with gold at the hips, skirts of long diamonds over a pale bell, a pale veil down both sides to the ground
# and small stones afloat about her.
#   blender --background --factory-startup --python sculpts/dianciemega.py -- <the export's Diancie-Mega.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
MAIN, WHITE, SHADE, GOLD, GOLDDK, PINK, PINKLT, PINKDK, VEIL, VEILDK, RED, INK = "#6E6C86", "#F8F8FC", "#D4D4E2", "#EAD27C", "#B89C48", "#F2A0D4", "#FBD2EC", "#D26CA8", "#E4E8F2", "#C2C8DA", "#DC2838", "#241C2C"
B = L_.Short(280, 552, 0.0016, 0.92); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0]); stone = sibling("calyrex").stone


def dianciemega(src, out):
    k = Kit(src, coat="fur"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=MAIN: b.add(n, s, c, bone); T = lambda L, R, sg=28: tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=9); J = lambda n, s, bone, c, m="skin": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    X = lambda P: B.back(P)[0]; P2 = lambda O, soft=1.2: (lambda P: smoothstep(soft, -soft, U.apart(X(P), O)))
    def plate(n, O, z, bone, col, th=0.012, m="metal", lean=None):
        """A plate in the picture's plane, thick in its middle; z a depth, or a rule of X and Y."""
        O = np.array(O, float); c = O.mean(0); d = z if callable(z) else (lambda x, y: z); R = []
        for f, e in ((1.0, 0.0022), (0.55, th)):
            for x, y in c + (O - c) * f: R += [np.array(at(x, y, d(x, y))) + N * e, np.array(at(x, y, d(x, y))) - N * e]
        J(n, hull(R, merge=4), bone, col, m)
    def tuft(n, x, y, u, v, d, r, bone, col, e=0.0): J(n, T([(x, y, d), ((x + u) / 2 + 2, (y + v) / 2, d + 0.010 + e / 2), (u, v, d + e)], [r, r * 0.72, 0.9], 13), bone, col, "fur")
    def flat(n, L, R, bone, col, f=0.35, m="metal", sg=18):
        P = [at(*p) for p in L]; S = np.array(C.spline(P, per=14)); V, F = tube(P, [r * Q for r in R], seg=sg, per=9); V = np.array(V); i = np.argmin(((V[:, None] - S[None]) ** 2).sum(2), 1); o = (V - S[i]) @ N; J(n, (V - np.outer(o * (1 - f), N), F), bone, col, m)
    LIM = lambda n, L, R, bone, c=None, sg=26: A(n, T(L, R, sg), bone, *(() if c is None else (c,)))
    saw = lambda P, w=12, p=20, i=0: w * np.abs(((X(P)[:, i] / p) % 1) * 2 - 1); front = lambda f, z=0.0: (lambda P: f(P) * (P @ N > z)); above = lambda y, k=0.0, x0=0.0, soft=1.5: (lambda P: smoothstep(soft, -soft, X(P)[:, 1] - y - k * (X(P)[:, 0] - x0) - saw(P)))
    rk = lambda n, P, bone, base=PINK, m=2: stone(b, n, P, bone, base, "#FDE4F4", PINKDK, m, "metal"); C0 = np.array(at(280, 0, 0.0)); rad = lambda a: E * math.cos(a) + N * math.sin(a); pt = lambda a, r, y: C0 + rad(a) * r * Q - UP * y * Q
    A("head", ell(at(280, 84, 0.0), (39 * Q, 36 * Q, 33 * Q), sub=5), "head"); LIM("neck", [(280, 112, 0.0), (280, 136, 0.0)], [9, 12], "body"); LIM("bodice", [(280, 136, 0.0), (280, 164, 0.0), (280, 190, 0.0)], [17, 19, 26], "body", WHITE)
    # the crown: a great cut stone, four points and two long drops
    rk("crown", [pt(a, r, y) for r, y, n_ in ((44, 62, 12), (53, 42, 12), (42, 18, 10), (22, 6, 8)) for a in np.linspace(0, 2 * math.pi, n_ + 1)[:-1]], "head", PINKLT, 3); [rk(f"facet{i}", [np.array(at(280 + x, 40 + y, 0.078 + z)) for x, y, z in ((-14, 0, 0.004), (14, 0, 0.004), (0, -14, 0.0), (0, 14, 0.006), (0, 0, 0.012))], "head", PINK, 1) for i in range(1)]
    for i, (x, y, u, v, d) in enumerate(((236, 52, 208, 28, 0.0), (324, 52, 352, 28, 0.0), (248, 34, 232, 4, 0.0), (312, 34, 328, 4, 0.0), (264, 44, 262, 18, -0.050), (296, 44, 298, 18, -0.050))): a, z = np.array(at(x, y, d)), np.array(at(u, v, d * 1.5)); d_ = unit(*(z - a)); s = unit(*np.cross(d_, N)); rk(f"spike{i}", [a + (s * math.cos(t) + N * math.sin(t)) * 14 * Q for t in np.linspace(0, 2 * math.pi, 6)[:-1]] + [(a + z) / 2 + (s * math.cos(t) + N * math.sin(t)) * 13 * Q for t in np.linspace(0.4, 2 * math.pi + 0.4, 6)[:-1]] + [z], "head")
    for i, s in enumerate((1, -1)): a, z = np.array(at(280 + 40 * s, 70, 0.034)), np.array(at(280 + 62 * s, 152, 0.040)); d_ = unit(*(z - a)); t_ = unit(*np.cross(d_, N)); rk(f"drop{i}", [a + (t_ * math.cos(t) + N * math.sin(t)) * 7 * Q for t in np.linspace(0, 2 * math.pi, 6)[:-1]] + [z - d_ * 24 * Q + (t_ * math.cos(t) + N * math.sin(t)) * 15 * Q for t in np.linspace(0, 2 * math.pi, 6)[:-1]] + [z], "head", PINKLT); J(f"earb{i}", ell(at(280 + 42 * s, 84, -0.010), (12 * Q, 9 * Q, 16 * Q), sub=3), "head", MAIN)
    # gold at throat and hips, the thin arms
    for i, s in enumerate((1, -1)): J(f"collar{i}", ell(at(280 + 15 * s, 124, 0.018), (12 * Q, 12 * Q, 15 * Q), sub=4), "body", GOLD, "metal"); flat(f"hip{i}", [(280 + 30 * s, 150, 0.018), (280 + 38 * s, 176, 0.030), (280 + 22 * s, 194, 0.050)], [3, 15, 5], "body", GOLD, 0.7); LIM(f"arm{'RL'[i]}", [(280 + 16 * s, 136, 0.0), (280 + 48 * s, 152, 0.012), (280 + 92 * s, 168, 0.026), (280 + 106 * s, 174, 0.030)], [7, 5.5, 6, 3], f"arm{'RL'[i]}", MAIN, 14)
    rk("heart", [np.array(at(280 + x, 136 + y, 0.040 + z)) for x, y, z in ((-9, -4, 0), (9, -4, 0), (0, 14, 0), (0, -8, 0.0), (0, 0, 0.012))], "body", PINK, 1)
    # skirts: a white scalloped cape, a gold band, a fan of diamonds, a pale bell, long diamonds under it
    n = 48; prof = [(14, 178), (46, 190), (88, 206), (112, 222), (106, 226), (60, 216), (20, 206)]; V = [pt(a, r * (1 + (0.045 * math.cos(12 * a) if 1 < j < 5 else 0)), y) for j, (r, y) in enumerate(prof) for a in np.linspace(0, 2 * math.pi, n + 1)[:-1]]; F = [[i * n + j, i * n + (j + 1) % n, ((i + 1) % 7) * n + (j + 1) % n, ((i + 1) % 7) * n + j] for i in range(7) for j in range(n)]; J("cape", (np.array(V), F), "body", WHITE, "cloth")
    J("band", lathe(pt(0, 0, 250), UP, [(0, 0), (56 * Q, 0), (62 * Q, 16 * Q), (56 * Q, 34 * Q), (0, 34 * Q)], seg=40), "body", GOLD, "metal"); A("bell", ell(at(280, 316, 0.0), (92 * Q, 86 * Q, 62 * Q), sub=5), "body", VEIL); LIM("stem", [(280, 180, 0.0), (280, 300, 0.0)], [28, 50], "body", WHITE)
    def gem(n_, a, r0, y0, r1, y1, w, k_=0.72, base=PINK): p, z = pt(a, r0, y0), pt(a, r1, y1); d_ = unit(*(z - p)); s = unit(*np.cross(UP, rad(a))); f = np.cross(d_, s); q_ = p + (z - p) * k_; rk(n_, [p + (s * x * 0.55 + f * h * 0.6) * w * Q for x, h in ((1, 0.35), (1, -0.35), (0, 0.7), (0, -0.7), (-1, 0.35), (-1, -0.35))] + [q_ + (s * x + f * h) * w * Q for x, h in ((1, 0.3), (1, -0.3), (0, 0.72), (0, -0.72), (-1, 0.3), (-1, -0.3))] + [z], "body", base)
    for i in range(10): a = 2 * math.pi * i / 10; gem(f"fan{i}", a, 50, 232, 172 if i % 2 == 0 else 150, 336 if i % 2 == 0 else 312, 21, 0.80, (PINK, PINKLT)[i % 2])
    for i in range(12): a = 2 * math.pi * i / 12 + 0.26; gem(f"low{i}", a, 58, 344, 92 + 8 * (i % 2), 424 + 14 * (i % 2), 23, 0.74, (PINKLT, PINK)[i % 2])
    for i in range(7): a = 2 * math.pi * i / 7 + 0.5; gem(f"inn{i}", a, 26, 350, 40, 470, 23, 0.76, (PINK, PINKLT)[i % 2])
    gem("mid", math.pi / 2, 4, 360, 4, 492, 28, 0.78, PINK)
    for i, (x, y, d, r) in enumerate(((220, 176, 0.050, 8), (340, 176, 0.050, 8), (166, 424, 0.090, 9), (394, 424, 0.090, 9), (212, 462, 0.120, 10), (348, 462, 0.120, 10), (280, 516, 0.030, 13), (250, 492, -0.110, 9), (330, 486, -0.110, 9), (28, 484, 0.0, 9), (86, 494, 0.0, 9), (474, 494, 0.0, 9), (532, 484, 0.0, 9))): o = np.array(at(x, y, d)); rk(f"mote{i}", [o + UP * 2.0 * r * Q, o - UP * 2.0 * r * Q] + [o + rad(t) * r * Q for t in np.linspace(0, 2 * math.pi, 5)[:-1]], "body", PINK, 1)
    # the veil
    for i, s in enumerate((1, -1)):
        L = [(280 + 34 * s, 70, -0.036), (280 + 82 * s, 130, -0.050), (280 + 146 * s, 196, -0.046), (280 + 210 * s, 280, -0.034), (280 + 206 * s, 360, -0.030), (280 + 222 * s, 452, -0.026)]; w = [10, 40, 52, 48, 36, 40]; S_ = np.array(C.spline([(x, y, 0) for x, y, _ in L], per=9))[:, :2]; D_ = np.interp(np.linspace(0, 5, len(S_)), range(6), [p[2] for p in L]); W_ = np.interp(np.linspace(0, 5, len(S_)), range(6), w); t_ = np.gradient(S_, axis=0); t_ /= np.linalg.norm(t_, axis=1)[:, None]; n_ = np.stack([-t_[:, 1], t_[:, 0]], 1); m = 9; V = []; FF = []
        for j in range(len(S_)):
            for e in (1, -1):
                for q_ in range(m): f = -1 + 2 * q_ / (m - 1); p = S_[j] + n_[j] * W_[j] * f + (t_[j] * 34 * abs(f) if j == len(S_) - 1 else 0); V.append(np.array(at(p[0], p[1], D_[j] + 0.012 * math.sin(f * 2.6 + j * 0.16))) + N * 0.0032 * e)
        idx = lambda j, e, q_: (j * 2 + e) * m + q_
        for j in range(len(S_) - 1):
            for q_ in range(m - 1): FF += [[idx(j, 0, q_), idx(j, 0, q_ + 1), idx(j + 1, 0, q_ + 1), idx(j + 1, 0, q_)], [idx(j, 1, q_ + 1), idx(j, 1, q_), idx(j + 1, 1, q_), idx(j + 1, 1, q_ + 1)]]
            for q_, o in ((0, 1), (m - 1, 0)): f4 = [idx(j, 0, q_), idx(j + 1, 0, q_), idx(j + 1, 1, q_), idx(j, 1, q_)]; FF.append(f4 if o else f4[::-1])
        for j, o in ((0, 1), (len(S_) - 1, 0)):
            for q_ in range(m - 1): f4 = [idx(j, 0, q_), idx(j, 1, q_), idx(j, 1, q_ + 1), idx(j, 0, q_ + 1)]; FF.append(f4 if not o else f4[::-1])
        J(f"veil{i}", (np.array(V), FF), "head", VEIL, "cloth")
    b.paint(lambda P: 0.5 * smoothstep(326, 372, X(P)[:, 1]), "#E8C8E4", on=["bell"]); J("smile", T([(270, 103, 0.056), (280, 107, 0.060), (290, 103, 0.056)], [0.7, 1.4, 0.7], 8), "head", INK)
    b.build(voxel=0.0062, smooth=4, band=0.003, wband=0.03)
    EYE = [(math.cos(t), math.sin(t)) for t in np.linspace(0, 2 * math.pi, 25)[:-1]]
    def look(u, v):
        c = np.tile(srgb(RED), (len(u), 1)); c[np.hypot(u / 0.62, v / 0.72) < 1] = srgb("#F28A9C"); c[np.hypot(u / 0.30, (v + 0.05) / 0.52) < 1] = srgb("#5E0E1C"); c[np.hypot(u + 0.2, v - 0.42) < 0.22] = srgb(WHITE); return c
    L_.eyes(b, k, B, [(at(296, 88, 0.0), N * 0.90 + E * 0.42), (at(264, 88, 0.0), N * 0.90 - E * 0.42)], (0.0165, 0.0235), EYE, look, MAIN, rimwide=1.18, cut=(0.1, 0.5), shut=1.0, lw=0.26); k.export(out)


if __name__ == "__main__":
    dianciemega(*args())
