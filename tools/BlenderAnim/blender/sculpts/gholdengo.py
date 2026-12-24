# Gholdengo (No. 1000) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/gholdengo.py -- <the export's Gholdengo.glb> <out.glb>
# From its two pictures: a person made of string cheese, that is to say of coins: a tall stack with a wide hip and stub
# legs, everything it is ending in a cut face with its rings, four locks of hair flopping from the open top of its head.
# One hand held out, the other at its belt like a gunslinger's. In the picture's pixels (512) on latias.py's Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g = L_.U, L_.C, L_.D, L_.g; squash = sibling("hydreigon").squash
GOLD, GOLDLT, GOLDDK, LINE, DEEP, BLACK, BLACKLT, SILVER, SILVERDK, RED, CREAM, INK = "#F0C832", "#FAE070", "#BE9020", "#DC7A2C", "#C89A28", "#2A2A30", "#4A4A52", "#C8D0E0", "#8E98AE", "#B8323A", "#E8D8A0", "#1B1712"
B = L_.Short(285, 508, 0.0016, 0.95); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def rope(b, name, L, R, d, bone, rings=(), seg=26, end=True):
    """A length of it: a loose tube with a flat cut end that shows a ring, and orange lines at the shares told of."""
    P = np.array(C.spline([at(x, y, e) for (x, y), e in zip(L, d if hasattr(d, "__len__") else [d] * len(L))], per=12)); n = len(P); T = np.linspace(0, 1, n); rr = np.interp(T, np.linspace(0, 1, len(R)), R) * Q; fwd = np.gradient(P, axis=0); fwd /= np.linalg.norm(fwd, axis=1)[:, None]; u = unit(*np.cross(fwd[0], unit(0.31, 0.22, 0.92))); A_ = np.linspace(0, 2 * math.pi, seg, endpoint=False); V = []
    for i in range(n):
        u = u - fwd[i] * (u @ fwd[i]); u = u / np.linalg.norm(u); w = np.cross(fwd[i], u); V += [P[i] + rr[i] * (u * math.cos(a) + w * math.sin(a)) for a in A_]
    V = np.array(V); F = [[i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j] for i in range(n - 1) for j in range(seg)]; F += [list(range(seg))[::-1], [(n - 1) * seg + j for j in range(seg)]]; t = np.repeat(T, seg); S = np.repeat(P, seg, 0); o = (V - S) / np.repeat(rr, seg)[:, None]; sh = smoothstep(0.1, -0.9, o @ unit(*(N * 0.55 + UP * 0.7 - E * 0.3)))[:, None]; hi = smoothstep(0.75, 1.0, o @ unit(*(N * 0.6 + UP * 0.6 - E * 0.4)))[:, None]; c = srgb(GOLD) * (1 - sh) + srgb(GOLDDK) * sh; c = c * (1 - hi * 0.8) + srgb(GOLDLT) * hi * 0.8
    b.add(name, outward((V, F)), None, bone, tint=c, fuse=False, surface="metal"); Lc = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    for j, s in enumerate(rings):
        i = min(int(s * (n - 1)), n - 2); f = s * (n - 1) - i; p = P[i] * (1 - f) + P[i + 1] * f; r = rr[i] * (1 - f) + rr[i + 1] * f; ax = fwd[i]; u = unit(*np.cross(ax, unit(0.31, 0.22, 0.92))); w = np.cross(ax, u); b.add(f"{name}r{j}", outward(tube([p + (u * math.cos(a) + w * math.sin(a)) * (r - 0.0002) for a in np.linspace(0, 2 * math.pi, 33)], [0.0013] * 33, seg=6, per=1)), LINE, bone, fuse=False, surface="metal")
    if end:
        ax = fwd[-1]; r = rr[-1]; b.add(name + "cut", lathe(P[-1], ax, [(0, -0.004), (r * 0.99, -0.004), (r * 0.99, 0.003), (r * 0.8, 0.0045), (r * 0.78, 0.001), (0, 0.001)], seg=30), DEEP, bone, fuse=False, surface="metal"); b.add(name + "cutr", outward(tube([P[-1] + ax * 0.002 + (u * math.cos(a) + np.cross(ax, u) * math.sin(a)) * r * 0.55 for u in (unit(*np.cross(ax, unit(0.31, 0.22, 0.92))),) for a in np.linspace(0, 2 * math.pi, 25)], [0.0012] * 25, seg=6, per=1)), LINE, bone, fuse=False, surface="metal")


