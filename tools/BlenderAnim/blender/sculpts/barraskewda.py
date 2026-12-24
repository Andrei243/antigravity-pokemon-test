# Barraskewda (No. 847) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/barraskewda.py -- <the export's Barraskewda.glb> <out.glb>
# From its two pictures: a javelin with fins. A long armoured beak of a head, small mad eye and a few bad teeth, the body arched and
# striped with a white herringbone, ragged red fins above and below and a tail torn in four. In the picture's pixels (560)
# on latias.py's shortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
BROWN, BROWNLT, BROWNDK, OLIVE, OLIVELT, OLIVEDK, WHITE, RED, REDLT, REDDK, INK = "#75605A", "#9C867E", "#4E3E3A", "#D8CE82", "#F0E8AE", "#A89C54", "#FAFAF6", "#E8623C", "#F8987A", "#A63A1E", "#17131A"
B = L_.Short(260, 400, 0.0021, 0.70); Q = B.q; SL = lambda x: -0.61 * B.k * (x - B.X0) * B.q; at = lambda x, y, d: B.at(x, y, d + SL(x)); E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def sweep(M, T_=60, S_=44, up=None):
    """A body from (x, y, half height, half width) stations, its sections upright."""
    f = np.linspace(0, len(M) - 1, T_); C = [np.interp(f, range(len(M)), [p[j] for p in M]) for j in range(4)]; C = [np.concatenate([c[:1], (c[:-2] + 2 * c[1:-1] + c[2:]) / 4, c[-1:]]) for c in C]; P = np.array([at(x, y, 0.0) for x, y in zip(C[0], C[1])]); t = np.gradient(P, axis=0); t = t / np.linalg.norm(t, axis=1)[:, None]; V = []
    for i in range(T_):
        u = unit(*(UP - t[i] * (UP @ t[i]))); s = np.cross(t[i], u); V += [P[i] + (u * math.sin(a) * C[2][i] + s * math.cos(a) * C[3][i]) * Q for a in np.linspace(0, 2 * math.pi, S_ + 1)[:-1]]
    F = [[i * S_ + j, i * S_ + (j + 1) % S_, (i + 1) * S_ + (j + 1) % S_, (i + 1) * S_ + j] for i in range(T_ - 1) for j in range(S_)] + [list(range(S_))[::-1], [(T_ - 1) * S_ + j for j in range(S_)]]; return outward((np.array(V), F))


