# Dragalge (No. 691) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/dragalge.py -- <the export's Dragalge.glb> <out.glb>
# From its two pictures: a sea dragon that would pass for weed. A crown of red leaves over a thin mean snout, a banded lilac body bent
# like a hook inside a brown rind of branches, two great leaves for fins and a rag of kelp at the end of it. In the
# picture's pixels (560) on latias.py's shortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
BROWN, BROWNLT, BROWNDK, LILAC, LILACDK, RED, REDLT, REDDK, OLIVE, EYE_, INK = "#97684A", "#B98C6C", "#6A4430", "#C89CCB", "#8E6494", "#D44A55", "#EC8088", "#92283A", "#98A05A", "#E23C46", "#17131A"
B = L_.Short(270, 500, 0.0021, 0.82); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def leaf(J, n, P, w, bone, col, thick=0.012, m="leaf", back=None):
    """A long leaf along points of the world, widest past its middle, pointed at both ends, a keel down it."""
    P = [np.array(p) for p in P]; f = np.linspace(0, len(P) - 1, 15); C = np.stack([np.interp(f, range(len(P)), [p[j] for p in P]) for j in range(3)], 1); C[1:-1] = (C[:-2] + C[1:-1] * 2 + C[2:]) / 4; t = np.gradient(C, axis=0); t = t / np.linalg.norm(t, axis=1)[:, None]; g_ = np.array(back if back is not None else N, float); s = np.cross(t, g_); s = s / np.linalg.norm(s, axis=1)[:, None]; m_ = np.cross(s, t); h = np.interp(np.linspace(0, 1, 15), [0, 0.12, 0.35, 0.62, 0.85, 1], [0.18, 0.45, 0.85, 1.0, 0.62, 0.02]) * w * Q; k_ = np.interp(np.linspace(0, 1, 15), [0, 0.5, 1], [0.7, 1, 0.1]) * thick
    V = np.concatenate([[c - a * r, c + b_ * k * 0.5, c + a * r, c - b_ * k * 0.5] for c, a, b_, r, k in zip(C, s, m_, h, k_)]); F = [[i * 4 + j, i * 4 + (j + 1) % 4, i * 4 + 4 + (j + 1) % 4, i * 4 + 4 + j] for i in range(14) for j in range(4)] + [[3, 2, 1, 0], [56, 57, 58, 59]]; J(n, (V, F), bone, col, m)


