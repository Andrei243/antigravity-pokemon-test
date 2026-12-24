# Gogoat (No. 673) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/gogoat.py -- <the export's Gogoat.glb> <out.glb>
# From its two pictures: a billy goat with a hedge on. A white mask of a face with a dark ring round a red eye, horns ridged and swept
# right back, a ruff of leaves down its whole front and along its spine to a sprig of a tail, a tan fleece ragged at the hem
# and white socks over red hooves. In the picture's pixels (560) on latias.py's shortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
LEAF, LEAFLT, LEAFDK, TAN, TANDK, BROWN, BROWNLT, HORN, HORNLT, HORNDK, WHITE, RED, REDDK, INK = "#3E9A66", "#78C492", "#24664A", "#C4AE8A", "#8E7A5A", "#94643A", "#B88A5C", "#6E6C70", "#94929A", "#454348", "#F4F2EE", "#DC5840", "#98341F", "#17131A"
B = L_.Short(290, 546, 0.0019, 0.86); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def shag(J, n, c, d, r, count, size, bone, colour, up=None, lift=0.35, flat=1.0, seed=0):
    """A ring of pointed tufts round c, lying along d (a direction) with their tips outward by lift."""
    d = unit(*d); s = unit(*np.cross(d, (0.3, 0.1, 1.0) if abs(d[2]) < 0.9 else (1.0, 0.2, 0.0))); t = np.cross(d, s); c = np.array(c); rs = np.random.RandomState(seed)
    for i in range(count):
        a = i * 2 * math.pi / count + 0.2 * rs.rand(); v = s * math.cos(a) + t * math.sin(a) * flat; w = size * (0.85 + 0.35 * rs.rand()); J(f"{n}{i}", tube([c + v * r * 0.75 - d * w * 0.5, c + v * r * (0.98 + lift * 0.25) + d * w * 0.25, c + v * r * (1 + lift * 0.6) + d * w], [w * 0.42, w * 0.32, 0.0014], seg=12, per=6), bone, colour, "fur")