def barraskewda(src, out):
    k = Kit(src, coat="scales"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=BROWN: b.add(n, s, c, bone); T = lambda L, R, sg=28: tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=9); J = lambda n, s, bone, c, m="skin": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    A("body", sweep([(40, 314, 4, 6), (80, 300, 11, 13), (120, 278, 24, 22), (160, 258, 38, 32), (204, 240, 47, 38), (256, 230, 48, 40), (312, 232, 45, 38), (356, 244, 36, 30), (392, 264, 22, 19), (420, 284, 11, 10)])); A("jaw", sweep([(38, 316, 5, 8), (84, 312, 9, 14), (134, 302, 14, 22), (184, 286, 17, 28), (236, 288, 6, 10)]), "head", BROWN)
    sl = lambda d=0.0, k_=0.0, y0=250: (lambda u, v: SL(u) + d + k_ * abs(v - y0)); R_ = lambda L, c: [([p, (q[0] - 2.4, q[1] - 1), (q[0] + 2.4, q[1] + 1)], c) for p, q in L]
    fin = lambda n, O, d, bone, rb, th=0.018, k_=0.0, y0=250: pad(b, B, n, O, sl(d, k_, y0), RED, bone, thick=th, fields=R_(rb, REDDK))
    fin("dorsal", [(330, 206), (350, 188), (374, 178), (396, 176), (404, 196), (418, 212), (398, 218), (412, 236), (388, 236), (364, 222)], 0.0, "dorsal3", [((346, 206), (392, 184)), ((358, 212), (408, 210)), ((366, 218), (404, 232))]); J("dorsalb", T([(322, 212, 0.0), (348, 192, 0.0), (392, 174, 0.0)], [14, 9, 1], 18), "dorsal3", BROWN, "scales")
    for t, s in (("R", 1), ("L", -1)):
        fin("fin" + t, [(212, 276), (222, 304), (236, 330), (254, 356), (256, 334), (266, 336), (262, 314), (280, 306), (264, 292), (276, 290), (246, 280)], 0.055 * s, "fin" + t, [((224, 286), (250, 346)), ((230, 286), (260, 318))], k_=0.0008 * s, y0=280); J("finb" + t, T([(206, 278, 0.052 * s), (222, 312, 0.075 * s), (252, 354, 0.11 * s)], [13, 7, 1], 16), "fin" + t, BROWN, "scales"); fin("vent" + t, [(332, 268), (318, 280), (306, 290), (322, 290), (328, 304), (338, 294), (354, 314), (352, 292), (366, 292), (350, 276)], 0.026 * s, "body", [((334, 276), (330, 300)), ((338, 276), (352, 306))], k_=0.0008 * s, y0=270)
    for i, (O, rb, z) in enumerate((([(404, 262), (440, 256), (480, 260), (522, 272), (486, 286), (456, 302), (430, 296), (412, 286)], [((420, 272), (510, 272)), ((420, 278), (470, 290))], 0.0), ([(400, 280), (400, 310), (402, 346), (416, 384), (430, 352), (444, 326), (424, 296)], [((410, 292), (416, 370)), ((414, 292), (436, 330))], 0.0), ([(412, 288), (442, 312), (464, 336), (484, 364), (456, 352), (430, 330)], [((422, 300), (470, 350))], 0.014))): fin(f"tail{i}", O, z, "tail", rb)
    J("root", T([(388, 262, 0.0), (416, 280, 0.0), (436, 290, 0.0)], [21, 15, 1], 22), "tail", WHITE, "scales"); [J(f"claw{i}", T([(400, 268, z), ((400 + u) / 2 + 2, (268 + v) / 2, z), (u, v, z)], [10, 7, 0.9], 14), "tail", WHITE, "scales") for i, (u, v, z) in enumerate(((442, 260, 0.012), (398, 312, 0.012), (386, 248, 0.03), (442, 260, -0.012), (398, 312, -0.012)))]
    for i, (L, bn) in enumerate((([(168, 226, 0.0), (176, 200, 0.0), (194, 186, 0.0)], "head"), ([(210, 202, 0.0), (222, 184, 0.0), (246, 172, 0.0)], "dorsal0"), ([(262, 192, 0.0), (284, 184, 0.0), (298, 186, 0.0)], "dorsal2"))): J(f"spike{i}", T(L, [20 - 3 * i, 11, 1], 18), bn, BROWN, "scales")
    for s in (1, -1): J(f"cheek{s}", T([(178, 248, 0.052 * s), (204, 226, 0.072 * s), (226, 212, 0.074 * s)], [22, 15, 1], 18), "head", BROWN, "scales"); J(f"cheekb{s}", T([(184, 280, 0.045 * s), (218, 284, 0.064 * s), (250, 286, 0.06 * s)], [18, 11, 1], 18), "head", BROWN, "scales")
    X = lambda P: B.back(P)[0]; dep = lambda P: P @ N; poly = lambda O, front=0.0, soft=1.3: (lambda P: smoothstep(soft, -soft, U.apart(X(P), O)) * (P @ N > front))
    P2 = lambda O: (lambda P: smoothstep(1.2, -1.2, U.apart(X(P), O))); b.paint(P2([(196, 252), (216, 214), (240, 200), (262, 204), (282, 200), (304, 208), (326, 208), (344, 222), (366, 230), (384, 252), (398, 264), (380, 270), (350, 262), (320, 270), (290, 270), (256, 278), (222, 276), (200, 272)]), OLIVE, on=["body"]); [b.paint(P2(O), WHITE, on=["body"]) for O in ([(214, 268), (240, 254), (290, 244), (340, 244), (392, 262), (390, 268), (340, 252), (290, 252), (244, 262)], [(224, 262), (232, 242), (248, 228), (246, 246), (240, 256)], [(276, 248), (284, 230), (302, 216), (298, 236), (290, 250)], [(328, 246), (336, 230), (354, 222), (350, 238), (342, 250)])]
    from mathutils import Vector
    tree = b.skin(0.007, 4); on = lambda x, y: (lambda h: 0.0 if h is None else 0.6 - (Vector(at(x, y, 0.6)) - h).length)(tree.ray_cast(Vector(at(x, y, 0.6)), Vector(-N))[0]); Z = sibling("zekrom"); Z.B, Z.Q, Z.at = B, Q, at
    for s in (1, -1):
        ray = lambda G, s=s: [np.array(h) for h in (tree.ray_cast(Vector(np.array(at(x, y, 0.0)) + N * 0.35 * s), Vector(-N * s))[0] for x, y in G) if h is not None]
        for i, G in enumerate(([(46, 306), (80, 306), (120, 300), (160, 290), (176, 280)], [(172, 262), (178, 254), (170, 250), (164, 258), (170, 268), (182, 266)])): Lr = ray(G); J(f"line{s}{i}", tube([p + N * s * 0.0004 for p in Lr], [0.0022] * len(Lr), seg=8, per=5), "head", BROWNDK)
        for i, (x, y, l) in enumerate(((82, 304, 18), (116, 300, 13), (64, 306, 13))): h = ray([(x, y)]); h and J(f"tooth{s}{i}", tube([h[0] - UP * 0.005 - N * s * 0.004, h[0] + UP * 0.006 + N * s * 0.003, h[0] + UP * l * Q], [0.009, 0.007, 0.001], seg=12, per=6), "head", WHITE, "shell")
    b.build(voxel=0.0058, smooth=4, band=0.0028, wband=0.034)
    EYE = [(math.cos(t), min(math.sin(t), 0.55 + 0.35 * math.cos(t))) for t in np.linspace(0, 2 * math.pi, 25)[:-1]]
    def look(u, v):
        c = np.tile(srgb(WHITE), (len(u), 1)); c[np.hypot(u + 0.1, v - 0.02) < 0.34] = srgb(INK); return c
    L_.eyes(b, k, B, [(at(141, 268, 0.0), N * 0.95 - E * 0.2 + UP * 0.15), (at(141, 268, 0.0), -N * 0.95 - E * 0.2 + UP * 0.15)], (0.033, 0.033), EYE, look, BROWNLT, rimwide=1.18, cut=(0.2, 0.3), shut=0.95, lw=0.24); k.export(out)


if __name__ == "__main__":
    barraskewda(*args())