def dragalge(src, out):
    k = Kit(src, coat="leather"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=LILAC: b.add(n, s, c, bone); T = lambda L, R, sg=28: tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=9); J = lambda n, s, bone, c, m="skin": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    M = [(150, 206), (182, 226), (222, 238), (262, 246), (284, 274), (272, 314), (252, 352), (286, 344), (326, 352), (352, 382), (358, 418)]; R = [17, 24, 35, 42, 38, 27, 15, 17, 18, 12, 7]; A("body", T([(*p, 0.0) for p in M[:7]], R[:7], 40)); A("tail", T([(*p, 0.0) for p in M[6:]], R[6:], 30)); A("neck", T([(162, 214, 0.0), (140, 200, 0.0), (128, 188, 0.0)], [19, 20, 24], 28), "head", BROWN); A("skull", ell(at(130, 184, 0.0), (31 * Q, 26 * Q, 25 * Q), sub=5), "head", BROWN); A("snout", T([(118, 196, 0.0), (92, 208, 0.0), (54, 208, 0.0)], [16, 11, 3], 24), "head", BROWN)
    lf = lambda n, L, w, bone, col, th=0.012, bk=None: leaf(J, n, [at(*p) for p in L], w, bone, col, th, "leaf", bk)
    # the crown
    lf("crownL", [(136, 160, -0.03), (104, 138, -0.05), (62, 112, -0.07)], 26, "head", RED, 0.018, N * 0.8 + UP * 0.6); lf("crownR", [(130, 164, 0.03), (196, 138, 0.055), (284, 120, 0.075)], 24, "head", RED, 0.018, N * 0.8 + UP * 0.6); lf("crownF", [(156, 156, 0.0), (118, 172, 0.022), (84, 192, 0.02)], 22, "head", RED, 0.02, N * 0.6 + UP * 0.8); lf("crownU", [(138, 160, 0.0), (178, 118, 0.0), (216, 70, 0.0)], 15, "head", REDLT, 0.016); lf("crownB", [(140, 162, -0.02), (186, 150, -0.07), (236, 146, -0.12)], 22, "head", REDDK, 0.018, N * 0.6 + UP * 0.8); lf("crownC", [(136, 160, 0.02), (122, 132, 0.06), (108, 104, 0.09)], 20, "head", RED, 0.018)
    lf("reedA", [(140, 150, -0.01), (142, 114, -0.012), (160, 94, -0.012), (164, 66, -0.012)], 9, "head", OLIVE, 0.012); lf("reedB", [(156, 152, 0.012), (190, 122, 0.016), (212, 106, 0.016), (234, 74, 0.016)], 10, "head", OLIVE, 0.012); lf("lash", [(152, 170, 0.0), (204, 164, 0.0), (240, 146, 0.0)], 11, "head", BROWN, 0.012); lf("lashb", [(154, 180, 0.012), (200, 184, 0.016), (238, 172, 0.016)], 10, "head", BROWN, 0.012)
    # the rind: branches along its back
    J("ridge", T([(150, 190, 0.0), (190, 208, 0.0), (240, 206, 0.0), (284, 216, 0.0), (314, 244, 0.0), (322, 280, 0.0), (300, 326, 0.0), (268, 360, 0.0), (234, 374, 0.0)], [8, 9, 9, 10, 11, 10, 8, 7, 1], 20), "body", BROWN, "leather"); J("ridgeb", T([(256, 366, 0.0), (292, 364, 0.0), (326, 374, 0.0), (344, 396, 0.0), (360, 414, 0.0), (362, 432, 0.0)], [6, 5.5, 5.5, 5.5, 7, 8], 18), "body", BROWN, "leather")
    for i, (L, r) in enumerate((([(242, 208, 0.0), (270, 214, 0.0), (276, 198, 0.0)], 8), ([(300, 234, 0.0), (326, 224, 0.0), (340, 192, 0.0)], 10), ([(318, 262, 0.0), (332, 254, 0.0), (342, 230, 0.0)], 9), ([(316, 286, 0.0), (332, 284, 0.0), (344, 262, 0.0)], 9), ([(306, 246, 0.02), (324, 240, 0.055), (336, 218, 0.075)], 8), ([(306, 246, -0.02), (324, 240, -0.055), (336, 218, -0.075)], 8))): J(f"thorn{i}", T(L, [r, r * 0.8, 0.8], 16), "body", BROWN, "leather")
    J("twig", T([(196, 200, 0.0), (236, 194, 0.0), (276, 200, 0.0), (320, 186, 0.0), (358, 176, 0.0), (396, 182, 0.0)], [6, 6.5, 7, 6, 5, 0.8], 16), "head", BROWN, "leather"); [J(f"bud{i}", T([(x, y, 0.0), (u, v, 0.0)], [5, 0.8], 12), "head", BROWN, "leather") for i, (x, y, u, v) in enumerate(((250, 196, 236, 180), (344, 180, 356, 164)))]
    # the leaves it swims with
    for t, L, LF, bone, s in (("R", [(246, 262, 0.07), (268, 282, 0.10), (306, 302, 0.115)], [(290, 292, 0.112), (340, 306, 0.122), (420, 330, 0.13), (524, 354, 0.125)], "armR", 1), ("L", [(232, 268, -0.06), (200, 280, -0.09), (164, 294, -0.10)], [(180, 288, -0.10), (138, 298, -0.108), (96, 314, -0.112), (34, 322, -0.11)], "armL", -1)):
        J("limb" + t, T(L, [11, 9, 7], 18), bone, BROWN, "leather"); lf("fin" + t, LF, 27 if s > 0 else 20, bone, BROWN, 0.02, N * 0.75 + UP * 0.65); J("spur" + t, T([L[1], (L[1][0] + 24 * s, L[1][1] - 8, L[1][2]), (L[1][0] + 22 * s, L[1][1] - 24, L[1][2])], [6, 5, 0.8], 14), bone, BROWN, "leather"); J("spurb" + t, T([L[2], (L[2][0] + 14 * s, L[2][1] - 14, L[2][2]), (L[2][0] + 10 * s, L[2][1] - 30, L[2][2])], [6, 5, 0.8], 14), bone, BROWN, "leather")
    for i, (x, y, w, z) in enumerate(((290, 406, 11, 0.03), (226, 444, 15, 0.0), (240, 490, 15, 0.03), (330, 482, 12, 0.0), (270, 466, 14, -0.05), (262, 424, 12, -0.04))): lf(f"kelp{i}", [(364, 426, 0.0), ((364 + x) / 2, (426 + y) / 2 - 3, z * 0.7), (x, y, z)], w, "body", BROWN, 0.016)
    X = lambda P: B.back(P)[0]; dep = lambda P: P @ N; poly = lambda O, front=0.0, soft=1.3: (lambda P: smoothstep(soft, -soft, U.apart(X(P), O)) * (P @ N > front))
    S = np.array(M, float)
    def along(P):
        x = X(P); q = np.concatenate([S[i] + (S[i + 1] - S[i]) * f for i in range(len(S) - 1) for f in np.linspace(0, 1, 13)[:-1]]).reshape(-1, 2); i = np.argmin(((x[:, None] - q[None]) ** 2).sum(2), 1); return i / 12.0
    b.paint(lambda P: 0.7 * smoothstep(0.05, 0.025, np.abs((along(P) * 2.2) % 1 - 0.5)), LILACDK, on=["body", "tail"]); b.paint(lambda P: 0.35 * smoothstep(0.02, -0.08, dep(P)), LILACDK, on=["body"]); b.paint(lambda P: smoothstep(1.2, -1.2, U.apart(X(P), [(122, 180), (142, 172), (156, 182), (152, 202), (138, 212), (122, 200)])), LILAC, on=["skull", "neck"])
    b.build(voxel=0.0058, smooth=4, band=0.003, wband=0.034)
    EYE = [(-0.95, -0.3), (-0.1, 0.35), (0.95, 0.75), (0.9, 0.0), (0.4, -0.75), (-0.4, -0.8)]
    def look(u, v):
        c = np.tile(srgb(EYE_), (len(u), 1)); c[np.hypot((u + 0.05) / 0.22, (v + 0.05) / 0.34) < 1] = srgb(INK); return c
    L_.eyes(b, k, B, [(at(134, 190, 0.0), N * 0.95 - E * 0.25), (at(134, 190, 0.0), -N * 0.95 - E * 0.25)], (0.029, 0.026), EYE, look, LILAC, rimwide=1.1, cut=(0.2, 0.3), shut=0.95, lw=0.24); k.export(out)


if __name__ == "__main__":
    dragalge(*args())
