# Mega Sceptile sculpted again from nothing, from its two pictures: a slim forest dragon whose tail is a feathered missile
# with a red head, ringed in red, round seeds up its back beside a red stripe, leaf blades at the shoulders and forearms.
#   blender --background --factory-startup --python sculpts/sceptilemega.py -- <the export's Sceptile-Mega.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
MAIN, GREENLT, GREENDK, LEAF, LEAFDK, RED, YEL, ORANGE, INK = "#66C04A", "#92DC74", "#3E8A34", "#3C7E2C", "#285A20", "#E2402E", "#F6E04A", "#F48A28", "#17131A"
B = L_.Short(290, 548, 0.0021, 0.70); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def sceptilemega(src, out):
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
    LIM("hips", [(436, 440, 0.0), (434, 408, 0.0)], [58, 47], "body"); LIM("trunk", [(434, 410, 0.0), (436, 372, 0.0), (434, 336, 0.0)], [47, 42, 31], "body"); LIM("neck", [(434, 336, 0.0), (434, 300, 0.0), (424, 272, 0.006)], [30, 21, 21], "head"); A("head", ell(at(414, 262, 0.012), (29 * Q, 26 * Q, 24 * Q), sub=5), "head"); LIM("snout", [(404, 270, 0.024), (390, 282, 0.040), (380, 292, 0.050)], [18, 12, 5], "head"); LIM("jaw", [(410, 278, 0.022), (400, 290, 0.032)], [13, 8], "head", RED)
    for s in (1, -1): flat(f"crest{s}", [(416, 248, 0.016 * s + 0.006), (412, 224, 0.026 * s), (418, 194 + 8 * (s < 0), 0.030 * s)], [16, 15, 0.9], "head", MAIN, 0.4, "leaf"); flat(f"crestb{s}", [(426, 256, 0.018 * s), (442, 236, 0.026 * s), (446, 212, 0.028 * s)], [15, 13, 0.9], "head", MAIN, 0.4, "leaf")
    # legs, long toes
    for t, L, R, bn, f in (("N", [(476, 440, 0.050), (512, 462, 0.080), (504, 496, 0.080), (512, 524, 0.080)], [48, 38, 21, 16], "legR", (508, 538)), ("F", [(404, 446, 0.020), (374, 474, 0.050), (372, 500, 0.056), (358, 522, 0.060)], [44, 32, 20, 16], "legL", (346, 536))): LIM("limb" + t, L, R, bn); x, y, d = L[-1]; [A(f"toe{t}{i}", T([(x, y, d), (f[0] + 12 * i, f[1], d + 0.028), (f[0] - 6 + 17 * i, f[1] + 5, d + 0.050)], [15, 9, 4], 14), bn) for i in (-1, 0, 1)]
    # the tail: ringed, then a great feather and its red head
    LIM("tail", [(426, 446, 0.040), (380, 470, 0.080), (320, 480, 0.110), (262, 474, 0.120)], [38, 28, 21, 18], "tail"); a, z = np.array(at(270, 476, 0.120)), np.array(at(96, 398, 0.100)); d = unit(*(z - a)); ln = np.linalg.norm(z - a); s = unit(*np.cross(N, d)); s = s if s @ UP > 0 else -s; J("rib", tube([a, (a + z) / 2, z], [15 * Q, 13 * Q, 13 * Q], seg=18, per=6), "tail", LEAFDK, "leaf")
    for i in range(12):
        f = 0.02 + 0.90 * i / 11; p = a + (z - a) * f; w = (92, 100, 104, 104, 100, 94, 88, 80, 72, 64, 56, 48)[i]; low = 0.70
        for e in (1, -1):
            for h in (1, -1): q_ = p + (s * e * w * (0.92 if e > 0 else low) - d * w * 0.42 + N * h * w * 0.20) * Q; J(f"frond{i}{e}{h}", hull([p + d * 19 * Q, p - d * 19 * Q, p + N * 5 * Q, p - N * 5 * Q, (p + q_) / 2 + d * 23 * Q, (p + q_) / 2 - d * 18 * Q, (p + q_) / 2 + N * 3.5 * Q, (p + q_) / 2 - N * 3.5 * Q, q_], merge=3), "tail", LEAF if (e > 0) == (h > 0) else LEAFDK, "leaf")
    J("missile", lathe(z - d * 26 * Q, d, [(0, 10 * Q), (12 * Q, 12 * Q), (40 * Q, 0), (34 * Q, 22 * Q), (18 * Q, 66 * Q), (0, 112 * Q)], seg=6), "tail", RED, "shell")
    # seeds up the back, two by two, a red stripe between
    for i, (y, c_, r) in enumerate(((326, YEL, 16), (366, YEL, 17), (410, YEL, 17), (446, ORANGE, 17))):
        for e in (1, -1): J(f"seed{i}{e}", ell(at(434 + 23 * e, y, -(0.052, 0.076, 0.088, 0.096)[i]), (r * Q,) * 3, sub=4), "body", c_, "shell"); J(f"seedf{i}{e}", ell(at(434 + (30, 40, 46, 52)[i] * e, y - 6, 0.012), (r * 0.94 * Q,) * 3, sub=4), "body", c_, "shell") if i < 3 else None
    for i, (x, y, z_) in enumerate(((372, 446, 0.110), (346, 452, 0.128), (334, 466, 0.140))): J(f"seedt{i}", ell(at(x, y, z_), (15 * Q,) * 3, sub=4), "tail", ORANGE if i == 0 else RED, "shell")
    # leaves at the shoulders, bladed arms
    for i, (u_, v, d_) in enumerate(((354, 292, 0.0), (380, 372, 0.02), (544, 306, 0.0), (500, 372, -0.02), (372, 320, -0.05), (522, 336, -0.05))): a_, z_ = np.array(at(430 + (16 if u_ > 434 else -16), 346, d_ * 0.4)), np.array(at(u_, v, d_)); J(f"leaf{i}", hull([a_, a_ * 0.5 + z_ * 0.5 + UP * 13 * Q, a_ * 0.5 + z_ * 0.5 - UP * 13 * Q, a_ * 0.5 + z_ * 0.5 + N * 6 * Q, a_ * 0.5 + z_ * 0.5 - N * 6 * Q, z_, a_ - UP * 9 * Q], merge=2), "body", LEAF if i % 2 else LEAFDK, "leaf")
    LIM("armL", [(410, 356, 0.020), (390, 384, 0.050), (366, 372, 0.074), (346, 372, 0.086)], [17, 13, 11, 10], "armL"); LIM("armR", [(460, 356, 0.0), (492, 386, 0.010), (522, 400, 0.020), (532, 404, 0.022)], [17, 13, 11, 10], "armR")
    for bn, c, FG in (("armL", (346, 372, 0.086), ((330, 384, 0.094), (330, 370, 0.102), (338, 392, 0.100))), ("armR", (532, 404, 0.022), ((548, 398, 0.030), (546, 412, 0.036), (536, 418, 0.036)))): [A(f"fing{bn}{i}", T([c, tuple((np.array(c) + np.array(e)) / 2), e], [8, 6.5, 3], 12), bn) for i, e in enumerate(FG)]
    for i, (bn, L) in enumerate((("armL", [(372, 368, 0.078), (346, 348, 0.086), (322, 332, 0.090), (300, 318, 0.092)]), ("armL", [(376, 380, 0.072), (350, 398, 0.080), (322, 402, 0.084)]), ("armR", [(516, 394, 0.018), (524, 356, 0.018), (534, 322, 0.016), (546, 294, 0.014)]), ("armR", [(522, 404, 0.018), (532, 438, 0.018), (544, 470, 0.018)]))): flat(f"blade{i}", L, [5, 10, 9, 0.9][: len(L) - 1] + [0.9], bn, MAIN, 0.35, "leaf"); flat(f"bladet{i}", [L[-2], tuple((np.array(L[-2]) + np.array(L[-1])) / 2), L[-1]], [9.6, 8, 1.0], bn, RED, 0.42, "leaf") if len(L) == 4 else None
    X2 = lambda P: X(P); [b.paint(lambda P, x0=x0, x1=x1: smoothstep(-1.4, 1.4, X2(P)[:, 0] - x0) * smoothstep(1.4, -1.4, X2(P)[:, 0] - x1), RED, on=["tail"]) for x0, x1 in ((250, 292), (330, 366), (398, 470))]; b.paint(lambda P: smoothstep(1.3, -1.3, np.abs(X(P)[:, 0] - 434) - 7) * (P @ N < -0.01) * (X(P)[:, 1] > 290), RED, on=["trunk", "hips", "neck"]); b.paint(front(lambda P: smoothstep(1.4, -1.4, np.abs(X(P)[:, 1] - 412) - 14), 0.0), RED, on=["trunk", "hips"]); b.paint(front(P2([(396, 262), (416, 250), (424, 262), (410, 272)]), 0.0), RED, on=["head"])
    b.build(voxel=0.0070, smooth=4, band=0.003, wband=0.032)
    EYE = [(-1.0, -0.5), (-0.3, 0.1), (0.5, 0.6), (1.0, 0.85), (0.9, 0.0), (0.4, -0.6), (-0.4, -0.75)]
    def look(u, v):
        c = np.tile(srgb(YEL), (len(u), 1)); c[np.hypot((u + 0.02) / 0.2, (v + 0.02) / 0.6) < 1] = srgb(INK); return c
    L_.eyes(b, k, B, [(at(414, 262, 0.012), N * 0.92 + E * 0.22), (at(410, 262, 0.012), N * 0.50 - E * 0.86)], (0.0255, 0.019), EYE, look, RED, rimwide=1.18, cut=(0.12, 0.35), shut=1.0, lw=0.26); k.export(out)


if __name__ == "__main__":
    sceptilemega(*args())
