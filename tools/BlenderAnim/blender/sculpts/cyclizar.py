# Cyclizar (No. 967) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/cyclizar.py -- <the export's Cyclizar.glb> <out.glb>
# From its two pictures: a lizard that is most of a motorbike. A crest swept back like a helmet's visor, a tyre slung under its throat and
# another run out for a tail, orange lamps at the temples, long green hands and big splayed feet, crouched for the
# off. In the picture's pixels (560) on latias.py's shortened Board, the picture turned about.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
GREEN, GREENLT, GREENDK, HELM, HELMLT, TYRE, TYRELT, TYREDK, CREAM, LAMP, PAD, INK = "#7CBC94", "#ACDCBA", "#4E8468", "#465C50", "#6E887A", "#3A404A", "#626A76", "#22262E", "#EEF4DC", "#F0703A", "#3E4A38", "#17131A"
B = L_.Short(290, 552, 0.00166, 0.86); Q = B.q; at = lambda x, y, d: B.at(560 - x, y, d); E = -unit(*B.E); N = B.N; UP = np.array([0, 0, 1.0]); MX = lambda P: [(560 - x, y) for x, y in P][::-1]


def strk(P, pts, w, soft=1.1):
    """How much of a drawn line lies on each point of the picture."""
    m = np.full(len(P), 1e9)
    for a, c in zip(pts, pts[1:]): a, c = np.array(a, float), np.array(c, float); f = np.clip(((P - a) @ (c - a)) / ((c - a) @ (c - a)), 0, 1); m = np.minimum(m, np.linalg.norm(P - a - f[:, None] * (c - a), axis=1))
    return smoothstep(soft, -soft, m - w)


