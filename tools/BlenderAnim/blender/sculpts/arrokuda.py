# Arrokuda (No. 846) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/arrokuda.py -- <the export's Arrokuda.glb> <out.glb>
# From its two pictures: a pike that is all go. One straight dart of a body, a duckbill of a grin with a tooth in it, a wide white eye,
# red gills, chevrons of white down its side as if to point the way, and pale round fins with a brown fan of a tail. In
# the picture's pixels (560) on latias.py's shortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
BROWN, BROWNLT, BROWNDK, CREAM, CREAMLT, CREAMDK, WHITE, PALE, PALEDK, GILL, GILLDK, INK = "#7A6456", "#A08A7A", "#544238", "#EAE09A", "#F8F2C6", "#B8AC66", "#FAFAF8", "#ECE8D8", "#BDB69E", "#E05A38", "#9E3820", "#17131A"
B = L_.Short(250, 400, 0.0021, 0.72); Q = B.q; SL = lambda x: -0.61 * B.k * (x - B.X0) * B.q; at = lambda x, y, d: B.at(x, y, d + SL(x)); E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def soft(P, n=2):
    """An outline with its corners rounded off."""
    P = [np.array(p, float) for p in P]
    for _ in range(n): P = [q for a, c in zip(P, P[1:] + P[:1]) for q in (a * 0.75 + c * 0.25, a * 0.25 + c * 0.75)]
    return [tuple(p) for p in P]


def sweep(M, T_=60, S_=44, up=None):
    """A body from (x, y, half height, half width) stations, its sections upright."""
    f = np.linspace(0, len(M) - 1, T_); C = [np.interp(f, range(len(M)), [p[j] for p in M]) for j in range(4)]; C = [np.concatenate([c[:1], (c[:-2] + 2 * c[1:-1] + c[2:]) / 4, c[-1:]]) for c in C]; P = np.array([at(x, y, 0.0) for x, y in zip(C[0], C[1])]); t = np.gradient(P, axis=0); t = t / np.linalg.norm(t, axis=1)[:, None]; V = []
    for i in range(T_):
        u = unit(*(UP - t[i] * (UP @ t[i]))); s = np.cross(t[i], u); V += [P[i] + (u * math.sin(a) * C[2][i] + s * math.cos(a) * C[3][i]) * Q for a in np.linspace(0, 2 * math.pi, S_ + 1)[:-1]]
    F = [[i * S_ + j, i * S_ + (j + 1) % S_, (i + 1) * S_ + (j + 1) % S_, (i + 1) * S_ + j] for i in range(T_ - 1) for j in range(S_)] + [list(range(S_))[::-1], [(T_ - 1) * S_ + j for j in range(S_)]]; return outward((np.array(V), F))