def gholdengo(src, out):
    k = Kit(src, coat="metal"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=GOLD: b.add(n, s, c, bone); J = lambda n, s, bone="body", c=GOLD, m="metal": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    # the stack: head, neck, hip
    A("stack", tube([at(278, 157, 0.0), at(281, 176, 0.0), at(285, 210, 0.0), at(284, 246, 0.0), at(286, 292, 0.0), at(294, 346, 0.0), at(302, 392, 0.0)], [37 * Q, 35.5 * Q, 27 * Q, 25 * Q, 35 * Q, 59 * Q, 68 * Q], seg=36, per=9)); A("shoulder", tube([at(262, 262, 0.0), at(300, 246, 0.0)], [13 * Q, 13 * Q], seg=18))
    J("rim", lathe(at(275, 122, 0.0), unit(*(UP - E * 0.06)), [(0, -0.041), (36.6 * Q, -0.041), (39.5 * Q, 0.0), (36 * Q, 0.004), (33 * Q, -0.002), (0, -0.004)], seg=40), "head"); J("rimr", tube([np.array(at(275, 121, 0.0)) + (E * math.cos(a) + N * math.sin(a)) * 24 * Q + UP * 0.002 for a in np.linspace(0, 2 * math.pi, 33)], [0.0014] * 33, seg=6, per=1), "head", LINE)
    # stub legs, a hand held out, a hand at the hip
    rope(b, "legL", [(272, 392), (256, 430), (262, 466), (270, 492)], [42, 42, 34, 33], (0.014, 0.03, 0.038, 0.042), "legL", (0.8, 0.88)); rope(b, "legR", [(336, 392), (362, 420), (366, 452), (356, 482)], [42, 40, 33, 31], (0.0, 0.006, 0.01, 0.012), "legR", (0.8, 0.88))
    A("armL", tube([at(264, 262, 0.01), at(238, 274, 0.03), at(208, 288, 0.05), at(176, 294, 0.066), at(152, 298, 0.074)], [10 * Q, 10 * Q, 15 * Q, 19 * Q, 18 * Q], seg=22, per=9), "armL"); A("armR", tube([at(302, 246, 0.0), at(340, 236, 0.0), at(366, 252, 0.004), at(362, 280, 0.014), at(346, 306, 0.026)], [10 * Q, 11 * Q, 12 * Q, 15 * Q, 17 * Q], seg=22, per=9), "armR")
    rope(b, "fingLa", [(152, 296), (134, 296), (118, 297)], [12, 9, 8.5], (0.078, 0.082, 0.084), "armL", (0.72,)); rope(b, "fingLb", [(154, 304), (140, 316), (138, 340)], [13, 10, 9.5], (0.082, 0.094, 0.1), "armL", (0.75,)); rope(b, "fingLc", [(168, 304), (172, 322), (174, 344)], [13, 11, 10.5], (0.074, 0.086, 0.09), "armL", (0.72,)); rope(b, "fingRa", [(346, 304), (352, 322), (362, 334)], [15, 11, 9], (0.03, 0.04, 0.044), "armR", (0.7,)); rope(b, "fingRb", [(350, 300), (368, 318), (384, 332)], [14, 11, 9.5], (0.02, 0.022, 0.024), "armR", (0.7,)); rope(b, "fingRc", [(344, 304), (340, 322), (344, 336)], [14, 10, 8.5], (0.036, 0.048, 0.054), "armR", (0.7,))
    # the hair
    for i, (L, R, d) in enumerate((([(270, 118), (252, 100), (226, 106), (208, 130), (206, 160)], [4, 6, 13, 18, 19], (0.012, 0.02, 0.028, 0.034, 0.036)), ([(270, 118), (256, 84), (258, 46), (282, 16)], [4, 8, 16, 19], (0.0, 0.0, 0.002, 0.004)), ([(278, 118), (284, 84), (304, 54), (340, 40)], [4, 7, 15, 18], (0.004, 0.012, 0.018, 0.02)), ([(282, 118), (300, 90), (328, 76), (356, 92)], [4, 6, 14, 17], (0.012, 0.028, 0.038, 0.042)), ([(276, 118), (290, 96), (300, 92), (310, 112)], [4, 6, 13, 15], (-0.02, -0.05, -0.066, -0.078)))):
        rope(b, f"hair{i}", L, R, d, "head", (0.74, 0.8))
    # the belt that slips over the hip, the buckle, the box of the red coins
    c = np.array(at(298, 396, 0.0)); ex, ey = E * 88 * Q + UP * 22 * Q, N * 87 * Q - UP * 3 * Q; Pb = [c + ex * math.cos(a) + ey * math.sin(a) for a in np.linspace(0, 2 * math.pi, 49)]; n = unit(*np.cross(ex, ey)); n = n * np.sign(n @ UP); V, F = [], []
    for i, p in enumerate(Pb[:-1]):
        o = unit(*(p - c)); V += [p + n * 11 * Q + o * 0.004, p - n * 11 * Q + o * 0.004, p - n * 11 * Q - o * 0.006, p + n * 11 * Q - o * 0.006]
    m = len(Pb) - 1; F = [[i * 4 + j, i * 4 + (j + 1) % 4, ((i + 1) % m) * 4 + (j + 1) % 4, ((i + 1) % m) * 4 + j] for i in range(m) for j in range(4)]; J("belt", (np.array(V), F), c=BLACK, m="leather")
    q = c + ex * math.cos(2.42) + ey * math.sin(2.42); ax = unit(*(q - c + N * 0.05)); J("buckle", lathe(q + ax * 0.002, ax, [(0, -0.004), (22 * Q, -0.004), (22 * Q, 0.006), (18 * Q, 0.009), (17 * Q, 0.006), (0, 0.006)], seg=34), c=SILVER); J("buckle0", tube([q + ax * 0.0085 + (E * math.cos(a) * 0.55 + UP * math.sin(a)) * 11 * Q for a in np.linspace(0, 2 * math.pi, 25)], [0.0022] * 25, seg=8, per=1), c=SILVERDK)
    BX = lambda n_, x0, x1, y0, y1, d0, d1, cc: b.add(n_, hull([np.array(at(x, y + 0.28 * (376 - x), d)) for x in (x0, x1) for y in (y0, y1) for d in (d0, d1)], merge=1), cc, "body", fuse=False, surface="leather"); BX("box", 378, 410, 336, 368, -0.03, 0.03, RED); BX("boxa", 374, 381, 332, 372, -0.034, 0.034, CREAM); BX("boxb", 392, 397, 333, 371, -0.033, 0.033, CREAM); BX("boxc", 407, 414, 332, 372, -0.034, 0.034, CREAM)
    X = lambda P: B.back(P)[0]
    for y, on in ((356, "stack"), (366, "stack"), (146, "stack"), (155, "stack"), (218, "stack"), (225, "stack")):
        b.paint(lambda P, y=y: smoothstep(1.9, 0.9, np.abs(X(P)[:, 1] - y - 0.0011 * (X(P)[:, 0] - 288) ** 2 * (P @ N > 0) + 0.02 * (X(P)[:, 0] - 288))) * (1.0 - (y < 160) * smoothstep(0.03, 0.045, P @ N) * (np.abs(X(P)[:, 0] - 274) < 27)), LINE, on=[on])
    b.paint(lambda P: 0.55 * smoothstep(0.0, -0.07, P @ N), GOLDDK, on=["stack", "arm"]); b.paint(lambda P: 0.6 * np.exp(-((X(P)[:, 0] - 262) / 9) ** 2 - ((X(P)[:, 1] - 330) / 26) ** 2) * (P @ N > 0), GOLDLT, on=["stack"])
    for x in (206, 199, 191):
        b.paint(lambda P, x=x: smoothstep(1.7, 0.8, np.abs(X(P)[:, 0] - x + 0.3 * (X(P)[:, 1] - 290))), LINE, on=["armL"])
    b.paint(lambda P: smoothstep(1.1, 0.9, np.hypot((X(P)[:, 0] - 284) / 16, (X(P)[:, 1] - 177) / 10)) * (X(P)[:, 1] > 178 - 0.42 * (X(P)[:, 0] - 284)) * (P @ N > 0.02), "#E8843A", on=["stack"])
    tree = b.skin(0.0052, 4); Z = sibling("zekrom"); Z.B, Z.Q, Z.at = B, Q, at; Z.seams(k, tree, [[(266, 184), (276, 182), (290, 176), (302, 168)], [(268, 185), (280, 189), (294, 184), (302, 170)]], 0.0, "head", 0.0013)
    ob = b.build(voxel=0.0052, smooth=4, band=0.004, wband=0.03); C.share(ob, "armL", "body", 0.8); C.share(ob, "armR", "body", 0.8)
    a = np.linspace(0, 2 * math.pi, 17)[:-1]; EYE = [(math.cos(t), math.sin(t)) for t in a]
    def look(u, v):
        c = np.tile(srgb(INK), (len(u), 1)); q = np.hypot(u, v); c[q < 0.84] = srgb("#F2CC3A"); m = (q < 0.6) & (q > 0.46); c[m] = srgb("#C8861E"); return c
    L_.eyes(b, k, B, [(at(259, 159, 0.02), N * 0.97 - E * 0.22), (at(287, 151, 0.02), N * 0.97 + E * 0.22)], (0.0135, 0.021), EYE, look, GOLD, rimwide=1.08, cut=(0.12, 0.5), shut=1.0, lw=0.2); k.export(out)


if __name__ == "__main__":
    gholdengo(*args())
