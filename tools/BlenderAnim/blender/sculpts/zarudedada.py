# Zarude's Dada, built by zarude.py's own function: the same ape with the pink cloak it was given wound about its
# neck in folds, its ragged end hanging behind the shoulder.
#   blender --background --factory-startup --python sculpts/zarudedada.py -- <the export's Zarude-Dada.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import tube, outward, srgb, smoothstep, args, sibling

z = sibling("zarude"); Q, at, N, UP, squash = z.Q, z.at, z.N, z.UP, z.squash
PINK, PINKDK, PINKLT = "#DC78D2", "#A84C9E", "#F0A0E6"


def fold(b, n, L, R, flat=0.7):
    P = [at(*p) for p in L]; sibling("hydreigon").B = z.B; V, F = outward(squash(tube(P, [r * Q for r in R], seg=20, per=9), P, flat)); S = np.array(z.C.spline(P, per=14)); i = np.argmin(((V[:, None] - S[None]) ** 2).sum(2), 1); o = V - S[i]; o = o / np.maximum(1e-9, np.linalg.norm(o, axis=1))[:, None]; m = smoothstep(-0.7, 0.7, o @ (N * 0.6 + UP * 0.8))[:, None]
    b.add(n, (V, F), None, "body", tint=srgb(PINKDK) * (1 - m) + srgb(PINK) * m, fuse=False, surface="cloth")


def cloak(A, b):
    for i, (u, v, d) in enumerate(((0, 0, 0.0), (-10, 14, 0.010), (6, 30, 0.016), (22, 40, 0.012))):     # the folds over the breast
        fold(b, f"fold{i}", [(282 + u * 0.4, 216 + v * 0.3, -0.03), (272 + u, 244 + v * 0.5, 0.05), (284 + u, 282 + v * 0.8, 0.082 + d), (308 + u * 0.6, 308 + v, 0.094 + d), (338, 300 + v * 0.9, 0.086 + d), (358, 276 + v * 0.6, 0.06)], [9, 15, 17, 17, 14, 7])
    fold(b, "over", [(292, 214, -0.05), (318, 206, -0.03), (350, 222, 0.0)], [13, 17, 9]); fold(b, "back", [(276, 226, -0.05), (268, 262, -0.082), (272, 300, -0.092), (300, 316, -0.088), (330, 300, -0.074)], [12, 19, 21, 20, 10], 0.6)
    for i, (x, u, v, d) in enumerate(((286, 288, 306, -0.088), (302, 306, 306, -0.092), (320, 324, 296, -0.082), (334, 338, 280, -0.064))): fold(b, f"cape{i}", [(x, 212, -0.044), (x - 2, 244, d + 0.006), (u, v, d + 0.004), (u + 2, v + 14, d + 0.012)], [8, 15, 14, 4], 0.7)
    for i, L in enumerate(([(268, 244, -0.05), (240, 272, -0.066), (206, 312, -0.07)], [(268, 256, -0.056), (246, 292, -0.074), (222, 330, -0.08)], [(272, 270, -0.066), (258, 306, -0.086), (248, 342, -0.09)])):
        fold(b, f"rag{i}", L, [14, 15, 1], 0.45)


if __name__ == "__main__":
    z.zarude(*args(), own=cloak)
