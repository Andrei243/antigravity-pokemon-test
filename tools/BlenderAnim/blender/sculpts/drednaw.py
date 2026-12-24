# Drednaw (No. 834) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/drednaw.py -- <the export's Drednaw.glb> <out.glb>
# From its two pictures: a snapping turtle with a pickaxe for a nose. A hooked plate of yellow over the beak, a jaw that shuts in zigzags,
# a flaring yellow rim round a red cracked dome of a shell, thick banded legs and white claws. In the picture's pixels
# (560) on latias.py's shortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
TEAL, TEALLT, TEALDK, YEL, YELLT, YELDK, RUST, RUSTLT, RUSTDK, JAW, JAWDK, MOUTH, WHITE, INK = "#4AA6A0", "#84D0CA", "#2A6E6A", "#E2A83E", "#F6D084", "#A67420", "#A44A34", "#CC7458", "#6E2C1E", "#EACB8E", "#B4925A", "#C8505A", "#FAFAF6", "#17131A"
B = L_.Short(260, 548, 0.0020, 0.76); Q = B.q; SL = lambda x: -0.61 * B.k * (x - B.X0) * B.q; at = lambda x, y, d: B.at(x, y, d + SL(x)); E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def stone(b, n, P, bone, base, light, dark, merge=3, surface="shell"):
    """A block with flat faces from its corners, each face shaded by the way it looks."""
    V, F = hull(P, merge=merge); V = np.array(V); K = np.zeros((len(V), 3)); L = unit(*(N * 0.55 - E * 0.25 + UP * 0.6))
    for f in F:
        q = V[list(f)]; m = np.cross(q[1] - q[0], q[2] - q[0]); a = float(np.clip((m / max(1e-12, np.linalg.norm(m))) @ L, -1, 1)); K[list(f)] = srgb(base) * (1 - abs(a)) + srgb(light if a > 0 else dark) * abs(a)
    b.add(n, (V, F), None, bone, tint=K, fuse=False, surface=surface)


def sharp(P, f=0.12):
    """A line's corners kept: each is two points close by."""
    P = [np.array(p, float) for p in P]; O = [P[0]]
    for a, p, c in zip(P, P[1:], P[2:]): O += [p + (a - p) * f, p + (c - p) * f]
    return O + [P[-1]]


def ringed(c, rs, zs, n=10, q=0.2, sq=1.0):
    return [np.array(c) + (E * math.cos(a) + N * math.sin(a) * sq) * r * Q - UP * z * Q for r, z in zip(rs, zs) for a in np.linspace(0, 2 * math.pi, n + 1)[:-1] + q]