def cyclizar(src, out):
    k = Kit(src, coat="scales"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=GREEN: b.add(n, s, c, bone); T = lambda L, R, sg=28: tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=9); J = lambda n, s, bone, c, m="skin": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    X = lambda P: B.back(P)[0] * np.array([-1.0, 1.0]) + np.array([560.0, 0.0])
    A("body", T([(312, 176, 0.0), (296, 230, 0.0), (300, 290, 0.0), (300, 340, 0.0)], [52, 57, 58, 60], 40)); A("neck", T([(330, 190, 0.0), (352, 140, 0.0), (376, 100, 0.0)], [50, 44, 42], 36), "head", HELM); A("head", T([(384, 92, 0.0), (424, 98, 0.0), (462, 122, 0.0), (484, 138, 0.0)], [44, 43, 29, 15], 36), "head"); J("crest", T([(480, 118, 0.0), (452, 80, 0.0), (408, 52, 0.0), (362, 34, 0.0), (322, 14, 0.0)], [16, 32, 36, 25, 1.4], 36), "head", HELM, "scales")
    # a tyre at the throat, a tyre for a tail
    tyre = lambda n, L, R, bone: (J(n, T(L, R, 34), bone, TYRE, "leather"), [J(f"{n}g{i}", tube([np.array(p) for p in G], [0.0022] * len(G), seg=6, per=1), bone, TYREDK, "leather") for i, G in enumerate(grooves(L, R))]); 
    def grooves(L, R, count=7):
        P = np.array([at(*p) for p in L]); f = np.linspace(0, len(P) - 1, 90); C = np.stack([np.interp(f, range(len(P)), P[:, j]) for j in range(3)], 1); r = np.interp(f, range(len(P)), R) * Q
        for _ in range(12): C[1:-1] = (C[:-2] + 2 * C[1:-1] + C[2:]) / 4
        t = np.gradient(C, axis=0); t = t / np.linalg.norm(t, axis=1)[:, None]; out_ = []
        for i in np.linspace(12, 78, count).astype(int): s = unit(*np.cross(t[i], N)); q = np.cross(s, t[i]); out_.append([C[i] + (s * math.cos(a) + q * math.sin(a)) * r[i] * 1.004 for a in np.linspace(0, 2 * math.pi, 33)])
        return out_
    tyre("tyre", [(398, 142, 0.0), (424, 168, 0.0), (428, 208, 0.0), (404, 248, 0.0), (366, 266, 0.0), (336, 268, 0.0)], [28, 42, 45, 42, 34, 14], "body"); J("throat", ell(at(372, 200, 0.0), (36 * Q, 40 * Q, 56 * Q), sub=5), "body", CREAM, "scales")
    tyre("tail", [(320, 350, 0.0), (270, 368, 0.0), (206, 336, -0.01), (156, 270, -0.02), (112, 218, -0.03), (90, 202, -0.03)], [48, 58, 50, 38, 26, 20], "tail"); J("tailtip", T([(98, 206, -0.03), (62, 196, -0.03), (36, 214, -0.03), (24, 248, -0.03)], [21, 16, 10, 0.9], 24), "tail", CREAM, "scales"); J("pad", T([(170, 256, -0.015), (208, 296, -0.005), (246, 320, 0.0)], [16, 26, 18], 26), "tail", PAD, "leather")
    for s in (1, -1): J(f"lamp{s}", ell(at(371, 84, 0.069 * s), (13 * Q, 7 * Q, 17 * Q), sub=4), "head", LAMP, "plastic")
    # arms
    A("armL", T([(286, 192, 0.070), (240, 210, 0.105), (226, 260, 0.120), (236, 316, 0.125), (238, 336, 0.125)], [31, 27, 21, 22, 23], 30), "armL"); [A(f"fingL{i}", T(L, [12, 11, 2], 18), "armL") for i, L in enumerate(([(222, 336, 0.13), (212, 360, 0.14), (208, 388, 0.14)], [(236, 340, 0.14), (238, 366, 0.155), (244, 392, 0.155)], [(248, 336, 0.13), (260, 354, 0.14), (264, 378, 0.14)], [(252, 316, 0.13), (276, 322, 0.14), (298, 344, 0.14)]))]
    A("armR", T([(340, 236, -0.05), (400, 268, -0.07), (452, 290, -0.075), (478, 300, -0.075)], [27, 22, 20, 21], 28), "armR"); [A(f"fingR{i}", T(L, [12, 11, 2], 18), "armR") for i, L in enumerate(([(482, 296, -0.07), (516, 300, -0.065), (536, 330, -0.065)], [(480, 306, -0.06), (506, 322, -0.05), (526, 350, -0.05)], [(472, 310, -0.055), (488, 330, -0.045), (500, 340, -0.045)], [(464, 300, -0.05), (460, 316, -0.04), (470, 324, -0.04)]))]
    # legs
    A("legL", T([(282, 356, 0.055), (248, 384, 0.085), (222, 432, 0.100), (214, 478, 0.105)], [58, 54, 46, 37], 36), "legL"); A("legR", T([(326, 344, -0.045), (376, 346, -0.075), (408, 372, -0.085), (384, 418, -0.085), (386, 446, -0.08)], [52, 46, 38, 29, 26], 34), "legR")
    for t, fx, fy, d, bn, D_ in (("L", 214, 496, 0.112, "legL", ((-64, 26, 0.03), (4, 54, 0.05), (62, 26, 0.03))), ("R", 404, 454, -0.072, "legR", ((52, -2, -0.02), (56, 18, 0.01), (26, 30, 0.035)))): A("foot" + t, ell(at(fx, fy, d), (36 * Q, 34 * Q, 22 * Q), sub=4), bn); [A(f"toe{t}{i}", T([(fx + u * 0.2, fy + v * 0.2 + 2, d), (fx + u * 0.65, fy + v * 0.6 + 2, d + w * 0.7), (fx + u, fy + v, d + w)], [20, 17, 2.4], 22), bn) for i, (u, v, w) in enumerate(D_)]
    dep = lambda P: P @ N; poly = lambda O, front=0.0, soft=1.3: (lambda P: smoothstep(soft, -soft, U.apart(X(P), O)) * (P @ N > front))
    b.paint(poly([(362, 60), (398, 70), (402, 88), (392, 104), (384, 118), (396, 132), (372, 176), (330, 210), (300, 160), (330, 90)], -9), HELM, on=["neck", "head"]); b.paint(lambda P: 0.45 * smoothstep(300, 340, X(P)[:, 1]) * (P @ N < -0.03), GREENDK, on=["legR"])
    from mathutils import Vector
    tree = b.skin(0.007, 4); on = lambda x, y: (lambda h: 0.0 if h is None else 0.6 - (Vector(at(x, y, 0.6)) - h).length)(tree.ray_cast(Vector(at(x, y, 0.6)), Vector(-N))[0]); Z = sibling("zekrom"); Z.B, Z.Q, Z.at = B, Q, at
    def line(n, pts, r, col, bone, s=1, up=0.0006, rays=None):
        R = [tree.ray_cast(Vector(np.array(at(x, y, 0.0)) + N * 0.5 * s), Vector(-N * s))[0] for x, y in pts]; R = [np.array(p) + N * s * up for p in R if p is not None]; J(n, tube(R, [r] * len(R), seg=8, per=5), bone, col)
    [line(f"mouth{s}", [(396, 130), (424, 138), (456, 146), (482, 146)], 0.0022, GREENDK, "head", s) for s in (1, -1)]; [J(f"nost{s}", ell(at(485, 132, 0.014 * s), (2.6 * Q, 2.6 * Q, 2.6 * Q), sub=2), "head", INK, "skin") for s in (1, -1)]
    b.build(voxel=0.0062, smooth=4, band=0.0028, wband=0.032)
    EYE = [(-0.95, -0.05), (-0.7, 0.45), (0.0, 0.62), (0.7, 0.45), (0.98, 0.0), (0.6, -0.55), (0.0, -0.72), (-0.65, -0.55)]
    def look(u, v):
        c = np.tile(srgb("#FAFAF0"), (len(u), 1)); q = np.hypot((u + 0.18) / 0.40, (v + 0.02) / 0.62); c[q < 1] = srgb(INK); c[np.hypot((u + 0.22) / 0.10, (v - 0.10) / 0.22) < 1] = srgb("#FFFFFF"); return c
    L_.eyes(b, k, B, [(at(426, 94, 0.0), N * 0.95 + E * 0.24 + UP * 0.1), (at(426, 94, 0.0), -N * 0.95 + E * 0.24 + UP * 0.1)], (0.036, 0.030), EYE, look, GREENLT, rimwide=1.12, cut=(0.2, 0.25), shut=0.9, lw=0.22); k.export(out)


if __name__ == "__main__":
    cyclizar(*args())