def gogoat(src, out):
    k = Kit(src, coat="fur"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=TAN: b.add(n, s, c, bone); T = lambda L, R, sg=28: tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=9); J = lambda n, s, bone, c, m="skin": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    A("body", T([(250, 344, 0.0), (330, 354, 0.0), (410, 356, 0.0), (440, 350, 0.0)], [84, 84, 78, 66], 44)); A("neck", T([(256, 330, 0.0), (212, 270, 0.0), (182, 216, 0.0)], [78, 66, 48], 36), "head", LEAF); A("skull", ell(at(172, 198, 0.0), (52 * Q, 44 * Q, 46 * Q), sub=5), "head", BROWN); A("snout", T([(156, 204, 0.0), (120, 212, 0.0), (98, 218, 0.0)], [41, 30, 21], 30), "head", WHITE); J("nose", ell(at(84, 222, 0.0), (15 * Q, 18 * Q, 17 * Q), sub=4), "head", HORNDK, "skin")
    shag(J, "beard", at(134, 230, 0.0), -UP * 0.9 + E * 0.15, 30 * Q, 11, 0.058, "head", WHITE, lift=0.45, flat=1.3, seed=2); shag(J, "beardb", at(156, 236, 0.0), -UP * 0.9 + E * 0.15, 30 * Q, 9, 0.052, "head", WHITE, lift=0.5, seed=4)
    # the horns, ridged
    for t, P, d in (("R", [(124, 172), (146, 140), (196, 108), (250, 78), (300, 80), (334, 122), (362, 188)], [0.035, 0.055, 0.075, 0.09, 0.10, 0.105, 0.11]), ("L", [(112, 164), (126, 124), (160, 92), (200, 88), (232, 112), (256, 146), (278, 180)], [-0.035, -0.055, -0.075, -0.09, -0.10, -0.105, -0.11])):
        L = [(*p, z) for p, z in zip(P, d)]; R = [24, 23, 21, 19, 17, 12, 1]; V = tube([at(*p) for p in L], [r * Q for r in R], seg=28, per=9); J("horn" + t, V, "head", HORN, "shell")
        for i in (1, 2, 3, 4, 5):
            for e in (-0.06, 0.06):
                a, c = np.array(at(*L[i])), np.array(at(*L[i + 1])); p = a + (c - a) * (0.35 + e); v = unit(*(c - np.array(at(*L[i - 1])))); r = R[i] + (R[i + 1] - R[i]) * 0.35; q = np.array(at(*L[i])) ; J(f"ridge{t}{i}{e}", lathe(p - v * 1.2 * Q, v, [(0, 0), ((r + 2.2) * Q, 0), ((r + 2.2) * Q, 2.4 * Q), (0, 2.4 * Q)], seg=26), "head", HORNDK, "shell") if i in (1, 3) else None
    J("earR", T([(198, 186, 0.06), (224, 164, 0.09), (252, 152, 0.10)], [17, 20, 6], 20), "earR", BROWN, "fur"); J("earL", T([(198, 186, -0.06), (222, 166, -0.10), (246, 158, -0.12)], [17, 20, 6], 20), "earL", BROWN, "fur")
    # leaves: rings of them down the neck, along the back, the sprig
    def leaves(n, c, d, r, count, L, w, bone, seed, flat=1.0, col=LEAF):
        d = unit(*d); s = unit(*np.cross(d, UP * 0.3 + N)); t = np.cross(d, s); rs = np.random.RandomState(seed); c = np.array(c)
        for i in range(count):
            a = i * 2 * math.pi / count + 0.25 * rs.rand(); v = s * math.cos(a) + t * math.sin(a) * flat; g_ = np.cross(v, d); q = c + v * r * Q; e = unit(*(d + v * 0.42)); l = L * (0.85 + 0.3 * rs.rand()); P = [q - e * l * 0.35 * Q] + [q + e * l * f * Q + g_ * w * h * k_ * Q + v * 3 * Q for f, h in ((0.05, 0.75), (0.45, 1.0), (0.8, 0.6)) for k_ in (-1, 1)] + [q + e * l * 1.12 * Q] + [q + e * l * 0.4 * Q + v * 11 * Q, q + e * l * 0.4 * Q - v * 6 * Q]; J(f"{n}{i}", hull(P, merge=3), bone, col if rs.rand() > 0.3 else LEAFLT, "leaf")
    ax = -UP * 0.8 + E * 0.42; [leaves(f"ruff{j}", at(x, y, 0.0), ax, r, n_, 40, 17, "head" if j < 3 else "body", j) for j, (x, y, r, n_) in enumerate(((188, 232, 50, 10), (200, 260, 62, 12), (212, 288, 72, 14), (226, 316, 79, 15), (238, 346, 80, 15)))]; leaves("bib", at(214, 372, 0.0), -UP + E * 0.1, 48, 11, 46, 18, "body", 9)
    for i, x in enumerate(range(300, 462, 20)):
        for s in (-1, 0, 1): p = np.array(at(x, np.interp(x, [300, 380, 420, 460], [258, 266, 274, 290]) + 8 * abs(s), 0.058 * s)); e = unit(*(E * 0.9 + N * s * 0.55 + UP * 0.12)); g_ = unit(*np.cross(e, UP)); J(f"back{i}{s}", hull([p - e * 16 * Q] + [p + e * f * Q + g_ * w * k_ * Q for f, w in ((0, 13), (16, 14)) for k_ in (-1, 1)] + [p + e * 34 * Q, p + e * 8 * Q + UP * 9 * Q, p - UP * 12 * Q], merge=3), "body", LEAF if (i + s) % 3 else LEAFLT, "leaf")
    J("stem", T([(436, 288, 0.0), (440, 262, 0.0), (448, 222, 0.0)], [10, 9, 5], 16), "tail", LEAFDK, "leaf")
    for i, (x, y, z) in enumerate(((460, 148, 0.0), (484, 186, 0.03), (482, 220, 0.045), (470, 258, 0.04), (424, 190, 0.02), (408, 224, 0.03), (396, 262, 0.02), (478, 200, -0.04), (420, 206, -0.04))): p, q = np.array(at(442, min(max(y + 40, 224), 272), 0.0)), np.array(at(x, y, z)); e = q - p; g_ = unit(*np.cross(e, N)); J(f"sprig{i}", hull([p] + [p + e * f + g_ * w * k_ * Q for f, w in ((0.35, 13), (0.7, 14)) for k_ in (-1, 1)] + [q, p + e * 0.5 + N * 9 * Q, p + e * 0.5 - N * 9 * Q], merge=3), "tail", LEAF if i % 3 else LEAFLT, "leaf")
    # legs: fleece to the knee, ragged; brown, a white sock, a red hoof
    for t, x, fx, d, bn, dy in (("R", 250, 220, 0.075, "legR", 0), ("L", 212, 262, -0.075, "legL", -46), ("hR", 446, 450, 0.07, "hindR", -8), ("hL", 386, 340, -0.07, "hindL", -22)):
        g_ = 546 + dy; kn = g_ - 104; A("thigh" + t, T([(x, 372, d * 0.8), (x + (fx - x) * 0.25, kn - 22, d)], [54, 32], 30), bn); shag(J, "hem" + t, at(x + (fx - x) * 0.25, kn - 22, d), -UP, 28 * Q, 10, 0.052, bn, TAN, lift=0.4, seed=5); y1, y2 = kn - 14, g_ - 66; m = (x + (fx - x) * 0.6); J("shank" + t, T([(x + (fx - x) * 0.25, y1 - 8, d), (m, y2 + 2, d)], [20, 17], 22), bn, BROWN, "fur"); J("sock" + t, T([(m, y2 - 2, d), (m + (fx - m) * 0.7, g_ - 28, d)], [18.5, 21], 22), bn, WHITE, "fur"); h = np.array(at(fx, g_, d)); J("hoof" + t, hull([h + E * a * Q + N * c * Q + UP * z * Q for z, a0, a1, w in ((0, -32, 24, 22), (12, -26, 24, 22), (30, -12, 22, 18)) for a, c in ((a0, -w * 0.5), (a0, w * 0.5), (a1, -w), (a1, w), (a0 * 0.3, -w), (a0 * 0.3, w))], merge=3), bn, RED, "shell")
    shag(J, "hem", at(330, 420, 0.0), -UP, 60 * Q, 13, 0.05, "body", TAN, lift=0.3, flat=1.1, seed=7)
    X = lambda P: B.back(P)[0]; dep = lambda P: P @ N; poly = lambda O, front=0.0, soft=1.3: (lambda P: smoothstep(soft, -soft, U.apart(X(P), O)) * (P @ N > front))
    zz = lambda P: X(P)[:, 1] - (318 + 34 * np.abs(((X(P)[:, 0] / 38) % 1) * 2 - 1)); b.paint(lambda P: smoothstep(1.4, -1.4, zz(P)) * smoothstep(262, 270, X(P)[:, 0]), BROWN, on=["body"]); b.paint(lambda P: 0.4 * smoothstep(0.02, -0.14, dep(P)), TANDK, on=["body", "thigh"]); b.paint(lambda P: 0.35 * smoothstep(400, 440, X(P)[:, 1]), TANDK, on=["body", "thigh"])
    HD = ["skull", "snout"]; b.paint(lambda P: smoothstep(1.2, -1.2, U.apart(X(P), [(96, 196), (132, 178), (166, 170), (192, 174), (194, 196), (176, 214), (166, 236), (96, 244)])), WHITE, on=HD); b.paint(lambda P: smoothstep(1.2, -1.2, U.apart(X(P), [(96, 206), (118, 184), (148, 166), (140, 190), (118, 204)])), BROWN, on=HD); b.paint(lambda P: smoothstep(1.1, -1.1, U.apart(X(P), [(118, 210), (132, 192), (156, 180), (184, 178), (182, 192), (166, 206), (142, 214)])), HORNDK, on=HD)
    b.build(voxel=0.007, smooth=4, band=0.0032, wband=0.036)
    EYE = [(-0.95, -0.45), (0.0, 0.25), (0.95, 0.75), (0.9, 0.0), (0.4, -0.75), (-0.4, -0.85)]
    def look(u, v):
        c = np.tile(srgb(WHITE), (len(u), 1)); q = np.hypot((u + 0.02) / 0.48, (v + 0.08) / 0.62); c[q < 1] = srgb(RED); c[q < 0.4] = srgb(INK); return c
    L_.eyes(b, k, B, [(at(146, 196, 0.0), N * 0.94 - E * 0.3), (at(146, 196, 0.0), -N * 0.94 - E * 0.3)], (0.030, 0.025), EYE, look, HORNLT, rimwide=1.05, cut=(0.2, 0.3), shut=0.95, lw=0.24); k.export(out)


if __name__ == "__main__":
    gogoat(*args())
