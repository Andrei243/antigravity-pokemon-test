# Mega Blastoise sculpted again from nothing, from its two pictures: a great turtle under one huge cannon, a white fur
# collar round its brown shell and a smaller cannon mounted on each forearm.
#   blender --background --factory-startup --python sculpts/blastoisemega.py -- <the export's Blastoise-Mega.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
MAIN, BLUELT, BLUEDK, CREAM, CREAMDK, BROWN, BROWNLT, BROWNDK, STEEL, STEELDK, BLACK, WHITE, RED, MOUTH, INK = "#5AA8E0", "#8CC8F0", "#3676AC", "#EFE29C", "#C6B468", "#93603A", "#B07C50", "#66402A", "#E2E6EA", "#A4AAB2", "#2A2C30", "#F8F8F8", "#D83038", "#C04858", "#17131A"
B = L_.Short(290, 548, 0.0017, 0.88); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def blastoisemega(src, out):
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
    F_ = unit(*(N * 0.74 - E * 0.66)); u = unit(*np.cross(UP, F_)); u = u if u @ E > 0 else -u; o = np.array(at(290, 350, 0.0)); bp = lambda x, y, z: o + (u * x + UP * y + F_ * z) * Q
    A("belly", ell(bp(0, -6, 18), (104 * Q, 104 * Q, 104 * Q), sub=5), "body", CREAM); J("shell", ell(bp(0, 40, -58), (128 * Q, 118 * Q, 138 * Q), sub=5), "body", BROWN, "shell"); from sculptkit import loop
    J("collar", loop([bp(122 * math.cos(t), 26 + 124 * math.sin(t), -14 + 12 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 41)[:-1]], 21 * Q, seg=18, per=1), "body", WHITE, "fur"); [J(f"plate{i}", loop([bp(r * math.cos(t), 44 + r * 1.06 * math.sin(t), -58 - math.sqrt(max(0.0, 1 - (r / 128) ** 2)) * 119) for t in np.linspace(0, 2 * math.pi, 7)[:-1]], 3.2 * Q, seg=8, per=6), "body", BROWNDK, "shell") for i, r in enumerate((52, 96))]
    for i in range(6): t = 2 * math.pi * i / 6; h = lambda r: -58 - math.sqrt(max(0.0, 1 - (r / 128) ** 2)) * 119; J(f"seam{i}", tube([bp(r * math.cos(t), 44 + r * 1.06 * math.sin(t), h(r)) for r in (52, 74, 96, 114)], [3.2 * Q] * 4, seg=8, per=4), "body", BROWNDK, "shell")
    # the great cannon over the shoulders
    a, z = np.array(at(396, 184, -0.060)), np.array(at(114, 130, 0.120)); d = unit(*(z - a)); ln = np.linalg.norm(z - a); J("cannon", lathe(a, d, [(0, 0), (34 * Q, 0), (36 * Q, ln * 0.30), (50 * Q, ln * 0.34), (52 * Q, ln * 0.62), (54 * Q, ln - 8 * Q), (51 * Q, ln), (39 * Q, ln), (37 * Q, ln - 8 * Q), (35 * Q, ln - 60 * Q), (0, ln - 60 * Q)], seg=48), "body", STEEL, "metal"); J("bore", lathe(a + d * (ln - 62 * Q), d, [(0, 0), (35.5 * Q, 0), (35.5 * Q, 8 * Q), (0, 8 * Q)], seg=36), "body", BLACK, "metal"); J("bandc", lathe(a + d * ln * 0.30, d, [(0, 0), (41 * Q, 0), (41 * Q, 14 * Q), (0, 14 * Q)], seg=40), "body", BLACK, "metal")
    J("mount", hull([np.array(at(*p)) for p in ((352, 160, 0.020), (440, 156, -0.060), (440, 156, -0.160), (352, 160, -0.110), (340, 236, 0.050), (452, 250, -0.030), (456, 250, -0.170), (344, 236, -0.140), (396, 136, -0.070))], merge=5), "body", BROWN, "shell")
    # the head
    hc = bp(-14, 72, 96); H = lambda x, y, z_: hc + (u * x + UP * y + F_ * z_) * Q; LIMH = lambda n, L, R, c=MAIN: A(n, tube([H(*p) for p in L], [r * Q for r in R], seg=26, per=8), "head", c)
    LIMH("neck", [(0, -30, -60), (0, -6, -14)], [62, 50]); A("head", ell(H(0, 0, 0), (52 * Q, 52 * Q, 44 * Q), sub=5), "head"); LIMH("snout", [(0, 0, 22), (0, -4, 52), (0, -6, 66)], [38, 30, 20]); LIMH("jaw", [(0, -40, 0), (0, -50, 30), (0, -50, 48)], [36, 28, 17], CREAM); b.add("maw", ell(H(0, -30, 50), (27 * Q, 27 * Q, 15 * Q), rot=(0, 0, math.degrees(math.atan2(F_[0], -F_[1]))), sub=4), MOUTH, "head", carve=True)
    for s in (1, -1): J(f"brow{s}", tube([H(8 * s, 16, 58), H(28 * s, 22, 42), H(52 * s, 34, 10), H(66 * s, 44, -20)], [5 * Q, 11 * Q, 13 * Q, 1 * Q], seg=16, per=7), "head", MAIN, "scales"); J(f"ear{s}", tube([H(48 * s, 14, -8), H(66 * s, 24, -20), H(78 * s, 38, -36)], [14 * Q, 11 * Q, 1 * Q], seg=16, per=6), "head", MAIN, "scales"); J(f"nostril{s}", ell(H(9 * s, 6, 80), (3.5 * Q,) * 3, sub=3), "head", BLUEDK); J(f"fang{s}", tube([H(17 * s, -17, 64), H(17.5 * s, -28, 64)], [4.5 * Q, 0.8 * Q], seg=10, per=4), "head", WHITE, "shell")
    # arms, a cannon on each
    for s, bn, L, tip in ((1, "armR", [(80, 26, 30), (126, 0, 66), (120, -8, 124), (112, -4, 146)], (110, -4, 168)), (-1, "armL", [(-80, 26, 26), (-136, 4, 56), (-150, -8, 108), (-148, -8, 130)], (-146, -8, 152))):
        P = [bp(*p) for p in L]; A("arm" + bn, tube(P, [36 * Q, 34 * Q, 34 * Q, 33 * Q], seg=26, per=8), bn); f = unit(*(np.array(bp(*tip)) - P[-1])); c = P[2]; J("cuff" + bn, lathe(c + f * 10 * Q, f, [(0, 0), (37 * Q, 0), (41 * Q, 8 * Q), (37 * Q, 16 * Q), (0, 16 * Q)], seg=32), bn, WHITE, "fur")
        [J(f"claw{bn}{i}", tube([P[-1] + (u * x + UP * y) * Q + f * 22 * Q, P[-1] + (u * x + UP * y) * 1.15 * Q + f * 36 * Q, P[-1] + (u * x + UP * (y - 8)) * 1.2 * Q + f * 50 * Q], [11 * Q, 10 * Q, 1.5 * Q], seg=16, per=6), bn, WHITE, "shell") for i, (x, y) in enumerate(((-18, 14), (2, 20), (20, 10)))]
        g_ = c + u * s * 30 * Q + UP * 22 * Q - f * 6 * Q; J("guard" + bn, ell(g_ - f * 16 * Q, (44 * Q, 44 * Q, 40 * Q), sub=4), bn, BROWN, "shell"); J("gun" + bn, lathe(g_ - f * 10 * Q + UP * 12 * Q, f, [(0, 0), (20 * Q, 0), (21 * Q, 84 * Q), (14 * Q, 84 * Q), (13 * Q, 62 * Q), (0, 62 * Q)], seg=32), bn, STEEL, "metal"); J("gunb" + bn, lathe(g_ + f * 34 * Q + UP * 12 * Q, f, [(0, 0), (22.5 * Q, 0), (22.5 * Q, 8 * Q), (0, 8 * Q)], seg=28), bn, BLACK, "metal"); J("gunh" + bn, lathe(g_ + f * 51 * Q + UP * 12 * Q, f, [(0, 0), (13.5 * Q, 0), (13.5 * Q, 3 * Q), (0, 3 * Q)], seg=24), bn, BLACK, "metal")
    for s, bn in ((1, "legR"), (-1, "legL")):
        A("leg" + bn, tube([bp(66 * s, -70, 0), bp(88 * s, -118, 14), bp(90 * s, -166, 18)], [60 * Q, 50 * Q, 42 * Q], seg=28, per=8), bn); A("foot" + bn, ell(bp(92 * s, -176, 34), (44 * Q, 46 * Q, 20 * Q), sub=4), bn); [J(f"toe{bn}{i}", tube([bp((92 + 26 * i) * s, -178, 68 - 8 * abs(i)), bp((92 + 30 * i) * s, -183, 88 - 10 * abs(i)), bp((92 + 32 * i) * s, -194, 100 - 12 * abs(i))], [14 * Q, 13 * Q, 2 * Q], seg=16, per=6), bn, WHITE, "shell") for i in (-1, 0, 1)]
    A("tail", tube([bp(0, -100, -110), bp(0, -124, -160), bp(0, -126, -208)], [34 * Q, 24 * Q, 3 * Q], seg=22, per=8), "tail"); bh = lambda P: (P - o) @ UP / Q
    b.paint(lambda P: 0.8 * smoothstep(2.6, 1.2, np.min([np.abs(bh(P) - y + 0.0016 * ((P - o) @ u / Q) ** 2) for y in (24, -26, -70)], axis=0)) * ((P - o) @ F_ > 0), CREAMDK, on=["belly"]); b.paint(lambda P: 0.45 * smoothstep(0.02, -0.12, (P - o) @ F_), BLUEDK, on=["leg", "arm", "tail"])
    b.build(voxel=0.0078, smooth=4, band=0.003, wband=0.036)
    EYE = [(-1.0, -0.45), (-0.3, 0.1), (0.5, 0.6), (1.0, 0.85), (0.9, 0.0), (0.4, -0.6), (-0.4, -0.75)]
    def look(u_, v):
        c = np.tile(srgb(WHITE), (len(u_), 1)); q = np.hypot((u_ + 0.05) / 0.42, (v + 0.02) / 0.58); c[q < 1] = srgb(RED); c[q < 0.45] = srgb(INK); return c
    L_.eyes(b, k, B, sorted([(H(24 * s, 8, 10), F_ * 0.90 + u * s * 0.44) for s in (1, -1)], key=lambda t: -(t[0] @ E)), (0.0285, 0.020), EYE, look, MAIN, rimwide=1.18, cut=(0.12, 0.35), shut=1.0, lw=0.24); k.export(out)


if __name__ == "__main__":
    blastoisemega(*args())
