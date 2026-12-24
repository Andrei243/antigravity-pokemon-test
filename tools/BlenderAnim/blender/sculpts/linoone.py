# Linoone (No. 264) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/linoone.py -- <the export's Linoone.glb> <out.glb>
# From its two pictures: an arrow with fur on. Stretched flat out at the top of its run, nose to tail-tip in one line, a
# brown arrow drawn down its back and another through each eye. In the picture's pixels (560) on latias.py's shortened
# Board, turned toward the viewer.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
CREAM, CREAMLT, CREAMDK, BROWN, BROWNDK, BLUE, CLAW, NOSE, WHITE, INK = "#EAE0D4", "#FAF6EE", "#B4A698", "#8E6E54", "#5E4632", "#3EA8E0", "#F6F4F2", "#5C5054", "#FAFAF8", "#17131A"
B = L_.Short(275, 550, 0.0017, 0.82); Q = B.q; at = lambda x, y, d: B.at(x, y, d - 0.61 * B.k * (x - B.X0) * B.q); E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def linoone(src, out):
    k = Kit(src, coat="fur"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=CREAM: b.add(n, s, c, bone); T = lambda L, R, sg=28: tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=9); J = lambda n, s, bone, c, m="skin": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    A("snout", T([(46, 494, 0.0), (70, 486, 0.0), (104, 470, 0.0)], [9, 21, 36], 28), "head"); A("skull", T([(98, 470, 0.0), (134, 456, 0.0), (172, 444, 0.0)], [36, 42, 46], 36), "head"); A("trunk", T([(160, 446, 0.0), (220, 436, 0.0), (280, 436, 0.0), (328, 450, 0.0), (362, 446, 0.0)], [46, 50, 52, 54, 40], 40))
    sibling("hydreigon").B = B; P = [at(*p) for p in ((346, 432, 0.0), (400, 424, 0.0), (452, 420, 0.0), (492, 396, 0.0), (520, 362, 0.0))]; A("tail", sibling("hydreigon").squash(tube(P, [q * Q for q in (38, 30, 31, 24, 2)], seg=30, per=10), P, 0.8), "tail"); J("tailb", T([(440, 432, 0.0), (480, 426, 0.0), (506, 396, 0.0)], [24, 18, 0.8], 20), "tail", BROWN, "fur")
    for n, L, R, bn, u in (("foreR", [(172, 472, 0.045), (134, 502, 0.075), (100, 526, 0.09)], (32, 22, 17), "legR", -1), ("foreL", [(150, 466, -0.045), (104, 490, -0.085), (68, 504, -0.10)], (30, 20, 15), "legL", -1), ("hindR", [(352, 462, 0.04), (390, 478, 0.07), (412, 492, 0.08)], (38, 22, 16), "hindR", 1), ("hindL", [(350, 466, -0.045), (380, 492, -0.08), (400, 510, -0.09)], (36, 22, 16), "hindL", 1)):
        A(n, T(L, R, 24), bn); x, y, d = L[2]
        for i in (-1, 0, 1):
            J(f"claw{n}{i}", T([(x + u * 6, y + 6, d + i * 0.014), (x + u * 18, y + 13, d + 0.004 + i * 0.017), (x + u * 30, y + 25, d + 0.004 + i * 0.018)], [8.5, 7, 0.8], 14), bn, CLAW, "shell")
    for s, x, y, z in (("R", 128, 440, 0.052), ("L", 94, 428, -0.045)):
        for i, (u, v) in enumerate(((-10, -26), (6, -30), (20, -24))):
            J(f"tuft{s}{i}", T([(x + u * 0.2, y + 6, z * 0.85), (x + u * 0.6, y + v * 0.5, z), (x + u, y + v, z)], [9, 7, 0.8], 12), "ear" + s, CREAMLT, "fur")
    J("nose", ell(at(43, 494, 0.0), (9 * Q, 10 * Q, 8 * Q)), "head", NOSE)
    for s in (1, -1):
        for i, (x, y) in enumerate(((206, 462), (214, 474), (208, 484))):
            J(f"cheek{s}{i}", T([(x - 26, y - 2, s * 0.066), (x - 6, y, s * 0.082), (x + 18, y + 3, s * 0.082)], [11, 9, 0.8], 12), "head", CREAM, "fur")
    X = lambda P: B.back(P)[0]; dep = lambda P: P @ N + 0.61 * B.k * (B.back(P)[0][:, 0] - B.X0) * Q; poly = lambda O, front=0.0, soft=1.3: (lambda P: smoothstep(soft, -soft, U.apart(X(P), O)) * (dep(P) > front))
    ALL = ["snout", "skull", "trunk", "tail"]; side = [(66, 488), (96, 464), (140, 436), (208, 420), (200, 432), (236, 436), (216, 444), (228, 456), (200, 454), (206, 468), (160, 462), (120, 474), (92, 494)]; back = [(240, 436), (270, 422), (330, 418), (400, 430), (460, 426), (504, 398), (500, 426), (468, 452), (420, 456), (360, 444), (300, 432)]
    b.paint(lambda P: 0.4 * smoothstep(456, 500, X(P)[:, 1]), CREAMDK, on=["trunk"]); b.paint(lambda P: smoothstep(1.3, -1.3, U.apart(X(P), side)) * (np.abs(dep(P)) > 0.012), BROWN, on=ALL); b.paint(lambda P: smoothstep(1.3, -1.3, U.apart(X(P), back)) * (np.abs(dep(P)) > 0.02), BROWN, on=ALL)
    top = lambda P: 0.016 + 0.010 * smoothstep(60, 150, X(P)[:, 0]) * smoothstep(330, 200, X(P)[:, 0]) - 0.03 * smoothstep(290, 350, X(P)[:, 0]); lvl = lambda P: np.interp(X(P)[:, 0], [40, 100, 170, 280, 330, 520], [494, 470, 446, 436, 448, 380]); b.paint(lambda P: smoothstep(0.0016, -0.0016, np.abs(dep(P)) - top(P)) * (X(P)[:, 1] < lvl(P)) * (X(P)[:, 0] > 60), BROWN, on=ALL)
    from mathutils import Vector
    tree = b.skin(0.007, 4); on = lambda x, y: (lambda h: 0.0 if h is None else 0.6 - (Vector(at(x, y, 0.6)) - h).length)(tree.ray_cast(Vector(at(x, y, 0.6)), Vector(-N))[0]); Z = sibling("zekrom"); Z.B, Z.Q, Z.at = B, Q, at
    b.build(voxel=0.0056, smooth=4, band=0.0028, wband=0.03)
    EYE = [(-1.0, -0.3), (0.0, 0.15), (1.0, 0.75), (0.85, -0.2), (0.3, -0.85), (-0.5, -0.85)]
    def look(u, v):
        c = np.tile(srgb(BLUE), (len(u), 1)); c[np.hypot((u + 0.05) / 0.2, (v + 0.25) / 0.45) < 1] = srgb(INK); c[np.hypot(u + 0.22, v + 0.05) < 0.13] = srgb(WHITE); return c
    L_.eyes(b, k, B, [(at(92, 478, 0.0), N * 0.92 - E * 0.3 + UP * 0.1), (at(92, 478, 0.0), -N * 0.92 - E * 0.3 + UP * 0.1)], (0.0245, 0.0185), EYE, look, BROWN, rimwide=1.14, cut=(0.18, 0.5), shut=1.0, lw=0.24); k.export(out)


if __name__ == "__main__":
    linoone(*args())
