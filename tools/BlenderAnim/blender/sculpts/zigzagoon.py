# Zigzagoon (No. 263) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/zigzagoon.py -- <the export's Zigzagoon.glb> <out.glb>
# From its two pictures: a raccoon drawn in one line that never went straight. Rows of brown and cream bristles laid over
# one another from the cheek to the brush of a tail, a bandit's mask and round, honest eyes. In the picture's pixels (560)
# on latias.py's shortened Board, turned toward the viewer.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
BROWN, BROWNLT, BROWNDK, CREAM, CREAMDK, BLACK, IRIS, NOSE, WHITE, INK = "#86664C", "#A8866A", "#553E2C", "#F2EAD6", "#BEB29C", "#2C2A30", "#8E5A30", "#2A2830", "#FAFAF8", "#17131A"
B = L_.Short(280, 550, 0.0019, 0.84); Q = B.q; at = lambda x, y, d: B.at(x, y, d - 0.61 * B.k * (x - B.X0) * B.q); E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def zigzagoon(src, out):
    k = Kit(src, coat="fur"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=BROWN: b.add(n, s, c, bone); T = lambda L, R, sg=28: tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=9); J = lambda n, s, bone, c, m="skin": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    A("skull", ell(at(136, 428, 0.0), (68 * Q, 64 * Q, 66 * Q), sub=5), "head"); A("snout", T([(118, 448, 0.0), (94, 460, 0.0), (80, 462, 0.0)], [42, 26, 15], 28), "head"); A("trunk", T([(170, 430, 0.0), (236, 424, 0.0), (300, 424, 0.0), (352, 418, 0.0)], [66, 82, 84, 66], 44)); A("rump", T([(340, 414, 0.0), (390, 376, 0.0), (430, 352, 0.0)], [62, 50, 34], 36), "tail")
    # rows of bristles, each laid over the next one behind
    ax = np.array(C.spline([at(168, 432, 0.0), at(236, 424, 0.0), at(300, 422, 0.0), at(350, 408, 0.0), at(396, 372, 0.0), at(440, 348, 0.0), at(470, 336, 0.0)], per=10)); RR = np.interp(np.arange(61), [0, 10, 20, 30, 40, 50, 60], [62, 82, 86, 72, 58, 42, 18]) * Q
    ROW = [(4, 19, BROWN, 0.066), (11, 20, CREAM, 0.070), (18, 20, BROWN, 0.070), (25, 19, CREAM, 0.070), (32, 17, BROWN, 0.068), (39, 15, CREAM, 0.068), (46, 12, BROWN, 0.064), (52, 10, CREAM, 0.066), (57, 7, CREAM, 0.066)]; Vz = []
    for i, (j, n, col, L) in enumerate(ROW):
        c = ax[j]; d = unit(*(ax[min(j + 3, 60)] - ax[max(j - 3, 0)])); s = unit(*np.cross(d, UP)); t = np.cross(s, d); r = RR[j]; bn = "head" if i == 0 else "body" if j < 32 else "tail"
        for m in range(n):
            a = 2 * math.pi * (m + 0.5 * (i % 2)) / n; v = s * math.cos(a) + t * math.sin(a); w = 2 * math.pi * r / n; o = c + v * r; g_ = np.cross(d, v); rise = 0.30 if v @ UP > -0.3 else 0.12; tip = o + d * L + v * L * rise; J(f"row{i}_{m}", hull([o - d * L * 0.75 - g_ * w * 0.75 - v * 0.004, o - d * L * 0.75 + g_ * w * 0.75 - v * 0.004, o - g_ * w * 0.62 + v * 0.006, o + g_ * w * 0.62 + v * 0.006, o + v * 0.016 - d * L * 0.05, o - v * 0.012, tip], merge=2), bn, col, "fur")
    # ears of three points, the feet
    for s, x, y, z in (("L", 108, 384, -0.055), ("R", 204, 398, 0.10)):
        for i, (u, v) in enumerate(((-24, -40), (0, -46), (24, -34)) if s == "L" else ((-6, -44), (20, -40), (40, -20))):
            J(f"ear{s}{i}", T([(x, y + 14, z * 0.75), (x + u * 0.6, y + v * 0.35, z), (x + u, y + v, z)], [18, 13, 0.8], 14), "ear" + s, BROWN, "fur")
    for n, L, R, col, bn in (("foreR", [(222, 482, 0.07), (206, 516, 0.10), (186, 536, 0.115)], (34, 22, 18), CREAM, "legR"), ("foreL", [(172, 476, -0.065), (150, 506, -0.075), (138, 516, -0.07)], (30, 20, 16), CREAM, "legL"), ("hindR", [(330, 478, 0.06), (326, 506, 0.085), (308, 514, 0.09)], (38, 24, 17), BROWN, "hindR"), ("hindL", [(300, 474, -0.07), (290, 500, -0.095), (274, 508, -0.09)], (34, 22, 16), BROWN, "hindL")):
        A(n, T(L, R, 24), bn, col); x, y, d = L[2]
        for i in (-1, 0, 1):
            J(f"claw{n}{i}", T([(x - 8, y + 5, d + i * 0.015), (x - 17, y + 9, d + 0.004 + i * 0.018), (x - 25, y + 16, d + 0.004 + i * 0.019)], [8.5, 6.5, 0.8], 12), bn, WHITE, "shell")
    J("nose", ell(at(77, 460, 0.0), (12 * Q, 13 * Q, 10 * Q), sub=4), "head", NOSE)
    X = lambda P: B.back(P)[0]; dep = lambda P: P @ N + 0.61 * B.k * (B.back(P)[0][:, 0] - B.X0) * Q; poly = lambda O, front=0.0, soft=1.3: (lambda P: smoothstep(soft, -soft, U.apart(X(P), O)) * (dep(P) > front))
    HD = ["skull", "snout"]; MK = [(74, 412), (96, 398), (130, 402), (158, 418), (164, 446), (150, 470), (126, 470), (104, 452), (78, 446)]; b.paint(lambda P: 0.4 * smoothstep(470, 510, X(P)[:, 1]), BROWNDK, on=["skull", "trunk"]); b.paint(lambda P: smoothstep(1.4, -1.4, U.apart(X(P), MK)), BLACK, on=HD); b.paint(lambda P: 0.5 * np.exp(-((X(P)[:, 0] - 144) / 34) ** 2 - ((X(P)[:, 1] - 380) / 12) ** 2), BROWNLT, on=["skull"]); b.paint(lambda P: 0.5 * smoothstep(500, 540, X(P)[:, 1]), CREAMDK, on=["fore"])
    from mathutils import Vector
    tree = b.skin(0.007, 4); on = lambda x, y: (lambda h: 0.0 if h is None else 0.6 - (Vector(at(x, y, 0.6)) - h).length)(tree.ray_cast(Vector(at(x, y, 0.6)), Vector(-N))[0]); Z = sibling("zekrom"); Z.B, Z.Q, Z.at = B, Q, at
    for s in (1, -1):
        P = [tree.ray_cast(Vector(np.array(at(x, y, 0.0)) + N * 0.35 * s), Vector(-N * s))[0] for x, y in ((90, 476), (100, 482), (110, 477), (122, 486), (134, 480))]; P = [np.array(p) + N * s * 0.0004 for p in P if p is not None]; J(f"mouth{s}", tube(P, [0.002] * len(P), seg=8, per=5), "head", INK)
    b.build(voxel=0.0066, smooth=4, band=0.003, wband=0.034)
    a = np.linspace(0, 2 * math.pi, 25)[:-1]; EYE = [(math.cos(t), math.sin(t)) for t in a]
    def look(u, v):
        q = np.hypot(u, v); c = np.tile(srgb(IRIS), (len(u), 1)); c[q > 0.86] = srgb("#C89A62"); c[q < 0.56] = srgb(INK); c[np.hypot(u + 0.12, v - 0.4) < 0.24] = srgb(WHITE); return c
    L_.eyes(b, k, B, [(at(130, 436, 0.0), N * 0.94 - E * 0.28 + UP * 0.08), (at(130, 436, 0.0), -N * 0.94 - E * 0.28 + UP * 0.08)], (0.035, 0.037), EYE, look, "#8E7462", rimwide=1.04, cut=(0.25, 0.45), shut=0.9, lw=0.2); k.export(out)


if __name__ == "__main__":
    zigzagoon(*args())
