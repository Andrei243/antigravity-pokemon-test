# Goodra (No. 706) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/goodra.py -- <the export's Goodra.glb> <out.glb>
# From its two pictures: the kindest of dragons, all of one soft slope. A long neck out of a pear of a body, violet down
# the front; a small round head with a gentle green eye, two nubs and two long feelers that arch back and curl; arms held
# out, slime at the chin and hands; a heavy tail that curls over, green spots along its side. The body is drawn from the
# right and mirrored (M) so that it goes the way its head looks. On lugia.py's Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, painted = L_.U, L_.C, L_.D, L_.g, L_.painted
LILAC, LILACLT, LILACDK, VIOLET, VIOLETDK, GREEN, GREENLT, SLIME, INK = "#CDB9DE", "#E6D8F0", "#A08CB8", "#9377C2", "#6E569C", "#45A05A", "#7CC888", "#C6DC7A", "#241C30"
B = U.Board(284, 545, 0.0014, 0.0); Q = B.q; M = lambda X: 560 - X; at = lambda X, Y, d=0.0: B.at(M(X), Y, d); hd = lambda X, Y, d=0.0: B.at(258 + (X - 296), Y, d)      # the head's own places


def goodra(src, out):
    k = Kit(src, coat="skin"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=LILAC: b.add(n, s, c, bone)
    A("trunk", tube([at(302, 206, 0.0), at(300, 258, 0.0), at(292, 316, 0.0), at(284, 382, 0.0), at(276, 442, 0.0)], [31 * Q, 36 * Q, 55 * Q, 79 * Q, 84 * Q], seg=40, per=8))
    A("tail", tube([at(246, 440, -0.02), at(180, 452, -0.03), at(116, 434, -0.035), at(76, 384, -0.035), at(72, 338, -0.035), at(96, 314, -0.035), at(116, 326, -0.034), at(108, 344, -0.033)], [68 * Q, 53 * Q, 43 * Q, 30 * Q, 19 * Q, 13.5 * Q, 11 * Q, 8 * Q], seg=28, per=9), "tail")
    for n, L, R, d in (("legR", [(222, 416), (210, 466), (212, 510), (208, 530)], [52, 47, 27, 22], [0.055, 0.085, 0.085, 0.09]), ("legL", [(322, 424), (334, 462), (332, 494), (338, 508)], [46, 38, 22, 18], [-0.03, -0.045, -0.045, -0.04])):
        A(n, tube([at(x, y, e) for (x, y), e in zip(L, d)], [r * Q for r in R], seg=28, per=8), n); x, y = L[-1]
        for i, (dx, dz) in enumerate(((4, 0.022), (18, 0.02), (27, 0.004))):
            A(f"toe{n}{i}", tube([at(x, y, d[-1]), at(x + dx, y + 6, d[-1] + dz)], [16 * Q, 9 * Q], seg=16), n)
    # the arms held out before it
    A("armR", tube([at(258, 326, 0.055), at(286, 330, 0.085), at(322, 304, 0.105), at(358, 284, 0.115)], [30 * Q, 24 * Q, 19 * Q, 14 * Q], seg=22, per=8), "armR"); A("armL", tube([at(320, 316, -0.02), at(360, 318, -0.025), at(400, 304, -0.025), at(424, 298, -0.025)], [26 * Q, 21 * Q, 17 * Q, 13 * Q], seg=22, per=8), "armL")
    for n, h, d, T in (("armR", (358, 284), 0.115, ((14, -12), (18, 0), (8, 9))), ("armL", (424, 298), -0.025, ((13, -8), (15, 4), (4, 10)))):
        for i, (x, y) in enumerate(T):
            A(f"fing{n}{i}", tube([at(*h, d), at(h[0] + x, h[1] + y, d + 0.004)], [11 * Q, 6 * Q], seg=14), n)
    # the head, its nubs, the feelers
    A("skull", ell(hd(294, 146, 0.0), (43 * Q, 42 * Q, 47 * Q), sub=5), "head"); A("snout", tube([hd(290, 168, 0.016), hd(268, 178, 0.024), hd(256, 180, 0.026)], [32 * Q, 24 * Q, 17 * Q], seg=26, per=8), "head"); A("throat", tube([hd(300, 176, 0.0), at(302, 214, 0.0)], [34 * Q, 32 * Q], seg=26), "head")
    A("nubL", tube([hd(270, 122, -0.025), hd(256, 100, -0.03), hd(248, 84, -0.032)], [13 * Q, 11 * Q, 8 * Q], seg=18, per=6), "head"); A("nubR", tube([hd(290, 112, 0.03), hd(290, 92, 0.036), hd(288, 78, 0.038)], [13 * Q, 11 * Q, 8 * Q], seg=18, per=6), "head")
    A("feelR", tube([hd(302, 116, 0.024), hd(318, 80, 0.036), hd(354, 78, 0.045), hd(390, 110, 0.045), hd(420, 164, 0.04), hd(454, 208, 0.036), hd(486, 212, 0.034), hd(504, 192, 0.034)], [21 * Q, 24 * Q, 24 * Q, 20 * Q, 15 * Q, 10.5 * Q, 8.5 * Q, 6.5 * Q], seg=22, per=9), "earR"); A("feelL", tube([hd(296, 112, -0.022), hd(302, 78, -0.036), hd(328, 80, -0.048), hd(346, 124, -0.054), hd(356, 184, -0.054), hd(374, 232, -0.05), hd(392, 236, -0.048), hd(394, 222, -0.048)], [19 * Q, 21 * Q, 20 * Q, 16 * Q, 12.5 * Q, 9 * Q, 7.5 * Q, 6 * Q], seg=20, per=9), "earL")
    X = lambda P: np.stack([560 - B.back(P)[0][:, 0], B.back(P)[0][:, 1]], 1); H = lambda P: np.stack([B.back(P)[0][:, 0] + 38, B.back(P)[0][:, 1]], 1)
    lo = lambda y: np.interp(y, [190, 250, 316, 360, 420, 480, 520], [304, 306, 290, 262, 244, 246, 262]); hi = lambda y: np.interp(y, [190, 300, 360, 420, 520], [400, 400, 400, 400, 400]); b.paint(lambda P: smoothstep(-2, 2, X(P)[:, 0] - np.where(P @ B.N > 0, lo(X(P)[:, 1]), lo(X(P)[:, 1]) + 46)) * smoothstep(190, 198, X(P)[:, 1]), VIOLET, on=["trunk", "throat"])
    b.paint(lambda P: smoothstep(-2, 2, H(P)[:, 1] - np.interp(H(P)[:, 0], [240, 262, 300, 336], [184, 184, 188, 178])), VIOLET, on=["skull", "snout", "throat"]); b.paint(lambda P: smoothstep(-2, 2, X(P)[:, 1] - np.interp(X(P)[:, 0], [40, 74, 116, 180, 250], [396, 430, 452, 468, 474])), VIOLET, on=["tail"])
    b.paint(lambda P: 0.55 * smoothstep(0.0, -0.12, P @ B.N), LILACDK, on=["trunk", "tail", "leg", "arm", "skull", "feel"]); b.paint(lambda P: 0.6 * np.exp(-((X(P)[:, 0] - 204) / 20) ** 2 - ((X(P)[:, 1] - 436) / 26) ** 2) * (P @ B.N > 0.05), LILACLT, on=["leg"]); b.paint(lambda P: 0.6 * np.exp(-((H(P)[:, 0] - 286) / 20) ** 2 - ((H(P)[:, 1] - 120) / 12) ** 2), LILACLT, on=["skull"])
    for x, y, rx, ry in ((89, 430, 13, 18), (124, 448, 14, 20), (160, 456, 13, 20)):
        b.paint(lambda P, x=x, y=y, rx=rx, ry=ry: smoothstep(1.08, 0.94, np.hypot((X(P)[:, 0] - x) / rx, (X(P)[:, 1] - y) / ry)), GREEN, on=["tail"])
    for x, y, rx, ry in ((322, 164, 9, 14), (334, 186, 7, 10)):
        b.paint(lambda P, x=x, y=y, rx=rx, ry=ry: smoothstep(1.08, 0.94, np.hypot((H(P)[:, 0] - x) / rx, (H(P)[:, 1] - y) / ry)), GREEN, on=["skull", "throat"])
    # slime: at the chin and at each wrist
    def drip(n, bone, P):
        for i, (p, L, r) in enumerate(P):
            p = np.array(p); k.add(f"drip{n}{i}", outward(tube([p + (0, 0, 3 * Q), p - (0, 0, L * 0.55 * Q), p - (0, 0, L * Q)], [r * 0.85 * Q, r * 0.62 * Q, r * 0.95 * Q], seg=14, per=6)), SLIME, bone, fuse=False, surface="skin")
    drip("c", "head", [(hd(264, 198, 0.038), 18, 7), (hd(276, 200, 0.044), 32, 8), (hd(288, 200, 0.044), 20, 7)]); drip("r", "armR", [(at(320, 318, 0.112), 24, 7), (at(334, 312, 0.116), 32, 8), (at(346, 302, 0.118), 20, 7)]); drip("l", "armL", [(at(378, 324, -0.018), 22, 7), (at(392, 320, -0.016), 32, 8), (at(404, 314, -0.016), 18, 7)])
    tree = b.skin(0.0064, 4); S = np.array(C.spline([(*p, 0) for p in ((250, 186), (266, 192), (286, 186), (298, 174))], per=8))[:, :2]; J = [tree.ray_cast(Vector(hd(x, y, 0.6)), Vector(-B.N))[0] for x, y in S]; J = [np.array(p) for p in J if p is not None]; n = len(J); k.add("smile", outward(tube(J, [0.0021 * min(1, 0.3 + 5 * min(j, n - 1 - j) / n) for j in range(n)], seg=8, per=1)), VIOLETDK, "head", fuse=False)
    ob = b.build(voxel=0.0062, smooth=4, band=0.004, wband=0.045); C.share(ob, "tail", "body", 0.55); C.share(ob, "armR", "body", 0.8); C.share(ob, "armL", "body", 0.8); C.share(ob, "head", "body", 0.7); C.share(ob, "earR", "head", 0.6); C.share(ob, "earL", "head", 0.6)
    EYE = [(-0.85, -0.5), (-0.95, 0.3), (-0.4, 0.95), (0.4, 0.98), (0.95, 0.35), (0.85, -0.5), (0.3, -0.98), (-0.4, -0.95)]
    def look(u, v):
        c = np.tile(srgb("#F6F6F8"), (len(u), 1)); q = np.hypot((u + 0.1) / 0.62, (v + 0.02) / 0.78); c[q < 1] = srgb("#3C9A4C"); c[(q < 0.8) & (v < -0.05)] = srgb(GREENLT); c[np.hypot((u + 0.1) / 0.22, (v - 0.02) / 0.42) < 1] = srgb(INK); c[np.hypot((u + 0.26) / 0.16, (v - 0.38) / 0.18) < 1] = 1.0; return c
    L_.eyes(b, k, B, [(hd(294, 160, 0.0), B.N * s - B.E * 0.42 + np.array([0, 0, 0.04])) for s in (1, -1)], (0.0165, 0.023), EYE, look, LILAC, rimwide=1.1, cut=(0.12, 0.3), shut=1.0, lw=0.24); k.export(out)


if __name__ == "__main__":
    goodra(*args())