def drednaw(src, out):
    k = Kit(src, coat="scales"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=TEAL: b.add(n, s, c, bone); T = lambda L, R, sg=28: tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=9); J = lambda n, s, bone, c, m="skin": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    A("belly", T([(180, 428, 0.0), (260, 430, 0.0), (350, 440, 0.0), (400, 440, 0.0)], [66, 74, 70, 50], 42)); A("neck", T([(210, 398, 0.0), (160, 394, 0.0)], [66, 58], 36), "head"); A("head", T([(152, 376, 0.0), (112, 376, 0.0), (84, 384, 0.0)], [54, 48, 34], 36), "head"); A("jaw", T([(168, 432, 0.0), (128, 446, 0.0), (90, 450, 0.0)], [44, 38, 27], 34), "head", JAW)
    # the shell: a flared rim of yellow, a red dome in plates
    P3 = lambda G: [np.array(at(*p)) for p in G]; c = np.array(at(296, 372, 0.0)); rim = []
    n_ = 40; RX = lambda a: 168 + 14 * max(0, math.cos(a)); ph = np.linspace(0, 2 * math.pi, n_ + 1)[:-1]; ring_ = lambda f, y, up=0.0, tl=0.24: [c + E * math.cos(a) * RX(a) * f * Q + N * math.sin(a) * 128 * f * Q - UP * (y - 0) * Q - UP * tl * math.cos(a) * RX(a) * f * Q for a in ph]
    G = [ring_(0.90, 14), ring_(1.02, 10), ring_(1.03, 2), ring_(0.90, -22), ring_(0.74, -58), ring_(0.60, -60), ring_(0.60, 20)]; V = np.array(sum(G, [])); F = [[i * n_ + j, i * n_ + (j + 1) % n_, ((i + 1) % 7) * n_ + (j + 1) % n_, ((i + 1) % 7) * n_ + j] for i in range(7) for j in range(n_)]; J("rim", (V, F), "body", YEL, "shell")
    dm = []; 
    for r_, y in ((0.82, -30), (0.74, -64), (0.56, -90), (0.34, -104)): dm.append([c + E * (math.cos(a) * RX(a) * r_ + 10) * Q + N * math.sin(a) * 128 * r_ * Q - UP * y * Q - UP * 0.24 * math.cos(a) * RX(a) * r_ * Q for a in np.linspace(0, 2 * math.pi, 9)[:-1] + 0.2])
    for i in range(3):
        for j in range(8): q = (j + 1) % 8; G4 = [dm[i][j], dm[i][q], dm[i + 1][j], dm[i + 1][q]]; m_ = np.mean(G4, axis=0); ctr = c - UP * -40 * Q; nrm = unit(*(m_ - ctr)); stone(b, f"plate{i}{j}", [p + (m_ - p) * 0.04 for p in G4] + [p - nrm * 0.04 for p in G4] + [m_ + nrm * 9 * Q], "body", RUST, RUSTLT, RUSTDK, 2)
    stone(b, "crown", dm[3] + [p - UP * 0.04 for p in dm[3]] + [np.mean(dm[3], axis=0) + UP * 9 * Q], "body", RUST, RUSTLT, RUSTDK, 2); J("under", ell(c + UP * 4 * Q, (104 * Q, 78 * Q, 60 * Q), sub=5), "body", RUSTDK, "shell")
    stone(b, "hood", P3([(150, 330, z) for z in (0.13, -0.13)] + [(172, 308, z) for z in (0.09, -0.09)] + [(238, 282, z) for z in (0.03, -0.03)] + [(284, 226, 0.0), (284, 316, 0.05), (284, 316, -0.05), (240, 352, 0.17), (240, 352, -0.17), (290, 372, 0.12), (290, 372, -0.12)]), "body", YEL, YELLT, YELDK, 3); [J(f"spine{i}", T([(x, y, 0.0), (x + 6, y - 22, 0.0), (u, v, 0.0)], [17, 11, 1], 16), "tail", YEL, "shell") for i, (x, y, u, v) in enumerate(((470, 442, 480, 404), (506, 446, 516, 414)))]
    # the pickaxe over its nose, cheeks, the zigzag teeth
    stone(b, "pick", P3([(42, 298, 0.0), (74, 310, 0.02), (74, 310, -0.02), (108, 332, 0.035), (108, 332, -0.035), (156, 338, 0.06), (156, 338, -0.06), (150, 356, 0.075), (150, 356, -0.075), (92, 354, 0.075), (92, 354, -0.075), (52, 344, 0.03), (52, 344, -0.03), (44, 392, 0.03), (44, 392, -0.03), (76, 410, 0.05), (76, 410, -0.05), (92, 380, 0.075), (92, 380, -0.075), (62, 318, 0.0), (38, 378, 0.0), (58, 344, 0.048), (58, 344, -0.048)]), "head", YEL, YELLT, YELDK, 3); [J(f"nose{s}", ell(at(60, 380, 0.045 * s), (8 * Q, 7 * Q, 8 * Q), sub=3), "head", INK, "shell") for s in (1, -1)]; [J(f"knob{s}", ell(at(196, 384, 0.115 * s), (19 * Q, 15 * Q, 26 * Q), sub=4), "head", YEL, "shell") for s in (1, -1)]
    for s in (1, -1):
        for i, (G, col) in enumerate((([(74, 396), (96, 392), (106, 428)], TEAL), ([(100, 396), (132, 396), (124, 430)], TEAL), ([(132, 396), (166, 392), (156, 420)], TEAL), ([(84, 456), (112, 456), (92, 416)], JAW), ([(108, 456), (146, 450), (134, 416)], JAW), ([(142, 450), (184, 434), (172, 406)], JAW))): d0 = np.interp(np.mean([p[0] for p in G]), [70, 110, 150, 180], [0.045, 0.076, 0.092, 0.098]); J(f"fang{s}{i}", hull([np.array(at(x, y, (d0 + z) * s)) for x, y in G for z in (-0.02, 0.026)], merge=1), "head", col, "scales")
        J(f"gum{s}", T([(82, 422, 0.046 * s), (118, 416, 0.066 * s), (156, 408, 0.079 * s), (182, 396, 0.084 * s)], [8, 9, 9, 3], 20), "head", MOUTH, "skin"); J(f"tusk{s}", T([(98, 452, 0.066 * s), (90, 434, 0.078 * s), (88, 418, 0.076 * s)], [10, 8, 1], 14), "head", WHITE, "shell")
    A("tail", T([(410, 438, 0.0), (460, 450, 0.0), (524, 456, 0.0)], [44, 27, 1.5], 28), "tail")
    # legs: banded, clawed
    for t, x, y0, fx, fy, d, r, bn in (("L", 238, 436, 238, 542, 0.115, 50, "legL"), ("R", 134, 450, 126, 520, -0.085, 40, "legR"), ("hL", 430, 456, 434, 532, 0.095, 40, "hindL"), ("hR", 352, 462, 344, 524, -0.10, 38, "hindR")):
        A("leg" + t, T([(x, y0, d * 0.85), ((x + fx) / 2, (y0 + fy) / 2 - 4, d), (fx, fy - r * 0.5, d)], [r * 1.12, r, r * 0.86], 32), bn); [J(f"band{t}{i}", tube([np.array(at(x + (fx - x) * f, y0 + (fy - y0) * f, d)) + (E * math.cos(a) + N * math.sin(a)) * r * w * Q for a in np.linspace(0, 2 * math.pi, 31)], [0.003] * 31, seg=8, per=2), bn, TEALDK, "scales") for i, (f, w) in enumerate(((0.40, 1.01), (0.62, 0.945)))]; A("foot" + t, ell(at(fx - 6, fy - 14, d + 0.012), (r * 0.98 * Q, r * Q, 20 * Q), sub=4), bn); [J(f"claw{t}{i}", tube([np.array(at(fx - 6, y_, d + 0.012)) + unit(*(-E * math.cos(0.75 + 0.55 * i) + N * math.sin(0.75 + 0.55 * i))) * r * f_ * Q for y_, f_ in ((fy - 18, 0.80), (fy - 8, 1.06), (fy + 4, 1.16))], [10 * Q, 8.5 * Q, 1.5 * Q], seg=16, per=7), bn, WHITE, "shell") for i in (-1, 0, 1)]
    J("fin", hull(P3([(248, 436, 0.205), (274, 452, 0.20), (252, 476, 0.208), (258, 452, 0.235), (256, 452, 0.17)]), merge=1), "legL", YEL, "shell")
    X = lambda P: B.back(P)[0]; dep = lambda P: P @ N; poly = lambda O, front=0.0, soft=1.3: (lambda P: smoothstep(soft, -soft, U.apart(X(P), O)) * (P @ N > front))
    dep = lambda P: P @ N + 0.61 * B.k * (X(P)[:, 0] - B.X0) * B.q; b.paint(lambda P: 0.45 * smoothstep(440, 500, X(P)[:, 1]), TEALDK, on=["belly", "leg", "foot"]); b.paint(lambda P: 0.4 * smoothstep(446, 480, X(P)[:, 1]), JAWDK, on=["jaw"]); b.paint(poly([(290, 452), (340, 440), (390, 440), (380, 480), (340, 516), (290, 510)], -9), YEL, on=["belly"]); b.paint(lambda P: 0.55 * smoothstep(1.6, 0.3, np.abs(((X(P)[:, 0] + 0.3 * X(P)[:, 1]) % 22) - 11)) * smoothstep(196, 206, X(P)[:, 0]) * (X(P)[:, 0] < 260), TEALDK, on=["neck"])
    b.build(voxel=0.0074, smooth=4, band=0.0032, wband=0.036)
    EYE = [(-0.95, -0.5), (0.0, 0.05), (0.95, 0.85), (0.95, 0.0), (0.5, -0.75), (-0.2, -0.95), (-0.75, -0.85)]
    def look(u, v):
        c = np.tile(srgb(WHITE), (len(u), 1)); c[np.hypot((u + 0.15) / 0.2, (v + 0.2) / 0.38) < 1] = srgb(INK); return c
    L_.eyes(b, k, B, [(at(142, 374, 0.0), N * 0.95 - E * 0.25), (at(142, 374, 0.0), -N * 0.95 - E * 0.25)], (0.042, 0.040), EYE, look, TEAL, rimwide=1.12, cut=(0.2, 0.3), shut=0.9, lw=0.22); k.export(out)


if __name__ == "__main__":
    drednaw(*args())
