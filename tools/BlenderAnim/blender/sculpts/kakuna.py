# Kakuna (No. 14) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/kakuna.py -- <the export's Kakuna.glb> <out.glb>
# From its two pictures: a yellow pod that glowers. A helmet of a head drawn down over slanted black eyes, two folded
# collars with pointed flaps, a blade like a tie down its front between folded limbs, and a ringed point below. In the
# picture's pixels (560) on latias.py's Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g = L_.U, L_.C, L_.D, L_.g
YELLOW, YELLOWLT, YELLOWDK, BLACK, WHITE, INK = "#E8C63A", "#F8E67E", "#A8821E", "#1E1A1E", "#FAFAF8", "#17131A"
B = L_.Short(280, 552, 0.0019, 0.95); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def kakuna(src, out):
    k = Kit(src, coat="shell"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=YELLOW: b.add(n, s, c, bone)
    def helm(V):
        V = V.copy(); V[:, 2] = np.where(V[:, 2] < 0, V[:, 2] * 0.36, V[:, 2]); return V
    A("helmet", ell(at(280, 238, 0.0), (110 * Q, 104 * Q, 114 * Q), deform=helm, sub=5)); A("brim", ell(at(280, 244, 0.0), (108 * Q, 102 * Q, 26 * Q), sub=5))
    A("pod", tube([at(292, 310, 0.0), at(294, 368, 0.0), at(282, 430, 0.0), at(262, 486, 0.0), at(248, 526, 0.0)], [90 * Q, 88 * Q, 70 * Q, 45 * Q, 25 * Q], seg=48, per=10))
    A("collar1", ell(at(284, 300, 0.0), (105 * Q, 100 * Q, 34 * Q), sub=5)); A("collar2", ell(at(286, 336, 0.0), (102 * Q, 98 * Q, 34 * Q), sub=5))
    K_ = sibling("krabby"); K_.at, K_.N = at, N; on = K_.seat(b); P = lambda x, y, d: at(x, y, on(x, y) + d)
    # the flaps, the tie, the folded limbs
    dep = lambda u, v: np.vectorize(lambda a, c: on(float(a), float(c)))(u, v) + 0.006
    for i, O in enumerate(([(232, 284), (300, 280), (374, 296), (370, 316), (308, 342), (256, 314)], [(238, 320), (300, 318), (370, 324), (366, 346), (308, 376), (260, 350)], [(230, 284), (192, 290), (188, 310), (206, 330), (228, 314)], [(230, 320), (194, 326), (192, 346), (208, 364), (228, 350)])):
        L_.pad(b, B, f"flap{i}", O, dep, YELLOW if i % 2 == 0 else "#DCB834", "body", thick=0.024, step=5.0)
    for i, (L, R) in enumerate((([(340, 372), (334, 414), (306, 452), (270, 470)], [22, 25, 23, 15]), ([(306, 376), (296, 416), (268, 452)], [17, 19, 12]), ([(200, 366), (206, 410), (226, 444)], [15, 17, 11]))):
        A(f"limb{i}", tube([P(x, y, -0.012) for x, y in L], [r * Q for r in R], seg=22, per=9))
    sibling("hydreigon").B = B; d0 = on(236, 330)
    for n, L, R, up in (("tie", [(238, 290), (236, 334), (234, 380), (232, 448)], [10, 25, 21, 1.5], 0.012), ("point", [(238, 268), (237, 284), (235, 312)], [17, 17, 1.5], 0.02)):
        Z = [at(x, y, max(on(x, y), d0 - 0.02) + up) for x, y in L]; V, F = outward(sibling("hydreigon").squash(tube(Z, [r * Q for r in R], seg=20, per=10), Z, 0.55)); b.add(n, (V, F), YELLOW, "body", fuse=False, surface="shell")
    X = lambda P: B.back(P)[0]; dep = lambda P: P @ N; line = lambda y, s=0.0008: (lambda P: 0.85 * smoothstep(3.0, 1.0, np.abs(X(P)[:, 1] - y + s * (X(P)[:, 0] - 262) ** 2 * np.sign(dep(P)))))
    for y in (476, 510):
        b.paint(line(y), YELLOWDK, on=["pod"])
    b.paint(lambda P: 0.8 * smoothstep(5, 1.5, np.abs(X(P)[:, 1] - 275)), YELLOWDK, on=["helmet", "brim", "collar1"]); b.paint(lambda P: 0.45 * smoothstep(0.02, -0.16, dep(P)), YELLOWDK); b.paint(lambda P: 0.4 * smoothstep(380, 520, X(P)[:, 1]), YELLOWDK, on=["pod", "limb"]); b.paint(lambda P: 0.7 * np.exp(-((X(P)[:, 0] - 246) / 34) ** 2 - ((X(P)[:, 1] - 158) / 16) ** 2) * (dep(P) > 0), YELLOWLT, on=["helmet"])
    b.build(voxel=0.0062, smooth=3, band=0.004, wband=0.03)
    EYE = [tuple(p[:2]) for p in C.spline([(x, y, 0) for x, y in ((-0.95, -0.85), (-0.45, 0.25), (0.2, 0.9), (0.75, 0.9), (0.95, 0.2), (0.75, -0.4), (0.0, -0.75))], per=3, closed=True)]
    def look(u, v):
        c = np.tile(srgb(BLACK), (len(u), 1)); c[np.hypot((u + 0.62) * 0.9 + (v + 0.42) * 0.35, (v + 0.42) * 0.9 - (u + 0.62) * 0.45) < 0.27] = srgb(WHITE); return c
    L_.eyes(b, k, B, [(at(282, 223, 0.0), N * 0.98 + E * 0.1), (at(184, 220, 0.0), N * 0.58 - E * 0.81)], (0.066, 0.047), EYE, look, YELLOW, rimwide=1.03, cut=(0.2, 0.55), shut=0.9, lw=0.2); k.export(out)


if __name__ == "__main__":
    kakuna(*args())