def arrokuda(src, out):
    k = Kit(src, coat="scales"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=BROWN: b.add(n, s, c, bone); T = lambda L, R, sg=28: tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=9); J = lambda n, s, bone, c, m="skin": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    A("body", sweep([(38, 352, 3, 6), (62, 346, 11, 17), (100, 334, 24, 26), (142, 320, 42, 32), (184, 312, 50, 38), (240, 302, 48, 40), (300, 288, 42, 37), (360, 270, 35, 30), (412, 252, 24, 20), (452, 240, 12, 10)])); A("lip", sweep([(38, 354, 5, 8), (74, 354, 10, 19), (120, 350, 15, 26), (168, 342, 22, 31), (206, 330, 26, 34)]), "head", CREAM)
    rib = lambda p, q, w=2.4: ([p, (q[0] - w, q[1] - w * 0.4), (q[0] + w, q[1] + w * 0.4)], None); R_ = lambda L, c: [([p, (q[0] - 2.4, q[1] - 1), (q[0] + 2.4, q[1] + 1)], c) for p, q in L]; sl = lambda d=0.0, k_=0.0: (lambda u, v: SL(u) + d + k_ * abs(v - 300))
    pad(b, B, "dorsal", soft([(298, 262), (296, 236), (314, 214), (344, 206), (368, 210), (362, 232), (346, 256), (320, 268)], 1), sl(), PALE, "dorsal", thick=0.02, fields=R_([((310, 258), (338, 212)), ((324, 258), (356, 216))], PALEDK))
    pad(b, B, "tailA", soft([(404, 256), (404, 232), (420, 196), (444, 164), (470, 148), (492, 158), (498, 184), (486, 212), (456, 236), (424, 254)], 1), sl(), BROWN, "tail", thick=0.024, fields=[([(404, 256), (402, 232), (418, 196), (440, 166), (446, 170), (428, 204), (420, 240)], CREAM)] + R_([((430, 238), (462, 160)), ((440, 236), (482, 172))], BROWNDK)); pad(b, B, "tailB", soft([(408, 250), (440, 240), (478, 226), (510, 228), (522, 244), (512, 262), (484, 270), (448, 268), (418, 262)], 1), sl(), BROWN, "tail", thick=0.024, fields=R_([((440, 252), (512, 238)), ((440, 256), (506, 256))], BROWNDK)); J("spine", T([(392, 252, 0.0), (440, 234, 0.0), (492, 214, 0.0)], [17, 12, 1], 22), "tail", CREAM, "scales")
    for t, s in (("R", 1), ("L", -1)):
        pad(b, B, "fin" + t, soft([(214, 340), (222, 370), (228, 400), (246, 412), (270, 402), (274, 384), (252, 364), (232, 340)], 1), sl(0.062 * s, 0.0007 * s), PALE, "fin" + t, thick=0.02, fields=R_([((226, 350), (242, 406)), ((230, 350), (260, 398))], PALEDK)); pad(b, B, "vent" + t, soft([(360, 288), (372, 306), (388, 322), (404, 322), (408, 306), (394, 292), (376, 280)], 1), sl(0.035 * s, 0.0007 * s), PALE, "body", thick=0.018, fields=R_([((374, 292), (394, 318)), ((378, 290), (404, 312))], PALEDK))
    X = lambda P: B.back(P)[0]; dep = lambda P: P @ N; poly = lambda O, front=0.0, soft=1.3: (lambda P: smoothstep(soft, -soft, U.apart(X(P), O)) * (P @ N > front))
    dep = lambda P: P @ N + 0.61 * B.k * (X(P)[:, 0] - B.X0) * B.q; P2 = lambda O: (lambda P: smoothstep(1.2, -1.2, U.apart(X(P), O)))
    b.paint(lambda P: smoothstep(-1.2, 1.2, X(P)[:, 1] - np.interp(X(P)[:, 0], [40, 100, 150, 176, 196, 210], [346, 336, 330, 314, 292, 268])) * smoothstep(1.2, -1.2, X(P)[:, 0] - 208 + 0.10 * (X(P)[:, 1] - 310)), CREAM, on=["body"]); b.paint(P2([(202, 282), (222, 290), (232, 312), (230, 336), (214, 352), (206, 350), (214, 318)]), GILL, on=["body", "lip"]); b.paint(lambda P: 0.4 * smoothstep(330, 360, X(P)[:, 1]), CREAMDK, on=["lip"])
    for O in ([(256, 276), (304, 300), (256, 342), (270, 304)], [(310, 262), (358, 286), (314, 324), (328, 292)], [(364, 250), (396, 268), (368, 292), (380, 270)]): b.paint(P2(O), WHITE, on=["body"])
    from mathutils import Vector
    tree = b.skin(0.007, 4); on = lambda x, y: (lambda h: 0.0 if h is None else 0.6 - (Vector(at(x, y, 0.6)) - h).length)(tree.ray_cast(Vector(at(x, y, 0.6)), Vector(-N))[0]); Z = sibling("zekrom"); Z.B, Z.Q, Z.at = B, Q, at
    for s in (1, -1):
        ray = lambda G, s=s: [np.array(h) for h in (tree.ray_cast(Vector(np.array(at(x, y, 0.0)) + N * 0.35 * s), Vector(-N * s))[0] for x, y in G) if h is not None]
        for i, (G, c_) in enumerate((([(52, 348), (90, 342), (130, 338), (166, 330), (190, 318), (200, 304), (194, 296), (186, 302), (190, 310)], INK), ([(216, 300), (222, 318), (218, 338)], GILLDK))): Lr = ray(G); J(f"line{s}{i}", tube([p + N * s * 0.0004 for p in Lr], [0.0024] * len(Lr), seg=8, per=5), "head", c_)
        h = ray([(130, 336)])[0]; J(f"tooth{s}", tube([h - UP * 0.006 - N * s * 0.004, h + UP * 0.008 + N * s * 0.003, h + UP * 0.024 + N * s * 0.002], [0.010, 0.008, 0.001], seg=12, per=6), "head", WHITE, "shell")
    b.build(voxel=0.0058, smooth=4, band=0.0028, wband=0.034)
    EYE = [(math.cos(t), math.sin(t)) for t in np.linspace(0, 2 * math.pi, 25)[:-1]]
    def look(u, v):
        c = np.tile(srgb(WHITE), (len(u), 1)); c[np.hypot((u + 0.12) / 0.42, (v - 0.1) / 0.44) < 1] = srgb(INK); c[np.hypot(u + 0.02, v - 0.28) < 0.15] = srgb(WHITE); return c
    L_.eyes(b, k, B, [(at(163, 298, 0.0), N * 0.96 - E * 0.2 + UP * 0.1), (at(163, 298, 0.0), -N * 0.96 - E * 0.2 + UP * 0.1)], (0.050, 0.050), EYE, look, BROWN, rimwide=1.08, cut=(0.3, 0.4), shut=0.85, lw=0.2); k.export(out)


if __name__ == "__main__":
    arrokuda(*args())
